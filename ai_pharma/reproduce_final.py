"""CP6 reproducibility runner: capture each verified command and its actual exit status."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
COMMANDS=[
    ["-m","unittest","discover","-s","tests"],
    ["-m","ai_pharma.literature","build","--check"],
    ["-m","ai_pharma.literature","verify","--require-snapshots"],
    ["-m","ai_pharma.review","check"],
    ["-m","ai_pharma.dataset","check"],
    ["-m","ai_pharma.curation","check"],
    ["-m","ai_pharma.grouping","check"],
    ["-m","ai_pharma.model_split","check"],
    ["-m","ai_pharma.benchmark","check"],
    ["-m","ai_pharma.benchmark_figures","check"],
    ["-m","ai_pharma.candidate_proposals","check"],
]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    a=p.parse_args()
    records=[]
    for args in COMMANDS:
        r=subprocess.run([sys.executable,*args],cwd=a.root,capture_output=True,text=True,encoding="utf-8",errors="replace")
        records.append({"args":args,"exit_code":r.returncode,"stdout":r.stdout,"stderr":r.stderr})
        print(f"{'PASS' if not r.returncode else 'FAIL'} {' '.join(args)}",flush=True)
    n=re.search(r"Ran (\d+) tests",records[0]["stderr"])
    skipped=re.search(r"skipped=(\d+)",records[0]["stderr"])
    summary={"date_utc":datetime.now(timezone.utc).isoformat(),"python":sys.version,"commands":records,
             "commands_passed":sum(r["exit_code"]==0 for r in records),"commands_total":len(records),
             "unit_tests_ran":int(n.group(1)) if n else None,"unit_tests_skipped":int(skipped.group(1)) if skipped else 0,
             "all_passed":all(r["exit_code"]==0 for r in records)}
    (a.root/"reports/reproduction_final.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    return 0 if summary["all_passed"] else 1
if __name__=="__main__":
    raise SystemExit(main())
