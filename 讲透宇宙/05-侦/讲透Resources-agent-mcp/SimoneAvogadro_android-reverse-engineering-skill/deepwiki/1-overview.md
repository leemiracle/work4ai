<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the **android-reverse-engineering-skill** system, a Claude Code plugin designed for decompiling and analyzing Android applications. It introduces the system's purpose, capabilities, architecture, and key components.

For detailed architecture information, see [System Architecture](#1.1). For immediate hands-on usage, see [Quick Start Guide](#1.2). For Claude Code integration specifics, see [Claude Code Plugin Integration](#2). For workflow details, see [Five-Phase Workflow](#4).

## System Description

The android-reverse-engineering-skill is a Claude Code plugin that enables automated reverse engineering of Android applications. The system accepts compiled Android artifacts (APK, XAPK, JAR, AAR files) as input and produces decompiled Java source code, API documentation, and architectural analysis as output.

The plugin operates through three distinct user interfaces:
- **Slash command**: `/decompile` command for direct invocation
- **Natural language**: Conversational prompts that trigger the skill
- **Manual scripts**: Direct bash script execution for advanced control

The core workflow is defined in `SKILL.md` and implemented through four bash scripts in the `scripts/` directory. The system orchestrates external reverse engineering tools (jadx, Fernflower) and provides automated API extraction capabilities.

**Sources:** [README.md:1-11]()

## Core Capabilities

The system provides five primary capabilities, each corresponding to a phase in the workflow:

| Capability | Description | Key Tools | Output Artifacts |
|------------|-------------|-----------|------------------|
| **Dependency Management** | Verifies and installs required tools (Java, jadx) and optional tools (Fernflower, dex2jar) | `check-deps.sh`, `install-dep.sh` | Environment validation report |
| **Decompilation** | Converts Android bytecode to Java source using jadx or Fernflower, with comparison mode | `decompile.sh`, jadx, Fernflower/Vineflower, dex2jar | Java source files, resources, deobfuscation maps |
| **Structure Analysis** | Parses AndroidManifest.xml, surveys package hierarchy, identifies architecture patterns | Manual analysis with AI assistance | Architecture summary report |
| **Call Flow Tracing** | Traces execution paths from UI components through ViewModels to network layer | Manual analysis with AI assistance | Call flow maps, execution paths |
| **API Extraction** | Discovers HTTP endpoints, authentication patterns, and network configurations | `find-api-calls.sh`, grep patterns | API documentation, endpoint lists |

**Sources:** [README.md:5-11](), [README.md:101-129]()

## Plugin Architecture and File Structure

The following diagram maps the system's logical components to their physical file locations in the repository:

```mermaid
graph TB
    subgraph "Root Directory"
        MarketplaceRoot[".claude-plugin/marketplace.json<br/>Top-level marketplace registration"]
    end
    
    subgraph "Plugin Directory: plugins/android-reverse-engineering/"
        PluginManifest[".claude-plugin/plugin.json<br/>Plugin capabilities definition"]
        
        subgraph "Skills: skills/android-reverse-engineering/"
            SkillWorkflow["SKILL.md<br/>5-phase workflow orchestrator"]
            
            subgraph "References: references/"
                SetupGuide["setup-guide.md"]
                JadxUsage["jadx-usage.md"]
                FernUsage["fernflower-usage.md"]
                APIPatterns["api-extraction-patterns.md"]
                CallFlowDoc["call-flow-analysis.md"]
            end
            
            subgraph "Scripts: scripts/"
                CheckDeps["check-deps.sh<br/>Dependency verification"]
                InstallDep["install-dep.sh<br/>Tool installation"]
                DecompileScript["decompile.sh<br/>Decompilation execution"]
                FindAPI["find-api-calls.sh<br/>API pattern search"]
            end
        end
        
        subgraph "Commands: commands/"
            DecompileCmd["decompile.md<br/>/decompile command definition"]
        end
    end
    
    MarketplaceRoot --> PluginManifest
    PluginManifest --> DecompileCmd
    PluginManifest --> SkillWorkflow
    
    DecompileCmd --> SkillWorkflow
    
    SkillWorkflow --> CheckDeps
    SkillWorkflow --> DecompileScript
    SkillWorkflow --> FindAPI
    
    SetupGuide -.-> InstallDep
    JadxUsage -.-> DecompileScript
    FernUsage -.-> DecompileScript
    APIPatterns -.-> FindAPI
    CallFlowDoc -.-> SkillWorkflow
```

**File Structure Mapping:**

The repository follows Claude Code plugin conventions with a two-level registration system:

1. **Top-level marketplace catalog**: `.claude-plugin/marketplace.json` registers the skill for discovery
2. **Plugin manifest**: `plugins/android-reverse-engineering/.claude-plugin/plugin.json` defines exposed commands and skills
3. **Skill implementation**: `plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md` contains the workflow logic
4. **Executable scripts**: `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/*.sh` implement core functionality
5. **Reference documentation**: `plugins/android-reverse-engineering/skills/android-reverse-engineering/references/*.md` provides technical guidance
6. **Command interface**: `plugins/android-reverse-engineering/commands/decompile.md` defines the user-facing slash command

**Sources:** [README.md:101-129]()

## Claude Code Integration Model

The system integrates with Claude Code through a marketplace-based plugin architecture:

```mermaid
graph LR
    subgraph "Discovery Phase"
        User["User"]
        Marketplace["Claude Code Marketplace"]
        MarketplaceJSON["marketplace.json<br/>name: android-reverse-engineering-skill<br/>keywords: android, reverse-engineering,<br/>apk, jadx, decompile"]
    end
    
    subgraph "Installation Phase"
        PluginJSON["plugin.json<br/>id: android-reverse-engineering<br/>commands: [decompile]<br/>skills: [android-reverse-engineering]"]
        Runtime["Claude Code Runtime"]
    end
    
    subgraph "Execution Phase"
        SlashInterface["/decompile command"]
        NLPInterface["Natural language<br/>'Decompile this APK'"]
        SkillMD["SKILL.md<br/>Phase 1-5 orchestration"]
        Scripts["Shell scripts:<br/>check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
    end
    
    User --> Marketplace
    Marketplace --> MarketplaceJSON
    MarketplaceJSON --> PluginJSON
    PluginJSON --> Runtime
    
    Runtime --> SlashInterface
    Runtime --> NLPInterface
    
    SlashInterface --> SkillMD
    NLPInterface --> SkillMD
    SkillMD --> Scripts
```

**Integration Flow:**

1. **Discovery**: Users find the skill via Claude Code Marketplace, which indexes `marketplace.json` keywords
2. **Installation**: Claude Code fetches and loads `plugin.json`, registering the `/decompile` command and skill
3. **Invocation**: Users trigger execution via slash command or natural language
4. **Execution**: `SKILL.md` orchestrates the five-phase workflow, delegating to bash scripts
5. **Output**: Results are returned to Claude Code for display and further analysis

**Sources:** [README.md:26-49](), [README.md:51-69]()

## Five-Phase Workflow Overview

The system implements a sequential five-phase workflow defined in `SKILL.md`:

```mermaid
graph TD
    Input["Input: APK/XAPK/JAR/AAR file"]
    
    Phase1["Phase 1: Dependency Check<br/>Script: check-deps.sh, install-dep.sh<br/>Verifies: Java, jadx, fernflower, dex2jar"]
    
    Phase2["Phase 2: Decompilation<br/>Script: decompile.sh<br/>Engines: jadx OR fernflower OR both<br/>Handles: XAPK extraction, dex2jar conversion"]
    
    Phase3["Phase 3: Structure Analysis<br/>Manual: AndroidManifest.xml parsing<br/>Identifies: Components, packages, architecture"]
    
    Phase4["Phase 4: Call Flow Tracing<br/>Manual: Entry point → ViewModel → Repository<br/>Follows: Lifecycle methods, DI patterns"]
    
    Phase5["Phase 5: API Extraction<br/>Script: find-api-calls.sh<br/>Patterns: Retrofit, OkHttp, Volley, URLs"]
    
    Output1["Output: Java source files<br/>Location: output/sources/"]
    Output2["Output: Architecture summary"]
    Output3["Output: Call flow map"]
    Output4["Output: API documentation"]
    
    Input --> Phase1
    Phase1 -->|Dependencies satisfied| Phase2
    Phase2 --> Output1
    Phase2 --> Phase3
    Phase3 --> Output2
    Phase3 --> Phase4
    Phase4 --> Output3
    Phase4 --> Phase5
    Phase5 --> Output4
```

**Phase Characteristics:**

| Phase | Automation Level | Primary Script | Primary Tool | Can Fail? |
|-------|------------------|----------------|--------------|-----------|
| Phase 1 | Fully automated | `check-deps.sh` | System package managers | Yes (missing required deps) |
| Phase 2 | Fully automated | `decompile.sh` | jadx, Fernflower, dex2jar | Yes (decompilation errors) |
| Phase 3 | AI-assisted manual | N/A | Claude AI analysis | No (best effort) |
| Phase 4 | AI-assisted manual | N/A | Claude AI analysis | No (best effort) |
| Phase 5 | Fully automated | `find-api-calls.sh` | grep patterns | No (empty results possible) |

Phases 1-2 and 5 are automated via bash scripts. Phases 3-4 rely on Claude AI's code analysis capabilities for manual examination of the decompiled source.

**Sources:** [README.md:51-99](), [README.md:101-129]()

## Input Format Support

The system accepts multiple Android and Java archive formats, with different processing paths:

```mermaid
graph LR
    subgraph "Supported Inputs"
        APK["APK files<br/>Android packages"]
        XAPK["XAPK files<br/>Bundle archives"]
        JAR["JAR files<br/>Java archives"]
        AAR["AAR files<br/>Android libraries"]
        DEX["DEX files<br/>Dalvik bytecode"]
    end
    
    subgraph "Processing Paths"
        DirectJADX["Direct to jadx<br/>APK, JAR, AAR supported natively"]
        XAPKExtract["XAPK extraction<br/>unzip → multiple APKs"]
        Dex2JarConv["dex2jar conversion<br/>DEX/APK/AAR → JAR"]
        FernflowerProc["Fernflower processing<br/>Requires JAR input"]
    end
    
    subgraph "Output"
        JavaSource["Java source files<br/>output/sources/"]
        Resources["Android resources<br/>output/resources/<br/>Only from jadx"]
    end
    
    APK --> DirectJADX
    JAR --> DirectJADX
    AAR --> DirectJADX
    
    XAPK --> XAPKExtract
    XAPKExtract --> DirectJADX
    
    APK --> Dex2JarConv
    AAR --> Dex2JarConv
    DEX --> Dex2JarConv
    JAR --> FernflowerProc
    Dex2JarConv --> FernflowerProc
    
    DirectJADX --> JavaSource
    DirectJADX --> Resources
    FernflowerProc --> JavaSource
```

**Format Processing Details:**

- **APK**: jadx processes directly; Fernflower requires dex2jar conversion to JAR first
- **XAPK**: Automatically extracted (unzip) to reveal constituent APK files, then processed individually
- **JAR**: Both jadx and Fernflower process natively
- **AAR**: jadx processes directly; Fernflower requires dex2jar conversion
- **DEX**: Requires dex2jar conversion for both engines

**Sources:** [README.md:7](), [README.md:84-99]()

## Technology Stack and External Dependencies

The system orchestrates several external reverse engineering tools:

| Tool | Purpose | Type | Required | Installation Method |
|------|---------|------|----------|-------------------|
| **Java JDK 17+** | Runtime for all Java-based tools | JVM | Yes | System package manager (apt, brew, dnf, pacman) |
| **jadx** | Primary APK/JAR decompiler | CLI tool | Yes | Homebrew, apt, or GitHub releases |
| **Fernflower** | Alternative JAR decompiler (JetBrains) | JAR library | No | GitHub releases |
| **Vineflower** | Fernflower community fork with improvements | JAR library | No | GitHub releases |
| **dex2jar** | DEX to JAR converter | CLI tool | No | GitHub releases |
| **apktool** | Android resource decoder | CLI tool | No | System package manager |
| **adb** | Android Debug Bridge for device pulling | CLI tool | No | Android SDK / system package manager |

**Tool Integration Points:**

- `check-deps.sh` verifies tool availability using `command -v` checks
- `install-dep.sh` provides cross-platform installation using detected package managers
- `decompile.sh` invokes jadx/Fernflower with appropriate CLI flags
- All tools output to `~/.local/bin` or system paths for consistent PATH resolution

**Sources:** [README.md:13-22](), [README.md:133-137]()

## Output Artifacts and Directory Structure

The system produces structured output in the working directory:

| Artifact | Location | Generated By | Format | Purpose |
|----------|----------|--------------|--------|---------|
| **Decompiled sources** | `output/sources/` | jadx or Fernflower | `.java` files | Main reverse engineering output |
| **Decoded resources** | `output/resources/` | jadx only | XML, PNG, etc. | Android manifest, layouts, drawables |
| **jadx comparison output** | `output/jadx/sources/` | jadx (comparison mode) | `.java` files | Side-by-side engine comparison |
| **Fernflower comparison output** | `output/fernflower/sources/` | Fernflower (comparison mode) | `.java` files | Side-by-side engine comparison |
| **Deobfuscation map** | `output/deobf-mapping.txt` | jadx with `--deobf` | Text mappings | Rename rules for obfuscated identifiers |
| **Converted JAR** | `output/app-dex2jar.jar` | dex2jar | JAR archive | Intermediate for Fernflower |
| **API documentation** | Console/file | `find-api-calls.sh` | Grep results | Discovered endpoints and patterns |

**Directory Structure After Execution:**

```
output/
├── sources/               # Primary decompiled output (single engine mode)
│   ├── com/
│   │   └── example/
│   │       └── app/
│   └── AndroidManifest.xml
├── resources/             # Decoded resources (jadx only)
│   ├── res/
│   └── AndroidManifest.xml
├── jadx/                  # Comparison mode: jadx output
│   └── sources/
├── fernflower/            # Comparison mode: fernflower output
│   └── sources/
├── deobf-mapping.txt      # Deobfuscation mappings (if --deobf used)
└── app-dex2jar.jar        # Intermediate conversion (if Fernflower used on APK)
```

**Sources:** [README.md:84-99]()

## Usage Patterns

The system supports three invocation patterns, each suited to different user expertise levels:

**Slash Command (Recommended for Most Users):**
```
/decompile path/to/app.apk
```
Triggers full workflow with interactive prompts and AI assistance.

**Natural Language (Conversational Interface):**
```
"Decompile this APK"
"Extract API endpoints from this app"
"Follow the call flow from LoginActivity"
```
Activates skill through conversational prompts, ideal for exploratory analysis.

**Manual Script Execution (Advanced Users):**
```bash
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh app.apk
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh output/sources/ --retrofit
```
Direct script invocation with full control over options and flags.

**Sources:** [README.md:51-99]()

## System Requirements and Limitations

**Operating System Support:**
- Linux (apt, dnf, pacman package managers)
- macOS (Homebrew package manager)
- Windows (manual installation required; scripts use bash)

**Hardware Requirements:**
- Minimum 2GB RAM for small apps
- 4GB+ RAM recommended for large apps
- Disk space proportional to APK size (typically 3-5x expansion)

**Known Limitations:**
- Heavily obfuscated code (ProGuard/R8) may produce unreadable output
- Native libraries (.so files) are not decompiled
- APK signature verification is not performed
- Runtime behavior cannot be fully reconstructed from static analysis
- Some code constructs may not decompile correctly (requires manual review)

**Sources:** [README.md:13-22](), [README.md:139-150]()

## Legal and Ethical Considerations

The tool is provided for lawful purposes only. Users must ensure compliance with applicable laws and regulations. Authorized use cases include:

- Security research and authorized penetration testing
- Interoperability analysis (EU Directive 2009/24/EC, US DMCA §1201(f))
- Malware analysis and incident response
- Educational use and CTF competitions

Unauthorized reverse engineering may violate intellectual property laws and computer fraud statutes. Users are solely responsible for their use of this tool.

**Sources:** [README.md:139-150](), [README.md:152-154]()

---

