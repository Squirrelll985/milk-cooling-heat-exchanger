# -*- coding: utf-8 -*-
"""
牛奶冷却系统工艺流程简图（PFD，单线图）
画布按文档插入尺寸设计（约 7.0 in 宽），插入 15.5 cm 时文字仍可读。
运行：python draw_pfd.py  → 输出 工艺流程图.png / 工艺流程图.pdf
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Arc
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimSun', 'Noto Sans CJK SC', 'DejaVu Sans']
rcParams['font.family'] = 'sans-serif'
rcParams['axes.unicode_minus'] = False
rcParams['pdf.fonttype'] = 42

LW = 1.0
LW_EQ = 1.4
FS = 6.4
FS_TAG = 6.6
FS_S = 6.2


def line(ax, pts, lw=LW, ls='-', z=3):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color='k', lw=lw, ls=ls,
            solid_capstyle='round', solid_joinstyle='round',
            dash_capstyle='round', zorder=z)


def arrow(ax, x, y, dx, dy):
    ax.annotate('', xy=(x + dx, y + dy), xytext=(x, y),
                arrowprops=dict(arrowstyle='-|>', color='k', lw=LW,
                                mutation_scale=7, shrinkA=0, shrinkB=0),
                zorder=4)


def text(ax, x, y, s, fs=FS, ha='center', va='center'):
    ax.text(x, y, s, fontsize=fs, ha=ha, va=va, color='k', zorder=7)


def bubble(ax, x, y, tag, r=2.05):
    ax.add_patch(Circle((x, y), r, fill=True, fc='white', ec='k', lw=0.8,
                        zorder=6))
    line(ax, [(x - r, y), (x + r, y)], lw=0.6, z=6)
    a, b = tag.split('-')
    ax.text(x, y + 0.46 * r, a, fontsize=4.8, ha='center', va='center', zorder=7)
    ax.text(x, y - 0.54 * r, b, fontsize=4.8, ha='center', va='center', zorder=7)


def pump(ax, x, y, tag, r=2.2):
    ax.add_patch(Circle((x, y), r, fill=True, fc='white', ec='k', lw=LW_EQ,
                        zorder=4))
    ax.add_patch(Polygon([[x - 1.0, y - 1.05], [x + 1.35, y], [x - 1.0, y + 1.05]],
                         closed=True, fc='white', ec='k', lw=0.8, zorder=5))
    text(ax, x, y - r - 1.6, tag, fs=FS_TAG)


def valve(ax, x, y, tag, h=2.4):
    ax.add_patch(Polygon([[x - 1.35, y + h / 2], [x + 1.35, y + h / 2], [x, y]],
                         closed=True, fc='white', ec='k', lw=0.85, zorder=5))
    ax.add_patch(Polygon([[x - 1.35, y - h / 2], [x + 1.35, y - h / 2], [x, y]],
                         closed=True, fc='white', ec='k', lw=0.85, zorder=5))
    line(ax, [(x, y + h / 2), (x, y + h / 2 + 1.2)], lw=0.8, z=5)
    ax.add_patch(Arc((x, y + h / 2 + 2.1), 2.6, 1.8, theta1=0, theta2=180,
                     lw=0.8, zorder=5))
    text(ax, x - 2.6, y + 2.4, tag, fs=5.8, ha='right')


fig, ax = plt.subplots(figsize=(7.0, 4.05))
ax.set_xlim(-1.0, 89.0)
ax.set_ylim(1.0, 52.0)
ax.set_aspect('equal')
ax.axis('off')

Y = 40.0

# ---------------- 牛奶线
line(ax, [(3.0, Y), (15.0, Y)])
arrow(ax, 12.4, Y, 1.4, 0)
text(ax, 2.4, 43.6, '灭菌后牛奶', fs=FS_S, ha='left')
text(ax, 2.4, 42.0, '5.0 t/h  70 ℃', fs=FS_S, ha='left')

# 过滤器 F-101
fx, fy, fw, fh = 15.0, Y - 2.3, 7.6, 4.6
ax.add_patch(Rectangle((fx, fy), fw, fh, fill=True, fc='white', ec='k',
                       lw=LW_EQ, zorder=4))
line(ax, [(fx, fy + fh), (fx + fw, fy)], lw=0.7, z=5)
line(ax, [(fx, fy), (fx + fw, fy + fh)], lw=0.7, z=5)
text(ax, fx + fw / 2, fy - 1.9, 'F-101', fs=FS_TAG)
text(ax, fx + fw / 2, fy - 3.6, '双联过滤器', fs=FS)

line(ax, [(fx + fw, Y), (27.6, Y)])

# 换热器 E-101
ex0, ex1, ey0, ey1 = 30.0, 50.0, 36.0, 44.0
ax.add_patch(Rectangle((ex0, ey0), ex1 - ex0, ey1 - ey0, fill=True, fc='white',
                       ec='k', lw=LW_EQ, zorder=4))
ax.add_patch(Rectangle((ex0 - 2.4, 37.3), 2.4, 5.4, fill=True, fc='white',
                       ec='k', lw=1.0, zorder=4))
ax.add_patch(Rectangle((ex1, 37.3), 2.4, 5.4, fill=True, fc='white',
                       ec='k', lw=1.0, zorder=4))
for yy in (38.1, 40.0, 41.9):
    line(ax, [(ex0 + 0.5, yy), (ex1 - 0.5, yy)], lw=0.6, z=5)
for xx in (34.0, 37.0, 40.0, 43.0, 46.0):
    up = xx in (34.0, 40.0, 46.0)
    line(ax, [(xx, ey0 + 0.4), (xx, ey1 - 2.0 if up else ey0 + 2.0)],
         lw=0.45, z=5)
# 壳程接管
line(ax, [(34.0, ey1), (34.0, ey1 + 1.5)], lw=1.2, z=5)
line(ax, [(33.2, ey1 + 1.5), (34.8, ey1 + 1.5)], lw=1.2, z=5)
line(ax, [(46.0, ey0), (46.0, ey0 - 1.5)], lw=1.2, z=5)
line(ax, [(45.2, ey0 - 1.5), (46.8, ey0 - 1.5)], lw=1.2, z=5)

text(ax, 39.2, 34.2, 'E-101   牛奶冷却器', fs=FS_TAG)
text(ax, 39.2, 32.7, '15.6 m²   Q = 218 kW', fs=5.9)

line(ax, [(ex1 + 2.4, Y), (87.0, Y)])
arrow(ax, 84.6, Y, 1.4, 0)
text(ax, 86.6, 43.6, '冷却牛奶去灌装', fs=FS_S, ha='right')
text(ax, 86.6, 42.0, '5.0 t/h  30 ℃', fs=FS_S, ha='right')

# ---------------- 盐水回路
line(ax, [(34.0, ey1 + 1.5), (34.0, 49.0), (62.0, 49.0), (62.0, 19.6)])
text(ax, 45.0, 50.1, '18.8 t/h   20 ℃', fs=FS_S)

chx, chy, chw, chh = 53.0, 11.8, 14.0, 7.8
ax.add_patch(Rectangle((chx, chy), chw, chh, fill=True, fc='white', ec='k',
                       lw=LW_EQ, zorder=4))
text(ax, chx + chw / 2, chy + chh / 2 + 1.1, '盐水机组', fs=FS)
text(ax, chx + chw / 2, chy + chh / 2 - 1.2, 'CH-101', fs=FS_TAG)

line(ax, [(chx, chy + 3.0), (46.6, chy + 3.0), (46.6, 11.6)])
arrow(ax, 46.6, 12.5, 0, -0.7)
text(ax, 50.2, chy + 4.4, '10 ℃', fs=5.9)

vx, vy, vw, vh = 38.6, 4.0, 9.4, 7.6
ax.add_patch(Rectangle((vx, vy), vw, vh, fill=True, fc='white', ec='k',
                       lw=LW_EQ, zorder=4))
line(ax, [(vx, vy + 2.9), (vx + vw, vy + 2.9)], lw=0.7, ls=(0, (3, 2)), z=5)
text(ax, vx + vw / 2, vy + vh - 1.7, 'V-101', fs=FS_TAG)
text(ax, vx + vw / 2, vy + vh - 3.3, '盐水槽', fs=FS)
text(ax, vx + vw / 2, vy + 1.2, '1.5 m³', fs=5.9)

line(ax, [(vx, vy + 4.0), (28.4, vy + 4.0), (28.4, 8.3)])
pump(ax, 28.4, 10.5, 'P-101')
line(ax, [(28.4, 12.7), (28.4, 24.0), (46.0, 24.0), (46.0, ey0 - 1.5)])
arrow(ax, 46.0, 26.2, 0, 1.0)
text(ax, 26.4, 24.9, '18.8 t/h   10 ℃', fs=FS_S, ha='right')

valve(ax, 39.0, 24.0, 'TV-102')

line(ax, [(vx + vw / 2, vy + vh), (vx + vw / 2, 13.4)], lw=0.8, ls=(0, (4, 2)))
arrow(ax, vx + vw / 2, 13.4, 0, -0.9)
text(ax, vx + vw / 2 - 0.8, 14.7, '补充盐水', fs=5.9, ha='right')

# ---------------- 仪表
line(ax, [(25.1, Y), (25.1, 45.1)], lw=0.7, ls=(0, (3, 2)), z=5)
bubble(ax, 25.1, 47.0, 'FI-101')

line(ax, [(60.0, Y), (60.0, 38.7)], lw=0.7, ls=(0, (3, 2)), z=5)
bubble(ax, 60.0, 36.8, 'TIC-102')
line(ax, [(60.0, 34.9), (60.0, 29.4), (39.0, 29.4), (39.0, 27.0)],
     lw=0.7, ls=(0, (3, 2)), z=5)
arrow(ax, 39.0, 27.0, 0, -0.8)

line(ax, [(34.0, 24.0), (34.0, 21.6)], lw=0.7, ls=(0, (3, 2)), z=5)
bubble(ax, 34.0, 19.5, 'TI-103')
line(ax, [(29.0, 24.0), (29.0, 21.6)], lw=0.7, ls=(0, (3, 2)), z=5)
bubble(ax, 29.0, 19.5, 'FI-105')

text(ax, 2.4, 2.2, '注：实线为工艺物料管线，虚线为仪表信号线；全部管线按单线绘制，'
     '标注的流量、温度均为正常操作值。', fs=6.0, ha='left')

plt.subplots_adjust(left=0.004, right=0.996, top=0.99, bottom=0.01)
plt.savefig('工艺流程图.png', dpi=700, facecolor='white')
plt.savefig('工艺流程图.pdf', facecolor='white')
print('PFD 输出完成')
