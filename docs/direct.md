# Sampling a solved 3D model

Use **extract.py** for numerical extraction. The script asks COMSOL to interpolate scalar expressions on an explicit grid. Python writes the numbers and draws each image from those same samples. No manual table export is needed.

## Windows batch mode

Use the command in the [README](../README.md) with a trusted solved model. This mode requires a valid COMSOL installation. During the Windows tests, the script used the Eclipse compiler and Java runtime bundled with COMSOL. Other layouts use comsolcompile.exe and may require a configured JDK. Allow local access to the model and temporary job directory. Run with your usual COMSOL permissions.

## Python MPh mode

Install MPh with python -m pip install MPh in a compatible environment. Omit --bin. This route requires an installation MPh can discover. It has no live validation yet.

~~~sh
python extract.py first.mph second.mph --dataset dset1 --unit nm --plane xy --offset 0.2 --bounds -1 1 -1 1 --shape 81 81 --wavelength-nm 550 --reference 1 --out results/sweep
~~~

These are illustrative settings. Confirm your solution layout before choosing them.

| Option | Meaning |
| --- | --- |
| --dataset | Solution dataset tag for a 3D domain, not a plot group |
| --field | Real nonnegative magnitude in V/m. Defaults to ewfd.normE |
| --chirality | Optional real, model-defined scalar expression. Supply a dimensionless expression for normalised chirality. The tool assumes no sign convention |
| --reference | Positive amplitude in V/m. Enables both normalised columns and maps |
| --unit | Geometry coordinate unit, one of m, mm, um or nm |
| --plane | xy, xz or yz. The first axis runs horizontally |
| --offset | Fixed coordinate in µm on the remaining axis |
| --bounds | First-axis minimum and maximum, then second-axis minimum and maximum, all in µm |
| --shape | Horizontal and vertical sample counts, default 101 by 101 |
| --inner | One-based stored solution number, default 1 |
| --outer | One-based outer sweep index. Omit for an unswept model. Folder index 0 means the COMSOL default was used |
| --wavelength-nm | MPh only. Select every matching outer index when the first outer parameter is wavelength in metres, within 0.0001 nm. Mutually exclusive with --outer |

For frequency sweeps or different parameter orderings, set indices explicitly. Always check a known point against the intended solution. Use real scalar expressions because interpolation reads the real part. Supply a magnitude expression for complex fields. Avoid the temporary numerical tag fxsample.

## Reading the results

Model numbers follow argument order. Each CSV starts with x_um, y_um and z_um, then magnitude and squared magnitude. Optional columns contain the amplitude ratio, squared ratio and signed chirality in the supplied expression's units. Keep a local record of the command and model order. PNG scales vary by map. Chirality uses a symmetric colour scale around zero.

The grid must lie inside the solved domain. Missing or nonfinite samples and inconsistent coordinates stop the run. Choose a new output folder for each attempt. Earlier files may remain after an error. COMSOL may create temporary files. Keep command history, logs and output private.

## Live check on Windows with COMSOL

A synthetic 1 µm cube with relative permittivity 1 had opposing z faces at 0 and 1 V and insulating side walls. A stationary electrostatic solve was saved separately. The README command reopened the solution and sampled es.normE on a 9 by 7 XZ grid at y = 0.5 µm. The expected magnitude was 1,000,000 V/m. The 63 values ranged from 999,987 to 1,000,016 V/m (rounded). The CSV and four PNGs were readable. The model SHA-256 was unchanged.

A separate constant scalar test exercised a signed coordinate expression and five PNGs. This checks signed data handling only. No optical chirality model or wavelength sweep was used in the live checks.

For the API reference, look up `Interp` in the *COMSOL Programming Reference Manual* in the [COMSOL documentation](https://www.comsol.com/documentation).
