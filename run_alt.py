import subprocess
import random
import time
import sys

from uiautomator2 import Device



# Define the total number of runs
total_runs = 6

# Define the two commands
#cmd1 = ["python", "run.py", "--config", "configithub.yml"]
#cmd1 = ["python", "run.py", "--config", "configinstag.yml"]
cmd1 = ["python", "run.py", "--config", "configinstag_slidingwindows.yml"]
#cmd2 = ["python", "run.py", "--config", "configinstag2.yml"]
cmd2 = ["python", "run.py", "--config", "configinstag2_slidingwindows.yml"]

# Initialize tracking variables
current = None
consecutive = 0
run_count = 0



def unlock_device_redminote12turbo(password="YOURPASSWORD"):
    """
    Unlock MIUI lockscreen with password using uiautomator2 and press Enter instead of tapping OK.
    Tested on Redmi Note 12 Turbo, and usually specific to each device and OS
    """

    print("[*] Connecting to device...")

    d = Device("localhost:5555")

#    d = Device()
#    if not d.alive:
 #       raise RuntimeError("Could not connect to device via uiautomator2.")

    # --- wake screen if off ---
    if not d.info.get("screenOn", False):
        print("[*] Waking up screen...")
        d.unlock()

        time.sleep(1)

    # --- swipe up to unlock ---
    print("[*] Swiping up to show password field...")
    d.swipe_ext("up", scale=0.8)
    time.sleep(1)

    # --- enter password ---
    print("[*] Typing password...")
    d.send_keys(password, clear=False)
    time.sleep(0.5)

    # --- press Enter ---
    print("[*] Pressing Enter to confirm...")
    d.press("enter")

    print("[*] Unlock sequence complete.")








def is_wifi_connected():
    """Check if device is on Wi-Fi via adb."""
    try:
        out = subprocess.check_output(
            ["adb", "shell", "dumpsys", "wifi"], text=True
        )
        return "Wi-Fi is enabled" in out and "mNetworkInfo [type: WIFI" in out
    except Exception:
        return False

def refresh_ip(min_delay=300, max_delay=600):
    """Refresh IP for mobile data, or just wait if on Wi-Fi."""
    wait_time = random.uniform(min_delay, max_delay)

    if is_wifi_connected():
        print(f"Connected via Wi-Fi (static). Just waiting {int(wait_time)} seconds...")
        time.sleep(wait_time)
        return

    try:
        # Disable mobile data
        subprocess.call(["adb", "shell", "svc", "data", "disable"])
        print(f"Mobile data disabled. Waiting {int(wait_time)} seconds before re-enabling...")
        time.sleep(wait_time)
        # Re-enable mobile data
        subprocess.call(["adb", "shell", "svc", "data", "enable"])
        print("Mobile data re-enabled, IP should be refreshed.")
    except Exception as e:
        print(f"Error refreshing IP: {e}")


choice_init = random.choice([1, 2])

while run_count < total_runs:
    # Randomly choose a command

    choice = 1 if (choice_init+run_count) % 2 == 0 else 2


    # Check if it would exceed 3 consecutive runs
    if choice == current:
        if consecutive >= 3:
            choice = 1 if choice == 2 else 2
            current = choice
            consecutive = 1
        else:
            consecutive += 1
    else:
        current = choice
        consecutive = 1


    if run_count > 0:
        unlock_device_redminote12turbo("dahlias")

    # Run the selected command

    try:
        if choice == 1:
           subprocess.run(cmd1, check=True)
        else:
            subprocess.run(cmd2, check=True)
    except subprocess.CalledProcessError as e:
            print(f"[!] Child script exited with error ({e.returncode}). Stopping run_both.")
            sys.exit(1)




    run_count += 1

    # Refresh IP if not the last run
    if run_count < total_runs:
        refresh_ip(130,160)  # 5–10 minutes delay
