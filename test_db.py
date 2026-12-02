import os
import pymysql

host = os.environ.get("DB_HOST", "127.0.0.1")
user = os.environ.get("DB_USER", "root")
password = os.environ.get("DB_PASSWORD", "")
print("Trying:", host, user, "(password set)" if password else "(EMPTY password)")

try:
    con = pymysql.connect(host=host, user=user, password=password, database="outr_mca")
    with con.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM users")
        print("CONNECTED OK. Rows in users:", cur.fetchone()[0])
    con.close()
except Exception as e:
    print("FAILED:", type(e).__name__, e)