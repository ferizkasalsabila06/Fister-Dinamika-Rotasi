"""Create the simulation figures by invoking the Gnuplot application."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile

import pandas as pd


def _gnuplot_quote(value: str | Path) -> str:
    """Quote a path or string for a Gnuplot command."""
    escaped = str(value).replace("\\", "/").replace('"', '\\"')
    return f'"{escaped}"'


def _find_gnuplot() -> str:
    executable = shutil.which("gnuplot")
    if executable:
        return executable

    local_app_data = os.environ.get("LOCALAPPDATA")
    common_paths = (
        Path("C:/Program Files/gnuplot/bin/gnuplot.exe"),
        Path("C:/Program Files (x86)/gnuplot/bin/gnuplot.exe"),
    )
    for candidate in common_paths:
        if candidate.is_file():
            return str(candidate)

    if local_app_data:
        winget_packages = Path(local_app_data) / "Microsoft/WinGet/Packages"
        for package_dir in winget_packages.glob("gnuplot.gnuplot*"):
            candidate = package_dir / "gnuplot/bin/gnuplot.exe"
            if candidate.is_file():
                return str(candidate)

    raise FileNotFoundError(
        "Gnuplot was not found. Install Gnuplot and make sure gnuplot.exe is on PATH."
    )


def _datafile(frame: pd.DataFrame, path: Path) -> None:
    frame.to_csv(path, index=False, header=False, float_format="%.17g")


def create_all_plots(results: dict[str, pd.DataFrame], figures_dir: Path) -> None:
    """Export all four required PNG graphs with Gnuplot."""
    gnuplot = _find_gnuplot()
    figures_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="fan_spin_down_") as temporary:
        work = Path(temporary)
        baseline_path = work / "baseline.csv"
        inertia_path = work / "inertia.csv"
        damping_path = work / "damping.csv"
        script_path = work / "plots.gp"

        baseline = results["baseline"]
        inertia = results["inertia"]
        damping = results["damping"]
        _datafile(baseline, baseline_path)
        _datafile(inertia, inertia_path)
        _datafile(damping, damping_path)

        lines = [
            "set datafile separator ','",
            'set terminal pngcairo size 1800,1100 enhanced font "Arial,14"',
            "set grid xtics ytics",
            "set key top right",
        ]

        # Graph 1: RK4 angular velocity and analytical solution.
        lines += [
            f"set output {_gnuplot_quote(figures_dir / 'graph_1_angular_velocity.png')}",
            'set title "Electric Fan Angular Velocity After Power Shutdown"',
            'set xlabel "Time (s)"',
            'set ylabel "Angular Velocity (rad/s)"',
            "plot "
            f"{_gnuplot_quote(baseline_path)} every ::0 using 1:2 with lines lw 2 title 'RK4 numerical', "
            f"{_gnuplot_quote(baseline_path)} every ::0 using 1:3 with lines lw 2 dt 2 title 'Analytical'",
            "unset output",
        ]

        # Graph 2: angular acceleration and analytical solution.
        lines += [
            f"set output {_gnuplot_quote(figures_dir / 'graph_2_angular_acceleration.png')}",
            'set title "Electric Fan Angular Acceleration After Power Shutdown"',
            'set xlabel "Time (s)"',
            'set ylabel "Angular Acceleration (rad/s^2)"',
            "plot "
            f"{_gnuplot_quote(baseline_path)} using 1:4 with lines lw 2 title 'RK4-derived', "
            f"{_gnuplot_quote(baseline_path)} using 1:5 with lines lw 2 dt 2 title 'Analytical'",
            "unset output",
        ]

        # Graph 3: moment-of-inertia variation.
        inertia_terms = []
        for column_index, column in enumerate(inertia.columns[1:], start=2):
            value = column.split("_")[2]
            inertia_terms.append(
                f"{_gnuplot_quote(inertia_path)} using 1:{column_index} "
                f"with lines lw 2 title 'I = {value} kg*m^2'"
            )
        lines += [
            f"set output {_gnuplot_quote(figures_dir / 'graph_3_effect_of_inertia.png')}",
            'set title "Effect of Moment of Inertia on Fan Deceleration"',
            'set xlabel "Time (s)"',
            'set ylabel "Angular Velocity (rad/s)"',
            "plot " + ", ".join(inertia_terms),
            "unset output",
        ]

        # Graph 4: damping-coefficient variation.
        damping_terms = []
        for column_index, column in enumerate(damping.columns[1:], start=2):
            value = column.split("_")[2]
            damping_terms.append(
                f"{_gnuplot_quote(damping_path)} using 1:{column_index} "
                f"with lines lw 2 title 'B = {value} N*m*s'"
            )
        lines += [
            f"set output {_gnuplot_quote(figures_dir / 'graph_4_effect_of_damping.png')}",
            'set title "Effect of Damping Coefficient on Fan Deceleration"',
            'set xlabel "Time (s)"',
            'set ylabel "Angular Velocity (rad/s)"',
            "plot " + ", ".join(damping_terms),
            "unset output",
        ]

        script_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        completed = subprocess.run(
            [gnuplot, str(script_path)],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        if completed.returncode != 0:
            raise RuntimeError(
                "Gnuplot failed to generate the graphs. "
                f"Details: {completed.stderr.strip() or completed.stdout.strip()}"
            )
