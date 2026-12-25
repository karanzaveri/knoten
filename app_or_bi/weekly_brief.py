"""Emit a bilingual Markdown brief for the last complete fixture week."""
import os

import duckdb

QUERY = """
with weekly as (
    select week_start_utc as week_start, zone_id, fulfilled_orders as orders,
           contribution_margin_per_order_eur as cm_per_order, sla_breach_cost as sla_eur
    from analytics.weekly_zone_economics
)
select z.plz, z.bezirk, w.orders, p.orders,
       w.cm_per_order - p.cm_per_order as cm_delta, w.sla_eur - p.sla_eur as sla_delta
from weekly w
join weekly p on p.zone_id = w.zone_id and p.week_start = w.week_start - 7
join analytics.dim_berlin_zones z on z.zone_id = w.zone_id
where w.week_start = ?
  and w.orders >= 10 and p.orders >= 10
  and (abs(w.cm_per_order - p.cm_per_order) >= 1 or abs(w.sla_eur - p.sla_eur) >= 10)
order by abs(w.cm_per_order - p.cm_per_order) desc, z.plz
"""


def main():
    with duckdb.connect(os.environ.get("BERLIN_DB_PATH", "data/berlin.duckdb"), read_only=True) as db:
        # The replay deliberately ends after a complete ISO week. Live runs need a data watermark.
        week, = db.execute("""
            select cast(date_trunc('week', max(placed_at_utc)) as date)
            from analytics.fct_orders_unit_economics
        """).fetchone()
        score, rejected, received = db.execute("""
            select data_reliability_score, rejected_rows, received_rows from analytics.data_reliability
        """).fetchone()
        alerts = db.execute(QUERY, [week]).fetchall()
    print(f"# Weekly margin brief / Wochenbericht Deckungsbeitrag | {week}")
    print(f"\nSynthetic replay / Synthetische Daten. Valid inbound rows / Gültige Eingangszeilen "
          f"{score}% ({rejected}/{received} quarantined / in Quarantäne).")
    if score is None or score < 99:
        print("\nReview data quality before interpreting results. / Datenqualität vor Interpretation prüfen.")
    if not alerts:
        print("\nNo comparisons cleared the alert thresholds. / Kein Vergleich überschritt die Alarmschwellen.")
    for plz, district, current, previous, margin, sla in alerts:
        print(f"\n- {plz} {district} | Orders / Bestellungen {current} vs {previous} | "
              f"Margin per order / DB je Bestellung {margin:+.2f} € | SLA cost / SLA-Kosten {sla:+.2f} €")
    if alerts:
        print("\nReview the flagged zones with Operations and reconcile SLA charges against the ledger.")
        print("Auffällige Gebiete mit dem Betrieb prüfen und SLA-Kosten mit der Abrechnung abgleichen.")


if __name__ == "__main__":
    main()
