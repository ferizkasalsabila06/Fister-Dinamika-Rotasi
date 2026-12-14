"""Numerical and analytical models for fan spin-down."""

from pathlib import Path

import numpy as np
import pandas as pd

I_BASE = 0.05
B_BASE = 0.02
INITIAL_RPM = 1200.0
INITIAL_OMEGA = INITIAL_RPM * 2.0 * np.pi / 60.0
T_END = 20.0
DT = 0.01


def time_grid(dt: float = DT, t_end: float = T_END) -> np.ndarray:
    """Return a grid including t_end, provided dt divides the interval."""
    if dt <= 0 or t_end <= 0:
        raise ValueError("dt and t_end must be positive")
    steps = round(t_end / dt)
    if not np.isclose(steps * dt, t_end, rtol=0.0, atol=1e-10):
        raise ValueError("dt must divide t_end exactly")
    return np.linspace(0.0, t_end, steps + 1)


def analytical_solution(time: np.ndarray, inertia: float = I_BASE, damping: float = B_BASE,
                        omega0: float = INITIAL_OMEGA) -> np.ndarray:
    if inertia <= 0 or damping < 0:
        raise ValueError("inertia must be positive and damping non-negative")
    return omega0 * np.exp(-(damping / inertia) * time)


def rk4_solution(time: np.ndarray, inertia: float = I_BASE, damping: float = B_BASE,
                 omega0: float = INITIAL_OMEGA) -> np.ndarray:
    """Integrate dω/dt = -(B/I)ω with classical fourth-order Runge-Kutta."""
    if inertia <= 0 or damping < 0:
        raise ValueError("inertia must be positive and damping non-negative")
    if len(time) < 2 or not np.all(np.diff(time) > 0):
        raise ValueError("time must contain at least two strictly increasing values")
    omega = np.empty(len(time), dtype=float)
    omega[0] = omega0
    rate = damping / inertia
    for index, step in enumerate(np.diff(time)):
        current = omega[index]
        k1 = -rate * current
        k2 = -rate * (current + 0.5 * step * k1)
        k3 = -rate * (current + 0.5 * step * k2)
        k4 = -rate * (current + step * k3)
        omega[index + 1] = current + (step / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return omega


def run_all_simulations(data_dir: Path) -> dict[str, pd.DataFrame]:
    time = time_grid()
    omega_rk4 = rk4_solution(time)
    omega_analytical = analytical_solution(time)
    alpha_rk4 = -(B_BASE / I_BASE) * omega_rk4
    alpha_analytical = -(B_BASE / I_BASE) * omega_analytical
    baseline = pd.DataFrame({
        "time_s": time,
        "angular_velocity_rk4_rad_s": omega_rk4,
        "angular_velocity_analytical_rad_s": omega_analytical,
        "angular_acceleration_rk4_rad_s2": alpha_rk4,
        "angular_acceleration_analytical_rad_s2": alpha_analytical,
    })
    baseline.to_csv(data_dir / "baseline_data.csv", index=False)

    inertia_columns: dict[str, np.ndarray] = {"time_s": time}
    for inertia in (0.03, 0.05, 0.07):
        inertia_columns[f"omega_I_{inertia:.2f}_kg_m2_rad_s"] = rk4_solution(
            time, inertia=inertia, damping=B_BASE
        )
    inertia_variation = pd.DataFrame(inertia_columns)
    inertia_variation.to_csv(data_dir / "inertia_variation.csv", index=False)

    damping_columns: dict[str, np.ndarray] = {"time_s": time}
    for damping in (0.01, 0.02, 0.03):
        damping_columns[f"omega_B_{damping:.2f}_Nms_rad_s"] = rk4_solution(
            time, inertia=I_BASE, damping=damping
        )
    damping_variation = pd.DataFrame(damping_columns)
    damping_variation.to_csv(data_dir / "damping_variation.csv", index=False)
    return {"baseline": baseline, "inertia": inertia_variation, "damping": damping_variation}
