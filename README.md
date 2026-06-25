# 加工流程表 — 多因子回归分析

基于工业制造流程数据的回归分析项目：**元件总数、工序时间、外壳材质 → 价格**，含线性/非线性建模、Matplotlib 可视化和 MySQL 入库。

## 快速开始

```bash
pip install pandas numpy scikit-learn statsmodels matplotlib pymysql openpyxl
python regression_analysis.py
```

输出：`charts/` 下 6 张 PNG + `regression_results.sql`

## 数据

`加工流程表.xlsx` — 23 条产品记录

| 列 | 说明 |
|----|------|
| 产品工号 | 1-23 |
| 外壳材质 | ABS工程塑料 / 铝合金 / 合金塑料 / 钛合金 |
| 元件总数 | 1200-2803 |
| 工序时间（mins） | 600-2690 |
| 价格 | 3999-24999 |

## 模型对比

| 模型 | R² | Adj R² | RMSE |
|------|-----|--------|------|
| 多项式(d=3) | 1.0000 | NULL | 0.00 |
| **多项式(d=2)** ⭐ | **0.9991** | **0.9976** | **149.88** |
| 指数模型 | 0.9884 | 0.9745 | 546.79 |
| 线性回归 | 0.9835 | 0.9786 | 654.10 |
| 对数模型 | 0.9657 | 0.9556 | 942.16 |

> 多项式(d=3) 严重过拟合 (23样本→55特征)，Adj R² = NULL。**多项式(d=2) 为最佳实用模型**。

## 关键发现

- **元件总数** 是最强预测因子（β=0.90，p<0.001）
- 外壳材质影响显著但远小于元件总数
- 工序时间与元件总数高度共线（VIF>45）

## 数据库

MySQL `test` 库，4 张表：

```bash
mysql -u root < regression_results.sql
```

| 表 | 行数 | 内容 |
|----|------|------|
| `processing_flow_data` | 23 | 原始数据 |
| `regression_model_comparison` | 5 | 模型对比指标 |
| `regression_coefficients` | 6 | 线性回归系数 |
| `regression_predictions` | 23 | 逐条预测值 |

## 目录

```
├── 加工流程表.xlsx
├── regression_analysis.py       # 主脚本
├── regression_results.sql       # SQL 导出
├── AGENTS.md
├── charts/                      # 6 张图表
└── scripts/                     # 辅助脚本
```
