# COMSOL Field Extraction

Turn a rectangular grid of electric-field magnitudes into a labelled map and a table of normalised values. The examples run on Python alone. An experimental adapter can also export an XY cut plane from a solved COMSOL model.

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

## Process a COMSOL export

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
    F[Solved MPH model] --> G[Experimental COMSOL cut plane]
    G --> H[plane.png]
~~~

## Direct MPH export (experimental)

This optional command uses a local COMSOL installation and the Python MPh package. It exports a PNG for one expression. The model stays on your computer. The adapter has mock test coverage for cleanup after a dataset error. Live COMSOL export has yet to be verified.

[Read the setup guide, sampling limits and output definitions](docs/guide.md)

## Tests

~~~sh
python -m unittest discover -s tests -v
~~~

GitHub Actions is configured to test the Python workflow on Windows and Linux using synthetic inputs. No COMSOL licence is required for the tests.

## Keeping data private

Work outside the repository when processing real files. Generated maps and coordinates can reveal sensitive details. The Git allowlist excludes new files by default, but edits to tracked files still appear in commits. Keep the tracked example image synthetic.
