"""Synthetic discrete-time queue policy comparison; not a rating benchmark."""
from __future__ import annotations
import argparse,json,math,random,statistics
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Player:
    player_id: int
    arrival: int
    region: int
    true_skill: float
    estimated_skill: float

@dataclass(frozen=True)
class Policy:
    max_gap: float
    bot_after: int
    def __post_init__(self):
        if self.max_gap<0 or self.bot_after<0:raise ValueError('Invalid policy')

def arrivals(seed: int, duration: int=600, rate: float=.8) -> list[Player]:
    if duration<1 or not 0<rate<=1:raise ValueError('Invalid arrival parameters')
    r=random.Random(seed); players=[]
    for t in range(duration):
        if r.random()<rate:
            true=r.gauss(0,1);players.append(Player(len(players),t,r.randrange(2),true,true+r.gauss(0,.35)))
    return players

def simulate(players: list[Player], policy: Policy) -> list[dict]:
    if len({p.player_id for p in players})!=len(players):raise ValueError('Duplicate player IDs')
    ordered=sorted(players,key=lambda p:(p.arrival,p.player_id));queue=[];rows=[];ix=0;t=0
    while ix<len(ordered) or queue:
        while ix<len(ordered) and ordered[ix].arrival<=t:queue.append(ordered[ix]);ix+=1
        # Oldest first; closest estimated rating within same region and gap.
        queue.sort(key=lambda p:(p.arrival,p.player_id));unmatched=[]
        while queue:
            p=queue.pop(0)
            eligible=[q for q in queue if q.region==p.region and abs(p.estimated_skill-q.estimated_skill)<=policy.max_gap]
            if eligible:
                q=min(eligible,key=lambda q:(abs(q.estimated_skill-p.estimated_skill),q.arrival,q.player_id));queue.remove(q)
                for a,b in ((p,q),(q,p)):rows.append({'id':a.player_id,'opponent':b.player_id,'wait':t-a.arrival,'bot':False,'skill_gap':abs(a.true_skill-b.true_skill),'region':a.region})
            elif t-p.arrival>=policy.bot_after:
                # Bot is assumed equal to estimated skill; actual bot skill is not measured.
                rows.append({'id':p.player_id,'opponent':None,'wait':t-p.arrival,'bot':True,'skill_gap':None,'region':p.region})
            else:unmatched.append(p)
        queue=unmatched;t+=1
    return rows

def summary(rows):
    waits=[r['wait'] for r in rows];gaps=[r['skill_gap'] for r in rows if not r['bot']]
    return {'players':len(rows),'mean_wait_s':statistics.mean(waits),'bot_share':statistics.mean(r['bot'] for r in rows),'mean_human_skill_gap':statistics.mean(gaps) if gaps else None}

def compare(seeds=10):
    if seeds<2:raise ValueError('At least two seeds')
    policies={'strict':Policy(.25,30),'relaxed':Policy(.75,30)};runs={k:[] for k in policies}
    for seed in range(seeds):
        data=arrivals(seed)
        for name,policy in policies.items():runs[name].append(summary(simulate(data,policy)))
    result={}
    for name,items in runs.items():
        result[name]={}
        for key in ('mean_wait_s','bot_share','mean_human_skill_gap'):
            values=[i[key] for i in items if i[key] is not None];avg=statistics.mean(values);half=1.96*statistics.stdev(values)/math.sqrt(len(values))
            result[name][key]={'mean':round(avg,4),'approx_95_interval':[round(avg-half,4),round(avg+half,4)]}
    return {'seeds':seeds,'policies':result,'note':'Approximate normal intervals across independent simulated seeds; descriptive only.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seeds',type=int,default=10);p.add_argument('--output',default='queue_results.json');a=p.parse_args();result=compare(a.seeds);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
