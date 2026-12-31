"""Sample solved 3D COMSOL models. Run python extract.py --help."""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from fields import positive


def axes(a):
    if not np.isfinite([*a.bounds, a.offset]).all() or min(a.shape) < 2:
        raise ValueError("Use finite bounds and at least two samples per axis")
    lo, hi, bottom, top = a.bounds
    if lo >= hi or bottom >= top:
        raise ValueError("Use increasing bounds")
    u, v = np.meshgrid(np.linspace(lo, hi, a.shape[0]), np.linspace(bottom, top, a.shape[1]))
    xyz = np.full((3, u.size), a.offset, dtype=float)
    for name, values in zip(a.plane, (u, v)):
        xyz["xyz".index(name)] = values.ravel()
    return xyz, u, v


def compile_bridge(bin_dir, work):
    source = Path(__file__).with_name("Plane.java").resolve()
    root = bin_dir.parent.parent
    compiler = next((root / "plugins").glob("org.eclipse.jdt.core_*.jar"), None)
    java = root / "java/win64/jre/bin/java.exe"
    if compiler and java.exists() and (root / "plugins/com.comsol.model_1.0.0.jar").exists():
        libs = [str(root / "plugins" / ("com.comsol." + key + "_1.0.0.jar"))
                for key in ("api", "model", "util")]
        cmd = [java, "-cp", compiler, "org.eclipse.jdt.internal.compiler.batch.Main",
               "-1.7", "-classpath", ";".join(libs), "-d", work, source]
    else:
        copy = work / "Plane.java"
        copy.write_bytes(source.read_bytes())
        cmd = [bin_dir / "comsolcompile.exe", copy]
    subprocess.run(cmd, cwd=work, check=True)
    if not (work / "Plane.class").exists():
        raise RuntimeError("COMSOL compilation failed")


def batch(a, path, outer, expr, points, work):
    with TemporaryDirectory(dir=work) as sub:
        run = Path(sub)
        job = [str(path), a.dataset, str(outer), str(a.inner), *expr]
        if any("\n" in x or "\r" in x for x in job):
            raise ValueError("Multiline arguments are unsupported")
        (run / "job.txt").write_text("\n".join(job), encoding="utf-8")
        np.savetxt(run / "points.txt", points.T, delimiter=",")
        log = run / "batch.log"
        subprocess.run([a.bin / "comsolbatch.exe", "-np", "1", "-inputfile",
                        work / "Plane.class", "-batchlog", log], cwd=run, check=True)
        data = run / "samples.txt"
        if not data.exists():
            raise RuntimeError(log.read_text(errors="replace")[-1200:] if log.exists()
                               else "No COMSOL sample file")
        return np.loadtxt(data).reshape(len(expr), 1, -1)


def interpolate(model, a, outer, expr, points):
    from jpype import JArray, JDouble, JInt, JString
    nodes = model.java.result().numerical()
    nodes.create("fxsample", "Interp")
    try:
        node = nodes.get("fxsample")
        node.set("data", a.dataset)
        node.set("coord", JArray(JDouble, 2)(points.tolist()))
        node.set("expr", JArray(JString)(expr))
        node.set("ext", JDouble(0))
        if outer:
            node.set("outersolnum", JInt(outer))
        node.set("solnum", JArray(JInt)([a.inner]))
        return np.asarray(node.getData(), dtype=float)
    finally:
        nodes.remove("fxsample")


def select(model, a):
    if a.wavelength_nm is None:
        return [a.outer or 0]
    dataset = model.java.result().dataset().get(a.dataset)
    indices, values = model.outer(str(dataset.label()))
    hits = np.isclose(np.asarray(values, float).ravel() * 1e9, a.wavelength_nm,
                      rtol=0, atol=1e-4)
    selected = np.asarray(indices, int).ravel()[hits].tolist()
    if not selected:
        raise ValueError("No matching outer wavelength in metres")
    return selected


def export(a, dest, xyz, u, v, data):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    if data.shape != (4 + int(bool(a.chirality)), 1, u.size):
        raise ValueError("Expected one solution and one value per grid point")
    data = data[:, 0]
    if not np.isfinite(data).all() or not np.allclose(data[:3], xyz, atol=1e-8, rtol=1e-7):
        raise ValueError("Check geometry units, domain coverage and dataset")
    e = data[3]
    if np.any(e < 0):
        raise ValueError("Expected a nonnegative field magnitude")
    with np.errstate(over="raise", invalid="raise"):
        maps = {"E_V_per_m": e, "E_squared_V2_per_m2": e**2}
        if a.reference:
            maps["relative_E"] = e / a.reference
            maps["relative_E_squared"] = (e / a.reference)**2
        if a.chirality:
            maps["chirality"] = data[4]
    dest.mkdir()
    np.savetxt(dest / "fields.csv", np.column_stack([*xyz, *maps.values()]),
               delimiter=",", header="x_um,y_um,z_um," + ",".join(maps), comments="")
    for key, values in maps.items():
        fig, ax = plt.subplots(figsize=(6, 5), layout="constrained")
        try:
            signed = key == "chirality"
            limit = np.max(np.abs(values)) or 1
            pic = ax.pcolormesh(u, v, values.reshape(u.shape), shading="nearest",
                                cmap="RdBu_r" if signed else "viridis",
                                vmin=-limit if signed else 0, vmax=limit)
            ax.set(aspect="equal", xlabel=a.plane[0]+" (µm)", ylabel=a.plane[1]+" (µm)",
                   title=f"{key}  |  {a.plane.upper()} at {a.offset:g} µm")
            fig.colorbar(pic, ax=ax)
            fig.savefig(dest / (key+".png"), dpi=200)
        finally:
            plt.close(fig)


def run(a):
    xyz, u, v = axes(a)
    points = xyz * {"m": 1e-6, "mm": .001, "um": 1, "nm": 1000}[a.unit]
    expr = ["x/1[um]", "y/1[um]", "z/1[um]", f"({a.field})/(1[V/m])"]
    if a.chirality:
        expr.append(a.chirality)
    if min(a.inner, a.outer if a.outer is not None else 1) < 1:
        raise ValueError("Indices start at 1")
    if a.bin and a.wavelength_nm is not None:
        raise ValueError("Use --outer for the Windows batch backend")
    paths = [p.resolve(strict=True) for p in a.models]
    if any(not p.is_file() or p.suffix.lower() != ".mph" for p in paths):
        raise ValueError("Expected solved .mph files")
    a.out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        if a.bin:
            a.bin = a.bin.resolve()
            compile_bridge(a.bin, work)
        else:
            import mph
            mph.option("session", "client-server")
            client = mph.start(cores=1)
        for i, path in enumerate(paths, 1):
            model = None if a.bin else client.load(str(path))
            try:
                for outer in select(model, a):
                    dest = a.out / f"model_{i:03d}_outer_{outer}_inner_{a.inner}"
                    data = (batch(a, path, outer, expr, points, work) if a.bin else
                            interpolate(model, a, outer, expr, points))
                    export(a, dest, xyz, u, v, data)
                    print("Created", dest, flush=True)
            finally:
                if model is not None:
                    client.remove(model)


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("models", nargs="+", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--bin", type=Path, help="Windows COMSOL win64 folder instead of MPh")
    p.add_argument("--dataset", required=True)
    p.add_argument("--field", default="ewfd.normE", help="Real magnitude in V/m")
    p.add_argument("--chirality", help="Optional real scalar expression")
    p.add_argument("--reference", type=positive, help="Reference amplitude in V/m")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--outer", type=int)
    group.add_argument("--wavelength-nm", type=positive, help="MPh outer sweep in metres")
    p.add_argument("--inner", type=int, default=1)
    p.add_argument("--unit", choices=["m", "mm", "um", "nm"], required=True,
                   help="Model geometry length unit")
    p.add_argument("--plane", choices=["xy", "xz", "yz"], default="xy")
    p.add_argument("--offset", type=float, required=True, help="Fixed coordinate in µm")
    p.add_argument("--bounds", type=float, nargs=4, required=True, help="umin umax vmin vmax in µm")
    p.add_argument("--shape", type=int, nargs=2, default=[101, 101], help="nu nv")
    return p


if __name__ == "__main__":
    run(parser().parse_args())
