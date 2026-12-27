"""A made-up shop: a server on this computer, the client library of the shop, and a program that uses it."""
import http.server
import json
import threading
import time
import urllib.error
import urllib.request

STOCK = {"tea": 12, "coffee": 3}


class Handler(http.server.BaseHTTPRequestHandler):
    """/stock/NAME. The server can be told to misbehave: /broken, /slow, /garbled in front of the path."""

    def do_GET(self):                                       # noqa: N802 - the name is given by http.server
        mode, _, name = self.path.lstrip("/").rpartition("stock/")
        mode = mode.strip("/")
        if mode == "slow":
            time.sleep(0.6)
        if mode == "broken":
            return self.reply(500, b'{"error": "database is down"}')
        if mode == "garbled":
            return self.reply(200, b'[{"name": "tea", "le')
        rows = [{"name": n, "left": left} for n, left in STOCK.items() if n == name]
        return self.reply(200, json.dumps(rows).encode())

    def reply(self, code, body):
        try:
            self.send_response(code)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):     # the client did not wait for the slow answer
            pass

    def log_message(self, *a):
        pass


def start_server():
    """(server, address). It listens on this computer only."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


class ShopClient:
    """The client library. Like some real ones, it logs a server error and gives back an empty list."""

    def __init__(self, address, timeout=0.2):
        self.address, self.timeout, self.log = address, timeout, []

    def stock(self, name):
        try:
            with urllib.request.urlopen(f"{self.address}/stock/{name}", timeout=self.timeout) as reply:
                return json.loads(reply.read())
        except urllib.error.HTTPError as error:
            self.log.append(f"server error {error.code}")   # only the log knows
            return []


def order_more(client, name):
    """The program under test: how many to order, so that 10 are on the shelf."""
    rows = client.stock(name)
    left = rows[0]["left"] if rows else 0
    return max(10 - left, 0)
