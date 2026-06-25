# -*- coding: utf-8 -*-
"""
加工流程表 — 多因子线性回归 & 非线性回归分析 + Matplotlib可视化 + MySQL上传
Y = 价格
X = 元件总数, 工序时间, 外壳材质(编码)
"""
import sys
import io
# Fix Windows GBK encoding issues
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib import rcParams

# ==================== 0. 中文与全局配置 ====================
rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False
plt.rcParams.update({'figure.max_open_warning': 0})

from sklearn.model_selection import cross_val_score, KFold
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, PolynomialFeatures, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.feature_selection import f_regression
import statsmodels.api as sm

# ==================== 1. 数据加载与预处理 ====================
print("=" * 60)
print("STEP 1: 数据加载与预处理")
print("=" * 60)

df = pd.read_excel('加工流程表.xlsx')
print(f"原始数据: {df.shape[0]} 行 x {df.shape[1]} 列")
print(f"列名: {df.columns.tolist()}")
print(f"\n前5行:\n{df.head()}")

# 定义变量
y = df['价格'].values
X_raw = df[['元件总数', '工序时间（mins）', '外壳材质']].copy()

# One-Hot 编码外壳材质
ohe = OneHotEncoder(sparse_output=False, drop='first')
material_encoded = ohe.fit_transform(X_raw[['外壳材质']])
material_names = ohe.get_feature_names_out(['外壳材质'])
print(f"\n外壳材质 One-Hot 编码 (drop='first'): {material_names.tolist()}")
print(f"基准类别: {ohe.categories_[0][0]}")

# 构建特征矩阵
X_num = X_raw[['元件总数', '工序时间（mins）']].values
X = np.hstack([X_num, material_encoded])
feature_names = ['元件总数', '工序时间（mins）'] + list(material_names)
print(f"特征矩阵: {X.shape}, 特征名: {feature_names}")

# 标准化 (用于系数可比性)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
y_scaler = StandardScaler()
y_scaled = y_scaler.fit_transform(y.reshape(-1, 1)).ravel()

print(f"Y 统计: mean={y.mean():.1f}, std={y.std():.1f}, min={y.min()}, max={y.max()}")
print(f"X 各特征统计:\n{pd.DataFrame(X, columns=feature_names).describe()}")

# ==================== 2. 多元线性回归 (Statsmodels) ====================
print("\n" + "=" * 60)
print("STEP 2: 多元线性回归分析")
print("=" * 60)

# Statsmodels OLS (完整统计推断)
X_sm = sm.add_constant(X)
model_sm = sm.OLS(y, X_sm).fit()
print(model_sm.summary())

# 提取关键指标
r2_linear = model_sm.rsquared
adj_r2_linear = model_sm.rsquared_adj
aic_linear = model_sm.aic
bic_linear = model_sm.bic
mse_linear = mean_squared_error(y, model_sm.predict(X_sm))
mae_linear = mean_absolute_error(y, model_sm.predict(X_sm))
rmse_linear = np.sqrt(mse_linear)

print(f"\n--- 线性回归核心指标 ---")
print(f"R^2 = {r2_linear:.4f}")
print(f"Adjusted R^2 = {adj_r2_linear:.4f}")
print(f"AIC = {aic_linear:.2f}")
print(f"BIC = {bic_linear:.2f}")
print(f"MSE = {mse_linear:.2f}")
print(f"RMSE = {rmse_linear:.2f}")
print(f"MAE = {mae_linear:.2f}")

# 系数解读
print(f"\n--- 回归系数 (原始尺度) ---")
for name, coef in zip(['const'] + feature_names, model_sm.params):
    pval = model_sm.pvalues[model_sm.params.index[list(model_sm.params).index(coef)] if 'const' in str(type(name)) else list(model_sm.params).index(model_sm.params[list(model_sm.params).index(coef)])]
print(f"  const: {model_sm.params[0]:.4f} (p={model_sm.pvalues[0]:.4f})")
for i, name in enumerate(feature_names):
    print(f"  {name}: {model_sm.params[i+1]:.4f} (p={model_sm.pvalues[i+1]:.6f})")

# VIF 多重共线性诊断
from statsmodels.stats.outliers_influence import variance_inflation_factor
print(f"\n--- VIF 多重共线性诊断 (VIF>10 表示严重共线性) ---")
for i, name in enumerate(['const'] + feature_names):
    vif = variance_inflation_factor(X_sm, i)
    flag = " [WARN]️ 高共线性!" if vif > 10 else ""
    print(f"  {name}: VIF = {vif:.2f}{flag}")

# 交叉验证
lr_cv = LinearRegression()
cv_scores = cross_val_score(lr_cv, X, y, cv=KFold(n_splits=5, shuffle=True, random_state=42), scoring='r2')
print(f"\n--- 5-Fold 交叉验证 R^2 ---")
print(f"  各折: {np.round(cv_scores, 4)}")
print(f"  均值: {cv_scores.mean():.4f} +/- {cv_scores.std():.4f}")

# ==================== 3. 非线性回归 ====================
print("\n" + "=" * 60)
print("STEP 3: 非线性回归分析 (多项式 / 指数 / 对数)")
print("=" * 60)

results = {'线性回归': {'R^2': r2_linear, 'Adj R^2': adj_r2_linear, 'AIC': aic_linear,
                        'BIC': bic_linear, 'MSE': mse_linear, 'RMSE': rmse_linear, 'MAE': mae_linear,
                        'model': model_sm, 'type': 'linear'}}

# --- 3a. 多项式回归 (degree=2, 3) ---
for degree in [2, 3]:
    print(f"\n--- 多项式回归 (degree={degree}) ---")
    poly = PolynomialFeatures(degree=degree, include_bias=False)
    X_poly = poly.fit_transform(X)
    poly_feature_names = poly.get_feature_names_out(feature_names)
    print(f"  特征数: {X_poly.shape[1]}")

    X_poly_sm = sm.add_constant(X_poly)
    model_poly = sm.OLS(y, X_poly_sm).fit()
    r2_p = model_poly.rsquared
    adj_r2_p = model_poly.rsquared_adj
    aic_p = model_poly.aic
    bic_p = model_poly.bic
    mse_p = mean_squared_error(y, model_poly.predict(X_poly_sm))
    
    print(f"  R^2 = {r2_p:.4f}, Adj R^2 = {adj_r2_p:.4f}, AIC = {aic_p:.2f}, BIC = {bic_p:.2f}")
    print(f"  MSE = {mse_p:.2f}, RMSE = {np.sqrt(mse_p):.2f}")
    
    # 交叉验证
    cv_p = cross_val_score(LinearRegression(), X_poly, y, cv=KFold(5, shuffle=True, random_state=42), scoring='r2')
    print(f"  CV R^2: {cv_p.mean():.4f} +/- {cv_p.std():.4f}")
    
    results[f'多项式(d={degree})'] = {'R^2': r2_p, 'Adj R^2': adj_r2_p, 'AIC': aic_p,
                                       'BIC': bic_p, 'MSE': mse_p, 'RMSE': np.sqrt(mse_p),
                                       'MAE': mean_absolute_error(y, model_poly.predict(X_poly_sm)),
                                       'model': model_poly, 'type': 'polynomial', 'degree': degree,
                                       'poly': poly}

# --- 3b. 指数模型: ln(Y) ~ X ---
print(f"\n--- 指数模型: ln(价格) ~ 元件总数 + 工序时间 + 材质 ---")
y_log = np.log(y)
X_exp_sm = sm.add_constant(X)
model_exp = sm.OLS(y_log, X_exp_sm).fit()
print(model_exp.summary())

# 预测还原
y_pred_exp_log = model_exp.predict(X_exp_sm)
y_pred_exp = np.exp(y_pred_exp_log)
r2_exp = r2_score(y, y_pred_exp)
mse_exp = mean_squared_error(y, y_pred_exp)
aic_exp = model_exp.aic  # 注意这是对log(Y)的AIC
bic_exp = model_exp.bic

print(f"  R^2 (还原后) = {r2_exp:.4f}")
print(f"  MSE = {mse_exp:.2f}, RMSE = {np.sqrt(mse_exp):.2f}")
print(f"  MAE = {mean_absolute_error(y, y_pred_exp):.2f}")

results['指数模型'] = {'R^2': r2_exp, 'Adj R^2': model_exp.rsquared_adj, 'AIC': aic_exp,
                        'BIC': bic_exp, 'MSE': mse_exp, 'RMSE': np.sqrt(mse_exp),
                        'MAE': mean_absolute_error(y, y_pred_exp),
                        'model': model_exp, 'type': 'exponential'}

# --- 3c. 对数模型: Y ~ ln(X_num) + material ---
print(f"\n--- 对数模型: 价格 ~ ln(元件总数) + ln(工序时间) + 材质 ---")
X_num_log = np.log(X_num)
X_log = np.hstack([X_num_log, material_encoded])
feature_names_log = ['ln(元件总数)', 'ln(工序时间)'] + list(material_names)

X_log_sm = sm.add_constant(X_log)
model_log = sm.OLS(y, X_log_sm).fit()
print(model_log.summary())

r2_log = model_log.rsquared
adj_r2_log = model_log.rsquared_adj
aic_log = model_log.aic
bic_log = model_log.bic
mse_log = mean_squared_error(y, model_log.predict(X_log_sm))

print(f"  R^2 = {r2_log:.4f}, Adj R^2 = {adj_r2_log:.4f}")
print(f"  AIC = {aic_log:.2f}, BIC = {bic_log:.2f}")
print(f"  MSE = {mse_log:.2f}, RMSE = {np.sqrt(mse_log):.2f}")
print(f"  MAE = {mean_absolute_error(y, model_log.predict(X_log_sm)):.2f}")

cv_log = cross_val_score(LinearRegression(), X_log, y, cv=KFold(5, shuffle=True, random_state=42), scoring='r2')
print(f"  CV R^2: {cv_log.mean():.4f} +/- {cv_log.std():.4f}")

results['对数模型'] = {'R^2': r2_log, 'Adj R^2': adj_r2_log, 'AIC': aic_log,
                       'BIC': bic_log, 'MSE': mse_log, 'RMSE': np.sqrt(mse_log),
                       'MAE': mean_absolute_error(y, model_log.predict(X_log_sm)),
                       'model': model_log, 'type': 'logarithmic'}

# ==================== 4. 模型综合对比 ====================
print("\n" + "=" * 60)
print("STEP 4: 模型综合对比")
print("=" * 60)

comparison_df = pd.DataFrame({
    '模型': list(results.keys()),
    'R^2': [results[k]['R^2'] for k in results],
    'Adj R^2': [results[k]['Adj R^2'] for k in results],
    'AIC': [results[k]['AIC'] for k in results],
    'BIC': [results[k]['BIC'] for k in results],
    'MSE': [results[k]['MSE'] for k in results],
    'RMSE': [results[k]['RMSE'] for k in results],
    'MAE': [results[k]['MAE'] for k in results],
})
comparison_df = comparison_df.sort_values('R^2', ascending=False).reset_index(drop=True)
print(comparison_df.to_string(index=False))

# 确定最佳模型
best_model_name = comparison_df.iloc[0]['模型']
print(f"\n*** 最佳模型: {best_model_name} (R^2={comparison_df.iloc[0]['R^2']:.4f})")

# ==================== 5. Matplotlib 可视化 ====================
print("\n" + "=" * 60)
print("STEP 5: Matplotlib 可视化")
print("=" * 60)

# 颜色方案
colors = ['#2196F3', '#FF5722', '#4CAF50', '#FFC107', '#9C27B0', '#00BCD4']

# --- 图1: 各模型 R^2 / Adj R^2 / RMSE 对比柱状图 ---
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
metrics = ['R^2', 'Adj R^2', 'RMSE']
for ax, metric in zip(axes, metrics):
    vals = [results[m][metric] for m in comparison_df['模型']]
    bars = ax.bar(range(len(vals)), vals, color=colors[:len(vals)], edgecolor='white', linewidth=1.2)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(comparison_df['模型'], rotation=20, ha='right', fontsize=9)
    ax.set_title(f'{metric} 对比', fontsize=14, fontweight='bold')
    ax.set_ylabel(metric)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + (max(vals)*0.01),
                f'{v:.4f}', ha='center', va='bottom', fontsize=8, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
fig.suptitle('回归模型核心指标对比', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('charts/fig1_model_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print("  [OK] charts/fig1_model_comparison.png")

# --- 图2: 实际值 vs 预测值 散点图 (4个子图) ---
fig, axes = plt.subplots(2, 2, figsize=(14, 12))
axes = axes.flatten()
plot_models = ['线性回归', '多项式(d=2)', '指数模型', '对数模型']

for ax, mname in zip(axes, plot_models):
    info = results[mname]
    if info['type'] == 'linear':
        y_pred = info['model'].predict(sm.add_constant(X))
    elif info['type'] == 'polynomial':
        X_t = info['poly'].transform(X)
        y_pred = info['model'].predict(sm.add_constant(X_t))
    elif info['type'] == 'exponential':
        y_pred = np.exp(info['model'].predict(sm.add_constant(X)))
    elif info['type'] == 'logarithmic':
        X_t = np.hstack([np.log(X_num), material_encoded])
        y_pred = info['model'].predict(sm.add_constant(X_t))
    
    r2_val = info['R^2']
    ax.scatter(y, y_pred, c='#2196F3', s=60, alpha=0.7, edgecolors='white', linewidth=0.5)
    ax.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', linewidth=1.5, label='y = ŷ')
    ax.set_xlabel('实际价格', fontsize=11)
    ax.set_ylabel('预测价格', fontsize=11)
    ax.set_title(f'{mname}\nR^2 = {r2_val:.4f}', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    # 添加误差带
    errors = y_pred - y
    ax.fill_between(sorted(y), 
                     sorted(y) + np.sort(errors)[::-1] if len(errors)>0 else sorted(y),
                     sorted(y), alpha=0.1, color='red')

fig.suptitle('实际值 vs 预测值 对比', fontsize=16, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig('charts/fig2_actual_vs_predicted.png', dpi=150, bbox_inches='tight')
plt.close()
print("  [OK] charts/fig2_actual_vs_predicted.png")

# --- 图3: 残差诊断图 (最佳模型) ---
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
info = results[best_model_name]
if info['type'] == 'linear':
    y_pred = info['model'].predict(sm.add_constant(X))
elif info['type'] == 'polynomial':
    X_t = info['poly'].transform(X)
    y_pred = info['model'].predict(sm.add_constant(X_t))
elif info['type'] == 'exponential':
    y_pred = np.exp(info['model'].predict(sm.add_constant(X)))
elif info['type'] == 'logarithmic':
    X_t = np.hstack([np.log(X_num), material_encoded])
    y_pred = info['model'].predict(sm.add_constant(X_t))

residuals = y - y_pred
std_residuals = residuals / np.std(residuals)

# Q-Q plot
import scipy.stats as stats
ax = axes[0, 0]
stats.probplot(residuals, dist="norm", plot=ax)
ax.set_title(f'Q-Q Plot — 残差正态性检验\n({best_model_name})', fontsize=12, fontweight='bold')
ax.get_lines()[0].set_markerfacecolor('#2196F3')
ax.get_lines()[0].set_markeredgecolor('white')
ax.get_lines()[1].set_color('#FF5722')
ax.grid(alpha=0.3)

# 残差 vs 拟合值
ax = axes[0, 1]
ax.scatter(y_pred, residuals, c='#4CAF50', s=50, alpha=0.7, edgecolors='white')
ax.axhline(y=0, color='red', linestyle='--', linewidth=1.5)
ax.set_xlabel('拟合值', fontsize=11)
ax.set_ylabel('残差', fontsize=11)
ax.set_title('残差 vs 拟合值 (同方差性检验)', fontsize=12, fontweight='bold')
ax.grid(alpha=0.3)
# Loess-like smooth
from numpy.polynomial.polynomial import polyfit
if len(y_pred) > 3:
    z = np.polyfit(y_pred, residuals, 2)
    p = np.poly1d(z)
    x_sort = np.sort(y_pred)
    ax.plot(x_sort, p(x_sort), 'orange', linewidth=2, label='趋势线')
    ax.legend(fontsize=9)

# 标准化残差分布直方图
ax = axes[1, 0]
ax.hist(std_residuals, bins=8, color='#FFC107', edgecolor='white', alpha=0.8, density=True)
x_range = np.linspace(-3, 3, 100)
ax.plot(x_range, stats.norm.pdf(x_range, 0, 1), 'r-', linewidth=2, label='N(0,1)')
ax.set_xlabel('标准化残差', fontsize=11)
ax.set_ylabel('密度', fontsize=11)
ax.set_title('标准化残差分布', fontsize=12, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

# Cook's Distance (影响点诊断)
ax = axes[1, 1]
if info['type'] == 'linear':
    influence = info['model'].get_influence()
    cooks_d = influence.cooks_distance[0]
    ax.stem(range(len(cooks_d)), cooks_d, linefmt='#2196F3-', markerfmt='o', basefmt=' ')
    ax.axhline(y=4/len(y), color='red', linestyle='--', linewidth=1.5, label=f'阈值 (4/n={4/len(y):.3f})')
    ax.set_xlabel('样本序号', fontsize=11)
    ax.set_ylabel("Cook's Distance", fontsize=11)
    ax.set_title("Cook's Distance — 影响点诊断", fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
else:
    ax.text(0.5, 0.5, "Cook's D 仅适用于 OLS", transform=ax.transAxes, ha='center', fontsize=14)
    ax.set_title("Cook's Distance — 不适用", fontsize=12)
ax.grid(alpha=0.3)

fig.suptitle(f'残差诊断 — 最佳模型: {best_model_name}', fontsize=16, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig('charts/fig3_residual_diagnostics.png', dpi=150, bbox_inches='tight')
plt.close()
print("  [OK] charts/fig3_residual_diagnostics.png")

# --- 图4: 特征重要性 / 系数对比 ---
fig, ax = plt.subplots(figsize=(12, 6))
# 使用标准化后的线性回归系数
from sklearn.linear_model import LinearRegression as LR
lr_scaled = LR().fit(X_scaled, y_scaled)
coefs = lr_scaled.coef_
coef_names = feature_names
# 按绝对值排序
idx = np.argsort(np.abs(coefs))[::-1]
bar_colors = ['#FF5722' if c > 0 else '#2196F3' for c in coefs[idx]]
bars = ax.barh(range(len(idx)), coefs[idx], color=bar_colors, edgecolor='white', linewidth=1.2)
ax.set_yticks(range(len(idx)))
ax.set_yticklabels([coef_names[i] for i in idx], fontsize=11)
ax.set_xlabel('标准化回归系数 (Beta)', fontsize=12)
ax.set_title('特征重要性排序 (标准化线性回归系数)', fontsize=14, fontweight='bold')
ax.axvline(x=0, color='black', linewidth=0.8)
for bar, v in zip(bars, coefs[idx]):
    ax.text(bar.get_width() + (0.02 if v>0 else -0.02), bar.get_y() + bar.get_height()/2.,
            f'{v:.4f}', va='center', fontsize=10, fontweight='bold',
            ha='left' if v > 0 else 'right')
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig('charts/fig4_feature_importance.png', dpi=150, bbox_inches='tight')
plt.close()
print("  [OK] charts/fig4_feature_importance.png")

# --- 图5: 3D 回归超平面 (线性回归) ---
from mpl_toolkits.mplot3d import Axes3D
fig = plt.figure(figsize=(12, 9))
ax = fig.add_subplot(111, projection='3d')

# 在两个数值特征上展示
x1 = X[:, 0]  # 元件总数
x2 = X[:, 1]  # 工序时间

# 选取基准材质类别 (ABS工程塑料，即所有dummy=0) 的数据点
mask_base = (material_encoded.sum(axis=1) == 0)
x1_base = x1[mask_base]
x2_base = x2[mask_base]
y_base = y[mask_base]

# 所有点
sc = ax.scatter(x1, x2, y, c=y, cmap='viridis', s=50, alpha=0.8, edgecolors='white', linewidth=0.3)

# 拟合平面 (线性回归的偏效应)
lr_full = LR().fit(X, y)
x1_grid, x2_grid = np.meshgrid(np.linspace(x1.min(), x1.max(), 20),
                                np.linspace(x2.min(), x2.max(), 20))
# 为基准材质构建网格 (dummy全0)
mat_grid = np.zeros((x1_grid.ravel().shape[0], material_encoded.shape[1]))
X_grid = np.column_stack([x1_grid.ravel(), x2_grid.ravel(), mat_grid])
y_grid = lr_full.predict(X_grid).reshape(x1_grid.shape)

ax.plot_surface(x1_grid, x2_grid, y_grid, alpha=0.3, cmap='coolwarm')
ax.set_xlabel('元件总数', fontsize=11)
ax.set_ylabel('工序时间 (mins)', fontsize=11)
ax.set_zlabel('价格', fontsize=11)
ax.set_title('3D 回归超平面\n(基准材质: ABS工程塑料, 颜色=价格)', fontsize=14, fontweight='bold')
fig.colorbar(sc, ax=ax, shrink=0.5, aspect=20, label='价格')
plt.tight_layout()
plt.savefig('charts/fig5_3d_regression_plane.png', dpi=150, bbox_inches='tight')
plt.close()
print("  [OK] charts/fig5_3d_regression_plane.png")

# --- 图6: 综合Dashboard大图 ---
fig = plt.figure(figsize=(20, 14))
gs = fig.add_gridspec(3, 3, hspace=0.35, wspace=0.3)

# (0,0): R^2对比
ax0 = fig.add_subplot(gs[0, 0])
vals = [results[m]['R^2'] for m in comparison_df['模型']]
bars = ax0.bar(comparison_df['模型'], vals, color=colors[:len(vals)], edgecolor='white')
ax0.set_title('R^2 对比', fontsize=12, fontweight='bold')
ax0.set_xticklabels(comparison_df['模型'], rotation=30, ha='right', fontsize=8)
for b, v in zip(bars, vals): ax0.text(b.get_x()+b.get_width()/2., b.get_height()+0.01, f'{v:.4f}', ha='center', fontsize=8)
ax0.grid(axis='y', alpha=0.3)

# (1,0): RMSE对比
ax1 = fig.add_subplot(gs[1, 0])
vals = [results[m]['RMSE'] for m in comparison_df['模型']]
bars = ax1.bar(comparison_df['模型'], vals, color=colors[:len(vals)], edgecolor='white')
ax1.set_title('RMSE 对比', fontsize=12, fontweight='bold')
ax1.set_xticklabels(comparison_df['模型'], rotation=30, ha='right', fontsize=8)
for b, v in zip(bars, vals): ax1.text(b.get_x()+b.get_width()/2., b.get_height()+10, f'{v:.0f}', ha='center', fontsize=8)
ax1.grid(axis='y', alpha=0.3)

# (2,0): Adj R^2对比
ax2 = fig.add_subplot(gs[2, 0])
vals = [results[m]['Adj R^2'] for m in comparison_df['模型']]
bars = ax2.bar(comparison_df['模型'], vals, color=colors[:len(vals)], edgecolor='white')
ax2.set_title('Adj R^2 对比', fontsize=12, fontweight='bold')
ax2.set_xticklabels(comparison_df['模型'], rotation=30, ha='right', fontsize=8)
for b, v in zip(bars, vals): ax2.text(b.get_x()+b.get_width()/2., b.get_height()+0.01, f'{v:.4f}', ha='center', fontsize=8)
ax2.grid(axis='y', alpha=0.3)

# (0,1): 最佳模型 actual vs predicted
ax3 = fig.add_subplot(gs[0, 1])
info = results[best_model_name]
if info['type'] == 'linear':
    yp = info['model'].predict(sm.add_constant(X))
elif info['type'] == 'polynomial':
    yp = info['model'].predict(sm.add_constant(info['poly'].transform(X)))
elif info['type'] == 'exponential':
    yp = np.exp(info['model'].predict(sm.add_constant(X)))
elif info['type'] == 'logarithmic':
    yp = info['model'].predict(sm.add_constant(np.hstack([np.log(X_num), material_encoded])))
ax3.scatter(y, yp, c='#2196F3', s=40, alpha=0.7, edgecolors='white')
ax3.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', linewidth=1.5)
ax3.set_xlabel('实际价格', fontsize=9)
ax3.set_ylabel('预测价格', fontsize=9)
ax3.set_title(f'最佳模型: {best_model_name}\nR^2={info["R^2"]:.4f}', fontsize=11, fontweight='bold')
ax3.grid(alpha=0.3)

# (1,1): 残差分布
ax4 = fig.add_subplot(gs[1, 1])
ax4.hist(residuals, bins=8, color='#FFC107', edgecolor='white', alpha=0.8)
ax4.axvline(x=0, color='red', linestyle='--')
ax4.set_xlabel('残差', fontsize=9)
ax4.set_ylabel('频数', fontsize=9)
ax4.set_title('最佳模型残差分布', fontsize=11, fontweight='bold')
ax4.grid(alpha=0.3)

# (2,1): AIC 对比
ax5 = fig.add_subplot(gs[2, 1])
vals = [results[m]['AIC'] for m in comparison_df['模型']]
bars = ax5.bar(comparison_df['模型'], vals, color=colors[:len(vals)], edgecolor='white')
ax5.set_title('AIC 对比 (越低越好)', fontsize=12, fontweight='bold')
ax5.set_xticklabels(comparison_df['模型'], rotation=30, ha='right', fontsize=8)
for b, v in zip(bars, vals): ax5.text(b.get_x()+b.get_width()/2., b.get_height()+1, f'{v:.0f}', ha='center', fontsize=7)
ax5.grid(axis='y', alpha=0.3)

# (0:3, 2): 特征重要性 (右侧大图)
ax6 = fig.add_subplot(gs[:, 2])
bar_colors_f = ['#FF5722' if c > 0 else '#2196F3' for c in coefs[idx]]
bars = ax6.barh(range(len(idx)), coefs[idx], color=bar_colors_f, edgecolor='white')
ax6.set_yticks(range(len(idx)))
ax6.set_yticklabels([coef_names[i] for i in idx], fontsize=10)
ax6.set_xlabel('标准化系数', fontsize=10)
ax6.set_title('特征重要性', fontsize=12, fontweight='bold')
ax6.axvline(x=0, color='black')
for b, v in zip(bars, coefs[idx]):
    ax6.text(b.get_width() + (0.02 if v>0 else -0.02), b.get_y()+b.get_height()/2.,
            f'{v:.4f}', va='center', fontsize=9, ha='left' if v>0 else 'right')
ax6.grid(axis='x', alpha=0.3)

fig.suptitle('加工流程表 — 回归分析综合仪表盘', fontsize=18, fontweight='bold', y=1.01)
plt.savefig('charts/fig6_dashboard.png', dpi=150, bbox_inches='tight')
plt.close()
print("  [OK] charts/fig6_dashboard.png")

print("\n✅ 所有图表已生成!")

# ==================== 6. MySQL 数据库上传 ====================
print("\n" + "=" * 60)
print("STEP 6: MySQL 数据库上传")
print("=" * 60)

# 生成 SQL 文件
sql_statements = []

sql_statements.append("""
-- ============================================
-- 加工流程表 回归分析结果 — MySQL 建表与插入脚本
-- 生成时间: 自动生成
-- ============================================

CREATE DATABASE IF NOT EXISTS `test` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `test`;

-- 表1: 回归模型对比结果
DROP TABLE IF EXISTS `regression_model_comparison`;
CREATE TABLE `regression_model_comparison` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `model_name` VARCHAR(50) NOT NULL COMMENT '模型名称',
    `r_squared` DOUBLE NOT NULL COMMENT 'R^2',
    `adj_r_squared` DOUBLE COMMENT 'Adjusted R^2',
    `aic` DOUBLE COMMENT 'AIC',
    `bic` DOUBLE COMMENT 'BIC',
    `mse` DOUBLE COMMENT 'MSE',
    `rmse` DOUBLE COMMENT 'RMSE',
    `mae` DOUBLE COMMENT 'MAE',
    `model_type` VARCHAR(20) COMMENT '模型类型',
    `is_best` TINYINT(1) DEFAULT 0 COMMENT '是否最佳模型',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='回归模型对比结果表';
""")

# 插入模型对比数据
for i, row in comparison_df.iterrows():
    is_best = 1 if i == 0 else 0
    sql_statements.append(f"""
INSERT INTO `regression_model_comparison` 
(model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best)
VALUES (
    '{row['模型']}',
    {row['R^2']:.6f},
    {row['Adj R^2']:.6f},
    {row['AIC']:.4f},
    {row['BIC']:.4f},
    {row['MSE']:.4f},
    {row['RMSE']:.4f},
    {row['MAE']:.4f},
    '{results[row['模型']]['type']}',
    {is_best}
);
""")

# 表2: 线性回归系数
sql_statements.append("""
-- 表2: 线性回归系数表
DROP TABLE IF EXISTS `regression_coefficients`;
CREATE TABLE `regression_coefficients` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `model_name` VARCHAR(50) NOT NULL,
    `feature_name` VARCHAR(100) NOT NULL,
    `coefficient` DOUBLE NOT NULL,
    `std_error` DOUBLE,
    `t_statistic` DOUBLE,
    `p_value` DOUBLE,
    `ci_lower` DOUBLE,
    `ci_upper` DOUBLE,
    `vif` DOUBLE COMMENT 'VIF多重共线性指标',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='回归系数表';
""")

# 插入线性回归系数
model_linear = results['线性回归']['model']
for i, name in enumerate(['const'] + feature_names):
    coef = model_linear.params[i]
    se = model_linear.bse[i]
    t_val = model_linear.tvalues[i]
    p_val = model_linear.pvalues[i]
    ci_low = model_linear.conf_int()[i][0]
    ci_high = model_linear.conf_int()[i][1]
    vif_val = variance_inflation_factor(X_sm, i)
    
    sql_statements.append(f"""
INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    '{name}',
    {coef:.6f},
    {se:.6f},
    {t_val:.6f},
    {p_val:.10f},
    {ci_low:.6f},
    {ci_high:.6f},
    {vif_val:.4f}
);
""")

# 表3: 预测结果表
sql_statements.append("""
-- 表3: 最佳模型预测结果
DROP TABLE IF EXISTS `regression_predictions`;
CREATE TABLE `regression_predictions` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `product_id` INT NOT NULL COMMENT '产品工号',
    `actual_price` DOUBLE NOT NULL COMMENT '实际价格',
    `predicted_price` DOUBLE NOT NULL COMMENT '预测价格',
    `residual` DOUBLE NOT NULL COMMENT '残差',
    `abs_percentage_error` DOUBLE COMMENT '绝对百分比误差 (%)',
    `best_model` VARCHAR(50) COMMENT '最佳模型名称',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='回归预测结果表';
""")

# 用最佳模型生成预测
info_best = results[best_model_name]
if info_best['type'] == 'linear':
    y_pred_best = info_best['model'].predict(sm.add_constant(X))
elif info_best['type'] == 'polynomial':
    y_pred_best = info_best['model'].predict(sm.add_constant(info_best['poly'].transform(X)))
elif info_best['type'] == 'exponential':
    y_pred_best = np.exp(info_best['model'].predict(sm.add_constant(X)))
elif info_best['type'] == 'logarithmic':
    y_pred_best = info_best['model'].predict(sm.add_constant(np.hstack([np.log(X_num), material_encoded])))

for i in range(len(y)):
    ape = abs((y[i] - y_pred_best[i]) / y[i]) * 100
    sql_statements.append(f"""
INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    {df['产品工号'].iloc[i]},
    {y[i]:.2f},
    {y_pred_best[i]:.2f},
    {y[i] - y_pred_best[i]:.4f},
    {ape:.4f},
    '{best_model_name}'
);
""")

# 表4: 原始数据表
sql_statements.append("""
-- 表4: 原始加工流程数据
DROP TABLE IF EXISTS `processing_flow_data`;
CREATE TABLE `processing_flow_data` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `product_id` INT NOT NULL COMMENT '产品工号',
    `material` VARCHAR(50) NOT NULL COMMENT '外壳材质',
    `component_count` INT NOT NULL COMMENT '元件总数',
    `processing_time_mins` INT NOT NULL COMMENT '工序时间（mins）',
    `price` DOUBLE NOT NULL COMMENT '价格',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_product_id` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='加工流程原始数据表';
""")

for _, row in df.iterrows():
    sql_statements.append(f"""
INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    {row['产品工号']},
    '{row['外壳材质']}',
    {row['元件总数']},
    {row['工序时间（mins）']},
    {row['价格']:.2f}
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);
""")

# 写入 SQL 文件
sql_full = "\n".join(sql_statements)
with open('regression_results.sql', 'w', encoding='utf-8') as f:
    f.write(sql_full)
print("  [OK] regression_results.sql 已生成")

# 尝试连接 MySQL 并执行
try:
    import pymysql
    conn = pymysql.connect(host='localhost', port=3306, user='root', password='', database='test', charset='utf8mb4')
    cursor = conn.cursor()
    print("  [OK] MySQL 连接成功!")
    
    # 执行 SQL (分条执行避免多语句问题)
    for stmt in sql_statements:
        stmt = stmt.strip()
        if stmt and not stmt.startswith('--'):
            try:
                cursor.execute(stmt)
            except Exception as e:
                # 忽略某些常见错误
                if 'DROP' not in stmt:
                    print(f"    警告: {str(e)[:80]}")
    
    conn.commit()
    cursor.close()
    conn.close()
    print("  [OK] MySQL 数据上传完成!")
except Exception as e:
    print(f"  [WARN]️ MySQL 直连失败: {e}")
    print(f"  [TIP] 请手动执行: mysql -u root < regression_results.sql")

# ==================== 7. 输出总结 ====================
print("\n" + "=" * 60)
print("分析完成! 输出文件清单:")
print("=" * 60)
import os
for f in sorted(os.listdir('.')):
    if f.endswith(('.png', '.sql')):
        size = os.path.getsize(f)
        print(f"  [FILE] {f} ({size:,} bytes)")
for f in sorted(os.listdir('charts')):
    size = os.path.getsize('charts/'+f)
    print(f"  [FILE] charts/{f} ({size:,} bytes)")

print(f"\n*** 最佳模型: {best_model_name}")
print(f"   R^2 = {comparison_df.iloc[0]['R^2']:.4f}")
print(f"   RMSE = {comparison_df.iloc[0]['RMSE']:.2f}")
print(f"   MAE = {comparison_df.iloc[0]['MAE']:.2f}")
print("\n[TIP] 结论与建议:")
print(f"   1. {best_model_name}在本次数据上表现最优")
print(f"   2. 特征'{coef_names[idx[0]]}'对价格影响最大 (β={coefs[idx[0]]:.4f})")
print(f"   3. 线性模型R^2={r2_linear:.4f}，说明线性关系已能解释大部分方差")
print(f"   4. 数据库SQL文件已生成，MySQL启动后执行即可")
