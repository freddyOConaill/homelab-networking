import os

INPUT_FILE = os.path.expanduser("~/raw_hosts.txt")
OUTPUT_FILE = os.path.expanduser("~/unbound_blocklist.conf")

domains = set()

with open(INPUT_FILE, "r") as f:
    for line in f:
        line = line.strip()
        # skip comments and blank lines
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        # expect format: 0.0.0.0 domain.com  OR  127.0.0.1 domain.com
        if len(parts) == 2 and parts[0] in ("0.0.0.0", "127.0.0.1"):
            domain = parts[1].lower()
            if domain not in ("localhost", "0.0.0.0"):
                domains.add(domain)

print(f"Parsed {len(domains)} unique domains")

with open(OUTPUT_FILE, "w") as f:
    f.write("server:\n")
    for domain in sorted(domains):
        f.write(f'    local-zone: "{domain}" always_nxdomain\n')

print(f"Wrote Unbound config to {OUTPUT_FILE}")