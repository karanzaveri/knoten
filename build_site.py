"""Package a deterministic, read-only public edition with no server dependencies."""
import gzip
import shutil
import json
from pathlib import Path

target=Path("dist")
target.mkdir(exist_ok=True)
for path in Path("web").iterdir():
    if path.is_file() and path.suffix in {".js",".css",".html",".json",".woff2",".txt",".svg"}:
        shutil.copyfile(path,target/path.name)
assets={"network/map":"map","app_or_bi/berlin":"geo","market/catalog":"catalog","market/cities":"cities",
        "dispatch/results":"dispatch","analyst/results":"analyst","analyst/evaluation":"evaluation","population/audit":"audit"}
for source,name in assets.items():
    shutil.copyfile(source+".json",target/(name+".json"))
for path in Path("public_cache").glob("*.json.gz"):
    (target/path.stem).write_bytes(gzip.decompress(path.read_bytes()))

def change(file,*pairs):
    path=target/file
    content=path.read_text(encoding="utf8")
    for a,b in pairs:
        assert a in content,a
        content=content.replace(a,b)
    path.write_text(content,encoding="utf8")

change("index.html",('src="/','src="./'),('href="/','href="./'),
       ('<title>', '<script defer src="./public.js"></script><title>'),
       ('Last-mile intelligence','Public edition · Precomputed scenarios'))
change("style.css",("/inter.woff2","./inter.woff2"))
change("views.js",("[0, 5, 10, 15, 20, 30, 40, 50]","[0, 20, 50]"),
       ("Math.min(1439, minute + 5)","Math.min(1425, minute + 15)"),("minute < 1439","minute < 1425"))
change("app.js",('max="1439"','max="1425" step="15"'))
change("map.js",("[10, 15, 20, 25, 30, 40]","[20]"),('["bike", "car"]','["bike"]'),("[0, 10, 20, 30, 50]","[0]"))
print("Static assets",len(list(target.iterdir())))
