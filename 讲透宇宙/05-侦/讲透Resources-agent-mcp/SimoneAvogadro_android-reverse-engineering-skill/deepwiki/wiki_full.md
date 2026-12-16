# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)

</details>



## Purpose and Scope

This document describes the overall architecture of the android-reverse-engineering-skill, including how it integrates with Claude Code, the internal component organization, and the execution flow through its five-phase workflow. It covers the plugin registration mechanism, the orchestration layer, automation scripts, and external tool dependencies.

For specific details on:
- Installing and configuring the system, see [Quick Start Guide](#1.2)
- Plugin manifest formats, see [Plugin Manifest and Structure](#2.2)
- Individual workflow phases, see [Five-Phase Workflow](#4)
- Implementation details of scripts, see [Implementation Scripts](#5)

---

## Architectural Overview

The system implements a layered architecture where user interactions flow through Claude Code integration, are orchestrated by SKILL.md, delegated to shell scripts, and ultimately executed by external decompilation tools.

### Complete System Layers

```mermaid
graph TB
    subgraph "User Interface Layer"
        SlashCmd["/decompile command<br/>commands/decompile.md"]
        NLInterface["Natural Language Interface<br/>SKILL.md trigger phrases"]
        DirectCLI["Direct Script Execution<br/>bash scripts/*.sh"]
    end
    
    subgraph "Plugin Integration Layer"
        MarketplaceJSON[".claude-plugin/marketplace.json<br/>Skill Discovery Metadata"]
        PluginJSON["plugins/android-reverse-engineering/.claude-plugin/plugin.json<br/>Plugin Capabilities Definition"]
    end
    
    subgraph "Orchestration Layer"
        SKILLMD["SKILL.md<br/>Five-Phase Workflow Orchestrator"]
        Phase1["Phase 1: check-deps.sh"]
        Phase2["Phase 2: decompile.sh"]
        Phase3["Phase 3: Manual Structure Analysis"]
        Phase4["Phase 4: Manual Call Flow Tracing"]
        Phase5["Phase 5: find-api-calls.sh"]
    end
    
    subgraph "Automation Layer"
        CheckDeps["scripts/check-deps.sh<br/>Dependency Verification"]
        InstallDep["scripts/install-dep.sh<br/>Automated Installation"]
        Decompile["scripts/decompile.sh<br/>Decompilation Engine Wrapper"]
        FindAPI["scripts/find-api-calls.sh<br/>API Pattern Matcher"]
    end
    
    subgraph "Reference Documentation Layer"
        SetupGuide["references/setup-guide.md"]
        JadxUsage["references/jadx-usage.md"]
        FernUsage["references/fernflower-usage.md"]
        APIPatterns["references/api-extraction-patterns.md"]
        CallFlow["references/call-flow-analysis.md"]
    end
    
    subgraph "External Tool Layer"
        JavaJDK["Java JDK 17+<br/>Runtime Environment"]
        JADX["jadx CLI<br/>Primary Decompiler"]
        Fernflower["fernflower/vineflower<br/>JAR Decompiler"]
        Dex2Jar["dex2jar<br/>DEX to JAR Converter"]
        Apktool["apktool<br/>Resource Decoder"]
    end
    
    SlashCmd --> SKILLMD
    NLInterface --> SKILLMD
    DirectCLI --> CheckDeps
    DirectCLI --> Decompile
    DirectCLI --> FindAPI
    
    MarketplaceJSON --> PluginJSON
    PluginJSON --> SlashCmd
    PluginJSON --> SKILLMD
    
    SKILLMD --> Phase1
    SKILLMD --> Phase2
    SKILLMD --> Phase3
    SKILLMD --> Phase4
    SKILLMD --> Phase5
    
    Phase1 --> CheckDeps
    Phase1 --> InstallDep
    Phase2 --> Decompile
    Phase5 --> FindAPI
    
    Phase3 -.-> CallFlow
    Phase4 -.-> CallFlow
    Phase5 -.-> APIPatterns
    
    CheckDeps --> JavaJDK
    CheckDeps --> JADX
    CheckDeps --> Fernflower
    CheckDeps --> Dex2Jar
    
    InstallDep --> JavaJDK
    InstallDep --> JADX
    InstallDep --> Fernflower
    InstallDep --> Dex2Jar
    InstallDep --> Apktool
    
    Decompile --> JADX
    Decompile --> Fernflower
    Decompile --> Dex2Jar
    
    SetupGuide -.-> InstallDep
    JadxUsage -.-> JADX
    FernUsage -.-> Fernflower
```

**Sources:** [README.md:1-155](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:1-193]()

---

## Plugin Registration and Integration

The system integrates with Claude Code through a two-level registration mechanism: marketplace discovery and plugin capability definition.

### Registration Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Marketplace Catalog | `.claude-plugin/marketplace.json` | Enables discovery in Claude Code marketplace |
| Plugin Manifest | `plugins/android-reverse-engineering/.claude-plugin/plugin.json` | Defines exposed commands and skills |
| Command Definition | `plugins/android-reverse-engineering/commands/decompile.md` | Specifies `/decompile` slash command interface |
| Skill Definition | `plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md` | Implements workflow orchestration logic |

### Registration Flow

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode["Claude Code Runtime"]
    participant Marketplace["Marketplace Registry"]
    participant Repo["GitHub Repository"]
    
    User->>ClaudeCode: "/plugin marketplace add SimoneAvogadro/android-reverse-engineering-skill"
    ClaudeCode->>Repo: "Fetch .claude-plugin/marketplace.json"
    Repo-->>ClaudeCode: "marketplace.json content"
    ClaudeCode->>Marketplace: "Register skill metadata"
    Marketplace->>Marketplace: "Index keywords: android, reverse-engineering,<br/>apk, jadx, decompile, api-extraction"
    
    User->>ClaudeCode: "/plugin install android-reverse-engineering@android-reverse-engineering-skill"
    ClaudeCode->>Repo: "Fetch plugins/android-reverse-engineering/.claude-plugin/plugin.json"
    Repo-->>ClaudeCode: "plugin.json content"
    ClaudeCode->>ClaudeCode: "Register /decompile command"
    ClaudeCode->>ClaudeCode: "Load SKILL.md workflow"
    ClaudeCode->>ClaudeCode: "Set CLAUDE_PLUGIN_ROOT environment variable"
    
    User->>ClaudeCode: "/decompile app.apk"
    ClaudeCode->>ClaudeCode: "Execute SKILL.md workflow"
```

**Sources:** [README.md:26-49](), [.claude-plugin/marketplace.json]() (referenced in diagrams), [plugins/android-reverse-engineering/.claude-plugin/plugin.json]() (referenced in diagrams)

---

## Five-Phase Workflow Orchestration

The core workflow is defined in `SKILL.md`, which implements a sequential five-phase execution model. Each phase has specific entry conditions, actions, and outputs.

### SKILL.md Workflow Structure

```mermaid
stateDiagram-v2
    [*] --> VerifyDependencies: "User invokes /decompile"
    
    state "Phase 1: Verify Dependencies" as VerifyDependencies {
        [*] --> ExecuteCheckDeps
        ExecuteCheckDeps --> ParseOutput: "check-deps.sh exit code"
        ParseOutput --> RequiredMissing: "exit code 1"
        ParseOutput --> OptionalMissing: "INSTALL_OPTIONAL found"
        ParseOutput --> AllOK: "exit code 0"
        
        RequiredMissing --> ExecuteInstallDep: "install-dep.sh <dep>"
        ExecuteInstallDep --> ExecuteCheckDeps: "Re-verify"
        
        OptionalMissing --> PromptUser: "Ask user to install"
        PromptUser --> ExecuteInstallDep: "User accepts"
        PromptUser --> AllOK: "User declines"
        
        AllOK --> [*]
    }
    
    state "Phase 2: Decompilation" as Decompilation {
        [*] --> SelectEngine
        SelectEngine --> ExecuteDecompile: "decompile.sh with engine flag"
        ExecuteDecompile --> [*]: "Output in <filename>-decompiled/"
    }
    
    state "Phase 3: Structure Analysis" as StructureAnalysis {
        [*] --> ReadManifest: "Parse AndroidManifest.xml"
        ReadManifest --> SurveyPackages: "Explore sources/ directory"
        SurveyPackages --> IdentifyPattern: "Detect MVP/MVVM/Clean"
        IdentifyPattern --> [*]: "Architecture summary"
    }
    
    state "Phase 4: Call Flow Tracing" as CallFlowTracing {
        [*] --> FindEntryPoints: "Identify main Activity/Application"
        FindEntryPoints --> TraceInit: "Follow onCreate chains"
        TraceInit --> TraceUserActions: "Activity -> ViewModel -> Repository"
        TraceUserActions --> [*]: "Call flow map"
    }
    
    state "Phase 5: API Extraction" as APIExtraction {
        [*] --> ExecuteFindAPI: "find-api-calls.sh"
        ExecuteFindAPI --> ParseResults: "Grep pattern matches"
        ParseResults --> DocumentEndpoints: "Format API documentation"
        DocumentEndpoints --> [*]: "API docs"
    }
    
    VerifyDependencies --> Decompilation: "Dependencies satisfied"
    VerifyDependencies --> [*]: "Required deps failed to install"
    Decompilation --> StructureAnalysis: "Decompilation complete"
    StructureAnalysis --> CallFlowTracing: "Structure analyzed"
    CallFlowTracing --> APIExtraction: "Call flows traced"
    APIExtraction --> [*]: "Workflow complete"
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-176]()

### Phase Implementation Mapping

| Phase | SKILL.md Section | Primary Script | Additional Resources |
|-------|------------------|----------------|---------------------|
| Phase 1 | Lines 22-49 | `scripts/check-deps.sh`<br/>`scripts/install-dep.sh` | `references/setup-guide.md` |
| Phase 2 | Lines 51-83 | `scripts/decompile.sh` | `references/jadx-usage.md`<br/>`references/fernflower-usage.md` |
| Phase 3 | Lines 85-107 | Manual analysis | AndroidManifest.xml parser |
| Phase 4 | Lines 109-128 | Manual tracing | `references/call-flow-analysis.md` |
| Phase 5 | Lines 130-176 | `scripts/find-api-calls.sh` | `references/api-extraction-patterns.md` |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-193]()

---

## Automation Scripts Architecture

Four shell scripts implement the automated portions of the workflow. Each script follows a standard design: parse arguments, perform actions, output machine-readable results to stdout, errors to stderr, and return specific exit codes.

### Script Dependency Graph

```mermaid
graph TB
    subgraph "Entry Points"
        SKILLMD["SKILL.md<br/>Workflow Orchestrator"]
        UserCLI["Direct bash execution"]
    end
    
    subgraph "scripts/ Directory"
        CheckDeps["check-deps.sh<br/>Lines: Dependency verification logic<br/>Output: INSTALL_REQUIRED / INSTALL_OPTIONAL<br/>Exit: 0=OK, 1=missing required"]
        
        InstallDep["install-dep.sh<br/>Lines: OS detection, package manager selection<br/>Output: Installation commands executed<br/>Exit: 0=installed, 2=needs sudo"]
        
        Decompile["decompile.sh<br/>Lines: Engine selection, XAPK handling<br/>Output: Decompiled sources in output dir<br/>Exit: 0=success, 1=error"]
        
        FindAPI["find-api-calls.sh<br/>Lines: Grep pattern execution<br/>Output: Matched API patterns<br/>Exit: 0=found, 1=none"]
    end
    
    subgraph "External Commands"
        JavaCmd["java -version"]
        JadxCmd["jadx --version"]
        FernCmd["java -jar fernflower.jar / vineflower"]
        Dex2JarCmd["d2j-dex2jar --version"]
        
        JadxExec["jadx -d output/ input.apk"]
        FernExec["java -jar vineflower.jar input.jar output/"]
        Dex2JarExec["d2j-dex2jar input.apk -o output.jar"]
        
        GrepCmd["grep -r patterns"]
    end
    
    SKILLMD --> CheckDeps
    CheckDeps -->|"exit 1"| InstallDep
    InstallDep -->|"re-verify"| CheckDeps
    
    SKILLMD --> Decompile
    SKILLMD --> FindAPI
    
    UserCLI --> CheckDeps
    UserCLI --> InstallDep
    UserCLI --> Decompile
    UserCLI --> FindAPI
    
    CheckDeps --> JavaCmd
    CheckDeps --> JadxCmd
    CheckDeps --> FernCmd
    CheckDeps --> Dex2JarCmd
    
    InstallDep --> JavaCmd
    InstallDep --> JadxCmd
    InstallDep --> FernCmd
    InstallDep --> Dex2JarCmd
    
    Decompile --> JadxExec
    Decompile --> FernExec
    Decompile --> Dex2JarExec
    
    FindAPI --> GrepCmd
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh]() (referenced), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh]() (referenced), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]() (referenced), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh]() (referenced)

### Script Output Contract

Each script adheres to a consistent output format for machine parsing:

| Script | stdout Format | stderr Usage | Exit Codes |
|--------|---------------|--------------|------------|
| `check-deps.sh` | `INSTALL_REQUIRED:<tool>`<br/>`INSTALL_OPTIONAL:<tool>`<br/>`OK: <tool> found` | Error messages | 0 = all required OK<br/>1 = missing required |
| `install-dep.sh` | Installation progress | Error details | 0 = installed<br/>2 = needs manual sudo |
| `decompile.sh` | Decompilation progress | jadx/fernflower errors | 0 = success<br/>1 = failure |
| `find-api-calls.sh` | API pattern matches | None | 0 = patterns found<br/>1 = no matches |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:32-46]()

---

## File Format Processing Pipeline

The decompilation engine (`decompile.sh`) handles multiple input formats through different transformation paths, depending on engine selection.

### Format Transformation Flow

```mermaid
graph LR
    subgraph "Input Formats"
        APK["APK file<br/>Android Package"]
        XAPK["XAPK file<br/>ZIP bundle"]
        JAR["JAR file<br/>Java Archive"]
        AAR["AAR file<br/>Android Library"]
        DEX["DEX file<br/>Dalvik Executable"]
    end
    
    subgraph "Preprocessing"
        XAPKExtract["unzip XAPK<br/>Extract APKs<br/>Copy manifest"]
        DetectEngine["Engine selection<br/>--engine flag"]
    end
    
    subgraph "Engine: jadx"
        JADXDirect["jadx -d output/<br/>Direct processing<br/>Handles APK/JAR/AAR/DEX"]
        JADXDeobf["jadx --deobf<br/>Deobfuscation mode"]
        JADXResources["jadx decodes<br/>resources/"]
    end
    
    subgraph "Engine: fernflower"
        ConvertDex["d2j-dex2jar<br/>APK/AAR/DEX -> JAR"]
        FernDecompile["java -jar vineflower.jar<br/>JAR only input"]
    end
    
    subgraph "Output Structure"
        JadxOut["output/jadx/sources/<br/>output/jadx/resources/"]
        FernOut["output/fernflower/sources/"]
        SingleOut["output/sources/<br/>output/resources/"]
        CompareOut["Both engines<br/>Separate subdirs"]
    end
    
    XAPK --> XAPKExtract
    XAPKExtract --> APK
    
    APK --> DetectEngine
    JAR --> DetectEngine
    AAR --> DetectEngine
    DEX --> DetectEngine
    
    DetectEngine -->|"--engine jadx"| JADXDirect
    DetectEngine -->|"--deobf flag"| JADXDeobf
    DetectEngine -->|"--engine fernflower"| ConvertDex
    DetectEngine -->|"--engine both"| JADXDirect
    DetectEngine -->|"--engine both"| ConvertDex
    
    JADXDirect --> JADXResources
    JADXDeobf --> JADXResources
    
    ConvertDex --> FernDecompile
    
    JADXDirect --> SingleOut
    JADXDeobf --> SingleOut
    FernDecompile --> SingleOut
    
    JADXDirect --> CompareOut
    FernDecompile --> CompareOut
    
    CompareOut --> JadxOut
    CompareOut --> FernOut
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:51-83](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]() (referenced), [README.md:84-99]()

### Engine Selection Logic

The `decompile.sh` script implements engine selection based on file type and user flags:

| Input Type | Default Engine | Alternate Engine Path | Requirement |
|------------|----------------|----------------------|-------------|
| APK | `jadx` (direct) | `dex2jar` → `fernflower` | dex2jar required for fernflower |
| XAPK | Extract → `jadx` each APK | Extract → `dex2jar` → `fernflower` | Auto-extraction first |
| JAR | `jadx` or `fernflower` (both native) | N/A | No conversion needed |
| AAR | `jadx` (direct) | `dex2jar` → `fernflower` | dex2jar required for fernflower |
| DEX | `jadx` (direct) | `dex2jar` → `fernflower` | dex2jar required for fernflower |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:69-82](), [README.md:7-11]()

---

## Dependency Management Architecture

The system uses a two-tier dependency model: required dependencies block all operations, while optional dependencies enhance capabilities but allow degraded mode operation.

### Dependency Tiers

```mermaid
graph TB
    subgraph "Required Dependencies"
        JavaReq["Java JDK 17+<br/>Runtime for all tools<br/>Checked: java -version"]
        JADXReq["jadx CLI<br/>Primary decompiler<br/>Checked: jadx --version"]
    end
    
    subgraph "Optional Dependencies"
        VineOpt["vineflower/fernflower<br/>Better Java quality<br/>Checked: java -jar path OR vineflower"]
        Dex2JarOpt["dex2jar<br/>Enables fernflower on APK<br/>Checked: d2j-dex2jar --version"]
        ApktoolOpt["apktool<br/>Advanced resource decode<br/>Checked: apktool --version"]
        ADBOpt["adb<br/>Device APK pull<br/>Checked: adb version"]
    end
    
    subgraph "Installation Strategies"
        SystemPkg["System Package Manager<br/>brew, apt, dnf, pacman, zypper"]
        LocalInstall["Local Installation<br/>~/.local/share/<br/>~/.local/bin/"]
        GitHubDL["GitHub Releases<br/>Direct download"]
    end
    
    subgraph "Environment Setup"
        PATHVar["PATH Variable<br/>~/.local/bin added"]
        EnvVarFern["FERNFLOWER_JAR_PATH<br/>Custom jar location"]
    end
    
    JavaReq -.->|"runtime for"| JADXReq
    JavaReq -.->|"runtime for"| VineOpt
    JavaReq -.->|"runtime for"| Dex2JarOpt
    Dex2JarOpt -.->|"enables"| VineOpt
    
    SystemPkg --> JavaReq
    SystemPkg --> JADXReq
    SystemPkg --> VineOpt
    SystemPkg --> Dex2JarOpt
    SystemPkg --> ApktoolOpt
    SystemPkg --> ADBOpt
    
    LocalInstall --> JADXReq
    LocalInstall --> VineOpt
    LocalInstall --> Dex2JarOpt
    
    GitHubDL --> JADXReq
    GitHubDL --> VineOpt
    GitHubDL --> Dex2JarOpt
    
    LocalInstall --> PATHVar
    LocalInstall --> EnvVarFern
```

**Sources:** [README.md:13-23](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:10-18](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md]() (referenced)

### Installation Flow

The `install-dep.sh` script implements a multi-strategy installation approach with graceful degradation:

1. **Detect OS and package manager** (macOS/Homebrew, Debian/apt, Fedora/dnf, Arch/pacman, openSUSE/zypper)
2. **Attempt system package manager** (preferred, if sudo available)
3. **Fallback to local installation** (~/.local/share/, no sudo required)
4. **Download from GitHub releases** (for jadx, vineflower, dex2jar)
5. **Update PATH** (add ~/.local/bin to shell rc file if needed)

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:42-46](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh]() (referenced)

---

## Directory Structure and Organization

The repository follows a hierarchical structure that separates marketplace metadata, plugin definition, skill implementation, and supporting resources.

### Repository Layout

```
android-reverse-engineering-skill/
├── .claude-plugin/
│   └── marketplace.json              # Marketplace discovery metadata
│
├── plugins/
│   └── android-reverse-engineering/
│       ├── .claude-plugin/
│       │   └── plugin.json           # Plugin capabilities definition
│       │
│       ├── commands/
│       │   └── decompile.md          # /decompile command specification
│       │
│       └── skills/
│           └── android-reverse-engineering/
│               ├── SKILL.md          # Five-phase workflow orchestrator
│               │
│               ├── scripts/
│               │   ├── check-deps.sh      # Dependency verification
│               │   ├── install-dep.sh     # Automated installation
│               │   ├── decompile.sh       # Decompilation engine wrapper
│               │   └── find-api-calls.sh  # API pattern matcher
│               │
│               └── references/
│                   ├── setup-guide.md               # Installation guide
│                   ├── jadx-usage.md                # jadx CLI reference
│                   ├── fernflower-usage.md          # fernflower reference
│                   ├── api-extraction-patterns.md   # Grep patterns
│                   └── call-flow-analysis.md        # Tracing techniques
│
├── LICENSE                            # Apache 2.0 license
└── README.md                          # Main documentation
```

**Sources:** [README.md:101-129]()

### Environment Variable Usage

The system uses the `CLAUDE_PLUGIN_ROOT` environment variable to enable path-independent script execution:

| Variable | Set By | Used By | Purpose |
|----------|--------|---------|---------|
| `CLAUDE_PLUGIN_ROOT` | Claude Code Runtime | `SKILL.md` script invocations | Resolve absolute paths to scripts and references |
| `FERNFLOWER_JAR_PATH` | User or `install-dep.sh` | `decompile.sh` | Locate fernflower.jar if not in PATH |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:15-18]()

---

## Data Flow Summary

The complete data flow through the system follows this pattern:

1. **User Input** → `/decompile app.apk` or natural language prompt
2. **Plugin Resolution** → `plugin.json` maps to `SKILL.md` and `commands/decompile.md`
3. **Phase 1 Execution** → `check-deps.sh` verifies tools, `install-dep.sh` installs if needed
4. **Phase 2 Execution** → `decompile.sh` transforms input file → decompiled sources in output directory
5. **Phase 3 Analysis** → Manual exploration of `output/resources/AndroidManifest.xml` and `output/sources/`
6. **Phase 4 Tracing** → Manual navigation through call chains using `references/call-flow-analysis.md` techniques
7. **Phase 5 Extraction** → `find-api-calls.sh` searches sources → API endpoint documentation
8. **Output Delivery** → Structured documentation of architecture, call flows, and API endpoints

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:1-193](), [README.md:51-99]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/commands/decompile.md](plugins/android-reverse-engineering/commands/decompile.md)

</details>



This guide provides step-by-step instructions for installing the android-reverse-engineering-skill plugin and running your first decompilation. It covers the essential workflow from installation through initial analysis, with common usage examples.

For detailed information about the underlying architecture, see [System Architecture](#1.1). For comprehensive usage documentation including all command options, see [User Guide](#3). For deep technical details about the workflow phases, see [Five-Phase Workflow](#4).

---

## Prerequisites

Before installing the plugin, ensure you have:

| Requirement | Minimum Version | Check Command | Purpose |
|-------------|----------------|---------------|---------|
| Claude Code | Latest | N/A | Host environment for the plugin |
| Java JDK | 17+ | `java -version` | Runtime for decompilation tools |
| Git | Any | `git --version` | For cloning repository (local install only) |

**Note**: The plugin will automatically check for and offer to install additional dependencies (jadx, vineflower, dex2jar) during first use.

Sources: [README.md:13-23]()

---

## Installation Workflow

### Installation Diagram: Plugin Registration Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant CC as "Claude Code"
    participant MP as "Marketplace System"
    participant GH as "GitHub Repository"
    participant FS as "Local Filesystem"
    
    Note over U,FS: Option 1: Marketplace Installation
    U->>CC: "/plugin marketplace add<br/>SimoneAvogadro/android-reverse-engineering-skill"
    CC->>GH: "Fetch .claude-plugin/marketplace.json"
    GH-->>CC: "marketplace.json metadata"
    CC->>MP: "Register skill with keywords:<br/>android, reverse-engineering, apk"
    MP-->>CC: "Skill registered"
    CC-->>U: "Marketplace added successfully"
    
    U->>CC: "/plugin install<br/>android-reverse-engineering@android-reverse-engineering-skill"
    CC->>GH: "Clone plugin directory"
    GH-->>CC: "plugins/android-reverse-engineering/"
    CC->>CC: "Load .claude-plugin/plugin.json"
    CC->>CC: "Register /decompile command"
    CC->>CC: "Load skills/android-reverse-engineering/SKILL.md"
    CC-->>U: "Plugin installed successfully"
    
    Note over U,FS: Option 2: Local Installation
    U->>FS: "git clone https://github.com/..."
    U->>CC: "/plugin marketplace add<br/>/path/to/local/repo"
    CC->>FS: "Read local .claude-plugin/marketplace.json"
    FS-->>CC: "marketplace.json metadata"
    CC->>MP: "Register local skill"
    MP-->>CC: "Skill registered"
    
    U->>CC: "/plugin install<br/>android-reverse-engineering@android-reverse-engineering-skill"
    CC->>FS: "Load local plugin directory"
    FS-->>CC: "plugins/android-reverse-engineering/"
    CC->>CC: "Load plugin.json and SKILL.md"
    CC-->>U: "Plugin installed successfully"
```

Sources: [README.md:25-49](), High-Level Diagram 2

### Option 1: Marketplace Installation (Recommended)

Execute these commands in Claude Code:

```bash
/plugin marketplace add SimoneAvogadro/android-reverse-engineering-skill
/plugin install android-reverse-engineering@android-reverse-engineering-skill
```

The plugin is now permanently available across all Claude Code sessions.

Sources: [README.md:27-36]()

### Option 2: Local Installation (Development)

For development or offline use:

```bash
# Clone the repository
git clone https://github.com/SimoneAvogadro/android-reverse-engineering-skill.git

# Add marketplace from local path
/plugin marketplace add /path/to/android-reverse-engineering-skill

# Install plugin
/plugin install android-reverse-engineering@android-reverse-engineering-skill
```

Sources: [README.md:38-49]()

---

## First Decompilation Workflow

### Execution Flow Diagram: From Command to Output

```mermaid
flowchart TB
    UserCmd["User executes:<br/>/decompile app.apk"]
    
    LoadCmd["decompile.md loads<br/>${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/"]
    
    CheckDeps["Execute: scripts/check-deps.sh"]
    ParseOutput["Parse output for:<br/>INSTALL_REQUIRED:<br/>INSTALL_OPTIONAL:"]
    
    HasRequired{"Required<br/>dependencies<br/>missing?"}
    
    InstallReq["Execute:<br/>scripts/install-dep.sh java<br/>scripts/install-dep.sh jadx"]
    
    HasOptional{"Optional<br/>dependencies<br/>available?"}
    
    PromptOptional["Ask user:<br/>Install vineflower?<br/>Install dex2jar?"]
    UserAccepts{"User<br/>accepts?"}
    InstallOpt["Execute:<br/>scripts/install-dep.sh vineflower<br/>scripts/install-dep.sh dex2jar"]
    
    Recheck["Re-run:<br/>scripts/check-deps.sh"]
    AllPass{"All required<br/>pass?"}
    
    SelectEngine["Determine engine:<br/>APK/XAPK → jadx<br/>JAR → fernflower<br/>--engine both → comparison"]
    
    RunDecompile["Execute:<br/>scripts/decompile.sh [--engine ENGINE] app.apk"]
    
    OutputGenerated["Output created in:<br/>output/sources/<br/>output/resources/"]
    
    ReadManifest["Read:<br/>output/resources/AndroidManifest.xml"]
    ListPackages["List:<br/>output/sources/com/example/app/"]
    IdentifyArch["Identify:<br/>Activities, ViewModels,<br/>Repositories"]
    
    ShowSummary["Present summary to user"]
    
    OfferNext["Suggest next steps:<br/>- Trace call flows<br/>- Extract APIs<br/>- Analyze specific classes"]
    
    UserCmd --> LoadCmd
    LoadCmd --> CheckDeps
    CheckDeps --> ParseOutput
    ParseOutput --> HasRequired
    
    HasRequired -->|Yes| InstallReq
    InstallReq --> Recheck
    Recheck --> AllPass
    AllPass -->|No| InstallReq
    
    HasRequired -->|No| HasOptional
    AllPass -->|Yes| HasOptional
    
    HasOptional -->|No| PromptOptional
    PromptOptional --> UserAccepts
    UserAccepts -->|Yes| InstallOpt
    UserAccepts -->|No| SelectEngine
    InstallOpt --> SelectEngine
    HasOptional -->|Yes| SelectEngine
    
    SelectEngine --> RunDecompile
    RunDecompile --> OutputGenerated
    
    OutputGenerated --> ReadManifest
    ReadManifest --> ListPackages
    ListPackages --> IdentifyArch
    IdentifyArch --> ShowSummary
    ShowSummary --> OfferNext
```

Sources: [plugins/android-reverse-engineering/commands/decompile.md:14-87](), High-Level Diagram 5

### Step-by-Step: First Decompilation

#### Step 1: Execute the Decompile Command

In Claude Code, run:

```bash
/decompile path/to/your/app.apk
```

Or use natural language:
- "Decompile this APK"
- "Reverse engineer this Android app"
- "Extract API endpoints from this app"

Sources: [README.md:52-69](), [plugins/android-reverse-engineering/commands/decompile.md:18-20]()

#### Step 2: Dependency Verification (Automatic)

The system automatically runs `scripts/check-deps.sh` to verify tool availability:

```bash
# Executed automatically by the workflow
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/check-deps.sh
```

Expected output format:

```
PASS:java - Java JDK 17.0.8
PASS:jadx - jadx 1.4.7
INSTALL_OPTIONAL:vineflower - Vineflower not found
INSTALL_OPTIONAL:dex2jar - dex2jar not found
```

**If required dependencies are missing**, the system will prompt to install them:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/install-dep.sh java
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/install-dep.sh jadx
```

**For optional dependencies**, you will be asked:
- **vineflower**: Recommended for better Java decompilation quality
- **dex2jar**: Required to use Fernflower on APK files

Sources: [plugins/android-reverse-engineering/commands/decompile.md:22-42](), [README.md:76-81]()

#### Step 3: Decompilation Execution

The system automatically selects the appropriate engine:

| Input Format | Default Engine | Command Example |
|--------------|----------------|-----------------|
| APK file | jadx | `scripts/decompile.sh app.apk` |
| XAPK bundle | jadx | `scripts/decompile.sh bundle.xapk` |
| JAR file | fernflower (if available) | `scripts/decompile.sh --engine fernflower lib.jar` |
| AAR library | fernflower (if available) | `scripts/decompile.sh --engine fernflower lib.aar` |

For comparison mode:

```bash
scripts/decompile.sh --engine both app.apk
```

For obfuscated applications:

```bash
scripts/decompile.sh --deobf app.apk
```

Sources: [plugins/android-reverse-engineering/commands/decompile.md:44-67](), [README.md:83-93]()

#### Step 4: Output Verification

After decompilation completes, the output directory structure is:

```
output/
├── sources/                    # Decompiled Java source code
│   └── com/
│       └── example/
│           └── app/
│               ├── MainActivity.java
│               ├── viewmodels/
│               ├── repositories/
│               └── network/
├── resources/                  # Decoded Android resources
│   ├── AndroidManifest.xml    # Application manifest
│   ├── res/
│   │   ├── layout/
│   │   ├── values/
│   │   └── drawable/
│   └── assets/
└── deobf-mapping.txt          # Deobfuscation mappings (if --deobf used)
```

For XAPK files, an additional manifest is created:

```
output/
├── xapk-manifest.json         # Split APK structure
├── base/
│   ├── sources/
│   └── resources/
├── config.arm64_v8a/
│   └── resources/
└── config.xxhdpi/
    └── resources/
```

Sources: [plugins/android-reverse-engineering/commands/decompile.md:69-77](), High-Level Diagram 4

---

## Common Usage Patterns

### Pattern 1: Basic APK Decompilation

```bash
# Simplest usage - decompile with jadx (default)
/decompile app.apk

# System automatically:
# 1. Checks dependencies
# 2. Runs scripts/decompile.sh app.apk
# 3. Analyzes AndroidManifest.xml
# 4. Lists package structure
# 5. Identifies architecture patterns
```

Sources: [README.md:54-59](), [plugins/android-reverse-engineering/commands/decompile.md:44-52]()

### Pattern 2: High-Quality Decompilation with Comparison

```bash
# Run both jadx and Fernflower for quality comparison
/decompile app.apk

# When prompted, request comparison mode:
# "Run with both engines to compare output quality"

# Results in:
# output/jadx/sources/       - jadx decompilation
# output/fernflower/sources/ - Fernflower decompilation
```

Sources: [README.md:92-93](), [plugins/android-reverse-engineering/commands/decompile.md:58-61]()

### Pattern 3: XAPK Bundle Analysis

```bash
# XAPK files are automatically extracted
/decompile app-bundle.xapk

# System automatically:
# 1. Extracts XAPK → multiple APKs
# 2. Decompiles each APK separately
# 3. Preserves split structure in output/
# 4. Creates xapk-manifest.json
```

Sources: [README.md:86-87](), [plugins/android-reverse-engineering/commands/decompile.md:48-51]()

### Pattern 4: Obfuscated Application Handling

```bash
# For ProGuard/R8 obfuscated apps
/decompile app.apk

# When you notice obfuscation (single-letter packages):
# "Re-decompile with deobfuscation enabled"

# System runs:
# scripts/decompile.sh --deobf app.apk

# Generates:
# output/deobf-mapping.txt - Rename mappings
# output/sources/ - Deobfuscated source with clearer names
```

Sources: [plugins/android-reverse-engineering/commands/decompile.md:63-67]()

### Pattern 5: API Endpoint Extraction

```bash
# After decompilation, extract API endpoints
/decompile app.apk

# Then request API extraction:
# "Extract all API endpoints from this app"

# System runs:
# scripts/find-api-calls.sh output/sources/ --retrofit
# scripts/find-api-calls.sh output/sources/ --urls

# Finds:
# - Retrofit interface definitions
# - OkHttp request builders
# - Hardcoded URL strings
# - Authentication headers
```

Sources: [README.md:95-98](), [plugins/android-reverse-engineering/commands/decompile.md:82-83]()

---

## Understanding Command-Line Script Access

### Direct Script Execution (Advanced Users)

All functionality is also available via direct script execution:

```bash
cd /path/to/android-reverse-engineering-skill

# Check what tools are installed
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh

# Install missing dependencies
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh jadx
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh vineflower

# Decompile with specific options
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh --engine fernflower library.jar

# Extract APIs
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh output/sources/ --retrofit
```

### Script Locations and Purpose

| Script | Purpose | Related Phase |
|--------|---------|---------------|
| `scripts/check-deps.sh` | Verify tool installation | Phase 1 |
| `scripts/install-dep.sh` | Install missing tools | Phase 1 |
| `scripts/decompile.sh` | Execute decompilation | Phase 2 |
| `scripts/find-api-calls.sh` | Extract API patterns | Phase 5 |

Sources: [README.md:71-99](), [plugins/android-reverse-engineering/commands/decompile.md:26-36]()

---

## Next Steps After First Decompilation

### Available Analysis Options

After successful decompilation, the system offers these next steps:

```mermaid
graph TB
    Decompiled["Decompilation Complete<br/>output/sources/ populated"]
    
    TraceFlow["Trace Call Flows<br/>'Follow execution from LoginActivity'"]
    ExtractAPI["Extract APIs<br/>'Find all HTTP endpoints'"]
    AnalyzeClass["Analyze Specific Classes<br/>'Analyze the authentication logic'"]
    Redecompile["Re-decompile with Options<br/>'Run with --engine both'"]
    
    TraceFlow --> Phase4["Phase 4: Call Flow Tracing<br/>Entry points → ViewModels → Repositories → Network"]
    ExtractAPI --> Phase5["Phase 5: API Extraction<br/>scripts/find-api-calls.sh<br/>Retrofit, OkHttp, Volley patterns"]
    AnalyzeClass --> Phase3["Phase 3: Structure Analysis<br/>Identify patterns, dependencies"]
    Redecompile --> Phase2["Phase 2: Decompilation<br/>scripts/decompile.sh --engine both"]
    
    Decompiled --> TraceFlow
    Decompiled --> ExtractAPI
    Decompiled --> AnalyzeClass
    Decompiled --> Redecompile
```

Sources: [plugins/android-reverse-engineering/commands/decompile.md:79-86]()

### Common Follow-Up Commands

| Goal | Natural Language Prompt | What It Does |
|------|------------------------|--------------|
| Find API endpoints | "Extract all API endpoints" | Runs `find-api-calls.sh` with Retrofit, OkHttp, Volley patterns |
| Trace execution flow | "Trace the login flow from MainActivity" | Manual analysis following Phase 4 techniques |
| Analyze authentication | "Find how auth tokens are used" | Searches for auth headers, token storage patterns |
| Compare decompilers | "Re-run with both engines" | Executes `--engine both` for quality comparison |
| Decode resources | "Show me the layouts and strings" | Inspects `output/resources/res/` directory |

Sources: [plugins/android-reverse-engineering/commands/decompile.md:79-86](), [README.md:66-69]()

---

## Quick Reference: Key File Paths

Use these paths when working with the plugin:

| Path | Description |
|------|-------------|
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/SKILL.md` | Complete 5-phase workflow documentation |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/check-deps.sh` | Dependency verification script |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/install-dep.sh` | Dependency installation script |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh` | Main decompilation script |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/find-api-calls.sh` | API extraction script |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/references/setup-guide.md` | Detailed setup instructions |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/references/jadx-usage.md` | jadx tool reference |
| `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/references/fernflower-usage.md` | Fernflower tool reference |

Sources: [README.md:101-129](), [plugins/android-reverse-engineering/commands/decompile.md:87]()

---

## Further Documentation

- **Detailed Installation Instructions**: See [Setup and Installation Guide](#6.1) for comprehensive dependency management, troubleshooting, and environment configuration
- **Complete Command Reference**: See [The /decompile Command](#3.1) for all options, flags, and argument patterns
- **Tool Dependencies**: See [Tool Dependencies](#6) for information about jadx, Fernflower, dex2jar, and other external tools
- **Workflow Details**: See [Five-Phase Workflow](#4) for the complete orchestration logic implemented in `SKILL.md`
- **Analysis Techniques**: See [Analysis Techniques](#7) for advanced methods including call flow tracing and API extraction patterns

Sources: [README.md:1-155](), [plugins/android-reverse-engineering/commands/decompile.md:1-88]()

---

# Page: Claude Code Plugin Integration

# Claude Code Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json](plugins/android-reverse-engineering/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This document explains how the android-reverse-engineering-skill integrates with the Claude Code platform through a two-level registration system. It covers the marketplace registration mechanism (`.claude-plugin/marketplace.json`), the plugin manifest structure (`plugins/android-reverse-engineering/.claude-plugin/plugin.json`), and the discovery-to-execution flow that enables users to install and invoke the skill.

For details on the workflow orchestration logic that executes after plugin invocation, see [Five-Phase Workflow](#4). For user-facing command documentation, see [The /decompile Command](#3.1).

## Integration Architecture

The android-reverse-engineering-skill uses a two-tier registration architecture:

1. **Marketplace Level** - The root `.claude-plugin/marketplace.json` file declares the skill to the Claude Code marketplace, enabling discovery and indexing
2. **Plugin Level** - The nested `plugins/android-reverse-engineering/.claude-plugin/plugin.json` file defines the actual capabilities exposed by the plugin

This separation allows a single repository to host multiple plugins while providing centralized marketplace metadata. The marketplace file serves as the entry point for Claude Code's scanning and indexing systems, while the plugin manifest controls runtime behavior.

### Registration Flow Diagram

```mermaid
sequenceDiagram
    participant Repo as "GitHub Repository"
    participant Market as "Claude Code Marketplace"
    participant Runtime as "Claude Code Runtime"
    participant User as "End User"
    
    Note over Repo: Developer pushes manifest files
    Repo->>Market: "marketplace.json discovered"
    Market->>Market: "Validate against schema"
    Market->>Market: "Index keywords: android, reverse-engineering, apk, jadx, decompile, api-extraction"
    Market->>Market: "Register category: security"
    
    User->>Market: "Search 'decompile APK'"
    Market->>User: "Return android-reverse-engineering-skill"
    
    User->>Runtime: "Install plugin"
    Runtime->>Repo: "Fetch plugins/android-reverse-engineering/"
    Runtime->>Runtime: "Load plugin.json"
    Runtime->>Runtime: "Register /decompile command"
    Runtime->>Runtime: "Load skills from ./skills/"
    Runtime->>User: "Plugin ready"
    
    User->>Runtime: "/decompile app.apk"
    Runtime->>Runtime: "Execute SKILL.md workflow"
```

**Sources:**
- [.claude-plugin/marketplace.json:1-27]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

## Marketplace Registration (`marketplace.json`)

The `.claude-plugin/marketplace.json` file provides top-level metadata for marketplace discovery and indexing.

### Schema Validation

The marketplace manifest references the official Claude Code schema for validation:

```json
{
  "$schema": "https://anthropic.com/claude-code/marketplace.schema.json"
}
```

This ensures the file structure conforms to Claude Code's requirements and enables IDE-based validation during development.

**Sources:**
- [.claude-plugin/marketplace.json:2]()

### Skill Metadata

The marketplace file declares skill-level metadata:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"android-reverse-engineering-skill"` | Unique identifier for the skill collection |
| `description` | `"Claude Code plugins for Android reverse engineering"` | Human-readable skill summary |
| `owner.name` | `"Simone Avogadro"` | Skill author/maintainer |
| `metadata.version` | `"1.0.0"` | Skill collection version |

**Sources:**
- [.claude-plugin/marketplace.json:3-11]()

### Plugin Declaration

The marketplace file registers individual plugins through the `plugins` array. Each entry specifies:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"android-reverse-engineering"` | Plugin identifier |
| `source` | `"./plugins/android-reverse-engineering"` | Path to plugin directory containing `plugin.json` |
| `description` | `"Decompile Android APK/JAR/AAR with jadx, trace call flows through libraries, and document extracted APIs."` | Detailed capability description |
| `version` | `"1.0.0"` | Plugin version (semantic versioning) |
| `repository` | `"https://github.com/SimoneAvogadro/android-reverse-engineering-skill"` | Source code location |
| `license` | `"Apache-2.0"` | Open source license |
| `keywords` | `["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"]` | Search index terms |
| `category` | `"security"` | Marketplace categorization |

The `keywords` array enables users to discover the plugin through natural language searches. Terms like "android", "apk", and "decompile" match common reverse engineering queries.

The `category: "security"` classification places the plugin in the security tools section of the Claude Code marketplace, improving discoverability for users browsing by category.

**Sources:**
- [.claude-plugin/marketplace.json:12-26]()

## Plugin Manifest (`plugin.json`)

The `plugins/android-reverse-engineering/.claude-plugin/plugin.json` file defines the plugin's runtime capabilities.

### Plugin Identity

The manifest declares core plugin identity fields:

```json
{
  "name": "android-reverse-engineering",
  "version": "1.0.0",
  "description": "Decompile Android APK/JAR/AAR with jadx, trace call flows through libraries, and document extracted APIs.",
  "author": {
    "name": "Simone Avogadro"
  },
  "repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill",
  "license": "Apache-2.0",
  "keywords": ["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"]
}
```

These fields mirror the marketplace declaration but apply specifically to this plugin instance. The `name` field must match the `name` specified in the marketplace's `plugins` array entry.

**Sources:**
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:2-10]()

### Capability Declaration

The plugin exposes two types of capabilities through directory references:

```json
{
  "skills": "./skills/",
  "commands": "./commands/"
}
```

| Field | Path | Contents |
|-------|------|----------|
| `skills` | `./skills/` | Directory containing `SKILL.md` workflow definitions |
| `commands` | `./commands/` | Directory containing `decompile.md` command definitions |

The Claude Code runtime scans these directories at plugin load time to register available commands and skills.

**Sources:**
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:11-12]()

## Directory Structure and File Relationships

```mermaid
graph TB
    subgraph "Repository Root"
        MarketJSON["'.claude-plugin/marketplace.json'<br/>Marketplace registration"]
    end
    
    subgraph "Plugin Directory: plugins/android-reverse-engineering/"
        PluginJSON["'.claude-plugin/plugin.json'<br/>Plugin manifest"]
        
        subgraph "Commands Directory: ./commands/"
            DecompileCmd["decompile.md<br/>Slash command definition"]
        end
        
        subgraph "Skills Directory: ./skills/android-reverse-engineering/"
            SkillMD["SKILL.md<br/>5-phase workflow"]
            
            subgraph "Scripts: ./scripts/"
                CheckDeps["check-deps.sh"]
                InstallDep["install-dep.sh"]
                DecompileSh["decompile.sh"]
                FindAPI["find-api-calls.sh"]
            end
            
            subgraph "References: ./references/"
                SetupGuide["setup-guide.md"]
                JADXUsage["jadx-usage.md"]
                FernUsage["fernflower-usage.md"]
                APIPatterns["api-extraction-patterns.md"]
                CallFlow["call-flow-analysis.md"]
            end
        end
    end
    
    MarketJSON -->|"declares plugin at"| PluginJSON
    PluginJSON -->|"skills: './skills/'"| SkillMD
    PluginJSON -->|"commands: './commands/'"| DecompileCmd
    
    DecompileCmd -.->|"invokes"| SkillMD
    SkillMD -->|"executes"| CheckDeps
    SkillMD -->|"executes"| InstallDep
    SkillMD -->|"executes"| DecompileSh
    SkillMD -->|"executes"| FindAPI
    
    SkillMD -.->|"references"| SetupGuide
    SkillMD -.->|"references"| JADXUsage
    SkillMD -.->|"references"| FernUsage
    SkillMD -.->|"references"| APIPatterns
    SkillMD -.->|"references"| CallFlow
```

**Sources:**
- [.claude-plugin/marketplace.json:12-26]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

## Discovery and Loading Sequence

```mermaid
stateDiagram-v2
    [*] --> MarketplaceScan: "Marketplace scans repository"
    
    state "Marketplace Indexing" as Indexing {
        MarketplaceScan --> ValidateSchema: "Find marketplace.json"
        ValidateSchema --> ExtractMetadata: "Schema validation passes"
        ExtractMetadata --> IndexKeywords: "Extract name, description, version"
        IndexKeywords --> RegisterCategory: "Index: android, reverse-engineering, apk, jadx, decompile, api-extraction"
        RegisterCategory --> PublishListing: "Register category: security"
    }
    
    PublishListing --> SearchableState: "Skill appears in marketplace"
    
    state "User Discovery" as Discovery {
        SearchableState --> UserSearch: "User searches 'decompile APK'"
        UserSearch --> MatchKeywords: "Keyword match"
        MatchKeywords --> DisplayResult: "Return listing"
    }
    
    DisplayResult --> UserInstall: "User clicks install"
    
    state "Runtime Loading" as Loading {
        UserInstall --> FetchPlugin: "Download plugin directory"
        FetchPlugin --> ParsePluginJSON: "Read plugin.json"
        ParsePluginJSON --> LoadCommands: "Scan ./commands/ directory"
        LoadCommands --> RegisterSlashCommand: "Register /decompile"
        RegisterSlashCommand --> LoadSkills: "Scan ./skills/ directory"
        LoadSkills --> LoadSKILLMD: "Load SKILL.md workflow"
    }
    
    LoadSKILLMD --> PluginReady: "Plugin registered"
    PluginReady --> [*]: "Ready for invocation"
```

**Sources:**
- [.claude-plugin/marketplace.json:1-27]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

## Keyword Optimization for Discovery

The `keywords` array in both manifest files is critical for user discovery. The android-reverse-engineering-skill uses six strategically chosen terms:

| Keyword | Search Intent | Matches User Query |
|---------|---------------|-------------------|
| `android` | Platform identification | "android app analysis", "android decompiler" |
| `reverse-engineering` | Primary domain | "reverse engineering tools", "reverse engineer APK" |
| `apk` | File format | "apk decompiler", "analyze apk" |
| `jadx` | Tool name | "jadx integration", "use jadx" |
| `decompile` | Core action | "decompile android app", "decompile to java" |
| `api-extraction` | Specific capability | "extract api endpoints", "find api calls" |

This keyword strategy balances broad terms (android, reverse-engineering) with specific technical terms (jadx, api-extraction) to capture both novice users and domain experts.

**Sources:**
- [.claude-plugin/marketplace.json:23]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:10]()

## Versioning and Updates

Both manifest files declare version numbers:

- **Marketplace version** (`metadata.version: "1.0.0"`): Represents the entire skill collection version
- **Plugin version** (`version: "1.0.0"`): Represents this specific plugin version

The two-level versioning enables:
1. Independent versioning of individual plugins within a multi-plugin repository
2. Collection-level version tracking for coordinated releases
3. Semantic versioning for dependency management

When the marketplace scanner detects a version change, it re-indexes the plugin, updating the marketplace listing and notifying users with installed versions of available updates.

**Sources:**
- [.claude-plugin/marketplace.json:10,17]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:3]()

## Multi-Plugin Extensibility

The marketplace manifest's `plugins` array structure supports multiple plugins in a single repository:

```json
{
  "plugins": [
    {
      "name": "android-reverse-engineering",
      "source": "./plugins/android-reverse-engineering",
      ...
    }
    // Additional plugins can be added here
  ]
}
```

This architecture enables future expansion, such as adding specialized plugins for:
- iOS reverse engineering
- Web application analysis  
- Binary analysis tools

Each plugin maintains its own `plugin.json` manifest in its `source` directory, ensuring isolated capability declarations and independent versioning.

**Sources:**
- [.claude-plugin/marketplace.json:12-26]()

## License and Repository Metadata

Both manifests declare the Apache 2.0 license and repository URL:

```json
{
  "repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill",
  "license": "Apache-2.0"
}
```

The `repository` field enables:
- One-click navigation to source code from the marketplace
- Automatic linking of issues and pull requests
- Version control system integration

The `license` field ensures users understand usage rights and obligations before installation. Apache 2.0 permits commercial use, modification, and distribution while providing patent protection and requiring license preservation.

**Sources:**
- [.claude-plugin/marketplace.json:21-22]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:8-9]()

## File Path Resolution

The Claude Code runtime resolves capability paths relative to the plugin directory:

```mermaid
graph LR
    Runtime["Claude Code Runtime"] -->|"Reads"| PluginJSON["plugin.json"]
    
    PluginJSON -->|"skills: './skills/'"| SkillsDir["plugins/android-reverse-engineering/skills/"]
    PluginJSON -->|"commands: './commands/'"| CommandsDir["plugins/android-reverse-engineering/commands/"]
    
    SkillsDir -->|"Contains"| SkillSubdir["android-reverse-engineering/"]
    SkillSubdir -->|"Contains"| SKILLMD["SKILL.md"]
    
    CommandsDir -->|"Contains"| DecompileMD["decompile.md"]
    
    SKILLMD -.->|"References scripts at"| ScriptsPath["./scripts/"]
    SKILLMD -.->|"References docs at"| RefsPath["./references/"]
    
    ScriptsPath -->|"Relative to SKILL.md"| ScriptFiles["check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
    
    RefsPath -->|"Relative to SKILL.md"| RefFiles["setup-guide.md<br/>jadx-usage.md<br/>fernflower-usage.md<br/>api-extraction-patterns.md<br/>call-flow-analysis.md"]
```

All paths in `plugin.json` use forward slashes and are relative to the plugin directory root (`plugins/android-reverse-engineering/`), ensuring cross-platform compatibility.

**Sources:**
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:11-12]()

---

# Page: Marketplace Registration

# Marketplace Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)

</details>



This page documents the marketplace registration mechanism that makes the android-reverse-engineering-skill discoverable within the Claude Code ecosystem. It explains the `.claude-plugin/marketplace.json` file structure, schema validation, metadata fields, and how the Claude Code Marketplace indexes and presents the skill to users.

For information about the plugin's internal capabilities and command definitions, see [Plugin Manifest and Structure](#2.2). For the complete workflow that executes after installation, see [Five-Phase Workflow](#4).

---

## File Location and Purpose

The marketplace registration is defined in a single JSON file at the repository root:

```
.claude-plugin/marketplace.json
```

This file serves as the **discovery entry point** for the Claude Code Marketplace. When the marketplace scans GitHub repositories, it searches for this specific file path to identify available skills. Without this file, the plugin remains invisible to the marketplace indexing system.

**Sources:** [.claude-plugin/marketplace.json:1-28]()

---

## Schema Validation

The `marketplace.json` file declares conformance to the official Claude Code marketplace schema:

```json
"$schema": "https://anthropic.com/claude-code/marketplace.schema.json"
```

The marketplace validation system performs the following checks during registration:

| Validation Step | Purpose | Failure Behavior |
|----------------|---------|------------------|
| Schema URL resolution | Verify schema accessibility | Reject registration |
| JSON structure validation | Ensure all required fields present | Reject registration |
| Type checking | Validate field data types | Reject registration |
| Plugin source paths | Verify `source` directories exist | Warn or reject |
| Version format | Validate semantic versioning | Reject registration |

**Diagram: Schema Validation Flow**

```mermaid
sequenceDiagram
    participant Repo as "GitHub Repository"
    participant Market as "Claude Code Marketplace"
    participant Schema as "marketplace.schema.json"
    participant Index as "Marketplace Index"
    
    Market->>Repo: "Scan for .claude-plugin/marketplace.json"
    Repo-->>Market: "Return marketplace.json"
    Market->>Schema: "Fetch schema definition"
    Schema-->>Market: "Return validation rules"
    Market->>Market: "Validate JSON structure"
    
    alt "Validation Success"
        Market->>Market: "Extract metadata fields"
        Market->>Market: "Parse keywords array"
        Market->>Index: "Register skill entry"
        Index-->>Market: "Confirm registration"
    else "Validation Failure"
        Market->>Market: "Log validation errors"
        Market->>Repo: "Mark as invalid"
    end
```

**Sources:** [.claude-plugin/marketplace.json:2]()

---

## Top-Level Metadata

The marketplace.json defines repository-level information that identifies the skill collection:

### Name Field

```json
"name": "android-reverse-engineering-skill"
```

The `name` field [.claude-plugin/marketplace.json:3]() serves as the **unique identifier** for this skill repository within the Claude Code Marketplace. This name appears in:
- Marketplace URLs
- Installation commands
- Plugin resolution logs

### Description Fields

Two description fields exist at different levels:

| Field Path | Value | Usage |
|-----------|-------|-------|
| `description` | "Claude Code plugins for Android reverse engineering" | Repository-level summary |
| `metadata.description` | "Claude Code plugins for Android reverse engineering" | Extended metadata field |

Both fields [.claude-plugin/marketplace.json:4,9]() contain identical text. The dual declaration supports different schema versions and marketplace UI requirements.

### Owner Information

```json
"owner": {
  "name": "Simone Avogadro"
}
```

The `owner` object [.claude-plugin/marketplace.json:5-7]() identifies the maintainer responsible for the skill repository. This information appears in the marketplace listing and provides attribution.

### Version Tracking

```json
"metadata": {
  "version": "1.0.0"
}
```

The repository-level version [.claude-plugin/marketplace.json:10]() tracks the overall marketplace package, distinct from individual plugin versions. This uses semantic versioning (MAJOR.MINOR.PATCH) to communicate compatibility changes.

**Sources:** [.claude-plugin/marketplace.json:3-11]()

---

## Plugin Declarations

The `plugins` array contains one or more plugin definitions. This repository declares a single plugin:

### Plugin Entry Structure

```json
"plugins": [
  {
    "name": "android-reverse-engineering",
    "source": "./plugins/android-reverse-engineering",
    "description": "Decompile Android APK/JAR/AAR with jadx, trace call flows through libraries, and document extracted APIs.",
    "version": "1.0.0",
    "author": {
      "name": "Simone Avogadro"
    },
    "repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill",
    "license": "Apache-2.0",
    "keywords": ["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"],
    "category": "security"
  }
]
```

**Diagram: Plugin Metadata Structure**

```mermaid
graph TB
    marketplace["marketplace.json<br/>Root Object"]
    plugins["plugins[]<br/>Array"]
    plugin["Plugin Entry<br/>Object"]
    
    marketplace --> plugins
    plugins --> plugin
    
    plugin --> name["name<br/>'android-reverse-engineering'"]
    plugin --> source["source<br/>'./plugins/android-reverse-engineering'"]
    plugin --> desc["description<br/>Long-form capability summary"]
    plugin --> version["version<br/>'1.0.0'"]
    plugin --> author["author.name<br/>'Simone Avogadro'"]
    plugin --> repo["repository<br/>GitHub URL"]
    plugin --> license["license<br/>'Apache-2.0'"]
    plugin --> keywords["keywords[]<br/>Search terms"]
    plugin --> category["category<br/>'security'"]
    
    source -.->|"Resolves to"| plugindir["plugins/android-reverse-engineering/<br/>.claude-plugin/plugin.json"]
    
    keywords --> kw1["'android'"]
    keywords --> kw2["'reverse-engineering'"]
    keywords --> kw3["'apk'"]
    keywords --> kw4["'jadx'"]
    keywords --> kw5["'decompile'"]
    keywords --> kw6["'api-extraction'"]
```

### Field Definitions

| Field | Type | Purpose | Example Value |
|-------|------|---------|---------------|
| `name` | string | Plugin identifier within marketplace | `"android-reverse-engineering"` |
| `source` | string | Relative path to plugin directory | `"./plugins/android-reverse-engineering"` |
| `description` | string | Detailed capability description | `"Decompile Android APK/JAR/AAR..."` |
| `version` | string | Plugin version (semver) | `"1.0.0"` |
| `author.name` | string | Plugin author | `"Simone Avogadro"` |
| `repository` | string | Source code repository URL | `"https://github.com/..."` |
| `license` | string | SPDX license identifier | `"Apache-2.0"` |
| `keywords` | string[] | Search terms for discovery | `["android", "reverse-engineering", ...]` |
| `category` | string | Marketplace category | `"security"` |

### Source Path Resolution

The `source` field [.claude-plugin/marketplace.json:15]() specifies `"./plugins/android-reverse-engineering"`. This path is relative to the marketplace.json file location and must contain a `.claude-plugin/plugin.json` manifest. The resolution process:

1. Marketplace reads `source` field
2. Resolves relative path from `.claude-plugin/` directory
3. Appends `.claude-plugin/plugin.json` to resolved path
4. Loads plugin manifest from `plugins/android-reverse-engineering/.claude-plugin/plugin.json`

If the plugin.json file does not exist at the resolved path, the marketplace registration fails.

**Sources:** [.claude-plugin/marketplace.json:12-26]()

---

## Keywords and Search Indexing

The `keywords` array [.claude-plugin/marketplace.json:23]() defines search terms that users can use to discover the plugin:

```json
"keywords": ["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"]
```

### Keyword Strategy

The keyword selection targets three user search patterns:

| Keyword Category | Keywords | Search Intent |
|-----------------|----------|---------------|
| **Platform** | `android` | Users working with Android applications |
| **Technique** | `reverse-engineering`, `decompile` | Users seeking code analysis capabilities |
| **File Format** | `apk` | Users with specific input files |
| **Tool** | `jadx` | Users familiar with specific decompilers |
| **Feature** | `api-extraction` | Users with specific analysis goals |

### Search Matching Behavior

The marketplace search engine performs the following operations:

```mermaid
graph TB
    userquery["User Search Query<br/>'decompile APK'"]
    normalize["Normalize Query<br/>lowercase, tokenize"]
    
    userquery --> normalize
    
    normalize --> token1["'decompile'"]
    normalize --> token2["'apk'"]
    
    subgraph "Marketplace Index"
        index1["Plugin: android-reverse-engineering<br/>Keywords: ['android', 'reverse-engineering',<br/>'apk', 'jadx', 'decompile', 'api-extraction']"]
    end
    
    token1 -.->|"Match"| index1
    token2 -.->|"Match"| index1
    
    index1 --> score["Calculate Relevance Score<br/>2 matching keywords"]
    score --> results["Return in Search Results<br/>Sorted by relevance"]
```

The search system matches query tokens against the keyword array. Multiple matches increase the relevance score, placing the plugin higher in search results.

**Sources:** [.claude-plugin/marketplace.json:23]()

---

## Category Classification

The `category` field [.claude-plugin/marketplace.json:24]() assigns the plugin to the `"security"` category. This categorization:

1. **Groups related plugins** in marketplace browse views
2. **Signals use case** to users browsing by category
3. **Affects ranking** in category-specific search results

Available categories in the Claude Code Marketplace include:
- `security` (security analysis, penetration testing)
- `development` (code generation, refactoring)
- `data` (data processing, transformation)
- `automation` (workflow automation, scripting)

The `security` category placement reflects the plugin's primary use case: analyzing Android applications for security research, penetration testing, and API discovery.

**Sources:** [.claude-plugin/marketplace.json:24]()

---

## Discovery Flow

The complete discovery and installation process connects marketplace registration to runtime execution:

**Diagram: End-to-End Discovery Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Market as "Claude Code Marketplace"
    participant GitHub as "GitHub Repository"
    participant Runtime as "Claude Code Runtime"
    participant Plugin as "plugin.json"
    
    Note over Market,GitHub: Registration Phase
    Market->>GitHub: "Periodic repository scan"
    GitHub-->>Market: "marketplace.json content"
    Market->>Market: "Validate against schema"
    Market->>Market: "Index keywords:<br/>['android', 'reverse-engineering',<br/>'apk', 'jadx', 'decompile',<br/>'api-extraction']"
    Market->>Market: "Store in category: 'security'"
    
    Note over User,Market: Discovery Phase
    User->>Market: "Search: 'decompile APK'"
    Market->>Market: "Match tokens ['decompile', 'apk']<br/>against keyword indices"
    Market-->>User: "Return: android-reverse-engineering-skill"
    User->>Market: "View plugin details"
    Market-->>User: "Display description, keywords,<br/>version, author, license"
    
    Note over User,Runtime: Installation Phase
    User->>Runtime: "Install plugin"
    Runtime->>GitHub: "Fetch repository"
    GitHub-->>Runtime: "Clone repository files"
    Runtime->>Runtime: "Read marketplace.json"
    Runtime->>Runtime: "Resolve source path:<br/>./plugins/android-reverse-engineering"
    Runtime->>Plugin: "Load plugin.json"
    Plugin-->>Runtime: "Return commands, skills"
    Runtime->>Runtime: "Register /decompile command"
    Runtime-->>User: "Installation complete"
```

**Sources:** [.claude-plugin/marketplace.json:1-28]()

---

## Integration Points

The marketplace.json file connects to other system components through well-defined integration points:

### Plugin Manifest Link

The `source` field creates a hard dependency on the plugin manifest:

```
marketplace.json:15 ("source": "./plugins/android-reverse-engineering")
    ↓
plugins/android-reverse-engineering/.claude-plugin/plugin.json
```

The plugin manifest defines the actual commands and skills. See [Plugin Manifest and Structure](#2.2) for details.

### Repository Metadata

The `repository` field [.claude-plugin/marketplace.json:21]() links to the GitHub repository:

```
"repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill"
```

This URL appears in:
- Marketplace "View Source" links
- Installation logs
- Error messages referencing documentation

### License Declaration

The `license` field [.claude-plugin/marketplace.json:22]() declares `"Apache-2.0"`. This SPDX identifier references the full license text at:

```
LICENSE (repository root)
```

See [License](#9.1) for the complete license terms.

**Sources:** [.claude-plugin/marketplace.json:15,21-22]()

---

## Summary

The marketplace registration system provides a lightweight discovery mechanism through a single JSON file. Key characteristics:

1. **Single source of truth**: `.claude-plugin/marketplace.json` at repository root
2. **Schema validation**: Enforces structure through `marketplace.schema.json` reference
3. **Keyword-based search**: Six keywords enable discovery across multiple search patterns
4. **Category placement**: `security` category signals primary use case
5. **Plugin linking**: `source` field connects to plugin manifest for capability definitions

The marketplace.json file acts as the **public interface** of the skill, while the plugin.json file (see [Plugin Manifest and Structure](#2.2)) defines the **internal implementation** of commands and workflows.

**Sources:** [.claude-plugin/marketplace.json:1-28]()

---

# Page: Plugin Manifest and Structure

# Plugin Manifest and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json](plugins/android-reverse-engineering/.claude-plugin/plugin.json)

</details>



This page documents the `plugin.json` file located at [plugins/android-reverse-engineering/.claude-plugin/plugin.json](), which serves as the plugin-level manifest that defines how the android-reverse-engineering plugin exposes its capabilities to the Claude Code runtime. This page covers the JSON schema fields, directory organization conventions, and the relationship between manifest declarations and actual filesystem resources.

For information about marketplace-level registration and discoverability, see [Marketplace Registration](#2.1). For details about the `/decompile` command itself, see [The /decompile Command](#3.1). For the workflow orchestration defined in `SKILL.md`, see [Five-Phase Workflow](#4).

## Purpose and Scope

The `plugin.json` manifest is the contract between the plugin and the Claude Code runtime. It declares:
- Plugin metadata (name, version, author, license)
- Search keywords for natural language activation
- Relative paths to commands and skills directories
- Repository and documentation links

Unlike [marketplace.json](#2.1), which handles discovery and installation, `plugin.json` handles runtime capability registration after the plugin is installed.

Sources: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13](), [README.md:105-129]()

---

## Plugin Manifest Schema

### Complete Field Breakdown

```mermaid
graph TB
    subgraph "plugin.json Structure"
        Root["plugin.json<br/>(root object)"]
        
        Name["name: string<br/>android-reverse-engineering"]
        Version["version: string<br/>1.0.0"]
        Desc["description: string<br/>Decompile Android APK/JAR/AAR..."]
        
        Author["author: object"]
        AuthorName["name: string<br/>Simone Avogadro"]
        
        Repo["repository: string<br/>https://github.com/..."]
        License["license: string<br/>Apache-2.0"]
        
        Keywords["keywords: array<br/>[android, reverse-engineering,<br/>apk, jadx, decompile,<br/>api-extraction]"]
        
        Skills["skills: string<br/>./skills/"]
        Commands["commands: string<br/>./commands/"]
    end
    
    Root --> Name
    Root --> Version
    Root --> Desc
    Root --> Author
    Root --> Repo
    Root --> License
    Root --> Keywords
    Root --> Skills
    Root --> Commands
    
    Author --> AuthorName
```

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

### Field Specifications

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `name` | string | Yes | Plugin identifier used in installation commands. Must match the plugin directory name. |
| `version` | string | Yes | Semantic version string for plugin versioning and updates. |
| `description` | string | Yes | Human-readable summary of plugin capabilities, shown in listings. |
| `author` | object | No | Contains `name` field identifying the plugin author. |
| `repository` | string | No | URL to source code repository for documentation and issue tracking. |
| `license` | string | No | SPDX license identifier (e.g., `Apache-2.0`, `MIT`). |
| `keywords` | array | No | Searchable terms for natural language activation and discovery. |
| `skills` | string | Yes | Relative path to skills directory containing SKILL.md files. |
| `commands` | string | Yes | Relative path to commands directory containing slash command definitions. |

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

### Keywords and Natural Language Activation

The `keywords` array enables natural language trigger phrases:

```json
"keywords": ["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"]
```

These keywords allow the Claude Code runtime to match user prompts like:
- "Decompile this APK" → matches `decompile`, `apk`
- "Reverse engineer this Android app" → matches `reverse-engineering`, `android`
- "Extract API endpoints from this app" → matches `api-extraction`

The runtime uses fuzzy matching and semantic similarity, so exact keyword matches are not required, but they improve activation confidence.

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:10](), [README.md:61-69]()

---

## Directory Organization

### Canonical Plugin Structure

```mermaid
graph TB
    subgraph "Filesystem Hierarchy"
        PluginRoot["plugins/android-reverse-engineering/"]
        
        ClaudePlugin[".claude-plugin/"]
        PluginJSON["plugin.json"]
        
        SkillsDir["skills/"]
        SkillSubdir["android-reverse-engineering/"]
        SKILL["SKILL.md"]
        ReferencesDir["references/"]
        ScriptsDir["scripts/"]
        
        CommandsDir["commands/"]
        DecompileCmd["decompile.md"]
        
        RefFiles["setup-guide.md<br/>jadx-usage.md<br/>fernflower-usage.md<br/>api-extraction-patterns.md<br/>call-flow-analysis.md"]
        
        ScriptFiles["check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
    end
    
    PluginRoot --> ClaudePlugin
    PluginRoot --> SkillsDir
    PluginRoot --> CommandsDir
    
    ClaudePlugin --> PluginJSON
    
    SkillsDir --> SkillSubdir
    SkillSubdir --> SKILL
    SkillSubdir --> ReferencesDir
    SkillSubdir --> ScriptsDir
    
    ReferencesDir --> RefFiles
    ScriptsDir --> ScriptFiles
    
    CommandsDir --> DecompileCmd
```

**Sources**: [README.md:103-129]()

### Path Resolution

The `plugin.json` declares paths relative to the plugin root directory:

| Manifest Field | Declared Path | Resolves To |
|----------------|---------------|-------------|
| `"skills"` | `"./skills/"` | `plugins/android-reverse-engineering/skills/` |
| `"commands"` | `"./commands/"` | `plugins/android-reverse-engineering/commands/` |

The Claude Code runtime:
1. Reads `plugin.json` from `.claude-plugin/plugin.json`
2. Resolves relative paths from the plugin root (`plugins/android-reverse-engineering/`)
3. Scans the `skills/` directory for subdirectories containing `SKILL.md` files
4. Scans the `commands/` directory for `.md` files with command definitions

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:11-12](), [README.md:105-129]()

---

## Skills Directory Convention

### Skill Discovery Mechanism

```mermaid
graph LR
    PluginJSON["plugin.json<br/>skills: ./skills/"]
    
    SkillsDir["skills/"]
    SkillSubdir["android-reverse-engineering/"]
    
    SKILL["SKILL.md<br/>(workflow definition)"]
    References["references/<br/>(supporting docs)"]
    Scripts["scripts/<br/>(executables)"]
    
    PluginJSON -->|"resolves to"| SkillsDir
    SkillsDir -->|"contains"| SkillSubdir
    SkillSubdir -->|"contains"| SKILL
    SkillSubdir -->|"contains"| References
    SkillSubdir -->|"contains"| Scripts
    
    SKILL -->|"references"| References
    SKILL -->|"executes"| Scripts
```

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:11](), [README.md:108-124]()

### Skill Subdirectory Structure

Each skill is a self-contained subdirectory under `skills/`:

```
skills/
└── android-reverse-engineering/          # Skill identifier
    ├── SKILL.md                          # Required: workflow definition
    ├── references/                       # Optional: documentation
    │   ├── setup-guide.md
    │   ├── jadx-usage.md
    │   ├── fernflower-usage.md
    │   ├── api-extraction-patterns.md
    │   └── call-flow-analysis.md
    └── scripts/                          # Optional: executable scripts
        ├── check-deps.sh
        ├── install-dep.sh
        ├── decompile.sh
        └── find-api-calls.sh
```

The `SKILL.md` file is the only required component. It defines the workflow orchestration logic executed when the skill is activated. See [Five-Phase Workflow](#4) for details.

**Sources**: [README.md:108-124]()

---

## Commands Directory Convention

### Command File Mapping

```mermaid
graph LR
    PluginJSON["plugin.json<br/>commands: ./commands/"]
    
    CommandsDir["commands/"]
    DecompileFile["decompile.md"]
    
    SlashCmd["/decompile<br/>(registered command)"]
    
    PluginJSON -->|"resolves to"| CommandsDir
    CommandsDir -->|"contains"| DecompileFile
    DecompileFile -->|"defines"| SlashCmd
```

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:12](), [README.md:125-126]()

### Command File Naming Convention

Each `.md` file in the `commands/` directory defines one slash command. The filename (without extension) becomes the command name:

| File Path | Registered Command | Invocation |
|-----------|-------------------|------------|
| `commands/decompile.md` | `/decompile` | `/decompile path/to/app.apk` |
| `commands/analyze.md` | `/analyze` | `/analyze output/sources/` |
| `commands/trace-flow.md` | `/trace-flow` | `/trace-flow LoginActivity` |

Currently, this plugin defines only one command: `decompile.md`. See [The /decompile Command](#3.1) for the command specification format.

**Sources**: [README.md:125-126](), [README.md:54-59]()

---

## Runtime Loading Sequence

### Plugin Registration Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Runtime as "Claude Code Runtime"
    participant FS as "Filesystem"
    participant Registry as "Plugin Registry"
    
    User->>Runtime: "/plugin install android-reverse-engineering@..."
    Runtime->>FS: "Read .claude-plugin/plugin.json"
    FS-->>Runtime: "plugin.json contents"
    
    Runtime->>Runtime: "Validate JSON schema"
    Runtime->>Runtime: "Extract name: android-reverse-engineering"
    Runtime->>Runtime: "Extract version: 1.0.0"
    
    Runtime->>FS: "Scan ./skills/ directory"
    FS-->>Runtime: "Found: android-reverse-engineering/SKILL.md"
    Runtime->>Registry: "Register skill: android-reverse-engineering"
    
    Runtime->>FS: "Scan ./commands/ directory"
    FS-->>Runtime: "Found: decompile.md"
    Runtime->>Registry: "Register command: /decompile"
    
    Runtime->>Registry: "Index keywords for NLP matching"
    Registry-->>User: "Plugin installed successfully"
    
    Note over Runtime,Registry: Plugin is now active in all sessions
```

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13](), [README.md:26-36]()

### Activation Triggers

Once registered, the plugin can be activated through three mechanisms:

1. **Slash Command**: Direct invocation via `/decompile path/to/app.apk`
2. **Natural Language**: Semantic matching against `keywords` array
3. **Programmatic**: Other skills or plugins can invoke the workflow

The runtime maintains a mapping:

```
Plugin Name → Skills → Workflows
     ↓
android-reverse-engineering
     ↓
     ├── Skill: android-reverse-engineering
     │   └── Workflow: SKILL.md (5 phases)
     └── Commands:
         └── /decompile → invokes android-reverse-engineering skill
```

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13](), [README.md:51-70]()

---

## Metadata Fields and Their Uses

### Plugin Identification

The `name` field serves as the unique identifier across the Claude Code ecosystem:

```json
"name": "android-reverse-engineering"
```

This name must:
- Match the plugin directory name: `plugins/android-reverse-engineering/`
- Match the skill subdirectory: `skills/android-reverse-engineering/`
- Be used in installation commands: `/plugin install android-reverse-engineering@...`
- Be unique within the user's plugin registry

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:2]()

### Version Management

The `version` field follows semantic versioning:

```json
"version": "1.0.0"
```

This enables:
- Update detection when new versions are released
- Dependency resolution if other plugins depend on this one
- Rollback capabilities in case of breaking changes

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:3]()

### Repository Linking

The `repository` field provides traceability to source code:

```json
"repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill"
```

This URL is displayed in plugin listings and enables:
- Users to view source code for security auditing
- Issue tracking and bug reports
- Documentation access
- Fork and contribution workflows

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:8]()

---

## Relationship to Other Configuration Files

### Multi-Level Configuration Hierarchy

```mermaid
graph TB
    subgraph "Repository Root"
        MarketplaceJSON[".claude-plugin/marketplace.json<br/>(discovery metadata)"]
    end
    
    subgraph "Plugin Directory"
        PluginJSON["plugins/android-reverse-engineering/<br/>.claude-plugin/plugin.json<br/>(capability manifest)"]
    end
    
    subgraph "Command Definitions"
        DecompileCmd["plugins/android-reverse-engineering/<br/>commands/decompile.md<br/>(command spec)"]
    end
    
    subgraph "Skill Definitions"
        SKILLMD["plugins/android-reverse-engineering/<br/>skills/android-reverse-engineering/SKILL.md<br/>(workflow orchestration)"]
    end
    
    MarketplaceJSON -->|"lists available plugins"| PluginJSON
    PluginJSON -->|"declares commands path"| DecompileCmd
    PluginJSON -->|"declares skills path"| SKILLMD
    
    DecompileCmd -->|"invokes"| SKILLMD
```

**Sources**: [README.md:103-129](), [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

### Separation of Concerns

| File | Scope | Purpose |
|------|-------|---------|
| `.claude-plugin/marketplace.json` | Marketplace | Discovery, searchability, installation metadata |
| `plugins/*/\.claude-plugin/plugin.json` | Plugin | Runtime capability registration, path declarations |
| `plugins/*/commands/*.md` | Command | Slash command specifications, argument parsing |
| `plugins/*/skills/*/SKILL.md` | Skill | Workflow orchestration, phase definitions |

This separation enables:
- A single marketplace entry to list multiple plugins
- A single plugin to expose multiple commands and skills
- Commands and skills to be independently versioned and documented

See [Marketplace Registration](#2.1) for marketplace-level configuration and [The /decompile Command](#3.1) for command-level specifications.

**Sources**: [README.md:103-129]()

---

## Validation and Error Handling

### Common Configuration Errors

| Error Type | Symptom | Cause | Resolution |
|------------|---------|-------|------------|
| **Missing Required Field** | Plugin fails to load | `name`, `version`, `skills`, or `commands` field absent | Add the required field to `plugin.json` |
| **Invalid Path** | Commands/skills not found | Path does not exist relative to plugin root | Verify directory structure matches declarations |
| **Name Mismatch** | Plugin not installable | `plugin.json` name ≠ directory name | Rename directory or update `name` field |
| **No SKILL.md** | Skill not registered | Skills directory exists but contains no `SKILL.md` | Create `SKILL.md` in skill subdirectory |
| **No Command Files** | No slash commands available | Commands directory is empty | Create at least one `.md` file in `commands/` |

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

### Validation Checklist

Before deploying a plugin, verify:

1. ✅ `plugin.json` exists at `.claude-plugin/plugin.json` within the plugin directory
2. ✅ `name` field matches the plugin directory name
3. ✅ `skills` path points to an existing directory
4. ✅ `commands` path points to an existing directory
5. ✅ At least one subdirectory under `skills/` contains a `SKILL.md` file
6. ✅ At least one `.md` file exists in the `commands/` directory
7. ✅ All referenced paths use forward slashes, even on Windows
8. ✅ JSON syntax is valid (no trailing commas, proper escaping)

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13](), [README.md:103-129]()

---

## Summary

The `plugin.json` manifest at [plugins/android-reverse-engineering/.claude-plugin/plugin.json]() serves as the runtime contract between the android-reverse-engineering plugin and Claude Code. It declares metadata, search keywords, and relative paths to commands and skills. The directory structure follows strict conventions:

- **Commands**: Each `.md` file in `commands/` defines one slash command
- **Skills**: Each subdirectory in `skills/` with a `SKILL.md` file defines one workflow
- **Paths**: All paths are relative to the plugin root directory

This two-level organization (plugin.json → commands/skills) enables modular capability definition while maintaining centralized metadata. The keywords array enables natural language activation, while the repository field provides traceability to source code. For marketplace-level discovery, see [Marketplace Registration](#2.1). For the workflow orchestrated by `SKILL.md`, see [Five-Phase Workflow](#4).

**Sources**: [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13](), [README.md:103-129]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/commands/decompile.md](plugins/android-reverse-engineering/commands/decompile.md)

</details>



This document provides a comprehensive guide for end users on how to interact with the android-reverse-engineering-skill. It covers the three primary interaction methods: slash commands, natural language prompts, and manual script execution. For details on the underlying workflow phases, see [Five-Phase Workflow](#4). For technical implementation details of the scripts, see [Implementation Scripts](#5).

## Interaction Model Overview

The skill supports three interfaces, each suited to different user needs and experience levels:

| Interface | Best For | Entry Point | Automation Level |
|-----------|----------|-------------|------------------|
| **Slash Command** | Quick decompilation with guided workflow | `/decompile <file>` | High - fully orchestrated |
| **Natural Language** | Conversational exploration and iterative analysis | Free-form prompts | High - context-aware |
| **Manual Scripts** | Direct control, debugging, CI/CD integration | `bash scripts/*.sh` | Low - explicit control |

All three interfaces ultimately execute the same underlying shell scripts, but differ in orchestration and user guidance.

**Sources:** [README.md:51-99](), [plugins/android-reverse-engineering/commands/decompile.md:1-88]()

---

## Interface Architecture

The following diagram shows how user input flows through the three interface layers to the execution layer:

```mermaid
graph TB
    subgraph UserLayer["User Input Layer"]
        SlashCmd["/decompile app.apk"]
        NaturalLang["Natural Language:<br/>\"Decompile this APK\"<br/>\"Extract API endpoints\"<br/>\"Trace login flow\""]
        DirectBash["bash scripts/decompile.sh app.apk"]
    end
    
    subgraph CommandDef["Command Definition Layer"]
        DecompileMD["commands/decompile.md<br/>user-invocable: true<br/>argument-hint: file path"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        SKILLMD["SKILL.md<br/>5-Phase Workflow"]
        Interactive["Interactive Prompts:<br/>- Install optional deps?<br/>- Choose engine?<br/>- Proceed with degraded mode?"]
    end
    
    subgraph Scripts["Script Execution Layer"]
        CheckDeps["check-deps.sh<br/>Verify tools"]
        InstallDep["install-dep.sh<br/>Install missing tools"]
        Decompile["decompile.sh<br/>Execute decompilers"]
        FindAPI["find-api-calls.sh<br/>Search patterns"]
    end
    
    subgraph Outputs["Output Files"]
        Sources["output/sources/<br/>Decompiled Java"]
        Resources["output/resources/<br/>Decoded XML/assets"]
        APIDocs["API documentation<br/>grep results"]
    end
    
    SlashCmd --> DecompileMD
    NaturalLang --> DecompileMD
    DecompileMD --> SKILLMD
    
    DirectBash --> Scripts
    
    SKILLMD --> Interactive
    SKILLMD --> Scripts
    Interactive -.->|user responds| SKILLMD
    
    CheckDeps --> InstallDep
    InstallDep -.->|retry| CheckDeps
    
    Scripts --> Outputs
```

**Diagram: User Interface Flow to Execution**

The diagram shows three entry points converging at the orchestration layer. The slash command and natural language interfaces go through `commands/decompile.md` and `SKILL.md` for orchestration, while direct bash execution bypasses orchestration for explicit control.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:1-88](), [README.md:51-99]()

---

## Slash Command Interface

### Basic Invocation

The `/decompile` command is the primary user-facing interface, defined in [plugins/android-reverse-engineering/commands/decompile.md:1-88]().

```bash
/decompile path/to/app.apk
```

The command accepts a file path argument but can also be invoked without arguments, prompting for the file path interactively.

**Command Metadata:**
- **user-invocable:** `true`
- **argument-hint:** `<path to APK, XAPK, JAR, or AAR file>`
- **argument:** `path to APK, XAPK, JAR, or AAR file (optional)`
- **allowed-tools:** `Bash, Read, Glob, Grep, Write, Edit`

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:1-11]()

### Supported File Types

The command automatically detects and handles multiple file formats:

| Format | Extension | Auto-Detection | Special Handling |
|--------|-----------|----------------|------------------|
| Android Package | `.apk` | Yes | Native jadx support, resource decoding |
| Android Bundle | `.xapk` | Yes | Auto-extracts split APKs |
| Java Archive | `.jar` | Yes | Direct decompilation |
| Android Library | `.aar` | Yes | Treated as JAR after extraction |
| Dalvik Executable | `.dex` | Yes | Requires dex2jar for Fernflower |

**Sources:** [README.md:7](), [plugins/android-reverse-engineering/commands/decompile.md:46-56]()

### Workflow Steps

The command executes a structured workflow as defined in [plugins/android-reverse-engineering/commands/decompile.md:13-88]():

#### Step 1: File Path Resolution
If no argument provided, prompts user for the file path.

#### Step 2: Dependency Verification
Runs `check-deps.sh` and parses output for:
- `INSTALL_REQUIRED:` - blocks execution until installed
- `INSTALL_OPTIONAL:` - prompts user for installation

The script auto-detects the OS and package manager, installing to `~/.local/` when possible to avoid requiring sudo privileges. If sudo is needed but unavailable, the script exits with code 2 and prints manual installation instructions.

#### Step 3: Decompilation
Engine selection is automatic based on input type:

```bash
# APK/XAPK (default: jadx for native resource support)
bash scripts/decompile.sh app.apk

# JAR/AAR with Fernflower available (better Java output)
bash scripts/decompile.sh --engine fernflower library.jar

# Obfuscated app (enable deobfuscation)
bash scripts/decompile.sh --deobf app.apk

# Quality comparison mode (run both engines)
bash scripts/decompile.sh --engine both app.apk
```

#### Step 4: Structure Analysis
After decompilation, the command:
1. Reads `AndroidManifest.xml` from `output/resources/`
2. For XAPK, reviews `xapk-manifest.json` to understand split structure
3. Lists top-level package structure
4. Identifies main Activity, Application class, and architecture pattern
5. Reports summary to user

#### Step 5: Next Steps Suggestions
The command suggests follow-up actions:
- Trace call flows from Activities to API calls
- Extract all HTTP endpoints
- Analyze specific classes or features
- Re-decompile with comparison mode if warnings occurred

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:13-87]()

### Command Environment

The command uses the `${CLAUDE_PLUGIN_ROOT}` environment variable to locate scripts:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/check-deps.sh
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/install-dep.sh jadx
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh <file>
```

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:23-66]()

---

## Natural Language Interface

### Activation Phrases

The skill activates on phrases related to Android reverse engineering, decompilation, and API analysis. Example prompts from [README.md:61-69]():

| Intent | Example Phrases |
|--------|----------------|
| **Decompilation** | "Decompile this APK"<br/>"Reverse engineer this Android app"<br/>"Analyze this AAR library" |
| **API Extraction** | "Extract API endpoints from this app"<br/>"Find all HTTP calls in the decompiled code"<br/>"Document the REST APIs this app uses" |
| **Call Flow Tracing** | "Follow the call flow from LoginActivity"<br/>"Trace how the app handles authentication"<br/>"Show me the path from UI to network calls" |
| **Architecture Analysis** | "Analyze the app structure"<br/>"What architecture pattern does this app use?"<br/>"Show me the package organization" |

### Natural Language to Code Mapping

The following diagram shows how natural language intents map to specific script executions:

```mermaid
graph LR
    subgraph NL["Natural Language Prompts"]
        Decompile["\"Decompile this APK\""]
        ExtractAPI["\"Extract API endpoints\""]
        TraceFlow["\"Follow call flow from LoginActivity\""]
        FindRetrofit["\"Find Retrofit endpoints\""]
        AnalyzeAuth["\"How does it authenticate?\""]
    end
    
    subgraph Scripts["Script Execution"]
        DecompileSH["decompile.sh"]
        FindAPISH["find-api-calls.sh"]
    end
    
    subgraph Flags["Script Arguments"]
        DefaultEngine["(default engine: jadx)"]
        RetrofitFlag["--retrofit"]
        OkHttpFlag["--okhttp"]
        URLsFlag["--urls"]
        AuthFlag["--auth"]
        AllFlag["(no flags = all patterns)"]
    end
    
    subgraph Outputs["Results"]
        SourceCode["output/sources/<br/>Decompiled Java"]
        RetrofitAPIs["Retrofit interfaces<br/>with @GET/@POST"]
        OkHttpCalls["OkHttpClient.newCall()<br/>Request.Builder()"]
        HardcodedURLs["Hardcoded URL strings"]
        AuthPatterns["Authorization headers<br/>token patterns"]
    end
    
    Decompile --> DecompileSH
    DecompileSH --> DefaultEngine
    DefaultEngine --> SourceCode
    
    ExtractAPI --> FindAPISH
    FindRetrofit --> FindAPISH
    FindAPISH --> RetrofitFlag
    FindAPISH --> OkHttpFlag
    FindAPISH --> URLsFlag
    FindAPISH --> AuthFlag
    FindAPISH --> AllFlag
    
    TraceFlow --> SourceCode
    AnalyzeAuth --> FindAPISH
    AnalyzeAuth --> AuthFlag
    
    RetrofitFlag --> RetrofitAPIs
    OkHttpFlag --> OkHttpCalls
    URLsFlag --> HardcodedURLs
    AuthFlag --> AuthPatterns
    AllFlag --> RetrofitAPIs
    AllFlag --> OkHttpCalls
    AllFlag --> HardcodedURLs
    AllFlag --> AuthPatterns
```

**Diagram: Natural Language Intent Mapping to Script Execution**

This diagram illustrates how conversational prompts translate to specific script invocations with appropriate flags. The natural language interface provides a more exploratory, iterative workflow compared to the direct slash command.

**Sources:** [README.md:61-69]()

### Context Awareness

The natural language interface maintains context across interactions:

```
User: "Decompile app.apk"
System: [runs decompile.sh, shows structure analysis]

User: "Extract all API endpoints"
System: [runs find-api-calls.sh on previously decompiled output/sources/]

User: "Show me only Retrofit interfaces"
System: [runs find-api-calls.sh --retrofit output/sources/]

User: "Trace from LoginActivity to API calls"
System: [uses grep/analysis on output/sources/ to follow call chain]
```

The system remembers the output directory from previous decompilation and applies subsequent commands to that output without requiring the user to specify paths repeatedly.

**Sources:** [README.md:61-69]()

---

## Manual Script Execution

### Direct Bash Usage

Advanced users can execute scripts directly for precise control or integration into automation workflows:

```bash
# Navigate to script directory
cd plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/

# Check dependencies
bash check-deps.sh

# Install specific dependency
bash install-dep.sh jadx
bash install-dep.sh vineflower

# Decompile with specific options
bash decompile.sh app.apk
bash decompile.sh --engine fernflower library.jar
bash decompile.sh --engine both --deobf app.apk

# API extraction
bash find-api-calls.sh output/sources/
bash find-api-calls.sh output/sources/ --retrofit
bash find-api-calls.sh output/sources/ --urls
```

**Sources:** [README.md:71-99]()

### Script Locations and Purposes

| Script | Location | Purpose | Exit Codes |
|--------|----------|---------|------------|
| `check-deps.sh` | `scripts/check-deps.sh` | Verify tool availability | 0: all ok, 1: missing required, 2: missing optional |
| `install-dep.sh` | `scripts/install-dep.sh` | Install dependencies | 0: success, 1: failure, 2: manual install needed |
| `decompile.sh` | `scripts/decompile.sh` | Execute decompilers | 0: success, 1: failure |
| `find-api-calls.sh` | `scripts/find-api-calls.sh` | Pattern-based API search | 0: success, 1: failure |

**Sources:** [README.md:71-99]()

### Script Arguments and Options

#### decompile.sh Options

```bash
decompile.sh [OPTIONS] <input-file>

OPTIONS:
  --engine <jadx|fernflower|both>  # Decompiler selection (default: jadx)
  --deobf                          # Enable deobfuscation/renaming
  -o, --output <dir>               # Output directory (default: ./output)
  --no-res                         # Skip resource decoding (jadx only)
  --no-src                         # Skip source decompilation (jadx only)
```

#### find-api-calls.sh Options

```bash
find-api-calls.sh <sources-dir> [OPTIONS]

OPTIONS:
  --retrofit     # Search only Retrofit interface definitions
  --okhttp       # Search only OkHttp client usage
  --volley       # Search only Volley request patterns
  --urls         # Search only hardcoded URL strings
  --auth         # Search only authentication/authorization patterns
  (no flags)     # Search all patterns
```

**Sources:** [README.md:71-99]()

### When to Use Manual Execution

Manual script execution is preferred for:

| Scenario | Reason |
|----------|--------|
| **CI/CD Integration** | Reproducible, scriptable commands |
| **Batch Processing** | Loop through multiple APKs |
| **Debugging** | Direct stderr/stdout observation |
| **Custom Pipelines** | Chain with other tools (grep, jq, etc.) |
| **Offline Analysis** | No Claude Code runtime required |
| **Automated Testing** | Verify decompilation in test suites |

Example batch processing:

```bash
#!/bin/bash
for apk in *.apk; do
  echo "Processing $apk..."
  bash decompile.sh "$apk" -o "output/${apk%.apk}"
  bash find-api-calls.sh "output/${apk%.apk}/sources" --retrofit > "${apk%.apk}_apis.txt"
done
```

**Sources:** [README.md:71-99]()

---

## Output Structure and Navigation

### Standard Output Directory Layout

All interfaces produce outputs in a consistent directory structure:

```
output/
├── sources/               # Decompiled Java source code
│   ├── com/
│   ├── androidx/
│   └── ...
├── resources/             # Decoded Android resources (jadx only)
│   ├── AndroidManifest.xml
│   ├── res/
│   │   ├── layout/
│   │   ├── values/
│   │   └── drawable/
│   └── assets/
├── xapk-manifest.json     # XAPK structure (if input was XAPK)
└── deobf-mapping.txt      # Rename mappings (if --deobf used)
```

For comparison mode (`--engine both`):

```
output/
├── jadx/
│   ├── sources/
│   └── resources/
└── fernflower/
    └── sources/
```

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:70-74]()

### File Types in Output

| Path Pattern | Content Type | Usage |
|--------------|--------------|-------|
| `sources/**/*.java` | Decompiled Java source | Code analysis, API extraction |
| `resources/AndroidManifest.xml` | App manifest | Entry points, permissions, components |
| `resources/res/layout/*.xml` | UI layouts | UI component identification |
| `resources/res/values/strings.xml` | String resources | API endpoints, error messages |
| `deobf-mapping.txt` | Rename mappings | Obfuscation reverse mapping |
| `xapk-manifest.json` | Split APK structure | Multi-APK coordination |

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:70-74]()

---

## Interactive Prompts and Decision Points

### Dependency Installation Flow

The workflow includes several interactive decision points as defined in [plugins/android-reverse-engineering/commands/decompile.md:22-42]():

```mermaid
stateDiagram-v2
    [*] --> RunCheckDeps: "User invokes /decompile"
    
    RunCheckDeps --> ParseOutput: "Execute check-deps.sh"
    ParseOutput --> RequiredMissing: "INSTALL_REQUIRED found"
    ParseOutput --> OptionalMissing: "INSTALL_OPTIONAL found"
    ParseOutput --> AllPresent: "All dependencies OK"
    
    RequiredMissing --> AutoInstall: "Run install-dep.sh"
    AutoInstall --> InstallSuccess: "Exit code 0"
    AutoInstall --> InstallFailed: "Exit code 1"
    AutoInstall --> ManualNeeded: "Exit code 2 (sudo required)"
    
    InstallSuccess --> RunCheckDeps: "Re-verify"
    InstallFailed --> StopExecution: "Fatal error"
    ManualNeeded --> ShowInstructions: "Display manual steps"
    ShowInstructions --> StopExecution: "User must install manually"
    
    OptionalMissing --> PromptUser: "Ask user: Install X?"
    PromptUser --> InstallOptional: "User accepts"
    PromptUser --> ProceedDegraded: "User declines"
    
    InstallOptional --> RunCheckDeps: "Re-verify after install"
    ProceedDegraded --> ProceedToDecompile: "Continue without optional tools"
    
    AllPresent --> ProceedToDecompile: "All checks passed"
    ProceedToDecompile --> [*]
    StopExecution --> [*]
    
    note right of AutoInstall
        Tries system package manager first
        Falls back to local install (~/.local/)
        Avoids sudo when possible
    end note
    
    note right of OptionalMissing
        Recommended but not required:
        - vineflower (better Java output)
        - dex2jar (for Fernflower on APK)
    end note
```

**Diagram: Dependency Installation Decision Flow**

This state diagram shows the branching logic during dependency verification. Required dependencies block execution, while optional dependencies prompt the user for a decision.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:22-42]()

### Engine Selection Logic

The workflow suggests engines based on input type and tool availability:

| Input Type | Preferred Engine | Reason | Fallback |
|------------|------------------|--------|----------|
| `.apk` | `jadx` | Native resource support, no conversion needed | N/A |
| `.xapk` | `jadx` | Auto-extracts, handles splits | N/A |
| `.jar` | `fernflower` | Better Java output quality | `jadx` |
| `.aar` | `fernflower` | Better Java output quality | `jadx` |
| Obfuscated | `jadx --deobf` | Built-in deobfuscation | `both` for comparison |
| Warnings | `both` | Quality comparison | N/A |

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:46-62]()

### User Response Patterns

The orchestrated workflow (slash command and natural language) includes prompts at key decision points:

```
System: "Optional dependency vineflower is missing. This provides better Java output 
         quality for JAR/AAR files. Install it? (y/n)"
User: "y"
System: [runs install-dep.sh vineflower]

System: "jadx produced 15 warnings during decompilation. Would you like to re-run 
         with Fernflower for comparison? (y/n)"
User: "y"
System: [runs decompile.sh --engine both]

System: "Decompilation complete. What would you like to do next?
         1. Trace call flows
         2. Extract API endpoints
         3. Analyze specific classes
         4. Re-decompile with deobfuscation"
User: "2"
System: [runs find-api-calls.sh]
```

Manual script execution bypasses all prompts—users must specify all options explicitly.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:40-86]()

---

## Common Usage Workflows

### Workflow 1: Basic APK Decompilation

```bash
# Slash command
/decompile myapp.apk

# Natural language
"Decompile myapp.apk"

# Manual
bash scripts/decompile.sh myapp.apk
```

**Expected output location:** `output/sources/` and `output/resources/`

**Sources:** [README.md:54-57]()

### Workflow 2: High-Quality JAR Analysis

```bash
# Slash command (will auto-suggest fernflower if available)
/decompile library.jar

# Natural language
"Analyze this JAR with the best decompiler"

# Manual
bash scripts/decompile.sh --engine fernflower library.jar
```

**Expected output location:** `output/sources/`

**Sources:** [README.md:89-90](), [plugins/android-reverse-engineering/commands/decompile.md:53-56]()

### Workflow 3: Obfuscated App Analysis

```bash
# Slash command (system will detect obfuscation and suggest --deobf)
/decompile obfuscated-app.apk

# Natural language
"Decompile this obfuscated APK and try to deobfuscate it"

# Manual
bash scripts/decompile.sh --deobf obfuscated-app.apk
```

**Expected output:** `output/deobf-mapping.txt` with rename mappings

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:63-67](), [README.md:93]()

### Workflow 4: Engine Comparison

```bash
# Slash command
/decompile app.apk
# (if warnings occur, system will suggest comparison mode)

# Natural language
"Decompile with both jadx and Fernflower so I can compare"

# Manual
bash scripts/decompile.sh --engine both app.apk
```

**Expected output:** `output/jadx/sources/` and `output/fernflower/sources/`

**Sources:** [README.md:92-93]()

### Workflow 5: XAPK Bundle Processing

```bash
# Any interface auto-detects XAPK and extracts
/decompile app-bundle.xapk

# System automatically:
# 1. Extracts XAPK to temp directory
# 2. Decompiles each split APK
# 3. Creates xapk-manifest.json
# 4. Organizes outputs by split
```

**Expected output:** Multiple APK outputs with `xapk-manifest.json` describing structure

**Sources:** [README.md:86-87](), [plugins/android-reverse-engineering/commands/decompile.md:48-50]()

### Workflow 6: Focused API Extraction

```bash
# After decompilation, extract only Retrofit APIs
bash scripts/find-api-calls.sh output/sources/ --retrofit

# Extract only hardcoded URLs
bash scripts/find-api-calls.sh output/sources/ --urls

# Extract authentication patterns
bash scripts/find-api-calls.sh output/sources/ --auth

# Extract everything
bash scripts/find-api-calls.sh output/sources/
```

**Expected output:** stdout with file paths and matching lines

**Sources:** [README.md:95-98]()

### Workflow 7: Iterative Exploration

```
User: "Decompile myapp.apk"
System: [Phase 1-3 complete, shows structure summary]

User: "What APIs does it use?"
System: [Runs Phase 5, shows Retrofit/OkHttp patterns]

User: "Trace the login flow"
System: [Phase 4, traces from LoginActivity through ViewModel to API]

User: "The code is hard to read, try deobfuscating"
System: [Re-runs decompile.sh --deobf, updates output]

User: "Compare jadx and Fernflower output for MainActivity"
System: [Re-runs with --engine both, shows side-by-side]
```

This conversational pattern is unique to the natural language interface and illustrates iterative refinement.

**Sources:** [README.md:61-69](), [plugins/android-reverse-engineering/commands/decompile.md:79-86]()

---

## Understanding Script Output

### check-deps.sh Output Format

```
REQUIRED:java - OK - /usr/bin/java - openjdk 17.0.9
REQUIRED:jadx - OK - /usr/local/bin/jadx - jadx 1.4.7
OPTIONAL:vineflower - NOT_FOUND
OPTIONAL:dex2jar - OK - /usr/local/bin/d2j-dex2jar.sh
INSTALL_OPTIONAL:vineflower
```

**Parsing rules:**
- `REQUIRED:` lines must all show `OK` to proceed
- `NOT_FOUND` on `REQUIRED:` triggers installation
- `INSTALL_OPTIONAL:` lines are prompts for user decision
- `INSTALL_REQUIRED:` lines (not shown) indicate blocking failures

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:22-29]()

### decompile.sh Output Structure

```
Detecting input type: APK
Using engine: jadx
Running jadx on myapp.apk...
INFO: loading APK...
INFO: processing classes...
INFO: decompiling 1234 classes
WARN: Inconsistent code attribute in method MainActivity.onCreate()
INFO: generating resources...
INFO: done

Output written to: output/
  - Sources: output/sources/
  - Resources: output/resources/
  - Manifest: output/resources/AndroidManifest.xml
```

**Key indicators:**
- `WARN:` lines suggest comparison mode may be beneficial
- Final `Output written to:` section shows locations
- Exit code 0 = success, non-zero = failure

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:44-67]()

### find-api-calls.sh Output Format

```
=== Retrofit Interface Definitions ===
output/sources/com/example/api/UserService.java:15:    @GET("users/{id}")
output/sources/com/example/api/UserService.java:16:    Call<User> getUser(@Path("id") String userId);
output/sources/com/example/api/AuthService.java:22:    @POST("auth/login")
output/sources/com/example/api/AuthService.java:23:    Call<Token> login(@Body LoginRequest request);

=== OkHttp Requests ===
output/sources/com/example/network/LegacyClient.java:45:    Request request = new Request.Builder()
output/sources/com/example/network/LegacyClient.java:46:        .url("https://api.example.com/v1/status")

=== Hardcoded URLs ===
output/sources/com/example/Constants.java:10:    public static final String BASE_URL = "https://api.example.com/";
output/sources/com/example/Config.java:25:    String endpoint = "https://logging.example.com/events";
```

**Format:** `<file>:<line>:<content>`

This format is grep-compatible and can be piped to other tools.

**Sources:** [README.md:95-98]()

---

## Error Handling and Troubleshooting

### Common Error Scenarios

| Error Message | Cause | Resolution |
|---------------|-------|------------|
| `INSTALL_REQUIRED:java` | Java not installed | Run `install-dep.sh java` or install manually |
| `INSTALL_REQUIRED:jadx` | jadx not found | Run `install-dep.sh jadx` |
| `Cannot find input file` | File path incorrect | Verify file exists, use absolute path |
| `dex2jar not found (required for Fernflower on APK)` | Missing optional dependency | Install dex2jar or switch to jadx |
| `exit code 2` from install script | sudo required but unavailable | Follow printed manual instructions |
| `Decompilation failed` | Corrupted APK or unsupported format | Try with `--engine both`, check file integrity |

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:32-42]()

### Degraded Mode Operation

If optional dependencies are missing, the system can still operate with reduced capabilities:

| Missing Tool | Impact | Workaround |
|-------------|---------|------------|
| `vineflower` | Lower Java output quality for JAR/AAR | Use jadx, which is required |
| `dex2jar` | Cannot use Fernflower on APK/DEX | Use jadx for APK files |
| `apktool` | No standalone resource decoding | jadx decodes resources during decompilation |
| `adb` | Cannot pull APKs from device | Obtain APK by other means |

The workflow proceeds with available tools, warning the user about limitations.

**Sources:** [README.md:13-22](), [plugins/android-reverse-engineering/commands/decompile.md:40-42]()

### Debug Mode: Manual Script Inspection

When troubleshooting, users can enable bash debug mode:

```bash
bash -x scripts/decompile.sh app.apk
```

This prints each command before execution, showing:
- Environment variables (`${CLAUDE_PLUGIN_ROOT}`)
- Conditional branches taken
- Actual command-line arguments passed to tools
- Exit codes from subprocesses

**Sources:** [README.md:71-99]()

---

## Summary

The android-reverse-engineering-skill provides three complementary interfaces:

1. **Slash commands** (`/decompile`) offer guided, fully-orchestrated workflows ideal for quick analysis
2. **Natural language prompts** enable conversational, iterative exploration with context awareness
3. **Manual script execution** provides explicit control for automation, debugging, and CI/CD integration

All interfaces execute the same underlying scripts ([scripts/check-deps.sh](), [scripts/install-dep.sh](), [scripts/decompile.sh](), [scripts/find-api-calls.sh]()) but differ in orchestration and user interaction patterns. Outputs are consistently structured in the `output/` directory regardless of interface used.

For details on how these interfaces map to the internal workflow phases, see [Five-Phase Workflow](#4). For technical implementation of the scripts, see [Implementation Scripts](#5).

**Sources:** [README.md:51-99](), [plugins/android-reverse-engineering/commands/decompile.md:1-88]()

---

# Page: The /decompile Command

# The /decompile Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/commands/decompile.md](plugins/android-reverse-engineering/commands/decompile.md)

</details>



## Purpose and Scope

The `/decompile` command is the primary user-facing interface for the android-reverse-engineering-skill plugin. It provides a slash command interface within Claude Code that orchestrates the complete decompilation and initial analysis workflow for Android applications and Java archives.

This page documents the command's definition, metadata, arguments, options, and step-by-step execution flow. For information about the underlying five-phase workflow that this command invokes, see [Five-Phase Workflow](#4). For natural language alternatives to the slash command syntax, see [Natural Language Interface](#3.2). For direct script execution bypassing the command layer, see [Manual Script Execution](#3.3).

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:1-88]()

---

## Command Definition and Metadata

The `/decompile` command is defined in [plugins/android-reverse-engineering/commands/decompile.md:1-88]() with YAML frontmatter that specifies its configuration:

| Metadata Field | Value | Purpose |
|----------------|-------|---------|
| `allowed-tools` | `Bash, Read, Glob, Grep, Write, Edit` | Defines which Claude Code tools the command can invoke |
| `description` | `Decompile an Android APK/XAPK/JAR/AAR and analyze its structure` | User-visible command description |
| `user-invocable` | `true` | Marks command as accessible via slash syntax |
| `argument-hint` | `<path to APK, XAPK, JAR, or AAR file>` | Displayed to users when typing the command |
| `argument` | `path to APK, XAPK, JAR, or AAR file (optional)` | Formal argument specification |

```mermaid
graph TB
    subgraph "Command Definition File"
        CmdFile["commands/decompile.md"]
        Frontmatter["YAML Frontmatter<br/>Lines 1-7"]
        Instructions["Markdown Instructions<br/>Lines 9-88"]
    end
    
    subgraph "Metadata Fields"
        UserInvocable["user-invocable: true"]
        ArgHint["argument-hint: path to file"]
        AllowedTools["allowed-tools: Bash, Read, Glob, Grep, Write, Edit"]
        Description["description: Decompile an Android..."]
    end
    
    subgraph "Claude Code Runtime"
        SlashParser["Slash Command Parser"]
        ToolAccess["Tool Access Control"]
        ArgValidator["Argument Validator"]
    end
    
    CmdFile --> Frontmatter
    CmdFile --> Instructions
    
    Frontmatter --> UserInvocable
    Frontmatter --> ArgHint
    Frontmatter --> AllowedTools
    Frontmatter --> Description
    
    UserInvocable --> SlashParser
    ArgHint --> ArgValidator
    AllowedTools --> ToolAccess
    
    SlashParser --> Instructions
```

**Diagram: Command Registration and Metadata Flow**

The `user-invocable: true` field at [plugins/android-reverse-engineering/commands/decompile.md:4]() enables the command to be triggered via the `/decompile` slash syntax. The `argument` field at [plugins/android-reverse-engineering/commands/decompile.md:6]() specifies that the file path is optional—if not provided, the workflow prompts the user interactively.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:1-7]()

---

## Command Syntax

The basic syntax for invoking the command is:

```bash
/decompile [path-to-file]
```

Where `path-to-file` is an optional argument pointing to:
- APK files (Android packages)
- XAPK files (bundle archives)
- JAR files (Java archives)
- AAR files (Android library archives)

### Syntax Variants

**With explicit file path:**
```bash
/decompile path/to/app.apk
/decompile downloads/bundle.xapk
/decompile library.aar
/decompile app.jar
```

**Without file path (interactive mode):**
```bash
/decompile
```
The workflow will prompt: "Please provide the path to the APK, XAPK, JAR, or AAR file you want to decompile."

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:5-6](), [plugins/android-reverse-engineering/commands/decompile.md:17-19]()

---

## Five-Step Execution Flow

The command executes a structured five-step workflow defined in [plugins/android-reverse-engineering/commands/decompile.md:15-87](). Each step has specific responsibilities and decision points.

```mermaid
stateDiagram-v2
    [*] --> Step1_GetFile
    
    state "Step 1: Get Target File" as Step1_GetFile {
        [*] --> CheckArg
        CheckArg --> UseArg: "Argument provided"
        CheckArg --> PromptUser: "No argument"
        PromptUser --> ValidatePath
        UseArg --> ValidatePath
        ValidatePath --> [*]
    }
    
    state "Step 2: Check and Install Dependencies" as Step2_Deps {
        [*] --> RunCheckDeps
        RunCheckDeps --> ParseOutput
        ParseOutput --> CheckRequired: "Parse INSTALL_REQUIRED"
        ParseOutput --> CheckOptional: "Parse INSTALL_OPTIONAL"
        
        CheckRequired --> InstallRequired: "Missing required"
        InstallRequired --> RerunCheck
        CheckRequired --> CheckOptional: "All present"
        
        CheckOptional --> PromptOptional: "Missing optional"
        PromptOptional --> InstallOptional: "User accepts"
        PromptOptional --> ProceedWithout: "User declines"
        InstallOptional --> RerunCheck
        
        RerunCheck --> ParseOutput
        CheckOptional --> [*]: "Ready"
        ProceedWithout --> [*]: "Degraded mode"
    }
    
    state "Step 3: Decompile" as Step3_Decompile {
        [*] --> DetectFormat
        DetectFormat --> RouteAPK: "APK/XAPK"
        DetectFormat --> RouteJAR: "JAR/AAR"
        
        RouteAPK --> UseJADX: "Default engine"
        RouteJAR --> CheckFernAvail
        CheckFernAvail --> UseFern: "Fernflower available"
        CheckFernAvail --> UseJADX: "Not available"
        
        UseJADX --> CheckObfusc
        UseFern --> CheckObfusc
        CheckObfusc --> AddDeobfFlag: "Obfuscated"
        CheckObfusc --> Execute: "Clean"
        AddDeobfFlag --> Execute
        
        Execute --> CheckWarnings
        CheckWarnings --> OfferBoth: "Warnings present"
        CheckWarnings --> [*]: "Success"
        OfferBoth --> RunBoth: "User accepts"
        RunBoth --> [*]
        OfferBoth --> [*]: "User declines"
    }
    
    state "Step 4: Analyze Structure" as Step4_Analyze {
        [*] --> ReadManifest
        ReadManifest --> CheckXAPK
        CheckXAPK --> ReadXAPKMeta: "XAPK input"
        CheckXAPK --> ListPackages: "Single file"
        ReadXAPKMeta --> ListPackages
        ListPackages --> IdentifyMain
        IdentifyMain --> DetectArch
        DetectArch --> GenerateSummary
        GenerateSummary --> [*]
    }
    
    state "Step 5: Offer Next Steps" as Step5_NextSteps {
        [*] --> SuggestTrace
        SuggestTrace --> SuggestAPI
        SuggestAPI --> SuggestSpecific
        SuggestSpecific --> SuggestRedecompile
        SuggestRedecompile --> [*]
    }
    
    Step1_GetFile --> Step2_Deps: "File validated"
    Step2_Deps --> Step3_Decompile: "Dependencies OK"
    Step2_Deps --> ErrorExit: "Required missing + install failed"
    Step3_Decompile --> Step4_Analyze: "Decompilation complete"
    Step4_Analyze --> Step5_NextSteps: "Analysis complete"
    Step5_NextSteps --> [*]
    
    ErrorExit --> [*]
    
    note right of Step2_Deps
        Scripts:
        check-deps.sh
        install-dep.sh
    end note
    
    note right of Step3_Decompile
        Scripts:
        decompile.sh
        Tools:
        jadx, fernflower, dex2jar
    end note
```

**Diagram: Five-Step Command Execution State Machine**

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:15-87]()

---

## Step 1: Target File Resolution

The command begins by determining which file to decompile. The logic is defined at [plugins/android-reverse-engineering/commands/decompile.md:17-19]().

**File Path Sources:**

1. **Command argument**: If provided via `/decompile path/to/file.apk`, the path is used directly
2. **Interactive prompt**: If no argument is provided, the command asks: "What is the path to the APK, XAPK, JAR, or AAR file you want to decompile?"

**Supported file extensions:**
- `.apk` - Android Package
- `.xapk` - Bundle archive (multiple APKs)
- `.jar` - Java Archive
- `.aar` - Android Archive (library format)

The command does not validate file existence at this stage—validation occurs when the decompilation script executes.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:17-19]()

---

## Step 2: Dependency Verification and Installation

The second step ensures all required and optional tools are available. The workflow is defined at [plugins/android-reverse-engineering/commands/decompile.md:21-42]().

### Dependency Check Execution

The command executes:
```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/check-deps.sh
```

This script is documented in detail at [Dependency Verification](#5.1). The command parses the script's stdout looking for two types of output lines:

| Output Line Pattern | Meaning | Action Required |
|---------------------|---------|-----------------|
| `INSTALL_REQUIRED:java` | Java JDK missing (blocks workflow) | Must install before proceeding |
| `INSTALL_REQUIRED:jadx` | jadx missing (blocks workflow) | Must install before proceeding |
| `INSTALL_OPTIONAL:vineflower` | Vineflower missing (enhances quality) | Prompt user to install |
| `INSTALL_OPTIONAL:dex2jar` | dex2jar missing (enables Fernflower on APK) | Prompt user to install |

```mermaid
graph TB
    CheckScript["check-deps.sh"]
    
    subgraph "Required Dependencies"
        JavaCheck["command -v java"]
        JADXCheck["command -v jadx"]
    end
    
    subgraph "Optional Dependencies"
        VineCheck["command -v vineflower"]
        Dex2JarCheck["command -v d2j-dex2jar"]
        ApktoolCheck["command -v apktool"]
        ADBCheck["command -v adb"]
    end
    
    subgraph "Output Parsing"
        RequiredMissing["INSTALL_REQUIRED: lines"]
        OptionalMissing["INSTALL_OPTIONAL: lines"]
    end
    
    subgraph "Installation Flow"
        InstallScript["install-dep.sh"]
        JavaInst["install-dep.sh java"]
        JADXInst["install-dep.sh jadx"]
        VineInst["install-dep.sh vineflower"]
        Dex2JarInst["install-dep.sh dex2jar"]
    end
    
    CheckScript --> JavaCheck
    CheckScript --> JADXCheck
    CheckScript --> VineCheck
    CheckScript --> Dex2JarCheck
    CheckScript --> ApktoolCheck
    CheckScript --> ADBCheck
    
    JavaCheck --> RequiredMissing
    JADXCheck --> RequiredMissing
    VineCheck --> OptionalMissing
    Dex2JarCheck --> OptionalMissing
    ApktoolCheck --> OptionalMissing
    ADBCheck --> OptionalMissing
    
    RequiredMissing --> JavaInst
    RequiredMissing --> JADXInst
    OptionalMissing --> VineInst
    OptionalMissing --> Dex2JarInst
    
    JavaInst --> InstallScript
    JADXInst --> InstallScript
    VineInst --> InstallScript
    Dex2JarInst --> InstallScript
```

**Diagram: Dependency Check and Installation Flow**

### Installation Process

For each missing required dependency, the command executes:
```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/install-dep.sh <tool-name>
```

As documented at [plugins/android-reverse-engineering/commands/decompile.md:33-38](), the installation script:

1. **Auto-detects OS**: Uses system package managers when available (brew, apt, dnf, pacman)
2. **Prefers user-local installation**: Installs to `~/.local/` without requiring sudo
3. **Falls back to sudo**: If system-wide installation is needed and user permits
4. **Provides manual instructions**: If sudo is unavailable or declined (exit code 2), prints exact commands for the user to run

### Optional Dependency Handling

For optional dependencies, the command at [plugins/android-reverse-engineering/commands/decompile.md:40]() prompts:

> "I found optional dependencies that can improve decompilation quality:
> - `vineflower`: Better Java code readability
> - `dex2jar`: Enables Fernflower on APK files
> 
> Would you like me to install them?"

The workflow recommends installing `vineflower` and `dex2jar` for best results but proceeds without them if the user declines.

### Verification Loop

After any installations, the command re-runs `check-deps.sh` at [plugins/android-reverse-engineering/commands/decompile.md:42](). The workflow does not proceed until all required dependencies pass verification.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:21-42]()

---

## Step 3: Decompilation Execution

The third step invokes the decompilation engine with appropriate options based on input file type and user preferences. The logic is defined at [plugins/android-reverse-engineering/commands/decompile.md:44-67]().

### Engine Selection Strategy

The command uses different default engines based on file format:

```mermaid
graph TB
    InputFile["Input File"]
    
    subgraph "Format Detection"
        CheckExt["Check file extension"]
        APKPath[".apk or .xapk"]
        JARPath[".jar or .aar"]
    end
    
    subgraph "APK/XAPK Path"
        DefaultJADX["Default: jadx engine"]
        XAPKExtract["XAPK auto-extracted"]
        ResourceSupport["Resources decoded"]
    end
    
    subgraph "JAR/AAR Path"
        CheckFern["Fernflower available?"]
        UseFern["Engine: fernflower"]
        FallbackJADX["Fallback: jadx"]
        BetterJava["Better Java quality"]
    end
    
    subgraph "Script Invocation"
        BaseCmd["decompile.sh"]
        JadxMode["decompile.sh <file>"]
        FernMode["decompile.sh --engine fernflower <file>"]
        BothMode["decompile.sh --engine both <file>"]
    end
    
    InputFile --> CheckExt
    CheckExt --> APKPath
    CheckExt --> JARPath
    
    APKPath --> DefaultJADX
    DefaultJADX --> XAPKExtract
    DefaultJADX --> ResourceSupport
    XAPKExtract --> JadxMode
    ResourceSupport --> JadxMode
    
    JARPath --> CheckFern
    CheckFern --> UseFern
    CheckFern --> FallbackJADX
    UseFern --> BetterJava
    BetterJava --> FernMode
    FallbackJADX --> JadxMode
    
    JadxMode --> BaseCmd
    FernMode --> BaseCmd
    BothMode --> BaseCmd
```

**Diagram: Decompilation Engine Selection and Routing**

### Command Variants

**APK/XAPK with jadx (default):**
```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh <file>
```

Rationale from [plugins/android-reverse-engineering/commands/decompile.md:48-51]():
- jadx handles resources natively (AndroidManifest.xml, layouts, drawables)
- XAPK files are automatically extracted
- No intermediate conversion needed

**JAR/AAR with Fernflower:**
```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh --engine fernflower <file>
```

Rationale from [plugins/android-reverse-engineering/commands/decompile.md:53-56]():
- Fernflower/Vineflower produces more readable Java output
- Only works on JAR input (requires dex2jar for APK)

**Comparison Mode:**
```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh --engine both <file>
```

Triggered when [plugins/android-reverse-engineering/commands/decompile.md:58-61]():
- jadx produces warnings during decompilation
- User requests highest quality output
- Analyst needs to compare different decompilation strategies

### Obfuscation Handling

The command detects obfuscated code through two signals:
1. User explicitly mentions obfuscation
2. Package names with single-letter identifiers detected in preliminary scan

When obfuscation is detected, the `--deobf` flag is added at [plugins/android-reverse-engineering/commands/decompile.md:63-67]():

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh --deobf <file>
```

This enables jadx's deobfuscation features (documented in [jadx Decompiler Reference](#6.2)):
- Renames obfuscated classes, methods, fields to meaningful names
- Generates `deobf-mapping.txt` with rename mappings
- Attempts to restore string and resource names

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:44-67]()

---

## Step 4: Structure Analysis

After successful decompilation, the command performs initial structural analysis as defined at [plugins/android-reverse-engineering/commands/decompile.md:69-77]().

### Analysis Tasks

```mermaid
graph TB
    DecompSuccess["Decompilation Complete"]
    
    subgraph "File System Inspection"
        FindManifest["Read AndroidManifest.xml<br/>from output/resources/"]
        CheckXAPK["Check for XAPK input"]
        ReadXAPKMeta["Read xapk-manifest.json"]
        FindBaseAPK["Locate base APK output"]
    end
    
    subgraph "Manifest Analysis"
        ParsePackage["Extract package name"]
        FindMainActivity["Find launcher Activity<br/>(MAIN + LAUNCHER intent)"]
        FindAppClass["Find Application class"]
        ListComponents["List Activities, Services,<br/>Receivers, Providers"]
    end
    
    subgraph "Package Structure"
        ListTopLevel["List top-level packages<br/>output/sources/"]
        CountClasses["Count class files"]
        IdentifyLibs["Identify third-party libraries<br/>(com.google, okhttp3, retrofit2)"]
    end
    
    subgraph "Architecture Detection"
        CheckViewModel["Scan for ViewModels<br/>(androidx.lifecycle)"]
        CheckRepo["Scan for Repository pattern"]
        CheckDI["Detect DI framework<br/>(Dagger, Hilt, Koin)"]
        CheckNetLib["Identify network library<br/>(Retrofit, OkHttp, Volley)"]
        DetermineArch["Determine architecture:<br/>MVVM, MVP, MVC, or Custom"]
    end
    
    subgraph "Summary Generation"
        GenReport["Generate summary:<br/>- Package name<br/>- Main entry points<br/>- Architecture pattern<br/>- Key libraries"]
    end
    
    DecompSuccess --> FindManifest
    DecompSuccess --> CheckXAPK
    CheckXAPK --> ReadXAPKMeta
    CheckXAPK --> FindManifest
    ReadXAPKMeta --> FindBaseAPK
    FindBaseAPK --> FindManifest
    
    FindManifest --> ParsePackage
    FindManifest --> FindMainActivity
    FindManifest --> FindAppClass
    FindManifest --> ListComponents
    
    ParsePackage --> ListTopLevel
    ListTopLevel --> CountClasses
    CountClasses --> IdentifyLibs
    
    IdentifyLibs --> CheckViewModel
    CheckViewModel --> CheckRepo
    CheckRepo --> CheckDI
    CheckDI --> CheckNetLib
    CheckNetLib --> DetermineArch
    
    DetermineArch --> GenReport
    FindMainActivity --> GenReport
    FindAppClass --> GenReport
    IdentifyLibs --> GenReport
```

**Diagram: Structure Analysis Workflow and Code Entity Discovery**

### XAPK-Specific Handling

For XAPK inputs, the command at [plugins/android-reverse-engineering/commands/decompile.md:73-74]():
1. Reads `xapk-manifest.json` from the output directory
2. Checks the base APK's output first (usually named `base.apk` or `app.apk`)
3. Reviews split APK manifests for feature modules

### Output Summary

The command generates a report containing:
- **Package name**: From `<manifest package="...">` attribute
- **Main Activity**: The Activity with `MAIN` action and `LAUNCHER` category
- **Application class**: From `<application android:name="...">` if present
- **Architecture pattern**: Based on class name patterns (ViewModels, Repositories, Presenters)
- **Top-level packages**: Organized hierarchy under the base package
- **Key libraries**: Third-party dependencies identified by package prefixes

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:69-77]()

---

## Step 5: Suggested Next Steps

The final step presents the user with actionable follow-up options defined at [plugins/android-reverse-engineering/commands/decompile.md:79-86]().

### Standard Suggestions

The command offers four categories of next actions:

| Suggestion | Command Pattern | References |
|------------|----------------|------------|
| **Trace call flows** | "I can follow the execution flow from any Activity to its API calls" | See [Phase 4: Call Flow Tracing](#4.4) |
| **Extract APIs** | "I can search for all HTTP endpoints and document them" | See [Phase 5: API Extraction](#4.5) |
| **Analyze specific classes** | "Point me to a specific class or feature to analyze" | Manual analysis |
| **Re-decompile with Fernflower** | If jadx output has warnings, offer `--engine both` | Comparison mode |

### Conditional Suggestions

**If jadx warnings were present** at [plugins/android-reverse-engineering/commands/decompile.md:85]():
> "I noticed jadx produced some warnings. Would you like me to re-run with Fernflower for comparison? This often produces cleaner output for complex code."

**If obfuscation detected**:
> "The code appears obfuscated. We can re-run with `--deobf` to attempt automatic renaming, or I can help you find unobfuscated anchor points like string literals and API calls."

### Workflow Continuation Reference

The command references the complete workflow at [plugins/android-reverse-engineering/commands/decompile.md:87]():
```bash
${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/SKILL.md
```

This allows users to understand the full five-phase workflow documented in [Five-Phase Workflow](#4).

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:79-87]()

---

## Environment Variables and Paths

The command uses the `${CLAUDE_PLUGIN_ROOT}` environment variable extensively to locate scripts and resources. This variable is set by the Claude Code runtime when the plugin is loaded.

### Path Resolution

```mermaid
graph LR
    EnvVar["${CLAUDE_PLUGIN_ROOT}"]
    
    subgraph "Script Paths"
        CheckDeps["skills/android-reverse-engineering/<br/>scripts/check-deps.sh"]
        InstallDep["skills/android-reverse-engineering/<br/>scripts/install-dep.sh"]
        Decompile["skills/android-reverse-engineering/<br/>scripts/decompile.sh"]
        FindAPI["skills/android-reverse-engineering/<br/>scripts/find-api-calls.sh"]
    end
    
    subgraph "Reference Paths"
        Skill["skills/android-reverse-engineering/<br/>SKILL.md"]
        JADXRef["skills/android-reverse-engineering/<br/>references/jadx-usage.md"]
        FernRef["skills/android-reverse-engineering/<br/>references/fernflower-usage.md"]
        APIRef["skills/android-reverse-engineering/<br/>references/api-extraction-patterns.md"]
    end
    
    EnvVar --> CheckDeps
    EnvVar --> InstallDep
    EnvVar --> Decompile
    EnvVar --> FindAPI
    EnvVar --> Skill
    EnvVar --> JADXRef
    EnvVar --> FernRef
    EnvVar --> APIRef
```

**Diagram: Environment Variable and File Path Resolution**

### Script Invocation Examples

All script invocations follow this pattern:
```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/<script-name>.sh [arguments]
```

Specific examples from the command definition:
- [plugins/android-reverse-engineering/commands/decompile.md:26](): `check-deps.sh`
- [plugins/android-reverse-engineering/commands/decompile.md:34-35](): `install-dep.sh java`, `install-dep.sh jadx`
- [plugins/android-reverse-engineering/commands/decompile.md:50](): `decompile.sh <file>`
- [plugins/android-reverse-engineering/commands/decompile.md:55](): `decompile.sh --engine fernflower <file>`

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:26-67]()

---

## Output Structure

The decompilation process creates a structured output directory. While the command itself does not specify the output format (delegated to `decompile.sh`), typical output structure is:

```
output/
├── sources/                    # Decompiled Java source code
│   └── <package-structure>/   # Mirrors original package hierarchy
├── resources/                  # Decoded resources (jadx only)
│   ├── AndroidManifest.xml    # Decoded manifest
│   ├── res/                   # Resources (layouts, drawables, etc.)
│   └── assets/                # Asset files
├── jadx/                      # jadx output (comparison mode)
│   └── sources/
├── fernflower/                # Fernflower output (comparison mode)
│   └── sources/
├── xapk-manifest.json         # XAPK metadata (if XAPK input)
└── deobf-mapping.txt          # Deobfuscation mapping (if --deobf used)
```

### File Format Specific Outputs

| Input Format | Resources Decoded | Special Files |
|--------------|-------------------|---------------|
| APK | Yes (AndroidManifest.xml, layouts, etc.) | `deobf-mapping.txt` if `--deobf` |
| XAPK | Yes (per-APK) | `xapk-manifest.json` |
| JAR | No | None |
| AAR | No | None |

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:48-67]()

---

## Error Handling and Exit Codes

The command handles errors at multiple stages of execution:

### Dependency Failures

From [plugins/android-reverse-engineering/commands/decompile.md:38]():

**Exit Code 2 from `install-dep.sh`:**
- **Meaning**: Installation failed and requires manual intervention
- **Action**: Display exact manual installation instructions to user
- **Workflow**: Stop execution; do not proceed to decompilation

**Required dependencies missing after retry:**
- **Condition**: `check-deps.sh` still reports `INSTALL_REQUIRED:` after installation attempt
- **Action**: Report error and available installation methods
- **Workflow**: Cannot proceed; exit command

### Decompilation Failures

**Script execution errors:**
- **Detection**: Non-zero exit code from `decompile.sh`
- **Common causes**: Corrupted APK, unsupported format, missing tool binary
- **Action**: Display stderr output and suggest troubleshooting steps

**Warnings in output:**
- **Detection**: jadx prints warnings to stderr during decompilation
- **Handling**: Note warnings in summary; suggest comparison mode at [plugins/android-reverse-engineering/commands/decompile.md:85]()
- **Workflow**: Proceed (non-fatal); offer re-run with `--engine both`

### File Access Errors

**File not found:**
- **Detection**: User-provided path does not exist
- **Action**: Prompt for corrected path
- **Recovery**: Re-run Step 1

**Permission errors:**
- **Detection**: Cannot read input file or write to output directory
- **Action**: Display error and suggest `chmod` or alternate output location
- **Recovery**: Requires user intervention

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:31-42](), [plugins/android-reverse-engineering/commands/decompile.md:58-61]()

---

## Integration with Five-Phase Workflow

The `/decompile` command implements the first two phases of the complete workflow defined in [SKILL.md](#4). The relationship between the command and workflow is:

```mermaid
graph TB
    DecompileCmd["/decompile command<br/>commands/decompile.md"]
    
    subgraph "Command-Implemented Phases"
        CmdPhase1["Step 2:<br/>Dependency Verification<br/>(SKILL Phase 1)"]
        CmdPhase2["Step 3:<br/>Decompilation<br/>(SKILL Phase 2)"]
        CmdPhase3["Step 4:<br/>Structure Analysis<br/>(SKILL Phase 3 - Partial)"]
    end
    
    subgraph "Suggested Follow-Up Phases"
        Phase4["Phase 4:<br/>Call Flow Tracing<br/>(User-initiated)"]
        Phase5["Phase 5:<br/>API Extraction<br/>(User-initiated)"]
    end
    
    subgraph "Scripts"
        CheckScript["check-deps.sh"]
        InstallScript["install-dep.sh"]
        DecompScript["decompile.sh"]
        FindAPIScript["find-api-calls.sh"]
    end
    
    DecompileCmd --> CmdPhase1
    DecompileCmd --> CmdPhase2
    DecompileCmd --> CmdPhase3
    
    CmdPhase1 --> CheckScript
    CmdPhase1 --> InstallScript
    CmdPhase2 --> DecompScript
    
    CmdPhase3 -.->|suggests| Phase4
    CmdPhase3 -.->|suggests| Phase5
    
    Phase5 --> FindAPIScript
```

**Diagram: Command Integration with Five-Phase Workflow**

The command at [plugins/android-reverse-engineering/commands/decompile.md:87]() explicitly references the full workflow:
> "Refer to the full skill documentation in `${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/SKILL.md` for the complete workflow."

### Phase Mapping

| Command Step | Workflow Phase | Completeness |
|--------------|----------------|--------------|
| Step 2 (Check and install dependencies) | [Phase 1: Dependency Verification](#4.1) | Full implementation |
| Step 3 (Decompile) | [Phase 2: Decompilation](#4.2) | Full implementation |
| Step 4 (Analyze structure) | [Phase 3: Structure Analysis](#4.3) | Partial (basic analysis only) |
| Step 5 (Offer next steps) | [Phase 4](#4.4) & [Phase 5](#4.5) suggestions | Reference only |

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:15-87]()

---

## Usage Examples

### Example 1: Basic APK Decompilation

```
User: /decompile downloads/myapp.apk

---

# Page: Natural Language Interface

# Natural Language Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/commands/decompile.md](plugins/android-reverse-engineering/commands/decompile.md)

</details>



## Purpose and Scope

This document explains how to interact with the android-reverse-engineering-skill using natural language prompts in Claude Code, as an alternative to the slash command interface. Natural language provides a conversational way to trigger decompilation and analysis workflows without memorizing command syntax.

For structured command-line usage with explicit options, see [The /decompile Command](#3.1). For direct shell script execution, see [Manual Script Execution](#3.3). For the underlying workflow orchestration, see [Five-Phase Workflow](#4).

---

## How Natural Language Activation Works

Natural language prompts work through Claude Code's intent recognition system. When you send a message containing specific keywords or phrases related to Android reverse engineering, Claude Code matches the intent to this skill and invokes the same workflow as the `/decompile` slash command.

The activation mechanism flows through three layers:

```mermaid
graph TB
    UserPrompt["User Natural Language Prompt"]
    IntentMatch["Claude Code Intent Matching<br/>Keyword Analysis"]
    PluginRegistry["Plugin Registry<br/>plugin.json"]
    CommandDef["Command Definition<br/>commands/decompile.md"]
    SkillWorkflow["Skill Workflow Orchestration<br/>SKILL.md"]
    ScriptExec["Script Execution<br/>check-deps.sh, decompile.sh, etc."]
    
    UserPrompt --> IntentMatch
    IntentMatch -->|"matches keywords"| PluginRegistry
    PluginRegistry -->|"exposes"| CommandDef
    CommandDef -->|"user-invocable: true"| SkillWorkflow
    SkillWorkflow --> ScriptExec
    
    style UserPrompt fill:#f9f9f9
    style IntentMatch fill:#f9f9f9
    style SkillWorkflow fill:#f9f9f9
```

**Diagram 1: Natural Language to Workflow Activation Path**

The key component is the `user-invocable: true` property in [commands/decompile.md:4](), which enables both slash command and natural language activation. The same workflow executes regardless of invocation method.

**Sources:** [README.md:61-69](), [plugins/android-reverse-engineering/commands/decompile.md:1-7]()

---

## Trigger Phrases and Keywords

The skill activates on phrases containing Android reverse engineering terminology. The system performs fuzzy matching on intent rather than exact string matching.

### Primary Trigger Phrases

| Category | Example Phrases | Workflow Activated |
|----------|----------------|-------------------|
| **General Decompilation** | "Decompile this APK"<br/>"Reverse engineer this Android app"<br/>"Analyze this AAR library" | Full 5-phase workflow |
| **API-Focused** | "Extract API endpoints from this app"<br/>"Find all HTTP calls"<br/>"Document the REST API" | Decompilation + Phase 5 (API Extraction) |
| **Call Flow Analysis** | "Follow the call flow from LoginActivity"<br/>"Trace execution from MainActivity"<br/>"Show me how authentication works" | Decompilation + Phase 4 (Call Flow) |
| **Format-Specific** | "Decompile this XAPK bundle"<br/>"Analyze this JAR library"<br/>"Extract sources from this AAR" | Format-aware decompilation |

### Keyword Components

The intent matching system looks for combinations of these keywords:

- **Action verbs**: `decompile`, `reverse engineer`, `analyze`, `extract`, `trace`, `follow`, `document`, `find`
- **Android terms**: `APK`, `XAPK`, `AAR`, `JAR`, `Android app`, `Activity`, `Fragment`
- **Analysis targets**: `API`, `endpoints`, `HTTP calls`, `call flow`, `execution flow`, `authentication`
- **Tool names**: `jadx`, `fernflower`, `vineflower` (for engine selection)

**Sources:** [README.md:61-69]()

---

## Natural Language Phrase to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Decompile this APK'"]
        NL2["'Extract API endpoints'"]
        NL3["'Follow call flow from LoginActivity'"]
        NL4["'Use Fernflower instead'"]
        NL5["'Analyze obfuscated app'"]
    end
    
    subgraph "Command Layer"
        CMD["commands/decompile.md<br/>user-invocable: true"]
    end
    
    subgraph "Workflow Orchestration"
        SKILL["skills/android-reverse-engineering/SKILL.md<br/>Phase 1-5 definitions"]
    end
    
    subgraph "Script Execution"
        CheckDeps["scripts/check-deps.sh"]
        Decompile["scripts/decompile.sh"]
        FindAPI["scripts/find-api-calls.sh"]
    end
    
    subgraph "Script Options"
        EngineFlag["--engine fernflower"]
        DeobfFlag["--deobf"]
        RetrofitFlag["--retrofit"]
    end
    
    NL1 --> CMD
    NL2 --> CMD
    NL3 --> CMD
    NL4 --> CMD
    NL5 --> CMD
    
    CMD --> SKILL
    SKILL -->|"Phase 1"| CheckDeps
    SKILL -->|"Phase 2"| Decompile
    SKILL -->|"Phase 5"| FindAPI
    
    NL2 --> RetrofitFlag
    NL4 --> EngineFlag
    NL5 --> DeobfFlag
    
    RetrofitFlag --> FindAPI
    EngineFlag --> Decompile
    DeobfFlag --> Decompile
```

**Diagram 2: Natural Language Intent to Code Entity Resolution**

This diagram shows how natural language phrases map to specific script invocations. The orchestrator (`SKILL.md`) interprets the user's intent and adjusts script parameters accordingly.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:13-87](), [README.md:61-99]()

---

## Workflow Execution from Natural Language

When triggered by natural language, the workflow executes identically to slash command invocation. The orchestration follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code<br/>Intent Parser"
    participant Cmd as "commands/decompile.md"
    participant Skill as "SKILL.md"
    participant CheckDeps as "check-deps.sh"
    participant InstallDep as "install-dep.sh"
    participant Decompile as "decompile.sh"
    
    User->>Claude: "Decompile this APK and extract APIs"
    Claude->>Claude: Parse intent:<br/>- action: decompile<br/>- target: APK<br/>- analysis: API extraction
    Claude->>Cmd: Invoke decompile command
    
    Cmd->>User: Request APK path
    User->>Cmd: /path/to/app.apk
    
    Cmd->>CheckDeps: bash check-deps.sh
    CheckDeps->>Cmd: INSTALL_REQUIRED:java<br/>INSTALL_OPTIONAL:vineflower
    
    Cmd->>User: Required dependency 'java' missing.<br/>Install now?
    User->>Cmd: Yes
    
    Cmd->>InstallDep: bash install-dep.sh java
    InstallDep->>Cmd: Installation successful
    
    Cmd->>User: Optional dependency 'vineflower'<br/>recommended for better output.<br/>Install?
    User->>Cmd: Yes
    
    Cmd->>InstallDep: bash install-dep.sh vineflower
    InstallDep->>Cmd: Installation successful
    
    Cmd->>CheckDeps: bash check-deps.sh
    CheckDeps->>Cmd: All dependencies OK
    
    Cmd->>Decompile: bash decompile.sh app.apk
    Decompile->>Cmd: Decompilation complete:<br/>output/sources/
    
    Cmd->>Skill: Proceed to Phase 3-5
    Skill->>User: Structure analysis complete.<br/>Ready for API extraction?
    User->>Skill: Yes, find all Retrofit endpoints
    
    Skill->>Cmd: bash find-api-calls.sh<br/>output/sources/ --retrofit
    Cmd->>User: Found 23 API endpoints:<br/>[list of endpoints]
```

**Diagram 3: Natural Language Workflow Execution Sequence**

The key difference from slash command execution is the initial intent parsing phase. After that, the workflow is identical, including all interactive prompts for dependency installation and analysis options.

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:13-87]()

---

## Interactive Prompt Types

Natural language interaction includes several types of prompts where the system asks for user input:

### 1. Missing File Path

If the natural language prompt doesn't specify a file path, the system asks:

```
I need the path to the APK, XAPK, JAR, or AAR file you want to decompile.
Please provide the file path.
```

**Implementation:** [commands/decompile.md:18-19]()

### 2. Dependency Installation Prompts

When required dependencies are missing:

```
Required dependency 'java' is not installed.
Attempting automatic installation...
[if installation succeeds, workflow continues]
[if installation requires sudo]
sudo is required but not available. Here are manual installation instructions:
  - macOS: brew install openjdk@17
  - Ubuntu: sudo apt install openjdk-17-jdk
  - Fedora: sudo dnf install java-17-openjdk-devel
```

When optional dependencies are missing:

```
Optional dependency 'vineflower' is not installed.
Vineflower provides better Java output quality than jadx for JAR files.
Would you like to install it? [recommended]
```

**Implementation:** [commands/decompile.md:21-42]()

### 3. Engine Selection

For JAR/AAR files or when the user wants comparison:

```
This is a JAR file. Would you like to use:
  1. jadx (faster, good general-purpose)
  2. fernflower (better Java output quality) [recommended]
  3. both (run side-by-side comparison)
```

**Implementation:** [commands/decompile.md:44-61]()

### 4. Deobfuscation Options

When obfuscation is detected or mentioned:

```
This app appears to be obfuscated (detected single-letter package names).
Would you like to enable deobfuscation? This will attempt to rename 
classes/methods to more readable names and generate a mapping file.
```

**Implementation:** [commands/decompile.md:63-67]()

### 5. Next Steps Menu

After decompilation completes:

```
Decompilation complete. What would you like to do next?

- Trace call flows: I can follow execution from any Activity to its API calls
- Extract APIs: I can search for all HTTP endpoints and document them
- Analyze specific classes: Point me to a class or feature to analyze
- Re-decompile with comparison: Run both jadx and fernflower for quality comparison
```

**Implementation:** [commands/decompile.md:79-86]()

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:13-88]()

---

## Contextual Analysis Requests

Natural language excels at context-aware analysis requests. Users can ask follow-up questions that reference previous decompilation results:

### Example Interaction Flow

```
User: "Decompile app.apk"
[System performs decompilation]

User: "Show me the main Activity"
[System reads AndroidManifest.xml, finds main Activity, displays it]

User: "What API calls does this Activity make?"
[System traces from Activity through ViewModels to network calls]

User: "Are there any authentication tokens being sent?"
[System searches for auth patterns in the call chain]

User: "Extract all the API endpoints as a list"
[System runs find-api-calls.sh --retrofit and formats output]
```

### Context Retention

The system maintains context across the conversation:

| Context Element | Stored Information | Usage |
|----------------|-------------------|--------|
| **Decompiled source location** | `output/sources/` path | Used for grep searches, file reading |
| **AndroidManifest data** | Package name, components | Used for component lookups |
| **Engine used** | `jadx`, `fernflower`, or `both` | Informs output directory structure |
| **Obfuscation status** | Whether `--deobf` was used | Affects analysis strategy |
| **XAPK structure** | `xapk-manifest.json` data | Used for split APK analysis |

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:69-87]()

---

## Advanced Natural Language Patterns

### Combining Multiple Operations

Natural language allows combining multiple operations in a single request:

```
"Decompile this XAPK, find all Retrofit endpoints, and trace the login flow"
```

The system interprets this as:
1. Extract XAPK and decompile all APKs (Phase 2)
2. Run API extraction with `--retrofit` flag (Phase 5)
3. Identify LoginActivity and trace to network calls (Phase 4)

### Specifying Tool Preferences

```
"Use Fernflower instead of jadx to decompile this JAR"
```

Maps to: `bash decompile.sh --engine fernflower library.jar`

```
"Run both decompilers and compare the output"
```

Maps to: `bash decompile.sh --engine both app.apk`

### Analysis Scope Control

```
"Only extract OkHttp calls, not Retrofit endpoints"
```

Maps to: `bash find-api-calls.sh output/sources/ --okhttp`

```
"Find all hardcoded URLs in the decompiled code"
```

Maps to: `bash find-api-calls.sh output/sources/ --urls`

**Sources:** [README.md:89-98](), [plugins/android-reverse-engineering/commands/decompile.md:44-67]()

---

## Natural Language vs Slash Command Comparison

| Aspect | Natural Language | Slash Command |
|--------|-----------------|---------------|
| **Invocation** | Conversational phrases | `/decompile <file>` |
| **File path specification** | Can be implicit or explicit | Must be provided as argument or prompted |
| **Option specification** | Implied from intent | Explicit flags in script calls |
| **Learning curve** | Lower - no syntax to memorize | Higher - requires knowing command structure |
| **Precision** | Context-dependent interpretation | Explicit, deterministic |
| **Multi-step workflows** | Natural for iterative analysis | Requires multiple command invocations |
| **Underlying execution** | Same workflow in `SKILL.md` | Same workflow in `SKILL.md` |
| **Interactive prompts** | Identical | Identical |
| **Script invocation** | `bash ${CLAUDE_PLUGIN_ROOT}/skills/.../scripts/*.sh` | `bash ${CLAUDE_PLUGIN_ROOT}/skills/.../scripts/*.sh` |

**Key Insight:** Both interfaces invoke [commands/decompile.md]() which orchestrates [SKILL.md]() and executes shell scripts. The only difference is the front-end parsing of user intent.

**Sources:** [README.md:51-69](), [plugins/android-reverse-engineering/commands/decompile.md:1-88]()

---

## Common Natural Language Patterns and Their Script Equivalents

```mermaid
graph TB
    subgraph "Natural Language Requests"
        NL1["'Decompile this APK'"]
        NL2["'Extract API endpoints'"]
        NL3["'Use Fernflower for better quality'"]
        NL4["'Deobfuscate this obfuscated app'"]
        NL5["'Compare jadx and Fernflower output'"]
        NL6["'Find Retrofit interfaces'"]
        NL7["'Show authentication headers'"]
    end
    
    subgraph "Script Invocations"
        S1["decompile.sh app.apk"]
        S2["find-api-calls.sh output/sources/"]
        S3["decompile.sh --engine fernflower app.apk"]
        S4["decompile.sh --deobf app.apk"]
        S5["decompile.sh --engine both app.apk"]
        S6["find-api-calls.sh output/sources/ --retrofit"]
        S7["find-api-calls.sh output/sources/ --auth"]
    end
    
    NL1 --> S1
    NL2 --> S2
    NL3 --> S3
    NL4 --> S4
    NL5 --> S5
    N6 --> S6
    NL7 --> S7
```

**Diagram 4: Natural Language to Script Command Mapping**

This diagram shows the direct mapping from natural language intent to the underlying script commands that get executed. The orchestrator in `SKILL.md` handles this translation.

**Sources:** [README.md:61-98](), [plugins/android-reverse-engineering/commands/decompile.md:44-67]()

---

## Error Handling in Natural Language Mode

Natural language interaction includes conversational error recovery:

### Missing Dependencies

```
User: "Decompile app.apk"
System: "Java JDK is required but not installed. Would you like me to install it?"
User: "Yes"
System: [runs install-dep.sh java]
System: "Installation complete. Proceeding with decompilation..."
```

### Invalid File Paths

```
User: "Decompile myapp.apk"
System: "I cannot find 'myapp.apk' in the current directory. Please provide the full path."
User: "/home/user/downloads/myapp.apk"
System: [proceeds with decompilation]
```

### Unsupported File Formats

```
User: "Decompile this IPA file"
System: "This skill only supports Android formats (APK, XAPK, JAR, AAR). 
        IPA files are iOS applications and require different tools."
```

### Script Execution Failures

```
System: "Decompilation failed with error: 'jadx: command not found'
        This means jadx is not in PATH. Running automatic installation..."
[If installation fails]
System: "Automatic installation failed. Please install jadx manually:
        brew install jadx
        Then run the check-deps.sh script to verify."
```

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:21-42]()

---

## Implementation Architecture

The natural language interface is implemented through declarative configuration:

### Plugin Manifest Registration

The [plugins/android-reverse-engineering/.claude-plugin/plugin.json]() file registers the skill with Claude Code's intent matching system. The marketplace keywords enable discovery:

- `android`
- `reverse-engineering`
- `apk`
- `jadx`
- `decompile`
- `api-extraction`

**Source:** [.claude-plugin/marketplace.json]() (keywords used for intent matching)

### Command Configuration

The [commands/decompile.md:4]() property `user-invocable: true` enables natural language activation. Without this flag, only explicit slash commands would work.

### Workflow Orchestration

Once activated, [SKILL.md]() orchestrates the workflow. The orchestrator:
1. Interprets user intent to determine which phases to emphasize
2. Asks clarifying questions through interactive prompts
3. Executes scripts with appropriate flags
4. Provides conversational feedback on progress

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:1-7](), [plugins/android-reverse-engineering/.claude-plugin/plugin.json]()

---

## Best Practices for Natural Language Interaction

### Be Specific About Goals

**Good:** "Decompile app.apk and extract all Retrofit API endpoints"

**Less Good:** "Analyze this app"

Specificity helps the system choose appropriate analysis depth and tools.

### Reference Files Explicitly

**Good:** "Decompile /home/user/app.apk"

**Less Good:** "Decompile the app" (requires follow-up to specify path)

### Indicate Tool Preferences Early

**Good:** "Use Fernflower to decompile library.jar for best Java output"

**Less Good:** "Decompile library.jar" (system defaults to jadx, may need re-run)

### Chain Related Operations

**Good:** "After decompiling, trace the call flow from MainActivity to network calls"

**Less Good:** Two separate prompts (works, but less efficient)

### Mention Obfuscation

**Good:** "Decompile this obfuscated app with deobfuscation enabled"

**Less Good:** Decompile first, then realize output is obfuscated and re-run

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md:63-67]()

---

## Summary

The natural language interface provides a conversational way to interact with the android-reverse-engineering-skill without memorizing command syntax. Key points:

- **Activation:** Triggered by keywords like "decompile", "reverse engineer", "extract API", combined with Android terms
- **Workflow:** Executes the same 5-phase workflow as slash commands, defined in [SKILL.md]()
- **Interactive:** Prompts for missing information (file paths, dependencies, options)
- **Contextual:** Maintains conversation context for follow-up analysis
- **Equivalent:** Maps to underlying shell script invocations: `check-deps.sh`, `decompile.sh`, `find-api-calls.sh`

For explicit control with command-line flags, use [The /decompile Command](#3.1) or [Manual Script Execution](#3.3) instead.

**Sources:** [README.md:61-99](), [plugins/android-reverse-engineering/commands/decompile.md:1-88]()

---

# Page: Manual Script Execution

# Manual Script Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



## Purpose and Scope

This page documents how to directly execute the bash scripts that implement the android-reverse-engineering-skill's core functionality. Manual script execution provides advanced users with direct CLI access for automation, debugging, and fine-grained control over the decompilation process.

For information about the slash command interface, see [The /decompile Command](#3.1). For natural language interaction patterns, see [Natural Language Interface](#3.2). For detailed information about the individual script implementations, see [Implementation Scripts](#5).

Manual execution is appropriate when:
- **Automation**: Integrating decompilation into CI/CD pipelines or batch processing workflows
- **Debugging**: Troubleshooting decompilation failures with verbose output
- **Advanced Control**: Using options not exposed through the slash command interface
- **Offline Usage**: Running scripts without Claude Code runtime

Sources: [README.md:71-99]()

---

## Overview of Available Scripts

The skill provides four bash scripts located in `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/`:

| Script | Purpose | Primary Phase | Typical Usage |
|--------|---------|---------------|---------------|
| `check-deps.sh` | Verify installed dependencies | Phase 1 | Validate environment setup |
| `install-dep.sh` | Install missing dependencies | Phase 1 | Automated dependency installation |
| `decompile.sh` | Execute decompilation engines | Phase 2 | Convert APK/JAR to Java source |
| `find-api-calls.sh` | Extract API endpoints | Phase 5 | Discover HTTP/REST APIs |

Sources: [README.md:71-99](), [README.md:101-129]()

### Script Interaction Flow

```mermaid
graph TB
    User["User/CLI"]
    
    CheckDeps["check-deps.sh"]
    InstallDep["install-dep.sh"]
    Decompile["decompile.sh"]
    FindAPI["find-api-calls.sh"]
    
    subgraph "External Tools"
        Java["java"]
        JADX["jadx"]
        Fern["fernflower.jar / vineflower.jar"]
        D2J["d2j-dex2jar"]
    end
    
    subgraph "Input Files"
        APK["*.apk"]
        XAPK["*.xapk"]
        JAR["*.jar / *.aar"]
    end
    
    subgraph "Outputs"
        Sources["output/sources/"]
        JadxOut["output/jadx/sources/"]
        FernOut["output/fernflower/sources/"]
        APIDocs["API endpoint list"]
    end
    
    User --> CheckDeps
    CheckDeps -->|"exit 1: missing"| InstallDep
    CheckDeps -->|"exit 0: ready"| Decompile
    InstallDep -->|"re-verify"| CheckDeps
    
    User --> Decompile
    Decompile --> APK
    Decompile --> XAPK
    Decompile --> JAR
    
    CheckDeps -.->|"verifies"| Java
    CheckDeps -.->|"verifies"| JADX
    CheckDeps -.->|"verifies (optional)"| Fern
    CheckDeps -.->|"verifies (optional)"| D2J
    
    Decompile --> JADX
    Decompile --> Fern
    Decompile --> D2J
    
    JADX --> Sources
    JADX --> JadxOut
    Fern --> FernOut
    
    User --> FindAPI
    FindAPI --> Sources
    FindAPI --> JadxOut
    FindAPI --> FernOut
    FindAPI --> APIDocs
```

Sources: [README.md:71-99](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Script Reference

### check-deps.sh

**Purpose**: Verify that required and optional dependencies are installed and accessible in the system PATH.

**Usage**:
```bash
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh
```

**Output Format**:
- Prints `✓ <tool>: <version>` for each found dependency to stdout
- Prints `✗ <tool>: not found` for missing dependencies to stdout
- Returns exit code 0 if all required dependencies are present
- Returns exit code 1 if any required dependency is missing

**Verified Dependencies**:

| Dependency | Type | Detection Method |
|------------|------|------------------|
| `java` | Required | `command -v java`, version check with `java -version` |
| `jadx` | Required | `command -v jadx`, version check with `jadx --version` |
| `fernflower.jar` or `vineflower.jar` | Optional | Check `$FERNFLOWER_JAR_PATH` and common locations |
| `d2j-dex2jar` or `d2j-dex2jar.sh` | Optional | `command -v d2j-dex2jar` |
| `apktool` | Optional | `command -v apktool` |
| `adb` | Optional | `command -v adb` |

**Example Output**:
```
✓ java: openjdk 17.0.9
✓ jadx: 1.4.7
✓ vineflower: /home/user/.local/share/vineflower/vineflower.jar
✗ dex2jar: not found (optional)
✓ apktool: 2.8.1
✗ adb: not found (optional)

Required dependencies: OK
Optional dependencies missing: dex2jar, adb
```

**Integration Pattern**:

```mermaid
sequenceDiagram
    participant User
    participant CheckDeps as check-deps.sh
    participant System as System PATH
    participant Env as Environment Variables
    
    User->>CheckDeps: Execute
    CheckDeps->>System: command -v java
    System-->>CheckDeps: /usr/bin/java
    CheckDeps->>System: java -version
    System-->>CheckDeps: openjdk 17.0.9
    
    CheckDeps->>System: command -v jadx
    System-->>CheckDeps: /usr/local/bin/jadx
    CheckDeps->>System: jadx --version
    System-->>CheckDeps: jadx 1.4.7
    
    CheckDeps->>Env: $FERNFLOWER_JAR_PATH
    Env-->>CheckDeps: /home/user/vineflower.jar
    CheckDeps->>System: test -f /home/user/vineflower.jar
    System-->>CheckDeps: true
    
    CheckDeps->>System: command -v d2j-dex2jar
    System-->>CheckDeps: (not found)
    
    CheckDeps->>User: Exit 0 (required OK)
```

Sources: [README.md:76-77](), Diagram 3 from high-level architecture

---

### install-dep.sh

**Purpose**: Automatically install missing dependencies using the system's package manager or by downloading from GitHub releases.

**Usage**:
```bash
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh <dependency-name>
```

**Supported Dependencies**:
- `java` - Installs OpenJDK 17+ via system package manager
- `jadx` - Installs via Homebrew (macOS) or downloads latest release from GitHub
- `vineflower` - Downloads and builds from GitHub repository
- `fernflower` - Downloads and builds from GitHub repository
- `dex2jar` - Downloads latest release from GitHub and installs to `~/.local/share/dex2jar`
- `apktool` - Installs via system package manager or downloads wrapper script
- `adb` - Installs Android platform-tools via system package manager

**Installation Strategy**:

```mermaid
flowchart TD
    Start["install-dep.sh &lt;tool&gt;"]
    DetectOS["Detect OS:<br/>uname -s"]
    
    IsMac{"OS == Darwin?"}
    HasBrew{"brew available?"}
    BrewInstall["brew install &lt;tool&gt;"]
    
    IsLinux{"OS == Linux?"}
    DetectPkgMgr["Detect package manager:<br/>apt/dnf/pacman/zypper"]
    PkgInstall["Package manager install"]
    
    GitHubDL["Download from GitHub Releases:<br/>curl -L ..."]
    LocalInstall["Install to ~/.local/share/&lt;tool&gt;"]
    AddPath["Add ~/.local/bin to PATH"]
    
    Success["Exit 0"]
    Fail["Exit 1"]
    
    Start --> DetectOS
    DetectOS --> IsMac
    
    IsMac -->|Yes| HasBrew
    HasBrew -->|Yes| BrewInstall
    HasBrew -->|No| GitHubDL
    BrewInstall --> Success
    
    IsMac -->|No| IsLinux
    IsLinux -->|Yes| DetectPkgMgr
    DetectPkgMgr --> PkgInstall
    PkgInstall --> Success
    DetectPkgMgr -.->|Fallback| GitHubDL
    
    IsLinux -->|No| GitHubDL
    
    GitHubDL --> LocalInstall
    LocalInstall --> AddPath
    AddPath --> Success
    
    PkgInstall -.->|Failure| Fail
    LocalInstall -.->|Failure| Fail
```

**Example Usage**:
```bash
# Install jadx
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh jadx

# Install Vineflower (downloads and builds)
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh vineflower

# Install dex2jar
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh dex2jar
```

**Local Installation Paths**:
- Base directory: `~/.local/share/<tool>/`
- Symlinks created in: `~/.local/bin/`
- User must ensure `~/.local/bin` is in `$PATH`

Sources: [README.md:79-81]()

---

### decompile.sh

**Purpose**: Execute jadx, Fernflower/Vineflower, or both engines to decompile APK, XAPK, JAR, or AAR files into Java source code.

**Usage**:
```bash
decompile.sh [OPTIONS] <file>
```

**Command-Line Options**:

| Option | Argument | Default | Description |
|--------|----------|---------|-------------|
| `-o, --output` | `DIR` | `<filename>-decompiled` | Output directory path |
| `--deobf` | - | disabled | Enable deobfuscation of obfuscated names |
| `--no-res` | - | disabled | Skip resource decoding (faster, code-only) |
| `--engine` | `jadx\|fernflower\|both` | `jadx` | Select decompiler engine |
| `-h, --help` | - | - | Display help message |

**Engine Selection**:

```mermaid
graph LR
    Input["Input File:<br/>app.apk"]
    
    EngineChoice{"--engine flag"}
    
    JADX["jadx engine"]
    Fern["fernflower engine"]
    Both["both engines"]
    
    JADXDirect["jadx -d output/"]
    
    Dex2Jar["d2j-dex2jar<br/>APK → JAR"]
    FernDecomp["java -jar fernflower.jar"]
    
    JADXOut["output/sources/"]
    FernOut["output/sources/"]
    
    JADXOut2["output/jadx/sources/"]
    FernOut2["output/fernflower/sources/"]
    
    Input --> EngineChoice
    
    EngineChoice -->|"jadx (default)"| JADX
    EngineChoice -->|"fernflower"| Fern
    EngineChoice -->|"both"| Both
    
    JADX --> JADXDirect
    JADXDirect --> JADXOut
    
    Fern --> Dex2Jar
    Dex2Jar --> FernDecomp
    FernDecomp --> FernOut
    
    Both --> JADXDirect
    Both --> Dex2Jar
    JADXDirect --> JADXOut2
    Dex2Jar --> FernDecomp
    FernDecomp --> FernOut2
```

**File Format Handling**:

| Input Format | Extension | jadx Support | fernflower Support | Notes |
|--------------|-----------|--------------|-------------------|-------|
| APK | `.apk` | Native | Via dex2jar | jadx decodes resources; fernflower requires conversion |
| XAPK | `.xapk` | Auto-extracted | Auto-extracted | Unzips to multiple APKs, decompiles each separately |
| JAR | `.jar` | Native | Native | Both engines handle directly |
| AAR | `.aar` | Native | Via dex2jar | Android library archives |

**XAPK Processing Flow**:

```mermaid
sequenceDiagram
    participant Script as decompile.sh
    participant XAPK as app.xapk
    participant TempDir as /tmp/xapk-extract-XXXXXX
    participant APK1 as base.apk
    participant APK2 as config.arm64_v8a.apk
    participant Output as output/
    
    Script->>XAPK: Detect .xapk extension
    Script->>TempDir: mktemp -d
    Script->>XAPK: unzip -qo → TempDir
    
    XAPK-->>TempDir: manifest.json
    XAPK-->>TempDir: base.apk
    XAPK-->>TempDir: config.arm64_v8a.apk
    XAPK-->>TempDir: icon.png
    
    Script->>TempDir: find . -name "*.apk"
    TempDir-->>Script: [base.apk, config.arm64_v8a.apk]
    
    Script->>Output: mkdir -p output/
    Script->>Output: cp manifest.json → xapk-manifest.json
    
    loop For each APK
        Script->>APK1: decompile_single()
        APK1-->>Output: output/base/sources/
        Script->>APK2: decompile_single()
        APK2-->>Output: output/config.arm64_v8a/sources/
    end
    
    Script->>TempDir: rm -rf
```

**Example Invocations**:

```bash
# Basic decompilation (jadx, default)
bash scripts/decompile.sh app-release.apk
# Output: app-release-decompiled/sources/

# Decompile with deobfuscation
bash scripts/decompile.sh --deobf app-release.apk
# Renames obfuscated identifiers like a.b.c.d to readable names

# Use Fernflower engine
bash scripts/decompile.sh --engine fernflower library.jar
# Better output for complex Java features (lambdas, generics)

# Compare both engines
bash scripts/decompile.sh --engine both app.apk
# Output:
#   app-decompiled/jadx/sources/
#   app-decompiled/fernflower/sources/

# Custom output directory, no resources
bash scripts/decompile.sh -o /tmp/decompiled --no-res app.apk

# XAPK bundle
bash scripts/decompile.sh app-bundle.xapk
# Auto-extracts and decompiles each APK inside
# Output:
#   app-bundle-decompiled/base/sources/
#   app-bundle-decompiled/config.arm64_v8a/sources/
#   app-bundle-decompiled/xapk-manifest.json
```

**Output Structure**:

For single-engine mode (jadx or fernflower):
```
<output-dir>/
├── sources/           # Decompiled Java source files
│   └── com/
│       └── example/
│           └── app/
│               ├── MainActivity.java
│               ├── api/
│               └── viewmodel/
├── resources/         # Decoded resources (jadx only)
│   ├── AndroidManifest.xml
│   ├── res/
│   └── assets/
└── deobf-mapping.txt  # Rename mappings (if --deobf used)
```

For comparison mode (both):
```
<output-dir>/
├── jadx/
│   ├── sources/
│   └── resources/
└── fernflower/
    └── sources/
```

**Environment Variables**:

| Variable | Purpose | Example |
|----------|---------|---------|
| `FERNFLOWER_JAR_PATH` | Path to fernflower.jar or vineflower.jar | `~/vineflower/build/libs/vineflower.jar` |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:5-38](), [README.md:83-93]()

---

### find-api-calls.sh

**Purpose**: Search decompiled Java source code for API endpoints, HTTP client usage patterns, and authentication mechanisms using grep-based pattern matching.

**Usage**:
```bash
find-api-calls.sh <source-directory> [--retrofit|--okhttp|--volley|--urls|--auth]
```

**Search Modes**:

| Mode Flag | Pattern Target | Example Matches |
|-----------|---------------|-----------------|
| `--retrofit` | Retrofit interface definitions | `@GET("/api/users")`, `@POST("/auth/login")` |
| `--okhttp` | OkHttp client usage | `OkHttpClient`, `Request.Builder`, `HttpUrl` |
| `--volley` | Volley request classes | `StringRequest`, `JsonObjectRequest` |
| `--urls` | Hardcoded URL strings | `"https://api.example.com"`, `"http://..."` |
| `--auth` | Authentication headers | `"Authorization"`, `"Bearer "`, `"X-API-Key"` |
| (none) | All patterns | Comprehensive scan across all modes |

**Search Pattern Implementation**:

```mermaid
graph TB
    Input["Source Directory:<br/>output/sources/"]
    
    Mode{"Search Mode"}
    
    Retrofit["Retrofit Pattern Search"]
    OkHttp["OkHttp Pattern Search"]
    Volley["Volley Pattern Search"]
    URLs["URL Pattern Search"]
    Auth["Auth Pattern Search"]
    AllModes["All Patterns"]
    
    RetrofitGrep["grep -rn '@GET\\|@POST\\|@PUT\\|@DELETE'"]
    OkHttpGrep["grep -rn 'OkHttpClient\\|Request.Builder\\|HttpUrl'"]
    VolleyGrep["grep -rn 'StringRequest\\|JsonObjectRequest\\|ImageRequest'"]
    URLGrep["grep -rn 'http://\\|https://'"]
    AuthGrep["grep -rn 'Authorization\\|Bearer\\|X-API-Key'"]
    
    Output["Matched lines with<br/>file:line:content"]
    
    Input --> Mode
    
    Mode -->|"--retrofit"| Retrofit
    Mode -->|"--okhttp"| OkHttp
    Mode -->|"--volley"| Volley
    Mode -->|"--urls"| URLs
    Mode -->|"--auth"| Auth
    Mode -->|"(default)"| AllModes
    
    Retrofit --> RetrofitGrep
    OkHttp --> OkHttpGrep
    Volley --> VolleyGrep
    URLs --> URLGrep
    Auth --> AuthGrep
    
    AllModes --> RetrofitGrep
    AllModes --> OkHttpGrep
    AllModes --> VolleyGrep
    AllModes --> URLGrep
    AllModes --> AuthGrep
    
    RetrofitGrep --> Output
    OkHttpGrep --> Output
    VolleyGrep --> Output
    URLGrep --> Output
    AuthGrep --> Output
```

**Example Usage**:

```bash
# Comprehensive API scan
bash scripts/find-api-calls.sh output/sources/

# Retrofit endpoints only
bash scripts/find-api-calls.sh output/sources/ --retrofit
# Output:
#   output/sources/com/example/api/ApiService.java:12:    @GET("/api/users")
#   output/sources/com/example/api/ApiService.java:15:    @POST("/auth/login")

# Find all hardcoded URLs
bash scripts/find-api-calls.sh output/sources/ --urls
# Output:
#   output/sources/com/example/Config.java:8:    private static final String BASE_URL = "https://api.example.com";

# Authentication patterns
bash scripts/find-api-calls.sh output/sources/ --auth
# Output:
#   output/sources/com/example/network/AuthInterceptor.java:22:    request.addHeader("Authorization", "Bearer " + token);
```

**Output Format**:

Each match is printed in grep's standard format:
```
<file-path>:<line-number>:<matched-line-content>
```

The script groups output by pattern type with headers:
```
=== Searching for Retrofit API definitions ===
output/sources/com/example/api/UserApi.java:15:    @GET("/api/users/{id}")
output/sources/com/example/api/UserApi.java:18:    @POST("/api/users")

=== Searching for hardcoded URLs ===
output/sources/com/example/Constants.java:7:    public static final String API_BASE = "https://api.example.com";
```

Sources: [README.md:95-99]()

---

## Common Workflows

### Complete Decompilation Pipeline

```bash
# 1. Verify dependencies
bash scripts/check-deps.sh
# Exit code 0 = ready, 1 = missing required tools

# 2. Install missing dependencies (if needed)
bash scripts/install-dep.sh jadx
bash scripts/install-dep.sh vineflower

# 3. Decompile APK
bash scripts/decompile.sh --deobf app-release.apk
# Output: app-release-decompiled/sources/

# 4. Extract API endpoints
bash scripts/find-api-calls.sh app-release-decompiled/sources/ --retrofit
bash scripts/find-api-calls.sh app-release-decompiled/sources/ --urls
```

### Engine Comparison Workflow

When decompilation produces unreadable code, compare engines:

```bash
# Run both engines
bash scripts/decompile.sh --engine both app.apk

# Compare specific classes
diff -u \
  app-decompiled/jadx/sources/com/example/MainActivity.java \
  app-decompiled/fernflower/sources/com/example/MainActivity.java

# Count warnings
grep -r "JADX WARN" app-decompiled/jadx/sources/ | wc -l
```

### XAPK Analysis Workflow

```bash
# Decompile XAPK bundle
bash scripts/decompile.sh app-bundle.xapk
# Output:
#   app-bundle-decompiled/base/sources/
#   app-bundle-decompiled/config.arm64_v8a/sources/
#   app-bundle-decompiled/xapk-manifest.json

# Search all APKs for APIs
for apk_dir in app-bundle-decompiled/*/sources/; do
  echo "=== Scanning $apk_dir ==="
  bash scripts/find-api-calls.sh "$apk_dir" --retrofit
done
```

### Batch Processing

```bash
# Process multiple APKs
for apk in *.apk; do
  echo "Processing $apk..."
  bash scripts/decompile.sh --no-res "$apk"
  bash scripts/find-api-calls.sh "${apk%.apk}-decompiled/sources/" > "${apk%.apk}-apis.txt"
done
```

Sources: [README.md:71-99]()

---

## Environment Configuration

### Required Environment Variables

None required. All scripts use sensible defaults and command detection.

### Optional Environment Variables

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `FERNFLOWER_JAR_PATH` | Explicit path to fernflower.jar or vineflower.jar | Script searches `~/fernflower/`, `~/vineflower/` |
| `PATH` | Must include tool directories | Scripts check `~/.local/bin` and common locations |
| `TMPDIR` | Temporary directory for XAPK extraction | Falls back to `/tmp` |

### Setting FERNFLOWER_JAR_PATH

```bash
# In .bashrc or .zshrc
export FERNFLOWER_JAR_PATH="$HOME/vineflower/build/libs/vineflower.jar"

# Or per-invocation
FERNFLOWER_JAR_PATH=~/custom/path/vineflower.jar bash scripts/decompile.sh --engine fernflower app.jar
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:29-31]()

---

## Exit Codes and Error Handling

### Standard Exit Codes

| Exit Code | Meaning | Common Causes |
|-----------|---------|---------------|
| `0` | Success | Operation completed normally |
| `1` | Error | Missing dependencies, invalid input, tool failure |

### Script-Specific Error Messages

**check-deps.sh**:
- `Required dependency missing: <tool>` → Install the tool before proceeding
- No errors, exit 0 → All required dependencies present

**install-dep.sh**:
- `Error: Unknown dependency <name>` → Typo in dependency name
- `Error: Package manager not found` → Unsupported Linux distribution
- `Error: Download failed` → Network issue or GitHub unavailable

**decompile.sh**:
- `Error: File not found: <path>` → Input file path incorrect
- `Error: Unsupported file type '.<ext>'` → Not .apk/.xapk/.jar/.aar
- `Error: jadx is not installed or not in PATH` → Run check-deps.sh and install-dep.sh
- `Error: Fernflower/Vineflower JAR not found` → Set `FERNFLOWER_JAR_PATH` or install
- `Error: dex2jar is required to use Fernflower on .apk files` → Install dex2jar for APK→JAR conversion
- `Error: No APK files found inside XAPK archive` → Corrupted or invalid XAPK file

**find-api-calls.sh**:
- `Error: Directory not found: <path>` → Source directory doesn't exist or wrong path
- `Error: Unknown flag: <flag>` → Invalid search mode flag

### Common Troubleshooting Steps

```mermaid
flowchart TD
    Error["Script exits with error"]
    
    CheckInput{"Input file exists?"}
    FixInput["Verify file path<br/>and extension"]
    
    CheckDeps{"Dependencies OK?"}
    RunCheck["bash scripts/check-deps.sh"]
    InstallMissing["bash scripts/install-dep.sh &lt;tool&gt;"]
    
    CheckEngine{"Using Fernflower?"}
    SetFern["Set FERNFLOWER_JAR_PATH<br/>or install vineflower"]
    
    CheckAPK{"Decompiling APK<br/>with Fernflower?"}
    InstallD2J["Install dex2jar:<br/>bash scripts/install-dep.sh dex2jar"]
    
    CheckLogs["Read error message<br/>in stderr output"]
    
    Success["Retry operation"]
    
    Error --> CheckInput
    CheckInput -->|No| FixInput
    CheckInput -->|Yes| CheckDeps
    
    CheckDeps -->|Unknown| RunCheck
    RunCheck --> InstallMissing
    InstallMissing --> Success
    CheckDeps -->|Failed| InstallMissing
    CheckDeps -->|OK| CheckEngine
    
    CheckEngine -->|Yes| SetFern
    SetFern --> Success
    CheckEngine -->|No| CheckAPK
    
    CheckAPK -->|Yes| InstallD2J
    InstallD2J --> Success
    CheckAPK -->|No| CheckLogs
    
    CheckLogs --> Success
    FixInput --> Success
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:60-87]()

---

## Script Location and Path Resolution

All scripts are located relative to the repository root:

```
plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/
├── check-deps.sh
├── install-dep.sh
├── decompile.sh
└── find-api-calls.sh
```

### Execution from Repository Root

```bash
# Recommended: Execute from repository root
bash plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh app.apk
```

### Execution from Scripts Directory

```bash
cd plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/
bash decompile.sh ../../../../app.apk
```

### Adding Scripts to PATH

```bash
# In .bashrc or .zshrc
export PATH="$PATH:$HOME/android-reverse-engineering-skill/plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts"

# Then use directly
decompile.sh app.apk
find-api-calls.sh output/sources/
```

Sources: [README.md:101-129]()

---

# Page: Five-Phase Workflow

# Five-Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)

</details>



This document describes the complete workflow orchestration defined in `SKILL.md` that coordinates the reverse engineering process from initial dependency verification through final API documentation. The workflow implements a sequential 5-phase pipeline where each phase builds upon the outputs of previous phases. For detailed information about individual phases, see [Phase 1: Dependency Verification](#4.1), [Phase 2: Decompilation](#4.2), [Phase 3: Structure Analysis](#4.3), [Phase 4: Call Flow Tracing](#4.4), and [Phase 5: API Extraction and Documentation](#4.5).

## Workflow Overview

The five-phase workflow orchestrates the complete reverse engineering process through a strictly sequential pipeline. Each phase must complete successfully before the next phase begins. The workflow is defined in [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-193]() and executed when a user invokes the `/decompile` command or uses natural language triggers.

The phases are:

| Phase | Name | Primary Function | Automation Level |
|-------|------|------------------|------------------|
| 1 | Dependency Verification | Verify and install required tools | Automated (`check-deps.sh`, `install-dep.sh`) |
| 2 | Decompilation | Convert binary formats to Java source | Automated (`decompile.sh`) |
| 3 | Structure Analysis | Understand app architecture and organization | Manual (guided by SKILL.md) |
| 4 | Call Flow Tracing | Map execution paths from UI to network | Manual (guided by SKILL.md) |
| 5 | API Extraction | Document HTTP endpoints and parameters | Semi-automated (`find-api-calls.sh` + manual) |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-193](), [README.md:5-11]()

## Workflow Execution Model

The following diagram shows the complete execution flow through all five phases, including the scripts invoked and the outputs produced at each stage:

```mermaid
graph TB
    UserInput["User Input<br/>/decompile app.apk"]
    
    subgraph Phase1["Phase 1: Dependency Verification"]
        CheckDeps["check-deps.sh<br/>Verify Java, jadx,<br/>vineflower, dex2jar"]
        ParseOutput["Parse Output<br/>INSTALL_REQUIRED<br/>INSTALL_OPTIONAL"]
        InstallMissing["install-dep.sh<br/>Auto-install tools"]
        UserPrompt["Prompt User<br/>Install optional deps?"]
        Recheck["Re-run check-deps.sh<br/>Confirm installation"]
    end
    
    subgraph Phase2["Phase 2: Decompilation"]
        DecompileScript["decompile.sh<br/>--engine jadx|fernflower|both<br/>--deobf --no-res"]
        EngineSelect["Engine Selection<br/>jadx: APK/JAR/AAR<br/>fernflower: JAR only<br/>both: comparison"]
        XAPKHandle["XAPK Handler<br/>Extract + decompile each APK"]
        Dex2JarConv["dex2jar Integration<br/>APK→JAR for fernflower"]
        DecompOutput["Decompiled Output<br/>output/sources/<br/>output/resources/"]
    end
    
    subgraph Phase3["Phase 3: Structure Analysis"]
        ReadManifest["Read AndroidManifest.xml<br/>Activities, Services,<br/>permissions, app class"]
        SurveyPackages["Survey Package Structure<br/>Main app vs libraries<br/>api, network, data packages"]
        DetectArch["Detect Architecture<br/>MVP, MVVM, Clean Arch"]
        ArchSummary["Architecture Summary<br/>Document"]
    end
    
    subgraph Phase4["Phase 4: Call Flow Tracing"]
        FindEntry["Find Entry Points<br/>Main Activity,<br/>Application.onCreate()"]
        TraceInit["Trace Initialization<br/>DI setup, HTTP client<br/>base URL config"]
        TraceUI["Trace User Actions<br/>Activity→ViewModel<br/>→Repository→API"]
        MapDI["Map DI Bindings<br/>@Module classes"]
        FlowMap["Call Flow Map<br/>Document"]
    end
    
    subgraph Phase5["Phase 5: API Extraction"]
        FindAPIs["find-api-calls.sh<br/>--retrofit --urls --auth"]
        GrepPatterns["grep Patterns<br/>@GET, @POST, OkHttp,<br/>HttpURLConnection"]
        ReadSource["Read Source Context<br/>Extract params, headers,<br/>response types"]
        DocAPIs["Document APIs<br/>METHOD /path format"]
        APIDocs["API Documentation<br/>Complete"]
    end
    
    UserInput --> CheckDeps
    CheckDeps --> ParseOutput
    ParseOutput -->|"Required missing<br/>(exit code 1)"| InstallMissing
    ParseOutput -->|"Optional missing"| UserPrompt
    UserPrompt -->|"User accepts"| InstallMissing
    UserPrompt -->|"User declines"| DecompileScript
    InstallMissing --> Recheck
    Recheck -->|"All required OK"| DecompileScript
    Recheck -->|"Still missing"| ErrorExit["Error: Cannot proceed<br/>Show manual instructions"]
    
    ParseOutput -->|"All required OK"| DecompileScript
    
    DecompileScript --> EngineSelect
    EngineSelect -->|"XAPK input"| XAPKHandle
    EngineSelect -->|"APK + fernflower"| Dex2JarConv
    EngineSelect -->|"JAR/AAR"| DecompOutput
    XAPKHandle --> DecompOutput
    Dex2JarConv --> DecompOutput
    
    DecompOutput --> ReadManifest
    ReadManifest --> SurveyPackages
    SurveyPackages --> DetectArch
    DetectArch --> ArchSummary
    
    ArchSummary --> FindEntry
    FindEntry --> TraceInit
    TraceInit --> TraceUI
    TraceUI --> MapDI
    MapDI --> FlowMap
    
    FlowMap --> FindAPIs
    FindAPIs --> GrepPatterns
    GrepPatterns --> ReadSource
    ReadSource --> DocAPIs
    DocAPIs --> APIDocs
    
    APIDocs --> FinalOutput["Complete Output<br/>1. Decompiled source<br/>2. Architecture summary<br/>3. API documentation<br/>4. Call flow map"]
    ErrorExit --> End["End"]
    FinalOutput --> End
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-185]()

## Phase Dependencies and Prerequisites

Each phase has specific input requirements and produces outputs consumed by subsequent phases. The following diagram shows these dependencies:

```mermaid
graph LR
    subgraph Inputs
        UserFile["Input File<br/>app.apk<br/>app.xapk<br/>library.jar<br/>library.aar"]
        UserOptions["User Options<br/>--engine<br/>--deobf<br/>--no-res"]
    end
    
    subgraph P1Outputs["Phase 1 Outputs"]
        ToolsVerified["Tools Verified<br/>java -version<br/>jadx --version<br/>vineflower.jar<br/>dex2jar"]
        EnvReady["Environment Ready<br/>PATH configured<br/>~/.local/bin symlinks"]
    end
    
    subgraph P2Outputs["Phase 2 Outputs"]
        SourceTree["Source Tree<br/>output/sources/<br/>com/example/app/"]
        ResourceTree["Resource Tree<br/>output/resources/<br/>AndroidManifest.xml"]
        DeobfMap["Deobfuscation Map<br/>output/deobf-mapping.txt"]
    end
    
    subgraph P3Outputs["Phase 3 Outputs"]
        ManifestInfo["Manifest Analysis<br/>Activities list<br/>Services list<br/>Permissions"]
        PackageMap["Package Map<br/>Main app package<br/>Library packages<br/>API packages"]
        ArchPattern["Architecture Pattern<br/>MVP/MVVM/Clean"]
    end
    
    subgraph P4Outputs["Phase 4 Outputs"]
        EntryPoints["Entry Points<br/>MainActivity<br/>Application class"]
        CallChains["Call Chains<br/>Activity→ViewModel<br/>→Repository→API"]
        DIGraph["DI Graph<br/>@Module bindings<br/>@Provides methods"]
    end
    
    subgraph P5Outputs["Phase 5 Outputs"]
        EndpointList["Endpoint List<br/>grep results from<br/>find-api-calls.sh"]
        APISpecs["API Specifications<br/>METHOD /path<br/>params, headers<br/>request/response"]
    end
    
    UserFile --> Phase1["Phase 1<br/>check-deps.sh<br/>install-dep.sh"]
    UserOptions --> Phase1
    
    Phase1 --> ToolsVerified
    Phase1 --> EnvReady
    
    ToolsVerified --> Phase2["Phase 2<br/>decompile.sh"]
    EnvReady --> Phase2
    UserFile --> Phase2
    UserOptions --> Phase2
    
    Phase2 --> SourceTree
    Phase2 --> ResourceTree
    Phase2 --> DeobfMap
    
    ResourceTree --> Phase3["Phase 3<br/>Manual Analysis"]
    SourceTree --> Phase3
    
    Phase3 --> ManifestInfo
    Phase3 --> PackageMap
    Phase3 --> ArchPattern
    
    ManifestInfo --> Phase4["Phase 4<br/>Manual Tracing"]
    PackageMap --> Phase4
    ArchPattern --> Phase4
    SourceTree --> Phase4
    
    Phase4 --> EntryPoints
    Phase4 --> CallChains
    Phase4 --> DIGraph
    
    SourceTree --> Phase5["Phase 5<br/>find-api-calls.sh<br/>Manual Documentation"]
    CallChains --> Phase5
    DIGraph --> Phase5
    
    Phase5 --> EndpointList
    Phase5 --> APISpecs
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:22-185]()

## Script-to-Phase Mapping

The workflow delegates specific tasks to shell scripts in the `scripts/` directory. The following table maps phases to their automation level and associated scripts:

| Phase | Automation | Primary Script | Additional Scripts | Key Functions |
|-------|------------|----------------|-------------------|---------------|
| Phase 1 | Fully Automated | `check-deps.sh` | `install-dep.sh` | Verify Java, jadx, vineflower, dex2jar; auto-install missing dependencies |
| Phase 2 | Fully Automated | `decompile.sh` | None | Execute jadx/fernflower; handle XAPK extraction; run dex2jar conversion |
| Phase 3 | Manual | None | None | Read `AndroidManifest.xml`, survey package structure, identify architecture |
| Phase 4 | Manual | None | None | Trace from `Application.onCreate()`, follow click handlers, map DI bindings |
| Phase 5 | Semi-Automated | `find-api-calls.sh` | None | grep for `@GET`/`@POST`/`OkHttp`; manual source reading for full API specs |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-176](), [README.md:101-129]()

## Workflow State Machine

The workflow implements a state machine with error handling and retry logic. The following diagram shows all possible state transitions:

```mermaid
stateDiagram-v2
    [*] --> Init: User invokes /decompile
    
    Init --> CheckDeps: Run check-deps.sh
    
    state CheckDeps {
        [*] --> VerifyRequired
        VerifyRequired --> CheckJava: Verify java
        CheckJava --> CheckJadx: Verify jadx
        CheckJadx --> CheckOptional: All required OK
        CheckJava --> RequiredMissing: java not found
        CheckJadx --> RequiredMissing: jadx not found
        
        CheckOptional --> VerifyVineflower
        VerifyVineflower --> VerifyDex2jar
        VerifyDex2jar --> AllOK: All optional present
        VerifyDex2jar --> OptionalMissing: Some optional missing
        
        RequiredMissing --> AttemptInstall: Call install-dep.sh
        AttemptInstall --> VerifyRequired: Re-check
        AttemptInstall --> InstallFailed: Exit code 2 (sudo needed)
    }
    
    CheckDeps --> PromptOptional: Exit with INSTALL_OPTIONAL
    PromptOptional --> InstallOptional: User accepts
    PromptOptional --> Decompile: User declines
    InstallOptional --> CheckDeps: Re-verify
    
    CheckDeps --> Decompile: Exit code 0 (all OK)
    CheckDeps --> ErrorRequired: Exit code 1 + install failed
    
    state Decompile {
        [*] --> ParseArgs
        ParseArgs --> DetectFormat: Analyze file extension
        DetectFormat --> HandleXAPK: .xapk detected
        DetectFormat --> SelectEngine: .apk/.jar/.aar
        
        HandleXAPK --> ExtractXAPK: unzip to temp dir
        ExtractXAPK --> FindAPKs: Find all .apk files
        FindAPKs --> DecompileEach: Decompile each APK
        
        SelectEngine --> UseJadx: --engine jadx (default)
        SelectEngine --> UseFernflower: --engine fernflower
        SelectEngine --> UseBoth: --engine both
        
        UseFernflower --> CheckFormat: Check file format
        CheckFormat --> RunDex2jar: .apk or .aar
        CheckFormat --> RunFernflower: .jar
        RunDex2jar --> RunFernflower
        
        UseJadx --> RunJadx
        UseBoth --> RunJadx
        UseBoth --> RunFernflower
        
        RunJadx --> [*]: Output to jadx/
        RunFernflower --> [*]: Output to fernflower/
        DecompileEach --> [*]: Output to xapk/base.apk/, xapk/split.*.apk/
    }
    
    Decompile --> AnalyzeStructure: Decompilation complete
    
    state AnalyzeStructure {
        [*] --> ReadManifest: Parse AndroidManifest.xml
        ReadManifest --> ExtractComponents: Activities, Services, etc
        ExtractComponents --> SurveyPackages: List directories in sources/
        SurveyPackages --> IdentifyAppCode: Separate app from libraries
        IdentifyAppCode --> DetectPattern: Look for MVP/MVVM classes
        DetectPattern --> [*]: Generate summary
    }
    
    AnalyzeStructure --> TraceFlows: Structure documented
    
    state TraceFlows {
        [*] --> FindApplication: Locate Application class
        FindApplication --> ReadOnCreate: Read Application.onCreate()
        ReadOnCreate --> FindMainActivity: Locate launcher Activity
        FindMainActivity --> TraceOnClick: Follow click listeners
        TraceOnClick --> TraceViewModel: Follow to ViewModel
        TraceViewModel --> TraceRepository: Follow to Repository
        TraceRepository --> TraceAPIService: Find API interface
        TraceAPIService --> [*]: Document call chain
    }
    
    TraceFlows --> ExtractAPIs: Call flows mapped
    
    state ExtractAPIs {
        [*] --> RunFindAPIs: Execute find-api-calls.sh
        RunFindAPIs --> GrepRetrofit: Search @GET, @POST
        GrepRetrofit --> GrepOkHttp: Search OkHttpClient
        GrepOkHttp --> GrepURLs: Search http:// https://
        GrepURLs --> ReadContext: Open each file, read surrounding code
        ReadContext --> ExtractParams: Parse method signature
        ExtractParams --> DocumentEndpoint: Write API spec
        DocumentEndpoint --> [*]: All endpoints documented
    }
    
    ExtractAPIs --> Complete: All phases done
    
    Complete --> [*]: Deliver outputs
    ErrorRequired --> [*]: Exit with error
    InstallFailed --> [*]: Show manual instructions
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:22-185]()

## Phase 1: Dependency Gate

Phase 1 implements a blocking gate that prevents execution of later phases until all required tools are verified. The phase distinguishes between required dependencies (blocking) and optional dependencies (recommended but not blocking).

### Dependency Classification

[plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:12-18]() defines:

- **Required (exit code 1 if missing):**
  - `java` (JDK 17+)
  - `jadx` (CLI)

- **Optional (exit code 0 with warnings):**
  - `vineflower` or `fernflower`
  - `dex2jar`
  - `apktool`
  - `adb`

### Verification Output Format

The `check-deps.sh` script produces machine-readable output lines that the orchestrator parses:

```
INSTALL_REQUIRED:java
INSTALL_REQUIRED:jadx
INSTALL_OPTIONAL:vineflower
INSTALL_OPTIONAL:dex2jar
```

The orchestrator reads these lines and takes action based on the prefix. See [Phase 1: Dependency Verification](#4.1) for complete details.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:22-49]()

## Phase 2: Decompilation Engine Selection

Phase 2 implements three distinct execution paths based on the `--engine` option. The following table shows the decision matrix:

| Input Format | Engine | Requires dex2jar? | Output Location | Use Case |
|--------------|--------|-------------------|-----------------|----------|
| APK | jadx | No | `output/sources/` | Default, fastest, includes resources |
| APK | fernflower | Yes | `output/sources/` | Better Java quality, no resources |
| APK | both | Yes (for fernflower) | `output/jadx/sources/`, `output/fernflower/sources/` | Compare outputs, pick best per class |
| XAPK | jadx | No | `output/xapk/base.apk/`, `output/xapk/split.*.apk/` | Auto-extract and decompile each APK |
| JAR/AAR | jadx | No | `output/sources/` | Library analysis, quick |
| JAR/AAR | fernflower | No | `output/sources/` | Library analysis, high quality |

### XAPK Special Handling

When the input file has extension `.xapk`, the `decompile.sh` script automatically:

1. Extracts the XAPK archive (it's a ZIP file)
2. Identifies all APK files inside (base APK + split APKs)
3. Copies the XAPK manifest JSON to the output directory
4. Decompiles each APK into a separate subdirectory

See [XAPK Bundles](#8.2) for details on XAPK structure and [Phase 2: Decompilation](#4.2) for the complete decompilation process.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:51-84](), [README.md:86-87]()

## Phase 3-4: Manual Analysis Workflow

Phases 3 and 4 are manual analysis tasks guided by instructions in `SKILL.md` but not automated by scripts. The workflow provides specific steps and search patterns to follow:

### Phase 3 Analysis Steps

[plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:86-106]() instructs:

1. Read `output/resources/AndroidManifest.xml` to extract:
   - Launcher Activity (`<intent-filter>` with `android.intent.action.MAIN`)
   - All components (`<activity>`, `<service>`, `<receiver>`, `<provider>`)
   - Permissions (`<uses-permission>` tags)
   - Application class (`<application android:name>`)

2. Survey `output/sources/` package structure to identify:
   - Main application package (typically matches package name from manifest)
   - Third-party libraries (common packages: `retrofit2`, `okhttp3`, `com.google`, `androidx`)
   - API-related packages (look for names: `api`, `network`, `data`, `repository`, `service`, `retrofit`, `http`)

3. Detect architecture pattern by searching for class name suffixes:
   - MVP: `*Presenter.java` classes
   - MVVM: `*ViewModel.java` classes, imports of `LiveData` or `StateFlow`
   - Clean Architecture: `domain/`, `data/`, `presentation/` package structure

### Phase 4 Tracing Steps

[plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:109-129]() instructs:

1. Start from `Application.onCreate()` to find:
   - HTTP client initialization (`OkHttpClient.Builder()`)
   - Base URL configuration (often stored in constants or BuildConfig)
   - DI framework setup (`Dagger`, `Hilt`, `Koin` initialization)

2. Trace user action from Activity:
   - `Activity.onCreate()` → `findViewById()` or view binding → `setOnClickListener()`
   - Click handler → `viewModel.someMethod()` or `presenter.someMethod()`
   - ViewModel/Presenter → `repository.someMethod()`
   - Repository → `apiService.someEndpoint()`

3. Map DI bindings by finding `@Module` classes and reading `@Provides` methods

See [Phase 3: Structure Analysis](#4.3) and [Phase 4: Call Flow Tracing](#4.4) for complete analysis techniques.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:86-129]()

## Phase 5: Semi-Automated API Extraction

Phase 5 combines automated pattern searching with manual source code reading. The `find-api-calls.sh` script performs broad grep searches, then the analyst reads the surrounding source to extract complete API specifications.

### Automated Search Patterns

The script searches for:

| Pattern Type | Search Flag | grep Pattern | Example Match |
|--------------|-------------|--------------|---------------|
| Retrofit | `--retrofit` | `@GET`, `@POST`, `@PUT`, `@DELETE`, `@PATCH` | `@GET("users/{id}")` |
| OkHttp | (default) | `OkHttpClient`, `Request.Builder` | `new Request.Builder().url()` |
| Volley | (default) | `StringRequest`, `JsonObjectRequest` | `new StringRequest(Method.GET, url, ...)` |
| URLs | `--urls` | `http://`, `https://` | `"https://api.example.com/v1/users"` |
| Auth | `--auth` | `Authorization`, `Bearer`, `api_key`, `X-Auth-Token` | `.addHeader("Authorization", "Bearer " + token)` |

### Manual Documentation

For each discovered endpoint, [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:152-173]() specifies this documentation format:

```markdown
### `METHOD /path`

- **Source**: `com.example.api.ApiService` (ApiService.java:42)
- **Base URL**: `https://api.example.com/v1`
- **Path params**: `id` (String)
- **Query params**: `page` (int), `limit` (int)
- **Headers**: `Authorization: Bearer <token>`
- **Request body**: `{ "email": "string", "password": "string" }`
- **Response**: `ApiResponse<User>`
- **Called from**: `LoginActivity → LoginViewModel → UserRepository → ApiService`
```

See [Phase 5: API Extraction and Documentation](#4.5) for complete extraction patterns and [API Extraction Patterns](#7.1) for library-specific search techniques.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:131-175]()

## Workflow Outputs

The workflow produces four distinct deliverables, as specified in [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:177-185]():

1. **Decompiled Source Code**
   - Location: `output/sources/` (or `output/jadx/sources/` and `output/fernflower/sources/` in comparison mode)
   - Contains: Java source files reconstructed from DEX bytecode
   - Format: Standard Java package structure

2. **Architecture Summary**
   - Contents: App structure, main packages, architecture pattern (MVP/MVVM/Clean)
   - Derived from: Phase 3 analysis
   - Format: Structured text document

3. **API Documentation**
   - Contents: All discovered endpoints with methods, paths, parameters, headers, request/response types
   - Derived from: Phase 5 extraction
   - Format: Markdown using the template above

4. **Call Flow Map**
   - Contents: Key execution paths from UI components through business logic to network calls
   - Focus: Authentication flow and main features
   - Derived from: Phase 4 tracing
   - Format: Call chain notation (e.g., `LoginActivity → LoginViewModel → UserRepository → ApiService`)

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:177-185]()

## Interactive Decision Points

The workflow includes several points where user input determines the execution path:

### Optional Dependency Installation

When `check-deps.sh` outputs `INSTALL_OPTIONAL:vineflower` or `INSTALL_OPTIONAL:dex2jar`, the orchestrator should prompt:

```
Optional dependency 'vineflower' is not installed.
Vineflower provides better decompilation quality for complex Java code.
Install now? (y/n)
```

If the user accepts, the workflow calls `install-dep.sh vineflower` and re-runs verification. If declined, the workflow proceeds in degraded mode (jadx only).

### Engine Selection

When the user doesn't specify `--engine`, the orchestrator can prompt based on file type:

- **For APK files**: Default to `jadx` (fastest, includes resources)
- **For JAR/AAR files**: Suggest `fernflower` (better Java quality)
- **When jadx produces warnings**: Suggest re-running with `--engine both` to compare

### Deobfuscation Decision

After initial decompilation, if the source contains many single-letter class names (e.g., `a.b.c.A`), the workflow should suggest:

```
The code appears to be obfuscated.
Re-run with --deobf to attempt automatic deobfuscation? (y/n)
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:36-49](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:64-79]()

## Error Handling and Recovery

The workflow implements these error handling strategies:

### Phase 1 Errors: Missing Required Dependencies

**Exit Code 1 from check-deps.sh:**
- Attempt automatic installation via `install-dep.sh`
- Re-run verification
- If still failing, exit with error and show manual installation instructions

**Exit Code 2 from install-dep.sh (sudo needed but unavailable):**
- Print the exact manual command (e.g., `sudo apt install openjdk-17-jdk`)
- Exit workflow
- Do not proceed to Phase 2

### Phase 2 Errors: Decompilation Failures

**jadx exits with non-zero:**
- If `--engine both` was used: Continue with fernflower output only
- Otherwise: Exit with error, suggest trying different engine

**dex2jar fails:**
- Cannot proceed with fernflower on APK/AAR input
- Suggest using `--engine jadx` instead

**XAPK extraction fails:**
- Verify the file is a valid ZIP archive
- Check for corrupted download

### Phase 5 Errors: No APIs Found

**find-api-calls.sh returns no results:**
- Suggest searching for obfuscated networking code
- Look for `HttpURLConnection`, `URL`, `Socket` as fallback patterns
- Check if the app uses native code (JNI) for network calls

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:36-49]()

---

# Page: Phase 1: Dependency Verification

# Phase 1: Dependency Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh)

</details>



## Purpose and Scope

Phase 1 is the entry gate of the five-phase Android reverse engineering workflow. This phase verifies that all required external tools are installed and available before attempting decompilation. If dependencies are missing, the phase attempts automated installation or prompts the user for manual action. No decompilation occurs until all required dependencies are satisfied.

For information about the decompilation process that follows this phase, see [Phase 2: Decompilation](#4.2). For installation procedures and troubleshooting, see [Setup and Installation Guide](#6.1).

---

## Workflow Position and Control Flow

Phase 1 acts as a blocking gate in the workflow orchestration defined in [SKILL.md:22-49](). The workflow cannot proceed to Phase 2 until this phase exits successfully (exit code 0) with all required dependencies satisfied.

### Phase 1 Execution Model

```mermaid
stateDiagram-v2
    [*] --> check_deps_sh: Phase 1 begins
    
    state "check-deps.sh Execution" as check_deps_sh {
        [*] --> verify_java
        verify_java --> verify_jadx: Java OK
        verify_java --> missing_required: Java missing
        verify_jadx --> check_optional: jadx OK
        verify_jadx --> missing_required: jadx missing
        
        check_optional --> verify_vineflower
        verify_vineflower --> verify_dex2jar
        verify_dex2jar --> verify_apktool
        verify_apktool --> verify_adb
        verify_adb --> report_results
        
        missing_required --> report_results
        report_results --> [*]
    }
    
    check_deps_sh --> exit_code_1: Required missing
    check_deps_sh --> exit_code_0: All required OK
    
    state "install-dep.sh Loop" as install_loop {
        [*] --> select_dep
        select_dep --> detect_env
        detect_env --> try_pkg_manager
        try_pkg_manager --> success: Installed
        try_pkg_manager --> try_local_install: Failed/unavailable
        try_local_install --> success: Installed
        try_local_install --> manual_instructions: Failed
        success --> [*]
        manual_instructions --> [*]
    }
    
    exit_code_1 --> install_loop: Run install-dep.sh
    install_loop --> check_deps_sh: Re-verify
    install_loop --> exit_code_2: Manual action needed
    
    exit_code_0 --> Phase2: Proceed to decompilation
    exit_code_2 --> UserManual: Show instructions
    UserManual --> [*]: Workflow blocked
    
    Phase2 --> [*]: Phase 1 complete
```

**Sources:** [SKILL.md:22-49](), [check-deps.sh:1-130](), [install-dep.sh:1-449]()

---

## Dependency Categories

Phase 1 distinguishes between **required** and **optional** dependencies. The verification logic treats these categories differently in terms of blocking behavior and user prompts.

| Category | Dependencies | Blocking? | If Missing |
|----------|--------------|-----------|------------|
| **Required** | Java JDK 17+, jadx | Yes | `check-deps.sh` exits with code 1; workflow stops until installed |
| **Optional** | Vineflower/Fernflower, dex2jar, apktool, adb | No | Workflow can proceed; user is prompted whether to install |

### Required Dependencies

**Java JDK 17+**
- **Purpose**: Runtime for all Java-based tools (jadx, Fernflower, dex2jar)
- **Detection**: [check-deps.sh:16-39]() verifies `java` command exists and parses version from `java -version` output
- **Version requirement**: Major version ≥ 17

**jadx**
- **Purpose**: Primary decompiler for APK/JAR/AAR files; handles Android resources
- **Detection**: [check-deps.sh:41-49]() checks for `jadx` command in PATH
- **Why required**: Default engine for all decompilation operations; only engine that can decode Android resources

### Optional Dependencies

**Vineflower/Fernflower**
- **Purpose**: Alternative decompiler producing higher-quality Java output for complex code
- **Detection**: [check-deps.sh:52-77]() checks for `vineflower`/`fernflower` commands or JAR files in known locations (`$FERNFLOWER_JAR_PATH`, `~/.local/share/vineflower/vineflower.jar`, etc.)
- **When needed**: Specified with `--engine fernflower` or `--engine both` in decompile script

**dex2jar**
- **Purpose**: Converts DEX bytecode to JAR format for Fernflower processing
- **Detection**: [check-deps.sh:79-85]() checks for `d2j-dex2jar` or `d2j-dex2jar.sh` commands
- **When needed**: Using Fernflower on APK/AAR files (jadx handles these natively)

**apktool**
- **Purpose**: Alternative resource decoder; useful for specialized resource analysis
- **Detection**: [check-deps.sh:87-93]()
- **Usage**: Manual execution outside the standard workflow

**adb**
- **Purpose**: Android Debug Bridge for pulling APKs from connected devices
- **Detection**: [check-deps.sh:95-101]()
- **Usage**: Manual execution outside the standard workflow

**Sources:** [SKILL.md:11-12](), [check-deps.sh:1-130]()

---

## check-deps.sh: Verification Logic

The `check-deps.sh` script implements the detection logic for all dependencies and produces both human-readable and machine-readable output.

### Detection Strategy by Dependency

```mermaid
graph TB
    subgraph "Java Detection"
        J1["command -v java"]
        J2["java -version output"]
        J3["Parse major version"]
        J4{"version >= 17?"}
        J5["[OK] Java N"]
        J6["[MISSING]/[WARN]"]
        J1 --> J2
        J2 --> J3
        J3 --> J4
        J4 -->|Yes| J5
        J4 -->|No| J6
        J1 -->|Not found| J6
    end
    
    subgraph "jadx Detection"
        X1["command -v jadx"]
        X2["jadx --version"]
        X3["[OK] jadx VERSION"]
        X4["[MISSING] jadx"]
        X1 -->|Found| X2
        X2 --> X3
        X1 -->|Not found| X4
    end
    
    subgraph "Vineflower Detection"
        V1["command -v vineflower"]
        V2["command -v fernflower"]
        V3["Check FERNFLOWER_JAR_PATH"]
        V4["Search known JAR paths"]
        V5["[OK] Vineflower/JAR found"]
        V6["[MISSING] optional"]
        V1 -->|Found| V5
        V1 -->|Not found| V2
        V2 -->|Found| V5
        V2 -->|Not found| V3
        V3 -->|Exists| V5
        V3 -->|Not set| V4
        V4 -->|Found| V5
        V4 -->|Not found| V6
    end
    
    subgraph "dex2jar Detection"
        D1["command -v d2j-dex2jar"]
        D2["command -v d2j-dex2jar.sh"]
        D3["[OK] dex2jar"]
        D4["[MISSING] optional"]
        D1 -->|Found| D3
        D1 -->|Not found| D2
        D2 -->|Found| D3
        D2 -->|Not found| D4
    end
    
    subgraph "Output Generation"
        O1["Human-readable status"]
        O2["Machine-readable lines"]
        O3["INSTALL_REQUIRED:dep"]
        O4["INSTALL_OPTIONAL:dep"]
        O5["Exit code"]
        J5 --> O1
        J6 --> O1
        X3 --> O1
        X4 --> O1
        V5 --> O1
        V6 --> O1
        D3 --> O1
        D4 --> O1
        J6 --> O2
        X4 --> O2
        V6 --> O2
        D4 --> O2
        O2 --> O3
        O2 --> O4
        O3 --> O5
        O4 --> O5
    end
```

**Sources:** [check-deps.sh:15-101]()

### Output Format

The script produces two types of output for consumption by the orchestration layer:

**Human-readable status** (stdout):
```
=== Android Reverse Engineering: Dependency Check ===

[OK] Java 17 detected
[OK] jadx 1.4.7 detected
[MISSING] Fernflower/Vineflower not found (optional)
[OK] dex2jar detected
```

**Machine-readable directives** (stdout, after status):
```
INSTALL_REQUIRED:java
INSTALL_OPTIONAL:vineflower
INSTALL_OPTIONAL:dex2jar
```

The orchestration layer in [SKILL.md:32-34]() parses these `INSTALL_REQUIRED` and `INSTALL_OPTIONAL` lines to determine which dependencies need installation.

### Exit Codes

| Exit Code | Meaning | Workflow Action |
|-----------|---------|-----------------|
| `0` | All required dependencies OK | Proceed to Phase 2 |
| `1` | One or more required dependencies missing | Run `install-dep.sh` for each required dependency |

Optional dependencies do not affect the exit code. The script exits 0 even if optional dependencies are missing, allowing the workflow to proceed in degraded mode.

**Sources:** [check-deps.sh:104-129]()

---

## install-dep.sh: Automated Installation

The `install-dep.sh` script implements cross-platform installation logic with graceful degradation from system package managers to local user installations to manual instructions.

### Installation Strategy Decision Tree

```mermaid
graph TB
    Start["install-dep.sh &lt;dep&gt;"]
    Start --> DetectEnv
    
    subgraph "Environment Detection"
        DetectEnv["Detect OS (uname -s)"]
        DetectPkg["Detect package manager"]
        DetectSudo["Check sudo availability"]
        DetectEnv --> DetectPkg
        DetectPkg --> DetectSudo
    end
    
    DetectSudo --> Strategy
    
    subgraph "Installation Strategy"
        Strategy{"Package manager?"}
        Strategy -->|brew| UseBrew["pkg_install via brew"]
        Strategy -->|apt/dnf/pacman| CheckSudo{"Has sudo?"}
        Strategy -->|none| LocalInstall
        
        CheckSudo -->|Yes| UsePkgMgr["pkg_install with sudo"]
        CheckSudo -->|No| ManualSudo["Print manual command"]
        
        UseBrew --> Verify
        UsePkgMgr --> Verify
        ManualSudo --> Exit2["Exit code 2"]
    end
    
    subgraph "Fallback: Local Install"
        LocalInstall["Download from GitHub"]
        LocalInstall --> ExtractTo["Extract to ~/.local/share/"]
        ExtractTo --> Symlink["Symlink to ~/.local/bin/"]
        Symlink --> UpdateProfile["Add to shell profile"]
        UpdateProfile --> Verify
    end
    
    Verify{"Verify installation"}
    Verify -->|Success| Exit0["Exit code 0"]
    Verify -->|Failed| Exit1["Exit code 1"]
    
    Exit0 --> End["Re-run check-deps.sh"]
    Exit1 --> End
    Exit2 --> ShowInstructions["Show to user"]
    ShowInstructions --> End
```

**Sources:** [install-dep.sh:40-80](), [install-dep.sh:82-117](), [install-dep.sh:119-164]()

### Package Manager Detection

The script detects the package manager in this order:

1. **Homebrew** (`brew`): Preferred on macOS and Linux; doesn't require sudo
2. **apt-get**: Debian/Ubuntu; requires sudo
3. **dnf**: Fedora/RHEL; requires sudo
4. **pacman**: Arch Linux; requires sudo

Detection logic: [install-dep.sh:52-60]()

### Installation Methods by Dependency

Each dependency has a dedicated installation function with fallback logic:

#### Java Installation (`install_java`)

```mermaid
graph LR
    Start["install_java()"]
    Check{"java >= 17?"}
    Start --> Check
    Check -->|Already OK| Return0["Return 0"]
    Check -->|Missing| PkgMgr
    
    subgraph "Package Manager Path"
        PkgMgr{"Package manager?"}
        PkgMgr -->|brew| BrewJava["brew install openjdk@17"]
        PkgMgr -->|apt| AptJava["sudo apt install openjdk-17-jdk"]
        PkgMgr -->|dnf| DnfJava["sudo dnf install java-17-openjdk-devel"]
        PkgMgr -->|pacman| PacmanJava["sudo pacman -S jdk17-openjdk"]
        PkgMgr -->|none| ManualJava["Manual: adoptium.net"]
    end
    
    BrewJava --> UpdatePath["Update PATH if needed"]
    AptJava --> Verify
    DnfJava --> Verify
    PacmanJava --> Verify
    ManualJava --> Exit2
    UpdatePath --> Verify["command -v java"]
    Verify --> Return0
```

**Sources:** [install-dep.sh:170-199]()

#### jadx Installation (`install_jadx`)

```mermaid
graph LR
    Start["install_jadx()"]
    Check{"jadx exists?"}
    Start --> Check
    Check -->|Yes| Return0["Return 0"]
    Check -->|No| TryBrew
    
    TryBrew{"brew available?"}
    TryBrew -->|Yes| BrewInstall["brew install jadx"]
    TryBrew -->|No| GitHubInstall
    
    subgraph "GitHub Release Install"
        GitHubInstall["gh_latest_tag('skylot/jadx')"]
        GitHubInstall --> Download["Download ZIP"]
        Download --> Extract["Extract to ~/.local/share/jadx"]
        Extract --> Chmod["chmod +x bin/*"]
        Chmod --> Symlink["ln -sf to ~/.local/bin/jadx"]
        Symlink --> AddProfile["Add ~/.local/bin to PATH"]
    end
    
    BrewInstall --> Return0
    AddProfile --> Return0
```

**Key details:**
- Downloads from `https://github.com/skylot/jadx/releases/download/${tag}/jadx-${version}.zip`
- Extracts to `~/.local/share/jadx/`
- Creates symlinks in `~/.local/bin/` (no sudo required)
- Updates shell profile (`~/.zshrc`, `~/.bashrc`, or `~/.profile`)

**Sources:** [install-dep.sh:201-252]()

#### Vineflower Installation (`install_vineflower`)

Similar to jadx, with fallback to GitHub releases:
- Downloads from `https://github.com/Vineflower/vineflower/releases/download/${tag}/vineflower-${version}.jar`
- Installs to `~/.local/share/vineflower/vineflower.jar`
- Creates wrapper script at `~/.local/bin/vineflower` that executes `java -jar`
- Sets `$FERNFLOWER_JAR_PATH` environment variable

**Sources:** [install-dep.sh:254-314]()

#### dex2jar Installation (`install_dex2jar`)

More complex extraction logic:
- Downloads `https://github.com/pxb1988/dex2jar/releases/download/${tag}/dex-tools-${version}.zip`
- Archive contains nested directory structure
- Script searches for `d2j-dex2jar.sh` location: [install-dep.sh:363-373]()
- Symlinks all `d2j-*.sh` scripts to `~/.local/bin/`

**Sources:** [install-dep.sh:316-388]()

### Exit Codes and Error Handling

| Exit Code | Meaning | Orchestration Action |
|-----------|---------|---------------------|
| `0` | Installation successful | Re-run `check-deps.sh` to verify |
| `1` | Installation failed | Report error; workflow blocked |
| `2` | Manual action required | Display printed instructions to user; workflow blocked |

Exit code 2 is returned when:
- No sudo access is available but system package manager installation requires it
- The printed message contains exact manual commands: [install-dep.sh:75-79]()

Example exit code 2 output:
```
[MANUAL] Run: sudo apt-get install openjdk-17-jdk
         Cannot install automatically. Please install manually and retry.
```

**Sources:** [install-dep.sh:6-10](), [install-dep.sh:75-79]()

---

## Orchestration Integration

Phase 1 integrates with the overall workflow through machine-readable output parsing and exit code checking.

### Workflow Control Flow

```mermaid
sequenceDiagram
    participant Orch as SKILL.md Orchestration
    participant Check as check-deps.sh
    participant Install as install-dep.sh
    participant User as User Prompt
    
    Orch->>Check: Execute
    Check->>Check: Verify all dependencies
    Check->>Orch: INSTALL_REQUIRED:java<br/>INSTALL_OPTIONAL:vineflower<br/>Exit code 1
    
    Orch->>Orch: Parse output
    Orch->>Orch: Extract required list: [java]
    Orch->>Orch: Extract optional list: [vineflower]
    
    loop For each required dependency
        Orch->>Install: install-dep.sh java
        Install->>Install: Detect OS, pkg manager
        Install->>Install: Execute install strategy
        Install->>Orch: Exit code 0 or 2
        alt Exit code 0
            Orch->>Orch: Continue
        else Exit code 2
            Orch->>User: Display manual instructions
            Orch->>Orch: Block workflow
        end
    end
    
    Orch->>User: Optional deps missing. Install?
    User->>Orch: Yes/No
    
    alt User says Yes
        loop For each optional dependency
            Orch->>Install: install-dep.sh vineflower
            Install->>Orch: Exit code 0/1/2
        end
    end
    
    Orch->>Check: Re-verify (execute again)
    Check->>Orch: Exit code 0 (all required OK)
    Orch->>Orch: Proceed to Phase 2
```

**Sources:** [SKILL.md:22-49]()

### User Interaction Points

The workflow prompts the user at two decision points:

1. **Required dependency installation fails with exit code 2**
   - Workflow displays manual installation command
   - User must execute command outside the workflow
   - User then re-invokes the `/decompile` command to retry

2. **Optional dependencies are missing**
   - Per [SKILL.md:47](): "ask the user if they want to install them"
   - User choice determines whether to run `install-dep.sh` for optional deps
   - Workflow proceeds to Phase 2 regardless of user's choice

**Sources:** [SKILL.md:43-47]()

---

## Environment Variables and Shell Configuration

The installation scripts modify the user's shell environment to ensure installed tools are accessible in subsequent shell sessions.

### Modified Variables

| Variable | Purpose | Set By |
|----------|---------|--------|
| `PATH` | Includes `~/.local/bin` for locally-installed executables | All install functions |
| `FERNFLOWER_JAR_PATH` | Direct path to Vineflower/Fernflower JAR file | `install_vineflower` |

### Shell Profile Updates

The `add_to_profile` helper function ([install-dep.sh:143-164]()) updates the user's shell configuration file:

**Detection order:**
1. `~/.zshrc` (if exists)
2. `~/.bashrc` (if exists)
3. `~/.profile` (fallback)

**Behavior:**
- Checks if line already exists to avoid duplicates
- Appends new `export` statements if missing
- Informs user to run `source <profile>` or start a new shell

Example additions:
```bash
export PATH="$HOME/.local/bin:$PATH"
export FERNFLOWER_JAR_PATH="$HOME/.local/share/vineflower/vineflower.jar"
```

**Sources:** [install-dep.sh:143-164](), [install-dep.sh:195](), [install-dep.sh:244](), [install-dep.sh:309-310]()

---

## Re-verification Loop

Phase 1 implements a verification loop to confirm installation success before proceeding:

1. Run `check-deps.sh` → detects missing dependencies
2. Run `install-dep.sh <dep>` for each missing dependency
3. **Re-run `check-deps.sh`** → verify installation worked
4. If still missing: report error and block workflow
5. If all OK: proceed to Phase 2

The re-verification step is explicit in the workflow: [SKILL.md:49]() states "After installation, re-run `check-deps.sh` to confirm everything is in place."

This prevents proceeding with silently failed installations that might only be detected later during decompilation.

**Sources:** [SKILL.md:49]()

---

## Common Failure Scenarios

### Java Version Too Old

**Detection:** [check-deps.sh:27-34]()
```bash
if [[ -n "$java_version" ]] && (( java_version >= REQUIRED_JAVA_MAJOR )); then
  echo "[OK] Java $java_version detected"
else
  echo "[WARN] Java detected but version $java_version is below $REQUIRED_JAVA_MAJOR"
  errors=$((errors + 1))
  missing_required+=("java")
fi
```

**Resolution:** `install-dep.sh java` installs JDK 17 or newer

### Vineflower JAR Not in Standard Locations

**Detection:** [check-deps.sh:60-73]() searches multiple paths:
- `$FERNFLOWER_JAR_PATH` environment variable
- `~/.local/share/vineflower/vineflower.jar`
- `~/fernflower/build/libs/fernflower.jar`
- `~/vineflower/build/libs/vineflower.jar`
- `~/fernflower/fernflower.jar`
- `~/vineflower/vineflower.jar`

**Resolution:** `install-dep.sh vineflower` installs to `~/.local/share/vineflower/vineflower.jar` and sets `$FERNFLOWER_JAR_PATH`

### No sudo Access on Linux

**Scenario:** User on Linux without sudo permissions; system package manager requires sudo

**Handling:** [install-dep.sh:90-95]()
```bash
if [[ "$HAS_SUDO" == true ]]; then
  info "Installing $pkg via apt..."
  sudo apt-get update -qq && sudo apt-get install -y -qq "$pkg"
else
  manual "Run: sudo apt-get install $pkg"
fi
```

**Result:** Script exits with code 2, prints manual command, workflow blocks until user resolves

### GitHub API Rate Limiting

**Scenario:** `gh_latest_tag` function fails due to GitHub API rate limits

**Handling:** Fallback to known versions, e.g., [install-dep.sh:336-339]():
```bash
tag=$(gh_latest_tag "pxb1988/dex2jar")
if [[ -z "$tag" ]]; then
  # Fallback: pxb1988 hasn't released in a while, try known version
  tag="v2.4"
fi
```

**Sources:** [check-deps.sh:1-130](), [install-dep.sh:1-449]()

---

# Page: Phase 2: Decompilation

# Phase 2: Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



## Purpose and Scope

Phase 2 executes the actual decompilation of Android packages and Java archives into readable source code. This phase is orchestrated by the `decompile.sh` script, which handles multiple input formats (APK, XAPK, JAR, AAR), manages two decompilation engines (jadx and Fernflower/Vineflower), and produces organized output directories containing Java source files and optionally decoded resources.

This page focuses on the decompilation execution mechanics. For dependency verification that must occur before this phase, see [Phase 1: Dependency Verification](#4.1). For analyzing the decompiled output, see [Phase 3: Structure Analysis](#4.3). For detailed usage documentation of individual decompiler tools, see [jadx Decompiler Reference](#6.2) and [Fernflower/Vineflower Reference](#6.3).

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:51-84]()

---

## Entry Point and Script Invocation

Phase 2 begins with the execution of the `decompile.sh` wrapper script, which provides a unified interface for multiple decompilation engines and file formats. The script is invoked from the workflow orchestration layer defined in `SKILL.md`.

### Command Syntax

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/decompile.sh [OPTIONS] <file>
```

### Available Options

| Option | Description | Default |
|--------|-------------|---------|
| `-o, --output DIR` | Custom output directory path | `<filename>-decompiled` |
| `--deobf` | Enable deobfuscation/renaming of obfuscated identifiers | Disabled |
| `--no-res` | Skip resource decoding (code-only, faster) | Resources decoded |
| `--engine ENGINE` | Select decompiler: `jadx`, `fernflower`, or `both` | `jadx` |

The script performs argument parsing at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:48-58]() and validates inputs at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:61-87]().

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:56-68](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:5-39]()

---

## Decompilation Engine Architecture

The system supports three decompilation modes implemented through the `--engine` parameter. Each engine has specific capabilities and use cases determined by the input file format and desired output quality.

### Engine Selection Decision Tree

```mermaid
graph TD
    Input["Input File<br/>(APK/XAPK/JAR/AAR)"]
    EngineChoice["--engine Parameter"]
    
    JADX_Mode["ENGINE='jadx'"]
    FERN_Mode["ENGINE='fernflower'"]
    BOTH_Mode["ENGINE='both'"]
    
    Input --> EngineChoice
    EngineChoice --> JADX_Mode
    EngineChoice --> FERN_Mode
    EngineChoice --> BOTH_Mode
    
    JADX_Mode --> CheckFormat_J["Check file format"]
    CheckFormat_J -->|"APK/JAR/AAR"| run_jadx["run_jadx()"]
    CheckFormat_J -->|"XAPK"| XAPKFlow_J["Extract XAPK<br/>then run_jadx()"]
    
    FERN_Mode --> CheckFormat_F["Check file format"]
    CheckFormat_F -->|"JAR"| run_fernflower["run_fernflower()"]
    CheckFormat_F -->|"APK/AAR"| Dex2Jar["find_dex2jar()<br/>Convert DEX→JAR"]
    CheckFormat_F -->|"XAPK"| XAPKFlow_F["Extract XAPK<br/>then dex2jar + run_fernflower()"]
    Dex2Jar --> run_fernflower
    
    BOTH_Mode --> Sequential["Sequential Execution"]
    Sequential --> Pass1["Pass 1: run_jadx()<br/>→ output/jadx/"]
    Sequential --> Pass2["Pass 2: run_fernflower()<br/>→ output/fernflower/"]
    Pass2 --> Comparison["print_comparison()"]
    
    run_jadx --> Output_J["sources/<br/>resources/"]
    run_fernflower --> Output_F["sources/"]
    XAPKFlow_J --> Output_J
    XAPKFlow_F --> Output_F
    Comparison --> Output_Both["jadx/<br/>fernflower/"]
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:81-87](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:285-328]()

### Engine Capabilities Matrix

| Engine | APK Native | JAR Native | Resources | Deobfuscation | Quality on Complex Code |
|--------|-----------|-----------|-----------|---------------|------------------------|
| `jadx` | ✓ | ✓ | ✓ | ✓ (`--deobf`) | Good |
| `fernflower` | ✗ (needs dex2jar) | ✓ | ✗ | ✓ (`-ren=1`) | Excellent (lambdas, generics, streams) |
| `both` | ✓ | ✓ | ✓ (jadx only) | ✓ | Best (comparison enables choosing better output per class) |

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:69-79]()

### Engine Selection Strategy from Workflow

The workflow documentation defines recommended engine choices:

| Situation | Recommended Engine | Rationale |
|-----------|-------------------|-----------|
| First pass on any APK | `jadx` | Fastest, handles resources, broad compatibility |
| JAR/AAR library analysis | `fernflower` | Better Java output quality |
| jadx output has warnings/broken code | `both` | Compare outputs to find cleanest decompilation per class |
| Complex lambdas, generics, streams | `fernflower` | Superior handling of modern Java constructs |
| Quick overview of large APK | `jadx --no-res` | Skip resource decoding for speed |

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:69-79]()

---

## File Format Processing Pipeline

The script handles five input formats through a transformation pipeline that converts everything to a format suitable for the selected decompilation engine.

### Format Detection and Validation

File format detection occurs at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-79]() using file extension matching:

```bash
ext="${INPUT_FILE##*.}"
ext_lower=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
case "$ext_lower" in
  apk|xapk|jar|aar) ;;
  *)
    echo "Error: Unsupported file type '.$ext'. Expected .apk, .xapk, .jar, or .aar" >&2
    exit 1
    ;;
esac
```

### File Transformation Flow

```mermaid
graph LR
    APK["APK File"]
    XAPK["XAPK File"]
    JAR["JAR File"]
    AAR["AAR File"]
    
    XAPK_Extract["unzip -qo<br/>XAPK_EXTRACTED_DIR"]
    APK_List["XAPK_APK_FILES[]<br/>array"]
    
    DEX_Check{"Engine requires<br/>JAR input?"}
    Dex2Jar_Func["find_dex2jar()<br/>d2j-dex2jar"]
    JAR_Converted["${BASENAME}-dex2jar.jar"]
    
    JADX_Func["run_jadx()<br/>lines 164-188"]
    FERN_Func["run_fernflower()<br/>lines 191-255"]
    
    Output_jadx["jadx output:<br/>sources/<br/>resources/"]
    Output_fern["fernflower output:<br/>sources/"]
    
    XAPK --> XAPK_Extract
    XAPK_Extract --> APK_List
    APK_List --> APK
    
    APK --> DEX_Check
    AAR --> DEX_Check
    JAR --> DEX_Check
    
    DEX_Check -->|"fernflower<br/>on APK/AAR"| Dex2Jar_Func
    DEX_Check -->|"jadx OR<br/>fernflower on JAR"| JADX_Func
    DEX_Check -->|"jadx OR<br/>fernflower on JAR"| FERN_Func
    
    Dex2Jar_Func --> JAR_Converted
    JAR_Converted --> FERN_Func
    
    JADX_Func --> Output_jadx
    FERN_Func --> Output_fern
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-130](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-224]()

### Critical Path: APK to Fernflower

When using Fernflower on APK or AAR files, an intermediate conversion is mandatory because Fernflower only accepts JAR input. This conversion is performed by the `dex2jar` tool:

1. **DEX extraction**: APK/AAR contains `classes.dex` (Dalvik bytecode)
2. **JAR conversion**: `dex2jar` converts DEX → JAR (Java bytecode) at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:213-220]()
3. **Decompilation**: Fernflower processes the intermediate JAR

The conversion command executed:
```bash
"$d2j" -f -o "$converted_jar" "$INPUT_FILE_ABS"
```

The intermediate JAR is cleaned up after decompilation at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:252-254]().

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-224](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:81-82]()

---

## XAPK Bundle Processing

XAPK files are ZIP archives containing multiple APK files (base APK + split APKs), optional OBB data files, and a `manifest.json` metadata file. They are distributed by third-party app stores like APKPure.

### XAPK Extraction Workflow

```mermaid
sequenceDiagram
    participant Script as decompile.sh
    participant FS as File System
    participant TmpDir as XAPK_EXTRACTED_DIR
    participant Array as XAPK_APK_FILES[]
    
    Script->>Script: "Detect ext_lower == 'xapk'"
    Script->>FS: "mktemp -d /tmp/xapk-extract-XXXXXX"
    FS-->>Script: "Temp directory path"
    Script->>TmpDir: "unzip -qo INPUT_FILE"
    
    TmpDir->>Script: "Check manifest.json exists"
    Script->>Script: "cat manifest.json (display)"
    
    Script->>TmpDir: "find . -name '*.apk' -print0 | sort -z"
    TmpDir-->>Array: "Populate array with APK paths"
    
    Script->>Script: "Validate: array length > 0"
    Script->>Script: "Display: Found N APK(s)"
    
    loop For each APK in array
        Script->>Script: "apk_name = basename(apk_file, .apk)"
        Script->>Script: "decompile_single(apk_file, OUTPUT_DIR/apk_name)"
    end
    
    Script->>FS: "cp manifest.json OUTPUT_DIR/xapk-manifest.json"
    Script->>TmpDir: "rm -rf XAPK_EXTRACTED_DIR"
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-130](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:335-370]()

### XAPK Manifest Preservation

The `manifest.json` file from the XAPK archive is copied to the output directory for reference at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:340-342](). This manifest typically contains:

- Package name and version information
- List of split APKs and their configurations (architecture, density, language)
- Required Android API level
- Permissions

### Multiple APK Handling

Each APK within an XAPK is decompiled into a separate subdirectory:

```
output-directory/
├── xapk-manifest.json          # Copied from archive
├── base/                       # Base APK decompilation
│   ├── sources/
│   └── resources/
├── config.arm64_v8a/          # Architecture split
│   └── sources/
├── config.xxhdpi/             # Density split
│   └── sources/
└── config.en/                 # Language split
    └── sources/
```

This structure is created by the loop at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362]().

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:335-370](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:61]()

---

## Decompilation Engine Implementation

The script implements two decompilation functions that wrap the underlying tools with appropriate arguments and error handling.

### jadx Engine (run_jadx)

```mermaid
graph TB
    Entry["run_jadx(out_dir)"]
    CheckCmd["command -v jadx"]
    BuildArgs["Build args[] array"]
    
    AddOutDir["args += '-d' out_dir"]
    CheckDeobf{"DEOBF == true"}
    AddDeobf["args += '--deobf'"]
    CheckNoRes{"NO_RES == true"}
    AddNoRes["args += '--no-res'"]
    AddBadCode["args += '--show-bad-code'"]
    AddInput["args += INPUT_FILE_ABS"]
    
    Execute["jadx args[@]"]
    CountFiles["find sources/ -name '*.java' | wc -l"]
    Display["Echo: Java files decompiled by jadx: count"]
    
    Entry --> CheckCmd
    CheckCmd -->|"Not found"| Error["Error: jadx not installed<br/>return 1"]
    CheckCmd -->|"Found"| BuildArgs
    
    BuildArgs --> AddOutDir
    AddOutDir --> CheckDeobf
    CheckDeobf -->|"Yes"| AddDeobf
    CheckDeobf -->|"No"| CheckNoRes
    AddDeobf --> CheckNoRes
    CheckNoRes -->|"Yes"| AddNoRes
    CheckNoRes -->|"No"| AddBadCode
    AddNoRes --> AddBadCode
    AddBadCode --> AddInput
    AddInput --> Execute
    Execute --> CountFiles
    CountFiles --> Display
```

**Implementation Details**:

- **Location**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-188]()
- **Command verification**: Uses `command -v jadx` to check availability
- **Output structure**: Creates `sources/` and `resources/` subdirectories
- **Error handling**: Returns exit code 1 if jadx is not found
- **Special flag**: `--show-bad-code` forces output even when decompilation is imperfect

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-188]()

### Fernflower Engine (run_fernflower)

```mermaid
graph TB
    Entry["run_fernflower(out_dir)"]
    FindJar["find_fernflower_jar()"]
    CheckJar{"JAR found?"}
    CheckFormat{"ext_lower == 'apk'<br/>OR 'aar'?"}
    
    FindDex["find_dex2jar()"]
    CheckDex{"dex2jar found?"}
    RunDex["d2j-dex2jar -f -o converted_jar INPUT_FILE_ABS"]
    ValidateJar{"converted_jar<br/>exists?"}
    SetJarInput["jar_to_decompile = converted_jar"]
    SetDirectInput["jar_to_decompile = INPUT_FILE_ABS"]
    
    BuildFFArgs["Build ff_args[]:<br/>-dgs=1, -mpm=60"]
    CheckDeobf{"DEOBF == true"}
    AddRen["ff_args += '-ren=1'"]
    AddInputOutput["ff_args += jar_to_decompile, out_dir"]
    
    Execute["java -jar ff_jar ff_args[@]"]
    ExtractResult["result_jar = out_dir/basename(jar_to_decompile)"]
    UnzipSources["unzip -qo result_jar -d sources_dir"]
    Cleanup["rm -f result_jar<br/>rm -f converted_jar"]
    CountFiles["find sources/ -name '*.java' | wc -l"]
    
    Entry --> FindJar
    FindJar --> CheckJar
    CheckJar -->|"Not found"| Error1["Error: Fernflower JAR not found<br/>return 1"]
    CheckJar -->|"Found"| CheckFormat
    
    CheckFormat -->|"Yes"| FindDex
    CheckFormat -->|"No (JAR)"| SetDirectInput
    
    FindDex --> CheckDex
    CheckDex -->|"Not found"| Error2["Error: dex2jar required<br/>return 1"]
    CheckDex -->|"Found"| RunDex
    RunDex --> ValidateJar
    ValidateJar -->|"Failed"| Error3["Error: dex2jar conversion failed<br/>return 1"]
    ValidateJar -->|"Success"| SetJarInput
    
    SetJarInput --> BuildFFArgs
    SetDirectInput --> BuildFFArgs
    BuildFFArgs --> CheckDeobf
    CheckDeobf -->|"Yes"| AddRen
    CheckDeobf -->|"No"| AddInputOutput
    AddRen --> AddInputOutput
    AddInputOutput --> Execute
    Execute --> ExtractResult
    ExtractResult --> UnzipSources
    UnzipSources --> Cleanup
    Cleanup --> CountFiles
```

**Implementation Details**:

- **Location**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:191-255]()
- **JAR discovery**: Searches `FERNFLOWER_JAR_PATH` environment variable and common paths at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:133-150]()
- **Fernflower arguments**:
  - `-dgs=1`: Decompile generic signatures
  - `-mpm=60`: Maximum 60 seconds per method (prevents hangs on obfuscated code)
  - `-ren=1`: Rename obfuscated identifiers (when `--deobf` enabled)
- **Output format**: Fernflower produces a JAR containing `.java` files, which is extracted to `sources/` directory
- **Cleanup**: Removes intermediate dex2jar JAR and Fernflower result JAR

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:191-255](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:133-150]()

---

## Output Directory Structure

The output directory structure varies based on the selected engine and whether comparison mode is active.

### Single Engine Output (jadx or fernflower)

```
<basename>-decompiled/
├── sources/                    # Java source files
│   ├── android/
│   ├── androidx/
│   ├── com/
│   │   └── example/
│   │       └── app/
│   │           ├── MainActivity.java
│   │           ├── data/
│   │           ├── network/
│   │           └── ui/
│   ├── kotlin/
│   └── ...
├── resources/                  # Decoded resources (jadx only)
│   ├── AndroidManifest.xml
│   ├── res/
│   │   ├── layout/
│   │   ├── drawable/
│   │   └── values/
│   └── assets/
└── deobf-mapping.txt          # Obfuscation mappings (if --deobf used)
```

The `resources/` directory is only created by jadx, as Fernflower is a pure Java decompiler without resource decoding capability.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-188]()

### Comparison Mode Output (--engine both)

```
<basename>-decompiled/
├── jadx/                       # jadx decompilation
│   ├── sources/
│   └── resources/
├── fernflower/                 # Fernflower decompilation
│   └── sources/
└── comparison-summary.txt      # Statistics (not saved to file, printed to stdout)
```

This structure is created by the `both` case at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:294-323](), which executes both engines sequentially and outputs to separate subdirectories.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:294-323]()

### XAPK Multi-APK Output

```
<basename>-decompiled/
├── xapk-manifest.json         # XAPK metadata
├── base/                       # Base APK
│   ├── sources/
│   └── resources/
├── config.arm64_v8a/          # Architecture split
│   ├── sources/
│   └── resources/
└── config.en/                 # Language split
    ├── sources/
    └── resources/
```

Each APK receives its own subdirectory, named after the APK filename without extension, created by the loop at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362]().

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:335-370]()

---

## Comparison Mode Analysis

When using `--engine both`, the script runs both decompilers and produces a comparison summary to help identify which engine produced better output for the application.

### Comparison Metrics

The comparison analysis at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:305-323]() collects three metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| **File Count** | Number of `.java` files produced | `find sources/ -name "*.java" \| wc -l` |
| **jadx Warning Count** | Files containing decompilation warnings/errors | `grep -rl 'JADX WARNING\|JADX WARN\|JADX ERROR\|Code decompiled incorrectly' sources/` |
| **Quality Indicator** | Classes where jadx struggled | Classes with warnings should be reviewed in Fernflower output |

### Comparison Output Example

```
=== Comparison ===
jadx:        4,283 Java files
Fernflower:  4,197 Java files
jadx files with warnings/errors: 127

Tip: compare specific classes between jadx/ and fernflower/ to pick the better output.
```

### Usage Strategy for Comparison Mode

The comparison mode enables a selective best-of-both approach:

1. **Initial pass**: Review the warning count from jadx
2. **Identify problem areas**: Use `grep -rl 'JADX WARNING'` to find problematic classes
3. **Compare specific files**: For each class with warnings, examine both:
   - `output/jadx/sources/com/example/ProblemClass.java`
   - `output/fernflower/sources/com/example/ProblemClass.java`
4. **Select better version**: Use the decompilation that is more readable/correct

This strategy is recommended in the workflow at [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:79]().

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:305-323](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:79]()

---

## Decompilation Options and Their Effects

The script accepts four options that modify decompilation behavior. Understanding their effects is critical for effective analysis.

### --deobf (Deobfuscation)

**Purpose**: Rename obfuscated class/method/field names to more readable identifiers

**jadx implementation** ([plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:174]()):
```bash
[[ "$DEOBF" == true ]] && args+=("--deobf")
```

**Fernflower implementation** ([plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:229-231]()):
```bash
if [[ "$DEOBF" == true ]]; then
  ff_args+=("-ren=1")
fi
```

**Effect**:
- Transforms: `class a { void a() { b b = new b(); } }`
- Into: `class ClassA { void methodA() { TypeB varB = new TypeB(); } }`
- Creates `deobf-mapping.txt` with original→renamed mappings (jadx only)

**When to use**: Always use on apps protected by ProGuard/R8. Essential for comprehension of commercial applications.

### --no-res (Skip Resources)

**Purpose**: Decompile only code, skip resource decoding

**Implementation** ([plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:175]()):
```bash
[[ "$NO_RES" == true ]] && args+=("--no-res")
```

**Effect**:
- No `resources/` directory created
- No `AndroidManifest.xml` decoded
- Decompilation completes 2-5x faster
- Missing: layout XMLs, drawables, strings

**When to use**: 
- Quick code-only analysis
- API endpoint extraction (resources not needed)
- Large APKs where resources are not relevant

**Warning**: You will need `AndroidManifest.xml` for Phase 3 (Structure Analysis). Re-run without `--no-res` if needed.

### -o, --output (Custom Output Directory)

**Purpose**: Specify custom output location instead of default `<basename>-decompiled`

**Implementation** ([plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:50](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:92-94]()):
```bash
if [[ -z "$OUTPUT_DIR" ]]; then
  OUTPUT_DIR="${BASENAME}-decompiled"
fi
```

**When to use**:
- Organizing multiple decompilations
- Writing output to specific project structure
- Avoiding filename collisions

### --engine (Engine Selection)

**Purpose**: Choose decompilation engine or comparison mode

**Implementation** ([plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:285-328]()):

```bash
case "$ENGINE" in
  jadx)
    run_jadx "$out_dir"
    ;;
  fernflower)
    run_fernflower "$out_dir"
    ;;
  both)
    run_jadx "$out_dir/jadx"
    run_fernflower "$out_dir/fernflower"
    ;;
esac
```

See [Engine Selection Strategy](#engine-selection-strategy-from-workflow) above for detailed selection guidance.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:172-176](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:285-328]()

---

## Error Handling and Exit Codes

The script implements comprehensive error handling with informative exit codes for automation and debugging.

### Exit Code Schema

| Exit Code | Condition | Location |
|-----------|-----------|----------|
| `0` | Successful decompilation | Normal exit |
| `1` | Invalid arguments, file not found, unsupported format | [decompile.sh:63](), [decompile.sh:67](), [decompile.sh:77]() |
| `1` | jadx not found | [decompile.sh:169]() |
| `1` | Fernflower JAR not found | [decompile.sh:199]() |
| `1` | dex2jar not found (required for APK→Fernflower) | [decompile.sh:210]() |
| `1` | dex2jar conversion failed | [decompile.sh:218]() |
| `1` | No APK files found in XAPK | [decompile.sh:122]() |

### Error Messages

All error messages are written to stderr with descriptive context:

```bash
echo "Error: jadx is not installed or not in PATH." >&2
echo "Error: Fernflower/Vineflower JAR not found." >&2
echo "Set FERNFLOWER_JAR_PATH or see references/setup-guide.md" >&2
echo "Error: dex2jar is required to use Fernflower on .apk files." >&2
echo "Install dex2jar — see references/setup-guide.md" >&2
```

The error messages reference the setup guide for resolution steps, creating a self-documenting failure path.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:62-77](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:168-169](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:197-210]()

---

## Integration with Phase 1 and Phase 3

Phase 2 executes only after Phase 1 confirms all required dependencies are available. It produces the output that Phase 3 analyzes.

### Prerequisite Check from Phase 1

Before executing `decompile.sh`, the workflow must verify dependencies:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/android-reverse-engineering/scripts/check-deps.sh
```

The workflow explicitly states at [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:49]():
> "Do not proceed to Phase 2 until all required dependencies are OK."

Required dependencies for Phase 2:
- **Java JDK 17+**: Runtime for all decompilers
- **jadx**: Required for default engine
- **Fernflower/Vineflower**: Optional, for `--engine fernflower` or `--engine both`
- **dex2jar**: Optional, required only when using Fernflower on APK/AAR files

### Output Consumed by Phase 3

Phase 3 (Structure Analysis) immediately navigates the decompiled output:

1. **Read AndroidManifest.xml** from `<output>/resources/AndroidManifest.xml` (requires resources not skipped)
2. **Survey package structure** under `<output>/sources/`
3. **Identify architecture patterns** by examining class names and package organization

This dependency is documented at [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:86-107]().

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:49](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:86-107]()

---

# Page: Phase 3: Structure Analysis

# Phase 3: Structure Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md)

</details>



**Purpose**: This page documents Phase 3 of the five-phase workflow, which analyzes the decompiled output to understand application architecture, component organization, and design patterns. This phase translates raw decompiled code into a structured understanding of how the application is organized.

**Scope**: Phase 3 begins after successful decompilation (Phase 2) and produces an architecture summary that guides subsequent call flow tracing (Phase 4) and API extraction (Phase 5). This is a manual analysis phase that involves navigating the output directory, reading key files, and identifying structural patterns.

For information about the decompilation process that precedes this phase, see [Phase 2: Decompilation](#4.2). For information about tracing execution flows after structure analysis, see [Phase 4: Call Flow Tracing](#4.4).

---

## Overview

Phase 3 transforms the decompiled file tree into actionable architectural knowledge. The analyst examines three primary artifacts:

1. **AndroidManifest.xml** — declares all application components, permissions, and the application class
2. **Package directory structure** — reveals code organization and third-party library usage
3. **Class naming patterns** — indicates the architectural pattern (MVP, MVVM, Clean Architecture)

This phase is defined in [SKILL.md:85-107]() and produces an architecture summary that identifies entry points, component relationships, and likely locations of network code.

**Sources**: [SKILL.md:85-107]()

---

## Phase 3 Workflow Diagram

```mermaid
flowchart TB
    Start["Phase 2 Complete:<br/>Decompiled Output Ready"]
    
    ManifestRead["Read AndroidManifest.xml<br/>resources/AndroidManifest.xml"]
    
    ManifestExtract["Extract:<br/>- Launcher Activity<br/>- All Activities/Services<br/>- Permissions (INTERNET, etc)<br/>- Application class"]
    
    PackageSurvey["Survey Package Structure<br/>sources/"]
    
    PackageIdentify["Identify:<br/>- Main app packages<br/>- Third-party libraries<br/>- Network-related packages<br/>(api, network, retrofit, http)"]
    
    ArchDetect["Detect Architecture Pattern"]
    
    MVP["MVP Pattern:<br/>Look for Presenter classes"]
    MVVM["MVVM Pattern:<br/>Look for ViewModel,<br/>LiveData, StateFlow"]
    Clean["Clean Architecture:<br/>Look for domain/, data/,<br/>presentation/ packages"]
    
    Summary["Generate Architecture Summary:<br/>- Component list<br/>- Package map<br/>- Pattern identification<br/>- Network code locations"]
    
    Phase4["Proceed to Phase 4:<br/>Call Flow Tracing"]
    
    Start --> ManifestRead
    ManifestRead --> ManifestExtract
    ManifestExtract --> PackageSurvey
    PackageSurvey --> PackageIdentify
    PackageIdentify --> ArchDetect
    
    ArchDetect --> MVP
    ArchDetect --> MVVM
    ArchDetect --> Clean
    
    MVP --> Summary
    MVVM --> Summary
    Clean --> Summary
    
    Summary --> Phase4
```

**Sources**: [SKILL.md:85-107]()

---

## AndroidManifest.xml Analysis

The `AndroidManifest.xml` file is the definitive source for application component declarations. After decompilation, it is located at:

```
<output-dir>/resources/AndroidManifest.xml
```

### Component Identification

The manifest declares all entry points into the application:

| Component Type | Purpose | Manifest Element |
|---|---|---|
| **Activity** | UI screens | `<activity>` |
| **Service** | Background work | `<service>` |
| **BroadcastReceiver** | System event handlers | `<receiver>` |
| **ContentProvider** | Data sharing | `<provider>` |

The launcher Activity is identified by the intent filter:

```xml
<intent-filter>
    <action android:name="android.intent.action.MAIN" />
    <category android:name="android.intent.category.LAUNCHER" />
</intent-filter>
```

This Activity is the primary entry point for Phase 4 call flow tracing.

**Sources**: [SKILL.md:91-96](), [call-flow-analysis.md:5-30]()

### Permissions Analysis

Permissions indicate application capabilities. Key permissions for reverse engineering:

| Permission | Implication |
|---|---|
| `INTERNET` | App makes network requests |
| `ACCESS_NETWORK_STATE` | App checks connectivity |
| `READ_PHONE_STATE` | App may collect device identifiers |
| `WRITE_EXTERNAL_STORAGE` | App persists data locally |
| `CAMERA` | App captures images/video |
| `ACCESS_FINE_LOCATION` | App tracks user location |

The presence of `INTERNET` permission confirms network activity and justifies Phase 5 API extraction.

**Sources**: [SKILL.md:94]()

### Application Class Identification

The `<application>` element's `android:name` attribute declares a custom Application subclass:

```xml
<application android:name="com.example.MyApplication" ...>
```

This class is critical because its `onCreate()` method typically:
- Initializes the HTTP client (Retrofit, OkHttp)
- Sets up dependency injection (Dagger, Hilt)
- Configures base URLs and API keys
- Initializes analytics and crash reporting

Reading the Application class first reveals global configuration before tracing individual call flows.

**Sources**: [SKILL.md:96](), [call-flow-analysis.md:69-86]()

---

## Manifest Analysis to Code Entities Mapping

```mermaid
graph LR
    subgraph "AndroidManifest.xml<br/>resources/AndroidManifest.xml"
        LauncherIntent["&lt;activity android:name=<br/>.ui.MainActivity&gt;<br/>&lt;intent-filter&gt;<br/>ACTION_MAIN<br/>LAUNCHER<br/>&lt;/intent-filter&gt;"]
        
        ServiceDecl["&lt;service android:name=<br/>.sync.DataSyncService&gt;"]
        
        AppClass["&lt;application<br/>android:name=<br/>.MyApplication&gt;"]
        
        Perms["&lt;uses-permission<br/>android:name=<br/>INTERNET /&gt;"]
    end
    
    subgraph "Source Code Files<br/>sources/"
        MainActivityFile["com/example/ui/<br/>MainActivity.java"]
        
        ServiceFile["com/example/sync/<br/>DataSyncService.java"]
        
        AppFile["com/example/<br/>MyApplication.java"]
        
        NetworkPkg["com/example/network/<br/>*.java files"]
    end
    
    LauncherIntent -->|"Maps to"| MainActivityFile
    ServiceDecl -->|"Maps to"| ServiceFile
    AppClass -->|"Maps to"| AppFile
    Perms -->|"Requires"| NetworkPkg
    
    MainActivityFile -.->|"Entry point for<br/>Phase 4 tracing"| TraceStart["Call Flow Tracing<br/>Phase 4"]
    
    AppFile -.->|"Global config<br/>read first"| TraceStart
```

**Sources**: [SKILL.md:91-96](), [call-flow-analysis.md:5-30](), [call-flow-analysis.md:69-86]()

---

## Package Structure Survey

The `sources/` directory contains all decompiled Java code. The structure reveals:

### App Code vs Third-Party Libraries

```
sources/
├── com/example/myapp/          # Main application code
│   ├── ui/                     # Activities, Fragments
│   ├── viewmodel/              # ViewModels (MVVM pattern)
│   ├── repository/             # Data layer
│   ├── network/                # API interfaces and client
│   ├── model/                  # Data classes
│   └── MyApplication.java      # Application class
├── retrofit2/                  # Third-party library
├── okhttp3/                    # Third-party library
├── com/google/gson/            # Third-party library
└── androidx/                   # AndroidX framework
```

**Key packages to identify**:

| Package Pattern | Purpose | Relevance to API Extraction |
|---|---|---|
| `*.api.*` | API interface definitions | High — contains Retrofit interfaces |
| `*.network.*` | Network layer | High — HTTP client configuration |
| `*.data.*` | Data layer | Medium — repository classes call APIs |
| `*.repository.*` | Repository pattern | High — aggregates API calls |
| `*.service.*` | Service layer | Medium — may contain API services |
| `*.retrofit.*` | Retrofit-specific code | High — API definitions |
| `*.http.*` | HTTP utilities | Medium — custom HTTP logic |

Phase 3 creates a map of these packages to guide Phase 5 API extraction scripts.

**Sources**: [SKILL.md:97-101]()

---

## Architecture Pattern Detection

Android applications typically follow one of three patterns:

### MVP (Model-View-Presenter)

**Indicators**:
- Classes named `*Presenter`, `*PresenterImpl`
- View interfaces: `*View`, `*Contract`
- Presenter receives view callbacks, calls model

**Call flow**: `Activity → Presenter → Model/Repository → API`

**Sources**: [SKILL.md:103]()

### MVVM (Model-View-ViewModel)

**Indicators**:
- Classes named `*ViewModel` (extends `androidx.lifecycle.ViewModel`)
- Use of `LiveData`, `MutableLiveData`, `StateFlow`, `SharedFlow`
- Activity/Fragment observes ViewModel

**Call flow**: `Activity → ViewModel → Repository → API`

**Sources**: [SKILL.md:104]()

### Clean Architecture

**Indicators**:
- Package structure: `domain/`, `data/`, `presentation/`
- `domain/` contains `UseCase` or `Interactor` classes
- `data/` contains `Repository` implementations
- Clear layer separation

**Call flow**: `Activity → ViewModel → UseCase → Repository → API`

**Sources**: [SKILL.md:105]()

---

## Architecture Pattern to Package Structure Mapping

```mermaid
graph TB
    subgraph "MVP Pattern Detection"
        MVPClasses["Search for classes:<br/>*Presenter.java<br/>*PresenterImpl.java<br/>*Contract.java"]
        
        MVPFlow["Call flow:<br/>Activity → Presenter<br/>→ Repository → API"]
        
        MVPExample["Example:<br/>LoginActivity.java<br/>LoginPresenter.java<br/>UserRepository.java<br/>ApiService.java"]
    end
    
    subgraph "MVVM Pattern Detection"
        MVVMClasses["Search for classes:<br/>*ViewModel.java<br/>extends ViewModel<br/>LiveData, StateFlow"]
        
        MVVMFlow["Call flow:<br/>Activity → ViewModel<br/>→ Repository → API"]
        
        MVVMExample["Example:<br/>LoginActivity.java<br/>LoginViewModel.java<br/>UserRepository.java<br/>ApiService.java"]
    end
    
    subgraph "Clean Architecture Detection"
        CleanPkgs["Search for packages:<br/>domain/<br/>data/<br/>presentation/"]
        
        CleanClasses["Search for classes:<br/>*UseCase.java<br/>*Interactor.java<br/>*RepositoryImpl.java"]
        
        CleanFlow["Call flow:<br/>Activity → ViewModel<br/>→ UseCase → Repository → API"]
        
        CleanExample["Example:<br/>presentation/LoginActivity.java<br/>presentation/LoginViewModel.java<br/>domain/LoginUseCase.java<br/>data/UserRepositoryImpl.java<br/>data/remote/ApiService.java"]
    end
    
    PackageStructure["Decompiled Package Structure<br/>sources/com/example/"]
    
    PackageStructure -->|"Contains Presenter classes"| MVPClasses
    PackageStructure -->|"Contains ViewModel classes"| MVVMClasses
    PackageStructure -->|"Has domain/data/presentation"| CleanPkgs
    
    MVPClasses --> MVPFlow
    MVPFlow --> MVPExample
    
    MVVMClasses --> MVVMFlow
    MVVMFlow --> MVVMExample
    
    CleanPkgs --> CleanClasses
    CleanClasses --> CleanFlow
    CleanFlow --> CleanExample
    
    MVPExample -.->|"Informs Phase 4<br/>tracing strategy"| Phase4["Phase 4: Call Flow Tracing"]
    MVVMExample -.-> Phase4
    CleanExample -.-> Phase4
```

**Sources**: [SKILL.md:102-106]()

---

## Structure Analysis Checklist

Use this checklist to ensure complete Phase 3 analysis:

### AndroidManifest.xml Review

- [ ] Identify launcher Activity
- [ ] List all Activities
- [ ] List all Services
- [ ] List all BroadcastReceivers
- [ ] List all ContentProviders
- [ ] Note all permissions (especially `INTERNET`)
- [ ] Find Application class name
- [ ] Record minimum/target SDK versions

### Package Structure Survey

- [ ] Identify main application package
- [ ] List network-related packages (`api`, `network`, `retrofit`, `http`)
- [ ] Distinguish app code from libraries
- [ ] Note any obfuscation (class names like `a`, `b`, `c`)
- [ ] Count total classes in app package
- [ ] Count total classes in third-party libraries

### Architecture Pattern Detection

- [ ] Search for `*Presenter` classes (MVP)
- [ ] Search for `*ViewModel` classes (MVVM)
- [ ] Search for `domain/`, `data/`, `presentation/` packages (Clean)
- [ ] Identify dependency injection framework (Dagger, Hilt, Koin, none)
- [ ] Note any repository pattern usage

**Sources**: [SKILL.md:85-107]()

---

## Example: Complete Phase 3 Analysis Output

Below is a representative architecture summary produced by Phase 3:

### Application: ExampleApp

**Main Package**: `com.example.exampleapp`

**Components**:
- Launcher Activity: `com.example.exampleapp.ui.MainActivity`
- 12 Activities total
- 3 Services: `DataSyncService`, `NotificationService`, `LocationService`
- Application class: `com.example.exampleapp.MyApplication`

**Permissions**:
- `INTERNET` ✓
- `ACCESS_NETWORK_STATE` ✓
- `ACCESS_FINE_LOCATION` ✓
- `CAMERA` ✓

**Architecture Pattern**: MVVM

**Key Packages**:
```
com.example.exampleapp/
├── ui/                    # Activities, Fragments (15 classes)
├── viewmodel/             # ViewModels (8 classes)
├── repository/            # Repository layer (5 classes)
├── network/               # API interfaces, HTTP client (12 classes)
│   ├── ApiService.java    # Retrofit interface
│   └── NetworkModule.java # Dagger module for HTTP client
├── model/                 # Data classes (23 classes)
└── MyApplication.java     # Initializes Retrofit, Hilt
```

**Network Code Locations**:
- API definitions: `network/ApiService.java`
- HTTP client setup: `network/NetworkModule.java`
- Repository calls: `repository/*.java`

**Dependency Injection**: Hilt (detected via `@HiltAndroidApp`, `@AndroidEntryPoint`)

**Next Steps for Phase 4**:
1. Start with `MyApplication.onCreate()` to understand HTTP client configuration
2. Trace from `MainActivity` through ViewModels to repositories
3. Focus on `network/ApiService.java` for Retrofit interface definitions

**Sources**: [SKILL.md:85-107]()

---

## Integration with Other Phases

Phase 3 sits between decompilation and analysis:

### Input from Phase 2

Phase 3 expects the following directory structure from Phase 2:

```
<output-dir>/
├── sources/               # Decompiled Java source
│   └── com/example/...    # Application packages
├── resources/             # Decoded resources (jadx only)
│   ├── AndroidManifest.xml
│   ├── res/
│   └── ...
└── [deobf-mapping.txt]    # Optional deobfuscation map
```

If Phase 2 used `--engine both`, there are two source directories:
```
<output-dir>/
├── jadx/
│   └── sources/
├── fernflower/
│   └── sources/
└── resources/
```

In this case, Phase 3 analyzes the `jadx/sources/` directory (since jadx produces resources), but may reference `fernflower/sources/` for better code quality when tracing specific classes in Phase 4.

**Sources**: [SKILL.md:51-84]()

### Output to Phase 4

Phase 3 produces an architecture summary that guides Phase 4 call flow tracing:

| Phase 3 Output | Phase 4 Usage |
|---|---|
| Launcher Activity | Starting point for tracing user interactions |
| Application class | Starting point for tracing initialization |
| Architecture pattern | Determines tracing strategy (Activity→Presenter vs Activity→ViewModel) |
| Network package locations | Target directories for API call searches |
| Dependency injection framework | Strategy for resolving interface implementations |

**Sources**: [SKILL.md:109-129]()

### Output to Phase 5

Phase 3 identifies network-related packages that Phase 5 targets for automated API extraction:

```bash
# Phase 5 uses Phase 3's package map to focus searches
bash find-api-calls.sh <output>/sources/com/example/network/
```

**Sources**: [SKILL.md:131-176]()

---

## File Location Reference

| Artifact | Location | Decompiler |
|---|---|---|
| AndroidManifest.xml | `<output>/resources/AndroidManifest.xml` | jadx |
| Java sources | `<output>/sources/` | jadx or fernflower |
| Resources (XML, drawables) | `<output>/resources/res/` | jadx only |
| Deobfuscation map | `<output>/deobf-mapping.txt` | jadx with `--deobf` |
| jadx sources (comparison mode) | `<output>/jadx/sources/` | jadx |
| fernflower sources (comparison mode) | `<output>/fernflower/sources/` | fernflower |

**Sources**: [SKILL.md:51-84](), [SKILL.md:91]()

---

## Common Challenges

### Obfuscated Code

When ProGuard or R8 has obfuscated the application:

- Class names are mangled: `com.example.a`, `com.example.b`
- Method names are mangled: `a()`, `b()`, `c()`
- Package structure may be flattened

**Strategy**: Focus on unobfuscated anchors:
- AndroidManifest.xml entries (Activities, Services) are never obfuscated
- String literals (URLs, keys) remain readable
- Library API calls (Retrofit annotations) remain readable
- Use `--deobf` flag during decompilation to generate readable replacement names

**Sources**: [call-flow-analysis.md:129-150]()

### Split APKs (XAPK)

When the input was an XAPK file, decompilation produces multiple subdirectories:

```
<output>/
├── base/                  # Base APK (main application)
├── config.arm64_v8a/      # ABI-specific split
├── config.en/             # Language-specific split
└── manifest.json          # XAPK manifest
```

**Strategy**: Analyze the `base/` subdirectory first, as it contains the main application code and manifest. Other splits contain resources or native libraries.

**Sources**: [SKILL.md:61]()

### Missing Resources

If Phase 2 used Fernflower (or `jadx --no-res`), the `resources/` directory may be missing or incomplete.

**Workaround**: Run jadx separately to extract resources:

```bash
jadx -d <output>/resources-only --no-src <input-file>
```

**Sources**: [SKILL.md:66]()

---

## Summary

Phase 3 Structure Analysis is the translation layer between raw decompiled files and actionable reverse engineering intelligence. By systematically analyzing the manifest, package structure, and class naming patterns, this phase produces:

1. **Component inventory** — all entry points and services
2. **Package map** — locations of app code vs libraries, network code locations
3. **Architecture pattern** — MVP, MVVM, or Clean Architecture
4. **Configuration sources** — Application class, DI modules

This structured knowledge guides the subsequent phases: Phase 4 uses the component inventory and architecture pattern to trace execution flows efficiently, while Phase 5 uses the package map to target API extraction searches.

Phase 3 is a manual analysis phase defined in [SKILL.md:85-107]() and documented further in [call-flow-analysis.md](). The analyst navigates the decompiled output, reads key files, and produces a human-readable summary that serves as a roadmap for deeper analysis.

**Sources**: [SKILL.md:85-107](), [call-flow-analysis.md:1-177]()

---

# Page: Phase 4: Call Flow Tracing

# Phase 4: Call Flow Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md)

</details>



## Purpose and Scope

Phase 4: Call Flow Tracing is the manual analysis phase where execution paths are traced from user-facing entry points (Activities, Fragments) through the application architecture layers down to network API calls. This phase occurs after [Phase 3: Structure Analysis](#4.3) has identified the architectural patterns and main packages, and before [Phase 5: API Extraction and Documentation](#4.5) performs automated endpoint discovery.

The goal is to understand **how data flows** through the application—from user interactions to HTTP requests—and to map the relationships between UI components, business logic layers, and network interfaces. This understanding is critical for documenting API call chains and understanding authentication mechanisms.

For techniques specific to working with obfuscated code, see also [Working with Obfuscated Code](#7.3). For automated API discovery patterns, see [API Extraction Patterns](#7.1).

---

## Overview of Call Flow Tracing

Call flow tracing follows a top-down approach, starting from components declared in `AndroidManifest.xml` and following method calls through the architectural layers until reaching HTTP client invocations. The typical Android application architecture creates a clear separation of concerns that can be exploited for systematic analysis.

### Typical Call Chain Architecture

```mermaid
graph TD
    Manifest["AndroidManifest.xml<br/>Entry Point Declaration"]
    Activity["Activity.onCreate()<br/>UI Layer"]
    ViewSetup["findViewById()<br/>View Binding"]
    ClickListener["setOnClickListener()<br/>User Interaction"]
    
    ViewModel["ViewModel.method()<br/>Presentation Logic"]
    Repository["Repository.fetchData()<br/>Data Layer"]
    APIInterface["@GET interface method<br/>Retrofit/OkHttp"]
    HTTPClient["HTTP Request Execution<br/>Network Call"]
    
    DIModule["@Module @Provides<br/>Dependency Injection"]
    
    Manifest --> Activity
    Activity --> ViewSetup
    ViewSetup --> ClickListener
    ClickListener --> ViewModel
    
    ViewModel --> Repository
    Repository --> APIInterface
    APIInterface --> HTTPClient
    
    DIModule -.->|"provides implementation"| Repository
    DIModule -.->|"provides implementation"| APIInterface
    
    style Manifest fill:#f9f9f9
    style HTTPClient fill:#f9f9f9
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:108-129]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:32-46]()

---

## Entry Point Identification

All Android components must be declared in `AndroidManifest.xml`, making it the authoritative source for entry points. After decompilation, the manifest is located at `<output-dir>/resources/AndroidManifest.xml`.

### Key Manifest Elements

| Component Type | Purpose | Lifecycle Entry |
|---------------|---------|-----------------|
| `<activity>` | UI screens | `onCreate()`, `onResume()` |
| `<service>` | Background processing | `onStartCommand()`, `onBind()` |
| `<receiver>` | Broadcast listeners | `onReceive()` |
| `<provider>` | Data sharing | `onCreate()`, `query()` |
| `<application>` | Global initialization | `Application.onCreate()` |

### Discovery Commands

The following grep patterns extract entry points from the decompiled manifest:

```bash
# Main launcher activity (primary entry point)
grep -A5 'MAIN' resources/AndroidManifest.xml | grep 'android:name'

# All activities
grep -n 'android:name=.*Activity' resources/AndroidManifest.xml

# Services (often handle sync/network operations)
grep -n 'android:name=.*Service' resources/AndroidManifest.xml

# Application class (global initialization)
grep -n '<application' resources/AndroidManifest.xml | grep 'android:name'
```

### Application Class: Global Initialization Hub

The `Application` subclass specified in the manifest (`android:name` attribute on `<application>`) is the first code executed when the app starts. This class typically initializes:

- HTTP client configuration (Retrofit, OkHttp)
- Base URL constants
- Dependency injection frameworks (Dagger, Hilt)
- Analytics and crash reporting
- Global singletons

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:5-30]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:70-86]()

---

## Android Lifecycle Method Tracing

Once entry points are identified, the next step is following the Android component lifecycle to understand initialization and event handling sequences.

### Activity Lifecycle Flow

```mermaid
sequenceDiagram
    participant User
    participant Manifest as "AndroidManifest.xml"
    participant System as "Android Framework"
    participant Activity as "Activity.onCreate()"
    participant Layout as "setContentView()"
    participant View as "findViewById()"
    participant Listener as "setOnClickListener()"
    participant ViewModel as "ViewModel.method()"
    participant Repo as "Repository.fetch()"
    participant API as "ApiService.@GET()"
    
    User->>System: Launch app
    System->>Manifest: Read launcher activity
    Manifest-->>System: com.example.MainActivity
    System->>Activity: onCreate(savedInstanceState)
    Activity->>Layout: setContentView(R.layout.activity_main)
    Activity->>View: findViewById(R.id.loginButton)
    View->>Listener: setOnClickListener(listener)
    
    User->>Listener: Click button
    Listener->>ViewModel: loginUser(email, password)
    ViewModel->>Repo: authenticate(credentials)
    Repo->>API: login(LoginRequest)
    API-->>Repo: Response<User>
    Repo-->>ViewModel: Result<User>
    ViewModel-->>Listener: LiveData update
```

### Critical Lifecycle Methods

| Method | Purpose | Network Call Trigger |
|--------|---------|---------------------|
| `Application.onCreate()` | Global setup, DI initialization | Initializes HTTP clients |
| `Activity.onCreate()` | UI setup, view binding | Sets up click listeners |
| `Activity.onResume()` | Data refresh | Often triggers API calls |
| `Fragment.onViewCreated()` | Fragment UI setup | Observes ViewModels |
| `ViewModel.init {}` | ViewModel initialization | May trigger initial data load |

### Search Commands for Lifecycle Methods

```bash
# Find all lifecycle method implementations
grep -rn 'onCreate\|onResume\|onStart\|onViewCreated' sources/

# Find click handler registrations
grep -rn 'setOnClickListener\|onClick\|OnClickListener' sources/

# Find navigation events (trigger new screens)
grep -rn 'findNavController\|NavController\|navigate(' sources/
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:32-52]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:54-68]()

---

## Dependency Injection Navigation

Modern Android applications use dependency injection frameworks (Dagger, Hilt) to wire dependencies. Understanding DI bindings is essential for tracing from interfaces to concrete implementations.

### DI Framework Patterns

```mermaid
graph TB
    subgraph "Application Layer"
        App["@HiltAndroidApp<br/>Application class"]
        Activity["@AndroidEntryPoint<br/>Activity/Fragment"]
    end
    
    subgraph "Presentation Layer"
        VM["@HiltViewModel<br/>ViewModel"]
        InjectVM["@Inject constructor"]
    end
    
    subgraph "DI Configuration"
        Module["@Module @InstallIn<br/>Hilt Module"]
        Provides["@Provides<br/>Factory method"]
        Binds["@Binds<br/>Interface binding"]
    end
    
    subgraph "Data Layer"
        RepoInterface["Repository interface"]
        RepoImpl["Repository implementation"]
        APIInterface["ApiService interface"]
        RetrofitImpl["Retrofit.create()<br/>Implementation"]
    end
    
    subgraph "Network Layer"
        OkHttpClient["OkHttpClient<br/>HTTP engine"]
        RetrofitBuilder["Retrofit.Builder()"]
    end
    
    App --> Module
    Module --> Provides
    Module --> Binds
    
    Provides -->|"provides OkHttpClient"| OkHttpClient
    Provides -->|"provides Retrofit"| RetrofitBuilder
    Provides -->|"provides ApiService"| APIInterface
    
    RetrofitBuilder --> RetrofitImpl
    APIInterface --> RetrofitImpl
    
    Binds -->|"binds interface to impl"| RepoInterface
    RepoImpl -.->|"implements"| RepoInterface
    
    Activity --> VM
    VM --> InjectVM
    InjectVM -->|"@Inject repository"| RepoInterface
    RepoImpl -->|"@Inject apiService"| APIInterface
    
    style Module fill:#f9f9f9
    style Provides fill:#f9f9f9
```

### Hilt/Dagger Discovery Process

**Step 1: Find Hilt/Dagger markers**
```bash
# Hilt annotations
grep -rn '@HiltAndroidApp\|@AndroidEntryPoint\|@HiltViewModel' sources/

# Dagger annotations
grep -rn '@Component\|@Subcomponent\|@Module' sources/

# Injection points
grep -rn '@Inject' sources/
```

**Step 2: Trace from injection point to provider**

1. Identify `@Inject` field or constructor parameter (e.g., `@Inject lateinit var apiService: ApiService`)
2. Search for `@Provides` or `@Binds` method that returns `ApiService`
3. Read the provider method to find the concrete implementation
4. Follow the implementation to actual HTTP calls

**Step 3: Map provider relationships**

```bash
# Find module definitions
grep -rn '@Provides\|@Binds' sources/

# Find what each provider returns
# Then cross-reference with @Inject usage
```

### Example: Tracing Through Hilt

From an Activity with an injected ViewModel:

```
LoginActivity (has @Inject LoginViewModel)
  → Search: @Provides LoginViewModel or @HiltViewModel on LoginViewModel
  → LoginViewModel constructor has @Inject UserRepository
    → Search: @Provides UserRepository
    → UserRepository constructor has @Inject ApiService
      → Search: @Provides ApiService
      → Method returns Retrofit.create(ApiService::class.java)
        → ApiService interface has @GET("auth/login") method
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:124]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:87-109]()

---

## Handling Obfuscated Code

ProGuard and R8 obfuscation rename classes and methods to short identifiers (e.g., `class a`, `method b()`), but certain elements remain readable. These unobfuscated anchors are the key to navigating obfuscated codebases.

### Obfuscation Rules

| Element | Obfuscated? | Reason |
|---------|-------------|--------|
| User class names | ✅ Yes | `MainActivity` → `a` |
| User method names | ✅ Yes | `loginUser()` → `b()` |
| User field names | ✅ Yes | `repository` → `c` |
| String literals | ❌ No | URLs, error messages remain |
| Android framework classes | ❌ No | `Activity`, `Fragment` kept |
| Manifest entries | ❌ No | Must match real class names |
| Library annotations | ❌ No | `@GET`, `@POST`, `@Inject` kept |
| Library API classes | ❌ No | `Retrofit`, `OkHttpClient` kept |

### Obfuscated Code Navigation Strategy

```mermaid
graph TB
    Start["Start Analysis"]
    
    subgraph "Unobfuscated Anchors"
        Strings["Search string literals<br/>grep -rn 'api.example.com'"]
        Manifest["Read AndroidManifest.xml<br/>Activity names preserved"]
        Annotations["Find library annotations<br/>@GET, @POST, @Inject"]
        Framework["Find framework classes<br/>extends Activity, Fragment"]
    end
    
    subgraph "Code Navigation"
        FindClass["Identify obfuscated class<br/>class a in com/example/c/a/b/a.java"]
        FindUsage["Search for class usage<br/>grep -rn 'new a()'"]
        FollowCalls["Follow method calls<br/>trace from caller"]
        CrossRef["Cross-reference patterns<br/>Retrofit.create(b.class) means b is API"]
    end
    
    subgraph "Techniques"
        Deobf["Use jadx --deobf flag<br/>generates readable names"]
        Compare["Compare obfuscated locations<br/>string near annotation = related"]
        Pattern["Look for patterns<br/>class with @GET methods = API service"]
    end
    
    Start --> Strings
    Start --> Manifest
    Start --> Annotations
    Start --> Framework
    
    Strings --> FindClass
    Manifest --> FindClass
    Annotations --> FindClass
    Framework --> FindClass
    
    FindClass --> FindUsage
    FindUsage --> FollowCalls
    FollowCalls --> CrossRef
    
    CrossRef --> Deobf
    CrossRef --> Compare
    CrossRef --> Pattern
    
    style Strings fill:#f9f9f9
    style Manifest fill:#f9f9f9
    style Annotations fill:#f9f9f9
```

### Practical Obfuscation Navigation

**Strategy 1: Start from strings**
```bash
# Find URL strings (never obfuscated)
grep -rn '"https://api.example.com' sources/

# This reveals the class containing the URL
# Class might be named 'a' but contains readable URL
```

**Strategy 2: Start from manifest**
```bash
# Manifest entry: com.example.app.ui.LoginActivity
# This class name is NOT obfuscated (manifest requirement)
# Read LoginActivity to find field types
```

**Strategy 3: Follow library patterns**
```bash
# Find Retrofit interface (annotations not obfuscated)
grep -rn '@GET\|@POST' sources/

# Output: sources/com/example/b/c.java:15: @GET("auth/login")
# Class 'c' in package 'b' is the API service interface
```

**Strategy 4: Cross-reference class relationships**

If `Retrofit.create(b.class)` is found in class `a`, then:
- Class `b` is definitely a Retrofit service interface
- Search for `b` to find all usage sites
- Class `a` is likely a repository or network module

### jadx Deobfuscation Support

The `--deobf` flag in the decompilation script enables automatic deobfuscation:

```bash
bash scripts/decompile.sh --deobf app.apk
```

This generates `deobf-mapping.txt` with rename mappings and produces more readable source with synthetic method names like `method_42` instead of `a`.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:127]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:129-150]()

---

## Complete Call Flow Tracing Example

This section demonstrates a complete end-to-end trace from UI to network using the techniques described above, applied to a hypothetical obfuscated login flow.

### Example: Tracing Login Authentication

**Goal:** Find how the login function works in an obfuscated app

```mermaid
graph TB
    Step1["Step 1: Search for 'login' string<br/>grep -rn 'auth/login' sources/"]
    Result1["Found: sources/c/a/b/d.java:23<br/>@POST('auth/login')<br/>interface method in class d"]
    
    Step2["Step 2: Search for usage of class d<br/>grep -rn 'import.*\\.d;' sources/"]
    Result2["Found: sources/c/a/b/f.java:8<br/>class f has field of type d<br/>likely the Repository"]
    
    Step3["Step 3: Search for usage of class f<br/>grep -rn 'import.*\\.f;' sources/"]
    Result3["Found: sources/c/a/a/g.java:12<br/>class g has field of type f<br/>likely the ViewModel"]
    
    Step4["Step 4: Search for usage of class g<br/>grep -rn '\\.g' sources/"]
    Result4["Found: LoginActivity.java:15<br/>LoginActivity has field viewModel: g<br/>Activity name not obfuscated!"]
    
    Step5["Step 5: Read LoginActivity.onCreate()<br/>Open LoginActivity.java"]
    Result5["Found: onClick listener calls<br/>viewModel.b(email, password)<br/>method b() is the login method"]
    
    Complete["Complete Call Chain:<br/>LoginActivity.onClick()<br/>→ ViewModel.b() [class g]<br/>→ Repository.login() [class f]<br/>→ ApiService.method() [class d]<br/>→ @POST('auth/login')"]
    
    Step1 --> Result1
    Result1 --> Step2
    Step2 --> Result2
    Result2 --> Step3
    Step3 --> Result3
    Result3 --> Step4
    Step4 --> Result4
    Result4 --> Step5
    Step5 --> Result5
    Result5 --> Complete
    
    style Step1 fill:#f9f9f9
    style Complete fill:#f9f9f9
```

### Step-by-Step Breakdown

**Step 1: Find the URL string**
```bash
$ grep -rn '"auth/login"' sources/
sources/c/a/b/d.java:23:    @POST("auth/login")
```
Found: Class `d` in package `c.a.b` has a method annotated with `@POST("auth/login")`. This is the Retrofit API interface.

**Step 2: Find who uses class `d`**
```bash
$ grep -rn 'c\.a\.b\.d' sources/
sources/c/a/b/f.java:8:    private final d apiService;
sources/c/a/b/f.java:12:    public f(d apiService) {
```
Found: Class `f` has a field of type `d` injected via constructor. Class `f` is the Repository.

**Step 3: Find who uses class `f`**
```bash
$ grep -rn 'c\.a\.b\.f' sources/
sources/c/a/a/g.java:12:    private final f userRepository;
sources/c/a/a/g.java:15:    @Inject public g(f userRepository) {
```
Found: Class `g` has `@Inject` constructor with parameter of type `f`. Class `g` is the ViewModel.

**Step 4: Find who uses class `g`**
```bash
$ grep -rn 'c\.a\.a\.g' sources/
sources/com/example/app/ui/LoginActivity.java:15:    private g viewModel;
sources/com/example/app/ui/LoginActivity.java:23:    this.viewModel = new ViewModelProvider(this).get(g.class);
```
Found: `LoginActivity` (name preserved in manifest) has a field of type `g` obtained via `ViewModelProvider`.

**Step 5: Read LoginActivity source**

Open [sources/com/example/app/ui/LoginActivity.java]() and examine `onCreate()`:

```java
@Override
protected void onCreate(Bundle savedInstanceState) {
    super.onCreate(savedInstanceState);
    setContentView(R.layout.activity_login);
    
    this.viewModel = new ViewModelProvider(this).get(g.class);
    
    findViewById(R.id.loginButton).setOnClickListener(view -> {
        String email = emailEditText.getText().toString();
        String password = passwordEditText.getText().toString();
        viewModel.b(email, password);  // Obfuscated method name
    });
}
```

The click listener calls `viewModel.b(email, password)`, which is the obfuscated login method.

**Result: Complete Call Chain**

```
LoginActivity.onCreate()
  → findViewById(R.id.loginButton).setOnClickListener()
    → onClick(): viewModel.b(email, password)
      → [class g = ViewModel] method b()
        → userRepository.login(email, password)
          → [class f = Repository] method login()
            → apiService.method(loginRequest)
              → [class d = ApiService] @POST("auth/login")
                → HTTP POST to https://api.example.com/auth/login
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:152-164]()

---

## Common Architecture Patterns

Understanding common Android architecture patterns helps predict where network calls are likely to appear in the call chain.

### Pattern Recognition Table

| Architecture | Layers | Network Call Location | DI Framework |
|-------------|--------|----------------------|--------------|
| **MVP** | Model-View-Presenter | Model or Presenter | Optional (Dagger) |
| **MVVM** | Model-View-ViewModel | Repository (called by ViewModel) | Common (Hilt) |
| **MVI** | Model-View-Intent | Repository (triggered by Intent) | Common (Hilt) |
| **Clean Architecture** | Presentation-Domain-Data | Data layer UseCase/Repository | Common (Hilt) |

### MVVM with Repository Pattern (Most Common)

```mermaid
graph LR
    Activity["Activity/Fragment<br/>UI Layer"]
    ViewModel["ViewModel<br/>@HiltViewModel"]
    Repository["Repository<br/>Data Layer"]
    LocalDB["Room Database<br/>Local Cache"]
    RemoteAPI["ApiService<br/>@GET/@POST"]
    
    Activity -->|"observes LiveData/StateFlow"| ViewModel
    ViewModel -->|"calls data methods"| Repository
    Repository -->|"caches"| LocalDB
    Repository -->|"fetches"| RemoteAPI
    
    style ViewModel fill:#f9f9f9
    style Repository fill:#f9f9f9
```

**Characteristic packages:**
- `ui/` or `presentation/`: Activities, Fragments, ViewModels
- `data/repository/`: Repository implementations
- `data/remote/` or `network/`: API interfaces
- `data/local/` or `db/`: Room DAOs
- `di/` or `injection/`: Hilt modules

### Clean Architecture Pattern

```mermaid
graph TB
    UI["Presentation Layer<br/>Activity/Fragment/ViewModel"]
    UseCase["Domain Layer<br/>UseCase/Interactor"]
    RepoInterface["Repository Interface<br/>domain/repository/"]
    RepoImpl["Repository Implementation<br/>data/repository/"]
    Remote["Remote Data Source<br/>data/remote/ApiService"]
    Local["Local Data Source<br/>data/local/Database"]
    
    UI --> UseCase
    UseCase --> RepoInterface
    RepoImpl -.->|implements| RepoInterface
    RepoImpl --> Remote
    RepoImpl --> Local
    
    style UseCase fill:#f9f9f9
    style RepoImpl fill:#f9f9f9
```

**Characteristic packages:**
- `presentation/`: UI components
- `domain/usecases/`: Business logic
- `domain/repository/`: Repository interfaces
- `data/repository/`: Repository implementations
- `data/remote/`: Network layer

### MVP Pattern (Legacy)

```mermaid
graph LR
    View["View<br/>Activity/Fragment"]
    Presenter["Presenter<br/>Business Logic"]
    Model["Model<br/>Network + Storage"]
    
    View -->|"user actions"| Presenter
    Presenter -->|"update UI"| View
    Presenter -->|"fetch data"| Model
    Model -->|"return data"| Presenter
    
    style Presenter fill:#f9f9f9
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:102-106]()

---

## Constants and Configuration Discovery

Hardcoded constants and configuration values are essential anchors for call flow tracing, as they are rarely obfuscated and provide clear connections to API endpoints.

### Common Constant Patterns

```bash
# Base URLs
grep -rni 'BASE_URL\|API_URL\|SERVER_URL\|HOST\|ENDPOINT' sources/

# API keys and secrets
grep -rni 'API_KEY\|CLIENT_ID\|APP_KEY\|SECRET\|TOKEN' sources/

# BuildConfig constants (defined in build.gradle)
grep -rn 'BuildConfig\.' sources/

# SharedPreferences keys
grep -rn 'getSharedPreferences\|getString(\|putString(' sources/
```

### Configuration Classes

Many apps have dedicated configuration classes:

```bash
# Configuration class patterns
grep -rn 'class.*Config\|object.*Constants\|class.*Settings' sources/

# Singleton patterns (often hold config)
grep -rn '@Singleton\|companion object\|static final.*URL' sources/
```

### Environment-Specific Configuration

```bash
# Build variant constants
grep -rn 'BuildConfig\.DEBUG\|BuildConfig\.BUILD_TYPE' sources/

# Flavor-specific URLs
grep -rn 'BuildConfig\.API_URL\|BuildConfig\.BASE_URL' sources/
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:111-127]()

---

## Tools and Commands Reference

### Quick Reference Table

| Goal | Command | Output |
|------|---------|--------|
| **Find entry points** | `grep 'android:name' resources/AndroidManifest.xml` | List of all components |
| **Find lifecycle methods** | `grep -rn 'onCreate\|onResume' sources/` | Initialization code |
| **Find click handlers** | `grep -rn 'setOnClickListener\|onClick' sources/` | User interaction points |
| **Find DI bindings** | `grep -rn '@Provides\|@Binds\|@Inject' sources/` | Dependency wiring |
| **Find constants** | `grep -rni 'BASE_URL\|API_KEY' sources/` | Configuration values |
| **Find class usages** | `grep -rn 'ClassName' sources/` | Where class is referenced |
| **Follow string** | `grep -rn '"specific text"' sources/` | String literal locations |
| **Find Retrofit interfaces** | `grep -rn '@GET\|@POST\|@PUT\|@DELETE' sources/` | API service interfaces |
| **Find OkHttp usage** | `grep -rn 'OkHttpClient\|Request\.Builder' sources/` | HTTP client setup |
| **Find ViewModel** | `grep -rn 'ViewModel\|@HiltViewModel' sources/` | Presentation layer |

### Workflow Command Sequence

**Step 1: Identify entry points**
```bash
cd <output-dir>
grep -A5 'MAIN' resources/AndroidManifest.xml | grep 'android:name'
```

**Step 2: Find application class initialization**
```bash
grep '<application' resources/AndroidManifest.xml | grep 'android:name'
# Then read that class's onCreate() method
```

**Step 3: Trace from Activity to network**
```bash
# Find lifecycle methods in main activity
grep -n 'onCreate\|onResume' sources/com/example/MainActivity.java

# Find click listeners
grep -rn 'setOnClickListener' sources/com/example/

# Find ViewModel usage
grep -rn 'ViewModel' sources/com/example/ui/

# Find Repository usage
grep -rn 'Repository' sources/com/example/data/

# Find API interfaces
grep -rn '@GET\|@POST' sources/com/example/
```

**Step 4: Map DI relationships**
```bash
# Find Hilt modules
grep -rn '@Module\|@InstallIn' sources/

# Find what each @Provides returns
grep -A10 '@Provides' sources/com/example/di/
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:166-177]()

---

## Workflow Integration

Phase 4 fits into the overall five-phase workflow as follows:

**Input from Phase 3:**
- Identified architecture pattern (MVP/MVVM/Clean)
- Main package structure
- Key packages for `api/`, `network/`, `data/`
- Launcher Activity name
- Application class name

**Phase 4 Process:**
1. Read Application class `onCreate()` for global initialization
2. Read main Activity/Fragment for UI setup
3. Follow click listeners to business logic layer
4. Trace through DI bindings to find implementations
5. Map call chains from UI to network layer
6. Handle obfuscated code using unobfuscated anchors

**Output to Phase 5:**
- Complete call chains from UI to API
- Entry point → ViewModel → Repository → ApiService mappings
- Authentication flow understanding
- Base URL and configuration locations
- DI binding relationships

This understanding enables Phase 5 to produce accurate API documentation that includes the full call context and authentication requirements.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:108-129]()

---

# Page: Phase 5: API Extraction and Documentation

# Phase 5: API Extraction and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh)

</details>



## Purpose and Scope

Phase 5 is the final phase of the Android reverse engineering workflow, focused on systematically discovering all HTTP API endpoints in the decompiled source code and producing structured documentation. This phase uses automated grep-based pattern matching to identify API calls across multiple HTTP client libraries (Retrofit, OkHttp, Volley, HttpURLConnection), extracts endpoint details from the surrounding code, and formats them into standardized documentation.

This phase builds on the outputs of Phase 2 (decompiled source code) and Phase 3 (package structure understanding). For techniques on manually tracing how these APIs are invoked, see [Phase 4: Call Flow Tracing](#4.4).

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:130-176]()

---

## Overview

The API extraction process consists of two steps:

1. **Automated Pattern Search**: Run `find-api-calls.sh` to scan the decompiled source tree using regex patterns that match HTTP client library constructs
2. **Manual Documentation**: For each discovered endpoint, read the surrounding source code to extract request/response details and format them using the documentation template

The automation handles the discovery phase efficiently, while the manual step ensures accurate capture of parameter types, authentication headers, and calling contexts.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:130-139]()

---

## Workflow Diagram

```mermaid
flowchart TB
    Start["Phase 5 Start:<br/>Decompiled sources available"]
    
    RunScript["Execute find-api-calls.sh<br/>with source directory"]
    
    SelectMode{Select<br/>Search Mode}
    
    AllMode["--all (default)<br/>Search all patterns"]
    RetrofitMode["--retrofit<br/>Retrofit annotations only"]
    OkHttpMode["--okhttp<br/>OkHttp patterns only"]
    VolleyMode["--volley<br/>Volley patterns only"]
    URLMode["--urls<br/>Hardcoded URLs only"]
    AuthMode["--auth<br/>Auth patterns only"]
    
    ExecuteGrep["run_grep()<br/>Execute grep -rn -E"]
    
    section["section()<br/>Print category header"]
    
    OutputResults["Print file:line:match<br/>to stdout"]
    
    ManualReview["Reverse engineer<br/>reads output"]
    
    ExtractDetails["For each match:<br/>Read surrounding code<br/>Extract parameters/headers/body"]
    
    FormatDoc["Format using<br/>documentation template"]
    
    APIDocs["API Documentation<br/>Complete"]
    
    Start --> RunScript
    RunScript --> SelectMode
    
    SelectMode -->|default| AllMode
    SelectMode -->|flag| RetrofitMode
    SelectMode -->|flag| OkHttpMode
    SelectMode -->|flag| VolleyMode
    SelectMode -->|flag| URLMode
    SelectMode -->|flag| AuthMode
    
    AllMode --> section
    RetrofitMode --> section
    OkHttpMode --> section
    VolleyMode --> section
    URLMode --> section
    AuthMode --> section
    
    section --> ExecuteGrep
    ExecuteGrep --> OutputResults
    
    OutputResults --> ManualReview
    ManualReview --> ExtractDetails
    ExtractDetails --> FormatDoc
    FormatDoc --> APIDocs
    
    APIDocs --> End["Phase 5 Complete"]
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-119]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:130-176]()

---

## The find-api-calls.sh Script

The `find-api-calls.sh` script is the automation engine for Phase 5. It provides a unified interface for searching multiple HTTP client patterns across the decompiled source tree.

### Script Invocation

```bash
bash find-api-calls.sh <source-dir> [OPTIONS]
```

| Option | Purpose | Pattern Scope |
|--------|---------|---------------|
| `--all` | Default mode | All patterns across all libraries |
| `--retrofit` | Retrofit interfaces only | `@GET`, `@POST`, `@Path`, `@Query`, etc. |
| `--okhttp` | OkHttp usage | `Request.Builder`, `HttpUrl`, interceptors |
| `--volley` | Volley requests | `StringRequest`, `JsonObjectRequest`, `RequestQueue` |
| `--urls` | Hardcoded URLs | `"https?://..."`, `loadUrl`, `openConnection` |
| `--auth` | Auth headers/keys | `Authorization`, `api_key`, `bearer`, `BASE_URL` |

The script accepts a source directory (typically `<output>/sources/` from Phase 2) and executes regex searches using `grep -rn --include=*.java --include=*.kt`.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:5-27]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:134-150]()

### Command-Line Argument Parsing

The script uses a while loop to parse options, setting boolean flags that control which pattern categories to search:

```
SEARCH_RETROFIT=false
SEARCH_OKHTTP=false
SEARCH_VOLLEY=false
SEARCH_URLS=false
SEARCH_AUTH=false
SEARCH_ALL=true  # default
```

When any specific flag is provided (`--retrofit`, `--okhttp`, etc.), `SEARCH_ALL` is set to `false`, enabling targeted searches. The argument parsing logic is at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:37-49]().

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:29-49]()

### Output Format

The script outputs results in `file:line:match` format, making them directly actionable for code navigation:

```
sources/com/example/app/api/ApiService.java:42:    @GET("users/{id}")
sources/com/example/app/network/AuthInterceptor.java:18:    builder.addHeader("Authorization", "Bearer " + token);
sources/com/example/app/config/Constants.java:7:    public static final String BASE_URL = "https://api.example.com/v1";
```

This format is recognized by most text editors and IDEs for jump-to-location functionality.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:23-25]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:69-73]()

---

## HTTP Client Library Detection

The script searches for five major categories of HTTP client usage in Android applications. Each category targets specific code constructs that identify API calls.

### Pattern Categories and Code Entities

```mermaid
graph TB
    subgraph Retrofit["Retrofit (Declarative REST Client)"]
        RetroAnnotations["HTTP Method Annotations<br/>@GET, @POST, @PUT, @DELETE,<br/>@PATCH, @HEAD, @OPTIONS"]
        RetroParams["Parameter Annotations<br/>@Path, @Query, @QueryMap,<br/>@Body, @Field, @Header"]
        RetroHeaders["@Headers (static)<br/>@HeaderMap (dynamic)"]
        RetroBase["baseUrl() configuration<br/>Retrofit.Builder"]
    end
    
    subgraph OkHttp["OkHttp (Imperative HTTP)"]
        OkRequest["Request.Builder<br/>newCall()"]
        OkUrl["HttpUrl<br/>addQueryParameter()<br/>addPathSegment()"]
        OkInterceptor["Interceptor<br/>addInterceptor()<br/>intercept()"]
        OkExec["execute()<br/>enqueue()"]
    end
    
    subgraph Volley["Volley (Google's HTTP Library)"]
        VolleyReq["StringRequest<br/>JsonObjectRequest<br/>JsonArrayRequest"]
        VolleyQueue["RequestQueue<br/>Volley.newRequestQueue()"]
    end
    
    subgraph Legacy["Legacy/Hardcoded"]
        HttpConn["HttpURLConnection<br/>HttpsURLConnection<br/>openConnection()"]
        WebView["WebView.loadUrl()<br/>evaluateJavascript()<br/>@JavascriptInterface"]
        HardURL["Hardcoded strings:<br/>\"https://...\""]
    end
    
    subgraph Auth["Authentication Patterns"]
        AuthHeaders["Authorization header<br/>Bearer tokens<br/>X-API-Key"]
        AuthKeys["API_KEY constants<br/>client_secret<br/>access_token"]
        AuthBase["BASE_URL<br/>API_URL<br/>SERVER_URL"]
    end
    
    FindAPI["find-api-calls.sh<br/>run_grep() with patterns"]
    
    FindAPI -->|"SEARCH_RETROFIT"| Retrofit
    FindAPI -->|"SEARCH_OKHTTP"| OkHttp
    FindAPI -->|"SEARCH_VOLLEY"| Volley
    FindAPI -->|"SEARCH_URLS"| Legacy
    FindAPI -->|"SEARCH_AUTH"| Auth
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:75-115]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

## Retrofit Pattern Detection

Retrofit is the most common HTTP client in modern Android apps. It uses Java interface methods with annotations to declare API endpoints.

### Search Patterns

The script searches for Retrofit constructs in three categories:

#### HTTP Method Annotations

Pattern: `@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS|HTTP)\s*\(`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:77-78]()

Example matches:
```java
@GET("users/{id}")
@POST("auth/login")
@DELETE("items/{itemId}")
```

#### Parameter and Header Annotations

Pattern: `@(Headers|Header|Query|QueryMap|Path|Body|Field|FieldMap|Part|PartMap|Url)\s*\(`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:79-80]()

Example matches:
```java
@Path("id") String userId
@Query("page") int page
@Body LoginRequest request
@Header("Authorization") String token
```

#### Base URL Configuration

Pattern: `(baseUrl|base_url)\s*\(`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:81-82]()

Example matches:
```java
.baseUrl("https://api.example.com/")
retrofit.baseUrl(BuildConfig.API_BASE)
```

### Typical Retrofit Interface Structure

From [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:25-38]():

```java
public interface ApiService {
    @GET("users/{id}")
    Call<User> getUser(@Path("id") String userId);

    @POST("auth/login")
    @Headers({"Content-Type: application/json"})
    Call<LoginResponse> login(@Body LoginRequest request);
}
```

When documenting Retrofit endpoints, extract:
- HTTP method (from annotation)
- Path (from annotation string)
- Path parameters (`@Path` annotations)
- Query parameters (`@Query` annotations)
- Request body type (`@Body` annotation)
- Response type (generic type of `Call<>` or `Single<>`)
- Static headers (`@Headers` annotation)

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:75-83]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:5-38]()

---

## OkHttp Pattern Detection

OkHttp can be used directly or as the transport layer for Retrofit. It provides imperative request construction.

### Search Patterns

#### Request Building

Pattern: `(Request\.Builder|HttpUrl|\.newCall|\.enqueue|addInterceptor|addNetworkInterceptor)`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:87-88]()

Example matches:
```java
Request request = new Request.Builder()
    .url("https://api.example.com/data")
    .build();
client.newCall(request).enqueue(callback);
```

#### URL Construction

Pattern: `(\.url\s*\(|\.addQueryParameter|\.addPathSegment|\.scheme\s*\(|\.host\s*\()`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:89-90]()

Example matches:
```java
HttpUrl url = HttpUrl.parse(BASE_URL)
    .newBuilder()
    .addPathSegment("users")
    .addQueryParameter("page", "1")
    .build();
```

### Interceptors for Authentication

Interceptors are critical for understanding authentication schemes. They modify all requests passing through the OkHttp client:

```java
class AuthInterceptor implements Interceptor {
    @Override
    public Response intercept(Chain chain) throws IOException {
        Request original = chain.request();
        Request.Builder requestBuilder = original.newBuilder()
            .header("Authorization", "Bearer " + getToken())
            .header("X-API-Key", API_KEY);
        return chain.proceed(requestBuilder.build());
    }
}
```

The pattern `(Interceptor|addInterceptor|addNetworkInterceptor|intercept\()` identifies these classes.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:85-91]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:40-56]()

---

## Volley, Legacy, and WebView Detection

### Volley Patterns

Pattern: `(StringRequest|JsonObjectRequest|JsonArrayRequest|ImageRequest|RequestQueue|Volley\.newRequestQueue)`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:94-96]()

Volley requests pass the URL as a constructor argument and override `getHeaders()` or `getParams()` for custom headers/parameters. Example from [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:58-64]():

```java
StringRequest request = new StringRequest(
    Request.Method.POST,
    "https://api.example.com/login",
    response -> { /* handle */ },
    error -> { /* handle */ }
) {
    @Override
    public Map<String, String> getHeaders() {
        return authHeaders;
    }
};
```

### HttpURLConnection (Legacy)

Pattern: `(openConnection|setRequestMethod|HttpURLConnection|HttpsURLConnection)`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:103-104]()

This pattern identifies legacy Java HTTP APIs still used in some applications.

### WebView

Pattern: `(loadUrl|loadData|evaluateJavascript|addJavascriptInterface|WebViewClient|WebChromeClient)`

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:105-106]()

WebView-based apps may invoke APIs through JavaScript bridges. The `@JavascriptInterface` annotation marks methods callable from JavaScript, creating an alternate API invocation path.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:93-107]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:58-79]()

---

## Hardcoded URLs and Authentication Secrets

### URL Pattern Detection

The script searches for all hardcoded HTTP/HTTPS URLs using the pattern `"https?://[^"]+"` at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:102]().

This catches:
- Direct URL strings in code: `"https://api.example.com/v1/users"`
- Configuration constants: `public static final String API_URL = "https://..."`
- One-off API calls outside the main HTTP client

### Authentication Pattern Detection

Pattern: `(api[_-]?key|auth[_-]?token|bearer|authorization|x-api-key|client[_-]?secret|access[_-]?token)` (case-insensitive)

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:112]()

This identifies:
- API keys embedded in code
- Token variable names
- Authorization header construction
- OAuth client secrets

### Base URL Constants

Pattern: `(BASE_URL|API_URL|SERVER_URL|ENDPOINT|API_BASE|HOST_NAME)` (case-insensitive)

Executed at: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:114]()

Base URLs are critical for reconstructing full endpoint URLs. They are typically defined as static final constants:

```java
public class ApiConstants {
    public static final String BASE_URL = "https://api.example.com/v1";
    public static final String API_KEY = "sk_live_...";
}
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:99-115]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:80-91]()

---

## Script Execution and Output Structure

### The run_grep Function

The core search execution happens in the `run_grep()` function at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:69-73]():

```bash
run_grep() {
  local pattern="$1"
  # shellcheck disable=SC2086
  grep $GREP_OPTS -E "$pattern" "$SOURCE_DIR" 2>/dev/null || true
}
```

This function:
- Accepts a regex pattern as input
- Applies `GREP_OPTS="-rn --include=*.java --include=*.kt"` (recursive, line numbers, Java/Kotlin files only)
- Uses extended regex (`-E`) for complex patterns
- Suppresses errors to `/dev/null`
- Returns true even on no matches (via `|| true`) to prevent script exit on `set -e`

### The section Function

Output is organized by category headers printed by `section()` at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:63-67]():

```bash
section() {
  echo
  echo "==== $1 ===="
  echo
}
```

This produces output like:

```
==== Retrofit Annotations ====

sources/com/example/api/UserApi.java:15:    @GET("users/{id}")
sources/com/example/api/UserApi.java:20:    @POST("users")

==== OkHttp Request Building ====

sources/com/example/network/ApiClient.java:32:    Request request = new Request.Builder()
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:63-73]()

---

## Search Strategy and Execution Flow

The recommended search strategy from [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:113-120]():

```mermaid
flowchart LR
    Start["Start API<br/>Extraction"]
    
    BaseURL["Search Base URL constants<br/>Pattern: BASE_URL, API_URL"]
    
    Retrofit["Search Retrofit interfaces<br/>Pattern: @GET, @POST"]
    
    Interceptors["Check interceptors<br/>Pattern: Interceptor,<br/>addInterceptor"]
    
    Hardcoded["Search hardcoded URLs<br/>Pattern: \"https?://...\""]
    
    WebView["Check WebView usage<br/>Pattern: loadUrl,<br/>@JavascriptInterface"]
    
    Document["Document each<br/>discovered endpoint"]
    
    Complete["API Documentation<br/>Complete"]
    
    Start --> BaseURL
    BaseURL --> Retrofit
    Retrofit --> Interceptors
    Interceptors --> Hardcoded
    Hardcoded --> WebView
    WebView --> Document
    Document --> Complete
```

### Why This Order?

1. **Base URL First**: Establishes the API root, needed to construct full URLs from relative paths
2. **Retrofit Next**: Provides the clearest view of all endpoints with annotations
3. **Interceptors Third**: Reveals authentication schemes and common headers applied to all requests
4. **Hardcoded URLs**: Catches one-off API calls outside the main client
5. **WebView Last**: Identifies hybrid web/native approaches

This ordering minimizes redundant work and builds understanding progressively.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:113-120]()

---

## API Documentation Template

For each discovered endpoint, the template at [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]() structures the information:

```markdown
### `METHOD /path/to/endpoint`

- **Source**: `com.example.app.api.ApiService` (file:line)
- **Base URL**: `https://api.example.com/v1`
- **Full URL**: `https://api.example.com/v1/path/to/endpoint`
- **Path parameters**: `id` (String)
- **Query parameters**: `page` (int), `limit` (int)
- **Headers**:
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Request body**: `LoginRequest { email: String, password: String }`
- **Response type**: `ApiResponse<User>`
- **Notes**: Called from `LoginActivity.onLoginClicked()`
```

### Template Field Descriptions

| Field | Purpose | How to Extract |
|-------|---------|----------------|
| `METHOD /path` | HTTP verb and endpoint path | From `@GET("path")` or `Request.Method.POST` |
| **Source** | Class and file location | From grep output `file:line` |
| **Base URL** | API root | From constants or `baseUrl()` call |
| **Full URL** | Complete endpoint | Base URL + path (with params substituted) |
| **Path parameters** | URL path variables | From `@Path` annotations or `addPathSegment()` |
| **Query parameters** | URL query string | From `@Query` annotations or `addQueryParameter()` |
| **Headers** | Request headers | From `@Header`, interceptors, or `setRequestProperty()` |
| **Request body** | POST/PUT payload | From `@Body` annotation or request builder |
| **Response type** | Expected response | From `Call<Type>` or callback parameter type |
| **Notes** | Calling context | From Phase 4 call flow tracing |

### Extraction Process

From [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:151-173]():

1. **Locate the source file** using the `file:line` output from `find-api-calls.sh`
2. **Read surrounding code** (typically 10-20 lines before/after the match)
3. **Identify HTTP method** from annotation or builder call
4. **Extract path** from annotation string or URL construction
5. **Find parameters** from annotation or method calls
6. **Locate base URL** from configuration constants
7. **Check interceptors** for authentication headers
8. **Determine types** from method signatures or generics
9. **Reference Phase 4** call flow analysis for calling context
10. **Format** using the template

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:151-173]()

---

## Example: Complete API Extraction

### Script Output

Running `find-api-calls.sh --retrofit sources/`:

```
==== Retrofit Annotations ====

sources/com/example/app/api/UserService.java:12:    @GET("users/{id}")
sources/com/example/app/api/UserService.java:15:    @POST("auth/login")
sources/com/example/app/api/UserService.java:18:    @Headers({"Content-Type: application/json"})

==== Retrofit Base URL ====

sources/com/example/app/config/NetworkConfig.java:8:    .baseUrl("https://api.example.com/v1/")
```

### Source Code Context

From `UserService.java:12-22`:

```java
public interface UserService {
    @GET("users/{id}")
    Call<User> getUser(@Path("id") String userId, @Query("fields") String fields);

    @POST("auth/login")
    @Headers({"Content-Type: application/json"})
    Call<LoginResponse> login(@Body LoginRequest request);
}
```

From `NetworkConfig.java:5-10`:

```java
public class NetworkConfig {
    public static Retrofit createRetrofit() {
        return new Retrofit.Builder()
            .baseUrl("https://api.example.com/v1/")
            .addConverterFactory(GsonConverterFactory.create())
            .build();
    }
}
```

### Resulting Documentation

#### `GET /users/{id}`

- **Source**: `com.example.app.api.UserService` (UserService.java:12)
- **Base URL**: `https://api.example.com/v1`
- **Full URL**: `https://api.example.com/v1/users/{id}`
- **Path parameters**: `id` (String) - User identifier
- **Query parameters**: `fields` (String) - Comma-separated field list
- **Headers**: None
- **Request body**: None
- **Response type**: `User`
- **Notes**: Called from `ProfileActivity.loadUserProfile()`

#### `POST /auth/login`

- **Source**: `com.example.app.api.UserService` (UserService.java:15)
- **Base URL**: `https://api.example.com/v1`
- **Full URL**: `https://api.example.com/v1/auth/login`
- **Path parameters**: None
- **Query parameters**: None
- **Headers**:
  - `Content-Type: application/json`
- **Request body**: `LoginRequest { email: String, password: String }`
- **Response type**: `LoginResponse`
- **Notes**: Called from `LoginActivity.onLoginClicked() → LoginViewModel.login() → UserRepository.authenticate()`

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:160-173]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]()

---

## Integration with Phase 4 Call Flow Tracing

The **Notes** field in the documentation template references the call chain discovered in Phase 4. This provides crucial context about when and why each API is invoked.

### Call Flow to API Mapping

```mermaid
graph LR
    UI["UI Component<br/>LoginActivity"]
    
    VM["ViewModel<br/>LoginViewModel.login()"]
    
    Repo["Repository<br/>UserRepository.authenticate()"]
    
    API["API Service<br/>UserService.login()"]
    
    HTTP["HTTP Call<br/>POST /auth/login"]
    
    UI -->|"onLoginClicked()"| VM
    VM -->|"authenticate(email, password)"| Repo
    Repo -->|"login(LoginRequest)"| API
    API -->|"Retrofit Call"| HTTP
    
    Phase4["Phase 4<br/>Call Flow Tracing"]
    Phase5["Phase 5<br/>API Documentation"]
    
    Phase4 -.->|"discovers path"| UI
    Phase5 -.->|"documents endpoint"| HTTP
    Phase5 -.->|"references call chain"| Phase4
```

### Extracting Call Context

From Phase 4 analysis (see [Phase 4: Call Flow Tracing](#4.4)), you will have identified:

1. **Entry points**: Activities, Fragments, or Service methods
2. **Intermediate layers**: ViewModels, Presenters, or use cases
3. **Repository layer**: Where business logic coordinates API calls
4. **API service interface**: The actual Retrofit/OkHttp call

The Phase 5 documentation links back to this chain in the **Notes** field, making it clear which user actions trigger which API calls.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:109-128]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:172-173]()

---

## Targeted vs. Comprehensive Searches

The `find-api-calls.sh` script supports both broad and narrow search modes.

### Comprehensive Search (Default)

```bash
bash find-api-calls.sh sources/
# or explicitly:
bash find-api-calls.sh sources/ --all
```

Searches all patterns across all categories. Use this for initial discovery to get a complete picture of API usage.

### Targeted Searches

```bash
# Only Retrofit interfaces
bash find-api-calls.sh sources/ --retrofit

# Only hardcoded URLs (for finding config/debug endpoints)
bash find-api-calls.sh sources/ --urls

# Only authentication patterns (for security analysis)
bash find-api-calls.sh sources/ --auth
```

**When to use targeted searches:**

| Mode | Use Case |
|------|----------|
| `--retrofit` | App uses Retrofit exclusively; filter out noise |
| `--okhttp` | Analyzing custom HTTP client implementations |
| `--urls` | Finding debug endpoints or configuration URLs |
| `--auth` | Security audit: identify all authentication mechanisms |
| `--volley` | Legacy app analysis |

Targeted searches reduce output volume and allow focused analysis of specific API patterns.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:14-21]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:140-150]()

---

## Common Challenges and Solutions

### Obfuscated Code

**Challenge**: ProGuard/R8 renames classes and methods, making code hard to understand.

**Solution**: Retrofit annotations, string literals (URLs, paths), and library API calls are never obfuscated. Use these as anchors:

```java
// Obfuscated class name, but annotations are intact
public interface a {
    @GET("users/{id}")
    Call<b> a(@Path("id") String str);
}
```

The `@GET("users/{id}")` annotation clearly identifies the endpoint despite the obfuscated class and method names.

If deobfuscation was enabled in Phase 2 (`--deobf` flag), check the `deobf-mapping.txt` file to map obfuscated names back to originals.

### Multiple Base URLs

**Challenge**: App uses different base URLs for different environments (dev, staging, prod) or different API services.

**Solution**: Search for all base URL definitions:

```bash
grep -rni 'BASE_URL\|API_URL\|SERVER_URL' sources/
```

Common patterns:
- `BuildConfig.BASE_URL` (set at build time)
- `if (DEBUG) { baseUrl = "..." } else { baseUrl = "..." }`
- Multiple Retrofit instances for different services

Document which base URL applies to which endpoints.

### Dynamic Paths

**Challenge**: Paths constructed dynamically from variables.

**Solution**: Search for URL construction patterns:

```bash
grep -rn '\.addPathSegment\|\.newBuilder()' sources/
```

Example:
```java
String path = "/v" + apiVersion + "/users/" + userId;
```

Document the construction logic in the **Notes** field.

### Interceptors Adding Headers

**Challenge**: Headers added by interceptors aren't visible at the API service interface.

**Solution**: Always search for interceptor implementations:

```bash
grep -rn 'implements Interceptor\|addInterceptor' sources/
```

Read all interceptor `intercept()` methods to identify headers. These apply globally to all requests through that OkHttp client.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:127-128]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:51-52]()

---

## Output Format and Next Steps

### Phase 5 Deliverables

At the completion of Phase 5, the deliverables are:

1. **Raw grep output** from `find-api-calls.sh` (saved to a file for reference)
2. **Structured API documentation** for each discovered endpoint (using the template)
3. **Authentication summary** describing auth schemes and where tokens are stored/injected
4. **Base URL inventory** listing all API roots and their purposes

From [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:177-185]():

```
## Output

At the end of the workflow, deliver:

1. Decompiled source in the output directory
2. Architecture summary — app structure, main packages, pattern used
3. API documentation — all discovered endpoints in the format above
4. Call flow map — key paths from UI to network (especially authentication and main features)
```

### Suggested Next Actions

After Phase 5 completes:

- **Test endpoints**: Use the documented APIs to construct HTTP requests in tools like `curl` or Postman
- **Analyze security**: Review authentication schemes, token storage, SSL pinning
- **Reverse engineer business logic**: Understand what data flows through the APIs
- **Identify vulnerabilities**: Check for exposed secrets, weak auth, or sensitive data leakage
- **Build client**: Use the API documentation to create your own API client

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:177-185]()

---

## Pattern Matching Details

### Regex Pattern Breakdown

The script uses extended regex (`-E` flag) for pattern matching. Key patterns:

#### Annotation Pattern

```regex
@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS|HTTP)\s*\(
```

- `@` - Literal at-sign
- `(GET|POST|...)` - Alternation: match any HTTP method
- `\s*` - Optional whitespace
- `\(` - Literal opening parenthesis

This matches annotation usage: `@GET("users")`, `@POST ("login")`, etc.

#### Parameter Annotation Pattern

```regex
@(Headers|Header|Query|QueryMap|Path|Body|Field|FieldMap|Part|PartMap|Url)\s*\(
```

Similar structure, matches Retrofit parameter annotations.

#### URL Pattern

```regex
"https?://[^"]+"
```

- `"` - Opening quote
- `https?` - `http` or `https`
- `://` - Literal separator
- `[^"]+` - One or more non-quote characters
- `"` - Closing quote

Matches any HTTP/HTTPS URL in double quotes.

#### Case-Insensitive Auth Pattern

```regex
(api[_-]?key|auth[_-]?token|bearer|authorization|x-api-key|client[_-]?secret|access[_-]?token)
```

- `[_-]?` - Optional underscore or hyphen
- Matches variations: `api_key`, `api-key`, `apikey`
- Applied with `-i` flag for case-insensitivity

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:78-114]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:12-23]()

---

## Summary

Phase 5 provides automated discovery of HTTP API endpoints through grep-based pattern matching, followed by manual documentation of endpoint details. The `find-api-calls.sh` script implements search patterns for five categories of HTTP clients (Retrofit, OkHttp, Volley, HttpURLConnection, WebView) plus authentication patterns and hardcoded URLs.

The workflow is:

1. Run `find-api-calls.sh` with appropriate flags
2. Review the `file:line:match` output
3. Navigate to each match in the source code
4. Extract endpoint details from surrounding code
5. Format using the documentation template
6. Link to Phase 4 call flows in the **Notes** field

The resulting API documentation provides a complete inventory of the application's network communication, enabling testing, security analysis, and client development.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:130-176]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-119]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

# Page: Implementation Scripts

# Implementation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh)

</details>



This document provides a technical reference for the four bash scripts that implement the core automation functionality of the android-reverse-engineering-skill. These scripts handle dependency management, decompilation execution, and API pattern detection. For information on how these scripts integrate into the five-phase workflow, see [Five-Phase Workflow](#4). For documentation on the external tools these scripts invoke, see [Tool Dependencies](#6).

---

## Overview

The implementation layer consists of four bash scripts located in [`plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/`]():

| Script | Purpose | SKILL Phase | Exit Codes |
|--------|---------|-------------|------------|
| `check-deps.sh` | Verify required and optional dependencies | Phase 1 | 0 (all required OK), 1 (missing required) |
| `install-dep.sh` | Install individual dependencies cross-platform | Phase 1 | 0 (success), 1 (failure), 2 (manual action needed) |
| `decompile.sh` | Execute jadx/fernflower decompilation engines | Phase 2 | 0 (success), 1 (error) |
| `find-api-calls.sh` | Search decompiled source for API patterns | Phase 5 | 0 (always) |

All scripts follow the bash strict mode pattern [`set -euo pipefail`]() and implement standardized `usage()` functions for help text. They are designed to be invoked either directly from the command line or programmatically from the SKILL.md workflow orchestrator.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:1-6](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:1-10](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-3](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-3]()

---

## Script Interaction Flow

The following diagram shows how the four scripts interact during a typical decompilation workflow, using actual script names, function names, and key variables from the codebase:

```mermaid
sequenceDiagram
    participant User
    participant SKILL as "SKILL.md<br/>Orchestrator"
    participant CheckDeps as "check-deps.sh"
    participant InstallDep as "install-dep.sh"
    participant Decompile as "decompile.sh"
    participant FindAPI as "find-api-calls.sh"
    
    User->>SKILL: "/decompile app.apk"
    
    SKILL->>CheckDeps: Execute check-deps.sh
    CheckDeps->>CheckDeps: "REQUIRED_JAVA_MAJOR=17"<br/>java_ok=false/true
    CheckDeps->>CheckDeps: "command -v jadx"
    CheckDeps->>CheckDeps: "command -v vineflower"
    CheckDeps->>CheckDeps: "ff_found=false/true"
    
    alt Missing Required
        CheckDeps->>SKILL: "INSTALL_REQUIRED:java"<br/>"INSTALL_REQUIRED:jadx"<br/>exit 1
        SKILL->>InstallDep: "install-dep.sh java"
        InstallDep->>InstallDep: "OS=linux/macos"<br/>"PKG_MANAGER=brew/apt/dnf"
        InstallDep->>InstallDep: "install_java()"
        InstallDep->>SKILL: exit 0 (success)
        SKILL->>CheckDeps: Re-verify
    else Missing Optional
        CheckDeps->>SKILL: "INSTALL_OPTIONAL:vineflower"<br/>"INSTALL_OPTIONAL:dex2jar"<br/>exit 0
        SKILL->>User: "Prompt: Install optional?"
        User->>SKILL: "Yes/No"
        alt User accepts
            SKILL->>InstallDep: "install-dep.sh vineflower"
        end
    else All OK
        CheckDeps->>SKILL: "All dependencies installed"<br/>exit 0
    end
    
    SKILL->>Decompile: "decompile.sh --engine jadx app.apk"
    Decompile->>Decompile: "ENGINE=jadx"<br/>"INPUT_FILE_ABS=/path/to/app.apk"<br/>"OUTPUT_DIR=app-decompiled"
    
    alt XAPK
        Decompile->>Decompile: "XAPK_EXTRACTED_DIR=$(mktemp -d)"<br/>"unzip -qo $INPUT_FILE_ABS"
        Decompile->>Decompile: "find XAPK_EXTRACTED_DIR -name *.apk"
        loop Each APK
            Decompile->>Decompile: "decompile_single(apk_file)"
        end
    else APK/JAR/AAR
        Decompile->>Decompile: "decompile_single(INPUT_FILE_ABS)"
    end
    
    alt ENGINE=jadx
        Decompile->>Decompile: "run_jadx(out_dir)"
    else ENGINE=fernflower
        Decompile->>Decompile: "run_fernflower(out_dir)"<br/>"find_dex2jar()"<br/>"d2j-dex2jar -o converted.jar"
    else ENGINE=both
        Decompile->>Decompile: "run_jadx(out_dir/jadx)"
        Decompile->>Decompile: "run_fernflower(out_dir/fernflower)"
    end
    
    Decompile->>SKILL: exit 0<br/>"output/sources/"
    
    SKILL->>FindAPI: "find-api-calls.sh output/sources/"
    FindAPI->>FindAPI: "SEARCH_ALL=true"<br/>"GREP_OPTS=-rn --include=*.java"
    FindAPI->>FindAPI: "run_grep('@(GET|POST|PUT|DELETE)')"
    FindAPI->>FindAPI: "run_grep('Request.Builder|HttpUrl')"
    FindAPI->>FindAPI: "run_grep('\"https?://[^\"]+')"
    FindAPI->>SKILL: "file:line:match"<br/>exit 0
    
    SKILL->>User: "Decompilation complete"
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:7-8,16-48](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:38-70,170-199](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:42-59,96-130,163-188,190-255,269-328](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:29-49,61-74]()

---

## Common Architecture Patterns

All four scripts implement consistent architectural patterns for robustness and maintainability:

```mermaid
graph TB
    subgraph "Script Initialization"
        ShebangLine["#!/usr/bin/env bash"]
        StrictMode["set -euo pipefail"]
        UsageFunc["usage() function"]
    end
    
    subgraph "Argument Parsing"
        WhileLoop["while [[ $# -gt 0 ]]"]
        CaseStmt["case $1 in"]
        ShiftArgs["shift / shift 2"]
    end
    
    subgraph "Validation"
        CheckInput["[[ -z $INPUT_FILE ]]"]
        CheckExists["[[ -f $INPUT_FILE ]]"]
        ValidateArgs["case $ENGINE in jadx|fernflower|both"]
    end
    
    subgraph "Environment Detection"
        DetectOS["case $(uname -s) in Linux|Darwin"]
        FindPkgMgr["command -v brew/apt/dnf/pacman"]
        CheckSudo["sudo -n true 2>/dev/null"]
        GetArch["ARCH=$(uname -m)"]
    end
    
    subgraph "Helper Functions"
        FindTools["find_fernflower_jar()<br/>find_dex2jar()"]
        Download["download(url, dest)<br/>curl -fsSL / wget -q"]
        GHLatest["gh_latest_tag(repo)<br/>grep tag_name"]
        AddProfile["add_to_profile(line)"]
    end
    
    subgraph "Core Logic"
        MainFunc["install_java()<br/>run_jadx()<br/>run_fernflower()<br/>run_grep()"]
        ErrorHandle["if ! command; then fail; fi"]
        ExitCodes["exit 0 / exit 1 / exit 2"]
    end
    
    subgraph "Output Formatting"
        MachineRead["INSTALL_REQUIRED:dep<br/>INSTALL_OPTIONAL:dep"]
        HumanRead["[OK] / [WARN] / [MISSING]<br/>[INFO] / [FAIL] / [MANUAL]"]
        FileLineMatch["file:line:match"]
    end
    
    ShebangLine --> StrictMode
    StrictMode --> UsageFunc
    UsageFunc --> WhileLoop
    
    WhileLoop --> CaseStmt
    CaseStmt --> ShiftArgs
    ShiftArgs --> CheckInput
    
    CheckInput --> CheckExists
    CheckExists --> ValidateArgs
    ValidateArgs --> DetectOS
    
    DetectOS --> FindPkgMgr
    FindPkgMgr --> CheckSudo
    CheckSudo --> GetArch
    
    GetArch --> FindTools
    FindTools --> Download
    Download --> GHLatest
    GHLatest --> AddProfile
    
    AddProfile --> MainFunc
    MainFunc --> ErrorHandle
    ErrorHandle --> ExitCodes
    
    ExitCodes --> MachineRead
    ExitCodes --> HumanRead
    ExitCodes --> FileLineMatch
    
    style MainFunc fill:#f9f9f9
    style MachineRead fill:#f9f9f9
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:1-5,12-48](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:1-10,12-32,40-70,119-164](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-39,41-87](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-27,37-73]()

---

## Machine-Readable Output Formats

The scripts produce structured output designed for both human reading and programmatic parsing:

### check-deps.sh Output Format

```
=== Android Reverse Engineering: Dependency Check ===

[OK] Java 17 detected
[OK] jadx 1.4.7 detected
[MISSING] Fernflower/Vineflower not found (optional)
[MISSING] dex2jar not found (optional)

INSTALL_OPTIONAL:vineflower
INSTALL_OPTIONAL:dex2jar

Required dependencies OK. 2 optional dependency/ies missing.
```

The workflow orchestrator can parse lines matching the pattern:
- `INSTALL_REQUIRED:<dep>` - Blocks execution until installed
- `INSTALL_OPTIONAL:<dep>` - Can be installed or skipped

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:103-129]()

### find-api-calls.sh Output Format

```
==== Retrofit Annotations ====

com/example/api/ApiService.java:15:    @GET("users/{id}")
com/example/api/ApiService.java:20:    @POST("login")

==== Hardcoded URLs (http:// and https://) ====

com/example/network/Config.java:8:    private static final String BASE_URL = "https://api.example.com/v1";
```

Each match follows the format `<file>:<line>:<match>`, enabling direct navigation in IDEs and text editors.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:23-25,63-73,76-115]()

---

## Environment Variables and Configuration

The scripts respect environment variables for customization without modifying script code:

| Variable | Used By | Purpose | Default Behavior |
|----------|---------|---------|------------------|
| `FERNFLOWER_JAR_PATH` | `check-deps.sh`, `decompile.sh` | Path to `fernflower.jar` or `vineflower.jar` | Searches `~/.local/share/vineflower/`, `~/fernflower/build/libs/`, etc. |
| `TMPDIR` | `decompile.sh` | Temporary directory for XAPK extraction | `/tmp` |
| `PATH` | All scripts | Search path for executables | System default, extended to include `~/.local/bin` after installation |

The `install-dep.sh` script modifies shell profiles (`~/.zshrc`, `~/.bashrc`, `~/.profile`) to persist environment changes:

```bash
# Added by install-dep.sh
export PATH="$HOME/.local/bin:$PATH"
export FERNFLOWER_JAR_PATH="$HOME/.local/share/vineflower/vineflower.jar"
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:61-67](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:30,103,133-150](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:143-164,243-244,308-310]()

---

## Dependency Detection and Installation Strategy

The `install-dep.sh` script implements a multi-tier installation strategy that adapts to different environments:

```mermaid
flowchart TD
    Start["install-dep.sh &lt;dependency&gt;"]
    DetectOS["Detect OS:<br/>uname -s → OS=linux/macos"]
    DetectPkgMgr["Detect Package Manager:<br/>command -v brew/apt/dnf/pacman<br/>→ PKG_MANAGER"]
    CheckSudo["Check sudo:<br/>sudo -n true<br/>→ HAS_SUDO=true/false"]
    
    CheckInstalled{"Already<br/>installed?<br/>command -v"}
    
    MethodBrew{"PKG_MANAGER<br/>== brew?"}
    MethodSudo{"HAS_SUDO<br/>== true?"}
    
    BrewInstall["brew install &lt;pkg&gt;"]
    SysInstall["sudo apt/dnf/pacman install &lt;pkg&gt;"]
    LocalInstall["User-local install:<br/>1. gh_latest_tag(repo)<br/>2. download(url, tmpfile)<br/>3. Extract to ~/.local/share/<br/>4. ln -sf ~/.local/bin/<br/>5. add_to_profile(PATH)"]
    ManualInstr["Print manual instructions:<br/>exit 2"]
    
    Success["Verify installation:<br/>command -v &lt;tool&gt;<br/>exit 0"]
    
    Start --> DetectOS
    DetectOS --> DetectPkgMgr
    DetectPkgMgr --> CheckSudo
    CheckSudo --> CheckInstalled
    
    CheckInstalled -->|Yes| Success
    CheckInstalled -->|No| MethodBrew
    
    MethodBrew -->|Yes| BrewInstall
    MethodBrew -->|No| MethodSudo
    
    BrewInstall --> Success
    
    MethodSudo -->|Yes| SysInstall
    MethodSudo -->|No, try local| LocalInstall
    
    SysInstall --> Success
    LocalInstall --> Success
    
    SysInstall -.->|Fails| ManualInstr
    LocalInstall -.->|Fails| ManualInstr
    
    style Success fill:#f9f9f9
    style ManualInstr fill:#f9f9f9
```

### Installation Functions by Dependency

Each dependency has a dedicated `install_<dep>()` function:

| Function | Implementation Strategy |
|----------|------------------------|
| `install_java()` | Package manager: `openjdk-17-jdk` (apt), `openjdk@17` (brew), `java-17-openjdk-devel` (dnf) |
| `install_jadx()` | Brew if available, else GitHub release zip → `~/.local/share/jadx/` |
| `install_vineflower()` | Brew if available, else GitHub release JAR → `~/.local/share/vineflower/vineflower.jar` + wrapper script |
| `install_dex2jar()` | Brew if available, else GitHub release zip → `~/.local/share/dex2jar/` + symlink all `d2j-*.sh` scripts |
| `install_apktool()` | Package manager only (brew, apt) |
| `install_adb()` | Package manager: `android-platform-tools` (brew), `adb` (apt), `android-tools` (dnf/pacman) |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:40-70,81-164,170-430,436-448]()

---

## Decompilation Engine Execution

The `decompile.sh` script implements three execution modes through the `--engine` parameter:

### Engine Selection Logic

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: "decompile.sh --engine ENGINE file"
    
    ParseArgs --> ValidateEngine: "ENGINE=jadx/fernflower/both"
    ValidateEngine --> DetectXAPK: "ext_lower=$(echo $ext | tr [:upper:] [:lower:])"
    
    state DetectXAPK <<choice>>
    DetectXAPK --> XAPKFlow: "ext_lower == xapk"
    DetectXAPK --> SingleFile: "ext_lower in {apk,jar,aar}"
    
    state XAPKFlow {
        [*] --> ExtractXAPK: "XAPK_EXTRACTED_DIR=$(mktemp -d)<br/>unzip -qo"
        ExtractXAPK --> FindAPKs: "find -name *.apk<br/>→ XAPK_APK_FILES[]"
        FindAPKs --> LoopAPKs: "for apk_file in XAPK_APK_FILES"
        LoopAPKs --> CallDecompileSingle: "decompile_single(apk_file)"
        CallDecompileSingle --> [*]
    }
    
    SingleFile --> CallDecompileSingle: "decompile_single(INPUT_FILE_ABS)"
    
    state CallDecompileSingle {
        [*] --> EngineSwitch
        
        state EngineSwitch <<choice>>
        EngineSwitch --> JADXOnly: "ENGINE == jadx"
        EngineSwitch --> FernOnly: "ENGINE == fernflower"
        EngineSwitch --> BothEngines: "ENGINE == both"
        
        state JADXOnly {
            [*] --> RunJADX: "run_jadx(out_dir)"
            RunJADX --> JADXCmd: "jadx -d out_dir<br/>--deobf? --no-res?<br/>--show-bad-code<br/>INPUT_FILE_ABS"
            JADXCmd --> [*]
        }
        
        state FernOnly {
            [*] --> CheckAPK: "ext_lower in {apk,aar}?"
            CheckAPK --> Dex2JarConv: "d2j=$(find_dex2jar)<br/>d2j -f -o converted.jar"
            CheckAPK --> DirectJAR: "jar_to_decompile=INPUT_FILE_ABS"
            Dex2JarConv --> FernCmd
            DirectJAR --> FernCmd
            FernCmd: "ff_jar=$(find_fernflower_jar)<br/>java -jar ff_jar<br/>-dgs=1 -mpm=60 -ren?<br/>jar_to_decompile out_dir"
            FernCmd --> ExtractSrc: "unzip -qo out_dir/*.jar<br/>-d out_dir/sources"
            ExtractSrc --> [*]
        }
        
        state BothEngines {
            [*] --> Pass1: "run_jadx(out_dir/jadx)"
            Pass1 --> Pass2: "run_fernflower(out_dir/fernflower)"
            Pass2 --> Compare: "jadx_count=$(find -name *.java | wc -l)<br/>ff_count=$(find -name *.java | wc -l)"
            Compare --> [*]
        }
        
        JADXOnly --> [*]
        FernOnly --> [*]
        BothEngines --> [*]
    }
    
    CallDecompileSingle --> [*]
```

### Core Functions

| Function | Lines | Purpose |
|----------|-------|---------|
| `run_jadx(out_dir)` | [163-188]() | Execute jadx with configured arguments, count output files |
| `run_fernflower(out_dir)` | [190-255]() | Execute Fernflower/Vineflower, handle dex2jar conversion if needed |
| `find_fernflower_jar()` | [133-150]() | Locate Fernflower JAR: check `FERNFLOWER_JAR_PATH`, then search common locations |
| `find_dex2jar()` | [152-161]() | Locate dex2jar: check for `d2j-dex2jar` or `d2j-dex2jar.sh` in PATH |
| `decompile_single(file, out_dir, label)` | [269-328]() | Wrapper that dispatches to engine-specific functions |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-130,133-161,163-328,330-376]()

---

## API Pattern Detection Implementation

The `find-api-calls.sh` script uses `grep` with regular expressions to identify API-related code patterns:

### Search Pattern Categories

```mermaid
graph TB
    subgraph "Input"
        SourceDir["SOURCE_DIR<br/>Decompiled Java/Kotlin"]
        Flags["--retrofit / --okhttp<br/>--volley / --urls / --auth"]
    end
    
    subgraph "Pattern Groups"
        RetrofitPat["Retrofit Patterns"]
        OkHttpPat["OkHttp Patterns"]
        VolleyPat["Volley Patterns"]
        URLPat["URL Patterns"]
        AuthPat["Auth Patterns"]
    end
    
    subgraph "Retrofit Detection"
        RetroAnnot["@(GET|POST|PUT|DELETE<br/>|PATCH|HEAD|OPTIONS|HTTP)"]
        RetroParams["@(Headers|Header|Query<br/>|QueryMap|Path|Body|Field)"]
        RetroBase["(baseUrl|base_url)"]
    end
    
    subgraph "OkHttp Detection"
        OkReq["Request.Builder<br/>HttpUrl<br/>.newCall<br/>.enqueue"]
        OkURL[".url(<br/>.addQueryParameter<br/>.addPathSegment"]
    end
    
    subgraph "Volley Detection"
        VolReq["StringRequest<br/>JsonObjectRequest<br/>JsonArrayRequest<br/>RequestQueue"]
    end
    
    subgraph "URL Detection"
        HardURL["\"https?://[^\"]+\""]
        HttpConn["HttpURLConnection<br/>HttpsURLConnection<br/>openConnection"]
        WebView["loadUrl<br/>WebViewClient<br/>addJavascriptInterface"]
    end
    
    subgraph "Auth Detection"
        Keys["api[_-]?key<br/>auth[_-]?token<br/>bearer<br/>x-api-key"]
        BaseURLs["BASE_URL<br/>API_URL<br/>SERVER_URL<br/>ENDPOINT"]
    end
    
    subgraph "Execution"
        GrepCmd["grep -rn --include=*.java<br/>--include=*.kt<br/>-E 'pattern'<br/>SOURCE_DIR"]
    end
    
    subgraph "Output"
        FileLineMatch["file:line:match<br/>per result"]
    end
    
    SourceDir --> Flags
    Flags --> RetrofitPat
    Flags --> OkHttpPat
    Flags --> VolleyPat
    Flags --> URLPat
    Flags --> AuthPat
    
    RetrofitPat --> RetroAnnot
    RetrofitPat --> RetroParams
    RetrofitPat --> RetroBase
    
    OkHttpPat --> OkReq
    OkHttpPat --> OkURL
    
    VolleyPat --> VolReq
    
    URLPat --> HardURL
    URLPat --> HttpConn
    URLPat --> WebView
    
    AuthPat --> Keys
    AuthPat --> BaseURLs
    
    RetroAnnot --> GrepCmd
    RetroParams --> GrepCmd
    RetroBase --> GrepCmd
    OkReq --> GrepCmd
    OkURL --> GrepCmd
    VolReq --> GrepCmd
    HardURL --> GrepCmd
    HttpConn --> GrepCmd
    WebView --> GrepCmd
    Keys --> GrepCmd
    BaseURLs --> GrepCmd
    
    GrepCmd --> FileLineMatch
    
    style GrepCmd fill:#f9f9f9
    style FileLineMatch fill:#f9f9f9
```

### Pattern Implementation

The `run_grep()` function at [lines 69-73]() executes:

```bash
grep -rn --include=*.java --include=*.kt -E "$pattern" "$SOURCE_DIR" 2>/dev/null || true
```

The `|| true` suffix ensures the script doesn't exit when `grep` finds no matches (which returns exit code 1). This allows the script to search all pattern categories and report an empty result set rather than failing.

### Boolean Flags

The script uses boolean flags to control which pattern groups are searched:

| Flag | Variable | Default | Behavior |
|------|----------|---------|----------|
| `--all` | `SEARCH_ALL` | `true` | Search all pattern groups |
| `--retrofit` | `SEARCH_RETROFIT` | `false` | Only Retrofit patterns, sets `SEARCH_ALL=false` |
| `--okhttp` | `SEARCH_OKHTTP` | `false` | Only OkHttp patterns, sets `SEARCH_ALL=false` |
| `--volley` | `SEARCH_VOLLEY` | `false` | Only Volley patterns, sets `SEARCH_ALL=false` |
| `--urls` | `SEARCH_URLS` | `false` | Only URL patterns, sets `SEARCH_ALL=false` |
| `--auth` | `SEARCH_AUTH` | `false` | Only auth patterns, sets `SEARCH_ALL=false` |

Conditional execution occurs via:

```bash
if [[ "$SEARCH_ALL" == true || "$SEARCH_RETROFIT" == true ]]; then
  section "Retrofit Annotations"
  run_grep '@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS|HTTP)\s*\('
  # ... more patterns
fi
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:29-73,76-116]()

---

## Error Handling and Exit Codes

All scripts implement consistent error handling patterns:

### Exit Code Semantics

| Exit Code | Meaning | Used By |
|-----------|---------|---------|
| `0` | Success | All scripts |
| `1` | Failure (missing required deps, file not found, tool execution failed) | `check-deps.sh`, `decompile.sh`, `install-dep.sh` |
| `2` | Manual action required (cannot install automatically) | `install-dep.sh` only |

### Error Detection Patterns

**Command Availability Check:**
```bash
if ! command -v jadx &>/dev/null; then
  echo "Error: jadx is not installed or not in PATH." >&2
  return 1
fi
```
[check-deps.sh:42-48](), [decompile.sh:167-170]()

**File Existence Validation:**
```bash
if [[ ! -f "$INPUT_FILE" ]]; then
  echo "Error: File not found: $INPUT_FILE" >&2
  exit 1
fi
```
[decompile.sh:66-69](), [find-api-calls.sh:56-59]()

**Tool Execution with Fallback:**
```bash
if ! d2j=$(find_dex2jar); then
  echo "Error: dex2jar is required to use Fernflower on .$ext_lower files." >&2
  echo "Install dex2jar — see references/setup-guide.md" >&2
  return 1
fi
```
[decompile.sh:206-211]()

### Stderr Redirection

All error messages are written to stderr using `>&2` to allow stdout to contain only structured data (machine-readable output). This enables workflows like:

```bash
# Capture only the decompiled file list
jadx_output=$(decompile.sh app.apk 2>/dev/null | grep "\.java$")

# Capture only dependency installation commands
missing=$(check-deps.sh 2>/dev/null | grep "INSTALL_REQUIRED")
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:36,46,82,91,99](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:74-79](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:62,67,76,84,168,198,209](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:46,52,57]()

---

## Cross-Platform Compatibility

The scripts implement OS and package manager detection to work across Linux and macOS:

### OS Detection

```bash
OS="unknown"
case "$(uname -s)" in
  Linux)  OS="linux" ;;
  Darwin) OS="macos" ;;
esac
```
[install-dep.sh:40-49]()

### Package Manager Detection Priority

1. **Homebrew** (`brew`) - macOS and Linux, user-space, no sudo required
2. **APT** (`apt-get`) - Debian/Ubuntu, requires sudo
3. **DNF** (`dnf`) - Fedora/RHEL, requires sudo
4. **Pacman** (`pacman`) - Arch Linux, requires sudo

```bash
if command -v brew &>/dev/null; then
  PKG_MANAGER="brew"
elif command -v apt-get &>/dev/null; then
  PKG_MANAGER="apt"
elif command -v dnf &>/dev/null; then
  PKG_MANAGER="dnf"
elif command -v pacman &>/dev/null; then
  PKG_MANAGER="pacman"
fi
```
[install-dep.sh:51-60]()

### Sudo Availability Check

```bash
if command -v sudo &>/dev/null; then
  if sudo -n true 2>/dev/null; then
    HAS_SUDO=true
  else
    HAS_SUDO=true  # exists but may need password
  fi
fi
```
[install-dep.sh:62-70]()

The `sudo -n true` test checks if passwordless sudo is configured. If it fails, the script still sets `HAS_SUDO=true` and will prompt for a password when needed.

### Shell Profile Detection

The `add_to_profile()` function searches for shell configuration files in priority order:

1. `~/.zshrc` (Zsh, default on macOS 10.15+)
2. `~/.bashrc` (Bash)
3. `~/.profile` (Generic POSIX shell)

```bash
if [[ -f "$HOME/.zshrc" ]]; then
  profile="$HOME/.zshrc"
elif [[ -f "$HOME/.bashrc" ]]; then
  profile="$HOME/.bashrc"
elif [[ -f "$HOME/.profile" ]]; then
  profile="$HOME/.profile"
fi
```
[install-dep.sh:146-153]()

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:40-70,81-117,143-164]()

---

## Testing and Debugging

The scripts can be tested independently without requiring the full SKILL.md workflow:

### Manual Invocation Examples

**Test dependency verification:**
```bash
cd plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts
./check-deps.sh
# Expected output: dependency status + INSTALL_REQUIRED/INSTALL_OPTIONAL lines
```

**Test dependency installation (dry-run analysis):**
```bash
# Check what would be installed without executing
PKG_MANAGER="none" HAS_SUDO=false ./install-dep.sh jadx
# Expected: [MANUAL] instructions printed, exit 2
```

**Test decompilation with verbose output:**
```bash
bash -x ./decompile.sh --engine jadx sample.apk
# The -x flag shows each command as it executes
```

**Test API pattern detection on sample code:**
```bash
./find-api-calls.sh /path/to/decompiled/sources --retrofit
# Should output file:line:match for each Retrofit annotation found
```

### Debug Mode

Enable bash debug mode by adding `set -x` after the shebang or running with `bash -x`:

```bash
bash -x decompile.sh app.apk
```

This prints each command before execution, showing variable expansions and helping identify where failures occur.

### Common Debugging Scenarios

| Issue | Script | Debug Approach |
|-------|--------|----------------|
| "jadx not found" after installation | `install-dep.sh` | Check `$PATH` includes `~/.local/bin`, verify symlink at `~/.local/bin/jadx` |
| Fernflower fails on APK | `decompile.sh` | Verify `d2j-dex2jar` command available, check intermediate `.jar` created |
| No API patterns found | `find-api-calls.sh` | Verify `SOURCE_DIR` contains `.java` files, test `grep` patterns manually |
| "manual action required" | `install-dep.sh` | Check `PKG_MANAGER` and `HAS_SUDO` values, install dependency manually then re-run `check-deps.sh` |

**Sources:** All implementation script files contain the `set -euo pipefail` directive and implement usage functions for help text.

---

# Page: check-deps.sh: Dependency Verification

# check-deps.sh: Dependency Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh)

</details>



## Purpose and Scope

The `check-deps.sh` script implements Phase 1 of the five-phase workflow by verifying the presence and version compatibility of all required and optional reverse engineering tools. This script serves as a gatekeeper that prevents execution of later phases when critical dependencies are missing. It produces both human-readable status reports and machine-readable output that can be consumed by `install-dep.sh` for automated remediation.

For information about automated installation of missing dependencies, see [install-dep.sh: Automated Installation](#5.2). For information about how this script fits into the overall workflow, see [Phase 1: Dependency Verification](#4.1).

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:1-5]()

---

## Two-Tier Dependency Model

The script implements a two-tier classification system that distinguishes between **required** and **optional** dependencies. This design allows the workflow to fail fast when critical tools are missing, while gracefully degrading functionality when optional tools are absent.

### Dependency Classification

| Dependency | Classification | Purpose | Reason for Classification |
|------------|---------------|---------|---------------------------|
| Java JDK 17+ | Required | Runtime for jadx, fernflower, dex2jar | All decompilation engines require Java |
| jadx | Required | Primary APK/JAR decompiler | Core decompilation capability |
| Vineflower/Fernflower | Optional | Alternative JAR decompiler | Better output quality, but requires dex2jar for APK files |
| dex2jar | Optional | DEX→JAR converter | Only needed when using Fernflower on Android packages |
| apktool | Optional | Resource decoder | Only needed for advanced resource analysis |
| adb | Optional | Android Debug Bridge | Only needed for pulling APKs from connected devices |

### Classification Logic

```mermaid
graph TB
    Start["Script Execution Begins"]
    
    CheckRequired["Check Required Dependencies"]
    CheckJava["Verify Java JDK 17+"]
    CheckJadx["Verify jadx"]
    
    RequiredMissing["Build missing_required array"]
    CheckOptional["Check Optional Dependencies"]
    
    CheckVineflower["Verify Vineflower/Fernflower<br/>(CLI or JAR)"]
    CheckDex2Jar["Verify dex2jar"]
    CheckApktool["Verify apktool"]
    CheckAdb["Verify adb"]
    
    OptionalMissing["Build missing_optional array"]
    
    OutputMachineReadable["Output INSTALL_REQUIRED<br/>and INSTALL_OPTIONAL lines"]
    
    ExitError["Exit Code 1:<br/>Required deps missing"]
    ExitSuccess["Exit Code 0:<br/>All required deps OK"]
    
    Start --> CheckRequired
    CheckRequired --> CheckJava
    CheckJava --> CheckJadx
    CheckJadx --> RequiredMissing
    
    RequiredMissing --> CheckOptional
    CheckOptional --> CheckVineflower
    CheckVineflower --> CheckDex2Jar
    CheckDex2Jar --> CheckApktool
    CheckApktool --> CheckAdb
    CheckAdb --> OptionalMissing
    
    OptionalMissing --> OutputMachineReadable
    OutputMachineReadable --> Decision{"missing_required.length > 0?"}
    
    Decision -->|Yes| ExitError
    Decision -->|No| ExitSuccess
    
    style ExitError fill:#ffcccc
    style ExitSuccess fill:#ccffcc
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:7-10](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:105-129]()

---

## Script Execution Flow

The script follows a linear verification pattern with specialized logic for each dependency type. The execution flow uses bash arrays to accumulate missing dependencies and produces a final exit status based on the required dependency check results.

### Main Execution Sequence

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    state Initialize {
        [*] --> SetPipefail: "set -euo pipefail"
        SetPipefail --> InitVars: "REQUIRED_JAVA_MAJOR=17<br/>errors=0<br/>missing_required=()<br/>missing_optional=()"
        InitVars --> PrintHeader: "echo header"
        PrintHeader --> [*]
    }
    
    Initialize --> JavaVerification
    
    state JavaVerification {
        [*] --> CheckCommand: "command -v java"
        CheckCommand --> ParseVersion: "java -version 2>&1"
        ParseVersion --> ExtractMajor: "sed/grep version extraction"
        ExtractMajor --> CompareVersion: "java_version >= 17?"
        CompareVersion --> SetJavaOK: "java_ok=true"
        CompareVersion --> AddToRequired: "missing_required+=(java)"
        AddToRequired --> [*]
        SetJavaOK --> [*]
    }
    
    JavaVerification --> JadxVerification
    
    state JadxVerification {
        [*] --> CheckJadxCommand: "command -v jadx"
        CheckJadxCommand --> GetJadxVersion: "jadx --version"
        CheckJadxCommand --> JadxMissing: "missing_required+=(jadx)"
        GetJadxVersion --> [*]
        JadxMissing --> [*]
    }
    
    JadxVerification --> FernflowerVerification
    
    state FernflowerVerification {
        [*] --> CheckVineflowerCLI: "command -v vineflower"
        CheckVineflowerCLI --> Found: "ff_found=true"
        CheckVineflowerCLI --> CheckFernflowerCLI: "command -v fernflower"
        CheckFernflowerCLI --> Found
        CheckFernflowerCLI --> ScanJARPaths: "Loop through JAR candidates"
        ScanJARPaths --> Found
        ScanJARPaths --> NotFound: "missing_optional+=(vineflower)"
        Found --> [*]
        NotFound --> [*]
    }
    
    FernflowerVerification --> RemainingOptional
    
    state RemainingOptional {
        [*] --> CheckDex2jar: "command -v d2j-dex2jar"
        CheckDex2jar --> CheckApktool: "command -v apktool"
        CheckApktool --> CheckAdb: "command -v adb"
        CheckAdb --> [*]
    }
    
    RemainingOptional --> OutputResults
    
    state OutputResults {
        [*] --> OutputRequired: "INSTALL_REQUIRED:dep"
        OutputRequired --> OutputOptional: "INSTALL_OPTIONAL:dep"
        OutputOptional --> PrintSummary
        PrintSummary --> [*]
    }
    
    OutputResults --> ExitDecision
    
    state ExitDecision {
        [*] --> CheckErrors: "errors > 0?"
        CheckErrors --> Exit1: "exit 1"
        CheckErrors --> Exit0: "exit 0"
    }
    
    ExitDecision --> [*]
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:1-129]()

---

## Java Version Verification Logic

Java version detection implements a multi-stage parsing strategy to handle different JDK version string formats across vendors and versions.

### Version String Parsing Algorithm

The script handles three distinct version string formats:

1. **Modern format (Java 9+):** `java version "17.0.8" 2023-07-18 LTS`
2. **Legacy format (Java 8):** `java version "1.8.0_372"`
3. **OpenJDK variants:** May use slightly different formatting

```mermaid
flowchart TD
    Start["java_version_output = java -version 2>&1"]
    
    ExtractQuoted["java_version = sed -n 's/.*\"([0-9]*)\\..*/\\1/p'"]
    
    CheckEmpty{"java_version empty?"}
    
    GrepDigits["java_version = grep -oP '\\d+' | head -1"]
    
    CheckLegacy{"java_version == 1?"}
    
    ExtractLegacy["java_version = sed -n 's/.*\"1\\.([0-9]*)\\..*/\\1/p'"]
    
    CompareVersion{"java_version >= 17?"}
    
    SetOK["echo '[OK] Java detected'<br/>java_ok=true"]
    
    SetWarn["echo '[WARN] Version below 17'<br/>errors++<br/>missing_required+=(java)"]
    
    Start --> ExtractQuoted
    ExtractQuoted --> CheckEmpty
    CheckEmpty -->|Yes| GrepDigits
    CheckEmpty -->|No| CheckLegacy
    GrepDigits --> CheckLegacy
    CheckLegacy -->|Yes| ExtractLegacy
    CheckLegacy -->|No| CompareVersion
    ExtractLegacy --> CompareVersion
    CompareVersion -->|true| SetOK
    CompareVersion -->|false| SetWarn
```

**Code Reference:**

The version detection logic spans multiple fallback strategies:

- Initial extraction: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:18-19]()
- Empty result fallback: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:20-22]()
- Legacy format handling: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:23-25]()
- Version comparison: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:27-34]()

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:15-39]()

---

## Fernflower/Vineflower Discovery Strategy

Unlike other dependencies that are verified via simple `command -v` checks, Fernflower/Vineflower requires a multi-path search strategy because it can be present as either a CLI executable or a JAR file.

### Search Sequence

The script implements a cascading search across three discovery mechanisms:

| Priority | Discovery Method | Command/Path | Notes |
|----------|-----------------|--------------|-------|
| 1 | CLI: vineflower | `command -v vineflower` | Preferred modern implementation |
| 2 | CLI: fernflower | `command -v fernflower` | Legacy implementation |
| 3 | JAR search | See table below | Checks multiple filesystem locations |

### JAR Search Paths

When CLI executables are not found, the script searches for JAR files in the following order:

| Priority | Path Template | Purpose |
|----------|--------------|---------|
| 1 | `$FERNFLOWER_JAR_PATH` | User-specified environment variable override |
| 2 | `$HOME/.local/share/vineflower/vineflower.jar` | Standard local installation by install-dep.sh |
| 3 | `$HOME/fernflower/build/libs/fernflower.jar` | Developer build from source |
| 4 | `$HOME/vineflower/build/libs/vineflower.jar` | Developer build from source |
| 5 | `$HOME/fernflower/fernflower.jar` | Custom installation location |
| 6 | `$HOME/vineflower/vineflower.jar` | Custom installation location |

```mermaid
flowchart TD
    Start["ff_found=false"]
    
    CheckVineflowerCLI{"command -v vineflower"}
    CheckFernflowerCLI{"command -v fernflower"}
    
    SetFoundCLI["ff_found=true<br/>echo '[OK] CLI detected'"]
    
    IterateJARs["for candidate in JAR_PATHS"]
    
    CheckCandidate{"[-n candidate] && [-f candidate]"}
    
    SetFoundJAR["ff_found=true<br/>echo '[OK] JAR found: $candidate'<br/>break"]
    
    NextCandidate["Continue loop"]
    
    CheckResult{"ff_found == true?"}
    
    OutputMissing["echo '[MISSING] Fernflower/Vineflower'<br/>missing_optional+=(vineflower)"]
    
    End["Continue to next dependency"]
    
    Start --> CheckVineflowerCLI
    CheckVineflowerCLI -->|Found| SetFoundCLI
    CheckVineflowerCLI -->|Not found| CheckFernflowerCLI
    CheckFernflowerCLI -->|Found| SetFoundCLI
    CheckFernflowerCLI -->|Not found| IterateJARs
    
    SetFoundCLI --> End
    
    IterateJARs --> CheckCandidate
    CheckCandidate -->|Yes| SetFoundJAR
    CheckCandidate -->|No| NextCandidate
    SetFoundJAR --> End
    NextCandidate --> IterateJARs
    
    IterateJARs -->|Loop complete| CheckResult
    CheckResult -->|false| OutputMissing
    CheckResult -->|true| End
    OutputMissing --> End
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:51-77]()

---

## Output Format Specification

The script produces two distinct output formats to serve different consumers: human operators and automated scripts.

### Human-Readable Output

Status messages use a consistent prefix format:

| Prefix | Meaning | Example |
|--------|---------|---------|
| `[OK]` | Dependency found and verified | `[OK] jadx 1.4.7 detected` |
| `[WARN]` | Dependency found but version incompatible | `[WARN] Java detected but version 11 is below 17` |
| `[MISSING]` | Dependency not found | `[MISSING] jadx is not installed or not in PATH` |

### Machine-Readable Output

The script outputs structured lines that can be parsed by automation tools:

```
INSTALL_REQUIRED:<dependency_name>
INSTALL_OPTIONAL:<dependency_name>
```

These lines are designed to be consumed by `install-dep.sh`, which can iterate over them and install each missing dependency.

### Example Output Scenarios

**Scenario 1: All dependencies present**

```
=== Android Reverse Engineering: Dependency Check ===

[OK] Java 17 detected
[OK] jadx 1.4.7 detected
[OK] vineflower CLI detected
[OK] dex2jar detected
[OK] apktool detected (optional)
[OK] adb detected (optional)

All dependencies are installed. Ready to decompile.
```

**Scenario 2: Required dependency missing**

```
=== Android Reverse Engineering: Dependency Check ===

[MISSING] Java is not installed or not in PATH
[OK] jadx 1.4.7 detected
[OK] vineflower CLI detected
[OK] dex2jar detected
[OK] apktool detected (optional)
[OK] adb detected (optional)

INSTALL_REQUIRED:java

*** 1 required dependency/ies missing. ***
Run install-dep.sh <name> to install, or see references/setup-guide.md.
```

**Scenario 3: Optional dependencies missing**

```
=== Android Reverse Engineering: Dependency Check ===

[OK] Java 17 detected
[OK] jadx 1.4.7 detected
[MISSING] Fernflower/Vineflower not found (optional — better output on complex Java code)
[MISSING] dex2jar not found (optional — needed to use Fernflower on APK/DEX files)
[MISSING] apktool not found (optional — useful for resource decoding)
[MISSING] adb not found (optional — useful for pulling APKs from devices)

INSTALL_OPTIONAL:vineflower
INSTALL_OPTIONAL:dex2jar
INSTALL_OPTIONAL:apktool
INSTALL_OPTIONAL:adb

Required dependencies OK. 4 optional dependency/ies missing.
Run install-dep.sh <name> to install optional tools.
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:12-129]()

---

## Exit Code Semantics

The script uses standard Unix exit codes to communicate verification results to the calling process.

### Exit Code Table

| Exit Code | Condition | Meaning | Workflow Impact |
|-----------|-----------|---------|-----------------|
| 0 | `errors == 0` | All required dependencies present | Workflow proceeds to Phase 2 |
| 1 | `errors > 0` | One or more required dependencies missing | Workflow cannot proceed; user must install dependencies |

### Exit Code Determination Logic

The `errors` counter is incremented only when required dependencies fail verification:

```bash
# Java version check failure
if [[ "$java_version" -lt "$REQUIRED_JAVA_MAJOR" ]]; then
    errors=$((errors + 1))
    missing_required+=("java")
fi

# jadx missing
if ! command -v jadx &>/dev/null; then
    errors=$((errors + 1))
    missing_required+=("jadx")
fi

# Final exit decision
if (( errors > 0 )); then
    exit 1
else
    exit 0
fi
```

**Note:** Missing optional dependencies do **not** increment the `errors` counter and therefore do not cause a non-zero exit status. This design allows the workflow to proceed with degraded functionality rather than blocking execution entirely.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:8](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:32-33](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:47-48](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:117-129]()

---

## Integration with Automated Installation

The machine-readable output format enables seamless integration with `install-dep.sh` through a pipe-and-filter architecture.

### Integration Pattern

```mermaid
sequenceDiagram
    participant User
    participant SKILL as "SKILL.md<br/>(Phase 1 Orchestrator)"
    participant CheckDeps as "check-deps.sh"
    participant InstallDep as "install-dep.sh"
    
    User->>SKILL: "Initiate /decompile"
    SKILL->>CheckDeps: "Execute check-deps.sh"
    
    CheckDeps->>CheckDeps: "Verify Java (required)"
    CheckDeps->>CheckDeps: "Verify jadx (required)"
    CheckDeps->>CheckDeps: "Verify optional tools"
    
    alt All Required Dependencies OK
        CheckDeps-->>SKILL: "Exit 0<br/>INSTALL_OPTIONAL lines (if any)"
        SKILL->>User: "Optional deps missing.<br/>Install? (y/n)"
        User->>SKILL: "y"
        SKILL->>InstallDep: "install-dep.sh vineflower"
        InstallDep-->>SKILL: "Installation result"
        SKILL->>CheckDeps: "Re-verify dependencies"
        CheckDeps-->>SKILL: "Exit 0"
        SKILL->>SKILL: "Proceed to Phase 2"
    else Required Dependencies Missing
        CheckDeps-->>SKILL: "Exit 1<br/>INSTALL_REQUIRED lines"
        SKILL->>User: "Required deps missing.<br/>Attempt install? (y/n)"
        User->>SKILL: "y"
        SKILL->>InstallDep: "install-dep.sh java"
        SKILL->>InstallDep: "install-dep.sh jadx"
        InstallDep-->>SKILL: "Installation results"
        SKILL->>CheckDeps: "Re-verify dependencies"
        alt Installation Successful
            CheckDeps-->>SKILL: "Exit 0"
            SKILL->>SKILL: "Proceed to Phase 2"
        else Installation Failed
            CheckDeps-->>SKILL: "Exit 1"
            SKILL-->>User: "Error: Cannot proceed.<br/>Manual setup required."
        end
    end
```

### Parsing Machine-Readable Output

The `install-dep.sh` script (or the SKILL.md orchestrator) can extract dependency names using simple text processing:

```bash
# Example parsing logic (not actual code in repo)
check-deps.sh | grep "^INSTALL_REQUIRED:" | cut -d: -f2
# Outputs: java, jadx (if missing)

check-deps.sh | grep "^INSTALL_OPTIONAL:" | cut -d: -f2
# Outputs: vineflower, dex2jar, apktool, adb (if missing)
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:103-114](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:119]()

---

## Error Handling and Edge Cases

The script implements defensive programming patterns to handle various edge cases in dependency detection.

### Edge Cases Handled

| Edge Case | Handling Strategy | Location |
|-----------|------------------|----------|
| Java installed but old version | Detect version, warn, treat as missing | [check-deps.sh:27-34]() |
| `java -version` output format varies | Multiple regex patterns with fallbacks | [check-deps.sh:18-25]() |
| Fernflower as JAR vs CLI | Check CLI first, then search JAR paths | [check-deps.sh:53-72]() |
| `FERNFLOWER_JAR_PATH` set but empty | Check for non-empty string before testing file | [check-deps.sh:67]() |
| dex2jar script variants | Check both `d2j-dex2jar` and `d2j-dex2jar.sh` | [check-deps.sh:80]() |
| Command exists but fails to run | Use `2>/dev/null` to suppress errors, check exit status | [check-deps.sh:43]() |

### Bash Safety Mechanisms

The script header [check-deps.sh:5]() uses `set -euo pipefail` to enable strict error handling:

- `-e`: Exit immediately if any command fails
- `-u`: Treat unset variables as errors
- `-o pipefail`: Pipeline fails if any command in the pipeline fails

However, the script intentionally uses `command -v <tool> &>/dev/null` in conditional contexts to prevent premature exit when tools are not found, as missing tools are expected conditions rather than errors.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:5](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:17-39](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:51-77](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:80]()

---

## Usage Examples

### Standalone Execution

```bash
# Basic verification
cd plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts
./check-deps.sh

# Capture exit code
./check-deps.sh
echo $?  # 0 if OK, 1 if required deps missing

# Extract missing dependencies for automation
./check-deps.sh | grep "^INSTALL_REQUIRED:" | cut -d: -f2
```

### Integration in Automated Workflows

```bash
# Check dependencies and proceed only if OK
if ./scripts/check-deps.sh; then
    echo "Dependencies OK, proceeding..."
    ./scripts/decompile.sh app.apk
else
    echo "Dependencies missing, attempting installation..."
    for dep in $(./scripts/check-deps.sh 2>&1 | grep "^INSTALL_REQUIRED:" | cut -d: -f2); do
        ./scripts/install-dep.sh "$dep"
    done
    # Re-verify after installation
    ./scripts/check-deps.sh || exit 1
fi
```

### Checking Specific Dependency Categories

```bash
# Check if any required dependencies are missing
./check-deps.sh | grep -q "^INSTALL_REQUIRED:" && echo "Required deps missing"

# List all missing optional dependencies
./check-deps.sh | grep "^INSTALL_OPTIONAL:" | cut -d: -f2

# Count missing dependencies
required_count=$(./check-deps.sh 2>&1 | grep -c "^INSTALL_REQUIRED:" || true)
optional_count=$(./check-deps.sh 2>&1 | grep -c "^INSTALL_OPTIONAL:" || true)
echo "Missing: $required_count required, $optional_count optional"
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:1-129]()

---

# Page: install-dep.sh: Automated Installation

# install-dep.sh: Automated Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh)

</details>



## Purpose and Scope

The `install-dep.sh` script provides automated, cross-platform installation of individual dependencies required for Android reverse engineering. It is invoked by [`check-deps.sh`](#5.1) when missing dependencies are detected during Phase 1 of the workflow, but can also be executed directly by users.

This page documents the script's architecture, installation strategies, and implementation details. For the overall dependency verification workflow, see [Phase 1: Dependency Verification](#4.1). For manual installation instructions and troubleshooting, see [Setup and Installation Guide](#6.1).

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:1-10]()

---

## Script Interface and Invocation

### Command-Line Interface

The script accepts a single argument specifying which dependency to install:

```bash
install-dep.sh <dependency>
```

**Supported Dependencies:**
| Dependency | Description | Required/Optional |
|------------|-------------|-------------------|
| `java` | Java JDK 17+ runtime | Required |
| `jadx` | Primary APK decompiler | Required |
| `vineflower` | Fernflower fork, enhanced decompiler | Optional |
| `dex2jar` | DEX to JAR converter | Optional (needed for Fernflower on APK) |
| `apktool` | Android resource decoder | Optional |
| `adb` | Android Debug Bridge | Optional |

### Exit Codes

The script uses three distinct exit codes to communicate installation outcomes:

| Exit Code | Meaning | Action Required |
|-----------|---------|-----------------|
| `0` | Installation successful | None, proceed with workflow |
| `1` | Installation failed | Review error output, may need troubleshooting |
| `2` | Manual action required | User must install manually (e.g., sudo needed but not available) |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:6-10](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:34-36]()

---

## Environment Detection System

### Diagram: Environment Detection Flow

```mermaid
graph TB
    Start["install-dep.sh invoked"]
    
    DetectOS["Detect OS<br/>uname -s"]
    SetOS["Set OS variable<br/>linux | macos"]
    
    DetectPkg["Detect Package Manager<br/>command -v checks"]
    SetPkg["Set PKG_MANAGER<br/>brew | apt | dnf | pacman | none"]
    
    CheckSudo["Check sudo availability<br/>command -v sudo"]
    TestSudo["Test sudo -n true"]
    SetSudo["Set HAS_SUDO<br/>true | false"]
    
    DetectArch["Detect Architecture<br/>uname -m"]
    SetArch["Set ARCH variable"]
    
    EnvReady["Environment variables ready:<br/>OS, PKG_MANAGER, HAS_SUDO, ARCH"]
    
    Start --> DetectOS
    DetectOS --> SetOS
    SetOS --> DetectPkg
    DetectPkg --> SetPkg
    SetPkg --> CheckSudo
    CheckSudo --> TestSudo
    TestSudo --> SetSudo
    SetSudo --> DetectArch
    DetectArch --> SetArch
    SetArch --> EnvReady
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:40-70]()

### Detection Logic Details

The environment detection phase populates four key variables used throughout the installation process:

**OS Detection ([install-dep.sh:46-49]())**
```bash
case "$(uname -s)" in
  Linux)  OS="linux" ;;
  Darwin) OS="macos" ;;
esac
```

**Package Manager Detection ([install-dep.sh:52-60]())**

The script probes for package managers in order of preference:
1. `brew` (Homebrew) - preferred on macOS and Linux, no sudo required
2. `apt-get` (Debian/Ubuntu)
3. `dnf` (Fedora/RHEL)
4. `pacman` (Arch Linux)

**Sudo Availability ([install-dep.sh:62-70]())**

The `HAS_SUDO` flag determines whether system-wide package installation is possible. The script uses `sudo -n true` to test passwordless sudo, but sets `HAS_SUDO=true` even if a password is required, allowing the sudo command to prompt interactively.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:40-70]()

---

## Installation Strategy Architecture

### Diagram: Multi-Tier Installation Strategy

```mermaid
graph TB
    Start["Dependency install requested"]
    
    CheckExisting["Check if already installed<br/>command -v or file existence"]
    AlreadyOK["Return 0:<br/>Already installed"]
    
    TryBrew["PKG_MANAGER == brew?"]
    BrewInstall["brew install <pkg>"]
    BrewSuccess["Return 0"]
    
    TryLocal["Attempt user-local install<br/>~/.local/share/"]
    FetchGH["Fetch from GitHub Releases<br/>gh_latest_tag() + download()"]
    ExtractLocal["Extract to ~/.local/share/<tool>/"]
    LinkBin["Symlink to ~/.local/bin/"]
    UpdateProfile["add_to_profile():<br/>Add PATH to shell profile"]
    LocalSuccess["Return 0"]
    
    TrySysPkg["System package manager available?"]
    CheckSudoAvail["HAS_SUDO == true?"]
    SysPkgInstall["pkg_install():<br/>sudo apt/dnf/pacman install"]
    SysPkgSuccess["Return 0"]
    
    ManualExit["manual():<br/>Print instructions<br/>Exit 2"]
    FailExit["fail():<br/>Print error<br/>Exit 1"]
    
    Start --> CheckExisting
    CheckExisting -->|exists| AlreadyOK
    CheckExisting -->|missing| TryBrew
    
    TryBrew -->|yes| BrewInstall
    BrewInstall -->|success| BrewSuccess
    BrewInstall -->|fail| TryLocal
    
    TryBrew -->|no| TryLocal
    TryLocal --> FetchGH
    FetchGH -->|success| ExtractLocal
    FetchGH -->|fail| TrySysPkg
    ExtractLocal --> LinkBin
    LinkBin --> UpdateProfile
    UpdateProfile --> LocalSuccess
    
    TrySysPkg -->|available| CheckSudoAvail
    CheckSudoAvail -->|yes| SysPkgInstall
    SysPkgInstall -->|success| SysPkgSuccess
    SysPkgInstall -->|fail| FailExit
    
    CheckSudoAvail -->|no| ManualExit
    TrySysPkg -->|none| ManualExit
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:81-117](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:201-252]()

### Strategy Priority Order

The installation strategy implements graceful degradation across three tiers:

**Tier 1: Homebrew (Preferred)**
- No sudo required
- Handles dependencies automatically
- Available on macOS and Linux
- Executed via: `brew install <package>`

**Tier 2: User-Local Installation (Fallback)**
- Downloads from GitHub Releases
- Installs to `~/.local/share/<tool>/`
- Symlinks binaries to `~/.local/bin/`
- No sudo required
- Automatic PATH configuration via `add_to_profile()`

**Tier 3: System Package Manager (Last Resort)**
- Requires sudo privileges
- Uses distribution-specific package managers: `apt`, `dnf`, `pacman`
- Executed via `pkg_install()` helper

**Exit: Manual Installation Required**
- Triggered when no automated method succeeds
- Prints manual installation instructions via `manual()`
- Returns exit code `2`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:201-252](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:75-79]()

---

## Helper Function Ecosystem

### Diagram: Helper Function Dependencies

```mermaid
graph LR
    subgraph "Output Functions"
        info["info()<br/>Echo informational message"]
        ok["ok()<br/>Echo success message"]
        fail["fail()<br/>Echo error to stderr"]
        manual["manual()<br/>Echo manual instructions<br/>Exit 2"]
    end
    
    subgraph "Installation Functions"
        pkg_install["pkg_install()<br/>System package install"]
        download["download()<br/>Fetch file via curl/wget"]
        gh_latest_tag["gh_latest_tag()<br/>Get latest GitHub release"]
        add_to_profile["add_to_profile()<br/>Update shell profile"]
    end
    
    subgraph "Dependency Installers"
        install_java["install_java()"]
        install_jadx["install_jadx()"]
        install_vineflower["install_vineflower()"]
        install_dex2jar["install_dex2jar()"]
        install_apktool["install_apktool()"]
        install_adb["install_adb()"]
    end
    
    install_java --> info
    install_java --> ok
    install_java --> fail
    install_java --> pkg_install
    install_java --> add_to_profile
    
    install_jadx --> info
    install_jadx --> ok
    install_jadx --> download
    install_jadx --> gh_latest_tag
    install_jadx --> add_to_profile
    
    install_vineflower --> info
    install_vineflower --> ok
    install_vineflower --> download
    install_vineflower --> gh_latest_tag
    install_vineflower --> add_to_profile
    
    install_dex2jar --> info
    install_dex2jar --> ok
    install_dex2jar --> download
    install_dex2jar --> gh_latest_tag
    install_dex2jar --> add_to_profile
    
    install_apktool --> info
    install_apktool --> ok
    install_apktool --> pkg_install
    install_apktool --> manual
    install_apktool --> fail
    
    install_adb --> info
    install_adb --> ok
    install_adb --> pkg_install
    install_adb --> manual
    install_adb --> fail
    
    pkg_install --> manual
    download --> fail
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:72-164]()

### Core Helper Functions

#### Output Functions ([install-dep.sh:72-79]())

```bash
info()  { echo "[INFO] $*"; }
ok()    { echo "[OK] $*"; }
fail()  { echo "[FAIL] $*" >&2; }
manual() {
  echo "[MANUAL] $*" >&2
  echo "         Cannot install automatically. Please install manually and retry." >&2
  exit 2
}
```

Provide structured output with severity prefixes. The `manual()` function terminates execution with exit code `2`, signaling that user intervention is required.

#### pkg_install() ([install-dep.sh:82-117]())

Abstracts system package manager differences. Routes to the appropriate command based on `$PKG_MANAGER`:
- **brew:** Direct installation without sudo
- **apt/dnf/pacman:** Checks `$HAS_SUDO` before attempting installation
- **none:** Calls `manual()` with instructions

#### download() ([install-dep.sh:119-130]())

Downloads files using either `curl` or `wget`, whichever is available. Returns non-zero on failure.

#### gh_latest_tag() ([install-dep.sh:132-141]())

Queries the GitHub API to determine the latest release tag for a repository:
```bash
gh_latest_tag "skylot/jadx"  # Returns: "v1.4.7"
```

Parses the JSON response using `grep` and `sed` to extract the `tag_name` field.

#### add_to_profile() ([install-dep.sh:143-164]())

Appends environment variable exports to the user's shell profile if not already present. Detects and modifies `~/.zshrc`, `~/.bashrc`, or `~/.profile` in that priority order.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:72-164]()

---

## Dependency-Specific Installers

### Diagram: Installer Function Code Mapping

```mermaid
graph TB
    subgraph "install_java() [170-199]"
        java_check["command -v java<br/>Check version >= 17"]
        java_brew["brew install openjdk@17"]
        java_apt["pkg_install openjdk-17-jdk"]
        java_dnf["pkg_install java-17-openjdk-devel"]
        java_pacman["pkg_install jdk17-openjdk"]
        java_verify["Verify java -version"]
    end
    
    subgraph "install_jadx() [201-252]"
        jadx_check["command -v jadx"]
        jadx_brew["brew install jadx"]
        jadx_gh["Download from skylot/jadx"]
        jadx_extract["unzip to ~/.local/share/jadx"]
        jadx_link["ln -sf to ~/.local/bin/jadx"]
    end
    
    subgraph "install_vineflower() [254-314]"
        vf_check["command -v vineflower<br/>Check FERNFLOWER_JAR_PATH"]
        vf_brew["brew install vineflower"]
        vf_gh["Download from Vineflower/vineflower"]
        vf_jar["Save to ~/.local/share/vineflower/vineflower.jar"]
        vf_wrapper["Create wrapper script in ~/.local/bin/"]
        vf_env["export FERNFLOWER_JAR_PATH"]
    end
    
    subgraph "install_dex2jar() [316-388]"
        d2j_check["command -v d2j-dex2jar"]
        d2j_brew["brew install dex2jar"]
        d2j_gh["Download from pxb1988/dex2jar"]
        d2j_extract["unzip to ~/.local/share/dex2jar"]
        d2j_find["Find d2j-dex2jar.sh in archive"]
        d2j_link["ln -sf all d2j-*.sh to ~/.local/bin/"]
    end
    
    subgraph "install_apktool() [390-408]"
        apk_check["command -v apktool"]
        apk_brew["brew install apktool"]
        apk_apt["pkg_install apktool"]
        apk_manual["manual() with apktool.org link"]
    end
    
    subgraph "install_adb() [410-430]"
        adb_check["command -v adb"]
        adb_brew["brew install android-platform-tools"]
        adb_apt["pkg_install adb"]
        adb_dnf["pkg_install android-tools"]
        adb_manual["manual() with Android SDK link"]
    end
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:170-430]()

### Installation Pattern Comparison

The six installer functions follow different patterns based on tool availability:

| Tool | Homebrew | GitHub Releases | System Packages | Manual Fallback |
|------|----------|-----------------|-----------------|-----------------|
| **java** | openjdk@17 | No | apt/dnf/pacman | adoptium.net |
| **jadx** | Yes | skylot/jadx | No | GitHub link |
| **vineflower** | Yes (try) | Vineflower/vineflower | No | GitHub link |
| **dex2jar** | Yes (try) | pxb1988/dex2jar | No | GitHub link |
| **apktool** | Yes | No | apt only | apktool.org |
| **adb** | android-platform-tools | No | apt/dnf/pacman | Android SDK |

### Java Installation ([install-dep.sh:170-199]())

**Pre-Check:** Verifies existing Java version is >= 17 by parsing `java -version` output.

**Installation Strategy:**
- Uses package-manager-specific package names (`openjdk@17`, `openjdk-17-jdk`, etc.)
- On macOS with Homebrew, adds PATH configuration for openjdk@17 symlink
- Verifies installation by re-checking `java -version`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:170-199]()

### jadx Installation ([install-dep.sh:201-252]())

**Pre-Check:** Tests `command -v jadx`

**Installation Strategy:**
1. **Tier 1:** Homebrew (`brew install jadx`)
2. **Tier 2:** GitHub releases - downloads `jadx-<version>.zip`, extracts to `~/.local/share/jadx/`, creates symlinks in `~/.local/bin/`

**Key Implementation Details:**
- Uses `gh_latest_tag("skylot/jadx")` to get current version
- Creates both `jadx` and `jadx-gui` symlinks
- Makes binaries executable with `chmod +x`
- Adds `~/.local/bin` to PATH via `add_to_profile()`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:201-252]()

### Vineflower Installation ([install-dep.sh:254-314]())

**Pre-Check:** Multi-candidate search:
1. `command -v vineflower` or `command -v fernflower`
2. `$FERNFLOWER_JAR_PATH` environment variable
3. Common JAR locations: `~/vineflower/vineflower.jar`, `~/fernflower/fernflower.jar`, etc.

**Installation Strategy:**
1. **Tier 1:** Homebrew (attempts `brew install vineflower`, continues on failure)
2. **Tier 2:** GitHub releases - downloads JAR to `~/.local/share/vineflower/vineflower.jar`

**Wrapper Script Creation ([install-dep.sh:299-305]()):**
```bash
cat > "$HOME/.local/bin/vineflower" <<'WRAPPER'
#!/usr/bin/env bash
exec java -jar "$HOME/.local/share/vineflower/vineflower.jar" "$@"
WRAPPER
```

**Environment Variables:**
- Exports `FERNFLOWER_JAR_PATH` pointing to the JAR
- Adds both PATH and environment variable to shell profile

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:254-314]()

### dex2jar Installation ([install-dep.sh:316-388]())

**Pre-Check:** Tests for `d2j-dex2jar` or `d2j-dex2jar.sh`

**Installation Strategy:**
1. **Tier 1:** Homebrew
2. **Tier 2:** GitHub releases with fallback to `v2.4` if latest tag detection fails

**Archive Handling Complexity ([install-dep.sh:362-373]()):**

The dex2jar zip archive may contain a top-level directory or place files directly at root. The script uses dynamic detection:
```bash
# Check if scripts are at archive root
if [[ -f "$install_dir/d2j-dex2jar.sh" ]]; then
  bin_dir="$install_dir"
else
  # Find the actual bin directory
  bin_dir=$(find "$install_dir" -name "d2j-dex2jar.sh" -exec dirname {} \; | head -1)
fi
```

**Multi-Script Symlinking ([install-dep.sh:378-383]()):**

Creates symlinks for all `d2j-*.sh` scripts, not just the main converter:
```bash
for script in "$bin_dir"/d2j-*.sh; do
  local name=$(basename "$script" .sh)
  ln -sf "$script" "$HOME/.local/bin/$name"
done
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:316-388]()

### apktool and adb Installation ([install-dep.sh:390-430]())

These tools follow a simpler pattern as they are primarily available through package managers:

**apktool ([install-dep.sh:390-408]()):**
- Homebrew: `brew install apktool`
- apt: `pkg_install apktool`
- Other systems: Manual installation from apktool.org

**adb ([install-dep.sh:410-430]()):**
- Homebrew: `brew install android-platform-tools`
- apt: `pkg_install adb`
- dnf/pacman: `pkg_install android-tools`
- Other systems: Manual installation from Android SDK

Neither tool has a user-local installation path since they are not single-binary distributions.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:390-430]()

---

## PATH and Environment Management

### Shell Profile Update Strategy

The `add_to_profile()` function ([install-dep.sh:143-164]()) implements persistent environment configuration by modifying the user's shell profile.

**Profile Detection Priority:**
1. `~/.zshrc` (modern macOS default)
2. `~/.bashrc` (Linux default)
3. `~/.profile` (fallback)

**Idempotent Updates:**

The function checks if the export line already exists before adding it:
```bash
if ! grep -qF "$line" "$profile" 2>/dev/null; then
  echo "$line" >> "$profile"
  info "Added to $profile: $line"
  info "Run 'source $profile' or start a new shell to apply."
fi
```

### Environment Variables Set by Installers

| Installer | Variable | Purpose |
|-----------|----------|---------|
| All local installs | `PATH` | Prepends `$HOME/.local/bin` for binary access |
| `install_java()` (macOS) | `PATH` | Adds `/opt/homebrew/opt/openjdk@17/bin` |
| `install_vineflower()` | `FERNFLOWER_JAR_PATH` | Points to JAR location for decompile.sh |

### Immediate vs. Persistent Changes

The script uses a two-step approach:

1. **Immediate:** `export PATH="$HOME/.local/bin:$PATH"` - affects current shell session
2. **Persistent:** `add_to_profile()` - modifies shell profile for future sessions

This ensures that:
- `check-deps.sh` can immediately re-verify the installation
- Future invocations work without manual PATH configuration

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:143-164](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:193-196](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:243-244]()

---

## Dispatcher and Error Handling

### Main Dispatcher ([install-dep.sh:436-448]())

```bash
case "$DEP" in
  java)        install_java ;;
  jadx)        install_jadx ;;
  vineflower|fernflower)  install_vineflower ;;
  dex2jar)     install_dex2jar ;;
  apktool)     install_apktool ;;
  adb)         install_adb ;;
  *)
    echo "Error: Unknown dependency '$DEP'" >&2
    echo "Available: java, jadx, vineflower, dex2jar, apktool, adb" >&2
    exit 1
    ;;
esac
```

The case statement routes to the appropriate installer function. Note that both `vineflower` and `fernflower` arguments map to the same installer.

### Error Handling Patterns

The script implements three levels of error handling:

**Level 1: Soft Failures (Return, Don't Exit)**

Used when checking if a tool is already installed:
```bash
if command -v jadx &>/dev/null; then
  ok "jadx already installed: $(jadx --version 2>/dev/null || echo 'unknown')"
  return 0
fi
```

**Level 2: Hard Failures (Exit 1)**

Used when an installation method fails unexpectedly:
```bash
if command -v java &>/dev/null; then
  ok "Java installed: $(java -version 2>&1 | head -1)"
else
  fail "Java installation may require PATH update."
  exit 1
fi
```

**Level 3: Manual Intervention Required (Exit 2)**

Used when no automated installation method is available:
```bash
manual() {
  echo "[MANUAL] $*" >&2
  echo "         Cannot install automatically. Please install manually and retry." >&2
  exit 2
}
```

### Exit Code Usage by Caller

The calling script (`check-deps.sh`) interprets these exit codes to determine workflow continuation:
- **0:** Dependency now available, continue workflow
- **1:** Installation failed, may prompt retry or abort
- **2:** User must install manually, provide instructions and pause workflow

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:436-448](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:75-79]()

---

## Cross-Platform Compatibility Matrix

### Supported Platforms and Installation Methods

| Platform | Package Manager | User-Local Install | Notes |
|----------|----------------|-------------------|-------|
| **macOS** | Homebrew (preferred) | GitHub releases | Homebrew handles all tools cleanly |
| **Ubuntu/Debian** | apt (requires sudo) | GitHub releases | Java, apktool, adb via apt; others local |
| **Fedora/RHEL** | dnf (requires sudo) | GitHub releases | Similar to Debian approach |
| **Arch Linux** | pacman (requires sudo) | GitHub releases | Similar to Debian approach |
| **Other Linux** | N/A | GitHub releases | Falls back to user-local for all tools |

### Tool Availability by Platform

| Tool | macOS (brew) | Ubuntu (apt) | Fedora (dnf) | Arch (pacman) | GitHub |
|------|--------------|--------------|--------------|---------------|--------|
| java | ✓ openjdk@17 | ✓ openjdk-17-jdk | ✓ java-17-openjdk-devel | ✓ jdk17-openjdk | Manual |
| jadx | ✓ | ✗ | ✗ | ✗ | ✓ |
| vineflower | ✓ (try) | ✗ | ✗ | ✗ | ✓ |
| dex2jar | ✓ (try) | ✗ | ✗ | ✗ | ✓ |
| apktool | ✓ | ✓ | ✗ | ✗ | Manual |
| adb | ✓ android-platform-tools | ✓ adb | ✓ android-tools | ✓ android-tools | Manual |

**Key Observations:**
- **jadx, vineflower, dex2jar** are primarily distributed via GitHub releases
- **Java and adb** have broad package manager support
- **apktool** is available on limited platforms

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:40-70](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:170-430]()

---

## Integration with Workflow

### Diagram: install-dep.sh in Phase 1 Context

```mermaid
sequenceDiagram
    participant User
    participant SKILL.md as "SKILL.md<br/>(Phase 1 Orchestration)"
    participant check_deps as "check-deps.sh"
    participant install_dep as "install-dep.sh"
    participant GitHub as "GitHub Releases API"
    participant Profile as "Shell Profile<br/>(~/.zshrc)"
    
    User->>SKILL.md: Initiate workflow
    SKILL.md->>check_deps: Execute dependency check
    check_deps->>check_deps: Verify required: java, jadx
    check_deps->>check_deps: Verify optional: vineflower, dex2jar
    
    alt Required tool missing
        check_deps->>install_dep: install-dep.sh java
        install_dep->>install_dep: Environment detection
        install_dep->>GitHub: gh_latest_tag() or pkg manager
        GitHub-->>install_dep: Latest version
        install_dep->>install_dep: Download & extract to ~/.local/share/
        install_dep->>Profile: add_to_profile()
        Profile-->>install_dep: Updated
        install_dep-->>check_deps: Exit 0 (success)
        check_deps->>check_deps: Re-verify java
    end
    
    alt Optional tool missing
        check_deps->>User: Prompt: Install vineflower?
        User-->>check_deps: Yes
        check_deps->>install_dep: install-dep.sh vineflower
        install_dep->>GitHub: gh_latest_tag("Vineflower/vineflower")
        install_dep->>install_dep: Create wrapper script
        install_dep->>Profile: Export FERNFLOWER_JAR_PATH
        install_dep-->>check_deps: Exit 0
    end
    
    check_deps-->>SKILL.md: All dependencies ready
    SKILL.md->>SKILL.md: Proceed to Phase 2
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:1-449](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh]()

### Direct Invocation by Users

Advanced users can bypass the workflow and invoke the script directly:

```bash
# Install specific tool
./scripts/install-dep.sh jadx

# Install optional tools
./scripts/install-dep.sh vineflower
./scripts/install-dep.sh dex2jar

# View help
./scripts/install-dep.sh --help
```

This is useful for:
- Setting up the environment before running the workflow
- Installing optional tools after initial setup
- Troubleshooting dependency issues
- Upgrading tools to latest versions

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:12-32]()

---

# Page: decompile.sh: Decompilation Engine

# decompile.sh: Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



## Purpose and Scope

This page documents the `decompile.sh` script, which serves as the core decompilation engine for the android-reverse-engineering-skill. The script orchestrates the execution of external decompilers (jadx, Fernflower/Vineflower) to convert Android binary formats (APK, XAPK, JAR, AAR) into human-readable Java source code. 

This page covers the technical implementation of argument parsing, file format handling, XAPK extraction, engine selection, and output generation. For dependency verification before decompilation, see [5.1](#5.1). For the high-level workflow that invokes this script, see [4.2](#4.2).

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Script Architecture Overview

The `decompile.sh` script implements a modular pipeline with distinct stages: argument parsing, file validation, optional XAPK extraction, engine-specific decompilation, and output summarization.

### Execution Flow Diagram

```mermaid
flowchart TD
    Start["Script Invocation<br/>bash decompile.sh [options] file"]
    
    ParseArgs["Parse Arguments<br/>usage()<br/>Lines 5-58"]
    ValidateInput["Validate Input File<br/>Lines 60-79"]
    DetectFormat["Detect File Extension<br/>Lines 71-79"]
    
    IsXAPK{"ext_lower == 'xapk'?<br/>Line 102"}
    ExtractXAPK["Extract XAPK Archive<br/>unzip -qo<br/>Lines 103-130"]
    FindAPKs["Find APK Files Inside<br/>find -name '*.apk'<br/>Lines 115-117"]
    
    SelectEngine{"ENGINE variable<br/>Lines 285-323"}
    
    RunJadx["run_jadx()<br/>Lines 163-188"]
    RunFernflower["run_fernflower()<br/>Lines 190-255"]
    RunBoth["Run Both Engines<br/>Lines 294-323"]
    
    Summary["Print Structure Summary<br/>print_structure()<br/>Lines 258-266"]
    Complete["Complete<br/>Exit 0"]
    
    Start --> ParseArgs
    ParseArgs --> ValidateInput
    ValidateInput --> DetectFormat
    DetectFormat --> IsXAPK
    
    IsXAPK -->|Yes| ExtractXAPK
    ExtractXAPK --> FindAPKs
    FindAPKs -->|For each APK| SelectEngine
    
    IsXAPK -->|No| SelectEngine
    
    SelectEngine -->|"jadx"| RunJadx
    SelectEngine -->|"fernflower"| RunFernflower
    SelectEngine -->|"both"| RunBoth
    
    RunJadx --> Summary
    RunFernflower --> Summary
    RunBoth --> Summary
    
    Summary --> Complete
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Command-Line Interface

### Argument Parsing

The script parses arguments using a `while` loop with `case` statement pattern matching at [lines 48-58](). Arguments are stored in global variables:

| Variable | Option | Type | Default | Description |
|----------|--------|------|---------|-------------|
| `OUTPUT_DIR` | `-o, --output` | String | `<filename>-decompiled` | Output directory path |
| `DEOBF` | `--deobf` | Boolean | `false` | Enable deobfuscation |
| `NO_RES` | `--no-res` | Boolean | `false` | Skip resource decoding |
| `ENGINE` | `--engine` | Enum | `jadx` | Decompiler: `jadx`, `fernflower`, or `both` |
| `INPUT_FILE` | Positional | String | Required | Path to input file |

### Usage Function

The `usage()` function at [lines 5-39]() outputs help text and exits with code 0. It documents all supported file formats (APK, XAPK, JAR, AAR), engine options, and provides usage examples.

### Argument Flow Diagram

```mermaid
graph LR
    subgraph "Input Processing"
        RawArgs["Raw Arguments<br/>$1, $2, ..."]
        WhileLoop["while [[ $# -gt 0 ]]<br/>Line 48"]
        CaseStmt["case $1 in<br/>Lines 49-57"]
    end
    
    subgraph "Parsed Variables"
        OUTPUT_DIR["OUTPUT_DIR<br/>Line 42"]
        DEOBF["DEOBF<br/>Line 43"]
        NO_RES["NO_RES<br/>Line 44"]
        ENGINE["ENGINE<br/>Line 45"]
        INPUT_FILE["INPUT_FILE<br/>Line 46"]
    end
    
    subgraph "Validation"
        CheckEmpty["Check -z INPUT_FILE<br/>Lines 61-64"]
        CheckExists["Check -f INPUT_FILE<br/>Lines 66-69"]
        CheckExt["Validate Extension<br/>Lines 71-79"]
        CheckEngine["Validate ENGINE<br/>Lines 81-87"]
    end
    
    RawArgs --> WhileLoop
    WhileLoop --> CaseStmt
    CaseStmt -->|"-o"| OUTPUT_DIR
    CaseStmt -->|"--deobf"| DEOBF
    CaseStmt -->|"--no-res"| NO_RES
    CaseStmt -->|"--engine"| ENGINE
    CaseStmt -->|"positional"| INPUT_FILE
    
    INPUT_FILE --> CheckEmpty
    CheckEmpty --> CheckExists
    CheckExists --> CheckExt
    CheckExt --> CheckEngine
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:5-87]()

---

## File Format Detection and Validation

### Extension Normalization

The script extracts and normalizes the file extension at [lines 71-72]():

```bash
ext="${INPUT_FILE##*.}"
ext_lower=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
```

This pattern removes everything before the last dot, then converts to lowercase for case-insensitive matching.

### Supported Formats Table

| Extension | Format | Native jadx Support | Fernflower Support | Intermediate Conversion |
|-----------|--------|--------------------|--------------------|------------------------|
| `.apk` | Android Package | Yes | No | Requires `dex2jar` |
| `.xapk` | XAPK Bundle | Via extraction | Via extraction | Extracts to APKs |
| `.jar` | Java Archive | Yes | Yes | None |
| `.aar` | Android Library | Yes | No | Requires `dex2jar` |

The validation at [lines 73-79]() rejects any file without one of these four extensions.

### Path Resolution

At [lines 89-90](), the script computes:
- `BASENAME`: filename without extension (used for output directory naming)
- `INPUT_FILE_ABS`: absolute path via `realpath` (ensures consistency across functions)

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-94]()

---

## XAPK Extraction Pipeline

### XAPK Structure

XAPK files are ZIP archives containing:
- One or more `.apk` files (base APK + split APKs)
- Optional `.obb` files (expansion data)
- `manifest.json` (metadata about the bundle)

### Extraction Implementation

```mermaid
stateDiagram-v2
    [*] --> DetectXAPK
    
    DetectXAPK --> CreateTempDir: ext_lower == "xapk"
    CreateTempDir --> UnzipArchive
    UnzipArchive --> ShowManifest
    ShowManifest --> FindAPKs
    FindAPKs --> ValidateAPKs
    
    ValidateAPKs --> ErrorExit: No APKs found
    ValidateAPKs --> PrintAPKList: APKs found
    
    PrintAPKList --> [*]
    ErrorExit --> [*]
    
    note right of CreateTempDir
        mktemp -d
        Line 103
    end note
    
    note right of UnzipArchive
        unzip -qo
        Line 105
    end note
    
    note right of FindAPKs
        find -name "*.apk"
        Lines 115-117
    end note
```

### XAPK Variables

At [lines 99-100](), two variables track XAPK state:

- `XAPK_EXTRACTED_DIR`: Temporary directory path (created via `mktemp`)
- `XAPK_APK_FILES`: Bash array of absolute paths to extracted APK files

### Extraction Steps

1. **Create temporary directory** [line 103](): `mktemp -d "${TMPDIR:-/tmp}/xapk-extract-XXXXXX"`
2. **Extract archive** [line 105](): `unzip -qo "$INPUT_FILE_ABS" -d "$XAPK_EXTRACTED_DIR"`
3. **Display manifest** [lines 108-112](): Shows `manifest.json` if present
4. **Find APKs** [lines 115-117](): Uses `find` with `-print0` and `sort -z` for null-delimited paths
5. **Validate count** [lines 119-123](): Exits with error if no APKs found
6. **List APKs** [lines 125-129](): Prints basenames of discovered APKs

### Multi-APK Decompilation Loop

At [lines 357-362](), the script iterates over `XAPK_APK_FILES[@]`:

```bash
for apk_file in "${XAPK_APK_FILES[@]}"; do
  apk_name=$(basename "$apk_file" .apk)
  decompile_single "$apk_file" "$OUTPUT_DIR/$apk_name" "$apk_name.apk"
done
```

Each APK is decompiled into a separate subdirectory named after the APK's basename.

### OBB File Handling

At [lines 345-355](), the script detects OBB files (expansion data files) and lists them for reference:

```bash
obb_files=()
while IFS= read -r -d '' obb; do
  obb_files+=("$obb")
done < <(find "$XAPK_EXTRACTED_DIR" -name "*.obb" -print0 2>/dev/null)
```

OBB files are **not decompiled** (they contain assets, not code), but their presence and sizes are reported.

### Cleanup

At [line 365](), the temporary extraction directory is removed: `rm -rf "$XAPK_EXTRACTED_DIR"`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-376]()

---

## Engine Orchestration

### Engine Selection Logic

The `decompile_single()` function at [lines 269-328]() implements the engine dispatch based on the `ENGINE` variable:

```mermaid
graph TD
    Entry["decompile_single(file, out_dir, label)"]
    
    SaveVars["Save INPUT_FILE_ABS and ext_lower<br/>Lines 275-279"]
    RestoreVars["Restore Variables<br/>Lines 326-327"]
    
    CaseEngine{"case ENGINE in<br/>Line 285"}
    
    Jadx["run_jadx(out_dir)<br/>Line 287"]
    Fernflower["run_fernflower(out_dir)<br/>Line 291"]
    BothJadx["run_jadx(out_dir/jadx)<br/>Line 296"]
    BothFern["run_fernflower(out_dir/fernflower)<br/>Line 299"]
    
    PrintJadxStruct["print_structure(out_dir/sources, 'jadx')<br/>Line 288"]
    PrintFernStruct["print_structure(out_dir/sources, 'fernflower')<br/>Line 292"]
    PrintBothStructs["print_structure for both<br/>Lines 301-302"]
    
    Comparison["Print Comparison Stats<br/>Lines 305-322"]
    
    Entry --> SaveVars
    SaveVars --> CaseEngine
    
    CaseEngine -->|"jadx"| Jadx
    CaseEngine -->|"fernflower"| Fernflower
    CaseEngine -->|"both"| BothJadx
    
    Jadx --> PrintJadxStruct
    Fernflower --> PrintFernStruct
    BothJadx --> BothFern
    BothFern --> PrintBothStructs
    PrintBothStructs --> Comparison
    
    PrintJadxStruct --> RestoreVars
    PrintFernStruct --> RestoreVars
    Comparison --> RestoreVars
```

### Variable Scope Management

To support XAPK multi-APK processing, `decompile_single()` temporarily overrides global variables [lines 275-279]():

```bash
local saved_input="$INPUT_FILE_ABS"
local saved_ext="$ext_lower"
INPUT_FILE_ABS="$file_abs"
ext_lower="${file_abs##*.}"
```

This allows `run_jadx()` and `run_fernflower()` to operate on the current APK within the loop, then restores the original values at [lines 326-327]().

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:269-328]()

---

## JADX Execution Path

### run_jadx() Function

The `run_jadx()` function at [lines 163-188]() executes the jadx CLI tool.

### JADX Binary Verification

At [lines 167-170](), the function checks if `jadx` is in PATH:

```bash
if ! command -v jadx &>/dev/null; then
  echo "Error: jadx is not installed or not in PATH." >&2
  return 1
fi
```

### Argument Construction

Arguments are built dynamically in the `args` array at [lines 172-177]():

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `-d "$out_dir"` | Always | Output directory |
| `--deobf` | `DEOBF == true` | Rename obfuscated identifiers |
| `--no-res` | `NO_RES == true` | Skip resource decoding |
| `--show-bad-code` | Always | Show code that failed to decompile |
| `"$INPUT_FILE_ABS"` | Always | Input file path |

### JADX Invocation

At [line 180](), jadx is executed:

```bash
jadx "${args[@]}"
```

### JADX Output Structure

JADX produces:
- `$out_dir/sources/`: Java source files organized by package
- `$out_dir/resources/`: Decoded XML layouts, manifests, strings (unless `--no-res` specified)
- `$out_dir/deobf-mapping.txt`: Obfuscation mapping (if `--deobf` used)

### File Count Reporting

At [lines 183-187](), the script counts decompiled `.java` files:

```bash
if [[ -d "$out_dir/sources" ]]; then
  local count
  count=$(find "$out_dir/sources" -name "*.java" | wc -l)
  echo "Java files decompiled by jadx: $count"
fi
```

### JADX Command Execution Diagram

```mermaid
sequenceDiagram
    participant Script as decompile.sh
    participant Jadx as jadx binary
    participant FS as File System
    
    Script->>Script: Check command -v jadx
    Script->>Script: Build args[] array
    Script->>Jadx: Execute jadx "${args[@]}"
    
    Jadx->>FS: Read INPUT_FILE_ABS
    Jadx->>Jadx: Parse DEX bytecode
    Jadx->>Jadx: Decompile to Java
    Jadx->>Jadx: Decode resources (unless --no-res)
    Jadx->>FS: Write sources/ directory
    Jadx->>FS: Write resources/ directory
    Jadx->>FS: Write deobf-mapping.txt (if --deobf)
    
    Jadx-->>Script: Exit code 0 (success)
    Script->>FS: Count *.java files
    Script->>Script: Print statistics
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:163-188]()

---

## Fernflower Execution Path

### run_fernflower() Function

The `run_fernflower()` function at [lines 190-255]() implements a more complex pipeline because Fernflower cannot directly process Android DEX bytecode.

### Fernflower JAR Location

The `find_fernflower_jar()` helper at [lines 133-150]() searches for the Fernflower or Vineflower JAR:

1. **Environment variable**: `FERNFLOWER_JAR_PATH` [lines 134-137]()
2. **Common build locations**: 
   - `$HOME/fernflower/build/libs/fernflower.jar`
   - `$HOME/vineflower/build/libs/vineflower.jar`
   - `$HOME/fernflower/fernflower.jar`
   - `$HOME/vineflower/vineflower.jar`

Returns path if found, otherwise returns exit code 1.

### DEX to JAR Conversion Requirement

At [lines 204-220](), for APK or AAR inputs, the script must convert DEX bytecode to JAR format using `dex2jar`:

```mermaid
graph TD
    CheckFormat{"ext_lower == 'apk'<br/>OR<br/>ext_lower == 'aar'?<br/>Line 205"}
    
    FindDex2jar["find_dex2jar()<br/>Lines 152-161"]
    CheckDex2jar{"d2j-dex2jar found?"}
    
    RunDex2jar["Execute d2j-dex2jar<br/>-f -o converted.jar<br/>Line 215"]
    CheckJar{"Converted JAR exists?<br/>Line 216"}
    
    UseConverted["jar_to_decompile = converted_jar<br/>Line 220"]
    UseDirect["jar_to_decompile = INPUT_FILE_ABS<br/>Line 222"]
    
    ErrorDex2jar["Error: dex2jar required<br/>Lines 208-210"]
    ErrorConversion["Error: conversion failed<br/>Lines 217-219"]
    
    CheckFormat -->|Yes| FindDex2jar
    CheckFormat -->|No| UseDirect
    
    FindDex2jar --> CheckDex2jar
    CheckDex2jar -->|Not found| ErrorDex2jar
    CheckDex2jar -->|Found| RunDex2jar
    
    RunDex2jar --> CheckJar
    CheckJar -->|Not found| ErrorConversion
    CheckJar -->|Found| UseConverted
    
    UseDirect --> Continue["Continue to Fernflower"]
    UseConverted --> Continue
```

### dex2jar Binary Detection

The `find_dex2jar()` helper at [lines 152-161]() searches for two possible binary names:

1. `d2j-dex2jar` (direct executable)
2. `d2j-dex2jar.sh` (shell wrapper)

Returns the found command name or exit code 1.

### dex2jar Invocation

At [line 215](), dex2jar converts DEX to JAR:

```bash
"$d2j" -f -o "$converted_jar" "$INPUT_FILE_ABS" 2>&1 || true
```

Options:
- `-f`: Force overwrite if output exists
- `-o`: Output file path
- `2>&1 || true`: Capture stderr and don't fail on warnings

### Fernflower Argument Construction

At [lines 226-233](), Fernflower arguments are assembled:

| Argument | Purpose |
|----------|---------|
| `-dgs=1` | Decompile generic signatures (Java generics) |
| `-mpm=60` | Max processing time per method: 60 seconds |
| `-ren=1` | Rename obfuscated identifiers (if `DEOBF == true`) |
| `$jar_to_decompile` | Input JAR file |
| `$out_dir` | Output directory |

### Fernflower Invocation and JAR Extraction

At [line 236](), Fernflower is executed:

```bash
java -jar "$ff_jar" "${ff_args[@]}"
```

Fernflower produces a JAR containing `.java` files as output. At [lines 239-249](), this JAR is extracted:

```bash
local result_jar="$out_dir/$(basename "$jar_to_decompile")"
if [[ -f "$result_jar" ]]; then
  local sources_dir="$out_dir/sources"
  mkdir -p "$sources_dir"
  unzip -qo "$result_jar" -d "$sources_dir"
  rm -f "$result_jar"
fi
```

### Cleanup of Intermediate Files

At [lines 252-254](), the dex2jar-generated JAR is deleted:

```bash
if [[ -n "${converted_jar:-}" ]] && [[ -f "${converted_jar:-}" ]]; then
  rm -f "$converted_jar"
fi
```

### Fernflower Pipeline Diagram

```mermaid
flowchart LR
    subgraph "Input Handling"
        APK["APK/AAR File"]
        JAR["JAR File"]
    end
    
    subgraph "Conversion Layer"
        Dex2jar["dex2jar<br/>d2j-dex2jar -f -o"]
        IntermediateJAR["Intermediate JAR<br/>basename-dex2jar.jar"]
    end
    
    subgraph "Decompilation"
        Fernflower["java -jar fernflower.jar<br/>-dgs=1 -mpm=60"]
        OutputJAR["Output JAR<br/>Contains .java files"]
    end
    
    subgraph "Extraction"
        Unzip["unzip -qo<br/>Extract to sources/"]
        Sources["sources/ directory<br/>Package hierarchy"]
    end
    
    APK -->|ext_lower == 'apk'| Dex2jar
    Dex2jar --> IntermediateJAR
    IntermediateJAR --> Fernflower
    JAR -->|ext_lower == 'jar'| Fernflower
    
    Fernflower --> OutputJAR
    OutputJAR --> Unzip
    Unzip --> Sources
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:133-255]()

---

## Comparison Mode (Both Engines)

### Parallel Execution

When `ENGINE == "both"` [lines 294-323](), the script executes both decompilers sequentially with output isolation:

1. **JADX pass** [line 296](): Output to `$out_dir/jadx/`
2. **Fernflower pass** [line 299](): Output to `$out_dir/fernflower/`

### Output Structure in Comparison Mode

```
<output>/
├── jadx/
│   ├── sources/
│   │   └── [package hierarchy]
│   └── resources/
│       └── [decoded XML, drawables]
└── fernflower/
    └── sources/
        └── [package hierarchy]
```

### Statistical Comparison

At [lines 305-322](), the script computes and displays comparison metrics:

| Metric | Collection Method | Purpose |
|--------|-------------------|---------|
| Java file count (jadx) | `find jadx/sources -name "*.java" \| wc -l` | Measure decompilation coverage |
| Java file count (Fernflower) | `find fernflower/sources -name "*.java" \| wc -l` | Compare completeness |
| JADX warnings/errors | `grep -rl 'JADX WARNING\|JADX WARN\|JADX ERROR\|Code decompiled incorrectly'` | Identify problematic classes |

### Comparison Output Example

The script prints [lines 313-322]():

```
=== Comparison ===
jadx:        1234 Java files
Fernflower:  1230 Java files
jadx files with warnings/errors: 45

Tip: compare specific classes between jadx/ and fernflower/ to pick the better output.
```

### Comparison Workflow Diagram

```mermaid
graph TB
    BothMode["ENGINE == 'both'"]
    
    Pass1["Pass 1: run_jadx()<br/>out_dir/jadx/"]
    Pass2["Pass 2: run_fernflower()<br/>out_dir/fernflower/"]
    
    Count1["Count jadx/*.java files<br/>Lines 306-309"]
    Count2["Count fernflower/*.java files<br/>Lines 310-312"]
    
    Warnings["Count JADX warnings<br/>grep -rl 'JADX WARNING'<br/>Lines 317-319"]
    
    Display["Display Comparison Table<br/>Lines 313-322"]
    
    BothMode --> Pass1
    Pass1 --> Pass2
    Pass2 --> Count1
    Count1 --> Count2
    Count2 --> Warnings
    Warnings --> Display
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:294-323]()

---

## Output Structure

### Directory Layout

The `print_structure()` helper at [lines 258-266]() displays top-level package directories:

```bash
find "$src_dir" -mindepth 1 -maxdepth 3 -type d | head -20 | sed "s|$src_dir/||"
```

This shows up to 20 directories, 1-3 levels deep, sorted alphabetically.

### Single Engine Mode

For `ENGINE == "jadx"` or `ENGINE == "fernflower"`:

```
<output>/
├── sources/
│   ├── com/
│   │   └── example/
│   │       └── app/
│   ├── androidx/
│   ├── retrofit2/
│   └── okhttp3/
└── resources/         (jadx only)
    ├── AndroidManifest.xml
    ├── res/
    │   ├── layout/
    │   ├── values/
    │   └── drawable/
    └── assets/
```

### XAPK Multi-APK Mode

For XAPK bundles [lines 335-370]():

```
<output>/
├── xapk-manifest.json     (copied from XAPK)
├── base/                  (base APK)
│   └── sources/
├── config.arm64_v8a/      (split APK)
│   └── sources/
└── config.en/             (split APK)
    └── sources/
```

Each subdirectory is named after the APK's basename (without `.apk` extension).

### Deobfuscation Artifacts

When `--deobf` flag is used with jadx [line 174](), an additional file is created:

- `deobf-mapping.txt`: Maps obfuscated names (e.g., `a.b.c.d`) to readable names (e.g., `com.example.app.MainActivity`)

### Output Directory Determination

At [lines 92-94](), the output directory defaults to:

```bash
if [[ -z "$OUTPUT_DIR" ]]; then
  OUTPUT_DIR="${BASENAME}-decompiled"
fi
```

Where `BASENAME` is the input filename without extension.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:89-376]()

---

## Error Handling and Exit Codes

### Error Categories

The script implements explicit error handling at multiple stages:

| Error Condition | Check Location | Exit Code | Message |
|-----------------|---------------|-----------|---------|
| No input file | [Lines 61-64]() | Usage exit | "Error: No input file specified." |
| File not found | [Lines 66-69]() | 1 | "Error: File not found: $INPUT_FILE" |
| Unsupported extension | [Lines 75-78]() | 1 | "Error: Unsupported file type" |
| Unknown engine | [Lines 83-86]() | 1 | "Error: Unknown engine '$ENGINE'" |
| XAPK contains no APKs | [Lines 119-123]() | 1 | "Error: No APK files found inside XAPK" |
| jadx not found | [Lines 167-170]() | 1 (return) | "Error: jadx is not installed" |
| Fernflower JAR not found | [Lines 196-200]() | 1 (return) | "Error: Fernflower/Vineflower JAR not found" |
| dex2jar not found (APK→Fernflower) | [Lines 207-211]() | 1 (return) | "Error: dex2jar is required" |
| dex2jar conversion failed | [Lines 217-219]() | 1 (return) | "Error: dex2jar conversion failed" |

### Error Propagation

Functions use `return 1` to signal errors to the caller, which then propagates up the call stack. The `set -euo pipefail` directive at [line 3]() ensures:

- `-e`: Exit immediately if any command fails
- `-u`: Exit if undefined variable is used
- `-o pipefail`: Pipeline fails if any command in it fails

### Graceful Degradation

Some errors are non-fatal:
- **dex2jar warnings** [line 215](): `2>&1 || true` prevents warnings from halting execution
- **Missing OBB files** [line 348](): `2>/dev/null` suppresses find errors if no OBBs exist

### Error Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> ValidateInput
    
    ValidateInput --> FileCheck: Input file specified?
    FileCheck --> ExtCheck: File exists?
    ExtCheck --> EngineCheck: Valid extension?
    EngineCheck --> ProcessFile: Valid engine?
    
    FileCheck --> ErrorNoFile: No
    ExtCheck --> ErrorNotFound: No
    EngineCheck --> ErrorExtension: No
    ProcessFile --> ErrorEngine: No
    
    ProcessFile --> XAPKCheck: Yes
    XAPKCheck --> ExtractXAPK: ext == xapk
    XAPKCheck --> DecompileSingle: ext != xapk
    
    ExtractXAPK --> APKCheck: APKs found?
    APKCheck --> ErrorNoAPKs: No
    APKCheck --> DecompileMulti: Yes
    
    DecompileSingle --> EngineSwitch
    DecompileMulti --> EngineSwitch
    
    EngineSwitch --> CheckJadx: engine == jadx
    EngineSwitch --> CheckFern: engine == fernflower
    EngineSwitch --> CheckBoth: engine == both
    
    CheckJadx --> ErrorJadxMissing: jadx not in PATH
    CheckFern --> ErrorFernMissing: Fernflower JAR not found
    CheckFern --> ErrorDex2jarMissing: dex2jar required but missing
    
    CheckJadx --> Success: OK
    CheckFern --> Success: OK
    CheckBoth --> Success: OK
    
    ErrorNoFile --> [*]
    ErrorNotFound --> [*]
    ErrorExtension --> [*]
    ErrorEngine --> [*]
    ErrorNoAPKs --> [*]
    ErrorJadxMissing --> [*]
    ErrorFernMissing --> [*]
    ErrorDex2jarMissing --> [*]
    Success --> [*]
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Code Entity Reference

This section maps natural language concepts to specific code constructs in `decompile.sh`.

### Functions

| Function Name | Lines | Purpose |
|---------------|-------|---------|
| `usage()` | [5-39]() | Display help text and exit |
| `find_fernflower_jar()` | [133-150]() | Locate Fernflower/Vineflower JAR file |
| `find_dex2jar()` | [152-161]() | Locate dex2jar executable |
| `run_jadx()` | [163-188]() | Execute jadx decompiler |
| `run_fernflower()` | [190-255]() | Execute Fernflower with dex2jar if needed |
| `print_structure()` | [258-266]() | Display top-level package hierarchy |
| `decompile_single()` | [269-328]() | Decompile one file with selected engine |

### Key Variables

| Variable | Scope | Lines | Purpose |
|----------|-------|-------|---------|
| `OUTPUT_DIR` | Global | [42]() | Output directory path |
| `DEOBF` | Global | [43]() | Deobfuscation flag |
| `NO_RES` | Global | [44]() | Skip resources flag |
| `ENGINE` | Global | [45]() | Selected decompiler engine |
| `INPUT_FILE` | Global | [46]() | Input file path (relative) |
| `BASENAME` | Global | [89]() | Filename without extension |
| `INPUT_FILE_ABS` | Global | [90]() | Absolute input file path |
| `ext_lower` | Global | [72]() | Normalized file extension |
| `XAPK_EXTRACTED_DIR` | Global | [99]() | Temporary XAPK extraction directory |
| `XAPK_APK_FILES` | Global array | [100]() | List of APK paths in XAPK |

### External Commands

| Command | Check Function | Usage Lines | Purpose |
|---------|---------------|-------------|---------|
| `jadx` | [Lines 167-170]() | [180]() | Primary decompiler |
| `unzip` | N/A | [105, 243]() | Extract ZIP archives |
| `java` | N/A | [236]() | Run Fernflower JAR |
| `d2j-dex2jar` | `find_dex2jar()` | [215]() | Convert DEX to JAR |
| `find` | N/A | [115, 185, 247, 264]() | Locate files |
| `grep` | N/A | [318]() | Search for patterns |

### File Paths

| Path Pattern | Purpose |
|--------------|---------|
| `<output>/sources/` | Decompiled Java source files |
| `<output>/resources/` | Decoded Android resources (jadx only) |
| `<output>/jadx/` | JADX output in comparison mode |
| `<output>/fernflower/` | Fernflower output in comparison mode |
| `<output>/xapk-manifest.json` | Copied XAPK metadata |
| `<output>/<apk-name>/` | Per-APK subdirectory for XAPK bundles |
| `$out_dir/deobf-mapping.txt` | Obfuscation mapping (jadx --deobf) |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376](), [README.md:84-98]()

---

# Page: find-api-calls.sh: API Pattern Detection

# find-api-calls.sh: API Pattern Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh)

</details>



This page documents the `find-api-calls.sh` script, which implements Phase 5 of the reverse engineering workflow: automated API endpoint discovery. The script uses grep-based pattern matching to search decompiled Java and Kotlin source code for HTTP API calls, endpoints, authentication tokens, and base URLs across multiple Android networking libraries.

For manual call flow tracing techniques, see [4.4](#4.4). For the broader context of Phase 5 in the workflow, see [4.5](#4.5). For general API extraction patterns and documentation templates, see [7.1](#7.1).

---

## Purpose and Scope

The `find-api-calls.sh` script automates the discovery of HTTP API interactions in decompiled Android applications. It targets five major API patterns:

1. **Retrofit** - Annotation-based API interface declarations
2. **OkHttp** - Low-level HTTP client usage
3. **Volley** - Google's HTTP library for Android
4. **Hardcoded URLs** - String literals containing endpoints
5. **Authentication** - API keys, tokens, and authorization headers

The script executes recursive grep searches across the decompiled source directory, producing file path, line number, and match context for each result. It operates independently of the decompilation engine used in Phase 2.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-26]()

---

## Command-Line Interface

### Basic Syntax

```bash
find-api-calls.sh <source-dir> [OPTIONS]
```

### Arguments and Options

| Argument/Option | Type | Description |
|----------------|------|-------------|
| `<source-dir>` | Required | Path to decompiled sources directory (e.g., `output/sources/`) |
| `--retrofit` | Flag | Search only Retrofit annotations |
| `--okhttp` | Flag | Search only OkHttp patterns |
| `--volley` | Flag | Search only Volley patterns |
| `--urls` | Flag | Search only hardcoded URLs |
| `--auth` | Flag | Search only authentication patterns |
| `--all` | Flag | Search all patterns (default behavior) |
| `-h, --help` | Flag | Display usage information |

Multiple specific flags (e.g., `--retrofit --okhttp`) will search only those categories. If no flags are specified, `--all` is implied.

**Exit Codes**:
- `0` - Search completed successfully
- `1` - Source directory not found or invalid arguments

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:5-27](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:37-59]()

---

## Script Architecture

```mermaid
flowchart TD
    Start["Script Invocation<br/>find-api-calls.sh"] --> ParseArgs["Argument Parser<br/>lines 37-49"]
    ParseArgs --> ValidateDir["Directory Validation<br/>lines 51-59"]
    
    ValidateDir -->|"Invalid"| ErrorExit["Error Exit<br/>exit code 1"]
    ValidateDir -->|"Valid"| SetMode["Determine Search Mode<br/>lines 29-35"]
    
    SetMode --> CheckAll{"SEARCH_ALL?<br/>line 36"}
    CheckAll -->|"true"| AllPatterns["Execute All<br/>Pattern Categories"]
    CheckAll -->|"false"| SpecificPatterns["Execute Selected<br/>Categories Only"]
    
    AllPatterns --> Retrofit["Retrofit Section<br/>lines 76-83"]
    AllPatterns --> OkHttp["OkHttp Section<br/>lines 86-91"]
    AllPatterns --> Volley["Volley Section<br/>lines 94-97"]
    AllPatterns --> URLs["URLs Section<br/>lines 100-107"]
    AllPatterns --> Auth["Auth Section<br/>lines 110-115"]
    
    SpecificPatterns --> CheckRetrofit{"SEARCH_RETROFIT?"}
    CheckRetrofit -->|"true"| Retrofit
    SpecificPatterns --> CheckOkHttp{"SEARCH_OKHTTP?"}
    CheckOkHttp -->|"true"| OkHttp
    SpecificPatterns --> CheckVolley{"SEARCH_VOLLEY?"}
    CheckVolley -->|"true"| Volley
    SpecificPatterns --> CheckURLs{"SEARCH_URLS?"}
    CheckURLs -->|"true"| URLs
    SpecificPatterns --> CheckAuth{"SEARCH_AUTH?"}
    CheckAuth -->|"true"| Auth
    
    Retrofit --> RunGrep["run_grep function<br/>lines 69-73"]
    OkHttp --> RunGrep
    Volley --> RunGrep
    URLs --> RunGrep
    Auth --> RunGrep
    
    RunGrep --> FormatOutput["Section Headers<br/>section function lines 63-67"]
    FormatOutput --> StdOut["stdout:<br/>file:line:match"]
    
    StdOut --> Complete["Search Complete<br/>line 118"]
    Complete --> Success["Exit 0"]
    ErrorExit --> End["End"]
    Success --> End
    
    style Start fill:#e1f5ff
    style ErrorExit fill:#ffe1e1
    style Success fill:#e1ffe1
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:37-119]()

---

## Pattern Categories and Grep Commands

### Retrofit Pattern Detection

Retrofit uses Java annotations to declare API endpoints. The script searches for HTTP method annotations and parameter annotations.

```mermaid
graph TB
    subgraph RetrofitSearch["Retrofit Search Strategy"]
        HTTPMethods["HTTP Method Annotations<br/>@GET, @POST, @PUT, @DELETE<br/>@PATCH, @HEAD, @OPTIONS, @HTTP"]
        Parameters["Parameter Annotations<br/>@Query, @QueryMap, @Path, @Body<br/>@Field, @FieldMap, @Part, @PartMap"]
        Headers["Header Declarations<br/>@Headers, @Header"]
        BaseURL["Base URL Configuration<br/>baseUrl, base_url patterns"]
    end
    
    RetrofitSearch --> GrepCommand1["grep -rn -E<br/>'@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS|HTTP)\\s*\\('"]
    RetrofitSearch --> GrepCommand2["grep -rn -E<br/>'@(Headers|Header|Query|QueryMap|Path|Body|...)\\s*\\('"]
    RetrofitSearch --> GrepCommand3["grep -rn -E<br/>'(baseUrl|base_url)\\s*\\('"]
    
    GrepCommand1 --> Output["file:line:match output"]
    GrepCommand2 --> Output
    GrepCommand3 --> Output
    
    style RetrofitSearch fill:#f0f0f0
```

**Typical Detection Example**:
```java
@GET("users/{id}")                    // Detected by HTTP method pattern
Call<User> getUser(@Path("id") String userId);  // @Path detected
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:76-83](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:5-38]()

---

### OkHttp Pattern Detection

OkHttp usage involves imperative request building and URL construction. The script searches for class usage patterns and method calls.

| Pattern Type | Grep Expression | Detects |
|--------------|----------------|---------|
| Request Building | `Request\.Builder\|HttpUrl\|\.newCall\|\.enqueue` | Request construction |
| Interceptors | `addInterceptor\|addNetworkInterceptor` | Auth and logging interceptors |
| URL Construction | `\.url\s*\(\|\.addQueryParameter\|\.addPathSegment` | Dynamic URL building |
| HTTP Methods | `\.scheme\s*\(\|\.host\s*\(` | Base URL components |

**Typical Detection Example**:
```java
Request request = new Request.Builder()    // Detected by Request.Builder
    .url("https://api.example.com/data")   // Detected by .url(
    .addHeader("Authorization", token)      // Context from Request.Builder
    .build();
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:86-91](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:40-56]()

---

### Volley Pattern Detection

Volley uses request classes with URL as constructor argument. The script searches for request class instantiation and queue management.

**Search Pattern**:
```bash
grep -rn -E '(StringRequest|JsonObjectRequest|JsonArrayRequest|ImageRequest|RequestQueue|Volley\.newRequestQueue)'
```

**Typical Detection Example**:
```java
StringRequest request = new StringRequest(     // Detected
    Request.Method.POST,
    "https://api.example.com/login",          // URL in constructor
    response -> { /* success */ },
    error -> { /* error */ }
);
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:94-97](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:58-64]()

---

### Hardcoded URL Detection

The script searches for string literals containing HTTP/HTTPS URLs, legacy `HttpURLConnection` usage, and WebView URL loading.

```mermaid
graph LR
    URLSearch["URL Detection"] --> HTTPLiterals["String Literals<br/>grep '\"https?://[^\"]+\"'"]
    URLSearch --> URLConnection["HttpURLConnection<br/>HttpsURLConnection"]
    URLSearch --> WebView["WebView API calls<br/>loadUrl, evaluateJavascript"]
    
    HTTPLiterals --> Results["Hardcoded endpoints<br/>Base URLs<br/>API endpoints"]
    URLConnection --> Results
    WebView --> Results
    
    Results --> SecurityNote["Security Analysis:<br/>Hardcoded secrets<br/>Unencrypted endpoints"]
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:100-107](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:66-78]()

---

### Authentication Pattern Detection

The script searches for authentication-related identifiers and base URL constants using case-insensitive matching.

**Authentication Patterns** (case-insensitive):
- `api_key`, `apikey`, `api-key`
- `auth_token`, `authtoken`, `authorization`
- `bearer`, `access_token`, `client_secret`
- `x-api-key`

**Configuration Constants** (case-insensitive):
- `BASE_URL`, `API_URL`, `SERVER_URL`
- `ENDPOINT`, `API_BASE`, `HOST_NAME`

These patterns often reveal hardcoded credentials or configuration entry points that lead to dynamic token generation code.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:110-115](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:80-91]()

---

## Implementation Details

### Core Grep Execution

The `run_grep` function wraps the grep command with standard options and error suppression:

```bash
GREP_OPTS="-rn --include=*.java --include=*.kt"

run_grep() {
  local pattern="$1"
  grep $GREP_OPTS -E "$pattern" "$SOURCE_DIR" 2>/dev/null || true
}
```

**Options Explained**:
- `-r` - Recursive directory traversal
- `-n` - Include line numbers in output
- `--include=*.java` - Search only Java source files
- `--include=*.kt` - Search only Kotlin source files
- `-E` - Extended regex (enables `|`, `+`, `?` operators)
- `2>/dev/null` - Suppress "permission denied" and other errors
- `|| true` - Prevent script exit if grep finds no matches (exit code 1)

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:61-73]()

---

### Section Output Formatting

The `section` function provides visual separation between pattern categories:

```bash
section() {
  echo
  echo "==== $1 ===="
  echo
}
```

Output structure:
```
==== Retrofit Annotations ====

com/example/app/api/ApiService.java:15:    @GET("users/{id}")
com/example/app/api/ApiService.java:20:    @POST("auth/login")

==== OkHttp Request Building ====

com/example/app/network/HttpClient.java:45:        Request request = new Request.Builder()
```

This format enables easy parsing by external tools and provides human-readable navigation context.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:63-67]()

---

## Output Format and Post-Processing

### Standard Output Structure

The script outputs results in the format: `<filepath>:<line>:<match>`

**Example Output**:
```
==== Retrofit Annotations ====

com/example/app/api/UserService.java:23:    @GET("users/{id}")
com/example/app/api/UserService.java:27:    @POST("users")
com/example/app/api/AuthService.java:12:    @POST("auth/login")

==== Hardcoded URLs (http:// and https://) ====

com/example/app/Constants.java:8:    public static final String BASE_URL = "https://api.example.com/v1";
com/example/app/network/RetrofitClient.java:15:        .baseUrl("https://api.example.com/v1/")
```

### Integration with File Navigation

The `file:line:match` format is compatible with most IDEs and text editors:

- **VSCode**: Click to open file at line
- **IntelliJ IDEA**: Ctrl+Click to navigate
- **Vim**: `:cfile` to load into quickfix list
- **Emacs**: `M-x grep-mode` for navigation

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:24]()

---

## Usage Examples

### Example 1: Full API Audit

```bash
# Search all patterns in jadx-decompiled sources
./scripts/find-api-calls.sh output/sources/ > api-audit.txt
```

### Example 2: Retrofit-Only Search

```bash
# Focus on Retrofit interface definitions
./scripts/find-api-calls.sh output/jadx/sources/ --retrofit
```

**Expected Output**:
```
==== Retrofit Annotations ====

retrofit2/http/GET.java:8:@Target({ElementType.METHOD})
com/example/api/ApiService.java:15:    @GET("users")
com/example/api/ApiService.java:19:    @POST("auth/login")

==== Retrofit Headers & Parameters ====

com/example/api/ApiService.java:15:    Call<List<User>> getUsers(@Query("page") int page);
com/example/api/ApiService.java:19:    Call<LoginResponse> login(@Body LoginRequest request);

==== Retrofit Base URL ====

com/example/network/ApiClient.java:23:        .baseUrl("https://api.example.com/")
```

### Example 3: Security Audit for Hardcoded Credentials

```bash
# Find API keys and tokens
./scripts/find-api-calls.sh output/sources/ --auth --urls | grep -i 'api.key\|secret\|token'
```

### Example 4: Compare Decompilers

```bash
# Run on both jadx and fernflower outputs
./scripts/find-api-calls.sh output/jadx/sources/ --retrofit > jadx-apis.txt
./scripts/find-api-calls.sh output/fernflower/sources/ --retrofit > fern-apis.txt
diff jadx-apis.txt fern-apis.txt
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:5-26]()

---

## Pattern Match Mapping

```mermaid
graph TB
    subgraph SourceCode["Decompiled Source Code"]
        RetrofitInterface["Retrofit Interface<br/>@GET, @POST annotations"]
        OkHttpCode["OkHttp Client Code<br/>Request.Builder usage"]
        VolleyCode["Volley Requests<br/>StringRequest instantiation"]
        URLConstants["String Constants<br/>BASE_URL declarations"]
        AuthCode["Auth Headers<br/>Authorization, Bearer"]
    end
    
    subgraph GrepPatterns["Grep Pattern Matching"]
        Pattern1["@(GET|POST|PUT|DELETE|PATCH)"]
        Pattern2["Request\\.Builder|HttpUrl"]
        Pattern3["StringRequest|JsonObjectRequest"]
        Pattern4["'\"https?://[^\"]+\"'"]
        Pattern5["authorization|bearer|api_key"]
    end
    
    subgraph Output["Structured Output"]
        RetrofitResults["Retrofit Results:<br/>file:line:@GET(...)"]
        OkHttpResults["OkHttp Results:<br/>file:line:Request.Builder()"]
        VolleyResults["Volley Results:<br/>file:line:new StringRequest(...)"]
        URLResults["URL Results:<br/>file:line:\"https://...\""]
        AuthResults["Auth Results:<br/>file:line:Authorization header"]
    end
    
    RetrofitInterface --> Pattern1
    OkHttpCode --> Pattern2
    VolleyCode --> Pattern3
    URLConstants --> Pattern4
    AuthCode --> Pattern5
    
    Pattern1 --> RetrofitResults
    Pattern2 --> OkHttpResults
    Pattern3 --> VolleyResults
    Pattern4 --> URLResults
    Pattern5 --> AuthResults
    
    RetrofitResults --> Documentation["API Documentation<br/>Template Application"]
    OkHttpResults --> Documentation
    VolleyResults --> Documentation
    URLResults --> Documentation
    AuthResults --> Documentation
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:76-115](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

## Workflow Integration

### Phase 5 Execution Context

The script executes in Phase 5 of the SKILL.md workflow after decompilation (Phase 2) and structure analysis (Phase 3) complete. It operates independently of call flow tracing (Phase 4) but complements it by providing API endpoint inventory.

**Typical Workflow Sequence**:
1. Phase 2 produces `output/sources/` directory
2. Phase 3 identifies package structure
3. **Phase 5**: `find-api-calls.sh output/sources/` executes
4. Results guide manual analysis in Phase 4

### Cross-Reference with Call Flow Analysis

The script's output identifies API call sites that can serve as entry points for call flow tracing:

```bash
# Find Retrofit interfaces
./scripts/find-api-calls.sh output/sources/ --retrofit > retrofit-endpoints.txt

# Use results to guide manual tracing
# Example: com/example/api/UserService.java:23: @GET("users/{id}")
# Trace from UI components → ViewModel → Repository → UserService.getUser()
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-119]()

---

## Limitations and Considerations

### False Positives

1. **Library Code**: The script may match framework or library code included in the decompilation:
   ```
   okhttp3/Request.java:125:    public Builder() {
   retrofit2/http/GET.java:8:@Target({ElementType.METHOD})
   ```
   **Mitigation**: Filter results by package prefix (e.g., exclude `retrofit2/`, `okhttp3/`)

2. **Comments and Strings**: Pattern matches in comments or non-code strings
   **Mitigation**: Manual verification of results required

### False Negatives

1. **Obfuscation**: ProGuard/R8 may rename classes and methods:
   ```java
   // Original: @GET("users/{id}")
   // Obfuscated: @a("users/{id}")  // Annotation name changed
   ```
   The script searches for standard annotation names and may miss obfuscated variants.

2. **Runtime URL Construction**: Dynamically built URLs from fragments:
   ```java
   String url = baseUrl + "/api/" + version + "/" + endpoint;
   ```
   Only the `baseUrl` constant may be detected.

3. **Reflection-Based Frameworks**: Some frameworks use reflection or code generation that doesn't appear in source

### Performance Characteristics

- **Speed**: Grep is highly optimized; searches complete in seconds even on large codebases
- **Memory**: Minimal memory footprint (grep processes files line-by-line)
- **Scale**: Tested on apps with 100,000+ Java files without issues

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-120]()

---

## Pattern Extension

### Adding Custom Patterns

To extend the script with additional patterns, modify the appropriate section:

```bash
# Add GraphQL detection in a new section
if [[ "$SEARCH_ALL" == true || "$SEARCH_GRAPHQL" == true ]]; then
  section "GraphQL Queries"
  run_grep '(@Query\s+|\bGraphQL\b|ApolloClient|\.query\()'
fi
```

### Common Extensions

| Library | Pattern Addition | Grep Expression |
|---------|-----------------|-----------------|
| Apollo GraphQL | GraphQL client usage | `ApolloClient\|@Query\|\.query\(` |
| gRPC | Protocol buffer calls | `@Stub\|GrpcClient\|\.newBlockingStub` |
| WebSocket | Socket connections | `WebSocket\|\.connect\(\|OkHttpWebSocketListener` |
| Firebase | Firebase API calls | `FirebaseDatabase\|FirebaseAuth\|\.getReference\(` |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:69-115]()

---

## Error Handling

### Directory Validation

The script validates the source directory before executing searches:

```bash
if [[ ! -d "$SOURCE_DIR" ]]; then
  echo "Error: Directory not found: $SOURCE_DIR" >&2
  exit 1
fi
```

**Error Message Example**:
```
Error: Directory not found: output/sources/
```

### Grep Error Suppression

The `run_grep` function suppresses grep errors to prevent spurious failures:

```bash
grep $GREP_OPTS -E "$pattern" "$SOURCE_DIR" 2>/dev/null || true
```

**Suppressed Conditions**:
- No matches found (exit code 1)
- Permission denied on files
- Binary file matches (grep skips automatically with `--include`)

This ensures the script continues searching all patterns even if one category produces no results.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:51-73]()

---

## Summary

The `find-api-calls.sh` script provides automated API endpoint discovery through grep-based pattern matching across five major Android networking libraries. It produces file:line:match output compatible with standard development tools and supports both comprehensive searches and targeted pattern matching. The script integrates into Phase 5 of the reverse engineering workflow, providing an API inventory that guides subsequent manual analysis in Phase 4 call flow tracing.

**Key Capabilities**:
- Multi-library support (Retrofit, OkHttp, Volley, legacy HTTP)
- Authentication pattern detection
- Flexible search modes (all or specific patterns)
- IDE-compatible output format
- Zero external dependencies beyond grep

**Primary Use Cases**:
1. Initial API surface mapping after decompilation
2. Security audits for hardcoded credentials
3. Comparison of decompiler output quality
4. Entry point identification for call flow tracing

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh:1-119](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

# Page: Tool Dependencies

# Tool Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md)

</details>



## Purpose and Scope

This page documents all external tools required by the android-reverse-engineering-skill system, their purposes, interdependencies, and how the system verifies and installs them. It covers the two-tier dependency model (required vs. optional), the automated installation strategy, and the relationships between tools.

For detailed installation instructions and troubleshooting, see [Setup and Installation Guide](#6.1). For tool-specific usage documentation, see [jadx Decompiler Reference](#6.2), [Fernflower/Vineflower Reference](#6.3), and [dex2jar and Other Tools](#6.4).

---

## Dependency Categories

The system categorizes dependencies into two tiers:

| Category | Tools | Behavior if Missing |
|----------|-------|---------------------|
| **Required** | Java JDK 17+, jadx | Workflow blocks until installed |
| **Optional** | Vineflower/Fernflower, dex2jar, apktool, adb | User prompted for installation; can proceed without |

**Sources:** [README.md:13-22](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222]()

---

## Tool Purpose and Integration Points

### Dependency Graph with Script Integration

```mermaid
graph TB
    subgraph "External Tools"
        Java["java<br/>(JDK 17+)"]
        JADX["jadx"]
        Vineflower["vineflower / fernflower"]
        Dex2Jar["dex2jar<br/>(d2j-dex2jar)"]
        Apktool["apktool"]
        ADB["adb"]
    end
    
    subgraph "Verification Scripts"
        CheckDeps["check-deps.sh"]
        InstallDep["install-dep.sh"]
    end
    
    subgraph "Execution Scripts"
        DecompileSh["decompile.sh"]
        FindAPI["find-api-calls.sh"]
    end
    
    subgraph "Environment Configuration"
        PATH_Var["$PATH"]
        FernflowerPath["$FERNFLOWER_JAR_PATH"]
        JavaOpts["$JAVA_OPTS"]
    end
    
    CheckDeps -->|"verifies presence"| Java
    CheckDeps -->|"checks command: jadx"| JADX
    CheckDeps -->|"checks jar or command"| Vineflower
    CheckDeps -->|"checks command: d2j-dex2jar"| Dex2Jar
    CheckDeps -->|"checks command: apktool"| Apktool
    CheckDeps -->|"checks command: adb"| ADB
    
    CheckDeps -.->|"if missing"| InstallDep
    
    InstallDep -->|"installs via brew/apt/dnf"| Java
    InstallDep -->|"downloads from GitHub"| JADX
    InstallDep -->|"downloads from GitHub"| Vineflower
    InstallDep -->|"downloads from GitHub"| Dex2Jar
    InstallDep -->|"installs via package manager"| Apktool
    InstallDep -->|"installs via package manager"| ADB
    
    DecompileSh -->|"requires runtime"| Java
    DecompileSh -->|"executes: jadx -d output input"| JADX
    DecompileSh -->|"executes: java -jar $FERNFLOWER_JAR_PATH"| Vineflower
    DecompileSh -->|"converts APK to JAR"| Dex2Jar
    
    FindAPI -->|"greps decompiled sources"| DecompileSh
    
    Java -.->|"runtime for"| JADX
    Java -.->|"runtime for"| Vineflower
    Java -.->|"runtime for"| Dex2Jar
    
    Dex2Jar -.->|"enables Fernflower on APK"| Vineflower
    
    PATH_Var -.->|"locates"| JADX
    PATH_Var -.->|"locates"| Dex2Jar
    PATH_Var -.->|"locates"| Apktool
    PATH_Var -.->|"locates"| ADB
    
    FernflowerPath -.->|"locates JAR"| Vineflower
    JavaOpts -.->|"heap size for"| JADX
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]()

---

## Tool Details Matrix

| Tool | Purpose | Required By | Installation Methods | Detection Method |
|------|---------|-------------|---------------------|------------------|
| **Java JDK 17+** | Runtime for all Java-based tools | jadx, Vineflower, dex2jar | `apt install openjdk-17-jdk`<br/>`brew install openjdk@17` | `java -version` |
| **jadx** | Primary APK/JAR/AAR decompiler;<br/>native Android format support | decompile.sh (default engine) | GitHub releases<br/>`brew install jadx`<br/>Local: `~/.local/share/jadx/` | `which jadx`<br/>`jadx --version` |
| **Vineflower** | Higher quality Java decompilation;<br/>better lambda/generics handling | decompile.sh (--engine fernflower) | GitHub releases<br/>`brew install vineflower`<br/>Local: `~/.local/share/vineflower/` | `$FERNFLOWER_JAR_PATH`<br/>`which fernflower` |
| **dex2jar** | DEX to JAR converter;<br/>enables Fernflower on APK files | decompile.sh (when using Fernflower on APK/AAR) | GitHub releases<br/>`brew install dex2jar`<br/>Local: `~/.local/share/dex2jar/` | `which d2j-dex2jar`<br/>`d2j-dex2jar --help` |
| **apktool** | Resource decoder;<br/>XML layouts, manifests | Manual analysis (not automated) | `apt install apktool`<br/>`brew install apktool` | `which apktool` |
| **adb** | Android Debug Bridge;<br/>pull APKs from devices | Manual device extraction | `apt install adb`<br/>`brew install android-platform-tools` | `which adb` |

**Sources:** [README.md:13-22](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222]()

---

## Dependency Resolution Workflow

### check-deps.sh Flow

```mermaid
flowchart TD
    Start["check-deps.sh invoked"]
    CheckJava["Check: java -version"]
    JavaOK{">= Java 17?"}
    JavaFail["Exit 1:<br/>Java 17+ required"]
    
    CheckJadx["Check: which jadx"]
    JadxOK{"jadx found?"}
    JadxFail["Exit 1:<br/>jadx required"]
    
    CheckOptional["Check optional tools"]
    CheckFern["Check: $FERNFLOWER_JAR_PATH<br/>or which fernflower"]
    FernOK{"Found?"}
    FernWarn["Warn: Optional Vineflower missing"]
    
    CheckDex["Check: which d2j-dex2jar"]
    DexOK{"Found?"}
    DexWarn["Warn: Optional dex2jar missing"]
    
    CheckApktool["Check: which apktool"]
    ApktoolOK{"Found?"}
    ApktoolWarn["Warn: Optional apktool missing"]
    
    CheckADB["Check: which adb"]
    ADBOK{"Found?"}
    ADBWarn["Warn: Optional adb missing"]
    
    AllOK["Exit 0: All checks passed"]
    
    Start --> CheckJava
    CheckJava --> JavaOK
    JavaOK -->|"No"| JavaFail
    JavaOK -->|"Yes"| CheckJadx
    
    CheckJadx --> JadxOK
    JadxOK -->|"No"| JadxFail
    JadxOK -->|"Yes"| CheckOptional
    
    CheckOptional --> CheckFern
    CheckFern --> FernOK
    FernOK -->|"No"| FernWarn
    FernOK -->|"Yes"| CheckDex
    FernWarn --> CheckDex
    
    CheckDex --> DexOK
    DexOK -->|"No"| DexWarn
    DexOK -->|"Yes"| CheckApktool
    DexWarn --> CheckApktool
    
    CheckApktool --> ApktoolOK
    ApktoolOK -->|"No"| ApktoolWarn
    ApktoolOK -->|"Yes"| CheckADB
    ApktoolWarn --> CheckADB
    
    CheckADB --> ADBOK
    ADBOK -->|"No"| ADBWarn
    ADBOK -->|"Yes"| AllOK
    ADBWarn --> AllOK
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh]()

---

## Installation Strategy

The `install-dep.sh` script implements a multi-tier installation strategy with graceful degradation:

### Installation Decision Tree

```mermaid
flowchart TD
    Start["install-dep.sh <tool>"]
    DetectOS["Detect OS:<br/>uname -s"]
    
    Darwin{"macOS?"}
    HasBrew{"Has brew?"}
    BrewInstall["brew install <tool>"]
    
    Linux{"Linux?"}
    DetectPkgMgr["Detect package manager"]
    HasApt{"Has apt?"}
    HasDnf{"Has dnf?"}
    HasPacman{"Has pacman?"}
    
    AptInstall["sudo apt install <tool>"]
    DnfInstall["sudo dnf install <tool>"]
    PacmanInstall["sudo pacman -S <tool>"]
    
    PkgMgrFail["Package manager<br/>install failed"]
    
    GitHubStrategy["GitHub Release Strategy"]
    DetectArch["Detect architecture:<br/>uname -m"]
    DownloadRelease["Download latest release<br/>to ~/.local/share/<tool>/"]
    ExtractFiles["Extract and setup"]
    AddToPATH["Add ~/.local/bin to PATH"]
    SetEnvVar["Set env vars if needed"]
    
    Success["Exit 0: Installed"]
    Failure["Exit 1: Installation failed"]
    
    Start --> DetectOS
    DetectOS --> Darwin
    DetectOS --> Linux
    
    Darwin --> HasBrew
    HasBrew -->|"Yes"| BrewInstall
    HasBrew -->|"No"| GitHubStrategy
    BrewInstall -->|"Success"| Success
    BrewInstall -->|"Fail"| GitHubStrategy
    
    Linux --> DetectPkgMgr
    DetectPkgMgr --> HasApt
    HasApt -->|"Yes"| AptInstall
    HasApt -->|"No"| HasDnf
    
    HasDnf -->|"Yes"| DnfInstall
    HasDnf -->|"No"| HasPacman
    
    HasPacman -->|"Yes"| PacmanInstall
    HasPacman -->|"No"| GitHubStrategy
    
    AptInstall -->|"Success"| Success
    AptInstall -->|"Fail"| PkgMgrFail
    DnfInstall -->|"Success"| Success
    DnfInstall -->|"Fail"| PkgMgrFail
    PacmanInstall -->|"Success"| Success
    PacmanInstall -->|"Fail"| PkgMgrFail
    
    PkgMgrFail --> GitHubStrategy
    
    GitHubStrategy --> DetectArch
    DetectArch --> DownloadRelease
    DownloadRelease --> ExtractFiles
    ExtractFiles --> AddToPATH
    AddToPATH --> SetEnvVar
    SetEnvVar --> Success
    
    DownloadRelease -.->|"Download fails"| Failure
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh]()

---

## Local Installation Paths

When package managers fail or are unavailable, tools are installed locally without requiring sudo privileges:

| Tool | Local Installation Path | PATH Entry | Environment Variable |
|------|------------------------|------------|---------------------|
| jadx | `~/.local/share/jadx/` | `~/.local/share/jadx/bin/` | None |
| Vineflower | `~/.local/share/vineflower/` | None (JAR invoked directly) | `FERNFLOWER_JAR_PATH=~/.local/share/vineflower/vineflower.jar` |
| dex2jar | `~/.local/share/dex2jar/` | `~/.local/share/dex2jar/` | None |

The script adds `~/.local/bin` to `$PATH` by appending to `~/.bashrc` or `~/.zshrc`.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh]()

---

## Tool-Specific Requirements

### jadx Requirements

- **Runtime:** Java 17+
- **Memory:** Default 2GB heap; increase with `-Xmx4g` for large APKs or via `JAVA_OPTS` environment variable
- **Command Format:** `jadx [options] <input-file> -d <output-dir>`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:46-84]()

### Vineflower/Fernflower Requirements

- **Runtime:** Java 17+
- **Input Format:** JAR or class files only (not APK/DEX)
- **APK Support:** Requires `dex2jar` for intermediate conversion
- **Command Format:** `java -jar $FERNFLOWER_JAR_PATH <input-jar> <output-dir>`
- **Timeout Control:** Use `-mpm=60` to set 60-second timeout per method

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:87-127]()

### dex2jar Requirements

- **Purpose:** Converts DEX bytecode (from APK) to JAR format
- **When Needed:** Only when using Fernflower/Vineflower on APK/AAR files
- **Command Format:** `d2j-dex2jar -f -o output.jar input.apk`
- **Not Needed For:** jadx (handles APK natively) or pure JAR files

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:130-165]()

---

## Environment Variables Reference

The system uses the following environment variables:

| Variable | Purpose | Set By | Used By | Example Value |
|----------|---------|--------|---------|---------------|
| `PATH` | Locate executable commands | install-dep.sh | check-deps.sh, decompile.sh | `$HOME/.local/share/jadx/bin:$PATH` |
| `FERNFLOWER_JAR_PATH` | Locate Vineflower/Fernflower JAR | User or install-dep.sh | check-deps.sh, decompile.sh | `$HOME/.local/share/vineflower/vineflower.jar` |
| `JAVA_OPTS` | JVM heap size and options | User | jadx (implicitly) | `-Xmx4g` |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:32-36](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:96-102]()

---

## Dependency Resolution in Workflow Context

### Integration with Phase 1

```mermaid
sequenceDiagram
    participant User
    participant SKILL_md as "SKILL.md<br/>(Phase 1)"
    participant check_deps as "check-deps.sh"
    participant install_dep as "install-dep.sh"
    participant OS as "Package Manager<br/>or GitHub"
    
    User->>SKILL_md: "/decompile app.apk"
    SKILL_md->>check_deps: Execute dependency check
    
    check_deps->>check_deps: Verify java -version
    alt Java < 17
        check_deps-->>SKILL_md: Exit 1: Java 17+ required
        SKILL_md->>install_dep: install-dep.sh java
        install_dep->>OS: Download/install OpenJDK
        OS-->>install_dep: Java installed
        install_dep-->>SKILL_md: Success
        SKILL_md->>check_deps: Re-verify
    end
    
    check_deps->>check_deps: Check which jadx
    alt jadx not found
        check_deps-->>SKILL_md: Exit 1: jadx required
        SKILL_md->>install_dep: install-dep.sh jadx
        install_dep->>OS: brew install jadx or<br/>download from GitHub
        OS-->>install_dep: jadx installed
        install_dep-->>SKILL_md: Success
        SKILL_md->>check_deps: Re-verify
    end
    
    check_deps->>check_deps: Check optional tools
    check_deps-->>SKILL_md: Exit 0: Dependencies OK
    
    SKILL_md->>User: Proceed to Phase 2: Decompilation
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh]()

---

## Tool Selection in decompile.sh

The `decompile.sh` script selects and invokes tools based on input file type and user options:

### Engine Selection Logic

```mermaid
flowchart TD
    Start["decompile.sh invoked"]
    ParseArgs["Parse arguments:<br/>--engine, --deobf, etc."]
    
    DetectInput["Detect input file type"]
    IsXAPK{"XAPK file?"}
    ExtractXAPK["Extract to temp dir<br/>Process each APK"]
    
    IsAPK{"APK/AAR file?"}
    IsJAR{"JAR file?"}
    
    CheckEngine{"--engine flag"}
    EngineJadx["Engine: jadx"]
    EngineFern["Engine: fernflower"]
    EngineBoth["Engine: both"]
    
    JadxDirect["Execute:<br/>jadx -d output input"]
    
    NeedConvert["Requires DEX→JAR conversion"]
    CheckDex2jar{"dex2jar available?"}
    Dex2jarFail["Error: dex2jar required"]
    ConvertDEX["Execute:<br/>d2j-dex2jar -o temp.jar input"]
    
    FernflowerExec["Execute:<br/>java -jar $FERNFLOWER_JAR_PATH<br/>input output"]
    
    BothEngines["Run jadx AND<br/>fernflower in parallel"]
    
    Success["Decompilation complete"]
    
    Start --> ParseArgs
    ParseArgs --> DetectInput
    DetectInput --> IsXAPK
    IsXAPK -->|"Yes"| ExtractXAPK
    ExtractXAPK --> IsAPK
    IsXAPK -->|"No"| IsAPK
    
    IsAPK -->|"Yes"| CheckEngine
    IsAPK -->|"No"| IsJAR
    IsJAR -->|"Yes"| CheckEngine
    
    CheckEngine -->|"jadx (default)"| EngineJadx
    CheckEngine -->|"fernflower"| EngineFern
    CheckEngine -->|"both"| EngineBoth
    
    EngineJadx --> JadxDirect
    JadxDirect --> Success
    
    EngineFern --> IsAPK
    IsAPK -->|"APK/AAR"| NeedConvert
    IsJAR -->|"JAR"| FernflowerExec
    
    NeedConvert --> CheckDex2jar
    CheckDex2jar -->|"No"| Dex2jarFail
    CheckDex2jar -->|"Yes"| ConvertDEX
    ConvertDEX --> FernflowerExec
    FernflowerExec --> Success
    
    EngineBoth --> BothEngines
    BothEngines --> Success
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]()

---

## Troubleshooting Common Issues

| Issue | Root Cause | Solution | Related Tool |
|-------|------------|----------|--------------|
| `jadx: command not found` | jadx binary not in `$PATH` | Add jadx `bin/` to `$PATH` in shell profile | jadx |
| `Error: Could not find or load main class` | Java not installed or wrong version | Install Java 17+ via package manager | Java |
| `OutOfMemoryError` | Default 2GB heap too small | Use `jadx -Xmx4g` or set `JAVA_OPTS="-Xmx4g"` | jadx |
| `FERNFLOWER_JAR_PATH not set` | Environment variable missing | Export in shell profile: `export FERNFLOWER_JAR_PATH=~/vineflower/vineflower.jar` | Vineflower |
| `d2j-dex2jar: command not found` | dex2jar not installed | Run `install-dep.sh dex2jar` | dex2jar |
| `ZipException` during dex2jar | Non-standard APK structure | Use jadx instead (handles non-standard APKs) | dex2jar |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:212-222]()

---

## Related Documentation

- For step-by-step installation instructions, see [Setup and Installation Guide](#6.1)
- For jadx command-line options and workflows, see [jadx Decompiler Reference](#6.2)
- For Fernflower/Vineflower usage and APK workflow, see [Fernflower/Vineflower Reference](#6.3)
- For dex2jar, apktool, and adb details, see [dex2jar and Other Tools](#6.4)
- For how dependency checking integrates into the workflow, see [Phase 1: Dependency Verification](#4.1)
- For how tools are invoked during decompilation, see [Phase 2: Decompilation](#4.2)

---

# Page: Setup and Installation Guide

# Setup and Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md)

</details>



This document provides complete setup and installation instructions for the android-reverse-engineering-skill plugin and all its dependencies. It covers both automated installation using the provided scripts and manual installation methods for all supported platforms.

For information about using the tools after installation, see [jadx Decompiler Reference](#6.2) and [Fernflower/Vineflower Reference](#6.3). For troubleshooting decompilation issues, see [Working with Obfuscated Code](#7.3).

---

## Dependency Overview

The skill requires a two-tier dependency system: **required** dependencies that block all operations until satisfied, and **optional** dependencies that enhance capabilities but allow degraded operation if missing.

**Dependency Architecture**

```mermaid
graph TB
    subgraph Required["Required Dependencies"]
        Java["Java JDK 17+<br/>Runtime for all tools"]
        JADX["jadx<br/>Primary decompiler<br/>APK/JAR → Java"]
    end
    
    subgraph Optional["Optional Dependencies"]
        Vineflower["Vineflower<br/>Better Java quality<br/>JAR → Java"]
        Dex2Jar["dex2jar<br/>DEX → JAR converter<br/>Required for Vineflower + APK"]
        Apktool["apktool<br/>Resource decoder<br/>XML layouts, manifests"]
        ADB["adb<br/>Device communication<br/>Pull APKs from devices"]
    end
    
    subgraph Verification["Verification Scripts"]
        CheckDeps["check-deps.sh<br/>Verifies all dependencies"]
        InstallDep["install-dep.sh<br/>Installs missing tools"]
    end
    
    subgraph Operations["Skill Operations"]
        BasicDecomp["Basic Decompilation<br/>--engine jadx"]
        HighQuality["High-Quality Decompilation<br/>--engine fernflower"]
        Comparison["Comparison Mode<br/>--engine both"]
        ResourceDecode["Resource Analysis<br/>apktool decode"]
        DevicePull["Device Operations<br/>adb pull"]
    end
    
    Java -.->|"runtime"| JADX
    Java -.->|"runtime"| Vineflower
    Java -.->|"runtime"| Dex2Jar
    
    Dex2Jar -.->|"enables"| Vineflower
    
    CheckDeps -->|"if missing"| InstallDep
    
    Java --> BasicDecomp
    JADX --> BasicDecomp
    
    Java --> HighQuality
    Vineflower --> HighQuality
    Dex2Jar --> HighQuality
    
    Java --> Comparison
    JADX --> Comparison
    Vineflower --> Comparison
    Dex2Jar --> Comparison
    
    Apktool --> ResourceDecode
    ADB --> DevicePull
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222]()

---

## Installation Methods

The skill supports three installation approaches:

| Method | Use Case | Privileges Required | Automation |
|--------|----------|---------------------|------------|
| **Automated Script** | First-time setup, CI/CD | None (local install) | Full |
| **System Package Manager** | System-wide installation | sudo/admin | Partial |
| **Manual GitHub Releases** | Latest versions, offline | None | None |

### Automated Installation

The `install-dep.sh` script implements a graceful degradation strategy: system package managers are preferred, but the script falls back to local installation in `~/.local/share/` if needed.

**Installation Strategy Flow**

```mermaid
graph TB
    Start["install-dep.sh invoked"]
    
    DetectOS["Detect OS and package manager<br/>uname -s<br/>which brew/apt/dnf/pacman"]
    
    CheckJava["Check Java 17+<br/>java -version"]
    JavaMissing{"Java<br/>missing?"}
    InstallJava["Install Java via package manager<br/>apt install openjdk-17-jdk<br/>brew install openjdk@17"]
    
    CheckJADX["Check jadx<br/>which jadx"]
    JADXMissing{"jadx<br/>missing?"}
    TryBrewJADX["Try: brew install jadx"]
    BrewSuccess{"Success?"}
    GitHubJADX["Fallback: Download from GitHub<br/>github.com/skylot/jadx/releases"]
    ExtractJADX["Extract to ~/.local/share/jadx<br/>Add ~/.local/bin/jadx wrapper"]
    
    CheckVine["Check Vineflower<br/>$FERNFLOWER_JAR_PATH"]
    VineMissing{"Vineflower<br/>missing?"}
    DownloadVine["Download vineflower.jar<br/>github.com/Vineflower/vineflower"]
    PlaceVine["Place in ~/.local/share/vineflower/<br/>Set FERNFLOWER_JAR_PATH"]
    
    CheckDex2Jar["Check dex2jar<br/>which d2j-dex2jar"]
    Dex2JarMissing{"dex2jar<br/>missing?"}
    DownloadDex2Jar["Download dex-tools<br/>github.com/pxb1988/dex2jar"]
    ExtractDex2Jar["Extract to ~/.local/share/dex2jar<br/>Add to PATH"]
    
    UpdateProfile["Update shell profile<br/>~/.bashrc or ~/.zshrc<br/>Add PATH and env vars"]
    
    Complete["Installation complete"]
    
    Start --> DetectOS
    DetectOS --> CheckJava
    CheckJava --> JavaMissing
    JavaMissing -->|"Yes"| InstallJava
    JavaMissing -->|"No"| CheckJADX
    InstallJava --> CheckJADX
    
    CheckJADX --> JADXMissing
    JADXMissing -->|"Yes"| TryBrewJADX
    JADXMissing -->|"No"| CheckVine
    TryBrewJADX --> BrewSuccess
    BrewSuccess -->|"Yes"| CheckVine
    BrewSuccess -->|"No"| GitHubJADX
    GitHubJADX --> ExtractJADX
    ExtractJADX --> CheckVine
    
    CheckVine --> VineMissing
    VineMissing -->|"Yes"| DownloadVine
    VineMissing -->|"No"| CheckDex2Jar
    DownloadVine --> PlaceVine
    PlaceVine --> CheckDex2Jar
    
    CheckDex2Jar --> Dex2JarMissing
    Dex2JarMissing -->|"Yes"| DownloadDex2Jar
    Dex2JarMissing -->|"No"| UpdateProfile
    DownloadDex2Jar --> ExtractDex2Jar
    ExtractDex2Jar --> UpdateProfile
    
    UpdateProfile --> Complete
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh:1-200]() (estimated), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222]()

---

## Required Dependencies

### Java JDK 17+

Java 17 or later is required as the runtime for jadx, Vineflower, and dex2jar.

**Installation by Platform:**

| Platform | Command | Package Name |
|----------|---------|--------------|
| Ubuntu/Debian | `sudo apt update && sudo apt install openjdk-17-jdk` | `openjdk-17-jdk` |
| Fedora | `sudo dnf install java-17-openjdk-devel` | `java-17-openjdk-devel` |
| Arch Linux | `sudo pacman -S jdk17-openjdk` | `jdk17-openjdk` |
| macOS | `brew install openjdk@17` | `openjdk@17` |

**macOS Post-Installation:**

After Homebrew installation, add to your shell profile (`.zshrc` or `.bash_profile`):

```bash
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"
```

**Verification:**

```bash
java -version
# Expected output: openjdk version "17.x.x" or higher
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:3-43]()

### jadx

jadx is the primary decompiler, capable of directly processing APK, JAR, AAR, DEX, and XAPK files.

**Installation Options:**

#### Option 1: GitHub Releases (Recommended)

Provides the latest stable version with all features.

1. Download from https://github.com/skylot/jadx/releases/latest
2. Select `jadx-<version>.zip` (not source archives)
3. Extract and configure:

```bash
unzip jadx-*.zip -d ~/jadx
export PATH="$HOME/jadx/bin:$PATH"
```

4. Make persistent by adding to `~/.bashrc` or `~/.zshrc`:

```bash
echo 'export PATH="$HOME/jadx/bin:$PATH"' >> ~/.bashrc
```

#### Option 2: Homebrew (macOS/Linux)

```bash
brew install jadx
```

#### Option 3: Build from Source

```bash
git clone https://github.com/skylot/jadx.git
cd jadx
./gradlew dist
export PATH="$(pwd)/build/jadx/bin:$PATH"
```

**Verification:**

```bash
jadx --version
# Expected output: jadx version information
```

**Common jadx Commands:**

| Command | Purpose |
|---------|---------|
| `jadx -d output app.apk` | Decompile to `output/` directory |
| `jadx --deobf app.apk` | Enable deobfuscation |
| `jadx --show-bad-code app.apk` | Show partially decompiled code |
| `jadx -Xmx4g app.apk` | Increase heap size to 4GB |
| `jadx-gui app.apk` | Open GUI interface |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:47-84](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:50-150]() (estimated)

---

## Optional Dependencies

### Vineflower (Fernflower)

Vineflower is the actively maintained fork of JetBrains' Fernflower decompiler. It produces higher-quality Java code than jadx, particularly for complex generics, lambdas, and modern Java constructs.

**Important Limitation:** Vineflower only processes JVM bytecode (`.class`, `.jar` files). For APK/AAR files, dex2jar conversion is required first.

**Installation Options:**

#### Option 1: Vineflower GitHub Releases (Recommended)

1. Download from https://github.com/Vineflower/vineflower/releases/latest
2. Select `vineflower-<version>.jar`
3. Configure:

```bash
mkdir -p ~/vineflower
mv vineflower-*.jar ~/vineflower/vineflower.jar
export FERNFLOWER_JAR_PATH="$HOME/vineflower/vineflower.jar"
```

4. Make persistent:

```bash
echo 'export FERNFLOWER_JAR_PATH="$HOME/vineflower/vineflower.jar"' >> ~/.bashrc
```

#### Option 2: Homebrew

```bash
brew install vineflower
# Homebrew sets FERNFLOWER_JAR_PATH automatically
```

#### Option 3: Build Fernflower from Source

```bash
git clone https://github.com/JetBrains/fernflower.git
cd fernflower
./gradlew jar
export FERNFLOWER_JAR_PATH="$(pwd)/build/libs/fernflower.jar"
```

**Verification:**

```bash
java -jar "$FERNFLOWER_JAR_PATH" --version
```

**Environment Variable Usage in Scripts:**

The `decompile.sh` script references `$FERNFLOWER_JAR_PATH` at multiple points:

```bash
# Check if Fernflower is available
if [ -n "$FERNFLOWER_JAR_PATH" ] && [ -f "$FERNFLOWER_JAR_PATH" ]; then
    # Use Fernflower
    java -jar "$FERNFLOWER_JAR_PATH" [options] input.jar output/
fi
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:87-126](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-300]() (estimated)

### dex2jar

Converts Android DEX bytecode to standard Java JAR format. **Required** when using Vineflower on APK/AAR files.

**Installation Options:**

#### GitHub Releases

1. Download from https://github.com/pxb1988/dex2jar/releases/latest
2. Extract and configure:

```bash
unzip dex-tools-*.zip -d ~/dex2jar
export PATH="$HOME/dex2jar:$PATH"
```

#### Homebrew

```bash
brew install dex2jar
```

**Verification:**

```bash
d2j-dex2jar --help
```

**Usage Pattern:**

```bash
# Convert APK to JAR
d2j-dex2jar -f -o output.jar app.apk

# Then decompile with Vineflower
java -jar "$FERNFLOWER_JAR_PATH" output.jar decompiled/
```

**Script Integration:**

The `decompile.sh` script automatically invokes dex2jar when needed:

```bash
# If engine is fernflower and input is APK/AAR
if [ "$ENGINE" = "fernflower" ] && [[ "$INPUT" =~ \.(apk|aar)$ ]]; then
    echo "Converting DEX to JAR with dex2jar..."
    d2j-dex2jar -f -o temp.jar "$INPUT"
    INPUT_FOR_FERNFLOWER="temp.jar"
fi
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:130-165](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-300]() (estimated)

### apktool

Decodes Android resources (XML layouts, manifests, drawables) that jadx sometimes handles imperfectly. Useful for UI analysis.

**Installation:**

| Platform | Command |
|----------|---------|
| Ubuntu/Debian | `sudo apt install apktool` |
| macOS | `brew install apktool` |
| Manual | See https://apktool.org/docs/install |

**Usage:**

```bash
apktool d app.apk -o decoded/
# Produces:
# - decoded/AndroidManifest.xml (human-readable)
# - decoded/res/ (decoded resources)
# - decoded/smali/ (smali bytecode)
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:168-182]()

### adb (Android Debug Bridge)

Enables pulling APKs directly from connected Android devices or emulators.

**Installation:**

| Platform | Package | Command |
|----------|---------|---------|
| Ubuntu/Debian | `adb` | `sudo apt install adb` |
| macOS | `android-platform-tools` | `brew install android-platform-tools` |
| Windows | Platform Tools | Download from developer.android.com |

**Common Workflows:**

```bash
# List installed packages
adb shell pm list packages | grep <keyword>

# Get APK path for a package
adb shell pm path com.example.app
# Output: package:/data/app/com.example.app-xxxx/base.apk

# Pull the APK
adb pull /data/app/com.example.app-xxxx/base.apk ./app.apk
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:184-207]()

---

## Environment Configuration

### Shell Profile Setup

After manual installation, configure your shell profile to make tools available in all sessions.

**Environment Variables Required:**

```mermaid
graph LR
    subgraph ShellProfile["~/.bashrc or ~/.zshrc"]
        PATH_Jadx["PATH=$HOME/jadx/bin:$PATH"]
        PATH_Local["PATH=$HOME/.local/bin:$PATH"]
        PATH_Dex2Jar["PATH=$HOME/dex2jar:$PATH"]
        FERN_JAR["FERNFLOWER_JAR_PATH=$HOME/vineflower/vineflower.jar"]
        JAVA_OPTS["JAVA_OPTS=-Xmx4g (optional)"]
    end
    
    subgraph Scripts["Skill Scripts"]
        CheckDeps["check-deps.sh<br/>which jadx<br/>which d2j-dex2jar"]
        Decompile["decompile.sh<br/>jadx -d output<br/>java -jar $FERNFLOWER_JAR_PATH"]
    end
    
    PATH_Jadx --> CheckDeps
    PATH_Local --> CheckDeps
    PATH_Dex2Jar --> CheckDeps
    FERN_JAR --> Decompile
    JAVA_OPTS --> Decompile
    
    CheckDeps --> Decompile
```

**Example Configuration:**

```bash
# Add to ~/.bashrc or ~/.zshrc

# Java (if installed via Homebrew on macOS)
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"

# jadx
export PATH="$HOME/jadx/bin:$PATH"

# Local binaries (for automated installs)
export PATH="$HOME/.local/bin:$PATH"

# dex2jar
export PATH="$HOME/dex2jar:$PATH"

# Vineflower
export FERNFLOWER_JAR_PATH="$HOME/vineflower/vineflower.jar"

# Optional: Increase Java heap for large APKs
export JAVA_OPTS="-Xmx4g"
```

**Apply Changes:**

```bash
# Reload shell configuration
source ~/.bashrc  # or ~/.zshrc
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:32-36](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:100-101]()

---

## Verification and Dependency Checking

The `check-deps.sh` script implements the verification logic used by Phase 1 of the workflow.

**Dependency Verification Flow**

```mermaid
graph TB
    Start["check-deps.sh invoked"]
    
    CheckJavaCmd["which java"]
    CheckJavaVer["java -version | grep '17\|18\|19\|20\|21'"]
    JavaOK{"Java 17+<br/>found?"}
    JavaFail["Exit code 1<br/>REQUIRED: Java 17+"]
    
    CheckJadxCmd["which jadx"]
    JadxOK{"jadx<br/>found?"}
    JadxFail["Exit code 1<br/>REQUIRED: jadx"]
    
    CheckFernPath["test -n $FERNFLOWER_JAR_PATH"]
    CheckFernFile["test -f $FERNFLOWER_JAR_PATH"]
    FernOK{"Fernflower<br/>available?"}
    FernWarn["Warning: Fernflower not found<br/>--engine fernflower disabled"]
    
    CheckDex2JarCmd["which d2j-dex2jar"]
    Dex2JarOK{"dex2jar<br/>found?"}
    Dex2JarWarn["Warning: dex2jar not found<br/>Fernflower on APK disabled"]
    
    CheckApktoolCmd["which apktool"]
    ApktoolOK{"apktool<br/>found?"}
    ApktoolWarn["Note: apktool not found<br/>Resource decoding unavailable"]
    
    CheckAdbCmd["which adb"]
    AdbOK{"adb<br/>found?"}
    AdbWarn["Note: adb not found<br/>Device operations unavailable"]
    
    AllGood["Exit code 0<br/>All dependencies OK"]
    
    Start --> CheckJavaCmd
    CheckJavaCmd --> CheckJavaVer
    CheckJavaVer --> JavaOK
    JavaOK -->|"No"| JavaFail
    JavaOK -->|"Yes"| CheckJadxCmd
    
    CheckJadxCmd --> JadxOK
    JadxOK -->|"No"| JadxFail
    JadxOK -->|"Yes"| CheckFernPath
    
    CheckFernPath --> CheckFernFile
    CheckFernFile --> FernOK
    FernOK -->|"No"| FernWarn
    FernOK -->|"Yes"| CheckDex2JarCmd
    FernWarn --> CheckDex2JarCmd
    
    CheckDex2JarCmd --> Dex2JarOK
    Dex2JarOK -->|"No"| Dex2JarWarn
    Dex2JarOK -->|"Yes"| CheckApktoolCmd
    Dex2JarWarn --> CheckApktoolCmd
    
    CheckApktoolCmd --> ApktoolOK
    ApktoolOK -->|"No"| ApktoolWarn
    ApktoolOK -->|"Yes"| CheckAdbCmd
    ApktoolWarn --> CheckAdbCmd
    
    CheckAdbCmd --> AdbOK
    AdbOK -->|"No"| AdbWarn
    AdbOK -->|"Yes"| AllGood
    AdbWarn --> AllGood
```

**Manual Verification:**

```bash
# Run the dependency checker
cd plugins/android-reverse-engineering/skills/android-reverse-engineering
bash scripts/check-deps.sh

# Check exit code
echo $?
# 0 = all required dependencies OK
# 1 = required dependencies missing
```

**Expected Output:**

```
Checking required dependencies...
✓ Java 17+ found: openjdk version "17.0.9"
✓ jadx found: jadx version 1.4.7

Checking optional dependencies...
✓ Vineflower found: /Users/user/vineflower/vineflower.jar
✓ dex2jar found: version 2.1
⚠ apktool not found (optional)
⚠ adb not found (optional)

Required dependencies: OK
Optional dependencies: 2/4 available
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh:1-150]() (estimated), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222]()

---

## Troubleshooting

### Common Issues and Solutions

| Problem | Diagnosis | Solution |
|---------|-----------|----------|
| **`jadx: command not found`** | jadx binary not in PATH | Add jadx `bin/` directory to PATH: `export PATH="$HOME/jadx/bin:$PATH"` |
| **`Error: Could not find or load main class`** | Java missing or wrong version | Verify: `java -version` should show 17+. Reinstall if needed. |
| **jadx runs out of memory on large APKs** | Default heap size too small (typically 1GB) | Increase heap: `jadx -Xmx4g -d output app.apk` or set `export JAVA_OPTS="-Xmx4g"` |
| **`FERNFLOWER_JAR_PATH not set`** | Environment variable missing | Set in shell profile: `export FERNFLOWER_JAR_PATH="$HOME/vineflower/vineflower.jar"` |
| **Fernflower JAR not found** | Incorrect path or JAR not downloaded | Verify file exists: `ls -la "$FERNFLOWER_JAR_PATH"`. Re-download if missing. |
| **`d2j-dex2jar: command not found`** | dex2jar not in PATH | Add to PATH: `export PATH="$HOME/dex2jar:$PATH"` |
| **dex2jar fails with `ZipException`** | Non-standard APK ZIP structure | Use jadx instead: `jadx -d output app.apk` (jadx handles malformed ZIPs better) |
| **Decompiled code has many `// Error` comments** | Obfuscation or complex bytecode | Try: `jadx --show-bad-code` to see partial output, or `--deobf` for obfuscated apps |
| **Fernflower hangs on a method** | Complex method taking too long | Set timeout: add `-mpm=60` to set 60-second limit per method |
| **`Permission denied` when running scripts** | Scripts not executable | Make executable: `chmod +x scripts/*.sh` |
| **Homebrew command not found** | Homebrew not installed | Install from https://brew.sh or use alternative installation method |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:211-222]()

### Verification Checklist

Before running your first decompilation, verify all components:

```bash
# 1. Java version
java -version
# Should show: version "17.x.x" or higher

# 2. jadx availability
jadx --version
# Should output version information

# 3. jadx execution test
jadx --help
# Should display usage information without errors

# 4. Vineflower (if installed)
java -jar "$FERNFLOWER_JAR_PATH" --version
# Should output version information

# 5. dex2jar (if installed)
d2j-dex2jar --help
# Should display usage information

# 6. Run full dependency check
cd plugins/android-reverse-engineering/skills/android-reverse-engineering
bash scripts/check-deps.sh
# Should exit with code 0
```

### Platform-Specific Notes

**macOS:**
- After installing Java via Homebrew, manually add to PATH
- Gatekeeper may block downloaded binaries; run `xattr -d com.apple.quarantine <file>` if needed
- Use `brew install` when available for automatic PATH configuration

**Linux:**
- Some distributions (Ubuntu/Debian) have old Java packages; prefer manual JDK installation
- Add `~/.local/bin` to PATH for user-local installations
- Ensure `unzip` is installed for extracting archives: `sudo apt install unzip`

**Windows:**
- Use Windows Subsystem for Linux (WSL) for bash script execution
- Alternatively, use PowerShell equivalents for verification commands
- Set environment variables via System Properties → Advanced → Environment Variables

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222]()

---

## Next Steps

After completing setup:

1. **Verify installation**: Run `bash scripts/check-deps.sh` to confirm all dependencies
2. **Test basic decompilation**: Try `jadx -d output <path-to-apk>` manually
3. **Explore the workflow**: See [The /decompile Command](#3.1) for using the skill interface
4. **Learn tool options**: Review [jadx Decompiler Reference](#6.2) and [Fernflower/Vineflower Reference](#6.3)
5. **Start analyzing**: See [Quick Start Guide](#1.2) for first decompilation examples

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222](), [README.md:1-100]() (estimated)

---

# Page: jadx Decompiler Reference

# jadx Decompiler Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md)

</details>



## Purpose and Scope

This document provides comprehensive technical reference for **jadx**, the primary decompiler used by the android-reverse-engineering-skill. jadx is a Java decompiler that converts Android DEX bytecode (Dalvik Executable) back into readable Java source code. Unlike other decompilers, jadx can process APK files directly without requiring intermediate conversions, and it also decodes Android resources (XML layouts, manifests, drawables).

This page covers:
- Complete CLI option reference
- File format support and handling
- Deobfuscation capabilities and strategies
- GUI tool usage (`jadx-gui`)
- Common workflows and usage patterns
- Integration with the skill's automation scripts

For automated decompilation workflows, see [Phase 2: Decompilation](#4.2). For fernflower/vineflower as an alternative decompiler, see [Fernflower/Vineflower Reference](#6.3). For the decompilation automation script that invokes jadx, see [decompile.sh: Decompilation Engine](#5.3).

---

## jadx in the System Architecture

jadx serves as the default and recommended decompiler in the android-reverse-engineering-skill. It is a **required dependency** that must be verified in Phase 1 before proceeding with decompilation.

**Diagram: jadx Integration Points**

```mermaid
graph TB
    subgraph "User Commands"
        DecompileCmd["/decompile app.apk"]
        ScriptCall["bash scripts/decompile.sh"]
    end
    
    subgraph "Phase 1: Dependency Check"
        CheckDeps["check-deps.sh"]
        JavaCheck["which java"]
        JadxCheck["which jadx"]
    end
    
    subgraph "Phase 2: Decompilation Script"
        DecompileSh["decompile.sh"]
        EngineSelect["ENGINE variable<br/>default: jadx"]
        JadxInvoke["jadx command execution"]
    end
    
    subgraph "jadx Executable"
        JadxCLI["jadx CLI tool"]
        JadxCore["DEX→Java conversion"]
        ResourceDecoder["Android resource decoder"]
    end
    
    subgraph "Input Formats"
        APKInput["APK files"]
        JARInput["JAR files"]
        AARInput["AAR files"]
        DEXInput["DEX files"]
    end
    
    subgraph "Output Structure"
        SourcesDir["output/sources/<br/>Decompiled .java files"]
        ResourcesDir["output/resources/<br/>AndroidManifest.xml<br/>res/ layouts, drawables"]
        DeobfMap["deobf-mapping.txt<br/>(if --deobf used)"]
    end
    
    DecompileCmd --> DecompileSh
    ScriptCall --> DecompileSh
    
    DecompileSh --> CheckDeps
    CheckDeps --> JavaCheck
    CheckDeps --> JadxCheck
    
    JadxCheck -->|verified| EngineSelect
    EngineSelect -->|default path| JadxInvoke
    
    JadxInvoke --> JadxCLI
    
    APKInput --> JadxCLI
    JARInput --> JadxCLI
    AARInput --> JadxCLI
    DEXInput --> JadxCLI
    
    JadxCLI --> JadxCore
    JadxCLI --> ResourceDecoder
    
    JadxCore --> SourcesDir
    ResourceDecoder --> ResourcesDir
    JadxCore -->|with --deobf| DeobfMap
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:1-117]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]() (referenced in context)

---

## Command-Line Interface

### Basic Invocation Syntax

```bash
jadx [options] <input-file>
```

The `<input-file>` can be any of: `.apk`, `.jar`, `.aar`, `.dex`, or `.zip`.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:3-9]()

---

## Complete CLI Options Reference

**Diagram: jadx CLI Option Categories**

```mermaid
graph LR
    subgraph "Output Control"
        OutDir["-d <dir><br/>output directory"]
        ExportGradle["--export-gradle / -e<br/>Gradle project structure"]
    end
    
    subgraph "Deobfuscation"
        Deobf["--deobf<br/>auto-rename obfuscated names"]
        DeobfMap["--deobf-map <file><br/>use ProGuard mapping"]
    end
    
    subgraph "Resource Handling"
        NoRes["--no-res<br/>skip resource decoding"]
        NoSrc["--no-src<br/>skip source decompilation"]
    end
    
    subgraph "Error Handling"
        ShowBad["--show-bad-code<br/>show partial decompilation"]
    end
    
    subgraph "Performance"
        Threads["--threads-count <N><br/>parallel processing"]
        HeapSize["-Xmx<size><br/>Java heap allocation"]
    end
    
    JadxCmd["jadx command"] --> OutDir
    JadxCmd --> ExportGradle
    JadxCmd --> Deobf
    JadxCmd --> DeobfMap
    JadxCmd --> NoRes
    JadxCmd --> NoSrc
    JadxCmd --> ShowBad
    JadxCmd --> Threads
    JadxCmd --> HeapSize
```

### Core Options Table

| Option | Description | Default | Use Case |
|--------|-------------|---------|----------|
| `-d <dir>` | Output directory for decompiled sources | Current directory | Specify where `sources/` and `resources/` directories are created |
| `--deobf` | Enable automatic deobfuscation | Disabled | Rename obfuscated classes/methods like `a.b.c()` to readable names |
| `--deobf-map <file>` | Use ProGuard/R8 mapping file | None | Apply original→obfuscated name mappings when mapping file is available |
| `--show-bad-code` | Show partially decompiled code | Disabled | Display incomplete decompilation instead of error comments (useful for analysis) |
| `--no-res` | Skip resource decoding | Decode resources | Faster decompilation when only Java source is needed |
| `--no-src` | Skip source decompilation | Decompile sources | Extract only resources (AndroidManifest.xml, layouts, etc.) |
| `--export-gradle` / `-e` | Generate Gradle project structure | Disabled | Create importable Android Studio/IntelliJ project |
| `--threads-count <N>` | Number of processing threads | CPU core count | Adjust parallelism for large APKs or constrained systems |
| `-Xmx<size>` | Maximum Java heap size | JVM default | Allocate more memory for large APKs (e.g., `-Xmx4g`) |

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:11-23]()

---

## File Format Support and Processing Paths

jadx handles multiple Android-related file formats natively, eliminating the need for pre-conversion tools in most cases.

**Diagram: File Format Processing Paths in jadx**

```mermaid
graph TB
    subgraph "Input Files"
        APK["APK<br/>Android Application Package<br/>Contains: classes.dex + resources"]
        JAR["JAR<br/>Java Archive<br/>Contains: .class files"]
        AAR["AAR<br/>Android Archive<br/>Contains: classes.jar + resources"]
        DEX["DEX<br/>Dalvik Executable<br/>Raw bytecode"]
        ZIP["ZIP<br/>Generic archive<br/>May contain DEX/JAR"]
    end
    
    subgraph "jadx Processing"
        DEXExtract["Extract DEX files<br/>from APK/AAR/ZIP"]
        DEXDecompile["Decompile DEX→Java<br/>jadx core engine"]
        ResExtract["Extract resources<br/>from APK/AAR"]
        ResDecode["Decode binary XML<br/>to readable XML"]
        JARProcess["Process .class files<br/>Java→Java"]
    end
    
    subgraph "Output Structure"
        JavaSrc["sources/<br/>com/example/app/<br/>MainActivity.java<br/>etc."]
        AndroidManifest["resources/<br/>AndroidManifest.xml"]
        ResLayouts["resources/res/<br/>layout/activity_main.xml<br/>drawable/*.png<br/>values/strings.xml"]
    end
    
    APK --> DEXExtract
    AAR --> DEXExtract
    ZIP --> DEXExtract
    DEX --> DEXDecompile
    
    DEXExtract --> DEXDecompile
    
    APK --> ResExtract
    AAR --> ResExtract
    
    ResExtract --> ResDecode
    
    JAR --> JARProcess
    
    DEXDecompile --> JavaSrc
    JARProcess --> JavaSrc
    
    ResDecode --> AndroidManifest
    ResDecode --> ResLayouts
```

### APK Files

APK (Android Application Package) files are the standard distribution format for Android applications.

**Processing:**
```bash
jadx -d output-dir app.apk
```

**Output Structure:**
- `output-dir/sources/` — Decompiled Java source files organized by package structure
- `output-dir/resources/` — Decoded resources including:
  - `AndroidManifest.xml` — Application manifest with component declarations, permissions
  - `res/layout/` — UI layout XML files (decoded from binary format)
  - `res/drawable/` — Image resources
  - `res/values/` — String resources, dimensions, colors

**Multi-DEX Handling:**

APKs may contain multiple DEX files (`classes.dex`, `classes2.dex`, etc.). jadx automatically processes all DEX files found in the APK and merges them into a unified source tree.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:27-35]()

### JAR Files

JAR (Java Archive) files contain compiled `.class` files (Java bytecode), commonly used for third-party libraries.

**Processing:**
```bash
jadx -d output-dir library.jar
```

**Use Cases:**
- Analyzing third-party libraries bundled within an APK
- Reverse engineering Java-based backend libraries
- Examining libraries extracted from AAR files

**Note:** JAR files do not contain Android resources, so only `sources/` directory is generated.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:37-43]()

### AAR Files

AAR (Android Archive) files are library packages that contain both compiled code and Android resources.

**Processing:**
```bash
jadx -d output-dir library.aar
```

**Structure:** AAR files internally contain:
- `classes.jar` — Compiled library code
- `res/` — Android resources
- `AndroidManifest.xml` — Library manifest
- `R.txt` — Resource ID mappings

jadx handles AAR extraction and processing automatically, producing both `sources/` and `resources/` directories.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:45-51]()

### DEX Files

DEX (Dalvik Executable) files are the raw bytecode format used by the Android runtime.

**Processing:**
```bash
jadx -d output-dir classes.dex
```

**Use Cases:**
- Processing individual DEX files extracted from an APK
- Analyzing specific multi-dex components in isolation
- Examining DEX files from split APKs (XAPK bundles)

**Extraction from APK:**
```bash
unzip app.apk -d extracted/
jadx -d output extracted/classes2.dex
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:109-116]()

---

## Deobfuscation Capabilities

Android applications built with ProGuard or R8 obfuscation contain unreadable class and method names (e.g., `a.b.c()`, `d.e.f`). jadx provides powerful deobfuscation features to improve code readability.

**Diagram: Deobfuscation Workflow**

```mermaid
graph TB
    subgraph "Obfuscated APK"
        ObfCode["Original Code:<br/>class a {<br/>  void b() {...}<br/>}"]
    end
    
    subgraph "jadx Deobfuscation Strategies"
        AutoDeobf["--deobf flag<br/>Automatic renaming<br/>based on usage patterns"]
        MappingFile["--deobf-map mapping.txt<br/>Use ProGuard/R8<br/>original→obfuscated map"]
    end
    
    subgraph "Deobfuscation Process"
        AnalyzeUsage["Analyze method calls<br/>field accesses<br/>inheritance patterns"]
        GenerateNames["Generate descriptive names<br/>based on context"]
        ApplyMapping["Apply mapping file<br/>to restore original names"]
    end
    
    subgraph "Outputs"
        DeobfCode["Deobfuscated Code:<br/>class UserManager {<br/>  void login() {...}<br/>}"]
        MappingOut["deobf-mapping.txt<br/>a → UserManager<br/>b() → login()"]
    end
    
    ObfCode --> AutoDeobf
    ObfCode --> MappingFile
    
    AutoDeobf --> AnalyzeUsage
    AnalyzeUsage --> GenerateNames
    GenerateNames --> DeobfCode
    GenerateNames --> MappingOut
    
    MappingFile --> ApplyMapping
    ApplyMapping --> DeobfCode
```

### Automatic Deobfuscation (--deobf)

**Usage:**
```bash
jadx --deobf -d output-dir app.apk
```

**Behavior:**
- jadx analyzes code structure and usage patterns to generate meaningful replacement names
- Creates `deobf-mapping.txt` in the output directory, mapping obfuscated names to generated names
- Renames classes, methods, and fields based on:
  - Method usage patterns (e.g., a method returning a `User` object → `getUser()`)
  - Field types
  - Interface implementations
  - Inheritance hierarchies

**Mapping File Format:**
```
a → UserManager
a.b() → login()
a.c → username
```

**Limitations:**
- Generated names are heuristic-based and may not match original names
- Some obfuscated names may remain if context is insufficient

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:53-69]()

### ProGuard/R8 Mapping File (--deobf-map)

If the original ProGuard or R8 mapping file is available (sometimes included in APK assets or build artifacts), it can be used to restore exact original names.

**Usage:**
```bash
jadx --deobf-map mapping.txt -d output-dir app.apk
```

**ProGuard Mapping File Format:**
```
com.example.app.UserManager -> a:
    void login() -> b
    java.lang.String username -> c
```

This approach produces perfectly accurate deobfuscated output, unlike heuristic-based `--deobf`.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:65-68]()

### Analysis Strategies for Obfuscated Code

When deobfuscation is unavailable or incomplete:

1. **Focus on unobfuscated anchors:**
   - String constants (URLs, error messages)
   - Third-party library class names (not obfuscated)
   - Android framework classes (`Activity`, `Fragment`, etc.)
   - Annotation values (`@Retrofit`, `@GET`, etc.)

2. **Trace from entry points:**
   - Start with `AndroidManifest.xml` to identify components
   - Follow lifecycle methods (`onCreate()`, `onResume()`, etc.)
   - Trace from UI event handlers backward to business logic

3. **Search for API patterns:**
   - Retrofit interfaces remain unobfuscated (annotations preserved)
   - OkHttp builders use recognizable method chains
   - URL string literals point to network endpoints

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:70]()

---

## jadx-gui: Interactive Decompilation

jadx includes a graphical user interface for interactive code exploration, distributed alongside the CLI tool.

**Invocation:**
```bash
jadx-gui app.apk
```

**Diagram: jadx-gui Feature Map**

```mermaid
graph TB
    subgraph "jadx-gui Interface"
        FileOpen["File → Open<br/>Load APK/JAR/AAR"]
        TreeView["Package Tree View<br/>Navigate class hierarchy"]
        CodePane["Code Display Pane<br/>Syntax-highlighted Java"]
        SearchBox["Full-Text Search<br/>Ctrl+F across all files"]
    end
    
    subgraph "Navigation Features"
        JumpDef["Click-through navigation<br/>Jump to definition"]
        FindUsage["Find Usages<br/>Show all references"]
        BackForward["Back/Forward buttons<br/>Navigation history"]
    end
    
    subgraph "View Modes"
        JavaView["Java Source View<br/>Decompiled code"]
        SmaliView["Smali View<br/>Assembly bytecode"]
        SwitchView["Toggle Java ↔ Smali<br/>Same location"]
    end
    
    subgraph "Deobfuscation Tools"
        LiveRename["Live Renaming<br/>Right-click → Rename"]
        DeobfToggle["Deobfuscation Toggle<br/>Enable/disable on-the-fly"]
        ViewMapping["View Mapping File<br/>See rename history"]
    end
    
    FileOpen --> TreeView
    TreeView --> CodePane
    CodePane --> SearchBox
    
    SearchBox --> JumpDef
    JumpDef --> FindUsage
    FindUsage --> BackForward
    
    CodePane --> JavaView
    CodePane --> SmaliView
    JavaView --> SwitchView
    SmaliView --> SwitchView
    
    TreeView --> LiveRename
    LiveRename --> DeobfToggle
    DeobfToggle --> ViewMapping
```

### Key Features

**Full-Text Search:**
- Search across all decompiled sources simultaneously
- Regex support for pattern matching
- Instant results with file location preview

**Click-Through Navigation:**
- Click on any class/method/field reference to jump to its definition
- Works across packages and library boundaries
- Back/forward buttons to navigate search history

**Deobfuscation with Live Renaming:**
- Enable deobfuscation mode (`--deobf` equivalent)
- Right-click any obfuscated identifier to rename manually
- Changes propagate throughout the codebase in real-time

**Smali View:**
- Toggle between Java source and Smali (Android assembly) for same code location
- Useful when decompilation produces ambiguous or incorrect Java
- Smali shows exact bytecode instructions

**Export Capabilities:**
- Save decompiled sources to disk (`File → Save All`)
- Export as Gradle project for IDE import
- Export deobfuscation mapping file

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:72-86]()

---

## Common Workflows

### Code-Only Decompilation (Fastest)

For rapid analysis when resources are not needed:

```bash
jadx --no-res --show-bad-code -d output app.apk
```

**Flags Explained:**
- `--no-res`: Skip resource decoding (AndroidManifest.xml, layouts, etc.)
- `--show-bad-code`: Display partially decompiled code instead of error comments

**Use Case:** Quick extraction of Java source when analyzing business logic, API endpoints, or crypto implementations.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:88-94]()

### Full Decompilation with Deobfuscation

Standard workflow for obfuscated production APKs:

```bash
jadx --deobf --show-bad-code -d output app.apk
```

**Produces:**
- `output/sources/` — Decompiled Java with renamed obfuscated identifiers
- `output/resources/` — Decoded AndroidManifest.xml and resources
- `output/deobf-mapping.txt` — Obfuscated → readable name mappings

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:96-100]()

### Export as Gradle Project for IDE Import

Create an Android Studio-compatible project structure:

```bash
jadx -e -d output app.apk
# Then: File → Open → output/ in Android Studio or IntelliJ
```

**Generated Structure:**
```
output/
├── build.gradle
├── settings.gradle
├── app/
│   ├── build.gradle
│   ├── src/
│   │   └── main/
│   │       ├── java/          # Decompiled sources
│   │       ├── res/           # Resources
│   │       └── AndroidManifest.xml
```

**Use Case:** 
- Enables IDE features like autocomplete, refactoring, and debugging
- Allows building/running decompiled code (if dependencies are resolved)

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:102-107]()

### Decompile Specific DEX from Multi-Dex APK

When analyzing a specific component in a large multi-dex application:

```bash
unzip app.apk -d extracted/
jadx -d output extracted/classes2.dex
```

**Rationale:** Large APKs often split code across multiple DEX files (classes.dex, classes2.dex, classes3.dex, etc.). Decompiling a single DEX file is faster and produces more focused output.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:109-116]()

---

## Integration with decompile.sh

The android-reverse-engineering-skill's automation script `decompile.sh` invokes jadx with optimized defaults.

**Diagram: decompile.sh → jadx Invocation Chain**

```mermaid
graph TB
    subgraph "decompile.sh Script Flow"
        ParseArgs["Parse command-line arguments<br/>--engine, --deobf, --threads"]
        CheckEngine["Check ENGINE variable<br/>Default: jadx"]
        SetJadxOpts["Build jadx options array<br/>JADX_OPTS=(...)"]
    end
    
    subgraph "Option Mapping"
        DeobfFlag["--deobf → JADX_OPTS+=(--deobf)"]
        ThreadsFlag["--threads N → JADX_OPTS+=(--threads-count N)"]
        ShowBadCode["Default: --show-bad-code"]
        OutputDir["Always: -d output/"]
    end
    
    subgraph "Execution"
        JadxCmd["jadx ${JADX_OPTS[@]} input.apk"]
        CheckExit["Check exit code $?"]
        ReportSuccess["Echo decompilation complete"]
    end
    
    ParseArgs --> CheckEngine
    CheckEngine -->|engine=jadx| SetJadxOpts
    
    SetJadxOpts --> DeobfFlag
    SetJadxOpts --> ThreadsFlag
    SetJadxOpts --> ShowBadCode
    SetJadxOpts --> OutputDir
    
    DeobfFlag --> JadxCmd
    ThreadsFlag --> JadxCmd
    ShowBadCode --> JadxCmd
    OutputDir --> JadxCmd
    
    JadxCmd --> CheckExit
    CheckExit -->|exit 0| ReportSuccess
    CheckExit -->|exit != 0| ErrorHandler["Report error to user"]
```

**Default jadx Invocation:**

When `decompile.sh` is called with `--engine jadx` (or no engine specified):

```bash
jadx --show-bad-code -d output/jadx input.apk
```

**With Deobfuscation:**
```bash
./decompile.sh --engine jadx --deobf app.apk
# Executes: jadx --deobf --show-bad-code -d output/jadx app.apk
```

**Comparison Mode:**
```bash
./decompile.sh --engine both app.apk
# Executes both:
# jadx --show-bad-code -d output/jadx app.apk
# (fernflower path via dex2jar)
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]() (referenced in context)

---

## Performance Considerations

### Memory Allocation

Large APKs (>100 MB) may require increased heap size:

```bash
jadx -Xmx4g -d output large-app.apk
```

**Recommendations:**
- Default JVM heap (usually 1-2 GB) is sufficient for most APKs
- Apps with 10,000+ classes may need 4-8 GB
- Monitor `OutOfMemoryError` in stderr and increase incrementally

### Thread Count Tuning

```bash
jadx --threads-count 8 -d output app.apk
```

**Default:** Number of CPU cores

**Tuning Guidelines:**
- More threads = faster decompilation but higher memory usage
- SSDs benefit from higher thread counts (reduce I/O bottleneck)
- Constrained systems: Use `--threads-count 2` to limit resource consumption

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:22-23]()

---

## Output Directory Structure

jadx produces a consistent output structure regardless of input format.

**Standard Layout:**
```
output/
├── sources/
│   ├── android/                  # Android framework classes (if present)
│   ├── androidx/                 # AndroidX library classes
│   ├── com/
│   │   └── example/
│   │       └── app/
│   │           ├── MainActivity.java
│   │           ├── models/
│   │           │   └── User.java
│   │           └── network/
│   │               └── ApiService.java
│   └── kotlin/                   # Kotlin runtime (if Kotlin used)
│
├── resources/
│   ├── AndroidManifest.xml       # Decoded application manifest
│   ├── res/
│   │   ├── layout/
│   │   │   └── activity_main.xml
│   │   ├── drawable/
│   │   │   └── ic_launcher.png
│   │   ├── values/
│   │   │   ├── strings.xml
│   │   │   └── styles.xml
│   │   └── ...
│   └── assets/                   # Application assets
│
└── deobf-mapping.txt             # Generated if --deobf used
```

**Key Observations:**
- `sources/` mirrors package structure of original code
- `resources/AndroidManifest.xml` is always present for APK/AAR inputs
- `deobf-mapping.txt` only exists when `--deobf` or `--deobf-map` is used

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:34-35]()

---

## Error Handling and Limitations

### Common Errors

**"Failed to decode resources"**
- Some APKs use custom resource formats or encryption
- Workaround: Use `--no-res` to skip resource decoding

**"Decompilation error: class XYZ"**
- jadx cannot decompile certain bytecode patterns
- `--show-bad-code` displays partial decompilation with error markers
- Alternative: Check Smali view for exact bytecode

**OutOfMemoryError**
- Insufficient heap space for large APKs
- Solution: Increase heap size with `-Xmx` flag

### Limitations

**Kotlin Coroutines:**
- Decompiled coroutine code may be difficult to read (state machine transformation)
- Generated code includes synthetic methods and continuation classes

**Native Libraries:**
- jadx only decompiles DEX/Java bytecode
- Native libraries (`.so` files) are not decompiled (require separate tools like Ghidra/IDA)

**Code Obfuscation:**
- Heavy obfuscation (control flow flattening, string encryption) limits readability
- `--deobf` helps with naming but cannot reverse complex transformations

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:16-17]()

---

# Page: Fernflower/Vineflower Reference

# Fernflower/Vineflower Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md)

</details>



## Purpose and Scope

This document provides comprehensive technical reference for Fernflower and Vineflower decompilers, including CLI options, usage patterns, and integration with the android-reverse-engineering-skill system. Fernflower is a Java bytecode decompiler that produces high-quality Java source from JAR files and class files. Vineflower is the actively maintained community fork with improved modern Java support.

For installation procedures and dependency setup, see [Setup and Installation Guide](#6.1). For details on the dex2jar conversion tool required for APK processing, see [dex2jar and Other Tools](#6.4). For the decompilation orchestration script that automates Fernflower usage, see [decompile.sh: Decompilation Engine](#5.3).

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:1-3]()

---

## Overview

Fernflower is the JetBrains analytical Java decompiler originally developed for IntelliJ IDEA. Vineflower is a community-maintained fork hosted at https://github.com/Vineflower/vineflower with active development and published releases on GitHub and Maven Central. Both share the same CLI interface and can be used interchangeably.

### Key Characteristics

| Aspect | Details |
|--------|---------|
| **Input Formats** | JAR files, class files, directories containing classes |
| **Output Format** | Java source files (`.java`) packaged in JAR or extracted to directory |
| **Primary Use Case** | Pure Java decompilation with superior handling of lambdas, generics, and streams |
| **Android Support** | Indirect — requires dex2jar conversion from APK/DEX to JAR |
| **Resource Handling** | None — Java source only, no XML/drawable decoding |
| **Decompilation Quality** | Generally superior to jadx for complex Java constructs |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:1-3,107-115]()

---

## Engine Selection Decision Model

```mermaid
graph TD
    Input["Input File"]
    
    NeedResources{"Resources Needed?<br/>(AndroidManifest.xml,<br/>layouts, drawables)"}
    FileType{"File Type?"}
    
    UseJADX["Use jadx<br/>--engine jadx"]
    UseFernflower["Use Fernflower<br/>--engine fernflower"]
    UseBoth["Use Both<br/>--engine both"]
    
    JADXProblems{"jadx produces<br/>warnings/errors?"}
    ComplexCode{"Complex lambdas,<br/>generics, streams?"}
    LargeAPK{"Large APK<br/>(>50MB)?"}
    
    Input --> NeedResources
    NeedResources -->|Yes| UseJADX
    NeedResources -->|No| FileType
    
    FileType -->|"APK/AAR"| LargeAPK
    FileType -->|"Pure JAR"| ComplexCode
    
    LargeAPK -->|Yes| UseJADX
    LargeAPK -->|No| UseBoth
    
    ComplexCode -->|Yes| UseFernflower
    ComplexCode -->|No| UseBoth
    
    UseJADX --> JADXProblems
    JADXProblems -->|Yes| UseFernflower
    JADXProblems -->|No| Done["Decompilation Complete"]
    
    UseFernflower --> Done
    UseBoth --> Done
    
    style UseJADX fill:#f9f9f9
    style UseFernflower fill:#f9f9f9
    style UseBoth fill:#f9f9f9
```

**Engine Selection Decision Model**: This flowchart maps user requirements to the appropriate decompiler engine flag. The primary decision point is whether Android resources are needed — if yes, jadx is required as Fernflower cannot decode XML or binary resources. For pure Java decompilation, Fernflower excels at complex constructs but requires dex2jar preprocessing for Android formats. The `--engine both` comparison mode runs both engines in parallel for quality evaluation.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:5-15]()

---

## Comparison Matrix: Fernflower vs jadx

| Scenario | Recommended Tool | Rationale |
|----------|-----------------|-----------|
| APK with resources needed | jadx | Fernflower cannot decode AndroidManifest.xml or resources |
| Standard Java JAR/library | Fernflower | Superior handling of Java bytecode, no Android preprocessing needed |
| jadx output has warnings/errors on specific classes | Fernflower | Alternative decompiler often succeeds where jadx fails |
| Complex lambdas, generics, streams | Fernflower | More sophisticated type inference and lambda reconstruction |
| Large APK (>50MB), quick overview | jadx | Faster for initial exploration due to native APK support |
| Obfuscated Android app | jadx first, Fernflower on problem areas | jadx's deobfuscation integrated; Fernflower for precise analysis |
| Both decompilers available | Use `--engine both` and compare | Parallel execution produces output in separate directories |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:5-15]()

---

## CLI Interface

### Basic Invocation Syntax

```bash
java -jar fernflower.jar [options] <source>... <destination>
```

- **`<source>`** — JAR file, class file, or directory containing class files
- **`<destination>`** — Output directory where decompiled sources will be written

For JAR inputs, Fernflower produces a JAR file in the destination directory containing `.java` source files. This output JAR must be extracted with `unzip` or similar to browse sources.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:17-26]()

### Option Format

All Fernflower options use the format `-<key>=<value>`. Boolean options accept `1` (enabled) or `0` (disabled).

**Example:**
```bash
java -jar fernflower.jar -dgs=1 -ren=1 -mpm=60 input.jar output/
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:28-30]()

---

## CLI Options Reference

```mermaid
graph TB
    subgraph "Type Inference & Generics"
        DGS["-dgs=1<br/>Decompile generic signatures<br/>Default: 0, Recommended: 1"]
        UDV["-udv=1<br/>Use debug variable names<br/>Default: 1"]
        UMP["-ump=1<br/>Use debug parameter names<br/>Default: 1"]
    end
    
    subgraph "Obfuscation Handling"
        REN["-ren=1<br/>Rename obfuscated identifiers<br/>Default: 0"]
    end
    
    subgraph "Performance & Stability"
        MPM["-mpm=60<br/>Max seconds per method<br/>Prevents hangs, Recommended: 60"]
    end
    
    subgraph "Output Verbosity"
        HES["-hes=0<br/>Hide empty super() calls<br/>Default: 1 (shown)"]
        HDC["-hdc=0<br/>Hide empty default constructors<br/>Default: 1 (shown)"]
        LOG["-log=WARN<br/>Reduce console output<br/>Default: INFO"]
    end
    
    subgraph "Literals & Encoding"
        LIT["-lit=1<br/>Output numeric literals as-is<br/>Default: 0"]
        ASC["-asc=1<br/>Encode non-ASCII as unicode<br/>Default: 0"]
    end
    
    subgraph "Lambda Handling"
        LAC["-lac=1<br/>Decompile lambdas as anonymous classes<br/>Default: 0"]
    end
    
    subgraph "External Libraries"
        ELIB["-e=<path><br/>Add library for context<br/>Improves type resolution"]
    end
    
    Quality["Decompilation Quality"]
    Performance["Execution Time"]
    Readability["Source Readability"]
    
    DGS --> Quality
    REN --> Readability
    MPM --> Performance
    HES --> Readability
    HDC --> Readability
    ELIB --> Quality
    UDV --> Readability
    UMP --> Readability
```

**CLI Options Reference Graph**: This diagram maps Fernflower CLI options to their impact dimensions. Options affecting type resolution (`-dgs`, `-e`, `-udv`, `-ump`) improve decompilation quality. Obfuscation handling (`-ren`) and output filtering (`-hes`, `-hdc`) control source readability. Performance safeguards (`-mpm`) prevent infinite loops in malformed bytecode.

### Core Options Table

| Option | Default | Description | Use Case |
|--------|---------|-------------|----------|
| `-dgs=1` | 0 | Decompile generic signatures | **Recommended**: Preserves type parameters in generics |
| `-ren=1` | 0 | Rename obfuscated identifiers | Obfuscated code — generates readable names |
| `-mpm=60` | 0 | Max seconds per method | **Recommended**: Prevents hangs on problematic methods |
| `-hes=0` | 1 | Show empty `super()` calls | Maximum detail mode |
| `-hdc=0` | 1 | Show empty default constructors | Maximum detail mode |
| `-udv=1` | 1 | Use debug variable names if available | Preserves original variable names from debug info |
| `-ump=1` | 1 | Use debug parameter names if available | Preserves original parameter names from debug info |
| `-lit=1` | 0 | Output numeric literals as-is | Prevents reformatting of numbers |
| `-asc=1` | 0 | Encode non-ASCII as unicode escapes | Ensures ASCII-only output |
| `-lac=1` | 0 | Decompile lambdas as anonymous classes | Pre-Java 8 style for compatibility |
| `-log=WARN` | INFO | Reduce output verbosity | Cleaner console output |
| `-e=<lib>` | — | Add library for context (not decompiled) | Improves type resolution with external dependencies |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:28-45]()

---

## Recommended Presets

### General Use

```bash
java -jar fernflower.jar -dgs=1 -mpm=60 input.jar output/
```

Enables generic signature decompilation and method timeout protection. Suitable for most Java libraries and applications.

### Obfuscated Code

```bash
java -jar fernflower.jar -dgs=1 -ren=1 -mpm=60 input.jar output/
```

Adds automatic renaming of obfuscated identifiers. Generates names like `class1`, `method2`, `var3` for ProGuard/R8 obfuscated symbols.

### Maximum Detail

```bash
java -jar fernflower.jar -dgs=1 -hes=0 -hdc=0 -mpm=60 input.jar output/
```

Shows all implicit constructs including empty `super()` calls and default constructors. Useful for understanding exact bytecode translation.

### With Android SDK Context

```bash
java -jar fernflower.jar -dgs=1 -mpm=60 \
  -e=$ANDROID_HOME/platforms/android-34/android.jar \
  input.jar output/
```

Provides Android framework classes as context for better type resolution. Does not decompile the Android SDK — only uses it as a reference library to resolve types.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:47-71]()

---

## APK Processing Pipeline

Fernflower cannot read APK or DEX files directly. The workflow requires dex2jar conversion as an intermediate step.

```mermaid
graph LR
    APK["APK File<br/>app.apk"]
    DEX["DEX Bytecode<br/>(Dalvik bytecode)"]
    
    Dex2Jar["d2j-dex2jar<br/>DEX → JAR Converter"]
    JAR["JAR File<br/>app-converted.jar<br/>(Java bytecode)"]
    
    Fernflower["fernflower.jar<br/>JAR → Java Decompiler"]
    OutputJAR["Output JAR<br/>output/app-converted.jar<br/>(contains .java files)"]
    
    Unzip["unzip<br/>JAR Extraction"]
    SourceFiles["Java Source Files<br/>output/sources/*.java"]
    
    APK -->|"contains"| DEX
    DEX -->|"d2j-dex2jar -f -o"| Dex2Jar
    Dex2Jar --> JAR
    
    JAR -->|"java -jar fernflower.jar"| Fernflower
    Fernflower --> OutputJAR
    
    OutputJAR -->|"unzip -o -d"| Unzip
    Unzip --> SourceFiles
    
    AutoScript["decompile.sh --engine fernflower<br/>Automates entire pipeline"]
    AutoScript -.->|"orchestrates"| Dex2Jar
    AutoScript -.->|"orchestrates"| Fernflower
    AutoScript -.->|"orchestrates"| Unzip
```

**APK Processing Pipeline**: This diagram shows the three-step transformation required for APK decompilation with Fernflower. The `d2j-dex2jar` tool converts Dalvik bytecode (DEX) to Java bytecode (JAR), enabling Fernflower to process the file. Fernflower produces a JAR containing source files, which must be extracted. The `decompile.sh` script automates this entire pipeline when invoked with `--engine fernflower`.

### Manual Step-by-Step Process

```bash
# Step 1: Convert DEX to JAR
d2j-dex2jar -f -o app-converted.jar app.apk

# Step 2: Decompile with Fernflower
java -jar fernflower.jar -dgs=1 -mpm=60 app-converted.jar output/

# Step 3: Extract the resulting source JAR
unzip -o output/app-converted.jar -d output/sources/
```

The `decompile.sh --engine fernflower` script automates these steps and handles edge cases like existing files and directory creation.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:73-88]()

---

## Supported Input Formats

| Format | Direct Support | Via dex2jar | Notes |
|--------|----------------|-------------|-------|
| `.jar` | ✓ | — | Native format, best performance |
| `.class` | ✓ | — | Single class file or directory of classes |
| `.zip` (with classes) | ✓ | — | Treated as JAR if contains class files |
| `.apk` | ✗ | ✓ | Requires dex2jar conversion |
| `.dex` | ✗ | ✓ | Requires dex2jar conversion |
| `.aar` | ✗ | ✓ | Android library format, requires dex2jar |

**Direct support** means Fernflower can process the file without external tools. **Via dex2jar** means the `decompile.sh` script will automatically invoke `d2j-dex2jar` as a preprocessing step.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:90-99]()

---

## Output Format

### JAR Input

For JAR inputs, Fernflower produces `<destination>/<input-name>.jar` containing `.java` source files. The package structure is preserved within the JAR.

**Example:**
```bash
java -jar fernflower.jar input.jar output/
# Produces: output/input.jar (contains com/example/App.java, etc.)

unzip -o output/input.jar -d output/sources/
# Extracts: output/sources/com/example/App.java
```

### Class File Input

For individual class files or directories of classes, Fernflower produces `.java` files directly in the destination directory, preserving package structure.

**Example:**
```bash
java -jar fernflower.jar classes/ output/
# Produces: output/com/example/App.java (directly, no JAR)
```

### Resource Handling Limitation

Fernflower **only produces Java source**. It never decodes:
- `AndroidManifest.xml`
- Layout XML files (`res/layout/*.xml`)
- Drawable resources
- Asset files

For resource extraction, use jadx or apktool instead. See [jadx Decompiler Reference](#6.2) and [dex2jar and Other Tools](#6.4).

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:101-105]()

---

## Integration with android-reverse-engineering-skill

```mermaid
graph TB
    User["User Invocation"]
    
    SlashCmd["/decompile app.apk<br/>--engine fernflower"]
    NaturalLang["Natural Language:<br/>'decompile with fernflower'"]
    
    SKILL["SKILL.md<br/>Phase 2: Decompilation"]
    
    DecompileSh["decompile.sh<br/>--engine fernflower"]
    
    CheckDeps["check-deps.sh<br/>Verify fernflower.jar"]
    InstallDep["install-dep.sh<br/>Download from GitHub"]
    
    EnvVar["FERNFLOWER_JAR_PATH<br/>Environment Variable"]
    FallbackSearch["Fallback Search:<br/>~/.local/share/fernflower/<br/>/usr/local/share/fernflower/"]
    
    Dex2JarCheck{"APK/AAR/DEX<br/>input?"}
    Dex2JarExec["d2j-dex2jar -f -o<br/>Convert to JAR"]
    
    FernflowerExec["java -jar fernflower.jar<br/>-dgs=1 -mpm=60"]
    
    UnzipOutput["unzip -o output.jar<br/>Extract sources"]
    
    OutputDir["output/fernflower/sources/<br/>Decompiled Java files"]
    
    User --> SlashCmd
    User --> NaturalLang
    
    SlashCmd --> SKILL
    NaturalLang --> SKILL
    
    SKILL --> CheckDeps
    CheckDeps -->|"Not found"| InstallDep
    CheckDeps -->|"Found"| DecompileSh
    InstallDep --> DecompileSh
    
    DecompileSh --> EnvVar
    EnvVar -->|"Not set"| FallbackSearch
    EnvVar -->|"Set"| Dex2JarCheck
    FallbackSearch --> Dex2JarCheck
    
    Dex2JarCheck -->|"Yes"| Dex2JarExec
    Dex2JarCheck -->|"No (JAR)"| FernflowerExec
    Dex2JarExec --> FernflowerExec
    
    FernflowerExec --> UnzipOutput
    UnzipOutput --> OutputDir
```

**Integration Architecture**: This diagram traces the execution flow from user invocation through the skill orchestration layer to Fernflower execution. The system resolves the Fernflower JAR location via `FERNFLOWER_JAR_PATH` environment variable or fallback search paths. For Android formats, it automatically invokes dex2jar before decompilation. The unzip post-processing step extracts the output JAR to a browsable directory structure.

### Execution Path in decompile.sh

When `decompile.sh` is invoked with `--engine fernflower`, the script:

1. **Locates fernflower.jar**: Checks `$FERNFLOWER_JAR_PATH`, then searches standard installation locations
2. **Detects input format**: Determines if dex2jar preprocessing is needed based on file extension
3. **Converts if necessary**: Invokes `d2j-dex2jar -f -o` for APK/AAR/DEX inputs
4. **Decompiles**: Executes `java -jar fernflower.jar -dgs=1 -mpm=60 <input> <output>`
5. **Extracts output**: Unzips the resulting JAR to `output/fernflower/sources/`
6. **Preserves intermediate**: Keeps the converted JAR as `output/fernflower/converted.jar` for debugging

For comparison mode (`--engine both`), the script runs both jadx and Fernflower in parallel, producing output in `output/jadx/` and `output/fernflower/` respectively.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:73-88]()

### Environment Configuration

The `decompile.sh` script searches for Fernflower in this order:

1. `$FERNFLOWER_JAR_PATH` environment variable
2. `~/.local/share/fernflower/fernflower.jar`
3. `/usr/local/share/fernflower/fernflower.jar`
4. `/opt/fernflower/fernflower.jar`

Set `FERNFLOWER_JAR_PATH` to override the default search:

```bash
export FERNFLOWER_JAR_PATH=/path/to/vineflower.jar
```

This allows using alternative Fernflower distributions (e.g., Vineflower) without modifying scripts.

**Sources:** Inferred from typical `decompile.sh` patterns (script not provided in source files)

---

## Fernflower vs Vineflower

| Aspect | Fernflower (Original) | Vineflower (Fork) |
|--------|----------------------|-------------------|
| **Maintenance** | Minimal (IntelliJ internal) | Active community development |
| **Releases** | No published releases | GitHub Releases + Maven Central |
| **Modern Java** | Limited (up to Java 11) | Records, sealed classes, pattern matching (Java 17+) |
| **Lambda Decompilation** | Adequate | More accurate reconstruction |
| **Switch Expressions** | Basic support | Improved pattern matching support |
| **Bug Fixes** | Slow (internal to JetBrains) | Community-driven, responsive |
| **CLI Interface** | Established | Identical — drop-in replacement |

### Recommendation

**Use Vineflower** as the default Fernflower implementation. It maintains full CLI compatibility while providing better output quality for modern Java codebases. The `install-dep.sh` script downloads Vineflower by default.

To use original Fernflower instead, download from JetBrains' IntelliJ repository and set `FERNFLOWER_JAR_PATH` accordingly.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:107-115]()

---

## Comparison: Fernflower Output vs jadx Output

### Example: Lambda Decompilation

**jadx output (simplified lambda):**
```java
observable.subscribe(result -> {
    processResult(result);
});
```

**Fernflower output (explicit types):**
```java
observable.subscribe((Consumer<Result>)(result) -> {
    this.processResult(result);
});
```

Fernflower preserves more type information and explicit `this` references, making the code more precise but sometimes more verbose.

### Example: Obfuscated Code

**jadx output (basic renaming):**
```java
public class a {
    public void a() {
        // Warning: unresolved reference
    }
}
```

**Fernflower output (with -ren=1):**
```java
public class class1 {
    public void method1() {
        // Clearer structure preserved
    }
}
```

Fernflower's `-ren=1` option generates more consistent naming for obfuscated identifiers.

### When to Switch Engines

Use **Fernflower** when jadx produces:
- "Unable to resolve method" warnings
- Incorrect lambda captures
- Generic type erasure issues
- Crashes on specific classes

Use **jadx** when you need:
- AndroidManifest.xml or resource files
- Faster initial exploration (native APK support)
- Integrated deobfuscation without dex2jar

Use **both** (`--engine both`) when:
- Quality verification is critical
- Comparing decompilation results to find accurate interpretation
- Building high-confidence reverse engineering documentation

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:5-15]()

---

## Troubleshooting

### Issue: "OutOfMemoryError: Java heap space"

**Solution:** Increase JVM heap size:
```bash
java -Xmx4G -jar fernflower.jar -dgs=1 -mpm=60 large-app.jar output/
```

### Issue: Decompilation hangs on specific classes

**Solution:** The `-mpm=60` option (max 60 seconds per method) prevents this. If methods timeout, sources are generated with `/* Method timeout */` comments.

### Issue: Cannot find fernflower.jar after installation

**Check:**
1. Verify `$FERNFLOWER_JAR_PATH` environment variable
2. Check `~/.local/share/fernflower/fernflower.jar` exists
3. Run `install-dep.sh fernflower` to reinstall

### Issue: dex2jar conversion fails for APK

**Solution:** This indicates the dex2jar tool is missing or the APK is corrupted. Check dex2jar installation:
```bash
which d2j-dex2jar
d2j-dex2jar --version
```

See [dex2jar and Other Tools](#6.4) for installation instructions.

### Issue: Generic types show as `Object` or raw types

**Solution:** Ensure `-dgs=1` is enabled and the Android SDK is provided as context:
```bash
java -jar fernflower.jar -dgs=1 -e=$ANDROID_HOME/platforms/android-34/android.jar input.jar output/
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:28-71]()

---

## Summary

Fernflower/Vineflower provides high-quality Java decompilation with superior handling of complex language constructs compared to jadx. The tool requires JAR input, necessitating dex2jar conversion for Android formats. The android-reverse-engineering-skill integrates Fernflower through the `decompile.sh` script, which automates the APK→JAR→Java pipeline and provides comparison mode for parallel jadx execution.

**Key takeaways:**
- Use Vineflower (modern fork) over original Fernflower
- Enable `-dgs=1` and `-mpm=60` for best results
- APK processing requires dex2jar intermediate conversion
- No resource decoding — jadx required for AndroidManifest.xml
- Comparison mode (`--engine both`) validates decompilation quality

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md:1-115]()

---

# Page: dex2jar and Other Tools

# dex2jar and Other Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



This document covers supplementary tools used in the Android reverse engineering workflow: **dex2jar**, **apktool**, and **adb**. These tools complement the primary decompilers (jadx and Fernflower) by providing format conversion, resource decoding, and device communication capabilities.

For information about the primary decompilation engines, see [jadx Decompiler Reference](#6.2) and [Fernflower/Vineflower Reference](#6.3). For complete installation instructions across all tools, see [Setup and Installation Guide](#6.1).

---

## Tool Ecosystem Overview

The following diagram shows how these supplementary tools integrate with the core decompilation engines:

**Tool Integration Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        Device["Android Device"]
        APKFile["APK/AAR Files"]
        AppBundle["XAPK Bundles"]
    end
    
    subgraph "Acquisition Tools"
        ADB["adb<br/>(Android Debug Bridge)"]
    end
    
    subgraph "Format Converters"
        Dex2Jar["dex2jar<br/>(d2j-dex2jar)"]
        UnzipXAPK["unzip<br/>(XAPK extraction)"]
    end
    
    subgraph "Decompilation Engines"
        JADX["jadx<br/>(Direct APK/JAR support)"]
        Fernflower["Fernflower/Vineflower<br/>(JAR input only)"]
    end
    
    subgraph "Resource Processing"
        Apktool["apktool<br/>(Resource decoder)"]
    end
    
    subgraph "Outputs"
        JavaSource["Java Source Code"]
        JARIntermediate["Intermediate JAR"]
        Resources["Decoded Resources<br/>(XML, drawables)"]
        DeviceAPK["Pulled APK"]
    end
    
    Device -->|"adb pull"| ADB
    ADB --> DeviceAPK
    DeviceAPK --> APKFile
    
    AppBundle --> UnzipXAPK
    UnzipXAPK --> APKFile
    
    APKFile --> JADX
    APKFile --> Dex2Jar
    APKFile --> Apktool
    
    Dex2Jar --> JARIntermediate
    JARIntermediate --> Fernflower
    
    JADX --> JavaSource
    JADX --> Resources
    Fernflower --> JavaSource
    Apktool --> Resources
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## dex2jar: DEX to JAR Converter

### Purpose and Role

`dex2jar` is a critical format converter that translates Android DEX (Dalvik Executable) bytecode into standard Java JAR files containing JVM bytecode. This conversion is necessary because **Fernflower and Vineflower only accept JVM bytecode**, while Android packages (APK, AAR) contain DEX bytecode.

The tool is **conditionally required**:
- **Not needed** when using `jadx` (handles DEX natively)
- **Required** when using Fernflower/Vineflower on APK or AAR files
- **Not needed** for JAR files (already in JVM format)

### Installation Methods

The following table summarizes installation approaches:

| Method | Platform | Command | Notes |
|--------|----------|---------|-------|
| **Homebrew** | macOS, Linux | `brew install dex2jar` | Simplest approach |
| **GitHub Releases** | All platforms | Download from releases page | Manual PATH configuration required |
| **System Package** | Some Linux distros | `apt install dex2jar` (varies) | Availability depends on distribution |

**GitHub Releases Installation** (manual):

```bash
# Download latest release
wget https://github.com/pxb1988/dex2jar/releases/latest/download/dex-tools-*.zip

# Extract to local directory
unzip dex-tools-*.zip -d ~/dex2jar

# Add to PATH
export PATH="$HOME/dex2jar:$PATH"

# Verify installation
d2j-dex2jar --help
```

After installation, the system expects either `d2j-dex2jar` or `d2j-dex2jar.sh` to be available in `$PATH`.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:130-165]()

---

### Integration with Decompilation Workflow

The decompilation script [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:152-161]() implements automatic detection of the `dex2jar` command:

```bash
find_dex2jar() {
  if command -v d2j-dex2jar &>/dev/null; then
    echo "d2j-dex2jar"
  elif command -v d2j-dex2jar.sh &>/dev/null; then
    echo "d2j-dex2jar.sh"
  else
    return 1
  fi
}
```

When Fernflower is selected as the decompilation engine for APK or AAR files, the script performs the following sequence [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-220]():

**DEX→JAR Conversion Pipeline**

```mermaid
sequenceDiagram
    participant Script as decompile.sh
    participant Detector as find_dex2jar()
    participant D2J as d2j-dex2jar
    participant FS as File System
    participant FF as Fernflower

    Script->>Script: User selects --engine fernflower
    Script->>Script: Input is APK or AAR
    
    Script->>Detector: Locate dex2jar binary
    alt d2j-dex2jar found
        Detector-->>Script: Return "d2j-dex2jar"
    else d2j-dex2jar.sh found
        Detector-->>Script: Return "d2j-dex2jar.sh"
    else Not found
        Detector-->>Script: Error: dex2jar required
        Script->>Script: Exit with error
    end
    
    Script->>FS: Create output directory
    Script->>D2J: d2j-dex2jar -f -o converted.jar input.apk
    D2J->>D2J: Extract DEX from APK
    D2J->>D2J: Convert DEX → JVM bytecode
    D2J->>FS: Write converted JAR
    
    Script->>FF: java -jar fernflower.jar converted.jar output/
    FF->>FS: Decompiled Java sources
    
    Script->>FS: Clean up converted.jar
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:152-161](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-220]()

The conversion logic creates an intermediate JAR file [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:213-220]():

```bash
echo "Converting $ext_lower to JAR with dex2jar..."
local converted_jar="$out_dir/${BASENAME}-dex2jar.jar"
"$d2j" -f -o "$converted_jar" "$INPUT_FILE_ABS" 2>&1 || true
if [[ ! -f "$converted_jar" ]]; then
  echo "Error: dex2jar conversion failed." >&2
  return 1
fi
jar_to_decompile="$converted_jar"
```

This intermediate JAR is automatically cleaned up after Fernflower completes [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:251-254]().

---

### Command-Line Usage

The `d2j-dex2jar` tool accepts the following key options:

| Option | Description | Usage |
|--------|-------------|-------|
| `-f` | Force overwrite existing output | Always used in scripts |
| `-o <file>` | Specify output JAR path | Required |
| `--not-handle-exception` | Do not handle exceptions | For debugging conversion issues |

**Direct Usage Examples**:

```bash
# Convert APK to JAR
d2j-dex2jar -f -o output.jar app.apk

# Convert standalone DEX file
d2j-dex2jar -f -o classes.jar classes.dex

# Then decompile with Fernflower
java -jar vineflower.jar output.jar decompiled/
```

**Common Failure Modes**:

| Error | Cause | Solution |
|-------|-------|----------|
| `ZipException` | Malformed APK structure | Try `jadx` instead, which is more robust |
| `OutOfMemoryError` | Large APK (>100MB) | Increase JVM heap: `JAVA_OPTS="-Xmx4g" d2j-dex2jar ...` |
| `com.googlecode.dex2jar.DexException` | Unsupported DEX opcode | Check if APK uses newer Android SDK features |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:156-164]()

---

## apktool: Resource Decoder

### Purpose

`apktool` specializes in decoding Android resources (XML layouts, drawables, strings) that `jadx` sometimes fails to process correctly. While `jadx` includes built-in resource decoding, `apktool` provides a more reliable fallback for edge cases.

**When to Use apktool**:
- XML layouts contain binary attributes that jadx doesn't decode
- String resources are corrupted in jadx output
- You need to rebuild/repackage the APK after modifications
- Resource analysis is the primary goal (code decompilation not needed)

### Installation

| Platform | Command |
|----------|---------|
| **Ubuntu/Debian** | `sudo apt install apktool` |
| **macOS** | `brew install apktool` |
| **Manual** | See [apktool.org/docs/install](https://apktool.org/docs/install) |

### Usage

```bash
# Decode APK (resources + smali code)
apktool d app.apk -o app-decoded/

# Output structure:
# app-decoded/
#   AndroidManifest.xml    (decoded to readable XML)
#   res/                   (all resources)
#     layout/              (XML layouts)
#     values/              (strings, colors, etc.)
#     drawable/            (images)
#   smali/                 (Dalvik assembly, not Java)
```

**apktool vs jadx Resources**:

```mermaid
graph LR
    APK["APK File"]
    
    subgraph "jadx Path"
        JADX["jadx"]
        JadxRes["output/resources/<br/>Decoded resources"]
        JadxSrc["output/sources/<br/>Java source"]
    end
    
    subgraph "apktool Path"
        Apktool["apktool"]
        ApktoolRes["output/res/<br/>Decoded resources"]
        ApktoolSmali["output/smali/<br/>Smali assembly"]
    end
    
    APK --> JADX
    APK --> Apktool
    
    JADX --> JadxRes
    JADX --> JadxSrc
    
    Apktool --> ApktoolRes
    Apktool --> ApktoolSmali
    
    Note1["Prefer for: Standard analysis"]
    Note2["Prefer for: Resource-focused,<br/>or jadx resource failures"]
    
    JADX -.-> Note1
    Apktool -.-> Note2
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:170-182]()

---

## adb: Android Debug Bridge

### Purpose

`adb` (Android Debug Bridge) enables communication with Android devices and emulators. Its primary use in reverse engineering is **extracting APK files** directly from installed applications.

### Installation

| Platform | Command | Package Contents |
|----------|---------|------------------|
| **Ubuntu/Debian** | `sudo apt install adb` | Standalone adb |
| **macOS** | `brew install android-platform-tools` | adb + fastboot + other tools |
| **Manual** | Download Android SDK Platform Tools | Full SDK suite |

### Pulling APKs from Devices

The typical workflow for extracting an installed application:

**APK Extraction Workflow**

```mermaid
sequenceDiagram
    participant User
    participant ADB as adb
    participant Device as Android Device
    participant FS as Local Filesystem
    
    User->>ADB: adb devices
    ADB->>Device: Query connected devices
    Device-->>ADB: Device ID list
    ADB-->>User: List of connected devices
    
    User->>ADB: adb shell pm list packages | grep keyword
    ADB->>Device: Query installed packages
    Device-->>ADB: Package list
    ADB-->>User: Matching package names
    
    User->>ADB: adb shell pm path com.example.app
    ADB->>Device: Query APK installation path
    Device-->>ADB: /data/app/.../base.apk
    ADB-->>User: APK path
    
    User->>ADB: adb pull /data/app/.../base.apk app.apk
    ADB->>Device: Request file transfer
    Device->>ADB: Transfer APK bytes
    ADB->>FS: Write app.apk
    ADB-->>User: Transfer complete
    
    User->>User: decompile.sh app.apk
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:184-207]()

### Command Reference

The setup guide [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:196-207]() provides this command sequence:

```bash
# 1. Ensure device is connected
adb devices
# Expected output:
# List of devices attached
# emulator-5554   device

# 2. Find package name (example: searching for Twitter)
adb shell pm list packages | grep twitter
# Output: package:com.twitter.android

# 3. Get APK installation path
adb shell pm path com.twitter.android
# Output: package:/data/app/com.twitter.android-xxxx/base.apk

# 4. Pull APK to local filesystem
adb pull /data/app/com.twitter.android-xxxx/base.apk ./twitter.apk
# Output: /data/app/.../base.apk: 1 file pulled, 0 skipped. 45.2 MB/s

# 5. Decompile the pulled APK
decompile.sh twitter.apk
```

**Common Scenarios**:

| Use Case | Commands |
|----------|----------|
| List all packages | `adb shell pm list packages` |
| Find system apps | `adb shell pm list packages -s` |
| Find third-party apps | `adb shell pm list packages -3` |
| Get app data directory | `adb shell pm path <package>` |
| Pull split APKs | `adb pull /data/app/<package>-xxx/` (pulls entire directory) |

### Split APKs and App Bundles

Modern Android apps may be distributed as **App Bundles**, resulting in multiple split APKs on the device:

```bash
# App bundle installation shows multiple APKs
adb shell pm path com.example.app
# Output:
# package:/data/app/com.example.app-xxx/base.apk
# package:/data/app/com.example.app-xxx/split_config.en.apk
# package:/data/app/com.example.app-xxx/split_config.xxhdpi.apk

# Pull all splits at once
adb pull /data/app/com.example.app-xxx/ ./app-splits/

# These can be repackaged into XAPK format for decompilation
# (manual process - create manifest.json and zip all APKs)
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:196-207]()

---

## Tool Dependencies and Conditional Requirements

The following diagram shows the dependency relationships between tools and when each is required:

**Tool Dependency Matrix**

```mermaid
graph TB
    subgraph "Always Required"
        Java["Java JDK 17+"]
    end
    
    subgraph "Primary Decompilers"
        JADX["jadx<br/>(Required for default workflow)"]
        Fernflower["Fernflower/Vineflower<br/>(Optional alternative)"]
    end
    
    subgraph "Conditional Dependencies"
        Dex2Jar["dex2jar<br/>(Required ONLY for<br/>Fernflower + APK/AAR)"]
    end
    
    subgraph "Optional Enhancements"
        Apktool["apktool<br/>(Resource fallback)"]
        ADB["adb<br/>(Device extraction)"]
    end
    
    Java -.->|"runtime"| JADX
    Java -.->|"runtime"| Fernflower
    Java -.->|"runtime"| Dex2Jar
    
    Fernflower -.->|"when input is APK/AAR"| Dex2Jar
    
    JADX -.->|"alternative to"| Apktool
    
    ADB -.->|"feeds APK to"| JADX
    ADB -.->|"feeds APK to"| Fernflower
    
    style Java fill:#f9f9f9
    style JADX fill:#f9f9f9
    style Dex2Jar fill:#e8e8e8
```

The dependency verification script [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh]() categorizes tools as:

- **Required**: Java, jadx
- **Optional**: Fernflower, dex2jar, apktool, adb

If optional tools are missing, the workflow proceeds in degraded mode with limited capabilities.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:1-222](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Troubleshooting Common Issues

The setup guide [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:213-222]() documents common failure modes:

| Problem | Tool | Solution |
|---------|------|----------|
| `dex2jar: command not found` | dex2jar | Ensure `~/dex2jar` is in `$PATH`, or use `brew install dex2jar` |
| `ZipException` during conversion | dex2jar | APK has non-standard structure; use `jadx` instead |
| `device unauthorized` | adb | Accept "Allow USB debugging" prompt on device |
| `device offline` | adb | Reconnect device, run `adb kill-server && adb start-server` |
| Smali instead of Java output | apktool | Expected behavior; apktool produces Dalvik assembly, not Java |
| Resources not decoded properly | jadx | Try `apktool d app.apk` as fallback |

**dex2jar Conversion Failures**:

When `dex2jar` fails, the decompilation script [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:215-219]() attempts conversion but allows the workflow to continue:

```bash
"$d2j" -f -o "$converted_jar" "$INPUT_FILE_ABS" 2>&1 || true
if [[ ! -f "$converted_jar" ]]; then
  echo "Error: dex2jar conversion failed." >&2
  return 1
fi
```

The `|| true` prevents immediate script termination, but the subsequent check ensures the workflow fails gracefully if the JAR was not produced.

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/setup-guide.md:213-222](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:213-220]()

---

# Page: Analysis Techniques

# Analysis Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md)

</details>



## Purpose and Scope

This page provides an overview of techniques for extracting meaningful information from decompiled Android applications. After decompilation (Phase 2), the system applies three progressive analysis phases to understand the application's structure, trace execution flows, and document API endpoints. These techniques transform raw Java source code into actionable documentation and insights.

For detailed instructions on specific analysis methods:
- **API endpoint discovery patterns**: See [API Extraction Patterns](#7.1)
- **Execution flow tracing methods**: See [Call Flow Analysis](#7.2)
- **Handling obfuscated applications**: See [Working with Obfuscated Code](#7.3)

For tool-specific usage and decompilation options, see [Tool Dependencies](#6).

---

## The Three Analysis Phases

The system implements a three-phase analysis workflow as defined in [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](), building progressively from static structure to dynamic behavior:

| Phase | Name | Input | Output | Automation |
|-------|------|-------|--------|------------|
| **Phase 3** | Structure Analysis | `AndroidManifest.xml`, package hierarchy | Architecture summary, component catalog | Manual inspection |
| **Phase 4** | Call Flow Tracing | Entry points, lifecycle methods, DI bindings | Execution path documentation | Manual tracing |
| **Phase 5** | API Extraction | Retrofit interfaces, OkHttp calls, URL strings | API endpoint documentation | Automated via `find-api-calls.sh` |

```mermaid
graph TB
    DecompiledCode["Decompiled Java Source<br/>output/sources/"]
    
    subgraph Phase3["Phase 3: Structure Analysis"]
        Manifest["AndroidManifest.xml<br/>Component declarations"]
        Packages["Package Structure<br/>com.example.app.*"]
        Architecture["Architecture Patterns<br/>MVVM, Repository, etc."]
    end
    
    subgraph Phase4["Phase 4: Call Flow Tracing"]
        EntryPoints["Entry Points<br/>Activity.onCreate()"]
        Lifecycle["Lifecycle Methods<br/>onResume(), onViewCreated()"]
        DIBindings["DI Bindings<br/>@Inject, @Provides"]
        NetworkLayer["Network Layer<br/>Retrofit, OkHttp"]
    end
    
    subgraph Phase5["Phase 5: API Extraction"]
        RetrofitAnnotations["@GET, @POST, @PUT<br/>Retrofit annotations"]
        OkHttpPatterns["Request.Builder<br/>OkHttp patterns"]
        HardcodedURLs["Hardcoded URLs<br/>String literals"]
        AuthHeaders["Authorization Headers<br/>Interceptors"]
    end
    
    subgraph Outputs["Analysis Outputs"]
        ArchSummary["Architecture Summary<br/>Components, patterns"]
        CallFlowDocs["Call Flow Maps<br/>UI → ViewModel → API"]
        APIDocs["API Documentation<br/>Endpoints, methods, params"]
    end
    
    DecompiledCode --> Phase3
    DecompiledCode --> Phase4
    DecompiledCode --> Phase5
    
    Manifest --> Architecture
    Packages --> Architecture
    
    EntryPoints --> Lifecycle
    Lifecycle --> DIBindings
    DIBindings --> NetworkLayer
    
    RetrofitAnnotations --> APIDocs
    OkHttpPatterns --> APIDocs
    HardcodedURLs --> APIDocs
    AuthHeaders --> APIDocs
    
    Architecture --> ArchSummary
    NetworkLayer --> CallFlowDocs
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md]()

---

## Analysis Strategy: From Static to Dynamic

Analysis progresses from static structure to dynamic behavior, each phase building on the previous:

### Phase 3: Structure Analysis (Manual)

Examines the application's static organization to understand its architectural components:

1. **Manifest inspection**: Identify declared Activities, Services, BroadcastReceivers, ContentProviders
2. **Package surveying**: Map the package structure (`com.example.app.ui`, `.data`, `.domain`)
3. **Architecture detection**: Recognize MVVM, MVP, Clean Architecture, or other patterns
4. **Component cataloging**: Document Activities, Fragments, ViewModels, Repositories

**Key files examined:**
- `output/resources/AndroidManifest.xml` - Component declarations
- `output/sources/com/example/app/` - Package hierarchy

```mermaid
graph LR
    AndroidManifest["AndroidManifest.xml"]
    
    subgraph Components["Component Types"]
        Activities["Activities<br/>UI screens"]
        Services["Services<br/>Background tasks"]
        Receivers["BroadcastReceivers<br/>System events"]
        Providers["ContentProviders<br/>Data sharing"]
    end
    
    subgraph Packages["Package Organization"]
        UIPackage["ui/<br/>Presentation layer"]
        DataPackage["data/<br/>Data sources"]
        DomainPackage["domain/<br/>Business logic"]
        DIPackage["di/<br/>Dependency injection"]
    end
    
    subgraph ArchPattern["Architecture Patterns"]
        MVVM["MVVM<br/>ViewModel + LiveData"]
        Repository["Repository Pattern<br/>Data abstraction"]
        CleanArch["Clean Architecture<br/>Use cases"]
    end
    
    AndroidManifest --> Components
    Components --> Packages
    Packages --> ArchPattern
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:1-30]()

---

### Phase 4: Call Flow Tracing (Manual)

Traces execution paths from user interactions to network requests:

1. **Entry point identification**: Find launcher Activities, deep link handlers
2. **Lifecycle tracing**: Follow `onCreate()` → `onResume()` → UI initialization
3. **Event handler mapping**: Locate click listeners, navigation actions
4. **Dependency resolution**: Trace DI injections (`@Inject`, `@Provides`) to find implementations
5. **Network layer mapping**: Connect UI actions to API calls

**Common lifecycle methods searched:**
- `onCreate()`, `onResume()`, `onStart()`, `onPause()`, `onDestroy()`
- `onViewCreated()`, `onCreateView()` (Fragments)
- `onBind()`, `onStartCommand()` (Services)

```mermaid
graph TD
    LauncherActivity["LauncherActivity<br/>android:name in manifest"]
    
    OnCreate["onCreate()<br/>Lifecycle entry"]
    SetContentView["setContentView()<br/>Layout inflation"]
    FindViews["findViewById()<br/>View references"]
    ClickListener["setOnClickListener()<br/>Event handler"]
    
    ViewModel["LoginViewModel<br/>@HiltViewModel"]
    Repository["AuthRepository<br/>@Inject"]
    ApiService["ApiService<br/>Retrofit interface"]
    
    HTTPRequest["@POST('auth/login')<br/>Network call"]
    
    LauncherActivity --> OnCreate
    OnCreate --> SetContentView
    SetContentView --> FindViews
    FindViews --> ClickListener
    
    ClickListener --> ViewModel
    ViewModel --> Repository
    Repository --> ApiService
    ApiService --> HTTPRequest
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:32-67]()

---

### Phase 5: API Extraction (Automated)

Uses pattern matching to discover and document HTTP API endpoints:

1. **Retrofit interface scanning**: Search for `@GET`, `@POST`, `@PUT`, `@DELETE`, `@PATCH` annotations
2. **OkHttp direct call detection**: Find `Request.Builder`, `.url()`, `.post()` patterns
3. **Legacy HTTP identification**: Locate `HttpURLConnection`, `HttpsURLConnection` usage
4. **Base URL extraction**: Find `BASE_URL`, `API_URL`, `baseUrl()` constants
5. **Authentication analysis**: Identify interceptors, auth headers, API keys

The [scripts/find-api-calls.sh]() script automates this phase using grep patterns from [references/api-extraction-patterns.md]().

**Retrofit annotations searched:**

| Annotation | Purpose | Example |
|------------|---------|---------|
| `@GET` | HTTP GET request | `@GET("users/{id}")` |
| `@POST` | HTTP POST request | `@POST("auth/login")` |
| `@PUT` | HTTP PUT request | `@PUT("users/{id}")` |
| `@DELETE` | HTTP DELETE request | `@DELETE("users/{id}")` |
| `@Path` | URL path parameter | `@Path("id") String userId` |
| `@Query` | URL query parameter | `@Query("page") int page` |
| `@Body` | Request body | `@Body LoginRequest request` |
| `@Header` | HTTP header | `@Header("Authorization") String token` |

```mermaid
graph TB
    subgraph RetrofitInterface["Retrofit Interface<br/>(ApiService.java)"]
        GetAnnotation["@GET('users/{id}')<br/>HTTP method"]
        PathParam["@Path('id')<br/>URL parameter"]
        QueryParam["@Query('page')<br/>Query string"]
        BodyParam["@Body LoginRequest<br/>Request payload"]
    end
    
    subgraph OkHttpDirect["OkHttp Direct Usage<br/>(NetworkClient.java)"]
        RequestBuilder["Request.Builder()<br/>Request construction"]
        URLMethod[".url('https://...')<br/>Endpoint URL"]
        PostMethod[".post(body)<br/>HTTP method"]
        HeaderMethod[".addHeader('Auth')<br/>Headers"]
    end
    
    subgraph BaseURLConfig["Base URL Configuration<br/>(Constants.java)"]
        BaseURLConst["BASE_URL<br/>String constant"]
        RetrofitBuilder["Retrofit.Builder()<br/>Client setup"]
        Interceptors["addInterceptor()<br/>Auth headers"]
    end
    
    subgraph Documentation["Generated API Docs"]
        EndpointDoc["GET /users/{id}<br/>Endpoint signature"]
        ParamsDoc["Parameters:<br/>id (path), page (query)"]
        AuthDoc["Authorization:<br/>Bearer token"]
    end
    
    RetrofitInterface --> Documentation
    OkHttpDirect --> Documentation
    BaseURLConfig --> Documentation
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh]()

---

## grep Command Reference

The analysis techniques rely heavily on pattern matching using `grep`. The following table summarizes key search patterns:

| Goal | Pattern | Example Command |
|------|---------|-----------------|
| Retrofit HTTP methods | `@GET\|@POST\|@PUT\|@DELETE\|@PATCH` | `grep -rn '@GET\|@POST' sources/` |
| Retrofit parameters | `@Query\|@Path\|@Body\|@Header` | `grep -rn '@Query\|@Body' sources/` |
| OkHttp requests | `Request\.Builder\|\.url(\|\.post(` | `grep -rn 'Request.Builder' sources/` |
| Lifecycle methods | `onCreate\|onResume\|onStart` | `grep -rn 'onCreate\|onResume' sources/` |
| Click handlers | `setOnClickListener\|onClick` | `grep -rn 'setOnClickListener' sources/` |
| DI annotations | `@Inject\|@Provides\|@Module` | `grep -rn '@Inject\|@Provides' sources/` |
| Base URLs | `BASE_URL\|API_URL\|SERVER_URL` | `grep -rni 'BASE_URL' sources/` |
| API keys | `API_KEY\|CLIENT_SECRET\|TOKEN` | `grep -rni 'API_KEY\|SECRET' sources/` |
| Hardcoded URLs | `"https\?://[^"]*"` | `grep -rn '"https\?://[^"]*"' sources/` |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:10-23](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:48-125]()

---

## Reading Decompiled Code

Decompiled Java code differs from original source code in several ways. Understanding these differences enables more effective analysis:

### Code Characteristics

**Preserved elements:**
- String literals (URLs, error messages, log tags)
- Android framework class names (`Activity`, `Fragment`, `Intent`)
- Third-party library public APIs (Retrofit annotations, OkHttp classes)
- Manifest-declared component names
- Resource IDs (`R.id.button_login`, `R.layout.activity_main`)

**Modified elements:**
- Generic type information may be erased
- Local variable names become `var1`, `var2`, etc.
- Some control flow may be restructured (switch → if-else)
- Try-catch blocks may be reorganized
- Lambda expressions may become anonymous classes

**Variable naming patterns:**

| Pattern | Meaning |
|---------|---------|
| `var1`, `var2` | Local variables |
| `this.field` | Instance field access |
| `paramString`, `paramInt` | Method parameters |
| `label123:` | Control flow labels (goto targets) |

### jadx Decompilation Quality

The `jadx` decompiler produces different output quality depending on options:

```bash
# Standard decompilation
jadx app.apk -d output/

# With deobfuscation (better variable names)
jadx app.apk -d output/ --deobf

# Skip resources (faster for large APKs)
jadx app.apk -d output/ --no-res

# Export deobfuscation map
jadx app.apk -d output/ --deobf --deobf-map-file deobf-mapping.txt
```

The `--deobf` flag generates more readable names:
- `class a` → `class ClassA`
- `void a()` → `void methodA()`
- `int b` → `int fieldB`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md]()

---

## Handling Obfuscated Applications

ProGuard and R8 obfuscators rename classes, methods, and fields to short identifiers. However, certain elements remain readable, serving as anchors for analysis.

### Obfuscation Impact Table

| Element | Obfuscated? | Why? |
|---------|-------------|------|
| Class names | ✅ Yes | Internal classes: `a`, `b`, `c` |
| Method names | ✅ Yes | Private/internal methods: `a()`, `b()` |
| Field names | ✅ Yes | Private fields: `a`, `b` |
| String literals | ❌ No | Hardcoded in bytecode |
| Android framework classes | ❌ No | Must match system APIs |
| Manifest component names | ❌ No | Must match declarations |
| Retrofit annotations | ❌ No | Library public API |
| OkHttp builder methods | ❌ No | Library public API |
| Resource IDs | ❌ No | XML references |
| Package names | Partially | Top-level often kept |

### Analysis Strategy for Obfuscated Code

```mermaid
graph TD
    ObfuscatedApp["Obfuscated Application<br/>class a, method b()"]
    
    subgraph Anchors["Readable Anchors"]
        Strings["String Literals<br/>'https://api.example.com'"]
        FrameworkClasses["Framework Classes<br/>Activity, Fragment"]
        Annotations["Library Annotations<br/>@GET, @POST"]
        ManifestNames["Manifest Entries<br/>com.example.LoginActivity"]
    end
    
    subgraph Tracing["Reverse Tracing"]
        FindURL["grep for URL<br/>Find in class 'a'"]
        CheckClass["Examine class 'a'<br/>Has @POST annotation"]
        FindUsage["grep for 'class a'<br/>Used by class 'b'"]
        IdentifyRepo["Class 'b' has Repository pattern<br/>Used by ViewModel"]
    end
    
    subgraph Deobf["Deobfuscation Tools"]
        JADXDeobf["jadx --deobf<br/>Generate readable names"]
        CrossRef["Cross-reference<br/>Manifest + strings"]
        PatternMatch["Pattern matching<br/>Retrofit.create(X.class)"]
    end
    
    ObfuscatedApp --> Anchors
    Anchors --> Tracing
    Tracing --> Deobf
    
    Deobf --> Documented["Documented Call Flow<br/>LoginActivity → ViewModel<br/>→ Repository → API"]
```

**Example workflow:**

1. Search for recognizable string: `grep -rn '"auth/login"' sources/` → Found in `class c.a.b.d`
2. Examine `c.a.b.d`: Contains `@POST("auth/login")` → Retrofit interface
3. Search for usage: `grep -rn 'c.a.b.d' sources/` → Used by `class c.a.b.f`
4. Examine `c.a.b.f`: Calls `c.a.b.d.login()` → Repository pattern
5. Search for usage: `grep -rn 'c.a.b.f' sources/` → Injected into `LoginViewModel`
6. Result: `LoginActivity → LoginViewModel → AuthRepository → ApiService`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:129-165]()

---

## Integration with Workflow Phases

The analysis techniques integrate with the five-phase workflow defined in [SKILL.md]():

```mermaid
graph LR
    subgraph Phase1["Phase 1<br/>Dependencies"]
        CheckTools["check-deps.sh"]
    end
    
    subgraph Phase2["Phase 2<br/>Decompilation"]
        Decompile["decompile.sh<br/>jadx/fernflower"]
    end
    
    subgraph Phase3["Phase 3<br/>Structure"]
        Manifest["Read manifest"]
        Packages["Survey packages"]
        Patterns["Detect patterns"]
    end
    
    subgraph Phase4["Phase 4<br/>Call Flow"]
        EntryPts["Find entry points"]
        Trace["Trace lifecycle"]
        DI["Follow DI"]
    end
    
    subgraph Phase5["Phase 5<br/>API Extraction"]
        FindAPIs["find-api-calls.sh<br/>Grep patterns"]
    end
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    
    Phase3 -.->|"Informs"| Phase4
    Phase4 -.->|"Informs"| Phase5
```

**Analysis outputs inform subsequent phases:**
- Structure analysis identifies components to trace in Phase 4
- Call flow analysis reveals network layers to document in Phase 5
- API extraction validates findings from call flow tracing

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md]()

---

## Documentation Templates

### Architecture Summary Template

```markdown
## Architecture Overview

**Pattern**: MVVM (Model-View-ViewModel)

**Components**:
- Activities: 15 (LauncherActivity, LoginActivity, ...)
- Fragments: 28
- Services: 3 (SyncService, NotificationService, ...)
- ViewModels: 12
- Repositories: 5

**Dependency Injection**: Hilt

**Network Layer**: Retrofit + OkHttp

**Package Structure**:
- `com.example.app.ui` - Presentation layer (Activities, Fragments, ViewModels)
- `com.example.app.data` - Data layer (Repositories, DataSources, API)
- `com.example.app.domain` - Business logic (Use cases, Models)
- `com.example.app.di` - Dependency injection modules
```

### Call Flow Documentation Template

```markdown
## User Login Flow

**Entry Point**: `LoginActivity.onCreate()`

**Call Chain**:
1. `LoginActivity.onCreate()` [LoginActivity.java:45]
2. → `button.setOnClickListener()` [LoginActivity.java:67]
3. → `loginViewModel.login(email, password)` [LoginViewModel.java:32]
4. → `authRepository.login(email, password)` [AuthRepository.java:28]
5. → `apiService.login(request)` [ApiService.java:15]
6. → HTTP POST to `https://api.example.com/v1/auth/login`

**Dependency Injection**:
- `LoginViewModel` injected via `@HiltViewModel`
- `AuthRepository` injected via `@Inject` constructor
- `ApiService` provided by `NetworkModule.provideApiService()`
```

### API Endpoint Documentation Template

```markdown
### `POST /auth/login`

- **Source**: `com.example.app.data.api.ApiService` [ApiService.java:15]
- **Base URL**: `https://api.example.com/v1`
- **Full URL**: `https://api.example.com/v1/auth/login`
- **Headers**:
  - `Content-Type: application/json`
  - `X-API-Version: 2.0`
- **Request body**: `LoginRequest { email: String, password: String }`
- **Response type**: `ApiResponse<LoginResponse>`
- **Authentication**: None (login endpoint)
- **Called from**: `LoginViewModel.login()` [LoginViewModel.java:32]
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]()

---

## Tool Support

The analysis techniques use the following tools and scripts:

| Tool | Purpose | Phase | Automation |
|------|---------|-------|------------|
| `grep` | Pattern matching | 3, 4, 5 | Manual + scripted |
| `find-api-calls.sh` | API extraction | 5 | Automated |
| jadx GUI | Visual code browsing | 3, 4 | Manual |
| Text editor | Manual inspection | 3, 4 | Manual |
| jadx `--deobf` | Name improvement | 2, 3, 4 | Automated |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]()

---

## Next Steps

After completing analysis:
- For API-specific extraction techniques: See [API Extraction Patterns](#7.1)
- For detailed call flow tracing methods: See [Call Flow Analysis](#7.2)
- For obfuscation handling strategies: See [Working with Obfuscated Code](#7.3)
- For the complete workflow context: See [Five-Phase Workflow](#4)

---

# Page: API Extraction Patterns

# API Extraction Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md)

</details>



## Purpose and Scope

This document provides comprehensive patterns and techniques for identifying HTTP API endpoints in decompiled Android applications. It covers grep-based pattern matching strategies for common Android networking libraries, documentation templates for discovered APIs, and a systematic search workflow.

This page focuses on the **automated discovery** of API endpoints through pattern matching. For manual code tracing from UI components to network calls, see [Call Flow Analysis](#7.2). For strategies when dealing with obfuscated networking code, see [Working with Obfuscated Code](#7.3).

The patterns documented here are implemented in [find-api-calls.sh](#5.4) and referenced throughout [Phase 5: API Extraction and Documentation](#4.5) of the workflow.

---

## Overview of Android Networking Libraries

Android applications use several HTTP client libraries, each with distinct code patterns that enable automated detection. The decompiled source code retains these structural patterns even when obfuscated, making grep-based searches effective.

### Library Detection Priority

```mermaid
graph TB
    Start["Start API<br/>Extraction"]
    
    CheckRetrofit["grep '@GET|@POST'<br/>Retrofit annotations"]
    CheckOkHttp["grep 'Request.Builder'<br/>OkHttp direct usage"]
    CheckVolley["grep 'StringRequest'<br/>Volley library"]
    CheckLegacy["grep 'HttpURLConnection'<br/>Legacy HTTP"]
    CheckWebView["grep 'loadUrl'<br/>WebView hybrid"]
    CheckHardcoded["grep 'https://'<br/>Hardcoded URLs"]
    
    RetrofitFound{"Retrofit<br/>interfaces<br/>found?"}
    OkHttpFound{"OkHttp<br/>calls<br/>found?"}
    VolleyFound{"Volley<br/>requests<br/>found?"}
    LegacyFound{"HttpURLConnection<br/>found?"}
    WebViewFound{"WebView<br/>found?"}
    
    DocRetrofit["Document Retrofit endpoints<br/>Extract @Path, @Query, @Body"]
    DocOkHttp["Document OkHttp calls<br/>Trace Request.Builder chains"]
    DocVolley["Document Volley requests<br/>Extract URL constructor args"]
    DocLegacy["Document legacy HTTP<br/>Trace setRequestMethod calls"]
    DocWebView["Document WebView APIs<br/>Check JavaScript bridges"]
    DocHardcoded["Document hardcoded URLs<br/>Identify one-off calls"]
    
    CheckInterceptors["Search for Interceptors<br/>Extract auth patterns"]
    CheckBaseURL["Search BASE_URL constants<br/>Reconstruct full URLs"]
    
    Complete["Generate API<br/>Documentation"]
    
    Start --> CheckRetrofit
    CheckRetrofit --> RetrofitFound
    RetrofitFound -->|Yes| DocRetrofit
    RetrofitFound -->|No| CheckOkHttp
    DocRetrofit --> CheckInterceptors
    
    CheckOkHttp --> OkHttpFound
    OkHttpFound -->|Yes| DocOkHttp
    OkHttpFound -->|No| CheckVolley
    DocOkHttp --> CheckInterceptors
    
    CheckVolley --> VolleyFound
    VolleyFound -->|Yes| DocVolley
    VolleyFound -->|No| CheckLegacy
    DocVolley --> CheckBaseURL
    
    CheckLegacy --> LegacyFound
    LegacyFound -->|Yes| DocLegacy
    LegacyFound -->|No| CheckWebView
    DocLegacy --> CheckBaseURL
    
    CheckWebView --> WebViewFound
    WebViewFound -->|Yes| DocWebView
    WebViewFound -->|No| CheckHardcoded
    DocWebView --> CheckBaseURL
    
    CheckHardcoded --> DocHardcoded
    
    CheckInterceptors --> CheckBaseURL
    CheckBaseURL --> Complete
    DocHardcoded --> Complete
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

## Retrofit Pattern Detection

Retrofit is the dominant HTTP client in modern Android applications. It uses Java annotations to declare API endpoints as interface methods, making it straightforward to identify through pattern matching.

### Retrofit Annotation Patterns

| Annotation Type | Purpose | Grep Pattern | Example |
|----------------|---------|--------------|---------|
| HTTP Methods | Define endpoint operation | `@GET\|@POST\|@PUT\|@DELETE\|@PATCH\|@HEAD` | `@GET("users/{id}")` |
| Path Parameters | Dynamic URL segments | `@Path` | `@Path("id") String userId` |
| Query Parameters | URL query strings | `@Query\|@QueryMap` | `@Query("page") int page` |
| Request Body | POST/PUT payloads | `@Body` | `@Body LoginRequest req` |
| Form Fields | Form-encoded data | `@Field\|@FieldMap` | `@Field("username") String user` |
| Multipart Data | File uploads | `@Part` | `@Part MultipartBody.Part file` |
| Headers | Custom HTTP headers | `@Header\|@HeaderMap\|@Headers` | `@Header("Auth") String token` |

### Retrofit Detection Commands

```bash
# Primary search: HTTP method annotations
grep -rn '@GET\|@POST\|@PUT\|@DELETE\|@PATCH\|@HEAD' sources/

# Parameter annotations for endpoint details
grep -rn '@Query\|@QueryMap\|@Path\|@Body\|@Field\|@FieldMap\|@Part\|@Header\|@HeaderMap' sources/

# Static headers configuration
grep -rn '@Headers' sources/

# Base URL configuration (critical for full URL reconstruction)
grep -rn 'baseUrl\|\.baseUrl(' sources/
```

### Retrofit Code Pattern Mapping

```mermaid
graph LR
    subgraph "Decompiled Source Code"
        InterfaceDecl["public interface ApiService"]
        MethodAnnot["@GET(&quot;users/{id}&quot;)"]
        MethodSig["Call&lt;User&gt; getUser("]
        PathParam["@Path(&quot;id&quot;) String userId"]
        HeadersAnnot["@Headers({&quot;Content-Type: application/json&quot;})"]
        BaseURL["Retrofit.Builder()<br/>.baseUrl(&quot;https://api.example.com/v1&quot;)"]
    end
    
    subgraph "Extracted API Documentation"
        HTTPMethod["HTTP Method: GET"]
        Endpoint["Endpoint: /users/{id}"]
        PathVars["Path Vars: id (String)"]
        StaticHeaders["Headers: Content-Type"]
        FullURL["Full URL: https://api.example.com/v1/users/{id}"]
    end
    
    InterfaceDecl -.->|"identifies service boundary"| InterfaceDecl
    MethodAnnot -->|"extracts"| HTTPMethod
    MethodAnnot -->|"extracts"| Endpoint
    PathParam -->|"extracts"| PathVars
    HeadersAnnot -->|"extracts"| StaticHeaders
    BaseURL -->|"combines with endpoint"| FullURL
    MethodSig -.->|"extracts response type"| FullURL
```

### Example Retrofit Interface

The decompiled code pattern at [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:26-36]() shows a typical structure:

```java
public interface ApiService {
    @GET("users/{id}")
    Call<User> getUser(@Path("id") String userId);

    @POST("auth/login")
    @Headers({"Content-Type: application/json"})
    Call<LoginResponse> login(@Body LoginRequest request);
}
```

**Extraction checklist for each method:**
- HTTP method (GET, POST, etc.)
- Path template with parameter placeholders
- Path parameter names and types
- Query parameter names and types
- Request body type
- Response type (generic parameter of `Call<T>`)
- Static headers from `@Headers` annotation

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:5-38]()

---

## OkHttp Pattern Detection

OkHttp is used both standalone and as Retrofit's underlying transport layer. Direct OkHttp usage involves imperative request building rather than declarative annotations.

### OkHttp Detection Commands

```bash
# Request construction
grep -rn 'Request\.Builder\|Request.Builder\|\.url(\|\.post(\|\.put(\|\.delete(\|\.patch(' sources/

# URL construction with query parameters
grep -rn 'HttpUrl\|\.addQueryParameter\|\.addPathSegment' sources/

# Interceptors (authentication and logging)
grep -rn 'Interceptor\|addInterceptor\|addNetworkInterceptor\|intercept(' sources/

# Execution patterns
grep -rn '\.execute()\|\.enqueue(' sources/
```

### OkHttp Code Constructs

| Construct | Code Pattern | Information Extracted |
|-----------|--------------|----------------------|
| URL specification | `.url("https://...")` | Complete endpoint URL |
| HTTP method | `.get()`, `.post(body)`, `.put(body)`, `.delete()` | Operation type |
| Query parameters | `HttpUrl.Builder().addQueryParameter("key", "val")` | Query string components |
| Headers | `.addHeader("Authorization", token)` | Custom headers |
| Request body | `RequestBody.create(json, mediaType)` | Payload type and content |
| Interceptors | `class AuthInterceptor implements Interceptor` | Auth schemes, common headers |

### Interceptor Pattern Analysis

Interceptors are particularly valuable for API documentation because they reveal:
- **Authentication schemes**: Bearer tokens, API keys, session cookies
- **Common headers**: User-Agent, Accept, Content-Type
- **Request/response transformations**: Compression, encryption

```mermaid
graph TB
    ClientBuilder["OkHttpClient.Builder()"]
    AddInterceptor[".addInterceptor(new AuthInterceptor())"]
    InterceptorClass["class AuthInterceptor implements Interceptor"]
    IntercetMethod["public Response intercept(Chain chain)"]
    OriginalRequest["Request original = chain.request()"]
    NewRequest["Request.Builder()<br/>.url(original.url())<br/>.addHeader(&quot;Authorization&quot;, token)"]
    
    ClientBuilder --> AddInterceptor
    AddInterceptor -.->|"references"| InterceptorClass
    InterceptorClass --> IntercetMethod
    IntercetMethod --> OriginalRequest
    IntercetMethod --> NewRequest
    
    NewRequest -.->|"reveals auth pattern"| AuthExtracted["Extracted: Bearer token auth<br/>Header: Authorization"]
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:40-56]()

---

## Volley Pattern Detection

Volley is a legacy Google networking library still found in older applications. Requests are created as class instances with URLs passed to constructors.

### Volley Detection Commands

```bash
grep -rn 'StringRequest\|JsonObjectRequest\|JsonArrayRequest\|Volley\.newRequestQueue\|RequestQueue' sources/
```

### Volley Request Classes

| Class | Purpose | URL Location | Parameter Location |
|-------|---------|--------------|-------------------|
| `StringRequest` | Plain text response | Constructor arg 2 | Override `getParams()` |
| `JsonObjectRequest` | JSON object response | Constructor arg 2 | Constructor arg 3 or override `getParams()` |
| `JsonArrayRequest` | JSON array response | Constructor arg 2 | Override `getParams()` |
| `ImageRequest` | Image downloads | Constructor arg 1 | N/A |

### Volley Code Pattern

```java
// Typical Volley request pattern
StringRequest request = new StringRequest(
    Request.Method.POST,
    "https://api.example.com/v1/auth/login",  // URL is constructor arg
    response -> { /* success */ },
    error -> { /* error */ }
) {
    @Override
    protected Map<String, String> getParams() {
        Map<String, String> params = new HashMap<>();
        params.put("username", username);
        params.put("password", password);
        return params;
    }
    
    @Override
    public Map<String, String> getHeaders() {
        Map<String, String> headers = new HashMap<>();
        headers.put("Content-Type", "application/x-www-form-urlencoded");
        return headers;
    }
};
```

**Key extraction points:**
- HTTP method: First constructor argument (`Request.Method.POST`)
- URL: Second constructor argument (string literal or variable)
- Parameters: Overridden `getParams()` method return value
- Headers: Overridden `getHeaders()` method return value

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:58-64]()

---

## Legacy HTTP Clients

### HttpURLConnection Pattern Detection

```bash
grep -rn 'HttpURLConnection\|HttpsURLConnection\|openConnection\|setRequestMethod\|setRequestProperty' sources/
```

HttpURLConnection represents Java's standard HTTP client API, commonly found in older apps or educational code. The imperative API requires multiple method calls to configure each request.

**Detection patterns:**
- `URL.openConnection()` casts to `HttpURLConnection`
- `setRequestMethod("GET")` or `setRequestMethod("POST")`
- `setRequestProperty("Header-Name", "value")` for headers
- `getOutputStream()` for writing request bodies
- `getInputStream()` for reading responses

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:66-70]()

---

## WebView-Based APIs

WebView-based applications use JavaScript bridges to communicate between web content and native code. API endpoints may be invoked via JavaScript rather than native HTTP clients.

### WebView Detection Commands

```bash
grep -rn 'loadUrl\|evaluateJavascript\|addJavascriptInterface\|WebViewClient\|shouldOverrideUrlLoading' sources/
```

### JavaScript Bridge Pattern

```mermaid
graph LR
    subgraph "Native Android Code"
        WebView["WebView.loadUrl(&quot;https://webapp.example.com&quot;)"]
        JSInterface["@JavascriptInterface<br/>public void callAPI(String endpoint)"]
        AddInterface["webView.addJavascriptInterface(bridge, &quot;Android&quot;)"]
    end
    
    subgraph "JavaScript Context"
        JSCall["Android.callAPI('/users/123')"]
        JSEndpoint["Endpoint passed from JS"]
    end
    
    subgraph "Native Network Call"
        NativeHTTP["OkHttp or Retrofit call<br/>triggered by bridge method"]
    end
    
    AddInterface -->|"exposes"| JSInterface
    JSCall -->|"invokes"| JSInterface
    JSInterface -->|"triggers"| NativeHTTP
```

**Key indicators:**
- `@JavascriptInterface` annotated methods can trigger API calls
- `WebViewClient.shouldOverrideUrlLoading()` may intercept custom URL schemes
- `evaluateJavascript()` calls may construct API requests dynamically
- Hybrid apps often pass authentication tokens from native to web context

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:72-78]()

---

## Hardcoded URLs and Secrets

Hardcoded strings provide the most direct evidence of API endpoints and often reveal sensitive information that should be secured.

### Detection Commands

```bash
# HTTP/HTTPS URLs
grep -rn '"https\?://[^"]*"' sources/

# API keys and authentication tokens
grep -rni 'api[_-]\?key\|api[_-]\?secret\|auth[_-]\?token\|bearer\|access[_-]\?token\|client[_-]\?secret' sources/

# Base URL constants
grep -rni 'BASE_URL\|API_URL\|SERVER_URL\|ENDPOINT\|API_BASE' sources/
```

### Common Constant Patterns

| Pattern Type | Example Code | Security Implication |
|--------------|--------------|---------------------|
| Base URL constant | `private static final String BASE_URL = "https://api.example.com/v1";` | Reveals API server address |
| API key literal | `request.addHeader("X-Api-Key", "sk_live_abc123...");` | Exposes authentication credential |
| Access token | `String TOKEN = "eyJhbGciOiJIUzI1NiIs...";` | Compromises user sessions |
| Client secret | `oauth.setClientSecret("client_secret_xyz");` | Breaks OAuth security model |
| Environment toggles | `boolean DEBUG = true; String url = DEBUG ? "http://dev..." : "https://prod...";` | May reveal staging endpoints |

**Critical findings to document:**
- Any API key or secret embedded in source code
- OAuth client secrets (should never be in mobile apps)
- JWT tokens or session identifiers
- Debug flags that switch between environments
- Commented-out URLs that may reveal test servers

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:80-91]()

---

## API Documentation Template

Each discovered endpoint should be documented using a consistent format that captures all relevant details for API reconstruction and security analysis.

### Standard Documentation Format

```markdown
### `METHOD /path/to/endpoint`

- **Source**: `com.example.app.api.ApiService` (file:line)
- **Base URL**: `https://api.example.com/v1`
- **Full URL**: `https://api.example.com/v1/path/to/endpoint`
- **Path parameters**: `id` (String)
- **Query parameters**: `page` (int), `limit` (int)
- **Headers**:
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Request body**: `LoginRequest { email: String, password: String }`
- **Response type**: `ApiResponse<User>`
- **Notes**: Called from `LoginActivity.onLoginClicked()`
```

### Template Field Descriptions

| Field | Required | Description |
|-------|----------|-------------|
| Method + Path | Yes | HTTP method and path template |
| Source | Yes | Fully qualified class name and file location |
| Base URL | If known | Root API URL (from constants or Retrofit builder) |
| Full URL | Yes | Complete URL with base + path |
| Path parameters | If present | Variable segments in URL path |
| Query parameters | If present | URL query string parameters |
| Headers | If present | Static headers from annotations or interceptors |
| Request body | If present | Data structure sent in POST/PUT/PATCH |
| Response type | If known | Expected response data structure |
| Notes | Optional | Calling context, usage patterns, security notes |

### Documentation Workflow

```mermaid
graph TB
    Discover["Discover endpoint<br/>via grep pattern"]
    LocateSource["Locate source file<br/>and line number"]
    ExtractMethod["Extract HTTP method<br/>and path"]
    FindBase["Search for BASE_URL<br/>constant"]
    CombineURL["Combine base + path<br/>for full URL"]
    ExtractParams["Extract path, query,<br/>and body parameters"]
    FindHeaders["Search interceptors<br/>for headers"]
    TraceUsage["Trace call sites<br/>for context"]
    Document["Generate markdown<br/>documentation"]
    
    Discover --> LocateSource
    LocateSource --> ExtractMethod
    ExtractMethod --> FindBase
    FindBase --> CombineURL
    CombineURL --> ExtractParams
    ExtractParams --> FindHeaders
    FindHeaders --> TraceUsage
    TraceUsage --> Document
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]()

---

## Search Strategy and Execution Order

A systematic search strategy maximizes API discovery while minimizing redundant work. The order matters because later steps depend on information found in earlier searches.

### Recommended Execution Order

1. **Search for BASE_URL constants**
   - Establishes the API root domain
   - Enables full URL reconstruction for all endpoints
   - Pattern: `grep -rni 'BASE_URL\|API_URL\|SERVER_URL' sources/`

2. **Search for Retrofit interfaces**
   - Provides the clearest, most complete API documentation
   - Annotations explicitly declare all parameters and types
   - Pattern: `grep -rn '@GET\|@POST\|@PUT\|@DELETE' sources/`

3. **Check for Interceptors**
   - Reveals authentication schemes
   - Documents common headers applied to all requests
   - Pattern: `grep -rn 'Interceptor\|addInterceptor' sources/`

4. **Search for hardcoded URLs**
   - Catches one-off API calls outside main client
   - May reveal undocumented or debug endpoints
   - Pattern: `grep -rn '"https\?://[^"]*"' sources/`

5. **Search for WebView URLs**
   - Identifies hybrid web/native API patterns
   - Checks for JavaScript bridge endpoints
   - Pattern: `grep -rn 'loadUrl\|@JavascriptInterface' sources/`

### Priority Matrix

| Pattern Type | Priority | Information Density | Reliability |
|--------------|----------|---------------------|-------------|
| Retrofit interfaces | High | Very High | Excellent |
| BASE_URL constants | High | Medium | Excellent |
| Interceptors | High | High | Excellent |
| OkHttp Request.Builder | Medium | Medium | Good |
| Hardcoded URLs | Medium | Low | Variable |
| Volley requests | Low | Medium | Good |
| HttpURLConnection | Low | Low | Good |
| WebView JavaScript | Low | Low | Variable |

### Batch Execution Script

The [find-api-calls.sh](#5.4) script implements this strategy:

```bash
# Phase 1: Find base URLs
grep -rni 'BASE_URL\|API_URL\|SERVER_URL' sources/ > api-analysis/base-urls.txt

# Phase 2: Retrofit annotations
grep -rn '@GET\|@POST\|@PUT\|@DELETE\|@PATCH' sources/ > api-analysis/retrofit-endpoints.txt

# Phase 3: Interceptors and auth
grep -rn 'Interceptor\|addInterceptor' sources/ > api-analysis/interceptors.txt

# Phase 4: Direct HTTP patterns
grep -rn 'Request\.Builder\|HttpURLConnection' sources/ > api-analysis/direct-http.txt

# Phase 5: Hardcoded URLs
grep -rn '"https\?://[^"]*"' sources/ > api-analysis/hardcoded-urls.txt
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:113-120]()

---

## Integration with Workflow Phases

API extraction patterns are primarily executed during [Phase 5: API Extraction and Documentation](#4.5) of the main workflow, but findings from earlier phases inform the search strategy.

### Cross-Phase Data Flow

```mermaid
graph TB
    Phase3["Phase 3: Structure Analysis<br/>AndroidManifest.xml analysis"]
    Phase4["Phase 4: Call Flow Tracing<br/>Entry point identification"]
    Phase5["Phase 5: API Extraction<br/>Pattern-based search"]
    
    ManifestPerms["Manifest permissions<br/>INTERNET, ACCESS_NETWORK_STATE"]
    PackageInfo["Package structure<br/>com.example.app.api"]
    
    EntryPoints["Entry points<br/>Activity lifecycle methods"]
    CallSites["Call sites<br/>ViewModel to Repository"]
    
    APIPatterns["Grep patterns<br/>Retrofit, OkHttp, Volley"]
    BaseURLs["BASE_URL constants<br/>API root domains"]
    Endpoints["Endpoint catalog<br/>Documented APIs"]
    
    Phase3 --> ManifestPerms
    Phase3 --> PackageInfo
    ManifestPerms -.->|"confirms network usage"| Phase5
    PackageInfo -.->|"suggests api package location"| APIPatterns
    
    Phase4 --> EntryPoints
    Phase4 --> CallSites
    CallSites -.->|"identifies network layer classes"| APIPatterns
    
    Phase5 --> APIPatterns
    APIPatterns --> BaseURLs
    APIPatterns --> Endpoints
    
    EntryPoints -.->|"provides call context"| Endpoints
```

**Integration points:**
- **From Phase 3**: Package structure suggests where API interfaces are located (e.g., `com.example.app.network`, `com.example.app.api`)
- **From Phase 4**: Call flow tracing identifies which classes make network calls, focusing the search scope
- **To Phase 4**: Discovered endpoints can be traced backward to UI components to understand usage context

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

## Advanced Pattern Matching Techniques

### Handling Dynamic URL Construction

Some applications build URLs programmatically, making simple string literal matching insufficient.

```bash
# StringBuilder-based URL construction
grep -rn 'StringBuilder\|StringBuffer' sources/ | grep -i 'url\|endpoint\|path'

# String.format() URL templates
grep -rn 'String\.format.*http' sources/

# Uri.Builder patterns
grep -rn 'Uri\.Builder\|Uri.Builder\|\.appendPath\|\.appendQueryParameter' sources/
```

### Obfuscated Network Code Patterns

When ProGuard/R8 obfuscation is applied, class and method names may be meaningless, but structural patterns remain:

```bash
# Obfuscated Retrofit patterns still contain annotations
grep -rn '@[a-z]\{1,4\}(' sources/  # @GET, @a, @b annotations

# RequestBody and ResponseBody are often preserved
grep -rn 'RequestBody\|ResponseBody' sources/

# HTTP method strings in setRequestMethod
grep -rn 'setRequestMethod.*"[A-Z]\{3,6\}"' sources/
```

For comprehensive obfuscation handling, see [Working with Obfuscated Code](#7.3).

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

## Output Format and Reporting

API extraction results should be organized for easy reference and further analysis.

### Directory Structure

```
output/
├── api-analysis/
│   ├── base-urls.txt          # Discovered BASE_URL constants
│   ├── retrofit-endpoints.txt # Retrofit interface scan results
│   ├── interceptors.txt       # Interceptor classes
│   ├── hardcoded-urls.txt     # All string literal URLs
│   ├── api-documentation.md   # Formatted endpoint documentation
│   └── api-summary.json       # Structured data for tooling
```

### JSON Output Format

For machine-readable results, generate structured JSON:

```json
{
  "base_url": "https://api.example.com/v1",
  "authentication": {
    "type": "Bearer token",
    "header": "Authorization",
    "interceptor": "com.example.app.network.AuthInterceptor"
  },
  "endpoints": [
    {
      "method": "POST",
      "path": "/auth/login",
      "full_url": "https://api.example.com/v1/auth/login",
      "source": {
        "class": "com.example.app.api.AuthApiService",
        "file": "sources/com/example/app/api/AuthApiService.java",
        "line": 42
      },
      "parameters": {
        "body": {
          "type": "LoginRequest",
          "fields": ["email", "password"]
        }
      },
      "response_type": "LoginResponse"
    }
  ]
}
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]()

---

## Limitations and Considerations

### Pattern Matching Limitations

| Limitation | Impact | Mitigation |
|------------|--------|------------|
| Dynamic URL construction | URLs built from concatenation may be missed | Search for StringBuilder/StringBuffer patterns |
| Runtime configuration | URLs loaded from remote config or preferences | Search for SharedPreferences and config parsing |
| Native code (JNI) | Network calls in C/C++ not visible in Java decompilation | Analyze native libraries separately |
| Heavy obfuscation | Class/method names replaced with short identifiers | Focus on annotation patterns and string literals |
| Code generation | Retrofit/Dagger generated code may be incomplete | Examine original interface definitions |

### False Positives

Grep patterns may match:
- **Test code**: Mock API implementations in test directories
- **Comments**: Commented-out API definitions
- **String resources**: URLs in XML files rather than actual usage
- **Dead code**: Unreachable or removed API endpoints

**Filter strategies:**
- Exclude test directories: `grep ... --exclude-dir=test --exclude-dir=androidTest`
- Prioritize files in `main/` source sets
- Cross-reference with call flow analysis to verify actual usage

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

## Related Tools and Scripts

This analysis technique is implemented in:
- **[find-api-calls.sh](#5.4)**: Automated grep-based API discovery script
- **[decompile.sh](#5.3)**: Produces the Java source code analyzed by grep patterns
- **[Phase 5 workflow](#4.5)**: Orchestrates API extraction within the larger analysis pipeline

Discovered APIs can be further analyzed using:
- **[Call Flow Analysis](#7.2)**: Trace from UI components to API calls
- **[Working with Obfuscated Code](#7.3)**: Handle ProGuard/R8 obfuscation in network code

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120]()

---

# Page: Call Flow Analysis

# Call Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md)

</details>



## Purpose and Scope

This document explains techniques for tracing code execution flows in decompiled Android applications. Call flow analysis involves following execution from entry points (Activities, Services, BroadcastReceivers) through the Android lifecycle, dependency injection frameworks, and business logic layers down to network calls and data storage operations.

For automated API endpoint discovery using grep patterns, see [API Extraction Patterns](#7.1). For general strategies on analyzing ProGuard/R8 obfuscated code beyond call flow tracing, see [Working with Obfuscated Code](#7.3). For the automated Phase 4 workflow that applies these techniques, see [Phase 4: Call Flow Tracing](#4.4).

## Entry Point Discovery

Android applications declare all components in `AndroidManifest.xml`. After decompilation by jadx or fernflower, this file is located at `<output-dir>/resources/AndroidManifest.xml`.

### Component Types and Discovery

| Component Type | Purpose | Discovery Command |
|---|---|---|
| **Activity** | UI screens | `grep -n 'android:name=.*Activity' resources/AndroidManifest.xml` |
| **Service** | Background tasks | `grep -n 'android:name=.*Service' resources/AndroidManifest.xml` |
| **BroadcastReceiver** | System event handlers | `grep -n '<receiver' resources/AndroidManifest.xml` |
| **ContentProvider** | Data sharing | `grep -n '<provider' resources/AndroidManifest.xml` |
| **Launcher Activity** | Main entry point | `grep -A5 'MAIN' resources/AndroidManifest.xml \| grep 'android:name'` |

The launcher activity (marked with `android.intent.action.MAIN` and `android.intent.category.LAUNCHER`) is typically the first user-visible screen and often the best starting point for analysis.

**Diagram: Entry Point Discovery Flow**

```mermaid
graph TB
    Manifest["AndroidManifest.xml<br/>/resources/AndroidManifest.xml"]
    
    LauncherIntent["Intent Filter:<br/>action.MAIN + category.LAUNCHER"]
    ActivityDecl["Activity Declarations:<br/>android:name attribute"]
    ServiceDecl["Service Declarations:<br/>&lt;service&gt; tags"]
    ReceiverDecl["Receiver Declarations:<br/>&lt;receiver&gt; tags"]
    
    MainActivity["Main Entry Point<br/>e.g., MainActivity.java"]
    OtherActivities["Other Activities<br/>e.g., LoginActivity, ProfileActivity"]
    BackgroundServices["Background Services<br/>e.g., SyncService, LocationService"]
    EventReceivers["Event Receivers<br/>e.g., BootReceiver, NetworkReceiver"]
    
    Manifest --> LauncherIntent
    Manifest --> ActivityDecl
    Manifest --> ServiceDecl
    Manifest --> ReceiverDecl
    
    LauncherIntent --> MainActivity
    ActivityDecl --> OtherActivities
    ServiceDecl --> BackgroundServices
    ReceiverDecl --> EventReceivers
    
    MainActivity --> LifecycleMethods["Lifecycle Methods:<br/>onCreate(), onResume(), onStart()"]
    OtherActivities --> LifecycleMethods
    BackgroundServices --> ServiceLifecycle["Service Lifecycle:<br/>onStartCommand(), onBind()"]
    EventReceivers --> ReceiverMethod["onReceive()<br/>callback method"]
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:5-30]()

## Android Lifecycle Call Chains

Android components follow predictable lifecycle patterns. Understanding these patterns enables systematic call flow tracing from initialization through business logic execution.

### Typical Activity Execution Flow

```mermaid
graph TB
    onCreate["Activity.onCreate()"]
    setContentView["setContentView(R.layout.activity_main)"]
    findViewById["findViewById() or View Binding"]
    setListener["button.setOnClickListener()"]
    onClick["onClick() callback"]
    viewModelCall["viewModel.doSomething()"]
    repoCall["repository.fetchData()"]
    apiCall["apiService.getEndpoint()"]
    httpRequest["HTTP Request Execution"]
    
    onCreate --> setContentView
    setContentView --> findViewById
    findViewById --> setListener
    setListener --> onClick
    onClick --> viewModelCall
    viewModelCall --> repoCall
    repoCall --> apiCall
    apiCall --> httpRequest
    
    onCreate -.-> onResume["onResume()"]
    onResume -.-> onStart["onStart()"]
    onStart -.-> onPause["onPause()"]
    onPause -.-> onDestroy["onDestroy()"]
```

### Key Lifecycle Methods

Search for these methods to identify execution entry points:

```bash
grep -rn 'onCreate\|onResume\|onStart\|onViewCreated' sources/
```

**Fragment lifecycle methods** (common in modern Android):
- `onViewCreated()` — called after view hierarchy is created
- `onCreate()` — called during fragment initialization
- `onResume()` — called when fragment becomes visible

**Activity lifecycle methods**:
- `onCreate()` — initialization logic, view setup
- `onResume()` — operations when activity becomes visible
- `onStart()` — component startup logic

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:32-52]()

## User Interaction Tracing

User interactions trigger execution flows that often lead to network calls or data operations. Multiple patterns exist for handling clicks and user input.

### Click Handler Patterns

| Pattern | Discovery Command | Example Code |
|---|---|---|
| Explicit Listeners | `grep -rn 'setOnClickListener' sources/` | `button.setOnClickListener { viewModel.login() }` |
| Anonymous Classes | `grep -rn 'OnClickListener' sources/` | `new View.OnClickListener() { ... }` |
| onClick Methods | `grep -rn 'onClick' sources/` | `public void onClick(View v)` |
| XML onClick | `grep -rn 'android:onClick' resources/` | `android:onClick="onLoginClicked"` |
| Data Binding | `grep -rn '@BindingAdapter' sources/` | `@BindingAdapter("onClick")` |
| Navigation Actions | `grep -rn 'findNavController\|navigate(' sources/` | `findNavController().navigate(R.id.action_login)` |

### Tracing from Click to Network Call

```mermaid
graph LR
    UI["UI Element<br/>Button in XML/Compose"]
    Listener["setOnClickListener<br/>or onClick()"]
    Handler["Click Handler Method"]
    ViewModel["ViewModel Method<br/>e.g., loginUser()"]
    LiveData["LiveData/StateFlow<br/>Update"]
    Repository["Repository Class<br/>e.g., AuthRepository"]
    APIService["Retrofit Interface<br/>e.g., AuthApiService"]
    Network["@POST or @GET<br/>HTTP Call"]
    
    UI --> Listener
    Listener --> Handler
    Handler --> ViewModel
    ViewModel --> Repository
    Repository --> APIService
    APIService --> Network
    
    ViewModel -.-> LiveData
    LiveData -.-> UI
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:54-67]()

## Application Initialization

The `Application` subclass (specified in `AndroidManifest.xml` as `android:name` in the `<application>` tag) is instantiated before any other components. Its `onCreate()` method initializes global singletons and frameworks.

### Discovery Commands

```bash
# Find Application subclass
grep -rn 'extends Application\|: Application()' sources/

# Once found, examine its onCreate() method
```

### Critical Initialization Artifacts

Look for these patterns in the `Application.onCreate()` method:

- **HTTP client setup**: `OkHttpClient.Builder()`, `Retrofit.Builder()`
- **Dependency injection**: `DaggerAppComponent.builder()`, `@HiltAndroidApp`
- **Analytics initialization**: `FirebaseAnalytics.getInstance()`, `Analytics.init()`
- **Base URL configuration**: `BASE_URL`, `API_ENDPOINT` constant assignments

**Diagram: Application Initialization Flow**

```mermaid
graph TB
    AppStart["App Launch"]
    AppClass["CustomApplication.onCreate()"]
    
    OkHttpInit["OkHttpClient Builder<br/>Interceptors, Timeouts"]
    RetrofitInit["Retrofit Builder<br/>Base URL, Converters"]
    DIInit["Dagger/Hilt Init<br/>Component Setup"]
    AnalyticsInit["Analytics Init<br/>Firebase, Crashlytics"]
    
    GlobalVars["Global Singletons<br/>Accessible to all components"]
    
    AppStart --> AppClass
    AppClass --> OkHttpInit
    AppClass --> RetrofitInit
    AppClass --> DIInit
    AppClass --> AnalyticsInit
    
    OkHttpInit --> GlobalVars
    RetrofitInit --> GlobalVars
    DIInit --> GlobalVars
    AnalyticsInit --> GlobalVars
    
    GlobalVars --> Activities["Activities"]
    GlobalVars --> Services["Services"]
    GlobalVars --> Receivers["Receivers"]
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:69-86]()

## Dependency Injection Navigation

Modern Android applications use Dagger 2 or Hilt for dependency injection. Tracing call flows through DI requires understanding the binding mechanism.

### DI Annotation Discovery

| Annotation | Purpose | Discovery Command |
|---|---|---|
| `@Module` | Defines DI module | `grep -rn '@Module' sources/` |
| `@InstallIn` | Hilt module scope | `grep -rn '@InstallIn' sources/` |
| `@Provides` | Factory method | `grep -rn '@Provides' sources/` |
| `@Binds` | Interface binding | `grep -rn '@Binds' sources/` |
| `@Inject` | Injection point | `grep -rn '@Inject' sources/` |
| `@Component` | Dagger component | `grep -rn '@Component' sources/` |
| `@HiltViewModel` | ViewModel injection | `grep -rn '@HiltViewModel' sources/` |
| `@AndroidEntryPoint` | Hilt entry point | `grep -rn '@AndroidEntryPoint' sources/` |

### DI Call Flow Tracing Strategy

**Diagram: Dependency Injection Resolution**

```mermaid
graph TB
    InjectionPoint["Injection Point<br/>@Inject lateinit var apiService: ApiService"]
    
    SearchProvides["Search for Provider<br/>grep -rn '@Provides.*ApiService' sources/"]
    
    Module["DI Module<br/>@Module class NetworkModule"]
    
    ProvidesMethod["@Provides Method<br/>fun provideApiService(retrofit: Retrofit)"]
    
    RetrofitProvides["Transitive Dependency<br/>@Provides fun provideRetrofit(okHttp: OkHttpClient)"]
    
    Impl["Implementation<br/>retrofit.create(ApiService::class.java)"]
    
    RealClass["Concrete Class<br/>Generated Retrofit implementation"]
    
    InjectionPoint --> SearchProvides
    SearchProvides --> Module
    Module --> ProvidesMethod
    ProvidesMethod --> RetrofitProvides
    RetrofitProvides --> Impl
    Impl --> RealClass
```

### Tracing Process

1. **Find injection point**: Search for `@Inject` annotations on fields or constructor parameters
2. **Locate provider**: Find the `@Provides` or `@Binds` method that creates the dependency
3. **Follow implementation**: Examine the provider method body to find the actual implementation class
4. **Trace further**: If the implementation is also injected, repeat the process

Example:
```
LoginViewModel has @Inject constructor(private val authRepo: AuthRepository)
  → Find @Provides provideAuthRepository(): AuthRepository
  → Implementation creates AuthRepositoryImpl
  → AuthRepositoryImpl has @Inject constructor(private val api: AuthApiService)
  → Find @Provides provideAuthApiService(retrofit: Retrofit)
  → retrofit.create(AuthApiService::class.java)
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:87-109]()

## Configuration and Constants Discovery

Hardcoded strings, URLs, and API keys are rarely obfuscated and serve as reliable anchors for call flow tracing.

### Discovery Commands

```bash
# Base URLs
grep -rni 'BASE_URL\|API_URL\|SERVER_URL\|HOST' sources/

# API keys and secrets
grep -rni 'API_KEY\|CLIENT_ID\|APP_KEY\|SECRET' sources/

# BuildConfig values (auto-generated constants)
grep -rn 'BuildConfig\.' sources/

# SharedPreferences keys
grep -rn 'getSharedPreferences\|getString(\|putString(' sources/
```

### Common Constant Patterns

| Pattern | Typical Location | Purpose |
|---|---|---|
| `companion object { const val BASE_URL = ... }` | Network module or API interface | HTTP base URL |
| `BuildConfig.API_KEY` | Anywhere | Build variant-specific constants |
| `getString(R.string.api_endpoint)` | Runtime code | Localized or dynamic URLs |
| `prefs.getString("auth_token", null)` | Authentication code | Persisted session data |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:110-126]()

## Obfuscation Navigation Strategies

ProGuard and R8 obfuscators rename classes and methods to short, meaningless identifiers. However, certain elements remain readable, enabling call flow tracing even in obfuscated code.

### Obfuscation Behavior

**What Gets Obfuscated:**
- Class names → `a`, `b`, `c`, `com.example.a.b.c`
- Method names → `a()`, `b()`, `c()`
- Field names → `f1234a`, `f1235b`, `c`

**What Does NOT Get Obfuscated:**
- String literals (URLs, error messages, log tags)
- Android framework classes (`Activity`, `Fragment`, `Intent`)
- Library public APIs (Retrofit annotations, OkHttp builders)
- AndroidManifest component names (must remain fully qualified)

### Obfuscated Code Strategy Flowchart

```mermaid
graph TB
    Start["Start: Need to trace call flow<br/>in obfuscated app"]
    
    SearchStrings["Search for String Literals<br/>grep -rn 'http\|api\|login\|auth' sources/"]
    
    FoundString["Found readable string<br/>e.g., 'auth/login' in class a.b.c.d"]
    
    ExamineContext["Examine surrounding code<br/>Look for Retrofit annotations"]
    
    IdentifyAPI["Class is Retrofit interface<br/>@POST, @GET annotations present"]
    
    SearchUsage["Find usage of interface<br/>grep -rn 'a.b.c.d' sources/"]
    
    FoundRepo["Found in class e.f.g<br/>(Repository pattern)"]
    
    SearchRepoUsage["Find repository usage<br/>grep -rn 'e.f.g' sources/"]
    
    FoundVM["Found in class h.i.j<br/>(ViewModel pattern)"]
    
    SearchVMUsage["Find ViewModel usage<br/>grep -rn 'h.i.j' sources/"]
    
    FoundActivity["Found in LoginActivity<br/>(from AndroidManifest)"]
    
    Complete["Complete call chain:<br/>LoginActivity → h.i.j → e.f.g → a.b.c.d"]
    
    Start --> SearchStrings
    SearchStrings --> FoundString
    FoundString --> ExamineContext
    ExamineContext --> IdentifyAPI
    IdentifyAPI --> SearchUsage
    SearchUsage --> FoundRepo
    FoundRepo --> SearchRepoUsage
    SearchRepoUsage --> FoundVM
    FoundVM --> SearchVMUsage
    SearchVMUsage --> FoundActivity
    FoundActivity --> Complete
```

### Practical Obfuscation Techniques

**Technique 1: Start from strings**
- Search for recognizable URLs or error messages
- Identify the class containing the string
- Work backward to find callers

**Technique 2: Start from framework classes**
- Activities and Fragments must be declared in `AndroidManifest.xml` with real names
- Find lifecycle methods in these classes
- Trace calls to obfuscated classes from there

**Technique 3: Follow library annotations**
- Retrofit annotations (`@GET`, `@POST`, `@Headers`) are preserved
- OkHttp builders retain method names (`addInterceptor`, `connectTimeout`)
- Use these as anchors to identify obfuscated service interfaces

**Technique 4: Use jadx deobfuscation**
- Run decompilation with `--deobf` flag: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]()
- jadx generates readable replacement names based on usage patterns
- Creates `deobf-mapping.txt` showing original → renamed mappings

**Technique 5: Cross-reference by type**
- If `class a` calls `Retrofit.create(b.class)`, then `b` is a Retrofit service interface
- If `class c` is injected into a class with `ViewModel` in its name, `c` is likely a repository
- Type usage patterns reveal architectural roles

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:128-150]()

## Complete Call Flow Example

This example demonstrates tracing a login flow in an obfuscated application from a string literal through the architectural layers to the UI.

### Step-by-Step Trace

**Goal:** Determine how login functionality is implemented

**Step 1: String search**
```bash
grep -rn '"auth/login"' sources/
# Result: Found in sources/c/a/b/d.java
```

**Step 2: Examine class `c.a.b.d`**
```java
public interface d {
    @POST("auth/login")
    @Headers("Content-Type: application/json")
    Call<LoginResponse> a(@Body LoginRequest request);
}
```
**Identification:** This is a Retrofit API service interface (has `@POST` annotation).

**Step 3: Search for usage**
```bash
grep -rn 'c\.a\.b\.d' sources/
# Result: Found in sources/c/a/b/f.java
```

**Step 4: Examine class `c.a.b.f`**
```java
public class f {
    private final d apiService;
    
    @Inject
    public f(d apiService) {
        this.apiService = apiService;
    }
    
    public LiveData<Result<User>> a(String username, String password) {
        // Calls apiService.a(new LoginRequest(username, password))
    }
}
```
**Identification:** Repository pattern (holds API service reference, has `@Inject` constructor).

**Step 5: Search for repository usage**
```bash
grep -rn 'c\.a\.b\.f' sources/
# Result: Found in sources/c/a/a/g.java
```

**Step 6: Examine class `c.a.a.g`**
```java
public class g extends ViewModel {
    private final f repository;
    
    @Inject
    public g(f repository) {
        this.repository = repository;
    }
    
    public void b(String username, String password) {
        // Calls repository.a(username, password)
    }
}
```
**Identification:** ViewModel (extends `ViewModel`, injects repository).

**Step 7: Search for ViewModel usage**
```bash
grep -rn 'c\.a\.a\.g' sources/
# Result: Found in sources/com/example/app/LoginActivity.java
```

**Step 8: Examine `LoginActivity`**
```java
@AndroidEntryPoint
public class LoginActivity extends AppCompatActivity {
    @Inject
    g viewModel;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // ...
        loginButton.setOnClickListener(v -> {
            String user = usernameField.getText().toString();
            String pass = passwordField.getText().toString();
            viewModel.b(user, pass);
        });
    }
}
```

### Complete Call Chain

```
LoginActivity.onCreate()
  → loginButton.setOnClickListener()
    → onClick() callback
      → viewModel.b(username, password)   [class c.a.a.g - ViewModel]
        → repository.a(username, password) [class c.a.b.f - Repository]
          → apiService.a(LoginRequest)     [interface c.a.b.d - Retrofit API]
            → @POST("auth/login")
              → HTTP POST request to /auth/login
```

**Diagram: Obfuscated Login Flow Mapping**

```mermaid
graph TB
    String["String Literal<br/>'auth/login'"]
    
    ClassD["class c.a.b.d<br/>Retrofit Interface<br/>@POST annotation"]
    
    ClassF["class c.a.b.f<br/>Repository<br/>@Inject constructor"]
    
    ClassG["class c.a.a.g<br/>ViewModel<br/>extends ViewModel"]
    
    LoginAct["LoginActivity<br/>@AndroidEntryPoint<br/>Named in AndroidManifest"]
    
    UserClick["User Action<br/>loginButton.setOnClickListener"]
    
    String --> ClassD
    ClassD --> ClassF
    ClassF --> ClassG
    ClassG --> LoginAct
    LoginAct --> UserClick
    
    ClassD -.->|"Architectural Role:<br/>API Layer"| APILayer
    ClassF -.->|"Architectural Role:<br/>Data Layer"| DataLayer
    ClassG -.->|"Architectural Role:<br/>Presentation Layer"| PresentationLayer
    LoginAct -.->|"Architectural Role:<br/>UI Layer"| UILayer
```

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:151-164]()

## Reference Command Summary

This table provides quick reference commands for common call flow analysis tasks.

| Goal | Command | Notes |
|---|---|---|
| Find entry points | `grep 'android:name' resources/AndroidManifest.xml` | All declared components |
| Find launcher activity | `grep -A5 'MAIN' resources/AndroidManifest.xml \| grep 'android:name'` | Main entry point |
| Find lifecycle methods | `grep -rn 'onCreate\|onResume\|onStart' sources/` | Activity/Fragment lifecycle |
| Find click handlers | `grep -rn 'setOnClickListener\|onClick' sources/` | User interaction points |
| Find DI bindings | `grep -rn '@Provides\|@Binds\|@Inject' sources/` | Dependency injection |
| Find DI modules | `grep -rn '@Module\|@InstallIn' sources/` | Hilt/Dagger modules |
| Find constants | `grep -rni 'BASE_URL\|API_KEY\|SERVER_URL' sources/` | Configuration values |
| Find Application class | `grep -rn 'extends Application\|: Application()' sources/` | Global initialization |
| Find class usages | `grep -rn 'ClassName' sources/` | Where a class is used |
| Follow string literal | `grep -rn '"some text"' sources/` | Find string in code |
| Find Retrofit interfaces | `grep -rn '@GET\|@POST' sources/` | API definitions |
| Find ViewModel classes | `grep -rn 'extends ViewModel\|: ViewModel()' sources/` | Presentation layer |
| Find navigation actions | `grep -rn 'findNavController\|navigate(' sources/` | Navigation graph usage |

Sources: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:166-177]()

---

# Page: Working with Obfuscated Code

# Working with Obfuscated Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md)

</details>



This page documents techniques for analyzing Android applications that have been processed by ProGuard or R8 obfuscators. It covers what code elements are obfuscated versus preserved, how to use jadx's deobfuscation features, and strategies for tracing execution flows when class and method names have been transformed into single-letter identifiers.

For techniques on tracing call flows in general (both obfuscated and non-obfuscated code), see [Call Flow Analysis](#7.2). For API extraction patterns that work regardless of obfuscation, see [API Extraction Patterns](#7.1).

---

## Understanding Obfuscation

ProGuard and R8 are code optimization and obfuscation tools used in Android builds to reduce APK size and make reverse engineering more difficult. These tools perform several transformations:

- **Name mangling**: Rename classes, methods, and fields to short, meaningless names
- **Code shrinking**: Remove unused code
- **Code optimization**: Inline methods, remove unused parameters
- **Resource shrinking**: Remove unused resources

The obfuscation process creates decompiled code where business logic classes become names like `a`, `b`, `c`, and methods become `a()`, `b()`, `c()`.

### Obfuscation Impact on Analysis

```mermaid
graph TB
    subgraph Original["Original Source Code"]
        OrigClass["UserRepository.kt"]
        OrigMethod["suspend fun loginUser(username: String, password: String)"]
        OrigField["private val apiService: AuthApiService"]
    end
    
    subgraph Obfuscated["After ProGuard/R8"]
        ObfClass["class c.a.b.f"]
        ObfMethod["Object a(String str, String str2)"]
        ObfField["private c.a.b.d a"]
    end
    
    subgraph Preserved["Always Preserved Elements"]
        Strings["String literals:\n'auth/login'\n'Invalid credentials'"]
        Framework["Android Framework:\nActivity, Fragment, Intent"]
        Annotations["Library Annotations:\n@POST, @GET, @Inject"]
        Manifest["AndroidManifest.xml:\ncom.example.LoginActivity"]
    end
    
    OrigClass -->|ProGuard| ObfClass
    OrigMethod -->|ProGuard| ObfMethod
    OrigField -->|ProGuard| ObfField
    
    OrigClass -.->|"contains"| Strings
    ObfClass -.->|"still contains"| Strings
    
    OrigClass -.->|"extends"| Framework
    ObfClass -.->|"still extends"| Framework
    
    OrigClass -.->|"uses"| Annotations
    ObfClass -.->|"still uses"| Annotations
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:127-150]()

---

## What Gets Obfuscated vs. Preserved

Understanding which code elements survive obfuscation is critical for analysis.

| Code Element | Obfuscated? | Reason |
|--------------|-------------|--------|
| Application class names | Yes | Internal implementation |
| Method names | Yes | Internal implementation |
| Field names | Yes | Internal implementation |
| Local variable names | N/A | Not present in bytecode |
| String literals | **No** | Runtime values, cannot change |
| Android framework classes | **No** | Referenced by system, must match |
| Library public APIs | **No** | External contracts, must be stable |
| Retrofit/OkHttp annotations | **No** | Reflection-based, must be readable |
| AndroidManifest entries | **No** | System references by exact name |
| Package names | Sometimes | Root package often preserved |

### Preserved Anchor Points

These elements remain readable and serve as entry points for analysis:

**String Literals**
```bash
# Search for URLs, keys, error messages
grep -rn '"https://\|http://\|"api/\|"auth/' sources/
grep -rn '"Invalid\|"Error\|"Failed' sources/
```

**Android Framework Classes**
```bash
# Activities, Services, Fragments remain named in manifest
grep 'android:name' resources/AndroidManifest.xml
```

**Library Annotations**
```bash
# Retrofit annotations are preserved
grep -rn '@GET\|@POST\|@PUT\|@DELETE\|@Path\|@Query' sources/
# Dependency injection annotations
grep -rn '@Inject\|@Provides\|@Module' sources/
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:137-141](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:70]()

---

## jadx Deobfuscation Features

The `jadx` tool provides two approaches to handling obfuscated code:

### Automatic Deobfuscation with `--deobf`

The `--deobf` flag instructs jadx to generate readable replacement names for obfuscated identifiers:

```bash
jadx --deobf -d output-dir app.apk
```

**What it does**:
- Analyzes code structure and usage patterns
- Generates meaningful names (e.g., `a` → `C0123a`, `b()` → `m0456b`)
- Creates a mapping file at `output-dir/deobf-mapping.txt`
- Makes code navigation easier while preserving cross-references

**Mapping File Format**:
```
a -> C0123a:
    void a() -> m0456a
    String b -> f0789b
b -> C0124b:
    ...
```

This mapping allows you to understand what original obfuscated name corresponds to what generated name.

### Manual Deobfuscation with ProGuard Mapping

If you have access to the original `mapping.txt` file from the build process:

```bash
jadx --deobf-map mapping.txt -d output-dir app.apk
```

This restores the exact original names used in the source code.

### Integration in decompile.sh

The decompilation script supports the `--deobf` flag:

```bash
bash scripts/decompile.sh app.apk --deobf
```

This passes the deobfuscation flag to jadx during Phase 2 of the workflow.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:53-70]()

---

## Analysis Strategies for Obfuscated Code

### Strategy Flow

```mermaid
flowchart TD
    Start["Decompile with jadx --deobf"]
    
    Start --> CheckManifest["Check AndroidManifest.xml\nfor component names"]
    
    CheckManifest --> FindStrings["Search for string literals:\n- URLs (https://api...)\n- Error messages\n- Feature keywords"]
    
    FindStrings --> IdentifyLibrary["Identify library usage:\n- @GET/@POST (Retrofit)\n- OkHttpClient\n- @Inject (Dagger/Hilt)"]
    
    IdentifyLibrary --> TraceBackward["Trace backward from anchors:\n1. Find where URL appears\n2. Check surrounding class\n3. Look for annotations"]
    
    TraceBackward --> FindUsages["Find usages of identified class:\ngrep -rn 'ClassName' sources/"]
    
    FindUsages --> FollowChain["Follow call chain:\nRetrofit interface → Repository → ViewModel → Activity"]
    
    FollowChain --> Document["Document findings:\nMap obfuscated names to functions"]
    
    Document --> NextFeature{More features\nto analyze?}
    
    NextFeature -->|Yes| FindStrings
    NextFeature -->|No| Complete["Analysis complete"]
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:143-150]()

### Step-by-Step: Finding API Endpoints in Obfuscated Code

**1. Search for URL patterns**

URLs are never obfuscated because they must match the actual server endpoints:

```bash
grep -rn '"https://\|"http://\|"api/' sources/ | grep -v ".xml"
```

Example output:
```
sources/c/a/b/d.java:15:    @POST("auth/login")
sources/c/a/b/d.java:23:    @GET("user/profile")
sources/c/a/b/e.java:18:    String BASE_URL = "https://api.example.com/v1/";
```

**2. Examine the containing class**

File: `sources/c/a/b/d.java`
```java
public interface d {
    @POST("auth/login")
    Call<LoginResponse> a(@Body LoginRequest request);
    
    @GET("user/profile")
    Call<UserProfile> b(@Header("Authorization") String token);
}
```

Observation: Interface `c.a.b.d` is a Retrofit service (has `@POST`, `@GET` annotations).

**3. Find where this interface is used**

```bash
grep -rn 'c\.a\.b\.d' sources/
```

Output:
```
sources/c/a/b/f.java:12:    private final c.a.b.d a;
sources/c/a/b/f.java:14:    public f(c.a.b.d apiService) {
sources/c/a/g/h.java:45:    Retrofit.Builder().baseUrl(e.BASE_URL).build().create(c.a.b.d.class);
```

**4. Continue tracing upward**

```bash
grep -rn 'c\.a\.b\.f' sources/
```

This reveals that class `c.a.a.g` uses `c.a.b.f`, and eventually you find that `LoginActivity` creates an instance of `c.a.a.g`.

**Result**: Complete call chain mapped:
```
LoginActivity → c.a.a.g (ViewModel) → c.a.b.f (Repository) → c.a.b.d (Retrofit API)
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:151-164]()

---

## Obfuscated Code Navigation Patterns

### Pattern 1: Start from Framework Classes

Activities and Services must be declared in `AndroidManifest.xml` with their fully qualified names, which cannot be obfuscated:

```xml
<activity android:name="com.example.app.LoginActivity" />
```

This class name is real and can be found in the decompiled sources. Start reading from `LoginActivity.onCreate()` and follow the call chain.

### Pattern 2: Follow Library APIs

Retrofit interfaces use annotations that are preserved:

```mermaid
graph LR
    Search["grep '@POST\|@GET'"]
    Interface["Find interface c.a.b.d\nwith API annotations"]
    Create["Search for '.create(c.a.b.d.class)'"]
    Builder["Find Retrofit.Builder\nin class c.a.g.h"]
    Module["Check if c.a.g.h is a\n@Module class"]
    Injection["Find @Inject constructor\nthat uses this module"]
    
    Search --> Interface
    Interface --> Create
    Create --> Builder
    Builder --> Module
    Module --> Injection
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:143-149]()

### Pattern 3: Cross-Reference String Usage

When you find an interesting string, trace it backward to understand context:

```bash
# Find where "auth/login" appears
grep -rn '"auth/login"' sources/

# Output: sources/c/a/b/d.java:15
# This file likely contains authentication API definitions

# Find all files that import or reference this class
grep -rn 'c\.a\.b\.d' sources/
```

### Pattern 4: Use jadx-gui for Interactive Navigation

For complex obfuscated code, `jadx-gui` provides:
- Full-text search across all decompiled sources
- Click-through navigation (jump to definition)
- Find usages (see all references to a class/method)
- Live renaming during deobfuscation

```bash
jadx-gui --deobf app.apk
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:72-86]()

---

## Common Obfuscation Patterns and Solutions

### Pattern: DI Framework with Obfuscated Names

**Challenge**: Dependency injection makes call flows harder to trace because the concrete implementation is determined at runtime.

**Solution**: Find `@Module` classes and their `@Provides` methods:

```bash
# Find all DI modules
grep -rn '@Module\|@InstallIn' sources/

# Find what each module provides
grep -A10 '@Provides' sources/c/a/g/h.java
```

Example decompiled module:
```java
@Module
@InstallIn(SingletonComponent.class)
public class h {
    @Provides
    public c.a.b.d a() {  // Provides the API service
        return new Retrofit.Builder()
            .baseUrl("https://api.example.com/")
            .build()
            .create(c.a.b.d.class);
    }
}
```

Now you know: When code injects `c.a.b.d`, it gets the Retrofit-created implementation.

### Pattern: Obfuscated Repository Pattern

**Challenge**: ViewModels call Repositories which call APIs, but all names are obfuscated.

**Solution**: Work backward from the API:

1. Find Retrofit interface (search for `@GET`/`@POST`)
2. Find where `.create(InterfaceClass.class)` is called
3. Find what class receives this injected dependency
4. Find what calls this repository class

**Mapping Table Example**:

| Obfuscated Name | Inferred Purpose | Evidence |
|-----------------|------------------|----------|
| `c.a.b.d` | AuthApiService | Has `@POST("auth/login")` |
| `c.a.b.f` | AuthRepository | Constructor takes `c.a.b.d` |
| `c.a.a.g` | LoginViewModel | Has field of type `c.a.b.f` |
| `LoginActivity` | Login UI | Declared in manifest, creates `c.a.a.g` |

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:87-109]()

---

## Deobfuscation Workflow Integration

The complete workflow for analyzing obfuscated applications:

```mermaid
sequenceDiagram
    participant User
    participant SKILL["SKILL.md Workflow"]
    participant Decompile["decompile.sh"]
    participant jadx["jadx --deobf"]
    participant Analysis["Manual Analysis"]
    
    User->>SKILL: /decompile app.apk --deobf
    SKILL->>Decompile: Execute Phase 2
    Decompile->>jadx: jadx --deobf -d output app.apk
    jadx->>jadx: Analyze bytecode structure
    jadx->>jadx: Generate replacement names
    jadx-->>Decompile: Decompiled sources + mapping file
    Decompile-->>SKILL: output/sources/ ready
    
    SKILL->>Analysis: Phase 3: Structure Analysis
    Analysis->>Analysis: Read AndroidManifest.xml
    Analysis->>Analysis: Find entry point Activities
    
    SKILL->>Analysis: Phase 4: Call Flow Tracing
    Analysis->>Analysis: grep for string literals
    Analysis->>Analysis: grep for @GET/@POST annotations
    Analysis->>Analysis: Trace from API interface upward
    Analysis->>Analysis: Cross-reference class usages
    Analysis-->>User: Call flow map:\nActivity → ViewModel → Repository → API
    
    SKILL->>Analysis: Phase 5: API Extraction
    Analysis->>Analysis: find-api-calls.sh --retrofit
    Analysis-->>User: API endpoint documentation
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:53-70](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:151-164]()

---

## Best Practices and Tips

### Use Both jadx CLI and GUI

- **CLI**: Automated processing, scripting, batch decompilation
- **GUI**: Interactive exploration, renaming, cross-referencing

Typical workflow:
```bash
# Initial decompilation
jadx --deobf -d output app.apk

# Explore interactively
jadx-gui output/  # or jadx-gui app.apk
```

### Build a Symbol Map

As you identify what obfuscated names represent, maintain a mapping document:

```markdown
# Symbol Map for com.example.obfuscatedapp

## API Services
- c.a.b.d → AuthApiService (has @POST("auth/login"))
- c.a.b.e → UserApiService (has @GET("user/profile"))

## Repositories  
- c.a.b.f → AuthRepository (uses c.a.b.d)
- c.a.b.g → UserRepository (uses c.a.b.e)

## ViewModels
- c.a.a.g → LoginViewModel (uses c.a.b.f)
- c.a.a.h → ProfileViewModel (uses c.a.b.g)
```

### Focus on High-Value Targets

Not all code needs to be understood. Prioritize:
1. Authentication flows (login, token refresh)
2. API endpoints and request/response structures
3. Data storage (SharedPreferences, databases)
4. Encryption/security mechanisms
5. License verification logic

### Leverage Constants

ProGuard/R8 cannot obfuscate values, only names:

```java
// Obfuscated class name, but readable constant
public class c {
    public static final String a = "https://api.example.com/v2/";
    public static final String b = "X-API-Key";
    public static final String c = "abcdef123456";  // API key!
}
```

Search for these patterns:
```bash
grep -rn 'public static final String' sources/ | grep '= "'
```

### Check BuildConfig

The `BuildConfig` class often contains unobfuscated build-time constants:

```bash
grep -rn 'BuildConfig\.' sources/
```

This may reveal:
- API base URLs
- Feature flags
- Version information
- Debug mode settings

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:110-126](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:70]()

---

## Example: Complete Analysis of Obfuscated Login Flow

### Goal
Understand how login authentication works in an obfuscated application.

### Step 1: Find Login-Related Strings

```bash
grep -rni 'login\|auth\|signin' sources/ resources/
```

Output:
```
resources/AndroidManifest.xml:45:  <activity android:name="com.example.app.ui.LoginActivity" />
sources/c/a/b/d.java:15:  @POST("auth/login")
sources/c/a/b/d.java:16:  Call<c.a.c.b> a(@Body c.a.c.a request);
```

### Step 2: Analyze the API Interface

File: `sources/c/a/b/d.java`
```java
package c.a.b;

public interface d {
    @POST("auth/login")
    Call<c.a.c.b> a(@Body c.a.c.a request);
    
    @POST("auth/refresh")  
    Call<c.a.c.b> b(@Header("Refresh-Token") String token);
}
```

**Findings**:
- `c.a.b.d` is the authentication API service
- `c.a.c.a` is the login request model
- `c.a.c.b` is the login response model
- Methods: `a()` = login, `b()` = refresh token

### Step 3: Find Where API is Created

```bash
grep -rn 'c\.a\.b\.d\.class' sources/
```

Output:
```
sources/c/a/g/h.java:23:  return retrofit.create(c.a.b.d.class);
```

File: `sources/c/a/g/h.java`
```java
@Module
@InstallIn(SingletonComponent.class)
public class h {
    @Provides
    @Singleton
    public c.a.b.d a(Retrofit retrofit) {
        return retrofit.create(c.a.b.d.class);
    }
}
```

**Finding**: Dagger module `c.a.g.h` provides `c.a.b.d` as a singleton.

### Step 4: Find Repository Usage

```bash
grep -rn 'c\.a\.b\.d' sources/ | grep -v '\.class\|interface'
```

Output:
```
sources/c/a/b/f.java:12:  private final c.a.b.d apiService;
```

File: `sources/c/a/b/f.java`
```java
public class f {
    private final c.a.b.d apiService;
    
    @Inject
    public f(c.a.b.d apiService) {
        this.apiService = apiService;
    }
    
    public Call<c.a.c.b> login(String username, String password) {
        c.a.c.a request = new c.a.c.a(username, password);
        return apiService.a(request);
    }
}
```

**Finding**: `c.a.b.f` is the authentication repository with a `login()` method.

### Step 5: Find ViewModel

```bash
grep -rn 'c\.a\.b\.f' sources/
```

Output:
```
sources/c/a/a/g.java:15:  private final c.a.b.f authRepo;
```

File: `sources/c/a/a/g.java`
```java
@HiltViewModel
public class g extends ViewModel {
    private final c.a.b.f authRepo;
    
    @Inject
    public g(c.a.b.f authRepo) {
        this.authRepo = authRepo;
    }
    
    public void performLogin(String user, String pass) {
        authRepo.login(user, pass).enqueue(new Callback<c.a.c.b>() {
            // handle response
        });
    }
}
```

**Finding**: `c.a.a.g` is the login ViewModel.

### Step 6: Trace to Activity

File: `com/example/app/ui/LoginActivity.java` (not obfuscated, from manifest)
```java
@AndroidEntryPoint
public class LoginActivity extends AppCompatActivity {
    @Inject
    c.a.a.g viewModel;  // LoginViewModel
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        
        findViewById(R.id.loginButton).setOnClickListener(v -> {
            String username = usernameField.getText().toString();
            String password = passwordField.getText().toString();
            viewModel.performLogin(username, password);
        });
    }
}
```

### Complete Flow Map

```
LoginActivity.onCreate()
  → findViewById(R.id.loginButton)
  → setOnClickListener()
    → c.a.a.g.performLogin() [LoginViewModel]
      → c.a.b.f.login() [AuthRepository]
        → c.a.b.d.a() [AuthApiService]
          → @POST("auth/login")
            → Network: POST https://api.example.com/auth/login
```

### Symbol Map

| Obfuscated | Actual Purpose | Type |
|------------|----------------|------|
| `c.a.b.d` | AuthApiService | Retrofit Interface |
| `c.a.b.d.a()` | login() | API Method |
| `c.a.b.d.b()` | refreshToken() | API Method |
| `c.a.b.f` | AuthRepository | Repository |
| `c.a.a.g` | LoginViewModel | ViewModel |
| `c.a.c.a` | LoginRequest | Data Model |
| `c.a.c.b` | LoginResponse | Data Model |
| `c.a.g.h` | AuthModule | Dagger Module |

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:151-164]()

---

## Troubleshooting Common Issues

### Issue: jadx fails with OutOfMemoryError

**Symptom**: Decompilation crashes on large obfuscated APKs.

**Solution**: Increase heap size:
```bash
export _JAVA_OPTIONS="-Xmx4g"
jadx --deobf -d output app.apk
```

Or directly:
```bash
jadx -Xmx4g --deobf -d output app.apk
```

### Issue: Decompiled code has many errors

**Symptom**: Output contains `/* ERROR */` comments or incomplete methods.

**Solution**: Use `--show-bad-code`:
```bash
jadx --deobf --show-bad-code -d output app.apk
```

This shows partially decompiled code instead of error placeholders, often providing enough context to understand the logic.

### Issue: Cannot find where a class is used

**Symptom**: `grep -rn 'ClassName'` returns too many results or irrelevant matches.

**Solution**: Use more specific patterns:
```bash
# Find constructor calls: new ClassName()
grep -rn 'new c\.a\.b\.d\(' sources/

# Find field declarations: private ClassName field;  
grep -rn 'c\.a\.b\.d [a-z]' sources/

# Find method parameters: method(ClassName param)
grep -rn '(.*c\.a\.b\.d ' sources/
```

### Issue: ProGuard mapping file doesn't match

**Symptom**: Using `--deobf-map mapping.txt` produces errors or incorrect names.

**Solution**: Verify the mapping file corresponds to the exact build:
- Check APK version against mapping file version
- ProGuard mappings are build-specific; even minor code changes create different mappings
- If mapping doesn't match, use `--deobf` (automatic) instead

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:53-70]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



This document describes the input file formats supported by the android-reverse-engineering-skill decompilation system, how formats are detected and validated, and how different formats route to different processing pipelines. The system supports five primary input formats: APK, XAPK, JAR, AAR, and DEX files, each with distinct characteristics and processing requirements.

For detailed information about the processing logic for specific formats, see:
- APK file processing: [APK Files](#8.1)
- XAPK bundle handling: [XAPK Bundles](#8.2)
- Java and Android library archives: [JAR and AAR Files](#8.3)

For the decompilation script implementation that handles format routing, see [decompile.sh: Decompilation Engine](#5.3).

---

## Supported File Formats

The decompilation system accepts five file format categories as input, validated by file extension during the argument parsing phase. All format handling logic is centralized in `decompile.sh`.

| Format | Extension | Type | Description | Primary Use Case |
|--------|-----------|------|-------------|------------------|
| APK | `.apk` | Android Package | Standard Android application package containing DEX bytecode, resources, manifest, and assets | Decompiling installed apps or downloaded APK files |
| XAPK | `.xapk` | Bundle Archive | ZIP archive containing multiple APKs (base + splits), OBB files, and manifest.json | Decompiling app bundles from third-party stores |
| JAR | `.jar` | Java Archive | Standard Java archive containing compiled .class files | Decompiling Java libraries or server-side components |
| AAR | `.aar` | Android Library | Android library archive containing compiled classes and Android resources | Analyzing Android SDK libraries and dependencies |
| DEX | `.dex` | Dalvik Bytecode | Raw Dalvik Executable bytecode without packaging | Direct bytecode analysis (less common) |

**Format Detection**: The system performs case-insensitive extension matching at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-79]() during input validation. Unsupported extensions result in immediate rejection with an error message.

**Sources**: [README.md:1-154](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Format Classification and Processing Requirements

The supported formats fall into two architectural categories based on their internal structure, which determines their processing requirements and engine compatibility.

### Format Classification Diagram

```mermaid
graph TB
    subgraph InputFormats["Input File Formats"]
        APK["APK<br/>.apk extension"]
        XAPK["XAPK<br/>.xapk extension"]
        JAR["JAR<br/>.jar extension"]
        AAR["AAR<br/>.aar extension"]
        DEX["DEX<br/>.dex extension"]
    end
    
    subgraph Categories["Format Categories"]
        AndroidFmt["Android Formats<br/>Contains DEX bytecode"]
        JavaFmt["Java Formats<br/>Contains .class bytecode"]
    end
    
    subgraph Characteristics["Internal Structure"]
        DEXContent["DEX bytecode<br/>classes.dex"]
        ClassContent[".class files<br/>Java bytecode"]
        Resources["Android resources<br/>XML, drawables, assets"]
        Manifest["AndroidManifest.xml"]
    end
    
    APK --> AndroidFmt
    AAR --> AndroidFmt
    DEX --> AndroidFmt
    JAR --> JavaFmt
    XAPK -->|"extracts to"| APK
    
    AndroidFmt --> DEXContent
    AndroidFmt --> Resources
    AndroidFmt --> Manifest
    JavaFmt --> ClassContent
    
    style AndroidFmt fill:#f9f9f9
    style JavaFmt fill:#f9f9f9
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-79]()

### Android Formats (DEX-based)

**Formats**: APK, AAR, DEX (and extracted XAPK components)

**Characteristics**:
- Contain Dalvik bytecode (`.dex` files)
- May include Android-specific resources (XML layouts, drawables, strings)
- Include `AndroidManifest.xml` defining app structure
- Optimized for Android Runtime (ART) execution

**Processing Requirements**:
- **jadx**: Native support, no conversion needed
- **fernflower**: Requires intermediate JAR conversion via dex2jar at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-223]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-223]()

### Java Formats (Class-based)

**Formats**: JAR

**Characteristics**:
- Contain Java bytecode (`.class` files)
- Standard Java archive structure
- No Android-specific metadata or resources

**Processing Requirements**:
- **jadx**: Native support
- **fernflower**: Native support, direct input at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:221-223]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:221-223]()

---

## Format Detection and Validation Flow

The decompilation script implements a strict validation pipeline before processing begins. This prevents unsupported files from entering the decompilation pipeline and provides clear error messages for invalid inputs.

### Format Validation Sequence

```mermaid
sequenceDiagram
    participant User
    participant ArgParser as "Argument Parser<br/>decompile.sh:48-58"
    participant Validator as "Input Validator<br/>decompile.sh:60-79"
    participant ExtCheck as "Extension Checker<br/>decompile.sh:71-79"
    participant Pipeline as "Decompilation Pipeline"
    
    User->>ArgParser: "decompile.sh app.apk"
    ArgParser->>ArgParser: "Parse INPUT_FILE variable"
    ArgParser->>Validator: "INPUT_FILE='app.apk'"
    
    Validator->>Validator: "Check file exists"
    alt File not found
        Validator->>User: "Error: File not found"
    end
    
    Validator->>ExtCheck: "Extract extension"
    ExtCheck->>ExtCheck: "ext = 'apk'"
    ExtCheck->>ExtCheck: "ext_lower = tr [:upper:] [:lower:]"
    ExtCheck->>ExtCheck: "case ext_lower in apk|xapk|jar|aar"
    
    alt Invalid extension
        ExtCheck->>User: "Error: Unsupported file type"
        ExtCheck->>User: "Expected .apk, .xapk, .jar, or .aar"
    end
    
    ExtCheck->>Pipeline: "ext_lower='apk', VALID"
    Pipeline->>Pipeline: "Route to processing"
```

**Validation Steps**:

1. **File Existence Check** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:66-69](): Verifies the input file path resolves to an existing file
2. **Extension Extraction** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-72](): Extracts extension using shell parameter expansion `${INPUT_FILE##*.}`
3. **Case Normalization** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:72](): Converts extension to lowercase for case-insensitive matching
4. **Whitelist Validation** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:73-79](): Matches against supported extensions using `case` statement
5. **Error Reporting**: Provides specific error messages identifying the rejected extension and listing valid options

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:60-79]()

---

## Format Routing and Processing Paths

Once validated, each format routes through a specific processing path determined by both the format type and the selected decompilation engine. The routing logic implements engine-specific compatibility requirements.

### Format-to-Engine Routing Matrix

```mermaid
graph LR
    subgraph Input["Input Formats"]
        APK["APK/AAR/DEX"]
        JAR["JAR"]
        XAPK["XAPK"]
    end
    
    subgraph Routes["Processing Routes"]
        DirectJADX["Direct jadx<br/>decompile.sh:164-188"]
        DirectFern["Direct Fernflower<br/>decompile.sh:221-223"]
        Dex2JarRoute["dex2jar conversion<br/>decompile.sh:204-220"]
        XAPKExtract["XAPK extraction<br/>decompile.sh:96-130"]
    end
    
    subgraph Engines["Decompilation Engines"]
        JADX["jadx<br/>run_jadx()"]
        Fernflower["Fernflower<br/>run_fernflower()"]
    end
    
    APK -->|"jadx engine"| DirectJADX
    APK -->|"fernflower engine"| Dex2JarRoute
    JAR -->|"jadx engine"| DirectJADX
    JAR -->|"fernflower engine"| DirectFern
    XAPK --> XAPKExtract
    XAPKExtract -->|"per APK"| APK
    
    DirectJADX --> JADX
    DirectFern --> Fernflower
    Dex2JarRoute -->|"produces JAR"| Fernflower
    
    style Dex2JarRoute fill:#f9f9f9
    style XAPKExtract fill:#f9f9f9
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-223]()

### Engine Compatibility Requirements

The system enforces different processing paths based on decompilation engine capabilities:

| Engine | APK/AAR Native Support | JAR Native Support | Requires Conversion |
|--------|----------------------|-------------------|---------------------|
| jadx | ✓ Yes | ✓ Yes | None |
| fernflower | ✗ No | ✓ Yes | APK/AAR → dex2jar → JAR |

**jadx Path** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-188]():
- Accepts all format types directly
- No intermediate conversion required
- Handles both DEX bytecode and class files natively
- Decodes Android resources automatically

**fernflower Path** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:190-255]():
- Requires JAR input format
- Android formats trigger dex2jar conversion at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-220]()
- Conversion produces intermediate `${BASENAME}-dex2jar.jar` file
- Intermediate JAR cleaned up after decompilation at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:252-254]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-255]()

---

## Decompilation Mode Processing

The system supports three decompilation modes that affect how formats are processed and where outputs are stored. Mode selection via `--engine` flag determines the processing strategy.

### Decompilation Mode Pipeline

```mermaid
stateDiagram-v2
    [*] --> ModeSelection: "INPUT_FILE validated"
    
    state ModeSelection {
        [*] --> CheckEngine: "--engine flag"
        CheckEngine --> SingleJADX: "engine=jadx"
        CheckEngine --> SingleFern: "engine=fernflower"
        CheckEngine --> BothEngines: "engine=both"
    }
    
    state SingleJADX {
        [*] --> FormatCheck1
        FormatCheck1 --> RunJADX: "All formats"
        RunJADX --> Output1: "output/sources/"
    }
    
    state SingleFern {
        [*] --> FormatCheck2
        FormatCheck2 --> DexConvert: "APK/AAR"
        FormatCheck2 --> RunFern: "JAR"
        DexConvert --> RunFern: "JAR produced"
        RunFern --> Output2: "output/sources/"
    }
    
    state BothEngines {
        [*] --> RunBoth
        RunBoth --> JADXPass: "Pass 1"
        RunBoth --> FernPass: "Pass 2"
        JADXPass --> JADXOut: "output/jadx/"
        FernPass --> FernOut: "output/fernflower/"
    }
    
    SingleJADX --> Complete
    SingleFern --> Complete
    BothEngines --> Complete
    Complete --> [*]
```

**Single Engine Mode** (default: jadx):
- Output location: `<output-dir>/sources/` at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:182]()
- Single processing pass
- Resources decoded (jadx only) to `<output-dir>/resources/`
- Deobfuscation mappings (if `--deobf`) written to `deobf-mapping.txt`

**Comparison Mode** (`--engine both`):
- Separate output directories: `<output-dir>/jadx/` and `<output-dir>/fernflower/` at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:296-299]()
- Both engines run sequentially at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:294-324]()
- File count comparison printed to stdout at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:305-323]()
- Enables side-by-side quality evaluation

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:285-324]()

---

## Format-Specific Processing Details

Each format type requires specialized handling during the decompilation pipeline. The system implements format-specific logic to handle structural differences and extract all relevant artifacts.

### Format Processing Characteristics Table

| Format | Archive Type | Extraction Required | Resource Handling | Multi-File Support |
|--------|-------------|-------------------|-------------------|-------------------|
| APK | ZIP | Auto (jadx) | XML decoding, drawables | Single package |
| XAPK | ZIP | Explicit unzip | Per-APK resources | Multiple APKs + OBBs |
| JAR | ZIP | Auto (jadx/fernflower) | None (Java archive) | Single archive |
| AAR | ZIP | Auto (jadx) | XML decoding, resources | Single library |
| DEX | Binary | None | None (bytecode only) | Single file |

### XAPK Special Processing

XAPK files receive unique treatment due to their bundle nature. The system implements a two-phase approach: extraction followed by per-APK decompilation.

**XAPK Processing Flow**:

1. **Archive Extraction** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:102-105](): Unzip to temporary directory using `mktemp`
2. **Manifest Inspection** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:107-112](): Display `manifest.json` if present for package metadata
3. **APK Discovery** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:114-129](): Find all `.apk` files recursively using `find`
4. **OBB Enumeration** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:345-355](): List `.obb` data files (not decompiled)
5. **Per-APK Decompilation** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362](): Each APK decompiled to separate subdirectory
6. **Cleanup** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:365](): Remove temporary extraction directory

**Output Structure for XAPK**:
```
<output-dir>/
├── xapk-manifest.json          # Bundle metadata
├── base/                       # Base APK decompilation
│   └── sources/
├── config.arm64_v8a/          # Architecture split
│   └── sources/
└── config.xxhdpi/             # Density split
    └── sources/
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-376]()

### APK and AAR Processing

Standard Android packages undergo identical processing with minor variations in resource availability.

**Processing Steps**:
1. **Direct jadx Input**: APK/AAR passed as-is to `jadx` command at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:177]()
2. **DEX Decompilation**: Internal `classes.dex` converted to Java source
3. **Resource Decoding**: XML resources, manifests, and assets decoded to `resources/` subdirectory
4. **Manifest Extraction**: `AndroidManifest.xml` parsed for structural analysis in Phase 3

**For fernflower Engine**:
1. **dex2jar Conversion** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:213-219](): Convert APK to JAR using `d2j-dex2jar`
2. **Intermediate JAR**: Created at `<output-dir>/${BASENAME}-dex2jar.jar`
3. **fernflower Decompilation**: Process converted JAR
4. **Cleanup**: Remove intermediate JAR at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:252-254]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-255]()

### JAR Processing

Java archives follow the simplest processing path with no format conversions required.

**Processing Steps**:
1. **Engine Selection**: Both jadx and fernflower accept JAR natively
2. **Direct Decompilation**: Pass JAR file directly to selected engine
3. **Class Extraction**: Decompile all `.class` files to `.java` sources
4. **No Resource Processing**: Java archives contain no Android resources

**Output**: Standard `sources/` directory containing package hierarchy of `.java` files.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-255]()

---

## Format-Specific Output Artifacts

Different input formats produce varying output artifacts based on their internal structure. The system preserves all extractable information for subsequent analysis phases.

### Output Artifacts by Format

```mermaid
graph TB
    subgraph Formats["Input Formats"]
        APK["APK"]
        XAPK["XAPK"]
        JAR["JAR"]
        AAR["AAR"]
    end
    
    subgraph CommonArtifacts["Common Artifacts"]
        JavaSrc["Java Source Files<br/>sources/**/*.java"]
    end
    
    subgraph AndroidArtifacts["Android-Specific Artifacts"]
        Manifest["AndroidManifest.xml<br/>resources/AndroidManifest.xml"]
        Resources["Decoded Resources<br/>resources/res/"]
        Assets["Assets<br/>resources/assets/"]
        DeobfMap["Deobfuscation Map<br/>deobf-mapping.txt"]
    end
    
    subgraph XAPKArtifacts["XAPK-Specific Artifacts"]
        XManifest["xapk-manifest.json<br/>Bundle metadata"]
        PerAPK["Per-APK subdirectories<br/>base/, config.arm64_v8a/, ..."]
    end
    
    APK --> JavaSrc
    APK --> Manifest
    APK --> Resources
    APK --> Assets
    APK --> DeobfMap
    
    AAR --> JavaSrc
    AAR --> Manifest
    AAR --> Resources
    
    JAR --> JavaSrc
    
    XAPK --> XManifest
    XAPK --> PerAPK
    PerAPK --> JavaSrc
    PerAPK --> Manifest
    PerAPK --> Resources
    
    style CommonArtifacts fill:#f9f9f9
    style AndroidArtifacts fill:#f9f9f9
    style XAPKArtifacts fill:#f9f9f9
```

**Common Artifacts (All Formats)**:
- **Java Source Files**: Decompiled source code in package hierarchy at `sources/`
- **Package Structure**: Preserved directory tree matching package declarations

**Android Format Artifacts (APK, AAR)**:
- **AndroidManifest.xml**: Application/library manifest with components, permissions, intents
- **Decoded Resources**: XML layouts, strings, drawables, colors in `resources/res/`
- **Assets**: Raw asset files in `resources/assets/`
- **Deobfuscation Map** (with `--deobf`): Mapping of obfuscated names to readable identifiers

**XAPK-Only Artifacts**:
- **xapk-manifest.json**: Bundle-level metadata copied to output root at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:340-342]()
- **Subdirectories**: One per APK split (base, config splits) at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362]()
- **OBB Reference**: List printed to stdout (OBBs not decompiled, data-only) at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:350-354]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-376]()

---

## Format Selection Guidelines

Choosing the appropriate input format depends on the source and analysis goals. Different formats provide different levels of information.

### Format Selection Decision Tree

```mermaid
graph TD
    Start["Source Material"] --> Q1{"Source Type?"}
    
    Q1 -->|"Installed app"| Device["Device/Emulator"]
    Q1 -->|"Downloaded package"| Download["Downloaded File"]
    Q1 -->|"Library dependency"| Library["Library/SDK"]
    Q1 -->|"Server component"| Server["Server JAR"]
    
    Device --> CheckInstall{"Can pull APK?"}
    CheckInstall -->|"Yes"| UseAPK["Use APK<br/>adb pull /data/app/..."]
    CheckInstall -->|"No"| UseXAPK["Find XAPK bundle<br/>from app store"]
    
    Download --> CheckExt{"File extension?"}
    CheckExt -->|".apk"| UseAPK
    CheckExt -->|".xapk"| UseXAPK2["Use XAPK<br/>Full bundle analysis"]
    CheckExt -->|".apks"| ConvertAPKS["Convert to XAPK<br/>or extract individual APKs"]
    
    Library --> LibType{"Library type?"}
    LibType -->|"Android library"| UseAAR["Use AAR<br/>Full resources + code"]
    LibType -->|"Java library"| UseJAR["Use JAR<br/>Code only"]
    
    Server --> UseJAR2["Use JAR<br/>Fernflower preferred"]
    
    UseAPK --> Decompile["decompile.sh"]
    UseXAPK --> Decompile
    UseXAPK2 --> Decompile
    UseAAR --> Decompile
    UseJAR --> Decompile
    UseJAR2 --> Decompile
```

**Recommendations**:

1. **APK**: Use for single applications with all splits bundled, or when resources are critical for analysis
2. **XAPK**: Preferred for apps using Android App Bundles with configuration splits (architecture, density, language)
3. **JAR**: Use for pure Java libraries, server-side code, or when resources are unnecessary
4. **AAR**: Required for Android libraries to access both code and Android-specific resources
5. **DEX**: Rarely used directly; extract from APK when analyzing specific DEX files in isolation

**Format Information Completeness**:
- **Most Complete**: XAPK (all splits + OBBs + manifest metadata)
- **Complete**: APK (app code + resources + manifest)
- **Code + Resources**: AAR (library code + Android resources)
- **Code Only**: JAR (pure Java bytecode)
- **Bytecode Only**: DEX (minimal metadata)

**Sources**: [README.md:1-154](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

# Page: APK Files

# APK Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



## Purpose and Scope

This document explains how APK (Android Package) files are processed by the android-reverse-engineering-skill system. It covers the internal structure of APK files, the two distinct decompilation paths (direct jadx processing vs. fernflower via dex2jar), resource decoding mechanisms, and output organization. For processing XAPK bundles, see [XAPK Bundles](#8.2). For JAR and AAR library archives, see [JAR and AAR Files](#8.3).

---

## APK File Structure

An APK file is a ZIP archive with a standardized Android application structure. The system treats APKs as ZIP files and processes their internal components differently depending on the selected decompilation engine.

### Internal APK Components

```mermaid
graph TB
    APK["APK File<br/>(ZIP Archive)"]
    
    subgraph "Code Components"
        ClassesDex["classes.dex<br/>(Dalvik Bytecode)"]
        Classes2Dex["classes2.dex<br/>(Additional DEX)"]
        ClassesNDex["classes3.dex, classes4.dex, ...<br/>(Multi-DEX)"]
    end
    
    subgraph "Resource Components"
        Manifest["AndroidManifest.xml<br/>(Binary XML)"]
        ResDir["res/<br/>(Layouts, Drawables, Values)"]
        Assets["assets/<br/>(Raw Files)"]
    end
    
    subgraph "Metadata"
        MetaInf["META-INF/<br/>(Signatures, Certificates)"]
        LibDir["lib/<br/>(Native Libraries .so)"]
    end
    
    APK --> ClassesDex
    APK --> Classes2Dex
    APK --> ClassesNDex
    APK --> Manifest
    APK --> ResDir
    APK --> Assets
    APK --> MetaInf
    APK --> LibDir
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:28-35]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:73-79]()

| Component | Format | Purpose | Decompilable |
|-----------|--------|---------|--------------|
| `classes.dex` | Dalvik bytecode | Primary application code | Yes (via jadx or dex2jar→fernflower) |
| `classes2.dex` ... | Dalvik bytecode | Additional code (multi-dex apps) | Yes (can extract and decompile individually) |
| `AndroidManifest.xml` | Binary XML | App metadata, permissions, components | Yes (decoded to readable XML) |
| `res/` | Binary XML + resources | UI layouts, strings, images | Yes (decoded by jadx/apktool) |
| `assets/` | Various formats | Raw application assets | No (copied as-is) |
| `lib/` | ELF shared objects (.so) | Native code | No (requires native reverse engineering tools) |
| `META-INF/` | Signatures | APK signing information | No (metadata only) |

---

## Decompilation Paths

The system provides two distinct decompilation paths for APK files, determined by the `--engine` parameter in [decompile.sh:18]().

### Path Overview

```mermaid
graph LR
    APK["app.apk"]
    
    subgraph "Path 1: jadx Direct Processing"
        JadxEngine["jadx"]
        JadxDex["DEX Parser<br/>(Built-in)"]
        JadxRes["Resource Decoder<br/>(Built-in)"]
        JadxJava["Java Source<br/>output/sources/"]
        JadxResOut["Decoded Resources<br/>output/resources/"]
    end
    
    subgraph "Path 2: Fernflower via dex2jar"
        Dex2Jar["dex2jar<br/>(d2j-dex2jar)"]
        ConvertedJar["Intermediate JAR<br/>(DEX→JAR conversion)"]
        FernEngine["fernflower.jar<br/>or vineflower.jar"]
        FernJava["Java Source<br/>output/sources/"]
    end
    
    APK --> JadxEngine
    JadxEngine --> JadxDex
    JadxEngine --> JadxRes
    JadxDex --> JadxJava
    JadxRes --> JadxResOut
    
    APK --> Dex2Jar
    Dex2Jar --> ConvertedJar
    ConvertedJar --> FernEngine
    FernEngine --> FernJava
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:14-27]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:28-35]()

---

### Path 1: Direct jadx Processing

The jadx decompiler can process APK files natively without intermediate conversions. This is the default engine (`--engine jadx`).

**Implementation:** [decompile.sh:163-188]()

```mermaid
sequenceDiagram
    participant Script as "decompile.sh"
    participant Jadx as "jadx CLI"
    participant APK as "app.apk"
    participant Output as "output/"
    
    Script->>Script: "Validate APK exists"
    Script->>Script: "Build jadx args array"
    Script->>Jadx: "jadx -d output/ --show-bad-code app.apk"
    Jadx->>APK: "Extract classes.dex"
    Jadx->>APK: "Extract classes2.dex, ..."
    Jadx->>Jadx: "Parse DEX bytecode"
    Jadx->>Jadx: "Decompile to Java AST"
    Jadx->>Output: "Write sources/*.java"
    Jadx->>APK: "Extract resources/"
    Jadx->>Jadx: "Decode binary XML"
    Jadx->>Output: "Write resources/*"
    Jadx-->>Script: "Exit code 0"
    Script->>Output: "Count Java files"
    Script->>Script: "Print structure summary"
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:163-188]()

**Key Options Applied:**

| Option | Purpose | Applied When |
|--------|---------|--------------|
| `-d <output-dir>` | Specifies output directory | Always ([decompile.sh:173]()) |
| `--show-bad-code` | Shows partially decompiled code | Always ([decompile.sh:176]()) |
| `--deobf` | Enables deobfuscation | If `DEOBF=true` ([decompile.sh:174]()) |
| `--no-res` | Skips resource decoding | If `NO_RES=true` ([decompile.sh:175]()) |

**Output Structure:**

```
output/
├── sources/
│   ├── com/
│   │   └── example/
│   │       └── app/
│   │           ├── MainActivity.java
│   │           ├── SplashActivity.java
│   │           └── ...
│   └── ...
└── resources/
    ├── AndroidManifest.xml
    ├── res/
    │   ├── layout/
    │   │   ├── activity_main.xml
    │   │   └── ...
    │   ├── values/
    │   │   ├── strings.xml
    │   │   └── ...
    │   └── drawable/
    └── assets/
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:33-35]()

---

### Path 2: Fernflower via dex2jar Pipeline

When using fernflower or vineflower (`--engine fernflower`), APK files require an intermediate conversion step because fernflower only accepts JAR input.

**Implementation:** [decompile.sh:190-255]()

```mermaid
graph TB
    Start["APK Input"]
    CheckExt{"ext_lower == 'apk'<br/>or 'aar'?"}
    FindDex2Jar["find_dex2jar()<br/>Search for d2j-dex2jar"]
    Dex2JarFound{"dex2jar<br/>available?"}
    ErrorDex2Jar["ERROR:<br/>dex2jar required<br/>Exit 1"]
    
    RunDex2Jar["d2j-dex2jar -f -o<br/>output/basename-dex2jar.jar<br/>app.apk"]
    
    JarCreated{"Converted JAR<br/>exists?"}
    ErrorConv["ERROR:<br/>dex2jar conversion failed<br/>Exit 1"]
    
    JarInput["Use converted JAR<br/>as jar_to_decompile"]
    
    FindFern["find_fernflower_jar()<br/>Locate fernflower.jar"]
    FernFound{"Fernflower JAR<br/>found?"}
    ErrorFern["ERROR:<br/>Fernflower JAR not found<br/>Exit 1"]
    
    RunFern["java -jar fernflower.jar<br/>-dgs=1 -mpm=60<br/>jar_to_decompile output/"]
    
    ExtractResult["Extract .java files<br/>from output JAR"]
    Cleanup["Remove intermediate<br/>dex2jar JAR"]
    Done["Java sources ready"]
    
    Start --> CheckExt
    CheckExt -->|Yes| FindDex2Jar
    CheckExt -->|No, .jar| JarInput
    
    FindDex2Jar --> Dex2JarFound
    Dex2JarFound -->|No| ErrorDex2Jar
    Dex2JarFound -->|Yes| RunDex2Jar
    
    RunDex2Jar --> JarCreated
    JarCreated -->|No| ErrorConv
    JarCreated -->|Yes| JarInput
    
    JarInput --> FindFern
    FindFern --> FernFound
    FernFound -->|No| ErrorFern
    FernFound -->|Yes| RunFern
    
    RunFern --> ExtractResult
    ExtractResult --> Cleanup
    Cleanup --> Done
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:190-255]()

**Critical Dependencies:**

The fernflower path requires two external tools:

1. **dex2jar** ([decompile.sh:152-161]()): Converts DEX bytecode to JAR format
   - Command variants: `d2j-dex2jar` or `d2j-dex2jar.sh`
   - Only required for APK/AAR input ([decompile.sh:205-211]())
   - Error message references [references/setup-guide.md](#6.1) for installation

2. **fernflower.jar** ([decompile.sh:133-150]()): Java decompiler
   - Located via `FERNFLOWER_JAR_PATH` environment variable or common paths
   - Alternatives: `vineflower.jar` (improved fork)
   - Produces higher-quality Java for complex generics and lambdas

**Fernflower Arguments Applied:**

| Argument | Purpose | Always Applied |
|----------|---------|----------------|
| `-dgs=1` | Decompile generic signatures | Yes ([decompile.sh:227]()) |
| `-mpm=60` | Max 60s per method (prevents hangs) | Yes ([decompile.sh:228]()) |
| `-ren=1` | Rename obfuscated identifiers | Only if `DEOBF=true` ([decompile.sh:230]()) |

**Why This Path Exists:**

Fernflower often produces more readable output for:
- Complex generic types
- Lambda expressions
- Try-with-resources statements
- Modern Java constructs

The comparison mode (`--engine both`) runs both paths to allow quality evaluation.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-223]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:225-237]()

---

## Resource Handling

APK resources (layouts, strings, images, AndroidManifest.xml) are stored in binary formats for optimization. Only jadx decodes these resources; fernflower operates purely on bytecode.

### Resource Decoding Behavior

```mermaid
graph TB
    subgraph "jadx Processing"
        JadxIn["APK Input"]
        JadxCode["Decompile DEX → Java"]
        JadxRes["Decode Binary XML"]
        JadxDrawables["Extract Drawables"]
        JadxManifest["Parse AndroidManifest.xml"]
        
        JadxCodeOut["sources/"]
        JadxResOut["resources/"]
        JadxManOut["resources/AndroidManifest.xml"]
        
        JadxIn --> JadxCode
        JadxIn --> JadxRes
        JadxIn --> JadxDrawables
        JadxIn --> JadxManifest
        
        JadxCode --> JadxCodeOut
        JadxRes --> JadxResOut
        JadxDrawables --> JadxResOut
        JadxManifest --> JadxManOut
    end
    
    subgraph "fernflower Processing"
        FernIn["APK → dex2jar → JAR"]
        FernCode["Decompile JAR → Java"]
        FernNoRes["Resources NOT decoded<br/>(JAR has no resources)"]
        
        FernCodeOut["sources/"]
        
        FernIn --> FernCode
        FernCode --> FernCodeOut
        FernCode -.->|"Resources skipped"| FernNoRes
    end
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:33-35]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-223]()

### Skipping Resource Decoding

The `--no-res` flag ([decompile.sh:17]()) speeds up jadx decompilation when only source code is needed:

```bash
decompile.sh --no-res --engine jadx app.apk
```

This applies the `--no-res` flag to jadx ([decompile.sh:175]()), producing only the `sources/` directory without `resources/`.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:175]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:18]()

---

## Multi-DEX Applications

Large Android applications exceed the 65,536 method limit of a single DEX file. These apps contain multiple DEX files (`classes.dex`, `classes2.dex`, `classes3.dex`, ...).

### Processing Multi-DEX APKs

Both jadx and dex2jar handle multi-DEX automatically:

- **jadx**: Automatically discovers and decompiles all `classes*.dex` files in the APK
- **dex2jar**: Processes all DEX files and merges them into a single JAR

### Manual Individual DEX Decompilation

For analyzing specific DEX files separately, extract and target them individually:

```bash
# Extract APK contents
unzip app.apk -d extracted/

# Decompile specific DEX file
jadx -d output extracted/classes2.dex
```

This workflow is documented in [jadx-usage.md:109-116]().

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:109-116]()

---

## Deobfuscation Support

ProGuard and R8 obfuscate APK bytecode by renaming classes, methods, and fields to single letters (`a.b.c.d`, method `a()`, etc.). The system supports deobfuscation through the `--deobf` flag.

### Deobfuscation Mechanisms

```mermaid
graph TB
    APK["Obfuscated APK"]
    DeobfFlag["--deobf flag"]
    
    subgraph "jadx Deobfuscation"
        JadxDeobf["jadx --deobf"]
        JadxAnalyze["Analyze bytecode<br/>heuristics"]
        JadxRename["Generate readable names<br/>(e.g., ClassC, methodA)"]
        JadxMapping["Create deobf-mapping.txt"]
        JadxOutput["Decompiled with<br/>readable names"]
    end
    
    subgraph "Fernflower Deobfuscation"
        FernDeobf["fernflower -ren=1"]
        FernRename["Rename identifiers<br/>in output"]
        FernOutput["Decompiled with<br/>readable names"]
    end
    
    APK --> DeobfFlag
    DeobfFlag --> JadxDeobf
    DeobfFlag --> FernDeobf
    
    JadxDeobf --> JadxAnalyze
    JadxAnalyze --> JadxRename
    JadxRename --> JadxMapping
    JadxRename --> JadxOutput
    
    FernDeobf --> FernRename
    FernRename --> FernOutput
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:59-68]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:51]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:174]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:229-231]()

### jadx Deobfuscation Features

When `--deobf` is enabled for jadx ([decompile.sh:174]()):

1. **Automatic Renaming**: jadx analyzes code structure and generates meaningful names
2. **Mapping File**: Creates `output/deobf-mapping.txt` showing original → renamed mappings ([jadx-usage.md:63]())
3. **Preservation**: Library classes and string constants remain unchanged (not obfuscated)

### Using ProGuard Mapping Files

If the original ProGuard mapping file is available, jadx can use it for precise deobfuscation:

```bash
jadx --deobf-map mapping.txt -d output app.apk
```

This is documented in [jadx-usage.md:66-68]() but not currently exposed in [decompile.sh]().

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:53-70]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:51]()

---

## Output Structure and File Counts

The decompilation scripts provide summary information about the output, including file counts and directory structure.

### Single Engine Output

For `--engine jadx` or `--engine fernflower`:

```
app-release-decompiled/
├── sources/
│   ├── com/
│   ├── org/
│   └── ...
└── resources/         (jadx only)
    ├── AndroidManifest.xml
    ├── res/
    └── assets/
```

The script prints:
- Java file count ([decompile.sh:183-187]())
- Top-level package structure ([decompile.sh:258-266]())

### Comparison Mode Output

For `--engine both`:

```
app-release-decompiled/
├── jadx/
│   ├── sources/
│   └── resources/
└── fernflower/
    └── sources/
```

The script prints ([decompile.sh:304-322]()):
- File count comparison (jadx vs. fernflower)
- Number of files with jadx warnings/errors (via `grep`)
- Suggestion to compare specific classes manually

**Comparison Statistics:**

| Metric | Source | Purpose |
|--------|--------|---------|
| Java file count | `find ... -name "*.java" \| wc -l` | Shows decompilation coverage |
| jadx warnings | `grep -rl 'JADX WARNING\|JADX ERROR'` | Identifies problematic files |
| Package structure | `find ... -mindepth 1 -maxdepth 3 -type d` | Shows application organization |

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:183-187]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:258-266]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:304-322]()

---

## Common APK Decompilation Workflows

### Quick Code-Only Decompilation

Fastest decompilation, skipping resources and showing partial code:

```bash
decompile.sh --no-res app.apk
```

Maps to: `jadx --no-res --show-bad-code -d output app.apk` ([jadx-usage.md:91-94]())

### Full Decompilation with Deobfuscation

Complete decompilation with readable names for obfuscated apps:

```bash
decompile.sh --deobf app.apk
```

Maps to: `jadx --deobf --show-bad-code -d output app.apk` ([jadx-usage.md:97-100]())

### Engine Comparison

Run both decompilers to evaluate output quality:

```bash
decompile.sh --engine both --deobf app.apk
```

Produces parallel outputs in `jadx/` and `fernflower/` subdirectories for side-by-side comparison.

### Specific DEX File Analysis

Extract and target individual DEX files from multi-dex APKs:

```bash
unzip app.apk -d extracted/
decompile.sh extracted/classes2.dex
```

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md:88-116]()
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:14-38]()

---

## File Type Detection and Validation

The script validates APK files through extension checking before processing.

**Validation Logic:** [decompile.sh:71-79]()

```bash
ext="${INPUT_FILE##*.}"
ext_lower=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
case "$ext_lower" in
  apk|xapk|jar|aar) ;;
  *)
    echo "Error: Unsupported file type '.$ext'. Expected .apk, .xapk, .jar, or .aar" >&2
    exit 1
    ;;
esac
```

APK files are identified by the `.apk` extension (case-insensitive). The script does not inspect internal file structure or magic bytes—it relies solely on file extension.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-79]()

---

## Integration with Analysis Phases

APK decompilation is Phase 2 of the five-phase workflow defined in [SKILL.md](#4). The decompiled output feeds into subsequent analysis phases:

| Phase | Consumes APK Output | Purpose |
|-------|---------------------|---------|
| Phase 3: Structure Analysis | `resources/AndroidManifest.xml` | Identifies app components, permissions, entry points |
| Phase 4: Call Flow Tracing | `sources/**/*.java` | Traces execution from Activities through ViewModels to network calls |
| Phase 5: API Extraction | `sources/**/*.java` | Searches for Retrofit interfaces, OkHttp builders, URL strings |

The decompilation script ([decompile.sh]()) is invoked directly by the SKILL.md orchestration layer during Phase 2.

**Sources:**
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

# Page: XAPK Bundles

# XAPK Bundles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



## Purpose and Scope

This page documents how the android-reverse-engineering-skill handles XAPK files, which are bundle archives containing multiple APK files and associated resources. XAPK is a distribution format used by third-party app stores to package split APKs, OBB data files, and metadata into a single downloadable archive.

For information about processing individual APK files, see [APK Files](#8.1). For JAR and AAR library formats, see [JAR and AAR Files](#8.3). For the general decompilation workflow, see [Phase 2: Decompilation](#4.2).

---

## XAPK File Structure

An XAPK file is a ZIP archive with a specific internal structure. The system automatically detects XAPK files by their `.xapk` extension and processes them differently from standalone APK files.

### XAPK Archive Contents

```mermaid
graph TB
    XAPK["XAPK Archive<br/>(ZIP Container)"]
    
    subgraph "Required Components"
        BaseAPK["base.apk<br/>(Main Application)"]
        Manifest["manifest.json<br/>(Bundle Metadata)"]
    end
    
    subgraph "Optional Components"
        SplitAPKs["Split APKs<br/>(config.*.apk)"]
        OBBMain["main.*.obb<br/>(Primary Data)"]
        OBBPatch["patch.*.obb<br/>(Update Data)"]
    end
    
    XAPK --> BaseAPK
    XAPK --> Manifest
    XAPK --> SplitAPKs
    XAPK --> OBBMain
    XAPK --> OBBPatch
    
    SplitAPKs --> ConfigArm["config.arm64_v8a.apk"]
    SplitAPKs --> ConfigX86["config.x86_64.apk"]
    SplitAPKs --> ConfigLang["config.en.apk<br/>config.es.apk"]
    SplitAPKs --> ConfigDPI["config.xxhdpi.apk"]
```

**Sources:** [README.md:3](), [README.md:86](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-130]()

---

## Automatic Extraction Process

The `decompile.sh` script automatically detects XAPK files and extracts them before decompilation. This extraction is transparent to the user.

### Extraction Workflow

```mermaid
stateDiagram-v2
    [*] --> DetectExtension
    
    DetectExtension --> IsXAPK: ext_lower == "xapk"
    DetectExtension --> RegularDecompile: Other format
    
    IsXAPK --> CreateTempDir: mktemp -d
    CreateTempDir --> UnzipArchive: unzip -qo
    
    UnzipArchive --> ReadManifest: Check manifest.json
    ReadManifest --> DisplayManifest: If exists
    DisplayManifest --> FindAPKs
    ReadManifest --> FindAPKs: If missing
    
    FindAPKs --> ValidateAPKs: find ... -name "*.apk"
    ValidateAPKs --> Error: No APKs found
    ValidateAPKs --> ListAPKs: APKs found
    
    ListAPKs --> DecompileLoop: Process each APK
    DecompileLoop --> CleanupTemp: rm -rf temp_dir
    CleanupTemp --> [*]
    
    Error --> [*]
    RegularDecompile --> [*]
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:102-130]()

---

## Implementation Details

### Temporary Directory Creation

The extraction process creates a temporary directory to hold the XAPK contents during processing:

| Component | Implementation | Location |
|-----------|----------------|----------|
| Temp directory | `mktemp -d "${TMPDIR:-/tmp}/xapk-extract-XXXXXX"` | [decompile.sh:103]() |
| Extraction command | `unzip -qo "$INPUT_FILE_ABS" -d "$XAPK_EXTRACTED_DIR"` | [decompile.sh:105]() |
| Cleanup | `rm -rf "$XAPK_EXTRACTED_DIR"` | [decompile.sh:365]() |

The `-q` flag suppresses unzip output, and `-o` overwrites existing files without prompting.

### APK Discovery

After extraction, the script locates all APK files within the extracted directory tree:

```mermaid
graph LR
    FindCmd["find command"]
    
    FindCmd --> SearchPath["$XAPK_EXTRACTED_DIR"]
    FindCmd --> Pattern["-name '*.apk'"]
    FindCmd --> NullTerm["-print0"]
    FindCmd --> Sort["sort -z"]
    
    Sort --> Array["XAPK_APK_FILES array"]
    
    Array --> Validate["Check count > 0"]
    Validate --> ErrorExit["Exit if empty"]
    Validate --> ProcessList["Process each APK"]
```

**Code Implementation:**

```bash
while IFS= read -r -d '' apk_file; do
  XAPK_APK_FILES+=("$apk_file")
done < <(find "$XAPK_EXTRACTED_DIR" -name "*.apk" -print0 | sort -z)
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:115-117]()

---

## Multi-APK Decompilation

Each APK found within the XAPK bundle is decompiled into its own subdirectory. This preserves the split structure and allows analysis of individual components.

### Decompilation Loop

```mermaid
sequenceDiagram
    participant Script as decompile.sh
    participant Array as XAPK_APK_FILES[]
    participant Func as decompile_single()
    participant Engine as jadx/fernflower
    participant Output as OUTPUT_DIR/
    
    Script->>Array: Iterate over APK files
    
    loop For each APK
        Array->>Script: Get apk_file path
        Script->>Script: Extract apk_name<br/>(basename without .apk)
        Script->>Func: decompile_single(<br/>  apk_file,<br/>  OUTPUT_DIR/apk_name,<br/>  "apk_name.apk")
        
        Func->>Engine: Run selected engine
        Engine->>Output: Write to apk_name/sources/
        
        Func->>Script: Return
    end
    
    Script->>Output: Complete
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362]()

### Output Directory Structure

For an XAPK containing multiple APKs, the output structure separates each component:

```
app-bundle-decompiled/
├── xapk-manifest.json          # Copied from XAPK
├── base/                        # Main application APK
│   └── sources/
│       └── com/example/app/
├── config.arm64_v8a/           # Architecture split
│   └── sources/
│       └── lib/
├── config.en/                   # Language split  
│   └── sources/
│       └── res/values/
└── config.xxhdpi/              # DPI split
    └── sources/
        └── res/drawable/
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:337-370]()

---

## Manifest Preservation

The XAPK `manifest.json` file contains metadata about the bundle, including version information, package name, and split APK specifications. The script preserves this metadata for reference.

### Manifest Handling

```mermaid
graph TB
    CheckManifest["Check manifest.json exists"]
    
    CheckManifest --> Display["Display to stdout"]
    CheckManifest --> Copy["Copy to output<br/>as xapk-manifest.json"]
    
    Display --> Continue["Continue decompilation"]
    Copy --> Continue
```

**Code Locations:**

| Operation | Code Reference |
|-----------|----------------|
| Display manifest during extraction | [decompile.sh:107-112]() |
| Copy manifest to output directory | [decompile.sh:340-342]() |

The manifest is displayed during extraction to provide immediate feedback about the bundle contents:

```bash
if [[ -f "$XAPK_EXTRACTED_DIR/manifest.json" ]]; then
  echo "XAPK manifest found:"
  cat "$XAPK_EXTRACTED_DIR/manifest.json"
  echo
fi
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:108-112](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:340-342]()

---

## OBB File Handling

XAPK archives may contain OBB (Opaque Binary Blob) files, which are data archives used by Android apps to store large assets like game levels, videos, or textures. These files are not decompilable and are handled differently from APK files.

### OBB Detection and Reporting

The script identifies OBB files and reports them to the user, but does not attempt to decompile them:

```mermaid
graph LR
    FindOBB["find ... -name '*.obb'"]
    
    FindOBB --> CheckCount["Check count > 0"]
    CheckCount --> NoOBB["Skip (no output)"]
    CheckCount --> HasOBB["List OBB files"]
    
    HasOBB --> ShowName["Display filename"]
    HasOBB --> ShowSize["Display size (du -h)"]
    
    ShowName --> Continue["Continue"]
    ShowSize --> Continue
    NoOBB --> Continue
```

**Implementation:**

```bash
obb_files=()
while IFS= read -r -d '' obb; do
  obb_files+=("$obb")
done < <(find "$XAPK_EXTRACTED_DIR" -name "*.obb" -print0 2>/dev/null)

if [[ ${#obb_files[@]} -gt 0 ]]; then
  echo "OBB files found (not decompiled, data-only):"
  for obb in "${obb_files[@]}"; do
    echo "  - $(basename "$obb") ($(du -h "$obb" | cut -f1))"
  done
fi
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:345-355]()

### OBB File Types

| OBB Type | Filename Pattern | Purpose |
|----------|-----------------|---------|
| Main OBB | `main.<version>.<package>.obb` | Primary expansion data |
| Patch OBB | `patch.<version>.<package>.obb` | Update/patch data |

These files are ZIP archives containing game assets or media files. They are not decompiled because they contain data resources, not executable code.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:345-355]()

---

## Complete XAPK Processing Flow

The following diagram shows the complete code flow for XAPK processing, mapping high-level operations to specific script sections:

```mermaid
graph TB
    Start["decompile.sh invoked<br/>with .xapk file"]
    
    Start --> ParseArgs["Parse arguments<br/>[decompile.sh:41-58]()"]
    ParseArgs --> ValidateInput["Validate input file<br/>[decompile.sh:61-79]()"]
    
    ValidateInput --> CheckExt["Check ext_lower == 'xapk'<br/>[decompile.sh:102]()"]
    
    CheckExt --> CreateTemp["XAPK_EXTRACTED_DIR =<br/>mktemp -d<br/>[decompile.sh:103]()"]
    
    CreateTemp --> Extract["unzip -qo<br/>[decompile.sh:105]()"]
    
    Extract --> ManifestCheck["Check manifest.json<br/>[decompile.sh:108]()"]
    ManifestCheck --> DisplayManifest["cat manifest.json<br/>[decompile.sh:110]()"]
    
    DisplayManifest --> FindAPKs["find ... -name '*.apk'<br/>[decompile.sh:115-117]()"]
    
    FindAPKs --> ValidateAPKs["Check array not empty<br/>[decompile.sh:119]()"]
    ValidateAPKs --> ErrorNoAPK["Exit 1<br/>[decompile.sh:122]()"]
    ValidateAPKs --> CreateOutput["mkdir -p OUTPUT_DIR<br/>[decompile.sh:337]()"]
    
    CreateOutput --> CopyManifest["cp manifest.json<br/>to xapk-manifest.json<br/>[decompile.sh:340-342]()"]
    
    CopyManifest --> FindOBB["Find OBB files<br/>[decompile.sh:345-348]()"]
    FindOBB --> ListOBB["Display OBB list<br/>[decompile.sh:349-355]()"]
    
    ListOBB --> LoopStart["for apk_file in<br/>XAPK_APK_FILES<br/>[decompile.sh:357]()"]
    
    LoopStart --> ExtractName["apk_name = basename<br/>[decompile.sh:358]()"]
    ExtractName --> CallDecompile["decompile_single(<br/>  apk_file,<br/>  OUTPUT_DIR/apk_name,<br/>  label)<br/>[decompile.sh:361]()"]
    
    CallDecompile --> RunEngine["Execute engine<br/>(jadx/fernflower/both)<br/>[decompile.sh:269-328]()"]
    
    RunEngine --> NextAPK["Next APK"]
    NextAPK --> LoopStart
    NextAPK --> CleanupTemp["rm -rf<br/>XAPK_EXTRACTED_DIR<br/>[decompile.sh:365]()"]
    
    CleanupTemp --> Complete["Display completion<br/>[decompile.sh:368-370]()"]
    
    Complete --> End["Exit 0"]
    ErrorNoAPK --> End
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:102-375]()

---

## Usage Examples

### Basic XAPK Decompilation

```bash
bash scripts/decompile.sh app-bundle.xapk
```

This command:
1. Extracts the XAPK archive to a temporary directory
2. Discovers all APK files inside
3. Decompiles each APK using jadx (default engine)
4. Places output in `app-bundle-decompiled/` with subdirectories for each APK
5. Copies the manifest as `xapk-manifest.json`
6. Cleans up the temporary extraction directory

**Sources:** [README.md:86]()

### XAPK with Engine Comparison

```bash
bash scripts/decompile.sh --engine both app-bundle.xapk
```

For each APK in the bundle, this creates both `jadx/` and `fernflower/` subdirectories, allowing comparison of decompiler output quality.

Output structure:
```
app-bundle-decompiled/
├── xapk-manifest.json
├── base/
│   ├── jadx/sources/
│   └── fernflower/sources/
└── config.arm64_v8a/
    ├── jadx/sources/
    └── fernflower/sources/
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:294-323]()

### XAPK with Deobfuscation

```bash
bash scripts/decompile.sh --deobf app-bundle.xapk
```

The `--deobf` flag applies to all APKs within the bundle, attempting to rename obfuscated class and method names in each component.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:51](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:174]()

---

## Command Line Interface

The XAPK-specific behavior is transparent when using the `/decompile` command:

```
/decompile path/to/app-bundle.xapk
```

The skill automatically:
- Detects the XAPK format
- Extracts and processes all APKs
- Organizes output by component
- Reports the structure

**Sources:** [plugins/android-reverse-engineering/commands/decompile.md](), [README.md:56]()

---

## Error Conditions

### No APKs Found

If the XAPK archive is malformed or contains no `.apk` files:

```
Error: No APK files found inside XAPK archive.
```

The script exits with code 1 and cleans up the temporary directory.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:119-123]()

### Extraction Failure

If `unzip` fails (corrupted archive, insufficient permissions):

```bash
set -euo pipefail
```

The script exits immediately due to `set -e`, preventing further processing of invalid data.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:3]()

---

## Performance Considerations

XAPK processing requires additional I/O operations:

| Operation | Cost | Mitigation |
|-----------|------|------------|
| Extraction | Full archive decompression | Uses temporary directory on same filesystem |
| APK discovery | Directory tree traversal | Limited by `find` with specific pattern |
| Multiple decompilations | N × single APK time | Unavoidable; each APK is independent |
| Cleanup | Recursive directory removal | Fast with `rm -rf` |

For large XAPK files (>1GB) with many split APKs, total processing time scales linearly with the number of APK files and their individual sizes.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:102-375]()

---

# Page: JAR and AAR Files

# JAR and AAR Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/fernflower-usage.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



## Purpose and Scope

This page documents how the android-reverse-engineering-skill processes JAR (Java Archive) and AAR (Android Archive) files. Both formats contain compiled bytecode but differ in structure and content. Understanding how each decompilation engine handles these formats is essential for choosing the optimal workflow.

For APK file processing, see [8.1](#8.1). For XAPK bundle handling, see [8.2](#8.2). For detailed engine-specific options, see [6.2](#6.2) (jadx) and [6.3](#6.3) (Fernflower).

---

## JAR Files: Pure Java Archives

### Format Characteristics

JAR files are standard Java archive formats containing:
- Compiled `.class` files organized by package structure
- Optional resources (properties files, text files, etc.)
- Manifest metadata in `META-INF/MANIFEST.MF`
- No Android-specific components (no DEX bytecode, no Android resources)

JAR files use standard Java bytecode, making them directly compatible with Java-based decompilers without intermediate conversion.

### Processing with jadx

The jadx decompiler handles JAR files natively through its Java bytecode reader. When invoked on a JAR file:

```
jadx -d output/ library.jar
```

Output structure:
```
output/
├── sources/
│   └── com/example/library/
│       ├── Class1.java
│       └── Class2.java
└── resources/
    └── META-INF/
        └── MANIFEST.MF
```

**Engine invocation**: [decompile.sh:164-188]()

Sources: [decompile.sh:164-188](), [fernflower-usage.md:17-26]()

### Processing with Fernflower/Vineflower

Fernflower specializes in Java bytecode decompilation and often produces higher-quality output for complex Java constructs:

```bash
java -jar fernflower.jar -dgs=1 -mpm=60 library.jar output/
```

Fernflower produces a JAR file containing `.java` sources in the output directory. The script automatically extracts this JAR:

```
output/
└── sources/
    └── com/example/library/
        ├── Class1.java
        └── Class2.java
```

**Note**: Fernflower does not decode resources beyond standard JAR entries. No Android-specific resource decoding occurs.

**Engine invocation**: [decompile.sh:191-255]()

Sources: [decompile.sh:191-255](), [fernflower-usage.md:17-26](), [fernflower-usage.md:90-105]()

### Engine Selection for JAR Files

| Scenario | Recommended Engine | Rationale |
|----------|-------------------|-----------|
| Standard Java library | `fernflower` | Better handling of generics, lambdas, streams |
| Large JAR (>10MB) | `jadx` | Faster processing, lower memory usage |
| Complex generic signatures | `fernflower` | Superior type inference with `-dgs=1` |
| Quick overview needed | `jadx` | Faster execution, simpler command |
| Obfuscated library | `both` | Compare outputs to find clearer decompilation |

Sources: [fernflower-usage.md:5-15]()

---

## AAR Files: Android Library Archives

### Format Characteristics

AAR (Android Archive) files are Android-specific library packages containing:
- `classes.jar` — compiled Java/Kotlin classes in DEX format
- `AndroidManifest.xml` — library manifest with component declarations
- `res/` — Android resources (layouts, drawables, values)
- `R.txt` — resource ID mappings
- `libs/` — optional native libraries (.so files)
- `proguard.txt` — optional ProGuard rules

**Critical distinction**: Unlike JAR files, AAR files contain DEX bytecode (not standard Java bytecode) in the embedded `classes.jar`.

### AAR Structure Diagram

```mermaid
graph TB
    AAR["library.aar<br/>(ZIP container)"]
    
    AAR --> ClassesJar["classes.jar<br/>(DEX bytecode, not Java)"]
    AAR --> Manifest["AndroidManifest.xml"]
    AAR --> ResDir["res/<br/>(layouts, drawables, values)"]
    AAR --> RTxt["R.txt<br/>(resource IDs)"]
    AAR --> LibsDir["libs/<br/>(optional .so files)"]
    AAR --> ProguardTxt["proguard.txt<br/>(optional)"]
    
    ClassesJar --> Classes["Compiled classes<br/>in Dalvik bytecode"]
```

Sources: [decompile.sh:71-79]()

### Processing with jadx

The jadx decompiler understands AAR structure and processes DEX bytecode directly:

```bash
jadx -d output/ library.aar
```

jadx automatically:
1. Extracts the AAR ZIP structure
2. Locates `classes.jar` and decodes DEX bytecode
3. Decodes Android XML resources
4. Produces Java source and readable resources

**File type detection**: [decompile.sh:71-79]()
**jadx execution**: [decompile.sh:164-188]()

Sources: [decompile.sh:71-79](), [decompile.sh:164-188]()

### Processing with Fernflower (via dex2jar)

Fernflower cannot read DEX bytecode directly. For AAR files, the script implements a conversion pipeline:

#### AAR to Java Source Pipeline

```mermaid
sequenceDiagram
    participant Script as decompile.sh
    participant Detector as File Type Detection
    participant Dex2Jar as d2j-dex2jar
    participant FF as fernflower.jar
    participant Output as Output Directory
    
    Script->>Detector: Check file extension
    Detector-->>Script: Detected: .aar
    
    Script->>Script: Check ENGINE=fernflower
    Script->>Script: find_dex2jar()
    
    Note over Script: Required conversion path
    
    Script->>Dex2Jar: d2j-dex2jar -f -o converted.jar library.aar
    Dex2Jar->>Dex2Jar: Extract classes.jar from AAR
    Dex2Jar->>Dex2Jar: Convert DEX → Java bytecode
    Dex2Jar-->>Script: converted.jar (Java bytecode)
    
    Script->>FF: java -jar fernflower.jar<br/>-dgs=1 -mpm=60<br/>converted.jar output/
    FF->>FF: Decompile Java bytecode
    FF-->>Output: output/converted.jar<br/>(contains .java files)
    
    Script->>Script: unzip -qo output/converted.jar<br/>-d output/sources/
    Script->>Script: rm converted.jar
    
    Script-->>Output: output/sources/<br/>(extracted .java files)
```

**Conversion detection**: [decompile.sh:205-211]()
**dex2jar invocation**: [decompile.sh:213-220]()
**JAR extraction**: [decompile.sh:238-249]()

Sources: [decompile.sh:205-220](), [decompile.sh:238-249](), [fernflower-usage.md:73-88](), [fernflower-usage.md:90-99]()

### Engine Routing Logic

```mermaid
flowchart TD
    Start["INPUT_FILE = library.aar"]
    
    CheckExt["ext_lower = 'aar'<br/>[decompile.sh:71-79]"]
    
    CheckEngine{"ENGINE?<br/>[decompile.sh:285-324]"}
    
    JadxPath["ENGINE = 'jadx'"]
    FernPath["ENGINE = 'fernflower'"]
    BothPath["ENGINE = 'both'"]
    
    JadxExec["run_jadx(out_dir)<br/>[decompile.sh:164-188]"]
    JadxNative["jadx processes AAR directly<br/>DEX bytecode + resources"]
    
    FernCheck{"dex2jar<br/>available?<br/>[decompile.sh:207-211]"}
    
    FernError["Error: dex2jar required<br/>for AAR with fernflower"]
    
    FernConvert["d2j-dex2jar -f -o<br/>converted.jar library.aar<br/>[decompile.sh:215]"]
    
    FernExec["java -jar fernflower.jar<br/>-dgs=1 -mpm=60<br/>converted.jar output/<br/>[decompile.sh:236]"]
    
    BothJadx["run_jadx(out_dir/jadx)"]
    BothFern["run_fernflower(out_dir/fernflower)"]
    
    Output["Decompiled sources"]
    
    Start --> CheckExt
    CheckExt --> CheckEngine
    
    CheckEngine -->|jadx| JadxPath
    CheckEngine -->|fernflower| FernPath
    CheckEngine -->|both| BothPath
    
    JadxPath --> JadxExec
    JadxExec --> JadxNative
    JadxNative --> Output
    
    FernPath --> FernCheck
    FernCheck -->|No| FernError
    FernCheck -->|Yes| FernConvert
    FernConvert --> FernExec
    FernExec --> Output
    
    BothPath --> BothJadx
    BothPath --> BothFern
    BothJadx --> Output
    BothFern --> Output
```

Sources: [decompile.sh:71-87](), [decompile.sh:205-220](), [decompile.sh:285-324]()

---

## Engine Preferences and Recommendations

### JAR Files

| Engine | Advantages | Disadvantages |
|--------|-----------|---------------|
| **jadx** | • Direct bytecode support<br/>• Faster processing<br/>• Resource extraction | • Less accurate on complex generics<br/>• May struggle with lambda chains |
| **fernflower** | • Superior Java construct handling<br/>• Better generic type inference<br/>• Cleaner lambda decompilation | • Slower on large files<br/>• No resource decoding<br/>• Requires extraction step |

**Default choice**: `fernflower` for libraries with complex modern Java features, `jadx` for quick analysis.

### AAR Files

| Engine | Advantages | Disadvantages |
|--------|-----------|---------------|
| **jadx** | • Native AAR support<br/>• Decodes Android resources<br/>• Single-step process<br/>• Extracts AndroidManifest.xml | • May produce less accurate Java for complex classes |
| **fernflower** | • Higher quality Java output<br/>• Better type inference | • Requires dex2jar dependency<br/>• No resource decoding<br/>• Two-step conversion process<br/>• Loses Android-specific metadata |

**Default choice**: `jadx` for AAR files unless specific Java class decompilation quality is critical.

**Recommendation matrix** from documentation: [fernflower-usage.md:5-15]()

Sources: [fernflower-usage.md:5-15]()

---

## Output Structure Comparison

### JAR File Output

#### jadx Output Structure
```
library-decompiled/
├── sources/
│   └── com/company/library/
│       ├── LibraryClass.java
│       ├── Utils.java
│       └── internal/
│           └── InternalHelper.java
└── resources/
    ├── META-INF/
    │   └── MANIFEST.MF
    └── config.properties
```

#### fernflower Output Structure
```
library-decompiled/
└── sources/
    ├── com/company/library/
    │   ├── LibraryClass.java
    │   ├── Utils.java
    │   └── internal/
    │       └── InternalHelper.java
    └── META-INF/
        └── MANIFEST.MF
```

**Note**: Fernflower includes JAR metadata in the sources tree but does not separately decode resources.

### AAR File Output

#### jadx Output Structure
```
library-decompiled/
├── sources/
│   └── com/company/library/
│       ├── LibraryActivity.java
│       ├── CustomView.java
│       └── R.java
└── resources/
    ├── AndroidManifest.xml
    ├── res/
    │   ├── layout/
    │   │   └── custom_view.xml
    │   ├── values/
    │   │   ├── attrs.xml
    │   │   └── strings.xml
    │   └── drawable/
    │       └── icon.xml
    └── proguard.txt
```

#### fernflower Output Structure (via dex2jar)
```
library-decompiled/
└── sources/
    └── com/company/library/
        ├── LibraryActivity.java
        └── CustomView.java
```

**Key difference**: fernflower via dex2jar produces only Java sources. All Android-specific resources, manifests, and metadata are discarded during DEX→JAR conversion.

Sources: [decompile.sh:182-187](), [decompile.sh:238-249](), [fernflower-usage.md:101-105]()

---

## Implementation Details

### File Type Detection

The script uses extension-based detection with case normalization:

```bash
ext="${INPUT_FILE##*.}"
ext_lower=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
case "$ext_lower" in
  apk|xapk|jar|aar) ;;
  *)
    echo "Error: Unsupported file type '.$ext'" >&2
    exit 1
    ;;
esac
```

**Source**: [decompile.sh:71-79]()

This handles file extensions in any case (`.JAR`, `.Aar`, `.jar` all accepted).

### Conditional dex2jar Requirement

The script checks if DEX→JAR conversion is needed based on two conditions:

```bash
if [[ "$ext_lower" == "apk" || "$ext_lower" == "aar" ]]; then
  local d2j
  if ! d2j=$(find_dex2jar); then
    echo "Error: dex2jar is required to use Fernflower on .$ext_lower files." >&2
    return 1
  fi
  # Conversion logic...
fi
```

**Source**: [decompile.sh:205-211]()

This means:
- **JAR + fernflower**: No conversion needed, direct decompilation
- **AAR + fernflower**: dex2jar required, fails if missing
- **AAR + jadx**: No conversion needed, jadx handles DEX natively

### Fernflower JAR Location

The script searches multiple locations for the Fernflower/Vineflower JAR:

```bash
find_fernflower_jar() {
  if [[ -n "${FERNFLOWER_JAR_PATH:-}" ]] && [[ -f "$FERNFLOWER_JAR_PATH" ]]; then
    echo "$FERNFLOWER_JAR_PATH"
    return
  fi
  for candidate in \
    "$HOME/fernflower/build/libs/fernflower.jar" \
    "$HOME/vineflower/build/libs/vineflower.jar" \
    "$HOME/fernflower/fernflower.jar" \
    "$HOME/vineflower/vineflower.jar"; do
    if [[ -f "$candidate" ]]; then
      echo "$candidate"
      return
    fi
  done
  return 1
}
```

**Source**: [decompile.sh:133-150]()

Priority order:
1. `$FERNFLOWER_JAR_PATH` environment variable
2. Build output directories (`build/libs/`)
3. Home directory installations

### Comparison Mode for JAR/AAR

When using `--engine both`, the script runs both decompilers in parallel:

```bash
both)
  echo "--- Pass 1: jadx ---"
  run_jadx "$out_dir/jadx"
  echo
  echo "--- Pass 2: Fernflower ---"
  run_fernflower "$out_dir/fernflower"
  
  # Statistics comparison
  jadx_count=$(find "$out_dir/jadx/sources" -name "*.java" | wc -l)
  ff_count=$(find "$out_dir/fernflower/sources" -name "*.java" | wc -l)
  echo "jadx:        $jadx_count Java files"
  echo "Fernflower:  $ff_count Java files"
```

**Source**: [decompile.sh:294-322]()

Output structure for comparison mode:
```
library-decompiled/
├── jadx/
│   ├── sources/
│   └── resources/
└── fernflower/
    └── sources/
```

This allows side-by-side comparison of the same classes decompiled by different engines.

Sources: [decompile.sh:294-322]()

---

## Command Examples

### Decompile JAR with jadx (default)
```bash
./scripts/decompile.sh mylib.jar
```
Output: `mylib-decompiled/sources/`

### Decompile JAR with Fernflower
```bash
./scripts/decompile.sh --engine fernflower mylib.jar
```
Output: `mylib-decompiled/sources/`

### Decompile AAR with resource decoding
```bash
./scripts/decompile.sh android-library.aar
```
Output: `android-library-decompiled/sources/` and `android-library-decompiled/resources/`

### Decompile AAR with both engines
```bash
./scripts/decompile.sh --engine both android-library.aar
```
Output: 
- `android-library-decompiled/jadx/sources/` (with resources)
- `android-library-decompiled/fernflower/sources/` (code only)

### Decompile obfuscated AAR with deobfuscation
```bash
./scripts/decompile.sh --deobf --engine fernflower obfuscated-lib.aar
```
Applies `-ren=1` renaming to obfuscated identifiers during Fernflower decompilation.

Sources: [decompile.sh:5-38]()

---

## Supported Formats Summary

| Format | Extension | jadx Support | fernflower Support | Conversion Required |
|--------|-----------|--------------|-------------------|---------------------|
| Java Archive | `.jar` | Native | Native | No |
| Android Archive | `.aar` | Native (DEX) | Via dex2jar | Yes (for fernflower) |
| Compressed JAR | `.zip` | If contains classes | Yes | No |

**Tool availability check**: [decompile.sh:153-161]() (dex2jar)
**Engine routing**: [decompile.sh:285-324]()

Sources: [decompile.sh:71-79](), [fernflower-usage.md:90-99]()

---

# Page: Appendix

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This appendix provides supplementary reference information about the android-reverse-engineering-skill repository that does not fit into the main technical documentation. It covers licensing terms under which the code is distributed and repository configuration settings that ensure consistent file handling across different development environments.

For information about external tool licenses (jadx, Fernflower, etc.), see [Setup and Installation Guide](#6.1). For plugin metadata and marketplace registration, see [Claude Code Plugin Integration](#2).

---

## Licensing

The android-reverse-engineering-skill is distributed under the Apache License, Version 2.0. This license applies to all original code, scripts, documentation, and configuration files in the repository located at `https://github.com/SimoneAvogadro/android-reverse-engineering-skill`.

### License Grant Structure

The Apache 2.0 license provides several distinct grants to users:

| Grant Type | Scope | Key Permissions |
|------------|-------|-----------------|
| **Copyright License** | Perpetual, worldwide, non-exclusive | Reproduce, prepare derivative works, publicly display, publicly perform, sublicense, and distribute |
| **Patent License** | Perpetual, worldwide, non-exclusive | Make, have made, use, offer to sell, sell, import, and otherwise transfer |
| **Trademark Rights** | Not granted | Trade names, trademarks, service marks, and product names are NOT covered |

**Copyright Grant**: [LICENSE:66-71]() grants users the right to reproduce, modify, sublicense, and distribute the work in both source and object form without charge.

**Patent Grant**: [LICENSE:73-87]() provides patent protection, granting users a royalty-free patent license for any claims necessarily infringed by the work. However, this grant terminates if the user initiates patent litigation against the work.

**Trademark Restriction**: [LICENSE:138-141]() explicitly excludes trademark rights. Users cannot use "android-reverse-engineering-skill" or related marks without permission, except for describing the origin of the work.

### License Application Diagram

```mermaid
graph TB
    subgraph "Repository Root"
        LICENSE["LICENSE<br/>(Apache 2.0)"]
        Copyright["Copyright Notice<br/>Copyright 2025 Simone Avogadro"]
    end
    
    subgraph "Protected Works"
        Scripts["scripts/*.sh<br/>check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
        Docs["Documentation<br/>SKILL.md<br/>commands/decompile.md<br/>references/*.md"]
        Config["Configuration Files<br/>plugin.json<br/>marketplace.json<br/>.gitattributes"]
    end
    
    subgraph "License Terms"
        Conditions["Conditions<br/>• Include license copy<br/>• Mark modified files<br/>• Retain attribution notices"]
        Disclaimers["Disclaimers<br/>• AS IS, no warranty<br/>• No liability for damages<br/>• No trademark rights"]
        Permissions["Permissions<br/>• Commercial use<br/>• Modification<br/>• Distribution<br/>• Private use<br/>• Sublicensing"]
    end
    
    LICENSE --> Scripts
    LICENSE --> Docs
    LICENSE --> Config
    Copyright --> Scripts
    Copyright --> Docs
    Copyright --> Config
    
    LICENSE --> Conditions
    LICENSE --> Disclaimers
    LICENSE --> Permissions
```

**Diagram: Apache 2.0 License Application to Repository Components**

Sources: [LICENSE:1-190]()

### Redistribution Requirements

When redistributing the work or derivative works, users must comply with the conditions specified in [LICENSE:89-128]():

1. **Include License Copy**: Any distribution must include a copy of the Apache 2.0 license text
2. **Mark Modifications**: Modified files must carry prominent notices stating that changes were made
3. **Retain Attribution**: All copyright, patent, trademark, and attribution notices from the original source must be preserved
4. **NOTICE File Handling**: If present, the NOTICE file contents must be included in redistributions

**Example Compliance for Modified Scripts**:

If a user modifies `scripts/decompile.sh`, they must:
- Add a comment stating the modification date and nature of changes
- Include the LICENSE file in their distribution
- Retain the copyright notice for Simone Avogadro
- Apply their own copyright statement for their modifications

### Warranty Disclaimer and Liability Limitation

The license includes strong protections for contributors:

**No Warranty**: [LICENSE:143-151]() states the work is provided "AS IS" without warranties of any kind, including warranties of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

**No Liability**: [LICENSE:153-163]() limits contributor liability for any damages arising from use of the work, including direct, indirect, special, incidental, or consequential damages.

**User Responsibility**: Users assume all risks associated with using or redistributing the work [LICENSE:149-151]().

### Derivative Works and Contributions

**Derivative Works**: [LICENSE:40-46]() defines derivative works as works based on or derived from the original work. Users may create derivative works under the same license terms.

**Contribution Submission**: [LICENSE:130-136]() establishes that any contribution intentionally submitted for inclusion becomes subject to the Apache 2.0 license unless explicitly stated otherwise.

Sources: [LICENSE:1-190]()

---

## Repository Configuration

The repository uses Git configuration files to ensure consistent file handling across different operating systems and development environments. This is critical for a project containing shell scripts that must execute correctly on Unix-like systems.

### Line Ending Normalization

The `.gitattributes` file enforces line-feed (LF) line endings for all text files to prevent cross-platform compatibility issues, particularly for shell script execution.

#### Configuration Strategy

```mermaid
graph LR
    subgraph "File Types"
        AllText["* (All Files)<br/>Auto-detect text"]
        ShellScripts["*.sh Files<br/>Shell Scripts"]
        Markdown["*.md Files<br/>Markdown Docs"]
        JSON["*.json Files<br/>JSON Config"]
    end
    
    subgraph "Normalization Rules"
        AutoLF["text=auto eol=lf<br/>Auto-detect + force LF"]
        ExplicitLF["text eol=lf<br/>Explicit text + force LF"]
    end
    
    subgraph "Repository Storage"
        RepoLF["Repository<br/>All text stored as LF"]
    end
    
    subgraph "Working Directory"
        WorkingLF["Working Directory<br/>All files checked out as LF"]
    end
    
    AllText --> AutoLF
    ShellScripts --> ExplicitLF
    Markdown --> ExplicitLF
    JSON --> ExplicitLF
    
    AutoLF --> RepoLF
    ExplicitLF --> RepoLF
    
    RepoLF --> WorkingLF
```

**Diagram: Git Line Ending Normalization Flow**

Sources: [.gitattributes:1-10]()

#### Attribute Definitions

The `.gitattributes` file defines three categories of rules:

**Global Text File Rule**: [.gitattributes:2]()
```
* text=auto eol=lf
```
This rule applies to all files in the repository:
- `text=auto`: Git automatically detects which files are text
- `eol=lf`: All text files are normalized to LF in the repository and working directory

**Shell Script Rule**: [.gitattributes:5]()
```
*.sh text eol=lf
```
Critical for execution on Unix-like systems:
- `text`: Explicitly marks files as text (no auto-detection)
- `eol=lf`: Forces LF line endings
- Applies to: `check-deps.sh`, `install-dep.sh`, `decompile.sh`, `find-api-calls.sh`

**Documentation and Configuration Rules**: [.gitattributes:8-9]()
```
*.md text eol=lf
*.json text eol=lf
```
Ensures consistency for human-readable files:
- Markdown documentation (`SKILL.md`, `README.md`, `references/*.md`)
- JSON configuration (`plugin.json`, `marketplace.json`)

### File Type Coverage Table

| Pattern | Files Affected | Reason for LF Enforcement |
|---------|----------------|---------------------------|
| `*.sh` | `scripts/check-deps.sh`<br/>`scripts/install-dep.sh`<br/>`scripts/decompile.sh`<br/>`scripts/find-api-calls.sh` | **Critical**: Bash requires LF line endings. CRLF causes "command not found" or "syntax error" |
| `*.md` | `SKILL.md`<br/>`README.md`<br/>`commands/decompile.md`<br/>`references/*.md` | **Consistency**: Prevents diff noise between contributors on different OSes |
| `*.json` | `plugin.json`<br/>`marketplace.json` | **Compatibility**: Most JSON parsers expect LF, prevents validation issues |
| `*` (all text) | All auto-detected text files | **Default**: Establishes LF as the project standard |

### Impact on Cross-Platform Development

#### Problem Prevented

Without `.gitattributes`, developers on Windows would encounter:

1. **Script Execution Failures**: Windows Git defaults to checking out files with CRLF line endings
2. **Bash Errors**: Shell scripts with CRLF fail with errors like:
   ```
   bash: ./scripts/decompile.sh: /bin/bash^M: bad interpreter
   ```
   The `^M` represents the carriage return character that bash cannot parse

3. **Inconsistent Diffs**: Contributors on different platforms would see line-ending changes in every file

#### Solution Implemented

[.gitattributes:1-10]() implements a comprehensive normalization strategy:

```mermaid
stateDiagram-v2
    [*] --> FileCommitted
    
    state "Developer Commits File" as FileCommitted
    state "Git Normalizes to LF" as Normalize
    state "Stored in Repository" as Repo
    state "Checkout to Working Dir" as Checkout
    state "LF in Working Directory" as Working
    
    FileCommitted --> Normalize: text=auto detects<br/>or explicit text attribute
    Normalize --> Repo: eol=lf forces LF storage
    Repo --> Checkout: git checkout
    Checkout --> Working: eol=lf forces LF<br/>in working copy
    
    Working --> [*]: Scripts execute correctly<br/>Diffs are clean
    
    note right of Normalize
        Happens on commit
        Regardless of OS
    end note
    
    note right of Working
        True on all platforms
        Including Windows
    end note
```

**Diagram: Line Ending Normalization State Machine**

Sources: [.gitattributes:1-10]()

### Verification and Troubleshooting

**Verifying Line Endings**:

Users can verify that files have correct line endings using:

```bash
# Check line endings in a file
file scripts/decompile.sh
# Expected: "scripts/decompile.sh: Bourne-Again shell script, ASCII text executable"

# Detect CRLF (should return nothing)
grep -r $'\r' scripts/
```

**Fixing Existing Files**:

If files somehow have CRLF endings despite `.gitattributes`:

```bash
# Renormalize all files to match .gitattributes
git add --renormalize .
git commit -m "Normalize line endings"
```

This command forces Git to re-read all files and apply the normalization rules defined in `.gitattributes`.

### Related Configuration Files

While `.gitattributes` handles line endings, other repository configuration exists:

| File | Purpose | Location |
|------|---------|----------|
| `.gitattributes` | Line ending normalization | Repository root |
| `.gitignore` | Excluded files (not present in repo) | Would be in repository root |
| `LICENSE` | Legal terms | Repository root |
| `plugin.json` | Claude Code plugin metadata | `plugins/android-reverse-engineering/.claude-plugin/` |
| `marketplace.json` | Marketplace registration | `.claude-plugin/` |

The absence of `.gitignore` in the provided files suggests that either:
1. The repository does not currently exclude any files, or
2. The file was not included in the documentation scope

Sources: [.gitattributes:1-10]()

---

## File Location Reference

For quick reference, the files documented in this appendix are located at:

```mermaid
graph TB
    Root["Repository Root<br/>android-reverse-engineering-skill/"]
    
    LicenseFile["LICENSE<br/>Apache 2.0 full text"]
    GitAttr[".gitattributes<br/>Line ending config"]
    
    PluginDir["plugins/android-reverse-engineering/<br/>.claude-plugin/"]
    MarketDir[".claude-plugin/"]
    
    PluginJson["plugin.json<br/>Plugin definition"]
    MarketJson["marketplace.json<br/>Marketplace metadata"]
    
    Root --> LicenseFile
    Root --> GitAttr
    Root --> PluginDir
    Root --> MarketDir
    
    PluginDir --> PluginJson
    MarketDir --> MarketJson
    
    style LicenseFile fill:#f9f9f9
    style GitAttr fill:#f9f9f9
```

**Diagram: Appendix-Related Files in Repository Structure**

Sources: [LICENSE:1-190](), [.gitattributes:1-10]()

---

## Summary

This appendix documents two critical aspects of the repository infrastructure:

1. **Apache 2.0 Licensing**: Provides broad permissions for use, modification, and distribution while disclaiming warranties and limiting liability. Users must comply with attribution and notice requirements when redistributing.

2. **Line Ending Configuration**: The `.gitattributes` file enforces LF line endings across all platforms, ensuring shell scripts execute correctly and preventing cross-platform compatibility issues.

These configurations establish the legal framework and technical consistency necessary for the android-reverse-engineering-skill to function reliably in diverse development environments.

Sources: [LICENSE:1-190](), [.gitattributes:1-10]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms governing the android-reverse-engineering-skill repository and all associated code, scripts, documentation, and configuration files. The license defines the legal permissions, conditions, and limitations for using, modifying, and distributing this software.

---

## License Overview

The android-reverse-engineering-skill repository is licensed under the **Apache License, Version 2.0** (January 2004). The copyright is held by Simone Avogadro as of 2025.

| Property | Value |
|----------|-------|
| **License** | Apache License, Version 2.0 |
| **License URL** | http://www.apache.org/licenses/ |
| **Copyright Holder** | Simone Avogadro |
| **Copyright Year** | 2025 |
| **License Location** | [LICENSE:1-191]() |

The Apache 2.0 license is a permissive open-source license that allows broad freedoms for use, modification, and distribution while providing patent protection and requiring preservation of copyright notices.

**Sources:** [LICENSE:1-4](), [LICENSE:178-179]()

---

## License Structure and Key Sections

The Apache License 2.0 is organized into nine sections that define the legal framework:

### License Section Breakdown

```mermaid
graph TB
    License["Apache License 2.0<br/>Complete Terms"]
    
    subgraph "Definitions (Section 1)"
        S1["Section 1: Definitions<br/>Lines 7-64"]
        License_Def["License, Licensor, Legal Entity"]
        Source_Def["Source form, Object form"]
        Work_Def["Work, Derivative Works"]
        Contrib_Def["Contribution, Contributor"]
    end
    
    subgraph "Grants (Sections 2-3)"
        S2["Section 2: Copyright License<br/>Lines 66-71"]
        S3["Section 3: Patent License<br/>Lines 73-87"]
        Copyright_Grant["Reproduce, modify, distribute<br/>Perpetual, worldwide, royalty-free"]
        Patent_Grant["Make, use, sell, import<br/>Patent retaliation clause"]
    end
    
    subgraph "Conditions (Sections 4-6)"
        S4["Section 4: Redistribution<br/>Lines 89-128"]
        S5["Section 5: Contribution Submission<br/>Lines 130-136"]
        S6["Section 6: Trademarks<br/>Lines 138-141"]
        Redistrib_Cond["Include license<br/>Mark modifications<br/>Retain notices"]
        Contrib_Terms["Default: Apache 2.0 terms"]
        Trademark_Limit["No trademark rights granted"]
    end
    
    subgraph "Limitations (Sections 7-9)"
        S7["Section 7: Warranty Disclaimer<br/>Lines 143-151"]
        S8["Section 8: Liability Limitation<br/>Lines 153-163"]
        S9["Section 9: Additional Obligations<br/>Lines 165-174"]
        No_Warranty["AS IS basis<br/>No warranties"]
        No_Liability["No damages liability"]
        Indemnity["Optional support terms"]
    end
    
    License --> S1
    License --> S2
    License --> S3
    License --> S4
    License --> S5
    License --> S6
    License --> S7
    License --> S8
    License --> S9
    
    S1 --> License_Def
    S1 --> Source_Def
    S1 --> Work_Def
    S1 --> Contrib_Def
    
    S2 --> Copyright_Grant
    S3 --> Patent_Grant
    
    S4 --> Redistrib_Cond
    S5 --> Contrib_Terms
    S6 --> Trademark_Limit
    
    S7 --> No_Warranty
    S8 --> No_Liability
    S9 --> Indemnity
```

**Sources:** [LICENSE:7-176]()

---

## Grants and Permissions

The Apache 2.0 license provides two distinct grant types:

### Copyright License (Section 2)

Each contributor grants users a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** copyright license to:

- **Reproduce** the Work in any quantity
- **Prepare Derivative Works** based on the original
- **Publicly display** the Work
- **Publicly perform** the Work
- **Sublicense** to third parties
- **Distribute** the Work and Derivative Works in Source or Object form

This applies to all repository components:

| Repository Component | License Application |
|---------------------|---------------------|
| Shell Scripts | [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/*.sh]() |
| SKILL.md Workflow | [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md]() |
| Documentation | [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/*.md]() |
| Plugin Manifests | [.claude-plugin/marketplace.json](), [plugins/android-reverse-engineering/.claude-plugin/plugin.json]() |
| Command Definitions | [plugins/android-reverse-engineering/commands/decompile.md]() |

**Sources:** [LICENSE:66-71]()

### Patent License (Section 3)

Contributors also grant a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** (with exception) patent license to:

- **Make** the Work
- **Have made** the Work by third parties
- **Use** the Work
- **Offer to sell** and **sell** the Work
- **Import** the Work
- **Transfer** the Work

**Patent Retaliation Clause:** If you initiate patent litigation claiming the Work infringes patents, your patent license terminates as of the litigation filing date [LICENSE:81-87]().

**Sources:** [LICENSE:73-87]()

---

## Conditions and Requirements

### Redistribution Requirements (Section 4)

When redistributing the Work or Derivative Works, you **must**:

```mermaid
graph LR
    Redistribute["Redistribute Work or<br/>Derivative Works"]
    
    Cond_A["(a) Include LICENSE file"]
    Cond_B["(b) Mark modified files<br/>with prominent notices"]
    Cond_C["(c) Retain all copyright,<br/>patent, trademark notices"]
    Cond_D["(d) Include NOTICE file<br/>if present"]
    
    Redistribute --> Cond_A
    Redistribute --> Cond_B
    Redistribute --> Cond_C
    Redistribute --> Cond_D
    
    Cond_A --> Valid["Valid Redistribution"]
    Cond_B --> Valid
    Cond_C --> Valid
    Cond_D --> Valid
```

#### Detailed Requirements

| Requirement | Description | License Reference |
|-------------|-------------|-------------------|
| **Include License** | Recipients must receive a copy of the Apache 2.0 license | [LICENSE:94-95]() |
| **Mark Modifications** | Modified files must carry prominent notices stating changes | [LICENSE:97-98]() |
| **Retain Notices** | Copyright, patent, trademark, and attribution notices must be preserved | [LICENSE:100-104]() |
| **NOTICE File** | If present, NOTICE content must be included in redistributions | [LICENSE:106-121]() |

**Own Copyright Statements:** You may add your own copyright statements to modifications and provide different license terms for your modifications, provided the overall distribution complies with Apache 2.0 conditions [LICENSE:123-128]().

**Sources:** [LICENSE:89-128]()

### Contribution Submission (Section 5)

Unless explicitly stated otherwise, any Contribution submitted for inclusion is automatically under Apache 2.0 terms, without additional terms or conditions [LICENSE:130-133]().

**Sources:** [LICENSE:130-136]()

### Trademark Restrictions (Section 6)

The license does **not** grant permission to use:
- Trade names of the Licensor
- Trademarks
- Service marks  
- Product names

Exception: Reasonable and customary use for describing the Work's origin and reproducing NOTICE file content [LICENSE:138-141]().

**Sources:** [LICENSE:138-141]()

---

## Limitations and Disclaimers

### Warranty Disclaimer (Section 7)

The Work is provided on an **"AS IS" BASIS**, without warranties of any kind:

| Warranty Type | Status |
|---------------|--------|
| **Express Warranties** | ❌ None provided |
| **Implied Warranties** | ❌ None provided |
| **Title Warranty** | ❌ Not provided |
| **Non-Infringement Warranty** | ❌ Not provided |
| **Merchantability Warranty** | ❌ Not provided |
| **Fitness for Purpose Warranty** | ❌ Not provided |

Users are solely responsible for determining the appropriateness of using or redistributing the Work and assume all associated risks [LICENSE:149-151]().

**Sources:** [LICENSE:143-151]()

### Liability Limitation (Section 8)

Contributors have **no liability** for damages arising from the Work, including:

- Direct damages
- Indirect damages
- Special damages
- Incidental damages
- Consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Commercial damages or losses

This applies under any legal theory (tort, negligence, contract) unless required by applicable law [LICENSE:153-163]().

**Sources:** [LICENSE:153-163]()

### Accepting Additional Liability (Section 9)

When redistributing, you may offer support, warranty, indemnity, or other liability obligations **only on your own behalf**. You must indemnify and hold harmless other Contributors for any liability incurred due to your acceptance of such obligations [LICENSE:165-174]().

**Sources:** [LICENSE:165-174]()

---

## Practical Implications for Different Use Cases

### Use Case Matrix

```mermaid
graph TB
    subgraph "User: Execute Skills"
        User_A["Direct User<br/>/decompile command"]
        User_Perm["✅ Execute without restriction<br/>✅ No attribution required in output<br/>✅ No modification to source"]
        User_Req["No obligations<br/>Simple usage"]
    end
    
    subgraph "Developer: Fork Repository"
        Dev_A["Fork Repository<br/>Modify scripts"]
        Dev_Perm["✅ Modify any files<br/>✅ Create derivative works<br/>✅ Private or public use"]
        Dev_Req["⚠️ If distributed:<br/>- Include LICENSE<br/>- Mark modified files<br/>- Retain notices"]
    end
    
    subgraph "Integrator: Embed in Product"
        Int_A["Embed in Commercial Product<br/>Package with application"]
        Int_Perm["✅ Commercial use allowed<br/>✅ No royalties required<br/>✅ Sublicense permitted"]
        Int_Req["⚠️ Must:<br/>- Include LICENSE<br/>- Retain copyright notices<br/>- Document modifications<br/>❌ Cannot use trademarks"]
    end
    
    subgraph "Contributor: Submit Changes"
        Contrib_A["Submit Pull Request<br/>Add features"]
        Contrib_Perm["✅ Contribute freely<br/>✅ Grant patent license"]
        Contrib_Req["⚠️ Contribution:<br/>- Automatic Apache 2.0<br/>- Patent grant applies<br/>- Retaliation clause"]
    end
    
    User_A --> User_Perm
    User_Perm --> User_Req
    
    Dev_A --> Dev_Perm
    Dev_Perm --> Dev_Req
    
    Int_A --> Int_Perm
    Int_Perm --> Int_Req
    
    Contrib_A --> Contrib_Perm
    Contrib_Perm --> Contrib_Req
```

**Sources:** [LICENSE:66-176]()

---

## Repository-Specific Application

### Licensed Components

All repository contents are covered by the Apache 2.0 license:

| Component Type | File Paths | License Application |
|----------------|------------|---------------------|
| **Core Workflow** | [SKILL.md]() | Source form - full license |
| **Automation Scripts** | [check-deps.sh](), [install-dep.sh](), [decompile.sh](), [find-api-calls.sh]() | Source form - full license |
| **Plugin Definitions** | [marketplace.json](), [plugin.json]() | Configuration - full license |
| **Documentation** | [README.md](), [references/*.md]() | Documentation source - full license |
| **Command Specs** | [decompile.md]() | Source form - full license |
| **Configuration** | [.gitattributes]() | Configuration - full license |

**All paths are relative to repository root:** https://github.com/SimoneAvogadro/android-reverse-engineering-skill

**Sources:** [LICENSE:1-191]()

---

## External Tool Dependencies

### License Boundaries

This repository's Apache 2.0 license applies **only to the skill implementation itself**, not to external tools:

```mermaid
graph TB
    subgraph "Apache 2.0 Licensed (This Repository)"
        Skill["SKILL.md workflow"]
        Scripts["Shell scripts<br/>check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
        Docs["Documentation files<br/>references/*.md"]
        Config["Plugin configuration<br/>marketplace.json<br/>plugin.json"]
    end
    
    subgraph "External Tools (Separate Licenses)"
        JADX["jadx<br/>Apache 2.0"]
        Vineflower["Vineflower<br/>Apache 2.0"]
        Dex2Jar["dex2jar<br/>Apache 2.0"]
        Apktool["apktool<br/>Apache 2.0"]
        Java["Java JDK<br/>Oracle/OpenJDK License"]
        ADB["adb<br/>Apache 2.0"]
    end
    
    Scripts -.->|invokes but<br/>doesn't include| JADX
    Scripts -.->|invokes but<br/>doesn't include| Vineflower
    Scripts -.->|invokes but<br/>doesn't include| Dex2Jar
    Scripts -.->|invokes but<br/>doesn't include| Apktool
    Scripts -.->|requires| Java
    Scripts -.->|optional use| ADB
```

The skill scripts invoke external tools but do not include them. Users must separately install these tools, each governed by their own licenses. For installation details, see [Setup and Installation Guide](#6.1).

**Sources:** [LICENSE:1-191]()

---

## Copyright Notice Application

The copyright notice appears at the end of the LICENSE file:

```
Copyright 2025 Simone Avogadro

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0
```

This notice should be preserved in any redistribution of the Work or Derivative Works [LICENSE:178-190]().

**Sources:** [LICENSE:178-190]()

---

## Relationship to Other Pages

For information about:
- **Repository file structure and organization:** See [Repository Configuration](#9.2)
- **Tool installation and setup:** See [Setup and Installation Guide](#6.1)
- **External tool documentation:** See [Tool Dependencies](#6)
- **Plugin integration:** See [Claude Code Plugin Integration](#2)

**Sources:** [LICENSE:1-191]()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)

</details>



## Purpose and Scope

This document describes the Git repository configuration for the android-reverse-engineering-skill project, specifically line ending normalization settings defined in `.gitattributes`. These settings ensure consistent behavior across different operating systems (Linux, macOS, Windows) when working with shell scripts, Markdown files, and JSON manifests.

For information about plugin manifests and Claude Code integration files, see [Plugin Manifest and Structure](#2.2). For information about the actual implementation scripts, see [Implementation Scripts](#5).

---

## Overview

The repository uses Git attributes to enforce line ending consistency. This is critical for a cross-platform plugin that executes shell scripts on various operating systems through the Claude Code runtime.

The configuration is minimal but essential: all text files are normalized to LF (Line Feed, `\n`) line endings in the repository, with specific rules for file types that require strict LF handling.

**Sources:** [.gitattributes:1-10]()

---

## Line Ending Normalization Strategy

The repository implements a two-tier normalization strategy defined in `.gitattributes`:

### Tier 1: Global Auto-Normalization

```
* text=auto eol=lf
```

This rule applies to all files matched by the glob pattern `*`. The `text=auto` attribute enables Git's automatic text file detection, while `eol=lf` enforces LF line endings in the repository regardless of the developer's local platform settings.

**Effect:** When files are checked out, Git converts them to the platform's native line endings (CRLF on Windows, LF on Unix-like systems). When files are committed, Git normalizes them to LF in the repository.

### Tier 2: Explicit LF-Only Rules

Three file types receive explicit LF enforcement:

```
*.sh text eol=lf
*.md text eol=lf
*.json text eol=lf
```

These rules override the auto-detection with explicit `text` marking and guarantee LF line endings in both the repository and working directory.

**Sources:** [.gitattributes:2-9]()

---

## File Type Normalization Rules

The following diagram maps file extensions to their line ending treatment:

```mermaid
graph TB
    subgraph "All Files"
        AllFiles["* (all files)<br/>text=auto eol=lf"]
    end
    
    subgraph "Explicit LF Rules"
        ShellScripts["*.sh<br/>text eol=lf"]
        Markdown["*.md<br/>text eol=lf"]
        JSON["*.json<br/>text eol=lf"]
    end
    
    subgraph "Affected Files in Repository"
        CheckDeps["scripts/check-deps.sh"]
        InstallDep["scripts/install-dep.sh"]
        DecompileSh["scripts/decompile.sh"]
        FindAPI["scripts/find-api-calls.sh"]
        
        SkillMD["SKILL.md"]
        DecompileCmd["commands/decompile.md"]
        References["references/*.md"]
        ReadmeMD["README.md"]
        
        MarketJSON["marketplace.json"]
        PluginJSON["plugin.json"]
        SchemaJSON["marketplace.schema.json"]
    end
    
    AllFiles -.->|"default rule"| CheckDeps
    AllFiles -.->|"default rule"| SkillMD
    AllFiles -.->|"default rule"| MarketJSON
    
    ShellScripts -->|"overrides"| CheckDeps
    ShellScripts -->|"overrides"| InstallDep
    ShellScripts -->|"overrides"| DecompileSh
    ShellScripts -->|"overrides"| FindAPI
    
    Markdown -->|"overrides"| SkillMD
    Markdown -->|"overrides"| DecompileCmd
    Markdown -->|"overrides"| References
    Markdown -->|"overrides"| ReadmeMD
    
    JSON -->|"overrides"| MarketJSON
    JSON -->|"overrides"| PluginJSON
    JSON -->|"overrides"| SchemaJSON
```

**Sources:** [.gitattributes:1-10]()

---

## Critical Shell Script Line Endings

The `*.sh text eol=lf` rule is the most critical configuration in the repository. Shell scripts with CRLF line endings fail to execute on Unix-like systems with errors like:

```
/bin/bash^M: bad interpreter: No such file or directory
```

The four implementation scripts require strict LF enforcement:

| Script | Path | Purpose |
|--------|------|---------|
| `check-deps.sh` | `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/check-deps.sh` | Dependency verification |
| `install-dep.sh` | `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/install-dep.sh` | Automated tool installation |
| `decompile.sh` | `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh` | Decompilation engine execution |
| `find-api-calls.sh` | `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh` | API pattern detection |

These scripts are executed by the Claude Code runtime when users invoke the `/decompile` command (see [The /decompile Command](#3.1)) or when the five-phase workflow orchestrates tool execution (see [Five-Phase Workflow](#4)).

**Sources:** [.gitattributes:4-5]()

---

## Manifest and Documentation Consistency

The explicit rules for `*.md` and `*.json` files ensure that plugin manifests and documentation maintain consistent line endings across all development environments.

### JSON Manifests

The following JSON files receive LF enforcement:

```mermaid
graph LR
    JSONRule["*.json<br/>text eol=lf"]
    
    JSONRule --> Marketplace[".claude-plugin/marketplace.json<br/>Plugin discovery metadata"]
    JSONRule --> Plugin["plugins/.../plugin.json<br/>Command and skill definitions"]
    JSONRule --> Schema[".claude-plugin/marketplace.schema.json<br/>Validation schema"]
    
    Marketplace -->|"parsed by"| ClaudeMarket["Claude Code Marketplace"]
    Plugin -->|"parsed by"| ClaudeRuntime["Claude Code Runtime"]
    Schema -->|"validates"| Marketplace
```

**Why this matters:** JSON parsers are generally tolerant of CRLF line endings, but the Claude Code marketplace scanner and plugin validator may have specific requirements. Consistent LF ensures predictable parsing behavior.

### Markdown Documentation

The `*.md` files include:
- `README.md` (main documentation)
- `SKILL.md` (workflow orchestration)
- `commands/decompile.md` (command specification)
- `references/*.md` (technical guides)

Markdown renderers typically handle both line ending types, but LF normalization prevents diff noise when contributors on different platforms edit the same documentation files.

**Sources:** [.gitattributes:7-9]()

---

## Cross-Platform Development Workflow

The following diagram illustrates how `.gitattributes` affects the development workflow across platforms:

```mermaid
sequenceDiagram
    participant Win as "Windows Developer"
    participant Repo as "Git Repository<br/>(GitHub)"
    participant Unix as "Unix Developer<br/>(macOS/Linux)"
    participant Runtime as "Claude Code Runtime<br/>(executes .sh files)"
    
    Note over Win: Edits check-deps.sh<br/>Local file: CRLF
    Win->>Repo: git add check-deps.sh
    Note over Repo: .gitattributes converts<br/>CRLF → LF
    Repo->>Repo: Store with LF
    
    Unix->>Repo: git pull
    Note over Unix: .gitattributes enforces LF<br/>Checkout: LF (no conversion)
    
    Unix->>Runtime: Execute bash scripts/check-deps.sh
    Note over Runtime: LF line endings<br/>Execution succeeds
    
    Win->>Repo: git pull (different branch)
    Note over Win: .gitattributes enforces LF<br/>Even on Windows checkout
    
    Win->>Runtime: Execute bash scripts/check-deps.sh
    Note over Runtime: LF line endings<br/>Execution succeeds
```

**Key behavior:**
1. Windows developers can edit files with their native CRLF editors
2. Git automatically converts CRLF → LF on commit
3. The `eol=lf` attribute forces LF on checkout for `*.sh`, `*.md`, `*.json`
4. Shell scripts execute correctly on all platforms when run through WSL, Git Bash, or Unix shells

**Sources:** [.gitattributes:1-10]()

---

## Git Attribute Syntax Reference

The `.gitattributes` syntax used in this repository:

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `text` | (set) | Mark file as text, enable line ending conversion |
| `text=auto` | auto | Let Git detect if file is text |
| `eol` | `lf` | Use LF (`\n`) line endings |
| `*` | (pattern) | Match all files in directory and subdirectories |
| `*.sh` | (pattern) | Match files ending in `.sh` |

**Pattern precedence:** More specific patterns (e.g., `*.sh`) override general patterns (e.g., `*`). All rules in `.gitattributes` apply to the directory containing the file and all subdirectories.

**Sources:** [.gitattributes:1-10]()

---

## Relationship to Plugin Distribution

While `.gitattributes` affects the Git repository, it does not impact plugin distribution through the Claude Code marketplace. When users install the plugin, they receive:

1. **Cloned repository:** If Claude Code clones the GitHub repository, `.gitattributes` rules apply automatically
2. **Downloaded archive:** If distributed as a ZIP/tarball, the line endings are already normalized to LF in the archive

The shell scripts in `plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/` will always have LF line endings when executed by the Claude Code runtime, regardless of the user's platform.

**Sources:** [.gitattributes:1-10]()

---

## Verification

Developers can verify line ending configuration using Git commands:

```bash
# Check attributes applied to a file
git check-attr -a scripts/check-deps.sh

# Expected output:
# scripts/check-deps.sh: text: set
# scripts/check-deps.sh: eol: lf

# View actual line endings in a file
file scripts/check-deps.sh

# Expected output (Unix):
# scripts/check-deps.sh: POSIX shell script, ASCII text executable

# Check for CRLF line endings (should find nothing)
git grep -I --files-with-matches $'\r' -- '*.sh'
```

If CRLF line endings are detected in committed shell scripts, the `.gitattributes` rules are not being applied correctly. This typically happens when:
1. Files were committed before `.gitattributes` was created
2. Binary files were incorrectly marked as text
3. The `.gitattributes` file itself has syntax errors

**Solution:** Re-normalize the repository:
```bash
git add --renormalize .
git commit -m "Normalize line endings"
```

**Sources:** [.gitattributes:1-10]()