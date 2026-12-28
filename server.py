#!/usr/bin/env python3
"""
Server pengganti app.json Alyn SA-MP Mobile (status "App server is down").

Launcher Alyn (UpdateService.b -> y5/m.b) mengambil app.json lalu membaca:
  app_server_status : bool   -> false = dialog "App server is down"
  app_beta_status   : bool
  game_version      : string -> dibandingkan persis (equals) dengan versionName APK
  game_url          : string -> URL APK update (dipakai hanya bila versi beda)
  full_list_url     : string -> URL JSON daftar file (mode full)
  lite_list_url     : string -> URL JSON daftar file (mode lite)
  samp_list_url     : string -> URL JSON daftar file SAMP
Daftar file formatnya: {"files": [{"name","path","size","url","gpu"}, ...]}
Daftar kosong = tidak ada file kurang = launcher lanjut normal.

Jalankan:
  python3 server.py                 # port 8080
  PORT=80 python3 server.py         # port lain
  GAME_VERSION=16.1 python3 server.py

URL list di app.json dibuat otomatis dari Host yang diminta client,
jadi server ini bisa dipasang di domain/IP apa saja tanpa edit kode.

PENTING: APK yang sudah terpasang masih mengambil URL GitHub lama yang
404. Server ini baru kepakai kalau URL di APK dipatch ke alamat server
ini, atau repo GitHub-nya hidup lagi dengan file app.json yang sama.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GAME_VERSION = os.environ.get("GAME_VERSION", "16.1")   # harus sama persis versionName APK
GAME_URL = os.environ.get("GAME_URL", "")               # URL APK bila mau memaksa update
APP_SERVER_STATUS = os.environ.get("APP_SERVER_STATUS", "true").lower() == "true"
APP_BETA_STATUS = os.environ.get("APP_BETA_STATUS", "false").lower() == "true"
PORT = int(os.environ.get("PORT", "8080"))

EMPTY_LIST = {"files": []}


def app_json(base):
    return {
        "app_server_status": APP_SERVER_STATUS,
        "app_beta_status": APP_BETA_STATUS,
        "game_version": GAME_VERSION,
        "game_url": GAME_URL,
        "full_list_url": base + "/full_list.json",
        "lite_list_url": base + "/lite_list.json",
        "samp_list_url": base + "/samp_list.json",
    }


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0].rstrip("/") or "/"
        proto = self.headers.get("X-Forwarded-Proto", "http")
        base = "%s://%s" % (proto, self.headers.get("Host", "localhost"))
        if path in ("/", "/app.json"):
            self._send_json(app_json(base))
        elif path in ("/full_list.json", "/lite_list.json", "/samp_list.json"):
            self._send_json(EMPTY_LIST)
        elif path in ("/changelog", "/servers", "/banned"):
            body = b""
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", "0")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    print("Alyn status server jalan di port %d (game_version=%s)" % (PORT, GAME_VERSION))
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
