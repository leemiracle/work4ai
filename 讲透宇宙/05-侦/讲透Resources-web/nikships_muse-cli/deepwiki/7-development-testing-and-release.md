<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 7 Development, Testing and Release · fetched 2026-11-16 -->

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides an overview of the contributor workflow, test strategies, continuous integration and delivery pipelines, and the marketing site deployment for `muse-cli`. 

As a PARENT page, this section outlines the high-level architecture of testing, release engineering, and site hosting. For deep technical details, refer to the following child pages:
- [Python Test Suite](#7.1)
- [Versioning, CI and Publishing](#7.2)
- [Marketing Site and Assets](#7.3)

Sources: [AGENTS.md:1-134](), [pyproject.toml:1-92]()

---

## 7.1 Python Test Suite

The test suite relies on Python's built-in `unittest` framework and `unittest.mock` utilities [AGENTS.md:84](). Tests are isolated and do not execute real network requests against muse.ai; instead, network calls and the `Gateway` client are mocked [AGENTS.md:84](). 

For full details on test layout, mocking strategies, and test coverage across modules like `cli.py`, `chat.py`, `gateway.py`, `browsers.py`, `media.py`, and `skill.py`, see [Python Test Suite](#7.1).

```mermaid
graph TD
    sub5["Test Execution Space"]
    sub5 --> unittest["unittest Framework"]
    unittest --> discover["python -m unittest discover -s tests -v"]
    discover --> testChat["tests.test_chat"]
    discover --> testMedia["tests.test_media"]
    discover --> testRelease["tests.test_release"]
    
    sub6["Mocking Strategy"]
    sub6 --> mockGateway["Gateway Client Mocking"]
    sub6 --> mockNetwork["Network Isolation"]
```
*Figure 7.1: Test Suite Architecture mapping Python test commands to execution modules.*

Sources: [AGENTS.md:78-95]()

---

## 7.2 Versioning, CI and Publishing

Release version management is automated via scripts and GitHub Actions workflows [AGENTS.md:50](). Packaging uses `hatchling` as the build backend, configured via `pyproject.toml` [pyproject.toml:1-3](), while version numbers are sourced directly from `src/muse_cli/__init__.py` [AGENTS.md:47]().

For detailed information regarding release scripts (`scripts/bump_version.py`), throwaway repository testing (`tests/test_release.py`), publishing workflows, and packaging metadata, see [Versioning, CI and Publishing](#7.2).

```mermaid
graph TD
    sub7["Versioning & Release Space"]
    sub7 --> bump["scripts/bump_version.py"]
    sub7 --> testReleaseScript["tests/test_release.py"]
    sub7 --> pyproj["pyproject.toml"]
    sub7 --> initVer["src/muse_cli/__init__.py"]
    
    sub8["CI/CD Pipeline"]
    sub8 --> pubWorkflow["GitHub Actions publish workflow"]
    pubWorkflow --> wheelBuild["Hatchling Wheel & SDist Build"]
    pubWorkflow --> pypiPublish["PyPI Publication"]
```
*Figure 7.2: Versioning and Publishing entity workflow.*

Sources: [AGENTS.md:47-50](), [pyproject.toml:1-92]()

---

## 7.3 Marketing Site and Assets

The project includes a static landing page and associated media assets designed for project presentation and hosted on Firebase Hosting under the project ID `muse-cli-web` [AGENTS.md:57](). 

For details regarding `site/index.html`, visual media assets, Firebase configuration (`firebase.json`, `.firebaserc`), and deployment procedures, see [Marketing Site and Assets](#7.3).

Sources: [AGENTS.md:57-58]()

---

