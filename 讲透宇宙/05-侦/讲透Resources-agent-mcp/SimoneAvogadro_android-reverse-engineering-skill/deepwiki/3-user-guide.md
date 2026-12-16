<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 3 User Guide · fetched 2026-11-16 -->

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

