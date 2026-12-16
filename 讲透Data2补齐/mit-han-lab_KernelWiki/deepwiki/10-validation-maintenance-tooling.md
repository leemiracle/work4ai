<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 10 Validation & Maintenance Tooling · fetched 2026-11-22 -->

# Validation & Maintenance Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml](artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml)
- [artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml](artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml)
- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [data/phase3-verify-verbatim-audit.md](data/phase3-verify-verbatim-audit.md)
- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [references/primer.md](references/primer.md)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/validate.py](scripts/validate.py)
- [scripts/verify_verbatim.py](scripts/verify_verbatim.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)

</details>



The KernelWiki codebase includes a comprehensive suite of maintenance scripts designed to enforce the "Three-Layer" integrity model. These tools ensure that synthesized knowledge in `wiki/` remains grounded in the evidence corpus of `sources/`, while keeping the `queries/` indices and `artifacts/` bundles synchronized with upstream GitHub data.

## Maintenance Architecture

The maintenance system is divided into four functional domains: structural validation, verbatim verification, freshness auditing, and index generation.

### Tooling Workflow Overview

The following diagram illustrates how the maintenance tools interact with the repository layers and external sources to maintain the knowledge base.

**Knowledge Base Maintenance Flow**
```mermaid
graph TD
    subgraph "Local Workspace"
        [sources/] --> |"validate.py"| [wiki/]
        [wiki/] --> |"generate-indices.py"| [queries/]
        [artifacts/] --> |"check_dod_fixtures.py"| [wiki/]
    end

    subgraph "Upstream Space"
        GitHub["GitHub API / gh CLI"]
    end

    [artifacts/] <--> |"verify_verbatim.py"| GitHub
    [data/version-claims.yaml] <--> |"check_version_freshness.py"| GitHub
    [candidates/] --> |"refresh_candidate_ledger.py"| GitHub

    style GitHub stroke-dasharray: 5 5
```
Sources: [scripts/validate.py:11-16](), [scripts/generate-indices.py:10-13](), [scripts/verify_verbatim.py:29-31]()

---

## 10.1 Schema Validation (`validate.py`)

`scripts/validate.py` is the primary quality gate for the repository. It performs multi-layer checks on Markdown files, enforcing the strict frontmatter schema required for query processing and reproducibility.

*   **Frontmatter Parsing**: Uses a regex-based parser [scripts/validate.py:50-60]() to isolate YAML blocks before validation.
*   **Reproducibility Enforcement**: The `has_compilable_code()` function [scripts/validate.py:150-168]() ensures that any page claiming a reproducibility level of `runnable` or higher actually contains substantive code blocks (minimum 3 non-comment lines) using recognized languages from `data/tags.yaml`.
*   **Asset Quarantine**: Enforces the `ASSET_SOURCE_EXTS` contract [scripts/validate.py:34-42](), ensuring that raw source files (e.g., `.cu`, `.ptx`, `.py`) are stored within `artifacts/` bundles rather than directly in the wiki.
*   **Blackwell Relevance**: Implements AC-9 constraints, requiring that any Hopper-related content justifies its inclusion via the `blackwell_relevance` field.

For details, see [Schema Validation (validate.py)](#10.1).

---

## 10.2 Verbatim Verification (`verify_verbatim.py`)

To prevent "knowledge drift," `scripts/verify_verbatim.py` performs byte-level SHA-256 comparisons between local assets in `artifacts/` and their original upstream sources.

*   **Verification Modes**: Supports `verbatim` (direct file match) and `upstream-patch` (PR diff match) [scripts/verify_verbatim.py:4-6]().
*   **Environment Safety**: Uses a specialized `EnvError` classification [scripts/verify_verbatim.py:33-40]() with an allow-list of substrings (e.g., "connection refused", "rate limit") [scripts/verify_verbatim.py:48-94]() to distinguish between network failures (exit code 2) and actual content mismatches (exit code 1).
*   **PR Resolution**: Implements a heuristic resolution logic to map local bundles back to GitHub PR numbers using directory names, provenance URLs, or filename patterns [scripts/verify_verbatim.py:173-195]().

For details, see [Verbatim Verification (verify_verbatim.py)](#10.2).

---

## 10.3 Freshness & DoD Checks

These tools ensure the knowledge base does not become stale and that every synthesized page meets the "Definition of Done" (DoD).

*   **Freshness Auditing**: `scripts/check_version_freshness.py` monitors `data/version-claims.yaml` and `data/tool-versions.yaml`. It enforces a 180-day staleness limit for general versions and a 30-day limit for candidate ledgers.
*   **Definition of Done**: `scripts/check_dod_fixtures.py` validates that wiki pages have the required assets, minimum line counts, and correct provenance modes before they are considered complete.
*   **Offline Support**: Network isolation for CI environments is enforced via `tests/check_freshness_offline.sh`.

For details, see [Freshness & DoD Checks (check_version_freshness.py, check_dod_fixtures.py)](#10.3).

---

## 10.4 Index Generation & Ledger Management

The final stage of the maintenance pipeline involves updating the navigation structures and the ingestion queue.

*   **Automated Indexing**: `scripts/generate-indices.py` crawls the entire repository to build the Markdown tables in `queries/` [scripts/generate-indices.py:42-65](). It generates specialized views:
    *   `by-problem.md`: Maps symptoms to patterns [scripts/generate-indices.py:68-98]().
    *   `by-language.md`: Groups kernels by DSL (CuTe, Triton, PTX) [queries/by-language.md:1-7]().
    *   `by-hardware-feature.md`: Aggregates pages by SM100 feature tags [scripts/generate-indices.py:125-170]().
*   **Ledger Refresh**: `scripts/refresh_candidate_ledger.py` advances the knowledge cutoff by querying GitHub for new PRs matching the `data/inclusion-policy.yaml` criteria.
*   **Pre-commit Hooks**: `install_precommit_hook.sh` ensures `validate.py` and `generate-indices.py` run automatically before every commit to maintain consistency.

For details, see [Index Generation & Candidate Ledger Refresh](#10.4).

**Code Entity to Navigation Mapping**
```mermaid
classDiagram
    class Frontmatter {
        id: string
        type: enum
        tags: list
        hardware_features: list
    }
    class GenerateIndices {
        collect_all_pages()
        generate_by_problem()
        generate_by_repo()
    }
    class QueryFiles {
        queries/by-problem.md
        queries/by-language.md
        queries/by-repo.md
    }
    Frontmatter --> GenerateIndices : "Input Data"
    GenerateIndices --> QueryFiles : "Output Markdown"
```
Sources: [scripts/generate-indices.py:42](), [scripts/generate-indices.py:68](), [scripts/generate-indices.py:173](), [queries/by-language.md:5-7]()

---

