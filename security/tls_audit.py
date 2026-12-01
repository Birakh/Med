import logging
import socket
import ssl

LOGGER = logging.getLogger("medallionnet")


def inspect_tls(host, port=443, timeout=5, budget=None, guard=None):
    if not host or any(char in host for char in "/\\@"):
        raise ValueError("TLS inspection requires a hostname, not a URL")
    if guard:
        guard.check()
    if budget:
        budget.reserve(connections=1)
        timeout = min(float(timeout), budget.remaining_seconds())
    if timeout <= 0:
        raise RuntimeError("Maximum execution duration exceeded")
    context = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=timeout) as conn:
            with context.wrap_socket(conn, server_hostname=host) as secure:
                certificate = secure.getpeercert()
                cipher = secure.cipher()
                result = {
                    "host": host,
                    "port": port,
                    "status": "VERIFIED",
                    "tls_version": secure.version(),
                    "cipher": cipher[0] if cipher else None,
                    "certificate_expiry": certificate.get("notAfter"),
                    "hostname_verification": "PASSED",
                    "certificate_validation": "PASSED",
                }
    except (OSError, ssl.SSLError) as error:
        result = {"host": host, "port": port, "status": "FAILED", "error_type": type(error).__name__}
    LOGGER.info("tls_inspection_completed", extra={"status": result["status"]})
    return result
