import os
import sys
import time
import subprocess
import signal

USERNAME = os.getenv("SUDO_USER") or os.getenv("USER")
SD_MOUNT_BASE = f"/media/{USERNAME}"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PROCESSING_SCRIPT = os.path.join(SCRIPT_DIR, "frame_manager.py")
process = None


def get_refresh_time(sd_path, filename="refresh_time.txt"):
    file_path = os.path.join(sd_path, filename)
    if os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                number = f.read().strip()
                if number.isdigit():
                    return int(number)
                else:
                    print(f"Invalid number in {filename}, defaulting to 600")
                    return 600
        except Exception as e:
            print(f"Error reading {filename}: {e}")
            return 600
    else:
        print(f"{filename} not found, defaulting to 600")
        return 600


def start_frame_manager(sd_path):
    global process
    if process is not None and process.poll() is None:
        print("Stopping existing frame manager...")
        process.send_signal(signal.SIGTERM)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            print("Frame manager did not stop in time, killing...")
            process.kill()
            process.wait()
        print("Existing frame manager stopped.")

    refresh_time_sec = get_refresh_time(sd_path)
    print(f"Starting frame manager with path {sd_path}...")
    process = subprocess.Popen(
        ["python3", IMAGE_PROCESSING_SCRIPT, sd_path, str(refresh_time_sec)],
        stdout=sys.stdout,
        stderr=sys.stderr,
        text=True,
    )
    print("Started.")


def monitor_sd_card():
    global process
    sd_inserted = False

    while True:
        try:
            items = os.listdir(SD_MOUNT_BASE)
            valid_dirs = [item for item in items if os.path.isdir(os.path.join(SD_MOUNT_BASE, item))]

            if valid_dirs:
                sd_path = os.path.join(SD_MOUNT_BASE, valid_dirs[0])
                if not sd_inserted:
                    print("SD card inserted. Starting frame manager...")
                    start_frame_manager(sd_path)
                    sd_inserted = True
            else:
                if sd_inserted:
                    print("SD card removed.")
                    sd_inserted = False

        except Exception as e:
            print(f"Error monitoring SD card: {e}")

        time.sleep(2)


def cleanup_stale_mounts():
    for folder in os.listdir(SD_MOUNT_BASE):
        full_path = os.path.join(SD_MOUNT_BASE, folder)

        if not os.path.isdir(full_path):
            continue

        if not os.access(full_path, os.R_OK | os.X_OK):
            print(f"Stale or inaccessible mount detected: {full_path}, attempting to remove...")
            try:
                subprocess.run(["sudo", "rm", "-r", full_path], check=True)
                print(f"Removed stale mount folder: {full_path}")
            except subprocess.CalledProcessError as e:
                print(f"Failed to remove {full_path}: {e}")
            except Exception as e:
                print(f"Unexpected error removing {full_path}: {e}")


if __name__ == "__main__":
    cleanup_stale_mounts()
    monitor_sd_card()
