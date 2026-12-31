"""Offline anomaly detection experiment. No connections to devices."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest

N = 30
METRICS = ['CPU (%)', 'Outbound (Mbps)', 'Failed logins', 'Loss (%)']
LABELS = ['Normal', 'Login surge', 'Egress surge', 'Resource strain', 'Busy period']
root = Path(__file__).resolve().parent

def sample(seed, length, inject=False):
    rng = np.random.default_rng(seed)
    d = np.arange(N)[:, None]
    shape = (N, length)
    noise = lambda: rng.normal(size=shape)
    load = noise()
    cpu = 32 + (d % 6)*5 + load*7 + noise()*4
    out = (18 + (d % 10)*7) * np.exp(.19*load + .12*noise())
    auth = rng.poisson(.65 + (d % 3)*.3, shape)
    loss = rng.exponential(.34,shape)
    label = np.zeros(shape,dtype=int)
    if inject:
        label = rng.choice(5, size=shape, p=[.885,.025,.025,.025,.04])
        auth += (label==1)*rng.integers(4,16,shape)
        out *= np.where(label==2,rng.uniform(1.6,4.5,shape),1)
        loss += (label==3)*rng.uniform(.8,4,shape)
        cpu += (label==3)*rng.uniform(14,45,shape)
        cpu += (label==4)*18
        out *= np.where(label==4,1.55,1)
    x = np.stack([cpu.clip(0,100),out,auth,loss.clip(0,100)],axis=-1)
    return x.round(2),label

def summary(pred,truth):
    return dict(detected=int((pred&truth).sum()), missed=int((~pred&truth).sum()),
                false=int((pred&~truth).sum()), quiet=int((~pred&~truth).sum()))

def build():
    train,_ = sample(11,192)
    cal,_ = sample(22,96)
    test,labels = sample(33,48,True)
    mu = train.mean(axis=1,keepdims=True)
    sd = train.std(axis=1,keepdims=True).clip(.1)
    def normalize(x):
        return ((x-mu)/sd).reshape(-1,4)
    model = IsolationForest(n_estimators=150,random_state=51).fit(normalize(train))
    def score(x):
        return -model.score_samples(normalize(x))
    reference = np.sort(score(cal))
    scores = score(test)
    # Rank against an independent normal reference sample.
    ranks = np.searchsorted(reference,scores,side='right')*100/len(reference)
    x = test.reshape(-1,4)
    rule = (x[:,0]>=90)|(x[:,1]>=150)|(x[:,2]>=8)|(x[:,3]>=3)
    y = labels.ravel()
    truth = (y>0)&(y<4)
    normalize_cache = normalize(test)
    rows = [dict(id=f'EG-{i//48+1:02d}',t=i%48,x=v.tolist(),y=int(y[i]),
                 rank=float(ranks[i]),rule=bool(rule[i]),
                 z=normalize_cache[i].round(2).tolist())
            for i,v in enumerate(x)]
    return dict(rows=rows,means=mu[:,0].round(2).tolist(),metrics=METRICS,labels=LABELS,
                results={'model':summary(ranks>=98,truth),'rule':summary(rule,truth)})

if __name__ == '__main__':
    data = build()
    page = (root/'dashboard.in').read_text(encoding='utf8')
    (root/'index.html').write_text(page.replace('/*DATA*/',json.dumps(data,separators=(',',':'))),encoding='utf8')
    print(data['results'])
