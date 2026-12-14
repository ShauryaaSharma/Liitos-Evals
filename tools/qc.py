import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for task in sorted((root/'tasks').iterdir()):
 assert (task/'rubric.json').read_bytes() == (task/'tests/rubric.json').read_bytes(), 'Rubric copies differ'
 for mode in ['baseline','baseline','reference','reference','shortcut']:
  with tempfile.TemporaryDirectory() as d:
   work=Path(d)/'workspace'; shutil.copytree(task/'environment/base',work)
   if mode!='baseline':
    subprocess.run(['patch','-p1','-i',str(task/'solution'/f'{mode}.patch')],cwd=work,check=True,capture_output=True)
   p=subprocess.run([sys.executable,str(task/'tests/grade.py'),str(work)],env=dict(os.environ,VERIFIER_LOG_DIR=d),capture_output=True,text=True,check=True)
   report=json.loads(p.stdout); count=len(list((root/'evidence').glob(f'{task.name}-{mode}-*.json')))+1
   (root/'evidence'/f'{task.name}-{mode}-{count}.json').write_text(p.stdout)
   print(task.name,mode,report['score'],report['success'],flush=True)
   if mode=='reference':
    subprocess.run([sys.executable,'-m','unittest','discover','-s','tests'],cwd=work,env=dict(os.environ,PYTHONPATH=str(work)),check=True)
