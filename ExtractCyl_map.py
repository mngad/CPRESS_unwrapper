from odbAccess import openOdb
import math

odb_name = 'gavin-0p1stiffnessscaling7MPacart_editContact_basecontact.odb'
instance_name = 'GRAFTINSTANCE'       # change to suit
surface_name = 'GRAFTBONETOUCHING'    # node/element set or surface
step_name = 'Fem_Load'
frame_id = -1  # last frame

# two node labels that approximate the axis ends
axis_node_labels = (1867, 1391)  # <-- change to your chosen nodes
odb = openOdb(odb_name)
assembly = odb.rootAssembly
inst = assembly.instances[instance_name]

# ---- 1. Axis from two nodes ----
n1 = inst.getNodeFromLabel(axis_node_labels[0])
n2 = inst.getNodeFromLabel(axis_node_labels[1])

x1 = n1.coordinates
x2 = n2.coordinates

# axis vector
ax = [x2[0] - x1[0],
      x2[1] - x1[1],
      x2[2] - x1[2]]

ax_len_sq = ax[0]*ax[0] + ax[1]*ax[1] + ax[2]*ax[2]
ax_len    = math.sqrt(ax_len_sq)

axis = [ax[0]/ax_len,
        ax[1]/ax_len,
        ax[2]/ax_len]

# origin on axis (midpoint)
origin = [(x1[0] + x2[0]) / 2.0,
          (x1[1] + x2[1]) / 2.0,
          (x1[2] + x2[2]) / 2.0]

# ---- 2. Build e1, e2 perpendicular to axis ----
tmp = [1.0, 0.0, 0.0]
# dot(axis, tmp)
dot = axis[0]*tmp[0] + axis[1]*tmp[1] + axis[2]*tmp[2]
if abs(dot) > 0.9:    # too parallel, pick another
    tmp = [0.0, 1.0, 0.0]

# e1 = tmp x axis
e1 = [ tmp[1]*axis[2] - tmp[2]*axis[1],
       tmp[2]*axis[0] - tmp[0]*axis[2],
       tmp[0]*axis[1] - tmp[1]*axis[0] ]

e1_len_sq = e1[0]*e1[0] + e1[1]*e1[1] + e1[2]*e1[2]
e1_len    = math.sqrt(e1_len_sq)

e1 = [e1[0]/e1_len,
      e1[1]/e1_len,
      e1[2]/e1_len]

# e2 = axis x e1
e2 = [ axis[1]*e1[2] - axis[2]*e1[1],
       axis[2]*e1[0] - axis[0]*e1[2],
       axis[0]*e1[1] - axis[1]*e1[0] ]

# ---- 3. Later, inside your loop over nodes ----
step = odb.steps[step_name] 
frame = step.frames[frame_id] 
cp_field = frame.fieldOutputs['CPRESS'] 
all_vals = cp_field.values 
cp_vals = [] 
for v in all_vals: 
    if v.instance == inst: # restrict to your orphan mesh instance 
        cp_vals.append(v)

# try instance-level first, then assembly-level




data_tmp = []
Rsum = 0.0
Rmin = 1.0e30
Rmax = -1.0e30
count = 0

for val in cp_vals:
    node = inst.getNodeFromLabel(val.nodeLabel)
    X = node.coordinates

    # r = X - origin
    r = [X[0] - origin[0],
         X[1] - origin[1],
         X[2] - origin[2]]

    # axial coordinate z = r . axis
    z = r[0]*axis[0] + r[1]*axis[1] + r[2]*axis[2]

    # r_perp = r - z*axis
    z_comp = [z*axis[0], z*axis[1], z*axis[2]]
    r_perp = [r[0] - z_comp[0],
              r[1] - z_comp[1],
              r[2] - z_comp[2]]

    # xp = r_perp . e1, yp = r_perp . e2
    xp = r_perp[0]*e1[0] + r_perp[1]*e1[1] + r_perp[2]*e1[2]
    yp = r_perp[0]*e2[0] + r_perp[1]*e2[1] + r_perp[2]*e2[2]

    Rloc_sq = xp*xp + yp*yp
    Rloc    = math.sqrt(Rloc_sq)

    # angle
    theta = math.atan2(yp, xp)
    theta_shift = - math.pi / 3.0
    theta += theta_shift

    # wrap to [0, 2pi)
    while theta < 0.0:
        theta += 2.0*math.pi
    while theta >= 2.0*math.pi:
        theta -= 2.0*math.pi

    cp = val.data

    data_tmp.append((theta, z, cp, Rloc))

    # track radius stats
    Rsum += Rloc
    if Rloc < Rmin: Rmin = Rloc
    if Rloc > Rmax: Rmax = Rloc
    count += 1

odb.close()

Rmean = Rsum / float(count)
print('Rmin =', Rmin, 'Rmax =', Rmax, 'Rmean =', Rmean)

data = []
for (theta, z, cp, Rloc) in data_tmp:
    # OPTION 1: just use theta (units: radians)
    # s = theta

    # OPTION 2: use a constant mean radius (units: length)
    s = theta * Rmean

    data.append((s, z, cp))

# ---- 4. Write CSV (no f-strings) ----
out_name = 'unwrap_contact.csv'
f = open(out_name, 'w')
f.write('s,z,CPRESS\n')
for s, z, cp in data:
    f.write('{},{},{}\n'.format(s, z, cp))
f.close()