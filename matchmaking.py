"""Toy offline simulation: evaluate rating-based pairing, not a live queue."""
import argparse,csv
from pathlib import Path
import numpy as np
from ratings import Elo,GaussianSkill

def run(seed=42,players=500,rounds=25,mode='elo'):
    if players<4 or players%2 or rounds<1: raise ValueError('even players >=4 and positive rounds required')
    rng=np.random.default_rng(seed); skill=rng.normal(0,1,players)
    if mode=='elo': model=Elo(); score=lambda i:model.get(i)
    elif mode=='gaussian_1v1': model=GaussianSkill(); score=lambda i:model.get(i).mu
    elif mode=='ts2_inspired': model=GaussianSkill(feature_sd=1.5);score=lambda i:model.get(i).mu
    else: raise ValueError('unknown mode')
    gaps=[]; mismatches=[]
    for _ in range(rounds):
        # Shuffle before sorting so equal starting ratings are paired randomly.
        order=sorted(rng.permutation(players).tolist(),key=score)
        for a,b in zip(order[::2],order[1::2]):
            gaps.append(abs(skill[a]-skill[b]));mismatches.append(int(abs(skill[a]-skill[b])>1))
            y=int(skill[a]+rng.normal()>skill[b]+rng.normal())
            features=(float(skill[a]+rng.normal(0,1.5)),float(skill[b]+rng.normal(0,1.5)))
            model.update(a,b,y,features)
    return {'model':mode,'mean_true_skill_gap':float(np.mean(gaps)),'large_gap_share':float(np.mean(mismatches)),'matches':len(gaps)}

def main():
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=42);a=p.parse_args()
    rows=[run(seed=a.seed,mode=m) for m in ('elo','gaussian_1v1','ts2_inspired')];Path('results').mkdir(exist_ok=True)
    with open('results/matchmaking.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    for row in rows:print(row)
if __name__=='__main__':main()
