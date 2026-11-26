import psycopg2

DB_URL = "postgresql://neondb_owner:npg_yHYIa6BK0wvs@ep-silent-frost-biq3rljg-pooler.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

print("Connecting to Neon PostgreSQL...")
try:
    conn = psycopg2.connect(DB_URL, connect_timeout=15)
    cur = conn.cursor()
    cur.execute("SELECT version();")
    ver = cur.fetchone()[0]
    print("SUCCESS: Connected to Neon PostgreSQL!")
    print("Version:", ver[:60])

    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
    tables = cur.fetchall()
    print("Existing tables:", [t[0] for t in tables])
    conn.close()
except Exception as e:
    print("ERROR connecting to Neon DB:", e)
