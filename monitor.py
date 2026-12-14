"""Lightweight Linux system monitor with a small Flask dashboard."""

import os
import platform
import socket
import time
from datetime import datetime
from pathlib import Path

import psutil
from flask import Flask, jsonify, render_template


ROOT = Path(__file__).resolve().parent
SCAN_PATH = Path(os.environ.get("FILE_SCAN_PATH", str(Path.home() / "Documents"))).expanduser()
EXTENSIONS = (".txt", ".py", ".pdf", ".jpg")
FILE_STATS_CACHE_SECONDS = 5
_file_stats_cache = {"timestamp": 0.0, "value": None}
_cpu_usage_percent = None
app = Flask(__name__, template_folder=str(ROOT / "templates"), static_folder=str(ROOT / "static"))


def get_ip_address():
    """Find the address used for the default route without sending any data."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 1))  # TEST-NET address; connect() sends no packet for UDP.
        return sock.getsockname()[0]
    except OSError:
        return "Unavailable"
    finally:
        sock.close()


def get_processes():
    samples = []
    for process in psutil.process_iter(("pid", "name", "memory_percent")):
        try:
            info = process.info
            samples.append((process, {
                "pid": info["pid"], "name": info["name"] or "Unknown",
                "memory_percent": info["memory_percent"] or 0.0,
            }, process.cpu_times()))
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    started = time.perf_counter()
    time.sleep(0.1)
    elapsed = time.perf_counter() - started
    processes = []
    for process, item, previous_times in samples:
        try:
            current_times = process.cpu_times()
            cpu_delta = (current_times.user + current_times.system) - (previous_times.user + previous_times.system)
            item["cpu_percent"] = max(0.0, cpu_delta * 100 / elapsed)
            processes.append(item)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return processes


def get_file_stats():
    now = time.monotonic()
    if _file_stats_cache["value"] is not None and now - _file_stats_cache["timestamp"] < FILE_STATS_CACHE_SECONDS:
        return _file_stats_cache["value"]

    counts = dict.fromkeys(EXTENSIONS, 0)
    if SCAN_PATH.is_dir():
        pending = [SCAN_PATH]
        while pending:
            current_dir = pending.pop()
            try:
                with os.scandir(current_dir) as entries:
                    for entry in entries:
                        if entry.name.startswith("."):
                            continue
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                pending.append(Path(entry.path))
                            elif entry.is_file(follow_symlinks=False):
                                extension = Path(entry.name).suffix.lower()
                                if extension in counts:
                                    counts[extension] += 1
                        except OSError:
                            continue
            except OSError:
                continue

    total = sum(counts.values())
    result = {
        "path": str(SCAN_PATH),
        "total": total,
        "extensions": [
            {"extension": extension, "count": count,
             "percentage": round(count * 100 / total, 1) if total else 0.0}
            for extension, count in counts.items()
        ],
    }
    _file_stats_cache.update(timestamp=now, value=result)
    return result


def collect_stats():
    global _cpu_usage_percent

    memory = psutil.virtual_memory()
    uptime_seconds = max(0, int(time.time() - psutil.boot_time()))
    try:
        distribution = platform.freedesktop_os_release()
        operating_system = f"{distribution.get('NAME', platform.system())} {distribution.get('VERSION_ID', '')}".strip()
    except (AttributeError, OSError):
        operating_system = f"{platform.system()} {platform.release()}"

    frequency = psutil.cpu_freq()
    # A longer sample avoids displaying short-lived 0 % values on an idle VM.
    measured_cpu = psutil.cpu_percent(interval=0.5)
    if _cpu_usage_percent is None:
        _cpu_usage_percent = measured_cpu
    else:
        # Keep the display readable without hiding real activity.
        _cpu_usage_percent = (_cpu_usage_percent * 0.65) + (measured_cpu * 0.35)
    cpu_usage_percent = round(_cpu_usage_percent, 1)
    processes = get_processes()
    ip_address = get_ip_address()
    try:
        connected_users = len(psutil.users())
    except (OSError, PermissionError):
        connected_users = 0
    # The dashboard's main process list is specifically ranked by RAM usage.
    top_processes = sorted(processes, key=lambda item: item["memory_percent"], reverse=True)[:5]

    return {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "system": {
            "hostname": platform.node(),
            "operating_system": operating_system,
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).astimezone().isoformat(timespec="seconds"),
            "uptime_seconds": uptime_seconds,
            "connected_users": connected_users,
            "ip_address": ip_address,
        },
        "cpu": {
            "cores": psutil.cpu_count(logical=True) or 0,
            "frequency_ghz": round(frequency.current / 1000, 2) if frequency and frequency.current else None,
            "usage_percent": cpu_usage_percent,
        },
        "memory": {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "used_gb": round(memory.used / (1024 ** 3), 2),
            "usage_percent": memory.percent,
        },
        "network": {"ip_address": ip_address},
        "processes": {
            "top": top_processes,
            "by_cpu": sorted(processes, key=lambda item: item["cpu_percent"], reverse=True),
            "by_memory": sorted(processes, key=lambda item: item["memory_percent"], reverse=True),
        },
        "files": get_file_stats(),
    }



@app.get("/")
def dashboard():
    data = collect_stats()

    return render_template(
        "template.html",

        # Informations générales
        generated_at=data["generated_at"],
        hostname=data["system"]["hostname"],
        operating_system=data["system"]["operating_system"],
        boot_time=data["system"]["boot_time"],
        uptime_seconds=data["system"]["uptime_seconds"],
        connected_users=data["system"]["connected_users"],

        # Processeur
        cpu_usage_percent=data["cpu"]["usage_percent"],
        cpu_cores=data["cpu"]["cores"],
        cpu_frequency_ghz=data["cpu"]["frequency_ghz"],

        # Mémoire
        memory_usage_percent=data["memory"]["usage_percent"],
        memory_used_gb=data["memory"]["used_gb"],
        memory_total_gb=data["memory"]["total_gb"],

        # Réseau
        ip_address=data["network"]["ip_address"],

        # Processus
        top_processes=data["processes"]["top"],

        # Analyse des fichiers
        file_scan_path=data["files"]["path"],
        file_total=data["files"]["total"],
        file_extensions=data["files"]["extensions"]
    )



@app.get("/api/stats")
def stats():
    return jsonify(collect_stats())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
