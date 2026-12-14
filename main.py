from pathlib import Path
import os

from python.plotting import create_all_plots
from python.simulation import run_all_simulations
from python.verification import build_convergence_table, compare_rk4_with_analytical


def main() -> None:
    root = Path(__file__).resolve().parent
    data_dir = root / "data"
    figures_dir = root / "figures"
    data_dir.mkdir(exist_ok=True)
    figures_dir.mkdir(exist_ok=True)

    results = run_all_simulations(data_dir)
    comparison = compare_rk4_with_analytical(results["baseline"])
    convergence = build_convergence_table()
    convergence.to_csv(data_dir / "convergence_test.csv", index=False)
    create_all_plots(figures_dir)

    print(f"Maximum absolute RK4/analytical difference: {comparison['max_abs_error']:.12g} rad/s")
    print(f"Generated CSV data in: {data_dir}")
    print(f"Generated figures in: {figures_dir}")

    # On Windows, open the generated PNG files in the default image viewer.
    if os.name == "nt":
        for figure in sorted(figures_dir.glob("graph_*.png")):
            os.startfile(figure)  # type: ignore[attr-defined]


if __name__ == "__main__":
    main()
