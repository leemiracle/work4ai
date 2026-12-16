<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 7 Testing, CI & Contributing · fetched 2026-11-19 -->

# Testing, CI & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/provider-refresh-oct23/SKILL.md](.agents/skills/provider-refresh-oct23/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/provider-refresh-2026-10-23.md](docs/provider-refresh-2026-10-23.md)
- [tests/contracts/test_phase3_contracts.py](tests/contracts/test_phase3_contracts.py)
- [tests/tools/test_google_imagen_gemini_backend.py](tests/tools/test_google_imagen_gemini_backend.py)
- [tests/tools/test_google_imagen_multi_output.py](tests/tools/test_google_imagen_multi_output.py)
- [tests/tools/test_google_vertex_backends.py](tests/tools/test_google_vertex_backends.py)
- [tools/google_credentials.py](tools/google_credentials.py)
- [tools/graphics/google_imagen.py](tools/graphics/google_imagen.py)
- [tools/video/kling_video.py](tools/video/kling_video.py)
- [tools/video/minimax_video.py](tools/video/minimax_video.py)
- [tools/video/veo_video.py](tools/video/veo_video.py)

</details>



This page provides a high-level overview of the test suites, continuous integration (CI) pipelines, and contribution workflows that maintain software quality and reliability across OpenMontage components, provider integrations, and execution runtimes. 

As a parent page, it introduces the core testing paradigms and development workflows while deferring granular implementation details to its designated child pages:
- [Contract & Tool Test Suites](#7.1)
- [CI, Scripts & Review Process](#7.2)

---

## Testing Architecture Overview

OpenMontage tests span multiple tiers, ranging from lightweight unit tests and isolated tool contract verifications to end-to-end replay simulations. Contract test suites such as `tests/contracts/test_phase3_contracts.py` validate instruction-driven architectures, tool tiers (`ToolTier.GENERATE`), and pipeline manifests [tests/contracts/test_phase3_contracts.py:1-5](). Provider-specific tools (such as `GoogleImagen` in `tools/graphics/google_imagen.py` or `VeoVideo` in `tools/video/veo_video.py`) undergo strict input/output, credential resolution, and multi-output regression verifications [tests/tools/test_google_imagen_multi_output.py:1-12]().

```mermaid
graph TD
    A["Test Runner"] --> B["Contract Suites <br/> tests/contracts/test_phase3_contracts.py"]
    A --> C["Tool Unit Tests <br/> tests/tools/test_google_imagen_multi_output.py"]
    A --> D["Credential & Auth Mocks <br/> tools/google_credentials.py"]
    
    B --> E["Pipeline & Stage Validation"]
    C --> F["Provider Multi-Output Check"]
    D --> G["OAuth & Service Account Checks"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style E fill:none,stroke:#333,stroke-width:1px
    style F fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
```
*Sources: `tests/contracts/test_phase3_contracts.py`, `tests/tools/test_google_imagen_multi_output.py`, `tools/google_credentials.py`*

---

## 7.1 Contract & Tool Test Suites

The contract and tool test harness ensures that individual provider adapters, asset generators, and pipeline stage loaders adhere strictly to defined interfaces. Phase contracts enforce schema compliance, valid error handling on network timeouts, and precise output payload counts (e.g., verifying that multi-image generations via `GoogleImagen` correctly write all requested files to disk) [tests/tools/test_google_imagen_multi_output.py:67-86](). Network guard fixtures and mock clients simulate third-party API responses without incurring live infrastructure charges.

For comprehensive details on phase contracts, conftest fixtures, and replay harnesses, see [Contract & Tool Test Suites](#7.1).

*Sources: `tests/contracts/test_phase3_contracts.py`, `tests/tools/test_google_imagen_multi_output.py`, `tools/graphics/google_imagen.py`*

---

## 7.2 CI, Scripts & Review Process

Continuous integration workflows and contribution scripts automate code validation, linting, and test execution prior to merge. Developers and agents utilize standardized issue templates (`.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`) and pull request guidelines (`.github/PULL_REQUEST_TEMPLATE.md`) to maintain clear scope and traceability [.github/PULL_REQUEST_TEMPLATE.md:1-30]() [.github/ISSUE_TEMPLATE/bug_report.yml:1-10](). Makefile targets and maintenance scripts coordinate provider contract updates and local developer environments.

```mermaid
graph TD
    H["Contributor PR"] --> I["Pull Request Template <br/> .github/PULL_REQUEST_TEMPLATE.md"]
    I --> J["GitHub Actions CI Workflow"]
    J --> K["Contract Tests <br/> tests/contracts/test_phase3_contracts.py"]
    J --> L["Tool Regressions <br/> tests/tools/test_google_imagen_multi_output.py"]
    
    style H fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:1px
    style J fill:none,stroke:#333,stroke-width:1px
    style K fill:none,stroke:#333,stroke-width:1px
    style L fill:none,stroke:#333,stroke-width:1px
```
*Sources: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `tests/contracts/test_phase3_contracts.py`*

For complete documentation on workflow definitions, review processes, and provider refresh scripts, see [CI, Scripts & Review Process](#7.2).

*Sources: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`*

---

