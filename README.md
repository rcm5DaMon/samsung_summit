# Samsung Targets · Summit · A Series · Racing — November dashboard (Erajaya Region 5)

A static web dashboard (GitHub Pages) using **import mode** like Power BI. One BigQuery query pulls a small,
pre-aggregated extract (`data/<page>.json`, about 75 KB). Every filter, drill-down and hover then runs in the
browser at **zero BigQuery cost**. Data changes on each refresh (automatic 12:15, 14:15, 16:15, 17:45 WIB, or **Run workflow**).

It works the same way as `sbd_vivo` and `ip18-vs-ip17`.

| File | What it is |
|---|---|
| `dashboard.html` | The dashboard template (no external libraries); built into summit / aseries / racing / pesta .html |
| `data/<page>.json` | The imported extract, one file per dashboard |
| `scripts/split_data.py` | Splits the query result into the four data files |
| `scripts/build_pages.py` | Builds the four pages + menu for GitHub Pages |
| `sql/import.sql` | The single import query. **Edit the period here** (`DATE '2026-11-01'` / `DATE '2026-11-30'`) |
| `scripts/refresh.py` | Dry-runs the query (cost check), runs it with a 1 GB billing cap, writes `data/<page>.json` |
| `.github/workflows/refresh.yml` | The "Refresh data" workflow + Pages deploy |

**Cost per refresh:** about 0.34 GB scanned (one query for all four dashboards), free within BigQuery's 1 TB/month free tier.

---

## One-time setup (about 10 minutes)

1. Create a new repo `rcm5DaMon/samsung_summit` and upload **all** files in this folder. Include the hidden `.github` folder.
2. **Settings → Secrets and variables → Actions → New repository secret.** Name: `GCP_SA_KEY`. Value: the same service-account
   JSON key you use for `sbd_vivo` (it needs **BigQuery Data Viewer** + **BigQuery Job User** on `e-smart-433113`).
3. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
4. If your repo has a different name, change `const GITHUB_REPO = "rcm5DaMon/samsung_summit";` near the top of the script in `dashboard.html`.
5. **Actions → Refresh data → Run workflow.** After about 1 minute the site is live at
   `https://rcm5damon.github.io/samsung_summit/`.

## Daily use
- **Refresh:** click **Refresh data ↗** on the page, then **Run workflow**. Wait about 1 minute and reload.
  Each refresh picks up the latest `sales_vs_stock` day, the latest stock snapshot, and today's POS from `sales_daily`.
- **Automatic refresh:** runs every day at 12:15, 14:15, 16:15 and 17:45 WIB (`schedule` in `.github/workflows/refresh.yml`,
  cron in UTC: `15 5`, `15 7`, `15 9`, `45 10`). To change the times, subtract 7 hours from WIB. Each run is one query (~0.2 GB).
- **New targets or a new month:** update the two target tables in BigQuery, change the two dates in `sql/import.sql`,
  then run the workflow.

## What's on the page
- **Target switch:** Summit Device, A Series or Racing (S+Z Series tiers). **Filters:** Business unit → LOB → TSH → Store (cascading) and store search.
- **KPI cards:**
  - Achievement for both targets: MTD, estimate, and incl. today.
  - Stores on track (MTD and estimate).
  - Today so far.
  - Inactive stores today: no Samsung sale yet, and no transaction at all.
  - Store stock.

  Click any count to list those stores.
- **Cumulative sales vs target pace** and **Achievement by TSH**.
- **Breakdown table** (like iP18 vs iP17): by Business unit, Channel, LOB or TSH, with Summit Device and A Series side by side
  (target, MTD, achievement, today, estimate, stores on track), plus stores with no Samsung sale today, store stock and a TOTAL row.
  Click a row to filter the page, click a column to sort.
- **Review table:** LOB → TSH → Store, collapsible. The "Show down to" buttons set the level. Click a store to focus the whole page on it.
- **Stock analysis:** grouped by Detail_Cat (A / S / Z Series, Tablet), broken down by Model_Type_Detail + Model_Category
  (e.g. "A57 5G 8/256 GB"). Shows MTD, today, month estimate, store stock, days of cover, DC stock, stores that sold it but now
  hold none, and stock health. Click a category or model row to open it; under each model every store that sold or holds it
  is listed (out-of-stock first, then lowest cover). "Show down to: Store" opens everything, and **⬇ Store stock CSV**
  downloads every store × model row in the current filter for Excel.
- **Save PNG / Copy image** for WhatsApp.

## Definitions
- **Store list:** every store in `master_data.target_summit_november`, `master_data.target_aseries_samsung` and
  `master_data.target_racing_samsung`, **plus every Active store** in `sales_b2c.master_store_r5` (STATUS = Active) in business
  unit 1MULTIBRAND, 5JB, 6OS or 3NASA (even with no sales, so it shows as inactive), **plus every Region 5 site that sold Samsung
  Device** this month, last month or today in those business units or an exhibition (STATUS or CHANNEL = EXHIBITION).
  Closed stores are only included if they still sell Samsung in the window.
  7ERABLUE (no longer sells Samsung) and DCs are never added. New exhibitions or stores are picked up automatically.
  Stores without a target in a view still add their sales to every total (region, BU, LOB, TSH) and show "no target";
  on-track and tier counts only count stores with a target. Site codes are trimmed (the Racing file has `" F285"`).
- **Summit Device:** `brandname = SAMSUNG`, `Product_Category = Device`, **all Detail_Cat including Tablet**. **A Series:** the same with `Detail_Cat = A SERIES`.
- **Racing:** the same with `Detail_Cat` in `S SERIES`, `Z SERIES`. Each store has 5 tier targets, reached in order (tier 1 first).
  - **Tier** is set by the **month-end estimate** (`SUM_month_est_quantity`, S+Z). MTD is still shown next to it:
    estimate below T1 → **Under T1** · passes T1 but below T2 → **Tier 2** · passes T2 but below T3 → **Tier 3** ·
    passes T3 but below T4 → **Tier 4** · passes T4 but below T5 → **Tier 5** · passes T5 → **Above T5**.
  - **Growth MoM index** = estimate this month ÷ last month's S+Z qty, shown as a ratio (e.g. 1.13). A store is **growing** when the index is above 1;
    stores with no S+Z sales last month are counted separately ("new").
  - **Today** = today's S+Z units from PAID POS (`sales_daily`), shown next to MTD with **MTD + today**; the tier itself stays on the
    estimate (completed days). For a store with no S+Z today, the table shows an amber 0 if it traded other products, or **No trx** if it had no transaction at all.
  - **Gap** = target − (MTD + today), both for the next tier ("to move up") and for Tier 5. **/ day** = gap ÷ days left incl. today — the units per day needed from now to reach Tier 5 (✓ when today's sales already meet it).
  - **Next tier** = the tier target to pass next (from the estimate's tier).
  - Region, BU, LOB and TSH rows add up their stores' tier targets and MTD, then apply the same rule (index = summed estimate ÷ summed last month). **Stores by tier**
    counts how many stores are in each bracket (Under T1 · Tier 2 · Tier 3 · Tier 4 · Tier 5 · Above T5).
  - Stores whose 5 tiers are all 0, or that are not in the Racing file but sold Samsung, show as "no Racing target"; their S+Z sales still count in the totals.
- **MTD:** `SUM_quantity` from `region_data.sales_vs_stock` for completed days, 1 Nov to the last loaded day.
- **Month-end estimate:** `SUM_month_est_quantity` from the same table. It equals MTD ÷ completed days × 30.
- **On track (MTD):** MTD ≥ target × completed days ÷ 30. Status colours: on track ≥ 100% of pace, slightly behind 80–99%, behind < 80%.
- **On track (estimate):** estimate ≥ target. Because the estimate is a straight run-rate, this count always equals the MTD count.
- **Today:** PAID POS orders in `region_data.sales_daily`, used only when its date is after the last completed day, so nothing is counted twice.
  **No sale** = no Summit/A Series unit today. **No trx** = no PAID transaction of any product today.
- **Gap:** target − (MTD + today). **Need / day:** gap ÷ days left including today.
- **Stock:** latest `stock` snapshot per store and `stock_dc` per DC (Samsung Device). The snapshot is stored back-dated by one day in
  `sales_vs_stock`; the page shows the actual stock date (stored date + 1 day, i.e. the day the table was loaded).
  **Cover (days):** (stock ÷ month-end estimate qty) × 30.42, where the estimate is `SUM_month_est_quantity` and 30.42 = average days per month.
  Group rows (TSH, LOB, total, model) use their summed stock ÷ summed estimate.
  Stock is flagged when it runs out before month-end, under 7 days is low, and over 60 days is overstock.
  **Stock vs gap:** whether store stock covers its remaining gap.
- **Top-5 OOS:** of the 5 best-selling models in the current view, the ones the store has zero stock of.

## ⚠ Visibility
GitHub Pages sites are **public** unless your org has GitHub Enterprise Cloud with private Pages.
Anyone with the URL can see store names and figures.

## Pages (one dashboard per target)

| Link | Shows | Data file |
|---|---|---|
| `…/samsung_summit/` (index) | opens Summit Device directly (set `HOME` in `scripts/build_pages.py`) | `data/summit.json` |
| `summit.html` | Summit Device (all Samsung Device incl. Tablet) | `data/<page>.json` |
| `aseries.html` | A Series | `data/aseries.json` |
| `racing.html` | Racing S+Z (tiers, growth MoM) | `data/racing.json` |
| `pesta.html` | Pesta Akhir Tahun (qty + value, 16–30 Nov / December) | `data/pesta.json` |

- Still **one BigQuery query** per refresh; `scripts/split_data.py` cuts the result into the four data files, so each
  page only carries its own targets and sales.
- **Currently published: Summit Device, Additional (aseries.html) and Pesta Akhir Tahun** (`ACTIVE = ("summit", "aseries", "pesta")`,
  `HOME = "pesta"` in `scripts/build_pages.py`). Racing is not built, but their data still refreshes; add them to `ACTIVE` to show them.
  With one dashboard the tab bar is hidden.
- The four pages are built from one template, **`dashboard.html`**, by `scripts/build_pages.py` in the deploy job.
  To change the dashboard, edit `dashboard.html` only. To test locally: `dashboard.html?page=racing`.
- Each page has the tab bar **Summit Device · A Series · Racing · S+Z · Pesta Akhir Tahun**; the tabs are links to the
  other pages and carry the BU / LOB / TSH / store filter along (in the link, e.g. `racing.html#bu=3NASA`).
- **Phones** show the desktop layout zoomed out (fixed 1280 px page width); pinch to zoom in.

## Pesta Akhir Tahun

4th tab. Target table `master_data.target_samsung_pesta_akhir_tahun` (target_qty + target_value per store per month).

- **Products:** all Samsung Device, **including Tablet**.
- **Program window:** November part = **16–30 Nov 2026** (15 days), December part = **1–31 Dec 2026**. Switch with the
  **16–30 Nov / December** buttons (December unlocks once December data arrives; from December the page opens on Pesta).
- **Qty / Value (Rp):** qty MTD = `SUM_quantity`; value MTD = `SUM_total_nett_amount_with_tax`. Today (POS) = `sales_daily`
  PAID `Quantity` / `Total Amount`.
- **Estimate:** November = MTD ÷ days passed × 15; December = `SUM_month_est_quantity` / `SUM_month_est_nett_with_tax`.
- **MoM vs last month** (Pesta only): compared with the same window one month earlier — 16–30 Nov vs **16–30 Oct**,
  December vs **1–30 Nov**. **Index** = estimate ÷ last month (above 1 = growing, like Racing); **MTD vs LM** = MTD vs the
  same number of completed days last month (e.g. 1–4 Dec vs 1–4 Nov). Shown for qty and value on the cards, the pace chart
  (grey dashed line = last month), the breakdown and review tables, and in the Store list CSV.
- Value amounts show as **M** (miliar) and **jt** (juta). Stock, cover and "stock vs gap" always stay in units.
- Dates live in `sql/import.sql` (`pp` = Pesta windows); change them there if the program dates move.

## Summit Device (target table `master_data.target_samsung_summit`)

Month switch **November · qty | December · value (SRP)**; each month shows only its own measure. Products: **all Samsung Device,
including Tablet** (A, S, Z, Tablet, M Series), every site that sells (same store list as the other dashboards).

| Month | Target | Achievement | Estimate | Today |
|---|---|---|---|---|
| November | `target_qty` | units, `sales_vs_stock` SUM_quantity (same as `sales_all_retail` quantity) | month_est | – (month finished) |
| December | `target_value` | SRP value = `sales_all_retail.price_qty` (= POS price × quantity) | MTD ÷ days passed × 31 | `sales_daily` Price × Quantity (PAID) |

December amounts show in Rp (M = miliar, jt = juta). Stock and cover stay in units (cover uses the December unit estimate);
there is no "stock vs gap" in December because the target is in value. Reading `sales_all_retail` adds about 0.47 GB per
refresh (total ≈ 0.8 GB); the safety cap `MAX_GB` in `scripts/refresh.py` is 2.

## Additional target (`aseries.html`, table `master_data.target_additional_samsung`)

Month switch **November · A Series | December · S+Z Series**, both in units (`target_additional`).

| Month | Achievement | Estimate | Today |
|---|---|---|---|
| November | Samsung Device, Detail_Cat = A SERIES units (`sales_vs_stock`) | month_est | – (month finished) |
| December | Samsung Device, Detail_Cat = S SERIES + Z SERIES units (`sales_vs_stock`) | month_est (SUM_month_est_quantity) | POS units (`sales_daily`) |
