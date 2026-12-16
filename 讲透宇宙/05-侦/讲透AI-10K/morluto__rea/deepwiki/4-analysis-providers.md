<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 4 Analysis Providers · fetched 2026-11-19 -->

# Analysis Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/AnalysisProvider.ts](src/application/AnalysisProvider.ts)
- [src/application/DirectAnalysis.ts](src/application/DirectAnalysis.ts)
- [src/application/SourceLimitations.ts](src/application/SourceLimitations.ts)
- [src/application/WorkflowEvidence.test.ts](src/application/WorkflowEvidence.test.ts)
- [src/application/WorkflowEvidence.ts](src/application/WorkflowEvidence.ts)
- [src/application/binary/AnalysisProviderEvaluation.ts](src/application/binary/AnalysisProviderEvaluation.ts)
- [src/application/binary/AnalysisProviderRegistry.test.ts](src/application/binary/AnalysisProviderRegistry.test.ts)
- [src/application/binary/AnalysisProviderRegistry.ts](src/application/binary/AnalysisProviderRegistry.ts)
- [src/application/binary/AnalysisSnapshotCache.test.ts](src/application/binary/AnalysisSnapshotCache.test.ts)
- [src/application/binary/AnalysisSnapshotCache.ts](src/application/binary/AnalysisSnapshotCache.ts)
- [src/application/binary/BinarySession.ts](src/application/binary/BinarySession.ts)
- [src/application/binary/BinarySessionOpen.ts](src/application/binary/BinarySessionOpen.ts)
- [src/application/binary/BinarySessionRecords.ts](src/application/binary/BinarySessionRecords.ts)
- [src/application/binary/BinarySessionStatus.test.ts](src/application/binary/BinarySessionStatus.test.ts)
- [src/application/binary/BinarySessionStatus.ts](src/application/binary/BinarySessionStatus.ts)
- [src/application/binary/SessionProviderRouter.ts](src/application/binary/SessionProviderRouter.ts)
- [src/composition/capabilityDeclarations.ts](src/composition/capabilityDeclarations.ts)
- [src/composition/capabilityServices.ts](src/composition/capabilityServices.ts)
- [src/contracts/toolOutputSchemaPrimitives.ts](src/contracts/toolOutputSchemaPrimitives.ts)
- [src/domain/investigationProviders.ts](src/domain/investigationProviders.ts)
- [src/domain/providerSelectionError.ts](src/domain/providerSelectionError.ts)
- [src/erlang/BeamProvider.ts](src/erlang/BeamProvider.ts)
- [src/firmware/devicetree/DevicetreeProvider.ts](src/firmware/devicetree/DevicetreeProvider.ts)
- [src/go/GoBinaryProvider.ts](src/go/GoBinaryProvider.ts)
- [src/native/NativeMacOSProviderInput.test.ts](src/native/NativeMacOSProviderInput.test.ts)
- [src/native/NativeMacOSProviderMetadata.ts](src/native/NativeMacOSProviderMetadata.ts)
- [src/native/apple/AppleIpsProvider.ts](src/native/apple/AppleIpsProvider.ts)
- [src/native/elf/ElfNotesProvider.ts](src/native/elf/ElfNotesProvider.ts)
- [src/native/elf/KernelModuleProvider.ts](src/native/elf/KernelModuleProvider.ts)
- [src/native/exports/NativeExportsProvider.ts](src/native/exports/NativeExportsProvider.ts)
- [src/native/pe/PeCertificatesProvider.ts](src/native/pe/PeCertificatesProvider.ts)
- [src/native/pe/PeImportsProvider.ts](src/native/pe/PeImportsProvider.ts)
- [src/native/pe/PeLoadConfigProvider.ts](src/native/pe/PeLoadConfigProvider.ts)
- [src/native/pe/PeResourcesProvider.ts](src/native/pe/PeResourcesProvider.ts)
- [src/python/PythonPycProvider.ts](src/python/PythonPycProvider.ts)
- [src/rust/RustBinaryProvider.ts](src/rust/RustBinaryProvider.ts)
- [src/server/registerEnhancedTools.ts](src/server/registerEnhancedTools.ts)
- [src/server/registerOfficialTools.ts](src/server/registerOfficialTools.ts)
- [tests/acceptance/tools/localToolContracts.test.ts](tests/acceptance/tools/localToolContracts.test.ts)
- [tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts](tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts)
- [tests/boundary/filesystem/pythonBeamCleanup.test.ts](tests/boundary/filesystem/pythonBeamCleanup.test.ts)
- [tests/boundary/mcp/enhancedTools.limitations.test.ts](tests/boundary/mcp/enhancedTools.limitations.test.ts)
- [tests/boundary/mcp/ghidraNativeApiMcp.test.ts](tests/boundary/mcp/ghidraNativeApiMcp.test.ts)
- [tests/boundary/mcp/providerSelectionMcp.test.ts](tests/boundary/mcp/providerSelectionMcp.test.ts)
- [tests/composition/analysis-sessions/binarySession.test.ts](tests/composition/analysis-sessions/binarySession.test.ts)
- [tests/process-global/pwntoolsCliRemediation.test.ts](tests/process-global/pwntoolsCliRemediation.test.ts)
- [tests/process-global/stableArtifactConsumers.test.ts](tests/process-global/stableArtifactConsumers.test.ts)

</details>



REA implements a "bring-your-own" (BYO) provider model, allowing the integration of various external and internal analysis engines behind a unified domain contract. This parent page provides a high-level overview of provider identity, capability descriptors, selection logic, analysis profiles, process ownership, and the `bridge/` directory assets. Detailed implementation specifics for individual providers are covered in the child sections below.

## Provider Identity and Capability Descriptors

Each analysis engine in REA is identified by a structured `ProviderIdentity` comprising an `id`, a display `name`, and an optional `version` string [src/contracts/toolOutputSchemaPrimitives.ts:119-123](). Providers register their supported capabilities using `CapabilityDescriptor` objects, which declare operations, cache policies, and tool effects such as artifact mutation or filesystem access [src/application/binary/AnalysisProviderRegistry.ts:81-86]().

The application maps requests to providers through capability matching against `AnalysisOperation` definitions, ensuring that commands are only dispatched to clients capable of executing them [src/application/AnalysisProvider.ts:59-68]().

```mermaid
---
title: "Provider Capability Discovery Architecture"
---
graph TD
    subgraph "Domain & Application Layer"
        A[""AnalysisProviderRegistry (src/application/binary/AnalysisProviderRegistry.ts)""] --> B[""CapabilityDescriptor (src/application/AnalysisProvider.ts)""];
        B --> C[""AnalysisOperation (src/application/AnalysisProvider.ts)""];
    end

    subgraph "Concrete Provider Implementations"
        B --> D[""GhidraProvider (src/ghidra/GhidraProvider.ts)""];
        B --> E[""NativeMacOSProvider (src/native/NativeMacOSProvider.ts)""];
        B --> F[""ManagedStaticProvider (src/managed/ManagedStaticProvider.ts)""];
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
Sources:
- [src/contracts/toolOutputSchemaPrimitives.ts:119-123]()
- [src/application/binary/AnalysisProviderRegistry.ts:81-86]()
- [src/application/AnalysisProvider.ts:59-68]()

## Provider Selection and Analysis Profiles

Provider selection is orchestrated by routing layers that inspect the target binary format, configuration parameters, and environment constraints using `AnalysisProviderRegistry` [src/application/binary/AnalysisProviderRegistry.ts:119-126](). Once a provider client is instantiated for a session, it remains bound to that target through `BinarySession` to prevent unsafe mixing of internal analysis contexts [src/application/binary/BinarySession.ts:178-185]().

An `AnalysisProfileCommitment` links the session state to specific provider parameters and versions, ensuring that cached analysis snapshots and evidence records can be reliably replayed or verified via `AnalysisSnapshotCache` [src/application/binary/AnalysisSnapshotCache.ts:1-34]().

```mermaid
---
title: "Session Routing and Profile Commitment"
---
graph TD
    subgraph "Routing and Session State"
        A[""parseBinaryTarget (src/application/BinaryTargetResolver.ts)""] --> B[""SessionProviderRouter (src/application/binary/SessionProviderRouter.ts)""];
        B --> C[""BinarySession (src/application/binary/BinarySession.ts)""];
        C --> D[""AnalysisProfileCommitment (src/domain/analysisProfile.ts)""];
        D --> E[""AnalysisSnapshotCache (src/application/binary/AnalysisSnapshotCache.ts)""];
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
Sources:
- [src/application/binary/AnalysisProviderRegistry.ts:119-126]()
- [src/application/binary/BinarySession.ts:178-185]()
- [src/application/binary/AnalysisSnapshotCache.ts:1-34]()

## Process Ownership and Supervision

External analysis tools (such as Ghidra headless, JADX, GDB, or LLDB) run as managed child processes. REA uses owned command runners and process supervisors to control process lifecycles, enforce timeout deadlines, and capture stdout/stderr output safely [src/native/pwntools/PwntoolsDecoder.ts:53-61]().

On POSIX platforms, processes are grouped into dedicated process groups; on Windows, owned job objects are utilized to guarantee that descendant processes are terminated cleanly upon session teardown or cancellation [src/native/pwntools/PwntoolsDecoder.ts:137-179]().

Sources:
- [src/native/pwntools/PwntoolsDecoder.ts:53-179]()

## `bridge/` Directory Assets

The `bridge/` directory houses ancillary code artifacts required to communicate with external runtimes and analysis frameworks:
- **Python bridges:** Hopper analysis scripts (`bridge/hopper_bridge.py`) interacting over Unix sockets, and pwndbg context helpers (`bridge/pwndbg/core_context.py`).
- **Java bridges:** Ghidra extension classes (`bridge/ghidra/*.java`) providing headless reflection and analysis routines.
- **Native helpers:** Platform-specific interface wrappers for dynamic observation.

For details, refer to the child pages below.

Sources:
- [src/native/pwntools/PwntoolsDecoder.ts:18-20]()

## Per-Provider Child Pages

REA supports a wide array of specialized analysis engines and runtime integration layers. Detailed information for each provider family is organized into the following child pages:

- [Hopper Provider](#4.1) — HopperProvider, BridgeLauncher injection, bootstrap, HopperClient Unix-socket NDJSON protocol, request queue and response stream, Linux X11/private display handling, bridge/hopper_bridge.py.
- [Ghidra Provider](#4.2) — GhidraLauncher headless launch, Java bridge (bridge/ghidra/*.java), socket transport and response buffering, installation/doctor probes, MIPS/PSP profiles, NativeAOT extensions, Windows packaged Ghidra.
- [Apple / Native macOS Provider](#4.3) — NativeMacOSProvider and xcrun command runners, Mach-O/otool/codesign/dyld parsers, plist parsing, Apple dispatch metadata (ObjC/Swift), Interface Builder and keyed-archive decoding, dylib resolution.
- [Managed (.NET) Provider](#4.4) — ManagedStaticProvider, ManagedPeReader, metadata heaps/inventory rows, member inspector and CIL decoding, native boundary inspection, member comparison across builds, managed workflow services.
- [Android, Firmware and IDA Providers](#4.5) — JADX provider/session/MCP transport for APKs, apktool resource decoding, ADB device analysis, binwalk/unblob firmware region inspection, and the IDA provider capability surface.
- [Debuggers and Dynamic Instrumentation](#4.6) — LLDB call tracing bridge, Frida instrumentation manager, GDB/Rizin debug sessions, pwndbg/pwntools recorded-crash providers, Cutter bridge, and their tool contracts and process ownership rules.
- [Additional Providers (Kuna, JEB, WASM, EVM, Flutter, Go/Rust)](#4.7) — Secondary provider adapters: Kuna session client and project reader, JEB MCP connection, WABT WASM artifact provider, evmole EVM interface adapter, Flutter build provider, Go/Rust binary commands, SQLite and signal/pcap capture adapters.
- [Specialized Format Inspectors (GPU, IL2CPP, Python, Models, Binary Diagnostics)](#4.8) — Format-specific inspectors not tied to an external tool: GPU code objects (PTX/AMD/clang offload bundles), IL2CPP metadata, Python .pyc parsing, GGUF/safetensors model artifacts, PE/ELF binary diagnostics (exports, resources, load config, certificates, ELF notes).
- [Windows Forensics: NTFS MFT and USN Journal](#4.9) — Offline NTFS metadata inspection: $MFT record/attribute parsing with fixups, attribute lists, USN journal (V2/V3/V4) decoding, MFT/journal correlation and timeline paging, NtfsJournalService caching, inspect_ntfs_journal tool and CLI, plus the Windows native addon and owned-process helpers.

Sources:
- [src/contracts/toolOutputSchemaPrimitives.ts:119-123]()
- [src/application/binary/AnalysisProviderRegistry.ts:81-126]()

---

