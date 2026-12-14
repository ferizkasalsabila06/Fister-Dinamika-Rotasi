"""Accuracy comparisons and time-step convergence data."""

import numpy as np
import pandas as pd

from .simulation import I_BASE, B_BASE, INITIAL_OMEGA, T_END, analytical_solution, rk4_solution, time_grid


def compare_rk4_with_analytical(baseline: pd.DataFrame) -> dict[str, float]:
    error = np.abs(
        baseline["angular_velocity_rk4_rad_s"].to_numpy()
        - baseline["angular_velocity_analytical_rad_s"].to_numpy()
    )
    return {"max_abs_error": float(error.max()), "final_abs_error": float(error[-1])}


def build_convergence_table() -> pd.DataFrame:
    rows = []
    for dt in (0.1, 0.05, 0.01, 0.005):
        time = time_grid(dt=dt, t_end=T_END)
        numerical = rk4_solution(time, inertia=I_BASE, damping=B_BASE, omega0=INITIAL_OMEGA)
        exact = analytical_solution(time, inertia=I_BASE, damping=B_BASE, omega0=INITIAL_OMEGA)
        absolute_error = np.abs(numerical - exact)
        rows.append({
            "time_step_s": dt,
            "number_of_steps": len(time) - 1,
            "max_abs_error_rad_s": float(absolute_error.max()),
            "final_abs_error_rad_s": float(absolute_error[-1]),
        })
    return pd.DataFrame(rows)
