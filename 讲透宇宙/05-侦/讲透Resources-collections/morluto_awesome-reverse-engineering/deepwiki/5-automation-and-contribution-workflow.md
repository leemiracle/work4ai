<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · page 5 Automation and Contribution Workflow · fetched 2026-11-16 -->

# Automation and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resource-examples.yml](.github/workflows/resource-examples.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/resource-intake/hbc_fixture.js](examples/resource-intake/hbc_fixture.js)

</details>



## Purpose and Scope

This page provides a high-level overview of the repository's automation pipelines, validation checks, and contribution governance models. The automation stack ensures that all evidence artifacts, link references, and resource prerequisites remain functional across updates. For deep technical implementations, see the child pages:
- [CI: Resource Examples Workflow](#5.1)
- [Link Checking (links.yml and lychee.toml)](#5.2)
- [Prerequisite Test Suite](#5.3)
- [Contributing, Ownership and Templates](#5.4)

---

## 5.1 CI: Resource Examples Workflow

The continuous integration pipeline is defined in `.github/workflows/resource-examples.yml` [,.github/workflows/resource-examples.yml:1-58](). It triggers on pushes and pull requests affecting the catalog root, priority documents, intake verification suite, or test files [,.github/workflows/resource-examples.yml:3-18](). 

The workflow provisions a multi-runtime environment containing Python `3.11`, Java `17` (Temurin distribution), and Node `22` [,.github/workflows/resource-examples.yml:32-41](). It enforces prerequisite checks, installs system dependencies (`libusb-1.0-0`), executes pinned Python requirements, and runs bounded verification scripts before uploading evidence artifacts with a 30-day retention policy [,.github/workflows/resource-examples.yml:42-57]().

### Diagram: CI Execution Pipeline

```mermaid
graph TD
    Trigger[""GitHub push / pull_request""] -->|""paths filter""| Job[""Job: examples (ubuntu-latest)""]
    Job --> SetupPy[""actions/setup-python (3.11)""]
    Job --> SetupJava[""actions/setup-java (17)""]
    Job --> SetupNode[""actions/setup-node (22)""]
    SetupPy --> TestGate[""test_resource_prerequisites.py""]
    Job --> SysDep[""apt-get install libusb-1.0-0""]
    SysDep --> PipInstall[""pip install -r requirements.txt""]
    TestGate --> RunVerify[""verify.py --output RUNNER_TEMP""]
    PipInstall --> RunVerify
    RunVerify --> Upload[""actions/upload-artifact (resource-intake-evidence)""]

    sub-trigger["".github/workflows/resource-examples.yml""] -.-> Trigger
    sub-job["".github/workflows/resource-examples.yml:25-28""] -.-> Job
    sub-verify["".github/workflows/resource-examples.yml:49-49""] -.-> RunVerify
```
*Sources: [.github/workflows/resource-examples.yml:1-57]()*

For detailed breakdown of triggers, multi-runtime provisioning, and artifact retention, see [CI: Resource Examples Workflow](#5.1).

---

## 5.2 Link Checking (`links.yml` and `lychee.toml`)

Automated link validation ensures external references in the catalog and documentation remain active. Contributors and maintainers rely on periodic scans using the `lychee` link checker engine to flag dead URLs, redirects, or blocks.

Local validation can be executed directly via the CLI as described in contributor guides [CONTRIBUTING.md:29-33]():
```sh
lychee --no-progress README.md CONTRIBUTING.md 'docs/*.md'
```

For configuration schemas, exclusions, and HTTP status code handling (such as known `403` exceptions), see [Link Checking (links.yml and lychee.toml)](#5.2).

---

## 5.3 Prerequisite Test Suite

Before executing resource verification scripts, the test harness validates host requirements, dependency pins, and protocol-read resilience. The core entry point for this validation phase is `tests/test_resource_prerequisites.py`, which is executed as a pre-flight gate inside the CI workflow [,.github/workflows/resource-examples.yml:42-43]().

### Diagram: Prerequisite Validation Mapping

```mermaid
graph TD
    CI[""Resource Examples Workflow""] -->|""Calls unittest discover""| TestScript[""tests/test_resource_prerequisites.py""]
    TestScript --> PinAssert[""Dependency Pin Assertions""]
    TestScript --> JDKCheck[""JDK / Java Version Checks""]
    TestScript --> HermescFetch[""Hermesc Retrieval Verification""]
    TestScript --> ProtocolTest[""Trc1Server Protocol Resilience""]

    sub-ci["".github/workflows/resource-examples.yml:42-43""] -.-> CI
    sub-test[""tests/test_resource_prerequisites.py""] -.-> TestScript
```
*Sources: [.github/workflows/resource-examples.yml:42-43](), [tests/test_resource_prerequisites.py]*

For full assertions, environment checks, and protocol resilience tests, see [Prerequisite Test Suite](#5.3).

---

## 5.4 Contributing, Ownership and Templates

Contribution guidelines are established in `CONTRIBUTING.md` [CONTRIBUTING.md:1-39](). Submissions require concrete task descriptions, canonical links, commercial licensing disclosures, and host tool restrictions [CONTRIBUTING.md:5-12](). 

Entries must follow strict alphabetical ordering within their respective sections using the standard markdown format [CONTRIBUTING.md:13-17]():
```markdown
- [Project name](https://example.com/) - What it does and when someone would use it.
```

For complete submission rules, `CODEOWNERS` configurations, pull request templates, and asset conventions, see [Contributing, Ownership and Templates](#5.4).

Sources:
- [.github/workflows/resource-examples.yml:1-57]()
- [CONTRIBUTING.md:1-39]()

---

