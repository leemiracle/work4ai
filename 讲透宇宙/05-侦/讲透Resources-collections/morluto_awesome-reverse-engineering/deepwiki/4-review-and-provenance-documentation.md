<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · page 4 Review and Provenance Documentation · fetched 2026-11-16 -->

# Review and Provenance Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog-expansion-review.json](docs/catalog-expansion-review.json)
- [docs/catalog-expansion-review.md](docs/catalog-expansion-review.md)
- [docs/priority-candidates.md](docs/priority-candidates.md)

</details>



The `docs/` directory maintains structured metadata, review ledgers, and evaluation snapshots for resources tracked in the repository `README.md`. Because reverse-engineering tools and links shift rapidly, the project enforces commit pinning, explicit evidence boundaries, and scheduled review cadences to ensure catalog integrity. 

For a high-level view of how these documents relate to verification tooling and CI pipelines, see the [Resource Intake Verification Suite](#3) and [Automation and Contribution Workflow](#5).

Sources: `docs/priority-candidates.md:1-10`[], `docs/catalog-expansion-review.md:1-8`[]

## 4.1 Priority Candidates Ledger

The priority candidates ledger (`docs/priority-candidates.md` and `docs/priority-candidates.json`) tracks high-value tooling candidates through structured records `[docs/priority-candidates.md:1-25]()`. Each entry captures research priority tiers, evidence types (such as `reproduced` versus `documented`), scope limitations, and link verification policies.

For comprehensive details on record schemas, evaluation criteria, and edge cases, see [Priority Candidates Ledger](#4.1).

Sources: `docs/priority-candidates.md:1-25`[]

## 4.2 Catalog Expansion Review

The catalog expansion review (`docs/catalog-expansion-review.md` and `docs/catalog-expansion-review.json`) documents baseline snapshots—such as the 51-entry intake expansion—while explicitly defining evidence and license boundaries `[docs/catalog-expansion-review.json:1-30]()`. Entries are pinned to specific source commits and dates to prevent drift between upstream project evolution and repository documentation.

For details on snapshot metrics, license boundaries, and commit pinning, see [Catalog Expansion Review](#4.2).

Sources: `docs/catalog-expansion-review.json:1-30]`, `docs/catalog-expansion-review.md:1-28`[]

## 4.3 List Review and Browser Tools Review

The `docs/list-review.md` page pairs with `docs/list-review-data.json` to provide comparative metrics against external lists, tracking coverage gaps and overlapping tooling. Additionally, `docs/browser-tools-review.md` and related C probes like `examples/browser-tools/probe.c` analyze browser-based tooling and native integration constraints.

For metrics comparisons, tool evaluations, and probe implementations, see [List Review and Browser Tools Review](#4.3).

Sources: `docs/priority-candidates.md:1-9`[], `docs/catalog-expansion-review.md:1-7`[]

***

### Diagram: Natural Language Concepts to Provenance Entity Mapping

```mermaid
graph TD
    NL_Priority[""Research Priority & Ledger Spec""] --> Code_PriorityJson[""docs/priority-candidates.json""]
    NL_Priority --> Code_PriorityMd[""docs/priority-candidates.md""]
    
    NL_Expansion[""Catalog Expansion Snapshot""] --> Code_ExpJson[""docs/catalog-expansion-review.json""]
    NL_Expansion --> Code_ExpMd[""docs/catalog-expansion-review.md""]

    Sources: docs/priority-candidates.md:1-10[], docs/catalog-expansion-review.json:1-10[]
```

### Diagram: Review Artifacts to Verification Pipeline Mapping

```mermaid
graph TD
    NL_ListReview[""List Comparative Metrics""] --> Code_ListJson[""docs/list-review-data.json""]
    NL_ListReview --> Code_ListMd[""docs/list-review.md""]

    NL_BrowserTool[""Browser Tooling & Probes""] --> Code_BrowserMd[""docs/browser-tools-review.md""]
    NL_BrowserTool --> Code_ProbeSrc[""examples/browser-tools/probe.c""]

    Sources: docs/catalog-expansion-review.md:1-9[]
```

---

