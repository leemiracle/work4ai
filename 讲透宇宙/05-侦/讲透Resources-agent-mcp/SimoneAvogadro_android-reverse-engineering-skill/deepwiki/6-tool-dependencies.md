<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 6 Tool Dependencies · fetched 2026-11-16 -->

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

