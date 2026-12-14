import json, os, subprocess, sys, tempfile, unittest, io
from pathlib import Path
here=Path(__file__).resolve().parent
workspace=Path(sys.argv[1]).resolve()
criteria=json.loads((here/'rubric.json').read_text())
results=[]
sys.path[:0]=[str(workspace),str(here)]
with tempfile.TemporaryDirectory() as td:
 for c in criteria:
  env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(workspace),str(here)]),PYTHONDONTWRITEBYTECODE='1')
  stream=io.StringIO(); suite=unittest.defaultTestLoader.loadTestsFromName(c['check']); result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
  results.append(dict(id=c['id'],passed=result.wasSuccessful(),weight=c['weight'],blocker=c['blocker'],output=stream.getvalue()))
score=0 if any(x['blocker'] and not x['passed'] for x in results) else sum(x['weight'] for x in results if x['passed'])
report=dict(score=score/100,success=score>=90,criteria=results)
print(json.dumps(report,indent=2))
logs=Path(os.environ.get('VERIFIER_LOG_DIR','/logs/verifier')); logs.mkdir(parents=True,exist_ok=True)
(logs/'reward.txt').write_text(str(int(report['success']))+'\n'); (logs/'reward.json').write_text(json.dumps({'reward': int(report['success']), 'score': report['score']},indent=2))
(logs/'criteria.json').write_text(json.dumps(report,indent=2))
