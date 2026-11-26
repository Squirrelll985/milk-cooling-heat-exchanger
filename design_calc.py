# -*- coding: utf-8 -*-
"""
牛奶冷却换热器工艺与结构设计计算程序
------------------------------------
设计条件：处理量 120 t/d，牛奶 70 ℃ → 30 ℃（0.7 MPa），
          稀冷盐水 10 ℃ → 20 ℃，管程压降 < 80 kPa，壳程压降 < 50 kPa。
计算依据：《化工原理》（夏清、陈常贵主编）、《化工工艺设计手册》、
          GB/T 151—2014《热交换器》、GB/T 150.2/150.3—2011《压力容器》。
运行方式：python design_calc.py ，屏幕输出计算过程并生成 results.json
"""

import json
import math

# ----------------------------------------------------------------------------
# 一、设计条件与物性数据
# ----------------------------------------------------------------------------
TASK = dict(
    throughput_tpd=120.0,      # 处理量，t/d
    hours_per_day=24.0,        # 每天运行小时数
    t_h_in=70.0,               # 牛奶进口温度，℃
    t_h_out=30.0,              # 牛奶出口温度，℃
    p_h=0.7,                   # 牛奶操作压力，MPa
    t_c_in=10.0,               # 盐水进口温度，℃
    t_c_out=20.0,              # 盐水出口温度，℃
    dp_tube_max=80.0,          # 管程允许压降，kPa
    dp_shell_max=50.0,         # 壳程允许压降，kPa
)

PROP_H = dict(rho=1020.0, cp=3.930, lam=0.552, mu=1.05e-3)   # 牛奶，50 ℃
PROP_C = dict(rho=999.1, cp=4.187, lam=0.589, mu=1.14e-3)    # 盐水，15 ℃

R_F_H = 0.00020        # 牛奶侧结垢热阻，m2·K/W
R_F_C = 0.00010        # 盐水侧结垢热阻，m2·K/W

# 换热管与壳体规格
D_OUT, WALL = 0.025, 0.002          # 换热管 Φ25×2
D_IN = D_OUT - 2 * WALL
PITCH = 0.032                       # 管心距，m
B = 0.150                           # 折流板间距，m
D_SHELL_IN = 0.310                  # 壳体内径，m（DN300）
D_SHELL_OUT = 0.325
WALL_SHELL = 6.0                    # 壳体壁厚，mm
NP = 4                              # 管程数
WALL_LAM = 16.3                     # 不锈钢导热系数，W/(m·K)

# ----------------------------------------------------------------------------
# 二、热量衡算
# ----------------------------------------------------------------------------
ms = TASK['throughput_tpd'] * 1000.0 / (TASK['hours_per_day'] * 3600.0)
Q = ms * PROP_H['cp'] * (TASK['t_h_in'] - TASK['t_h_out'])          # kW
mc = Q / (PROP_C['cp'] * (TASK['t_c_out'] - TASK['t_c_in']))        # kg/s
Vs_h = ms / PROP_H['rho']                                           # m3/s
Vs_c = mc / PROP_C['rho']

# ----------------------------------------------------------------------------
# 三、平均温度差
# ----------------------------------------------------------------------------
dt1 = TASK['t_h_in'] - TASK['t_c_out']
dt2 = TASK['t_h_out'] - TASK['t_c_in']
dtm_cc = (dt1 - dt2) / math.log(dt1 / dt2)
R = (TASK['t_h_in'] - TASK['t_h_out']) / (TASK['t_c_out'] - TASK['t_c_in'])
P = (TASK['t_c_out'] - TASK['t_c_in']) / (TASK['t_h_in'] - TASK['t_c_in'])


def f_correction(R, P):
    """1 壳程、2n 管程的温差校正系数（Bowman 解析式）"""
    if abs(R - 1.0) < 1e-9:
        return 1.0
    s = math.sqrt(R * R + 1.0)
    num = (s / (R - 1.0)) * math.log((1.0 - P) / (1.0 - P * R))
    den = math.log((2.0 - P * (R + 1.0 - s)) / (2.0 - P * (R + 1.0 + s)))
    return num / den


F = f_correction(R, P)
dtm = F * dtm_cc

# ----------------------------------------------------------------------------
# 四、结构与传热计算子程序
# ----------------------------------------------------------------------------
d_m = (D_OUT + D_IN) / 2.0
r_wall = WALL * D_OUT / (WALL_LAM * d_m)
A_ONE = math.pi * D_OUT * 4.5            # 单根 4.5 m 管的外表面积
C_GAP = PITCH - D_OUT
A_SHELL_FLOW = D_SHELL_IN * C_GAP * B / PITCH
d_e = 4.0 * (0.433 * PITCH ** 2 - 0.3927 * D_OUT ** 2) / (1.5708 * D_OUT)
u_o = Vs_c / A_SHELL_FLOW
Re_o = d_e * u_o * PROP_C['rho'] / PROP_C['mu']
Pr_o = PROP_C['cp'] * 1000.0 * PROP_C['mu'] / PROP_C['lam']
Nu_o0 = 0.36 * Re_o ** 0.55 * Pr_o ** (1.0 / 3.0)


def design(n_tube, tube_l, np_pass=NP):
    """给定管数、管长、管程数，返回传热与压降计算结果"""
    a_prov = n_tube * math.pi * D_OUT * tube_l
    a_flow = (n_tube / np_pass) * math.pi / 4.0 * D_IN ** 2
    u_i = Vs_h / a_flow
    Re_i = PROP_H['rho'] * u_i * D_IN / PROP_H['mu']
    Pr_i = PROP_H['cp'] * 1000.0 * PROP_H['mu'] / PROP_H['lam']
    phi_i = 1.0 - 6.0e5 / Re_i ** 1.8 if Re_i < 1.0e4 else 1.0
    Nu_i = 0.023 * Re_i ** 0.8 * Pr_i ** 0.3 * phi_i

    mu_w_h, mu_w_c = 1.55e-3, 1.00e-3
    for _ in range(60):
        a_i = Nu_i * (PROP_H['mu'] / mu_w_h) ** 0.14 * PROP_H['lam'] / D_IN
        a_o = Nu_o0 * (PROP_C['mu'] / mu_w_c) ** 0.14 * PROP_C['lam'] / d_e
        inv_K = (1.0 / a_o + R_F_C + r_wall + R_F_H * D_OUT / D_IN
                 + D_OUT / (D_IN * a_i))
        K = 1.0 / inv_K
        q = K * dtm
        T_w1 = 50.0 - q * (D_OUT / (D_IN * a_i) + R_F_H * D_OUT / D_IN)
        T_w2 = 15.0 + q * (1.0 / a_o + R_F_C)
        T_w = 0.5 * (T_w1 + T_w2)
        mu_new_h = PROP_H['mu'] * math.exp(0.0193 * (50.0 - T_w))
        mu_new_c = PROP_C['mu'] * math.exp(-0.025 * (T_w - 15.0))
        if abs(mu_new_h - mu_w_h) < 1e-9 and abs(mu_new_c - mu_w_c) < 1e-9:
            break
        mu_w_h, mu_w_c = mu_new_h, mu_new_c

    a_req = Q * 1000.0 / (K * dtm)
    lam_i = 0.3164 / Re_i ** 0.25
    dp_i = (lam_i * tube_l * np_pass / D_IN + 1.5 * np_pass) * \
        PROP_H['rho'] * u_i ** 2 / 2.0
    n_baf = int(tube_l / B) - 1
    dp_o = (math.exp(0.576 - 0.19 * math.log(Re_o)) * (mc / A_SHELL_FLOW) ** 2
            * (n_baf + 1) * D_SHELL_IN / (2.0 * PROP_C['rho'] * d_e))
    return dict(n=n_tube, L=tube_l, np=np_pass, A_prov=a_prov, A_req=a_req,
                margin=(a_prov - a_req) / a_req, K=K, a_i=a_i, a_o=a_o,
                u_i=u_i, Re_i=Re_i, Pr_i=Pr_i, phi_i=phi_i, Nu_i=Nu_i,
                q=q, T_w=T_w, mu_w_h=mu_w_h, mu_w_c=mu_w_c,
                dp_i=dp_i / 1000.0, dp_o=dp_o / 1000.0, n_baf=n_baf,
                a_flow=a_flow, inv_K=inv_K)


# ----------------------------------------------------------------------------
# 五、方案比较与选取
# ----------------------------------------------------------------------------
K_est = 620.0
A_est = Q * 1000.0 / (K_est * dtm)
candidates = []
for n in (32, 36, 40, 44, 48):
    for L in (4.5, 6.0):
        candidates.append(design(n, L))

print('方案比较（4 管程，Φ25×2）')
print('-' * 74)
print(f"{'管数':>4}{'管长':>7}{'面积':>9}{'K':>8}{'需面积':>9}{'裕度%':>8}"
      f"{'Δpi':>9}{'Δpo':>9}")
for c in candidates:
    print(f"{c['n']:>4}{c['L']:>7.1f}{c['A_prov']:>9.2f}{c['K']:>8.1f}"
          f"{c['A_req']:>9.2f}{c['margin']*100:>8.1f}{c['dp_i']:>9.2f}"
          f"{c['dp_o']:>9.2f}")
print('-' * 74)

ok = [c for c in candidates
      if 0.18 <= c['margin'] <= 0.25
      and c['dp_i'] < TASK['dp_tube_max'] and c['dp_o'] < TASK['dp_shell_max']]
sel = ok[0] if ok else min(candidates, key=lambda c: abs(c['margin'] - 0.20))

n_tube, TUBE_L = sel['n'], sel['L']
A_prov, A_req, K = sel['A_prov'], sel['A_req'], sel['K']
margin = sel['margin']
a_i, a_o = sel['a_i'], sel['a_o']
u_i, Re_i, Pr_i = sel['u_i'], sel['Re_i'], sel['Pr_i']
phi_i, Nu_i = sel['phi_i'], sel['Nu_i']
q, T_w = sel['q'], sel['T_w']
mu_w_h, mu_w_c = sel['mu_w_h'], sel['mu_w_c']
dp_i, dp_o = sel['dp_i'], sel['dp_o']
n_baffle = sel['n_baf']
A_TUBE_FLOW = sel['a_flow']
n_est = A_est / (math.pi * D_OUT * 4.5)
n_per_pass = n_tube // NP
inv_Kc = 1.0 / a_o + r_wall + D_OUT / (D_IN * a_i)
K_clean = 1.0 / inv_Kc

# ----------------------------------------------------------------------------
# 六、结构设计
# ----------------------------------------------------------------------------
P_C_SHELL, P_C_TUBE, T_DESIGN = 0.8, 1.0, 80.0
SIGMA_SHELL, SIGMA_TUBE, PHI_WELD = 137.0, 120.0, 0.85
C1, C2 = 0.3, 1.0

delta_shell = P_C_SHELL * D_SHELL_IN * 1000.0 / (
    2.0 * SIGMA_SHELL * PHI_WELD - P_C_SHELL)
delta_shell_d = delta_shell + C1 + C2
delta_head = P_C_SHELL * D_SHELL_IN * 1000.0 / (
    2.0 * SIGMA_SHELL * PHI_WELD - 0.5 * P_C_SHELL)
D_T = 0.300
delta_ts = D_T * 1000.0 * math.sqrt(0.31 * P_C_TUBE / SIGMA_TUBE)
WALL_TS = 32.0

d_open, B_width = 82.0, 164.0
A_need = d_open * delta_shell
A1 = (B_width - d_open) * (WALL_SHELL - delta_shell)

n_baffle_geo = int((TUBE_L * 1000.0 - 2 * 135.0) / (B * 1000.0)) + 1
baffle_cut = 0.25 * D_SHELL_IN * 1000.0

L_shell = TUBE_L + 2 * WALL_TS / 1000.0
w_shell = math.pi * D_SHELL_OUT * WALL_SHELL / 1000.0 * L_shell * 7930.0
a_metal = math.pi / 4.0 * (D_OUT ** 2 - D_IN ** 2)
w_tubes = n_tube * (TUBE_L + 2 * WALL_TS / 1000.0) * a_metal * 7930.0
w_tsheets = 2 * math.pi / 4.0 * 0.440 ** 2 * WALL_TS / 1000.0 * 7930.0
w_heads, w_flange = 2 * 12.0, 2 * 22.0
w_baffle = n_baffle_geo * 0.5
W_empty = (w_shell + w_tubes + w_tsheets + w_heads + w_flange +
           w_baffle) * 1.15
V_water = math.pi / 4.0 * (D_SHELL_IN ** 2 - n_tube * D_OUT ** 2) * L_shell
W_water = V_water * 1000.0
W_full = W_empty + W_water
saddle_reaction = W_full * 9.81 / 2000.0

# 接管流速
v_N1 = Vs_h / (math.pi / 4.0 * 0.050 ** 2)
v_N3 = Vs_c / (math.pi / 4.0 * 0.080 ** 2)

# ----------------------------------------------------------------------------
# 七、辅助设备
# ----------------------------------------------------------------------------
pump_Q = 1.15 * Vs_c * 3600.0
dp_total = dp_o + 8.0 + 45.0 + 5.0
pump_H = 1.1 * dp_total * 1000.0 / (PROP_C['rho'] * 9.81)
Q_chiller = 1.12 * Q
V_tank = 1.5

# ----------------------------------------------------------------------------
# 八、结果输出
# ----------------------------------------------------------------------------
R_ = dict(
    ms=ms, ms_th=ms * 3.6, Q=Q, mc=mc, mc_th=mc * 3.6,
    Vs_h=Vs_h, Vs_c=Vs_c, Vs_h_h=Vs_h * 3600.0, Vs_c_h=Vs_c * 3600.0,
    dt1=dt1, dt2=dt2, dtm_cc=dtm_cc, R=R, P=P, F=F, dtm=dtm,
    K_est=K_est, A_est=A_est, n_est=n_est, n_tube=n_tube, NP=NP,
    n_per_pass=n_per_pass, A_prov=A_prov, A_ONE=math.pi * D_OUT * TUBE_L,
    TUBE_L=TUBE_L,
    u_i=u_i, Re_i=Re_i, Pr_i=Pr_i, phi_i=phi_i, Nu_i=Nu_i, a_i=a_i,
    u_o=u_o, Re_o=Re_o, Pr_o=Pr_o, Nu_o=Nu_o0, a_o=a_o, d_e=d_e,
    A_SHELL_FLOW=A_SHELL_FLOW, A_TUBE_FLOW=A_TUBE_FLOW,
    K=K, K_clean=K_clean, A_req=A_req, margin=margin, q=q,
    T_w=T_w, mu_w_h=mu_w_h, mu_w_c=mu_w_c, ratio_h=PROP_H['mu'] / mu_w_h,
    ratio_c=PROP_C['mu'] / mu_w_c,
    lam_i=0.3164 / Re_i ** 0.25, dp_i=dp_i, dp_o=dp_o, n_baffle=n_baffle,
    n_baffle_geo=n_baffle_geo,
    delta_shell=delta_shell, delta_shell_d=delta_shell_d,
    WALL_SHELL=WALL_SHELL, delta_head=delta_head, delta_ts=delta_ts,
    WALL_TS=WALL_TS, A_need=A_need, A1=A1, d_open=d_open, B_width=B_width,
    L_shell=L_shell * 1000.0, w_shell=w_shell, w_tubes=w_tubes,
    W_empty=W_empty, W_water=W_water, W_full=W_full,
    saddle_reaction=saddle_reaction, baffle_cut=baffle_cut,
    PITCH=PITCH * 1000.0, B=B * 1000.0, D_SHELL_IN=D_SHELL_IN * 1000.0,
    D_OUT=D_OUT * 1000.0, D_IN=D_IN * 1000.0,
    pump_Q=pump_Q, pump_H=pump_H, dp_total=dp_total,
    Q_chiller=Q_chiller, V_tank=V_tank,
    r_wall=r_wall, inv_K=sel['inv_K'], inv_Kc=inv_Kc,
    P_C_SHELL=P_C_SHELL, P_C_TUBE=P_C_TUBE, T_DESIGN=T_DESIGN,
    SIGMA_SHELL=SIGMA_SHELL, SIGMA_TUBE=SIGMA_TUBE,
    v_N1=v_N1, v_N3=v_N3,
)

R_['candidates']=[dict(n=c['n'],A=c['A_prov'],K=c['K'],margin=c['margin'],dp_o=c['dp_o'],L=c['L']) for c in candidates if abs(c['L']-4.5)<1e-9]

with open('results.json', 'w', encoding='utf-8') as fp:
    json.dump({k: (round(v, 6) if isinstance(v, float) else v)
               for k, v in R_.items()}, fp, ensure_ascii=False, indent=2)


def show():
    p = print
    p('=' * 68)
    p('牛奶冷却换热器设计计算   处理量 120 t/d')
    p('=' * 68)
    p(f'牛奶质量流量   ms = {ms:.4f} kg/s = {ms*3.6:.2f} t/h')
    p(f'牛奶体积流量   Vs = {Vs_h*3600:.3f} m3/h')
    p(f'热负荷         Q  = {Q:.2f} kW')
    p(f'盐水质量流量   mc = {mc:.4f} kg/s = {mc*3.6:.2f} t/h = '
      f'{Vs_c*3600:.2f} m3/h')
    p('-' * 68)
    p(f'端部温差       dt1 = {dt1:.1f} K,  dt2 = {dt2:.1f} K')
    p(f"逆流平均温差   dtm' = {dtm_cc:.3f} K")
    p(f'温差参数       R = {R:.3f},  P = {P:.4f},  F = {F:.4f}')
    p(f'有效平均温差   dtm = {dtm:.3f} K')
    p('-' * 68)
    p(f'初估面积       A估 = {A_est:.3f} m2  (K估 = {K_est:.0f})')
    p(f'估算管数       n  = {n_est:.2f} 根')
    p(f'选取方案       n = {n_tube} 根, {NP} 管程, L = {TUBE_L} m')
    p(f'实际面积       A  = {A_prov:.3f} m2')
    p('-' * 68)
    p(f'管程流速       u_i = {u_i:.4f} m/s,  Re = {Re_i:.0f},  Pr = {Pr_i:.3f}')
    p(f'过渡流校正     phi = {phi_i:.4f},  Nu = {Nu_i:.2f}')
    p(f'管程传热系数   ai = {a_i:.1f} W/(m2·K),  mu/muw = {PROP_H["mu"]/mu_w_h:.4f}')
    p(f'壳程流速       u_o = {u_o:.4f} m/s,  Re = {Re_o:.0f},  Pr = {Pr_o:.3f}')
    p(f'当量直径       de = {d_e*1000:.2f} mm,  Nu = {Nu_o0:.2f}')
    p(f'壳程传热系数   ao = {a_o:.1f} W/(m2·K),  mu/muw = {PROP_C["mu"]/mu_w_c:.4f}')
    p('-' * 68)
    p(f'总传热系数     K  = {K:.2f} W/(m2·K),  Kc = {K_clean:.2f} W/(m2·K)')
    p(f'需要面积       A需 = {A_req:.3f} m2,  富裕度 {margin*100:.2f} %')
    p(f'热流密度       q  = {q:.0f} W/m2,  壁温 Tw = {T_w:.2f} ℃')
    p('-' * 68)
    p(f'管程压降       dpi = {dp_i:.3f} kPa   (限值 80 kPa)')
    p(f'壳程压降       dpo = {dp_o:.3f} kPa   (限值 50 kPa)')
    p(f'折流板数量     {n_baffle_geo} 块,  间距 {B*1000:.0f} mm')
    p('-' * 68)
    p(f'筒体计算厚度   {delta_shell:.3f} mm,  设计厚度 {delta_shell_d:.2f} mm '
      f'-> 取 {WALL_SHELL} mm')
    p(f'封头计算厚度   {delta_head:.3f} mm')
    p(f'管板计算厚度   {delta_ts:.2f} mm -> 取 {WALL_TS} mm')
    p(f'开孔补强       A = {A_need:.1f} mm2 < A1 = {A1:.1f} mm2，不需补强圈')
    p(f'设备净重       {W_empty:.0f} kg,  充水重 {W_full:.0f} kg,  '
      f'支座反力 {saddle_reaction:.2f} kN')
    p(f'接管流速       N1/N2 DN50: {v_N1:.3f} m/s,  N3/N4 DN80: {v_N3:.3f} m/s')
    p('-' * 68)
    p(f'盐水泵         Q = {pump_Q:.2f} m3/h,  H = {pump_H:.2f} m')
    p(f'制冷量         {Q_chiller:.1f} kW,  盐水槽 {V_tank} m3')
    p('=' * 68)


class _Tee:
    """同时输出到屏幕和文件"""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)

    def flush(self):
        for st in self.streams:
            st.flush()


if __name__ == '__main__':
    import sys
    with open('运行结果.txt', 'w', encoding='utf-8') as fp:
        old = sys.stdout
        sys.stdout = _Tee(old, fp)
        try:
            show()
        finally:
            sys.stdout = old
    print('计算完成：results.json、运行结果.txt 已更新')
