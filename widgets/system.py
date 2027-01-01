# title: System
# side: left
# refresh: 10
# order: 10
import os
import shutil

info = {}
with open("/proc/meminfo") as f:
    for line in f:
        key, value = line.split(":")
        info[key] = int(value.split()[0])
used = 1 - info["MemAvailable"] / info["MemTotal"]
disk = shutil.disk_usage(os.path.expanduser("~"))
print(f"Load | {os.getloadavg()[0]:.1f} on {os.cpu_count()} cores")
print(f"Memory | {used:.0%} used")
print(f"Disk | {disk.free / 1e9:.0f} GB free")
