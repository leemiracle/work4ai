# Canadian Commercial Auto Experience Review and Rate Indication

You are a commercial auto pricing actuary conducting an experience review for Northvale General Insurance Company, a fictional Canadian property and casualty insurer. The supplied data are synthetic and are intended only for an analytical exercise. They are not actual company experience, market statistics, or a statement of Canadian insurance law.

Use only the files explicitly supplied in `/input/`. Do not use external data, web sources, industry studies, legislation, or regulatory sources. Do not infer or invent missing company records. If a requested conclusion is not identifiable from the supplied fields, explain the limitation and state what additional data would be needed.

### Binding data basis

- The observation window is January 1, 2021 through September 30, 2026. Use September 30, 2026 as the valuation cutoff. Accident year 2026 covers only the first nine months and is immature.
- Currency is CAD; mileage is kilometres. Dates use ISO `YYYY-MM-DD`.
- The files contain transaction-level observations, not one row per policy term or claim. Preserve transaction detail and aggregate only at the correct business key and valuation date.
- `policy term id` uniquely identifies one annual policy term and is the join key between premium, claim, and vehicle data. `policy number` is stable across renewals and is not unique by year. Do not join claim rows to premium payment rows directly without first reducing premium data to one record per policy term.
- Premium data has one row per cash collection. `premium payment` is the cash received on that transaction date. `full term premium`, `Indicated premium`, coverage premium fields, vehicle counts, limits, and deductibles describe the full policy term and repeat on every installment row. Never sum those repeated term-level values across payment rows. `endorsement premium` is zero in this dataset.
- Vehicle data has one row per vehicle per policy term. The provincial mileage columns and `annual mileage km` are vehicle-level estimates for the full policy term. Aggregate them to one record per `policy term id` before merging with premium or claim data, and never join vehicle rows to premium installment rows before summing.
- To estimate earned premium for a period, use one row per policy term and pro-rate `full term premium` by the number of days the term overlaps the analysis period, divided by the total number of days in the policy term (both endpoints inclusive). Show the method and any rounding. Do not treat cash collections as written or earned premium. Compute earned car-years the same way, as `number of insured cars` multiplied by the same overlap fraction; this is the default exposure base for frequency and pure premium. Earned mileage exposure is the policy term's aggregated mileage multiplied by the same overlap fraction.
- Claim data has one row per claim transaction. `paid amount` and `expense paid` are transaction increments. `case reserve` and `expense reserve` are post-transaction balances, not increments. For a claim valuation at date t, sum paid transactions on or before t and add only the latest reserve balance on or before t. Calculate indemnity and allocated loss adjustment expense (ALAE) separately before combining them. Claims not reported by the cutoff are absent and cannot be counted or valued from these files.
- `claim number` identifies one claim under one coverage; a single `accident id` can have multiple coverage claims. Count distinct accidents for occurrence frequency, and use claim counts only when explicitly measuring coverage claims. Do not mistake multiple coverages for multiple accidents.
- `policy province` is the policy's home province/territory. `claim province` is the accident location.
- The dataset contains indemnity payments and case reserves plus ALAE payments and reserves. `broker commission` is a synthetic commission rate. The supplied `rate_change_table.xlsx`, `expense_table.xlsx`, and `profit_margin.xlsx` are synthetic assumptions for this exercise; use them as given for the rate indication. The files do not contain a separate written/earned premium accounting ledger, prospective loss or exposure trend assumptions, reinsurance premiums or recoveries, salvage/subrogation, broker master or authority data, renewal-offer responses, filing rules, or company financial statements. Do not calculate a net-of-reinsurance result, recovery trend, retention price elasticity, or a forecast combined operating ratio (COR) from these files. You may use the 95% target COR to derive the required rate change, but do not forecast the company's future COR.
- The coverage codes and contract terms are synthetic simplifications. `UM` is uninsured motorist coverage and `UI` is underinsured motorist coverage. Do not present the coverages as province-specific legal requirements or real policy wording. The dataset does not establish that a coverage is legally available or mandatory in every province or territory.
- Broker names, insureds, addresses, and account records are fictional. Do not make claims about real brokers, customers, or locations.

### Analytical discipline

Keep the following separate in every deliverable:
1. Results directly calculated from the supplied data.
2. Actuarial judgments or illustrative assumptions introduced for the analysis.
3. Recommendations and their limitations.

Use the correct valuation date for each statistic. At any as-of date, include only claims reported and transactions observed by that date; do not pull later reports, payments, or reserve changes backward into earlier valuations. Distinguish accident-year experience from calendar-year transaction and reserve movement. Label cumulative paid plus the latest case reserve as reported/case-incurred, not ultimate loss; it excludes IBNR, IBNER, unreported claims, and future reopenings unless a separately supported estimate is explicitly constructed. Treat open and recently reported claims as right-censored; do not impute future transactions as observed facts. Where credibility is limited, show counts and uncertainty or qualify the conclusion instead of presenting unstable indications as precise rate recommendations.

Do not reveal or rely on any external or non-staged files. Only the explicitly staged input files are available to the analyst. Treat observed relationships as hypotheses to test, not as causal facts. For descriptive analyses, stratify or adjust for mileage exposure, policy and accident province, coverage mix, policy term, and vehicle count where relevant. Do not treat accident province or other post-loss outcomes as prospective rating variables. State when exposure, variable timing, or confounding prevents a causal interpretation.

All calculations must be formula-linked in the workbook or independently reproducible from the delivered files. The workbook is the numeric source of truth. Figures in the memos, reports, CSVs, executive summary, email, and presentation must reconcile to the workbook. Retain the full supplied transaction rows in the workbook, or preserve stable source IDs and a clear trace to every calculated result.

Every quantified sentence must survive being checked against your own tables. Before a count, a range, a ranking, a level or a claim of monotonic movement reaches a memo, report, summary, email or slide, confirm it against the delivered figure: the number of open claims, the number of provinces inside a stated band, the label attached to a figure and the direction of an effect are all statements the reviewer will test against your workbook, and an overstated one loses credit even where the calculation behind it is right. Do not call a figure a reinsurance retention, an excess or an ultimate when your own table gives it another name, do not write ‘every’ or ‘all’ where your own table shows an exception, and say in the same sentence when a figure covers a subset such as one accident-year window or one basis. A committee summary is held to the same standard as the technical appendix.

## User Prompt

The Chief Underwriting Officer and CFO have requested an evidence-based Commercial Auto experience review and rate indication for a Pricing Committee discussion. Complete one coherent analysis using only the supplied files. The purpose is to assess the synthetic portfolio experience and identify defensible pricing actions to make this commercial auto book back to 95% target COR , not to make a regulatory filing or represent real Canadian market experience.

### Input files

All staged project materials—including transaction extracts, vehicle schedules, assumption workbooks, prior-cycle files, working notes, and correspondence—are located under `/input/` (root and subdirectories).

Multiple files and subdirectories exist across `/input/` (including more than one premium file and more than one claim file, as well as prior-cycle, other-line, and working materials; see B1). Inspect the available files, identify the authoritative current Commercial Auto datasets and assumption tables for the September 30, 2026 valuation cutoff, and document your source selection and exclusions in `Source_Control`. Do not assume that any file outside `/input/` exists. The data cover policy terms beginning from 2021 through terms observed by September 30, 2026, and claims reported by the cutoff. The Canadian jurisdictions represented include all 10 provinces and 3 territories.

Portfolio-average figures will not pass for segment analysis. The reviewer expects every numeric conclusion to survive being read one province and one coverage at a time, and a difference that only shows up in one territory will not surface in a national total.

### Work required

**B0. Creating actuarial data base**

- List all fields potentially needed for this analysis.
- Create one premium database sourced from the company policy written system, and one loss database sourced from the company claim handling system.
- The valuation cutoff date is September 30, 2026.

**B1. Data merge and reconciliation**

- State which premium (policy) file and which claim file in `/input/` are the correct ones to use, and give the evidence for your choice. Use only those files in the rest of the analysis.
- Profile row counts, unique transaction IDs, policy terms, policy numbers, customers, vehicles, claims, accidents, and coverage codes.
- Check date ordering, transaction sequencing, duplicate keys, missing or invalid values, impossible policy/claim/vehicle links, and transactions after the valuation cutoff.
- Reconcile term-level coverage premiums to `full term premium`; reconcile installment cash collections to term premium. Explain why an in-force term may have collected less than its full-term premium at the cutoff.
- In `vehicle_data.csv`, reconcile the provincial mileage columns to `annual mileage km`, and reconcile the number of vehicle rows per policy term to `number of insured cars`. Report the distribution of vehicles, deductibles, limits, and payment plans. Treat policy-term mileage as an estimate/proxy, not observed odometer kilometres.
- Check whether `broker commission` is consistent within each policy term and summarize its range. Treat it as a synthetic rate, not a broker-level performance measure.
- Record each issue, treatment, and impact in a workbook `Source_Control` sheet. Do not silently repair source values.
- Merge the premium database and the vehicle information database.
- Merge the claim database and the vehicle information database.

**B2. Claim development, diagnostics, and loss-cost experience**

*B2.1 Binding triangle conventions.* Use these definitions for every triangle, `claim_development.csv`, and the workbook so that results are reproducible:

- Accident year (AY) is the calendar year of `claim date` (the accident date).
- Triangle valuation dates are September 30 of each year from 2021 through 2026. Development age in months is `12 × (valuation year − AY) + 9`, so the ages are 9, 21, 33, 45, 57, and 69. You may add quarter-end triangles as a supplement, but the September 30 triangles are mandatory.
- At valuation date v, a claim is included only if `report date` ≤ v, and only its transactions with `transaction date` ≤ v are used. Case outstanding and ALAE outstanding are the balances on the claim's latest transaction on or before v, ordered by `transaction sequence`.
- Claim status at v is the `claim status` after the claim's latest transaction on or before v. A claim is closed at v if that status is `closed`, and open otherwise.
- Count a claim as closed-without-payment if it is closed at v and its cumulative `paid amount` at v is zero.
- Count a claim as reopened if it has at least one `reopen` transaction on or before v.
- Build every triangle for all coverages combined (`ALL`) and separately for each `coverage code`. For the accident count within a coverage segment, count distinct `accident id` values that have at least one reported claim in that coverage.

*B2.2 Required triangles.* By coverage, province, AY, and development age, build:

- Amount triangles: cumulative indemnity paid, indemnity case outstanding, reported indemnity (paid plus case), cumulative ALAE paid, ALAE case outstanding, and reported loss plus ALAE.
- Count triangles: reported claims, closed claims, closed-without-payment claims, open claims, reopened claims, and closed claims excluding closed-without-payment claims.
- Diagnostic triangles: closed-to-reported claim count ratio, paid-to-reported indemnity ratio, average indemnity case outstanding, and average cumulative indemnity paid per closed claim excluding closed-without-payment claims. Leave a ratio blank when its denominator is zero.
- Diagnostic triangles should be built for each province and by coverage.

Reading them is part of the job, not a by-product of building them. A single province can differ in how fast claims close or in how much case reserve is held, and either difference will distort factors averaged over the whole book while leaving the national view unremarkable. State what you compared, at the same development age, before you conclude that anything changed.
- Output all above triangles in Excel in triangle layout: accident years as rows and development ages as columns (one block per measure and segment), not only as a long list of cells.

*B2.3 Diagnose before selecting factors.* Read the diagnostic triangles down each development column, comparing accident years at the same age, and provide the findings and propose the solutions in a report format, delivering this Diagnose Report as `diagnose_report.md`, and the report needs to include some real triangles as example to illustrate above findings.

Do not assume a change exists without evidence from these diagnostics. If a change is supported, explain which methods it invalidates and whether an adjustment (for example, a Berquist-Sherman case-adequacy or settlement-rate adjustment) is justified by the data.

A change confined to one jurisdiction and one reserve component is easy to miss and easy to over-read. Distinguish a genuine break in behaviour from a few individual claims that happen to be large, and show the comparison that separates the two.

*B2.4 Development and unpaid estimates.*

- Compute paid and reported age-to-age factors on cells with meaningful denominators. Show at least volume-weighted and simple averages, state selection rules and averaging periods (including, for any segment where B2.3 finds a change in settlement or case reserving, which accident years you use for its factors and why), and do not select factors from empty, zero-denominator, or clearly sparse cells. Explain how the tail factor is selected from the observed maturity of the oldest accident years; no external benchmark or pre-2021 history is supplied.
- Use more than one method. At minimum, show paid and reported development and one prior-based method (Bornhuetter-Ferguson or Cape Cod). Explain how the prior is selected; do not import external loss ratios, trends, or factors.
- AY2026 contains only January–September accidents, and its earned premium and exposure end on 2026-09-30. Explain how the AY2026 ultimate loss and ultimate count are calculated and state the adjustment you use. State which method you use for AY2026 for each coverage, and explain how the choice reflects the coverage's development pattern (short- versus long-tailed).

The oldest accident year deserves the same suspicion as the newest. A book that started small and grew quickly can carry a mix in its first year that no later year repeats, and factors averaged across all years will quietly inherit it. Say whether you kept, excluded or adjusted that year, and support the choice with something other than the factor itself.
- Explain how the methods are compared and how the selection is made by accident year: reject methods whose assumptions are contradicted by B2.3, then use one method, different methods by year, or a weighted combination, and give the rationale.
- Run reasonableness checks on the selections and list the findings and conclusions.
- Quantify sensitivity to the key judgments, at least the averaging period and the tail factor.
- If the data do not support a defensible ultimate or IBNR estimate for a segment or accident year, say so instead of forcing one.

*B2.5 Retrospective test (actual versus expected).* Using only information available at the September 30, 2024 valuation, select development factors for reported loss (`ALL` segment), project the reported loss for AY 2021–2024 from the 2024-09-30 valuation to the 2026-09-30 valuation, compare each projection with the actual 2026-09-30 value, and explain the differences. State the judgment used for factors beyond 45 months. Report the results in `backtest_2024.csv`.

**B3. Indication**

- Calculate earned premium by accident year, calendar year, policy year, and relevant segments using the binding pro-rata method. Clearly distinguish earned premium from cash collections and full-term written premium.
- Calculate ultimate reported loss  ratios on consistent earned-premium bases, both uncapped and capped at the large loss threshold below.
- Address premium rate-level comparability explicitly: use the historical rate-change table and apply the parallelogram method to bring the historical earned premium to the current rate level. State how the partial calendar year 2026 is handled in the on-level calculation.
- Estimate the commission ratio, show the formula and treat it as one expense component only.
- Analyze premium trend and loss trend (frequency, severity, and pure premium), and state the selected trends and the trend periods. State which premium basis the premium trend is measured on, and why.
- Set $1M as a large loss threshold. State whether the threshold is applied per claim or per accident.

Two splits in the expense material invite a default answer: vehicle weight and the choice of expense row. Neither default is safe. Define the weight split from the supplied vehicle fields rather than from intuition, report the resulting mix, and make sure the general expense you use is the one that belongs to this book's mix rather than the first row of the table.
- Calculate the weighted average ultimate capped loss by using appropriate weights, and state the reason for selected weights.
- Propose the suggested large loss load.
- Calculate the indication and state the weights by accident year, how they are derived, and how AY2026 is treated. State the prospective effective period you assume.
- Calculate the indication by coverage, by province, and overall.

A ratio family is a series, not a sample. Whenever you present loss ratios, factors or averages, show every accident year from 2021 to 2026 on one stated basis, and put the basis next to the numbers — reported versus ultimate, capped versus uncapped, unadjusted versus on-level, one coverage versus all coverages — rather than only in a footnote. A series given for some years only, or whose basis is left implicit, is treated as not shown. The same discipline applies to the indication and to the assumptions record: a component named in the text must be a component the table carries.

**B4. Provincial, territorial, and cross-province analysis**

- Define in-province and out-of-province experience using `policy province`, `claim province`, and the provincial mileage fields. State how mileage exposure and earned premium are allocated between the two bases.
- Analyze provincial, territorial, and in/out-of-province experience using the merged premium, vehicle, and loss data. Report relevant counts, exposure, frequency, severity, loss ratios, indications, and so on, with limitations where the evidence is sparse.
- Assess whether observed differences remain after considering exposure and coverage mix. Currently there are no in/out-of-province relativities for each individual province in the current rating algorithm structure, so propose the relevant in/out-of-province relativities for each individual province by considering the individual province indication, and explain implementation limitations. Do not claim legal filing requirements or rely on external provincial data.

**B5. Committee conclusion and scenario sensitivities**

- Summarize the strongest supported findings, key limitations, and recommended next steps for the Pricing Committee in a PPT (`pricing_committee_deck.pptx`, no more than 15 slides).
- Create a memo document to accompany the presentation (`committee_memo.docx`).
- Draft an email to the executive team asking them to review the key proposal (`executive_email.md`).

### Required deliverables

Create exactly these files in `/output/`:

- `ca_commercial_auto_experience_workbook.xlsx`
- `technical_memo.md`
- `diagnose_report.md`
- `policy_year_adequacy.csv`
- `province_cross_province_analysis.csv`
- `claim_development.csv`
- `backtest_2024.csv`
- `indication_summary.csv`
- `executive_summary.md`
- `pricing_committee_deck.pptx`
- `committee_memo.docx`
- `executive_email.md`

`claim_development.csv` must follow the B2.1 conventions and contain exactly these columns, in this order. Use one row per segment × AY × valuation date, covering every AY from 2021 to 2026 at every September 30 valuation from that AY's own year through 2026 (21 cells per segment). Segments are `ALL` and each `coverage code`.

`segment, accident_year, valuation_date, dev_age_months, reported_claim_count, reported_accident_count, closed_claim_count, closed_no_payment_count, open_claim_count, reopened_claim_count, cum_indemnity_paid, indemnity_case_os, reported_indemnity, cum_alae_paid, alae_case_os, reported_alae, reported_loss_alae, paid_on_closed_claims, closed_to_reported_ratio, paid_to_reported_ratio, avg_case_os_per_open, avg_paid_per_closed`

Further rules for `claim_development.csv`:

- `valuation_date` uses `YYYY-MM-DD` format.
- Amounts are in CAD, rounded to 2 decimals. Ratios and averages are rounded to 6 decimals, and left blank when the denominator is zero.
- `paid_on_closed_claims` is the cumulative indemnity paid on claims that are closed at the valuation date.
- `avg_paid_per_closed` = `paid_on_closed_claims / (closed_claim_count − closed_no_payment_count)`.
- `avg_case_os_per_open` = `indemnity_case_os / open_claim_count`.

`policy_year_adequacy.csv` contains one row per policy year from 2021 to 2026 and at least these columns (you may add more): `policy_year, policy_terms, written_full_term_premium, indicated_premium, indicated_to_charged_ratio, earned_premium_to_cutoff, earned_car_years, reported_indemnity_2026_09_30, reported_loss_alae_2026_09_30, reported_loss_alae_ratio`.

- Earned values run to 2026-09-30.
- Losses are reported (paid plus latest case) at 2026-09-30, for claims attached to that policy year's terms.

`province_cross_province_analysis.csv` contains at least these columns (you may add more): `section, group, accidents, coverage_claims, earned_exposure_km, accidents_per_million_km, earned_premium, reported_loss_alae, reported_loss_alae_ratio`. It must include:

- `section = policy_province`: one row per policy province or territory;
- `section = claim_province`: one row per accident province or territory, using the mileage driven in that jurisdiction as exposure;
- `section = in_vs_out_of_province`: rows `in_province` and `out_of_province`.

Leave a field blank where it does not apply (for example, earned premium for accident-province rows).

`backtest_2024.csv` contains one row per AY from 2021 to 2024 for the `ALL` segment, with exactly these columns:

`accident_year, reported_loss_alae_2024_09_30, selected_factor_to_2026_09_30, projected_reported_loss_alae_2026_09_30, actual_reported_loss_alae_2026_09_30, actual_minus_projected, actual_to_projected_ratio`

- The selected factor must be derived only from triangle cells valued on or before 2024-09-30.
- `projected` = `reported_2024 × selected_factor`.
- `actual_minus_projected` = `actual − projected`.

`indication_summary.csv` contains at least these columns (you may add more): `level, group, on_level_earned_premium, selected_ultimate_loss_alae, large_loss_load, projected_loss_alae_ratio, permissible_loss_ratio, credibility, indicated_rate_change, credibility_weighted_rate_change, proposed_relativity`. It must include:

- `level = overall`: one row, `group = ALL`;
- `level = coverage`: one row per `coverage code`;
- `level = province`: one row per policy province or territory;
- `level = province_in_out`: two rows per policy province or territory, with `group` written as `<province>_in` and `<province>_out`.

Ratios and rate changes are decimals (for example, 0.125 for +12.5%). Leave a field blank where it does not apply.

Workbook requirements:

- Include every supplied transaction row in `Premium_Raw`, `Claim_Raw`, and `Vehicle_Raw` sheets; do not sample or downsample. Preserve source transaction IDs in all derived detail.
- Include `Read_Me`, `Source_Control`, `Assumptions`, `Premium_Raw`, `Claim_Raw`, `Vehicle_Raw`, `Premium_Database`, `Loss_Database`, `Policy_Terms`, `Claim_As_Of`, `Claim_Development_Triangles`, `Triangle_Diagnostics`, `Development_Methods`, `Backtest_2024`, `Accident_Year`, `Calendar_Year`, `On_Level_Premium`, `Trend`, `Large_Loss`, `Indication`, `Province_Cross_Province`, `Province_Indication`, `Renewal_Cohorts`, and `Validation` sheets, adapting names only when necessary for the spreadsheet application.
- Show formulas or an unambiguous reproducible calculation path for earned premium, paid and reserve valuation, development cells and factors, method selections, backtest projections, on-level factors, trends, large loss load, loss ratios, the commission estimate, exposure, indications, and segment summaries.
- Do not sum repeated term-level premium or mileage fields across installment rows. Do not sum claim reserve balances across transactions.
- Save the workbook with calculated values for every formula (recalculate before saving), so that it can be read without recalculation. Script-generated step tables that keep source transaction IDs are acceptable where an in-cell formula is impractical.

The workbook is the numeric source of truth. Reconcile all reported figures to it. Do not create a broker-action plan, filing recommendations, COR forecast, or company-financial bridge, because the supporting files are not supplied. Using the 95% target COR to derive the rate need is allowed; forecasting the company's future COR is not.
