<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 1 Introduction to IPSW · fetched 2026-11-16 -->

# Introduction to IPSW

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/.ents_cache](hack/.ents_cache)
- [hack/.pcc_watch_state](hack/.pcc_watch_state)
- [hack/.watch_cache](hack/.watch_cache)
- [internal/ai/ai_test.go](internal/ai/ai_test.go)
- [internal/ai/orcarouter/orcarouter.go](internal/ai/orcarouter/orcarouter.go)
- [internal/ai/orcarouter/orcarouter_test.go](internal/ai/orcarouter/orcarouter_test.go)
- [pkg/aea/data/fcs-keys.gz](pkg/aea/data/fcs-keys.gz)
- [pkg/aea/data/fcs-keys.json](pkg/aea/data/fcs-keys.json)
- [pkg/img3/img3.go](pkg/img3/img3.go)
- [pkg/img3/img3_test.go](pkg/img3/img3_test.go)
- [www/docs/cli/ipsw/dyld/disass.md](www/docs/cli/ipsw/dyld/disass.md)
- [www/docs/cli/ipsw/macho/disass.md](www/docs/cli/ipsw/macho/disass.md)
- [www/docs/cli/ipsw/watch/pcc.md](www/docs/cli/ipsw/watch/pcc.md)
- [www/docs/cli/ipsw/watch/watch.md](www/docs/cli/ipsw/watch/watch.md)
- [www/docs/getting-started/installation.md](www/docs/getting-started/installation.md)
- [www/docs/introduction.md](www/docs/introduction.md)
- [www/docs/roadmap.md](www/docs/roadmap.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the **ipsw** project, a command-line research framework for iOS and macOS firmware analysis. This page covers the project's architecture, core components, and fundamental capabilities as a "Swiss Army Knife" for Apple research.

As a parent page, this introduction provides high-level context. For detailed technical specifications, refer to the following child pages:

*   **[System Architecture Overview](#1.1)** — Deep dive into the CLI tool, `ipswd` daemon, and major subsystems.
*   **[Key Concepts and Terminology](#1.2)** — Definitions of domain-specific terminology like `dyld_shared_cache`, `kernelcache`, `IMG4`, `AEA`, and `KASLR`.

Sources: [README.md:1-20](), [go.mod:1-11]()

---

## What is IPSW?

**ipsw** is a comprehensive command-line research framework designed for security researchers, reverse engineers, jailbreak developers, and iOS enthusiasts. The project provides an extensive toolkit for downloading, parsing, and analyzing Apple firmware files, interacting with iOS devices, and performing deep binary analysis [README.md:17-31]().

The name "ipsw" derives from Apple's firmware file format (`.ipsw` - iPhone Software), but the project has evolved into a complete research platform covering multiple Apple operating systems (iOS, macOS, watchOS, tvOS, visionOS) and firmware components [README.md:73-161]().

### Primary Use Cases

| Use Case | Description | Key Commands |
|----------|-------------|--------------|
| **Firmware Research** | Download and analyze iOS/macOS firmware files | `ipsw download`, `ipsw extract`, `ipsw info` |
| **Binary Analysis** | Parse Mach-O binaries, disassemble ARM code | `ipsw macho`, `ipsw dyld` |
| **Kernel Analysis** | Extract and symbolicate kernelcache | `ipsw kernel`, `ipsw symbolicate` |
| **Device Management** | Interact with iOS devices via USB | `ipsw idev` |
| **Crash Analysis** | Symbolicate crash logs and kernel panics | `ipsw symbolicate` |
| **Developer Tools** | SSH, debugging, app management | `ipsw ssh`, `ipsw appstore` |
| **AI Decompilation** | LLM-assisted code analysis | `ipsw macho disass --dec` |

Sources: [README.md:17-31](), [README.md:73-161](), [README.md:186-193]()

---

## Project Architecture

The **ipsw** project consists of two main executables and a modular internal architecture organized around specialized analysis engines and data acquisition systems [README.md:163-169](). The CLI is built using the `cobra` library [go.mod:72](), with `viper` handling configuration [go.mod:74]().

### Binary Entry Points

The project produces two main binaries:

| Binary | Entry Point | Purpose |
|--------|-------------|---------|
| **ipsw** | `cmd/ipsw/main.go` | Main CLI research tool with complete analysis capabilities [Makefile:71-75]() |
| **ipswd** | `cmd/ipswd/main.go` | REST API daemon for remote operations and automation [Makefile:83-90]() |

### Code Entity Space: Architecture Mapping

This diagram maps natural language system components to their specific code entities (packages and entry points).

```mermaid
graph TB
    subgraph "Entry_Points"
        CLI_NODE["ipsw_CLI"] -- "main" --> IPSW_MAIN["cmd/ipsw/main.go"]
        DAEMON_NODE["ipswd_Daemon"] -- "main" --> DAEMON_MAIN["cmd/ipswd/main.go"]
    end
    
    subgraph "Subcommand_Groups"
        IPSW_MAIN -- "Cobra_Cmd" --> ROOT["cmd/ipsw/cmd/root.go"]
        ROOT -- "AddCommand" --> DL["cmd/ipsw/cmd/download.go"]
        ROOT -- "AddCommand" --> DYLD_CMD["cmd/ipsw/cmd/dyld"]
        ROOT -- "AddCommand" --> MACHO_CMD["cmd/ipsw/cmd/macho"]
        ROOT -- "AddCommand" --> IDEV_CMD["cmd/ipsw/cmd/idev"]
        ROOT -- "AddCommand" --> SB_CMD["cmd/ipsw/cmd/sb"]
    end
    
    subgraph "Core_Analysis_Engines"
        MACHO["pkg/macho"]
        DYLD["pkg/dyld"]
        AEA["pkg/aea"]
        IMG4["pkg/img4"]
        IMG3["pkg/img3/img3.go"]
    end
    
    MACHO_CMD --> MACHO
    DYLD_CMD --> DYLD
    DL --> AEA
    AEA --> IMG4
    ROOT --> IMG3
    SB_CMD -- "closed_source" --> SB_PKG["pkg/sandbox"]
```
Sources: [go.mod:1-92](), [.goreleaser.yml:34-214](), [README.md:163-169](), [pkg/img3/img3.go:1-10](), [.gitignore:84-87](), [Makefile:71-90]()

---

## Embedded Data and Resources

The project includes several embedded data files that enable offline operation and reduce external dependencies. These include device traits, processor information, and decryption keys.

### Resource Mapping: Code Entity Space

This diagram associates system resources with the specific files and update mechanisms in the codebase.

```mermaid
graph LR
    subgraph "Embedded_Resources"
        FCS_JSON["pkg/aea/data/fcs-keys.json"]
        FCS_GZ["pkg/aea/data/fcs-keys.gz"]
        TRAITS["pkg/xcode/data/device_traits.json"]
    end
    
    subgraph "Update_Automation"
        UP_FCS["update_fcs_keys_(Makefile)"]
        UP_DEV["update_devs_(Makefile)"]
    end
    
    UP_FCS -- "generates" --> FCS_JSON
    UP_FCS -- "compresses" --> FCS_GZ
    UP_DEV -- "populates" --> TRAITS
```
Sources: [pkg/aea/data/fcs-keys.gz:1](), [pkg/aea/data/fcs-keys.json:1](), [Makefile:115-151]()

### FCS Keys Database
The project maintains an embedded database of Firmware Content Store (FCS) keys used for decrypting AEA-encrypted archives.
*   **Key Storage**: Keys are stored as base64 encoded strings in `pkg/aea/data/fcs-keys.json` and compressed in `pkg/aea/data/fcs-keys.gz` [pkg/aea/data/fcs-keys.json:1](), [pkg/aea/data/fcs-keys.gz:1]().
*   **Automation**: Keys are updated via specialized Makefile targets such as `update_fcs_keys_release` and `update_fcs_keys_beta` [Makefile:134-136](), [Makefile:142-151]().
*   **Device Traits**: Hardware identifiers are maintained in `device_traits.json` and updated via the `update_devs` target [Makefile:115-118]().

Sources: [pkg/aea/data/fcs-keys.gz:1](), [pkg/aea/data/fcs-keys.json:1](), [Makefile:115-151]()

---

## Build System and Distribution

The project uses a sophisticated multi-platform build system leveraging **GoReleaser** and **Zig** for cross-compilation [.goreleaser.yml:3-227]().

### Build Variants
*   **Standard**: Base CLI functionality [Makefile:71-75]().
*   **Extras**: Includes `libusb`, `objc`, `sandbox`, and `wallpaper` support [.goreleaser.yml:73-104]().
*   **Frida**: Adds dynamic instrumentation capabilities using the `frida` build tag [.goreleaser.yml:105-135]().
*   **iOS**: Native ARM64 build for execution on iOS devices, including entitlement injection via `hack/make/data/ent.plist` [Makefile:76-82]() and [.goreleaser.yml:52-72]().

### Cross-Compilation Strategy
The build system uses `zig cc` as a cross-compiler to target Linux (musl) and Windows (MinGW) from macOS [.goreleaser.yml:136-160]().

Sources: [.goreleaser.yml:34-227](), [Makefile:1-151](), [README.md:34-55](), [go.mod:1-92]()

---

## Next Steps

To continue exploring the IPSW codebase, visit the following child pages:

*   **[System Architecture Overview](#1.1)**: Explain the overall architecture including the CLI tool, daemon service, and major subsystems with architectural diagrams.
*   **[Key Concepts and Terminology](#1.2)**: Define key terms like IPSW, OTA, dyld_shared_cache, kernelcache, IMG4, AEA, KASLR, and other domain-specific terminology.

Sources: [README.md:1-203]()

---

