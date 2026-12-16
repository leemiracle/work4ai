<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · page 3 Reporting & Validation Infrastructure · fetched 2026-11-12 -->

# Reporting & Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- scripts/report-selftest.mjs
- scripts/report.mjs

</details>



This parent page covers the cross-cutting machinery of the `shuohao-skills` pipeline: the single-page report assembler (`scripts/report.mjs`), the deterministic quality gate systems, and the zero-model self-test frameworks [CHANGELOG.md:3-44](). This infrastructure ensures that all five production skills operate with verifiable consistency, clear auditing trails, and cohesive visual presentations without relying on heavy runtimes or LLM model calls for validation.

```mermaid
graph TD
    sub5[""NaturalLanguageSpace""]
    sub6[""CodeEntitySpace""]

    sub5_1[""ReportAssembler""] --> sub6_1[""scripts/report.mjs""]
    sub5_2[""MultiPaneLayout""] --> sub6_2[""PANES [scripts/report.mjs:47-103]()""]
    sub5_3[""DOMIsolationProxy""] --> sub6_3[""scopeJs [scripts/report.mjs]()""]
    sub5_4[""CSSScoping""] --> sub6_4[""scopeCss [scripts/report.mjs:151-205]()""]

    sub6_1 --> sub6_2
    sub6_1 --> sub6_3
    sub6_1 --> sub6_4

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
```
Sources: [CHANGELOG.md:3-44](), [scripts/report.mjs:47-205]()

---

## 3.1 Report Assembler (`scripts/report.mjs`)

The report assembler is a standalone Node.js utility that combines individual HTML reports from the five pipeline stages into a single unified page with a sidebar navigation system [CHANGELOG.md:5-15](). Crucially, `scripts/report.mjs` is an **assembler, not a sixth skill**: it does not import any skill code, but instead invokes individual `render --html` routines and post-processes their outputs [CHANGELOG.md:11-14]().

To prevent conflicts when merging independent HTML files, the assembler handles three primary challenges:
1. **Style Scoping**: Prevents CSS class collisions across the 57 shared class names by injecting unique prefix scopes into every CSS rule [CHANGELOG.md:18-21](), implemented via `scopeCss` [scripts/report.mjs:151-205]().
2. **Script Isolation**: Wraps global DOM queries (`document.querySelector`) inside a Proxy-based scope isolation layer (`scopeJs`), ensuring interactive elements and export buttons operate correctly within their respective panels [CHANGELOG.md:22-25]().
3. **Asset Rebasing**: Recalculates relative image paths (`images/`, `E01-01/`) to match the final output file location [CHANGELOG.md:26-27](), handled via `rebaseAssets` [scripts/report-selftest.mjs:132-154]().

For detailed CLI flags, DOM proxy script isolation mechanics, and test assertions, see [Report Assembler (scripts/report.mjs)](#3.1).

Sources: [CHANGELOG.md:3-44](), [scripts/report.mjs:1-205](), [scripts/report-selftest.mjs:1-166]()

---

## 3.2 Quality Gates & Deterministic Validation

Quality gates enforce structural and narrative constraints programmatically rather than relying on model compliance [CHANGELOG.md:192-208](). Each skill defines a deterministic rule set (ranging from 10 to 17 gates) that inspects generated JSON artifacts for semantic soundness, field completeness, and schema integrity.

Validation results and failure details are automatically logged to local `.gates.jsonl` files during `validate` and `checkup` operations, enabling historical trend tracking and rule-tuning through the `stats` subcommand [CHANGELOG.md:192-208]().

```mermaid
graph TD
    sub3[""NaturalLanguageSpace""]
    sub4[""CodeEntitySpace""]

    sub3_1[""QualityGateRunner""] --> sub4_1[""validate / checkup Commands""]
    sub3_2[""GateLogging""] --> sub4_2["".gates.jsonl [CHANGELOG.md:192-208]()""]
    sub3_3[""GateStatistics""] --> sub4_3[""summarizeGateLog [CHANGELOG.md:205-205]()""]
    sub3_4[""SelfTestSuites""] --> sub4_4[""*-selftest.mjs [scripts/report-selftest.mjs:1-16]()""]

    sub4_1 --> sub4_2
    sub4_2 --> sub4_3

    style sub3 fill:none,stroke:none
    style sub4 fill:none,stroke:none
```
Sources: [CHANGELOG.md:192-208](), [scripts/report-selftest.mjs:1-16]()

For information on gate counts per skill, logging structures, and validation philosophies, see [Quality Gates & Deterministic Validation](#3.2).

Sources: [CHANGELOG.md:192-208]()

---

## 3.3 Self-Tests & HTML Report Styling

To maintain absolute reliability without network calls or LLM overhead, every skill features a dedicated zero-model test suite (`selftest.mjs`) [CHANGELOG.md:44](). These tests execute entirely in memory using pure string and object assertions [scripts/report-selftest.mjs:1-4].

Shared styling conventions across HTML reports are governed by documentation standards (`report-style.md`), enforcing consistent typography, responsive CSS grid layouts, and multilingual support (i18n) across all generated assets [CHANGELOG.md:42]().

For execution instructions, test structure breakdowns, and layout conventions, see [Self-Tests & HTML Report Styling](#3.3).

Sources: [CHANGELOG.md:3-44](), [scripts/report-selftest.mjs:1-21]()

---

