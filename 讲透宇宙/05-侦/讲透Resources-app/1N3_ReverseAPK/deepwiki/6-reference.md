<!-- source: DeepWiki mcp.deepwiki.com · repo 1N3/ReverseAPK · page 6 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install](install)
- [reverse-apk](reverse-apk)

</details>



This page provides technical reference material for ReverseAPK including command syntax, file paths, constants, and system behaviors. For detailed dependency installation procedures, see [Dependencies and Requirements](#6.1). For definitions of Android security and APK analysis terms, see [Terminology and Concepts](#6.2).

## Command Reference

### Installation Command
```bash
./install
```

The `install` script performs system-wide installation and dependency management.

**Sources:** [install:1-36]()

### Analysis Command
```bash
reverse-apk <path_to_apk>
```

**Parameters:**
- `<path_to_apk>`: Path to the APK file to analyze

**Exit Codes:**
- `0`: Successful analysis completion
- `1`: Missing argument or dependency not found

**Sources:** [reverse-apk:37-52]()

## System Constants and Variables

### Color Code Constants

| Constant | Value | Usage |
|----------|-------|-------|
| `OKBLUE` | `\033[94m` | Blue text output |
| `OKRED` | `\033[91m` | Red text output (primary) |
| `OKGREEN` | `\033[92m` | Green text output |
| `OKORANGE` | `\033[93m` | Orange text output |
| `RESET` | `\e[0m` | Reset text formatting |

These constants are used consistently across both installation and analysis scripts for terminal output formatting.

**Sources:** [install:8-12](), [reverse-apk:15-19]()

### Dependency Array

The system checks for specific external tool commands:

```bash
deps=("unzip" "smali" "apktool" "d2j-dex2jar" "jadx")
```

**Sources:** [reverse-apk:43]()

## Output Directory Structure

### Directory Naming Patterns

ReverseAPK creates multiple output directories using consistent naming patterns based on the input APK filename:

```mermaid
graph TD
    subgraph "Input"
        APK["$1 (APK file)"]
    end
    
    subgraph "Generated Directories"
        UNZIPPED["$1-unzipped/"]
        JAR["$1.jar"]
        JADX["$1-jadx/"]
        UNPACKED["$1-unpacked/"]
        STRINGS["$1-strings.txt"]
        CLASSES["$1-unzipped/classes.dex.out/"]
    end
    
    APK --> UNZIPPED
    APK --> JAR
    APK --> JADX
    APK --> UNPACKED
    APK --> STRINGS
    UNZIPPED --> CLASSES
```

**Sources:** [reverse-apk:56-69](), [reverse-apk:222]()

### File Path Variables

The system uses `$PWD` (present working directory) consistently for all file operations:

| Pattern | Purpose | Tool Used |
|---------|---------|-----------|
| `$PWD/$1-unzipped/` | Raw APK extraction | `unzip` |
| `$PWD/$1-unzipped/classes.dex.out/` | Smali disassembly | `baksmali` |
| `$PWD/$1.jar` | JAR conversion | `d2j-dex2jar` |
| `$PWD/$1-jadx/` | Java decompilation | `jadx` |
| `$PWD/$1-unpacked/` | APK tool unpacking | `apktool` |
| `$PWD/$1-strings.txt` | String extraction | `strings` |

**Sources:** [reverse-apk:56-69](), [reverse-apk:222]()

## Analysis Pattern Categories

### Pattern Search Categories

The analysis engine performs searches across these major categories:

```mermaid
graph LR
    subgraph "Source Files"
        JAVA_FILES["*.java files in $1-jadx/"]
        MANIFEST["AndroidManifest.xml"]
        APK_BINARY["APK binary"]
        UNZIPPED_FILES["Unzipped content"]
    end
    
    subgraph "Analysis Categories"
        DEVICE["Device Info"]
        INTENT["Intent References"]
        CMD["Command Execution"]
        DATABASE["SQLite Database"]
        LOGGING["Logging"]
        CONTENT["Content Providers"]
        BROADCAST["Broadcast Receivers"]
        SERVICE["Service References"]
        FILE["File System"]
        CRYPTO["Cryptography"]
        SECRETS["Hardcoded Secrets"]
        NETWORK["Network/URL"]
        SSL["SSL/TLS"]
        WEBVIEW["WebView"]
    end
    
    JAVA_FILES --> DEVICE
    JAVA_FILES --> INTENT
    JAVA_FILES --> CMD
    JAVA_FILES --> DATABASE
    JAVA_FILES --> LOGGING
    JAVA_FILES --> BROADCAST
    JAVA_FILES --> SERVICE
    JAVA_FILES --> FILE
    JAVA_FILES --> CRYPTO
    JAVA_FILES --> SECRETS
    JAVA_FILES --> NETWORK
    JAVA_FILES --> SSL
    JAVA_FILES --> WEBVIEW
    
    MANIFEST --> CONTENT
    UNZIPPED_FILES --> CONTENT
    APK_BINARY --> SECRETS
```

**Sources:** [reverse-apk:124-273]()

### Search Pattern Reference

| Category | Key Patterns | Line Range |
|----------|-------------|------------|
| Device Info | `getDeviceId` | [reverse-apk:128]() |
| Intent | `android\.intent`, `intent\.` | [reverse-apk:134,138]() |
| Command Execution | `Runtime.getRuntime\(\).exec` | [reverse-apk:144]() |
| SQLite | `SQLiteDatabase` | [reverse-apk:150]() |
| Logging | `log\.d\|Log\.` | [reverse-apk:156]() |
| Broadcast | `BroadcastReceiver\|onReceive\|sendBroadcast` | [reverse-apk:169]() |
| Services | `stopService\|startService` | [reverse-apk:175]() |
| File System | `file://`, `getSharedPreferences`, `getExternal` | [reverse-apk:181,185,189]() |
| Cryptography | `crypto\.`, `MessageDigest`, `Base64`, `Hex` | [reverse-apk:195,199,207,211]() |
| Secrets | `secret\|password\|username` | [reverse-apk:217]() |
| Network | `http:\|https:`, `addHeader`, socket patterns | [reverse-apk:228,232,236]() |
| SSL | `.pkcs\|.p12\|.cer\|.der`, `ssl\.SSL` | [reverse-apk:242,250]() |
| WebView | `WebView`, `addJavascriptInterface`, settings | [reverse-apk:256,260,264,268,272]() |

**Sources:** [reverse-apk:124-273]()

## Manifest Analysis Patterns

### AndroidManifest.xml Search Patterns

```mermaid
graph TD
    subgraph "Manifest File"
        MANIFEST_FILE["$PWD/$1-unpacked/AndroidManifest.xml"]
    end
    
    subgraph "Analysis Targets"
        PACKAGE["package= attribute"]
        ACTIVITIES["activity elements"]
        SERVICES["service elements"]
        PROVIDERS["provider elements"]
        RECEIVERS["receiver elements"]
        INTENTS["action|category elements"]
        PERMISSIONS["android.permission"]
        EXPORTS["exported=\"true\""]
        BACKUPS["backup attributes"]
    end
    
    MANIFEST_FILE --> PACKAGE
    MANIFEST_FILE --> ACTIVITIES
    MANIFEST_FILE --> SERVICES
    MANIFEST_FILE --> PROVIDERS
    MANIFEST_FILE --> RECEIVERS
    MANIFEST_FILE --> INTENTS
    MANIFEST_FILE --> PERMISSIONS
    MANIFEST_FILE --> EXPORTS
    MANIFEST_FILE --> BACKUPS
```

**Sources:** [reverse-apk:79-117]()

## Tool Integration Parameters

### External Tool Command Patterns

| Tool | Command Pattern | Purpose |
|------|----------------|---------|
| `unzip` | `unzip $PWD/$1 -d $PWD/$1-unzipped/` | Archive extraction |
| `baksmali` | `baksmali d $PWD/$1-unzipped/classes.dex -o $PWD/$1-unzipped/classes.dex.out/` | Disassembly |
| `d2j-dex2jar` | `d2j-dex2jar $PWD/$1 -o $PWD/$1.jar --force` | DEX to JAR conversion |
| `jadx` | `jadx $PWD/$1 -j $(grep -c ^processor /proc/cpuinfo) -d $PWD/$1-jadx/` | Java decompilation |
| `apktool` | `apktool d $PWD/$1 -o $PWD/$1-unpacked/ -f` | Resource unpacking |
| `strings` | `strings $PWD/$1 > $PWD/$1-strings.txt` | String extraction |

**Sources:** [reverse-apk:56-69](), [reverse-apk:222]()

### CPU Core Detection

The `jadx` command uses dynamic CPU core detection:
```bash
-j $(grep -c ^processor /proc/cpuinfo)
```

This automatically scales decompilation parallelization based on available CPU cores.

**Sources:** [reverse-apk:65]()

## Error Handling Patterns

### Dependency Checking Logic

```mermaid
flowchart TD
    START["Script Start"] --> ARGCHECK["Check if $1 provided"]
    ARGCHECK -->|No| USAGE_ERROR["Exit 1: Usage error"]
    ARGCHECK -->|Yes| DEPLOOP["For each dep in deps array"]
    DEPLOOP --> WHICH_CHECK["which $dep &>/dev/null"]
    WHICH_CHECK -->|Exit code != 0| DEP_ERROR["Exit 1: Dependency missing"]
    WHICH_CHECK -->|Exit code == 0| NEXT_DEP["Next dependency"]
    NEXT_DEP --> DEPLOOP
    DEPLOOP -->|All checked| CONTINUE["Continue with analysis"]
    DEP_ERROR --> END["Script termination"]
    USAGE_ERROR --> END
    CONTINUE --> SUCCESS["Analysis completion"]
```

**Sources:** [reverse-apk:37-52]()

### Output Redirection Patterns

The system uses consistent error redirection:
- `2>/dev/null` - Suppress stderr for expected failures
- `> /dev/null` - Suppress stdout for verbose tools
- `&>/dev/null` - Suppress both stdout and stderr

**Sources:** [reverse-apk:57,65,73,77]() and throughout analysis sections

---

