//! Small, dependency-free numerical primitives for the ATLAS simulation engine.

/// Mutable point-mass aircraft state used by the first engine boundary.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct AircraftState {
    pub time_s: f64,
    pub altitude_m: f64,
    pub velocity_ms: f64,
    pub fuel_kg: f64,
    pub x_m: f64,
    pub y_m: f64,
    pub heading_deg: f64,
}

/// Constant vehicle parameters for the point-mass propagator.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct AircraftModel {
    pub dry_mass_kg: f64,
    pub thrust_n: f64,
    pub drag_n: f64,
    pub fuel_burn_kg_s: f64,
    pub max_speed_ms: f64,
}

/// Advance one state using constant acceleration and heading.
///
/// This deliberately mirrors only the stable, easily testable integration boundary;
/// aerodynamic models will be added once parity fixtures exist in Python.
pub fn step_aircraft(state: &mut AircraftState, model: AircraftModel, dt_s: f64) {
    assert!(dt_s >= 0.0, "timestep must be non-negative");
    let mass_kg = (model.dry_mass_kg + state.fuel_kg).max(f64::EPSILON);
    let acceleration_ms2 = (model.thrust_n - model.drag_n) / mass_kg;
    state.velocity_ms =
        (state.velocity_ms + acceleration_ms2 * dt_s).clamp(0.0, model.max_speed_ms);
    let heading_rad = state.heading_deg.to_radians();
    state.x_m += state.velocity_ms * heading_rad.cos() * dt_s;
    state.y_m += state.velocity_ms * heading_rad.sin() * dt_s;
    state.altitude_m = (state.altitude_m).max(0.0);
    state.fuel_kg = (state.fuel_kg - model.fuel_burn_kg_s.max(0.0) * dt_s).max(0.0);
    state.time_s += dt_s;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn integrates_forward_and_burns_fuel() {
        let mut state = AircraftState {
            time_s: 0.0,
            altitude_m: 100.0,
            velocity_ms: 10.0,
            fuel_kg: 5.0,
            x_m: 0.0,
            y_m: 0.0,
            heading_deg: 0.0,
        };
        step_aircraft(
            &mut state,
            AircraftModel {
                dry_mass_kg: 100.0,
                thrust_n: 110.0,
                drag_n: 10.0,
                fuel_burn_kg_s: 1.0,
                max_speed_ms: 100.0,
            },
            2.0,
        );
        assert_eq!(state.time_s, 2.0);
        assert_eq!(state.fuel_kg, 3.0);
        assert!(state.x_m > 0.0 && state.velocity_ms > 10.0);
    }
}
