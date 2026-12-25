from math import sqrt, erfc, ceil
from statistics import NormalDist

import pandas as pd

def effect(control, offer):
    delta = offer.mean()-control.mean()
    se = sqrt(control.var()/len(control)+offer.var()/len(offer))
    return dict(control=control.mean(), offer=offer.mean(), delta=delta,
                lower=delta-1.96*se, upper=delta+1.96*se,
                p=erfc(abs(delta)/se/sqrt(2)) if se else float(delta==0))

def srm(n,m):
    return erfc(abs(n-m)/sqrt(2*(n+m)))

def planning(sd, target, n, power=.8):
    z = NormalDist().inv_cdf(.975)+NormalDist().inv_cdf(power)
    return ceil(2*(z*sd/target)**2), z*sd*sqrt(2/n)

def trial(frame):
    control = frame[frame.arm=="control"]
    offer = frame[frame.arm=="offer"]
    p = srm(len(control),len(offer))
    if p < .001:
        return p,None,"Investigate assignment imbalance"
    stats = pd.DataFrame({key:effect(control[key],offer[key]) for key in
                          ["margin","orders","repeat_purchase","late_customer"]}).T
    if stats.loc["margin","upper"]<0:
        decision="Discontinue the current offer"
    elif stats.loc["late_customer","lower"]>0 or stats.loc["repeat_purchase","upper"]<0:
        decision="Hold rollout and investigate guardrails"
    elif stats.loc["margin","lower"]>0:
        decision="Expand in stages"
    else:
        decision="Modify and retest"
    return p,stats,decision

def evaluate(df):
    rows=[]
    for language,group in df.groupby("language"):
        for label in sorted(set(group.expected)|set(group.category.dropna())-{"needs_review"}):
            actual=group.expected==label
            predicted=group.category==label
            hits=(actual & predicted).sum()
            rows.append([language,label,int(actual.sum()),hits/max(1,predicted.sum()),
                         hits/max(1,actual.sum()),2*hits/max(1,actual.sum()+predicted.sum())])
    return pd.DataFrame(rows,columns=["Language","Class","Support","Precision","Recall","F1"])
