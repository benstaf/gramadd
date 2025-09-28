import csv
import os
import random
import subprocess
import time
import requests
from datetime import datetime

# Stats dictionary
ip_stats = {
    "first_try_total": 0,
    "first_try_success": 0,
    "first_try_waits": [],

    "second_try_total": 0,
    "second_try_success": 0,
    "second_try_waits": [],

    "failures": 0
}

def get_public_ip():
    try:
        return requests.get("https://api.ipify.org", timeout=10).text.strip()
    except Exception:
        return "Unknown"

def is_wifi_connected():
    try:
        out = subprocess.check_output(["adb", "shell", "dumpsys", "wifi"], text=True)
        return "Wi-Fi is enabled" in out and "mNetworkInfo [type: WIFI" in out
    except Exception:
        return False

def avg(lst):
    return sum(lst) / len(lst) if lst else 0

def refresh_ip(min_delay=60, max_delay=90):
    """Try to refresh IP, track success stats."""
    wait_time = random.uniform(min_delay, max_delay)

    if is_wifi_connected():
        print(f"Connected via Wi-Fi. Waiting {int(wait_time)}s...")
        time.sleep(wait_time)
        return

    current_ip = get_public_ip()
    print(f"Current IP: {current_ip}")

    for attempt in range(2):
        try:
            subprocess.call(["adb", "shell", "svc", "data", "disable"])
            wait_seconds = wait_time if attempt == 0 else (wait_time + 100)
            print(f"Data disabled. Waiting {int(wait_seconds)}s...")
            time.sleep(wait_seconds)

            subprocess.call(["adb", "shell", "svc", "data", "enable"])
            time.sleep(10)

            new_ip = get_public_ip()
            if new_ip != current_ip:
                print(f"IP changed: {current_ip} -> {new_ip}")
                if attempt == 0:
                    ip_stats["first_try_total"] += 1
                    ip_stats["first_try_success"] += 1
                    ip_stats["first_try_waits"].append(wait_seconds + 10)
                else:
                    ip_stats["second_try_total"] += 1
                    ip_stats["second_try_success"] += 1
                    ip_stats["second_try_waits"].append(wait_seconds + 10)
                return
            else:
                print(f"IP unchanged: {new_ip}")
                if attempt == 0:
                    ip_stats["first_try_total"] += 1
                    print("Retrying with +100s...")
                else:
                    ip_stats["second_try_total"] += 1
        except Exception as e:
            print(f"Error refreshing IP: {e}")
            if attempt == 1:
                ip_stats["failures"] += 1
            print("Continuing...")

    ip_stats["failures"] += 1

def save_ip_stats_to_csv(filename="ip_stats.csv"):
    headers = [
        "timestamp",
        "first_try_total", "first_try_success", "first_try_avg_wait",
        "second_try_total", "second_try_success", "second_try_avg_wait",
        "failures"
    ]
    row = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "first_try_total": ip_stats["first_try_total"],
        "first_try_success": ip_stats["first_try_success"],
        "first_try_avg_wait": round(avg(ip_stats["first_try_waits"]), 2),
        "second_try_total": ip_stats["second_try_total"],
        "second_try_success": ip_stats["second_try_success"],
        "second_try_avg_wait": round(avg(ip_stats["second_try_waits"]), 2),
        "failures": ip_stats["failures"]
    }

    file_exists = os.path.isfile(filename)
    with open(filename, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

def print_summary():
    print("\n=== IP Refresh Summary ===")
    print(f"First-try attempts: {ip_stats['first_try_total']}, "
          f"success: {ip_stats['first_try_success']} "
          f"({ip_stats['first_try_success'] / max(1, ip_stats['first_try_total']) * 100:.1f}%), "
          f"avg wait: {avg(ip_stats['first_try_waits']):.1f}s")

    print(f"Second-try attempts: {ip_stats['second_try_total']}, "
          f"success: {ip_stats['second_try_success']} "
          f"({ip_stats['second_try_success'] / max(1, ip_stats['second_try_total']) * 100:.1f}%), "
          f"avg wait: {avg(ip_stats['second_try_waits']):.1f}s")

    print(f"Total failures after 2 tries: {ip_stats['failures']}")
