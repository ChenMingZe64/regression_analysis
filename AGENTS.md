# 加工流程表 — 多因子回归分析

工业制造流程数据的回归分析项目：基于元件总数、工序时间、外壳材质预测产品价格，含线性/非线性建模、Matplotlib 可视化和 MySQL 入库。

## Project
- **数据**: `加工流程表.xlsx` (23 行 × 5 列：产品工号、外壳材质、元件总数、工序时间、价格)
- **Y**: 价格 | **X**: 元件总数、工序时间(mins)、外壳材质(One-Hot)
- **栈**: Python 3 + pandas + scikit-learn + statsmodels + matplotlib + pymysql + openpyxl
- **入口**: `python regression_analysis.py` (全流程：读数据 → 回归建模 → 出图 → 生成 SQL)

## Commands
```bash
python regression_analysis.py    # 跑全部分析，生成 6 张 PNG + regression_results.sql
python import_xampp.py           # 将 SQL 导入 localhost:3306 的 XAMPP MySQL (root/空密码/test库)
```

## Architecture
- `regression_analysis.py` — 主脚本：数据预处理、OLS 线性回归、多项式(d=2,3)、指数/对数非线性、cv 交叉验证、6 张 Matplotlib 图、SQL 导出
- `import_xampp.py` — SQL 导入器，处理 `inf` → `NULL` 转换，连接 XAMPP MySQL
- `regression_results.sql` — 自动生成的建表+插入 SQL (4 表：model_comparison, coefficients, predictions, processing_flow_data)
- 辅助脚本 (`fix_*.py`, `unify_3306.py`) — 一次性 XAMPP/phpMyAdmin 配置修复，不再需要

## Database (MySQL `test`)
| 表 | 行数 | 说明 |
|---|---|---|
| `regression_model_comparison` | 5 | 5 模型 R²/AIC/BIC/RMSE 对比 |
| `regression_coefficients` | 6 | 线性回归系数 + VIF |
| `regression_predictions` | 23 | 最佳模型逐条预测值 |
| `processing_flow_data` | 23 | 原始数据 |

## Conventions
- 所有脚本 `.py` 使用 UTF-8 + `# -*- coding: utf-8 -*-`
- Windows GBK 终端兼容：脚本头 `sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')`
- matplotlib 使用 `Agg` 后端（无 GUI），中文字体 `SimHei` / `Microsoft YaHei`
- MySQL 连接：`pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', charset='utf8mb4')`
- `inf` 值在导入 MySQL 前替换为 `NULL`

## Notes
- 多项式(d=3) 严重过拟合 (23样本→55特征)，Adj R² = NULL，最佳实用模型为多项式(d=2) R²=0.9991
- 元件总数是最强预测因子 (β=0.90, p<0.001)
- XAMPP 与 MySQL 9.7 端口冲突历史：最终 XAMPP 手动启动在 3306，需确认 9.7 服务已禁用
