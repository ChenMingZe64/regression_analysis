import pymysql
conn = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='test', charset='utf8mb4')
c = conn.cursor()

# Insert missing d=3 row
c.execute("INSERT INTO regression_model_comparison (model_name, r_squared, adj_r_squared, aic, bic, mse, rmse, mae, model_type, is_best) VALUES ('duoxiangshi(d=3)', 1.0, NULL, -247.27, -221.15, 0.0, 0.0, 0.0, 'polynomial', 0) ON DUPLICATE KEY UPDATE adj_r_squared=NULL")

# Mark d=2 as best (d=3 overfits)
c.execute("UPDATE regression_model_comparison SET is_best=0")
c.execute("UPDATE regression_model_comparison SET is_best=1 WHERE model_name='duoxiangshi(d=2)'")
conn.commit()

c.execute("SELECT model_name, r_squared, adj_r_squared, is_best FROM regression_model_comparison ORDER BY r_squared DESC")
for r in c.fetchall():
    print(f'  {r[0]}: R2={r[1]:.4f} adjR2={r[2]} best={r[3]}')

c.close(); conn.close()
print('OK')
