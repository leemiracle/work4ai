<!-- source: DeepWiki mcp.deepwiki.com · repo boricj/ghidra-delinker-extension · page 5 Testing & CI · fetched 2026-11-16 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/collect-test-reports.yml](.github/workflows/collect-test-reports.yml)
- [.github/workflows/pr-conventional-commits.yaml](.github/workflows/pr-conventional-commits.yaml)
- [.github/workflows/spotless.yaml](.github/workflows/spotless.yaml)
- [.vscode/settings.json](.vscode/settings.json)
- [src/test/java/ghidra/DelinkerIntegrationTest.java](src/test/java/ghidra/DelinkerIntegrationTest.java)

</details>



The testing and continuous integration infrastructure of the `ghidra-delinker-extension` ensures robust validation of delinking correctness, symbol exporting, and relocation synthesis across multiple supported Ghidra versions and target architectures. The test suite combines automated integration test harnesses, binary reference fixtures, architecture-specific corner-case suites, and GitHub Actions workflows to maintain code quality, formatting, and release hygiene.

For details on specific subsystems, refer to the child pages:
- [Integration Test Harness](#5.1)
- [Test Programs and Reference Fixtures](#5.2)
- [Architecture and Synthetic Tests](#5.3)
- [CI/CD Pipelines](#5.4)

```mermaid
graph TD
    TestSystem["Testing & CI Infrastructure"] --> Harness["DelinkerIntegrationTest\n[src/test/java/ghidra/DelinkerIntegrationTest.java:95-176]()"]
    TestSystem --> CI["GitHub Actions Workflows\n[.github/workflows/build.yaml:1-80]()"]
    CI --> SpotlessCheck["Spotless Formatter\n[.github/workflows/spotless.yaml:1-33]()"]
    CI --> ReportCollector["Test Reporter\n[.github/workflows/collect-test-reports.yml:1-35]()"]
    Harness --> ApplicationLayout["IntegrationTestApplicationLayout\n[src/test/java/ghidra/DelinkerIntegrationTest.java:103-116]()"]
```
Sources: [`src/test/java/ghidra/DelinkerIntegrationTest.java:95-176](), [.github/workflows/build.yaml:1-80](), [.github/workflows/spotless.yaml:1-33](), [.github/workflows/collect-test-reports.yml:1-35]()

---

## 5.1 Integration Test Harness

The integration test harness is anchored by `[src/test/java/ghidra/DelinkerIntegrationTest.java]`, which extends Ghidra's `AbstractProgramBasedTest` framework. It configures a custom `IntegrationTestApplicationLayout` to register the delinker module within the test runtime, handles program database loading and upgrades via `PrivateDatabase`, and provides helper utilities for memory block querying and object file assertions across COFF, ELF, and OMF formats.

For a comprehensive breakdown of the test lifecycle, database management, and format assertion helpers, see [Integration Test Harness](#5.1).

Sources: [`src/test/java/ghidra/DelinkerIntegrationTest.java:33-194]()

---

## 5.2 Test Programs and Reference Fixtures

To verify end-to-end relocation and export accuracy, the extension utilizes sample reference programs such as `ascii-table`, `integer-parsing`, and `freelist-allocator`. These programs are compiled into stripped binaries, processed through Ghidra databases, delinked, and checked against expected reference object files across multiple object formats (ELF, COFF, OMF) and target architectures.

For more information on the fixtures and sample program layouts, see [Test Programs and Reference Fixtures](#5.2).

---

## 5.3 Architecture and Synthetic Tests

Specialized unit and integration tests target intricate architecture-specific behaviors and edge cases, such as MIPS `HI16`/`LO16` relocation pairing, branch delay slots, and synthetic COFF/OMF record generation. These tests use dedicated assertion matchers (such as `Expect*` relocation verification classes) to assert exact relocation records and fixups.

For details on architecture corner cases and assertion classes, see [Architecture and Synthetic Tests](#5.3).

---

## 5.4 CI/CD Pipelines

Automation is managed via GitHub Actions workflows defined in the `.github/workflows/` directory. The main build pipeline (`[.github/workflows/build.yaml]`) coordinates building the extension across a matrix of Ghidra versions (`12.0.4` through `12.1.4`), running Gradle tests under `xvfb`, verifying code formatting with Spotless (`[.github/workflows/spotless.yaml]`), enforcing conventional commits (`[.github/workflows/pr-conventional-commits.yaml]`), and generating automated releases using `git-cliff`.

For details on the job matrices, artifact uploads, and release orchestration, see [CI/CD Pipelines](#5.4).

Sources: [`.github/workflows/build.yaml:1-80](), [.github/workflows/spotless.yaml:1-33](), [.github/workflows/pr-conventional-commits.yaml:1-15]()

---

