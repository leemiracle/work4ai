<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 8 Developer Guide & Contributing · fetched 2026-11-19 -->

# Developer Guide & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/DISCUSSION_TEMPLATE/q-a.yml](.github/DISCUSSION_TEMPLATE/q-a.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-MIT](LICENSE-MIT)
- [NOTICE](NOTICE)
- [RELEASING.md](RELEASING.md)
- [SUPPORT.md](SUPPORT.md)
- [graphify/pi/index.ts](graphify/pi/index.ts)
- [graphify/pi/package.json](graphify/pi/package.json)
- [tests/pi.test.ts](tests/pi.test.ts)
- [tests/test_msbuild_dir_evidence.py](tests/test_msbuild_dir_evidence.py)
- [tests/test_pi_guard_install.py](tests/test_pi_guard_install.py)

</details>



This page outlines the technical processes for extending, contributing to, and maintaining the `graphify` codebase. It covers adding support for new programming languages, managing cross-platform AI agent skill files, handling documentation translations, coordinating continuous integration and release workflows, issue templates, and containerized deployment infrastructure [CONTRIBUTING.md:1-111]().

As a parent page, this overview provides high-level architectural summaries. For detailed technical procedures, refer to the child pages:
- [Adding Language Extractors](#8.1) — Step-by-step guide for adding a new language: `extract_<lang>`, `_DISPATCH` registration, `CODE_EXTENSIONS`, fixtures, and migration invariants.
- [Skill Generation & Platform Manifests](#8.2) — `tools/skillgen/gen.py` rendering per-platform `SKILL.md` files and `skills/` bundles from fragments and `platforms.toml`; split vs monolith buckets, `--check`/`--bless`/`--audit-coverage`, and CI drift detection.
- [CI, Release & Repo Governance](#8.3) — GitHub Actions workflows (`ci.yml`, `release-graph.yml`, `welcome.yml`), issue/PR templates, `CODEOWNERS`, `RELEASING.md`, Docker packaging, and documentation translation maintenance.

---

## Adding Language Extractors

Graphify leverages `tree-sitter` for high-performance structural AST extraction across 36+ programming languages. To add support for a new language, contributors implement language-specific extractors within the `graphify/extractors/` package and register them in the global dispatch table [CONTRIBUTING.md:88-94]().

- **Extraction Logic**: Write an extraction function in `graphify/extractors/` that parses source code into knowledge graph nodes and edges using `tree_sitter` parsers [graphify/extractors/solidity.py:72-117]().
- **Dispatch Registration**: Register the extractor in `_DISPATCH` inside `graphify/extract.py` alongside its canonical file extensions.
- **Testing and Fixtures**: Provide comprehensive test coverage with per-language fixtures under `tests/fixtures/` and integration tests [tests/test_solidity_extractor.py:52-70]().

For an in-depth, step-by-step guide including migration invariants and local development setup using `uv`, see the child page [Adding Language Extractors](#8.1).

Sources: `[CONTRIBUTING.md:88-94](), [graphify/extractors/solidity.py:72-117](), [tests/test_solidity_extractor.py:52-70]()`

---

## Skill Generation & Platform Manifests

Graphify integrates with various AI coding assistants via platform-specific skill files (`SKILL.md`) and bundled references under `graphify/skills/`. Because core instructions are shared while platform-specific syntaxes differ, these files are compiled directly from authoritative source fragments [CONTRIBUTING.md:32-33]().

- **Source Fragments**: Markdown fragments live under `tools/skillgen/fragments/`, categorized into core rules, shared sections, and platform overrides [CONTRIBUTING.md:32-33]().
- **Platform Configuration**: `tools/skillgen/platforms.toml` maps fragments to target AI platforms.
- **Generator Execution**: Contributors run `uv run python -m tools.skillgen --bless` to regenerate manifests rather than editing them by hand [CONTRIBUTING.md:66-66]().

For detailed practices on fragment composition, validation flags (`--check`), and CI drift detection, see the child page [Skill Generation & Platform Manifests](#8.2).

Sources: `[CONTRIBUTING.md:32-33](), [CONTRIBUTING.md:66-66]()`

---

## CI, Release & Repo Governance

The CI and release pipelines automate validation, linting, testing, and graph distribution across versions. Workflows under `.github/workflows/ci.yml` enforce rigorous checks including skillgen drift detection (`--check`), per-host coverage audits, pytest test matrices across Python versions, Pi guard integration tests, and static security analysis [.github/workflows/ci.yml:11-129]().

Repository governance is maintained via structured issue and PR templates, automated welcome comments (`.github/workflows/welcome.yml`), code owners (`.github/CODEOWNERS`), and strict contribution guidelines enforcing deterministic extraction and provenance preservation [CONTRIBUTING.md:3-27](), [.github/workflows/welcome.yml:1-56](), [.github/CODEOWNERS:1-21]().

For comprehensive details on GitHub Actions workflows, release scripts (`RELEASING.md`), containerized packaging, and documentation translation maintenance, see the child page [CI, Release & Repo Governance](#8.3).

Sources: `[.github/workflows/ci.yml:11-129](), [CONTRIBUTING.md:3-27](), [.github/workflows/welcome.yml:1-56](), [.github/CODEOWNERS:1-21]()`

---

## Architecture Diagrams Bridging Concepts to Code

### Extraction Dispatch & Contributor Workflow

This diagram bridges natural language feature requests to the exact parser dispatch and test validation routines in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIssue["UserReportsParserBugOrMissingLanguage"]
        PRReview["PRSubmittedWithTestFixtureAndExtractor"]
    end

    subgraph "CodeEntitySpace"
        ExtractorMod["graphify/extractors/solidity.py"]
        DispatchTab["graphify/extract.py"]
        TestRunner["tests/test_solidity_extractor.py"]
        BaseUtil["graphify/extractors/base.py"]
    end

    UserIssue -->|writes test| TestRunner
    PRReview -->|registers in| DispatchTab
    DispatchTab -->|invokes| ExtractorMod
    ExtractorMod -->|uses| BaseUtil
    TestRunner -->|asserts nodes/edges| ExtractorMod
```

Sources: `[CONTRIBUTING.md:88-94](), [graphify/extractors/solidity.py:72-117](), [tests/test_solidity_extractor.py:52-70]()`

---

### Skill Generation & Release Pipeline

This diagram maps the high-level release and skill generation commands executed by maintainers and CI to their underlying generator scripts and CI workflows.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DocEdit["EditFragmentTemplatesOrReleaseTags"]
        CIEvent["TriggerGitHubActionsWorkflow"]
    end

    subgraph "CodeEntitySpace"
        GenScript["tools/skillgen/gen.py"]
        PlatformsToml["tools/skillgen/platforms.toml"]
        WorkflowCI[".github/workflows/ci.yml"]
        WorkflowRelease[".github/workflows/release-graph.yml"]
    end

    DocEdit -->|updates fragments| PlatformsToml
    CIEvent -->|runs job| WorkflowCI
    WorkflowCI -->|executes check| GenScript
    WorkflowRelease -->|generates asset| WorkflowCI
```

Sources: `[CONTRIBUTING.md:32-33](), [.github/workflows/ci.yml:11-48]()`

---

## Summary

The developer guide and contributing ecosystem establish strict invariants for determinism, provenance preservation, and automated verification across extractors, skills, tests, and CI pipelines. 

For detailed technical procedures, refer to the child pages:
- [Adding Language Extractors](#8.1)
- [Skill Generation & Platform Manifests](#8.2)
- [CI, Release & Repo Governance](#8.3)

Sources: `[CONTRIBUTING.md:1-111](), [.github/workflows/ci.yml:1-129]()`

---

