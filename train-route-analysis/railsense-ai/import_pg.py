import os,psycopg,gzip,json
with gzip.open('web/data.gz') as file:data=json.load(file)
with psycopg.connect(os.environ['DATABASE_URL']) as conn:
    conn.execute('CREATE TABLE IF NOT EXISTS railsense_train(number integer PRIMARY KEY,timeline jsonb NOT NULL)')
    with conn.cursor() as cur:
        cur.executemany('INSERT INTO railsense_train VALUES (%s,%s::jsonb) ON CONFLICT (number) DO UPDATE SET timeline=excluded.timeline',[(int(k),json.dumps(v)) for k,v in data['routes'].items()])
