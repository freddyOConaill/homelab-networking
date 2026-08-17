from flask import Flask, render_template
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.expanduser("~/dns_logs.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def dashboard():
    conn = get_db()

    total_queries = conn.execute("SELECT COUNT(*) as c FROM queries").fetchone()["c"]

    top_domains = conn.execute("""
        SELECT domain, COUNT(*) as count
        FROM queries
        GROUP BY domain
        ORDER BY count DESC
        LIMIT 10
    """).fetchall()

    top_clients = conn.execute("""
        SELECT client_ip, COUNT(*) as count
        FROM queries
        GROUP BY client_ip
        ORDER BY count DESC
        LIMIT 10
    """).fetchall()

    recent_queries = conn.execute("""
        SELECT timestamp, client_ip, domain, query_type
        FROM queries
        ORDER BY id DESC
        LIMIT 20
    """).fetchall()

    queries_over_time = conn.execute("""
        SELECT strftime('%Y-%m-%d %H:%M', timestamp) as minute, COUNT(*) as count
        FROM queries
        GROUP BY minute
        ORDER BY minute ASC
    """).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total_queries=total_queries,
        top_domains=top_domains,
        top_clients=top_clients,
        recent_queries=recent_queries,
        queries_over_time=queries_over_time
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)