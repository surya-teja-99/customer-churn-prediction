# SQL analysis — what each query shows

`analysis.sql` runs against the SQLite database built by
`src/build_db.py` (table `customers`, the 7,032 cleaned rows):

```bash
python src/build_db.py
sqlite3 data/churn.db < analysis.sql
```

Committed output: `results/sql_results.txt`. Headline findings per query:

1. **Overall churn rate** — 1,869 of 7,032 customers churned (26.58%).
2. **By contract type** — month-to-month churns at 42.71% (1,655 of
   3,875), vs 11.28% for one-year and 2.85% for two-year contracts.
   Contract length is the single biggest lever in the data.
3. **By internet service** — fiber optic 41.89%, DSL 19.0%, no internet
   service 7.43%.
4. **By tenure bucket** — churn falls steadily with tenure: 47.68% in
   the first 12 months, 28.71% at 13–24 months, 20.39% at 25–48 months,
   and 9.51% at 49+ months. New customers are the at-risk group.
5. **Charges, churned vs retained** — churned customers pay more per
   month on average ($74.44 vs $61.31) but have lower lifetime totals
   ($1,531.80 vs $2,555.34), consistent with leaving early.
6. **By payment method** — electronic check churns at 45.29%, far above
   mailed check (19.2%), bank transfer automatic (16.73%), and credit
   card automatic (15.25%).
7. **No tech support, by contract** — without tech support,
   month-to-month churn rises to 50.37%, vs 14.72% (one-year) and
   5.96% (two-year).

Together these point retention effort at new, month-to-month customers —
especially on fiber optic, paying by electronic check, without tech
support. The models in `src/train.py` use the same signals; see
`docs/model-card.md` for their verified test-set metrics.
