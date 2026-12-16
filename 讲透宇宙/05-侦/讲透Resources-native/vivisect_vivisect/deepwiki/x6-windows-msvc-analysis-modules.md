<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · extra page Windows / MSVC Analysis Modules · fetched 2026-11-16 -->

# Windows / MSVC Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/vivisect/quickstart.rst](docs/vivisect/quickstart.rst)
- [envi/archs/amd64/vmcslookup.py](envi/archs/amd64/vmcslookup.py)
- [envi/bytesig.py](envi/bytesig.py)
- [envi/tests/test_bytesig.py](envi/tests/test_bytesig.py)
- [envi/tests/test_cli.py](envi/tests/test_cli.py)
- [vivisect/analysis/pe.py](vivisect/analysis/pe.py)
- [vivisect/tests/testapihooking.py](vivisect/tests/testapihooking.py)
- [vivisect/tests/testvampsigs.py](vivisect/tests/testvampsigs.py)
- [vivisect/vamp/__init__.py](vivisect/vamp/__init__.py)
- [vivisect/vamp/msvc/__init__.py](vivisect/vamp/msvc/__init__.py)
- [vivisect/vector.py](vivisect/vector.py)

</details>



This page covers the specialized analysis modules within Vivisect dedicated to the Windows platform and Microsoft Visual C++ (MSVC) artifacts. These modules extend the base `VivWorkspace` capabilities to handle PE-specific structures, exception handling mechanisms, and compiler-specific function signatures.

## PE-Specific Analysis

The PE analysis module focuses on parsing and labeling structures unique to the Portable Executable format that are not covered by the initial loader.

### Relocation Analysis
The module iterates through memory segments to identify `.reloc` sections [vivisect/analysis/pe.py:12-13](). It parses the base relocation blocks, creating `LOC_NUMBER` locations for the `Page RVA` and `Block Size` fields [vivisect/analysis/pe.py:28-35](). It then processes the individual relocation entries (Type/Offset pairs), marking them as 2-byte numbers [vivisect/analysis/pe.py:38-40]().

**Key Logic:**
*   Identifies segments where the `reloc_va` file metadata matches the segment virtual address [vivisect/analysis/pe.py:13-16]().
*   Names relocation chunks using the pattern `reloc_chunk_XXXXXXXX` [vivisect/analysis/pe.py:30]().

Sources: [vivisect/analysis/pe.py:1-47]()

---

## MSVC Signature Detection (Vamp)

Vivisect uses the **Vamp** framework to identify known function patterns. For MSVC, this is primarily used to identify statically linked runtime functions, security cookies, and exception handling prologs.

### Signature Implementation Space
The following diagram illustrates how the `envi.bytesig` engine is utilized by the MSVC analysis module to identify functions.

**Vamp Signature Matching Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify MSVC Runtime Function"]
        B["Handle Stack Cookies (GS)"]
        C["Identify SEH Handlers"]
    end

    subgraph "Code Entity Space"
        D["vivisect.analysis.ms.msvc"]
        E["envi.bytesig.SignatureTree"]
        F["vivisect.vamp.msvc.VisualStudioVamp"]
        G["vivisect.vamp.genSigAndMask()"]
    end

    A --> D
    B --> D
    C --> D
    D --> F
    F -- "inherits" --> E
    G -- "generates" --> E
```
Sources: [vivisect/vamp/msvc/__init__.py:1-63](), [vivisect/vamp/__init__.py:28-84](), [envi/bytesig.py:10-22]()

### MSVC Signature Sets
The `vivisect.vamp.msvc` module contains a hardcoded list of signatures (`sigs`) for common MSVC patterns [vivisect/vamp/msvc/__init__.py:8-52]().

| Function Name | Pattern Purpose | Supported Architectures |
| --- | --- | --- |
| `ntdll.seh3_prolog` | SEH version 3 setup | i386 [vivisect/vamp/msvc/__init__.py:9]() |
| `ntdll.seh4_prolog` | SEH version 4 setup | i386 [vivisect/vamp/msvc/__init__.py:11]() |
| `ntdll.gs_prolog` | Buffer security check (Stack Cookie) | i386 [vivisect/vamp/msvc/__init__.py:16]() |
| `ntdll._alloca_probe` | Stack allocation probe (chkstk) | i386, amd64 [vivisect/vamp/msvc/__init__.py:19-27]() |
| `ntdll.security_check_cookie` | GS cookie validation | i386, amd64 [vivisect/vamp/msvc/__init__.py:31-39]() |

### Signature Tree Mechanism
The `SignatureTree` class in `envi.bytesig` implements a byte-based decision tree [envi/bytesig.py:10-22](). 
*   **Masking**: Signatures can include an optional mask. During comparison, the candidate byte is logically ANDed with the mask byte before checking against the signature byte [envi/bytesig.py:15-18]().
*   **Relocation Handling**: When generating signatures from an existing workspace via `genSigAndMask`, Vivisect automatically masks out bytes affected by relocations to ensure the signature remains valid across different load addresses [vivisect/vamp/__init__.py:70-82]().

Sources: [envi/bytesig.py:10-144](), [vivisect/vamp/__init__.py:36-84](), [vivisect/vamp/msvc/__init__.py:8-52]()

---

## MSVC Emulation and API Hooking

When a signature is detected, Vivisect often marks the function as a **Thunk** [vivisect/tests/testvampsigs.py:33-36](). This allows the `WorkspaceEmulator` to apply specific behaviors or "hooks" during analysis.

### Alloca Probe Emulation
Functions like `_alloca_probe` (or `_chkstk`) have non-standard calling conventions where they manipulate the stack pointer (`ESP`/`RSP`) based on the value in `EAX`/`RAX` [vivisect/tests/testapihooking.py:51-60](). 

**Emulation Validation Flow**
```mermaid
graph LR
    subgraph "Emulation Logic"
        direction TB
        STEP1["emu.setProgramCounter(test_fnva)"]
        STEP2["emu.stepi() until CALL"]
        STEP3["identify ntdll._alloca_probe"]
        STEP4["apply API hook behavior"]
    end

    subgraph "State Verification"
        V1["esp_after == esp_before - eax_before"]
        V2["rax_after == ip"]
    end

    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> V1
    STEP4 --> V2
```
Sources: [vivisect/tests/testapihooking.py:23-62](), [vivisect/tests/testvampsigs.py:7-36]()

### SEH Analysis Logic
The `msvc` analysis module identifies Structured Exception Handling (SEH) prologs and epilogs to assist in code flow recovery. Identifying `ntdll.seh3_prolog` allows the analyst to locate the `ScopeTable`, which defines the try/except blocks within the function [vivisect/vamp/msvc/__init__.py:64-83]().

Sources: [vivisect/vamp/msvc/__init__.py:64-130](), [vivisect/tests/testvampsigs.py:64-86]()

## Summary of Key Functions

| Function/Class | Path | Description |
| --- | --- | --- |
| `analyze(vw)` | [vivisect/analysis/pe.py:8]() | Entry point for PE-specific structural analysis. |
| `genSigAndMask(vw, funcva)` | [vivisect/vamp/__init__.py:36]() | Generates a mask-aware signature for a function, excluding relocations. |
| `SignatureTree` | [envi/bytesig.py:10]() | Core decision tree engine for byte-pattern matching. |
| `VisualStudioVamp` | [vivisect/vamp/msvc/__init__.py:54]() | MSVC-specific implementation of the signature tree. |

Sources: [vivisect/analysis/pe.py:8-47](), [vivisect/vamp/__init__.py:36-84](), [envi/bytesig.py:10-144](), [vivisect/vamp/msvc/__init__.py:54-62]()

---

