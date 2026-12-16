<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 5 Implementation Scripts · fetched 2026-11-16 -->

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

