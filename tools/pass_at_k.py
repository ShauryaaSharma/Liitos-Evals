"""Report only actual valid independent attempts; invalid runs stay separate."""
import argparse,math,json
p=argparse.ArgumentParser(); p.add_argument('n',type=int); p.add_argument('c',type=int); a=p.parse_args()
if not 0<=a.c<=a.n: p.error('require 0 <= c <= n')
print(json.dumps({'valid_attempts':a.n,'successes':a.c,'pass@1':a.c/a.n if a.n else None,'pass@3':1-math.comb(a.n-a.c,3)/math.comb(a.n,3) if a.n>=3 else None},indent=2))
