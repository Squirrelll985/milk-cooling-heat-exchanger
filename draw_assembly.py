# -*- coding: utf-8 -*-
"""
牛奶冷却器装配总图（A2 图幅；主视图 1:10，管板布管图 1:5，节点放大 5:1）
运行：python draw_assembly.py  → 输出 换热器装配总图.png / .pdf
图面坐标单位 mm，A2 图幅 594×420。
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib import rcParams
import numpy as np

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimSun', 'Noto Sans CJK SC', 'DejaVu Sans']
rcParams['font.family'] = 'sans-serif'
rcParams['axes.unicode_minus'] = False
rcParams['pdf.fonttype'] = 42
rcParams['hatch.linewidth'] = 0.42

KFS, KLS = 1.38, 1.32     # 图面字号、线宽整体放大系数
THIN, THICK = 0.5, 1.1
FS, FS_T = 6.6, 7.0

# ---------------- 设备真实尺寸（mm）
L_TUBE = 4500.0
T_TS = 32.0
L_SHELL = L_TUBE + 2 * T_TS              # 4564
L_BOX = 200.0
H_HEAD = 75.0                             # 标准椭圆封头曲面深度
L_SKIRT = 25.0                            # 封头直边
D_OUT, D_IN = 325.0, 310.0
D_TS = 440.0                              # 管板（兼法兰）外径

X_HEAD1 = 0.0
X_SK1 = H_HEAD                            # 75
X_BOX1 = H_HEAD + L_SKIRT                 # 100
X_TS1 = X_BOX1 + L_BOX                    # 300
X_SH1 = X_TS1 + T_TS                      # 332
X_SH2 = X_SH1 + L_SHELL                   # 4896
X_TS2 = X_SH2                             # 4896
X_BOX2 = X_TS2 + T_TS                     # 4928
X_SK2 = X_BOX2 + L_BOX                    # 5128
X_HEAD2 = X_SK2 + L_SKIRT                 # 5153
L_TOTAL = X_HEAD2 + H_HEAD                # 5228

SADDLE = (832.0, 4396.0)
ROW_Y = [115.0, 87.3, 47.6, 19.9, -19.8, -47.5, -87.2, -114.9]
ROW_N = [6, 5, 5, 6, 6, 5, 5, 6]

SC = 10.0
X0, YAX = 40.0, 350.0

fig, ax = plt.subplots(figsize=(594 / 25.4, 420 / 25.4))
ax.set_xlim(0, 594)
ax.set_ylim(0, 420)
ax.set_aspect('equal')
ax.axis('off')


def sx(x):
    return X0 + x / SC


def sy(y):
    return YAX + y / SC


def L(x1, y1, x2, y2, lw=THIN, ls='-', c='k', z=3):
    ax.plot([x1, x2], [y1, y2], color=c, lw=lw * KLS, ls=ls, solid_capstyle='butt',
            zorder=z)


def T(x, y, s, fs=FS, ha='center', va='center', rot=0, weight='normal'):
    ax.text(x, y, s, fontsize=fs * KFS, ha=ha, va=va, rotation=rot, weight=weight,
            color='k', zorder=9)


def arrow_dim(x1, y1, x2, y2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='<|-|>', color='k', lw=0.45 * KLS,
                                mutation_scale=3.6, shrinkA=0, shrinkB=0),
                zorder=4)


def dim_h(x1, x2, y, text, fs=FS):
    arrow_dim(x1, y, x2, y)
    L(x1, y - 1.1, x1, y + 1.1, lw=0.3)
    L(x2, y - 1.1, x2, y + 1.1, lw=0.3)
    T((x1 + x2) / 2, y + 1.7, text, fs=fs)


def dim_v(y1, y2, x, text, fs=FS):
    arrow_dim(x, y1, x, y2)
    L(x - 1.1, y1, x + 1.1, y1, lw=0.3)
    L(x - 1.1, y2, x + 1.1, y2, lw=0.3)
    T(x - 1.6, (y1 + y2) / 2, text, fs=fs, rot=90)


def balloon(x, y, n, tx, ty, r=3.2):
    ax.add_patch(Circle((x, y), r, fill=True, fc='white', ec='k', lw=0.55,
                        zorder=8))
    T(x, y, str(n), fs=6.2)
    L(x, y, tx, ty, lw=0.45 * KLS, z=7)


def table(x, y, w, h, col_w, rows, fs=FS_T):
    nrow, ncol = len(rows), len(col_w)
    rh = h / nrow
    tot = sum(col_w)
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec='k', lw=0.65, zorder=6))
    for i in range(1, nrow):
        L(x, y + i * rh, x + w, y + i * rh, lw=0.3, z=6)
    acc = 0.0
    for cw in col_w[:-1]:
        acc += cw
        L(x + w * acc / tot, y, x + w * acc / tot, y + h, lw=0.3, z=6)
    for i, row in enumerate(rows):
        cy = y + h - (i + 0.5) * rh
        acc = 0.0
        for j, cell in enumerate(row):
            T(x + w * (acc + col_w[j] / 2.0) / tot, cy, cell, fs=fs,
              weight='bold' if i == 0 else 'normal')
            acc += col_w[j]


# ============================================================== 图框、标题栏
ax.add_patch(Rectangle((0, 0), 594, 420, fill=False, ec='k', lw=1.3))
ax.add_patch(Rectangle((25, 10), 559, 400, fill=False, ec='k', lw=0.85))

bx, by, bw, bh = 404.0, 10.0, 180.0, 56.0
ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, ec='k', lw=0.85))
for yy in (by + 9, by + 18, by + 30):
    L(bx, yy, bx + bw, yy, lw=0.55)
L(bx + 100, by + 30, bx + 100, by + bh, lw=0.55)
for xx in (bx + 40, bx + 100, bx + 140):
    L(xx, by, xx, by + 18, lw=0.55)
T(bx + 50, by + 44, '牛奶冷却器装配总图', fs=10.0, weight='bold')
T(bx + 168, by + 24, 'HX-300-4', fs=8.6)
T(bx + 105, by + 24, '比例 1:10', fs=7.8, ha='left')
T(bx + 20, by + 13.5, '设计', fs=7.0)
T(bx + 70, by + 13.5, '制图', fs=7.0)
T(bx + 120, by + 13.5, '审核', fs=7.0)
T(bx + 160, by + 13.5, '2026.11', fs=7.0)
T(bx + 20, by + 4.5, '单位', fs=7.0)
T(bx + 105, by + 4.5, '化工原理课程设计', fs=7.0, ha='left')

rows = [['序号', '名称', '数量', '材料'],
        ['1', '筒体', '1', '06Cr19Ni10'],
        ['2', '换热管', '44', '022Cr17Ni12Mo2'],
        ['3', '管板', '2', '022Cr17Ni12Mo2Ⅱ'],
        ['4', '折流板', '29', '06Cr19Ni10'],
        ['5', '封头', '2', '06Cr19Ni10'],
        ['6', '鞍式支座', '2', 'Q235B'],
        ['7', '接管', '6', '022Cr17Ni12Mo2']]
table(404.0, 66.0, 180.0, 84.0, [1.0, 2.5, 1.0, 3.1], rows, fs=7.2)

# ============================================================== 主视图
# 中心线
L(sx(-30), sy(0), sx(L_TOTAL + 30), sy(0), lw=0.35, ls=(0, (14, 3, 2, 3)), z=2)

# 筒体
ax.add_patch(Rectangle((sx(X_SH1), sy(-D_OUT / 2)), L_SHELL / SC, D_OUT / SC,
                       fill=False, ec='k', lw=THICK * 1.3, zorder=5))
L(sx(X_SH1), sy(-D_IN / 2), sx(X_SH2), sy(-D_IN / 2), lw=0.45 * KLS, z=5)
L(sx(X_SH1), sy(D_IN / 2), sx(X_SH2), sy(D_IN / 2), lw=0.45 * KLS, z=5)

# 管箱筒节
for x1, x2 in ((X_BOX1, X_TS1), (X_BOX2, X_SK2)):
    L(sx(x1), sy(-D_OUT / 2), sx(x2), sy(-D_OUT / 2), lw=1.0, z=5)
    L(sx(x1), sy(D_OUT / 2), sx(x2), sy(D_OUT / 2), lw=1.0, z=5)
    L(sx(x1), sy(-D_IN / 2), sx(x2), sy(-D_IN / 2), lw=0.45 * KLS, z=5)
    L(sx(x1), sy(D_IN / 2), sx(x2), sy(D_IN / 2), lw=0.45 * KLS, z=5)

# 封头（曲面 + 直边）
for x_sk, sgn in ((X_SK1, -1), (X_SK2, 1)):
    for r, lw in ((D_OUT / 2, 1.0), (D_IN / 2, 0.45)):
        th = np.linspace(-np.pi / 2.0, np.pi / 2.0, 90)
        xs = sx(x_sk) + sgn * (H_HEAD / SC) * np.cos(th)
        ax.plot(xs, sy(r * np.sin(th)), color='k', lw=lw * KLS, zorder=5)
    L(sx(x_sk), sy(-D_OUT / 2), sx(x_sk), sy(-D_IN / 2), lw=1.0, z=5)
    L(sx(x_sk), sy(D_OUT / 2), sx(x_sk), sy(D_IN / 2), lw=1.0, z=5)
    x_bo = X_BOX1 if sgn < 0 else X_SK2
    L(sx(x_sk), sy(-D_OUT / 2), sx(x_bo), sy(-D_OUT / 2), lw=1.0, z=5)
    L(sx(x_sk), sy(D_OUT / 2), sx(x_bo), sy(D_OUT / 2), lw=1.0, z=5)
    L(sx(x_sk), sy(-D_IN / 2), sx(x_bo), sy(-D_IN / 2), lw=0.45 * KLS, z=5)
    L(sx(x_sk), sy(D_IN / 2), sx(x_bo), sy(D_IN / 2), lw=0.45 * KLS, z=5)
    L(sx(x_sk), sy(-D_OUT / 2), sx(x_sk), sy(D_IN / 2), lw=0.55, z=5)

# 管板及兼作法兰的凸缘
for x_ts in (X_TS1, X_TS2):
    ax.add_patch(Rectangle((sx(x_ts), sy(-D_OUT / 2)), T_TS / SC, D_OUT / SC,
                           fill=False, ec='k', lw=0.85, hatch='////', zorder=6))
    for sgn in (-1, 1):
        y1 = sy(sgn * D_OUT / 2)
        h = sgn * (D_TS / 2 - D_OUT / 2) / SC
        ax.add_patch(Rectangle((sx(x_ts), min(y1, y1 + h)), T_TS / SC,
                               abs(h), fill=False, ec='k', lw=0.75,
                               hatch='////', zorder=6))
        # 螺栓
        yb = sy(sgn * (D_OUT / 2 + 28))
        L(sx(x_ts) + 0.8, yb, sx(x_ts) + T_TS / SC - 0.8, yb, lw=0.7, z=7)

# 换热管（8 排）
for ry in ROW_Y:
    L(sx(X_SH1), sy(ry + 12.5), sx(X_SH2), sy(ry + 12.5), lw=0.3, z=4)
    L(sx(X_SH1), sy(ry - 12.5), sx(X_SH2), sy(ry - 12.5), lw=0.3, z=4)

# 折流板（29 块，弓形，缺口 25%）
for i in range(29):
    xb = X_SH1 + 135.0 + i * 150.0
    if i % 2 == 0:
        y1, y2 = -D_IN / 2, D_IN / 2 - 77.5
    else:
        y1, y2 = -D_IN / 2 + 77.5, D_IN / 2
    ax.add_patch(Rectangle((sx(xb), sy(y1)), 4.0 / SC, (y2 - y1) / SC,
                           fill=False, ec='k', lw=0.4, zorder=7))

# 分程隔板
for x1, x2, ys in ((X_TS1 - 18, X_TS1, (67.5, -67.5)), (X_TS2, X_TS2 + 18, (0.0,))):
    for yy in ys:
        L(sx(x1), sy(yy), sx(x2), sy(yy), lw=0.9, z=7)
        L(sx(x1), sy(yy) - 0.3, sx(x2), sy(yy) - 0.3, lw=0.35, z=7)

# 鞍式支座
for xs in SADDLE:
    xc = sx(xs)
    ytop, ybot = sy(-D_OUT / 2), sy(-D_OUT / 2) - 40
    # 底板
    ax.add_patch(Rectangle((xc - 19, ybot), 38, 4, fill=False, ec='k',
                           lw=0.7, zorder=6))
    # 腹板
    ax.add_patch(Rectangle((xc - 4, ybot + 4), 8, ytop - ybot - 4,
                           fill=False, ec='k', lw=0.7, zorder=6))
    # 筋板
    for sgn in (-1, 1):
        ax.add_patch(Polygon([[xc + sgn * 19, ybot + 4],
                              [xc + sgn * 4, ybot + 4],
                              [xc + sgn * 4, ytop - 10]],
                             closed=True, fill=False, ec='k', lw=0.55, zorder=6))
    # 与筒体贴合的垫板
    L(xc - 13, ytop - 0.6, xc + 13, ytop - 0.6, lw=0.55, z=6)


def nozzle(xc, ybase, sgn, dn, h=15.0):
    w = dn / 2.0 / SC
    x1 = sx(xc) - w
    L(x1, sy(ybase), x1, sy(ybase) + sgn * h, lw=0.85, z=5)
    L(x1 + 2 * w, sy(ybase), x1 + 2 * w, sy(ybase) + sgn * h, lw=0.85, z=5)
    yf = sy(ybase) + sgn * h
    y_rect = min(yf, yf + sgn * 2.6)
    ax.add_patch(Rectangle((x1 - 2.0, y_rect), 2 * w + 4.0, 2.6, fill=False,
                           ec='k', lw=0.65, zorder=6))


nozzle(200.0, D_OUT / 2, 1, 50)
nozzle(200.0, -D_OUT / 2, -1, 50, h=12.0)
nozzle(700.0, D_OUT / 2, 1, 80)
nozzle(4600.0, -D_OUT / 2, -1, 80)
nozzle(4760.0, D_OUT / 2, 1, 20, h=11.0)
nozzle(520.0, -D_OUT / 2, -1, 20, h=11.0)

T(sx(200) + 3.2, sy(D_OUT / 2) + 20.0, 'N1', fs=6.2, ha='left')
T(sx(200) + 3.2, sy(-D_OUT / 2) - 18.5, 'N2', fs=6.2, ha='left')
T(sx(700) + 4.2, sy(D_OUT / 2) + 20.0, 'N4', fs=6.2, ha='left')
T(sx(4600) + 4.2, sy(-D_OUT / 2) - 22.5, 'N3', fs=6.2, ha='left')
T(sx(4760) + 2.6, sy(D_OUT / 2) + 16.5, 'N5', fs=6.0, ha='left')
T(sx(520) - 2.6, sy(-D_OUT / 2) - 17.0, 'N6', fs=6.0, ha='right')

# ---------------- 尺寸
for xv in (0.0, L_TOTAL):
    L(sx(xv), sy(-D_OUT / 2), sx(xv), 284.0, lw=0.3)
for xv in SADDLE:
    L(sx(xv), sy(-D_OUT / 2) - 40, sx(xv), 270.0, lw=0.3)
L(sx(X_SH1), sy(D_OUT / 2) + 1, sx(X_SH1), 388.0, lw=0.3)
L(sx(X_SH2), sy(D_OUT / 2) + 1, sx(X_SH2), 388.0, lw=0.3)
L(sx(X_SH1), sy(D_OUT / 2) + 1, sx(X_SH1), 374.0, lw=0.3)
L(sx(700), sy(D_OUT / 2) + 1, sx(700), 374.0, lw=0.3)
dim_h(sx(0), sx(L_TOTAL), 286.0, '5228')
dim_h(sx(SADDLE[0]), sx(SADDLE[1]), 272.0, '3564')
dim_h(sx(X_SH1), sx(X_SH2), 386.0, '4564')
dim_h(sx(X_SH1 + 135), sx(X_SH1 + 135 + 28 * 150), 396.0, '29×150=4350')
dim_h(sx(0), sx(200), 300.0, '200')
dim_h(sx(4896), sx(4600), 300.0, '296')
dim_h(sx(X_SH1), sx(700), 372.0, '700')
dim_v(sy(-D_OUT / 2), sy(D_OUT / 2), 575.0, 'Ø325')
L(sx(X_SH2), sy(-D_OUT / 2), 575.0, sy(-D_OUT / 2), lw=0.3)
L(sx(X_SH2), sy(D_OUT / 2), 575.0, sy(D_OUT / 2), lw=0.3)

# ---------------- 指引
ax.annotate('折流板  δ=4  间距 150', xy=(sx(1150), sy(-D_IN / 2 + 40)),
            xytext=(sx(1150), 316), fontsize=KFS*FS, ha='center', va='bottom',
            arrowprops=dict(arrowstyle='-', lw=0.45 * KLS, color='k'), zorder=9)
ax.annotate('换热管  Ø25×2  L=4500', xy=(sx(2400), sy(-114.9)),
            xytext=(sx(2400), 316), fontsize=KFS*FS, ha='center', va='bottom',
            arrowprops=dict(arrowstyle='-', lw=0.45 * KLS, color='k'), zorder=9)

# ---------------- 件号
balloon(36, 330, 5, 41, 347)
balloon(36, 314, 3, 68, 342)
balloon(sx(1700), 318, 4, sx(1700), 335)
balloon(sx(3400), 320, 1, sx(3400), 358)
balloon(sx(2100), 318, 2, sx(2100), 330)
balloon(sx(832) - 16, 264, 6, sx(832) - 8, 290)
balloon(sx(4600) + 26, 320, 7, sx(4600) + 18, 335)

# 局部放大标记
ax.add_patch(Circle((sx(316), sy(0)), 7.0, fill=False, ec='k', lw=0.55, zorder=9))
T(sx(316), sy(0), 'A', fs=6.8)

# ============================================================== 管板布管图 1:5
cx, cy, k = 88.0, 198.0, 5.0


def px(xv):
    return cx + xv / k


def py(yv):
    return cy + yv / k


ax.add_patch(Circle((cx, cy), D_TS / 2 / k, fill=False, ec='k', lw=0.95, zorder=6))
ax.add_patch(Circle((cx, cy), D_IN / 2 / k, fill=False, ec='k', lw=0.45 * KLS,
                    ls=(0, (5, 2)), zorder=6))
L(cx - 46, cy, cx + 46, cy, lw=0.3, ls=(0, (12, 2, 2, 2)), z=4)
L(cx, cy - 46, cx, cy + 46, lw=0.3, ls=(0, (12, 2, 2, 2)), z=4)
for i in range(16):
    a = 2 * np.pi * i / 16.0 + np.pi / 16.0
    ax.add_patch(Circle((cx + 200 / k * np.cos(a), cy + 200 / k * np.sin(a)),
                        11 / k, fill=False, ec='k', lw=0.45 * KLS, zorder=6))
for yy in (67.5, -67.5):
    L(cx - 42, py(yy), cx + 42, py(yy), lw=0.55, z=6)
    L(cx - 42, py(yy) - 1.0, cx + 42, py(yy) - 1.0, lw=0.35, z=6)
for ry, rn in zip(ROW_Y, ROW_N):
    xs = (np.arange(rn) - (rn - 1) / 2.0) * 32.0
    for xv in xs:
        ax.add_patch(Circle((px(xv), py(ry)), 25.4 / 2 / k, fill=False, ec='k',
                            lw=0.45 * KLS, zorder=7))
for xx, yy in ((-74, 130), (74, 130), (-74, -130), (74, -130)):
    ax.add_patch(Circle((px(xx), py(yy)), 8 / k, fill=False, ec='k', lw=0.55,
                        zorder=7))

T(cx, cy - 50.0, '管板布管图  1:5', fs=7.2)
T(cx, cy + 49.5, '44—Ø25.4  正三角形排列  t=32', fs=6.2)
T(cx - 44.5, cy + 33, 'Ø440', fs=6.2, ha='right')
ax.annotate('16—Ø22', xy=(cx + 36, cy + 27), xytext=(cx + 43, cy + 32),
            fontsize=KFS*6.0, ha='left',
            arrowprops=dict(arrowstyle='-', lw=0.35, color='k'))
T(cx + 43, cy - 3.5, '隔板槽', fs=5.8, ha='left')

# ============================================================== 接管表
rows = [['编号', '名称', 'DN', '接管规格', '法兰', '备注'],
        ['N1', '牛奶进口', '50', 'Ø57×3', 'PN1.0 DN50', '前管箱上部'],
        ['N2', '牛奶出口', '50', 'Ø57×3', 'PN1.0 DN50', '前管箱下部'],
        ['N3', '盐水进口', '80', 'Ø89×3.5', 'PN1.0 DN80', '壳体右下'],
        ['N4', '盐水出口', '80', 'Ø89×3.5', 'PN1.0 DN80', '壳体左上'],
        ['N5', '放空口', '20', 'Ø25×2', 'PN1.0 DN20', '壳体最高处'],
        ['N6', '放净口', '20', 'Ø25×2', 'PN1.0 DN20', '壳体最低处']]
table(150.0, 158.0, 194.0, 84.0, [1.0, 2.2, 0.85, 1.85, 2.2, 2.3], rows, fs=6.6)

# ============================================================== 技术特性表
rows = [['项目', '管程', '壳程'],
        ['介质', '牛奶', '稀冷盐水'],
        ['工作压力 /MPa', '0.7', '0.35'],
        ['设计压力 /MPa', '1.0', '0.8'],
        ['工作温度 /℃', '70→30', '10→20'],
        ['设计温度 /℃', '80', '60'],
        ['流量 /(t/h)', '5.0', '18.8'],
        ['污垢热阻 /(m²·K/W)', '0.0002', '0.0001']]
table(150.0, 102.0, 194.0, 52.0, [3.4, 2.0, 2.0], rows, fs=6.6)
ax.add_patch(Rectangle((150.0, 96.0), 194.0, 6.0, fill=False, ec='k', lw=0.6,
                       zorder=6))
T(247.0, 99.0, '换热面积 15.6 m²　换热管 Ø25×2—4500　管数 44　管程数 4', fs=6.4)

# ============================================================== 技术要求
txt = ['技术要求',
       '1. 本设备按 GB/T 151—2014《热交换器》、GB/T 150—2011 设计、制造、检验与验收。',
       '2. 换热管与管板采用强度胀加密封焊，管端伸出管板 2 mm；焊后按 NB/T 47013.2 进行 100% 渗透检测。',
       '3. 壳体、管箱的 A、B 类焊接接头按 NB/T 47013.3 进行 20% 射线检测，Ⅲ级合格。',
       '4. 组装后管程以 1.25 MPa、壳程以 1.0 MPa 进行液压试验，保压 30 min 不得渗漏。',
       '5. 与牛奶接触的表面抛光至 Ra≤0.8 μm，内壁焊缝打磨圆滑，无清洗死角，满足 CIP 清洗要求。',
       '6. 壳体外表面设 50 mm 聚氨酯保冷层，外护 0.5 mm 不锈钢板；管箱外壁包 30 mm 岩棉。',
       '7. 折流板由 4 根 Ø16 拉杆与 Ø25×2.5 定距管定位；未注焊缝按 GB/T 985.1，未注公差按 GB/T 1804—m。']
for i, s in enumerate(txt):
    T(31.0, 78.0 - i * 8.0, s, fs=7.0 if i else 7.8, ha='left',
      weight='bold' if i == 0 else 'normal')

# ============================================================== 节点放大 A 2:1
dx, dy, dk = 442.0, 206.0, 2.0
w_ts = T_TS * dk          # 64
h_hole = 25.4 * dk        # 50.8
t_tube = 2.0 * dk         # 4.0
# 管板剖面
ax.add_patch(Rectangle((dx, dy - 30), w_ts, 60, fill=False, ec='k', lw=0.8,
                       hatch='////', zorder=5))
# 管孔（白底，穿透管板）
ax.add_patch(Rectangle((dx, dy - h_hole / 2), w_ts, h_hole, fill=True,
                       fc='white', ec='k', lw=0.7, zorder=6))
# 换热管（伸出管板右侧）
for sgn in (1, -1):
    L(dx + w_ts, dy + sgn * h_hole / 2, dx + w_ts + 32, dy + sgn * h_hole / 2,
      lw=0.75, z=6)
    L(dx + w_ts, dy + sgn * (h_hole / 2 - t_tube), dx + w_ts + 32,
      dy + sgn * (h_hole / 2 - t_tube), lw=0.4, z=6)
    L(dx + w_ts + 32, dy + sgn * h_hole / 2, dx + w_ts + 32,
      dy + sgn * (h_hole / 2 - t_tube), lw=0.4, z=6)
    # 管端与外壁圆角
L(dx, dy + h_hole / 2, dx + 54, dy + h_hole / 2, lw=0.4, z=6)
L(dx, dy - h_hole / 2, dx + 54, dy - h_hole / 2, lw=0.4, z=6)
# 胀管槽（2 道）
for xg in (dx + 10, dx + 20):
    for sgn in (1, -1):
        ax.add_patch(Rectangle((xg, dy + sgn * h_hole / 2 - 1.2), 2.4, 2.4,
                               fill=True, fc='white', ec='k', lw=0.4, zorder=7))
# 密封焊缝
for sgn in (1, -1):
    ax.add_patch(Polygon([[dx + w_ts, dy + sgn * h_hole / 2],
                          [dx + w_ts + 9, dy + sgn * h_hole / 2],
                          [dx + w_ts, dy + sgn * (h_hole / 2 + 9)]],
                         closed=True, fill=True, fc='white', ec='k', lw=0.55,
                         hatch='\\\\', zorder=7))
T(dx + 40, dy + 44, 'A 向放大  2:1', fs=7.2)
ax.annotate('管板 δ=32', xy=(dx + 14, dy + 24), xytext=(dx - 42, dy + 40),
            fontsize=KFS*6.2, ha='left',
            arrowprops=dict(arrowstyle='-', lw=0.35, color='k'))
ax.annotate('换热管 Ø25×2', xy=(dx + w_ts + 20, dy + h_hole / 2),
            xytext=(dx + w_ts + 2, dy - 46), fontsize=KFS*6.2,
            arrowprops=dict(arrowstyle='-', lw=0.35, color='k'))
ax.annotate('胀管槽', xy=(dx + 11, dy + h_hole / 2), xytext=(dx - 10, dy + 54),
            fontsize=KFS*6.2, ha='left',
            arrowprops=dict(arrowstyle='-', lw=0.35, color='k'))
ax.annotate('密封焊缝', xy=(dx + w_ts + 4, dy + h_hole / 2 + 5),
            xytext=(dx + w_ts + 28, dy + 52), fontsize=KFS*6.2, ha='left',
            arrowprops=dict(arrowstyle='-', lw=0.35, color='k'))
ax.annotate('管孔 Ø25.4', xy=(dx + 40, dy - h_hole / 2), xytext=(dx - 16, dy - 50),
            fontsize=KFS*6.2, arrowprops=dict(arrowstyle='-', lw=0.35, color='k'))

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
plt.savefig('换热器装配总图.png', dpi=350, facecolor='white')
plt.savefig('换热器装配总图.pdf', facecolor='white')
print('装配总图输出完成')
