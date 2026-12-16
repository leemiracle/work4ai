<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 10 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/review/SKILL.md](.agents/skills/review/SKILL.md)
- [.agents/skills/skill-router.json](.agents/skills/skill-router.json)
- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check_skill_routes.py](.github/scripts/check_skill_routes.py)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [docs/concepts/architecture.md](docs/concepts/architecture.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/integrations/apify.md](docs/integrations/apify.md)
- [docs/reference/docling_document.md](docs/reference/docling_document.md)
- [docs/v2.md](docs/v2.md)
- [tests/test_api_vlm_engine.py](tests/test_api_vlm_engine.py)
- [tests/test_check_skill_routes.py](tests/test_check_skill_routes.py)
- [tests/test_e2e_ocr_conversion.py](tests/test_e2e_ocr_conversion.py)
- [tests/test_verify_utils.py](tests/test_verify_utils.py)
- [tests/verify_utils.py](tests/verify_utils.py)

</details>



This page provides a high-level guide for developers contributing to Docling. It covers the development environment setup, testing framework, ground truth data system, and continuous integration/continuous deployment (CI/CD) workflow. Detailed technical specifics are provided in the linked child pages.

---

## Development Environment Setup

Docling uses [uv](https://docs.astral.sh/uv/) as the primary package and project manager to ensure consistent environments and dependencies [AGENTS.md:46-51](). Setup typically includes:

```bash
# Clone repository and install all dependencies with extras
uv sync --frozen --group dev --all-extras --no-group docs --no-group examples

# Install pre-commit hooks and code quality enforcement
uv run prek install
```

The project enforces coding standards with **Ruff** for linting and formatting [ât .pre-commit-config.yaml:27-37](), **Tach** for module boundary checking [ât .pre-commit-config.yaml:51-56](), and **ty** for type checking [ât .pre-commit-config.yaml:46-50](), integrated with pre-commit hooks.

**Sources:** [`AGENTS.md:46-51`](), [`.pre-commit-config.yaml:27-56`](), [`Makefile:6-10`]()

---

## Testing Framework Architecture

Docling’s testing framework validates document conversion results across many input formats by comparing outputs against curated ground truth reference data [tests/test_e2e_ocr_conversion.py:123-130](). The framework supports both strict and fuzzy matching strategies to accommodate differences inherent in OCR and layout extraction outputs [tests/verify_utils.py:32-35]().

The test suite is managed with `pytest` [Makefile:59-60](), covering end-to-end conversions, ML models, and backend-specific exports [tests/test_e2e_ocr_conversion.py:31](). Pytest markers (e.g., `ml_ocr`) allow selective execution of resource-heavy tests [tests/test_e2e_ocr_conversion.py:31]().

### Conversion and Verification Flow Diagram

```mermaid
graph TB
    subgraph "TestInputs"
        inputData["tests/data/"] --> ocrTest["tests/test_e2e_ocr_conversion.py"]
        docData["tests/data/docx/"] --> wordTest["tests/test_backend_msword.py"]
    end

    subgraph "DocumentConversion"
        converter["DocumentConverter.convert()"] --> result["ConversionResult"]
    end

    subgraph "VerificationLogic"
        verifyV2["verify_conversion_result_v2()"] --> verifyDoc["verify_document()"]
        verifyDoc --> verifyText["verify_text()"]
        verifyText --> lev["levenshtein()"]
    end

    subgraph "GroundTruthStorage"
        jsonGt["*.json (DoclingDocument)"]
        mdGt["*.md, *.itxt"]
    end

    ocrTest --> converter
    result --> verifyV2
    jsonGt -.-> verifyDoc
    mdGt -.-> verifyV2
```

**Sources:** [`tests/test_e2e_ocr_conversion.py:31-131`](), [`tests/verify_utils.py:28-152`]()

---

## Verification Framework Overview

The verification framework ensures that Docling’s output matches expected results with high fidelity [tests/verify_utils.py:28-197](). Key components in [`tests/verify_utils.py`]():

| Name | Location | Description |
| :--- | :--- | :--- |
| `verify_conversion_result_v2` | [`tests/verify_utils.py:28`] | Entry point function to validate full conversion results against ground truth. |
| `verify_text` | [`tests/verify_utils.py:137`] | Compares text with optional fuzzy Levenshtein distance matching. |
| `levenshtein` | [`tests/verify_utils.py:113`] | Computes edit distance for fuzzy text matching. |
| `verify_table_v2` | [`tests/verify_utils.py:172`] | Validates table structures and cell contents. |
| `_assert_bbox_close` | [`tests/verify_utils.py:62`] | Checks bounding box coordinate closeness with tolerance. |

Several tolerance constants modulate strict versus fuzzy verification modes [tests/verify_utils.py:30-36]():
- `STRICT_BBOX_TOL_RATIO = 0.0025` [tests/verify_utils.py:32]()
- `FUZZY_BBOX_TOL_RATIO = 0.08` [tests/verify_utils.py:33-35]()
- `IMAGE_SIZE_TOL_RATIO = 0.015` [tests/verify_utils.py:36]()

For details, see [Testing Framework](#10.1).

**Sources:** [`tests/verify_utils.py:28-197`]()

---

## Ground Truth Data System

Ground truth (GT) data underpins regression testing and correctness validation by providing canonical document representations. GT files reside in `tests/data/` directories, including JSON files representing full `DoclingDocument` objects, Markdown (`*.md`) files, and indented text (`*.itxt`) [tests/verify_utils.py:4-20]().

Developers can regenerate GT data by setting environment variables during pytest execution [AGENTS.md:71-72]():
```bash
DOCLING_GEN_TEST_DATA=1 uv run pytest
```

For details, see [Ground Truth Data](#10.2).

**Sources:** [`tests/verify_utils.py:4-20`](), [`AGENTS.md:71-72`]()

---

## Continuous Integration and Development Workflow

Docling’s CI/CD pipeline uses GitHub Actions to run linting, formatting, type checking (`ty`), module boundary analysis (`Tach`), and test suites [ât .github/workflows/checks.yml](), [ât .pre-commit-config.yaml:46-62]().

Developers can run local checks via the Makefile:
```bash
make check      # Run read-only local checks
make validate   # Run hooks on current changeset
make test       # Run pytest suite
```

For details, see [CI/CD and Development Workflow](#10.3).

### CI/CD Workflow Overview Diagram

```mermaid
graph LR
    subgraph GitHubActions
        changes["CodeChanges"] --> lintJob["LintJob"]
        changes --> testJob["TestJob"]
    end

    subgraph DevTools
        ruffPrek["Ruff + prek"] --> lintJob
        pytestSuite["pytest tests/"] --> testJob
        tachCheck["Tach / ty check"] --> lintJob
    end
```

**Sources:** [`.github/workflows/checks.yml`](), [`Makefile:12-23`](), [ât .pre-commit-config.yaml:46-62]()

---

## Summary and Next Steps

This page introduced Docling’s development and testing infrastructure. Consult the child pages for complete technical specifications:
- [Testing Framework](#10.1) — Verification architecture, fuzzy matching, pytest markers, and test organization.
- [Ground Truth Data](#10.2) — Formats, generation, validation, and management of ground truth datasets.
- [CI/CD and Development Workflow](#10.3) — GitHub Actions configuration, linting, test matrix, and automation scripts.

---

# Bridging Natural Language Concepts to Core Code Entities

### Diagram 1: Conversion and Verification Pipeline Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        nlConv["Docling Document Conversion"]
        nlGT["Ground Truth Data"]
        nlVerify["Verification Framework"]
        nlTest["Test Execution"]
    end

    subgraph CodeEntitySpace
        codeConv["DocumentConverter.convert() (docling/document_converter.py)"]
        codeResult["ConversionResult (docling/document_converter.py)"]
        codeVerify["verify_conversion_result_v2() (tests/verify_utils.py:28)"]
        codeLev["levenshtein() (tests/verify_utils.py:113)"]
        codeGt["tests/data/.../groundtruth/*.json"]
        codeTest["tests/test_e2e_ocr_conversion.py"]
    end

    nlConv --> codeConv
    codeConv --> codeResult
    codeResult --> codeVerify
    codeVerify --> codeLev
    nlGT --> codeGt
    nlTest --> codeTest
    codeTest --> codeConv
```

### Diagram 2: CI/CD and Development Tools Association

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        nlCi["CI/CD Pipeline"]
        nlLint["Code Quality Enforcement"]
        nlTestRun["Test Execution"]
        nlBound["Module Boundaries"]
    end

    subgraph CodeEntitySpace
        codeActions[".github/workflows/checks.yml"]
        codeRuff["Ruff (pyproject.toml)"]
        codeTach["Tach (tach.toml)"]
        codePytest["pytest (tests/)"]
    end

    nlCi --> codeActions
    nlLint --> codeRuff
    nlTestRun --> codePytest
    nlBound --> codeTach
```

**Sources:**  
[`tests/verify_utils.py:28-197`](),  
[`tests/test_e2e_ocr_conversion.py:31-131`](),  
[`.pre-commit-config.yaml:27-62`](),  
[`Makefile:12-23`]()

---

