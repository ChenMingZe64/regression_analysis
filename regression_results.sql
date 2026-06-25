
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


INSERT INTO `regression_model_comparison` 
(model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best)
VALUES (
    '多项式(d=3)',
    1.000000,
    -inf,
    -247.2659,
    -221.1496,
    0.0000,
    0.0004,
    0.0002,
    'polynomial',
    1
);


INSERT INTO `regression_model_comparison` 
(model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best)
VALUES (
    '多项式(d=2)',
    0.999132,
    0.997612,
    325.7228,
    342.7552,
    22463.2345,
    149.8774,
    110.7469,
    'polynomial',
    0
);


INSERT INTO `regression_model_comparison` 
(model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best)
VALUES (
    '指数模型',
    0.988442,
    0.974493,
    -50.3030,
    -43.4900,
    298975.8417,
    546.7868,
    442.7543,
    'exponential',
    0
);


INSERT INTO `regression_model_comparison` 
(model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best)
VALUES (
    '线性回归',
    0.983460,
    0.978595,
    375.5014,
    382.3144,
    427852.1861,
    654.1041,
    518.4604,
    'linear',
    0
);


INSERT INTO `regression_model_comparison` 
(model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best)
VALUES (
    '对数模型',
    0.965684,
    0.955592,
    392.2872,
    399.1001,
    887662.7421,
    942.1586,
    690.9985,
    'logarithmic',
    0
);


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


INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    'const',
    -9725.230226,
    2250.796967,
    -4.320794,
    0.0004637544,
    -14473.996730,
    -4976.463723,
    201.2926
);


INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    '元件总数',
    10.552930,
    2.471960,
    4.269054,
    0.0005183944,
    5.337550,
    15.768309,
    45.4582
);


INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    '工序时间（mins）',
    1.927865,
    1.823222,
    1.057395,
    0.3051264256,
    -1.918796,
    5.774527,
    46.3941
);


INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    '外壳材质_合金塑料',
    -1705.067143,
    714.120589,
    -2.387646,
    0.0288376238,
    -3211.729886,
    -198.404400,
    3.9070
);


INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    '外壳材质_钛合金',
    -1830.957886,
    1796.967134,
    -1.018916,
    0.3225254870,
    -5622.227139,
    1960.311367,
    18.4329
);


INSERT INTO `regression_coefficients` 
(model_name, feature_name, coefficient, std_error, t_statistic, p_value, ci_lower, ci_upper, vif)
VALUES (
    '线性回归',
    '外壳材质_铝合金',
    -1847.148162,
    1221.976337,
    -1.511607,
    0.1489996577,
    -4425.292874,
    730.996551,
    10.0941
);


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


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    1,
    3999.00,
    3999.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    2,
    12999.00,
    12999.00,
    -0.0017,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    3,
    8999.00,
    8999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    4,
    9999.00,
    9999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    5,
    14999.00,
    14999.00,
    0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    6,
    17999.00,
    17999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    7,
    6499.00,
    6499.00,
    0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    8,
    5999.00,
    5999.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    9,
    8999.00,
    8999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    10,
    16999.00,
    16999.00,
    -0.0006,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    11,
    6499.00,
    6499.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    12,
    9999.00,
    9999.00,
    -0.0003,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    13,
    19999.00,
    19999.00,
    -0.0007,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    14,
    24999.00,
    24999.00,
    -0.0004,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    15,
    12999.00,
    12999.00,
    0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    16,
    7999.00,
    7999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    17,
    12999.00,
    12999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    18,
    8999.00,
    8999.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    19,
    6999.00,
    6999.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    20,
    5499.00,
    5499.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    21,
    10999.00,
    10999.00,
    0.0002,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    22,
    9999.00,
    9999.00,
    -0.0001,
    0.0000,
    '多项式(d=3)'
);


INSERT INTO `regression_predictions` 
(product_id, actual_price, predicted_price, residual, abs_percentage_error, best_model)
VALUES (
    23,
    6499.00,
    6499.00,
    -0.0000,
    0.0000,
    '多项式(d=3)'
);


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


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    1,
    'ABS工程塑料',
    1200,
    600,
    3999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    2,
    '铝合金',
    1938,
    2080,
    12999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    3,
    '合金塑料',
    1603,
    1250,
    8999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    4,
    '合金塑料',
    1749,
    1620,
    9999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    5,
    '铝合金',
    2123,
    2000,
    14999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    6,
    '钛合金',
    2487,
    2199,
    17999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    7,
    'ABS工程塑料',
    1333,
    1000,
    6499.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    8,
    'ABS工程塑料',
    1283,
    800,
    5999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    9,
    '合金塑料',
    1700,
    1350,
    8999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    10,
    '钛合金',
    2341,
    2200,
    16999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    11,
    'ABS工程塑料',
    1350,
    920,
    6499.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    12,
    '合金塑料',
    1788,
    1580,
    9999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    13,
    '钛合金',
    2567,
    2560,
    19999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    14,
    '钛合金',
    2803,
    2690,
    24999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    15,
    '铝合金',
    1933,
    1950,
    12999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    16,
    'ABS工程塑料',
    1580,
    1100,
    7999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    17,
    '铝合金',
    1999,
    1920,
    12999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    18,
    '合金塑料',
    1658,
    1280,
    8999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    19,
    'ABS工程塑料',
    1433,
    980,
    6999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    20,
    'ABS工程塑料',
    1249,
    700,
    5499.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    21,
    '铝合金',
    1855,
    1870,
    10999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    22,
    '合金塑料',
    1836,
    1490,
    9999.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);


INSERT INTO `processing_flow_data` 
(product_id, material, component_count, processing_time_mins, price)
VALUES (
    23,
    'ABS工程塑料',
    1403,
    900,
    6499.00
)
ON DUPLICATE KEY UPDATE
    material = VALUES(material),
    component_count = VALUES(component_count),
    processing_time_mins = VALUES(processing_time_mins),
    price = VALUES(price);
