<!-- source: DeepWiki mcp.deepwiki.com · repo 1N3/ReverseAPK · page 4 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install](install)
- [reverse-apk](reverse-apk)

</details>



This document describes the technical architecture of ReverseAPK, focusing on the system design, component interactions, and the analysis pipeline implementation. It covers the orchestration logic, external tool integration patterns, and data flow through the analysis stages.

For information about specific analysis capabilities, see [Analysis Capabilities](#3). For details about installation and dependency management, see [Installation](#2.1). For output structure and result interpretation, see [Output and Results](#5).

## Architecture Overview

ReverseAPK implements a **tool orchestration architecture** where a central bash script coordinates multiple specialized external tools to perform comprehensive APK analysis. The system follows a pipeline pattern with sequential tool execution and parallel analysis operations.

### System Components

```mermaid
graph TB
    subgraph "Entry Points"
        install["install script"]
        reverse_apk["reverse-apk main script"]
    end
    
    subgraph "System Integration"
        usr_bin["/usr/bin/reverse-apk"]
        deps_check["dependency checker"]
        apt_install["apt-get package installer"]
    end
    
    subgraph "External Tools"
        unzip_tool["unzip"]
        baksmali_tool["baksmali"]
        apktool_tool["apktool"]
        dex2jar_tool["d2j-dex2jar"]
        jadx_tool["jadx"]
    end
    
    subgraph "Analysis Engine"
        manifest_parser["AndroidManifest.xml parser"]
        static_analyzer["static code pattern analyzer"]
        strings_extractor["strings extraction"]
    end
    
    subgraph "Output Generation"
        directory_creator["output directory creator"]
        report_generator["analysis report generator"]
        file_listing["extracted files display"]
    end
    
    install --> usr_bin
    install --> apt_install
    reverse_apk --> deps_check
    deps_check --> unzip_tool
    deps_check --> baksmali_tool
    deps_check --> apktool_tool
    deps_check --> dex2jar_tool
    deps_check --> jadx_tool
    
    reverse_apk --> unzip_tool
    reverse_apk --> baksmali_tool
    reverse_apk --> apktool_tool
    reverse_apk --> dex2jar_tool
    reverse_apk --> jadx_tool
    
    apktool_tool --> manifest_parser
    jadx_tool --> static_analyzer
    unzip_tool --> strings_extractor
    
    static_analyzer --> report_generator
    manifest_parser --> report_generator
    strings_extractor --> report_generator
    
    reverse_apk --> directory_creator
    reverse_apk --> file_listing
```

**Sources:** [reverse-apk:1-276](), [install:1-36](), [README.md:10-33]()

## Core Orchestration Logic

The `reverse-apk` script implements the central orchestration logic through a sequential execution model with dependency validation and error handling.

### Dependency Management

```mermaid
graph LR
    start["script start"] --> arg_check["argument validation"]
    arg_check --> deps_array["deps array definition"]
    deps_array --> validation_loop["dependency validation loop"]
    validation_loop --> which_check["which command check"]
    which_check --> tool_found{"tool found?"}
    tool_found -->|yes| next_tool["check next tool"]
    tool_found -->|no| error_exit["exit with error message"]
    next_tool --> all_checked{"all tools checked?"}
    all_checked -->|no| validation_loop
    all_checked -->|yes| execution_start["begin analysis execution"]
```

The dependency validation logic uses a bash array and loop structure:

```bash
deps=("unzip" "smali" "apktool" "d2j-dex2jar" "jadx")
for dep in ${deps[@]}
do
  which $dep &>/dev/null
  if [ $? != 0 ];then
    echo -en "Command: $dep not found.\n"
    exit 1
  fi
done
```

**Sources:** [reverse-apk:43-52]()

### Analysis Execution Flow

```mermaid
sequenceDiagram
    participant user as "User"
    participant script as "reverse-apk script"
    participant unzip as "unzip tool"
    participant baksmali as "baksmali tool"
    participant dex2jar as "d2j-dex2jar tool"
    participant jadx as "jadx tool"
    participant apktool as "apktool tool"
    participant analyzer as "static analyzer"
    
    user->>script: "reverse-apk app.apk"
    script->>script: "validate arguments"
    script->>script: "check dependencies"
    
    Note over script,apktool: "Parallel Tool Execution Phase"
    script->>unzip: "extract APK contents"
    script->>baksmali: "disassemble classes.dex"
    script->>dex2jar: "convert to JAR format"
    script->>jadx: "decompile to Java"
    script->>apktool: "decode resources"
    
    unzip-->>script: "extracted files"
    baksmali-->>script: "smali assembly"
    dex2jar-->>script: "JAR file"
    jadx-->>script: "Java source code"
    apktool-->>script: "decoded resources + manifest"
    
    Note over script,analyzer: "Analysis Phase"
    script->>analyzer: "manifest analysis"
    script->>analyzer: "static code analysis"
    script->>analyzer: "pattern matching"
    script->>analyzer: "strings extraction"
    
    analyzer-->>user: "comprehensive analysis report"
```

**Sources:** [reverse-apk:54-276]()

## Tool Integration Architecture

ReverseAPK integrates with five primary external tools, each serving a specific decompilation or analysis function. The integration uses command-line invocation with file-based data exchange.

### Tool Command Mapping

| Tool | Command Used | Input | Output | Purpose |
|------|-------------|-------|--------|---------|
| `unzip` | `unzip $PWD/$1 -d $PWD/$1-unzipped/` | APK file | Extracted archive | Basic archive extraction |
| `baksmali` | `baksmali d $PWD/$1-unzipped/classes.dex -o $PWD/$1-unzipped/classes.dex.out/` | classes.dex | Smali assembly | Dalvik bytecode disassembly |
| `d2j-dex2jar` | `d2j-dex2jar $PWD/$1 -o $PWD/$1.jar --force` | APK file | JAR file | DEX to JAR conversion |
| `jadx` | `jadx $PWD/$1 -j $(grep -c ^processor /proc/cpuinfo) -d $PWD/$1-jadx/` | APK file | Java source | Java decompilation |
| `apktool` | `apktool d $PWD/$1 -o $PWD/$1-unpacked/ -f` | APK file | Decoded resources | Resource decoding + manifest |

**Sources:** [reverse-apk:56-69]()

### Installation Integration

The `install` script handles system-level integration by:

1. Setting executable permissions: `chmod +rx reverse-apk`
2. System PATH integration: `cp reverse-apk /usr/bin/reverse-apk`  
3. Package dependency installation: `apt-get install unzip smali apktool dex2jar jadx`

**Sources:** [install:31-33]()

## Analysis Pipeline Architecture

The analysis pipeline processes decompiled code through multiple specialized analyzers, each targeting specific Android security patterns and behaviors.

### Static Analysis Categories

```mermaid
graph TD
    subgraph "Input Sources"
        jadx_java["jadx Java output"]
        apk_manifest["AndroidManifest.xml"]
        strings_output["strings extraction"]
    end
    
    subgraph "Pattern Analyzers"
        device_analyzer["getDeviceId pattern"]
        intent_analyzer["android.intent pattern"]
        command_analyzer["Runtime.getRuntime().exec pattern"]
        sqlite_analyzer["SQLiteDatabase pattern"]
        logging_analyzer["Log.d|Log. pattern"]
        content_analyzer["content:// pattern"]
        broadcast_analyzer["BroadcastReceiver pattern"]
        service_analyzer["startService|stopService pattern"]
        file_analyzer["file:// pattern"]
        crypto_analyzer["crypto. pattern"]
        secrets_analyzer["secret|password|username pattern"]
        url_analyzer["http:|https: pattern"]
        ssl_analyzer["ssl.SSL pattern"]
        webview_analyzer["WebView pattern"]
    end
    
    subgraph "Manifest Analyzers"
        package_analyzer["package= extraction"]
        activity_analyzer["activity extraction"]
        service_manifest["service extraction"]
        provider_analyzer["provider extraction"]
        receiver_analyzer["receiver extraction"]
        permission_analyzer["android.permission extraction"]
        export_analyzer["exported=\"true\" detection"]
        backup_analyzer["backup detection"]
    end
    
    jadx_java --> device_analyzer
    jadx_java --> intent_analyzer
    jadx_java --> command_analyzer
    jadx_java --> sqlite_analyzer
    jadx_java --> logging_analyzer
    jadx_java --> content_analyzer
    jadx_java --> broadcast_analyzer
    jadx_java --> service_analyzer
    jadx_java --> file_analyzer
    jadx_java --> crypto_analyzer
    jadx_java --> secrets_analyzer
    jadx_java --> url_analyzer
    jadx_java --> ssl_analyzer
    jadx_java --> webview_analyzer
    
    apk_manifest --> package_analyzer
    apk_manifest --> activity_analyzer
    apk_manifest --> service_manifest
    apk_manifest --> provider_analyzer
    apk_manifest --> receiver_analyzer
    apk_manifest --> permission_analyzer
    apk_manifest --> export_analyzer
    apk_manifest --> backup_analyzer
```

**Sources:** [reverse-apk:124-273]()

### Pattern Analysis Implementation

Each analyzer uses `egrep` with specific regex patterns to scan decompiled Java files:

```bash
# Device information analysis
for a in `find $PWD/$1-jadx | egrep -i .java`; do 
  egrep -nH 'getDeviceId' $a --color=auto 2>/dev/null
done

# Intent analysis  
for a in `find $PWD/$1-jadx | egrep -i .java`; do 
  egrep -nH 'android\.intent' $a --color=auto 2>/dev/null
done

# Command execution detection
for a in `find $PWD/$1-jadx | egrep -i .java`; do 
  egrep -nH 'Runtime.getRuntime\(\).exec' $a --color=auto 2>/dev/null
done
```

**Sources:** [reverse-apk:128](), [reverse-apk:134](), [reverse-apk:144]()

## Data Flow and Output Management

The system creates multiple output directories and files through the analysis pipeline, organizing results by tool and analysis type.

### Output Directory Structure

```mermaid
graph TD
    apk_input["input.apk"] --> unzipped_dir["input.apk-unzipped/"]
    apk_input --> jadx_dir["input.apk-jadx/"]  
    apk_input --> unpacked_dir["input.apk-unpacked/"]
    apk_input --> jar_file["input.apk.jar"]
    apk_input --> strings_file["input.apk-strings.txt"]
    
    unzipped_dir --> classes_dex["classes.dex"]
    unzipped_dir --> classes_out["classes.dex.out/"]
    
    jadx_dir --> java_sources["decompiled Java files"]
    unpacked_dir --> android_manifest["AndroidManifest.xml"]
    unpacked_dir --> resources["decoded resources"]
    
    classes_dex --> classes_out
```

The analysis creates these output artifacts:
- `$PWD/$1-unzipped/`: Basic APK extraction using `unzip`
- `$PWD/$1-unzipped/classes.dex.out/`: Smali disassembly using `baksmali`  
- `$PWD/$1.jar`: JAR conversion using `d2j-dex2jar`
- `$PWD/$1-jadx/`: Java decompilation using `jadx`
- `$PWD/$1-unpacked/`: Resource decoding using `apktool`
- `$PWD/$1-strings.txt`: Strings extraction using `strings`

**Sources:** [reverse-apk:56](), [reverse-apk:57](), [reverse-apk:61](), [reverse-apk:65](), [reverse-apk:69](), [reverse-apk:222]()

### Analysis Report Generation

The system outputs analysis results directly to stdout through sequential execution of pattern matchers, with each analyzer producing immediate output rather than aggregating to a final report file. This streaming approach allows real-time monitoring of analysis progress.

**Sources:** [reverse-apk:75-273]()

---

