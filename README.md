# COMSOL Field Extraction

Read a solved 3D COMSOL model directly and export a numerical CSV and PNG maps from the same sample points. Choose an XY, XZ or YZ plane. The Python demos and CSV reader work without COMSOL.

## Dielectric sphere in a uniform electric field

![COMSOL field map of a dielectric sphere with bright poles and a comparison of the axial samples with the analytical solution](docs/sphere.png)

The left panel shows an XZ slice extracted directly from a solved COMSOL model. The dashed line marks the axis sampled on the right. The field weakens inside the sphere and increases near its poles.

For this synthetic sphere with relative permittivity 4, the expected field at the centre is half the applied field. COMSOL gave **0.50007 E₀**. The largest sampled magnitude on the 241 × 241 grid was **1.997 E₀**.

[Reproduce the sphere example and check the numerical errors](examples/sphere/README.md)

## Python example without COMSOL

![Two synthetic Gaussian spots shown as field magnitude and normalised squared field](docs/spots.png)

The two spots come from a mathematical function. At the centre of each spot the field is about twice the reference amplitude, so the normalised squared field is about four. Each panel has its own colour scale.

## Try it locally

Use Python 3.11 or later in a virtual environment. From the repository root, run

~~~sh
python -m pip install -r requirements.txt
python fields.py demo --out results/spots
python fields.py demo --case fringes --out results/fringes
~~~

Open **results/spots/map.png**. Each example also writes **input.csv** and **fields.csv**. Both examples use a reference amplitude of 1 V/m. Pick a fresh output folder for every run.

## Extract directly from a solved model

Install the Python requirements above. For Windows batch mode, point --bin at your COMSOL win64 directory. This example samples an XZ slice through a synthetic capacitor with a geometry length unit of µm.

~~~powershell
python extract.py capacitor.mph --bin "C:\path\to\win64" --dataset dset1 --field es.normE --unit um --plane xz --offset 0.5 --bounds 0.1 0.9 0.1 0.9 --shape 9 7 --reference 1000000 --out results/capacitor
~~~

Each model gets its own folder with **fields.csv** and a PNG per quantity. The extractor reads saved solutions without calling solve or save. It rejects mismatched coordinates. For multiple models, list their paths before the options.

[Direct extraction guide and live COMSOL validation](docs/direct.md)

## Process an existing CSV export

Export one plane at one solution as a comma-separated rectangular grid. Use exactly three numeric columns in this order.

| Column | Quantity | Unit |
| --- | --- | --- |
| 1 | x coordinate | µm |
| 2 | y coordinate | µm |
| 3 | Electric-field magnitude | V/m |

Prefix any header lines with %. The program assumes these units and does no unit conversion. Try the same command on a synthetic input first.

~~~sh
python fields.py csv results/fringes/input.csv --reference 1 --out results/replay
~~~

The final column of **fields.csv** is the dimensionless ratio **|E|² / E₀²**. Supply a positive reference amplitude E₀ in V/m. This ratio describes the local squared electric field. Calculating optical power flow requires additional information.

## Workflow

~~~mermaid
flowchart TD
    A[Synthetic field] --> C[Check rectangular grid]
    B[CSV export] --> C
    C --> D[Normalise squared field]
    D --> E[map.png and fields.csv]
    F[Solved MPH model] --> G[Interpolate plane in COMSOL]
    G --> H[Check sample coordinates]
    H --> I[fields.csv and PNG maps]
~~~

## Validation and other modes

Windows batch extraction was tested on synthetic models solved in COMSOL. The optional MPh backend and automatic outer wavelength selection still need live validation. The older **fields.py mph** command remains available for COMSOL-rendered PNGs only.

[Read the setup guide, sampling limits and output definitions](docs/guide.md)

## Tests

~~~sh
python -m unittest discover -s tests -v
~~~

GitHub Actions is configured to test the Python workflow on Windows and Linux using synthetic inputs. No COMSOL licence is required for the tests.

## Keeping data private

Work outside the repository when processing real files. Generated maps and coordinates can reveal sensitive details. The Git allowlist excludes new files by default, but edits to tracked files still appear in commits. Keep the tracked example image synthetic.
