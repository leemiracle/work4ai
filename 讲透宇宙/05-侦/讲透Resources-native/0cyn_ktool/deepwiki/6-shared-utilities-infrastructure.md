<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · page 6 Shared Utilities & Infrastructure · fetched 2026-11-16 -->

# Shared Utilities & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [src/ktool/util.py](src/ktool/util.py)
- [src/lib0cyn/log.py](src/lib0cyn/log.py)

</details>



The purpose of this page is to provide a high-level overview of cross-cutting helpers, logging frameworks, error handling mechanisms, continuous integration (CI), testing suites, and project documentation within the `ktool` codebase. 

As a parent page, this document summarizes the infrastructure layer and links to detailed child pages for deeper technical exploration.

---

## 6.1 Utilities, Logging & Error Handling

The infrastructure layer relies on helper modules that provide foundational services across `ktool` packages. File type identification is handled by `detect_filetype()` in `src/ktool/util.py:174-188`, which inspects magic bytes and headers to return a `FileType` enum (such as `MachOFileType`, `FatMachOFileType`, or `KCacheFileType`) [src/ktool/util.py:165-172]. Concurrent processing is managed via the `Queue` and `QueueItem` classes utilizing `concurrent.futures.ThreadPoolExecutor` [src/ktool/util.py:81-111]. Terminal formatting and syntax highlighting for JSON, XML, and YAML utilize `pygments` [src/ktool/util.py:31-40, 113-127]. Runtime behavior can be tuned globally via the `opts` and `ignore` configuration classes [src/ktool/util.py:70-80].

Logging is decoupled from Python's standard logging library through a custom `log` class defined in `src/lib0cyn/log.py:39-120`. It supports granular `LogLevel` thresholds ranging from `NONE` to `DEBUG_TOO_MUCH` [src/lib0cyn/log.py:23-33] and performs stack-frame introspection via `log.line()` to automatically log originating file names, line numbers, and calling functions [src/lib0cyn/log.py:63-71]. Error handling primitives, such as `MalformedMachOException`, are centralized to manage corrupt or unexpected binary structures [src/ktool/util.py:25, 129-136].

For details, see [Utilities, Logging & Error Handling](#6.1).

Title: "Infrastructure Utilities and Logging Architecture"
```mermaid
graph TD
    A["Input File Stream"] --> B["detect_filetype() src/ktool/util.py:174"]
    B --> C["FileType Enum src/ktool/util.py:165"]
    D["Queue Execution src/ktool/util.py:87"] --> E["ThreadPoolExecutor src/ktool/util.py:105"]
    F["Log Message Call"] --> G["log.debug() src/lib0cyn/log.py:73"]
    G --> H["log.line() Inspection src/lib0cyn/log.py:63"]
    H --> I["Formatted Output src/lib0cyn/log.py:49"]
```
Sources: [src/ktool/util.py:87-188](), [src/lib0cyn/log.py:23-119]()

---

## 6.2 Testing & CI

Automated testing and continuous integration are driven by GitHub Actions workflows [.github/workflows/tests.yml:1-102] and a `ninja`-based build system for test fixtures [.github/workflows/tests.yml:45]. The test suite executes across multiple Python versions (Python 3.8 through 3.11 for unit tests, and Python 3.6 through 3.11 for binary integration tests) [.github/workflows/tests.yml:22-28, 52-60].

The CI pipeline divides verification into two primary matrices:
1. **Unit Tests**: Executes `pytest tests/unit.py` with `PYTHONPATH` set to `src/` [.github/workflows/tests.yml:48].
2. **Binary Tests**: Validates CLI operations including `ktool insert`, `ktool edit`, `ktool lipo`, `ktool dump`, and `ktool symbols` against compiled test binaries [.github/workflows/tests.yml:50-101].

For details, see [Testing & CI](#6.2).

Title: "CI Pipeline and Test Execution Flow"
```mermaid
graph TD
    A["GitHub Actions Workflow .github/workflows/tests.yml:1"] --> B["unit-tests matrix .github/workflows/tests.yml:20"]
    A --> C["bin-tests matrix .github/workflows/tests.yml:50"]
    B --> D["ninja -C tests .github/workflows/tests.yml:45"]
    D --> E["pytest tests/unit.py .github/workflows/tests.yml:48"]
    C --> F["ktool insert/edit/lipo .github/workflows/tests.yml:78"]
    C --> G["ktool dump/symbols .github/workflows/tests.yml:93"]
```
Sources: [.github/workflows/tests.yml:1-101]()

---

## 6.3 Documentation & Project Meta

Project metadata, build configurations, and user-facing documentation are maintained alongside the codebase. Sphinx is configured within the `docs/` directory to build comprehensive API references and user guides, supporting integration with ReadTheDocs. Project distribution settings, dependencies (managed via Poetry), and licensing files establish the metadata backbone for `ktool`.

For details, see [Documentation & Project Meta](#6.3).

Title: "Project Meta and Documentation Layout"
```mermaid
graph TD
    A["Project Repository Root"] --> B["docs/source Sphinx Documentation"]
    A --> C["pyproject.toml / Poetry Packaging"]
    A --> D["LICENSE & Metadata"]
    B --> E["ReadTheDocs Hosting"]
```
Sources: [.github/workflows/tests.yml:41](), [src/ktool/util.py:7-10]()

---

