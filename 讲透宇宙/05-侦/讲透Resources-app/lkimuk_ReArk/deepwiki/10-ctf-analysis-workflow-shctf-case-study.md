<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 10 CTF Analysis Workflow (SHCTF Case Study) · fetched 2026-11-16 -->

# CTF Analysis Workflow (SHCTF Case Study)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/shctf-analysis-path.md](docs/shctf-analysis-path.md)
- [samples/shctf.zip](samples/shctf.zip)
- [src/controller/UpdateController.cpp](src/controller/UpdateController.cpp)
- [src/controller/UpdateController.h](src/controller/UpdateController.h)
- [src/ui/qml/ReArk/SettingsWindow.qml](src/ui/qml/ReArk/SettingsWindow.qml)
- [src/ui/qml/ReArk/StartPage.qml](src/ui/qml/ReArk/StartPage.qml)
- [src/ui/qml/ReArk/UpdateWindow.qml](src/ui/qml/ReArk/UpdateWindow.qml)

</details>



This page documents the end-to-end methodology for analyzing HarmonyOS CTF (Capture The Flag) challenges using ReArk. It specifically focuses on the **SHCTF sample case study** [`samples/shctf.zip:1-1](), demonstrating how ReArk's static evidence extraction, AI-assisted script generation, and device runtime verification bridge the gap between binary analysis and flag recovery.

As a parent page, this section provides a high-level overview of the workflow. For detailed step-by-step guidance, refer to the child pages: **[Static Analysis Phase](#10.1)** and **[Dynamic Verification and Verifier Patching](#10.2)**.

Sources: [`docs/shctf-analysis-path.md:1-251](), [`samples/shctf.zip:1-1]()

---

## Overview of the Workflow

The analysis follows a structured pipeline designed to handle the unique constraints of the ArkTS (HarmonyOS) runtime, where source code may be obfuscated or unavailable, and logic is primarily contained within ABC (Ark Bytecode) files.

1. **Static Evidence Extraction**: Locating entry points and extracting cryptographic constants from ABC literals.
2. **Formula Reconstruction**: Mapping bytecode instructions to mathematical operations.
3. **Scripted Decoding**: Using Python to solve for the input without manual calculation errors.
4. **Device-Side Verification**: Installing the application and verifying the solution via `hilog` or file artifacts.
5. **Verifier Patching**: Modifying the binary to bypass complex input constraints for branch verification.

For high-level orchestration of these steps, see the `AgentController` which manages the tool pipeline `[src/controller/AgentController.cpp:65-68]()`.

Sources: [`docs/shctf-analysis-path.md:5-15](), [`src/controller/AgentController.cpp:65-68]()

---

## 1. Static Analysis Phase

The initial phase focuses on identifying the verification logic within the HAP package. In the SHCTF sample, the entry point is typically `Index.ets`, which handles UI events and triggers the encoding logic found in `encode.ets` `[docs/shctf-analysis-path.md:18-21]()`.

### Key Static Evidence Tools
ReArk provides specialized tools within the `AgentController` to extract evidence from the ABC file:
* `read_abc_literal`: Extracts hardcoded keys like the `secretKey` `[src/controller/AgentController.cpp:154-156]()`.
* `search_abc_strings`: Locates success/failure indicators (e.g., "口令正确！") `[src/controller/AgentController.cpp:157-159]()`.
* `analyze_abc_reference_flow`: Traces how user input flows from the UI into the `encode` function `[src/controller/AgentController.cpp:169-171]()`.

For a step-by-step guide on locating entry points, extracting constants, and reconstructing encoding formulas, see **[Static Analysis Phase](#10.1)**.

Sources: [`docs/shctf-analysis-path.md:18-35](), [`src/controller/AgentController.cpp:154-171]()

---

## 2. Dynamic Verification and Patching

Once a candidate password is recovered, it must be verified on a HarmonyOS device. This involves using the `DeviceRuntimeController` to install the HAP and simulate user interaction `[src/controller/DeviceRuntimeController.cpp:69-70]()`.

### Verification Methods
| Method | Description | Code Entity |
| :--- | :--- | :--- |
| **UI Automation** | Inputting the flag into the `Password` field and tapping "Check". | `UiAutomationBackend` `[src/device/UiAutomationBackend.h:17-18]()` |
| **Artifact Inspection** | Checking for files generated upon success (e.g., the `What` file). | `HdcDeviceBackend` `[src/device/HdcDeviceBackend.h:11-12]()` |
| **Log Monitoring** | Capturing `hilog` output for success signals. | `read_hilog` tool `[src/controller/AgentController.cpp:187-189]()` |

### The Verifier Patch Technique
If the flag is too long (e.g., 177 characters in SHCTF) to input reliably via shell, the `HarmonyPackageRewriter` can be used to patch the `secretKey` in the ABC file with a known value `[src/device/HarmonyPackageRewriter.h:13-14]()`. This allows researchers to verify that the "success" branch is reachable.

For details on device installation via HDC, UI automation input, and verifier patching, see **[Dynamic Verification and Verifier Patching](#10.2)**.

Sources: [`docs/shctf-analysis-path.md:132-175](), [`src/device/UiAutomationBackend.h:17-18](), [`src/device/HdcDeviceBackend.h:11-12](), [`src/device/HarmonyPackageRewriter.h:13-14]()

---

## System Mapping: Analysis to Code Entities

The following diagrams illustrate how analysis concepts map to specific classes and functions within the ReArk codebase.

### Diagram 1: Static Evidence Pipeline
This diagram bridges the natural language goal of "Extracting Constants" to the internal ABC evidence entities.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Identify Secret Key"]
        B["Extract Math Constants"]
        C["Trace Input Flow"]
    end

    subgraph "Code_Entity_Space"
        A --> E1["read_abc_literal"]
        B --> E2["search_abc_strings"]
        C --> E3["analyze_abc_reference_flow"]
        
        E1 --> DC["DecompilerController"]
        E2 --> DC
        E3 --> DC
        
        DC --> HD["HyleDecompiler"]
    end
    
    style DC stroke-width:2px
    style HD stroke-width:2px
```
**Title:** Static Evidence Extraction Pipeline
Sources: [`src/controller/AgentController.cpp:154-171](), [`src/controller/DecompilerController.h:53-54](), [`src/core/HyleDecompiler.h:5-6]()

### Diagram 2: Device Verification Lifecycle
This diagram maps the "Verification" workflow to the runtime backends and package manipulation logic.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Input["Input Password"]
        Check["Check Result"]
        Patch["Bypass Logic"]
    end

    subgraph "Code_Entity_Space"
        Input --> UI["UiAutomationBackend::tapRequest"]
        Check --> HDC["HdcDeviceBackend::hilogRequest"]
        Patch --> PR["HarmonyPackageRewriter::rewriteAbcString"]
        
        UI --> DRC["DeviceRuntimeController"]
        HDC --> DRC
        PR --> DRC
    end
```
**Title:** Device Runtime Verification and Patching Flow
Sources: [`src/device/UiAutomationBackend.cpp:17-18](), [`src/device/HdcDeviceBackend.cpp:11-12](), [`src/device/HarmonyPackageRewriter.cpp:13-14](), [`src/controller/DeviceRuntimeController.cpp:69-70]()

---

## SHCTF Case Study Summary

The SHCTF sample utilizes a custom modular encoding formula:
`encoded = ((39 * (c - 32) + 50) % 95) + 32` `[docs/shctf-analysis-path.md:80]()`.

A critical failure point in manual analysis is the conversion of hex constants like `0x1d4b42` (decimal `1919810`) `[docs/shctf-analysis-path.md:65]`. ReArk avoids this by using the `run_analysis_script` tool to execute Python-based decoding directly against extracted ABC evidence `[docs/shctf-analysis-path.md:102-115]()`.

### Analysis Checklist
1. **Locate** `encode(passwd) == secretKey` in the decompiled ABC `[docs/shctf-analysis-path.md:39]()`.
2. **Extract** `secretKey` (177 chars) using `read_abc_literal` `[docs/shctf-analysis-path.md:52]()`.
3. **Calculate** inverse modular elements via Python script `[docs/shctf-analysis-path.md:102-115]()`.
4. **Verify** via `DeviceRuntimeController` using either direct input or a patched HAP `[docs/shctf-analysis-path.md:165-174]()`.

Sources: [`docs/shctf-analysis-path.md:39-174](), [`src/controller/AgentController.cpp:117-120]()

---

