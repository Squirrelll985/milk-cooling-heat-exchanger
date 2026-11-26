# -*- coding: utf-8 -*-
"""传热温差分布图（逆流，设计工况）"""

import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
import numpy as np

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimSun', 'Noto Sans CJK SC', 'DejaVu Sans']
rcParams['font.family'] = 'sans-serif'
rcParams['axes.unicode_minus'] = False
rcParams['pdf.fonttype'] = 42

R = json.load(open('results.json', encoding='utf-8'))
A = R['A_req']
n = 200
x = np.linspace(0, A, n)
Th = 70.0 - (70.0 - 30.0) * x / A
Tc = 20.0 - (20.0 - 10.0) * x / A

fig, ax = plt.subplots(figsize=(6.4, 4.1))
ax.fill_between(x, Th, Tc, color='0.90', zorder=1)
ax.plot(x, Th, color='#B03A2E', lw=2.0, zorder=3, label='牛奶（管程，热流体）')
ax.plot(x, Tc, color='#2E6DA4', lw=2.0, zorder=3, label='稀冷盐水（壳程，冷流体）')

# 端部温差标注
for xv, y1, y2, txt in ((0.0, 20.0, 70.0, 'Δt1=50 K'),
                        (A, 10.0, 30.0, 'Δt2=20 K')):
    ax.annotate('', xy=(xv, y2), xytext=(xv, y1),
                arrowprops=dict(arrowstyle='<|-|>', color='k', lw=0.9,
                                mutation_scale=8), zorder=5)
ax.text(0.16, 44.0, 'Δt1 = 50 K', fontsize=11, ha='left')
ax.text(A - 0.16, 18.0, 'Δt2 = 20 K', fontsize=11, ha='right')

ax.plot([0, A], [70, 70], ls='none')
ax.annotate('70 ℃', xy=(0, 70), xytext=(-0.55, 70), fontsize=11, va='center')
ax.annotate('30 ℃', xy=(A, 30), xytext=(A + 0.18, 30), fontsize=11, va='center')
ax.annotate('20 ℃', xy=(0, 20), xytext=(-0.55, 20), fontsize=11, va='center')
ax.annotate('10 ℃', xy=(A, 10), xytext=(A + 0.18, 10), fontsize=11, va='center')

ax.set_xlim(-1.2, A + 1.2)
ax.set_ylim(4, 78)
ax.set_xlabel('传热面积 A / m²', fontsize=11)
ax.set_ylabel('温度 t / ℃', fontsize=11)
ax.set_xticks([0, 2, 4, 6, 8, 10, 12])
ax.tick_params(labelsize=10, direction='in')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.grid(True, ls=':', lw=0.6, color='0.75', zorder=0)
ax.legend(loc='center right', fontsize=9.5, frameon=False,
          bbox_to_anchor=(1.0, 0.62))

plt.tight_layout()
plt.savefig('温度分布图.png', dpi=400, facecolor='white')
plt.savefig('温度分布图.pdf', facecolor='white')
print('温度分布图输出完成')
