from pathlib import Path
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from simulator import compare

@st.cache_data(show_spinner=False)
def plans(values,surge,delay,limit):
    return compare(np.array(values),surge,delay,limit)

def render(folder):
    report=json.loads((folder/"report.json").read_text())
    df=pd.read_parquet(folder/"backtest.parquet")
    st.caption(f"NETWORK PLANNING     /     {report['orders']:,} ORDERS ACROSS FIVE CITIES")
    st.title("Courier capacity")
    st.write("Where would an extra courier shift pay for itself?")
    a,b,c=st.columns([2,2,3])
    city=a.selectbox("City",df.city.unique())
    zones=sorted(df[df.city==city].zone.unique())
    zone=b.selectbox("Service zone",zones,format_func=lambda x:f"{'Core' if x%2==0 else 'Outer'} · {x:02}")
    days=sorted(df.ts.dt.date.unique(),reverse=True)
    day=c.selectbox("Planning day · UTC",days)
    day_df=df[(df.zone==zone)&(df.ts.dt.date==day)].sort_values("ts")
    a,b,c=st.columns(3)
    surge=a.slider("Demand change (%)",-20,50,10,5)
    delay=b.slider("Extra travel time (min)",0,15,0)
    limit=c.slider("Shift budget (% of usual)",70,140,110,5)
    forecast=day_df.forecast.to_numpy()
    (base,old),(plan,new)=plans(tuple(forecast),surge/100,delay,limit/100)
    gain=new["margin"]-old["margin"]
    sla=new["sla"].mean()
    action="Use revised shifts" if gain.mean()>0 and sla>=old["sla"].mean() else "Review the trade-off before changing shifts"
    st.subheader(action)
    st.caption(f"200 paired scenarios · 10th–90th percentile margin change €{np.quantile(gain,.1):+,.0f} to €{np.quantile(gain,.9):+,.0f} · 45-minute promise")
    for col,(label,value,delta) in zip(st.columns(4),[
        ("Daily margin",f"€{new['margin'].mean():,.0f}",f"€{gain.mean():+,.0f}"),
        ("On time",f"{sla:.1%}",f"{100*(sla-old['sla'].mean()):+.1f} pp"),
        ("Shift cost",f"€{new['cost']:,}",f"€{new['cost']-old['cost']:+,}"),
        ("Four-hour shifts",str(plan.sum()//4),f"{(plan.sum()-base.sum())//4:+}")]):
        col.metric(label,value,delta,delta_color="off",border=True)
    shifts,accuracy,cohorts=st.tabs(["Shift plan","Forecast quality","Buyer cohorts"])
    with shifts:
        x=list(range(24))
        fig=go.Figure()
        fig.add_bar(x=x,y=base,name="Usual",marker_color="#C8D6DB")
        fig.add_bar(x=x,y=plan,name="Revised",marker_color="#00766C")
        fig.add_scatter(x=x,y=forecast*(1+surge/100),name="Expected orders",yaxis="y2",
                        line=dict(color="#C15521",width=3))
        fig.update_layout(height=345,margin=dict(t=40,b=25,l=10,r=10),legend=dict(orientation="h",y=1.2),
            yaxis=dict(title="Couriers",rangemode="tozero"),xaxis=dict(dtick=2,title="Hour · UTC"),
            yaxis2=dict(overlaying="y",side="right",title="Orders",showgrid=False,rangemode="tozero"))
        st.plotly_chart(fig,width="stretch")
        st.dataframe(pd.DataFrame({"Shift starts":[f"{i:02}:00" for i in range(0,24,4)],
            "Usual":base[::4],"Revised":plan[::4],"Change":(plan-base)[::4],
            "Mean queue at shift end":new["queue"][3::4].round(1)}),hide_index=True,width="stretch")
        st.caption("I compared four-hour shifts against the usual rota. Each day starts with an empty queue.")
    with accuracy:
        st.write("**Rolling weekly forecasts · three held-out weeks**")
        fig=go.Figure()
        for key,color in [("upper","#C8D6DB"),("lower","#C8D6DB"),("forecast","#00766C"),("demand","#C15521")]:
            fig.add_scatter(x=day_df.ts,y=day_df[key],name=key,line_color=color,fill="tonexty" if key=="lower" else None)
        st.plotly_chart(fig,width="stretch")
        group=st.radio("Compare by",["city","zone"],horizontal=True)
        summary=df.groupby(group).agg(MAE=("error","mean"),baseline_MAE=("naive_error","mean"),
            coverage=("covered","mean"),total=("demand","sum"),errors=("error","sum"),baseline=("naive_error","sum"))
        summary["WAPE"]=summary.errors/summary.total
        summary["baseline_WAPE"]=summary.baseline/summary.total
        st.dataframe(summary.drop(columns=["errors","baseline"]).round(3))
    with cohorts:
        st.caption("All five cities · first observed order · 28-day repeat among mature buyers")
        st.dataframe(pd.read_parquet(folder/"cohorts.parquet"),hide_index=True,width="stretch")
