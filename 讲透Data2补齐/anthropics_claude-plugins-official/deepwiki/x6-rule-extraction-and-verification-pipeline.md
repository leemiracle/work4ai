<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page Rule Extraction and Verification Pipeline · fetched 2026-11-22 -->

# Rule Extraction and Verification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-modernization/assets/report-template.html](plugins/code-modernization/assets/report-template.html)
- [plugins/code-modernization/commands/modernize-verify.md](plugins/code-modernization/commands/modernize-verify.md)
- [plugins/code-modernization/hooks/reader/verification.ts](plugins/code-modernization/hooks/reader/verification.ts)
- [plugins/code-modernization/scripts/baseline_diff.py](plugins/code-modernization/scripts/baseline_diff.py)
- [plugins/code-modernization/scripts/build_report.py](plugins/code-modernization/scripts/build_report.py)
- [plugins/code-modernization/scripts/compare.py](plugins/code-modernization/scripts/compare.py)
- [plugins/code-modernization/scripts/proof_pack.py](plugins/code-modernization/scripts/proof_pack.py)
- [plugins/code-modernization/scripts/render_rules.py](plugins/code-modernization/scripts/render_rules.py)
- [plugins/code-modernization/scripts/tests/test_compare_tolerance.py](plugins/code-modernization/scripts/tests/test_compare_tolerance.py)
- [plugins/code-modernization/scripts/tests/test_proof_rules_run.py](plugins/code-modernization/scripts/tests/test_proof_rules_run.py)
- [plugins/code-modernization/scripts/tests/test_proof_tools.py](plugins/code-modernization/scripts/tests/test_proof_tools.py)
- [plugins/code-modernization/scripts/tests/test_report_next.py](plugins/code-modernization/scripts/tests/test_report_next.py)
- [plugins/code-modernization/scripts/tests/test_report_tools.py](plugins/code-modernization/scripts/tests/test_report_tools.py)
- [plugins/code-modernization/scripts/tests/test_rules_tools.py](plugins/code-modernization/scripts/tests/test_rules_tools.py)
- [plugins/code-modernization/scripts/trace_rules.py](plugins/code-modernization/scripts/trace_rules.py)
- [plugins/code-modernization/scripts/uplift_checks.py](plugins/code-modernization/scripts/uplift_checks.py)
- [plugins/code-modernization/tests/verification.test.ts](plugins/code-modernization/tests/verification.test.ts)

</details>



## Purpose and Scope

This page describes the `code-modernization` pipeline that turns legacy-system behavior into business-rule documentation, compares legacy and modernized outputs, evaluates verification evidence, and builds a self-contained HTML report. The pipeline separates generated artifacts and test evidence from computed verdicts: `compare.py` performs deterministic output comparison, while `proof_pack.py` computes module verdicts from evidence files. [plugins/code-modernization/scripts/compare.py:1-43](), [plugins/code-modernization/scripts/proof_pack.py:1-49](), [plugins/code-modernization/scripts/build_report.py:1-15]()

Sources: [plugins/code-modernization/scripts/compare.py:1-43](), [plugins/code-modernization/scripts/proof_pack.py:1-49](), [plugins/code-modernization/scripts/build_report.py:1-15]()

---

## 1. Business-Rule Mining & Sharding Pipeline

Rule extraction produces `BUSINESS_RULES.md` and `DATA_OBJECTS.md` from workflow results saved in `analysis/<system>/rules_result.json`. Before mining, `make_shards.py` prepares source-file shards; the extraction workflow uses those shards, or whole-system lenses when modules are not supplied, to identify candidate rules and verify citations. [plugins/code-modernization/scripts/render_rules.py:2-12](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:29-72](), [plugins/code-modernization/workflows/extract-rules.js:7-64]()

Sources: [plugins/code-modernization/scripts/render_rules.py:2-12](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:29-72](), [plugins/code-modernization/workflows/extract-rules.js:7-64]()

### Sharding Architecture

`make_shards.py` writes `analysis/<system>/extract-rules.modules.json`. Tests show it can construct shards by directory tree or use `analysis/<system>/topology.json`; it can merge small modules and split larger ones into numbered shards. Its output file paths are relative to the legacy source tree. [plugins/code-modernization/scripts/tests/test_rules_tools.py:30-46](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:58-71]()

The tested behavior excludes vendored code and test files from tree-based shards, follows a symlinked source while keeping shard paths relative to that source, and refuses source paths that escape the source directory or point to excessively broad locations. [plugins/code-modernization/scripts/tests/test_rules_tools.py:30-46](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:48-56](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:73-103]()

Sources: [plugins/code-modernization/scripts/tests/test_rules_tools.py:30-46](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:48-56](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:58-71](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:73-103]()

### Workflow Orchestration (`extract-rules.js`)

The `modernize-extract-rules-mine` workflow has two modes. With `modules` supplied, it processes module shards in ordered batches, with a default batch size of 8 and a maximum of 16. Without modules, it runs whole-system lenses for calculations, validations, and lifecycle behavior; the workflow repeats rounds until the stopping condition is met. [plugins/code-modernization/workflows/extract-rules.js:21-38]()

The workflow combines extraction and citation review. The command documentation describes the extraction workflow and its review steps; the workflow implementation contains the module/lens branching and batch processing. [plugins/code-modernization/commands/modernize-extract-rules.md:22-102](), [plugins/code-modernization/workflows/extract-rules.js:21-64]()

Sources: [plugins/code-modernization/commands/modernize-extract-rules.md:22-102](), [plugins/code-modernization/workflows/extract-rules.js:21-64]()

#### Business-Rule Extraction: Natural Language to Code Entities

The diagram connects the business concepts used by extraction—such as calculations and validations—to the concrete workflow, shard manifest, and output artifact names. The system’s rule categories and the `RULE-NNN` card format are defined by `render_rules.py`. [plugins/code-modernization/scripts/render_rules.py:18-20](), [plugins/code-modernization/scripts/render_rules.py:55-81](), [plugins/code-modernization/workflows/extract-rules.js:21-64]()

**Diagram: Business-rule concepts mapped to extraction artifacts**

```mermaid
flowchart LR
    NL["Natural language: calculations, validations, lifecycle, policy"] --> Lenses["extract-rules.js: lens extractors"]
    NL --> Modules["System modules"]
    Modules --> Shards["make_shards.py"]
    Shards --> Manifest["analysis/<system>/extract-rules.modules.json"]
    Manifest --> Workflow["modernize-extract-rules-mine"]
    Workflow --> Result["analysis/<system>/rules_result.json"]
    Result --> Renderer["render_rules.py"]
    Renderer --> Cards["BUSINESS_RULES.md: RULE-001, RULE-002"]
    Renderer --> Objects["DATA_OBJECTS.md"]
```

Sources: [plugins/code-modernization/scripts/render_rules.py:2-12](), [plugins/code-modernization/scripts/render_rules.py:18-20](), [plugins/code-modernization/scripts/render_rules.py:55-81](), [plugins/code-modernization/scripts/tests/test_rules_tools.py:30-46](), [plugins/code-modernization/workflows/extract-rules.js:21-64]()

### Rule Rendering (`render_rules.py`)

`render_rules.py` reads the workflow result from `analysis/<system>/rules_result.json` by default and writes `BUSINESS_RULES.md` and `DATA_OBJECTS.md` under `analysis/<system>/`. It also accepts `--workspace` and `--result` arguments; missing or unreadable input produces an error rather than a rendered result. [plugins/code-modernization/scripts/render_rules.py:2-12](), [plugins/code-modernization/scripts/render_rules.py:84-104]()

The renderer sorts `confirmedRules` by category—`Calculation`, `Validation`, `Lifecycle`, `Policy`—then priority—`P0`, `P1`, `P2`—then source, before assigning sequential IDs such as `RULE-001`. Each card includes the category, priority, source citation, plain-English description, Given/When/Then specification, confidence, and optional parameters, edge cases, suspected defect, and SME question. [plugins/code-modernization/scripts/render_rules.py:18-20](), [plugins/code-modernization/scripts/render_rules.py:55-81](), [plugins/code-modernization/scripts/render_rules.py:106-112]()

To keep extracted source text from altering Markdown structure, `one_line` collapses whitespace and replaces characters that would interfere with table cells or inline code; `block` escapes lines that begin like headings or fences. `split_citation` isolates the first `path:line[-line]` citation from any additional citation text. [plugins/code-modernization/scripts/render_rules.py:22-52]()

The generated document includes a summary and rule index, groups detailed cards by category, and lists rules requiring SME confirmation when their confidence is not `High`. It also reports rejected candidates and can include flags for instruction-shaped content found in the source. [plugins/code-modernization/scripts/render_rules.py:113-144]()

Sources: [plugins/code-modernization/scripts/render_rules.py:2-12](), [plugins/code-modernization/scripts/render_rules.py:18-20](), [plugins/code-modernization/scripts/render_rules.py:22-52](), [plugins/code-modernization/scripts/render_rules.py:55-81](), [plugins/code-modernization/scripts/render_rules.py:84-144]()

---

## 2. Verification, Tracing, and Proof Packs

Verification combines clean test runs, rule-to-test tracing, equivalence comparisons, fresh-input checks, canary runs, and source-integrity checks. `proof_pack.py` reads the associated evidence and computes module verdicts using fixed rules; its documentation states that the verdict is not based on a model’s opinion. [plugins/code-modernization/commands/modernize-verify.md:7-15](), [plugins/code-modernization/scripts/proof_pack.py:1-49]()

Sources: [plugins/code-modernization/commands/modernize-verify.md:7-15](), [plugins/code-modernization/scripts/proof_pack.py:1-49]()

### Verification Workflow (`modernize-verify.md`)

The verification command directs the operator to rerun tests from a clean state, retain machine-readable test results where possible, and record raw logs. It also requires a deliberate canary break and a rerun of equivalence cases where those cases exist. [plugins/code-modernization/commands/modernize-verify.md:34-50](), [plugins/code-modernization/commands/modernize-verify.md:67-75]()

The command describes per-module verdicts of `PROVEN`, `PARTLY PROVEN`, and `NOT PROVEN`. It instructs the operator to run the proof pack against current evidence rather than rely on prior run results or manually entered counts. [plugins/code-modernization/commands/modernize-verify.md:7-13](), [plugins/code-modernization/commands/modernize-verify.md:36-45]()

**Diagram: Verification evidence flow**

```mermaid
flowchart LR
    Command["modernize-verify.md"] --> Tests["Fresh test run: JUnit XML or raw log"]
    Command --> Canary["Canary run: result file or raw log"]
    Command --> Trace["trace_rules.py"]
    Command --> Cases["cases.json and fresh-cases.json"]
    Cases --> Compare["compare.py"]
    Tests --> Pack["proof_pack.py"]
    Canary --> Pack
    Trace --> Pack
    Compare --> Pack
    Pack --> Json["VERIFICATION.json"]
    Pack --> Markdown["VERIFICATION.md"]
```

Sources: [plugins/code-modernization/commands/modernize-verify.md:7-13](), [plugins/code-modernization/commands/modernize-verify.md:34-50](), [plugins/code-modernization/commands/modernize-verify.md:67-75](), [plugins/code-modernization/scripts/trace_rules.py:2-40](), [plugins/code-modernization/scripts/compare.py:1-43](), [plugins/code-modernization/scripts/proof_pack.py:1-49]()

### Rule Tracing (`trace_rules.py`)

`trace_rules.py` reads rule cards from `BUSINESS_RULES.md` and scans the built code trees for rule identifiers. It scans rewrite, uplift, and reimagine tracks and distinguishes test code from main code; it excludes common build-output directories. [plugins/code-modernization/scripts/trace_rules.py:2-10](), [plugins/code-modernization/scripts/trace_rules.py:50-64]()

For each rule, the tool distinguishes evidence levels: `tested`, `named, not run`, `code only`, `claimed only`, and `none`. A rule is `tested` only when per-test execution evidence confirms a passing test that names the rule, either through the test or class name in result data or through a test-file mention backed by passing test evidence. A mention in source code or notes alone does not establish that a test ran. [plugins/code-modernization/scripts/trace_rules.py:12-24]()

The tool recognizes several rule-ID spellings and shorthands, and marks mentions near skip or pending markers as not-run evidence. It treats documentation files as non-code and does not follow symbolic links. [plugins/code-modernization/scripts/trace_rules.py:25-37]()

Sources: [plugins/code-modernization/scripts/trace_rules.py:2-10](), [plugins/code-modernization/scripts/trace_rules.py:12-37](), [plugins/code-modernization/scripts/trace_rules.py:50-64]()

### Proof Packs and Verification Verdicts (`proof_pack.py`)

`proof_pack.py` writes `analysis/<system>/VERIFICATION.md` for people and `VERIFICATION.json` for the report. It evaluates evidence with fixed rules and records the rules in the output. [plugins/code-modernization/scripts/proof_pack.py:1-8]()

| Verdict | Condition |
| :--- | :--- |
| **PROVEN** | All required checks pass: six general checks, plus three uplift-specific checks for uplift tracks. |
| **NOT PROVEN** | At least one check fails, such as no tests executing, a failed test, a missing or differing equivalence case, a baseline regression, or a canary that does not reveal the deliberate break. |
| **PARTLY PROVEN** | No check fails, but one or more checks cannot be passed; the gaps are listed. |

[plugins/code-modernization/scripts/proof_pack.py:10-13](), [plugins/code-modernization/scripts/proof_pack.py:15-38](), [plugins/code-modernization/scripts/proof_pack.py:67-71]()

The six general checks cover test execution, rule tracing, same behavior, fresh inputs, canary sensitivity, and an untouched legacy source tree. Uplift tracks add checks for measured baseline results, retained tests, and covered deltas. Evidence is read from the analysis and modernization artifacts; the proof-pack documentation states that files are treated as untrusted text, links out of the workspace are refused, and sizes are capped. [plugins/code-modernization/scripts/proof_pack.py:15-49](), [plugins/code-modernization/scripts/proof_pack.py:67-71]()

Open questions, unticked criteria, and human sign-off do not change the computed verdict. A built folder containing only test code and its build files is classified as test tooling and excluded from module verdicts. [plugins/code-modernization/scripts/proof_pack.py:40-49]()

**Diagram: Rule concepts mapped to code and test evidence**

```mermaid
flowchart LR
    BusinessRule["Natural language: business rule and expected behavior"] --> Card["BUSINESS_RULES.md: RULE-NNN"]
    Card --> Trace["trace_rules.py"]
    Trace --> Main["modernized/<system>: main-code mentions"]
    Trace --> Test["modernized/<system>: test-file mentions"]
    Test --> Results["JUnit or TRX per-test results"]
    Results --> Evidence["Passing test or class names rule"]
    Main --> Status["tested, named-not-run, code-only, claimed-only, none"]
    Evidence --> Status
    Status --> Pack["proof_pack.py: Rules traced check"]
```

Sources: [plugins/code-modernization/scripts/trace_rules.py:2-24](), [plugins/code-modernization/scripts/trace_rules.py:25-37](), [plugins/code-modernization/scripts/proof_pack.py:20-26](), [plugins/code-modernization/scripts/proof_pack.py:67-77]()

---

## 3. Equivalence Checking Engine

`compare.py` determines whether a new system produces the same outputs as the legacy system by comparing output bytes; its documented verdict is not a model judgment. Case paths are relative to the cases file’s directory and are restricted to that directory unless `--allow-outside` is provided. [plugins/code-modernization/scripts/compare.py:1-24]()

### Cases, Masks, and Tolerances

A case identifies legacy and new output files and can declare byte-range or regular-expression masks. Masked spans on both sides are replaced with a fixed marker. A missing, unreadable, or disallowed path is a `missing` case, not a pass. [plugins/code-modernization/scripts/compare.py:11-24](), [plugins/code-modernization/scripts/compare.py:57-94]()

A case may specify `approvedDifference` with a reason; a top-level `approvedInputs` mapping can approve differences for cases sharing an input label. Approved differences remain listed as differences in the result. [plugins/code-modernization/scripts/compare.py:26-28]()

A tolerance can be specified per case or at the top level. Numeric tolerance applies only to decimal-point or exponent-form numbers; other bytes and integers must match exactly. The script uses exact decimal arithmetic, treats dotted runs such as versions and IP addresses as identifiers rather than numbers, and refuses relative tolerances above 1% or absolute tolerances above `1e-6`. [plugins/code-modernization/scripts/compare.py:30-40](), [plugins/code-modernization/scripts/compare.py:57-64](), [plugins/code-modernization/scripts/compare.py:97-117](), [plugins/code-modernization/scripts/compare.py:119-146]()

The tolerance tests exercise exact-text behavior, exponent forms, dotted identifiers, the required reason for a tolerance, the upper bounds, and the self-check. [plugins/code-modernization/scripts/tests/test_compare_tolerance.py:39-49](), [plugins/code-modernization/scripts/tests/test_compare_tolerance.py:63-79](), [plugins/code-modernization/scripts/tests/test_compare_tolerance.py:87-117]()

**Diagram: Deterministic comparison path**

```mermaid
flowchart LR
    Inputs["cases.json: legacy and new output paths"] --> Compare["compare.py"]
    Compare --> Read["Read and validate case files"]
    Read --> Masks["parse_masks: byte ranges and regex"]
    Masks --> Masked["Masked output bytes"]
    Masked --> Tolerance{"Tolerance declared?"}
    Tolerance -->|"No"| Bytes["Byte comparison"]
    Tolerance -->|"Yes"| Numbers["split_numbers and within_tolerance"]
    Numbers --> Decimal["Exact decimal comparison"]
    Bytes --> CaseVerdict["same, differs, or missing"]
    Decimal --> CaseVerdict
    CaseVerdict --> Output["EQUIVALENCE.json"]
```

Sources: [plugins/code-modernization/scripts/compare.py:1-24](), [plugins/code-modernization/scripts/compare.py:57-64](), [plugins/code-modernization/scripts/compare.py:74-117](), [plugins/code-modernization/scripts/compare.py:119-146]()

### Equivalence Result and Exit Status

`compare.py` writes `EQUIVALENCE.json` by default next to the cases file. Its documented success exit status requires at least one executed case, no missing or differing cases other than allowed approved differences, a passing self-check, and some non-empty compared output; otherwise it returns a nonzero status. [plugins/code-modernization/scripts/compare.py:41-43]()

The proof pack judges the case files again rather than relying on a previously generated `EQUIVALENCE.json`; the verification command describes running `compare.py` to produce the report-facing result. [plugins/code-modernization/scripts/proof_pack.py:27-30](), [plugins/code-modernization/commands/modernize-verify.md:67-75]()

Sources: [plugins/code-modernization/scripts/compare.py:41-43](), [plugins/code-modernization/scripts/proof_pack.py:27-30](), [plugins/code-modernization/commands/modernize-verify.md:67-75]()

---

## 4. HTML Report Generation and Secure Rendering

`build_report.py` builds a self-contained HTML report from artifacts under `analysis/<system>/` and `modernized/`, writing `analysis/<system>/REPORT.html` by default. Its documented inputs are optional; missing or malformed artifacts are reported in the page rather than treated as a build failure. [plugins/code-modernization/scripts/build_report.py:1-15]()

The report includes sections for overview, assessment, diagrams, business rules, brief, security, delta catalog and baseline, specification and architecture, build notes, proof, and equivalence. The script also defines the document inputs associated with several of those sections. [plugins/code-modernization/scripts/build_report.py:33-42]()

Sources: [plugins/code-modernization/scripts/build_report.py:1-15](), [plugins/code-modernization/scripts/build_report.py:33-42]()

### Security and Defensive Design

The report builder treats workspace artifacts as untrusted. Its documented design passes text as escaped JSON in `application/json` script blocks, constructs DOM content with `textContent`, and uses a Content Security Policy that restricts scripts and blocks external requests. [plugins/code-modernization/scripts/build_report.py:11-15]()

The `Source` reader refuses files whose names contain `.local.` or begin with `secrets`, and refuses non-regular files or paths that resolve outside the workspace. It also applies per-file, total-content, and line-length caps, normalizes line endings, and replaces control characters. [plugins/code-modernization/scripts/build_report.py:29-31](), [plugins/code-modernization/scripts/build_report.py:59-104]()

The HTML template includes a CSP meta element whose content is supplied by the builder. [plugins/code-modernization/assets/report-template.html:1-9]()

Sources: [plugins/code-modernization/scripts/build_report.py:11-15](), [plugins/code-modernization/scripts/build_report.py:29-31](), [plugins/code-modernization/scripts/build_report.py:59-104](), [plugins/code-modernization/assets/report-template.html:1-9]()

### Artifact-to-Report Flow

The report builder reads workspace artifacts through `Source`, parses or extracts report data, and combines it with `report-template.html` to produce a single HTML artifact. [plugins/code-modernization/scripts/build_report.py:1-15](), [plugins/code-modernization/scripts/build_report.py:59-116](), [plugins/code-modernization/assets/report-template.html:1-9]()

**Diagram: Report generation from modernization artifacts**

```mermaid
flowchart LR
    Artifacts["analysis/<system> and modernized/<system>"] --> Builder["build_report.py"]
    Builder --> Source["Source.read and Source.json"]
    Source --> Sections["Report sections: rules, proof, equivalence, assessment"]
    Sections --> Template["assets/report-template.html"]
    Template --> Report["analysis/<system>/REPORT.html"]
```

Sources: [plugins/code-modernization/scripts/build_report.py:1-15](), [plugins/code-modernization/scripts/build_report.py:33-42](), [plugins/code-modernization/scripts/build_report.py:59-116](), [plugins/code-modernization/assets/report-template.html:1-9]()

---

