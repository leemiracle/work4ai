<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 6 CI/CD & Developer Tooling · fetched 2026-11-16 -->

# CI/CD & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/CppUTest.yml](.github/workflows/CppUTest.yml)
- [.github/workflows/arduino-lint.yml](.github/workflows/arduino-lint.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/spell-check.yml](.github/workflows/spell-check.yml)
- [library.properties](library.properties)
- [package.json](package.json)

</details>



This section provides an overview of the automated pipelines and local development utilities used to maintain the **BresserWeatherSensorReceiver** library. The project leverages GitHub Actions for continuous integration and a suite of local scripts to streamline compilation and hardware testing.

## GitHub Actions Workflows

The repository includes a comprehensive CI suite that validates code quality, cross-platform compatibility, and documentation accuracy on every push to the `main` branch.

### Automated Pipelines Overview

| Workflow | Purpose | Key Tools |
| :--- | :--- | :--- |
| **CI** | Multi-board compilation matrix | `arduino-cli` |
| **CppUTest** | Unit testing and code coverage | `cpputest`, `lcov`, `Coveralls` |
| **Doxygen** | API documentation & `keywords.txt` | `doxygen`, `xsltproc` |
| **Arduino-lint** | Library structure compliance | `arduino-lint-action` |
| **Spell Check** | Static analysis of text/comments | `codespell` |

### CI Workflow (Compilation Matrix)
The primary CI pipeline [ .github/workflows/CI.yml:1-10 ]() ensures that the library and its examples compile correctly across a wide range of hardware architectures, including ESP32, ESP8266, and RP2040 [ .github/workflows/CI.yml:15-34 ](). It dynamically manages library dependencies such as `RadioLib`, `MQTT`, and `WiFiManager` [ .github/workflows/CI.yml:113-128 ]() to simulate a clean user environment.

For details, see [GitHub Actions Workflows](#6.1).

**Sources:** [ .github/workflows/CI.yml:1-153 ](), [ library.properties:10-10 ]()

---

## VS Code & Local Developer Tools

Local development is supported by a set of scripts and configuration files located in the `.vscode/` and `scripts/` directories. These tools are designed to bridge the gap between the IDE and the hardware.

### Tooling Architecture

The following diagram illustrates how local scripts interact with the codebase and hardware during the development cycle.

**Development Tooling Flow**
```mermaid
graph LR
    subgraph "Local Environment"
        VS["VS Code (tasks.json)"] --> ACR["arduino-compile-runner.sh"]
        ACR --> ACW["arduino-cli-wrapper.sh"]
        ACW --> ACH["arduino_compile_helper.py"]
    end

    subgraph "Hardware Interaction"
        SL["serial_logger.py"] --- HW["Target Board"]
        SRM["serial_reset_monitor.py"] --- HW
    end

    subgraph "External Integration"
        DUD["datacake_uplink_decoder.js"] --- MQTT["MQTT Broker"]
        R2T["raindata2test.pl"] --- UT["Unit Tests"]
    end
```

### Key Utilities
*   **Compilation Helpers**: A chain of scripts (`arduino-compile-runner.sh`, `arduino-cli-wrapper.sh`, and `arduino_compile_helper.py`) automates the `arduino-cli` commands for different board configurations.
*   **Serial Management**: `serial_logger.py` and `serial_reset_monitor.py` provide robust alternatives to the standard Arduino Serial Monitor, specifically tailored for long-term logging and debugging.
*   **Data Integration**:
    *   `scripts/datacake_uplink_decoder.js`: Provides a payload decoder for the Datacake IoT platform.
    *   `scripts/raindata2test.pl`: A Perl script used to transform raw sensor captures into test vectors for the `RainGauge` unit tests.

For details, see [VS Code & Local Developer Tools](#6.2).

**Sources:** [ package.json:1-36 ](), [ .github/workflows/CppUTest.yml:40-43 ]()

---

## Testing & Documentation

The project maintains a strict relationship between code changes and documentation updates.

### Documentation Pipeline
The Doxygen workflow [ .github/workflows/doxygen.yml:1-35 ]() performs two critical tasks:
1.  **API Reference**: Generates HTML documentation from source comments and deploys it to GitHub Pages.
2.  **Arduino IDE Integration**: Uses `xsltproc` and a custom stylesheet (`doxygen2keywords.xsl`) to transform Doxygen XML output into a `keywords.txt` file [ .github/workflows/doxygen.yml:22-28 ](), ensuring syntax highlighting in the Arduino IDE is always up to date.

### Unit Testing
Unit tests are executed using the CppUTest framework. The `CppUTest.yml` workflow [ .github/workflows/CppUTest.yml:3-11 ]() runs these tests and generates a coverage report via `lcov`, which is then uploaded to Coveralls to track testing progress over time [ .github/workflows/CppUTest.yml:46-50 ]().

**CI/CD Entity Mapping**
```mermaid
graph TD
    subgraph "GitHub Actions (CI Space)"
        CI_YML["CI.yml"]
        CPP_YML["CppUTest.yml"]
        DOX_YML["doxygen.yml"]
    end

    subgraph "Code Entities (Source Space)"
        LIB_PROP["library.properties"]
        DOXYFILE["Doxyfile"]
        TEST_MK["test/Makefile"]
    end

    CI_YML -->|Validates| LIB_PROP
    CPP_YML -->|Executes| TEST_MK
    DOX_YML -->|Processes| DOXYFILE
```

**Sources:** [ .github/workflows/doxygen.yml:1-35 ](), [ .github/workflows/CppUTest.yml:1-52 ]()

---

