import json
import os
from pathlib import Path
import sys

import duckdb
import streamlit as st
import plotly.graph_objects as go
from shapely.geometry import shape
from plotly.colors import sample_colorscale

sys.path.insert(0,str(Path(__file__).parent))
from analysis import evaluate, planning, trial

st.set_page_config(page_title="Berlin | Last mile",layout="wide")
pages=["Executive Overview","Berlin Operations Map","Margin Explorer","Voucher Experiment Lab",
       "Customer Retention","AI Support Intelligence","Data Reliability"]
st.sidebar.title("Last Mile Germany")
folders=[Path("data")/name for name in ["full","demo"] if (Path("data")/name/"backtest.parquet").exists()]
tools=["Control Tower","Incident Review","Policy Optimizer","Causal Lab"]
page=st.sidebar.radio("Workspace",(tools+["Digital Twin"] if folders else [])+pages)
if folders:
    folder=st.sidebar.selectbox("Network size",folders,format_func=lambda x:"500,000 customers" if x.name=="full" else "10,000 customers")
with st.sidebar.expander("About this project"):
    st.write("I built this control tower to answer three questions. Where are deliveries slipping? What’s it costing us? Which change is worth testing first?")
    st.write("I generated the orders, courier activity and experiments, and combined them with Berlin’s public boundaries and DWD rainfall observations. The network covers five cities over 24 months.")
    st.write("The Berlin case study uses a separate six-week order history. I benchmarked ticket routing against four German and English templates.")
if page in tools:
    from tower import display
    display(page,folder)
    st.stop()
if page=="Digital Twin":
    from planner import render
    render(folder)
    st.stop()
st.sidebar.caption("Berlin case study · Sep–Oct 2026 · UTC")
path=Path(os.getenv("BERLIN_DB_PATH","data/berlin.duckdb"))
if not path.exists():
    st.info("Run python run.py to prepare the warehouse.")
    st.stop()

def read(name):
    with duckdb.connect(str(path),read_only=True) as db:
        return db.sql(f"from analytics.{name}").df()

def metrics(values):
    for col,(label,value) in zip(st.columns(len(values)),values):
        col.metric(label,value,border=True)

def chart(fig):
    fig.update_layout(height=390,margin=dict(t=20,b=20,l=10,r=10),showlegend=False)
    st.plotly_chart(fig,width="stretch")

st.caption("BERLIN   /   COMMERCIAL PERFORMANCE")
st.title("Should Berlin expand the voucher?" if page==pages[0] else page)
orders=read("operations")
if page in pages[:3]:
    area=st.sidebar.selectbox("Operations district",["All"]+sorted(orders.bezirk.unique()))
    if area!="All":
        orders=orders[orders.bezirk==area]
    if orders.empty:
        st.info("No fulfilled orders for this area.")
        st.stop()
    cm=orders.contribution_margin_eur
    district=orders.groupby(["plz","bezirk"]).agg(orders=("order_id","size"),margin=("contribution_margin_eur","mean"),
        late_rate=("late","mean"),sla=("sla_breach_cost","sum")).reset_index()

if page in [pages[0],pages[3]]:
    people=read("experiment")
    if page==pages[3] and folders:
        import pandas as pd
        experiment=st.selectbox("Voucher test",["Original Berlin","Flat €3","€2 above €35"])
        if experiment!="Original Berlin":
            people=pd.read_parquet(folder/("flat.parquet" if experiment=="Flat €3" else "threshold.parquet"))
    p,stats,decision=trial(people)
    if stats is None:
        st.error(decision)
        st.stop()
    m=stats.loc["margin"]
    st.write(f"**My recommendation — {decision.lower()}.** Over 28 days, the offer changed contribution by €{m.delta:+.2f} per eligible customer "
               f"(95% CI €{m.lower:.2f} to €{m.upper:.2f}).")
    metrics([("Trial customers",f"{len(people):,}"),("Orders / customer",f"{stats.loc['orders','delta']:+.3f}"),
             ("Repeat lift",f"{100*stats.loc['repeat_purchase','delta']:+.2f} pp"),("Margin lift",f"€{m.delta:+.2f}")])
    st.caption("I counted everyone assigned to the test, including people who placed no orders. District filters apply to operations only.")

if page==pages[0]:
    st.subheader("Berlin operations" if area=="All" else f"Operations in {area}")
    metrics([("Fulfilled",len(cm)),("Margin / order",f"€{cm.mean():.2f}"),("Late",f"{orders.late.mean():.1%}"),
             ("Policy leakage",f"€{orders.leakage_eur.sum():,.0f}")])
    weekly=orders.groupby(orders.placed_at_utc.dt.to_period("W").dt.start_time).contribution_margin_eur.mean().sort_index()
    st.write("**Weekly contribution margin per order (€)**")
    chart(go.Figure(go.Scatter(x=weekly.index,y=weekly.values,mode="lines+markers",line_color="#00746C",fill="tozeroy")))
    st.dataframe(district,hide_index=True)
elif page==pages[1]:
    geo=json.loads(Path(__file__).with_name("berlin.json").read_text())
    metric=st.radio("Map measure",["margin","late_rate"],horizontal=True)
    fig=go.Figure()
    def draw(geometry,color,label):
        geom=shape(geometry)
        for poly in getattr(geom,"geoms",[geom]):
            if poly.geom_type!="Polygon":
                continue
            x,y=poly.exterior.xy
            fig.add_trace(go.Scatter(x=list(x),y=list(y),fill="toself",fillcolor=color,mode="lines",
                          line=dict(color="#8CA5A3",width=.8),text=label,hoveron="fills",hoverinfo="text"))
    for name,g in geo["districts"].items():
        draw(g,"#E5ECEA",name)
    covered=0
    for z in geo["zones"]:
        match=district[(district.plz==z["plz"]) & (district.bezirk==z["bezirk"])]
        if match.empty:
            continue
        row=match.iloc[0]
        covered+=row.orders
        value=row[metric]
        color=sample_colorscale("Teal" if metric=="margin" else "OrRd",max(.15,min(1,value/8 if metric=="margin" else value)))[0]
        label=f"{row.plz} · {row.bezirk} · "+(f"€{value:.2f}" if metric=="margin" else f"{value:.1%}")
        draw(z["geometry"],color,label)
    fig.update_xaxes(visible=False,range=[13.28,13.55])
    fig.update_yaxes(visible=False,scaleanchor="x",scaleratio=1.64,range=[52.44,52.58])
    chart(fig)
    st.caption(f"{covered} matched · {len(orders)-covered} unmatched · darker means higher · grey areas outside selection. Margin in €/order.")
    st.dataframe(district,hide_index=True)
    st.caption("Geoportal Berlin / ALKIS Bezirksgrenzen · Amt für Statistik Berlin-Brandenburg 2026 / Postleitzahlen · simplified intersections")
    with st.expander("Boundary versions"):
        st.json(geo["metadata"])
elif page==pages[2]:
    recovery=st.slider("Recoverable share of repeated welcome subsidies (%)",0,100,50)
    metrics([("Booked margin",f"€{cm.sum():,.2f}"),("Scenario margin",f"€{cm.sum()+orders.leakage_eur.sum()*recovery/100:,.2f}")])
    cols=["revenue_eur","variable_cost_eur","courier_cost_eur","refund_eur","voucher_burn_eur","sla_breach_cost"]
    values=orders[cols].sum().tolist()
    chart(go.Figure(go.Waterfall(x=["Revenue","Variable","Courier","Refunds","Voucher","SLA","Margin"],
        y=[values[0]]+[-v for v in values[1:]]+[0],measure=["relative"]*6+["total"])))
    st.caption("I held demand steady and counted repeat redemptions once, within total voucher spend.")
    st.dataframe(orders[["order_id","plz"]+cols+["contribution_margin_eur","leakage_eur"]],hide_index=True)
elif page==pages[3]:
    st.write(f"50/50 assignment · SRM p = {p:.3f} · offer exposure {people[people.arm=='offer'].exposed.mean():.1%}")
    st.dataframe(stats.round(5))
    population=st.number_input("Eligible rollout population",100,1000000,10000)
    target=st.slider("Minimum worthwhile effect (€)",.1,2.,.5)
    n,mde=planning(people.margin.std(),target,len(people)/2)
    st.write(f"Projected 28-day impact €{population*m.delta:,.0f} (interval €{population*m.lower:,.0f} to €{population*m.upper:,.0f}).")
    st.write(f"80% power · 5% two-sided alpha · {n:,} per arm for target · current detectable effect €{mde:.2f}.")
    st.subheader("Exploratory segments")
    st.caption("I’d use these differences to pick the next audience to test. Intervals are unadjusted.")
    for label,group in people.groupby("segment"):
        _,sub,_=trial(group)
        if sub is not None:
            st.write(f"{label.title()} · €{sub.loc['margin','delta']:+.2f} [{sub.loc['margin','lower']:.2f}, {sub.loc['margin','upper']:.2f}]")
elif page==pages[4]:
    st.caption("How many buyers came back within 28 days? I count buyers once their full 28-day window has passed.")
    st.dataframe(read("retention").sort_values("cohort"),hide_index=True)
    customers=read("customers")
    future=st.slider("Assumed remaining lifetime orders",0,24,6)
    customers["future_value_eur"]=customers.margin_eur/customers.orders*future
    st.dataframe(customers.groupby("segment").agg(customers=("customer_id","size"),orders=("orders","mean"),
         repeat_rate=("retained_28","mean"),mean_future_eur=("future_value_eur","mean")))
    st.caption("Undiscounted contribution scenario using historical customer-level margin per order.")
elif page==pages[5]:
    tickets=read("stg_support_tickets")
    tickets["expected"]=tickets.ticket_id.str[-4:].astype(int).map(lambda i:"late_delivery" if i//7%4<2 else "voucher_failure")
    st.write("Can the classifier tell a late delivery from a voucher problem in both German and English?")
    coverage=(tickets.category.notna() & (tickets.category!="needs_review")).mean()
    metrics([("Tickets",len(tickets)),("Coverage",f"{coverage:.1%}"),("Abstained",int((tickets.category=="needs_review").sum()))])
    st.dataframe(evaluate(tickets),hide_index=True)
    report=path.with_suffix(".labels.json")
    if report.exists():
        st.json(json.loads(report.read_text()))
    errors=tickets[tickets.category!=tickets.expected]
    if errors.empty:
        st.success(f"All {len(tickets)} tickets matched the expected category across four benchmark templates.")
    else:
        st.dataframe(errors,hide_index=True)
else:
    score=read("data_reliability").iloc[0]
    metrics([("Accepted",f"{score.data_reliability_score:.2f}%"),("Quarantine",int(score.rejected_rows)),
             ("Missing context",int(orders[["rain_mm","delay_minutes"]].isna().any(axis=1).sum()))])
    st.dataframe(read("quarantine_invalid_events"),hide_index=True)
    st.write("Investigate malformed funding and timestamps at source. Replay corrected events after validating the order key.")
