# -*- coding: utf-8 -*-
r"""
QH41-3 井筒测井数据分析脚本
数据文件: C:\Users\2020\Desktop\QH41-3_well_points.csv
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 中文字体设置
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==================== 1. 数据加载 ====================
print("=" * 60)
print("1. 数据加载")
print("=" * 60)

df = pd.read_csv(
    r"C:\Users\2020\Desktop\QH41-3_well_points.csv",
    sep=",",
    low_memory=False,
)
print(f"数据维度: {df.shape[0]} 行 × {df.shape[1]} 列")
print(f"列名列表:\n{df.columns.tolist()}")

# ==================== 2. 数据概览 ====================
print("\n" + "=" * 60)
print("2. 基本信息")
print("=" * 60)

print(f"井名: {df['well_id'].unique()[0]}")
print(f"测深 (MD) 范围: {df['MD'].min():.2f} ~ {df['MD'].max():.2f} m")
print(f"垂深 (TVD) 范围: {df['TVD'].min():.2f} ~ {df['TVD'].max():.2f} m")
print(f"井斜 (INCL) 范围: {df['INCL'].min():.2f}° ~ {df['INCL'].max():.2f}°")
print(f"方位角 (AZIM_GN) 范围: {df['AZIM_GN'].min():.2f}° ~ {df['AZIM_GN'].max():.2f}°")

# 坐标
print(f"\n井口坐标 X: {df['X'].iloc[0]:.2f}, Y: {df['Y'].iloc[0]:.2f}, Z: {df['Z'].iloc[0]:.2f}")

# ==================== 3. 缺失值分析 ====================
print("\n" + "=" * 60)
print("3. 缺失值分析 (有效数据占比)")
print("=" * 60)

# 选取关键列
key_cols = [
    "MD", "TVD", "INCL", "AZIM_GN",
    "PERM", "POR", "RT", "SH", "GR", "RHOB", "SP", "SW",
    "AC", "DTSM", "QT",
    "UCS", "YME_DYN", "YME_STA", "PR_DYN", "PR_STA",
    "PPRS", "PPRS_2024", "PPRS_BOWERS",
    "SHMIN_PHS1", "SHMAX_PHS", "SHMIN_2024", "SHMAX_2024", "SVERTICAL_2024",
    "CMW_KICK", "CMW_LOSS", "CMW_MAX_MTS", "CMW_MIN_MC",
    "Fracability", "SOG",
    "VpVs", "LITHOLOGIES",
]

available_cols = [c for c in key_cols if c in df.columns]
missing_info = []
for col in available_cols:
    valid = df[col].replace("", np.nan).notna().sum()
    pct = valid / len(df) * 100
    missing_info.append({"列名": col, "有效值": valid, "有效率(%)": round(pct, 1)})

missing_df = pd.DataFrame(missing_info)
missing_df = missing_df.sort_values("有效率(%)", ascending=False)
print(missing_df.to_string(index=False))

# ==================== 4. 关键参数统计 ====================
print("\n" + "=" * 60)
print("4. 关键岩石物理参数统计")
print("=" * 60)

stat_cols = []
for c in ["POR", "PERM", "RT", "SH", "GR", "RHOB", "SW", "UCS",
           "YME_DYN", "YME_STA", "PR_DYN", "PR_STA",
           "VpVs", "AC", "QT", "DTSM",
           "SHMIN_PHS1", "SHMAX_PHS", "PPRS"]:
    if c in df.columns:
        stat_cols.append(c)

stat_data = {}
for col in stat_cols:
    ser = pd.to_numeric(df[col], errors="coerce")
    valid = ser.dropna()
    if len(valid) > 0:
        stat_data[col] = [
            len(valid),
            round(valid.mean(), 4),
            round(valid.std(), 4),
            round(valid.min(), 4),
            round(valid.quantile(0.25), 4),
            round(valid.quantile(0.50), 4),
            round(valid.quantile(0.75), 4),
            round(valid.max(), 4),
        ]
    else:
        stat_data[col] = [0] + ["N/A"] * 7

stat_df = pd.DataFrame(
    stat_data,
    index=["样本数", "均值", "标准差", "最小值", "P25", "P50(中位数)", "P75", "最大值"],
).T
print(stat_df.to_string())

# ==================== 5. 岩性分布 ====================
print("\n" + "=" * 60)
print("5. 岩性 (LITHOLOGIES) 分布")
print("=" * 60)

if "LITHOLOGIES" in df.columns:
    litho = df["LITHOLOGIES"].replace("", np.nan).dropna()
    if len(litho) > 0:
        litho_counts = litho.value_counts().head(15)
        for name, cnt in litho_counts.items():
            print(f"  {name}: {cnt} ({cnt / len(df) * 100:.1f}%)")
    else:
        print("  岩性列无有效数据")

# ==================== 6. 孔隙度/渗透率分析 ====================
print("\n" + "=" * 60)
print("6. 孔渗分布分析")
print("=" * 60)

for col_name, unit in [("POR", "v/v"), ("PERM", "mD"), ("SH", "v/v")]:
    if col_name in df.columns:
        ser = pd.to_numeric(df[col_name], errors="coerce").dropna()
        if len(ser) > 0:
            print(f"\n{col_name} ({unit}):")
            cnt = int((ser <= 0.01).sum())
            pct = (ser <= 0.01).sum() / len(ser) * 100
            print(f"  0~0.01: {cnt:>6} ({pct:.1f}%)")
            if col_name == "PERM":
                for lo, hi in [(0.01, 0.1), (0.1, 1), (1, 10)]:
                    cnt = int(((ser > lo) & (ser <= hi)).sum())
                    pct = ((ser > lo) & (ser <= hi)).sum() / len(ser) * 100
                    print(f"  {lo}~{hi}: {cnt:>6} ({pct:.1f}%)")
                cnt = int((ser > 10).sum())
                pct = (ser > 10).sum() / len(ser) * 100
                print(f"  >10: {cnt:>6} ({pct:.1f}%)")

# ==================== 7. 地应力分析 ====================
print("\n" + "=" * 60)
print("7. 地应力分析")
print("=" * 60)

stress_cols_map = {
    "SHMAX_PHS": "最大水平主应力 (SHmax)",
    "SHMIN_PHS1": "最小水平主应力 (SHmin)",
    "SVERTICAL_2024": "垂向应力 (Sv)",
    "PPRS": "孔隙压力 (Pp)",
}
for col, label in stress_cols_map.items():
    if col in df.columns:
        ser = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(ser) > 0:
            print(f"  {label}: 均值={ser.mean():.2f}, 范围=[{ser.min():.2f}, {ser.max():.2f}]")

# 应力差异系数
if all(c in df.columns for c in ["SHMAX_PHS", "SHMIN_PHS1"]):
    shmax = pd.to_numeric(df["SHMAX_PHS"], errors="coerce")
    shmin = pd.to_numeric(df["SHMIN_PHS1"], errors="coerce")
    valid_mask = shmax.notna() & shmin.notna() & (shmin > 0)
    if valid_mask.sum() > 0:
        dsh = (shmax[valid_mask] - shmin[valid_mask]) / shmin[valid_mask]
        print(f"\n  应力差异系数 (SHmax-SHmin)/SHmin: 均值={dsh.mean():.3f}, 范围=[{dsh.min():.3f}, {dsh.max():.3f}]")

# ==================== 8. 泥浆窗口分析 ====================
print("\n" + "=" * 60)
print("8. 泥浆安全窗口分析")
print("=" * 60)

for col, label in [
    ("CMW_KICK", "井涌压力"),
    ("CMW_LOSS", "漏失压力"),
    ("CMW_MAX_MTS", "最大泥浆当量"),
    ("CMW_MIN_MC", "最小泥浆当量"),
]:
    if col in df.columns:
        ser = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(ser) > 0:
            print(f"  {label}: 均值={ser.mean():.2f}, 范围=[{ser.min():.2f}, {ser.max():.2f}]")

# 安全窗口宽度
if "CMW_LOSS" in df.columns and "CMW_KICK" in df.columns:
    cmw_loss = pd.to_numeric(df["CMW_LOSS"], errors="coerce")
    cmw_kick = pd.to_numeric(df["CMW_KICK"], errors="coerce")
    valid = cmw_loss.notna() & cmw_kick.notna()
    if valid.sum() > 0:
        window = cmw_loss[valid] - cmw_kick[valid]
        print(f"\n  安全窗口宽度 (CMW_LOSS - CMW_KICK):")
        print(f"    均值={window.mean():.3f}, 最小值={window.min():.3f}, 最大值={window.max():.3f}")
        print(f"    窗口<0.1 的深度点数: {(window < 0.1).sum()} ({(window < 0.1).sum() / len(window) * 100:.1f}%)")

# ==================== 9. 可压性分析 ====================
print("\n" + "=" * 60)
print("9. 可压性 (Fracability) 分析")
print("=" * 60)

if "Fracability" in df.columns:
    frac = pd.to_numeric(df["Fracability"], errors="coerce").dropna()
    if len(frac) > 0:
        print(f"  样本数: {len(frac)}")
        print(f"  均值={frac.mean():.3f}, 标准差={frac.std():.3f}")
        print(f"  范围: [{frac.min():.3f}, {frac.max():.3f}]")
        # 分级
        low = (frac < 0.3).sum()
        mid = ((frac >= 0.3) & (frac < 0.6)).sum()
        high = (frac >= 0.6).sum()
        print(f"  低可压性 (<0.3): {low} ({low / len(frac) * 100:.1f}%)")
        print(f"  中等可压性 (0.3-0.6): {mid} ({mid / len(frac) * 100:.1f}%)")
        print(f"  高可压性 (>=0.6): {high} ({high / len(frac) * 100:.1f}%)")

# ==================== 10. 弹性参数分析 ====================
print("\n" + "=" * 60)
print("10. 岩石力学弹性参数")
print("=" * 60)

for col, label, unit in [
    ("YME_DYN", "动态杨氏模量", "GPa"),
    ("YME_STA", "静态杨氏模量", "GPa"),
    ("PR_DYN", "动态泊松比", ""),
    ("PR_STA", "静态泊松比", ""),
    ("UCS", "单轴抗压强度", "MPa"),
]:
    if col in df.columns:
        ser = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(ser) > 0:
            print(f"  {label} ({unit}): 均值={ser.mean():.2f}, 范围=[{ser.min():.2f}, {ser.max():.2f}]")

# ==================== 11. SOG 含气饱和度 ====================
print("\n" + "=" * 60)
print("11. 含气饱和度 (SOG) 分析")
print("=" * 60)

if "SOG" in df.columns:
    sog = pd.to_numeric(df["SOG"], errors="coerce").dropna()
    if len(sog) > 0:
        gas_bearing = (sog > 0.1).sum()
        print(f"  样本数: {len(sog)}")
        print(f"  SOG 均值={sog.mean():.3f}, 中位数={sog.median():.3f}")
        print(f"  范围: [{sog.min():.3f}, {sog.max():.3f}]")
        print(f"  含气层段 (SOG>0.1): {gas_bearing} 点 ({gas_bearing / len(sog) * 100:.1f}%)")
        if gas_bearing > 0:
            gas_data = df.loc[pd.to_numeric(df["SOG"], errors="coerce") > 0.1, "TVD"].dropna()
            if len(gas_data) > 0:
                print(f"  含气层垂深范围: {gas_data.min():.2f} ~ {gas_data.max():.2f} m")

print("\n" + "=" * 60)
print("分析完成")
print("=" * 60)

# ==================== 12. 孔隙度沿井深变化图 ====================
print("\n正在绘制孔隙度-井深剖面图...")

por = pd.to_numeric(df["POR"], errors="coerce")
tvd = pd.to_numeric(df["TVD"], errors="coerce")
gr = pd.to_numeric(df["GR"], errors="coerce")
perm = pd.to_numeric(df["PERM"], errors="coerce")
sog = pd.to_numeric(df["SOG"], errors="coerce")

mask = por.notna() & tvd.notna()
tvd_valid = tvd[mask]
por_valid = por[mask]

fig, axes = plt.subplots(1, 3, figsize=(14, 12), sharey=True)

# ---- 子图1: 孔隙度 ----
axes[0].plot(por_valid, tvd_valid, color="royalblue", linewidth=0.6, alpha=0.85)
axes[0].fill_betweenx(tvd_valid, por_valid, 0, color="royalblue", alpha=0.12)
axes[0].set_xlabel("POR (孔隙度) [%]", fontsize=11)
axes[0].set_ylabel("TVD (垂深) [m]", fontsize=11)
axes[0].set_xlim(por_valid.min() - 1, por_valid.max() + 1)
axes[0].invert_yaxis()
axes[0].grid(True, alpha=0.3)
axes[0].set_title("孔隙度 POR", fontsize=12, fontweight="bold")

# ---- 子图2: 渗透率 (对数) ----
mask2 = perm.notna() & tvd.notna()
tvd_p = tvd[mask2]
perm_p = perm[mask2]
axes[1].semilogx(perm_p, tvd_p, color="forestgreen", linewidth=0.6, alpha=0.85)
axes[1].fill_betweenx(tvd_p, perm_p.min(), perm_p, color="forestgreen", alpha=0.12)
axes[1].set_xlabel("PERM (渗透率) [mD]", fontsize=11)
axes[1].set_xlim(perm_p.min(), perm_p.max())
axes[1].grid(True, alpha=0.3)
axes[1].set_title("渗透率 PERM (对数)", fontsize=12, fontweight="bold")

# ---- 子图3: GR ----
mask3 = gr.notna() & tvd.notna()
tvd_g = tvd[mask3]
gr_g = gr[mask3]
axes[2].plot(gr_g, tvd_g, color="darkorange", linewidth=0.6, alpha=0.85)
axes[2].fill_betweenx(tvd_g, 0, gr_g, color="darkorange", alpha=0.12)
axes[2].set_xlabel("GR (自然伽马) [API]", fontsize=11)
axes[2].set_xlim(gr_g.min() - 5, gr_g.max() + 5)
axes[2].grid(True, alpha=0.3)
axes[2].set_title("自然伽马 GR", fontsize=12, fontweight="bold")

fig.suptitle("QH41-3 井测井属性沿井深剖面图", fontsize=15, fontweight="bold", y=1.01)

output_path = r"d:\pandas练习\QH41-3_well_profile.png"
plt.tight_layout()
plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="white")
plt.close()

print(f"图片已保存至: {output_path}")
