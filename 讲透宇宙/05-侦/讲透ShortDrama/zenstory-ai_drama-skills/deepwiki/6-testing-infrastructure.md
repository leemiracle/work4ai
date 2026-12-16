<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 6 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/README.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama-video-prompts/references/review-and-fixtures.md
- skills/short-drama-video-prompts/scripts/motion_timing_check.py
- skills/short-drama-write/assets/voice-record-sheet.jsonl.md
- skills/short-drama/references/knowhow-index.md
- tests/test_shipping_boundaries.py
- tests/test_structural_validators.py
- tests/test_suite_anatomy.py

</details>



The `drama-skills` repository utilizes a multi-layered testing infrastructure designed to enforce the "Creator-First" philosophy. The suite ensures that while creators have expressive freedom, the underlying data structures remain mathematically sound, references are resolvable, and the codebase remains isolated from external provider leaks.

## Overview of Test Architecture

The testing infrastructure is divided into deterministic structural validation, shipping boundary enforcement, and regression testing against a "Golden Project."

### 1. Structural Invariants
The suite enforces `structural_invariant` rules—locally provable contradictions in ID, arithmetic, or state [skills/short-drama/references/knowhow-index.md:68-68](). These are handled by dedicated scripts like `storyboard_check.py` and `motion_timing_check.py`, which validate that shot durations match their timing segments exactly [skills/short-drama-video-prompts/scripts/motion_timing_check.py:2-12]().

### 2. Shipping Boundaries & Privacy
A specialized test suite ensures that the "shipped" version of the skills does not contain maintainer-only artifacts, private credentials, or unapproved provider URLs [tests/test_shipping_boundaries.py:113-150]().

### 3. Golden Project Fixtures
The `examples/golden-project/` directory serves as the primary regression dataset. It contains 8 episodes of structured data used to verify that updates to the skill suite do not break existing project schemas [examples/README.md:9-9]().

## Test Suite Anatomy & Shipping Boundaries

This layer focuses on the integrity of the repository's public interface and its isolation from private development environments.

### Public Skill Set Validation
The suite verifies that the exact set of ten public skills is present and correctly named [tests/test_suite_anatomy.py:10-21](). It also ensures that all Markdown links within the `skills/` directory resolve to valid files [tests/test_suite_anatomy.py:197-200]().

### Outbound Isolation
The infrastructure enforces a strict boundary where only `provider_adapters.py` is permitted to contain external API URLs [tests/test_shipping_boundaries.py:12-20](). This prevents hardcoded endpoints from leaking into the creative skills.

### Diagnostic Catalogue
Validation scripts report issues using stable diagnostic codes (e.g., `VOICE_CHANNEL_DISAGREES_WITH_BLOCK`). These codes allow the dashboard and CI to categorize failures without parsing natural language [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:66-81]().

For details, see [Test Suite Anatomy & Shipping Boundaries](#6.1).

## Golden Project & Reference Fixtures

The "Golden Project" is the source of truth for integration testing. It bridges the gap between the five Creator Documents and the structured JSON/JSONL outputs.

### Regression Dataset
The `golden-project` includes:
* **Screenplay Indexes**: Validated mappings of script blocks to unique IDs [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:14-14]().
* **Storyboard Keyframes**: Frozen moments used to test visual continuity [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:43-44]().
* **Motion Specs**: Explicit timing data used to test the `VID-04` arithmetic rules [skills/short-drama-video-prompts/scripts/motion_timing_check.py:97-103]().

### Reference Integrity
Tests verify that `ArtifactRef` objects correctly resolve through the `sources` declaration in each file [tests/test_suite_anatomy.py:131-136](). This ensures that the chain of custody from Novel Analysis to Video Production remains unbroken.

For details, see [Golden Project & Reference Fixtures](#6.2).

## Relationship: Natural Language to Code Entity Space

The following diagrams illustrate how the testing infrastructure bridges creative concepts to technical implementation.

### Validation Flow: Script to Voice
This diagram shows how a line of dialogue in a Markdown script is validated as a code entity in the `voice-record-sheet`.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["剧本.md [Dialogue Line]"]
    end

    subgraph "Code Entity Space (JSONL/Python)"
        B["BLK-ID [Screenplay Block]"]
        C["VLINE-ID [Voice Line Record]"]
        D["voice_sheet_check.py [Validator]"]
    end

    A -->|Indexed by| B
    B -->|Projected to| C
    C -->|Validated by| D
    D -->|Reports| E["VOICE_LINE_TEXT_DIVERGED"]
```
Sources: [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:20-30](), [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:78-78]()

### Boundary Enforcement: Creative Skills to External Providers
This diagram shows how the testing infrastructure isolates the creative "Skills" from the "Production" network layer.

```mermaid
graph LR
    subgraph "Creative Skill Space (Safe)"
        A["short-drama-write"]
        B["short-drama-storyboard"]
        C["short-drama-image-prompts"]
    end

    subgraph "Production Boundary (Monitored)"
        D["provider_adapters.py"]
        E["test_shipping_boundaries.py"]
    end

    subgraph "External Space (Restricted)"
        F["https://api.minimax.io"]
        G["https://api.openai.com"]
    end

    A & B & C -.->|Forbidden Direct Access| F
    D -->|Authorized Access| F & G
    E -->|Scans for Leaks| A & B & C
```
Sources: [tests/test_shipping_boundaries.py:12-20](), [tests/test_shipping_boundaries.py:140-150]()

## CI Workflow Overview

The CI environment executes these checks in a specific order to ensure early failure on structural issues:
1. **Ruff/Linting**: Basic Python syntax and style.
2. **Anatomy Tests**: Verifies directory structure and Markdown link resolution.
3. **Structural Validators**: Runs `storyboard_check.py`, `container_check.py`, and `voice_sheet_check.py` against the `golden-project`.
4. **Shipping Boundary Tests**: Scans the entire tree for private terms or unauthorized URLs.
5. **Regression Suite**: Executes full end-to-end checks on `examples/excerpt-chain/`.

Sources: [tests/test_suite_anatomy.py:192-205](), [tests/test_shipping_boundaries.py:112-140](), [tests/test_structural_validators.py:1-7](), [examples/README.md:13-14]()

---

