import platform
import re
import socket
import subprocess

import httpx


def get_local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("1.1.1.1", 80))
        return sock.getsockname()[0]
    except OSError:
        return "Unavailable"
    finally:
        sock.close()


def get_gateway():
    system = platform.system()

    commands = {
        "Linux": ["ip", "-4", "route", "show", "default"],
        "Darwin": ["route", "-n", "get", "default"],
        "Windows": ["route", "print", "-4"],
    }

    patterns = {
        "Linux": r"default via ([0-9.]+)",
        "Darwin": r"gateway:\s*([0-9.]+)",
        "Windows": r"\s*0\.0\.0\.0\s+0\.0\.0\.0\s+([0-9.]+)",
    }

    command = commands.get(system)
    if not command:
        return "Unsupported platform"

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        match = re.search(patterns[system], result.stdout)
        return match.group(1) if match else "Not found"
    except (OSError, subprocess.SubprocessError):
        return "Not found"


def check_dns(host, budget):
    budget.reserve(dns=1)

    try:
        addresses = socket.getaddrinfo(
            host, 443, type=socket.SOCK_STREAM
        )
        return {
            "status": "OK",
            "addresses": sorted({item[4][0] for item in addresses}),
        }
    except socket.gaierror as error:
        return {"status": "FAILED", "error": str(error)}


def check_connectivity(url, timeout, budget):
    budget.reserve(http=1, connections=1)

    try:
        response = httpx.get(
            url,
            timeout=timeout,
            follow_redirects=False,
        )

        budget.record_bytes(len(response.content))

        return {
            "status": "OK" if response.status_code == 204 else "CHECK",
            "http_status": response.status_code,
            "redirect": response.headers.get("location"),
            "content_type": response.headers.get("content-type"),
            "response_bytes": len(response.content),
        }
    except httpx.HTTPError as error:
        return {"status": "FAILED", "error": str(error)}


def run_diagnostics(url, tls_host, timeout, budget):
    dns = check_dns(tls_host, budget)
    connectivity = check_connectivity(url, timeout, budget)

    return {
        "platform": platform.platform(),
        "local_ip": get_local_ip(),
        "gateway": get_gateway(),
        "dns": dns,
        "connectivity": connectivity,
        "traffic": budget.summary(),
    }
