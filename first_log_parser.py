# Ask the user which log file to parse
log_file = input("Enter path to log file (default: sample_auth.log): ").strip()
if log_file == "":
    log_file = "sample_auth.log"

# Ask for alert threshold (e.g., 3 failed logins)
threshold_input = input("Alert if an IP has more than how many failed logins? (default: 3): ").strip()
if threshold_input == "":
    threshold = 3
else:
    threshold = int(threshold_input)

failed_counts = {}

try:
    with open(log_file, "r") as file:
        for line in file:
            line = line.strip()

            # Only look at failed SSH logins
            if "Failed password" not in line:
                continue

            parts = line.split()

            # Safer extraction: find the word "from" and take the next token as IP
            ip = None
            if "from" in parts:
                from_index = parts.index("from")
                if from_index + 1 < len(parts):
                    ip = parts[from_index + 1]

            if ip is None:
                continue

            failed_counts[ip] = failed_counts.get(ip, 0) + 1

    print("\nFailed login counts by IP:")
    for ip, count in failed_counts.items():
        print(f"{ip} -> {count}")

    print("\nAlerts:")
    any_alerts = False
    alert_lines = []

    for ip, count in failed_counts.items():
        if count >= threshold:
            line = f"ALERT: {ip} has {count} failed logins (>= {threshold})"
            print(line)
            alert_lines.append(line)
            any_alerts = True

    if not any_alerts:
        msg = f"No IPs reached the threshold of {threshold} failed logins."
        print(msg)
        alert_lines.append(msg)

    # NEW: write alerts to alerts.txt (overwrite each run)
    with open("alerts.txt", "w", encoding="utf-8") as alert_file:
        for line in alert_lines:
            alert_file.write(line + "\n")

    print("\nAlerts have been written to alerts.txt")

except FileNotFoundError:
    print(f"Error: log file not found: {log_file}")