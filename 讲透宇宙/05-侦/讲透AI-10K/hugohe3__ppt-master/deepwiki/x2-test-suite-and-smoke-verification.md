<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · extra page Test Suite and Smoke Verification · fetched 2026-11-19 -->

# Test Suite and Smoke Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/rules/code-style.md](docs/rules/code-style.md)

</details>



This section documents the test suite and verification framework located under `skills/ppt-master/scripts/tests/`, including dogfood regression tests, edit-native batch verification, source conversion content-loss checks, native chart fidelity evaluations, security tests, and test fixtures. It also details how this testing architecture integrates with the repository's historical no-CI stance, relying instead on rigorous local smoke verification and developer-executed harnesses.

---

## 1. Test Suite Directory Structure and Scope

The test framework is housed alongside the core toolchain in `skills/ppt-master/scripts/tests/` (referencing patterns established in `docs/rules/code-style.md`). It provides automated and semi-automated script verification for critical pipeline boundaries without bloating the core generation path.

```
skills/ppt-master/scripts/tests/
├── __init__.py               # Package marker for test modules
├── fixtures/                 # Sample decks, test SVGs, and markdown documents
├── test_dogfood.py           # End-to-end dogfood regression harnesses
├── test_edit_native.py       # Edit-native roundtrip and restoration checks
├── test_source_conversion.py # Content-loss validation for source-to-md parsers
├── test_chart_fidelity.py    # DrawingML chart and table translation checks
└── test_security.py          # Input sanitization and command injection guards
```

The test harness exercises the core Python utilities defined in `skills/ppt-master/scripts/`, ensuring that modifications to rendering engines, converters, or markdown splitters do not introduce regressions in output PresentationML (PPTX) structures or vector geometry.

Sources: [`docs/rules/code-style.md:1-167`](), [`AGENTS.md:1-45`]()

---

## 2. Core Test Categories and Verification Mechanics

The verification framework is partitioned into specialized test modules targeting distinct subsystem risks:

### Dogfood Regression Tests (`test_dogfood.py`)
Executes end-to-end generation runs using sample topics and predefined source bundles. It validates that the complete pipeline—from project initialization through Spec generation, execution, SVG post-processing (`finalize_svg.py`), and final PPTX delivery—completes successfully and meets structural quality criteria.

### Edit-Native Batches (`test_edit_native.py`)
Validates the roundtrip workspace integrity managed by `pptx_to_svg.py --roundtrip` (as outlined in `AGENTS.md`). It ensures that unmodified slides in existing decks are preserved byte-for-byte during edit-native workflows, while targeted object rebuilds and narration overlays apply cleanly.

### Source Conversion Content-Loss Tests (`test_source_conversion.py`)
Compares text extraction and structural markdown generation across heterogeneous input sources (PDF, DOCX, XLSX, web captures) against golden reference files. It measures semantic fidelity and flags unexpected data truncation or formatting collapse.

### Native Chart Fidelity (`test_chart_fidelity.py`)
Inspects the DrawingML element generation pathways for charts and tables. It verifies that numeric data series, axis labels, legends, and styling properties map correctly from intermediate representations into native PowerPoint XML structures without relying on rasterized screenshots.

### Security Tests (`test_security.py`)
Enforces boundaries around file ingestion, command-line argument parsing, and external API integrations. It checks that path traversal attempts, malformed XML inputs, and shell injection vectors via script arguments are safely caught and rejected.

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

## 3. Test Suite to Code Architecture Mapping

The following diagram maps the test suite modules (Natural Language Space) to their corresponding execution entry points and script verification targets (Code Entity Space).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        T1["Dogfood Regression"]
        T2["Edit-Native Roundtrip"]
        T3["Source Conversion Loss"]
        T4["Native Chart Fidelity"]
        T5["Security Guardrails"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        S1["skills/ppt-master/scripts/tests/test_dogfood.py"]
        S2["skills/ppt-master/scripts/tests/test_edit_native.py"]
        S3["skills/ppt-master/scripts/tests/test_source_conversion.py"]
        S4["skills/ppt-master/scripts/tests/test_chart_fidelity.py"]
        S5["skills/ppt-master/scripts/tests/test_security.py"]
        T_CLI["skills/ppt-master/scripts/batch_validate.py"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
    T5 --> S5
    S1 --> T_CLI
    S2 --> T_CLI

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

## 4. Test Data Flow and Fixture Validation Pipeline

Test execution follows a strict fixture-load, execution, and assertion pattern. Fixtures are isolated within the `fixtures/` subdirectory to prevent pollution of active user projects.

```mermaid
graph TD
    subgraph Fixture_Input ["Fixture Layer"]
        F1["skills/ppt-master/scripts/tests/fixtures/sample_deck.pptx"]
        F2["skills/ppt-master/scripts/tests/fixtures/sample_source.pdf"]
    end

    subgraph Execution_Engine ["Test Runner"]
        E1["pytest or direct script execution"]
        E2["python3 skills/ppt-master/scripts/tests/test_dogfood.py"]
    end

    subgraph Assertion_Layer ["Validation Checks"]
        A1["OPC Structure Validation"]
        A2["SVG Quality Checks"]
        A3["Rebuilt Slide Count == 0 (Roundtrip)"]
    end

    F1 --> E1
    F2 --> E1
    E1 --> E2
    E2 --> A1
    E2 --> A2
    E2 --> A3

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

## 5. Historical No-CI Stance and Local Verification

The repository historically operates under a **no-CI stance** for automated remote continuous integration runners (such as GitHub Actions). This design decision is driven by several external environment dependencies inherent to PPT Master's toolchain:

1. **Heavy External Dependencies**: Complete verification relies on optional runtime components, including external LLM API endpoints, Node.js/Playwright headless rendering environments (`visual_review.py`), and system-level audio/TTS backends (`notes_to_audio.py`).
2. **Environment Sensitivity**: Rendering fidelity and font metrics depend heavily on host operating system fonts, local DPI scaling, and installed native libraries, making headless cloud CI results brittle and prone to false positives.
3. **Developer-Driven Smoke Verification**: Instead of remote runners, quality assurance is maintained through local script-based validation harnesses (`batch_validate.py`, `pptx_delivery_check.py`, and `svg_quality_checker.py`) invoked directly by developers prior to artifact delivery.

Developers run targeted verification scripts locally using standard python invocations adhering to `docs/rules/code-style.md` standards:

```bash
python3 skills/ppt-master/scripts/tests/test_dogfood.py
python3 skills/ppt-master/scripts/batch_validate.py projects/<project_name>
```

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

