<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/ai/ai_test.go](internal/ai/ai_test.go)
- [internal/ai/orcarouter/orcarouter.go](internal/ai/orcarouter/orcarouter.go)
- [internal/ai/orcarouter/orcarouter_test.go](internal/ai/orcarouter/orcarouter_test.go)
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



This page provides a high-level overview of installing and configuring the `ipsw` toolkit. It covers system requirements, installation methods, build variants, and initial configuration steps needed to get started with firmware analysis and device research.

For detailed instructions on package managers and building from source, see [Installation Methods](#2.1). For configuration file setup, environment variables, credential management, and schema generation, see [Configuration](#2.2). For containerized deployments of both CLI and daemon services, see [Docker Deployment](#2.3).

Sources: [www/docs/getting-started/installation.md:1-231](), [www/docs/getting-started/configuration.md:1-73]()

---

## Overview

The `ipsw` project distributes binaries and package formats designed for multi-platform firmware analysis [www/docs/introduction.md:5-10](). The toolkit primarily provides the main command-line interface (`ipsw`) for downloading, extracting, and analyzing Apple firmware, along with support for containerized deployments [www/docs/getting-started/installation.md:193-208]().

The installation method and build variant determine which features are available, as some variants include optional dependencies for USB communication (`libusb`), CPU emulation (`unicorn`), or dynamic instrumentation (`frida`) [www/docs/getting-started/installation.md:73-98]().

For complete installation instructions across Homebrew, Snap, AUR, Nix, and source builds, see [Installation Methods](#2.1).

Sources: [www/docs/getting-started/installation.md:20-152](), [www/docs/introduction.md:5-22]()

---

## System Requirements

### Core Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Operating System** | macOS, Linux, Windows, iOS | Multi-platform support for research workflows [www/docs/getting-started/installation.md:17-231](), [www/docs/introduction.md:5-10]() |
| **Architecture** | amd64, arm64, Universal | Native support for Apple Silicon, Intel, and Windows architectures [www/docs/getting-started/installation.md:65, 93, 149]() |

Title: Platform Build Variants to Distribution Artifacts
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_MAC["macOS_Extras_And_Frida_Build"]
        NL_LINUX["Linux_APFS_Mounting_Dependencies"]
    end
    
    subgraph "CodeEntitySpace"
        CE_EXTRAS["ipsw_macos_arm64_extras.tar.gz"]
        CE_FRIDA["ipsw_macos_arm64_frida.tar.gz"]
        CE_FUSE["apfs_fuse"]
    end
    
    NL_MAC --> CE_EXTRAS
    NL_MAC --> CE_FRIDA
    NL_LINUX --> CE_FUSE
```

Sources: [www/docs/getting-started/installation.md:20-41](), [www/docs/getting-started/installation.md:153-186](), [www/docs/getting-started/installation.md:195-208](), [www/docs/getting-started/installation.md:73-98]()

---

## Installation Methods Overview

Title: Distribution Channels to Binaries
```mermaid
graph LR
    subgraph "Distribution_Channels"
        BREW["brew_install_blacktop_tap_ipsw"]
        SNAP["sudo_snap_install_ipsw"]
        AUR["pacman_u_ipsw_bin"]
        SCOOP["scoop_install_blacktop_ipsw"]
        DOCKER["docker_pull_blacktop_ipsw"]
        MACPORTS["sudo_port_install_ipsw"]
    end
    
    subgraph "Output_Binaries"
        CLI_BIN["bin_ipsw"]
    end
    
    BREW --> CLI_BIN
    SNAP --> CLI_BIN
    DOCKER --> CLI_BIN
    SCOOP --> CLI_BIN
    MACPORTS --> CLI_BIN
    AUR --> CLI_BIN
```

For details on package manager channels, see [Installation Methods](#2.1).

Sources: [www/docs/getting-started/installation.md:20-231]()

---

## Build Variants and Features

`ipsw` provides different build variants to balance feature sets and platform dependencies.

### Build Variant Matrix

| Variant | Requirement | Included Features |
|-----------|------------|-------------------|
| **Standard** | Basic Go Runtime | Basic Mach-O analysis, downloads, extraction [www/docs/getting-started/installation.md:65]() |
| **Extras** | `libusb`, `unicorn` | USB interaction (`idev`), CPU emulation (`dyld emu`) [www/docs/getting-started/installation.md:73-81]() |
| **Frida** | `frida` | Dynamic Objective-C method tracing (`ipsw frida`) [www/docs/getting-started/installation.md:87-95]() |
| **Docker** | Docker Engine | Includes `apfs-fuse` for cross-platform DMG mounting [www/docs/getting-started/installation.md:201]() |

Title: Configuration Parameters to Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_CONFIG["YAML_Config_File"]
        NL_ENV["Environment_Variable"]
    end
    subgraph "CodeEntitySpace"
        CE_CONFIG_PATH["config.yaml"]
        CE_ENV_VAR["IPSW_DOWNLOAD_DEVICE"]
    end
    NL_CONFIG --> CE_CONFIG_PATH
    NL_ENV --> CE_ENV_VAR
```

Sources: [www/docs/getting-started/installation.md:73-98](), [www/docs/getting-started/configuration.md:1-73]()

---

## Docker and Containerization

The project provides Docker images to simplify the complex dependency chain required for full functionality on Linux, specifically for mounting APFS volumes and shared cache extraction [www/docs/getting-started/installation.md:193-208]().

- **ipsw CLI**: The `blacktop/ipsw` image includes `apfs-fuse`, allowing for the extraction of `dyld_shared_caches` from APFS DMGs pre-iOS 16 [www/docs/getting-started/installation.md:201]().

For complete details on container usage, mounting volumes, and running containerized services, see [Docker Deployment](#2.3).

Users typically alias the docker command to behave like a local binary:
`alias ipsw='docker run -it --rm -v $(pwd):/data blacktop/ipsw'` [www/docs/getting-started/installation.md:206]()

Sources: [www/docs/getting-started/installation.md:193-208]()

---

## Required Tools for Mounting DMGs

To use the `ipsw mount` command on non-macOS systems, the following filesystem drivers are required:

| Filesystem | Platform | Tool |
|------------|----------|------|
| **APFS** | Linux | `apfs-fuse` (required for iOS 10.3+) [www/docs/getting-started/installation.md:157-165]() |
| **HFS+** | Linux | `hfsprogs` (older firmware) [www/docs/getting-started/installation.md:167-182]() |

The tool automatically detects the filesystem type and uses the appropriate provider [www/docs/getting-started/installation.md:185]().

Sources: [www/docs/getting-started/installation.md:153-187]()

---

## Initial Configuration

`ipsw` supports configuration via YAML files and environment variables [www/docs/getting-started/configuration.md:1-73]().

1. **Configuration File**: Settings are stored in platform-specific locations such as `~/.config/ipsw/config.yml` (macOS), `/etc/ipsw/config.yml` (Linux), or `$AppData/ipsw/config.yml` (Windows) [www/docs/getting-started/configuration.md:19-54]().
2. **Environment Variables**: Parameters such as `IPSW_DOWNLOAD_DEVICE` can be passed directly to override or supply configuration options [www/docs/getting-started/configuration.md:69-73]().

For comprehensive configuration file options, environment variables, setting up credential vaults, and generating JSON schemas using `jsonschema`, see [Configuration](#2.2).

Sources: [www/docs/getting-started/configuration.md:1-73]()

---

## Next Steps

- For detailed setup options, review [Installation Methods](#2.1).
- For persistent settings and environment configuration, see [Configuration](#2.2).
- For container workflows, see [Docker Deployment](#2.3).
- To explore firmware download sources, continue to [Download System](#5).

---

