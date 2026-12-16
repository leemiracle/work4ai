# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_data/credits.yaml](_data/credits.yaml)
- [_data/ipsw.yaml](_data/ipsw.yaml)
- [_data/mobile_assets.yaml](_data/mobile_assets.yaml)
- [_data/tipw_sync.yaml](_data/tipw_sync.yaml)

</details>



The Apple Knowledge repository serves as a comprehensive reference for Apple device information, formats, and protocols. It provides a centralized collection of reverse-engineered Apple technologies, system architectures, and device specifications in machine-readable formats. The repository aims to document Apple's technical landscape while ensuring all content adheres to legal requirements regarding proprietary information.

## Purpose and Scope

This repository contains:

- Data definitions for Apple system components in YAML format
- Documentation of security mechanisms and boot processes
- Hardware specifications and device information
- Firmware and software update resources
- Tools and libraries for analyzing Apple binaries
- Cryptographic system documentation

The information is maintained by the community and structured to be both human-readable and machine-processable, enabling programmatic access through multiple language interfaces.

## Repository Organization

The Apple Knowledge repository is organized around a central collection of YAML data files and supporting documentation.

```mermaid
graph TD
    subgraph "Repository Structure"
        README["README.md (Entry Point)"]
        DataDir["_data/ Directory"]
        DocsDir["docs/ Directory"]
        ToolsRef["Tool References"]
    end
    
    subgraph "Data Categories"
        Security["Security Components<br>(IMG4, PKI, Keys)"]
        Hardware["Hardware Definitions<br>(Cores, Devices)"]
        Firmware["Firmware & Boot<br>(iBoot, IPSW)"]
        Protocols["Protocol Specifications"]
        Assets["Mobile Assets"]
    end
    
    subgraph "Package Distribution"
        PythonPkg["Python Package"]
        RubyPkg["Ruby Package"]
        NodePkg["Node.js Package"]
        DocSite["Documentation Site"]
    end
    
    README --> DataDir
    README --> DocsDir
    README --> ToolsRef
    
    DataDir --> Security
    DataDir --> Hardware
    DataDir --> Firmware
    DataDir --> Protocols
    DataDir --> Assets
    
    DataDir --> PythonPkg
    DataDir --> RubyPkg
    DataDir --> NodePkg
    DataDir -- "Jekyll" --> DocSite
```

Sources: [README.md:32-37]()

### Data Organization

The repository's authoritative data is stored in YAML files within the `_data` directory, making it easily parsable and machine-readable. This structured approach enables automatic generation of documentation and language-specific packages.

Key data files include:

| Data File | Description | Purpose |
|-----------|-------------|---------|
| ipsw.yaml | iOS firmware information | Documents firmware files with their hashes and download URLs |
| mobile_assets.yaml | Apple mobile asset listings | Catalogs asset types and URLs for various system components |
| keys.yaml | Cryptographic keys | Documents keys used in Apple's security systems |
| cores.yaml | SoC definitions | Documents Apple's system-on-chip architectures |
| iboot.yaml | Boot configuration | Documents iBoot parameters and configurations |
| img4.yaml | IMG4 container format | Documents Apple's signed image format |

The repository leverages continuous integration to stay current, with automated processes that scrape data from sources like The iPhone Wiki.

Sources: [README.md:32-37](), [_data/ipsw.yaml:1-14](), [_data/mobile_assets.yaml:1-6]()

## Data Sources and Processing

The Apple Knowledge repository collects and processes data from multiple sources, transforming it into structured formats for consumption.

```mermaid
flowchart TD
    subgraph "External Data Sources"
        Wiki["The iPhone Wiki"]
        AppleSW["Apple Mobile Software"]
        AppleOS["Open Source Apple Code"]
        Community["Community Research"]
    end
    
    subgraph "Data Processing"
        Scrapers["Scraping Tools"]
        Manual["Manual Entry"]
        CI["CI/CD Pipeline"]
        DataFiles["YAML Data Files"]
    end
    
    subgraph "Distribution Channels"
        PyPkg["Python Package<br>(import apple_knowledge)"]
        RbPkg["Ruby Gem"]
        JSPkg["Node.js Package"]
        Docs["Jekyll Documentation Site"]
    end
    
    Wiki -- "Scrape" --> Scrapers
    AppleSW -- "Extract" --> Manual
    AppleOS -- "Reference" --> Manual
    Community -- "Contribute" --> Manual
    
    Scrapers --> DataFiles
    Manual --> DataFiles
    
    DataFiles -- "Trigger" --> CI
    CI -- "Build" --> PyPkg
    CI -- "Build" --> RbPkg
    CI -- "Build" --> JSPkg
    CI -- "Build" --> Docs
```

Sources: [README.md:30-45](), [_data/tipw_sync.yaml:7-9]()

### Primary Data Sources

The repository draws information from:

1. **The iPhone Wiki** - Scraped and processed automatically
2. **Apple's open source code** - Available through various Apple-maintained repositories
3. **Reverse engineering efforts** - Community contributions following legal guidelines
4. **Public documentation** - Official Apple documentation when available

Source data undergoes validation and transformation into YAML format before being committed to the repository.

Sources: [README.md:30-45](), [_data/tipw_sync.yaml:1-10]()

## Key Components

The Apple Knowledge repository documents several critical systems in Apple's ecosystem:

```mermaid
graph TD
    subgraph "Boot Security Architecture"
        SecureBoot["Secure Boot Chain"]
        IMG4["IMG4 Format<br>(_data/img4.yaml)"]
        iBoot["iBoot<br>(_data/iboot.yaml)"]
        LocalPolicy["Local Policy<br>(M1 Boot Policy)"]
        TrustCache["Trust Cache<br>(Authorized Binary Hashes)"]
    end
    
    subgraph "Cryptographic Infrastructure"
        PKI["Public Key Infrastructure<br>(_data/pki.yaml)"]
        Keys["Cryptographic Keys<br>(_data/keys.yaml)"]
        Keybags["Keybags"]
    end
    
    subgraph "Hardware Systems"
        SoC["System-on-Chip<br>(_data/cores.yaml)"]
        SEP["Secure Enclave<br>(_data/sep.yaml)"]
        Baseband["Baseband<br>(_data/baseband.yaml)"]
        T2["Apple T2 Security Chip<br>(bridgeOS)"]
    end
    
    subgraph "Data & Update Systems"
        IPSW["IPSW Firmware<br>(_data/ipsw.yaml)"]
        MobileAssets["Mobile Assets<br>(_data/mobile_assets.yaml)"]
        APFS["Apple File System"]
    end
    
    SecureBoot --> IMG4
    SecureBoot --> iBoot
    SecureBoot --> LocalPolicy
    SecureBoot --> TrustCache
    
    PKI --> Keys
    PKI --> IMG4
    
    SoC --> SEP
    SoC --> T2
    
    iBoot --> IPSW
    MobileAssets --> IPSW
```

Sources: [README.md:214-232](), [_data/ipsw.yaml:1-5](), [_data/mobile_assets.yaml:1-5]()

### Security Architecture

The repository documents Apple's layered security approach, including:

1. **Secure Boot Chain** - The process ensuring only trusted software runs on Apple devices
2. **IMG4 Container Format** - Apple's signed image format for firmware components
3. **Public Key Infrastructure** - Certificate hierarchies and signature verification systems
4. **Trust Cache** - Pre-authorized binary hash collections allowing code execution
5. **Local Policy** - Security policy configuration for Apple Silicon Macs

Sources: [README.md:214-224](), [README.md:239-241]()

### Hardware Documentation

Hardware components documented include:

1. **SoC Definitions** - Details on Apple's custom silicon designs
2. **Secure Enclave Processor (SEP)** - The security co-processor handling sensitive operations
3. **Baseband Processors** - Cellular modem firmwares and configurations
4. **T2 Security Chip** - The custom security controller in Intel-based Macs

Sources: [README.md:107-119](), [README.md:256-268]()

### Firmware and Updates

The repository catalogs firmware files and update mechanisms:

1. **IPSW Files** - iOS/iPadOS/tvOS firmware packages with metadata and verification hashes
2. **Mobile Assets** - OTA update components and their distribution infrastructure
3. **BridgeOS** - Firmware for the T2 security chip

Sources: [_data/ipsw.yaml:1-10](), [_data/mobile_assets.yaml:1-10](), [README.md:52-53]()

## Packaging and Distribution

The Apple Knowledge repository provides its data through multiple package formats to accommodate different development environments:

```mermaid
graph LR
    subgraph "Source Data"
        YAML[("YAML Files in _data/")]
    end
    
    subgraph "Build Process"
        BuildScripts["Build Scripts"]
        CI["GitHub Actions<br>CI/CD Pipeline"]
    end
    
    subgraph "Packages"
        Python["Python Package"]
        Ruby["Ruby Gem"]
        NodeJS["Node.js Package"]
        Jekyll["Jekyll Documentation"]
    end
    
    YAML --> BuildScripts
    BuildScripts --> CI
    
    CI --> Python
    CI --> Ruby
    CI --> NodeJS
    CI --> Jekyll
    
    Python -- "import apple_knowledge" --> PyUser["Python Applications"]
    Ruby -- "require 'apple_knowledge'" --> RbUser["Ruby Applications"]
    NodeJS -- "import appleKnowledge" --> JSUser["JavaScript Applications"]
    Jekyll -- "HTTP" --> WebUser["Web Browsers"]
```

Sources: [README.md:463-475]()

### Language-Specific Packages

The data is made available through:

1. **Python Package** - For Python applications and scripts
2. **Ruby Gem** - For Ruby applications, particularly useful for macOS development
3. **Node.js Package** - For JavaScript and web applications
4. **Documentation Site** - Generated with Jekyll for human browsing

The build process converts YAML files into appropriate formats for each target platform, ensuring consistency across all distribution channels.

Sources: [README.md:463-475]()

## Community and Contributions

The Apple Knowledge repository is a community effort, with contributions from numerous developers and researchers. Contributors are credited in the repository's credits file, and the community follows guidelines to ensure all content is legally sourced and documented.

Sources: [_data/credits.yaml:1-20](), [README.md:17-28](), [README.md:440-459]()

## Related Pages

For more specific information on particular subsystems, refer to these related pages:

- For repository structure details, see [Repository Structure](#1.1)
- For documentation organization, see [Documentation Organization](#1.2)
- For data format definitions, see [Data Format Definitions](#2)
- For information on data processing systems, see [Data Processing Systems](#3)
- For details on packaging and distribution, see [Packaging and Distribution](#4)

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [README.md](README.md)
- [_data/credits.yaml](_data/credits.yaml)
- [_data/ipsw.yaml](_data/ipsw.yaml)
- [_data/mobile_assets.yaml](_data/mobile_assets.yaml)
- [_data/tipw_sync.yaml](_data/tipw_sync.yaml)
- [_packages/node/node.iml](_packages/node/node.iml)
- [_packages/python/python.iml](_packages/python/python.iml)

</details>



This document provides a technical overview of the Apple Knowledge repository's organization, including directory structure, data formats, and build systems. It explains how the repository is structured to store and process information about Apple's hardware, software, and security systems. For information about navigating the documentation itself, see [Documentation Organization](#1.2).

## High-Level Repository Organization

The Apple Knowledge repository is organized to efficiently store, process, and distribute information about Apple systems through various channels.

```mermaid
graph TD
    Root["apple-knowledge"]
    Data["_data/ (YAML Data Files)"]
    Docs["docs/ (Documentation)"]
    Packages["_packages/ (Distribution)"]
    GitHubActions["GitHub Actions (CI/CD)"]
    
    Root --> Data
    Root --> Docs
    Root --> Packages
    Root --> GitHubActions
    
    Data --> |"contains"| YAMLFiles["YAML definitions for Apple formats & protocols"]
    
    Packages --> Python["Python Package"]
    Packages --> Ruby["Ruby Package"] 
    Packages --> Node["Node.js Package"]
    
    GitHubActions --> |"generates"| Site["Documentation Site"]
    GitHubActions --> |"builds & publishes"| Distributions["Distribution Packages"]
    
    Data --> |"used by"| GitHubActions
    Docs --> |"used by"| GitHubActions
    
    Distributions --> PyPI["PyPI Registry"]
    Distributions --> RubyGems["RubyGems Registry"]
    Distributions --> NPM["NPM Registry"]
```

Sources: [README.md:1-525](), [.gitignore:1-87]()

## Data Directory Structure

The primary source of information in the repository is the `_data/` directory, which contains YAML files that define various aspects of Apple systems.

```mermaid
graph TD
    Data["_data/"]
    
    Data --> SecurityFiles["Security-related files"]
    Data --> HardwareFiles["Hardware-related files"]
    Data --> SoftwareFiles["Software-related files"]
    Data --> FirmwareFiles["Firmware-related files"]
    Data --> MetaData["Metadata files"]
    
    SecurityFiles --> IMG4["img4.yaml (IMG4 container format)"]
    SecurityFiles --> Keys["keys.yaml (cryptographic keys)"]
    SecurityFiles --> Keybags["keybags/*.yaml (keybag definitions)"]
    SecurityFiles --> PKI["pki.yaml (Public Key Infrastructure)"]
    
    HardwareFiles --> Cores["cores.yaml (SoC definitions)"]
    HardwareFiles --> Devices["devices.yaml (device specifications)"]
    HardwareFiles --> Baseband["baseband.yaml (baseband configuration)"]
    HardwareFiles --> SMC["smc.yaml (System Management Controller)"]
    
    SoftwareFiles --> APNS["apns.yaml (Apple Push Notification)"]
    SoftwareFiles --> BootArgs["boot_args.yaml (boot arguments)"]
    SoftwareFiles --> NVRAM["nvram.yaml (NVRAM variables)"]
    SoftwareFiles --> UUID["uuid.yaml (unique identifiers)"]
    
    FirmwareFiles --> IPSW["ipsw.yaml (firmware files)"]
    FirmwareFiles --> MobileAssets["mobile_assets.yaml (mobile asset URLs)"]
    
    MetaData --> Credits["credits.yaml (contributor information)"]
    MetaData --> TIPWSync["tipw_sync.yaml (iPhone Wiki sync state)"]
```

The `_data/` directory serves as the centralized knowledge base containing machine-readable YAML files that define various aspects of Apple's systems. These files are the authoritative source for the information distributed by the repository.

Sources: [README.md:30-37](), [_data/ipsw.yaml:1-11](), [_data/mobile_assets.yaml:1-7](), [_data/tipw_sync.yaml:1-6](), [_data/credits.yaml:1-5]()

## Package Distribution System

The repository's data is packaged for use in different programming languages through a build system that converts YAML data into language-specific formats.

```mermaid
graph LR
    YAML["_data/ YAML Files"]
    
    YAML --> BuildPy["Python Build"]
    YAML --> BuildRuby["Ruby Build"]
    YAML --> BuildNode["Node.js Build"]
    YAML --> BuildJekyll["Jekyll Build"]
    
    BuildPy --> PythonStruct["Python Package Structure"]
    BuildRuby --> RubyStruct["Ruby Package Structure"]
    BuildNode --> NodeStruct["Node.js Package Structure"]
    BuildJekyll --> DocStruct["Documentation Structure"]
    
    PythonStruct --> PyAPI["Python API (apple_data package)"]
    RubyStruct --> RubyAPI["Ruby API (apple_data gem)"]
    NodeStruct --> NodeAPI["Node.js API (apple-data package)"]
    DocStruct --> WebAPI["Web/HTTP API"]
    
    subgraph "Package Directories"
        PythonStruct --- PyDir["_packages/python/"]
        RubyStruct --- RubyDir["_packages/ruby/"]
        NodeStruct --- NodeDir["_packages/node/"]
    end
    
    subgraph "Shared Resources"
        PyDir --> PyShare["share/ (JSON resources)"]
        RubyDir --> RubyShare["share/ (JSON resources)"]
        NodeDir --> NodeShare["share/ (JSON resources)"]
    end
```

Each language-specific package follows a similar pattern:
1. YAML files from `_data/` are processed during the build
2. Built data is stored in language-specific formats in `share/` directories
3. Language-specific APIs are provided to access the data
4. Packages are deployed to their respective package registries (PyPI, RubyGems, NPM)

Sources: [README.md:30-37](), [.gitignore:9-12](), [_packages/python/python.iml:1-27](), [_packages/node/node.iml:1-21]()

## Build and CI/CD Pipeline

The repository uses GitHub Actions for CI/CD to automate building and deploying packages and documentation.

```mermaid
flowchart TD
    subgraph "Data Sources"
        TIPW[("The iPhone Wiki")]
        Manual[("Manual Research Data")]
    end
    
    subgraph "Data Processing"
        tipwTasks["Rake Tasks: tipw:*"]
        dataDir["_data/ Directory"]
        ciUpdate["GitHub Action: update.yml"]
    end
    
    subgraph "Build & Distribution"
        buildPython["build-python.yml"]
        buildRuby["build-ruby.yml"]
        buildNode["build-node.yml"]
        buildJekyll["build-jekyll.yml"]
        
        publishPyPI["publish-pypi.yml"]
        publishGem["publish-gem.yml"]
        publishNpm["publish-npm.yml"]
        publishSite["publish-site.yml"]
    end
    
    TIPW --> |"Scrape Data"| tipwTasks
    Manual --> |"Create/Edit"| dataDir
    
    tipwTasks --> dataDir
    dataDir --> |"Trigger Update"| ciUpdate
    ciUpdate --> |"Automated PR"| dataDir
    
    ciUpdate --> buildPython & buildRuby & buildNode & buildJekyll
    
    buildPython --> |"On merge to main"| publishPyPI
    buildRuby --> |"On merge to main"| publishGem
    buildNode --> |"On merge to main"| publishNpm
    buildJekyll --> |"On merge to main"| publishSite
    
    publishPyPI --> |"Deploy"| PyPI[("PyPI Registry")]
    publishGem --> |"Deploy"| RubyGems[("RubyGems Registry")]
    publishNpm --> |"Deploy"| NPM[("NPM Registry")]
    publishSite --> |"Deploy"| GitHubPages[("GitHub Pages")]
```

This workflow enables continuous updates from external sources like The iPhone Wiki, with automated processing and deployment of new information to all distribution channels.

Sources: [README.md:463-477](), [.vscode/extensions.json:1-7]()

## Repository File Structure

The following table outlines the key files and directories in the repository and their purposes:

| Path | Description |
|------|-------------|
| `_data/` | Primary data source containing YAML definition files |
| `_data/keybags/` | Directory containing keybag definition YAML files |
| `docs/` | Documentation files, organized by topic |
| `_packages/python/` | Python package source files and build scripts |
| `_packages/ruby/` | Ruby package source files and build scripts |
| `_packages/node/` | Node.js package source files and build scripts |
| `_site/` | Generated Jekyll documentation site (not in repository) |
| `README.md` | Entry point and overview of the repository |
| `.github/workflows/` | GitHub Actions workflow definitions for CI/CD |

The ignored directories (from `.gitignore`) provide additional insights into the build process:
- `_site`: Generated Jekyll site (not committed to repository)
- `_packages/*/share/**/*`: Generated JSON data files (built during the package process)
- `vendor`: External dependencies (managed by package managers)

Sources: [README.md:1-525](), [.gitignore:1-87]()

## Data Collection and Synchronization

The repository collects data from various sources, with a significant portion coming from The iPhone Wiki. The synchronization state is tracked in `_data/tipw_sync.yaml`.

```mermaid
flowchart LR
    subgraph "External Sources"
        TIPW["The iPhone Wiki"]
        OpenSource["Apple Open Source"]
        Research["Manual Research"]
    end
    
    subgraph "Repository Data"
        DataDir["_data/ Directory"]
        tipwSync["tipw_sync.yaml"]
        YAMLFiles["YAML Definition Files"]
    end
    
    subgraph "Synchronization Process"
        Scraper["TIPW Scraper"]
        SyncTask["Synchronization Tasks"]
        PRProcess["Pull Request Process"]
    end

    TIPW --> Scraper
    Scraper --> tipwSync
    tipwSync --> |"tracks sync state"| SyncTask
    SyncTask --> |"updates"| YAMLFiles
    
    OpenSource --> Research
    Research --> PRProcess
    PRProcess --> DataDir
    
    YAMLFiles --> DataDir
```

The repository tracks sync state with The iPhone Wiki, capturing information like firmware keys, device specifications, and other technical details from external sources.

Sources: [_data/tipw_sync.yaml:1-751](), [README.md:30-45]()

## Conclusion

The Apple Knowledge repository is structured to efficiently collect, store, process, and distribute information about Apple systems through various channels. The core YAML data in the `_data/` directory serves as the authoritative source, which is then processed into different formats for consumption by various programming languages and systems. The repository's CI/CD pipeline automates the building and deployment of packages and documentation.

---

# Page: Documentation Organization

# Documentation Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [README.md](README.md)
- [_config.yml](_config.yml)
- [_data/credits.yaml](_data/credits.yaml)
- [_data/ipsw.yaml](_data/ipsw.yaml)
- [_data/mobile_assets.yaml](_data/mobile_assets.yaml)
- [_data/tipw_sync.yaml](_data/tipw_sync.yaml)
- [_plugins/jekyll_data_formats.rb](_plugins/jekyll_data_formats.rb)

</details>



This document explains how documentation is structured and organized within the Apple Knowledge repository, providing guidance on how to navigate the documentation ecosystem and understand the relationship between various documentation components.

## Purpose and Scope

The documentation organization system in Apple Knowledge serves to provide a consistent, navigable reference for Apple device information. This document specifically covers:

- The hierarchical organization of documentation content
- How data files relate to documentation
- The transformation process from source data to final documentation
- Methods for navigating and cross-referencing information

For information about the physical repository structure and key directories, see [Repository Structure](#1.1).

Sources: [README.md:19-29]()

## Documentation Hierarchy

The Apple Knowledge documentation follows a hierarchical numbering system that organizes content into major sections and subsections:

```mermaid
graph TD
    Root["Apple Knowledge Documentation"] --> Section1["1. Overview"]
    Root --> Section2["2. Data Format Definitions"]
    Root --> Section3["3. Data Processing Systems"]
    Root --> Section4["4. Packaging and Distribution"]
    Root --> Section5["5. Development and CI/CD"]
    
    Section1 --> S1_1["1.1 Repository Structure"]
    Section1 --> S1_2["1.2 Documentation Organization"]
    
    Section2 --> S2_1["2.1 IMG4 and Security Architecture"]
    Section2 --> S2_2["2.2 SoC and Board Definitions"]
    Section2 --> S2_3["2.3 Boot Process and iBoot"]
    Section2 --> S2_4["2.4 Cryptographic Keys and Keybags"]
    Section2 --> S2_5["2.5 Factory Data Restore and APNS"]
    Section2 --> S2_6["2.6 Kernel Extensions and I/O Registry"]
    
    Section3 --> S3_1["3.1 The iPhone Wiki Data Collection"]
    Section3 --> S3_2["3.2 Automated Updates"]
    
    Section4 --> S4_1["4.1 Python Package"]
    Section4 --> S4_2["4.2 Ruby Package"]
    Section4 --> S4_3["4.3 Node.js Package"]
    Section4 --> S4_4["4.4 Documentation Site"]
    
    Section5 --> S5_1["5.1 CI/CD Pipelines"]
    Section5 --> S5_2["5.2 Build Processes"]
    Section5 --> S5_3["5.3 Contribution Guidelines"]
```

This hierarchical structure provides a consistent way to navigate and reference specific sections of the documentation.

Sources: [README.md:30-46](), [_config.yml:15-36]()

## Documentation Sources

The Apple Knowledge documentation is sourced from multiple components:

1. **Data Files**: YAML files in the `_data/` directory containing structured information
2. **Markdown Documents**: Handwritten documentation files in the repository
3. **External References**: Links to other repositories and resources
4. **Generated Content**: Automatically processed documentation derived from data files

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        YAMLData["YAML Data Files\n(_data/*.yaml)"]
        MarkdownDocs["Markdown Documentation\n(*.md)"]
        ExternalSources["External Sources\n(TheiPhoneWiki, etc.)"]
    end
    
    subgraph "Documentation System"
        JekyllDataPlugin["jekyll_data_formats.rb\nformats_for_data() Method"]
        JekyllEngine["Jekyll Site Generator"]
    end
    
    subgraph "Documentation Outputs"
        HTMLDocs["HTML Documentation"]
        JSONData["JSON Data"]
        PlistData["Property List Data"]
        
        Packages["Language Packages\nPython/Ruby/Node.js"]
        DocSite["Documentation Site\n(GitHub Pages)"]
    end
    
    YAMLData --> JekyllDataPlugin
    MarkdownDocs --> JekyllEngine
    ExternalSources --> YAMLData
    
    JekyllDataPlugin --> JSONData
    JekyllDataPlugin --> PlistData
    JekyllEngine --> HTMLDocs
    
    JSONData --> Packages
    HTMLDocs --> DocSite
```

Sources: [README.md:31-39](), [_plugins/jekyll_data_formats.rb:9-28]()

## Data-Documentation Relationship

A core aspect of the documentation organization is the relationship between data files in the `_data/` directory and their corresponding documentation. Each data file typically corresponds to a specific aspect of Apple systems:

| Data File | Documentation Section | Purpose |
|-----------|------------------------|---------|
| `img4.yaml` | [2.1 IMG4 and Security](#2.1) | Defines IMG4 container format structures |
| `cores.yaml` | [2.2 SoC and Board Definitions](#2.2) | Documents Apple silicon specs |
| `iboot.yaml` | [2.3 Boot Process](#2.3) | iBoot configuration details |
| `keys.yaml` | [2.4 Cryptographic Keys](#2.4) | Security key definitions |
| `fdr.yaml` | [2.5 Factory Data Restore](#2.5) | FDR process documentation |
| `kext.yaml` | [2.6 Kernel Extensions](#2.6) | Kernel extension information |
| `tipw_sync.yaml` | [3.1 iPhone Wiki Data](#3.1) | Records of iPhone Wiki synchronization |
| `mobile_assets.yaml` | [2.5 Factory Data Restore](#2.5) | Mobile asset information |

This relationship ensures that structured data is both machine-readable and accessible through human-friendly documentation.

Sources: [_data/img4.yaml](), [_data/tipw_sync.yaml:1-7](), [_data/mobile_assets.yaml:1-5](), [README.md:32-38]()

## Data Processing System

The Apple Knowledge repository uses a Jekyll-based processing system to transform YAML data files into various formats. This is implemented through the `jekyll_data_formats.rb` plugin:

```mermaid
graph TD
    YAMLData["YAML Data Files\n(_data/*.yaml)"] --> JekyllPlugin["jekyll_data_formats.rb"]
    
    subgraph "Plugin Processing"
        ReadData["Read YAML Data"]
        Transform["transform_hash()\nConvert Encodings"]
        FormatJSON["Generate JSON"]
        FormatYAML["Generate YAML"]
        FormatPlist["Generate Property List"]
    end
    
    JekyllPlugin --> ReadData
    ReadData --> Transform
    Transform --> FormatJSON
    Transform --> FormatYAML
    Transform --> FormatPlist
    
    FormatJSON --> GeneratedJSON["JSON API Files"]
    FormatYAML --> GeneratedYAML["YAML Data Files"]
    FormatPlist --> GeneratedPlist["Property List Files"]
    
    GeneratedJSON --> PythonPkg["Python Package\nget_data() API"]
    GeneratedJSON --> RubyPkg["Ruby Package"]
    GeneratedJSON --> NodePkg["Node.js Package\ngetData() API"]
```

The plugin performs these key functions:
1. Reads YAML data from the `_data/` directory
2. Transforms the data to ensure proper encoding
3. Converts the data into JSON, YAML, and Property List formats
4. Makes these formats available as part of the documentation

This system enables both human-readable documentation and machine-accessible APIs.

Sources: [_plugins/jekyll_data_formats.rb:30-63](), [README.md:30-39]()

## Navigation and Cross-referencing

Documentation in the Apple Knowledge repository can be navigated in several ways:

1. **Hierarchical References**: Pages can be referenced by their section numbers (e.g., [1.1], [2.4])
2. **README Links**: The README.md serves as an entry point with direct links to key sections
3. **GitHub Navigation**: Content can be browsed directly through the GitHub repository interface
4. **Documentation Site**: The generated site provides a navigable web interface

Cross-references between pages use the numeric section identifiers in square brackets, providing a stable reference system even if page titles change over time.

For example:
- To reference Repository Structure: [1.1]
- To reference Cryptographic Keys: [2.4]

Sources: [README.md:106-108](), [_config.yml:20-36]()

## Documentation Format Outputs

The documentation exists in multiple formats to serve different needs:

1. **HTML**: Rendered documentation for human reading (via GitHub Pages)
2. **JSON**: Structured data for programmatic access
3. **Property Lists**: Apple-specific format for native tools
4. **Language Packages**: Specifically formatted for Python, Ruby, and Node.js

This multi-format approach enables both human consumption and programmatic integration of the knowledge base.

Sources: [_plugins/jekyll_data_formats.rb:56-63](), [_config.yml:36-40]()

## Labeling and Categorization

The repository also employs a labeling system to categorize different types of content:

```mermaid
graph TD
    Updates["Repository Updates"] --> DataUpdate["data-update\n_data/** files"]
    Updates --> TextUpdate["text-update\n**/*.md files"]
    Updates --> ToolUpdate["tool-update\n_tools/** files"]
    Updates --> CodeUpdate["code-update\n**/*.rb, Gemfile, etc."]
```

This labeling system helps organize contributions and changes to the documentation.

Sources: [.github/labeler.yml:1-16]()

## Conclusion

The documentation organization in the Apple Knowledge repository follows a hierarchical, data-driven approach that maintains a clear relationship between structured data and human-readable documentation. By processing data files into multiple formats, the system ensures that information is accessible both to humans and to automated systems.

This organization enables efficient navigation, cross-referencing, and contributes to maintaining a comprehensive knowledge base of Apple systems and formats.

---

# Page: Data Format Definitions

# Data Format Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.md](CREDITS.md)
- [README.md](README.md)
- [_data/credits.yaml](_data/credits.yaml)
- [_data/ipsw.yaml](_data/ipsw.yaml)
- [_data/mobile_assets.yaml](_data/mobile_assets.yaml)
- [_data/tipw_sync.yaml](_data/tipw_sync.yaml)

</details>



The Apple Knowledge repository provides a comprehensive collection of standardized definitions for Apple's proprietary data formats, protocols, and structures. This page explains how these data formats are organized, their purpose, and how they relate to each other in the repository's knowledge base.

## Purpose and Scope

The data format definitions serve as the foundational reference for reverse-engineered Apple formats. They provide machine-readable specifications in YAML format that can be:

- Used by various tools to parse and manipulate Apple's proprietary formats
- Accessed consistently through multiple programming languages
- Viewed as documentation for research and development

For specific format details, see the dedicated pages for [IMG4 and Security Architecture](#2.1), [SoC and Board Definitions](#2.2), [Boot Process and iBoot](#2.3), [Cryptographic Keys and Keybags](#2.4), [Factory Data Restore and APNS](#2.5), and [Kernel Extensions](#2.6).

## Data Organization Structure

### YAML Structure Pattern

```mermaid
graph TD
    Root["\"_data/ Directory\""] --> MetaSection["\"metadata Section\""]
    Root --> Collections["\"Format-Specific Collections\""]
    MetaSection --> Description["\"description: Format purpose\""]
    MetaSection --> Credits["\"credits: Attribution sources\""]
    Collections --> Records["\"Individual Records\""]
    Records --> Fields["\"Format-Specific Fields\""]
```

Each YAML file in the `_data` directory follows a consistent structure pattern:
1. A `metadata` section containing description and attribution information
2. One or more collections containing individual records
3. Records with format-specific fields and values

Sources: [_data/ipsw.yaml:1-5](), [_data/mobile_assets.yaml:1-5]()

## Primary Data Format Categories

The repository contains definitions for several categories of Apple data formats:

```mermaid
graph TD
    subgraph "Data Format Categories"
        Boot["\"Boot Process\""]
        Security["\"Security\""]
        Hardware["\"Hardware\""]
        System["\"System Configuration\""]
        Distribution["\"Distribution\""]
    end
    
    Boot --> iBoot["\"iBoot Configuration\n(iboot.yaml)\""]
    Boot --> SecureROM["\"SecureROM\n(securerom.yaml)\""]
    Boot --> BootArgs["\"Boot Arguments\n(boot_args.yaml)\""]
    
    Security --> IMG4["\"IMG4 Container Format\n(img4.yaml)\""]
    Security --> PKI["\"Public Key Infrastructure\n(pki.yaml)\""]
    Security --> Keys["\"Cryptographic Keys\n(keys.yaml)\""]
    Security --> Keybags["\"Keybags\n(keybags/*.yaml)\""]
    Security --> SEP["\"Secure Enclave\n(sep.yaml)\""]
    
    Hardware --> Cores["\"SoC Definitions\n(cores.yaml)\""]
    Hardware --> Baseband["\"Baseband\n(baseband.yaml)\""]
    Hardware --> SMC["\"System Management Controller\n(smc.yaml)\""]
    
    System --> NVRAM["\"NVRAM Variables\n(nvram.yaml)\""]
    System --> SysCfg["\"System Configuration\n(syscfg.yaml)\""]
    System --> UUID["\"Unique Identifiers\n(uuid.yaml)\""]
    
    Distribution --> IPSW["\"IPSW Firmware Files\n(ipsw.yaml)\""]
    Distribution --> MobileAssets["\"Mobile Assets\n(mobile_assets.yaml)\""]
    Distribution --> FDR["\"Factory Data Restore\n(fdr.yaml)\""]
```

Sources: [README.md:121-142](), [README.md:143-182](), [README.md:210-232]()

## Firmware Distribution Formats

### IPSW Files

IPSW (iPhone Software) files are Apple's standard package format for iOS, iPadOS, tvOS, and other operating system updates. The repository documents these files with extensive metadata.

```mermaid
graph TD
    subgraph "IPSW YAML Structure"
        IPSWCollection["\"ipsw_files Collection\""] --> IPSWEntry["\"Individual IPSW Entry\n(e.g., AppleTV2,1_4.1_8M89_Restore.ipsw)\""]
        IPSWEntry --> URLs["\"urls: Download sources\""]
        IPSWEntry --> Hashes["\"hashes: Cryptographic hashes\n(md5, sha1, sha2-*)\""]
        IPSWEntry --> IPSWMeta["\"metadata Section\""]
        IPSWMeta --> BuildNumber["\"build_number: Build identifier\""]
        IPSWMeta --> Version["\"version: OS version\""]
        IPSWMeta --> Products["\"products: Compatible devices\""]
        IPSWMeta --> BuildIDs["\"build_identities: Security identifiers\""]
    end
```

Example record from the IPSW database:

| Field | Example Value |
|-------|---------------|
| `urls[0].url` | `https://secure-appldnld.apple.com/AppleTV/061-8940.20100926.Tvtnz/AppleTV2,1_4.1_8M89_Restore.ipsw` |
| `hashes.sha1` | `68647d6ce163fc20891ca5bcff647c8eecc2b8d9` |
| `metadata.build_number` | `8M89` |
| `metadata.version` | `4.1` |
| `metadata.products` | `[iProd2,1, AppleTV2,1]` |
| `metadata.build_identities` | `[75d814d5f95dd137efcfd0e0daef1f2ba53cfda7, ef5e70c75a8cdf5c9bfabdd63f9a0defff9289e6]` |

Sources: [_data/ipsw.yaml:9-49]()

### Mobile Assets

Apple devices download various assets using a component called Mobile Asset Downloader. The `mobile_assets.yaml` file catalogs these asset types with their URLs and metadata.

```mermaid
graph TD
    subgraph "Mobile Assets YAML Structure"
        MobileAssets["\"mobile_assets Collection\""] --> Asset["\"Individual Asset Entry\""]
        Asset --> AssetURL["\"url: Asset catalog URL\""]
        Asset --> Description["\"description: Purpose of asset\""]
        Asset --> Tags["\"tags: Categorization labels\""]
        Asset --> Devices["\"devices: Compatible devices\""]
        Asset --> AssetType["\"asset_type: Internal identifier\""]
    end
```

Mobile assets include various component types:

| Asset Type | Description | Example Devices |
|------------|-------------|-----------------|
| `com.apple.MobileAsset.SoftwareUpdate` | HomePod OS updates | AudioAccessory1,1, AudioAccessory1,2 |
| `com.apple.bridgeOSIPSW` | T2 security chip updates | - |
| `com.apple.MobileAsset.MobileAccessoryUpdate.A2084.EA` | AirPods Pro firmware | AirPods2,2, iProd8,1 |
| `com.apple.MobileAsset.Font2` | Font resources | - |
| `com.apple.MobileAsset.VoiceServices.VoiceResources` | Voice synthesis data | - |

Sources: [_data/mobile_assets.yaml:6-59](), [_data/mobile_assets.yaml:208-257]()

## External Knowledge Integration

The repository integrates knowledge from external sources, particularly The iPhone Wiki. The sync state with these external resources is tracked in `tipw_sync.yaml`.

```mermaid
graph TD
    subgraph "The iPhone Wiki Sync Structure"
        Categories["\"tipw_categories\""] --> FirmwareKeys["\"tipw_firmware_keys: Category:All_Key_Pages\""]
        Categories --> Firmwares["\"tipw_firmwares: Category:Firmware\""]
        FirmwareKeys --> WikiPages["\"Individual Wiki Pages (by ID)\""]
        WikiPages --> Title["\"title: Wiki page title\""]
        WikiPages --> Status["\"complete: Import completion status\""]
        WikiPages --> SyncState["\"synced: Whether page is synchronized\""]
    end
```

Example wiki page sync record:

```yaml
657:
  title: Keys:Kirkwood 7A341 (iPhone2,1)
  complete: false
  synced: true
```

Sources: [_data/tipw_sync.yaml:1-20]()

## Data Format Access Methods

The repository processes the YAML definitions to generate libraries for multiple programming languages, allowing programmatic access to the data:

```mermaid
graph LR
    subgraph "Data Sources"
        YAML["\"YAML Files\n(_data/*.yaml)\""]
    end
    
    subgraph "Build Process"
        Python["\"Python Build\""]
        Ruby["\"Ruby Build\""]
        Node["\"Node.js Build\""]
        Jekyll["\"Jekyll Build\""]
    end
    
    subgraph "Access Methods"
        PyAPI["\"Python API: get_data()\""]
        RubyAPI["\"Ruby API\""]
        NodeAPI["\"Node.js API: getData()\""]
        Web["\"JSON/HTTP API\""]
    end
    
    YAML --> Python & Ruby & Node & Jekyll
    Python --> PyAPI
    Ruby --> RubyAPI
    Node --> NodeAPI
    Jekyll --> Web
```

The data can be accessed through:
1. Direct YAML file inspection in the repository
2. Language-specific packages (Python, Ruby, Node.js) 
3. Jekyll-generated documentation site

Sources: [README.md:31-37]()

## Security-Related Formats

Security is a major focus of the repository, with detailed documentation of Apple's security architecture components.

### Cryptographic Keys and Certificates

The repository contains definitions of various cryptographic keys, certificates, and related structures used in Apple's security architecture:

- Keys and key hierarchies
- Public Key Infrastructure (PKI) components
- Keybags for data protection
- Trust caches containing authorized binary hashes
- Certificate formats and chains

### IMG4 Container Format

IMG4 is Apple's signed firmware container format used to package and verify system components:

```
IMG4 Format Structure:
- Magic ("IMG4")
- Payload (IM4P: firmware/data)
- Manifest (IM4M: constraints and requirements)
- Signature (IM4S: cryptographic signature)
```

Tools for working with IMG4 files include:
- `img4lib` ([`xerub/img4lib`](https://github.com/xerub/img4lib))
- `PyIMG4` ([`m1stadev/PyIMG4`](https://github.com/m1stadev/PyIMG4))
- `img4tool` ([`tihmstar/img4tool`](https://github.com/tihmstar/img4tool))

Sources: [README.md:218-223]()

## Contributing to Data Formats

Contributions to the data format definitions follow specific guidelines:

1. Add or modify YAML files in the `_data` directory
2. Include appropriate metadata (description, credits)
3. Ensure machine-readability and consistent structure
4. Exclude proprietary or DMCA-protected content

The repository uses tools like `overcommit` to enforce quality checks on contributions.

Sources: [README.md:17-28](), [README.md:463-476]()

## Related Format Repositories and Tools

The Apple Knowledge repository is part of a broader ecosystem of tools for working with Apple formats:

| Category | Notable Tools |
|----------|---------------|
| Binary Analysis | `mootool`, `ktool`, `jtool2` |
| Firmware Handling | `ipsw`, `idevicerestore` |
| Bootloader Analysis | `iBoot-IDA`, `pongoOS` |
| Device Communication | `libimobiledevice`, `libirecovery` |

These tools can parse, analyze, or modify files using the formats defined in this repository.

Sources: [README.md:47-89](), [README.md:317-331]()

## Conclusion

This document provides an overview of the data format definitions in the Apple Knowledge repository. These definitions serve as a machine-readable reference for Apple's proprietary formats and protocols, enabling consistent access and analysis. For details on specific formats, refer to the corresponding sub-pages.

---

# Page: IMG4 and Security Architecture

# IMG4 and Security Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_data/img4.yaml](_data/img4.yaml)
- [_data/terms.yaml](_data/terms.yaml)
- [_data/usbpd.yaml](_data/usbpd.yaml)
- [wip/Factory_Threat_Model.md](wip/Factory_Threat_Model.md)
- [wip/macOS_Threat_Model.md](wip/macOS_Threat_Model.md)

</details>



This document provides a comprehensive technical overview of Apple's IMG4 container format and its role in the security architecture of Apple devices. IMG4 serves as a fundamental security building block in Apple's boot chain, system integrity verification mechanisms, and secure software update processes. For information about boot process implementation details, see [Boot Process and iBoot](#2.3). For information about cryptographic keys used in IMG4, see [Cryptographic Keys and Keybags](#2.4).

## IMG4 Container Format Overview

IMG4 is a container format designed to ensure the integrity and authenticity of firmware, operating system components, and other critical system elements. It is one of the core mechanisms Apple uses to implement its secure boot chain and ensure that only authorized code runs on Apple devices.

```mermaid
graph TD
    subgraph "IMG4 Container Structure"
        IMG4["IMG4 - Wrapper Container"]
        IM4M["IM4M - Image4 Manifest Object"]
        IM4P["IM4P - Image4 Payload"]
        IM4R["IM4R - Image4 Recovery (Optional)"]
        
        IMG4 --> IM4M
        IMG4 --> IM4P
        IMG4 --> IM4R
        
        MANB["MANB - Manifest Body"]
        MANP["MANP - Manifest Properties"]
        OBJP["OBJP - Object Properties"]
        
        IM4M --> MANB
        MANB --> MANP
        MANB --> OBJP
    end
```

Sources: [_data/img4.yaml:72-87]()

The IMG4 container consists of these primary components:

- **IMG4**: The outer wrapper containing all elements
- **IM4M**: Image4 Manifest - Contains signatures and verification metadata
- **IM4P**: Image4 Payload - Contains the actual firmware/code data and optional keybags
- **IM4R**: Image4 Recovery - Contains recovery-related information (optional)
- **MANB**: Manifest Body - Contains the core manifest data
- **MANP**: Manifest Properties - Properties used for verification
- **OBJP**: Object Properties - Properties assigned to specific objects with a digest (DGST)

## Core Object Types

The IMG4 format uses various object types to represent different components in the secure boot chain:

| Object Type | Description | Role in Boot Process |
|-------------|-------------|----------------------|
| ibot | iBoot | Secondary bootloader following LLB |
| illb | Low-Level iBoot | Initial bootloader after SecureROM |
| krnl | Kernel | macOS/iOS XNU kernel |
| sepi | SEP Image | Secure Enclave Processor firmware |
| dtre | Device Tree | Hardware configuration data |
| logo | Apple Logo | Boot screen display image |
| lpol | Local Policy | Security policy data |
| rdsk | Restore Ramdisk | Used during recovery/restore |
| bsys | Base System | Base system root hash for SSV |
| auxk | Auxiliary Kernel Cache | Supplementary kernel extensions |

Sources: [_data/img4.yaml:774-1015]()

## Digest Objects and Verification

IMG4 relies on digest objects for integrity verification. A digest object contains a cryptographic hash (DGST) of the content being verified:

```mermaid
graph TD
    subgraph "Digest Object Structure"
        DO["Digest Object"]
        DGST["DGST - Cryptographic digest"]
        EKEY["EKEY - Effective Key Access"]
        ESEC["ESEC - Effective Security Mode"]
        EPRO["EPRO - Effective Production Mode"]
        
        DO --> DGST
        DO --> EKEY
        DO --> ESEC
        DO --> EPRO
    end
    
    subgraph "Digest Object Types"
        TM["trust-measurement"]
        RH["ssv-root-hash"]
        TC["trust-cache"]
        DI["img4-disk-image"]
        FW["firmware"]
        LB["local-boot-object"]
    end
    
    DO --> TM
    DO --> RH
    DO --> TC
    DO --> DI
    DO --> FW
    DO --> LB
```

Sources: [_data/img4.yaml:91-142]()

Key properties in digest objects include:

- **DGST**: The cryptographic hash (typically SHA-384) of the object contents
- **EKEY**: Effective key access - controls access to the SEP during boot
- **ESEC**: Effective security mode - security mode after evaluating chip state
- **EPRO**: Effective production mode - production state after evaluation

## Manifest Properties

The manifest includes numerous properties that control security behavior:

| Property | Description | Security Significance |
|----------|-------------|----------------------|
| CHIP | Chip identifier | Identifies allowed processor type |
| ECID | Exclusive Chip ID | Personalizes signature to specific device |
| BORD | Board identifier | Restricts firmware to specific board type |
| BNCH | Boot Nonce Hash | Prevents replay attacks |
| CPRO | Certificate Production Mode | Controls production mode status |
| CSEC | Certificate Security Mode | Controls security level |
| CEPO | Chip Epoch | Prevents downgrade/rollback attacks |
| SDOM | Security Domain | Specifies certificate authority domain |

Sources: [_data/img4.yaml:533-772]()

## Local Policy System

The Local Policy is a critical security component in Apple's architecture, especially on Apple Silicon Macs. It enables secure, measured modification of security settings by maintaining cryptographically verified policies:

```mermaid
graph TD
    subgraph "Local Policy Components"
        LP["Local Policy (lpol)"]
        
        nsih["nsih - Next Stage Image4 Hash"]
        lpnh["lpnh - LocalPolicy Nonce Hash"]
        auxp["auxp - Auxiliary Policy Hash"]
        auxi["auxi - Auxiliary Image4 Manifest Hash"]
        smb0["smb0 - Security Mode"]
        smb2["smb2 - 3rd Party Kext Status"]
        sip0["sip0 - System Integrity Protection"]
        sip1["sip1 - SSV Verification Status"]
        
        LP --> nsih
        LP --> lpnh
        LP --> auxp
        LP --> auxi
        LP --> smb0
        LP --> smb2
        LP --> sip0
        LP --> sip1
    end
    
    subgraph "Security Enforcement"
        iBoot["iBoot"]
        macOS["macOS/iOS Kernel"]
        recoveryOS["Recovery OS"]
        
        iBoot --> |"Enforces"| LP
        LP --> |"Controls"| macOS
        recoveryOS --> |"Can modify"| LP
    end
```

Sources: [_data/img4.yaml:162-439]()

Key Local Policy properties include:

- **nsih**: Next Stage Image4 Manifest Hash - Measures the next boot stage
- **lpnh**: LocalPolicy Nonce Hash - Anti-replay protection for policy
- **auxp**: Auxiliary Policy Hash - Hash of user-authorized kext list
- **auxi**: Auxiliary Image4 Manifest Hash - Hash of the AuxKC signature
- **smb0**: Secure Multi-Boot 0 - Controls security mode (Full, Reduced, Permissive)
- **smb2**: Secure Multi-Boot 2 - Controls 3rd-party kernel extension loading
- **sip0-3**: System Integrity Protection flags - Controls various SIP settings

## Cryptex System

Cryptex (Cryptographic file system extensions) is another important aspect of the IMG4 security architecture, used primarily for software updates and system extensions:

```mermaid
graph TD
    subgraph "Cryptex System"
        crypto["Cryptex Components"]
        caos["caos - App Cryptex OS"]
        csos["csos - System Cryptex OS"]
        cssy["cssy - System Cryptex SSV Root Hash"]
        casy["casy - App Cryptex SSV Root Hash"]
        
        crypto --> caos
        crypto --> csos
        csos --> cssy
        caos --> casy
    end
    
    subgraph "Cryptex Properties"
        type["type - Cryptex Type"]
        styp["styp - Cryptex Subtype"]
        pave["pave - Preauthorization Version"]
        ndom["ndom - Nonce Domain"]
        snuf["snuf - Software Nonce for Update Freshness"]
        
        caos --> type
        csos --> type
        caos --> styp
        csos --> styp
        caos --> pave
        csos --> pave
        caos --> ndom
        csos --> ndom
        caos --> snuf
        csos --> snuf
    end
    
    LP["Local Policy"] --> |"References via spih"| crypto
```

Sources: [_data/img4.yaml:440-532](), [_data/img4.yaml:500-532]()

## Secure Boot Chain Integration

IMG4 plays a crucial role in Apple's secure boot chain:

```mermaid
graph TD
    subgraph "Secure Boot Chain"
        ROM["SecureROM (Mask ROM)"]
        LLB["LLB (Low Level Bootloader)"]
        iBoot["iBoot"]
        Kernel["Kernel"]
        OS["Operating System"]
        
        ROM -->|"Verifies & Loads"| LLB
        LLB -->|"Verifies & Loads"| iBoot
        iBoot -->|"Verifies & Loads"| Kernel
        Kernel -->|"Loads"| OS
    end
    
    subgraph "IMG4 Verification"
        IMG4_LLB["IMG4 Container (LLB)"]
        IMG4_iBoot["IMG4 Container (iBoot)"]
        IMG4_Kernel["IMG4 Container (Kernel)"]
        
        APTicket["AP Ticket (Signed IM4M collection)"]
        
        IMG4_LLB --> LLB
        IMG4_iBoot --> iBoot
        IMG4_Kernel --> Kernel
        
        APTicket -->|"Provides signed manifests"| IMG4_LLB
        APTicket -->|"Provides signed manifests"| IMG4_iBoot
        APTicket -->|"Provides signed manifests"| IMG4_Kernel
    end
```

Sources: [_data/img4.yaml:72-90](), [_data/terms.yaml:63-72]()

During the boot process:

1. SecureROM verifies and loads LLB from an IMG4 container
2. LLB verifies and loads iBoot from an IMG4 container
3. iBoot verifies the Local Policy
4. iBoot verifies and loads the kernel from an IMG4 container
5. Each step uses the IMG4 manifest (IM4M) to verify the signature and integrity of the next component

The AP Ticket (Apple-signed collection of IM4M manifests) provides the cryptographic measurements needed for verification of each component. This establishes the chain of trust from hardware-based root of trust through to the operating system.

## Nonce Domains and Anti-Replay Protection

IMG4 implements nonce domains to prevent replay attacks across different contexts:

| Domain | Value | Description |
|--------|-------|-------------|
| IMG4_NONCE_DOMAIN_INDEX_TEST | 0 | Testing |
| IMG4_NONCE_DOMAIN_INDEX_TRUST_CACHE | 1 | Trust Cache |
| IMG4_NONCE_DOMAIN_INDEX_PDI | 2 | Personalized Disk Image |
| IMG4_NONCE_DOMAIN_INDEX_CRYPTEX | 3 | Cryptex / RSR |
| IMG4_NONCE_DOMAIN_INDEX_DDI | 4 | Developer Disk Image |
| IMG4_NONCE_DOMAIN_INDEX_EPHEMERAL_CRYPTEX | 5 | Ephemeral Cryptex |
| IMG4_NONCE_DOMAIN_INDEX_CRYPTEX1_SNUF_STUB | 6 | Staged Next Update Firmware |
| IMG4_NONCE_DOMAIN_INDEX_CRYPTEX1_BOOT | 7 | Boot Cryptex (OS) |
| IMG4_NONCE_DOMAIN_INDEX_CRYPTEX1_ASSET | 8 | Asset Cryptex (App) |

Sources: [_data/img4.yaml:554-579]()

These domain-specific nonces ensure that signed components for one domain cannot be reused in another domain, improving security isolation.

## Recovery and Restoration

IMG4 includes specialized objects for device recovery:

| Object | Description | Use Case |
|--------|-------------|----------|
| rdsk | Restore Ramdisk | Main recovery image |
| recm | Recovery Mode | Recovery mode resources |
| rlgo | Restore Logo | Recovery screen display |
| rkrn | Restore Kernel | Kernel used in recovery |
| rsep | Restore SEP Image | SEP firmware for recovery |
| rdtr | Restore Device Tree | Device configuration for recovery |

Sources: [_data/img4.yaml:925-954]()

## Security Critical Properties and Their Effects

The IMG4 system includes many security-critical properties that control boot behavior:

- **CPRO**: Certificate Production Mode - Requires the device to be in production mode
- **CSEC**: Certificate Security Mode - Requires the device to be in secure mode
- **EPRO**: Effective Production Mode - Controls demotion to non-production
- **ESEC**: Effective Security Mode - Controls demotion to less secure modes
- **AMNM**: Allow Mix-and-Match - When true, allows components from different versions
- **UID_MODE**: Used for keybags with the device-specific UID instead of the GID

Sources: [_data/img4.yaml:141-155](), [_data/img4.yaml:755-761]()

## Trust Objects

Trust Objects provide a mechanism for establishing trust in components like FDR (Factory Data Restore):

```mermaid
graph TD
    subgraph "Trust Objects"
        trst["trst - Trust Object"]
        trpk["trpk - Trust Public Keys"]
        rvok["rvok - Trust Revocation List"]
        rssl["rssl - Recovery SSL Root CA"]
        inst["inst - Install Key/File"]
        secb["secb - Security Blob"]
        
        secb --> trst
        secb --> rssl
        secb --> rvok
        secb --> trpk
        trst --> trpk
    end
```

Sources: [_data/img4.yaml:144-161]()

## Conclusion

The IMG4 format and its associated security architecture form the foundation of Apple's secure boot and system integrity protections. Through cryptographic verification, personalization, and policy enforcement, IMG4 ensures that only authorized code runs on Apple devices and that system security settings are properly maintained and enforced.

---

# Page: SoC and Board Definitions

# SoC and Board Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/vcs.xml](.idea/vcs.xml)
- [Rakefile](Rakefile)
- [_data/baseband.yaml](_data/baseband.yaml)
- [_data/cores.yaml](_data/cores.yaml)
- [_data/keybags/8103.yaml](_data/keybags/8103.yaml)
- [_data/registers.yaml](_data/registers.yaml)
- [_packages/python/apple_data/py.typed](_packages/python/apple_data/py.typed)
- [tasks/credits.rake](tasks/credits.rake)

</details>



## Purpose and Scope

This document provides detailed information about Apple's System-on-Chip (SoC) architectures and board definitions as represented in the Apple Knowledge repository. It covers the organization, structure, and attributes of Apple chip families from A-series to M-series, including their technical specifications, capabilities, board implementations, and relationships to Apple's product lineup.

This page focuses specifically on hardware definitions of the SoCs and boards. For information about the boot process that uses these definitions, see [Boot Process and iBoot](#2.3). For details about security architecture that relies on these definitions, see [IMG4 and Security Architecture](#2.1).

## Core Concepts

### What is an SoC?

A System-on-Chip (SoC) is an integrated circuit that incorporates most or all components of a computer or electronic system into a single chip. Apple designs custom SoCs for its devices, including:

- A-series chips (e.g., A8, A9, A10) for iPhones and iPads
- M-series chips (e.g., M1, M2) for Mac computers
- S-series chips (e.g., S1, S2) for Apple Watch
- T-series chips (e.g., T1, T2) for Mac security coprocessors

### What is a Board?

A board represents a specific implementation of an SoC in a product. Multiple products might use the same SoC but have different board designs to accommodate different form factors, thermal considerations, and other requirements. Each board has a unique identifier and is associated with specific Apple products.

## Data Structure and Organization

The core chip and board definitions are maintained in a YAML file structure that organizes information hierarchically.

### Diagram: SoC and Board Definition Data Model

```mermaid
classDiagram
    class "SoC Definition" {
        chip_id: hexadecimal
        name: string
        description: string
        architecture: string
        capabilities: object
        revisions: object
        securerom: object
        boards: object
    }

    class "Board Definition" {
        board_id: hexadecimal
        product_name: string
        product_id: string
        board_name: string
    }

    class "Revision" {
        revision_id: hexadecimal
        security_epoch: hexadecimal
        version: string
        sha1: string
        sha256: string
    }

    class "SecureROM" {
        nonce: object
        demotion_reg: string
        memory_layout: object
        symbols: object
    }

    class "Capabilities" {
        address_sizes: array
        pointer_authentication: boolean
        hypervisor: boolean
    }

    "SoC Definition" --> "Capabilities" : defines
    "SoC Definition" --> "Revision" : has multiple
    "SoC Definition" --> "SecureROM" : includes
    "SoC Definition" --> "Board Definition" : implemented by
```

Sources: [_data/cores.yaml:1-55](), [_data/cores.yaml:56-105]()

### DFU and Memory Layout Templates

The repository defines reusable templates for Device Firmware Update (DFU) and recovery mode memory layouts that are referenced by multiple SoC definitions:

```mermaid
graph TD
    subgraph "DFU Templates"
        DFUTemplates["DFU/Recovery Templates"]
        S8001["&dfu_load_s8001"]
        S894x["&dfu_load_s894x"]
        S895x["&dfu_load_s895x"]
        T8002["&dfu_load_t8002_t8004"]
        T8010["&dfu_load_t8010_t8011"]
        T8012["&dfu_load_t8012_t8015"]
        T800x["&dfu_load_t800x"]
    end

    subgraph "Memory Layout Properties"
        Props["Common Properties"]
        ImageBase["dfu_image_base"]
        LoadBase["dfu_load_base"]
        RecoveryImageBase["recovery_image_base"]
        RecoveryLoadBase["recovery_load_base"]
        HeapBase["heap_base (some only)"]
        TrampolineBase["trampoline_base (some only)"]
    end

    DFUTemplates --> S8001 & S894x & S895x & T8002 & T8010 & T8012 & T800x
    S8001 & S894x & S895x & T8002 & T8010 & T8012 & T800x --> Props
    Props --> ImageBase & LoadBase & RecoveryImageBase & RecoveryLoadBase & HeapBase & TrampolineBase
```

Sources: [_data/cores.yaml:6-48]()

## SoC Information Structure

### Chip ID System

Apple SoCs are identified by hexadecimal chip IDs in the format `0xXXXX`. These IDs are used throughout Apple's ecosystem to identify the particular chip model.

#### Naming Conventions

The SoC names follow these general patterns:
- `tXXXX` - Main application processors (e.g., t8010 = A10, t8103 = M1)
- `sXXXX` - Smaller processors often for wearable devices (e.g., s8002 = S2)
- `R1` - Special designation for the Vision Pro's processor

### SoC Capabilities

Different Apple SoCs support different capabilities:

```mermaid
graph TD
    SoC["Apple SoC"] --> Architecture["Architecture"]
    SoC --> Capabilities["Capabilities"]
    SoC --> OS["Compatible OS"]
    
    Architecture --> ARMv8.4["armv8.4 (M1/M2)"]
    Architecture --> ARM64["arm64 (A-series)"]
    
    Capabilities --> AddressSizes["Address Sizes"]
    Capabilities --> PointerAuth["Pointer Authentication"]
    Capabilities --> Hypervisor["Hypervisor Support"]
    Capabilities --> SEP["Secure Enclave"]
    
    OS --> MacOS["macOS"]
    OS --> iOS["iOS"]
    OS --> WatchOS["watchOS"]
    OS --> TVOS["tvOS"]
```

Sources: [_data/cores.yaml:60-77](), [_data/cores.yaml:112-122](), [_data/cores.yaml:1312-1316](), [_data/cores.yaml:1377-1384]()

### Example: M-Series SoC Definition

Here's a table representation of the M1 SoC definition:

| Attribute | Value |
|-----------|-------|
| Chip ID | 0x8103 |
| Name | t8103 |
| Description | M1 |
| Architecture | armv8.4 |
| Capabilities | 64-bit, pointer authentication, EL2 (hypervisor) |
| Compatible OS | macOS, padOS |
| Boards | Mac mini, MacBook Pro, MacBook Air, iPad Pro, iMac |

Sources: [_data/cores.yaml:1374-1469]()

## Board Definitions

Each SoC has multiple board implementations representing different products. Board implementations are identified by a board ID (hexadecimal) and include:

- Product name (marketing name)
- Product ID (identifier used in software)
- Board name (internal Apple identifier)

### Example: M1 Board Definitions

| Board ID | Product Name | Product ID | Board Name |
|----------|--------------|------------|------------|
| 0x22 | Mac mini (M1, 2020) | Macmini9,1 | J274AP |
| 0x24 | MacBook Pro (M1, 2020) | MacBookPro17,1 | J293AP |
| 0x26 | MacBook Air (M1, 2020) | MacBookAir10,1 | J313AP |
| 0x28 | iMac 24-inch (M1, Two Ports, 2021) | iMac21,1 | J456AP |
| 0x2A | iMac 24-inch (M1, Four Ports, 2021) | iMac21,2 | J457AP |

Sources: [_data/cores.yaml:1408-1468]()

## SoC Family Relationships

Apple has several SoC families with variations within each generation:

```mermaid
graph TD
    subgraph "M-Series SoCs"
        M1["M1 (t8103)"]
        M1Pro["M1 Pro (t6000)"]
        M1Max["M1 Max (t6001)"]
        M1Ultra["M1 Ultra (t6002)"]
        M2["M2 (t8112)"]
        M2Pro["M2 Pro (t6020)"]
        M2Max["M2 Max (t6021)"]
        M2Ultra["M2 Ultra (t6022)"]
    end

    subgraph "A-Series SoCs"
        A8["A8 (t7000)"]
        A8X["A8X (t7001)"]
        A9["A9 (s8000/s8003)"]
        A9X["A9X (s8001)"]
        A10["A10 (t8010)"]
        A10X["A10X (t8011)"]
        A11["A11 (t8015)"]
        A12["A12 (t8020)"]
        A12X["A12X/Z (t8027)"]
        A13["A13 (t8030)"]
        A14["A14 (t8101)"]
        A15["A15 (t8110)"]
    end

    subgraph "Other SoC Series"
        S1["S1 (s7002)"]
        S2["S2/T1 (t8002)"]
        S3["S3 (t8004)"]
        S4["S4 (t8006)"]
        T2["T2 (t8012)"]
        R1["R1 (0x6500)"]
    end

    M1 --> M1Pro & M1Max
    M1Max --> M1Ultra
    M2 --> M2Pro & M2Max
    M2Max --> M2Ultra
```

Sources: [_data/cores.yaml:57-1541]()

## Secure Boot and Memory Layout

Each SoC definition includes critical information about its SecureROM and memory layout, which is essential for secure boot operations, DFU (Device Firmware Update), and recovery processes.

### SecureROM Components

```mermaid
graph TD
    SecureROM["SecureROM Definition"] --> Nonce["Nonce Length"]
    SecureROM --> DemotionReg["Demotion Register"]
    SecureROM --> MemoryLayout["Memory Layout"]
    SecureROM --> Symbols["Memory Symbols"]
    
    Nonce --> AP["AP Nonce Length"]
    Nonce --> SEP["SEP Nonce Length"]
    
    MemoryLayout --> ROM["ROM Base/Size"]
    MemoryLayout --> SRAM["SRAM Base/Size"]
    MemoryLayout --> DRAM["DRAM Base/Size"]
    MemoryLayout --> DFUImage["DFU Image Base"]
    MemoryLayout --> DFULoad["DFU Load Base"]
    MemoryLayout --> RecoveryImage["Recovery Image Base"]
    MemoryLayout --> RecoveryLoad["Recovery Load Base"]
    
    Symbols --> Trampoline["Trampoline Address"]
    Symbols --> USBDescriptors["USB Descriptors"]
    Symbols --> PayloadDest["Payload Destination"]
```

Sources: [_data/cores.yaml:344-373](), [_data/cores.yaml:420-443]()

## Relationship to Other Systems

The SoC and board definitions serve as a foundation for other components in the Apple ecosystem:

```mermaid
graph TD
    SoCDef["SoC Definition\n(cores.yaml)"] --> Boot["Boot Process\n(iBoot)"]
    SoCDef --> Security["Security Systems\n(IMG4, SEP)"]
    SoCDef --> Baseband["Baseband Configuration"]
    SoCDef --> Hardware["Hardware Features"]
    
    Boot --> LLB["Low Level Bootloader"]
    Boot --> iBoot["iBoot"]
    Boot --> SecureBoot["Secure Boot"]
    
    Security --> Keys["Cryptographic Keys"]
    Security --> Keybags["Keybags"]
    Security --> PKI["Public Key Infrastructure"]
    
    Baseband --> CellularModem["Cellular Modem"]
    Baseband --> CertificateID["Baseband Certificate ID"]
    Baseband --> SerialLength["Baseband Serial Length"]
    
    Hardware --> CPURegisters["CPU Registers"]
    Hardware --> MemoryMap["Memory Map"]
    Hardware --> Capabilities["Hardware Capabilities"]
```

Sources: [_data/cores.yaml:1-50](), [_data/baseband.yaml:1-390](), [_data/registers.yaml:1-100](), [_data/keybags/8103.yaml:1-121]()

## Notable SoC Security Features

Many SoCs have security-related attributes and known vulnerabilities or exploits:

| Feature/Issue | Description | Affected SoCs |
|---------------|-------------|---------------|
| checkm8 | Bootrom exploit | Multiple A-series, T2 |
| alloc8 | Bootrom exploit | Some older A-series |
| Pointer Authentication | Protection against code reuse attacks | A12+, M-series |
| Hypervisor Support | Virtualization capabilities | M-series, A14+ |
| Security Epoch | Security version identifier | All SoCs |

Sources: [_data/cores.yaml:50-53](), [_data/cores.yaml:72-74](), [_data/cores.yaml:120-121](), [_data/cores.yaml:938-939]()

## M-Series Architecture Evolution

The M-series chips represent Apple's custom SoCs for Mac computers, with significant architectural advancements:

```mermaid
graph TB
    M1["M1 (t8103)\nBase Architecture"] --> M1Pro["M1 Pro (t6000)\nMore Cores/Performance"]
    M1 --> M1Air["Used in:\nMacBook Air\nMac mini\niMac 24\"\niPad Pro"]
    
    M1Pro --> M1Max["M1 Max (t6001)\nMore GPU Cores"]
    M1Pro --> M1ProProducts["Used in:\nMacBook Pro 14\"\nMacBook Pro 16\""]
    
    M1Max --> M1Ultra["M1 Ultra (t6002)\nDual M1 Max Dies"]
    M1Max --> M1MaxProducts["Used in:\nMacBook Pro 14\"/16\"\nMac Studio"]
    
    M1Ultra --> M1UltraProducts["Used in:\nMac Studio"]
    
    M2["M2 (t8112)\nSecond Generation"] --> M2Pro["M2 Pro (t6020)"]
    M2 --> M2Products["Used in:\niPad Pro/Air\nMacBook Air\nMacBook Pro 13\""]
    
    M2Pro --> M2Max["M2 Max (t6021)"]
    M2Pro --> M2ProProducts["Used in:\nMac mini\nMacBook Pro 14\"/16\""]
    
    M2Max --> M2Ultra["M2 Ultra (t6022)"]
    M2Max --> M2MaxProducts["Used in:\nMacBook Pro 14\"/16\"\nMac Studio"]
    
    M2Ultra --> M2UltraProducts["Used in:\nMac Pro\nMac Studio"]
```

Sources: [_data/cores.yaml:57-316](), [_data/cores.yaml:1374-1469](), [_data/cores.yaml:1541-1572]()

## Cryptographic Components by Board

Each board implementation may have specific cryptographic components defined in keybag files. These define the encryption keys used for various boot components.

### Example: M1 MacBook Pro (J293AP) Keybag Components

| Component | Filename | Has IV/Key |
|-----------|----------|------------|
| iBEC | iBEC.j293.RELEASE.im4p | Yes |
| iBoot | iBoot.j293.RELEASE.im4p | Yes |
| iBootData | iBootData.j293.RELEASE.im4p | Yes |
| iBSS | iBSS.j293.RELEASE.im4p | Yes |
| LLB | LLB.j293.RELEASE.im4p | Yes |
| SEPFirmware | sep-firmware.j293.RELEASE.im4p | Yes (encrypted) |

Sources: [_data/keybags/8103.yaml:5-34]()

## Practical Applications of SoC and Board Definitions

These definitions serve several important purposes in the Apple ecosystem:

1. **Device Identification**: Software can identify the exact hardware it's running on
2. **Security Enforcement**: Systems can enforce appropriate security measures based on SoC capabilities
3. **Boot Process**: Critical for secure boot, firmware updates, and recovery operations
4. **Feature Availability**: Determines which OS features are available on a device
5. **Compatibility Checking**: Used to verify software and hardware compatibility

## Conclusion

The SoC and board definitions form a critical foundation for understanding Apple's hardware ecosystem. These definitions provide structured information about the technical capabilities, memory layouts, security features, and product implementations of Apple's custom silicon. This information is essential for researchers, developers, and security professionals working with Apple devices and systems.

---

# Page: Boot Process and iBoot

# Boot Process and iBoot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.overcommit.yml](.overcommit.yml)
- [NOTES.md](NOTES.md)
- [_data/boot_args.yaml](_data/boot_args.yaml)
- [_data/debug.yaml](_data/debug.yaml)
- [_data/entitlements.yaml](_data/entitlements.yaml)
- [_data/iboot.yaml](_data/iboot.yaml)
- [_data/mach_o.yaml](_data/mach_o.yaml)
- [_data/nvram.yaml](_data/nvram.yaml)
- [_data/pki.yaml](_data/pki.yaml)
- [_data/smc.yaml](_data/smc.yaml)
- [_data/storage.yaml](_data/storage.yaml)
- [_data/syscfg.yaml](_data/syscfg.yaml)
- [_data/uuid.yaml](_data/uuid.yaml)
- [_packages/ruby/ruby.iml](_packages/ruby/ruby.iml)

</details>



## Purpose and Scope

This document provides technical details about Apple's boot process and iBoot, the second-stage bootloader in Apple devices. It covers the boot sequence, iBoot architecture, commands, environment variables, and security aspects. For information about the IMG4 container format used during secure boot, see [IMG4 and Security Architecture](#2.1).

## Boot Sequence Overview

Apple devices implement a multi-stage secure boot process that establishes a chain of trust from hardware to the operating system.

### Secure Boot Chain

```mermaid
flowchart TD
    subgraph "Primary Boot Stages"
        ROM["Boot ROM (SecureROM)"]
        LLB["Low-Level Bootloader (LLB)"]
        iBOOT["iBoot"]
        KERNEL["XNU Kernel"]
    end

    subgraph "Alternative Paths"
        DFU["DFU Mode"]
        RECOVERY["Recovery Mode"]
        UPDATE["Update Mode"]
    end

    ROM -->|"Verifies & loads"| LLB
    LLB -->|"Verifies & loads"| iBOOT
    iBOOT -->|"Normal boot\nVerifies & loads"| KERNEL
    
    ROM -.->|"Device connected\nwhile powered off\n+ special key combo"| DFU
    iBOOT -.->|"Special key combo\nor boot failure"| RECOVERY
    iBOOT -.->|"Software update\ninitiated"| UPDATE
    
    DFU -.->|"After restore"| ROM
    RECOVERY -.->|"After recovery\ncomplete"| ROM
    UPDATE -.->|"After update\ncomplete"| ROM
```

Sources: `_data/iboot.yaml`, `_data/nvram.yaml`

### Boot Process Flow

1. **Boot ROM (SecureROM)**
   - Immutable code in read-only memory
   - Hardware root of trust
   - Verifies and loads LLB

2. **Low-Level Bootloader (LLB)**
   - Initial bootloader loaded by Boot ROM
   - Basic hardware initialization
   - Verifies and loads iBoot

3. **iBoot**
   - Second-stage bootloader
   - Comprehensive hardware initialization
   - Environment variable management
   - User interface for recovery mode
   - Verifies and loads the kernel

4. **XNU Kernel**
   - Initializes the operating system
   - Takes control of the device

Sources: `_data/iboot.yaml`, `_data/pki.yaml`

## iBoot Architecture

iBoot is organized into a modular architecture with components handling different aspects of the boot process.

### Core Components

```mermaid
flowchart TD
    subgraph "iBoot Main Application"
        MAIN["Main Process\n(apps/iBoot/main.c)"]
        BOOT["Boot Controller\n(apps/iBoot/boot.c)"]
        SECURITY["Security Verification\n(sys/security.c)"]
    end

    subgraph "Hardware Drivers"
        USB["USB Controller\n(drivers/usb/usb_core.c)"]
        DISPLAY["Display\n(drivers/apple/adisp/adisp_control.c)"]
        STORAGE["Storage\n(lib/blockdev/blockdev.c)"]
        PMGR["Power Management\n(platform/t8015/pmgr/pmgr.c)"]
    end

    subgraph "Core Services"
        NVRAM["NVRAM Management\n(lib/nvram/nvram.c)"]
        DEVICETREE["Device Tree\n(lib/devicetree/devicetree.c)"]
        MACHO["Mach-O Loader\n(lib/macho/macho.c)"]
        IMAGE4["IMG4 Verification\n(lib/image/image4/image4_wrapper.c)"]
    end

    MAIN --> BOOT
    MAIN --> SECURITY
    BOOT --> USB
    BOOT --> DISPLAY
    BOOT --> STORAGE
    BOOT --> PMGR
    BOOT --> NVRAM
    BOOT --> DEVICETREE
    BOOT --> MACHO
    SECURITY --> IMAGE4
```

Sources: `_data/iboot.yaml` (obfuscated hashes section)

## iBoot Tasks and Commands

iBoot implements a task-based system and provides various commands for boot management.

### Core Tasks

| Task | Description |
|------|-------------|
| `command` | Command processing |
| `main` | Main boot sequence execution |
| `poweroff` | Device shutdown procedures |
| `usb` | USB interface management |
| `usb-high-current` | USB with high power draw |

Sources: `_data/iboot.yaml` (tasks section)

### Key Commands

| Command | Description | Security Implications |
|---------|-------------|------------------------|
| `fsboot` | Normal boot from filesystem | Default boot path |
| `bootx` | Boot from specified location | Alternative boot source |
| `setenv` | Set environment variable | Modifies boot behavior |
| `saveenv` | Save environment variables to NVRAM | Persistent configuration |
| `getenv` | Get environment variable value | Read configuration |
| `reboot` | Restart the device | - |
| `recover` | Enter recovery mode | Alternative boot path |
| `devicetree` | Send device tree to kernel | Hardware configuration |
| `ramdisk` | Load RAM disk image | Used for recovery/updates |
| `go` | Execute code at address | Disabled in secure mode |

Sources: `_data/iboot.yaml` (commands section)

## Environment Variables and NVRAM

iBoot uses environment variables to control its behavior, which can be stored persistently in NVRAM.

```mermaid
flowchart LR
    subgraph "iBoot Environment"
        MEMORY["In-Memory Variables"]
    end

    subgraph "NVRAM Storage"
        SYSTEM["System Scope\n(40A0DDD2-77F8-4392-B4A3-1E7304206516)"]
        COMMON["Common Scope"]
    end

    COMMAND["setenv/setenvnp\nCommands"] -->|"Set"| MEMORY
    MEMORY -->|"saveenv\n(Persistent)"| NVRAM
    MEMORY -->|"clearenvp\n(Clear)"| NVRAM
    NVRAM -->|"Load at boot"| MEMORY
    
    NVRAM --> SYSTEM
    NVRAM --> COMMON
```

Sources: `_data/iboot.yaml`, `_data/nvram.yaml`, `_data/uuid.yaml`

### Critical Environment Variables

| Variable | Description | Storage Location |
|----------|-------------|------------------|
| `auto-boot` | If true, device proceeds with boot | NVRAM |
| `boot-args` | Arguments passed to XNU kernel | NVRAM (common) |
| `boot-command` | Command to run if auto-boot is true | NVRAM |
| `boot-breadcrumbs` | Logged events during boot | NVRAM |
| `com.apple.System.boot-nonce` | Random seed for APNonce generation | NVRAM (system) |
| `debug-uarts` | Bitfield controlling UART debug output | NVRAM |

Sources: `_data/iboot.yaml` (environment_vars section), `_data/nvram.yaml`

## Security Model

iBoot is a critical component in Apple's secure boot implementation, verifying the integrity and authenticity of software before execution.

### Chain of Trust

```mermaid
flowchart TD
    subgraph "Boot Components"
        ROM["Boot ROM"]
        LLB["LLB"]
        IBOOT["iBoot"]
        KERNEL["Kernel"]
    end

    subgraph "Certificate Hierarchy"
        ROOT["Apple Secure Boot Root CA"]
        SUBCA["Subordinate CAs"]
        LEAF["Leaf Certificates\n(T6031-SDOM1-TssLive-ManifestKey-RevA-Factory)"]
    end

    ROM -->|"Verifies using\nhardcoded key"| LLB
    LLB -->|"Verifies"| IBOOT
    IBOOT -->|"Verifies"| KERNEL
    
    ROOT -->|"Signs"| SUBCA
    SUBCA -->|"Signs"| LEAF
    LEAF -->|"Signs"| LLB
    LEAF -->|"Signs"| IBOOT
    LEAF -->|"Signs"| KERNEL

    IMG4["IMG4 Container Format"]
    MANIFEST["IM4M Manifest"]
    
    IMG4 -->|"Contains"| LLB
    IMG4 -->|"Contains"| IBOOT
    IMG4 -->|"Contains"| KERNEL
    IMG4 -->|"Contains"| MANIFEST
    
    MANIFEST -->|"Contains\nsignature"| LEAF
```

Sources: `_data/pki.yaml`, `_data/iboot.yaml`

### Security Controls in iBoot

1. **Signature Verification**:
   - Uses Apple PKI to verify signed components
   - Implements the IMG4 format for secure packaging

2. **Secure Environment Variables**:
   - Some variables are only modifiable in specific boot modes
   - Security-critical variables are stored in system NVRAM scope

3. **Command Restrictions**:
   - Some commands (like `go`) are disabled when secure boot is enforced
   - Access to certain commands is limited based on boot mode

Sources: `_data/iboot.yaml`, `_data/pki.yaml`

## Boot Arguments

Boot arguments (`boot-args` environment variable) provide a way to modify kernel behavior at startup.

### Common Boot Arguments

| Argument | Description |
|----------|-------------|
| `-v` | Enable verbose boot logging |
| `-s` | Boot to single-user mode |
| `debug=0x...` | Enable debug flags |
| `rd=md0` | Use ramdisk as boot device |
| `serial=number` | Configure serial port |
| `-no_shared_cr3` | Disable shared CR3 for kernel |
| `keepsyms=1` | Keep debug symbols in kernel panic logs |

Sources: `_data/boot_args.yaml`

## Local Policy and Recovery

The Local Policy is a signed data structure that controls security settings for the boot process on modern Apple hardware.

### Policy Properties

1. **System Security**:
   - Controls allowed boot paths
   - Defines security levels

2. **Recovery Settings**:
   - `recover-once`: Boot to recovery one time
   - `recover-system`: Boot to system firmware recovery

3. **Policy Recovery**:
   - `lpolrestore`: Command to restore Local Policy to known good state

Sources: `_data/iboot.yaml` (commands section)

## Troubleshooting and Debug Interfaces

iBoot provides several mechanisms for debugging the boot process.

### Debug Interfaces

1. **UART Debug Output**:
   - Controlled via `debug-uarts` environment variable
   - Outputs boot progress information

2. **Device Connection**:
   - USB interfaces for device connection
   - Specified in `usb` and related tasks

3. **Debug Transport Protocols**:
   - Protocol identifiers in `kdp_match_name`
   - Includes `firewire`, `mojo1`, `mojo2`, etc.

Sources: `_data/iboot.yaml`, `_data/debug.yaml`

## Relationship to Storage Systems

```mermaid
flowchart TD
    subgraph "iBoot"
        MAIN["iBoot Main Process"]
        FS["Filesystem Module\n(lib/fs/fs.c)"]
        BLOCKDEV["Block Device Interface\n(lib/blockdev/blockdev.c)"]
    end

    subgraph "Storage Types"
        NVME["NVMe Storage"]
        NAND["NAND Flash"]
        EAN["Emulated Apple NOR"]
    end

    subgraph "Partitions"
        BOOT["boot - Boot Block"]
        FIRM["firm - Firmware"]
        FSYS["fsys - Filesystem"]
        DIAG["diag - Diagnostics"]
    end

    MAIN --> FS
    FS --> BLOCKDEV
    BLOCKDEV --> NVME
    BLOCKDEV --> NAND
    BLOCKDEV --> EAN
    
    NVME --> FSYS
    NAND --> BOOT
    NAND --> FIRM
    NAND --> FSYS
    NAND --> DIAG
```

Sources: `_data/iboot.yaml`, `_data/storage.yaml`

---

# Page: Cryptographic Keys and Keybags

# Cryptographic Keys and Keybags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_data/keybags/8001.yaml](_data/keybags/8001.yaml)
- [_data/keybags/8010.yaml](_data/keybags/8010.yaml)
- [_data/keybags/8011.yaml](_data/keybags/8011.yaml)
- [_data/keybags/8015.yaml](_data/keybags/8015.yaml)
- [_data/keybags/8020.yaml](_data/keybags/8020.yaml)
- [_data/keybags/8027.yaml](_data/keybags/8027.yaml)
- [_data/keybags/8030.yaml](_data/keybags/8030.yaml)
- [_data/keybags/8101.yaml](_data/keybags/8101.yaml)
- [_data/keybags/8110.yaml](_data/keybags/8110.yaml)
- [_data/keys.yaml](_data/keys.yaml)
- [_packages/ruby/lib/apple_data/keybag.rb](_packages/ruby/lib/apple_data/keybag.rb)

</details>



This document provides a technical overview of the cryptographic keys and keybags used in Apple's security architecture. It covers the types of keys, their organization in keybags, and how they're used to secure various components of the boot chain. For information about the IMG4 format which uses these keys, see [IMG4 and Security Architecture](#2.1).

## Key Types and Hierarchy

Apple devices use a hierarchical structure of cryptographic keys to secure various components and data:

```mermaid
graph TD
    A["Base Keys"] --> B["UID Keys<br>(Device Unique)"]
    A --> C["GID Keys<br>(Chip Common)"]
    
    B --> D["Key 2101<br>Data Protection"]
    B --> E["Key 2102<br>LLB Decryption"]
    B --> F["Key 2104<br>NOR Encryption"]
    B --> G["Key 2202<br>SHSH Blob Encryption"]
    B --> H["Key 2203<br>Data Partition Key"]
    B --> I["Key 2211<br>Generator Encryption"]
    
    C --> J["Key 2103<br>IMG2 Encryption"]
```

The primary key types include:

1. **Base Keys**:
   - **UID (Key 2000)**: Device-specific keys unique to each device, burned into the SoC during manufacturing
   - **GID (Key 1000)**: Keys common to all devices with the same chip

2. **Derived Keys**: These are keys derived from the base keys for specific security purposes:

| Key ID | Type | Purpose |
|--------|------|---------|
| 2101 | UID | Used for data protection |
| 2102 | UID | Computed during restore to decrypt LLB in NOR |
| 2103 | GID | Encryption key for IMG2 files (replaced by KBAGs in IMG3) |
| 2104 | UID | Encrypts iBoot, DeviceTree, and other components in NOR |
| 2202 | UID | Encrypts SHSH blobs on A4 devices |
| 2203 | UID | Encrypts the data partition key |
| 2211 | UID | Encrypts the "generator" value during software upgrades on A12+ |

Sources: [_data/keys.yaml:1-61]()

## Keybag Structure

Keybags organize encryption keys hierarchically by chip, board, iOS build, and components:

```mermaid
graph TD
    A["Keybags"] --> B["Chip ID<br>(e.g., 8010 for A10)"]
    B --> C["Board ID<br>(e.g., 22 for iPhone 7)"]
    C --> D["Build Version<br>(e.g., 18H17)"]
    D --> E["Components"]
    
    E --> F["LLB"]
    E --> G["iBSS"]
    E --> H["iBEC"]
    E --> I["iBoot"]
    E --> J["SEPFirmware"]
    
    F --> K["Filename"]
    F --> L["IV"]
    F --> M["Key"]
    F --> N["SHA (optional)"]
    F --> O["Keybags (optional)"]
    
    O --> P["Production"]
    O --> Q["Development"]
```

The repository organizes keybags in YAML files by chip ID (e.g., `_data/keybags/8010.yaml` for A10 chip). Each keybag file contains:

1. **Chip ID**: Identifies the processor (e.g., 8010 for A10, 8101 for A11)
2. **Board ID**: Numeric identifier for specific device models
3. **Build Version**: iOS build identifier (e.g., 18H17, 19A346)
4. **Components**: Boot components with their encryption details

A typical keybag entry contains:
- Filename of the encrypted component
- IV (Initialization Vector) used for encryption
- Key used for encryption
- Optional SHA checksums
- Optional encrypted keybags for production and development environments

Sources: [_data/keybags/8010.yaml:9-32](), [_data/keybags/8101.yaml:9-132]()

## Component Encryption

Keybags contain encryption information for these critical boot components:

```mermaid
graph TD
    A["Component<br>(e.g., iBoot.im4p)"] --> B["Encrypted with AES"]
    
    C["AES Key<br>(from keybag)"] --> B
    D["IV<br>(from keybag)"] --> B
    
    B --> E["Decrypted Component"]
    
    F["SHA Verification<br>(optional)"] --> E
    
    G["Encrypted Keybags"] --> H["Production Keys"]
    G --> I["Development Keys"]
    
    H --> C
    I --> C
```

The main components secured by keybags are:

| Component | Description |
|-----------|-------------|
| LLB | Low Level Bootloader - first-stage bootloader loaded by ROM |
| iBSS | iBoot Single Stage - second-stage bootloader for recovery mode |
| iBEC | iBoot Epoch Change - modified iBSS used during restore |
| iBoot | Main bootloader responsible for loading the kernel |
| iBootData | Data used by iBoot during boot process |
| SEPFirmware | Firmware for the Secure Enclave Processor |

For each component, the keybag provides:
- An AES key (typically 256-bit)
- An Initialization Vector (IV)
- Optional mode specification (e.g., AES-256-CBC)

Some components have encrypted keybags in two variants:
- **Production**: For shipping devices
- **Development**: For development or testing devices

Sources: [_data/keybags/8101.yaml:12-132](), [_data/keybags/8010.yaml:9-32]()

## Keybag Usage in Boot Chain

The secure boot process uses keybags at each stage to verify and decrypt the next component:

```mermaid
graph TD
    A["Device ROM"] --> |"1. Load & Verify"| B["LLB"]
    B --> |"2a. Load & Verify"| C["iBSS<br>(Recovery Mode)"]
    B --> |"2b. Load & Verify"| D["iBoot<br>(Normal Boot)"]
    C --> |"3. Load & Verify"| E["iBEC<br>(Restore Mode)"]
    D --> |"4a. Load & Verify"| F["Kernel"]
    E --> |"4b. Load & Verify"| F
    
    G["ROM Keys"] --> |"Decrypt"| B
    H["LLB Keybag"] --> |"Decrypt"| C
    H --> |"Decrypt"| D
    I["iBSS Keybag"] --> |"Decrypt"| E
    J["iBoot Keybag"] --> |"Decrypt"| F
    
    K["SEP ROM"] --> |"Load & Verify"| L["SEP Firmware"]
    M["SEP Keybag"] --> |"Decrypt"| L
```

The secure boot sequence functions as follows:

1. **ROM → LLB**: The device ROM contains built-in keys to decrypt and verify the LLB
2. **LLB → iBSS/iBoot**: 
   - In normal boot: LLB loads iBoot
   - In recovery mode: LLB loads iBSS
3. **iBSS → iBEC**: In recovery/restore mode, iBSS loads iBEC
4. **iBEC/iBoot → Kernel**: The bootloader loads the kernel and boot assets

Each stage verifies the cryptographic signature of the next component before executing it, creating a chain of trust. If verification fails at any stage, the boot process stops.

The Secure Enclave Processor (SEP) follows a parallel secure boot process with its own keybags.

Sources: [_data/keybags/8101.yaml:12-132](), [_data/keybags/8010.yaml:9-32]()

## Repository Implementation

The repository implements keybag handling through Ruby classes:

```mermaid
classDiagram
    class GIDKeyBag {
        +chip_id: Integer
        +keybags: Hash
        +new(chip_id): GIDKeyBag
        +save_all(): void
        +get_board(board_id): BoardKeyBag
    }
    
    class BoardKeyBag {
        +keybag: GIDKeyBag
        +board_id: Integer
        +board: Hash
        +initialize(gid_keybag, board_id, board): void
        +merge_keydb_build(build_id, build): void
    }
    
    class DataFile {
        +path: String
        +data: Hash
        +save(): void
        +load(): void
    }
    
    GIDKeyBag --|> DataFile
    GIDKeyBag -- BoardKeyBag
```

The repository code provides two main classes for keybag management:

1. **GIDKeyBag Class**: Manages keybags for a specific chip ID
   - Loads data from corresponding YAML file (e.g., `_data/keybags/8010.yaml`)
   - Provides access to board-specific keybags
   - Offers methods to save all keybags

2. **BoardKeyBag Class**: Manages keybags for specific board IDs within a chip
   - Provides access to build-specific component keys
   - Can merge in data from external sources

Example of how the code accesses keybag data:
```ruby
# Get keybag for chip 8010 (A10)
keybag = AppleData::GIDKeyBag.new(8010)

# Get board-specific keybag for board 22
board_keybag = keybag.get_board(22)

# Access components for a specific build
components = board_keybag["18H17"]["components"]
```

This implementation allows for programmatic access to keybag data across different chips, boards, and iOS builds.

Sources: [_packages/ruby/lib/apple_data/keybag.rb:1-54]()

---

# Page: Factory Data Restore and APNS

# Factory Data Restore and APNS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ruby-version](.ruby-version)
- [_data/apns.yaml](_data/apns.yaml)
- [_data/fdr.yaml](_data/fdr.yaml)
- [_data/lockdownd.yaml](_data/lockdownd.yaml)
- [_data/sandbox.yaml](_data/sandbox.yaml)
- [_data/sep.yaml](_data/sep.yaml)
- [_docs/FDR.md](_docs/FDR.md)

</details>



## Purpose and Scope

This document describes two key systems in Apple's ecosystem: Factory Data Restore (FDR) and Apple Push Notification Service (APNS). FDR is used during device manufacturing and configuration to securely provision device-specific data. APNS is Apple's push notification infrastructure that enables servers to send notifications to Apple devices. While these systems serve different purposes, they both play critical roles in device provisioning, configuration, and maintenance.

## Factory Data Restore (FDR)

Factory Data Restore is a system used in Apple's manufacturing process to securely provision and verify device-specific data. It enables the configuration of unique device identifiers, cryptographic keys, certificates, and hardware-specific calibration data.

### FDR Modes and Architecture

FDR operates in different modes depending on the context:

```mermaid
flowchart TD
    subgraph "FDR Modes"
        Base["Base Mode"] -->|"Device directly"| NoMode["No Mode (Direct)"]
        Base -->|"Factory process"| ManSta["Management Station (mansta)"]
        Base -->|"Factory process"| ManDev["Managed Device (mandev)"]
    end

    subgraph "FDR Objects Flow"
        Trust["Trust Object (trst)"] -->|"Establishes trust"| Objects
        Objects -->|"Configuration"| fCfg["Factory Config (fCfg)"]
        Objects -->|"Display"| dCfg["Display Config (dCfg)"]
        Objects -->|"Extended Config"| eCfg["Extended Config (eCfg)"]
        Objects -->|"Certificates"| Certs["Certificates (lcrt, pcrt, scrt)"]
        Objects -->|"Sealing"| Seal["Seal Object (seal)"]
    end

    Base -.->|"Uses"| Trust
```

Sources: [_data/fdr.yaml:7-16](), [_data/fdr.yaml:17-35]()

The FDR system uses several distinct modes:

- **Base mode**: Direct device configuration outside of factory processes
- **Management Station (mansta)**: Represents the factory station used to configure devices
- **Managed Device (mandev)**: Represents the device being configured at the factory

### FDR Objects

FDR uses a collection of objects to establish trust and configure device components:

```mermaid
flowchart TD
    subgraph "Trust Establishment"
        trst["Trust Object (trst)"] -->|"Root of trust"| rssl["Root SSL/TLS Certificate (rssl)"]
        trst -->|"Revocation"| rvok["Trust Object Revocation (rvok)"]
        trst -->|"Trusted keys"| trpk["Trusted Public Key (trpk)"]
    end

    subgraph "Device Configuration"
        fCfg["Factory Config (fCfg)"] -->|"Used in"| All["All contexts"]
        dCfg["Display Config (dCfg)"] -->|"Used in"| Base["Base & mansta"]
        hop0["hop0"] -->|"Used in"| All
        seal["Sealing Object (seal)"] -->|"Used in"| Base["Base only"]
    end

    subgraph "Certificate Chain"
        lcrt["Certificate (lcrt)"] -->|"Base & mansta"| pcrt["Certificate (pcrt)"]
        pcrt -->|"Base only"| scrt["SEP Certificate (scrt)"]
    end

    trst -.->|"Authenticates"| Certificate["Certificate Chain"]
    Certificate -.->|"Secures"| Configuration["Device Configuration"]
```

Sources: [_data/fdr.yaml:17-35](), [_data/fdr.yaml:134-140](), [_data/fdr.yaml:198-201](), [_data/fdr.yaml:204-206]()

The key FDR objects include:

- **trst**: Establishes the signing root for FDR objects, SSL CA for connections, and trusted keys
- **fCfg**, **eCfg**, **dCfg**: Various configuration objects for different device components
- **lcrt**, **pcrt**, **scrt**: Certificates used for authentication and secure communication
- **seal**: Object that finalizes and protects the configured data

### FDR Properties

FDR manages numerous device-specific properties that are provisioned during manufacturing:

| Category | Properties | Description |
|----------|------------|-------------|
| Device Identifiers | SrNm, MLB#, nuid | Serial Number, Logic Board Serial, NAND Storage ID |
| Network Identifiers | WMac, BMac | WiFi & Bluetooth MAC Addresses |
| Cellular Identifiers | imei, ime2, meid, eeid | IMEI, MEID, eSIM EID |
| Secure Elements | seid, sePk | Secure Element ID, SE Public Key |
| Certificates | scrt, pcrt, lcrt | SEP Certificate, Platform Certificate, etc. |
| Hardware Configuration | BORD, SDOM, drp# | Board ID, Security Domain, Raw Panel Serial |

Sources: [_data/fdr.yaml:36-236](), [_docs/FDR.md:5-47](), [_docs/FDR.md:49-82](), [_docs/FDR.md:84-98]()

### FDR Property Verification

During device setup and at other key points, the system verifies FDR properties to ensure device integrity:

```mermaid
flowchart LR
    subgraph "Verified Properties (A17)"
        SrNm["Serial Number (SrNm)"]
        BMac["Bluetooth MAC (BMac)"]
        WMac["WiFi MAC (WMac)"]
        BORD["Board ID (BORD)"]
        seid["Secure Element ID (seid)"]
        SDOM["Security Domain (SDOM)"]
        mlb["MLB Serial (mlb#)"]
        imei["IMEI (imei/ime2)"]
        nuid["Storage ID (nuid)"]
        eeid["eSIM EID (eeid)"]
    end

    subgraph "FDR System"
        Verification["Verification Process"]
    end

    SrNm & BMac & WMac & BORD & seid & SDOM & mlb & imei & nuid & eeid -->|"Verified by"| Verification
    Verification -->|"Result"| DeviceStatus["Device Status (Valid/Invalid)"]
```

Sources: [_docs/FDR.md:84-98]()

## Apple Push Notification Service (APNS)

APNS is Apple's infrastructure for delivering push notifications to Apple devices. It provides a persistent, secure connection between Apple devices and Apple's servers.

### APNS Protocol Overview

The APNS protocol consists of a set of commands for establishing connections, sending notifications, and managing device state:

```mermaid
sequenceDiagram
    participant Device as "Apple Device"
    participant APNS as "APNS Server"
    participant Provider as "App Provider Server"

    Device->>APNS: Connect (cmd 7: token, state, certificate)
    APNS->>Device: Connected (cmd 8: response, server metadata)
    Device->>APNS: Filter (cmd 9: enabled/ignored topics)
    
    Provider->>APNS: Push notification request
    APNS->>Device: Message (cmd 10: topic hash, payload)
    Device->>APNS: Acknowledge (cmd 11: token, message_id)
    
    Device->>APNS: KeepAlive (cmd 12: interval)
    APNS->>Device: KeepAlive Response (cmd 13)
    
    APNS->>Device: Flush (cmd 15)
    Device->>APNS: Flush Response (cmd 16)
    
    Device->>APNS: SetState (cmd 20: active/inactive)
```

Sources: [_data/apns.yaml:5-334]()

### APNS Commands

APNS uses a binary protocol with specific commands for different operations:

| Command ID | Name | Direction | Purpose |
|------------|------|-----------|---------|
| 7 | connect | outgoing | Establish connection to APNS server |
| 8 | connected | incoming | Server response to connection request |
| 9 | filter | outgoing | Set topic filters for notifications |
| 10 | message | both | Send/receive notification payload |
| 11 | ack | both | Acknowledge received notifications |
| 12 | keepalive | outgoing | Maintain persistent connection |
| 13 | keepalive_response | incoming | Server response to keepalive |
| 20 | setstate | outgoing | Set device active state |

Sources: [_data/apns.yaml:5-334]()

### APNS Topics and Environments

APNS organizes notifications by topics, which typically correspond to app bundles or system services:

```mermaid
flowchart TD
    subgraph "APNS Environments"
        Dev["Development Environment"] -->|"Endpoints"| SandboxServer["sandbox.push.apple.com"]
        Prod["Production Environment"] -->|"Endpoints"| ProdServer["push.apple.com"]
    end

    subgraph "Topic Categories"
        System["System Topics"] --> FindMy["com.apple.mobileme.fmip"]
        System --> AssetD["com.apple.mobileassetd"]
        System --> IDMS["com.apple.idmsauth"]
        
        Apps["App Topics"] --> AppStore["com.apple.appstored"]
        Apps --> Safari["com.apple.Safari"]
        Apps --> iCloud["com.apple.icloud-container.*"]
        
        Services["Service Topics"] --> Pay["com.apple.pay.*"]
        Services --> Madrid["com.apple.madrid"]
        Services --> Alloy["com.apple.private.alloy.*"]
    end

    subgraph "Service Processes"
        UserProcesses["User Processes"] --> identityservicesd["identityservicesd"]
        UserProcesses --> usernoted["usernoted"]
        RootProcesses["Root Processes"] --> apsd["apsd daemon"]
    end

    Dev & Prod -.->|"Deliver to"| System & Apps & Services
    System & Apps & Services -.->|"Handled by"| UserProcesses & RootProcesses
```

Sources: [_data/apns.yaml:352-562](), [_data/apns.yaml:563-999]()

APNS provides two primary environments:

1. **Development**: Uses `sandbox.push.apple.com` for testing
2. **Production**: Uses `push.apple.com` for released apps

Topics are organized into categories:
- System services (e.g., `com.apple.mobileassetd`, `com.apple.idmsauth`)
- Apps (e.g., `com.apple.appstored`, `com.apple.Safari`)
- Platform services (e.g., `com.apple.private.alloy.*`, `com.apple.pay.*`)

### APNS Integration with macOS/iOS

APNS integrates deeply with iOS and macOS through service processes that handle notifications:

| Process | Role | Topics |
|---------|------|--------|
| apsd | Main APNS daemon | System-level topics |
| identityservicesd | Handles identity services | com.apple.madrid, com.apple.private.alloy.* |
| usernoted | User notification handler | App-specific topics |
| FindMyDevice | Location services | com.apple.mobileme.fmip |
| imagent | iMessage agent | com.apple.ess, com.apple.private.ac |

Sources: [_data/apns.yaml:580-599](), [_data/apns.yaml:924-951]()

## Interaction Between FDR and APNS

While FDR and APNS serve different purposes, they interact in several ways during device lifecycle:

### Device Provisioning and Configuration

```mermaid
flowchart TD
    subgraph "Factory Process"
        FDR["Factory Data Restore"] -->|"Provisions"| DeviceIds["Device Identifiers"]
        FDR -->|"Provisions"| Certificates["Device Certificates"]
        FDR -->|"Configures"| TrustChain["Trust Chain"]
    end

    subgraph "Device Activation"
        Activation["Activation Process"] -->|"Registers"| APNS["APNS Service"]
        Activation -->|"Verifies"| FDRProps["FDR Properties"]
    end

    subgraph "Runtime Services"
        APNS -->|"Enables"| PushServices["Push Notification Services"]
        APNS -->|"Configures"| TopicFilters["Topic Filters"]
    end

    FDR -.->|"Enables"| Activation
    DeviceIds -.->|"Used for"| APNS
    Certificates -.->|"Secures"| APNS
```

Sources: [_data/fdr.yaml:17-35](), [_data/apns.yaml:5-13](), [_data/lockdownd.yaml:171-175]()

### Secure Communication Chain

FDR provisions essential security components that APNS relies on:

1. **Device Identity**: FDR provisions unique identifiers (Serial Number, IMEI, etc.) that identify the device to APNS
2. **Certificates**: FDR provisions certificates that APNS uses for authenticating secure connections
3. **Trust Roots**: FDR establishes trust roots that validate the APNS service certificates

### Push Notification During Restore Process

During device restoration or factory reset, APNS can be used to coordinate the process:

1. If a device needs to be restored to factory settings, APNS can deliver a notification to trigger the process
2. During restoration, the device uses FDR objects to verify and restore device-specific data
3. After restoration, the device re-registers with APNS using its provisioned identifiers

## SysCfg Integration

Both FDR and APNS interact with the device's system configuration:

```mermaid
flowchart LR
    subgraph "FDR System"
        FDRProps["FDR Properties"] -->|"Provides values"| SysCfg["System Configuration"]
        SysCfg -->|"Stores"| DeviceIdentity["Device Identity"]
        SysCfg -->|"Stores"| SecurityDomain["Security Domain"]
        SysCfg -->|"Stores"| NetworkConfig["Network Configuration"]
    end

    subgraph "APNS System"
        APNSService["APNS Service"] -->|"Reads"| SysCfg
        APNSService -->|"Uses"| DeviceToken["Device Token"]
        APNSFilters["Topic Filters"] -->|"Configures"| APNSService
    end

    DeviceIdentity -.->|"Used to generate"| DeviceToken
    NetworkConfig -.->|"Enables"| APNSService
```

Sources: [_docs/FDR.md:99-107](), [_data/lockdownd.yaml:247-532]()

## Related Components

### APNS and Lockdownd

APNS interacts with the lockdownd service, which manages device activation and services:

| Lockdownd Property | Relation to APNS |
|--------------------|------------------|
| ActivationState | Determines if APNS can be fully enabled |
| DeviceName | Used in APNS registration |
| BuildVersion | Determines supported APNS features |
| WiFiAddress | Used for APNS connection tracking |

Sources: [_data/lockdownd.yaml:247-268](), [_data/lockdownd.yaml:351-370]()

### SEP Integration

The Secure Enclave Processor (SEP) interacts with both FDR and APNS through secure channels:

| SEP Service | Relevance |
|-------------|-----------|
| "sks\0" | Secure Key Storage used by APNS authentication |
| "sse\0" | Secure Element access relevant to FDR |
| scrd | Secure Credential Manager used by both systems |

Sources: [_data/sep.yaml:90-99]()

## Conclusion

Factory Data Restore (FDR) and Apple Push Notification Service (APNS) represent two key systems in Apple's device architecture. FDR establishes the foundational identity and security properties during manufacturing, while APNS provides the communication channel for ongoing device services. Together, they enable the secure, authenticated delivery of notifications and updates throughout the device lifecycle.

---

# Page: Kernel Extensions and I/O Registry

# Kernel Extensions and I/O Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_data/dnssd.yaml](_data/dnssd.yaml)
- [_data/environment_variables.yaml](_data/environment_variables.yaml)
- [_data/ioreg.yaml](_data/ioreg.yaml)
- [_data/kext.yaml](_data/kext.yaml)

</details>



This document provides a technical overview of kernel extensions (kexts) and the I/O Registry in Apple operating systems. It explains how kernel extensions extend the macOS/iOS kernel functionality and how the I/O Registry serves as a runtime database of hardware and driver information. For information about security architecture components, see [IMG4 and Security Architecture](#2.1).

## 1. Kernel Extensions

Kernel extensions (kexts) are modules that extend the functionality of the XNU kernel without modifying the kernel itself. They operate with kernel privileges and provide drivers, file systems implementations, and other low-level services.

### 1.1 Types of Kernel Extensions

Kernel extensions in Apple systems can be categorized into several types:

| Type | Description | Examples |
|------|-------------|----------|
| Device Drivers | Interface with hardware components | AppleHDA, AppleAHCIPort, AppleIntelHD5000Graphics |
| File Systems | Implement file system support | AppleAPFSContainer, AppleFileSystemDriver |
| Network Extensions | Provide networking capabilities | AirPort.BrcmNIC, IO80211Controller |
| Security Extensions | Implement security features | AppleMobileFileIntegrity, AppleKeyStore |
| System Extensions | Provide core system services | AppleACPIPlatform, AppleEFIRuntime |

Some kexts may also be marked as "internal" and are not intended for third-party use, such as `com.apple.driver.AppleHWAccess` and `com.apple.driver.KernelRelayTesterHost`.

Sources: [_data/kext.yaml:1-30](), [_data/kext.yaml:113-119](), [_data/kext.yaml:557-560](), [_data/kext.yaml:1449-1452]()

### 1.2 Kext Structure and Identification

Every kernel extension is identified by a unique bundle identifier, typically in reverse-DNS notation. Kexts also have associated UUIDs that identify specific versions.

```mermaid
graph TD
    subgraph "Kernel Extension Bundle (.kext)"
        Info["Info.plist (Metadata)"]
        Binary["Binary (Compiled Code)"]
        Resources["Resources (Optional)"]
    end

    Info --> id["Bundle Identifier<br>e.g., com.apple.driver.AppleSMC"]
    Info --> vers["Version Information"]
    Info --> deps["Dependencies<br>(Required Kexts)"]
    Info --> match["Matching Dictionary<br>(Hardware Matching Criteria)"]
    Info --> compat["Compatibility Information"]
    
    Binary --> symbols["Exported Symbols"]
    Binary --> kapi["Kernel API Usage"]
```

Sources: [_data/kext.yaml:30-66](), [_data/kext.yaml:67-104]()

### 1.3 Modern Driver Extensions (DriverKit)

Starting with macOS Catalina, Apple introduced DriverKit as a replacement for traditional kernel extensions. DriverKit allows drivers to run in user space rather than kernel space. Example:

```
com.apple.AppleUserHIDDrivers:
  path: "/System/Library/DriverExtensions/com.apple.AppleUserHIDDrivers.dext"
  signer: "@apple"
  type: dext
  entitlements:
    com.apple.developer.driverkit: true
    com.apple.developer.driverkit.family.hid.device: true
```

Sources: [_data/kext.yaml:73-99]()

## 2. I/O Registry

The I/O Registry is a dynamic database that represents the hardware and device drivers in the system as a hierarchical tree of objects. It's a crucial component for driver loading, device matching, and hardware management.

### 2.1 I/O Registry Structure

The I/O Registry is organized as a tree with each node representing an IOKit object (a C++ object that inherits from IORegistryEntry). The tree reflects hardware topology and driver relationships.

```mermaid
graph TD
    subgraph "I/O Registry Hierarchy"
        Root["IORegistryEntry (Root)"] --> PCI["IOPCIHostBridge"]
        Root --> Platform["IOPlatformExpert"]
        Root --> Device["IODeviceTree"]

        PCI --> PCIBridge["IOPCIBridge"]
        PCIBridge --> Graphics["IOGraphicsDevice"]
        PCIBridge --> Network["IONetworkController"]
        PCIBridge --> Storage["IOBlockStorageDevice"]

        Platform --> PowerMgmt["IOPowerManagement"]
        Platform --> ACPI["IOACPIPlatformExpert"]

        Device --> USB["IOUSBHostDevice"]
        Device --> Audio["IOAudioDevice"]
    end
```

Sources: [_data/ioreg.yaml:7-20](), [_data/ioreg.yaml:283-309](), [_data/ioreg.yaml:511-544]()

### 2.2 Class Hierarchy

All I/O Registry objects are instances of C++ classes in the IOKit framework. This class hierarchy defines inheritance relationships and functionality.

```mermaid
graph TD
    IORegistryEntry --> IOService
    IOService --> IOUSBHostDevice
    IOService --> IOBlockStorageDevice
    IOService --> IONetworkController
    IOService --> IOCPU
    IOService --> IOPlatformExpert
    IOService --> IOGraphicsDevice
    IOService --> IOHIDDevice
    
    IOPlatformExpert --> IODTPlatformExpert
    IODTPlatformExpert --> IOACPIPlatformExpert
    
    IONetworkController --> IOEthernetController
    IOEthernetController --> IO80211Controller
    
    IOService --> IOInterruptController
    IOInterruptController --> IOCPUInterruptController
```

Sources: [_data/ioreg.yaml:244-258](), [_data/ioreg.yaml:283-309](), [_data/ioreg.yaml:1157-1166]()

### 2.3 Property Dictionaries

Each I/O Registry entry contains a property dictionary that describes its characteristics, configuration, and capabilities. These properties are used for device matching, driver configuration, and informational purposes.

```mermaid
graph LR
    subgraph "I/O Registry Entry"
        Entry["IORegistryEntry Object"] --> Properties["Property Dictionary"]
        Properties --> Name["'name' - Identifier"]
        Properties --> Class["'class' - IOKit Class"]
        Properties --> VendorID["'vendor-id' - Hardware Vendor"]
        Properties --> DeviceID["'device-id' - Hardware Model"]
        Properties --> DriverProps["Driver-specific Properties"]
    end
```

Sources: [_data/ioreg.yaml:7-20](), [_data/ioreg.yaml:134-135]()

## 3. Interaction Between Kexts and I/O Registry

Kernel extensions interact with the I/O Registry to publish services, discover devices, and communicate with hardware.

### 3.1 Driver Matching Process

When hardware is detected, the IOKit matching system finds the appropriate driver by comparing device properties with the matching dictionaries provided by loaded kernel extensions.

```mermaid
sequenceDiagram
    participant Hardware as "Hardware Device"
    participant Registry as "I/O Registry"
    participant Matcher as "IOKit Matcher"
    participant Kext as "Kernel Extension"
    
    Hardware->>Registry: Device Connected
    Registry->>Registry: Create IOService Object
    Registry->>Matcher: Request Driver Match
    Matcher->>Kext: Check Matching Dictionary
    Kext-->>Matcher: Match Found
    Matcher->>Registry: Load Driver
    Registry->>Hardware: Initialize Device
```

Sources: [_data/ioreg.yaml:134-166](), [_data/kext.yaml:134-156]()

### 3.2 Service Publication

Kernel extensions publish services to the I/O Registry, making them available to user-space applications and other kernel components.

```mermaid
graph TD
    subgraph "Kernel Space"
        Kext1["AppleHDA Kext"]
        Kext2["AppleGraphicsControl Kext"]
        IOReg["I/O Registry"]
    end
    
    subgraph "User Space"
        App1["Audio Application"]
        App2["Graphics Application"]
    end
    
    Kext1 -->|"Publishes"| AudioObj["IOAudioDevice Object"]
    Kext2 -->|"Publishes"| GfxObj["IOGraphicsDevice Object"]
    
    AudioObj -->|"Registered In"| IOReg
    GfxObj -->|"Registered In"| IOReg
    
    IOReg -->|"Visible To"| App1
    IOReg -->|"Visible To"| App2
```

Sources: [_data/ioreg.yaml:283-309](), [_data/ioreg.yaml:456-482]()

## 4. Common Apple Kernel Extensions

Apple provides numerous kernel extensions as part of macOS. Here's a selection of important system kexts:

| Bundle Identifier | Description | Purpose |
|-------------------|-------------|---------|
| com.apple.iokit.IOUSBHostFamily | USB support | Provides USB device support |
| com.apple.driver.AppleACPIPlatform | ACPI support | Platform power management |
| com.apple.AppleEFIRuntime | EFI interface | Interface with system firmware |
| com.apple.driver.AppleAPFSContainer | APFS support | Apple File System implementation |
| com.apple.driver.AppleHDA | Audio support | High Definition Audio driver |
| com.apple.driver.AppleIntelHD5000Graphics | Graphics driver | Intel GPU support |
| com.apple.driver.AppleKeyStore | Security | Cryptographic key management |
| com.apple.driver.AppleSMC | System Management | Hardware monitoring and control |
| com.apple.iokit.IO80211Family | Wi-Fi networking | Wireless networking stack |
| com.apple.Dont_Steal_Mac_OS_X | Security | "Used to provide encryption for key binaries like Finder.app to protect Apple copyright" |

Sources: [_data/kext.yaml:112-119](), [_data/kext.yaml:183-189](), [_data/kext.yaml:379-390](), [_data/kext.yaml:737-743](), [_data/kext.yaml:928-934]()

## 5. I/O Registry Exploration and Tools

### 5.1 The ioreg Command-Line Utility

The primary tool for inspecting the I/O Registry is the `ioreg` command. This utility allows viewing, searching, and analyzing the hierarchy of devices and drivers.

Common usage examples:

```
# Display entire I/O Registry tree
ioreg -l

# Show specific device class
ioreg -c IOUSBHostDevice

# Find device by name
ioreg -n "Bluetooth Controller"

# Show device tree in tree format
ioreg -w0 -f
```

### 5.2 Important I/O Registry Classes

The I/O Registry contains objects of various classes that represent different types of hardware and drivers:

| Class | Description | Examples in Registry |
|-------|-------------|----------------------|
| IOPlatformExpert | Root of platform devices | AppleACPIPlatformExpert, AppleARMPE |
| IOCPU | Processor representation | AppleACPICPU, AppleARMCPU |
| IOBlockStorageDevice | Storage devices | AppleDiskImageDevice, AppleAPFSMedia |
| IONetworkController | Network interfaces | AppleBCMWLANCore, AppleEthernetController |
| IOHIDDevice | Human interface devices | AppleHIDKeyboard, AppleMultitouchDevice |
| IOGraphicsDevice | Display controllers | AppleIntelFramebuffer, AppleBacklightDisplay |
| IOUSBHostDevice | USB devices | AppleUSBHub, AppleUSBHostCompositeDevice |

Sources: [_data/ioreg.yaml:244-258](), [_data/ioreg.yaml:283-309](), [_data/ioreg.yaml:606-609]()

### 5.3 DNS-SD Service Discovery

Related to device and service discovery, macOS uses DNS-SD for service discovery. While not directly part of the I/O Registry, it works alongside it for network service discovery:

```mermaid
graph TD
    IORegistry["I/O Registry<br>(Hardware Devices)"] --> LocalServices["Local Device Services"]
    DNSSD["DNS-SD Service Discovery"] --> NetworkServices["Network Services"]
    
    LocalServices --> Applications["Applications"]
    NetworkServices --> Applications
```

Sources: [_data/dnssd.yaml:7-296]()

## 6. Environment Variables for Debugging

Several environment variables can help with debugging kernel extensions and I/O Registry issues:

| Variable | Purpose | Example |
|----------|---------|---------|
| DYLD_PRINT_LIBRARIES | Show loaded libraries | `DYLD_PRINT_LIBRARIES=1 /Applications/App.app/Contents/MacOS/App` |
| DYLD_PRINT_APIS | Trace dynamic linker API calls | `DYLD_PRINT_APIS=1 /Applications/App.app/Contents/MacOS/App` |
| OS_ACTIVITY_MODE | Control system logging | `OS_ACTIVITY_MODE=disable /Applications/App.app/Contents/MacOS/App` |

Sources: [_data/environment_variables.yaml:159-183](), [_data/environment_variables.yaml:291-296]()

## 7. Conclusion

Kernel extensions and the I/O Registry form the foundation of hardware support in macOS and iOS. While Apple is transitioning toward user-space drivers with DriverKit, understanding these kernel components remains essential for system administrators, developers, and security researchers working with Apple platforms.

As macOS evolves, the role of traditional kernel extensions may diminish, but the I/O Registry will continue to be the central database representing hardware and driver relationships in the system.

---

# Page: Data Processing Systems

# Data Processing Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-python.yml](.github/workflows/build-python.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/update.yml](.github/workflows/update.yml)
- [.idea/apple-knowledge.iml](.idea/apple-knowledge.iml)
- [.idea/codestream.xml](.idea/codestream.xml)
- [.idea/runConfigurations/Jekyll__Build.xml](.idea/runConfigurations/Jekyll__Build.xml)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [lib/common.rb](lib/common.rb)
- [lib/tipw.rb](lib/tipw.rb)
- [tasks/tipw.rake](tasks/tipw.rake)

</details>



This document provides a detailed overview of the data processing systems in the Apple Knowledge repository, focusing on how data is collected, processed, and maintained throughout the codebase. For information about the data formats themselves, see [Data Format Definitions](#2), and for details on how these packages are distributed, see [Packaging and Distribution](#4).

## Overview

The Apple Knowledge repository collects, processes, and distributes reference information about Apple devices and systems. The data processing systems are designed to:

1. Collect data from external sources like The iPhone Wiki
2. Process and normalize this data into structured YAML files
3. Implement automated update mechanisms
4. Support the build processes for different package formats

The following diagram illustrates the high-level data flow through the system:

```mermaid
flowchart TD
    subgraph "Data Sources"
        TIPW["The iPhone Wiki (TIPW)"]
        Manual["Manual Research Data"]
        Apple["Apple Software"]
    end

    subgraph "Data Collection & Processing"
        TIPWTasks["TIPW Rake Tasks (tipw:*)"]
        RawStorage["Temporary Storage (tmp/)"]
        DataFiles["YAML Data Files (_data/)"]
    end

    subgraph "Update Mechanisms"
        CI["GitHub Actions (update.yml)"]
        RakeTasks["Rake Tasks"]
    end

    subgraph "Build Processes"
        BuildPy["Python Build (build.py)"]
        BuildRuby["Ruby Build (Rakefile)"]
        BuildNode["Node.js Build (build.ts)"]
        BuildJekyll["Jekyll Build"]
    end

    TIPW -->|"MediawikiApi::Client"| TIPWTasks
    Manual -->|"Manual Edits"| DataFiles
    Apple -->|"Extraction Scripts"| DataFiles
    
    TIPWTasks -->|"Raw Wiki Content"| RawStorage
    RawStorage -->|"Parsing & Processing"| DataFiles
    
    DataFiles -->|"Trigger"| CI
    CI -->|"Periodic Updates"| RakeTasks
    RakeTasks -->|"Update Data"| DataFiles
    
    DataFiles -->|"Input"| BuildPy
    DataFiles -->|"Input"| BuildRuby
    DataFiles -->|"Input"| BuildNode
    DataFiles -->|"Input"| BuildJekyll
```

Sources: [.github/workflows/update.yml](), [tasks/tipw.rake](), [lib/tipw.rb](), [lib/common.rb]()

## Data Collection Systems

### The iPhone Wiki Data Collection

The repository employs a structured approach to collect data from The iPhone Wiki (now The Apple Wiki), using a combination of Ruby scripts and Rake tasks.

The core components of this system include:

1. **MediaWiki API Client**: A specialized client that interacts with The Apple Wiki's API
2. **Page Content Retrieval**: Functionality to fetch raw wiki page content
3. **Category Processing**: Ability to retrieve all pages within specific categories
4. **Content Parsing**: Custom parsers to extract structured data from wiki markup

The following diagram illustrates the TIPW data collection flow:

```mermaid
flowchart TD
    subgraph "TIPW Module"
        Client["TIPW::CLIENT (MediawikiApi::Client)"]
        GetPages["TIPW.get_pages_in_category()"]
        GetContent["TIPW.get_page_content()"]
        KeyPage["TIPW::TIPWKeyPage"]
        Codenames["TIPW::TIPWCodenames"]
    end

    subgraph "Rake Tasks"
        CategoriesTask["tipw:categories"]
        PagesTask["tipw:pages"]
        KeydbTask["tipw:keydb"]
        KeysTask["tipw:keys"]
        CodenamesTask["tipw:codenames"]
        IPSWsTask["tipw:ipsws"]
    end

    subgraph "Data Storage"
        TempStorage["tmp/tipw/"]
        SyncFile["TIPW::SYNC_DATAFILE (tipw_sync.yaml)"]
        KeybagStore["GIDKeyBag"]
        IPSWData["ipsw.yaml"]
    end

    Client --> GetPages
    Client --> GetContent
    
    GetPages -->|"Page Metadata"| CategoriesTask
    GetContent -->|"Wiki Markup"| PagesTask
    
    CategoriesTask -->|"Update"| SyncFile
    PagesTask -->|"Store Raw"| TempStorage
    PagesTask -->|"Mark Synced"| SyncFile
    
    TempStorage -->|"Parse Keys"| KeydbTask
    KeydbTask -->|"Generate"| TempStorage
    
    TempStorage -->|"Process"| KeysTask
    KeysTask -->|"Update"| KeybagStore
    
    TempStorage -->|"Extract URLs"| IPSWsTask
    IPSWsTask -->|"Update"| IPSWData
    
    Client -->|"Codename Data"| CodenamesTask
```

Sources: [lib/tipw.rb:9-155](), [tasks/tipw.rake:1-152]()

### Data Collection Components

#### TIPW Module

The `TIPW` module provides the core functionality for interacting with The Apple Wiki:

- **MediawikiApi::Client**: Configured to connect to The Apple Wiki API
- **Page Retrieval Methods**: Functions to fetch category listings and page content
- **Specialized Parsers**: Classes to extract structured data from specific page types

```ruby
# Key components from lib/tipw.rb
SYNC_DATAFILE = AppleData::DataFile.new 'tipw_sync'
CLIENT = MediawikiApi::Client.new 'https://www.theapplewiki.com/api.php'

def self.get_pages_in_category(category_name)
  # Implementation to fetch pages from a category
end

def self.get_page_content(title)
  # Implementation to fetch a page's content
end
```

Sources: [lib/tipw.rb:12-48]()

#### Rake Tasks

The Rake tasks orchestrate the data collection process:

| Task              | Purpose                                           |
|-------------------|---------------------------------------------------|
| `tipw:categories` | Updates category listings from The Apple Wiki     |
| `tipw:pages`      | Downloads raw page content to temporary storage   |
| `tipw:keydb`      | Processes firmware key pages into a keydb file    |
| `tipw:keys`       | Updates keybags from the processed keydb          |
| `tipw:codenames`  | Updates firmware codenames information            |
| `tipw:ipsws`      | Extracts IPSW URLs from pages and updates records |

Sources: [tasks/tipw.rake:8-152]()

## Data Processing and Storage

The collected data undergoes processing to convert it from raw wiki markup to structured data in YAML format. This processing involves:

1. **Parsing**: Converting wiki markup into structured data
2. **Validation**: Ensuring data conformity to expected schemas
3. **Normalization**: Standardizing data formats and naming conventions
4. **Storage**: Saving the processed data in YAML files

### Data Storage Structure

The data is stored in YAML files within the `_data/` directory, organized by data type. The `AppleData::DataFile` class provides an interface for working with these files:

```mermaid
classDiagram
    class DataFile {
        +data: Hash
        +collection(name): DataFileCollection
        +save()
    }
    
    class DataFileCollection {
        +sort()
        +each()
        +ensure_key(key, description): Hash
    }
    
    DataFile "1" -- "*" DataFileCollection: contains
```

Sources: [lib/common.rb:38-91]()

### Common Data Processing

The `common.rb` library provides utilities for working with data files:

- **DataFileCollection**: Represents a collection of uniquely identified entries
- **Sorting Mechanisms**: Functions to sort collections in a standardized way
- **Utility Functions**: Helpers for finding chips, boards, and other data elements

Sources: [lib/common.rb:92-112]()

## Automated Update Systems

The repository employs automated systems to keep data current through GitHub Actions workflows. These automations run on a schedule and can also be triggered manually.

### Update Workflow

The primary update workflow (`update.yml`) executes the following steps:

1. **Checkout Repository**: Clones the repository, potentially using an existing update branch
2. **Setup Environment**: Configures Ruby and caches dependencies
3. **Run Updates**: Executes `rake update` to perform all automated updates
4. **Create Pull Request**: Commits changes and opens a PR to merge updates

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        Schedule["Schedule (Daily 8 AM)"]
        Manual["Manual Trigger"]
        
        UpdateWorkflow["update.yml"]
        
        TestWorkflow["build-test.yml"]
        JekyllWorkflow["build-jekyll.yml"]
        PythonWorkflow["build-python.yml"]
        RubyWorkflow["build-ruby.yml"]
        NodeWorkflow["build-node.yml"]
    end
    
    subgraph "Repository Actions"
        Checkout["Checkout Repository"]
        SetupRuby["Setup Ruby Environment"]
        RakeUpdate["bundle exec rake update"]
        CommitChanges["Commit Data Changes"]
        CreatePR["Create Pull Request"]
    end
    
    Schedule --> UpdateWorkflow
    Manual --> UpdateWorkflow
    
    UpdateWorkflow --> Checkout
    Checkout --> SetupRuby
    SetupRuby --> RakeUpdate
    RakeUpdate --> CommitChanges
    CommitChanges --> CreatePR
    
    CreatePR --> TestWorkflow
    TestWorkflow --> JekyllWorkflow
    TestWorkflow --> PythonWorkflow
    TestWorkflow --> RubyWorkflow
    TestWorkflow --> NodeWorkflow
```

Sources: [.github/workflows/update.yml:1-108]()

### CI/CD Pipeline Integration

The update process is integrated with CI/CD pipelines to ensure quality:

1. **Testing**: The `build-test.yml` workflow validates the updated data
2. **Building**: Separate workflows build packages for different platforms
3. **Artifact Archiving**: Data artifacts are archived for examination

Sources: [.github/workflows/build-test.yml:1-47](), [.github/workflows/build-python.yml:1-65]()

## Package Build Process

The processed data serves as input for building various package formats:

1. **Python Package**: Built using Poetry and `build.py`
2. **Ruby Gem**: Built using Bundler and Rake tasks
3. **Node.js Package**: Built using npm/yarn and `build.ts`
4. **Jekyll Documentation**: Built using Jekyll for static documentation

Each build process transforms the YAML data into a format appropriate for the target platform, typically converting to JSON or other structured formats.

```mermaid
flowchart LR
    subgraph "Source Data"
        YAML["YAML Files (_data/)"]
    end
    
    subgraph "Build Tools"
        Python["build.py"]
        Ruby["Rakefile"]
        Node["build.ts"]
        Jekyll["Jekyll Build"]
    end
    
    subgraph "Output Packages"
        PyPackage["Python Package"]
        RubyGem["Ruby Gem"]
        NodePackage["Node.js Package"]
        DocSite["Documentation Site"]
    end
    
    YAML --> Python
    YAML --> Ruby
    YAML --> Node
    YAML --> Jekyll
    
    Python --> PyPackage
    Ruby --> RubyGem
    Node --> NodePackage
    Jekyll --> DocSite
```

Sources: [.github/workflows/build-python.yml:48-65](), [.idea/runConfigurations/Jekyll__Build.xml:1-20]()

## Summary

The data processing systems in the Apple Knowledge repository form a comprehensive pipeline for collecting, processing, and distributing information about Apple devices and systems. These systems employ:

1. **Automated Data Collection**: Structured scraping from The Apple Wiki
2. **Standardized Processing**: Conversion to well-structured YAML formats
3. **Automated Updates**: Scheduled workflows to keep data current
4. **Multi-platform Builds**: Generation of packages for various platforms

Together, these systems ensure that the repository maintains accurate, up-to-date information that can be consumed in multiple formats.

---

# Page: The iPhone Wiki Data Collection

# The iPhone Wiki Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/apple-knowledge.iml](.idea/apple-knowledge.iml)
- [.idea/runConfigurations/Jekyll__Build.xml](.idea/runConfigurations/Jekyll__Build.xml)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [_packages/ruby/lib/apple_data/keybag.rb](_packages/ruby/lib/apple_data/keybag.rb)
- [lib/common.rb](lib/common.rb)
- [lib/tipw.rb](lib/tipw.rb)
- [tasks/tipw.rake](tasks/tipw.rake)

</details>



## Purpose and Overview

This document describes the system responsible for retrieving, processing, and storing structured data from The iPhone Wiki (now called "The Apple Wiki"). The system serves as an automated data sourcing pipeline, collecting vital information about Apple devices, firmware, security keys, and other technical details which form the foundation of the Apple Knowledge repository.

For information about how this data is automatically updated over time, see [Automated Updates](#3.2).

## System Architecture

The iPhone Wiki data collection system operates as a specialized web scraper with data transformation capabilities. It connects to The Apple Wiki's MediaWiki API, retrieves page content, transforms the wiki markup into structured data, and stores it in YAML files within the repository's `_data` directory.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "External Data Source"
        TIPW["The Apple Wiki<br>(MediaWiki API)"]
    end

    subgraph "Data Collection Layer"
        Client["MediawikiApi::Client"]
        Parser["WikiCloth::Parser"]
        KeyParser["TIPWKeyPage"]
        CodenameParser["TIPWCodenames"]
    end

    subgraph "Task Orchestration"
        categories["tipw:categories task"]
        pages["tipw:pages task"]
        keydb["tipw:keydb task"]
        codenames["tipw:codenames task"]
        keys["tipw:keys task"]
        ipsws["tipw:ipsws task"]
    end

    subgraph "Storage Layer"
        tmp["Temporary Storage<br>(tmp/tipw/)"]
        dataFiles["YAML Data Files<br>(_data/)"]
    end

    TIPW --> Client
    Client --> Parser
    Client --> KeyParser
    Client --> CodenameParser

    categories --> Client
    pages --> Client
    keydb --> KeyParser
    codenames --> CodenameParser
    ipsws --> tmp

    Parser --> tmp
    KeyParser --> tmp
    CodenameParser --> tmp

    tmp --> keys
    keys --> dataFiles
    keydb --> dataFiles
    categories --> dataFiles
    ipsws --> dataFiles
```

Sources: [lib/tipw.rb:1-155](), [tasks/tipw.rake:1-152]()

## Data Collection Process

### Data Flow Overview

The collection process begins with identifying categories and pages of interest from The Apple Wiki, downloading them, parsing the content to extract structured data, and finally incorporating this data into the repository.

```mermaid
sequenceDiagram
    participant Rake as "Rake Task"
    participant TIPW as "TIPW Module"
    participant API as "MediaWiki API"
    participant Parser as "Content Parser"
    participant Storage as "Data Storage"
    
    Rake->>TIPW: Initiate collection task
    TIPW->>API: Request category listings/pages
    API-->>TIPW: Return wiki content
    TIPW->>Parser: Parse wiki markup
    Parser-->>TIPW: Return structured data
    TIPW->>Storage: Store in tmp directory
    TIPW->>Storage: Process and store in _data YAML files
    Storage-->>Rake: Confirm data saved
```

Sources: [tasks/tipw.rake:10-151](), [lib/tipw.rb:17-48]()

### Collection Categories

The system collects data from several categories on The Apple Wiki, defined in the `tipw_sync.yaml` data file:

| Category | Description | Target Collection |
|----------|-------------|-------------------|
| Firmware Keys | Cryptographic keys for firmware | `tipw_firmware_keys` |
| Devices | Apple device information | `tipw_devices` |
| Firmware | iOS/iPadOS firmware information | `tipw_firmware` |
| Baseband | Cellular baseband information | `tipw_baseband` |

Sources: [tasks/tipw.rake:10-23]()

## Key Components

### TIPW Module

The core module for interacting with The Apple Wiki API is defined in `lib/tipw.rb`. It provides methods for retrieving categories and page content from the wiki.

```mermaid
classDiagram
    class TIPW {
        +SYNC_DATAFILE
        +CLIENT
        +get_pages_in_category(category_name)
        +get_page_content(title)
    }
    
    class TIPWKeyPage {
        -descriptors
        -keybags
        +initialize(content)
        +to_h()
        -append_key(name, type, value)
        -append_keybag(name, keybag)
        -keypair_to_iv_key(keypair)
        -process_pairs(pairs)
        -cleanup_useless()
    }
    
    class TIPWCodenames {
        -content
        -parsed
        +initialize()
    }
    
    TIPW -- TIPWKeyPage
    TIPW -- TIPWCodenames
```

The `TIPW` module establishes a connection to The Apple Wiki API and provides methods for fetching data:

- `get_pages_in_category`: Retrieves all pages within a specified category
- `get_page_content`: Retrieves the raw content of a specific wiki page

Sources: [lib/tipw.rb:9-47]()

### Data Parsers

The system includes specialized parsers to extract structured information from wiki pages:

1. **TIPWKeyPage**: Parses firmware key pages, extracting information about encryption keys, IVs, and keybags
   - Handles various key formats and structures
   - Organizes keys by device, firmware, and component
   
2. **TIPWCodenames**: Parses firmware codename information

Sources: [lib/tipw.rb:50-154]()

### Task Orchestration

The system uses Rake tasks defined in `tasks/tipw.rake` to coordinate the collection and processing activities:

| Task | Purpose |
|------|---------|
| `tipw:categories` | Update category listings from The Apple Wiki |
| `tipw:pages` | Download raw wiki page content to temporary storage |
| `tipw:keydb` | Process firmware key pages into a structured database |
| `tipw:codenames` | Update firmware codename information |
| `tipw:keys` | Process key database into device-specific keybag files |
| `tipw:ipsws` | Extract IPSW (iOS firmware) URLs from wiki pages |

Each task can be run independently, but they are typically executed as part of the `update` task which runs all automated updates.

Sources: [tasks/tipw.rake:8-152]()

## Data Extraction and Transformation

### Page Content Extraction

The system extracts information from wiki pages using a combination of regular expressions and template parsing. For example, the key extraction process:

```mermaid
flowchart LR
    A["Wiki Page Content"] --> B["Extract Template Content<br>KEY_TEMPLATE_REGEX"]
    B --> C["Parse Key-Value Pairs<br>KEY_VALUE_PAIR"]
    C --> D["Process by Key Type<br>1. Descriptors<br>2. Keybags<br>3. Individual Keys"]
    D --> E["Clean and Structure Data"]
```

Sources: [lib/tipw.rb:50-92]()

### Key Data Structure

The system extracts cryptographic keys and organizes them into a structured format:

```mermaid
flowchart TD
    A["Firmware Key Page"] --> B["Extract Key Template"]
    B --> C["Parse Key-Value Pairs"]
    
    C --> D["Device Descriptor"]
    C --> E["Build Descriptor"]
    C --> F["Component Keys"]
    
    F --> G["IV Values"]
    F --> H["Key Values"]
    F --> I["Keybag Values"]
    
    D & E & G & H & I --> J["Structured Keybag"]
    J --> K["GIDKeyBag System"]
```

Keys are organized by:
- Device (product identifier)
- Firmware build
- Component (bootloader, kernel, etc.)
- Key type (IV, Key, Keybag)

Sources: [lib/tipw.rb:80-144](), [_packages/ruby/lib/apple_data/keybag.rb:1-54]()

## Storage and Integration

### Temporary Storage

Downloaded wiki pages are initially stored in the `tmp/tipw/` directory, organized by collection type:

```
tmp/
└── tipw/
    ├── tipw_firmware_keys/
    │   ├── 123.page
    │   └── 456.page
    ├── tipw_devices/
    │   └── ...
    └── keydb.yaml
```

Sources: [tasks/tipw.rake:27-76]()

### Data Integration

After processing, the extracted data is integrated into the repository's `_data` directory as YAML files:

1. Key data is organized into device-specific keybag files
2. Firmware information is added to firmware data files
3. IPSW URLs are added to the IPSW file registry

This structured data becomes available to all components of the Apple Knowledge repository through the data access system.

Sources: [tasks/tipw.rake:77-151](), [_packages/ruby/lib/apple_data/keybag.rb:16-52]()

## Usage

To initiate the data collection process:

1. Run individual tasks for specific data types:
   ```bash
   rake tipw:pages     # Download raw wiki pages
   rake tipw:keydb     # Process key information
   rake tipw:keys      # Update keybag files
   ```
   
2. Or run the complete update process:
   ```bash
   rake update         # Perform all automated updates
   ```

The collection process is designed to be incremental, only downloading and processing new or changed data from The Apple Wiki.

Sources: [tasks/tipw.rake:10-151]()

## Integration with Build System

The collected data serves as a foundation for the repository's build system:

```mermaid
flowchart LR
    A["The iPhone Wiki<br>Data Collection"] --> B["_data/<br>YAML Files"]
    B --> C["Python Package"]
    B --> D["Ruby Package"]
    B --> E["Node.js Package"]
    B --> F["Documentation Site"]
```

The structured data collected from The iPhone Wiki is essential for building:

1. Accurate documentation about Apple devices and firmware
2. Programming libraries that provide access to this information
3. Reference data for security research and device compatibility

Sources: [lib/common.rb:29-37]()

---

# Page: Automated Updates

# Automated Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/build-python.yml](.github/workflows/build-python.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [.github/workflows/update.yml](.github/workflows/update.yml)
- [.idea/codestream.xml](.idea/codestream.xml)

</details>



This document describes the automated data update system implemented in the apple-knowledge repository. This system ensures that the repository's data remains current by regularly fetching and processing information from external sources. For information about how data is initially collected from The iPhone Wiki, see [The iPhone Wiki Data Collection](#3.1).

## Overview

The apple-knowledge repository features an automated update mechanism implemented as a GitHub Actions workflow that runs on a schedule. This system fetches fresh data from external sources, processes it, and creates pull requests containing the updated data files. The updated data is then validated through CI/CD pipelines before being merged and distributed across multiple platforms.

```mermaid
flowchart TD
    subgraph "Triggering Mechanisms"
        schedule["Schedule (Daily 8:00 UTC)"]
        manual["Manual Workflow Dispatch"]
    end
    
    subgraph "Update Process"
        workflow["update.yml Workflow"]
        rake["bundle exec rake update"]
        data["_data/ Directory Updates"]
        commit["Git Auto-Commit"]
        pr["Pull Request to main"]
    end
    
    subgraph "CI/CD Validation"
        test["build-test.yml"]
        builds["Package Builds
        - Python
        - Ruby
        - Node.js
        - Jekyll"]
    end
    
    subgraph "Distribution"
        merge["Merge to main"]
        publish["Publish Packages
        - PyPI
        - RubyGems
        - NPM
        - GitHub Pages"]
    end
    
    schedule --> workflow
    manual --> workflow
    workflow --> rake
    rake --> data
    data --> commit
    commit --> pr
    pr --> test
    test --> builds
    builds --> merge
    merge --> publish
```

Sources: [.github/workflows/update.yml:1-108]()

## Update Workflow

The automated update process is configured in the GitHub Actions workflow file `update.yml`. The workflow performs several key functions:

1. Fetches the latest data using Ruby rake tasks
2. Processes and updates files in the `_data` directory
3. Creates a Git branch with the changes
4. Submits a pull request to the main branch

### Trigger Mechanisms

The update workflow can be triggered in two ways:

1. **Scheduled Execution**: The workflow runs automatically every day at 8:00 UTC.
2. **Manual Execution**: Repository maintainers can manually trigger the workflow through the GitHub Actions interface.

```mermaid
stateDiagram-v2
    [*] --> CheckBranch
    
    state "Check for Update Branch" as CheckBranch
    state "Create Branch from main" as CreateBranch
    state "Use Existing Branch" as UseExisting
    state "Run Update Task" as RunUpdate
    state "Commit Changes" as Commit
    state "Create/Update PR" as CreatePR
    state "Run CI Tests" as RunCI
    
    CheckBranch --> CreateBranch: Branch doesn't exist
    CheckBranch --> UseExisting: Branch exists
    CreateBranch --> RunUpdate
    UseExisting --> RunUpdate
    RunUpdate --> Commit: Changes detected
    Commit --> CreatePR
    CreatePR --> RunCI
    RunCI --> [*]
```

Sources: [.github/workflows/update.yml:1-13](), [.github/workflows/update.yml:21-36]()

### Repository Branch Management

The workflow implements a smart branch management strategy:

1. First, it checks if an update branch (default name: `auto-update-bot`) exists
2. If the branch exists, it continues updating that branch
3. If no branch exists, it creates a new one from the main branch
4. Changes are committed with force-push to ensure the branch stays clean

This approach ensures that:
- Multiple runs don't create multiple branches
- A single pull request is maintained for all pending updates
- The branch is always up-to-date with the latest data

Sources: [.github/workflows/update.yml:21-36](), [.github/workflows/update.yml:72-79]()

### Update Process

The core update logic is implemented in Ruby rake tasks. The workflow:

1. Sets up Ruby 3.2.2
2. Caches dependencies for faster execution
3. Executes `bundle exec rake update` which runs the update tasks
4. Archives the updated data as artifacts

The actual data processing happens in the rake tasks, which fetch and transform data from external sources and update the YAML files in the `_data` directory.

Sources: [.github/workflows/update.yml:41-70]()

### Pull Request Creation

After updating the data files, the workflow:

1. Commits the changes to the update branch
2. Creates (or updates) a pull request targeting the main branch
3. Sets a descriptive title for the pull request

```mermaid
sequenceDiagram
    participant Schedule as "Scheduled Trigger"
    participant Workflow as "update.yml"
    participant Git as "Git Operations"
    participant Rake as "Rake Tasks"
    participant CI as "CI/CD Pipelines"
    
    Schedule->>Workflow: Trigger at 8:00 UTC
    Workflow->>Git: Check for update branch
    
    alt Branch exists
        Git->>Workflow: Use existing branch
    else Branch doesn't exist
        Git->>Workflow: Create new branch
    end
    
    Workflow->>Rake: bundle exec rake update
    Rake->>Workflow: Update _data files
    
    Workflow->>Git: Commit changes
    Workflow->>Git: Create/Update PR
    
    Workflow->>CI: Trigger CI tests
    CI->>CI: Validate changes
    CI->>CI: Build packages
```

Sources: [.github/workflows/update.yml:72-88]()

## Integration with CI/CD Pipeline

Once a pull request is created, the workflow triggers multiple CI/CD pipelines to validate the changes and build packages. This ensures that the updated data doesn't break any functionality before being merged.

### Validation Testing

The update workflow automatically triggers the `build-test.yml` workflow, which:

1. Sets up the necessary environment
2. Runs tests on the updated data
3. Archives the test results

This validation step ensures that the updated data maintains compatibility with the system.

Sources: [.github/workflows/update.yml:89-91](), [.github/workflows/build-test.yml:1-47]()

### Package Building

After validation, the workflow triggers build workflows for different platforms:

1. **Jekyll**: Builds the static documentation site
2. **Python**: Builds the Python package
3. **Ruby**: Builds the Ruby gem
4. **Node.js**: Builds the Node.js package

Each build workflow compiles the updated data into the appropriate format for its platform.

```mermaid
flowchart LR
    subgraph "Update Workflow"
        update["update.yml"]
    end
    
    subgraph "CI Testing"
        test["build-test.yml"]
    end
    
    subgraph "Package Building"
        jekyll["build-jekyll.yml"]
        python["build-python.yml"]
        ruby["build-ruby.yml"]
        node["build-node.yml"]
    end
    
    subgraph "Data Files"
        data["_data/ Directory"]
    end
    
    update --> data
    update --> test
    test --> jekyll & python & ruby & node
    jekyll & python & ruby & node --> artifacts["Package Artifacts"]
```

Sources: [.github/workflows/update.yml:93-107]()

## Distribution Process

After the updates are merged into the main branch, separate workflows handle publishing the updated packages to their respective registries.

### Publishing Workflows

Four different publishing workflows are triggered when changes are merged to the main branch:

1. **publish-pypi.yml**: Publishes the Python package to PyPI
2. **publish-gem.yml**: Publishes the Ruby gem to RubyGems
3. **publish-npm.yml**: Publishes the Node.js package to NPM
4. **publish-site.yml**: Deploys the Jekyll site to GitHub Pages

Each workflow:
1. Downloads the build artifacts from the CI build jobs
2. Authenticates with the respective registry
3. Publishes the package with the updated data

```mermaid
flowchart TD
    subgraph "Merge to main"
        main["main Branch"]
    end
    
    subgraph "Publishing Workflows"
        pypi["publish-pypi.yml"]
        gem["publish-gem.yml"]
        npm["publish-npm.yml"]
        site["publish-site.yml"]
    end
    
    subgraph "Package Registries"
        PyPI["PyPI Registry"]
        RubyGems["RubyGems Registry"]
        NPM["NPM Registry"]
        GHPages["GitHub Pages"]
    end
    
    main --> pypi & gem & npm & site
    pypi --> PyPI
    gem --> RubyGems
    npm --> NPM
    site --> GHPages
```

Sources: [.github/workflows/publish-pypi.yml:1-65](), [.github/workflows/publish-gem.yml:1-40](), [.github/workflows/publish-npm.yml:1-49](), [.github/workflows/publish-site.yml:1-36]()

## Summary

The automated update system ensures that the apple-knowledge repository stays current without manual intervention. The system:

1. Runs daily to fetch the latest data
2. Processes and updates data files
3. Creates pull requests with the changes
4. Validates the updates through CI/CD pipelines
5. Distributes the updated data across multiple platforms

This automation reduces maintenance overhead and ensures that users always have access to the most up-to-date information about Apple devices and systems.

Sources: [.github/workflows/update.yml:1-108]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [_packages/ruby/Gemfile](_packages/ruby/Gemfile)
- [_packages/ruby/Gemfile.lock](_packages/ruby/Gemfile.lock)

</details>



This document describes the packaging and distribution system used by the Apple Knowledge repository. It covers how the knowledge base data is transformed into consumable packages for different programming languages and platforms, as well as the automation processes that build and publish these packages.

For information about the data processing systems that generate and update the source data, see [Data Processing Systems](#3). For details on the CI/CD infrastructure supporting the distribution process, see [Development and CI/CD](#5).

## Distribution Architecture

The Apple Knowledge repository employs a multi-platform distribution strategy to make its data accessible to developers working with different programming languages and toolchains. The repository transforms YAML-based source data into platform-specific packages for Python, Ruby, and Node.js, as well as a static documentation site.

```mermaid
graph TD
    subgraph "Source Data" 
        YAML[("YAML Files in _data/")]
    end
    
    subgraph "Build Processes"
        BuildPy["Python Build"]
        BuildRuby["Ruby Build"] 
        BuildNode["Node.js Build"]
        BuildJekyll["Jekyll Build"]
    end
    
    subgraph "Package Registries"
        PyPI[("PyPI Registry")]
        RubyGems[("RubyGems Registry")]
        NPM[("NPM Registry")]
        GHPages[("GitHub Pages")]
    end
    
    subgraph "Consumer Applications"
        PyConsumer["Python Applications"]
        RubyConsumer["Ruby Applications"]
        NodeConsumer["Node.js Applications"]
        WebConsumer["Web/HTTP Clients"]
    end
    
    YAML --> BuildPy & BuildRuby & BuildNode & BuildJekyll
    
    BuildPy --> PyPI
    BuildRuby --> RubyGems
    BuildNode --> NPM
    BuildJekyll --> GHPages
    
    PyPI --> PyConsumer
    RubyGems --> RubyConsumer
    NPM --> NodeConsumer
    GHPages --> WebConsumer
```

Sources: [.github/workflows/publish-pypi.yml](), [.github/workflows/publish-gem.yml](), [.github/workflows/publish-npm.yml](), [.github/workflows/publish-site.yml]()

## Package Types

The repository distributes its data through four primary channels, each targeting a different platform or use case:

| Package Type | Target Registry | Primary Audience | File Format |
|--------------|----------------|------------------|-------------|
| Python Package | PyPI | Python developers | Python module with JSON data |
| Ruby Gem | RubyGems | Ruby developers | Ruby gem with JSON data |
| Node.js Package | NPM | JavaScript developers | NPM package with JSON data |
| Documentation Site | GitHub Pages | Web users | Static HTML/CSS/JS |

### Python Package

The Python package provides programmatic access to Apple Knowledge data for Python applications. It includes a simple API for accessing the structured data.

### Ruby Gem

The Ruby gem offers similar functionality to the Python package but tailored for Ruby applications. It's published to RubyGems and can be installed with `gem install`.

Sources: [_packages/ruby/Gemfile](), [_packages/ruby/Gemfile.lock]()

### Node.js Package 

The Node.js package delivers Apple Knowledge data to JavaScript applications, both in Node.js and browser environments.

### Documentation Site

The documentation site provides a human-readable interface to the Apple Knowledge data, built using Jekyll and hosted on GitHub Pages.

Sources: [.github/workflows/build-jekyll.yml]()

## Continuous Integration/Deployment Pipeline

The repository uses GitHub Actions to automate the building and publishing of packages. Each platform has dedicated workflows for building and publishing packages.

```mermaid
flowchart TD
    subgraph "Source Control"
        GitRepo["GitHub Repository"]
        PushMain["Push to main branch"]
    end
    
    subgraph "CI/CD Workflows"
        BuildPython["build-python.yml"]
        BuildRuby["build-ruby.yml"]
        BuildNode["build-node.yml"]
        BuildJekyll["build-jekyll.yml"]
        
        PublishPyPI["publish-pypi.yml"]
        PublishGem["publish-gem.yml"]
        PublishNPM["publish-npm.yml"]
        PublishSite["publish-site.yml"]
    end
    
    subgraph "Package Artifacts"
        PythonArtifact["Python Package artifacts"]
        RubyArtifact["Ruby Gem artifacts"]
        NodeArtifact["Node.js Package artifacts"]
        SiteArtifact["Jekyll Site artifacts"]
    end
    
    subgraph "Distribution Targets"
        PyPI["PyPI Registry"]
        RubyGems["RubyGems Registry"]
        NPM["NPM Registry"]
        GitHubPages["GitHub Pages"]
    end
    
    GitRepo --> PushMain
    PushMain --> BuildPython & BuildRuby & BuildNode & BuildJekyll
    
    BuildPython --> PythonArtifact
    BuildRuby --> RubyArtifact
    BuildNode --> NodeArtifact
    BuildJekyll --> SiteArtifact
    
    PythonArtifact --> PublishPyPI
    RubyArtifact --> PublishGem
    NodeArtifact --> PublishNPM
    SiteArtifact --> PublishSite
    
    PublishPyPI --> PyPI
    PublishGem --> RubyGems
    PublishNPM --> NPM
    PublishSite --> GitHubPages
```

Sources: [.github/workflows/publish-pypi.yml](), [.github/workflows/publish-gem.yml](), [.github/workflows/publish-npm.yml](), [.github/workflows/publish-site.yml]()

### Build Workflows

Each platform has a dedicated build workflow that generates package artifacts:

1. **Python Build**: Compiles the Python package using Poetry for dependency management
2. **Ruby Build**: Creates a Ruby gem with the bundled data
3. **Node.js Build**: Builds the Node.js package using Yarn
4. **Jekyll Build**: Generates the static documentation site

These workflows run independently but share the same source data.

### Publish Workflows

After successful builds, publish workflows handle the distribution to package registries:

1. **PyPI Publishing**: Uses the PyPA GitHub Action to publish to PyPI
   - Requires PyPI API token stored in GitHub Secrets
   - Uses Poetry for package management
   
   Sources: [.github/workflows/publish-pypi.yml:20-64]()

2. **RubyGems Publishing**: Publishes the gem to RubyGems
   - Requires RubyGems API key in GitHub Secrets
   - Configures credentials in the Ruby environment
   
   Sources: [.github/workflows/publish-gem.yml:11-39]()

3. **NPM Publishing**: Publishes the package to the NPM registry
   - Uses Node.js 20 runtime
   - Requires NPM authentication token in GitHub Secrets
   
   Sources: [.github/workflows/publish-npm.yml:14-48]()

4. **GitHub Pages Publishing**: Deploys the static site to GitHub Pages
   - Uses a custom Jekyll action
   - Publishes to the gh-pages branch
   
   Sources: [.github/workflows/publish-site.yml:9-35]()

## Common Package Structure Pattern

Despite targeting different platforms, the packages follow a common architectural pattern:

```mermaid
graph TD
    subgraph "Package Components"
        MetaFiles["Package Metadata Files"]
        DataFiles["Bundled Data Files"]
        API["Platform-specific API"]
        Tests["Test Suite"]
    end
    
    subgraph "Implementation Details"
        MetaFiles --> |"includes"| PkgConfig["Package Configuration\n(package.json, pyproject.toml, gemspec)"]
        
        DataFiles --> |"contains"| JSONData["JSON data files"]
        
        API --> |"provides"| GetDataFunc["getData()/get_data() function"]
        API --> |"provides"| TypeDefs["Type Definitions/Classes"]
        
        Tests --> |"verifies"| APIFunc["API functionality"]
        Tests --> |"verifies"| DataIntegrity["Data integrity"]
    end
    
    PkgConfig --> |"specifies"| Deps["Dependencies"]
    PkgConfig --> |"defines"| Version["Version"]
    
    JSONData --> |"accessed by"| GetDataFunc
    TypeDefs --> |"structures"| GetDataFunc
```

Sources: [_packages/ruby/Gemfile:1-11]()

## Package Usage Pattern

All packages expose a similar API pattern across platforms:

1. **Installation**: Via platform-specific package manager (pip, gem, npm)
2. **Import/Require**: Standard module import mechanism for the platform
3. **Data Access**: Through a standardized `get_data()` method (or equivalent)
4. **Data Structure**: Consistent JSON-like structure across platforms

This standardization allows developers to easily switch between platforms while maintaining a consistent mental model of the Apple Knowledge data.

## Publication Schedule

Packages are automatically published when changes are pushed to the main branch. The CI/CD system handles versioning based on Git commit history, ensuring that package versions remain synchronized across platforms.

Sources: [.github/workflows/publish-pypi.yml:11-14](), [.github/workflows/publish-gem.yml:3-6](), [.github/workflows/publish-npm.yml:6-9](), [.github/workflows/publish-site.yml:3-7]()

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-python.yml](.github/workflows/build-python.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/update.yml](.github/workflows/update.yml)
- [.idea/codestream.xml](.idea/codestream.xml)
- [_packages/python/.gitignore](_packages/python/.gitignore)
- [_packages/python/apple_data/__init__.py](_packages/python/apple_data/__init__.py)
- [_packages/python/build.py](_packages/python/build.py)
- [_packages/python/poetry.lock](_packages/python/poetry.lock)
- [_packages/python/pyproject.toml](_packages/python/pyproject.toml)
- [_packages/python/share/.gitkeep](_packages/python/share/.gitkeep)
- [_packages/python/tests/test_smoke.py](_packages/python/tests/test_smoke.py)

</details>



This document describes the Python package component of the Apple Knowledge repository. The package enables Python developers to access Apple device-related data in a structured format through a simple API. It serves as a programmatic interface to the knowledge base data maintained in the repository.

For information about other package formats, see [Ruby Package](#4.2) and [Node.js Package](#4.3).

Sources: [_packages/python/pyproject.toml](), [_packages/python/apple_data/__init__.py]()

## Overview

The `apple-data` Python package transforms the YAML-formatted device information from the repository into a structured Python API. It provides developers with a convenient way to access information about Apple devices, security architecture, cryptographic components, and system configurations without having to parse the raw data files.

### System Context

The following diagram illustrates where the Python package fits in the overall Apple Knowledge repository architecture:

```mermaid
flowchart TD
    subgraph "Data Source"
        RawData["YAML Files\n(_data/*.yaml)"]
    end

    subgraph "Build Process"
        YAMLtoJSON["build.py\nYAML → JSON Converter"]
    end

    subgraph "Python Package (apple-data)"
        JSONFiles["JSON Files\n(share/*.json)"]
        API["Python API\n(__init__.py)"]
    end

    subgraph "Consumer Applications"
        PyApp["Python Applications"]
    end

    RawData --> YAMLtoJSON
    YAMLtoJSON --> JSONFiles
    JSONFiles --> API
    API --> PyApp
```

Sources: [_packages/python/build.py](), [_packages/python/apple_data/__init__.py]()

## Package Structure

The Python package is organized as follows:

```mermaid
graph TD
    subgraph "apple-data Package"
        PyProject["pyproject.toml\nPackage Definition"]
        BuildScript["build.py\nBuild Script"]
        Init["apple_data/__init__.py\nCore API"]
        Tests["tests/test_smoke.py\nTest Suite"]
        Share["share/\nConverted JSON Data"]
    end

    PyProject --> BuildScript
    BuildScript --> Share
    Init --> Share
    Tests --> Init
```

Sources: [_packages/python/pyproject.toml](), [_packages/python/build.py](), [_packages/python/apple_data/__init__.py](), [_packages/python/tests/test_smoke.py]()

### Key Files and Their Purpose

| File | Purpose |
|------|---------|
| `pyproject.toml` | Defines the package metadata, dependencies, and build requirements |
| `build.py` | Converts YAML data files from the repository into JSON format |
| `apple_data/__init__.py` | Provides the API for accessing the data |
| `tests/test_smoke.py` | Contains basic tests to ensure package functionality |
| `share/` | Directory containing converted JSON data files |

Sources: [_packages/python/pyproject.toml](), [_packages/python/build.py](), [_packages/python/apple_data/__init__.py](), [_packages/python/tests/test_smoke.py]()

## Build Process

The package build process converts YAML files from the `_data/` directory to JSON files stored in the `share/` directory. This conversion is handled by the `build.py` script.

### Build Flow

```mermaid
sequenceDiagram
    participant CI as "CI/CD Pipeline"
    participant Build as "build.py"
    participant YAML as "YAML Files (_data/)"
    participant JSON as "JSON Files (share/)"
    participant Package as "Python Package (apple-data)"
    
    CI->>Build: Trigger Build
    Build->>YAML: Read YAML Files
    YAML-->>Build: Return YAML Data
    Build->>Build: Process with PyYAML
    Build->>JSON: Write JSON Files
    JSON-->>Package: Include in Distribution
    Package-->>CI: Return Built Package
```

Sources: [_packages/python/build.py:27-52](), [.github/workflows/build-python.yml]()

### YAML to JSON Conversion

The build script performs the following operations:

1. Locates the YAML files in the `_data/` directory
2. Processes each file using PyYAML, handling custom tags (e.g., `!binary`)
3. Converts the data to JSON format
4. Preserves the directory structure in the `share/` directory
5. Makes the JSON files available to the package API

Sources: [_packages/python/build.py:9-26](), [_packages/python/build.py:27-52]()

## API Usage

The Python package provides a simple API for accessing the data through the `apple_data` module.

### Core Functions

| Function | Purpose | Example |
|----------|---------|---------|
| `get_data(name)` | Retrieves data by file name | `apple_data.get_data('cores')` |
| `load_file(name)` | Low-level function to load JSON files | `apple_data.load_file('cores.json')` |
| `get_url(name, fmt=None)` | Gets URL to the data file | `apple_data.get_url('cores', 'yaml')` |

Sources: [_packages/python/apple_data/__init__.py:9-29]()

### Data Access Pattern

```mermaid
flowchart LR
    PyApp["Python\nApplication"] --> |"1. import apple_data"| API["apple_data\nmodule"]
    API --> |"2. get_data('cores')"| DataLoader["load_file()\nFunction"]
    DataLoader --> |"3. Read JSON File"| JSONFiles["JSON Files\n(share/*.json)"]
    JSONFiles --> |"4. Return Data"| DataLoader
    DataLoader --> |"5. Return Dict"| API
    API --> |"6. Return Result"| PyApp
```

Sources: [_packages/python/apple_data/__init__.py:9-29](), [_packages/python/tests/test_smoke.py]()

## CI/CD Integration

The Python package is built, tested, and published automatically through GitHub Actions workflows.

### Build and Test Workflow

```mermaid
flowchart TD
    Repo["Repository"] --> |"1. Trigger\nworkflow"| BuildPython["build-python.yml\nWorkflow"]
    BuildPython --> |"2. Checkout\nCode"| SetupEnv["Setup Python\nand Poetry"]
    SetupEnv --> |"3. Install\nDependencies"| UpdateVersion["Update Version\nString"]
    UpdateVersion --> |"4. Run\nbuild.py"| ConvertData["Convert Data\nFiles"]
    ConvertData --> |"5. Run\nTests"| RunTests["Run pytest"]
    RunTests --> |"6. Build\nPackage"| BuildPackage["poetry build"]
```

Sources: [.github/workflows/build-python.yml:13-65]()

### Matrix Testing

The CI/CD pipeline tests the package across multiple Python versions:

| Python Version | Testing Status |
|----------------|----------------|
| 3.10 | Included in matrix |
| 3.11 | Included in matrix |
| 3.12 | Included in matrix |

Sources: [.github/workflows/build-python.yml:20-23]()

## Package Dependencies

The Python package has minimal dependencies to ensure wide compatibility:

| Dependency | Purpose | Required For |
|------------|---------|-------------|
| Python ≥ 3.10 | Runtime | Core functionality |
| PyYAML ≥ 6.0 | Build-time | Converting YAML to JSON |
| pytest ≥ 7.1.1 | Development | Running tests |

Sources: [_packages/python/pyproject.toml:15-20](), [_packages/python/poetry.lock]()

## Automated Updates

The Python package is automatically rebuilt when the underlying data in the repository changes. This is handled by the `update.yml` workflow, which:

1. Scrapes updated data from external sources
2. Updates the YAML files in the `_data/` directory
3. Triggers the Python build workflow
4. Updates the package with the latest data

Sources: [.github/workflows/update.yml:89-103]()

---

# Page: Ruby Package

# Ruby Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-node.yml](.github/workflows/build-node.yml)
- [.github/workflows/build-ruby.yml](.github/workflows/build-ruby.yml)
- [.rubocop.yml](.rubocop.yml)
- [_packages/python/update_version.py](_packages/python/update_version.py)
- [_packages/ruby/Gemfile](_packages/ruby/Gemfile)
- [_packages/ruby/Gemfile.lock](_packages/ruby/Gemfile.lock)
- [_packages/ruby/Rakefile](_packages/ruby/Rakefile)
- [_packages/ruby/apple-data.gemspec](_packages/ruby/apple-data.gemspec)

</details>



## Purpose and Scope

The Ruby Package (apple-data) is a distribution mechanism that packages Apple device-related data from the repository into a Ruby gem. This gem provides Ruby applications with structured access to the curated Apple platform information stored in YAML format. It is part of the repository's multi-platform distribution strategy.

For information about other package distributions, see [Python Package](#4.1) or [Node.js Package](#4.3).

## Package Overview

The `apple-data` gem encapsulates static data about Apple platforms, making it accessible to Ruby applications in a programmatic manner. The gem follows semantic versioning with automated versioning based on Git repository history.

```mermaid
graph TB
    subgraph "Ruby Package Structure"
        gemspec["apple-data.gemspec<br>Gem definition"]
        lib["lib/ directory<br>Ruby code"]
        share["share/ directory<br>YAML data files"]
        rakefile["Rakefile<br>Build tasks"]
        gemfile["Gemfile<br>Dependencies"]
        tests["spec/ directory<br>RSpec tests"]
    end

    subgraph "Source Data"
        data_dir["_data/ directory<br>in repository root"]
    end

    subgraph "Ruby Application"
        app["Ruby Application"]
        require["require 'apple-data'"]
        api["AppleData module"]
    end

    data_dir -->|"copied during build"| share
    gemspec -->|"defines"| lib
    gemspec -->|"includes"| share
    rakefile -->|"executes build"| share
    gemfile -->|"defines dependencies for"| lib
    lib -->|"tested by"| tests
    
    app -->|"uses"| require
    require -->|"loads"| api
    api -->|"accesses"| share
```

Sources: [_packages/ruby/apple-data.gemspec:1-27](), [_packages/ruby/Rakefile:1-47](), [_packages/ruby/Gemfile:1-11]()

## Package Components

### Gem Specification

The gem is defined in `apple-data.gemspec` with the following characteristics:

- Name: `apple-data`
- Version: Generated dynamically (1.0.x where x is the git repository height)
- License: MIT
- Ruby version requirement: >= 3.1
- Files included: All YAML files in share directory and Ruby code in lib directory

Sources: [_packages/ruby/apple-data.gemspec:1-27]()

### Directory Structure

| Directory | Purpose |
|-----------|---------|
| `lib/` | Contains Ruby source code that provides the API for accessing the data |
| `lib/apple_data/` | Core functionality of the gem |
| `lib/apple_data/version.rb` | Defines the gem version |
| `share/` | Contains YAML data files copied from repository's `_data/` directory |
| `spec/` | Contains RSpec tests for the gem |

Sources: [_packages/ruby/Rakefile:7-13]()

## Build Process

The build process for the Ruby package is implemented using Rake tasks and automated in CI/CD workflows.

```mermaid
flowchart TD
    subgraph "Repository"
        data["_data/ Directory<br>YAML Source Files"]
        git["Git Repository"]
    end
    
    subgraph "Build Process"
        rake["Rake Tasks"]
        files["files task<br>Copy YAML files"]
        version["version task<br>Set version from git"]
        tests["spec task<br>Run RSpec tests"]
    end
    
    subgraph "Output"
        gem["apple-data-1.0.x.gem"]
        share["share/ Directory<br>YAML Data Files"]
        version_rb["lib/apple_data/version.rb"]
    end
    
    git -->|"rev-list --count main"| version
    data -->|"copy files"| files
    
    rake -->|"executes"| files
    rake -->|"executes"| version
    rake -->|"executes"| tests
    
    files -->|"creates"| share
    version -->|"creates"| version_rb
    share -->|"included in"| gem
    version_rb -->|"defines version in"| gem
    tests -->|"validates"| gem
```

Sources: [_packages/ruby/Rakefile:15-43](), [.github/workflows/build-ruby.yml:1-58]()

### Rake Tasks

The build process uses the following Rake tasks:

1. **files**: Copies all YAML files from `_data/` in the repository root to `share/` in the package directory
2. **version**: Sets the gem version by creating a `version.rb` file with patch number based on git repository height
3. **default**: Runs both the files and version tasks
4. **spec**: Runs RSpec tests for the gem

The version is automatically set based on the Git commit count, similar to the approach used in the Python package.

Sources: [_packages/ruby/Rakefile:15-43](), [_packages/python/update_version.py:1-17]()

## CI/CD Integration

The Ruby package includes a GitHub Actions workflow for continuous integration and deployment.

```mermaid
flowchart TB
    trigger["Trigger: Workflow Call"]
    
    subgraph "CI Matrix"
        ruby30["Ruby 3.0"]
        ruby31["Ruby 3.1"]
        ruby32["Ruby 3.2"]
    end
    
    subgraph "CI Steps"
        checkout["Checkout Repository"]
        cache["Cache Dependencies"]
        setup["Setup Ruby Environment"]
        rake["Run Default Rake Task"]
        test["Run RSpec Tests"]
        build["Build Gem"]
        archive["Archive Artifacts"]
    end
    
    trigger --> ruby30 & ruby31 & ruby32
    
    ruby30 & ruby31 & ruby32 --> checkout
    checkout --> cache
    cache --> setup
    setup --> rake
    rake --> test
    test --> build
    build --> archive
```

Sources: [.github/workflows/build-ruby.yml:1-58]()

The workflow:
1. Tests the package on Ruby versions 3.0, 3.1, and 3.2
2. Caches gem dependencies for faster builds
3. Runs the default Rake task and explicit RSpec tests
4. Builds the gem and archives it as an artifact

The build process is defined in `build-ruby.yml` and works in the `_packages/ruby` directory.

## Dependencies

The gem has minimal dependencies to ensure wide compatibility:

| Dependency | Purpose | Environment |
|------------|---------|-------------|
| pathutil | File path manipulation | Runtime |
| rake | Build automation | Development |
| rspec | Testing framework | Development, Test |

Sources: [_packages/ruby/Gemfile:1-11](), [_packages/ruby/Gemfile.lock:1-37]()

## Usage

To use the `apple-data` gem in a Ruby application:

1. Add to your Gemfile:
   ```ruby
   gem 'apple-data'
   ```

2. Install the gem:
   ```bash
   bundle install
   ```

3. Require and use the gem in your code:
   ```ruby
   require 'apple-data'
   
   # Access data through the AppleData module
   ```

The gem provides programmatic access to all the Apple platform data stored in the YAML files.

## Integration with Repository

The Ruby package is part of the repository's multi-platform distribution strategy. It works alongside Python and Node.js packages to provide the same data in different formats for different programming environments.

```mermaid
graph TB
    subgraph "Data Source"
        data["_data/ Directory<br>YAML Source Files"]
    end
    
    subgraph "Build Systems"
        rakefile["Ruby: Rakefile"]
        python["Python: build.py"]
        node["Node.js: build.ts"]
    end
    
    subgraph "Distribution Packages"
        ruby_gem["Ruby Gem<br>apple-data"]
        python_pkg["Python Package<br>apple-knowledge"]
        node_pkg["Node.js Package<br>@hack-different/apple-data"]
    end
    
    data -->|"used by"| rakefile
    data -->|"used by"| python
    data -->|"used by"| node
    
    rakefile -->|"builds"| ruby_gem
    python -->|"builds"| python_pkg
    node -->|"builds"| node_pkg
```

Sources: [_packages/ruby/Rakefile:1-47](), [.github/workflows/build-ruby.yml:1-58](), [.github/workflows/build-node.yml:1-61]()

Each package delivers the same underlying data but in a format and with APIs appropriate for its target language ecosystem.

---

# Page: Node.js Package

# Node.js Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [_packages/node/.gitignore](_packages/node/.gitignore)
- [_packages/node/package.json](_packages/node/package.json)
- [_packages/node/src/build.ts](_packages/node/src/build.ts)
- [_packages/node/src/main.ts](_packages/node/src/main.ts)
- [_packages/node/yarn.lock](_packages/node/yarn.lock)

</details>



The Node.js package (`apple-data`) provides JavaScript and TypeScript developers with programmatic access to the Apple Knowledge repository data. This package allows Node.js applications to consume the structured data about Apple devices, security architecture, boot processes, and other components in a convenient format. For related packages in other languages, see [Python Package](#4.1) and [Ruby Package](#4.2).

## Overview

The Node.js package takes the YAML data files from the repository's `_data` directory, converts them to JSON format, and publishes them as an installable NPM package. The package exposes a simple API for retrieving the data, making it easy to integrate Apple device information into JavaScript/TypeScript applications.

```mermaid
flowchart LR
    subgraph "Repository"
        YAMLData["YAML Data Files\n(_data/*.yaml)"]
    end
    
    subgraph "Build Process"
        BuildScript["TypeScript Build Process\n(build.ts)"]
        JSONData["JSON Data Files\n(share/*.json)"]
    end
    
    subgraph "Package API"
        MainExport["getData() Function\n(main.ts)"]
    end
    
    subgraph "Consumer Applications"
        NodeApps["Node.js Applications"]
    end
    
    YAMLData --> BuildScript
    BuildScript --> JSONData
    JSONData --> MainExport
    MainExport --> NodeApps
```

Sources: [_packages/node/src/build.ts:46-75](), [_packages/node/src/main.ts:1-17]()

## Package Structure

The Node.js package follows a standard TypeScript project structure with the following key components:

```mermaid
flowchart TD
    subgraph "apple-data package"
        PkgJson["package.json\n(Package metadata)"]
        SrcDir["src/\n(TypeScript source files)"]
        DistDir["dist/\n(Compiled JavaScript)"]
        ShareDir["share/\n(JSON data files)"]
        
        SrcDir --> |"Compiled to"| DistDir
        PkgJson --> |"Defines"| MainEntry["main: ./dist/main.js"]
    end
    
    ConsumerApp["Consumer Application"] --> |"import { getData } from 'apple-data'"| MainEntry
    MainEntry --> |"Accesses"| ShareDir
```

The package directory structure consists of:

- `src/` - TypeScript source code
  - `main.ts` - Main entry point that exports the `getData` function
  - `build.ts` - Build script to generate JSON data files
- `dist/` - Compiled JavaScript output
- `share/` - Generated JSON data files (mirrors the structure of `_data/`)
- `package.json` - Package metadata and dependencies

Sources: [_packages/node/package.json:1-42](), [_packages/node/src/main.ts:1-17](), [_packages/node/src/build.ts:1-77]()

## Build Process

The Node.js package build process is responsible for:

1. Dynamically updating the package version based on Git commit history
2. Converting YAML data files from the repository into JSON format
3. Compiling TypeScript code to JavaScript

```mermaid
flowchart TB
    subgraph "Build Process"
        direction LR
        GetBranchHeight["getBranchHeight()\nGet commit count"]
        UpdateVersion["updateVersion()\nUpdate package.json version"]
        FindYAML["Find YAML files\nin _data directory"]
        ConvertToJSON["Convert YAML to JSON"]
        WriteJSON["Write JSON to share/ directory"]
        CompileTS["Compile TypeScript to JavaScript"]
    end
    
    GetBranchHeight --> UpdateVersion
    UpdateVersion --> FindYAML
    FindYAML --> ConvertToJSON
    ConvertToJSON --> WriteJSON
    WriteJSON --> CompileTS
```

The build process uses the Git commit count to set the package version, ensuring each published package has a unique version number. The TypeScript build script transforms the repository's YAML data files into JSON format for easier consumption in JavaScript environments.

Sources: [_packages/node/src/build.ts:14-46](), [_packages/node/package.json:16-18]()

## API and Usage

The Node.js package provides a simple API for accessing the Apple Knowledge data. The main export is the `getData` function, which allows developers to retrieve JSON data by specifying the data path.

### API Reference

The package exposes a single asynchronous function:

```typescript
async function getData(dataPath: string): Promise<any>
```

- **dataPath**: Path to the desired data file, relative to the data directory
- **Returns**: A Promise that resolves to the parsed JSON data

### Usage Example

```javascript
import { getData } from 'apple-data';

// Get IMG4 container format data
async function getIMG4Data() {
  try {
    const img4Data = await getData('img4');
    console.log('IMG4 structure:', img4Data);
  } catch (error) {
    console.error('Error fetching IMG4 data:', error);
  }
}

// Get SoC definitions
async function getCoresData() {
  try {
    const coresData = await getData('cores');
    console.log('Available SoCs:', Object.keys(coresData));
  } catch (error) {
    console.error('Error fetching cores data:', error);
  }
}
```

The `getData` function handles path normalization, automatically appending `.json` extension if needed and stripping the `.yaml` extension if provided.

Sources: [_packages/node/src/main.ts:5-17]()

## Continuous Integration and Deployment

The package is automatically built and published to the NPM registry when changes are pushed to the `main` branch of the repository.

```mermaid
flowchart LR
    subgraph "GitHub Actions"
        Push["Push to main branch"]
        BuildNode["build-node.yml\nBuild and test package"]
        PublishNPM["publish-npm.yml\nPublish to NPM registry"]
    end
    
    subgraph "NPM Registry"
        NPMPackage["apple-data package"]
    end
    
    Push --> BuildNode
    BuildNode --> |"If successful"| PublishNPM
    PublishNPM --> NPMPackage
```

The CI/CD pipeline consists of two main workflows:
1. **Build Workflow** - Builds the package and runs tests to ensure it works correctly
2. **Publish Workflow** - Publishes the built package to the NPM registry

The publish workflow runs only after the build workflow completes successfully, ensuring that only working packages are published.

Sources: [.github/workflows/publish-npm.yml:1-49]()

## Integration with Repository

The Node.js package is part of the overall data distribution strategy for the Apple Knowledge repository, alongside packages for Python, Ruby, and a static documentation site.

```mermaid
flowchart TD
    subgraph "Source Data"
        YAMLFiles["YAML Files in _data/"]
    end
    
    subgraph "Build Processes"
        NodeBuild["Node.js Build Process\n(build.ts)"]
        PythonBuild["Python Build Process"]
        RubyBuild["Ruby Build Process"]
        JekyllBuild["Jekyll Build Process"]
    end
    
    subgraph "Distribution Formats"
        NPMPackage["NPM Package\n(apple-data)"]
        PyPIPackage["PyPI Package"]
        RubyGemsPackage["RubyGems Package"]
        StaticSite["Documentation Website"]
    end
    
    YAMLFiles --> NodeBuild & PythonBuild & RubyBuild & JekyllBuild
    
    NodeBuild --> NPMPackage
    PythonBuild --> PyPIPackage
    RubyBuild --> RubyGemsPackage
    JekyllBuild --> StaticSite
```

This distribution approach enables developers to access the Apple Knowledge repository data through their preferred programming language or directly through the documentation website.

Sources: [.github/workflows/publish-npm.yml:1-49](), [_packages/node/package.json:1-42](), [.github/workflows/publish-pypi.yml:1-65](), [.github/workflows/publish-gem.yml:1-40](), [.github/workflows/publish-site.yml:1-36]()

## Package Dependencies

The Node.js package has minimal runtime dependencies, making it lightweight and easy to integrate. Development dependencies include TypeScript, testing frameworks, and build tools.

| Dependency Type | Key Dependencies | Purpose |
|----------------|------------------|---------|
| Runtime | None (Node.js standard library only) | Package is self-contained |
| Development | TypeScript | Static typing and compilation |
| Development | Jest | Testing framework |
| Development | YAML | YAML parsing for build process |
| Development | Semver | Version parsing and manipulation |

The package requires Node.js version 16 or higher as specified in the `engines` field of `package.json`.

Sources: [_packages/node/package.json:24-41]()

## Version Management

The package uses an automated versioning system based on Git commit history. The version number follows semantic versioning (SemVer) where:

1. Major version - Manually updated for breaking changes
2. Minor version - Manually updated for new features
3. Patch version - Automatically set to the Git branch height (commit count)

This approach ensures that each published version of the package has a unique version number that reflects the state of the repository.

Sources: [_packages/node/src/build.ts:14-45](), [_packages/node/package.json:4]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [_config.yml](_config.yml)
- [_data/keybags/8103.yaml](_data/keybags/8103.yaml)
- [_data/registers.yaml](_data/registers.yaml)
- [_plugins/jekyll_data_formats.rb](_plugins/jekyll_data_formats.rb)

</details>



This document outlines the architecture, configuration, and deployment process of the Jekyll-based documentation site that serves as the web frontend for the Apple Knowledge repository. The documentation site transforms the structured data in the repository into a browsable, human-readable format deployed on GitHub Pages.

For information about individual package distributions (Python, Ruby, and Node.js), please see the respective documentation pages ([Python Package](#4.1), [Ruby Package](#4.2), and [Node.js Package](#4.3)).

## Jekyll Implementation

The documentation site is built using Jekyll, a static site generator that transforms Markdown files and data into a fully-featured HTML website. The site uses the GitHub Pages "hacker" theme with customizations to maintain a consistent look and feel.

### Configuration

The Jekyll configuration is defined in `_config.yml`, which specifies the site's theme, plugins, collections, and other settings:

```yaml
remote_theme: pages-themes/hacker@v0.2.0
plugins:
  - jekyll-remote-theme
  - jekyll-gist
  - jekyll-mentions

title: Hack Different - Apple Knowledge
description: >-
  Hack Different is a community of research around the Apple platform.
url: "https://docs.hackdiffe.rent"
baseurl: ""

collections:
  - _docs
  - formats
  - data
  - schema
```

The site uses custom collections to organize different types of content, particularly documentation (`_docs`), data format specifications (`formats`), data instances (`data`), and schema definitions (`schema`).

Sources: [_config.yml:21-40]()

### Site Architecture

The documentation site architecture consists of several key components that work together to generate the final static site:

```mermaid
graph TD
    subgraph "Jekyll Documentation Site"
        jekyllConfig["_config.yml\nSite Configuration"]
        layouts["_layouts/\nPage Templates"]
        includes["_includes/\nReusable Components"]
        plugins["_plugins/\nCustom Ruby Extensions"]
        assets["assets/\nCSS, JavaScript, Images"]
        collections["Collections\n(_docs, formats, data, schema)"]
        dataFiles["_data/\nStructured Data"]
    end

    subgraph "Build Process"
        jekyllBuild["Jekyll Build Process"]
        htmlOutput["Generated HTML Files"]
        dataOutput["Generated Data Formats\n(JSON, YAML, PLIST)"]
    end

    subgraph "Deployment"
        githubActions["GitHub Actions\npublish-site.yml"]
        githubPages["GitHub Pages\ndocs.hackdiffe.rent"]
    end

    dataFiles --> jekyllBuild
    jekyllConfig --> jekyllBuild
    layouts --> jekyllBuild
    includes --> jekyllBuild
    plugins --> jekyllBuild
    assets --> jekyllBuild
    collections --> jekyllBuild
    
    jekyllBuild --> htmlOutput
    jekyllBuild --> dataOutput
    
    htmlOutput --> githubActions
    dataOutput --> githubActions
    
    githubActions --> githubPages
```

Sources: [_config.yml:1-61]()

## Data Processing

The documentation site processes data from the repository's `_data` directory, making it available in multiple formats through a custom plugin.

### Data Formats Plugin

A key component of the documentation site is the `jekyll_data_formats.rb` plugin, which automatically generates JSON, YAML, and PLIST versions of all data in the `_data` directory:

```mermaid
graph LR
    subgraph "Data Source"
        yamlFiles["_data/ YAML Files"]
    end

    subgraph "Jekyll Data Formats Plugin"
        dataProcessor["JekyllDataFormatsPlugin\nProcesses Data Files"]
        formatConverter["formats_for_data()\nConverts to Multiple Formats"]
        pageGenerator["GeneratedPage\nCreates Virtual Pages"]
    end

    subgraph "Generated Formats"
        jsonFiles["JSON Files\n.data/*.json"]
        yamlOutput["YAML Files\n.data/*.yaml"]
        plistFiles["PLIST Files\n.data/*.plist"]
    end

    yamlFiles --> dataProcessor
    dataProcessor --> formatConverter
    formatConverter --> pageGenerator
    
    pageGenerator --> jsonFiles
    pageGenerator --> yamlOutput
    pageGenerator --> plistFiles
```

The plugin reads each data file, transforms it, and generates corresponding JSON, YAML, and PLIST files that are accessible through the website.

Sources: [_plugins/jekyll_data_formats.rb:1-78]()

### Data Flow

Data flows through the system in a well-defined path, from raw YAML files to the final published documentation:

```mermaid
flowchart TD
    subgraph "Data Sources"
        research["Manual Research Data"]
        tipw["The iPhone Wiki Scraper"]
        appleSW["Apple Mobile Software"]
    end

    subgraph "Repository Data"
        dataDir["_data/\nYAML Files"]
        keybags["_data/keybags/\nKeybag YAML Files"]
        registers["_data/registers.yaml"]
    end

    subgraph "Jekyll Processing"
        siteData["site.data\nJekyll Data Object"]
        dataPlugin["JekyllDataFormatsPlugin\nData Format Conversion"]
        liquidTemplates["Liquid Templates\nData Rendering"]
    end

    subgraph "Generated Site"
        htmlPages["HTML Pages"]
        dataAPI[".data/ Directory\nData API"]
    end

    research --> dataDir
    tipw --> dataDir
    appleSW --> dataDir
    
    dataDir --> siteData
    keybags --> siteData
    registers --> siteData
    
    siteData --> dataPlugin
    siteData --> liquidTemplates
    
    dataPlugin --> dataAPI
    liquidTemplates --> htmlPages
    
    htmlPages --> githubPages["GitHub Pages\ndocs.hackdiffe.rent"]
    dataAPI --> githubPages
```

This architecture allows the documentation site to serve both as a human-readable reference and as a programmatic API for accessing the structured data.

Sources: [_plugins/jekyll_data_formats.rb:56-77](), [_data/registers.yaml:1-10](), [_data/keybags/8103.yaml:1-10]()

## Deployment Process

The documentation site is automatically built and deployed through GitHub Actions whenever changes are pushed to the main branch.

### GitHub Actions Workflow

```mermaid
flowchart LR
    subgraph "Repository"
        mainBranch["Main Branch\nSource Code"]
    end

    subgraph "GitHub Actions"
        buildWorkflow["build-jekyll.yml\nJekyll Build Workflow"]
        publishWorkflow["publish-site.yml\nDeployment Workflow"]
    end

    subgraph "Production"
        ghPages["GitHub Pages\ndocs.hackdiffe.rent"]
    end

    mainBranch --> |"Push to main"| buildWorkflow
    buildWorkflow --> |"Build successful"| publishWorkflow
    publishWorkflow --> |"Deploy"| ghPages
```

The deployment process is integrated with the overall CI/CD pipeline of the repository, ensuring that the documentation site is always up-to-date with the latest data and code changes.

Sources: [.github/labeler.yml:1-16]()

## Integration with Repository Structure

The documentation site integrates with other components of the repository through a unified data structure and build process.

### Repository Component Interaction

```mermaid
graph TD
    subgraph "Data Sources"
        dataScraping["Data Scraping\nTIPW Scraper"]
        manualEntry["Manual Data Entry\nYAML Files"]
    end

    subgraph "Data Storage"
        dataDir["_data/ Directory\nStructured YAML"]
    end

    subgraph "Distribution Packages"
        pythonPkg["Python Package"]
        rubyGem["Ruby Gem"]
        nodePkg["Node.js Package"]
        docSite["Documentation Site\nJekyll"]
    end

    dataScraping --> dataDir
    manualEntry --> dataDir
    
    dataDir --> pythonPkg
    dataDir --> rubyGem
    dataDir --> nodePkg
    dataDir --> docSite
    
    pythonPkg --> |"PyPI"| users1["Python Users"]
    rubyGem --> |"RubyGems"| users2["Ruby Users"]
    nodePkg --> |"npm"| users3["Node.js Users"]
    docSite --> |"GitHub Pages"| users4["Web Users"]
```

This architecture ensures that all distribution packages, including the documentation site, are working with the same underlying data. Changes to the data are reflected across all packages through the CI/CD pipeline.

Sources: [_config.yml:27-33]()

## Content Organization

The documentation site organizes content into several collections, providing a structured way to navigate the Apple Knowledge repository.

| Collection | Purpose | Content Type |
|------------|---------|-------------|
| `_docs` | General documentation | Markdown files with explanations and tutorials |
| `formats` | Data format specifications | Details on file formats and structures |
| `data` | Data instances | Examples and reference data |
| `schema` | Schema definitions | Data structure definitions |

The site also provides access to all data in the `_data` directory through the `.data` URL path, making it available in JSON, YAML, and PLIST formats for programmatic use.

Sources: [_config.yml:36-40]()

## Data File Transformation

The `jekyll_data_formats.rb` plugin processes YAML files from the `_data` directory and makes them available in multiple formats. This is done through a series of transformation steps:

1. Reading the YAML data from the `_data` directory
2. Transforming the data to ensure valid UTF-8 encoding
3. Converting the data to JSON, YAML, and PLIST formats
4. Creating virtual pages that serve these formats through the website

This approach enables the documentation site to function as both a human-readable reference and a machine-readable API.

Here's a simplified example of how a data file like `_data/registers.yaml` is transformed and made available:

| Source Format | URL Path | Content Type |
|---------------|----------|-------------|
| YAML | `_data/registers.yaml` | Repository data file |
| JSON | `.data/registers.json` | Web-accessible JSON |
| YAML | `.data/registers.yaml` | Web-accessible YAML |
| PLIST | `.data/registers.plist` | Web-accessible PLIST |

This multi-format approach ensures that the data is accessible to a wide range of tools and programming environments.

Sources: [_plugins/jekyll_data_formats.rb:30-54]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/build-python.yml](.github/workflows/build-python.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [.github/workflows/update.yml](.github/workflows/update.yml)
- [.idea/codestream.xml](.idea/codestream.xml)

</details>



This document provides a comprehensive overview of the development workflow and continuous integration/continuous deployment (CI/CD) processes used in the Apple Knowledge repository. It covers how code changes are processed, tested, built, and deployed through automated pipelines.

For specific details about the package formats and their usage, see [Packaging and Distribution](#4), and for information about data collection processes, refer to [Data Processing Systems](#3).

## CI/CD Architecture Overview

The Apple Knowledge repository utilizes GitHub Actions for all CI/CD processes. The system follows a modular approach where specialized workflows handle different aspects of the build and deployment pipeline.

```mermaid
flowchart TD
    subgraph "Data Sources"
        PRs["Pull Requests"]
        Scheduled["Scheduled Updates"]
    end

    subgraph "Testing"
        QualityChecks["Quality Checks<br>build-test.yml"]
    end

    subgraph "Build Pipelines"
        PythonBuild["Python Build<br>build-python.yml"]
        RubyBuild["Ruby Build<br>build-ruby.yml"]
        NodeBuild["Node.js Build<br>build-node.yml"]
        JekyllBuild["Jekyll Build<br>build-jekyll.yml"]
    end

    subgraph "Publication Pipelines"
        PublishPyPI["PyPI Publication<br>publish-pypi.yml"]
        PublishGem["RubyGems Publication<br>publish-gem.yml"]
        PublishNPM["NPM Publication<br>publish-npm.yml"]
        PublishSite["GitHub Pages<br>publish-site.yml"]
    end

    PRs --> QualityChecks
    Scheduled --> QualityChecks

    QualityChecks --> PythonBuild & RubyBuild & NodeBuild & JekyllBuild

    PythonBuild --> PublishPyPI
    RubyBuild --> PublishGem
    NodeBuild --> PublishNPM
    JekyllBuild --> PublishSite
```

Sources: [.github/workflows/update.yml:89-107](), [.github/workflows/publish-pypi.yml:16-17](), [.github/workflows/publish-gem.yml:8-9](), [.github/workflows/publish-npm.yml:11-12](), [.github/workflows/publish-site.yml:9-13]()

## Automated Data Updates

The repository features an automated data update system that periodically retrieves the latest information from external sources and creates pull requests with updated data.

```mermaid
flowchart TD
    Schedule["Schedule Trigger<br>(Daily at 8:00 UTC)"] --> Update
    ManualTrigger["Manual Workflow Dispatch"] --> Update

    subgraph "update.yml Workflow"
        Update["Periodic Update Job"]
        Cache["Cache Ruby Gems<br>and Temporary Data"]
        RakeUpdate["Run bundle exec rake update"]
        CommitChanges["Commit Changes to Branch"]
        CreatePR["Create Pull Request to main"]
    end

    subgraph "CI Testing"
        TestBuild["Run CI Tests"]
        BuildJekyll["Build Jekyll Site"]
        BuildPython["Build Python Package"]
        BuildRuby["Build Ruby Package"] 
        BuildNode["Build Node.js Package"]
    end

    Update --> Cache
    Cache --> RakeUpdate
    RakeUpdate --> CommitChanges
    CommitChanges --> CreatePR
    CreatePR --> TestBuild
    TestBuild --> BuildJekyll & BuildPython & BuildRuby & BuildNode
```

Sources: [.github/workflows/update.yml:1-107]()

The automated update process runs daily at 8:00 UTC and can also be triggered manually. It performs the following steps:

1. Checks out the repository (using an auto-update branch if it exists)
2. Sets up Ruby and caches dependencies
3. Runs the update Rake task that retrieves fresh data
4. Commits changes to a branch and creates a pull request
5. Triggers CI tests and builds to ensure the updates are valid

This automation ensures the data in the repository stays current with minimal manual intervention.

## Build Processes

The repository uses specialized build workflows for each package type. These workflows are defined as reusable GitHub Actions that can be called from other workflows.

### Python Package Build

The Python package build process uses Poetry for dependency management and package building.

```mermaid
flowchart TD
    Trigger["Workflow Call Trigger"] --> Checkout["Checkout Repository"]
    Checkout --> SetupPython["Set Up Python with Poetry"]
    SetupPython --> CacheVenv["Cache Virtual Environment"]
    CacheVenv --> InstallDeps["Install Dependencies"]
    InstallDeps --> UpdateVersion["Update Version String"]
    UpdateVersion --> ConvertData["Convert Data Files"]
    ConvertData --> RunTests["Run pytest"]
    RunTests --> BuildPackage["Build Package with Poetry"]
```

Sources: [.github/workflows/build-python.yml:1-65]()

The Python build process:
- Runs on multiple Python versions (3.10, 3.11, 3.12)
- Caches dependencies to speed up subsequent builds
- Updates the version string based on Git history
- Converts data files from YAML to JSON format
- Runs tests to ensure package functionality
- Builds the package with Poetry

### Ruby Package Build

Similar to the Python workflow, the Ruby package build uses Bundler for dependency management.

### Node.js Package Build

The Node.js build process uses Yarn for dependency management.

### Jekyll Site Build

The Jekyll site build process compiles the static documentation site.

```mermaid
flowchart TD
    Trigger["Workflow Call Trigger"] --> Checkout["Checkout Repository"]
    Checkout --> CacheGems["Cache Ruby Gems"]
    CacheGems --> SetupRuby["Setup Ruby 3.2"]
    SetupRuby --> BuildSite["Build Jekyll Site<br>bundle exec jekyll build"]
    BuildSite --> ArchiveArtifacts["Archive Site Artifacts"]
```

Sources: [.github/workflows/build-jekyll.yml:1-45]()

## Publication Pipelines

When changes are merged to the main branch, publication workflows automatically deploy packages to their respective package registries.

### PyPI Publication

The Python package publication workflow deploys to PyPI using the PyPI GitHub Action.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> BuildPython["Run Python Build<br>ci-build-python"]
    BuildPython --> PublishJob["pypi-push Environment"]
    PublishJob --> SetupPython["Setup Python 3.12"]
    SetupPython --> InstallPoetry["Install Poetry"]
    InstallPoetry --> CacheVenv["Cache Virtual Environment"]
    CacheVenv --> DownloadArtifacts["Download Package Artifacts"]
    DownloadArtifacts --> PublishToPyPI["Publish to PyPI<br>pypa/gh-action-pypi-publish"]
```

Sources: [.github/workflows/publish-pypi.yml:1-65]()

The PyPI publication workflow:
1. Triggers on push to the main branch
2. Calls the Python build workflow to ensure the package is built correctly
3. Sets up Python and Poetry
4. Downloads the Python package artifacts generated by the build workflow
5. Publishes the package to PyPI using the GitHub token stored in secrets

### RubyGems Publication

The Ruby package publication workflow deploys to RubyGems.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> BuildRuby["Run Ruby Build<br>ci-build-ruby"]
    BuildRuby --> PublishJob["gem-push Environment"]
    PublishJob --> SetupRuby["Setup Ruby 3.2"]
    SetupRuby --> DownloadArtifacts["Download Package Artifacts"]
    DownloadArtifacts --> ConfigureCredentials["Configure RubyGems Credentials"]
    ConfigureCredentials --> PublishToRubyGems["Publish to RubyGems<br>gem push"]
```

Sources: [.github/workflows/publish-gem.yml:1-40]()

### NPM Publication

The Node.js package publication workflow deploys to the NPM registry.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> BuildNode["Run Node Build<br>ci-build-node"]
    BuildNode --> PublishJob["node-push Environment"]
    PublishJob --> Checkout["Checkout Repository"]
    Checkout --> CacheNode["Cache Node Packages"]
    CacheNode --> SetupNode["Setup Node 20"]
    SetupNode --> DownloadArtifacts["Download Package Artifacts"]
    DownloadArtifacts --> PublishToNPM["Publish to NPM Registry<br>yarn publish"]
```

Sources: [.github/workflows/publish-npm.yml:1-49]()

### GitHub Pages Publication

The documentation site publication workflow deploys to GitHub Pages.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> PublishJob["gh-pages Environment"]
    PublishJob --> Checkout["Checkout Repository"]
    Checkout --> CacheGems["Cache Ruby Gems"]
    CacheGems --> BuildAndDeploy["Build and Deploy with Jekyll Action"]
    BuildAndDeploy --> ArchiveArtifacts["Archive Site Artifacts"]
```

Sources: [.github/workflows/publish-site.yml:1-36]()

## Quality Checks

Before any build or publication process, the repository runs quality checks to ensure data integrity.

```mermaid
flowchart TD
    Trigger["Workflow Call Trigger"] --> InstallPackages["Install OS Packages"]
    InstallPackages --> Checkout["Checkout Repository"]
    Checkout --> CacheGems["Cache Ruby Gems"]
    CacheGems --> SetupRuby["Setup Ruby 3.2.2"]
    SetupRuby --> RunRake["Run Default Rake Task<br>bundle exec rake"]
    RunRake --> ArchiveArtifacts["Archive Data Artifacts"]
```

Sources: [.github/workflows/build-test.yml:1-47]()

The quality checks:
- Install required OS packages
- Set up Ruby environment
- Run the default Rake task, which performs various validation checks
- Archive the data artifacts for use in subsequent workflows

## Development Workflow

The typical development workflow in the Apple Knowledge repository follows these steps:

1. **Code Changes**:
   - Contributors create pull requests with code or data changes
   
2. **Automated Testing**:
   - GitHub Actions automatically run quality checks on pull requests
   - Build workflows ensure all packages can be built correctly
   
3. **Review Process**:
   - Maintainers review changes and provide feedback
   - Automated data updates create pull requests that follow the same review process
   
4. **Merge and Publication**:
   - Approved changes are merged to the main branch
   - Merges to main trigger publication workflows
   - Packages are automatically published to their respective registries
   
5. **Documentation Updates**:
   - The Jekyll site is automatically rebuilt and deployed to GitHub Pages

This workflow ensures that all changes are properly tested before being merged and automatically published when ready.

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/build-node.yml](.github/workflows/build-node.yml)
- [.github/workflows/build-python.yml](.github/workflows/build-python.yml)
- [.github/workflows/build-ruby.yml](.github/workflows/build-ruby.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [.github/workflows/update.yml](.github/workflows/update.yml)
- [.idea/codestream.xml](.idea/codestream.xml)
- [_packages/python/update_version.py](_packages/python/update_version.py)

</details>



This document provides a technical overview of the continuous integration and continuous delivery (CI/CD) pipelines used in the Apple Knowledge repository. It details the automated workflows that update data, build packages, run tests, and publish releases. For detailed information about specific build processes, see [Build Processes](#5.2).

## Pipeline Architecture Overview

The CI/CD system in this repository is implemented using GitHub Actions workflows, organized in a hierarchical structure with specific responsibilities:

```mermaid
flowchart TD
    subgraph "Trigger Events"
        schedule["Schedule (Daily)"]
        manualTrigger["Manual Workflow Dispatch"]
        pushToMain["Push to main branch"]
    end

    subgraph "Primary Workflows"
        update["update.yml - Periodic Updates"]
        buildTest["build-test.yml - Quality Checks"]
        buildPython["build-python.yml - Python Package"]
        buildRuby["build-ruby.yml - Ruby Gem"]
        buildNode["build-node.yml - Node Package"]
        buildJekyll["build-jekyll.yml - Jekyll Site"]
    end

    subgraph "Publication Workflows"
        publishPyPI["publish-pypi.yml - PyPI Publishing"]
        publishGem["publish-gem.yml - RubyGems Publishing"]
        publishNpm["publish-npm.yml - NPM Publishing"]
        publishSite["publish-site.yml - GitHub Pages"]
    end

    schedule --> update
    manualTrigger --> update
    pushToMain --> publishPyPI & publishGem & publishNpm & publishSite

    update --> buildTest
    buildTest --> buildPython & buildRuby & buildNode & buildJekyll

    buildPython --> publishPyPI
    buildRuby --> publishGem
    buildNode --> publishNpm
    buildJekyll --> publishSite
```

Sources: [.github/workflows/update.yml:1-107](), [.github/workflows/build-test.yml:1-47](), [.github/workflows/build-python.yml:1-65](), [.github/workflows/build-ruby.yml:1-58](), [.github/workflows/build-node.yml:1-61](), [.github/workflows/build-jekyll.yml:1-45](), [.github/workflows/publish-pypi.yml:1-65](), [.github/workflows/publish-gem.yml:1-40](), [.github/workflows/publish-npm.yml:1-49](), [.github/workflows/publish-site.yml:1-36]()

## Data Update Pipeline

The update pipeline automatically collects and processes data from external sources, ensuring the repository's data remains current.

```mermaid
flowchart TD
    subgraph "update.yml"
        schedule["Daily Schedule: * 8 * * *"]
        manualDispatch["Manual Workflow Dispatch"]
        checkRef["Check if auto-update-bot branch exists"]
        checkout["Checkout Repository"]
        cacheSetup["Set Up Ruby & Cache"]
        dataUpdate["Run bundle exec rake update"]
        uploadArtifacts["Upload Data Artifacts"]
        gitCommit["Commit Data Changes"]
        createPR["Create Pull Request to main"]
        triggerTests["Trigger CI Test Workflows"]
    end

    schedule --> checkRef
    manualDispatch --> checkRef
    checkRef --> checkout
    checkout --> cacheSetup
    cacheSetup --> dataUpdate
    dataUpdate --> uploadArtifacts
    uploadArtifacts --> gitCommit
    gitCommit --> createPR
    createPR --> triggerTests

    triggerTests --> buildTest["CI Build Tests"]
    buildTest --> buildPy["Python Build"]
    buildTest --> buildRb["Ruby Build"]
    buildTest --> buildJs["Node Build"]
    buildTest --> buildSite["Jekyll Build"]
```

Sources: [.github/workflows/update.yml:1-107]()

Key components:
- Runs on a daily schedule (8:00 UTC) or manually when triggered
- Determines whether to update an existing auto-update branch or create a new one
- Uses Ruby's Rake tasks to perform data updates
- Creates automated pull requests with updated data
- Triggers test and build workflows to validate changes

## Build Pipelines

The repository uses multiple build pipelines to test and package the data in different formats.

### Quality Check Pipeline

```mermaid
flowchart TD
    subgraph "build-test.yml"
        checkout["Checkout Repository"]
        cacheSetup["Set Up Ruby 3.2.2 & Cache"]
        rakeDefault["Run bundle exec rake"]
        uploadArtifacts["Upload Data Artifacts"]
    end

    checkout --> cacheSetup
    cacheSetup --> rakeDefault
    rakeDefault --> uploadArtifacts
```

Sources: [.github/workflows/build-test.yml:1-47]()

### Language-Specific Build Pipelines

| Pipeline | Languages/Versions | Key Operations | Artifacts |
|----------|-------------------|----------------|-----------|
| Python | 3.10, 3.11, 3.12 | Poetry setup, version update, data conversion, pytest | Python package (.whl, .tar.gz) |
| Ruby | 3.0, 3.1, 3.2 | Bundle install, rake tasks, gem build | Ruby gem (.gem) |
| Node.js | 18, 20 | Yarn install, build, test | Node package (.tgz) |
| Jekyll | Ruby 3.2.2 | Bundle install, jekyll build | Static site files |

Sources: [.github/workflows/build-python.yml:1-65](), [.github/workflows/build-ruby.yml:1-58](), [.github/workflows/build-node.yml:1-61](), [.github/workflows/build-jekyll.yml:1-45]()

## Publication Pipelines

When changes are merged to the main branch, publication workflows are automatically triggered to release packages to their respective registries.

### Package Publication Workflow

```mermaid
flowchart TD
    subgraph "Main Branch Events"
        pushToMain["Push to main branch"]
    end

    subgraph "Package Publications"
        publishPyPI["publish-pypi.yml"]
        publishGem["publish-gem.yml"] 
        publishNpm["publish-npm.yml"]
        publishSite["publish-site.yml"]
    end

    subgraph "Build Dependencies"
        buildPython["build-python.yml"]
        buildRuby["build-ruby.yml"]
        buildNode["build-node.yml"]
    end

    subgraph "Package Registries"
        pypi["PyPI Registry"]
        rubygems["RubyGems Registry"]
        npm["NPM Registry"]
        ghPages["GitHub Pages"]
    end

    pushToMain --> publishPyPI & publishGem & publishNpm & publishSite
    
    publishPyPI --> buildPython
    publishGem --> buildRuby
    publishNpm --> buildNode
    
    buildPython --> |"Download artifacts"| downloadPy["Download Python artifacts"]
    buildRuby --> |"Download artifacts"| downloadRb["Download Ruby artifacts"]
    buildNode --> |"Download artifacts"| downloadNode["Download Node artifacts"]
    
    downloadPy --> |"Publish with PyPI token"| pypi
    downloadRb --> |"Publish with RubyGems token"| rubygems
    downloadNode --> |"Publish with NPM token"| npm
    publishSite --> |"Publish with GitHub token"| ghPages
```

Sources: [.github/workflows/publish-pypi.yml:1-65](), [.github/workflows/publish-gem.yml:1-40](), [.github/workflows/publish-npm.yml:1-49](), [.github/workflows/publish-site.yml:1-36]()

## Artifact Flow Between Workflows

GitHub Actions artifacts are used to pass build outputs between workflows:

```mermaid
flowchart LR
    subgraph "Build Workflows"
        pyBuild["build-python.yml"]
        rubyBuild["build-ruby.yml"]
        nodeBuild["build-node.yml"]
        jekyllBuild["build-jekyll.yml"]
    end

    subgraph "Artifacts"
        pyArtifact["package-python"]
        rubyArtifact["package-gem-{version}"]
        nodeArtifact["package-node-{version}"]
        siteArtifact["data-ci-site"]
    end

    subgraph "Publish Workflows"
        pypiWorkflow["publish-pypi.yml"]
        gemWorkflow["publish-gem.yml"]
        npmWorkflow["publish-npm.yml"]
        siteWorkflow["publish-site.yml"]
    end

    pyBuild --> |"upload-artifact"| pyArtifact
    rubyBuild --> |"upload-artifact"| rubyArtifact
    nodeBuild --> |"upload-artifact"| nodeArtifact
    jekyllBuild --> |"upload-artifact"| siteArtifact

    pyArtifact --> |"download-artifact"| pypiWorkflow
    rubyArtifact --> |"download-artifact"| gemWorkflow
    nodeArtifact --> |"download-artifact"| npmWorkflow
    siteArtifact --> |"download-artifact"| siteWorkflow
```

Sources: [.github/workflows/build-python.yml:64-65](), [.github/workflows/build-ruby.yml:54-58](), [.github/workflows/build-node.yml:57-61](), [.github/workflows/build-jekyll.yml:40-44](), [.github/workflows/publish-pypi.yml:52-56](), [.github/workflows/publish-gem.yml:26-30](), [.github/workflows/publish-npm.yml:39-43]()

## Version Management

Package versions are automatically determined based on Git commit history. Python packages, for example, use the following versioning pattern:

```mermaid
flowchart LR
    gitRepo["Git Repository"]
    countCmd["git rev-list --count main"]
    updateScript["update_version.py"]
    pyprojectFile["pyproject.toml"]
    versionPattern["Version: 1.0.{commit-count}"]
    
    gitRepo --> countCmd
    countCmd --> |"Returns commit count"| updateScript
    updateScript --> |"Modifies"| pyprojectFile
    pyprojectFile --> |"Defines"| versionPattern
```

Sources: [_packages/python/update_version.py:1-17]()

This versioning mechanism ensures that:
1. Each package has a unique version number
2. Version numbers increase monotonically with each commit
3. Package versions can be tied back to specific repository states

## Environment and Secrets Management

Publication workflows utilize GitHub Environments to manage deployment secrets:

| Workflow | Environment | Secrets Used |
|----------|------------|-------------|
| publish-pypi.yml | pypi-push | PYPI_API_TOKEN |
| publish-gem.yml | gem-push | RUBYGEMS_AUTH_TOKEN |
| publish-npm.yml | node-push | npm_token |
| publish-site.yml | gh-pages | GITHUB_TOKEN |

Sources: [.github/workflows/publish-pypi.yml:22](), [.github/workflows/publish-gem.yml:15](), [.github/workflows/publish-npm.yml:18](), [.github/workflows/publish-site.yml:12]()

## Caching Strategy

To optimize workflow execution times, the CI/CD pipelines employ extensive caching:

```mermaid
flowchart TD
    subgraph "Cache Types"
        gemCache["Ruby Gems Cache"]
        bundleCache["Bundle Cache"]
        poetryCache["Poetry venv Cache"]
        nodeCache["Node Modules Cache"]
        yarnCache["Yarn Cache"]
        tmpCache["Temporary Data Cache"]
    end

    subgraph "Cache Keys"
        gemKey["OS + Ruby Version + Gemfile.lock hash"]
        poetryKey["OS + Python Version + poetry.lock hash"]
        nodeKey["OS + Node Version + yarn.lock hash"]
        tmpKey["data-update-cache"]
    end

    gemCache --> gemKey
    bundleCache --> gemKey
    poetryCache --> poetryKey
    nodeCache --> nodeKey
    yarnCache --> nodeKey
    tmpCache --> tmpKey
```

Sources: [.github/workflows/update.yml:41-46](), [.github/workflows/build-python.yml:41-46](), [.github/workflows/build-ruby.yml:31-36](), [.github/workflows/build-node.yml:27-32]()

This caching strategy significantly reduces:
- Dependency installation time
- Build time for repeated runs
- Network traffic for package downloads

---

# Page: Build Processes

# Build Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-node.yml](.github/workflows/build-node.yml)
- [.github/workflows/build-ruby.yml](.github/workflows/build-ruby.yml)
- [_packages/node/.gitignore](_packages/node/.gitignore)
- [_packages/node/package.json](_packages/node/package.json)
- [_packages/node/src/build.ts](_packages/node/src/build.ts)
- [_packages/node/src/main.ts](_packages/node/src/main.ts)
- [_packages/node/yarn.lock](_packages/node/yarn.lock)
- [_packages/python/.gitignore](_packages/python/.gitignore)
- [_packages/python/apple_data/__init__.py](_packages/python/apple_data/__init__.py)
- [_packages/python/build.py](_packages/python/build.py)
- [_packages/python/poetry.lock](_packages/python/poetry.lock)
- [_packages/python/pyproject.toml](_packages/python/pyproject.toml)
- [_packages/python/share/.gitkeep](_packages/python/share/.gitkeep)
- [_packages/python/tests/test_smoke.py](_packages/python/tests/test_smoke.py)
- [_packages/python/update_version.py](_packages/python/update_version.py)

</details>



This page documents the build processes used in the Apple Knowledge repository for transforming raw data into consumable packages for different programming languages. It covers how source YAML data is processed, packaged, and prepared for distribution across Python, Node.js, and Ruby ecosystems.

For information about the CI/CD pipelines that execute these build processes, see [CI/CD Pipelines](#5.1).

## Build Architecture Overview

The Apple Knowledge repository utilizes a multi-language build architecture to make its data accessible across different programming environments. Each language-specific package follows a similar pattern:

1. Source YAML files from the `_data/` directory are processed
2. Data is converted to a consistent format (primarily JSON)
3. Version numbers are updated based on Git repository metrics
4. Package metadata is configured according to language requirements
5. Test suites verify data integrity and API functionality
6. Build artifacts are produced for distribution

**Build Architecture Diagram**

```mermaid
flowchart TD
    subgraph "Source Data"
        yaml["_data/ YAML Files"]
    end

    subgraph "Build Processes"
        py_build["Python Build Process
        build.py"]
        node_build["Node.js Build Process
        build.ts"]
        ruby_build["Ruby Build Process
        Rakefile"]
    end

    subgraph "Intermediate Artifacts"
        py_share["Python share/ 
        JSON Files"]
        node_share["Node.js share/
        JSON Files"]
        ruby_share["Ruby share/
        JSON Files"]
    end

    subgraph "Distribution Packages"
        pypi["Python Package
        apple-data"]
        npm["Node.js Package
        apple-data"]
        rubygem["Ruby Gem
        apple-data"]
    end

    yaml --> py_build
    yaml --> node_build
    yaml --> ruby_build

    py_build --> py_share
    node_build --> node_share
    ruby_build --> ruby_share

    py_share --> pypi
    node_share --> npm
    ruby_share --> rubygem

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [_packages/python/build.py](), [_packages/node/src/build.ts](), [_packages/python/pyproject.toml](), [_packages/node/package.json]()

## Common Build Pattern

All language-specific build processes share a common pattern:

| Step | Description | Implementation |
|------|-------------|----------------|
| **Data Loading** | Read YAML files from `_data/` directory | Each language uses native YAML libraries |
| **Data Transformation** | Convert YAML to JSON | Preserves data structure while making it language-agnostic |
| **Directory Structure Mirroring** | Maintain same structure from `_data/` in `share/` | Ensures consistent data paths |
| **Version Management** | Update version number using Git commit count | Provides automatic versioning |
| **Testing** | Verify data accessibility and integrity | Language-specific test frameworks |
| **Packaging** | Create distributable package | Language-specific package managers |

Sources: [_packages/python/build.py:27-51](), [_packages/node/src/build.ts:47-75]()

## Python Package Build Process

The Python package uses a combination of `build.py` and Poetry for package management and distribution.

**Python Build Process Flow**

```mermaid
flowchart TD
    start["Build Initiation"]
    input_check["Check _data/ Path"]
    output_create["Create share/ Directory"]
    iterate["Iterate Through YAML Files"]
    parse["Parse YAML With Custom Loader"]
    convert["Convert to JSON"]
    save["Save JSON to share/"]
    poetry["Poetry Package Building"]
    end["Build Complete"]
    
    start --> input_check
    input_check --> output_create
    output_create --> iterate
    iterate --> parse
    parse --> convert
    convert --> save
    save --> |"Next File"| iterate
    iterate --> |"All Files Processed"| poetry
    poetry --> end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [_packages/python/build.py:27-51](), [_packages/python/pyproject.toml]()

### Python Package Configuration

The Python package is configured using Poetry, which provides dependency management and packaging:

```
Name: apple-data
Description: Static data from https://docs.hackdiffe.rent
Build Backend: poetry.core.masonry.api
Python Version: ^3.10
Custom Build Script: build.py
```

Notable aspects of the Python build process:

- **Custom YAML Loader**: Handles special YAML tags like `!binary`
- **Automatic share/ Creation**: Creates the output directory if it doesn't exist
- **Error Handling**: Detailed error reporting for problematic files
- **JSON Indentation**: Output JSON is indented for readability

Sources: [_packages/python/pyproject.toml:1-21](), [_packages/python/build.py:9-18]()

### Python Version Management

The Python version management uses Git to determine build numbers:

```mermaid
flowchart LR
    git_cmd["git rev-list --count main"]
    read_toml["Read pyproject.toml"]
    update_ver["Replace version = \"1.0.0\"
                with version = \"1.0.{height}\""] 
    write_toml["Write Updated pyproject.toml"]
    
    git_cmd --> |"Commit Count"| read_toml
    read_toml --> update_ver
    update_ver --> write_toml

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [_packages/python/update_version.py:1-17]()

## Node.js Package Build Process

The Node.js package uses TypeScript for the build process, with a similar overall pattern to the Python version.

**Node.js Build Process Flow**

```mermaid
flowchart TD
    start["Build Initiation"]
    version["updateVersion()"]
    git_height["getBranchHeight()"]
    pkg_update["Update package.json Version"]
    data_paths["Set Input/Output Paths"]
    glob_files["Find YAML Files via glob"]
    process_files["Process Each File"]
    create_dir["Create Output Directories"]
    read_yaml["Read and Parse YAML"]
    write_json["Write JSON File"]
    tsc["TypeScript Compilation"]
    end["Build Complete"]
    
    start --> version
    version --> git_height
    git_height --> pkg_update
    pkg_update --> data_paths
    data_paths --> glob_files
    glob_files --> process_files
    process_files --> create_dir
    create_dir --> read_yaml
    read_yaml --> write_json
    write_json --> |"Next File"| process_files
    process_files --> |"All Files Processed"| tsc
    tsc --> end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [_packages/node/src/build.ts:1-77]()

### Node.js Package Configuration

The Node.js package is configured in `package.json` with the following key properties:

```
Name: apple-data
Description: Static data from https://docs.hackdiffe.rent
Main: ./dist/main.js
Build Script: ts-node ./src/build && tsc
Node Version: >=16
```

Notable aspects of the Node.js build process:

- **TypeScript**: Written in TypeScript for type safety
- **SemVer Handling**: Proper semantic versioning with `semver` package
- **Branch Height**: Git branch height for versioning
- **Directory Creation**: Recursive directory creation for nested paths
- **YAML Parsing**: Uses the `yaml` package for parsing

Sources: [_packages/node/package.json:1-42](), [_packages/node/src/build.ts:14-45]()

## Ruby Package Build Process

While we don't have direct access to the Ruby build scripts, we can infer the process from the GitHub workflow configuration.

**Ruby Build Process Architecture**

```mermaid
flowchart TD
    rake["Default Rake Task"]
    build["Gem Build Process"]
    spec["Rake spec
    Test Execution"]
    gem_build["gem build *.gemspec"]
    gem_package["Ruby Gem Package"]
    
    rake --> spec
    rake --> build
    build --> gem_build
    gem_build --> gem_package

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [.github/workflows/build-ruby.yml:45-52]()

The Ruby build process uses:
- **Rake**: Task automation for build steps
- **Bundler**: Dependency management
- **RSpec**: Testing framework
- **Gem**: Package building

Sources: [.github/workflows/build-ruby.yml:14-58]()

## CI/CD Integration

The build processes are integrated with CI/CD workflows in GitHub Actions for automated testing and deployment.

**CI/CD Build Integration Flow**

```mermaid
flowchart TD
    checkout["Checkout Code"]
    cache["Cache Dependencies"]
    setup["Setup Language Environment"]
    deps["Install Dependencies"]
    build["Run Build Process"]
    test["Run Tests"]
    package["Create Package"]
    artifact["Upload Artifact"]
    
    checkout --> cache
    cache --> setup
    setup --> deps
    deps --> build
    build --> test
    test --> package
    package --> artifact

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Notable CI/CD configurations:

| Language | Runner | Versions Tested | Cache Strategy |
|----------|--------|------------------|---------------|
| Ruby | ubuntu-latest | 3.0, 3.1, 3.2 | Gems and bundle |
| Node.js | ubuntu-latest | 18, 20 | node_modules via yarn.lock |
| Python | (inferred) | 3.10+ | pip dependencies |

Sources: [.github/workflows/build-ruby.yml:14-58](), [.github/workflows/build-node.yml:14-61]()

## Package APIs

Each language package provides a simple API for accessing the converted data.

**Python API Usage:**

```python
import apple_data

# Load data from a file (extension is optional)
data = apple_data.get_data('cores')

# Get URL to data files
url = apple_data.get_url('cores')  # Returns URL to JSON
url = apple_data.get_url('cores', 'yaml')  # Returns URL to YAML
```

Sources: [_packages/python/apple_data/__init__.py:1-29](), [_packages/python/tests/test_smoke.py:1-15]()

**Node.js API Usage:**

```javascript
import { getData } from 'apple-data';

// Async function to load data
const data = await getData('cores');
```

Sources: [_packages/node/src/main.ts:1-17]()

## Cross-Language System Integration

The build processes create a consistent data ecosystem across programming languages:

```mermaid
graph TD
    subgraph "Data Source"
        yaml["_data/*.yaml (YAML Files)"]
    end
    
    subgraph "Build Tools"
        py_build["build.py
        (Python)"]
        node_build["build.ts
        (TypeScript)"]
        ruby_rake["Rakefile
        (Ruby)"]
    end
    
    subgraph "Language Packages"
        py["get_data() API
        (Python)"]
        node["getData() API
        (Node.js)"]
        ruby["Ruby API"]
    end
    
    subgraph "End Users"
        py_app["Python Applications"]
        node_app["Node.js Applications"]
        ruby_app["Ruby Applications"]
    end
    
    yaml --> py_build & node_build & ruby_rake
    py_build --> py
    node_build --> node
    ruby_rake --> ruby
    
    py --> py_app
    node --> node_app
    ruby --> ruby_app
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [_packages/python/apple_data/__init__.py:1-29](), [_packages/node/src/main.ts:1-17](), [_packages/python/build.py:27-51](), [_packages/node/src/build.ts:47-75]()

## Summary

The build processes in the Apple Knowledge repository enable a consistent data interface across multiple programming languages. By converting YAML data to JSON and providing language-specific APIs, the system ensures that developers can access the data in their preferred environment while maintaining consistency across platforms.

The automated versioning based on Git commit counts ensures that version numbers are maintained consistently and automatically, reducing manual management overhead and potential for error.

Sources: [_packages/python/build.py](), [_packages/node/src/build.ts](), [_packages/python/update_version.py](), [.github/workflows/build-ruby.yml](), [.github/workflows/build-node.yml]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [CREDITS.md](CREDITS.md)
- [README.md](README.md)
- [_data/credits.yaml](_data/credits.yaml)
- [_data/ipsw.yaml](_data/ipsw.yaml)
- [_data/mobile_assets.yaml](_data/mobile_assets.yaml)
- [_data/tipw_sync.yaml](_data/tipw_sync.yaml)
- [_packages/node/node.iml](_packages/node/node.iml)
- [_packages/python/python.iml](_packages/python/python.iml)

</details>



This document outlines the guidelines for contributing to the Apple Knowledge repository. It covers the submission process, legal considerations, development environment setup, and formatting requirements to ensure a smooth contribution experience.

## Legal Considerations

The Apple Knowledge repository aims to be a long-lasting resource for jailbreakers and hobbyists. To ensure this longevity, there are important legal boundaries to observe:

```mermaid
flowchart LR
    A["Contribution Sources"] --> B{"Legally Acceptable?"}
    B -->|Yes| C["Pull Request"]
    B -->|No| D["Not Acceptable"]
    
    subgraph "Acceptable Sources"
        E["Open Source Apple Code"]
        F["Reverse Engineering"]
        G["Public Documentation"]
        H["The iPhone Wiki"]
    end
    
    subgraph "Unacceptable Sources"
        I["AppleInternal"]
        J["DMCA Protected Content"]
        K["Confidential Materials"]
    end
```

- Pull requests based on `AppleInternal` or other copyrighted works protected by DMCA will **not** be accepted
- If you're uncertain about the legal status of your contribution, tag the PR with `license help` and ask for assistance in the Discord server
- Violation of the DMCA or Copyright law is the responsibility of the submitter

Sources: [README.md:21-28]()

## Repository Structure

Understanding the repository structure helps in making effective contributions:

```mermaid
graph TD
    subgraph "Main Repository"
        A["README.md<br>Entry Point"]
        B["_data/<br>YAML Data Files"]
        C["docs/<br>Documentation"]
        D["_packages/<br>Language Packages"]
    end
    
    subgraph "Package Outputs"
        E["Python Package"]
        F["Ruby Gem"]
        G["Node.js Package"]
        H["Jekyll Documentation Site"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
```

- `_data/`: Contains YAML files that are the primary source of truth
- `docs/`: Documentation files explaining various Apple systems
- `_packages/`: Code for Python, Ruby, and Node.js packages

Sources: [README.md:32-37](), [.gitignore:10-12]()

## Contribution Workflow

The following diagram illustrates the process for contributing to the repository:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Local Tests"]
    E --> F["Commit and Push"]
    F --> G["Create Pull Request"]
    G --> H["GitHub Actions<br>CI/CD Runs"]
    H --> I["Review Process"]
    I --> J{"Approved?"}
    J -->|"Yes"| K["Merge into Main"]
    J -->|"No"| L["Address Feedback"]
    L --> F
    
    subgraph "CI/CD Checks"
        M["Linting"]
        N["Format Validation"]
        O["Build Tests"]
    end
    
    H --- M
    H --- N
    H --- O
```

1. **Fork the repository** to your own GitHub account
2. **Clone your fork** to your local machine
3. **Create a branch** for your contribution
4. **Make changes** to the repository (data, documentation, or code)
5. **Test your changes** locally before committing
6. **Create a pull request** from your fork to the main repository
7. **Address any feedback** from maintainers during the review process

Sources: [README.md:17-28]()

## Setting Up Development Environment

To ensure consistent quality and formatting, the repository uses several tools that need to be installed before contributing:

```mermaid
flowchart LR
    A["Setup Tools"] --> B["Local Development"]
    B --> C["Contribution Ready"]
    
    subgraph "Required Tools"
        D["brew<br>(Package Manager)"]
        E["hunspell<br>(Spell Checking)"]
        F["overcommit<br>(Git Hooks)"]
        G["bundler<br>(Ruby Dependencies)"]
    end
    
    D --> B
    E --> B
    F --> B
    G --> B
```

Set up your development environment with these commands:

```bash
brew install hunspell
gem install overcommit bundler
bundle install
overcommit --install
```

This installs dependencies and configures git hooks that will validate your changes before committing.

Sources: [README.md:467-475]()

## Data Format Requirements

The repository primarily consists of YAML files in the `_data` directory that follow a specific structure:

```yaml
---
metadata:
  description: Brief description of the data file
  credits:
    - contributor1
    - contributor2
  collections:
    - related_collection
data_key:
  key1:
    attribute1: value1
    attribute2: value2
  key2:
    attribute1: value3
    attribute2: value4
```

Key requirements for data files:

- All YAML files must start with a `metadata` section containing at least a description
- Use proper YAML indentation (2 spaces per level)
- Include credits for data sources where applicable
- For large datasets, consider breaking them into multiple files with logical organization

Sources: [_data/mobile_assets.yaml:1-7](), [_data/ipsw.yaml:1-9](), [_data/tipw_sync.yaml:1-7]()

## Continuous Integration and Deployment

The repository uses GitHub Actions for CI/CD to automate building, testing, and deploying changes:

```mermaid
flowchart TD
    A["Pull Request"] --> B["GitHub Actions"]
    B --> C["Build Process"]
    C --> D{"Tests Pass?"}
    D -->|"Yes"| E["Merge to Main"]
    D -->|"No"| F["Fix Issues"]
    F --> A
    E --> G["Automated Deployment"]
    
    subgraph "Package Distribution"
        H["Python Package (PyPI)"]
        I["Ruby Gem (RubyGems)"]
        J["Node.js Package (NPM)"]
        K["Documentation (GitHub Pages)"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
```

- All pull requests trigger automated builds and tests
- When merged to main, packages are automatically built and published
- Documentation is automatically updated based on the data files

Sources: [README.md:464-465]()

## Community and Communication

- **Discord**: Join the [Discord server](https://discord.gg/NAxRYvysuc) for communication
- **Linking Accounts**: Follow the instructions at [LINKING](https://hackdiffe.rent/LINKING) to connect your Discord and GitHub accounts
- **Questions about contributions**: Use the `#apple-knowledge` channel on Discord

Sources: [README.md:5](), [README.md:19](), [README.md:445-446]()

## Licensing

The repository's content is dual-licensed:

- Code and data are licensed under the MIT license
- Documentation is licensed under CC-BY-SA 4.0

Your contributions will be subject to these licenses when merged.

Sources: [README.md:488-501]()