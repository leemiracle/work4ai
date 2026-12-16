<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 7 Development, Testing and Release · fetched 2026-11-13 -->

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)
- [src/phone_harness/admin.py](src/phone_harness/admin.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the contributor workflow for `phone-harness`, focusing on validation, diagnostic tooling, testing infrastructure, and packaging pipelines. It serves as a parent guide connecting core contribution practices to detailed child pages.

For deep technical specifications on testing, fakes, and harness mocks, see [Test Suite and Fakes](#7.1). For details on build configurations, Hatchling targets, and OIDC PyPI publishing, see [Packaging and CI/CD](#7.2).

Sources: `[pyproject.toml:1-53]()`, `[.github/workflows/ci.yml:1-68]()`, `[src/phone_harness/admin.py:1-45]()`

---

## Contributor Validation and Diagnostics
Local development and environment validation are managed through the diagnostic ladder implemented in `src/phone_harness/admin.py`. When developers run `--doctor`, the harness evaluates system dependencies, permissions, and active device sessions depending on the target platform (`ios` or `android`).

The function `run_doctor()` [src/phone_harness/admin.py:23-37]() acts as the entry point, routing execution to `_doctor_ios()` [src/phone_harness/admin.py:69-129]() or `_doctor_android()` [src/phone_harness/admin.py:138-168](). Individual checks use `_check()` [src/phone_harness/admin.py:11-17]() to record diagnostic outcomes and flag fatal issues against a global failure list.

```mermaid
graph TD
    UserCLI["phone-harness --doctor"] --> RunDoctor["run_doctor() in admin.py"]
    RunDoctor --> PlatformCheck{Platform?}
    PlatformCheck -->|iOS| DoctorIOS["_doctor_ios()"]
    PlatformCheck -->|Android| DoctorAndroid["_doctor_android()"]
    DoctorIOS --> PyObjCCheck["Quartz, Vision, AppKit checks"]
    DoctorIOS --> PermCheck["AXIsProcessTrusted() & Screen Recording"]
    DoctorIOS --> MirrorCheck["mirror.find_window()"]
    DoctorAndroid --> ADBCheck["shutil.which(adb)"]
    DoctorAndroid --> PhoneState["android.Android().send('session.state')"]
```
*Diagram 1: Diagnostic Execution Routing from CLI Entry to Code Entities*

Sources: `[src/phone_harness/admin.py:11-168]()`

---

## Test Suite and Fakes Overview
The testing architecture validates system behavior across Linux, macOS, and Windows without requiring dedicated physical devices in all CI pipelines. Unit tests rely on fake server implementations (`FakeCloud`, `FakeControl`, `FakePostHog`), stubbed adb execution scripts, and mock transport contracts.

For details on pytest layout, conftest fixtures, network watchers, browser recorders, and mock backends, see [Test Suite and Fakes](#7.1).

Sources: `[.github/workflows/ci.yml:32-68]()`

---

## Packaging, CI/CD, and Release Workflow
Package distribution is defined via `pyproject.toml` using the `hatchling` build backend [pyproject.toml:37-39](). Hatchling targets manage wheel generation, sdist inclusions, and package layouts, explicitly bundling assets such as `SKILL.md` and `agent_helpers.py` directly into the package structure [pyproject.toml:41-53]().

Continuous Integration is enforced via GitHub Actions (`.github/workflows/ci.yml`), which executes OS-matrix builds, plugin typechecking, CLI smoke tests, and framework-isolation checks [.github/workflows/ci.yml:1-68](). Releases are finalized through OIDC trusted publishing in `.github/workflows/publish.yml` [,.github/workflows/publish.yml:1-38]().

```mermaid
graph TD
    GitTag["Git Push Tag [0-9].[0-9].[0-9]"] --> CIWorkflow["publish.yml"]
    CIWorkflow --> BuildJob["build job: python -m build"]
    BuildJob --> VersionCheck["Verify pyproject.toml version match"]
    VersionCheck --> ArtifactUpload["upload-artifact: dist/"]
    ArtifactUpload --> PublishJob["publish job: environment pypi"]
    PublishJob --> OIDCAuth["PyPI OIDC Token Exchange"]
    OIDCAuth --> PyPIPublish["pypa/gh-action-pypi-publish"]
```
*Diagram 2: Release Pipeline and Trusted Publishing Flow*

For detailed specifications on Hatchling build configurations, sdist include filters, CI matrix strategies, and OIDC publisher configurations, see [Packaging and CI/CD](#7.2).

Sources: `[pyproject.toml:1-54]`, `[.github/workflows/publish.yml:1-37]()`, `[.github/workflows/ci.yml:1-68]()`

---

