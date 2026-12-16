<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 6 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/mod.rs](src/formats/mod.rs)
- [src/lib.rs](src/lib.rs)
- [tests/fixtures/rtf/text.rtf](tests/fixtures/rtf/text.rtf)
- [tests/gen_fixtures.py](tests/gen_fixtures.py)
- [tests/snapshots.rs](tests/snapshots.rs)
- [tests/snapshots/snapshots__rtf__text.rtf.snap](tests/snapshots/snapshots__rtf__text.rtf.snap)

</details>



The `anydoc` testing strategy focuses on ensuring high-fidelity conversion across diverse document formats while maintaining strict safety guarantees against malformed or malicious inputs. The suite is divided into snapshot-based regression testing of a fixture corpus and continuous fuzzing to ensure the "no-panic" contract.

This is a PARENT page. For detailed deep-dives into specific test subsystems, refer to the child pages:
- For snapshot harness details, fixture generation, and outcome annotations, see [Snapshot and Corpus Tests](#6.1).
- For fuzz targets, cargo-fuzz setup, and the panic-safety contract, see [Fuzz Testing](#6.2).

## Testing Strategy Overview

The testing infrastructure bridges the gap between raw document bytes and the [Document Model](#2.2). It ensures that every supported format can be identified, parsed, and rendered to Markdown without crashing, even when the input is malformed.

### Core Testing Components

| Component | Location | Purpose |
| :--- | :--- | :--- |
| **Snapshot Harness** | `tests/snapshots.rs` | Regresses Markdown output and error messages against a known corpus. |
| **Fuzz Targets** | `fuzz/` | Stress-tests parsers with mutated data to find panics or hangs. |
| **Fixture Generator** | `tests/gen_fixtures.py` | Assembles handmade and producer-generated (LibreOffice/Pandoc) files. |
| **Fixture Corpus** | `tests/fixtures/` | A collection of real-world and synthetic documents used for snapshots. |

Sources: [tests/snapshots.rs:1-8](), [tests/gen_fixtures.py:1-9]().

### System Mapping

The following diagram illustrates how the testing infrastructure interacts with the core library entities.

```mermaid
graph TD
    subgraph "Testing Harness"
        SH["tests/snapshots.rs"]
        FT["fuzz/fuzz_targets/"]
        GF["tests/gen_fixtures.py"]
    end

    subgraph "anydoc Core"
        DET["Format::from_bytes"]
        TMD["anydoc::to_markdown"]
        TDC["anydoc::to_document"]
        ERR["ConvertError"]
    end

    GF -->|"populates"| SH
    SH -->|"calls"| DET
    SH -->|"calls"| TMD
    FT -->|"stresses"| TDC
    TMD -->|"returns"| ERR
    
    style SH stroke-width:2px
    style FT stroke-width:2px
```
Sources: [tests/snapshots.rs:18-25](), [tests/snapshots.rs:81-114](), [src/lib.rs:134-139](), [tests/gen_fixtures.py:24-26]().

## Snapshot and Corpus Tests

The primary regression suite is driven by a fixture harness in `tests/snapshots.rs`. It iterates through a corpus of files, converts them to Markdown, and compares the result against stored snapshots using the `insta` crate.

- **Outcome Annotations**: Malformed files use a naming convention (e.g., `name--errors.docx`) to specify if they should recover, skip, ignore, or produce a hard error [tests/snapshots.rs:27-37](), [tests/gen_fixtures.py:7-9]().
- **Strict Validation**: The `STRICT_ANNOTATIONS` flag enforces that files annotated with `--errors` actually return a `ConvertError` rather than succeeding or panicking [tests/snapshots.rs:53-76]().
- **Detection Testing**: The `fixtures_detect_from_content` test verifies that `Format::from_bytes` correctly identifies files based on magic bytes without relying on file extensions for all formats except signature-less CSV [tests/snapshots.rs:81-115]().

For details on managing snapshots, `corpus()` harness mechanics, and fixture generation scripts, see [Snapshot and Corpus Tests](#6.1).

Sources: [tests/snapshots.rs:1-115](), [tests/gen_fixtures.py:1-12]().

## Fuzz Testing

Fuzzing is critical for `anydoc` because it processes complex binary formats (like OLE2 and ZIP) that are prone to memory exhaustion or infinite loops.

- **Panic-Safety Contract**: The fuzzers enforce that the library may return a `Result::Err` but must never panic or hang. The harness captures panics to record them as "PANIC" in snapshots during regression [tests/snapshots.rs:18-25]().
- **Format-Specific Targets**: There are twelve distinct fuzz targets (including `docx`, `rtf`, `doc`, `xlsb`, `numfmt`) to ensure deep coverage of format-specific logic.
- **Resource Protection**: Fuzzing helps validate limits, ensuring that deeply nested XML or massive decompression bombs are caught as typed errors.

For details on running fuzz campaigns, container-wrapping strategies, and target configurations, see [Fuzz Testing](#6.2).

Sources: [tests/snapshots.rs:18-25]().

## Resource Limit and Abuse Testing

A subset of the corpus located in `tests/fixtures/abuse/` is specifically designed to trigger resource limits. These tests ensure that the system remains stable under stress.

- **Exclusion from Sweep**: Abuse fixtures are excluded from the standard baseline snapshot run and are exercised by dedicated tests [tests/snapshots.rs:4-6](), [tests/snapshots.rs:45-48]().
- **Deduplication**: Tests like `repeated_part_references_convert_and_dedupe` verify that repeated references to the same internal part do not duplicate memory usage or bypass decompression budgets [tests/snapshots.rs:162-169]().

### Conversion Flow with Safety Checks

```mermaid
graph LR
    Input["Raw Bytes"] --> Detect["Format::from_bytes"]
    Detect --> Parse["formats::parse"]
    Parse --> Model["model::Document"]
    Model --> Render["document_to_markdown"]
    Render --> Output["Markdown Output"]
    
    Parse -.->|"malformed input"| Rec["Recovery Policy"]
    Rec -.->|"fatal error"| Err["ConvertError"]
```
Sources: [src/lib.rs:116-127](), [src/formats/mod.rs:19-38](), [tests/snapshots.rs:53-68]().

## Integration Tests

Beyond snapshots, specialized integration tests in `tests/snapshots.rs` verify specific data retention requirements:
- **OLE Payloads**: Ensuring OLE objects are retained as assets rather than just their preview images [tests/snapshots.rs:132-158]().
- **PDF Scanned Pages**: Verifying that `ConvertError::NeedsOcr` correctly reports specific page numbers that require OCR [tests/snapshots.rs:119-128]().
- **Binary Extraction**: Verifying that legacy binary formats (DOC) and RTF correctly extract inline pictures into the `Document::assets` collection [tests/snapshots.rs:172-185]().

Sources: [tests/snapshots.rs:1-185](), [src/lib.rs:1-145]().

---

