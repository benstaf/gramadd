import subprocess
import random
import time
import sys

from uiautomator2 import Device
import requests

from ip_management import refresh_ip, save_ip_stats_to_csv, print_summary

#time.sleep(200)
# Define the total number of runs
total_runs = 5

# Define the two commands
#cmd1 = ["python", "run.py", "--config", "configithub.yml"]
#cmd1 = ["python", "run.py", "--config", "configinstag.yml"]
cmd1 = ["python", "run.py", "--config", "configinstag_slidingwindows.yml"]
#cmd2 = ["python", "run.py", "--config", "configinstag2.yml"]
cmd2 = ["python", "run.py", "--config", "configinstag2_slidingwindows.yml"]
cmd3 = ["python", "run.py", "--config", "config_blue.yml"]
cmd4 = ["python", "run.py", "--config", "config_yellow.yml"]

accounts = [cmd1, cmd2, cmd3, cmd4]  # extendable list of commands (cmd4, cmd5, ...)
full_accounts = [cmd1, cmd2, cmd3, cmd4]  # extendable list of commands (cmd4, cmd5, ...)
partial_accounts = [cmd1, cmd2, cmd3]  # extendable list of commands (cmd4, cmd5, ...)

accounts = [
    cmd1,  # Command 1
#    cmd2,  # Command 2
    cmd3,  # Command 3
    cmd4,  # Command 4
]

full_accounts = [
    cmd1,  # Full Command 1
    cmd2,  # Full Command 2
    cmd3,  # Full Command 3
#    cmd4,  # Full Command 4
]

partial_accounts = [
    cmd1,  # Partial Command 1
    cmd2,  # Partial Command 2
    cmd3,  # Partial Command 3
]



# Initialize tracking variables
#current = None
#consecutive = 0
#run_count = 0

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

        time.sleep(0.3)


    # Get screen size
#    size = d.window_size()
 #   x = size[0] // 2
  #  y_start = int(size[1] * 0.8)
   # y_end   = int(size[1] * 0.2)

#    print(f"[*] Swiping from ({x},{y_start}) -> ({x},{y_end})")
 #   d.swipe(x, y_start, x, y_end, 0.3)  # 0.3s duration


    # --- swipe up to unlock ---
 #   for _ in range(2):
    print("[*] Swiping up to show password field...")
    d.swipe_ext("up", scale=0.8)
     #   time.sleep(1)

    # --- enter password ---
    print("[*] Typing password...")
    d.send_keys(password, clear=False)
    time.sleep(0.5)

    # --- press Enter ---
    print("[*] Pressing Enter to confirm...")
    d.press("enter")

    print("[*] Unlock sequence complete.")



run_count = 0

last_account = None  # Track last account from previous run

while run_count < total_runs:

#    if run_count % 2 == 0:
 #       accounts = full_accounts  # Include cmd4 (yes for first, third, etc.)
  #  else:
   #     accounts = partial_accounts  # Exclude cmd4 (no for second, fourth, etc.)

    # Generate a random permutation of accounts
    perm = random.sample(accounts, len(accounts))

    # Ensure first of this run != last of previous run
    if last_account is not None and perm[0] == last_account:
        # Swap first with another random position
        swap_idx = random.randint(1, len(perm) - 1)
        perm[0], perm[swap_idx] = perm[swap_idx], perm[0]


    #unlock screen

 #   if run_count > 0:
#            unlock_device_redminote12turbo("mypassword")    

    # Execute in order
    for idx, account_cmd in enumerate(perm):
        try:
            subprocess.run(account_cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(f"[!] Child script exited with error ({e.returncode}). Stopping run_permut.")
            sys.exit(1)
        if not (run_count == total_runs - 1 and idx == len(perm) - 1):
            if (run_count + 1) % 5 == 0 and idx == len(perm) - 1:
                        refresh_ip(500, 900)  # fixed 15 minutes
            else:
                        refresh_ip(40, 50)
    # Update tracker
    last_account = perm[-1]
    run_count += 1

    # Refresh IP if not the last run
#    if run_count < total_runs:
 #       refresh_ip(30, 40)  # 5–10 minutes delay
print("[*] All runs finished")
print_summary()
save_ip_stats_to_csv("ip_stats.csv")
print("[*] Stats appended to ip_stats.csv")
print("[*] Turning screen off...")
subprocess.run(["adb", "shell", "input", "keyevent", "26"])  # Power button -> turns screen off
