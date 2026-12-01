"""Builders for P01, SMG03, SG04, MR07, GL22, LMG12, RL09 (Blender: +Y fwd, +Z up, origin = Roblox Grip)."""
import math
from human_arsenal_lib import *

B = 0.005


def p01(c):
    body, mag = [], []
    body.append(slab('Slide', [(-0.14, 0.0), (-0.14, 0.095), (-0.08, 0.115), (0.30, 0.115), (0.37, 0.09), (0.37, 0.0)], -0.040, 0.040, 'graphite', c, -0.034, 0.034, bevel=B))
    body.append(slab('SlidePanelR', [(-0.05, 0.02), (-0.05, 0.09), (0.26, 0.09), (0.31, 0.04), (0.26, 0.02)], 0.034, 0.043, 'ceramic', c, bevel=0.003))
    body.append(slab('SlidePanelL', [(-0.05, 0.02), (-0.05, 0.09), (0.26, 0.09), (0.31, 0.04), (0.26, 0.02)], -0.043, -0.034, 'ceramic', c, bevel=0.003))
    for k in range(4):
        y = -0.125 + k * 0.03
        body.append(slab('Serr%d' % k, [(y, 0.02), (y, 0.09), (y + 0.012, 0.09), (y + 0.012, 0.02)], -0.0415, 0.0415, 'polymer', c))
    body.append(slab('Frame', [(-0.13, -0.05), (-0.13, 0.0), (0.32, 0.0), (0.32, -0.03), (0.22, -0.05)], -0.036, 0.036, 'navy', c, bevel=B))
    body.append(slab('Grip', [(-0.11, -0.04), (0.0, -0.04), (-0.0325, -0.17), (-0.1479, -0.17)], -0.034, 0.034, 'polymer', c, bevel=B))
    body.append(slab('BackStrap', [(-0.165, -0.04), (-0.12, -0.04), (-0.16, -0.17), (-0.17, -0.17)], -0.036, 0.036, 'graphite', c))
    body.append(slab('TriggerGuard', [(0.0, -0.05), (0.18, -0.05), (0.18, -0.10), (0.15, -0.10), (0.12, -0.075), (0.0, -0.075)], -0.011, 0.011, 'graphite', c))
    body.append(slab('Trigger', [(0.06, -0.05), (0.08, -0.05), (0.075, -0.09), (0.058, -0.085)], -0.006, 0.006, 'steel', c))
    body.append(slab('RearSight', [(-0.13, 0.115), (-0.13, 0.14), (-0.09, 0.14), (-0.09, 0.115)], -0.024, 0.024, 'graphite', c))
    body.append(slab('FrontSight', [(0.31, 0.115), (0.31, 0.135), (0.34, 0.135), (0.34, 0.115)], -0.010, 0.010, 'graphite', c))
    body.append(slab('Muzzle', [(0.37, 0.03), (0.37, 0.075), (0.405, 0.075), (0.405, 0.03)], -0.022, 0.022, 'steel', c))
    body.append(slab('StatusStrip', [(0.02, -0.03), (0.02, -0.015), (0.2, -0.015), (0.2, -0.03)], 0.036, 0.040, 'cyan', c))
    body.append(slab('MarkGold', [(-0.08, 0.05), (-0.08, 0.062), (-0.02, 0.062), (-0.02, 0.05)], 0.043, 0.046, 'gold', c))
    mag.append(slab('MagBody', [(-0.1479, -0.17), (-0.0325, -0.17), (-0.06, -0.28), (-0.18, -0.28)], -0.037, 0.037, 'graphite', c, bevel=0.004))
    mag.append(slab('MagBase', [(-0.185, -0.28), (-0.055, -0.28), (-0.055, -0.31), (-0.19, -0.31)], -0.040, 0.040, 'navy', c, bevel=0.003))
    markers(c, (0, -0.08, -0.14), (0, 0, 0), (0, -0.08, -0.22), (0, 0.405, 0.05), (0.04, 0.10, 0.08))
    return body, mag


def smg03(c):
    body, mag = [], []
    body.append(slab('Receiver', [(-0.28, -0.04), (-0.28, 0.09), (-0.20, 0.115), (0.40, 0.115), (0.46, 0.075), (0.46, -0.08), (0.34, -0.095), (0.30, -0.06), (-0.20, -0.06)], -0.054, 0.054, 'graphite', c, -0.054, 0.048, bevel=B))
    for s in (1, -1):
        xa, xb = (0.054, 0.064) if s > 0 else (-0.064, -0.054)
        body.append(slab('Panel%s' % ('R' if s > 0 else 'L'), [(-0.12, -0.04), (-0.12, 0.075), (0.28, 0.095), (0.38, 0.0), (0.32, -0.04)], xa, xb, 'ceramic', c, bevel=0.003))
    body.append(slab('EjectPort', [(0.06, 0.0), (0.06, 0.07), (0.22, 0.07), (0.22, 0.0)], 0.064, 0.068, 'polymer', c))
    body.append(slab('Shroud', [(0.44, -0.08), (0.44, 0.085), (0.68, 0.085), (0.76, 0.04), (0.76, -0.05), (0.66, -0.08)], -0.055, 0.055, 'navy', c, -0.045, 0.045, bevel=B))
    for k in range(4):
        y = 0.50 + k * 0.055
        for s in (1, -1):
            xa, xb = (0.046, 0.054) if s > 0 else (-0.054, -0.046)
            body.append(slab('Vent%d%s' % (k, s), [(y, -0.04), (y, 0.05), (y + 0.028, 0.05), (y + 0.028, -0.04)], xa, xb, 'polymer', c))
    body.append(tube('Barrel', 0.74, 0.86, 0.022, 0.022, 'steel', c))
    body.append(tube('Brake', 0.86, 0.93, 0.034, 0.030, 'graphite', c))
    body.append(rail(c, -0.12, 0.62, 0.115, hw=0.028, pitch=0.10))
    body.append(slab('OpticMount', [(0.02, 0.145), (0.02, 0.17), (0.20, 0.17), (0.20, 0.145)], -0.026, 0.026, 'graphite', c))
    body.append(slab('Optic', [(0.03, 0.17), (0.03, 0.23), (0.07, 0.26), (0.17, 0.26), (0.21, 0.23), (0.21, 0.17)], -0.034, 0.034, 'graphite', c, bevel=0.004))
    body.append(slab('LensF', [(0.21, 0.175), (0.21, 0.23), (0.217, 0.23), (0.217, 0.175)], -0.024, 0.024, 'cyan', c))
    body.append(slab('Grip', [(-0.07, -0.06), (0.02, -0.06), (-0.05, -0.28), (-0.15, -0.27)], -0.040, 0.040, 'polymer', c, bevel=B))
    for k in range(3):
        z = -0.12 - k * 0.04
        o = (-z - 0.06) * 0.4
        body.append(slab('GripRib%d' % k, [(-0.075 - o, z), (-0.075 - o, z - 0.012), (-0.02 - o, z - 0.012), (-0.02 - o, z)], -0.043, 0.043, 'graphite', c))
    body.append(slab('TriggerGuard', [(0.03, -0.075), (0.18, -0.075), (0.18, -0.15), (0.155, -0.15), (0.14, -0.105), (0.03, -0.105)], -0.011, 0.011, 'graphite', c))
    body.append(slab('FoldStock', [(-0.28, 0.08), (-0.28, -0.03), (-0.46, -0.045), (-0.47, 0.07)], -0.026, 0.026, 'graphite', c, bevel=0.004))
    body.append(slab('StockPad', [(-0.465, 0.07), (-0.465, -0.045), (-0.50, -0.04), (-0.50, 0.065)], -0.040, 0.040, 'navy', c, bevel=0.003))
    body.append(slab('StatusStrip', [(0.0, 0.1), (0.0, 0.112), (0.2, 0.112), (0.2, 0.1)], -0.060, -0.054, 'cyan', c))
    body.append(slab('MarkGold', [(-0.09, -0.03), (-0.09, -0.018), (-0.03, -0.018), (-0.03, -0.03)], 0.064, 0.067, 'gold', c))
    mag.append(slab('MagBody', [(0.20, -0.06), (0.33, -0.06), (0.355, -0.44), (0.225, -0.44)], -0.040, 0.040, 'graphite', c, bevel=0.004))
    mag.append(slab('MagBase', [(0.22, -0.44), (0.36, -0.44), (0.362, -0.47), (0.222, -0.47)], -0.044, 0.044, 'navy', c, bevel=0.003))
    mag += ribs(c, 5, -0.12, 0.06, 0.205, 0.33, 0.065, 0.043)
    markers(c, (0, -0.05, -0.14), (0, 0.35, -0.10), (0, 0.28, -0.24), (0, 0.93, 0.0), (0.06, 0.12, 0.05))
    return body, mag


def lmg12(c):
    body, mag = [], []
    body.append(slab('Receiver', [(-0.30, -0.10), (-0.30, 0.12), (-0.20, 0.17), (0.60, 0.17), (0.68, 0.12), (0.68, -0.12), (0.56, -0.16), (0.04, -0.16), (-0.04, -0.11)], -0.098, 0.098, 'graphite', c, -0.098, 0.088, bevel=0.007))
    body.append(slab('FeedCover', [(-0.08, 0.17), (-0.04, 0.215), (0.44, 0.215), (0.52, 0.17)], -0.080, 0.080, 'navy', c, bevel=0.005))
    for s in (1, -1):
        xa, xb = (0.098, 0.112) if s > 0 else (-0.112, -0.098)
        body.append(slab('Panel%s' % ('R' if s > 0 else 'L'), [(-0.16, -0.08), (-0.16, 0.10), (-0.06, 0.145), (0.46, 0.145), (0.60, 0.04), (0.50, -0.09)], xa, xb, 'ceramic', c, bevel=0.004))
    body.append(slab('FeedTrayL', [(0.0, -0.10), (0.0, 0.05), (0.40, 0.05), (0.40, -0.10)], -0.162, -0.098, 'navy', c, bevel=0.004))
    for k in range(6):
        y = 0.03 + k * 0.06
        body.append(slab('Round%d' % k, [(y, -0.02), (y, 0.04), (y + 0.034, 0.04), (y + 0.034, -0.02)], -0.17, -0.162, 'gold', c))
    body.append(slab('Shroud', [(0.66, -0.12), (0.66, 0.12), (1.30, 0.12), (1.40, 0.075), (1.40, -0.085), (1.30, -0.12)], -0.100, 0.100, 'navy', c, -0.080, 0.080, bevel=0.006))
    for k in range(7):
        y = 0.74 + k * 0.08
        for s in (1, -1):
            xa, xb = (0.08, 0.094) if s > 0 else (-0.094, -0.08)
            body.append(slab('Vent%d%s' % (k, s), [(y, -0.06), (y, 0.07), (y + 0.04, 0.07), (y + 0.04, -0.06)], xa, xb, 'polymer', c))
    body.append(slab('HeatShield', [(0.70, 0.12), (0.70, 0.15), (1.28, 0.15), (1.28, 0.12)], -0.060, 0.060, 'steel', c, bevel=0.003))
    body.append(tube('Barrel', 1.38, 1.62, 0.040, 0.040, 'steel', c))
    body.append(tube('SuppressorBody', 1.58, 2.10, 0.066, 0.066, 'graphite', c))
    body.append(tube('SuppRing1', 1.62, 1.66, 0.072, 0.072, 'navy', c))
    body.append(tube('SuppRing2', 1.78, 1.82, 0.072, 0.072, 'navy', c))
    body.append(tube('SuppRing3', 1.94, 1.98, 0.072, 0.072, 'navy', c))
    body.append(tube('SuppTip', 2.10, 2.18, 0.066, 0.048, 'graphite', c))
    body.append(rail(c, -0.12, 0.64, 0.215, hw=0.04, pitch=0.12))
    body.append(slab('OpticMount', [(0.12, 0.245), (0.12, 0.27), (0.40, 0.27), (0.40, 0.245)], -0.034, 0.034, 'graphite', c))
    body.append(slab('Optic', [(0.14, 0.27), (0.14, 0.34), (0.19, 0.37), (0.36, 0.37), (0.41, 0.34), (0.41, 0.27)], -0.044, 0.044, 'graphite', c, bevel=0.004))
    body.append(slab('LensF', [(0.41, 0.282), (0.41, 0.34), (0.418, 0.34), (0.418, 0.282)], -0.030, 0.030, 'cyan', c))
    body.append(slab('Grip', [(-0.09, -0.15), (0.01, -0.15), (-0.06, -0.40), (-0.17, -0.39)], -0.046, 0.046, 'polymer', c, bevel=B))
    body.append(slab('TriggerGuard', [(0.04, -0.16), (0.26, -0.16), (0.26, -0.23), (0.23, -0.23), (0.21, -0.19), (0.04, -0.19)], -0.012, 0.012, 'graphite', c))
    body.append(slab('Bipod', [(0.92, -0.12), (0.92, -0.17), (1.20, -0.20), (1.22, -0.12)], -0.040, 0.040, 'graphite', c, bevel=0.003))
    body.append(slab('CarryHandle', [(0.50, 0.215), (0.50, 0.26), (0.62, 0.26), (0.64, 0.215)], -0.020, 0.020, 'steel', c))
    body.append(slab('Stock', [(-0.30, 0.12), (-0.30, -0.13), (-0.66, -0.17), (-0.70, -0.14), (-0.70, 0.11), (-0.58, 0.14)], -0.055, 0.055, 'graphite', c, -0.050, 0.050, bevel=0.005))
    body.append(slab('StockCut', [(-0.40, 0.02), (-0.40, -0.06), (-0.60, -0.08), (-0.60, 0.01)], 0.050, 0.056, 'polymer', c))
    body.append(slab('StockCutL', [(-0.40, 0.02), (-0.40, -0.06), (-0.60, -0.08), (-0.60, 0.01)], -0.056, -0.050, 'polymer', c))
    body.append(slab('StockPad', [(-0.70, 0.105), (-0.70, -0.135), (-0.735, -0.125), (-0.735, 0.095)], -0.050, 0.050, 'navy', c))
    body.append(slab('StatusStrip', [(-0.10, 0.145), (-0.10, 0.158), (0.20, 0.158), (0.20, 0.145)], -0.060, 0.060, 'cyan', c))
    body.append(slab('MarkGold', [(-0.14, -0.07), (-0.14, -0.05), (-0.04, -0.05), (-0.04, -0.07)], 0.112, 0.116, 'gold', c))
    mag.append(slab('MagBox', [(0.04, -0.16), (0.36, -0.16), (0.36, -0.44), (0.04, -0.44)], -0.108, 0.108, 'navy', c, bevel=0.006))
    mag.append(slab('MagBase', [(0.04, -0.44), (0.36, -0.44), (0.36, -0.47), (0.04, -0.47)], -0.112, 0.112, 'graphite', c, bevel=0.004))
    mag.append(slab('MagMark', [(0.10, -0.30), (0.10, -0.28), (0.30, -0.28), (0.30, -0.30)], 0.108, 0.112, 'gold', c))
    mag += ribs(c, 4, -0.2, 0.06, 0.06, 0.34, 0.0, 0.110)
    markers(c, (0, -0.05, -0.18), (0, 0.60, -0.14), (0, 0.15, -0.28), (0, 2.18, 0.0), (0.10, 0.20, 0.05))
    return body, mag


def sg04(c):
    body = []
    body.append(slab('Receiver', [(-0.25, -0.08), (-0.25, 0.10), (-0.17, 0.13), (0.38, 0.13), (0.45, 0.09), (0.45, -0.09), (0.36, -0.12), (-0.18, -0.12)], -0.078, 0.078, 'graphite', c, -0.078, 0.070, bevel=0.006))
    for s in (1, -1):
        xa, xb = (0.078, 0.090) if s > 0 else (-0.090, -0.078)
        body.append(slab('Panel%s' % ('R' if s > 0 else 'L'), [(-0.14, -0.07), (-0.14, 0.08), (-0.06, 0.11), (0.28, 0.11), (0.38, 0.03), (0.30, -0.07)], xa, xb, 'ceramic', c, bevel=0.004))
    body.append(slab('EjectPort', [(0.08, 0.0), (0.08, 0.075), (0.30, 0.075), (0.30, 0.0)], 0.090, 0.095, 'polymer', c))
    for k in range(4):
        y = -0.12 + k * 0.07
        body.append(slab('Shell%d' % k, [(y, -0.05), (y, 0.0), (y + 0.045, 0.0), (y + 0.045, -0.05)], -0.100, -0.090, 'gold', c))
    body.append(tube('Barrel', 0.44, 1.06, 0.048, 0.048, 'steel', c, z=0.035))
    body.append(tube('MagTube', 0.44, 1.02, 0.036, 0.036, 'navy', c, z=-0.035))
    body.append(slab('BarrelClamp', [(0.62, -0.075), (0.62, 0.085), (0.70, 0.085), (0.70, -0.075)], -0.060, 0.060, 'graphite', c, bevel=0.004))
    body.append(slab('BarrelClamp2', [(0.90, -0.075), (0.90, 0.085), (0.98, 0.085), (0.98, -0.075)], -0.060, 0.060, 'graphite', c, bevel=0.004))
    body.append(slab('Forend', [(0.42, -0.105), (0.42, 0.0), (0.84, 0.0), (0.84, -0.105)], -0.056, 0.056, 'navy', c, -0.056, 0.050, bevel=0.005))
    for k in range(5):
        y = 0.50 + k * 0.07
        body.append(slab('ForendRib%d' % k, [(y, -0.10), (y, 0.0), (y + 0.03, 0.0), (y + 0.03, -0.10)], -0.060, 0.060, 'polymer', c))
    body.append(tube('MuzzleDevice', 1.04, 1.20, 0.080, 0.085, 'graphite', c, z=0.035, seg=6))
    body.append(tube('MuzzleCollar', 1.0, 1.06, 0.060, 0.060, 'steel', c, z=0.035))
    body.append(rail(c, -0.10, 0.60, 0.13, hw=0.030, pitch=0.11))
    body.append(slab('GhostSight', [(0.62, 0.13), (0.62, 0.175), (0.68, 0.175), (0.68, 0.13)], -0.022, 0.022, 'graphite', c))
    body.append(slab('FrontPost', [(1.0, 0.08), (1.0, 0.145), (1.03, 0.145), (1.03, 0.08)], -0.008, 0.008, 'graphite', c))
    body.append(slab('Grip', [(-0.19, -0.09), (-0.07, -0.09), (-0.14, -0.33), (-0.26, -0.31)], -0.046, 0.046, 'polymer', c, bevel=B))
    body.append(slab('TriggerGuard', [(0.0, -0.12), (0.22, -0.12), (0.22, -0.20), (0.19, -0.20), (0.17, -0.16), (0.0, -0.16)], -0.012, 0.012, 'graphite', c))
    body.append(slab('Stock', [(-0.25, 0.115), (-0.25, -0.10), (-0.50, -0.15), (-0.64, -0.17), (-0.66, 0.09), (-0.52, 0.12)], -0.045, 0.045, 'graphite', c, -0.040, 0.040, bevel=0.005))
    body.append(slab('StockWinR', [(-0.34, 0.03), (-0.34, -0.06), (-0.58, -0.10), (-0.58, 0.0)], 0.045, 0.050, 'polymer', c))
    body.append(slab('StockWinL', [(-0.34, 0.03), (-0.34, -0.06), (-0.58, -0.10), (-0.58, 0.0)], -0.050, -0.045, 'polymer', c))
    body.append(slab('StockPad', [(-0.655, 0.085), (-0.655, -0.165), (-0.69, -0.155), (-0.69, 0.075)], -0.044, 0.044, 'polymer', c))
    body.append(slab('StatusStrip', [(-0.05, 0.10), (-0.05, 0.113), (0.2, 0.113), (0.2, 0.10)], -0.092, -0.088, 'cyan', c))
    markers(c, (0, -0.12, -0.15), (0, 0.45, -0.06), (0, 0.10, -0.15), (0, 1.20, 0.035), (0.09, 0.18, 0.04))
    return body, []


def mr07(c):
    body, mag = [], []
    body.append(slab('Receiver', [(-0.30, -0.04), (-0.30, 0.08), (-0.22, 0.105), (0.52, 0.105), (0.58, 0.07), (0.58, -0.07), (0.40, -0.095), (0.24, -0.095), (0.18, -0.06), (-0.22, -0.07)], -0.046, 0.046, 'graphite', c, -0.046, 0.042, bevel=0.005))
    for s in (1, -1):
        xa, xb = (0.046, 0.056) if s > 0 else (-0.056, -0.046)
        body.append(slab('Panel%s' % ('R' if s > 0 else 'L'), [(-0.12, -0.04), (-0.12, 0.07), (-0.04, 0.09), (0.40, 0.09), (0.52, 0.02), (0.42, -0.05)], xa, xb, 'ceramic', c, bevel=0.003))
    body.append(slab('EjectPort', [(0.10, 0.0), (0.10, 0.065), (0.30, 0.065), (0.30, 0.0)], 0.056, 0.060, 'polymer', c))
    body.append(slab('BoltHandle', [(0.15, 0.04), (0.15, 0.06), (0.24, 0.06), (0.24, 0.04)], 0.056, 0.100, 'steel', c))
    body.append(tube('BoltKnob', 0.19, 0.22, 0.016, 0.016, 'graphite', c, x=0.104))
    body.append(slab('Handguard', [(0.56, -0.07), (0.56, 0.085), (1.16, 0.085), (1.26, 0.05), (1.26, -0.05), (1.14, -0.07)], -0.050, 0.050, 'navy', c, -0.040, 0.040, bevel=0.005))
    for k in range(5):
        y = 0.68 + k * 0.10
        for s in (1, -1):
            xa, xb = (0.04, 0.050) if s > 0 else (-0.050, -0.040)
            body.append(slab('Vent%d%s' % (k, s), [(y, -0.03), (y, 0.04), (y + 0.05, 0.04), (y + 0.05, -0.03)], xa, xb, 'polymer', c))
    body.append(tube('Barrel', 1.24, 1.72, 0.020, 0.020, 'steel', c))
    body.append(tube('BrakeBody', 1.66, 1.84, 0.034, 0.034, 'graphite', c))
    for k in range(3):
        body.append(tube('BrakeSlot%d' % k, 1.70 + k * 0.045, 1.722 + k * 0.045, 0.040, 0.040, 'steel', c))
    body.append(rail(c, 0.0, 0.62, 0.105, hw=0.026, pitch=0.12))
    body.append(tube('ScopeTube', 0.06, 0.52, 0.036, 0.036, 'graphite', c, z=0.19))
    body.append(tube('ScopeBell', 0.48, 0.64, 0.036, 0.054, 'graphite', c, z=0.19))
    body.append(tube('ScopeEye', -0.02, 0.08, 0.050, 0.038, 'graphite', c, z=0.19))
    body.append(tube('ScopeLens', 0.638, 0.645, 0.046, 0.046, 'cyan', c, z=0.19))
    body.append(slab('ScopeTurret', [(0.26, 0.225), (0.26, 0.26), (0.32, 0.26), (0.32, 0.225)], -0.020, 0.020, 'navy', c, bevel=0.003))
    body.append(slab('ScopeRing1', [(0.14, 0.105), (0.14, 0.19), (0.20, 0.19), (0.20, 0.105)], -0.028, 0.028, 'navy', c, bevel=0.003))
    body.append(slab('ScopeRing2', [(0.40, 0.105), (0.40, 0.19), (0.46, 0.19), (0.46, 0.105)], -0.028, 0.028, 'navy', c, bevel=0.003))
    body.append(slab('Grip', [(-0.10, -0.07), (0.0, -0.07), (-0.07, -0.30), (-0.17, -0.29)], -0.040, 0.040, 'polymer', c, bevel=B))
    body.append(slab('TriggerGuard', [(0.02, -0.08), (0.22, -0.08), (0.22, -0.16), (0.19, -0.16), (0.17, -0.12), (0.02, -0.12)], -0.010, 0.010, 'graphite', c))
    body.append(slab('StockMain', [(-0.30, 0.08), (-0.30, -0.05), (-0.56, -0.12), (-0.68, -0.15), (-0.70, 0.06), (-0.52, 0.09)], -0.036, 0.036, 'graphite', c, -0.032, 0.032, bevel=0.004))
    body.append(slab('StockWindow', [(-0.38, 0.015), (-0.38, -0.04), (-0.58, -0.08), (-0.58, 0.0)], 0.032, 0.038, 'polymer', c))
    body.append(slab('CheekRiser', [(-0.34, 0.08), (-0.34, 0.125), (-0.58, 0.125), (-0.60, 0.085)], -0.030, 0.030, 'ceramic', c, bevel=0.003))
    body.append(slab('StockPad', [(-0.695, 0.05), (-0.695, -0.145), (-0.73, -0.135), (-0.73, 0.045)], -0.038, 0.038, 'navy', c))
    body.append(slab('StatusStrip', [(-0.02, 0.085), (-0.02, 0.097), (0.18, 0.097), (0.18, 0.085)], -0.056, -0.046, 'cyan', c))
    body.append(slab('MarkGold', [(-0.12, -0.035), (-0.12, -0.022), (-0.04, -0.022), (-0.04, -0.035)], 0.056, 0.059, 'gold', c))
    mag.append(slab('MagBody', [(0.22, -0.07), (0.34, -0.07), (0.365, -0.30), (0.235, -0.30)], -0.036, 0.036, 'graphite', c, bevel=0.004))
    mag.append(slab('MagBase', [(0.232, -0.30), (0.368, -0.30), (0.372, -0.33), (0.236, -0.33)], -0.040, 0.040, 'navy', c, bevel=0.003))
    mag += ribs(c, 3, -0.12, 0.06, 0.225, 0.335, 0.11, 0.039)
    markers(c, (0, -0.08, -0.14), (0, 0.50, -0.06), (0, 0.28, -0.20), (0, 1.84, 0.01), (0.06, 0.20, 0.04))
    return body, mag


def gl22(c):
    body, mag = [], []
    body.append(slab('Receiver', [(-0.30, -0.08), (-0.30, 0.10), (-0.22, 0.125), (0.30, 0.125), (0.36, 0.08), (0.36, -0.10), (0.20, -0.125), (-0.20, -0.125)], -0.076, 0.076, 'graphite', c, -0.076, 0.070, bevel=0.006))
    for s in (1, -1):
        xa, xb = (0.076, 0.088) if s > 0 else (-0.088, -0.076)
        body.append(slab('Panel%s' % ('R' if s > 0 else 'L'), [(-0.18, -0.06), (-0.18, 0.08), (-0.10, 0.105), (0.12, 0.105), (0.22, 0.02), (0.12, -0.06)], xa, xb, 'ceramic', c, bevel=0.004))
    body.append(slab('Shroud', [(0.36, -0.10), (0.36, 0.10), (0.62, 0.10), (0.68, 0.06), (0.68, -0.07), (0.60, -0.10)], -0.085, 0.085, 'navy', c, -0.075, 0.075, bevel=0.006))
    body.append(tube('Barrel', 0.60, 1.40, 0.065, 0.065, 'steel', c, seg=10))
    body.append(tube('BarrelJacket', 0.68, 1.12, 0.080, 0.080, 'navy', c, seg=10))
    body.append(tube('MuzzleBell', 1.38, 1.52, 0.075, 0.095, 'graphite', c, seg=10))
    body.append(tube('MuzzleCollar', 1.30, 1.34, 0.080, 0.080, 'navy', c, seg=10))
    body.append(rail(c, -0.18, 0.60, 0.125, hw=0.030, pitch=0.12))
    body.append(slab('OpticMount', [(0.05, 0.155), (0.05, 0.18), (0.30, 0.18), (0.30, 0.155)], -0.026, 0.026, 'graphite', c))
    body.append(slab('Optic', [(0.06, 0.18), (0.06, 0.24), (0.10, 0.265), (0.26, 0.265), (0.30, 0.24), (0.30, 0.18)], -0.036, 0.036, 'graphite', c, bevel=0.004))
    body.append(slab('LensF', [(0.30, 0.19), (0.30, 0.24), (0.307, 0.24), (0.307, 0.19)], -0.026, 0.026, 'cyan', c))
    body.append(slab('Grip', [(-0.22, -0.10), (-0.10, -0.10), (-0.17, -0.34), (-0.29, -0.32)], -0.046, 0.046, 'polymer', c, bevel=B))
    body.append(slab('TriggerGuard', [(-0.04, -0.125), (0.14, -0.125), (0.14, -0.20), (0.11, -0.20), (0.09, -0.17), (-0.04, -0.17)], -0.012, 0.012, 'graphite', c))
    body.append(slab('Foregrip', [(0.42, -0.10), (0.52, -0.10), (0.53, -0.26), (0.43, -0.26)], -0.032, 0.032, 'polymer', c, bevel=0.004))
    body.append(slab('Stock', [(-0.30, 0.10), (-0.30, -0.08), (-0.58, -0.12), (-0.84, -0.14), (-0.86, 0.08), (-0.60, 0.10)], -0.040, 0.040, 'graphite', c, -0.036, 0.036, bevel=0.005))
    body.append(slab('StockWinR', [(-0.40, 0.02), (-0.40, -0.05), (-0.72, -0.08), (-0.72, 0.0)], 0.036, 0.042, 'polymer', c))
    body.append(slab('StockWinL', [(-0.40, 0.02), (-0.40, -0.05), (-0.72, -0.08), (-0.72, 0.0)], -0.042, -0.036, 'polymer', c))
    body.append(slab('StockPad', [(-0.855, 0.075), (-0.855, -0.135), (-0.89, -0.125), (-0.89, 0.065)], -0.042, 0.042, 'navy', c))
    body.append(slab('StatusStrip', [(-0.08, 0.105), (-0.08, 0.118), (0.14, 0.118), (0.14, 0.105)], -0.060, 0.060, 'cyan', c))
    body.append(slab('MarkGold', [(0.40, 0.0), (0.40, 0.014), (0.58, 0.014), (0.58, 0.0)], 0.085, 0.088, 'gold', c))
    mag.append(tubex('Drum', -0.105, 0.105, 0.150, 0.150, 0.25, -0.04, 'navy', c, seg=12, bevel=0.004))
    mag.append(tubex('DrumCapR', 0.105, 0.125, 0.115, 0.115, 0.25, -0.04, 'graphite', c, seg=12))
    mag.append(tubex('DrumCapL', -0.125, -0.105, 0.115, 0.115, 0.25, -0.04, 'graphite', c, seg=12))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        mag.append(tubex('Chamber%d' % k, -0.108, 0.108, 0.034, 0.034, 0.25 + 0.098 * math.cos(a), -0.04 + 0.098 * math.sin(a), 'polymer', c, seg=8))
    mag.append(tubex('DrumBand', 0.108, 0.114, 0.152, 0.152, 0.25, -0.04, 'gold', c, seg=12))
    markers(c, (0, -0.15, -0.16), (0, 0.45, -0.10), (0, 0.25, -0.04), (0, 1.52, 0.0), (0.09, 0.12, 0.05))
    return body, mag


def rl09(c):
    """RL-09 Atlas v2: sci-fi shoulder launcher. Hex armoured body, energy coil rings, flared venturi, visible warhead."""
    body = []
    rocket = []
    zc = 0.06
    # rear venturi + tail
    body.append(tube('Venturi', -0.92, -0.58, 0.20, 0.13, 'steel', c, z=zc, seg=12))
    body.append(tube('VenturiCore', -0.925, -0.90, 0.15, 0.15, 'polymer', c, z=zc, seg=12))
    body.append(tube('VenturiRing', -0.70, -0.64, 0.205, 0.205, 'navy', c, z=zc, seg=12))
    body.append(tube('Tail', -0.58, -0.30, 0.150, 0.150, 'graphite', c, z=zc, seg=8))
    # main hex body
    body.append(tube('Body', -0.30, 1.00, 0.140, 0.140, 'graphite', c, z=zc, seg=6))
    body.append(slab('TopPlate', [(-0.20, 0.205), (0.92, 0.205), (1.00, 0.185), (-0.14, 0.185)], -0.072, 0.072, 'ceramic', c, bevel=0.004))
    for s_ in (1, -1):
        xa, xb = (0.118, 0.136) if s_ > 0 else (-0.136, -0.118)
        body.append(slab('SidePlate%s' % ('R' if s_ > 0 else 'L'), [(-0.10, 0.02), (-0.10, 0.10), (0.80, 0.11), (0.92, 0.06), (0.80, 0.015)], xa, xb, 'ceramic', c, bevel=0.003))
    # energy coil rings
    for k, y in enumerate((0.12, 0.34, 0.56, 0.78)):
        body.append(tube('CoilRing%d' % k, y, y + 0.07, 0.158, 0.158, 'navy', c, z=zc, seg=12))
        body.append(tube('CoilGlow%d' % k, y + 0.07, y + 0.085, 0.162, 0.162, 'cyan', c, z=zc, seg=12))
    # forward flare, muzzle crown, warhead
    body.append(tube('Flare', 1.00, 1.42, 0.140, 0.215, 'navy', c, z=zc, seg=6))
    body.append(tube('Crown', 1.42, 1.60, 0.215, 0.225, 'graphite', c, z=zc, seg=12))
    body.append(tube('CrownGlow', 1.60, 1.625, 0.205, 0.205, 'cyan', c, z=zc, seg=12))
    rocket.append(tube('WarheadBody', 1.30, 1.84, 0.110, 0.110, 'steel', c, z=zc, seg=10))
    rocket.append(tube('WarheadBand', 1.66, 1.72, 0.118, 0.118, 'gold', c, z=zc, seg=10))
    rocket.append(tube('WarheadNose', 1.84, 2.14, 0.110, 0.012, 'ceramic', c, z=zc, seg=10))
    # top sensor pod
    body.append(slab('PodMount', [(0.18, 0.205), (0.18, 0.235), (0.60, 0.235), (0.60, 0.205)], -0.040, 0.040, 'graphite', c))
    body.append(slab('Pod', [(0.20, 0.235), (0.20, 0.30), (0.26, 0.335), (0.52, 0.335), (0.60, 0.30), (0.60, 0.235)], -0.052, 0.052, 'navy', c, -0.044, 0.044, bevel=0.005))
    body.append(slab('PodLens', [(0.60, 0.245), (0.60, 0.30), (0.612, 0.30), (0.612, 0.245)], -0.034, 0.034, 'cyan', c))
    # right battery pack, left sensor boom
    body.append(slab('Battery', [(0.00, -0.04), (0.00, 0.11), (0.62, 0.11), (0.70, 0.05), (0.62, -0.04)], 0.140, 0.215, 'navy', c, bevel=0.004))
    body.append(slab('BatteryGlow', [(0.10, 0.03), (0.10, 0.045), (0.54, 0.045), (0.54, 0.03)], 0.215, 0.222, 'cyan', c))
    body.append(slab('Boom', [(0.50, 0.04), (0.50, 0.095), (1.00, 0.095), (1.04, 0.07), (1.00, 0.04)], -0.200, -0.140, 'graphite', c, bevel=0.003))
    body.append(slab('BoomLED', [(0.98, 0.055), (0.98, 0.08), (1.05, 0.08), (1.05, 0.055)], -0.205, -0.140, 'cyan', c))
    # underside: grip block, grip, trigger guard, foregrip, shoulder rest
    body.append(slab('GripHousing', [(-0.32, -0.07), (-0.32, -0.125), (0.14, -0.125), (0.14, -0.07)], -0.050, 0.050, 'graphite', c, bevel=0.004))
    body.append(slab('Grip', [(-0.20, -0.12), (-0.07, -0.12), (-0.14, -0.33), (-0.27, -0.31)], -0.044, 0.044, 'polymer', c, bevel=0.005))
    body.append(slab('TriggerGuard', [(0.0, -0.125), (0.18, -0.125), (0.18, -0.19), (0.15, -0.19), (0.13, -0.16), (0.0, -0.16)], -0.011, 0.011, 'graphite', c))
    body.append(slab('ForeBracket', [(0.40, -0.07), (0.62, -0.07), (0.62, -0.12), (0.40, -0.12)], -0.040, 0.040, 'graphite', c, bevel=0.003))
    body.append(slab('Foregrip', [(0.44, -0.115), (0.55, -0.115), (0.56, -0.27), (0.45, -0.27)], -0.032, 0.032, 'polymer', c, bevel=0.004))
    body.append(slab('ShoulderRest', [(-0.55, -0.08), (-0.55, -0.20), (-0.30, -0.20), (-0.30, -0.08)], -0.062, 0.062, 'navy', c, bevel=0.005))
    body.append(slab('RestPad', [(-0.57, -0.085), (-0.57, -0.195), (-0.55, -0.195), (-0.55, -0.085)], -0.060, 0.060, 'polymer', c))
    body.append(slab('MarkGold', [(-0.08, 0.205), (-0.08, 0.215), (0.12, 0.215), (0.12, 0.205)], -0.030, 0.030, 'gold', c))
    markers(c, (0, -0.12, -0.18), (0, 0.50, -0.08), (0, -0.05, -0.10), (0, 1.70, zc), (0.0, 0.0, 0.0))
    return body, rocket
