# Log-Analyzer
# 🛡️ SSH Brute-Force Log Analyzer

A lightweight Python script that scans SSH authentication logs for failed login attempts, flags IP addresses that exceed a configurable threshold, and generates a clean HTML report you can host, email, or view locally.

## ✨ Features

- Parses `sshd` "Failed password" entries for both valid and invalid usernames
- Supports IPv4 and IPv6 source addresses
- Aggregates failed attempts per IP and tracks which usernames were targeted
- Flags any IP that crosses a configurable threshold
- Outputs a styled, self-contained HTML report (no external dependencies)
- Designed to run on a schedule via `cron` for daily/hourly monitoring

## ⚙️ How It Works

1. Reads the system's SSH auth log line by line.
2. Matches lines containing `Failed password` using a regex that captures the username and source IP.
3. Counts failed attempts per IP and collects the set of usernames each IP tried.
4. Filters IPs whose attempt count meets or exceeds the threshold.
5. Renders the results into an HTML table, sorted by most attempts first.

## 📋 Requirements

- Python 3.6+
- Read access to the SSH auth log (typically requires root/sudo)
- Write access to the report output directory

No third-party packages are required — the script only uses the Python standard library.

## 📂 Log File Location

SSH failed login attempts are logged in different places depending on your distro:

| Distro Family        | Log Path             |
|-----------------------|----------------------|
| RHEL / CentOS / Fedora | `/var/log/secure`   |
| Debian / Ubuntu        | `/var/log/auth.log` |

The script defaults to `/var/log/secure`. If you're on a Debian-based system, update the `LOG_FILE` variable (see Configuration below).

## 🚀 Installation

```bash
git clone https://github.com/<your-username>/ssh-brute-force-analyzer.git
cd ssh-brute-force-analyzer
```

No `pip install` step is needed.

## 🔧 Configuration

Edit the constants at the top of the script:

```python
LOG_FILE = "/var/log/secure"                          # Path to your SSH auth log
REPORT_FILE = "/var/www/html/brute_force_report.html"  # Where the HTML report is written
THRESHOLD = 5                                          # Failed attempts before an IP is flagged
```

- **`LOG_FILE`** — point this to `/var/log/auth.log` on Debian/Ubuntu systems.
- **`REPORT_FILE`** — set this to any path you want. If you're not running a web server, point it somewhere local like `./report.html`.
- **`THRESHOLD`** — lower this for more aggressive flagging, raise it to reduce noise on busy servers.

## ▶️ Usage

Because auth logs are typically only readable by root, run the script with `sudo`:

```bash
sudo python3 log_analyzer.py
```

On success, you'll see:

```
Analyzing /var/log/secure...
Success: Report generated at /var/www/html/brute_force_report.html
```

Open the generated HTML file in a browser to view the report.

### ⏰ Automating with Cron

To run the analyzer automatically (e.g., every day at 6 AM):

```bash
sudo crontab -e
```

Add the line:

```
0 6 * * * /usr/bin/python3 /path/to/log_analyzer.py >> /var/log/brute_force_analyzer.log 2>&1
```

## 📊 Sample Report Output

The generated report includes:

- Timestamp of when the scan ran
- The configured threshold
- Total number of flagged IPs
- A table of each flagged IP, its failed attempt count, and the usernames it tried

If no IPs cross the threshold, the report simply shows a "no suspicious activity detected" message.

## 🚨 Error Handling

| Situation | Behavior |
|---|---|
| Log file doesn't exist | Prints an error and suggests checking the distro-specific log path |
| Script lacks read permission on the log | Prints an error reminding you to run with `sudo` |
| Script lacks write permission on the report path | Prints an error and exits without crashing |

## 💡 Limitations & Ideas for Contribution

- Currently only parses `sshd` failed-password lines; other services (e.g., FTP, web login forms) aren't covered.
- No persistent state — each run analyzes the full log file from scratch rather than tracking new lines since the last run.
- No automatic IP blocking (e.g., via `iptables`/`fail2ban` integration) — this tool is read-only and reporting-focused by design.
- No GeoIP or reverse DNS lookup for flagged IPs.

Pull requests are welcome if you'd like to extend any of the above.

## 📄 License

MIT License — feel free to use, modify, and distribute.
