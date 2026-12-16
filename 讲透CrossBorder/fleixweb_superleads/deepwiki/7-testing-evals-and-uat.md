<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 7 Testing, Evals and UAT · fetched 2026-11-17 -->

# Testing, Evals and UAT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)
- [scripts/measure_superleads_uat.py](scripts/measure_superleads_uat.py)
- [tests/test_superleads_uat_measurement.py](tests/test_superleads_uat_measurement.py)

</details>



The Superleads quality system guarantees deterministic behavior, strict boundary enforcement, and verifiable deliveries across all three research routes through a three-tiered architecture: unit tests guarding core scripts, evaluation suites validating routes, markdown outputs, and plugin distributions, and a structured UAT measurement ledger for real-world business runs. 

For full technical specifications on specific testing domains, refer to the following child pages:
- For eval runners, fixture inheritance, and test suites, see [Eval Harness and Suites](#7.1).
- For unit test modules and regression targets, see [Unit Test Suite](#7.2).
- For real-business UAT input prechecks and measurement ledgers, see [UAT: Input Precheck and Measurement](#7.3).

```mermaid
graph TD
    sub5["Natural Language Space"]
    NL1["\"Run all evaluation suites to verify release readiness\""]
    NL2["\"Precheck UAT structured input notes before compilation\""]
    NL3["\"Measure execution time and gate success for UAT\""]

    sub6["Code Entity Space"]
    CE1["evals/run_evals.py"]
    CE2["scripts/precheck_superleads_uat_input.py"]
    CE3["scripts/measure_superleads_uat.py"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
*Sources: [evals/run_evals.py:1-157](), [scripts/measure_superleads_uat.py:1-186]()*

---

## 7.1 Eval Harness and Suites

The automated evaluation framework is orchestrated by `evals/run_evals.py`, supporting execution modes such as `default`, `deep`, and `all` [evals/run_evals.py:39-40](). It coordinates specialized sub-runners that target markdown delivery (`evals/run_superleads_markdown_delivery_evals.py`), plugin distribution integrity (`evals/run_superleads_plugin_distribution_evals.py`), route classification, and product market source compilation. Test fixtures leverage JSON inheritance and JSON Patch operations to maintain clean baseline definitions across safety and boundary regression families [evals/run_evals.py:127-142]().

For detailed coverage of test suites, fixture formats, and runner flags, see [Eval Harness and Suites](#7.1).

*Sources: [evals/run_evals.py:1-40](), [evals/run_evals.py:127-142]()*

---

## 7.2 Unit Test Suite

The unit test suite under `tests/` guards low-level runtime modules, ensuring that capability preflights, execution states, task modes, public enrichment filters, and schema validations execute reliably without regressions. Key modules include product market evidence compiler verification (`tests/test_product_market_evidence_compiler.py`) and UAT measurement validation (`tests/test_superleads_uat_measurement.py`) [evals/run_evals.py:30-31]().

For detailed analysis of what each unit test module verifies, see [Unit Test Suite](#7.2).

*Sources: [evals/run_evals.py:30-31]()*, [tests/test_superleads_uat_measurement.py:1-173]()

---

## 7.3 UAT: Input Precheck and Measurement

Real-business User Acceptance Testing (UAT) is governed by read-only structural prechecks (`scripts/precheck_superleads_uat_input.py`) and an immutable measurement ledger (`scripts/measure_superleads_uat.py`) [HANDOFF.md:36-48](). The measurer records strict Git snapshots, active work versus wall-clock elapsed time, gate outcomes, failure classes, and claimed-path attestation [HANDOFF.md:46-48]().

```mermaid
graph TD
    sub3["UAT and Validation Workflow"]
    P1["scripts/precheck_superleads_uat_input.py"] --> M1["scripts/measure_superleads_uat.py"]
    M1 --> S1["init"]
    S1 --> S2["active-start"]
    S2 --> S3["record-gate"]
    S3 --> S4["finalize"]
    S4 --> OUT["uat_metrics.json"]
```
*Sources: [scripts/measure_superleads_uat.py:1-186](), [HANDOFF.md:36-48]()*

For detailed documentation on executing UAT runs, ledger validation, and common commands, see [UAT: Input Precheck and Measurement](#7.3).

*Sources: [scripts/measure_superleads_uat.py:1-186](), [HANDOFF.md:36-48]()*

---

