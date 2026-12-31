# Dielectric sphere in a uniform field

This synthetic COMSOL example solves an electrostatic boundary value problem. Only the example builder runs a study. The extractor opens the saved solution separately.

## Geometry and reference

A sphere of radius a = 1 µm and relative permittivity 4 sits at the origin in a cube of side 6 µm with background relative permittivity 1. The applied field E₀ = 1 MV/m points along z. To represent an infinite background on a finite domain, the six outer faces use the known exterior potential

$$
V = -E_0 z \left[1 - \frac{1}{2}\left(\frac{a}{r}\right)^3\right].
$$

The interior field magnitude is 0.5 E₀. On the z axis outside the sphere, the expected magnitude is E₀ times (1 + (a/|z|)³). The normal field jumps at the interface. The graph shows the two branches separately. This checks the solver and sampling workflow with prescribed exterior boundary data.

[Background on the analytical solution](https://courses.physics.illinois.edu/phys435/fa2014/Lectures/Lecture18.pdf)

## Reproduce the figure

Use a new empty working directory outside the repository. Copy SphereDemo.java there. Compile it with the COMSOL Java compiler for your installation and run SphereDemo.class in batch mode in that directory. The builder writes sphere.mph. Keep the generated geometry unchanged. The tested numbering is domain 2 for the sphere and boundaries 1, 2, 3, 4, 5 and 14 for the cube exterior. Verify these numbers in your installation.

Windows PowerShell example with a configured COMSOL compiler and JDK

~~~powershell
$bin = 'C:\path\to\win64'
$repo = 'C:\path\to\comsol-field-extraction'
& "$bin\comsolcompile.exe" SphereDemo.java
& "$bin\comsolbatch.exe" -np 1 -inputfile SphereDemo.class -batchlog solve.log
~~~

The original run used the Eclipse compiler bundled with COMSOL because the JDK path was unset. If you already have the solved sphere.mph, skip compilation and the study. Check solve.log for errors before extracting.

~~~powershell
python "$repo\extract.py" sphere.mph --bin "$bin" --dataset dset1 --field es.normE --unit um --plane xz --offset 0 --bounds -2.25 2.25 -2.25 2.25 --shape 241 241 --reference 1000000 --out maps
python "$repo\examples\sphere\compare.py" maps\model_001_outer_0_inner_1\fields.csv sphere.png
~~~

The comparison script expects this exact grid and field normalisation. It plots every fourth axial sample for clarity. The median absolute relative errors were 0.0115% for r below 0.9 µm and 0.0849% for r above 1.1 µm. The error summary excludes the region nearest the interface. The map includes every point. These are results from a single mesh.

[Return to the project](../../README.md)
