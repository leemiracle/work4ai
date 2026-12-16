<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/daemon.py](mcp_server/daemon.py)
- [mcp_server/jadx_mcp.py](mcp_server/jadx_mcp.py)
- [mcp_server/tests/test_daemon.py](mcp_server/tests/test_daemon.py)
- [src/main/java/com/example/jadxmcpserver/DaemonLogFile.java](src/main/java/com/example/jadxmcpserver/DaemonLogFile.java)
- [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java](src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java)
- [src/main/java/com/example/jadxmcpserver/JadxRestController.java](src/main/java/com/example/jadxmcpserver/JadxRestController.java)
- [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java](src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java)
- [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java)
- [src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java](src/test/java/com/example/jadxmcpserver/DaemonLogFileTest.java)
- [src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java](src/test/java/com/example/jadxmcpserver/core/ClassSourceOutlineTest.java)
- [src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java](src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java](src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java](src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkOverrideBlindSpotProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java](src/test/java/com/example/jadxmcpserver/core/SinkSweepProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyTest.java)
- [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java](src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefDexEquivalenceProbe.java)
- [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java](src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java)

</details>



## Purpose and Scope
This page defines the core technical vocabulary used throughout the `jadx-mcp-server` codebase. Each entry details the architectural role, implementation semantics, data flow, and file/symbol pointers for system entities, analysis primitives, safeguards, and diagnostic probes.

---

## 1. Daemon and Supervision Architecture

* **Daemon**
  A long-lived Spring Boot JVM process that maintains loaded APK state and performs JADX decompilation operations [mcp_server/daemon.py:1-17](), [src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:1-50](). It communicates with the Python MCP layer via local HTTP REST endpoints [mcp_server/jadx_mcp.py:1-14]().
  - *Sources:* `mcp_server/daemon.py:1-17` [], `src/main/java/com/example/jadxmcpserver/JadxMcpServerApplication.java:1-50` []

* **Per-Port Isolation**
  The architectural rule and mechanism ensuring that concurrent analyses run on distinct ports (`JADX_PORT`), maintaining separate lock files, daemon log files, and Spring Boot stdout captures [mcp_server/daemon.py:46-101](), [src/main/java/com/example/jadxmcpserver/DaemonLogFile.java:7-32]().
  - *Sources:* `mcp_server/daemon.py:46-101` [], `src/main/java/com/example/jadxmcpserver/DaemonLogFile.java:7-32` []

* **Build Identity** (`BuildIdentity`)
  Metadata published by the JVM daemon on `/api/jadx/health` containing the running PID, artifact absolute path, file size, and last modification timestamp (`mtime`) [mcp_server/daemon.py:89-102](), [src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-50]().
  - *Sources:* `mcp_server/daemon.py:89-102` [], `src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-50` []

* **Stale Daemon** (`stale_reason`)
  A running JVM daemon whose compiled artifact on disk has been rebuilt or changed since process startup [mcp_server/daemon.py:136-169](). Supervised by `ensure_daemon()` to prevent answering from outdated code [mcp_server/daemon.py:145-174]().
  - *Sources:* `mcp_server/daemon.py:136-174` []

```mermaid
graph TD
    subcode["Python Layer"]
    python["mcp_server/daemon.py:ensure_daemon"] -->|GET /api/jadx/health| rest["JadxRestController"]
    rest -->|Returns BuildIdentity| health["BuildIdentity / Daemon Status"]
    health -->|stale_reason check| check["mcp_server/daemon.py:stale_reason"]
    check -->|Mismatch detected| terminate["os.kill(pid, SIGTERM)"]
    terminate --> spawn["mcp_server/daemon.py:_spawn"]
```
*Sources: `mcp_server/daemon.py:136-174` [], `src/main/java/com/example/jadxmcpserver/JadxRestController.java:1-50` []*

---

## 2. Residency and Caching

* **AnalyzerRegistry**
  An LRU cache in `JadxApkAnalyzerAPI` that manages resident `JadxAnalyzerCore` instances [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-60](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-35](). It prevents repeated parsing of large APK files across sessions [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-26]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-60` [], `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:14-35` []

* **Cold / Warm**
  The operational state of an APK analysis [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-46](). A *cold* state requires initial parsing and indexing (e.g., loading a 282 MB APK), whereas a *warm* state retrieves instances instantly from `AnalyzerRegistry` [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-26]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:23-46` []

* **Deep Reload**
  An explicit cache eviction and re-parsing sequence performed when an APK file's contents change on disk or when cache thrash occurs [src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-80]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/AnalyzerRegistry.java:1-80` []

---

## 3. Analysis Core, Indexing, and Graphs

* **DexReverseIndex**
  An index built over class, method, and field nodes that computes reverse usage edges (`getUseIn()`), enabling fast xref queries without full decompilation passes [src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:1-100](), [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-25]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/DexReverseIndex.java:1-100` [], `src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-25` []

* **ClspGraph**
  JADX's class path graph (`jadx.core.clsp.ClspGraph`) utilized for type hierarchy resolution, subtype checking, and interface implementation matching [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:25-26](), [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:5-41]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:25-26` [], `src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:5-41` []

* **Unresolved Used** (`getUnresolvedUsed`)
  Raw bytecode method references (`MethodInfo`) leaving the dex file and entering the Android framework, inspected during sink sweeps without triggering decompiler passes [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-18](), [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:16-37]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-18` [], `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:16-37` []

* **Sink Catalogue**
  A declarative registry of security-sensitive API touchpoints (e.g., `webview_loadurl`, `exec`, `file_read`) loaded from reference markdown files and used by `findSinkCallSites()` [src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:31-37](), [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:32-67]().
  - *Sources:* `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:31-37` [], `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:32-67` []

```mermaid
graph TD
    subcore["JadxAnalyzerCore"]
    core["JadxAnalyzerCore"] -->|extracts bytecode| dex["DexReverseIndex"]
    core -->|type lookup| clsp["ClspGraph"]
    core -->|unresolved framework calls| unresolved["getUnresolvedUsed"]
    unresolved -->|subtype matching| catalogue["Sink Catalogue"]
```
*Sources: `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-36` [], `src/test/java/com/example/jadxmcpserver/core/SinkCallSitesTest.java:16-37` []*

---

## 4. Name Resolution, Pinning, and Aliases

* **Alias Drift**
  The phenomenon where JADX decompilation and deobfuscation passes alter symbol display names mid-analysis, causing downstream method lookups to fail if name caching is not strictly controlled [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-95]() (see `InheritedMethodNameTest`).
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-95` []

* **Pinning** (`PinnedMethodNames`, `PinnedFieldNames`)
  A mechanism ensuring method and field identity across analysis phases by anchoring references directly to the dex tree (`ClassNode.getMethods()`) rather than mutable decompiled wrappers [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-12]() (see `InheritedMethodNameTest`).
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-12` []

* **Collision Group** (`makeAliasRawFullName`)
  The resolution strategy for inner-class name conflicts and duplicate alias generation, guaranteeing unique fully qualified identifiers across obfuscated packages [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:100-135](), [src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:128-132]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:100-135` [], `src/test/java/com/example/jadxmcpserver/core/TypeHierarchyVocabularyProbe.java:128-132` []

---

## 5. Safeguards, Budgeting, and Markers

* **Markers** (`@truncated`, `@rejected`, `@ambiguous`, `@oversized`, `@resolved_in_apk`)
  In-band JSON bookkeeping prefixes starting with `@` embedded in responses to communicate analysis limits, refusal reasons, overload sets, and resolution metadata without relying on side-channel logs [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145` []

* **Outline**
  A condensed signature-only fallback representation of a class returned when full source decompilation exceeds byte limits or soft budgets [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-50](), [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:159-165]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:1-50` [], `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:159-165` []

* **Soft Budget** (`DEFAULT_SOFT_BYTES`)
  The default byte threshold (`8192` bytes) applied to `getClassSource()` to protect agent context windows against oversized class dumps while preserving readability [src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:133-154]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/JadxApkAnalyzerAPI.java:133-154` []

* **Shapes**
  The structural contract of JSON request parameters and response envelopes enforced between the Python MCP layer (`mcp_server/jadx_mcp.py`) and the Java REST API (`JadxRestController`) [mcp_server/jadx_mcp.py:19-44]().
  - *Sources:* `mcp_server/jadx_mcp.py:19-44` []

---

## 6. Android Components, Testing, and Probes

* **Exported Component** (`ExportedComponent`)
  An Android manifest component (Activity, Service, Receiver, Provider) marked with `android:exported="true"` or containing intent filters, making it accessible to external applications [src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java:1-10](), [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-60]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/model/ExportedComponent.java:1-10` [], `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-60` []

* **Deeplink Component**
  An exported component handling custom URI schemes or host patterns defined via `<intent-filter>` declarations in `AndroidManifest.xml` [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-62]().
  - *Sources:* `src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:55-62` []

* **Probe**
  An executable measurement script or test (e.g., `XrefStabilityProbe`, `SinkSweepCostProbe`) designed to quantify performance, stability, and invariant preservation against real APK fixtures [src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-30](), [src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:15-30]().
  - *Sources:* `src/test/java/com/example/jadxmcpserver/core/XrefStabilityProbe.java:16-30` [], `src/test/java/com/example/jadxmcpserver/core/SinkSweepCostProbe.java:15-30` []