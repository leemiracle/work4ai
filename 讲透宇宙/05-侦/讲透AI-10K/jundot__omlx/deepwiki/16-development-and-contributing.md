<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 16 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/triage.js](.github/scripts/triage.js)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/TESTING.md](docs/TESTING.md)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py)
- [omlx/patches/qwen35_gdn_prework.py](omlx/patches/qwen35_gdn_prework.py)
- [omlx/patches/qwen35_moe_routed_decode.py](omlx/patches/qwen35_moe_routed_decode.py)
- [omlx/patches/qwen35_moe_router.py](omlx/patches/qwen35_moe_router.py)
- [omlx/patches/row_exact_qmv.py](omlx/patches/row_exact_qmv.py)
- [tests/test_qwen35_fp16_decode.py](tests/test_qwen35_fp16_decode.py)
- [tests/test_qwen35_gdn_prework.py](tests/test_qwen35_gdn_prework.py)
- [tests/test_qwen35_moe_routed_decode.py](tests/test_qwen35_moe_routed_decode.py)
- [tests/test_qwen35_moe_router.py](tests/test_qwen35_moe_router.py)
- [tests/test_qwen35_moe_verify_window.py](tests/test_qwen35_moe_verify_window.py)
- [tests/test_qwen4_attn_fused.py](tests/test_qwen4_attn_fused.py)
- [tests/test_qwen4_verify_attention_rows.py](tests/test_qwen4_verify_attention_rows.py)
- [tests/test_row_exact_qmv.py](tests/test_row_exact_qmv.py)

</details>



This page provides a high-level overview of the `omlx` development and contribution workflow, covering repository layout, developer setup, testing organization, and CI/CD pipelines. As a parent page, it introduces core concepts and links to detailed child pages for execution specifics.

## Repository Layout and Contribution Workflow

The development workflow starts with a local fork and clone of the repository. Setting up a development environment involves installing dependencies and building native custom Metal kernels [docs/CONTRIBUTING.md:11-25](). Contributors must keep changes focused, provide regression tests for bug fixes, adhere to the existing code style, and follow the pull request lifecycle [docs/CONTRIBUTING.md:26-90]().

```mermaid
graph TD
    ForkRepo["Fork and Clone omlx"] --> DevSetup["make dev target"]
    DevSetup --> NativeKernels["Build Custom Metal Kernels omlx/custom_kernels"]
    NativeKernels --> FeatureBranch["Create Branch fix/describe-the-change"]
    FeatureBranch --> SubmitPR["Submit PR and Run CI"]
```
Sources: `docs/CONTRIBUTING.md:11-91]()`

---

## 16.1 Testing Strategy

The test suite spans hundreds of files in `tests/`, covering unit tests, integration paths, web UI tests [apps/omlx-web/tests/](), macOS Python tests [apps/omlx-mac/Tests/python/](), and specialized kernel parity checks like Qwen3.5 GDN prework verification [tests/test_qwen35_gdn_prework.py:1-48]() and MoE router validation [tests/test_qwen35_moe_router.py:1-44](). For detailed guidance on running specific subsets, fixtures, and timing configurations, see [Testing Strategy](#16.1) and `docs/TESTING.md` [docs/TESTING.md:1-78]().

```mermaid
graph TD
    PytestRun["pytest execution"] --> ServerTests["Server Tests tests/"]
    PytestRun --> WebUITests["Web UI Tests apps/omlx-web/tests/"]
    PytestRun --> MacTests["macOS Tests apps/omlx-mac/Tests/python/"]
    ServerTests --> KernelParity["Kernel Parity tests/test_qwen35_gdn_prework.py"]
```
Sources: `docs/TESTING.md:1-78()`, `tests/test_qwen35_gdn_prework.py:1-48]()`

---

## 16.2 CI/CD and Release Automation

Automated pipelines handle continuous integration, wheel building, formula updates, issue triage, and stale issue management via GitHub Actions workflows and scripts [docs/CONTRIBUTING.md:80-90](). Issue and pull request templates enforce structured reporting for bug tracking and review [docs/CONTRIBUTING.md:5-10](). For comprehensive documentation on workflow definitions and helper scripts, see [CI/CD and Release Automation](#16.2).

```mermaid
graph TD
    EventTrigger["GitHub Event Push/PR/Schedule"] --> WorkflowCI["CI Validation ci.yml"]
    EventTrigger --> TriageWorkflow["Triage Automation triage.yml"]
    EventTrigger --> StaleWorkflow["Stale Cleanup stale.yml"]
    IssueCreation["New Issue / PR"] --> Templates["Templates bug_report.yml"]
```
Sources: `.github/workflows/triage.yml()`, `.github/workflows/stale.yml()`, `.github/ISSUE_TEMPLATE/bug_report.yml()`

---

