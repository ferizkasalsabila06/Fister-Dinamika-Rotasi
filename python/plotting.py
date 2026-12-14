"""Publication-quality plots for spin-down simulation results."""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd


def _finish_plot(fig: plt.Figure, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=300, bbox_inches="tight")


def create_all_plots(results: dict[str, pd.DataFrame], figures_dir: Path) -> None:
    baseline = results["baseline"]
    time = baseline["time_s"]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(time, baseline["angular_velocity_rk4_rad_s"], label="RK4 numerical", linewidth=2)
    ax.plot(time, baseline["angular_velocity_analytical_rad_s"], "--", label="Analytical", linewidth=1.8)
    ax.set(title="Electric Fan Angular Velocity After Power Shutdown", xlabel="Time (s)", ylabel="Angular Velocity (rad/s)")
    ax.grid(True, alpha=0.35)
    ax.legend()
    _finish_plot(fig, figures_dir / "graph_1_angular_velocity.png")

    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(time, baseline["angular_acceleration_rk4_rad_s2"], label="RK4-derived", linewidth=2)
    ax.plot(time, baseline["angular_acceleration_analytical_rad_s2"], "--", label="Analytical", linewidth=1.8)
    ax.set(title="Electric Fan Angular Acceleration After Power Shutdown", xlabel="Time (s)", ylabel="Angular Acceleration (rad/s²)")
    ax.grid(True, alpha=0.35)
    ax.legend()
    _finish_plot(fig, figures_dir / "graph_2_angular_acceleration.png")

    inertia = results["inertia"]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for column in inertia.columns[1:]:
        value = column.split("_")[2]
        ax.plot(inertia["time_s"], inertia[column], label=f"I = {value} kg·m²", linewidth=2)
    ax.set(title="Effect of Moment of Inertia on Fan Deceleration", xlabel="Time (s)", ylabel="Angular Velocity (rad/s)")
    ax.grid(True, alpha=0.35)
    ax.legend()
    _finish_plot(fig, figures_dir / "graph_3_effect_of_inertia.png")

    damping = results["damping"]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for column in damping.columns[1:]:
        value = column.split("_")[2]
        ax.plot(damping["time_s"], damping[column], label=f"B = {value} N·m·s", linewidth=2)
    ax.set(title="Effect of Damping Coefficient on Fan Deceleration", xlabel="Time (s)", ylabel="Angular Velocity (rad/s)")
    ax.grid(True, alpha=0.35)
    ax.legend()
    _finish_plot(fig, figures_dir / "graph_4_effect_of_damping.png")

    # Keep the PNG exports and also open all four figures for interactive viewing.
    plt.show()
