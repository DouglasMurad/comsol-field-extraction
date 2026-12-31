"""Extract a scalar field on an XY plane or analyse a rectangular grid."""
import argparse
import math
from pathlib import Path

import numpy as np


def positive(value):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Expected a finite positive number")
    return value


def grid(rows):
    rows = np.atleast_2d(rows)
    if rows.ndim != 2 or rows.shape[1] != 3 or not np.isfinite(rows).all():
        raise ValueError("Expected finite numeric x,y,field columns")
    if (rows[:, 2] < 0).any():
        raise ValueError("Field magnitudes must be nonnegative")
    x, y = (np.unique(rows[:, i]) for i in (0, 1))
    if min(x.size, y.size) < 2 or x.size * y.size != len(rows):
        raise ValueError("Expected a complete rectangular grid of at least 2 by 2")
    result = np.full((y.size, x.size), np.nan)
    result[np.searchsorted(y, rows[:, 1]), np.searchsorted(x, rows[:, 0])] = rows[:, 2]
    if np.isnan(result).any():
        raise ValueError("Duplicate or missing coordinate pair")
    return x, y, result


def synthetic(case):
    axis = np.linspace(-3, 3, 121)
    x, y = np.meshgrid(axis, axis)
    if case == "spots":
        field = sum(np.exp(-((x - k)**2 + y**2) / 0.55) for k in (-1, 1))
    else:
        field = np.abs(np.cos(np.pi * x)) * np.exp(-y**2 / 3)
    return np.column_stack((x.ravel(), y.ravel(), (2 * field).ravel()))


def analyse(rows, reference, out, label):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    x, y, field = grid(rows)
    with np.errstate(over="raise", invalid="raise"):
        gain = np.square(field / positive(reference))
    out.mkdir(parents=True, exist_ok=False)
    if label.startswith("Synthetic"):
        np.savetxt(out / "input.csv", rows, delimiter=",", header="x_um,y_um,E_V_per_m", comments="% ")
    xx, yy = np.meshgrid(x, y)
    np.savetxt(out / "fields.csv", np.column_stack([a.ravel() for a in (xx, yy, field, gain)]),
               delimiter=",", header="x_um,y_um,E_V_per_m,relative_squared_field", comments="% ")
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.6), layout="constrained")
    fig.suptitle(label, fontsize=14, weight="bold", color="#15334a")
    for ax, data, title, cmap in zip(axes, [field, gain],
                                    ["|E|  (V/m)", "Squared field  |E|² / E₀²"],
                                    ["viridis", "magma"]):
        image = ax.pcolormesh(x, y, data, shading="nearest", cmap=cmap,
                              vmin=0, vmax=data.max() or 1)
        ax.set(xlabel="x (µm)", ylabel="y (µm)", title=title, aspect="equal")
        fig.colorbar(image, ax=ax, shrink=0.8)
    fig.savefig(out / "map.png", dpi=135)
    plt.close(fig)


def native(model, out, dataset, expression, z, outer):
    """Render one plane using the model's own COMSOL installation."""
    import mph
    from jpype import JInt

    if not np.isfinite(z) or outer < 1:
        raise ValueError("Use a finite z coordinate and a positive outer index")
    source = model.resolve(strict=True)
    if not source.is_file() or source.suffix.lower() != ".mph":
        raise ValueError("Expected a solved .mph file")
    out.mkdir(parents=True, exist_ok=False)
    target = (out / "plane.png").resolve()
    client = mph.start(cores=1)
    loaded = client.load(str(source))
    try:
        result = loaded.java.result()
        datasets = result.dataset()
        if dataset not in list(datasets.tags()):
            raise ValueError("Unknown dataset tag")
        datasets.create("fxplane", "CutPlane")
        plane = datasets.get("fxplane")
        plane.set("data", dataset)
        plane.set("quickplane", "xy")
        plane.set("quickz", f"{z}[um]")
        result.create("fxplot", "PlotGroup2D")
        plot = result.get("fxplot")
        plot.set("data", "fxplane")
        plot.set("outersolnum", JInt(outer))
        plot.feature().create("surf1", "Surface")
        plot.feature().get("surf1").set("expr", expression)
        plot.run()
        result.export().create("fximage", "fxplot", "Image")
        image = result.export().get("fximage")
        image.set("imagetype", "png")
        image.set("legend2d", "on")
        image.set("pngfilename", str(target))
        image.run()
        with target.open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError("Expected PNG output")
    finally:
        client.remove(loaded)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest="mode", required=True)
    demo = modes.add_parser("demo")
    demo.add_argument("--case", choices=("spots", "fringes"), default="spots")
    table = modes.add_parser("csv")
    table.add_argument("file", type=Path)
    table.add_argument("--reference", type=positive, required=True)
    render = modes.add_parser("mph")
    render.add_argument("file", type=Path)
    render.add_argument("--dataset", required=True)
    render.add_argument("--expression", required=True)
    render.add_argument("--z-um", type=float, required=True)
    render.add_argument("--outer", type=int, required=True)
    for mode in (demo, table, render):
        mode.add_argument("--out", type=Path, required=True)
    a = cli.parse_args()
    try:
        if a.mode == "demo":
            analyse(synthetic(a.case), 1, a.out, "Synthetic field  /  " + a.case + "  /  E₀ = 1 V/m")
        elif a.mode == "csv":
            rows = np.loadtxt(a.file, delimiter=",", comments="%", encoding="utf-8-sig", ndmin=2)
            analyse(rows, a.reference, a.out, f"Electric field  /  E₀ = {a.reference:g} V/m")
        else:
            native(a.file, a.out, a.dataset, a.expression, a.z_um, a.outer)
    except (OSError, ValueError, ImportError, FloatingPointError) as error:
        cli.error(str(error))
    print("Created", a.out)


if __name__ == "__main__":
    main()
