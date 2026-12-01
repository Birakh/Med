
import socket
import ssl


def inspect_tls(host, port=443):
    context = ssl.create_default_context()

    try:
        with socket.create_connection(
            (host, port),
            timeout=5
        ) as connection:

            with context.wrap_socket(
                connection,
                server_hostname=host
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

                return {
                    "host": host,
                    "status": "VERIFIED",
                    "tls_version": secure_socket.version(),
                    "cipher": secure_socket.cipher()[0],
                    "certificate_subject": str(
                        certificate.get("subject")
                    ),
                    "certificate_expiry": certificate.get(
                        "notAfter"
                    )
                }

    except (OSError, ssl.SSLError) as error:
        return {
            "host": host,
            "status": "FAILED",
            "error": str(error)
        }
