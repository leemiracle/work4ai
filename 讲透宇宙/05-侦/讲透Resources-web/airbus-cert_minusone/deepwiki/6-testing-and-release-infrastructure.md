<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 6 Testing and Release Infrastructure · fetched 2026-11-16 -->

# Testing and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo_test.yml](.github/workflows/cargo_test.yml)
- [.github/workflows/js_build.yml](.github/workflows/js_build.yml)
- [.github/workflows/py_build.yml](.github/workflows/py_build.yml)

</details>



## Purpose and Scope

The testing and release infrastructure of `minusone` ensures correctness, stability, and automated distribution across its core language engines and consumer packages. The test architecture is divided into language-specific suites for JavaScript (`core/src/js/tests`) and PowerShell (`core/src/ps/tests`), verifying individual rule modules, helper macros, and complex end-to-end scenarios such as JSFuck deobfuscation. 

Release and integration workflows are automated using GitHub Actions and managed through containerized environments (`devenv` and Nix), compiling the core Rust engine, building WebAssembly (`minusonejs`), and packaging Python bindings (`pyminusone`).

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

```mermaid
graph TD
    A["GitHubActions"] -->|TriggeredByPush| B["cargo_test.yml"]
    A -->|TriggeredByPush| C["js_build.yml"]
    A -->|TriggeredByPush| D["py_build.yml"]
    B -->|RunsDevenvTest| E["RustCoreTests"]
    C -->|RunsJustJsBuild| F["MinusonejsWasm"]
    D -->|RunsJustPyBuild| G["PyminusonePackage"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Overview of Testing and CI Workflows*

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

---

## 6.1. JavaScript Test Suite

The JavaScript test suite validates the correctness of primitive evaluation, composite structures, control flow simulation, and expression reduction rules. Located under `core/src/js/tests`, it utilizes custom helper macros and file-based test cases for individual rule modules as well as complex end-to-end deobfuscation samples including JSFuck payloads.

For details, see [JavaScript Test Suite](#6.1).

Sources: [.github/workflows/cargo_test.yml:1-21]()

---

## 6.2. PowerShell Test Suite

The PowerShell test suite ensures that language-specific rules for strings, casts, comparisons, cmdlets, encoding, and control flow constructs correctly simplify obfuscated scripts. Located under `core/src/ps/tests`, it maps test coverage directly to individual rule modules within the PowerShell deobfuscation subsystem.

For details, see [PowerShell Test Suite](#6.2).

Sources: [.github/workflows/cargo_test.yml:1-21]()

---

## 6.3. CI/CD and Publishing

Continuous integration and publishing are driven by GitHub Actions workflows that execute cargo unit tests within a reproducible Nix/devenv environment, test WASM and Python package builds, and coordinate crate, npm, and PyPI distributions. 

- Cargo tests are executed via `devenv test` in [.github/workflows/cargo_test.yml:1-21]().
- JavaScript bindings (`minusonejs`) are built and tested using `just js build` inside [.github/workflows/js_build.yml:1-22]().
- Python bindings (`pyminusone`) are validated via `just py build` inside [.github/workflows/py_build.yml:1-22]().

For details, see [CI/CD and Publishing](#6.3).

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        W1["cargo_test.yml"]
        W2["js_build.yml"]
        W3["py_build.yml"]
    end
    
    subgraph "Infrastructure Layer"
        Nix["DevenvNixEnvironment"]
        Just["JustfileRecipes"]
    end

    W1 -->|Invokes| Nix
    W2 -->|Invokes| Nix
    W3 -->|Invokes| Nix
    Nix -->|Executes| Just
    Just -->|Builds| RustCore["CargoTestSuit"]
    Just -->|Builds| WasmPkg["minusonejs"]
    Just -->|Builds| PyPkg["pyminusone"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: CI/CD Pipeline Code Entities and Environment Mapping*

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

---

