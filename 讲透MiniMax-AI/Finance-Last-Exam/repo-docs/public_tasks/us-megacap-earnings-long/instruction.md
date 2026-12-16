You are a researcher in the equity investment department of a mutual fund, covering overseas internet and digital advertising. The fund holds Meta Platforms, Inc. (NASDAQ: META; 268,000 shares = 3.86% of USD 4.82B NAV), which reports Q3 2026 results after the US close on 2026-10-21.

Work from the fund's existing investment thesis and legacy model, together with the disclosures, sell-side estimates, and high-frequency data in the materials. Put every party's expectations side by side, judge which outcomes alter the investment thesis versus single-quarter optics, and lay out a conditional action plan executable before and after the print.

The portfolio manager asks four specific questions:
1. "Revenue beats the sell side but is only in line with our own forecast, and the company raises spending again — is that a positive? Don't give me a one-line conclusion. Show separately: the impact of the revenue beat on per-share value or EPS, the impact of the capex increase, and the revenue level at which the two offset."
2. "Sell-side Q3 revenue consensus (~USD 63.3B) is already near the top of guidance (USD 64B). Doesn't that mean the market is already very optimistic and we shouldn't count on a beat?"
3. "The old model has 2027 FCF turning positive. With the instalment settlement, can it still turn positive next year? Recompute with the sell-side 2027 capex forecast, and show the recomputed 2027 FCF and its gap versus the old model."
4. "At USD 694.25, what is the market actually assuming? Give me the numbers."

Fund constraints: 5% single-stock NAV cap; long stock only; plan formed pre-earnings and post-earnings trades executed on the first trading day after release (possibly in steps); ignore trading costs. The fund has no institutional buy-side expectations survey.

Cutoff: 2026-10-20 US close (reference price USD 694.25). Use only provided materials (no internet); nothing from 2026-10-21 onward may be used. Treat internal and "synthetic" files at face value.

## Analytical Scope

1. **Expectation comparison & model audit**: Reconcile revenue, operating profit, and diluted EPS expectations on consistent profit bases (GAAP vs. adjusted), audit the legacy model's quarterly/annual assumptions against post-2026-07-30 (pre-cutoff) developments and primary filings (10-K/10-Q/8-K), and reconcile your settlement tax-deductibility treatment against sell-side broker dispersion.
2. **Price-implied assumptions & historical hurdle**: Back out forward growth/margin/capex assumptions implied by USD 694.25 with grounded valuation inputs, compare against both sell-side consensus and a model-free historical benchmark, and evaluate historical revenue beats vs. prior guidance midpoints using robust central tendency and dispersion measures.
3. **2027 FCF & conditional action plan**: Model 2027 FCF dynamically linked to 2027 capex and settlement instalments (including breakeven capex), assess the impact of missing buy-side expectations, and build a quantified weak/in-line/strong action plan with checkable triggers and share counts respecting the 5% NAV cap.
4. **Model hygiene & deliverables**: Submit an editable live-formula Excel workbook (`workbook.xlsx`, with a dedicated assumptions-and-sources worksheet recording values, sources/derivations, and confidence levels), a PowerPoint deck (`deck.pptx`: 4 main slides, <=3 appendix slides), and a PDF export (`deck.pdf`) in `/workspace/output/`.

## Working environment

Materials: `/workspace/materials/` (English guide: `/workspace/materials/english/`); deliverables: `/workspace/output/` (English; Chinese security names may appear alongside English names).
Offline Python 3.12 (`numpy`, `pandas`, `openpyxl`, `python-docx`, `python-pptx`, `pypdf`, `reportlab`) and LibreOffice are installed.
Recalculate any Excel workbook via LibreOffice before submitting so cached values match the deck.
