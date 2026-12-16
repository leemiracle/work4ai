<!-- source: DeepWiki mcp.deepwiki.com · repo AllsafeCyberSecurity/awesome-ghidra · page 2 Scripts and Plugins · fetched 2026-11-16 -->

# Scripts and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the scripts and plugins that extend Ghidra's functionality. These tools represent the largest category within the Awesome Ghidra ecosystem, encompassing approximately 25 different tools that range from basic automation scripts to sophisticated analysis plugins. This page covers the high-level categorization and integration patterns of these extensions, while detailed coverage of specific tool categories can be found in the following sub-sections: Analysis and Automation Scripts ([2.1](#2.1)), Cryptography Detection Tools ([2.2](#2.2)), Architecture-Specific Extensions ([2.3](#2.3)), and Advanced Analysis Plugins ([2.4](#2.4)).

For information about development environment tools that integrate with these scripts and plugins, see Development Environment ([3](#3)). For external integrations that connect Ghidra with other tools, see External Integrations ([5](#5)).

## Tool Ecosystem Overview

The Ghidra scripts and plugins ecosystem consists of community-developed extensions that enhance the core reverse engineering capabilities. These tools are distributed across multiple GitHub repositories and integrate with Ghidra through various mechanisms including Java plugins, Python scripts, and external bridge connections.

### Extension Distribution Map

```mermaid
graph TB
    subgraph "Core Ghidra Framework"
        GHIDRA_CORE["Ghidra SRE Framework"]
        PLUGIN_API["Plugin API (Java)"]
        SCRIPT_API["Script API (Python/Java)"]
        HEADLESS["Headless Analyzer"]
    end
    
    subgraph "Analysis Scripts Repositories"
        ALLSAFE_SCRIPTS["AllsafeCyberSecurity/ghidra_scripts"]
        NINJA_SCRIPTS["ghidraninja/ghidra_scripts"]
        MICHEL_SCRIPTS["0x6d696368/ghidra_scripts"]
        DUMP_SCRIPTS["Dump-GUY/ghidra_scripts"]
        HEADLESS_SCRIPTS["AllsafeCyberSecurity/headless_scripts"]
    end
    
    subgraph "Specialized Analysis Tools"
        FINDCRYPT_PY["AllsafeCyberSecurity/py-findcrypt-ghidra"]
        FINDCRYPT_CPP["d3v1l401/FindCrypt-Ghidra"]
        GHIDRAPAL["RolfRolles/GhidraPAL"]
        PCODE_EMU["kc0bfv/pcode-emulator"]
        OOANALYZER["cmu-sei/pharos/OOAnalyzerPlugin"]
    end
    
    subgraph "Architecture Extensions"
        GOTOOLS["felberj/gotools"]
        GHIDRA_EVM["adelapie/ghidra-evm"]
        EFISEEK["DSecurity/efiSeek"]
        JNI_HELPER["evilpan/jni_helper"]
        GHIDRAQUARK["quark-engine/ghidraquark"]
    end
    
    GHIDRA_CORE --> PLUGIN_API
    GHIDRA_CORE --> SCRIPT_API
    GHIDRA_CORE --> HEADLESS
    
    PLUGIN_API --> FINDCRYPT_CPP
    PLUGIN_API --> GOTOOLS
    PLUGIN_API --> GHIDRA_EVM
    PLUGIN_API --> OOANALYZER
    
    SCRIPT_API --> ALLSAFE_SCRIPTS
    SCRIPT_API --> NINJA_SCRIPTS
    SCRIPT_API --> MICHEL_SCRIPTS
    SCRIPT_API --> FINDCRYPT_PY
    SCRIPT_API --> GHIDRAPAL
    
    HEADLESS --> HEADLESS_SCRIPTS
    HEADLESS --> DUMP_SCRIPTS
```

Sources: [README.md:7-72]()

## Tool Categories and Integration Patterns

The scripts and plugins can be categorized based on their primary function and integration mechanism with Ghidra. Understanding these patterns helps users select appropriate tools for their analysis workflows.

### Integration Architecture

```mermaid
graph LR
    subgraph "Ghidra Process Space"
        GHIDRA_MAIN["Ghidra CodeBrowser"]
        PLUGIN_MGR["Plugin Manager"]
        SCRIPT_MGR["Script Manager"]
        ANALYSIS_MGR["Analysis Manager"]
    end
    
    subgraph "Python Integration Layer"
        GHIDRA_BRIDGE["justfoxing/ghidra_bridge"]
        IPYGHIDRA["fmagin/ipyghidra"]
        JYTHON_KERNEL["AllsafeCyberSecurity/ghidra-jython-kernel"]
    end
    
    subgraph "External Process Integration"
        RET_SYNC["bootleg/ret-sync"]
        DAENERYS["daenerys-sre/source"]
        LAZY_GHIDRA["AllsafeCyberSecurity/LazyGhidra"]
    end
    
    subgraph "Data Resources"
        GHIDRA_DATA["0x6d696368/ghidra-data"]
        FIDB_REPO["threatrack/ghidra-fidb-repo"]
        PATCH_DIFF["threatrack/ghidra-patchdiff-correlator"]
    end
    
    subgraph "Interactive Computing"
        JUPYTER_NOTEBOOK["Jupyter Notebook"]
        KOTLIN_KERNEL["GhidraJupyter/ghidra-jupyter-kotlin"]
        IPYTHON_CONSOLE["IPython Console"]
    end
    
    GHIDRA_MAIN --> PLUGIN_MGR
    GHIDRA_MAIN --> SCRIPT_MGR
    GHIDRA_MAIN --> ANALYSIS_MGR
    
    PLUGIN_MGR --> RET_SYNC
    SCRIPT_MGR --> GHIDRA_BRIDGE
    
    GHIDRA_BRIDGE --> IPYGHIDRA
    GHIDRA_BRIDGE --> IPYTHON_CONSOLE
    
    JYTHON_KERNEL --> JUPYTER_NOTEBOOK
    KOTLIN_KERNEL --> JUPYTER_NOTEBOOK
    
    ANALYSIS_MGR --> GHIDRA_DATA
    ANALYSIS_MGR --> FIDB_REPO
    ANALYSIS_MGR --> PATCH_DIFF
    
    DAENERYS --> GHIDRA_MAIN
    LAZY_GHIDRA --> GHIDRA_MAIN
```

Sources: [README.md:19-51]()

## Functional Categories

### Analysis and Automation Tools

Basic analysis scripts and automation tools form the foundation of the Ghidra scripting ecosystem. Key repositories include:

| Repository | Primary Function | Language |
|------------|------------------|----------|
| `AllsafeCyberSecurity/ghidra_scripts` | Malware analysis scripts | Python |
| `AllsafeCyberSecurity/headless_scripts` | Headless automation | Python |
| `ghidraninja/ghidra_scripts` | General reverse engineering | Mixed |
| `0x6d696368/ghidra_scripts` | RC4 decrypter, Yara search, stack strings | Python |

### Cryptography Detection

Specialized tools for identifying cryptographic constants and algorithms:

- `AllsafeCyberSecurity/py-findcrypt-ghidra` - Python implementation referencing findcrypt constants
- `d3v1l401/FindCrypt-Ghidra` - C++ plugin port with updated signature database

### Architecture-Specific Extensions

Platform and architecture-specific analysis tools:

| Tool | Target Architecture | Key Features |
|------|-------------------|--------------|
| `felberj/gotools` | Go binaries | Function recovery, type analysis |
| `adelapie/ghidra-evm` | Ethereum Virtual Machine | Bytecode disassembly, CFG generation |
| `DSecurity/efiSeek` | EFI firmware | Automated EFI file research |
| `evilpan/jni_helper` | Android JNI | JNI function signature mapping |

### Advanced Analysis Plugins

Sophisticated analysis frameworks providing deep inspection capabilities:

- `RolfRolles/GhidraPAL` - Program Analysis Library for advanced program analysis
- `kc0bfv/pcode-emulator` - PCode emulation for dynamic analysis
- `cmu-sei/pharos/OOAnalyzerPlugin` - Object-oriented construct recovery

Sources: [README.md:9-71]()

## Tool Distribution and Usage Patterns

### Repository Ownership Analysis

```mermaid
pie title "Script and Plugin Repository Distribution"
    "AllsafeCyberSecurity" : 5
    "Individual Contributors" : 20
    "Research Organizations" : 3
    "Commercial Organizations" : 2
```

The majority of scripts and plugins are developed by individual contributors, with AllsafeCyberSecurity being the most active organizational contributor. Research organizations like CMU SEI and commercial entities also contribute specialized tools.

### Integration Mechanism Distribution

The tools utilize different integration mechanisms based on their complexity and requirements:

- **Python Scripts**: Direct integration through Ghidra's Python scripting API
- **Java Plugins**: Full plugin architecture with GUI integration
- **External Bridges**: Separate processes communicating with Ghidra
- **Data Resources**: Supporting databases and signature collections

These integration patterns enable different levels of functionality while maintaining compatibility with Ghidra's plugin architecture and scripting capabilities.

Sources: [README.md:7-72]()

---

