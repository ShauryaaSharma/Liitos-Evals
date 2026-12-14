"""Local clean-copy grading. Run untrusted patches only in an isolated container."""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('task',choices=['cache-weighted-replacement','signed-timestamp-range']); p.add_argument('patch',type=Path); p.add_argument('--logs',type=Path,required=True); a=p.parse_args()
root=Path(__file__).resolve().parents[1]; task=root/'tasks'/a.task
patch=a.patch.resolve(); logs=a.logs.resolve()
with tempfile.TemporaryDirectory() as d:
 work=Path(d)/'workspace'; shutil.copytree(task/'environment/base',work)
 subprocess.run(['git','init','-q'],cwd=work,check=True)
 subprocess.run(['git','apply','--check',str(patch)],cwd=work,check=True)
 subprocess.run(['git','apply',str(patch)],cwd=work,check=True)
 subprocess.run([sys.executable,str(task/'tests/grade.py'),str(work)],cwd=d,env=dict(os.environ,VERIFIER_LOG_DIR=str(logs)),check=True)
