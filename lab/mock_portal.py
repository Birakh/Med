import ipaddress
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class PortalHandler(BaseHTTPRequestHandler):
    server_version = "MEDALLIONNET-Lab"
    sys_version = ""

    def do_GET(self):
        if self.path == "/generate_204":
            self.send_response(302)
            self.send_header("Location", "/portal")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
        elif self.path == "/portal":
            body = ("<!doctype html><html><head><meta charset='utf-8'><title>MEDALLIONNET Lab</title></head>"
                    "<body><h1>MEDALLIONNET LAB</h1><p>Simulated authentication required.</p>"
                    "<p>This is a non-authenticating test page. Do not enter real credentials.</p></body></html>").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/status":
            body = json.dumps({"authenticated": False, "mode": "lab"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, fmt, *args):
        print("[LAB] " + (fmt % args))


def start_lab(host="127.0.0.1", port=8765):
    try:
        address = ipaddress.ip_address(host)
    except ValueError as error:
        raise ValueError("Lab host must be a literal loopback IP address") from error
    if address.version != 4 or not address.is_loopback:
        raise ValueError("The mock portal is restricted to IPv4 loopback addresses (127.0.0.1)")
    if not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("Lab port must be between 1 and 65535")
    server = ThreadingHTTPServer((str(address), port), PortalHandler)
    server.daemon_threads = True
    print("MEDALLIONNET LAB running (loopback only)")
    print(f"http://{address}:{server.server_port}/portal")
    print("Do not enter real credentials. Press CTRL+C to stop.")
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        print("\nStopping laboratory...")
    finally:
        server.server_close()
