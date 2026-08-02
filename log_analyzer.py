#!/usr/bin/env python3
import re
import sys
from collections import defaultdict
from datetime import datetime
import os

# --- Configuration ---
# RHEL/CentOS use /var/log/secure. Debian/Ubuntu use /var/log/auth.log
LOG_FILE = "/var/log/secure" 
REPORT_FILE = "/var/www/html/brute_force_report.html" # Adjust based on your web server
THRESHOLD = 5 # Number of failed attempts before an IP is flagged

# Regex to extract username and IP from sshd 'Failed password' logs
# Handles both valid users and 'invalid user' strings, plus IPv4/IPv6
FAILED_LOGIN_RE = re.compile(r"sshd\[\d+\]: Failed password for (?:invalid user )?(?P<user>\S+) from (?P<ip>[a-fA-F0-9\.:]+)")

def parse_logs(log_path):
    """Reads the log file and counts failed attempts per IP."""
    ip_counts = defaultdict(int)
    ip_users = defaultdict(set)

    if not os.path.exists(log_path):
        print(f"Error: Log file '{log_path}' not found. Are you on a Debian/Ubuntu system? Try changing to /var/log/auth.log")
        sys.exit(1)

    try:
        with open(log_path, 'r') as f:
            for line in f:
                if "Failed password" in line:
                    match = FAILED_LOGIN_RE.search(line)
                    if match:
                        ip = match.group("ip")
                        user = match.group("user")
                        ip_counts[ip] += 1
                        ip_users[ip].add(user)
    except PermissionError:
        print(f"Error: Permission denied. You must run this script as root/sudo to read {log_path}.")
        sys.exit(1)

    return ip_counts, ip_users

def generate_html_report(ip_counts, ip_users, threshold, output_path):
    """Generates an HTML report of flagged IPs."""
    # Filter out IPs that haven't hit the threshold
    flagged_ips = {ip: count for ip, count in ip_counts.items() if count >= threshold}

    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>SSH Brute-Force Daily Report</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f4f4f9; color: #333; }}
            h1 {{ color: #d9534f; border-bottom: 2px solid #d9534f; padding-bottom: 10px; }}
            .summary {{ background-color: #fff; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
            table {{ width: 100%; border-collapse: collapse; background-color: #fff; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #333; color: white; }}
            tr:nth-child(even) {{ background-color: #f9f9f9; }}
            tr:hover {{ background-color: #f1f1f1; }}
            .danger {{ color: #d9534f; font-weight: bold; }}
            .timestamp {{ color: #777; font-size: 0.9em; }}
        </style>
    </head>
    <body>
        <h1>🛡️ Automated SSH Brute-Force Report</h1>
        
        <div class="summary">
            <p class="timestamp">Generated on: <strong>{timestamp}</strong></p>
            <p>Threshold for flagging: <strong>{threshold} failed attempts</strong>.</p>
            <p>Total unique suspicious IPs detected: <strong>{total_flagged}</strong></p>
        </div>

        {table_content}
    </body>
    </html>
    """

    if not flagged_ips:
        table_content = "<div class='summary'><p>✅ No suspicious brute-force activity detected.</p></div>"
    else:
        table_content = """
        <table>
            <tr>
                <th>Threat IP Address</th>
                <th>Failed Attempts</th>
                <th>Targeted Usernames</th>
            </tr>
        """
        # Sort IPs by highest number of failed attempts
        for ip, count in sorted(flagged_ips.items(), key=lambda item: item[1], reverse=True):
            users = ", ".join(ip_users[ip])
            table_content += f"""
            <tr>
                <td class="danger">{ip}</td>
                <td>{count}</td>
                <td>{users}</td>
            </tr>
            """
        table_content += "</table>"

    # Format and write the final HTML
    final_html = html_template.format(
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        threshold=threshold,
        total_flagged=len(flagged_ips),
        table_content=table_content
    )

    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            f.write(final_html)
        print(f"Success: Report generated at {output_path}")
    except PermissionError:
        print(f"Error: Cannot write to {output_path}. Check permissions.")
        sys.exit(1)

if __name__ == "__main__":
    print(f"Analyzing {LOG_FILE}...")
    counts, users = parse_logs(LOG_FILE)
    generate_html_report(counts, users, THRESHOLD, REPORT_FILE)