"""AR-01 Service Rifle - from-scratch hard-surface build (headless).
blender -b --factory-startup --python gen_human_ar01.py -- "<ABS out dir>"
Contract points (Blender: x, -z_rbx, y_rbx): primary grip (0,-0.12,-0.16) support (0,0.50,-0.08)
magazine (0,0.38,-0.21) muzzle tip ~(0,1.66,0.01) stock butt ~y-0.69.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from human_arsenal_lib import *

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
sc = setup_scene()
coll = bpy.data.collections.new('AR01')
sc.collection.children.link(coll)
B = 0.006
parts = []


def add(o):
    parts.append(o)
    return o


# ---- receiver (upper + lower in one profile), tapered slightly toward the front
add(slab('Receiver', [(-0.30, -0.05), (-0.30, 0.10), (-0.22, 0.14), (0.50, 0.14), (0.57, 0.09), (0.57, -0.08),
                      (0.50, -0.12), (0.26, -0.13), (0.20, -0.09), (-0.22, -0.10)],
         -0.062, 0.062, 'graphite', coll, -0.062, 0.058, bevel=B))
# magwell housing
add(slab('Magwell', [(0.28, -0.12), (0.52, -0.12), (0.53, -0.21), (0.27, -0.21)], -0.058, 0.058, 'navy', coll, bevel=B))
# ceramic armour panels on receiver sides (angular, layered)
for s, nm in ((1, 'PanelR'), (-1, 'PanelL')):
    xa, xb = (0.062, 0.074) if s > 0 else (-0.074, -0.062)
    add(slab(nm, [(-0.16, -0.06), (-0.16, 0.08), (-0.08, 0.115), (0.34, 0.115), (0.46, 0.04), (0.40, -0.07)],
             xa, xb, 'ceramic', coll, bevel=0.004))
# ejection port (right) + cyan status strip (left)
add(slab('EjectPort', [(0.12, -0.01), (0.12, 0.07), (0.32, 0.07), (0.32, -0.01)], 0.074, 0.079, 'polymer', coll))
add(slab('PortCover', [(0.14, 0.00), (0.14, 0.055), (0.20, 0.055), (0.20, 0.00)], 0.079, 0.084, 'steel', coll))
add(slab('StatusStrip', [(-0.05, 0.088), (-0.05, 0.1), (0.18, 0.1), (0.18, 0.088)], -0.079, -0.074, 'cyan', coll))
# gold marking bars (sparse)
add(slab('MarkR', [(-0.13, -0.04), (-0.13, -0.025), (-0.04, -0.025), (-0.04, -0.04)], 0.074, 0.078, 'gold', coll))
add(slab('MarkR2', [(-0.13, -0.015), (-0.13, 0.0), (-0.09, 0.0), (-0.09, -0.015)], 0.074, 0.078, 'gold', coll))

add(slab('UpperCover', [(-0.12, 0.14), (-0.06, 0.165), (0.42, 0.165), (0.52, 0.14)], -0.050, 0.050, 'navy', coll, bevel=0.004))
for k in range(4):
    zz = -0.14 - k * 0.04
    add(slab('GripRib%d' % k, [(-0.14 - (-zz-0.08)*0.35 + 0.02, zz), (-0.14 - (-zz-0.08)*0.35 + 0.02, zz-0.012), (-0.05 - (-zz-0.08)*0.35, zz-0.012), (-0.05 - (-zz-0.08)*0.35, zz)], -0.047, 0.047, 'graphite', coll))
# ---- top rail with teeth (profile zig-zag)
rp = [(-0.10, 0.14), (-0.10, 0.17)]
yy = -0.10
while yy < 1.06:
    rp += [(yy + 0.02, 0.17), (yy + 0.02, 0.185), (yy + 0.06, 0.185), (yy + 0.06, 0.17)]
    yy += 0.11
rp += [(1.12, 0.17), (1.12, 0.14)]
add(slab('Rail', rp, -0.034, 0.034, 'graphite', coll))

# ---- handguard: tapered, chamfered front, navy shell
add(slab('Handguard', [(0.55, -0.095), (0.55, 0.10), (1.10, 0.10), (1.17, 0.065), (1.17, -0.07), (1.08, -0.095)],
         -0.066, 0.066, 'navy', coll, -0.050, 0.050, bevel=B))
for s, nm in ((1, 'HGPanelR'), (-1, 'HGPanelL')):
    xa, xb = (0.058, 0.068) if s > 0 else (-0.068, -0.058)
    # side plates follow handguard taper (keep proud of it)
    add(slab(nm, [(0.66, -0.06), (0.66, 0.06), (0.94, 0.075), (1.04, 0.01), (0.98, -0.06)],
             xa, xb, 'ceramic', coll, xa - 0.0 if s > 0 else -0.058, xb - 0.010 if s > 0 else -0.048, bevel=0.003))
    # vent slots (dark, proud)
    for k in range(3):
        y = 0.72 + k * 0.1
        xa2, xb2 = (0.063, 0.071) if s > 0 else (-0.071, -0.063)
        add(slab(nm + 'V%d' % k, [(y, -0.035), (y, 0.02), (y + 0.045, 0.02), (y + 0.045, -0.035)], xa2, xb2, 'polymer', coll))
# hand-stop / underlug
add(slab('Underlug', [(0.60, -0.095), (0.60, -0.125), (0.96, -0.125), (1.02, -0.095)], -0.026, 0.026, 'graphite', coll, bevel=0.004))
# cyan ring accent on handguard
add(slab('HGAccent', [(0.57, 0.03), (0.57, 0.045), (0.64, 0.045), (0.64, 0.03)], 0.066, 0.070, 'cyan', coll))

# ---- gas block / front sight, barrel (8-sided), muzzle device
add(slab('GasBlock', [(1.15, 0.07), (1.15, 0.12), (1.22, 0.12), (1.26, 0.07)], -0.022, 0.022, 'steel', coll, bevel=0.003))
add(slab('FrontSightPost', [(1.17, 0.12), (1.17, 0.19), (1.20, 0.19), (1.20, 0.12)], -0.009, 0.009, 'graphite', coll))
add(tube('Barrel', 1.16, 1.52, 0.030, 0.030, 'steel', coll, z=0.0))
add(tube('Shroud', 1.17, 1.36, 0.040, 0.040, 'navy', coll, z=0.0))
add(tube('MuzzleCollarA', 1.46, 1.54, 0.040, 0.040, 'graphite', coll))
add(tube('MuzzleNeck', 1.54, 1.58, 0.028, 0.028, 'steel', coll))
add(tube('MuzzleBrake', 1.58, 1.66, 0.044, 0.036, 'graphite', coll))

# ---- pistol grip (raked), trigger guard, trigger
add(slab('Grip', [(-0.15, -0.08), (-0.05, -0.08), (-0.14, -0.34), (-0.25, -0.32)], -0.044, 0.044, 'polymer', coll,
         -0.040, 0.040, bevel=0.005))
add(slab('GripCap', [(-0.255, -0.335), (-0.135, -0.345), (-0.14, -0.365), (-0.26, -0.355)], -0.040, 0.040, 'graphite', coll))
add(slab('TriggerGuard', [(0.00, -0.10), (0.24, -0.10), (0.24, -0.19), (0.21, -0.19), (0.19, -0.14), (0.0, -0.14)],
         -0.012, 0.012, 'graphite', coll))
add(slab('Trigger', [(0.07, -0.10), (0.095, -0.10), (0.085, -0.16), (0.065, -0.155)], -0.007, 0.007, 'steel', coll))

# ---- skeletal stock w/ negative space
add(slab('StockUpper', [(-0.28, 0.11), (-0.28, 0.04), (-0.64, 0.005), (-0.66, 0.09), (-0.56, 0.115)], -0.034, 0.034, 'graphite', coll,
         -0.026, 0.026, bevel=0.004))
add(slab('StockLower', [(-0.28, -0.045), (-0.28, -0.11), (-0.62, -0.175), (-0.64, -0.10), (-0.60, -0.075)], -0.030, 0.030, 'graphite', coll,
         -0.027, 0.027, bevel=0.004))
add(slab('StockButt', [(-0.62, 0.105), (-0.62, -0.18), (-0.70, -0.165), (-0.70, 0.095)], -0.047, 0.047, 'navy', coll,
         -0.045, 0.045, bevel=0.005))
add(slab('ButtPad', [(-0.695, 0.09), (-0.695, -0.16), (-0.72, -0.15), (-0.72, 0.08)], -0.043, 0.043, 'polymer', coll))
add(slab('CheekRiser', [(-0.34, 0.11), (-0.34, 0.135), (-0.58, 0.135), (-0.60, 0.11)], -0.030, 0.030, 'ceramic', coll, bevel=0.003))

# ---- charging handle (right), optic
add(slab('ChargeHandle', [(-0.12, 0.10), (-0.12, 0.125), (-0.04, 0.125), (-0.04, 0.10)], 0.062, 0.095, 'steel', coll))
add(slab('OpticMount', [(0.14, 0.17), (0.14, 0.21), (0.46, 0.21), (0.46, 0.17)], -0.032, 0.032, 'graphite', coll, bevel=0.003))
add(slab('OpticBody', [(0.18, 0.21), (0.18, 0.285), (0.23, 0.32), (0.42, 0.32), (0.48, 0.285), (0.48, 0.21)],
         -0.043, 0.043, 'graphite', coll, -0.040, 0.040, bevel=0.005))
add(slab('OpticHood', [(0.20, 0.32), (0.20, 0.34), (0.44, 0.34), (0.44, 0.32)], -0.030, 0.030, 'navy', coll))
add(slab('LensFront', [(0.48, 0.225), (0.48, 0.285), (0.488, 0.285), (0.488, 0.225)], -0.030, 0.030, 'cyan', coll))
add(slab('LensRear', [(0.172, 0.225), (0.172, 0.285), (0.18, 0.285), (0.18, 0.225)], -0.026, 0.026, 'cyan', coll))

# ---- magazine (SEPARATE object -> CosmeticMagazine)
mag = []
mag.append(slab('MagBody', [(0.31, -0.06), (0.47, -0.06), (0.52, -0.30), (0.54, -0.46), (0.37, -0.48), (0.35, -0.30)], -0.048, 0.048, 'graphite', coll, bevel=0.004))
mag.append(slab('MagBase', [(0.365, -0.475), (0.545, -0.455), (0.55, -0.50), (0.37, -0.52)], -0.052, 0.052, 'navy', coll, bevel=0.004))
for k in range(5):
    z = -0.12 - k * 0.06
    off = (z + 0.06) * (-0.03 / 0.32) * -1  # slight forward drift to match body lean
    mag.append(slab('MagRib%d' % k, [(0.33 + (-z - 0.06) * 0.14, z), (0.33 + (-z - 0.06) * 0.14, z - 0.018),
                                    (0.465 + (-z - 0.06) * 0.14, z - 0.018), (0.465 + (-z - 0.06) * 0.14, z)], -0.051, 0.051, 'polymer', coll))
mag.append(slab('MagMark', [(0.43, -0.40), (0.43, -0.39), (0.50, -0.39), (0.50, -0.40)], 0.048, 0.052, 'gold', coll))

all_objs = parts + mag
for o in mag:
    o.name = 'MAG_' + o.name
# empties for contract points
for nm, loc in (('Grip_Primary', (0, -0.12, -0.16)), ('Grip_Secondary', (0, 0.50, -0.08)), ('Magazine_Grip', (0, 0.38, -0.21)),
                ('Muzzle_Attachment', (0, 1.66, 0.01)), ('Ejection_Effect_Attachment', (0.08, 0.22, 0.04)), ('Weapon_Root', (0, 0, 0))):
    e = bpy.data.objects.new(nm, None)
    e.empty_display_size = 0.04
    coll.objects.link(e)
    e.location = loc

rep = {'tris_body': tri_count(parts), 'tris_mag': tri_count(mag), 'objects': len(all_objs)}
rep['tris_total'] = rep['tris_body'] + rep['tris_mag']
bb_min = [1e9] * 3
bb_max = [-1e9] * 3
for o in all_objs:
    for c in o.bound_box:
        for i in range(3):
            bb_min[i] = min(bb_min[i], c[i])
            bb_max[i] = max(bb_max[i], c[i])
rep['bbox_min'] = [round(v, 3) for v in bb_min]
rep['bbox_max'] = [round(v, 3) for v in bb_max]
json.dump(rep, open(os.path.join(out, 'ar01_report.json'), 'w'), indent=1)
print('REPORT', rep)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'ar01_v1.blend'), copy=True)

if os.environ.get('GF_REVIEW', '1') == '1':
    render_view(sc, os.path.join(out, 'ar01_side.png'), (4, 0.48, 0.05), ortho=2.9)
    render_view(sc, os.path.join(out, 'ar01_34front.png'), (1.9, 2.6, 0.9), target=(0, 0.45, 0.0), lens=55)
    render_view(sc, os.path.join(out, 'ar01_34rear.png'), (-1.9, -1.9, 0.8), target=(0, 0.45, 0.0), lens=55)
