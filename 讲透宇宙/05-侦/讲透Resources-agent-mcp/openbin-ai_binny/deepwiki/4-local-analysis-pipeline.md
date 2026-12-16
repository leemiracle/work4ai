<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 4 Local Analysis Pipeline · fetched 2026-11-16 -->

# Local Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/store/store.go](internal/store/store.go)
- [internal/tui/decompile.go](internal/tui/decompile.go)

</details>



## Purpose and Scope

The local analysis pipeline enables BINNY to execute complete binary and APK decompilation workflows entirely on the local machine using containerized workers. This mirrors the backend's cloud decompilation infrastructure without requiring active cloud project creation or incurring API costs [internal/tui/decompile.go:24-28]. The pipeline handles binary hashing, content caching, heuristic architecture detection, Docker-based sandboxed execution, and local file storage. 

For a high-level view of how analysis workflows interact with the broader system, refer to the [Agent Engine](../2/) and [Terminal UI](../3/) sections. Detailed technical implementations are broken down across the child pages linked below.

Sources: [internal/tui/decompile.go:24-28]()

---

## 4.1 Ghidra & Architecture Detection

When a binary is processed, `decompileLocally` inspects file properties and routes non-archive binaries through architecture detection [internal/tui/decompile.go:59-100]. If the format is recognized as a raw image (`guess.Format == "raw"`), the pipeline uses `archdetect.DetectFirmware` to scan for headers, embedded ELF structures, and opcode distributions before invoking the Ghidra worker [internal/tui/decompile.go:100-132].

For full technical specifications on processor IDs, archdetect heuristics, raw image identification, and `ghidra.Analyze` worker invocation, see [Ghidra & Architecture Detection](#4.1).

```mermaid
graph TD
    Start["Binary Input"] --> CheckFormat["archdetect.Detect"]
    CheckFormat --> IsRaw{"Format == raw?"}
    IsRaw -- Yes --> DetectFirmware["archdetect.DetectFirmware"]
    DetectFirmware --> Found{"Processor Found?"}
    Found -- No --> RawID["rawIdentify via binwalk/file"]
    Found -- Yes --> RunGhidra["ghidra.Analyze"]
    IsRaw -- No --> RunGhidra
    RawID --> Fail["Firmware Failure Guidance"]
    RunGhidra --> Parse["api.ParseAnalysis"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.1: Architecture detection and Ghidra worker routing flow [internal/tui/decompile.go:97-135].*

Sources: [internal/tui/decompile.go:59-135]()

---

## 4.2 APK/JADX Pipeline & Upload

Android package files (`.apk`) are identified early in the pipeline via `isAndroidPackage` [internal/tui/decompile.go:75-80]. Instead of routing through the native Ghidra analysis path, APKs branch to a specialized JADX decompilation workflow [internal/tui/decompile.go:78]. This extracts sources and resources into a local tree structure and packages them into a tarball [internal/store/store.go:8-9], which can subsequently be uploaded to OpenAPK.

For details on Android package detection, JADX execution flows, the APK Terminal UI interaction, and remote uploads, see [APK/JADX Pipeline & Upload](#4.2).

Sources: [internal/tui/decompile.go:75-80](), [internal/store/store.go:8-9]()

---

## 4.3 Docker Workers & Sandbox

Decompilation tasks execute inside isolated Docker containers using worker images [internal/tui/decompile.go:24]. The sandbox implementation provisions ephemeral containers with strict isolation boundaries, including disabled network access, read-only root filesystems, dropped capabilities, resource limits, and a designated `/work` workspace [internal/sandbox/sandbox.go].

For information regarding worker image retrieval, container hardening policies, and workspace management, see [Docker Workers & Sandbox](#4.3).

Sources: [internal/tui/decompile.go:24](), [internal/sandbox/sandbox.go]()

---

## 4.4 Local Analysis Store

The local analysis store acts as the persistence layer for decompilation outputs, caching results keyed by the SHA-256 hash of the target sample [internal/store/store.go:1-15]. Stored under the XDG data directory (`~/.local/share/binny/analyses/`), the store preserves gzipped worker JSON payloads (`analysis.json.gz`), metadata (`meta.json`), and extracted APK trees, avoiding redundant analysis runs for previously processed binaries [internal/store/store.go:5-10, 81-100].

```mermaid
graph TD
    Sub["Sample Path"] --> Hash["sha256FileTUI"]
    Hash --> HasStore{"store.Has(sha)"}
    HasStore -- Yes --> LoadStore["store.Load(sha)"]
    HasStore -- No --> RunDecompile["decompileLocally"]
    LoadStore --> Attach["Attach Existing Analysis"]
    RunDecompile --> SaveStore["store.Save(meta, blob)"]
    SaveStore --> Attach

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.2: Local store lookup and cache hit resolution flow [internal/tui/decompile.go:82-95, internal/store/store.go:81-158].*

For details on metadata serialization schemas, cache hit handling, and local project synthesis (`localProject`), see [Local Analysis Store](#4.4).

Sources: [internal/tui/decompile.go:82-95](), [internal/store/store.go:1-158]()

---

