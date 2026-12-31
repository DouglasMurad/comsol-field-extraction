# Field extraction guide

## Preparing the grid

In COMSOL, select a solved dataset and a single XY plane. Choose one solution and export a scalar magnitude such as ewfd.normE on a regular grid. Select comma separators and check coordinate units. Some exports include a constant z column or extra solutions. Remove those columns before use.

A minimal synthetic input looks like this.

~~~text
% x_um,y_um,E_V_per_m
0,0,2
1,0,4
0,2,6
1,2,8
~~~

With a reference of 2 V/m the squared ratios are 1, 4, 9 and 16. The reader accepts shuffled rows. It requires at least two distinct values on each axis and one sample per coordinate pair. It rejects duplicate points, missing points, nonfinite values and negative magnitudes. Coordinate matching is exact. Unstructured mesh exports need resampling first.

## Understanding the outputs

| File | Contents |
| --- | --- |
| input.csv | Demo only. Three columns compatible with the CSV command |
| fields.csv | x and y in µm, magnitude in V/m and dimensionless squared ratio, sorted by y then x |
| map.png | Two panels using the sampled coordinates as cell centres |
| plane.png | Native mode only. COMSOL rendering of one expression |

The spot example adds two Gaussian amplitudes. The fringe example uses an absolute cosine with a Gaussian envelope. Both are illustrations. Neither represents a simulated device.

The reference is a scalar amplitude. Keep the same amplitude convention for the sample and reference. Values are squared point by point. For comparisons across maps check the colour bars, since the plotting range follows each panel's maximum. The CSV stores the numerical values independently of the colours.

## Legacy PNG-only export (experimental)

For numerical data directly from a solved model, use [extract.py](direct.md).

Use a trusted local copy of a solved 3D model. Install MPh in a compatible Python environment with access to COMSOL and a valid licence.

~~~sh
python -m pip install MPh
python fields.py mph example.mph --dataset dset1 --expression ewfd.normE --z-um 0 --outer 1 --out results/plane
~~~

The command starts a one-core client and adds a cut plane and plot in memory. It never calls solve or save. It requests removal of the loaded model from the client after export. COMSOL may create temporary or lock files. Use a separate process for each invocation.

Replace the example dataset tag and expression with ones defined in your model. The z coordinate is in micrometres. The outer solution index starts at one. The plot uses COMSOL's default inner solution selection. For frequency or time sweeps, verify that selection in COMSOL or use an explicitly selected CSV export. The temporary tags fxplane, fxplot and fximage must be unused.

A PNG signature check only confirms the file header. Compare the plane location, selected solution and legend with a manual plot before relying on the export. This mode does not extract numerical arrays.

## Troubleshooting

* An existing output folder causes an error. Choose another name, including after an interrupted run.
* For malformed CSV files, check for extra columns or a header without a % prefix.
* For an empty or unexpected native map, check that the plane intersects the selected domains and that the requested field exists there.
* If COMSOL is unavailable, both demo and CSV modes still work with the packages in requirements.txt.

[Return to the README](../README.md)
