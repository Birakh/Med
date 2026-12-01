import socket
import ssl


def inspect_tls(host, port=443):
    context = ssl.create_default_context()

    try:
        with socket.create_connection((host, port), timeout=5) as conn:
            with context.wrap_socket(
                conn, server_hostname=host
            ) as secure:
                certificate = secure.getpeercert()
                cipher = secure.cipher()

                return {
                    "host": host,
                    "status": "VERIFIED",
                    "tls_version": secure.version(),
                    "cipher": cipher[0] if cipher else None,
                    "certificate_expiry": certificate.get("notAfter"),
                }

    except (OSError, ssl.SSLError) as error:
        return {
            "host": host,
            "status": "FAILED",
            "error": str(error),
        }
