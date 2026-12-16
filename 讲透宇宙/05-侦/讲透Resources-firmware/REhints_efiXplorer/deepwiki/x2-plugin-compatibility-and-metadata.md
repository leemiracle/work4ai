<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/efiXplorer · extra page Plugin Compatibility and Metadata · fetched 2026-11-16 -->

# Plugin Compatibility and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [pics/efiXplorer.png](pics/efiXplorer.png)

</details>



This page documents the formal metadata declared for the efiXplorer IDA plugin in [ida-plugin.json:1-33](). This metadata is consumed by IDA Pro's plugin management system to identify, load, and categorise the plugin.

For information about what the plugin does once loaded — specifically its analysis pipeline — see [Analysis Pipeline](#1.1.1). For build system requirements and SDK version constraints, see [Build System](#2).

---

## Metadata Descriptor File

The single source of truth for plugin compatibility and metadata is [ida-plugin.json:1-33](). It conforms to IDA Pro's plugin descriptor schema, identified by the top-level field `IDAMetadataDescriptorVersion`.

[ida-plugin.json:1-2]()

The descriptor schema version is `1`. All plugin metadata is nested under the `"plugin"` key.

Sources: [ida-plugin.json:1-33]()

---

## Core Identity Fields

| Field | Value | Notes |
|---|---|---|
| `name` | `efiXplorer` | Display name shown in IDA Pro's plugin list |
| `entryPoint` | `efiXplorer` | Exported symbol IDA Pro calls to initialise the plugin |
| `version` | `6.2.0` | Semantic version of the plugin release |
| `license` | `GPL-3.0-only` | SPDX license identifier |
| `logoPath` | `pics/efiXplorer.png` | Path to the plugin logo, relative to the repo root |

[ida-plugin.json:4-10](), [ida-plugin.json:25-25]()

The `entryPoint` value `"efiXplorer"` is the symbol name that IDA Pro resolves from the compiled shared library (`.dll` / `.so` / `.dylib`) at load time. This must match the exported entry point name in the compiled plugin binary.

Sources: [ida-plugin.json:1-33]()

---

## IDA Version Requirement

```
idaVersions: ">=8.3"
```

[ida-plugin.json:7-7]()

The plugin requires **IDA Pro 8.3 or later**. This constraint is enforced by IDA Pro's plugin loader before the `entryPoint` symbol is called. Attempting to load the plugin in an older IDA installation will result in a version mismatch error from the IDA plugin manager.

Sources: [ida-plugin.json:7-7]()

---

## Platform Support

The plugin is distributed as a platform-specific shared library. Four target platforms are declared:

[ida-plugin.json:18-23]()

| Platform String | OS | Architecture |
|---|---|---|
| `windows-x86_64` | Windows | x86-64 |
| `linux-x86_64` | Linux | x86-64 |
| `macos-x86_64` | macOS | x86-64 (Intel) |
| `macos-aarch64` | macOS | AArch64 (Apple Silicon) |

**Note:** Linux AArch64 is not listed as a supported platform in [ida-plugin.json:18-23]().

The following diagram maps the declared platform strings to their corresponding build artifacts and operating systems.

**Diagram: Platform Strings to Build Artifacts**

```mermaid
graph TD
    JSON["ida-plugin.json\n(platforms array)"]

    JSON --> W["windows-x86_64"]
    JSON --> L["linux-x86_64"]
    JSON --> MX["macos-x86_64"]
    JSON --> MA["macos-aarch64"]

    W --> WA["efiXplorer64.dll"]
    L --> LA["efiXplorer64.so"]
    MX --> MXA["efiXplorer64.dylib\n(Intel)"]
    MA --> MAA["efiXplorer64.dylib\n(Apple Silicon)"]
```

Sources: [ida-plugin.json:18-23]()

---

## Classification: Categories and Keywords

IDA Pro's plugin marketplace and discovery system uses `categories` and `keywords` for indexing and search.

**Categories** ([ida-plugin.json:26-30]()):

| Category String | Meaning |
|---|---|
| `file-parsers-and-loaders` | The plugin includes firmware image parsing (via efiXloader) |
| `decompilation` | The plugin consumes Hex-Rays decompiler output |
| `vulnerability-research-and-exploit-development` | The plugin performs automated vulnerability detection |

**Keywords** ([ida-plugin.json:31-31]()):

- `firmware`
- `uefi`
- `efi`

Sources: [ida-plugin.json:26-31]()

---

## Metadata Structure Overview

The following diagram maps the logical sections of `ida-plugin.json` to the fields they contain, using the exact JSON key names from the file.

**Diagram: ida-plugin.json Field Map**

```mermaid
graph LR
    Root["ida-plugin.json"]
    Root --> IMDV["IDAMetadataDescriptorVersion\n= 1"]
    Root --> Plugin["plugin {}"]

    Plugin --> Name["name\n= efiXplorer"]
    Plugin --> EP["entryPoint\n= efiXplorer"]
    Plugin --> Ver["version\n= 6.2.0"]
    Plugin --> IDAVer["idaVersions\n= >=8.3"]
    Plugin --> Desc["description"]
    Plugin --> License["license\n= GPL-3.0-only"]
    Plugin --> Logo["logoPath\n= pics/efiXplorer.png"]

    Plugin --> URLs["urls {}"]
    URLs --> Repo["repository"]

    Plugin --> Authors["authors []"]
    Authors --> Author1["name: yeggor\nemail: yv@yegor.cc"]

    Plugin --> Platforms["platforms []"]
    Platforms --> P1["windows-x86_64"]
    Platforms --> P2["linux-x86_64"]
    Platforms --> P3["macos-x86_64"]
    Platforms --> P4["macos-aarch64"]

    Plugin --> Categories["categories []"]
    Categories --> C1["file-parsers-and-loaders"]
    Categories --> C2["decompilation"]
    Categories --> C3["vulnerability-research-and-exploit-development"]

    Plugin --> Keywords["keywords []"]
    Keywords --> K1["firmware"]
    Keywords --> K2["uefi"]
    Keywords --> K3["efi"]
```

Sources: [ida-plugin.json:1-33]()

---

## Author Attribution

[ida-plugin.json:11-16]()

| Field | Value |
|---|---|
| `name` | `yeggor` |
| `email` | `yv@yegor.cc` |

The `authors` array in [ida-plugin.json:11-16]() records a single author entry. This is metadata for the plugin registry; contributor attribution for individual sub-components of the analysis engine is covered in [efiXplorer Plugin](#1.1).

Sources: [ida-plugin.json:11-16]()

---

