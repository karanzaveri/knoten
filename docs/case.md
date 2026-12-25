# Decision memo | Berlin Growth and Operations

**Stop the current voucher and test a minimum basket threshold.** The simulated offer increased repeat purchasing by 4.35 percentage points, but the platform lost €0.92 in contribution per eligible customer. The 95% interval runs from −€1.16 to −€0.69. At 10,000 comparable customers that implies a projected loss of about €6,851–€11,557 over 28 days.

The experiment randomized eligible customers before exposure. All 8,000 mature assignments count, including customers with no purchases. The 50/50 sample ratio check returned p = 0.461. The share of customers with a late order rose 0.85 percentage points (95% interval −0.19 to +1.89 points). The uncertainty permits operational harm. Growth should test a basket threshold with a new holdout and agree on a maximum acceptable increase in lateness with Operations before launch.

In the separate six-week replay, 85 of 417 accepted orders had negative contribution. Repeated welcome redemptions consumed €117 under a one-per-customer policy. Finance should verify funding and redemption history before estimating recoveries. The trial estimates depend on simulated behavior and cannot establish actual Berlin demand.

## Kurzfassung für die Geschäftsleitung

**Die aktuelle Gutscheinaktion beenden und einen Mindestbestellwert testen.** In der Simulation stieg der Anteil der Kunden mit mindestens zwei Bestellungen um 4,35 Prozentpunkte. Gleichzeitig sank der Deckungsbeitrag je teilnahmeberechtigter Person innerhalb von 28 Tagen um 0,92 € (95-%-Konfidenzintervall −1,16 bis −0,69 €). Bei 10.000 vergleichbaren Personen entspräche das rund 9.204 € weniger Deckungsbeitrag. Vor einem neuen Test sollten Vertrieb und Logistik eine Obergrenze für zusätzliche Verspätungen festlegen.

## Interview discussion

- Explain why conditioning on redemption selects customers after treatment and changes the estimand.
- Reconcile platform burn to face value, partner funding and reversals. Repeated redemptions are a subset of burn. Subtracting them twice understates contribution.
- Explain why postcode boundaries require an explicit district intersection. The demo assigns service areas, with no inference about individual addresses.
- Discuss why a fixture with perfect template matching still needs independently reviewed multilingual holdout tickets.
