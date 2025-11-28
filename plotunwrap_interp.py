import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import griddata

data = np.loadtxt(r'C:\Users\mengda\Downloads\unwrap_contact.csv', delimiter=',', skiprows=1)
s = data[:, 0]
z = data[:, 1]
cp = data[:, 2]

# --- choose levels to match Abaqus scale ---
# If you know the min/max from Abaqus, hard-code them here:
vmin = cp.min()
vmax = cp.max()
n_levels = 256  # number of bands (similar to Abaqus default)
levels = np.linspace(vmin, vmax, n_levels)

plt.figure(figsize=(6, 4))

# 'jet' or 'rainbow' looks very similar to typical Abaqus contours
tcf = plt.tricontourf(s, z, cp,
                      levels=levels,
                      cmap='jet',   # try 'rainbow' if you prefer
                      )

# Optional: add contour lines like Abaqus
#plt.tricontour(s, z, cp, levels=levels, colors='k', linewidths=0.3)

plt.xlabel('s (unwrapped circumferential distance)')
plt.ylabel('z (axial coordinate)')
plt.title('Unwrapped contact pressure map')

cbar = plt.colorbar(tcf)
cbar.set_label('Contact pressure')

plt.tight_layout()
plt.show()