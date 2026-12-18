"""Create a new isolated database from the unmodified exam seed; never reset lenshub_db."""
from pathlib import Path
from datetime import datetime
import json
import pymysql
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
def credentials():
    values = {}
    for line in (ROOT / 'lenshub-rental/.env').read_text(encoding='utf-8-sig').splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            key, value = line.split('=', 1)
            values[key.strip()] = value.strip()
    return values

if __name__ == '__main__':
    values = credentials()
    endpoint = urlparse(values.get('DB_URL', 'jdbc:mysql://localhost:3306/lenshub_db').removeprefix('jdbc:'))
    connection = pymysql.connect(host=endpoint.hostname, port=endpoint.port or 3306, user=values.get('DB_USERNAME', 'root'), password=values.get('DB_PASSWORD', ''), autocommit=True)
    name = 'lenshub_verify_' + datetime.now().strftime('%Y%m%d_%H%M%S')
    seed = (ROOT / 'lenshub-rental/database/init.sql').read_text(encoding='utf-8')
    # Skip DROP entirely. CREATE must fail if a database already exists.
    seed = '\n'.join(line for line in seed.splitlines() if not line.strip().startswith('--') and not line.startswith('DROP DATABASE'))
    seed = seed.replace('lenshub_db', name)
    with connection.cursor() as cursor:
        for statement in seed.split(';'):
            if statement.strip(): cursor.execute(statement)
    connection.close()
    (ROOT / 'docs/evidence').mkdir(parents=True, exist_ok=True)
    (ROOT / 'docs/evidence/database.json').write_text(json.dumps({'database': name}), encoding='utf-8')
    print('Created isolated sample database: ' + name)
