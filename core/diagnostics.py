from __future__ import annotations

import logging
import platform
import re
import socket
import subprocess
from urllib.parse import urlsplit

import httpx

LOGGER = logging.getLogger("medallionnet")


def get_local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # UDP connect selects the route; it does not transmit application data.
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
        result = subprocess.run(command, capture_output=True, text=True, timeout=5, check=True)
        match = re.search(patterns[system], result.stdout)
        return match.group(1) if match else "Not found"
    except (OSError, subprocess.SubprocessError):
        return "Not found"


def check_dns(host, budget):
    budget.reserve(dns=1)
    try:
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        result = {"status": "OK", "addresses": sorted({item[4][0] for item in addresses})}
    except socket.gaierror as error:
        result = {"status": "FAILED", "error_type": type(error).__name__}
    LOGGER.info("dns_check_completed", extra={"status": result["status"]})
    return result


def check_connectivity(url, timeout, budget):
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Connectivity URL must use HTTP or HTTPS and include a hostname")
    budget.reserve(http=1, connections=1)
    timeout = min(float(timeout), budget.remaining_seconds())
    if timeout <= 0:
        raise RuntimeError("Maximum execution duration exceeded")
    try:
        with httpx.stream("GET", url, timeout=timeout, follow_redirects=False, verify=True) as response:
            total = 0
            # Bound the decoded response body before retaining it in memory.
            for chunk in response.iter_bytes():
                total += len(chunk)
                if total > budget.remaining_bytes():
                    raise RuntimeError("Response exceeded remaining byte budget")
                budget.record_bytes(len(chunk))
            result = {
                "status": "OK" if response.status_code == 204 else "CHECK",
                "http_status": response.status_code,
                "redirect": response.headers.get("location"),
                "content_type": response.headers.get("content-type"),
                "response_bytes": total,
            }
    except httpx.HTTPError as error:
        result = {"status": "FAILED", "error_type": type(error).__name__}
    LOGGER.info("connectivity_check_completed", extra={"status": result["status"]})
    return result


def run_diagnostics(url, tls_host, timeout, budget):
    dns = check_dns(tls_host, budget)
    connectivity = check_connectivity(url, timeout, budget)
    LOGGER.info("local_network_discovery_completed")
    return {
        "platform": platform.platform(),
        "local_ip": get_local_ip(),
        "gateway": get_gateway(),
        "dns": dns,
        "connectivity": connectivity,
        "traffic": budget.summary(),
    }
