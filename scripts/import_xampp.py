import pymysql, re

conn = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', charset='utf8mb4')
cursor = conn.cursor()

with open('regression_results.sql', 'r', encoding='utf-8') as f:
    sql_content = f.read()

# Fix inf values for MySQL
sql_content = sql_content.replace("'inf'", "NULL")
# fix negative inf too
sql_content = sql_content.replace("'-inf'", "NULL")

# Split and execute statements
stmts = []
cur = []
for line in sql_content.split('\n'):
    s = line.strip()
    if s.startswith('--') or s == '':
        continue
    cur.append(line)
    if s.endswith(';'):
        stmt = '\n'.join(cur).strip()
        if stmt:
            stmts.append(stmt)
        cur = []

ok = 0
for stmt in stmts:
    try:
        cursor.execute(stmt)
        ok += 1
    except Exception as e:
        err = str(e)[:100]
        if 'DROP' not in stmt and 'Duplicate' not in err and 'already exists' not in err:
            print(f'  WARN: {err}')

conn.commit()

cursor.execute('SHOW TABLES')
tables = [t[0] for t in cursor.fetchall()]
print(f'Tables: {tables}')
for t in tables:
    cursor.execute(f'SELECT COUNT(*) FROM `{t}`')
    print(f'  {t}: {cursor.fetchone()[0]} rows')

cursor.close()
conn.close()
print('Done!')
