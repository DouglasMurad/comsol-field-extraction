import numpy as np
import sys
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

data = np.genfromtxt(sys.argv[1], names=True, delimiter=",")
x, z, field = data["x_um"], data["z_um"], data["relative_E"]
assert x.size == 241**2 and np.isfinite(field).all()
assert np.allclose(data["relative_E_squared"], field**2)
r = np.hypot(x, z)
inside = r < .9
outside = r > 1.1
rho = r[outside]
k = 0.5 / rho**3
expected = np.hypot(3*k*x[outside]*z[outside]/rho**2,
                    1 + k*(3*(z[outside]/rho)**2 - 1))
print("Mean inside, max, centre", field[inside].mean(), field.max(), field[r == 0])
print("Median absolute relative error (%), inside and outside",
      100*np.median(abs(field[inside]/.5-1)), 100*np.median(abs(field[outside]/expected-1)))
axis = x == 0
for pos in (1.0125, 1.125, 1.5):
    print(pos, field[axis & np.isclose(abs(z), pos)], 1+pos**-3)

plt.rcParams.update({"font.size": 11, "text.color": "#19334a", "axes.labelcolor": "#19334a",
                     "axes.edgecolor": "#a8b8c4", "xtick.color": "#41576a", "ytick.color": "#41576a"})
fig = plt.figure(figsize=(11, 5.25), facecolor="white")
ax = fig.add_axes([.062, .15, .34, .712])
ax.set_title("Field magnitude at y = 0", loc="left", weight="bold", pad=14)
im = ax.imshow(field.reshape(241, 241), origin="lower", extent=(-2.259375, 2.259375)*2,
               cmap="inferno", vmin=0, vmax=2, interpolation="nearest")
ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="white", lw=.9, alpha=.8))
ax.axvline(0, color="white", ls=(0, (3, 5)), lw=.9, alpha=.8)
ax.set(xlabel="x (µm)", ylabel="z (µm)", xticks=range(-2, 3), yticks=range(-2, 3))
bar = fig.colorbar(im, cax=fig.add_axes([.415, .15, .013, .712]), ticks=[0,.5,1,1.5,2])
bar.ax.set_title("|E|/E₀", fontsize=10, pad=10)
p = fig.add_axes([.555, .15, .418, .712])
p.set_title("Along the field axis at x = 0", loc="left", weight="bold", pad=14)
p.axvspan(-1, 1, color="#e9f3f6")
p.text(0, .81, "Inside sphere", ha="center", color="#33546e")
p.grid(axis="y", color="#c7d5df", alpha=.55)
for sign in (-1, 1):
    t = np.linspace(1, 2.25, 200)
    p.plot(sign*t, 1+t**-3, color="#124975", lw=2.2, label="Analytical" if sign == 1 else None)
p.plot([-1, 1], [.5, .5], color="#124975", lw=2.2)
p.scatter(z[axis][::4], field[axis][::4], s=19, facecolor="#e06b26", edgecolor="white",
          lw=.55, zorder=3, label="COMSOL")
p.set(xlabel="z (µm)", ylabel="|E| / E₀", ylim=(0, 2.15), xlim=(-2.25, 2.25),
      xticks=range(-2, 3), yticks=[0, .5, 1, 1.5, 2])
p.legend(frameon=False, loc="upper center", fontsize=10)
fig.savefig(sys.argv[2], dpi=180)
