import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from control import load,stream,snapshot,investigate
from policy import optimize
from causal import study

@st.cache_data(show_spinner=False)
def replay(folder,version):
    return stream(load(folder))

@st.cache_data(show_spinner=False)
def studies(stress):
    return study(stress)

def display(page,folder):
    st.caption("GERMANY    /    LAST-MILE OPERATIONS")
    if page=="Causal Lab":
        st.title("Can we trust the measured lift?")
        stress=st.toggle("Introduce unequal trends, carryover and courier spillovers",value=True)
        stats,model=studies(stress)
        st.write("**True direct effect €1 per customer** · 300 replications · empirical 95% ranges")
        st.dataframe(stats.round(3),width="stretch")
        reduction=1-(stats.loc["CUPED","sd"]/stats.iloc[0].sd)**2
        st.write(f"CUPED reduces sampling variance by {reduction:.1%}. Inspect bias before using a narrower interval.")
        st.subheader("Who benefits from the voucher?")
        st.write(f"On 1,000 unseen customers, offering only to positive predicted uplift yields €{model['targeted']:.2f} per eligible customer versus €{model['universal']:.2f} for universal rollout. Effect RMSE €{model['rmse']:.2f}.")
        st.caption("I trained separate models for the offer and control groups, then checked targeting against the known effect for each customer.")
        return
    if page=="Policy Optimizer":
        st.title("Price, promise and staffing")
        df=pd.read_parquet(folder/"backtest.parquet")
        a,b=st.columns(2)
        city=a.selectbox("Market",df.city.unique())
        scenario=b.selectbox("Operating conditions",["Monday · 30 Nov","Sunday · 29 Nov","Christmas · 25 Dec"])
        restricted=scenario!="Monday · 30 Nov"
        if restricted and not st.checkbox("Compare an authorized opening"):
            st.info("The default schedule is closed. Select an opening to compare staffing and costs.")
            return
        with st.expander("Adjust operating costs"):
            wage=st.number_input("Loaded hourly cost (€)",13.90,50.,18.)
            fuel=st.number_input("Fuel scenario (€/litre)",.5,4.,1.75)
            tax=st.selectbox("Fee VAT scenario (%)",[19,7])
            share=st.slider("Motor vehicle share (%)",0,100,22)
            premium=st.slider("Special-day pay uplift (%)",0,100,25) if restricted else 0
            budget=st.slider("Maximum shifts (% of usual)",100,160,120)
            st.caption("I used Berlin’s 2023 travel survey as a starting point for vehicle share. Adjust it to match the fleet.")
        block=df[(df.city==city)&(df.ts.dt.day==(29 if scenario.startswith("Sunday") else 30))&df.hour.between(16,19)]
        hourly=block.pivot(index="zone",columns="hour",values="forecast").values
        if scenario.startswith("Christmas"):
            hourly*=1.25
        chosen,summary=optimize(hourly,wage,fuel,tax/100,share/100,premium/100,budget=budget/100)
        if chosen is None:
            st.warning("No feasible plan. Increase the shift budget or revisit the service constraints.")
            return
        change=summary.loc["Joint plan"]-summary.loc["Usual"]
        st.subheader(f"€{change.margin:+,.0f} contribution · {change.orders:+,.0f} orders")
        st.caption("16:00–20:00 UTC · 250 holdout draws · downside is the 10th percentile of contribution in EUR")
        st.dataframe(summary.round(3),width="stretch")
        st.write("**Selected policy by service area**")
        st.dataframe(chosen.assign(zone=["Core","Outer"]),hide_index=True,width="stretch")
        st.write(f"**Repeat purchase could move by {100*change['repeat']:+.1f} percentage points.** I’d test the fee change first and track how many customers come back.")
        st.caption("Coverage is the served fraction. Fees, vouchers and minimum baskets in EUR. Promise in minutes. Christmas uses a stressed November forecast.")
        return
    x,events=replay(folder,(folder/"hours.parquet").stat().st_mtime_ns)
    st.title("Where are deliveries slipping?" if page=="Control Tower" else "What drove the change?")
    st.caption("30 November 2026    /    Compared with 23 November    •    Five cities    •    UTC")
    clock=st.slider("Replay from hour",15,23,22)
    play=st.toggle("Play the evening shift · 10 minutes per second")
    if not play:
        st.session_state.tick=clock*60
    @st.fragment(run_every=1 if play else None)
    def panel():
        tick=min(1439,st.session_state.get("tick",clock*60)+10*int(play))
        st.session_state.tick=tick
        closed,metrics,feed=snapshot(x,events,tick)
        peak=closed[closed.hour_id.between(16,19)]
        if peak.day_id.nunique()<2:
            st.info("Waiting for evening outcomes. Advance the clock to 18:00 or later.")
            return
        before=peak[peak.day_id==23]
        now=peak[peak.day_id==30]
        change=now.failed.mean()-before.failed.mean()
        deterioration=now.margin.mean()-before.margin.mean()
        alarm=change>.05 or deterioration<-.5
        evidence=investigate(closed)
        st.caption(f"AS OF {tick//60:02}:{tick%60:02} UTC    /    16:00–20:00 ORDER COHORT    /    CLOSED OUTCOMES")
        if alarm:
            st.write(f"**Compared with last Monday**, late or cancelled orders changed by **{change*100:+.1f} percentage points** and contribution moved **€{deterioration:+.2f} per closed order**.")
        else:
            st.success("Within the selected service and contribution thresholds.")
        for col,(label,value) in zip(st.columns(4),[
            ("Closed outcomes",f"{len(now):,}"),("Late or cancelled",f"{now.failed.mean():.1%}"),
            ("Open network orders",f"{metrics['open']:,}"),("Couriers on shift",metrics["staff"])]):
            col.metric(label,value,border=True)
        if evidence.empty:
            st.info("Waiting for comparable groups.")
            return
        zones=evidence[evidence.dimension=="zone"]
        if alarm and len(zones):
            key=int(zones.iloc[0].slice)
            driver=x.loc[x.zone==key,"city"].iloc[0]
            st.write(f"**I’d start in {driver} · zone {key:02}.** Check how long prepared orders waited for a courier before changing the delivery time customers see.")
            st.caption(f"{driver} · Gebiet {key:02} prüfen. Wartezeiten und verfügbare Kuriere vor einer Änderung der Lieferzusage kontrollieren.")
        if page=="Incident Review":
            dimension=st.selectbox("Breakdown",["driver","city","zone","active_hour","segment","merchant"])
            st.dataframe(evidence[evidence.dimension==dimension],hide_index=True,width="stretch")
            st.caption("I used this week’s order volume to compare the two Mondays. The 95% ranges are in percentage points. Each breakdown looks at the same orders.")
            return
        fig=go.Figure()
        for frame,label,color in [(before,"Previous Monday","#90A4AE"),(now,"Replay","#006B62")]:
            rates=frame.groupby("city").failed.mean().sort_index()
            fig.add_bar(x=rates.index,y=rates.values,name=label,marker_color=color)
        fig.update_layout(height=280,yaxis_tickformat=".0%",legend=dict(orientation="h",y=1.22),
                          margin=dict(t=35,b=10,l=10,r=10))
        st.plotly_chart(fig,width="stretch")
        st.caption(f"{metrics['processed']:,} distinct events · {metrics['retries']:,} retries suppressed · {metrics['late_events']:,} delayed over 5 min · p95 lag {metrics['p95']:.0f} min")
        with st.expander("Latest event receipts · minutes since midnight"):
            st.dataframe(feed.tail(12).iloc[::-1],hide_index=True)
    panel()
    st.divider()
    st.write("**60-second walkthrough**   ·   Compare Berlin with last Monday → open Incident Review → inspect dispatch delays → test the Policy Optimizer.")
