<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 5 HAP Signing and Package Rewriting · fetched 2026-11-16 -->

# HAPSigning and Package Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/device/HarmonyPackageRewriter.cpp](src/device/HarmonyPackageRewriter.cpp)
- [src/device/HarmonyPackageRewriter.h](src/device/HarmonyPackageRewriter.h)
- [src/signing/HarmonyHapSigner.cpp](src/signing/HarmonyHapSigner.cpp)
- [src/signing/HarmonyHapSigner.h](src/signing/HarmonyHapSigner.h)
- [src/tests/HarmonyHapSignerTest.cpp](src/tests/HarmonyHapSignerTest.cpp)
- [src/tests/HarmonyPackageRewriterTest.cpp](src/tests/HarmonyPackageRewriterTest.cpp)
- [src/tests/InstallSamplesSmokeTest.cpp](src/tests/InstallSamplesSmokeTest.cpp)
- [src/tests/RunInstallSamplesSmoke.ps1](src/tests/RunInstallSamplesSmoke.ps1)

</details>



The signing and package modification subsystem provides the core infrastructure for altering HarmonyOS application identities and binary strings. This capability is essential for bypassing signature verification, enabling debugging on unauthorized devices, and performing "verifier patching" during security analysis.

## Overview of the Rewriting Pipeline

ReArk implements a comprehensive **Unpack → Patch → Repack → Sign** lifecycle. This allows a user to take a production HAP/APP, modify its `bundleName` or internal ABC strings, and produce a new package that can be installed on a development device using a personal or debug certificate.

### System Interaction Diagram

The following diagram illustrates how the different entities interact during a typical package modification workflow.

"Package Modification Workflow"
```mermaid
sequenceDiagram
    participant UI as "SigningController / QML"
    participant RW as "HarmonyPackageRewriter"
    participant SG as "HarmonyHapSigner"
    participant CR as "CommandRunner (External Tools)"

    UI->>RW: rewriteBundleIdentity(request)
    activate RW
    Note over RW: Unpack HAP to Temp Dir
    RW->>RW: Patch module.json & pack.info
    RW->>RW: Patch ABC Identity Strings
    RW->>SG: packCommand(packingRequest)
    SG-->>RW: Return CommandRequest (app_packing_tool.jar)
    RW->>CR: Execute Packing
    CR-->>RW: CommandResult (Repacked HAP)
    deactivate RW
    RW-->>UI: HarmonyBundleRewriteResult

    UI->>SG: signCommand(signingRequest)
    activate SG
    SG-->>UI: Return CommandRequest (hap-sign-tool.jar)
    deactivate SG
    UI->>CR: Execute Signing
    CR-->>UI: CommandResult (Signed HAP)
```

**Sources:**
- `HarmonyPackageRewriter::rewriteBundleIdentity` [src/device/HarmonyPackageRewriter.cpp:62-63]()
- `HarmonyHapSigner::packCommand` [src/signing/HarmonyHapSigner.cpp:136-178]()
- `HarmonyHapSigner::signCommand` [src/signing/HarmonyHapSigner.cpp:91-134]()

---

## HarmonyHapSigner: Signing and Packing

The `HarmonyHapSigner` class serves as a command factory for the official HarmonyOS SDK tools. It abstracts the complexities of Java runtime resolution and command-line argument construction for `hap-sign-tool.jar` and `app_packing_tool.jar`.

Key responsibilities include:
*   **Java Resolution:** Locating a suitable Java runtime via bundled plugins, `JAVA_HOME`, or the system `PATH` [src/signing/HarmonyHapSigner.cpp:201-202]().
*   **Security:** Redacting sensitive passwords (`-keystorePwd`, `-keyPwd`) from logs and result summaries to prevent accidental exposure [src/signing/HarmonyHapSigner.cpp:56-78]().
*   **Command Construction:** Building `HarmonyHapSigningRequest` and `HarmonyHapPackingRequest` objects into executable `CommandRequest` structures [src/signing/HarmonyHapSigner.h:8-30]().

For details on tool resolution and command flags, see [HarmonyHapSigner: Signing and Packing](#5.1).

**Sources:**
- `HarmonyHapSigner` Class [src/signing/HarmonyHapSigner.h:32-43]()
- `HarmonyHapSigningRequest` Struct [src/signing/HarmonyHapSigner.h:8-22]()
- `redactedArguments` Function [src/signing/HarmonyHapSigner.cpp:56-67]()

---

## HarmonyPackageRewriter: Bundle Identity and ABC String Patching

`HarmonyPackageRewriter` handles the structural modification of HarmonyOS packages. It performs deep patching of both metadata and binary files to ensure consistency after an identity change.

*   **Bundle Identity Patching:** Modifies `module.json`, `pack.info`, and `pkgcontextinfo.json` while simultaneously updating the bundle name stored within `.abc` files to prevent runtime mismatches [src/device/HarmonyPackageRewriter.cpp:42-48]().
*   **ABC String Rewriting:** Supports `rewriteAbcString`, which allows for in-place replacement of strings within the Ark Bytecode (ABC) files. This is often used to change API endpoints, encryption keys, or logic flags [src/device/HarmonyPackageRewriter.h:64-65]().
*   **Safety:** Implements `safeOutputPath` to prevent directory traversal attacks during the unpacking phase [src/device/HarmonyPackageRewriter.cpp:92-108]().

For details on the ABC patching logic and JSON metadata updates, see [HarmonyPackageRewriter: Bundle Identity and ABC String Patching](#5.2).

**Sources:**
- `HarmonyPackageRewriter` Class [src/device/HarmonyPackageRewriter.h:60-66]()
- `HarmonyBundleRewriteRequest` Struct [src/device/HarmonyPackageRewriter.h:10-23]()
- `patchKindName` Mapping [src/device/HarmonyPackageRewriter.cpp:66-80]()

---

## SigningController and Signing Settings

The `SigningController` acts as the bridge between the UI and the underlying signing/rewriting logic. It manages the user's signing materials and provides feedback on the validity of the configuration.

*   **Material Inspection:** Uses `SigningMaterialInspector` to validate `.p12` keystores, `.p7b` profiles, and `.cer` certificates, ensuring they are not expired and are authorized for the target device's UDID [src/tests/HarmonyHapSignerTest.cpp:138-160]().
*   **Persistence:** Manages `SigningSettings` to store paths and aliases across application sessions.
*   **UI Feedback:** Provides status summaries to the `SettingsPage`, indicating whether the current configuration is "Ready" or "Incomplete".

For details on material validation and the QML interface, see [SigningController and Signing Settings](#5.3).

**Sources:**
- `SigningSettings` Integration [src/tests/InstallSamplesSmokeTest.cpp:2]()
- `SigningMaterialInspector` Usage [src/tests/HarmonyHapSignerTest.cpp:2]()

---

## Testing and Verification

The subsystem includes a robust suite of tests to ensure that repacked and resigned HAPs remain valid and installable.

| Test Component | Purpose |
| :--- | :--- |
| `HarmonyHapSignerTest` | Validates command-line generation and password redaction [src/tests/HarmonyHapSignerTest.cpp:1-137](). |
| `HarmonyPackageRewriterTest` | Tests ABC string patching and bundle identity modification using sample HAPs [src/tests/HarmonyPackageRewriterTest.cpp:1-92](). |
| `InstallSamplesSmokeTest` | An end-to-end integration test that rewrites, signs, and installs packages on a physical device [src/tests/InstallSamplesSmokeTest.cpp:1-105](). |
| `RunInstallSamplesSmoke.ps1` | A PowerShell driver for running large-scale installation smoke tests [src/tests/RunInstallSamplesSmoke.ps1:1-18](). |

**Sources:**
- `reark_harmony_package_rewriter_test` Entry [src/tests/HarmonyPackageRewriterTest.cpp:48-55]()
- `InstallSamplesSmokeTest` Logic [src/tests/InstallSamplesSmokeTest.cpp:87-105]()

---

