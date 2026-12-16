<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · extra page Signals, Fit Scoring and Cohorts · fetched 2026-11-17 -->

# Signals, Fit Scoring and Cohorts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/export.py](sellbird/export.py)
- [sellbird/register.py](sellbird/register.py)
- [sellbird/signals.py](sellbird/signals.py)
- [sellbird/storage.py](sellbird/storage.py)
- [tests/test_accelerators_funding.py](tests/test_accelerators_funding.py)
- [tests/test_ats_hiring.py](tests/test_ats_hiring.py)
- [tests/test_config_source.py](tests/test_config_source.py)
- [tests/test_dashboard_companies.py](tests/test_dashboard_companies.py)
- [tests/test_dashboard_signals.py](tests/test_dashboard_signals.py)
- [tests/test_fit.py](tests/test_fit.py)
- [tests/test_local_rank.py](tests/test_local_rank.py)
- [tests/test_register.py](tests/test_register.py)
- [tests/test_storage.py](tests/test_storage.py)
- [tests/test_yc_startups.py](tests/test_yc_startups.py)

</details>



## Purpose and scope

This page describes how Sellbird proposes prospecting signals, gates their collection on human confirmation, records findings as observations, calculates company fit, filters companies into cohorts, and exports company or prospect data. The available code references include the signal catalog, fit and register modules, prospect export module, and tests for dashboard, startup, ATS, and funding behavior. [sellbird/signals.py:1-14]()[sellbird/fit.py:1-]() [sellbird/register.py:1-7]()[sellbird/export.py:1-7]()

Sources: [sellbird/signals.py:1-14](), [sellbird/fit.py:1-](), [sellbird/register.py:1-7](), [sellbird/export.py:1-7]()

## Signal model and catalog

A signal is a named fact Sellbird knows how to collect. The catalog entries carry a `code`, user-facing `label` and `description`, `category`, `value_type`, `collector`, `cost_note`, and `confidence_floor`. Catalog categories are `discovery`, `profile`, `people`, and `verification`; value types are `num`, `text`, and `bool`. [sellbird/signals.py:17-20]()

Sellbird stores findings as observation rows, rather than adding a database column for each signal. The design rationale in `signals.py` is that this allows adding signals without a schema migration and keeps observation history, confidence, and provenance alongside each fact. [sellbird/signals.py:12-14]()

The shown catalog entries include:

| Signal | Category / type | Collector | Meaning and cost |
|---|---|---|---|
| `SERP_RANK` | `discovery` / `num` | `discover` | Organic search position for a service-and-city query; the query is stored with the rank. The catalog lists a paid SERP API cost estimate. [sellbird/signals.py:21-39]() |
| `IN_LOCAL_PACK` | `discovery` / `num` | `discover` | Local-pack position; the catalog describes values 1–3 and says the value excludes ads. [sellbird/signals.py:41-54]() |
| `MAPS_RANK` | `discovery` / `num` | `discover` | Google Maps position for a query; the catalog lists a paid Maps-search cost estimate. [sellbird/signals.py:56-69]() |
| `FOUND_IN_SERP` | `discovery` / `text` | `discover` | Records that the business appeared in a target-market search. [sellbird/signals.py:71-79]() |
| `NO_WEBSITE`, `UNCLAIMED_LISTING` | `discovery` / `bool` | `discover` | Listing-derived facts about website presence and whether the listing is claimed. [sellbird/signals.py:81-108]() |
| `REVIEW_RATING`, `REVIEW_COUNT` | `discovery` / `num` | `discover` | Listing-derived review rating and count. [sellbird/signals.py:110-135]() |
| `INCUMBENT_AGENCY` | `profile` / `text` | `profile` | Explicit agency credit, such as a website footer attribution; catalog confidence floor is `0.75`. [sellbird/signals.py:137-153]() |
| `RUNNING_GOOGLE_ADS`, `RUNNING_META_ADS` | `profile` / `bool` | `profile` | Website indicators for paid search and paid social activity. [sellbird/signals.py:155-167]() |

The catalog describes discovery signals as search or listing findings and profile signals as facts extracted from site HTML. The specific catalog entries shown identify their collectors and cost notes; they do not by themselves describe every runtime detail of those collectors. [sellbird/signals.py:17-20]()[sellbird/signals.py:21-167]()

Sources: [sellbird/signals.py:12-20](), [sellbird/signals.py:21-167]()

## Confirmation gate and signal lifecycle

Sellbird proposes signals but does not collect them merely because they exist in the catalog. The signal module states that users confirm, edit, or reject signals in the dashboard, and that only confirmed signals are collected. [sellbird/signals.py:1-10]()

The dashboard contract tests exercise `GET /api/signals` and `POST /api/signals/status`. A fresh signal listing reports every catalog signal as `proposed` and none as `confirmed`; the status endpoint supports setting one or more codes to `confirmed` or `rejected`. Tests also verify that an unknown code is returned in `unknown`, invalid statuses and empty code lists return HTTP 400, and a status update can seed the catalog vocabulary even if the catalog has not yet been loaded. [tests/test_dashboard_signals.py:36-105]()

The tests verify that loading `/api/signals` reseeds the catalog so upgrades can add signals, without overriding a user’s existing rejection. They also check that signals are grouped in the order `discovery`, `profile`, `people`, `verification`, with explanatory blurbs and per-signal descriptions and cost notes. [tests/test_dashboard_signals.py:47-55]()[tests/test_dashboard_signals.py:72-82]()

**Signal confirmation: dashboard names mapped to code entities**

```mermaid
flowchart LR
    Human["Human reviews signals"] --> GetSignals["GET /api/signals"]
    GetSignals --> Catalog["SIGNAL_CATALOG"]
    GetSignals --> Proposed["proposed status"]
    Human --> SetStatus["POST /api/signals/status"]
    SetStatus --> Status["confirmed or rejected"]
    Status --> ConfirmedCodes["confirmed signal codes"]
    ConfirmedCodes --> Collector["signal collector"]
    Collector --> Observation["observation row"]
```

Sources: [sellbird/signals.py:1-14](), [sellbird/signals.py:17-20](), [tests/test_dashboard_signals.py:36-105]()

**Natural-language signal lifecycle mapped to code entities**

```mermaid
flowchart TD
    Catalog["SIGNAL_CATALOG"] --> Category["discovery / profile / people / verification"]
    Category --> Confirmation["GET /api/signals"]
    Confirmation --> Decision["POST /api/signals/status"]
    Decision -->|"confirmed"| Collection["collector selected by catalog entry"]
    Decision -->|"rejected"| NoCollection["not selected for collection"]
    Collection --> Finding["observation"]
    Finding --> Cohort["POST /api/cohort"]
    Cohort --> Companies["matching companies"]
```

Sources: [sellbird/signals.py:1-14](), [sellbird/signals.py:17-20](), [tests/test_dashboard_signals.py:36-105](), [tests/test_dashboard_signals.py:107-149]()

## Startup, accelerator, and funding signals

### YC-backed startups

The YC startup tests describe a discovery and profiling flow that avoids scraping Y Combinator’s site or harvesting contact details from it. The tests instead cover finding sites through a `yc` discovery preset and detecting a company’s self-reported YC backing on its own site. [tests/test_yc_startups.py:1-8]()

The tests identify `YC_BACKED` as a boolean `profile` signal with a cost note containing “free.” They verify that `yc_backed` recognizes self-reported text and batch labels, and rejects unrelated mentions such as Hacker News links, Startup School references, or a company saying it sells to YC companies. [tests/test_yc_startups.py:33-70]()

The profile test confirms the signal before running `ProfileCollector.profile_company`; it expects a detected YC company to produce `value_num == 1` and a batch such as `W24` in `value_text`, and an inspected non-YC company to produce `value_num == 0`. [tests/test_yc_startups.py:72-95]()

The `yc` discovery preset tests verify that `build_queries` creates search queries using the configured industries, omits a location unless cities are explicitly supplied, and excludes `ycombinator.com` from results. They also verify that `preset_problem` reports an issue for providers such as `osm` and `dataforseo_listings`, but not for `serper`, `tinyfish`, or `dataforseo_serp`. [tests/test_yc_startups.py:97-125]()

The tests additionally classify startup directories and press sites—including `ycombinator.com`, `crunchbase.com`, `wellfound.com`, and `techcrunch.com`—as junk prospect domains. [tests/test_yc_startups.py:128-135]()

Sources: [tests/test_yc_startups.py:1-8](), [tests/test_yc_startups.py:33-70](), [tests/test_yc_startups.py:72-95](), [tests/test_yc_startups.py:97-135]()

### Other accelerators and funding

The accelerator and funding tests describe a similar self-reported-evidence rule: evidence comes from a company’s own site or a search hit’s own page, not accelerator directories or funding databases. The tests define `ACCELERATOR` as recording a program and cohort when stated, and `FUNDING_ROUND` as recording round, amount, and date. [tests/test_accelerators_funding.py:1-9]()

The tested `accelerators` detector recognizes examples of company-reported accelerator backing and cohort information, including Techstars, Antler, Entrepreneur First, 500 Global, and AI Grant. Its tests also reject ambiguous mentions—for example, being a customer, working with an accelerator, a founder being a mentor, or a generic use of “pioneer.” [tests/test_accelerators_funding.py:38-98]()

Additional tests exercise logo and page-context handling, including a “Backed by” logo wall, investor logos, customer headings, and a timeline entry. They verify that the YC detector remains distinct from the other accelerator detector. [tests/test_accelerators_funding.py:100-143]()

The `funding_round` tests are intended to capture funding announcements with round, amount, and date information; the shown examples include a Series A, a dated seed round, a Series B, and a pre-seed round. [tests/test_accelerators_funding.py:146-153]()

Sources: [tests/test_accelerators_funding.py:1-9](), [tests/test_accelerators_funding.py:38-98](), [tests/test_accelerators_funding.py:100-153]()

### ATS hiring signals

The ATS tests describe detecting a company’s job-board provider from links or embeds on the company’s own site, then reading the corresponding public feed. Providers covered include Greenhouse, Lever (including EU), Ashby, and Workable. The tests state that roles are recorded when they match `icp.hiring_signals` or `icp.titles`. [tests/test_ats_hiring.py:1-7]()

`detect_board` is tested against board links, embed URLs, and feed-related snippets. The tests also cover negative cases where a vendor mention is not a company board, a board link has no account token, or a link is merely a single job shortlink. [tests/test_ats_hiring.py:85-119]()

The tests verify that a company’s own board is chosen over a customer’s board, and specify expected public feed URL shapes for Greenhouse, Lever, EU Lever, and Ashby. [tests/test_ats_hiring.py:122-134]()

Sources: [tests/test_ats_hiring.py:1-7](), [tests/test_ats_hiring.py:85-134]()

**Startup and hiring detection: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
    Search["yc discovery preset"] --> BuildQueries["build_queries"]
    BuildQueries --> CompanySite["company site"]
    CompanySite --> ProfileCollector["ProfileCollector"]
    ProfileCollector --> YCDetector["yc_backed"]
    YCDetector --> YCObservation["YC_BACKED observation"]

    CompanySite --> DetectBoard["detect_board"]
    DetectBoard --> Board["Board"]
    Board --> FeedURL["feed_url"]
    FeedURL --> ReadBoard["read_board"]
    ReadBoard --> MatchingRoles["matching_roles"]
    MatchingRoles --> HiringObservation["HIRING_ROLE observation"]
```

Sources: [tests/test_yc_startups.py:97-125](), [tests/test_yc_startups.py:72-95](), [tests/test_ats_hiring.py:18-29](), [tests/test_ats_hiring.py:85-134]()

## Company fit scoring

`company_fit` returns a score and an ordered list of reasons. The tests establish that a do-not-contact match forces a score of zero with reason `on the do-not-contact list`. They also demonstrate that an off-ICP sector and a non-target title score less than matching sector and title evidence. [tests/test_fit.py:5-15]()[tests/test_fit.py:36-46]()

The tests provide concrete score examples:

| Evidence or condition | Demonstrated effect |
|---|---|
| Matching sector | A test with a matching sector, target decision-maker, verified email, and matching hiring role reaches 100. Its reasons are `sector: forging company`, `decision maker: Managing Director`, `verified email`, and `hiring: forklift operator`. [tests/test_fit.py:26-34]() |
| Off-ICP sector and non-target title | The tested company receives `15 + 12` points and reasons include `named contact (not a target title)` and `risky email`. [tests/test_fit.py:41-46]() |
| General inbox and contact form only | The tested case scores `20 + 5 + 5`, with reasons for general inbox and contact form. [tests/test_fit.py:48-54]() |
| No usable contact | A lost or opted-out contact does not count as a reachable person; the tests expect a score of 20 and `no way to reach yet`. [tests/test_fit.py:57-60]()[tests/test_fit.py:87-90]() |
| Decision-maker title observation | A `DECISION_MAKER_TITLE` observation contributes a reason identifying the title; the example scores `20 + 30`. [tests/test_fit.py:70-75]() |
| Careers page without a matching active role | The tests expect a weak signal and a reason `careers page, no matching role`. [tests/test_fit.py:62-68]() |
| Closed role | A later `HIRING_ROLE` observation with `value_num == 0` causes the tested role evidence to stop counting as a matching role. [tests/test_fit.py:78-85]() |
| Contact on DNC list | The tested contact does not count as reachable when its email matches the DNC list. [tests/test_fit.py:92-95]() |

These examples document tested outcomes rather than a complete scoring specification: the implementation body of `sellbird/fit.py` was not included in the supplied file contents. [tests/test_fit.py:1-95]()

Sources: [tests/test_fit.py:1-95]()

## Cohort filtering

The dashboard tests describe a cohort as a query over observations, not a static company list. `POST /api/cohort` accepts `require` and `exclude` signal-code lists; the tests show that requiring multiple signals returns companies having both, while excluding a signal removes otherwise matching companies. [tests/test_dashboard_signals.py:1-5]()[tests/test_dashboard_signals.py:107-149]()

In the test fixture, Alpha Roofing has `INCUMBENT_AGENCY` and `RUNNING_GOOGLE_ADS`, Beta Roofing has only `INCUMBENT_AGENCY`, and Gamma Roofing has `RUNNING_GOOGLE_ADS` plus `NO_ONLINE_BOOKING`. Requiring agency and Google Ads returns Alpha; requiring Google Ads returns Alpha and Gamma; requiring Google Ads while excluding `NO_ONLINE_BOOKING` returns Alpha only. [tests/test_dashboard_signals.py:110-149]()

The tests also cover pagination with `limit` and `offset`: after seeding 120 companies with `RUNNING_GOOGLE_ADS`, they request offsets 0, 50, and 100 with a limit of 50. The supplied excerpt ends before the assertions for those pages, so it establishes the pagination requests but not their full expected response checks. [tests/test_dashboard_signals.py:151-175]()

**Cohort query mapped to storage and dashboard entities**

```mermaid
flowchart LR
    Catalog["SIGNAL_CATALOG"] --> Seed["seed_signal_catalog"]
    Seed --> StateManager["StateManager"]
    StateManager --> Observations["observations"]
    Observations --> CohortRequest["POST /api/cohort"]
    CohortRequest --> Require["require signal codes"]
    CohortRequest --> Exclude["exclude signal codes"]
    Require --> Intersection["set intersection"]
    Exclude --> Filter["remove excluded matches"]
    Filter --> CompanyResults["companies and size"]
```

Sources: [sellbird/signals.py:1-14](), [tests/test_dashboard_signals.py:107-149]()

## Company register, fit ordering, and CSV

The company register is a read-time view intended to retain every discovered company, including companies without contacts. It includes where a company came from, why it fits, what happened next, and—when no outreach occurred—why not. [sellbird/register.py:1-7]()

`build_register` queries companies, prospects, outbox rows, and selected observations (`DECISION_MAKER_TITLE`, `CONTACT_FORM_URL`, and `HIRING_ROLE`), then groups related records by company. It obtains the do-not-contact list and the `send_to_risky` setting before calculating company rows. [sellbird/register.py:101-128]()

`company_status` checks DNC exclusions before determining outreach status. The tested statuses include `Excluded`, `Opted out`, `Emailed`, `Replied`, `Approved`, `Draft waiting`, `Queued`, `Ready`, `Not contacted`, and `Not processed yet`; the reason explains known blockers such as risky or invalid email, missing named contact, or drafts stopped before sending. [sellbird/register.py:40-98]()[tests/test_register.py:19-53]()

The tests verify that register rows are ordered best-fit first and that the row’s explanation can include discovery source and sector. The register CSV columns include company, website, sector, area, fit, selection reason, status, contact details, hiring, source, and first-found time. [sellbird/register.py:18-22]()[tests/test_register.py:94-112]()

The dashboard test for `GET /api/export/companies.csv` verifies a `company-register.csv` download, a header beginning `company,website,sector,area,fit,why_selected,status`, and inclusion of companies that have not yet been processed. A separate dashboard test verifies that `/api/companies` returns fit and reasons, with an example showing fit 100 and DNC exclusion with fit 0. [tests/test_dashboard_companies.py:64-90]()

Sources: [sellbird/register.py:1-7](), [sellbird/register.py:18-22](), [sellbird/register.py:40-128](), [tests/test_register.py:19-53](), [tests/test_register.py:94-112](), [tests/test_dashboard_companies.py:64-90]()

## Prospect CSV export

`collect_prospects` builds an export view from prospect rows. Unless `include_all` is enabled, the default filters exclude opted-out prospects, require a non-empty email with an allowed email status, and optionally apply a minimum score or prospect-status filter. The default email statuses are `verified` and `risky`. [sellbird/export.py:26-42]()[sellbird/export.py:47-70]()

Outreach exports also filter out prospects matching `compliance.do_not_contact`. When no config is supplied, `_do_not_contact` loads the configured list; if the configuration cannot be read, it raises a `ConfigError` rather than silently producing an export that may reintroduce excluded contacts. [sellbird/export.py:77-82]()[sellbird/export.py:105-118]()

`CSV_COLUMNS` defines the export order: `email`, names, company, title, website, LinkedIn URL, industry, personalization, email status, score, seniority, source, status, and creation time. `to_csv` writes a header and rows using `csv.DictWriter`. `export_prospects_csv` calls `collect_prospects`, serializes the rows, and optionally writes the CSV to a path. [sellbird/export.py:18-24]()[sellbird/export.py:121-127]()[sellbird/export.py:130-156]()

This prospect export is distinct from the company-register download: the former is contact-oriented and sequencer-friendly; the latter is one row per company and includes fit, status, and selection explanations. [sellbird/export.py:1-6]()[sellbird/register.py:1-7]()

**CSV export flow mapped to code entities**

```mermaid
flowchart LR
    ExportProspectsCSV["export_prospects_csv"] --> CollectProspects["collect_prospects"]
    CollectProspects --> ProspectRows["prospects table"]
    CollectProspects --> EmailFilter["verified / risky by default"]
    CollectProspects --> ScoreFilter["min_score"]
    CollectProspects --> StatusFilter["statuses"]
    CollectProspects --> OptOutFilter["opted_out excluded"]
    CollectProspects --> DNCMatch["do_not_contact_match"]
    DNCMatch --> ExportRows["export-ready dicts"]
    ExportRows --> ToCSV["to_csv"]
    ToCSV --> CSVColumns["CSV_COLUMNS"]
    CSVColumns --> CSVText["CSV text or out_path"]
```

Sources: [sellbird/export.py:18-42](), [sellbird/export.py:47-102](), [sellbird/export.py:105-156]()

## Operational boundaries

Signal confirmation is an intentional collection and spend gate: the catalog documents collection costs, and the signal module says only confirmed signals are collected. Cohorts then express chosen combinations of those observations as a query. [sellbird/signals.py:1-10]()[sellbird/signals.py:17-20]()[tests/test_dashboard_signals.py:133-149]()

The supplied tests support conclusions about the expected contracts for dashboard endpoints and detector behavior, but they do not include the full implementation bodies for the dashboard handlers, collectors, or `company_fit`. For implementation-level details beyond those contracts, consult the corresponding source modules. [tests/test_dashboard_signals.py:36-105]()[tests/test_yc_startups.py:72-125]()[tests/test_ats_hiring.py:85-134]()[tests/test_fit.py:1-95]()

Sources: [sellbird/signals.py:1-20](), [tests/test_dashboard_signals.py:36-105](), [tests/test_dashboard_signals.py:133-149](), [tests/test_yc_startups.py:72-125](), [tests/test_ats_hiring.py:85-134](), [tests/test_fit.py:1-95]()

---

