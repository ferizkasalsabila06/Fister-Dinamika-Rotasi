"""Run the persistent Gnuplot script that creates the four PNG figures."""

from pathlib import Path
import os
import shutil
import subprocess


def _find_gnuplot() -> str:
    executable = shutil.which("gnuplot")
    if executable:
        return executable

    for candidate in (
        Path("C:/Program Files/gnuplot/bin/gnuplot.exe"),
        Path("C:/Program Files (x86)/gnuplot/bin/gnuplot.exe"),
    ):
        if candidate.is_file():
            return str(candidate)

    package_roots = []
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        package_roots.append(Path(local_app_data) / "Microsoft/WinGet/Packages")
    package_roots.append(Path.home() / "AppData/Local/Microsoft/WinGet/Packages")

    for packages in package_roots:
        for package_dir in packages.glob("gnuplot.gnuplot*"):
            candidate = package_dir / "gnuplot/bin/gnuplot.exe"
            if candidate.is_file():
                return str(candidate)

    raise FileNotFoundError(
        "Gnuplot was not found. Install Gnuplot or add gnuplot.exe to PATH."
    )


def create_all_plots(figures_dir: Path) -> None:
    """Generate all requested figures from the CSV files using fan_plots.gp."""
    project_dir = figures_dir.resolve().parent
    script_path = project_dir / "fan_plots.gp"
    if not script_path.is_file():
        raise FileNotFoundError(f"Gnuplot script was not found: {script_path}")

    figures_dir.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(
        [_find_gnuplot(), script_path.name],
        cwd=project_dir,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if completed.returncode != 0:
        details = completed.stderr.strip() or completed.stdout.strip()
        raise RuntimeError(f"Gnuplot failed to generate the graphs: {details}")
