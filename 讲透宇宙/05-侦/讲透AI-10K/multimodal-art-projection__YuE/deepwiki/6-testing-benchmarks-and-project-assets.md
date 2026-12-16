<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/YuE · page 6 Testing, Benchmarks and Project Assets · fetched 2026-11-19 -->

# Testing, Benchmarks and Project Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmarks.md](docs/benchmarks.md)
- [tests/test_public_export.py](tests/test_public_export.py)

</details>



This page covers the quality infrastructure, verification protocols, evaluation metrics, and supporting visual and textual assets for the `yue2-infer` codebase. The testing suite validates model components, generation pipelines, and agent skills through `pytest` and GitHub Actions workflows [pyproject.toml:26-41](). Performance and quality are measured via standardized benchmarking protocols, while project assets provide official branding, architectural figures, and provenance guidelines.

For complete technical specifications, consult the respective child pages:
- For testing layouts and CI configurations, see [Test Suite and CI](#6.1).
- For benchmark metrics and evaluation datasets, see [Benchmarks and Evaluation](#6.2).
- For visual assets, banners, and provenance rules, see [Documentation Assets and Provenance](#6.3).

---

## Quality Infrastructure to Code Entities

The following diagram bridges the high-level quality assurance concepts (Natural Language Space) to the concrete modules, configuration files, and test harnesses in the repository (Code Entity Space).

### Quality Infrastructure Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Test Suite"] --> B["Continuous Integration"]
        A --> C["Optional Testing Dependencies"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> D["pyproject.toml:pytest.ini_options"]
        C --> E["pyproject.toml:optional-dependencies.test"]
        D --> F["tests/ directory"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace default;
```

**Sources:** [pyproject.toml:26-26](), [pyproject.toml:39-41]()

---

## Benchmark and Asset Management

The benchmarking and asset pipelines map evaluation datasets and project collateral to execution results and documentation directories.

### Benchmark and Asset Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Benchmark Evaluation"] --> B["WildSongBench Protocol"]
        C["Project Assets"] --> D["Logos and SVG Banners"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> E["benchmark-results.csv"]
        C --> F["assets/ directory"]
        C --> G["docs/source-notes.md"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace default;
```

**Sources:** [pyproject.toml:12-12]()

---

## 6.1 Test Suite and CI

The testing framework uses `pytest` configured via `pyproject.toml` to execute unit and integration tests located under the `tests/` directory [pyproject.toml:39-41](). Testing requirements are isolated in the optional dependencies group `test` (`pytest==9.0.3`) [pyproject.toml:26-26](). 

For detailed coverage of test subdirectories (including model verification, flow-matching NAR heads, VAE decoders, CUDA graph captures, protocols, and public export assertions such as `tests/test_public_export.py`), as well as GitHub Actions CI pipelines, see [Test Suite and CI](#6.1).

**Sources:** [pyproject.toml:26-26](), [pyproject.toml:39-41](), [tests/test_public_export.py:1-48]()

---

## 6.2 Benchmarks and Evaluation

Model performance is assessed using the WildSongBench protocol, measuring subjective and objective audio quality across metrics such as SongBench Average, AudioBox PQ, MuLan, PER, and CLEWS mAP [docs/benchmarks.md:1-68](). Results are tracked via standardized CSV telemetry and evaluated against models like Suno v5/v6 and Mureka 9 [docs/benchmarks.md:9-41]().

For detailed metric breakdowns, evaluation scripts, and legacy VAE reproduction instructions (such as `YuE2-Vae-legacy`), see [Benchmarks and Evaluation](#6.2).

**Sources:** [docs/benchmarks.md:1-68](), [pyproject.toml:12-12]()

---

## 6.3 Documentation Assets and Provenance

Project assets include architectural diagrams, institution SVG banners, logos, and licensing documentation governed by strict provenance and sanitization rules. Asset licenses and third-party notices are tracked in `licenses/` and declared in project metadata [pyproject.toml:12-12]().

For detailed inventory of visual assets, layout guidelines, and provenance rules (such as `docs/source-notes.md`), see [Documentation Assets and Provenance](#6.3).

**Sources:** [pyproject.toml:12-12]()

---

