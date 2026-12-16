<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 8 Specifications and Design Records · fetched 2026-11-17 -->

# Specifications and Design Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/open-questions.md](meta/open-questions.md)
- [spec/10-product-outbound-market-analysis-contract.md](spec/10-product-outbound-market-analysis-contract.md)
- [spec/13-product-outbound-market-analysis-workbook-contract.md](spec/13-product-outbound-market-analysis-workbook-contract.md)
- [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md](spec/14-product-outbound-market-analysis-evidence-boundary-rules.md)
- [spec/15-product-outbound-market-analysis-skill-orchestration.md](spec/15-product-outbound-market-analysis-skill-orchestration.md)
- [spec/19-product-outbound-market-analysis-real-source-collection-strategy.md](spec/19-product-outbound-market-analysis-real-source-collection-strategy.md)
- [spec/20-product-outbound-market-analysis-source-pack-contract.md](spec/20-product-outbound-market-analysis-source-pack-contract.md)
- [spec/22-product-outbound-market-analysis-end-to-end-runbook.md](spec/22-product-outbound-market-analysis-end-to-end-runbook.md)
- [spec/33-superleads-open-world-authority-source-model-slice-ad.md](spec/33-superleads-open-world-authority-source-model-slice-ad.md)

</details>



## Purpose and Scope

The `spec/` directory and `meta/` decision records serve as the authoritative contract and design specification layer behind the `superleads` codebase. These specifications govern the architectural slices, evidence-boundary rules, execution policies, and validation gates before any feature or runtime path is committed to code. 

For complete technical details, implementation plans, and slice breakdowns, see the child pages:
- [Product Market Analysis Specs (10–24, 29)](#8.1)
- [Superleads Kernel Slices (25–36) and Decision Log](#8.2)

Sources: `[spec/10-product-outbound-market-analysis-contract.md:1-22]()`, `[meta/open-questions.md:1-18]()`

---

## 8.1 Product Market Analysis Specs (10–24, 29)

The product market analysis route (Route 3) is governed by a comprehensive suite of specifications ranging from `spec/10` through `spec/24`, along with `spec/29`. These specifications establish the business boundaries, input contracts, multi-skill orchestration protocols, workbook export structures, and evidence-boundary constraints.

Key aspects covered in the child specification documents include:
- **Contracts and Business Boundaries**: Defining what the market route covers (objective market and access matrix) and what it explicitly excludes (no commercial viability or pricing recommendations) `[spec/10-product-outbound-market-analysis-contract.md:3-22]`.
- **Skill Orchestration and Evidence Handling**: Structuring the six-skill handoff pipeline, cross-validation matrices, and three-stage gating `[spec/15-product-outbound-market-analysis-skill-orchestration.md:30-41]`, `[spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:15-28]`.
- **Source Packs and Collection Strategies**: Defining `SourcePack` and `SourceEntry` contracts for open-world data gathering without relying on hardcoded national registries `[spec/20-product-outbound-market-analysis-source-pack-contract.md:1-6, 51-66]`, `[spec/19-product-outbound-market-analysis-real-source-collection-strategy.md:1-15]`.
- **Workbook and Artifact Formats**: Establishing sheet hierarchies, state enums (such as `verified`, `candidate`, `derived_calculation`), and empty-value retention rules `[spec/13-product-outbound-market-analysis-workbook-contract.md:1-26]`.

For detailed specifications, output matrices, workbook structures, and runbooks, see [Product Market Analysis Specs (10–24, 29)](#8.1).

### Natural Language Specification to Code Execution Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Product Market Contract (spec/10)""] --> B[""Skill Orchestration (spec/15)""]
        B --> C[""Evidence Boundary Rules (spec/14)""]
    end
    subgraph "Code Entity Space"
        C --> D[""validate_product_market_analysis.py""]
        C --> E[""export_product_market_workbook.py""]
        D --> F[""ProductMarketAnalysisGraph""]
        E --> G[""Workbook / CSV Output""]
    end
```
Sources: `[spec/10-product-outbound-market-analysis-contract.md:1-35]()`, `[spec/15-product-outbound-market-analysis-skill-orchestration.md:1-42]()`, `[spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:1-28]()`

---

## 8.2 Superleads Kernel Slices (25–36) and Decision Log

The kernel specification layer (`spec/25` through `spec/36`) and metadata logs (`meta/decision-log.md`) record incremental design decisions, open questions, and foundational runtime guarantees. These slices cover user-visible contracts, markdown delivery formats, corroboration logic, freshness windows, and open-world authority modeling.

Key topics managed in this layer include:
- **Kernel Slices (S, T, U, AB, AC, AD, AE, AG, AH)**: Refining status projection vocabularies, authority profiles, freshness verification intervals, and background/bulk route behaviors.
- **Open-World Authority Model**: Establishing that authority cannot be inferred from domain suffixes or string matching alone, but requires verification of institution type, jurisdiction, and fact-domain capability `[spec/33-superleads-open-world-authority-source-model-slice-ad.md:7-42]`.
- **Decision Logs and Open Questions**: Tracking unresolved architectural boundaries, such as unique product identification schemas, multi-destination comparisons, and expert consultation triggers `[meta/open-questions.md:1-19]()`.

For deep dives into kernel slices, state mappings, and decision records, see [Superleads Kernel Slices (25–36) and Decision Log](#8.2).

### Decision Architecture to Validator Bridge

```mermaid
graph TD
    subgraph "Meta and Spec Decision Layer"
        H[""Decision Log (meta/decision-log.md)""] --> I[""Open World Authority Model (spec/33)""]
        I --> J[""Freshness and Corroboration Slices (AC/AB)""]
    end
    subgraph "Code Entity Space"
        J --> K[""audit_product_market_analysis.py""]
        J --> L[""validate_research_graph.py""]
        K --> M[""AuthorityVerificationRecord""]
        L --> N[""FreshnessRecord""]
    end
```
Sources: `[meta/open-questions.md:1-24]()`, `[spec/33-superleads-open-world-authority-source-model-slice-ad.md:1-55]()`

---

