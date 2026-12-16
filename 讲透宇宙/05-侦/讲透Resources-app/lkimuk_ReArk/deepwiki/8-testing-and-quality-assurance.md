<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 8 Testing and Quality Assurance · fetched 2026-11-16 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/Bridge.hap](samples/Bridge.hap)
- [samples/EasyHap-default-unsigned.app](samples/EasyHap-default-unsigned.app)
- [samples/contacts.hap](samples/contacts.hap)
- [samples/fpt-default-signed.app](samples/fpt-default-signed.app)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/tests/HyleAbcEvidenceTest.cpp](src/tests/HyleAbcEvidenceTest.cpp)

</details>



ReArk employs a comprehensive testing strategy to ensure the reliability, correctness, and quality of its various subsystems. This page provides a high-level overview of the test suite structure and the philosophy behind our testing approach, covering unit tests, integration tests, and smoke tests. Detailed information for each test category is provided in dedicated child pages.

Our testing framework is built primarily using Qt's testing capabilities and custom C++ test executables, supplemented by PowerShell scripts for end-to-end smoke tests. This multi-layered approach allows for granular verification of individual components as well as validation of complex interactions between subsystems and external tools.

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()

## Test Suite Structure

The ReArk test suite is organized to reflect the application's architecture, with tests categorized by the scope of the components they cover.

### Backend Unit Tests

Unit tests focus on individual classes and functions, verifying their behavior in isolation. These tests are crucial for ensuring the correctness of core logic, command construction, output parsing, and data manipulation within the backend components. They are designed to be fast and deterministic, providing immediate feedback on code changes.

For details, see [Backend Unit Tests](#8.1).

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/HarmonyHapSignerTest.cpp:1-222]()

### Integration and Smoke Tests

Integration tests verify the interactions between multiple components or subsystems, ensuring they work together as expected. Smoke tests provide a high-level, end-to-end validation of critical workflows, often involving external dependencies like physical devices or third-party signing tools. These tests are vital for catching issues that arise from component interactions and for validating the overall stability of the application.

For details, see [Integration and Smoke Tests](#8.2).

Sources:
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()
- [src/tests/RunInstallSamplesSmoke.ps1:1-164]()

## Testing Philosophy

The testing philosophy in ReArk emphasizes:

*   **Early Detection:** Catching bugs as early as possible in the development cycle through comprehensive unit tests.
*   **Real-world Validation:** Using integration and smoke tests to simulate real-world scenarios, including interactions with HarmonyOS devices and signing tools.
*   **Maintainability:** Designing tests to be clear, concise, and easy to maintain, reflecting changes in the codebase.
*   **Automation:** Automating as many tests as possible to enable continuous integration and rapid feedback.

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()

## Test Components Overview

The following diagram illustrates the relationship between different test types and the ReArk components they target.

```mermaid
graph TD
    subgraph "ReArkTestSuite"
        A["BackendUnitTests"] --> B[HdcDeviceBackend]
        A --> C[UiAutomationBackend]
        A --> D[HarmonyPackageRewriter]
        A --> E[HarmonyHapSigner]
        A --> F[CommandRunner]
        A --> G[AgentSettings]

        H["IntegrationAndSmokeTests"] --> I[HyleAbcEvidenceTest]
        H --> J[AgentPromptContractTest]
        H --> K[DeviceRuntimeControllerTest]
        H --> L[InstallSamplesSmokeTest]
        H --> M[AbcEvidenceDump]
        H --> N[SampleFiles]
    end

    subgraph "ReArkCoreComponents"
        B -. "tests command parsing" .-> O[HdcDeviceBackend.cpp]
        C -. "tests layout parsing" .-> P[UiAutomationBackend.cpp]
        D -. "tests bundle rewrite" .-> Q[HarmonyPackageRewriter.cpp]
        E -. "tests signing commands" .-> R[HarmonyHapSigner.cpp]
        F -. "tests async lifecycle" .-> S[CommandRunner.cpp]
        G -. "tests request routing" .-> T[AgentSettings.cpp]

        L -. "full rewrite-sign-install loop" .-> O
        L -. "full rewrite-sign-install loop" .-> Q
        L -. "full rewrite-sign-install loop" .-> R
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
```
Title: "ReArk Test Suite Overview"

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/device/HdcDeviceBackend.cpp:1-554]()
- [src/device/HdcDeviceBackend.h:1-97]()
- [src/tests/HarmonyHapSignerTest.cpp:1-222]()
- [src/signing/HarmonyHapSigner.cpp:1-243]()
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()
- [src/tests/RunInstallSamplesSmoke.ps1:1-164]()

### Backend Unit Tests Summary

Unit test executables like `HdcDeviceBackendTest` rigorously check backend classes for correct command argument construction and output parsing. Similarly, `HarmonyHapSignerTest` validates signing and packing workflows while ensuring sensitive information is properly redacted.

For details, see [Backend Unit Tests](#8.1).

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/HarmonyHapSignerTest.cpp:1-222]()

### Integration and Smoke Tests Summary

Integration tests such as `HyleAbcEvidenceTest` verify package parsing against sample HAPs, while `InstallSamplesSmokeTest` performs a full rewrite-sign-install loop using PowerShell orchestration scripts.

For details, see [Integration and Smoke Tests](#8.2).

The following diagram illustrates the workflow of the `InstallSamplesSmokeTest`:

```mermaid
graph TD
    A["RunInstallSamplesSmoke.ps1"] --> B["ReadConfiguration"]
    B --> C["GetSecrets"]
    C --> D["InstallSamplesSmokeTest.exe"]
    D -- "Iterate HAP samples" --> E["SummarizeDecompiledPackage"]
    E --> F["RewritePackage"]
    F --> G["SignPackage"]
    G --> H["InstallOnDevice"]
    H -- "Report status" --> I["GenerateJsonReport"]
    I --> J["OutputReportFile"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Title: "InstallSamplesSmokeTest Workflow"

Sources:
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()
- [src/tests/RunInstallSamplesSmoke.ps1:1-164]()
- [src/device/HdcDeviceBackend.h:1-97]()
- [src/signing/HarmonyHapSigner.h:1-45]()

---

