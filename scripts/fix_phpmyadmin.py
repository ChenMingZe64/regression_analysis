with open(r'D:\xampp\phpMyAdmin\config.inc.php', 'r', encoding='utf-8') as f:
    content = f.read()
old = "$cfg['Servers'][$i]['connect_type'] = 'tcp';"
new = "$cfg['Servers'][$i]['connect_type'] = 'tcp';\n$cfg['Servers'][$i]['port'] = '3307';"
content = content.replace(old, new)
with open(r'D:\xampp\phpMyAdmin\config.inc.php', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
