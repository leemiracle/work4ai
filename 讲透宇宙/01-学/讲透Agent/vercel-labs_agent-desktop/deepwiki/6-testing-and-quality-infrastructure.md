<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 6 Testing and Quality Infrastructure · fetched 2026-11-13 -->

# Testing and Quality Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conformance/README.md](tests/conformance/README.md)
- [tests/e2e/run.sh](tests/e2e/run.sh)

</details>



The testing and quality infrastructure of `agent-desktop` provides a multi-layered verification framework ensuring uniform behavioral contracts across macOS (`AX`), Windows (`UIA`), and Linux (`AT-SPI`) platform adapters. The test suite spans platform-agnostic unit tests, conformance test harnesses, native end-to-end (E2E) interaction suites against dedicated fixture apps, platform capability probes, and release packaging verifications.

Sources:
- `tests/conformance/README.md:1-27` [tests/conformance/README.md:1-27]()
- `tests/e2e/run.sh:1-42` [tests/e2e/run.sh:1-42]()

```mermaid
graph TD
    sub5["Testing Layers"]
    sub5 --> Conf["Conformance Tests <br> tests/conformance/ref_action_contract.rs"]
    sub5 --> E2E["Native E2E Harnesses <br> tests/e2e/run.sh"]
    sub5 --> Probes["Capability Probes <br> probes/"]
    sub5 --> Pkg["Release Validation <br> check-npm-package.js"]
    
    Conf --> Adapter["PlatformAdapter Trait"]
    E2E --> Fixture["Fixture App <br> tests/fixture-app/build.sh"]
    Probes --> Native["OS Accessibility Trees"]
    Pkg --> Wrapper["npm Postinstall & Homebrew"]
```
Sources:
- `tests/conformance/README.md:1-13` [tests/conformance/README.md:1-13]()
- `tests/e2e/run.sh:29-61` [tests/e2e/run.sh:29-61]()

---

## 6.1. End-to-End Harnesses and Fixture Apps

The E2E testing framework executes real interactions against compiled desktop fixture applications using the compiled `agent-desktop` binary (`tests/e2e/run.sh:20`), macOS helper binaries (`tests/e2e/run.sh:17`), and FFI libraries (`tests/e2e/run.sh:21`). The test suite validates window management, exact snapshot namespace isolation, precise click/type event dispatch, multi-agent cursor overlays, and strict error contracts.

For details, see [End-to-End Harnesses and Fixture Apps](#6.1).

Sources:
- `tests/e2e/run.sh:1-42` [tests/e2e/run.sh:1-42]()
- `tests/e2e/run.sh:58-65` [tests/e2e/run.sh:58-65]()

---

## 6.2. Probes and Capability Matrices

Platform capability investigation suites (`probes/windows` and `probes/linux`) capture telemetry and verify low-level OS behaviors before writing high-level adapter code. These suites evaluate native tree performance, scroll ladders, UI automation patterns, process ownership constraints, and private file storage hardening rules (such as Windows ACL enforcement and directory junctions). Probe findings dictate the implementation boundaries of the `PlatformAdapter` trait.

For details, see [Probes and Capability Matrices](#6.2).

Sources:
- `tests/conformance/README.md:47-67` [tests/conformance/README.md:47-67]()

---

## 6.3. npm Package Tests and Release Validation

Release validation guarantees that distribution artifacts function identically to workspace builds. This layer includes npm package integrity checks via `check-npm-package.js`, postinstall binary downloading and verification tests, wrapper script validations, fallback launchers, and Homebrew installation pathways. It ensures strict adherence to environment overrides and proper permissions upon extraction.

For details, see [npm Package Tests and Release Validation](#6.3).

Sources:
- `tests/e2e/run.sh:34-41` [tests/e2e/run.sh:34-41]()

---

