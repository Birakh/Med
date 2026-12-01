
from http.server import BaseHTTPRequestHandler, HTTPServer


class PortalHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/generate_204":
            self.send_response(302)
            self.send_header("Location", "/portal")
            self.end_headers()

        elif self.path == "/portal":
            body = b"""
            <html>
            <head><title>MEDALLIONNET Lab</title></head>
            <body>
                <h1>MEDALLIONNET LAB</h1>
                <p>Simulated authentication required.</p>
            </body>
            </html>
            """

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header(
                "Content-Length",
                str(len(body))
            )
            self.end_headers()
            self.wfile.write(body)

        elif self.path == "/status":
            body = b'{"authenticated": false, "mode": "lab"}'

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header(
                "Content-Length",
                str(len(body))
            )
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_error(404)

    def log_message(self, format, *args):
        print("[LAB]", format % args)


def start_lab():
    server = HTTPServer(
        ("127.0.0.1", 8765),
        PortalHandler
    )

    print("MEDALLIONNET LAB running")
    print("http://127.0.0.1:8765/portal")
    print("Press CTRL+C to stop")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping laboratory...")
    finally:
        server.server_close()


if __name__ == "__main__":
    start_lab()
