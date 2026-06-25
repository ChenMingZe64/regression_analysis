import os

# 1. Fix my.ini: port 3307 -> 3306
path_ini = r'D:\xampp\mysql\bin\my.ini'
with open(path_ini, 'r', encoding='utf-8') as f:
    c = f.read()
c = c.replace('port=3307', 'port=3306')
with open(path_ini, 'w', encoding='utf-8') as f:
    f.write(c)
print('my.ini: port -> 3306')

# 2. Fix phpMyAdmin: remove port override
path_pma = r'D:\xampp\phpMyAdmin\config.inc.php'
with open(path_pma, 'r', encoding='utf-8') as f:
    c = f.read()
c = c.replace("\n$cfg['Servers'][$i]['port'] = '3307';", '')
with open(path_pma, 'w', encoding='utf-8') as f:
    f.write(c)
print('phpMyAdmin: port override removed')

# 3. Verify
print('\n--- my.ini port lines ---')
for line in open(path_ini, encoding='utf-8'):
    if 'port' in line.lower():
        print(' ', line.rstrip())
print('\n--- phpMyAdmin connect lines ---')
for line in open(path_pma, encoding='utf-8'):
    if 'connect' in line.lower() or 'port' in line.lower():
        print(' ', line.rstrip())
