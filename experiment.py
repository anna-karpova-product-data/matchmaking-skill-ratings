"""Chronological evaluation on a shared synthetic match stream."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from ratings import Elo,GaussianSkill

def run(seed=42,players=500,rounds=40,telemetry_sd=1.5):
    if players<4 or players%2 or rounds<1 or telemetry_sd<=0: raise ValueError('players must be even >= 4; positive rounds and telemetry noise required')
    rng=np.random.default_rng(seed); skill=rng.normal(0,1,players)
    models={'elo':Elo(), 'gaussian_1v1':GaussianSkill(), 'ts2_inspired':GaussianSkill(feature_sd=telemetry_sd)}; records=[]
    for round_ in range(rounds):
        # Common match stream isolates rating quality, not matchmaking policies.
        for a,b in rng.permutation(players).reshape(-1,2):
            a=int(a); b=int(b); y=int(skill[a]+rng.normal()>skill[b]+rng.normal())
            features=(float(skill[a]+rng.normal(0,telemetry_sd)),float(skill[b]+rng.normal(0,telemetry_sd)))
            for name,model in models.items():
                p=float(np.clip(model.probability(a,b),1e-12,1-1e-12))
                records.append({'model':name,'round':round_+1,'brier':(p-y)**2,'log_loss':-float(np.log(p if y else 1-p)),'correct':int((p>=.5)==bool(y))})
                model.update(a,b,y,features)
    return records

def summarize(records):
    out=[]
    for model in sorted(set(x['model'] for x in records)):
        for phase,select in [('early',lambda r:r<=5),('later',lambda r:r>5)]:
            x=[v for v in records if v['model']==model and select(v['round'])]
            if x: out.append({'model':model,'phase':phase,'matches':len(x),'brier':float(np.mean([v['brier'] for v in x])),'log_loss':float(np.mean([v['log_loss'] for v in x])),'accuracy':float(np.mean([v['correct'] for v in x]))})
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--seed',type=int,default=42);p.add_argument('--players',type=int,default=500);p.add_argument('--rounds',type=int,default=40);p.add_argument('--telemetry-sd',type=float,default=1.5);p.add_argument('--output',type=Path,default=Path('results/summary.csv'));a=p.parse_args()
    rows=summarize(run(a.seed,a.players,a.rounds,a.telemetry_sd));a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
