<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 16 Sandbox Analysis (sb) · fetched 2026-11-16 -->

# Sandbox Analysis (sb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/routes/ipsw/ipsw.go](api/server/routes/ipsw/ipsw.go)
- [cmd/ipsw/cmd/docs.go](cmd/ipsw/cmd/docs.go)
- [cmd/ipsw/cmd/fw/aea.go](cmd/ipsw/cmd/fw/aea.go)
- [cmd/ipsw/cmd/mdevs.go](cmd/ipsw/cmd/mdevs.go)
- [cmd/ipsw/cmd/sb/sb.go](cmd/ipsw/cmd/sb/sb.go)
- [cmd/ipsw/cmd/sb/sb_diff.go](cmd/ipsw/cmd/sb/sb_diff.go)
- [hack/extras/AEA.bt](hack/extras/AEA.bt)
- [hack/make/docs](hack/make/docs)
- [internal/commands/ent/ent.go](internal/commands/ent/ent.go)
- [internal/commands/mount/mount.go](internal/commands/mount/mount.go)
- [internal/search/search.go](internal/search/search.go)
- [internal/utils/macos.go](internal/utils/macos.go)
- [pkg/aea/aea.go](pkg/aea/aea.go)
- [pkg/aea/decrypt.go](pkg/aea/decrypt.go)
- [www/docs/cli/ipsw/appstore/bundle/cap.md](www/docs/cli/ipsw/appstore/bundle/cap.md)
- [www/docs/getting-started/building.md](www/docs/getting-started/building.md)

</details>



The `sb` command group in `ipsw` provides a comprehensive suite of tools for analyzing Apple's sandbox security mechanism. It enables researchers to extract binary sandbox profiles from kernelcaches, decompile them into human-readable formats, and perform complex queries against the resulting security policies.

### Overview of Sandbox Analysis
Apple's sandbox profiles are typically stored in a specialized binary format within the `__sandbox_build` section of the kernelcache or as `.sb` (SBPL) files within the filesystem. The `ipsw sb` subsystem facilitates the transition from these opaque binary blobs to structured data that can be audited for security research [cmd/ipsw/cmd/sb/sb_diff.go:91-122]().

On iOS, sandbox profiles are typically baked into the kernel binary, while macOS often compiles them at boot or loads them via late-binding mechanisms. The `ipsw sb` tools handle these architectural differences by locating the "three blobs" (builtin collection, protobox collection, and platform profile) using kernel landmarks and Mach-O parsing [cmd/ipsw/cmd/sb/sb_diff.go:91-122](). The subsystem also supports diffing sandbox profiles between different OS versions, leveraging the `ipsw diff` infrastructure to compare profiles across firmware releases [cmd/ipsw/cmd/sb/sb_diff.go:70-88]().

#### Command Hierarchy
The `sb` group is organized into specialized subcommands:
*   **Discovery**: `list` and `opts` for identifying available profiles and their configuration.
*   **Extraction**: `dump` for retrieving raw binary profiles.
*   **Analysis**: `dec` (decompile), `check`, `query`, and `graph` for interpreting the policy logic.
*   **Development**: `cmpl` (compile) for testing custom profiles.
*   **Reachability**: `reach` for analyzing mach-lookup connectivity.
*   **Comparison**: `diff` for comparing profiles between two IPSWs. The diff engine utilizes a task-based architecture (`sandboxTask`) to handle normalization and rendering [cmd/ipsw/cmd/sb/sb_diff.go:70-88]().

Sources: [cmd/ipsw/cmd/sb/sb_diff.go:70-122]()

### Sandbox Architecture Mapping
The following diagrams bridge high-level sandbox concepts to specific code entities and commands used within `ipsw`.

**Sandbox Analysis Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "SandboxProfile"["Sandbox Profile"]
        "Normalization"["Profile Normalization"]
        "PolicyVisualization"["Policy Visualization"]
        "PolicyQuery"["Policy Query"]
        "ProfileComparison"["Profile Comparison"]
    end

    subgraph "Code Entity Space"
        SandboxProfile --> SbObj["pkg.sandbox.Sandbox"]
        Normalization --> FormatCompilerSafe["pkg.sandbox.normalize.FormatCompilerSafeProfile"]
        PolicyVisualization --> sbGraphCmd["cmd.ipsw.cmd.sb.sbGraphCmd"]
        PolicyQuery --> sbQueryCmd["cmd.ipsw.cmd.sb.sbQueryCmd"]
        ProfileComparison --> sbDiffCmd["cmd.ipsw.cmd.sb.sbDiffCmd"]
    end

    subgraph "CLI Command Space"
        SbObj --> sb_list["ipsw sb list"]
        SbObj --> sb_dump["ipsw sb dump"]
        SbObj --> sb_dec["ipsw sb dec"]
        sbDiffCmd --> diff_sb["ipsw diff --sandbox"]
    end
```
Sources: [cmd/ipsw/cmd/sb/sb_diff.go:70-88]()

**Sandbox Diff and Cache Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "InputHashing"["Input Hashing"]
        "ProfileCollection"["Profile Collection"]
        "MarkdownRendering"["Markdown Rendering"]
    end

    subgraph "Code Entity Space"
        InputHashing --> kernelcacheDMGInputHash["kernelcacheDMGInputHash (internal/diff/tasks_sandbox.go)"]
        ProfileCollection --> collectSandboxProfileDocuments["collectSandboxProfileDocuments (internal/diff/sandbox.go)"]
        MarkdownRendering --> renderSandboxProfileDiffMarkdown["renderSandboxProfileDiffMarkdown (internal/diff/sandbox_diff_format.go)"]
    end

    subgraph "Storage Entities"
        kernelcacheDMGInputHash --> sandboxCacheRowKey["sandboxCacheRowKey (internal/diff/tasks_sandbox.go)"]
        collectSandboxProfileDocuments --> sandboxProfileDocuments["sandboxProfileDocuments (internal/diff/sandbox_diff_format.go)"]
    end
```
Sources: [cmd/ipsw/cmd/sb/sb_diff.go:70-88]()

---

### Sandbox Profile Extraction and Listing
The first step in sandbox analysis involves locating and extracting the profiles from a target firmware image. `ipsw` parses the kernelcache to find the sandbox collection, protobox, or platform profiles [cmd/ipsw/cmd/sb/sb_diff.go:91-122]().

*   **Listing**: Identify all profiles embedded in a kernelcache using `ipsw sb list`.
*   **Dumping**: Extract the raw binary representation of a specific profile for offline analysis using `ipsw sb dump`.
*   **Fixup Handling**: For modern fileset kernels, the engine builds a fixup map to correctly resolve pointers within the sandbox structures.
*   **Configuration**: Inspect sandbox options and global parameters using `ipsw sb opts`.

For details, see [Sandbox Profile Extraction and Listing](#16.1).

Sources: [cmd/ipsw/cmd/sb/sb_diff.go:91-122]()

### Sandbox Profile Decompilation and Analysis
Once extracted, binary profiles must be converted into a readable format. `ipsw` supports decompiling binary profiles into Sandbox Policy Language (SBPL), Sandbox Assembly (SBASM), or JSON.

**Analysis Capabilities**
| Command | Purpose |
| :--- | :--- |
| `sb dec` | Decompile binary sandbox profiles to SBPL/SBASM/JSON. |
| `sb query` | Query specific operations like `iokit-open`, `path-read`, or `mach-lookup`. |
| `sb graph` | Visualize sandbox policy graphs and export for faster querying. |
| `sb check` | Check if a specific PID is allowed to perform an operation. |
| `sb cmpl` | Compile SBPL into binary profiles for testing. |

*   **Normalization**: To facilitate diffing, profiles are normalized using a node budget to prevent output explosion while maintaining semantic accuracy.
*   **Comparison**: The `ipsw diff --sandbox` command compares profiles between versions, generating a Git-style diff of the normalized SBPL [cmd/ipsw/cmd/sb/sb_diff.go:220-226]().

For details, see [Sandbox Profile Decompilation and Analysis](#16.2).

Sources: [cmd/ipsw/cmd/sb/sb_diff.go:220-226]()

### Sandbox Reachability Analysis
The `sb reach` command provides a powerful way to analyze the connectivity and reachability of services through the sandbox. It allows researchers to emit reachability rows (specifically for `mach-lookup`) and join this data with `launchd` metadata and entitlements.

*   **Reachability Graphs**: Export or load graph states to analyze which processes can reach specific Mach services.
*   **Metadata Joining**: Automatically correlate sandbox rules with the entitlements of the target process and the `launchd` configuration that governs its lifecycle.

For details, see [Sandbox Reachability Analysis](#16.3).

---

### Technical Implementation and Performance
The sandbox analysis engine utilizes several core `ipsw` subsystems to handle Apple's proprietary formats.

*   **Caching Infrastructure**: Sandbox diffs are cached using a persistent storage backend, keyed by the kernelcache digest to avoid redundant parsing across runs.
*   **Mach-O Parsing**: The engine uses `github.com/blacktop/go-macho` to locate sandbox segments and handle chained fixups in newer kernels.
*   **DMG Handling**: The `sb diff` command extracts and decrypts DMGs (potentially AEA-encrypted) from IPSW files, mounts them, and then walks the mounted filesystem to find `.sb` files [cmd/ipsw/cmd/sb/sb_diff.go:124-190](). This process involves `utils.Unzip` [cmd/ipsw/cmd/sb/sb_diff.go:127-132](), `aea.Decrypt` [cmd/ipsw/cmd/sb/sb_diff.go:146-155](), and `utils.MountDMG` [cmd/ipsw/cmd/sb/sb_diff.go:164-167]().
*   **Budgeted Rendering**: To handle massive platform profiles, the renderer implements a node and byte budget, logging warnings when operations are skipped due to limits.

Sources: [cmd/ipsw/cmd/sb/sb_diff.go:124-190](), [cmd/ipsw/cmd/sb/sb_diff.go:127-132](), [cmd/ipsw/cmd/sb/sb_diff.go:146-155](), [cmd/ipsw/cmd/sb/sb_diff.go:164-167]()

---

