<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 5 External Evaluation Kit · fetched 2026-11-16 -->

# External Evaluation Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [decbench/evalkit/__init__.py](decbench/evalkit/__init__.py)
- [decbench/evalkit/export.py](decbench/evalkit/export.py)
- [decbench/evalkit/kit_package.py](decbench/evalkit/kit_package.py)
- [decbench/evalkit/templates.py](decbench/evalkit/templates.py)
- [decbench/rendering/content/about.md](decbench/rendering/content/about.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_evalkit.py](tests/test_evalkit.py)

</details>



The External Evaluation Kit provides a secure, privacy-preserving workflow for evaluating closed-source, proprietary, or commercial decompiler submissions against DecBench's frozen sample-set dataset [decbench/evalkit/__init__.py:1-16](). By separating the evaluation environment from the decompiler runtime, tool developers can participate in the living benchmark without open-sourcing their implementations or exposing tool internals [README.md:73-81]().

The workflow operates across three distinct legs managed by maintainers and contributors:
1. **Export**: Maintainers generate a self-contained evaluation kit containing stripped and anonymized binaries alongside a cryptographic manifest (`functions.json`) [decbench/evalkit/__init__.py:5-9]().
2. **Package**: Contributors run the standalone validation script (`package.py`) locally on their decompilation outputs to verify address mapping and package a submission archive (`results.zip`) [decbench/evalkit/__init__.py:10-12]().
3. **Ingest**: Maintainers ingest the validated archive back into the results tree, performing address re-resolution and checkpoint updates [decbench/evalkit/__init__.py:13-16]().

```
Title: External Evaluation Kit Architecture Flow
graph TD
    ExportCmd["decbench.evalkit.export:export_kit"] --> KitFiles["Blinded Binaries & functions.json"]
    KitFiles --> PackagePy["decbench.evalkit.kit_package:validate_and_package"]
    PackagePy --> ResultsZip["results.zip"]
    ResultsZip --> IngestCmd["decbench.evalkit.ingest:ingest_submission"]
    IngestCmd --> Scoreboard["Scoreboard & Checkpoints"]
```
Sources: `decbench/evalkit/__init__.py:1-16]`, `decbench/evalkit/export.py:1-12]`, `decbench/evalkit/kit_package.py:103-110]`

---

## 5.1 Kit Export & Packaging

The export phase transforms a compiled results tree into a blind-test distribution package [decbench/evalkit/export.py:1-12](). The `export_kit` function discovers target functions from the benchmark manifest, copies and strips target binaries using GNU `strip` to remove symbol tables, comments, and build IDs, and assigns neutral anonymized names (e.g., `bin_000.elf`) [decbench/evalkit/export.py:156-178](). 

A manifest fingerprint is embedded to detect subsequent dataset drifts during ingestion [decbench/evalkit/export.py:140-154](). The resulting kit packages all necessary assets alongside a standalone, dependency-free validation script (`package.py`) [decbench/evalkit/kit_package.py:1-19](). Contributors execute `package.py` locally to validate their whole-binary `.c` outputs against `functions.json` prior to submission [decbench/evalkit/kit_package.py:103-110]().

```
Title: Kit Export and Packaging Pipeline
graph TD
    TreeSource["Results Tree & Manifest"] --> ExportEngine["decbench.evalkit.export:export_kit"]
    ExportEngine --> StripBinaries["Binary Stripping & Anonymization"]
    StripBinaries --> ManifestGen["functions.json Manifest Generation"]
    ManifestGen --> KitBundle["Eval Kit Directory & ZIP"]
    KitBundle --> ContributorPackage["decbench.evalkit.kit_package:validate_and_package"]
    ContributorPackage --> OutputZip["results.zip"]
```
Sources: `decbench/evalkit/export.py:1-178]`, `decbench/evalkit/kit_package.py:1-110]`

For details, see [Kit Export & Packaging](#5.1).

---

## 5.2 Submission Ingestion

Once a contributor returns `results.zip`, maintainers process the archive using the ingestion pipeline [decbench/evalkit/__init__.py:13-16]() (`ingest_submission`). This component verifies the integrity of the archive structure against the manifest fingerprint, maps anonymous filenames back to original project structures, and performs DWARF-backed address resolution to align decompiled functions with ground truth [tests/test_evalkit.py:8-11]().

Ingestion handles address space translations, manages function collision conflicts, updates intermediate evaluation checkpoints, and integrates the closed-source results into the score aggregates without requiring access to the decompiler's source code [tests/test_evalkit.py:8-11]().

```
Title: Submission Ingestion Workflow
graph TD
    SubmittedZip["results.zip"] --> IngestEngine["decbench.evalkit.ingest:ingest_submission"]
    IngestEngine --> ArchiveVerify["Archive Verification & Check"]
    ArchiveVerify --> DWARFRelabel["DWARF Relabeling & Address Resolution"]
    DWARFRelabel --> CheckpointUpdate["Checkpoint & Scoreboard Update"]
```
Sources: `decbench/evalkit/__init__.py:13-16]`, `tests/test_evalkit.py:8-11]`

For details, see [Submission Ingestion](#5.2).

---

