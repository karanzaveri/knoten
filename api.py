"""Read-only local operations API."""
import json
import os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse,parse_qs

from app_or_bi.control import load,stream,snapshot,investigate

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request=urlparse(self.path)
        if request.path=="/health":
            body={"status":"ok"}
        elif request.path=="/v1/replay":
            try:
                minute=int(parse_qs(request.query).get("minute",["1320"])[0])
                if not 0<=minute<1440:
                    raise ValueError()
            except ValueError:
                return self.send_error(400,"Expected minute 0 through 1439")
            closed,metrics,_=snapshot(*self.server.events,minute)
            body=dict(minute=minute,synthetic=True,metrics=metrics,
                evidence=investigate(closed).to_dict("records"))
        else:
            return self.send_error(404)
        encoded=json.dumps(body,allow_nan=False).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

def server(folder,port=8080):
    http=ThreadingHTTPServer((os.getenv("BIND_HOST","127.0.0.1"),port),Handler)
    http.events=stream(load(folder))
    return http

if __name__=="__main__":
    server(Path(os.getenv("NETWORK_PATH","data/demo"))).serve_forever()
