<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · page 4 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/_load.py](tests/_load.py)
- [tests/test_repo.py](tests/test_repo.py)

</details>



The testing infrastructure provides an offline, deterministic test suite for the `day-trader-skill` repository. It verifies repository structure, frontmatter compliance, Python 3.8 compatibility, safety rules, and per-skill logic without making live network requests or executing real trades. 

For deep technical details, explore the child pages:
- Test Harness & Module Loading: See [Test Harness & Module Loading](#4.1).
- Per-Skill Test Modules: See [Per-Skill Test Modules](#4.2).
- Fixture Catalog: See [Fixture Catalog](#4.3).

```mermaid
graph TD
    sub-topic-4-1["Test Harness & Module Loading"] --> tests_load_py["tests/_load.py"]
    sub-topic-4-1 --> tests_test_repo_py["tests/test_repo.py"]
    sub-topic-4-2["Per-Skill Test Modules"] --> skill_tests["tests/test_*.py"]
    sub-topic-4-3["Fixture Catalog"] --> fixtures_dir["tests/fixtures/"]
    
    tests_test_repo_py --> check_skills["Repo.test_eleven_skill_folders_at_the_root()"]
    tests_load_py --> load_func["load(folder, name)"]

    classDef default stroke:#000,fill:none;
```
*Sources: `tests/_load.py:1-16` [tests/_load.py:1-15](), `tests/test_repo.py:35-140` [tests/test_repo.py:35-139]()*

---

## 4.1 Test Harness & Module Loading

Because skill directories contain hyphens (e.g., `trader-scanner`), standard python imports cannot resolve them directly. The test harness provides `tests/_load.py` using `importlib.util` to dynamically load Python scripts from hyphenated folders [tests/_load.py:1-15](). 

Repository-level tests (`tests/test_repo.py`) enforce structural rules, validating that all eleven core skills exist at the root, frontmatter descriptions meet length requirements, safety rules ("not financial advice") are present, and no Python 3.9+ syntax or banned v1-only skills remain [tests/test_repo.py:35-139]().

For details, see [Test Harness & Module Loading](#4.1).

*Sources: `tests/_load.py:1-16` [tests/_load.py:1-15](), `tests/test_repo.py:35-140` [tests/test_repo.py:35-139]()*

---

## 4.2 Per-Skill Test Modules

Each trading pipeline stage and research component possesses a corresponding test script under `tests/`. These modules test unit operations such as chart parsing, risk check evaluations, stop/target generation, and Monte Carlo trade replays using isolated static fixtures.

For details, see [Per-Skill Test Modules](#4.2).

*Sources: `tests/test_repo.py:8-16` [tests/test_repo.py:8-16]()*

---

## 4.3 Fixture Catalog

The `tests/fixtures/` directory stores static payloads representing external market data, filings, and error cases. These include Yahoo Finance chart JSON, Stooq daily CSV files, SEC XBRL/XML filings, and gzipped historical bar archives. N/D (No Data) and edge-case malformed structures are also cataloged here to test resilience.

For details, see [Fixture Catalog](#4.3).

*Sources: `tests/test_repo.py:89-89` [tests/test_repo.py:89-89]()*

---

