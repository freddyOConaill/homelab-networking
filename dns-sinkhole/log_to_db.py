import subprocess
import sqlite3
import re
import os
from datetime import datetime

DB_PATH = os.path.expanduser("~/dns_logs.db")
LOG_PATH = "/var/log/unbound/unbound.log"

# Matches lines like: Aug 03 10:15:22 unbound[1234:0] info: 192.168.8.190 wikipedia.org. A IN
LOG_PATTERN = re.compile(
    r'info:\s+(?P<client_ip>[\d\.]+)\s+(?P<domain>\S+)\.\s+(?P<qtype>\w+)\s+IN'
)

def insert_query(conn, client_ip, domain, qtype):
    conn.execute(
        "INSERT INTO queries (timestamp, client_ip, domain, query_type) VALUES (?, ?, ?, ?)",
        (datetime.now().isoformat(), client_ip, domain, qtype)
    )
    conn.commit()

def main():
    conn = sqlite3.connect(DB_PATH)
    # -F follows the file even if it gets rotated/replaced
    proc = subprocess.Popen(
        ["sudo", "tail", "-F", "-n", "0", LOG_PATH],
        stdout=subprocess.PIPE,
        text=True
    )

    print("Listening for DNS queries... (Ctrl+C to stop)")
    try:
        for line in proc.stdout:
            match = LOG_PATTERN.search(line)
            if match:
                client_ip = match.group("client_ip")
                domain = match.group("domain")
                qtype = match.group("qtype")
                insert_query(conn, client_ip, domain, qtype)
                print(f"Logged: {client_ip} -> {domain} ({qtype})")
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()