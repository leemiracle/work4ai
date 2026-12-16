<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 15 IPSW Diff — Comparing Firmware Versions · fetched 2026-11-16 -->

# IPSW Diff — Comparing Firmware Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/diff.go](cmd/ipsw/cmd/diff.go)
- [internal/commands/dsc/diff.go](internal/commands/dsc/diff.go)
- [internal/commands/kernel/diff.go](internal/commands/kernel/diff.go)
- [internal/diff/diff.go](internal/diff/diff.go)
- [internal/diff/format.go](internal/diff/format.go)
- [internal/diff/format_test.go](internal/diff/format_test.go)
- [internal/diff/localizations.go](internal/diff/localizations.go)
- [internal/diff/md.go](internal/diff/md.go)

</details>



The `ipsw diff` command is a high-performance engine designed to identify and categorize changes between two Apple firmware releases. It supports comparing standard **IPSW files**, **OTA archives** (including AEA-encrypted assets), or **patched OTA directories** (such as those produced by Rapid Security Responses). By analyzing internal Mach-O structures, entitlement blobs, and filesystem metadata, `ipsw` pinpoints exactly what has changed at the binary level.

### System Overview and Data Flow

The diffing process involves mounting disk images (DMGs), parsing Mach-O structures, and generating human-readable or machine-parsable reports. It utilizes a `Context` struct to manage metadata for both the "Old" and "New" firmware versions during comparison, supporting different `inputMode` types based on the source files `[internal/diff/diff.go:137-165]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Old["Old Firmware Release"]
        NL_New["New Firmware Release"]
    end

    subgraph "Code_Entity_Space"
        Config["diff.Config"]
        DiffStruct["diff.Diff"]
        OldCtx["diff.Context (Old)"]
        NewCtx["diff.Context (New)"]
        Store["storage.Store"]
        Session["mountcmd.Session"]
    end

    NL_Old --> OldCtx
    NL_New --> NewCtx
    Config --> DiffStruct
    OldCtx --> DiffStruct
    NewCtx --> DiffStruct
    DiffStruct --> Store
    DiffStruct --> Session
```
Sources: `[internal/diff/diff.go:69-98]()`, `[internal/diff/diff.go:137-196]()`

---

### Diff Command Overview and Configuration

For details on command structure, cache lifecycle, task-based architecture, and input modes, see [Diff Command Overview and Configuration](#15.1).

The `ipsw diff` command is configured via a `Config` struct that defines which subsystems of the firmware should be analyzed `[internal/diff/diff.go:69-98]()`. To handle large firmware pairs efficiently, `ipsw` implements a persistent SQLite-backed diff cache system with LRU (Least Recently Used) eviction based on a `MaxBytes` threshold `[internal/diff/diff.go:125-137]()`. The command also utilizes a `mountcmd.Session` abstraction to lazily share mounted DMGs across different diff tasks `[internal/diff/diff.go:188-189]()`.

| Feature | Flag | Description |
| :--- | :--- | :--- |
| **Title** | `--title` | Custom name for the diff report `[cmd/ipsw/cmd/diff.go:72]()`. |
| **KDK** | `--kdk` | Uses Kernel Development Kit symbols for deep kernel diffing `[cmd/ipsw/cmd/diff.go:76]()`. |
| **Cache Management** | `--cache-max-size` | Configures the LRU eviction threshold for the persistent diff cache `[cmd/ipsw/cmd/diff.go:101]()`. |
| **AEA Keys** | `--key-db` | Path to JSON database for decrypting OTA assets `[cmd/ipsw/cmd/diff.go:93]()`. |
| **Filtering** | `--allow-list` | Limits MachO sections to diff (e.g., `__TEXT.__text`) `[cmd/ipsw/cmd/diff.go:86]()`. |
| **Localizations**| `--loc` | Diff localized string resources (`.strings`, `.loctable`) `[cmd/ipsw/cmd/diff.go:80]()`. |

Sources: `[internal/diff/diff.go:69-98]()`, `[internal/diff/diff.go:125-137]()`, `[cmd/ipsw/cmd/diff.go:68-132]()`, `[internal/diff/diff.go:188-189]()`

---

### Kernel, Kext, and Dylib Diffing

For details on kernelcache versions, KEXT changes, DSC dylib additions/removals/updates, WebKit tracking, and KDK structure diffing via DWARF, see [Kernel, Kext, and Dylib Diffing](#15.2).

Comparing the **Kernelcache** and the **dyld_shared_cache (DSC)** represents the core technical capability of the tool.

*   **Kernelcache:** `ipsw` compares kernelcache versions and KEXT changes. It identifies added, removed, and updated KEXTs `[internal/diff/md.go:84-89]()`. If the kernelcache is functionally unchanged, the tool provides a `SameKernelNote` to explain why KEXT diffing was skipped `[internal/diff/md.go:19-31]()`. The core logic for kernel fileset diffing resides in `kernel.Diff` `[internal/commands/kernel/diff.go:13-67]()`.
*   **DSC:** The tool identifies added, removed, or updated dylibs `[internal/commands/dsc/diff.go:37-41]()`. It tracks these changes via the `Dylibs` field, which holds a `MachoDiff` struct `[internal/diff/diff.go:177]()`.
*   **WebKit:** The system specifically tracks WebKit version strings extracted from the DSC to monitor browser engine changes across OS releases `[internal/diff/md.go:149-161]()`.
*   **KDK DWARF:** When KDKs are provided, the tool can perform structure diffing via DWARF metadata `[internal/diff/md.go:91-96]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Kernel["Kernel Version Diff"]
        NL_Kext["KEXT Add/Remove/Update"]
        NL_Dylib["DSC Dylib Changes"]
        NL_WebKit["WebKit Version Tracking"]
        NL_KDK_DWARF["KDK Structure Diffing (DWARF)"]
    end

    subgraph "Code_Entity_Space"
        KernelDiff["kernel.Diff"]
        MachoDiff["mcmd.MachoDiff"]
        SameNote["Diff.SameKernelNote()"]
        RenderMacho["renderMachoDiff()"]
        DSC_Diff["dsc.Diff"]
        KDKsTask["newKDKsTask()"]
        Diff_Dylibs["Diff.Dylibs"]
        Diff_Old_Webkit["Diff.Old.Webkit"]
        Diff_New_Webkit["Diff.New.Webkit"]
    end

    NL_Kernel --> KernelDiff
    KernelDiff --> SameNote
    NL_Kext --> MachoDiff
    NL_Dylib --> DSC_Diff
    DSC_Diff --> Diff_Dylibs
    Diff_Dylibs --> RenderMacho
    NL_WebKit --> Diff_Old_Webkit
    NL_WebKit --> Diff_New_Webkit
    NL_KDK_DWARF --> KDKsTask
```
Sources: `[internal/diff/diff.go:174-178]()`, `[internal/diff/md.go:19-31]()`, `[internal/commands/dsc/diff.go:37-41]()`, `[internal/commands/kernel/diff.go:13-67]()`, `[internal/diff/md.go:84-96]()`, `[internal/diff/md.go:149-161]()`

---

### Entitlements, Firmware, and File Diffing

For details on MachO entitlements, launchd configs, firmware components, feature flags, function starts, cstrings, localizations, OTA input mode, and sandbox profile diffing, see [Entitlements, Firmware, and File Diffing](#15.3).

Beyond core system binaries, `ipsw diff` monitors the security posture and configuration of the OS:

*   **Entitlements:** Compares Mach-O entitlement blobs to find new or escalated privileges across volumes `[internal/diff/md.go:110-114]()`.
*   **Launchd:** Diffs `launchd` configuration files to identify new background services `[internal/diff/md.go:135-140]()`.
*   **Firmware:** Compares non-kernel firmware components like iBoot and specialized processor images using `IBootDiff` `[internal/diff/diff.go:63-67]()`.
*   **Mach-O:** Detects changes in Mach-O binaries, providing detailed reports on updated sections `[internal/diff/md.go:99-104]()`.
*   **Sandbox:** Supports diffing binary sandbox profiles extracted from the kernelcache using a dedicated `sandboxTask` `[internal/diff/md.go:116-121]()`.
*   **Feature Flags:** Diffs per-volume feature flag Plists to track upcoming system features `[internal/diff/md.go:186-192]()`.
*   **Localizations:** Compares localized string resources (`.strings`, `.stringsdict`, `.loctable`) across firmware versions. The `parseLocalizations` function handles OTA and Directory input modes, while `locsJob` manages IPSW mode `[internal/diff/localizations.go:38-78]()`. It normalizes and filters English-only localization resources for comparison `[internal/diff/localizations.go:109-128]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Entitlements["MachO Entitlements Diff"]
        NL_Launchd["Launchd Config Diff"]
        NL_Firmware["Firmware Components Diff"]
        NL_MachO["MachO Binary Diff"]
        NL_Sandbox["Sandbox Profile Diff"]
        NL_FeatureFlags["Feature Flags Diff"]
        NL_Localizations["Localized Strings Diff"]
    end

    subgraph "Code_Entity_Space"
        Diff_Ents["Diff.Ents"]
        Diff_Launchd["Diff.Launchd"]
        Diff_Firmwares["Diff.Firmwares"]
        Diff_Machos["Diff.Machos"]
        Diff_Sandbox["Diff.Sandbox"]
        Diff_Features["Diff.Features"]
        Diff_Localizations["Diff.Localizations"]
        EntsRenderer["newEntsRenderer()"]
        LaunchdRenderer["newLaunchdRenderer()"]
        FirmwaresTask["newFirmwaresTask()"]
        MachosRenderer["newMachosRenderer()"]
        SandboxTask["newSandboxTask()"]
        FeaturesRenderer["newFeaturesRenderer()"]
        LocsJob["locsJob"]
        ParseLocalizations["parseLocalizations()"]
        PlistDiffStruct["PlistDiff"]
    end

    NL_Entitlements --> Diff_Ents
    Diff_Ents --> EntsRenderer
    NL_Launchd --> Diff_Launchd
    Diff_Launchd --> LaunchdRenderer
    NL_Firmware --> Diff_Firmwares
    Diff_Firmwares --> FirmwaresTask
    NL_MachO --> Diff_Machos
    Diff_Machos --> MachosRenderer
    NL_Sandbox --> Diff_Sandbox
    Diff_Sandbox --> SandboxTask
    NL_FeatureFlags --> Diff_Features
    Diff_Features --> FeaturesRenderer
    NL_Localizations --> Diff_Localizations
    Diff_Localizations --> LocsJob
    Diff_Localizations --> ParseLocalizations
    ParseLocalizations --> PlistDiffStruct
```
Sources: `[internal/diff/md.go:99-192]()`, `[internal/diff/diff.go:63-67]()`, `[internal/diff/localizations.go:38-78]()`, `[internal/diff/localizations.go:109-128]()`

---

### Output and Reporting

The results of a diff can be exported in several formats. The **Markdown** and **HTML** outputs are designed for human consumption, featuring collapsible sections and git-style syntax highlighting for binary changes.

*   **Markdown:** Generates a structured `README.md` with a Table of Contents and links to sub-reports like `DYLIBS.md` or `Entitlements.md` `[internal/diff/md.go:34-203]()`.
*   **HTML:** Uses a template-driven `diffMarkdownTemplate` to generate interactive reports `[internal/diff/format.go:26-280]()`. The HTML output includes a static shell, a contents sidebar, and ensures proper rendering of titles and diff highlighting `[internal/diff/format_test.go:31-169]()`.
*   **JSON:** Provides a machine-readable representation of the `Diff` struct via JSON marshaling.

Sources: `[internal/diff/md.go:34-203]()`, `[internal/diff/format.go:26-280]()`, `[cmd/ipsw/cmd/diff.go:134-135]()`, `[internal/diff/format_test.go:31-169]()`

---

