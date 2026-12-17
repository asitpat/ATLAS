//! Create a simple interactive 3D trajectory plot from ATLAS telemetry.
//!
//! Usage:
//!     cargo run --manifest-path rust/Cargo.toml --bin atlas-plot -- input.csv output.html

use std::{env, error::Error, fs, io};

#[derive(Debug)]
struct Point {
    x_m: f64,
    y_m: f64,
    altitude_m: f64,
}

struct Trajectory {
    name: String,
    points: Vec<Point>,
}

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 {
        eprintln!("Usage: atlas-plot <telemetry1.csv> [telemetry2.csv ...] <trajectory.html>");
        return Err("expected at least one input CSV and an output HTML path".into());
    }

    let output = args.last().unwrap();
    let trajectories: Vec<Trajectory> = args[1..args.len() - 1]
        .iter()
        .map(|path| {
            let points = read_points(path)?;
            if points.is_empty() {
                return Err("a telemetry file contains no trajectory points".into());
            }
            let name = path
                .rsplit(['/', '\\'])
                .next()
                .unwrap_or(path)
                .trim_end_matches(".csv")
                .to_string();
            Ok(Trajectory { name, points })
        })
        .collect::<Result<_, Box<dyn Error>>>()?;
    write_plot(output, &trajectories)?;
    println!("Wrote {} trajectories to {}", trajectories.len(), output);
    Ok(())
}

/// Read only the three columns needed for a path plot.
/// Other telemetry columns are ignored, so this works with full ATLAS exports.
fn read_points(path: &str) -> Result<Vec<Point>, Box<dyn Error>> {
    let text = fs::read_to_string(path).map_err(|error| {
        io::Error::new(
            error.kind(),
            format!("cannot read telemetry file '{path}': {error}"),
        )
    })?;
    let mut rows = text.lines();
    let header = rows.next().ok_or("CSV is missing its header")?;
    let columns: Vec<&str> = header.split(',').map(str::trim).collect();
    let index = |name: &str| {
        columns
            .iter()
            .position(|column| *column == name)
            .ok_or_else(|| {
                io::Error::new(
                    io::ErrorKind::InvalidData,
                    format!("CSV is missing '{name}'"),
                )
            })
    };
    let x = index("x_m")?;
    let y = index("y_m")?;
    let z = index("altitude_m")?;

    rows.filter(|line| !line.trim().is_empty())
        .map(|line| {
            let values: Vec<&str> = line.split(',').map(str::trim).collect();
            let number = |position: usize| -> Result<f64, Box<dyn Error>> {
                let value = values.get(position).ok_or_else(|| {
                    io::Error::new(
                        io::ErrorKind::InvalidData,
                        "row has fewer columns than the header",
                    )
                })?;
                value
                    .parse()
                    .map_err(|e| format!("invalid number: {e}").into())
            };
            Ok(Point {
                x_m: number(x)?,
                y_m: number(y)?,
                altitude_m: number(z)?,
            })
        })
        .collect()
}

/// Write a self-contained HTML page. Plotly is loaded by the browser from its CDN.
fn write_plot(path: &str, trajectories: &[Trajectory]) -> Result<(), Box<dyn Error>> {
    let traces = trajectories
        .iter()
        .map(|trajectory| {
            let xs = trajectory
                .points
                .iter()
                .map(|p| p.x_m.to_string())
                .collect::<Vec<_>>()
                .join(",");
            let ys = trajectory
                .points
                .iter()
                .map(|p| p.y_m.to_string())
                .collect::<Vec<_>>()
                .join(",");
            let zs = trajectory
                .points
                .iter()
                .map(|p| p.altitude_m.to_string())
                .collect::<Vec<_>>()
                .join(",");
            format!(
                "{{name:'{}',x:[{}],y:[{}],z:[{}],mode:'lines',type:'scatter3d',line:{{width:5}}}}",
                trajectory.name, xs, ys, zs
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let html = format!(
        r#"<!doctype html><html><head><meta charset="utf-8"><title>ATLAS trajectories</title><script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script></head><body><div id="trajectory" style="width:100%;height:95vh"></div><script>Plotly.newPlot('trajectory',[{traces}],{{title:'ATLAS simulation paths',scene:{{xaxis:{{title:'X (m)'}},yaxis:{{title:'Y (m)'}},zaxis:{{title:'Altitude (m)'}}}}}});</script></body></html>"#
    );
    fs::write(path, html)?;
    Ok(())
}
