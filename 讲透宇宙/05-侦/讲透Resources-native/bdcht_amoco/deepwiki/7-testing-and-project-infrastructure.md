<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 7 Testing and Project Infrastructure · fetched 2026-11-16 -->

# Testing and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [amoco/system/baremetal/imx6.py](amoco/system/baremetal/imx6.py)
- [amoco/system/baremetal/psx.py](amoco/system/baremetal/psx.py)
- [amoco/system/fs/ufs.py](amoco/system/fs/ufs.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The testing and project infrastructure of `amoco` ensures code reliability, repeatable builds, continuous integration (CI), and up-to-date documentation. The codebase relies on standard Python packaging tools, `pytest` for test execution, Travis CI for automated verification, and Sphinx for documentation generation.

---

## 7.1. Test Suite Organization

The test suite is structured around modular test files covering different subsystems of the framework, including architecture decoding (`amoco.arch`), symbolic algebra (`amoco.cas`), system emulation (`amoco.system`), and user interface components (`amoco.ui`). Shared test setup, register fixtures, and binary sample discovery are centralized in `tests/conftest.py` [tests/conftest.py:1-124].

```mermaid
graph TD
    TestRoot["tests/"] --> Conftest["tests/conftest.py"]
    Conftest --> FixtureM["m() mapper fixture"]
    Conftest --> FixtureAmap["amap() module mapper"]
    Conftest --> FixtureRegs["Register fixtures: a, b, w, x, y, z, r"]
    Conftest --> FixtureSamples["samples session fixture"]
    Conftest --> FixtureX86["x86samples fixture"]
    TestRoot --> SampleCorpus["tests/samples/"]
```
*Figure 7.1: Test Suite Fixture and Sample Layout.*

For detailed information on test discovery, architecture-specific test files, conftest fixtures, and the sample binary corpus, see [Test Suite Organization](#7.1).

**Sources:**
- `tests/conftest.py` [tests/conftest.py:1-124]

---

## 7.2. Documentation and Packaging

Project metadata, dependencies, installation scripts, and continuous integration workflows tie the codebase together. Automated test execution and build validation are configured via `.travis.yml` [.travis.yml:1-16], specifying dependencies like `z3-solver` and `SQLAlchemy` [.travis.yml:7-11].

```mermaid
graph TD
    TravisCI[".travis.yml"] -->|Installs deps| Req["requirements.txt"]
    TravisCI -->|Installs Z3| Z3["z3-solver"]
    TravisCI -->|Installs DB| SQL["SQLAlchemy"]
    TravisCI -->|Runs setup| Setup["setup.py"]
    Setup -->|Executes tests| Pytest["pytest runner"]
```
*Figure 7.2: Continuous Integration Pipeline Structure.*

For detailed coverage of Sphinx documentation in `doc/`, packaging specifications in `setup.py`, licensing, and `.gitignore` configurations, see [Documentation and Packaging](#7.2).

**Sources:**
- `.travis.yml` [.travis.yml:1-16]

---

