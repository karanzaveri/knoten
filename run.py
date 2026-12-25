import json
import os
from pathlib import Path
import subprocess
import sys
import venv

root = Path(__file__).resolve().parent
os.chdir(root)
os.environ["PYTHONUTF8"] = "1"
os.environ.setdefault("BERLIN_DB_PATH",str(root/"data/berlin.duckdb"))
bin_dir = root/".venv"/("Scripts" if os.name=="nt" else "bin")
python = bin_dir/("python.exe" if os.name=="nt" else "python")
if not python.exists():
    venv.create(root/".venv",with_pip=True)

def run(*args):
    print(json.dumps({"step":str(args[1])}),flush=True)
    subprocess.run(args,check=True)

if "--installed" not in sys.argv:
    run(python,"-m","pip","install","-r","requirements.txt")
for script in ["ingestion/stitch.py","ingestion/trial.py","ai_enrichment/classify.py"]:
    run(python,script)
run(bin_dir/("dbt.exe" if os.name=="nt" else "dbt"),"build","--project-dir","dbt_project","--profiles-dir","dbt_project","--vars","{fixture_assertions: true}")
run(python,"app_or_bi/weekly_brief.py")
for script in ["twin.py","commercial.py","forecast.py"]:
    run(python,script,*(["--full"] if "--full" in sys.argv else []))
if "--build" not in sys.argv:
    if "--workbench" in sys.argv:
        run(python,"-m","streamlit","run","app_or_bi/dashboard.py")
    else:
        os.environ["NETWORK_PATH"]="data/full" if "--full" in sys.argv else "data/demo"
        print("Open http://127.0.0.1:8530",flush=True)
        run(python,"platform_server.py")
