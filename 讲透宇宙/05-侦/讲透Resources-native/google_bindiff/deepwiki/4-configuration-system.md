<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · page 4 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindiff.json](bindiff.json)
- [bindiff_config.proto](bindiff_config.proto)
- [config.cc](config.cc)
- [config.h](config.h)
- [ida/visual_diff.h](ida/visual_diff.h)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java)
- [java/ui/src/main/proto/bindiff_config.proto](java/ui/src/main/proto/bindiff_config.proto)
- [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java](java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java)
- [tools/config_setup.cc](tools/config_setup.cc)

</details>



The BinDiff Configuration System manages all user preferences, application settings, matching algorithm parameters, and integration options across BinDiff components. This document describes how configuration works in BinDiff, including its format, loading process, key settings, and the configuration utility.

For details on building BinDiff, see [Build System](#5).

## Configuration Format and Architecture

BinDiff uses a protocol buffer schema for configuration, with files stored in human-readable JSON format. The configuration definition is in `bindiff_config.proto` and includes settings for UI behavior, IDA Pro integration, matching algorithms, logging, and visual themes.

```mermaid
graph TD
    subgraph "Configuration Files"
        DefaultConfig["Default Configuration<br>(Embedded in binary)"]
        CommonConfig["System-wide Configuration<br>(Common AppData)"]
        UserConfig["User Configuration<br>(User AppData)"]
    end
    
    subgraph "Configuration Access"
        ConfigProto["Config::Proto()<br>(config.cc)"]
        ConfigDefaults["Config::Defaults()<br>(config.cc)"]
        LoadFromFile["LoadFromFile()<br>(config.cc)"]
        SaveUserConfig["SaveUserConfig()<br>(config.cc)"]
    end
    
    subgraph "Consumers"
        BinDiffCLI["Command Line Interface<br>(main_portable.cc)"]
        IDAPlugin["IDA Plugin<br>(ida/main_plugin.cc)"]
        JavaUI["Java UI<br>(ui/src/main/java)"]
    end

    DefaultConfig --> ConfigDefaults
    CommonConfig --> ConfigProto
    UserConfig --> ConfigProto
    
    ConfigDefaults --> ConfigProto
    ConfigProto --> BinDiffCLI
    ConfigProto --> IDAPlugin
    ConfigProto --> JavaUI
    
    LoadFromFile --> ConfigProto
    ConfigProto --> SaveUserConfig
```

Sources: [config.h:29-58](), [config.cc:56-87](), [bindiff_config.proto:17-306]()

### Configuration Definition

The configuration schema is defined using Protocol Buffers in `bindiff_config.proto`. The main message is `Config` which contains nested messages for different configuration sections:

```mermaid
classDiagram
    class Config {
        +int32 version
        +string directory
        +UiLaunchOptions ui
        +IdaProOptions ida
        +int32 num_threads
        +LogOptions log
        +BinaryFormatOptions binary_format
        +repeated MatchingStep function_matching
        +repeated MatchingStep basic_block_matching
        +map~string, UiTheme~ themes
        +UiPreferences preferences
    }
    
    class UiLaunchOptions {
        +string java_binary
        +repeated string java_vm_option
        +int32 max_heap_size_mb
        +string server
        +int32 port
        +int32 retries
    }
    
    class IdaProOptions {
        +string directory
        +bool binexport_x86_noreturn_heuristic
    }
    
    class LogOptions {
        +LogLevel level
        +bool to_file
        +string directory
        +bool to_stderr
    }
    
    class MatchingStep {
        +string name
        +double confidence
    }
    
    Config *-- UiLaunchOptions
    Config *-- IdaProOptions
    Config *-- LogOptions
    Config *-- "many" MatchingStep
```

Sources: [bindiff_config.proto:22-306]()

## Configuration Loading Process

BinDiff implements a layered configuration approach, where settings are loaded from multiple sources and merged according to priority. The `Proto()` function in `config.cc` manages this process:

1. Load default configuration embedded in the binary
2. Load system-wide configuration from common app data directory (if exists)
3. Load user-specific configuration from user's app data directory (if exists)
4. Merge all configurations with user settings taking highest priority

```mermaid
flowchart TD
    Start["Start Configuration Loading"]
    LoadDefaults["Load Default Settings<br>from embedded defaults"]
    CheckCommon["Check for Common<br>AppData Configuration"]
    LoadCommon["Load & Merge<br>Common Configuration"]
    CheckUser["Check for User<br>Configuration"]
    LoadUser["Load & Merge<br>User Configuration"]
    Return["Return Final<br>Configuration"]
    
    Start --> LoadDefaults
    LoadDefaults --> CheckCommon
    CheckCommon -->|Found| LoadCommon
    CheckCommon -->|Not Found| CheckUser
    LoadCommon --> CheckUser
    CheckUser -->|Found| LoadUser
    CheckUser -->|Not Found| Return
    LoadUser --> Return
```

Sources: [config.cc:85-112](), [config.cc:162-187]()

### File Locations

Configuration files are stored in platform-specific locations:

| Platform | System-wide Configuration | User Configuration |
|----------|---------------------------|-------------------|
| Windows  | `%ProgramData%\BinDiff\bindiff.json` | `%APPDATA%\BinDiff\bindiff.json` |
| macOS    | `/Library/Application Support/BinDiff/bindiff.json` | `~/Library/Application Support/BinDiff/bindiff.json` |
| Linux    | `/usr/share/bindiff/bindiff.json` | `~/.bindiff/bindiff.json` |

Sources: [config.cc:85-112]()

## Configuration Utility

BinDiff includes a configuration setup utility (`bindiff_config_setup`) that allows viewing and modifying configuration settings. This utility is used both for manual configuration and during installation.

### Command-line Options

```
Usage: bindiff_config_setup --config=FILE [KEY=VALUE]...
  or:  bindiff_config_setup --per_user
```

Key options:
- `--config=FILE`: Specify configuration file to edit
- `--per_user`: Set up user-specific links to disassembler plugins
- `--print_only`: Display current configuration without modifying it
- `--help_settings`: Show available configuration settings

Sources: [tools/config_setup.cc:210-281]()

### Configuration Settings

The configuration utility lets you modify these key settings:

| Setting | Description |
|---------|-------------|
| `directory` | BinDiff installation directory |
| `ida.directory` | IDA Pro installation directory |
| `log.directory` | Directory for log files |
| `preferences.default_workspace` | Default workspace file |
| `ui.java_binary` | Path to Java executable |
| `ui.server` | IP address for UI server |

Sources: [tools/config_setup.cc:232-240]()

## Key Configuration Sections

### Matching Algorithms Configuration

BinDiff's core functionality relies on function and basic block matching algorithms. The configuration defines the sequence and confidence values for each algorithm.

```
function_matching: [
  {
    name: "function: name hash matching",
    confidence: 1
  },
  {
    name: "function: hash matching",
    confidence: 1
  },
  // Additional algorithms...
]

basic_block_matching: [
  {
    name: "basicBlock: edges prime product",
    confidence: 1
  },
  // Additional algorithms...
]
```

The order of algorithms in these lists is significant, as they are applied sequentially, and later algorithms build on matches established by earlier ones.

Sources: [bindiff.json:25-168]()

### UI Themes and Preferences

The configuration includes comprehensive UI themes and preferences, defining colors, fonts, and layout settings for the BinDiff UI.

```
themes: {
  "Google Material": {
    similarity_ramp: [ /* Colors for similarity visualization */ ],
    text: "#000000",
    background: [ "#ffffff" ],
    // Additional theme settings...
  }
}

preferences: {
  use_theme: "Google Material",
  call_graph_options: {
    layout: "HIERARCHICAL",
    auto_layout: true,
    // Additional layout options...
  },
  flow_graph_options: {
    // Flow graph layout options...
  }
}
```

Sources: [bindiff_config.proto:131-304](), [bindiff.json:169-542]()

## Programmatic Configuration Access

### Accessing Configuration

BinDiff components access configuration through the `config::Proto()` function, which returns a reference to the current configuration:

```cpp
// Get current configuration
Config& config = config::Proto();

// Access a specific setting
const std::string& bindiff_dir = config.directory();
```

Sources: [config.h:35](), [config.cc:85-112]()

### Saving Configuration

Modified configuration can be saved to the user's configuration file:

```cpp
// Modify configuration
Config& config = config::Proto();
config.mutable_ui()->set_server("127.0.0.1");
config.mutable_ui()->set_port(2000);

// Save configuration
absl::Status status = config::SaveUserConfig(config);
```

Sources: [config.cc:141-160](), [config.h:49]()

### Java Configuration Access

In the Java UI, configuration is accessed through the `Config` class:

```java
// Get configuration instance
BinDiffProtos.Config.Builder config = Config.getInstance();

// Access settings
IdaProOptions ida = config.getIda();
String idaDirectory = ida.getDirectory();
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java:33-35](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java:42-54]()

## Integration with Disassemblers

The configuration system also manages integration with disassemblers, particularly IDA Pro:

```mermaid
graph TD
    subgraph "Configuration"
        IdaConfig["IDA Pro Configuration<br>(BinDiffProtos.Config.IdaProOptions)"]
    end
    
    subgraph "IDA Pro Integration"
        PluginSetup["Per-User Plugin Setup<br>(PerUserSetup)"]
        IdaProcess["IDA Process Creation<br>(IdaHelpers.createIdaProcess)"]
        ExportProcess["Binary Export Process<br>(ExportProcess)"]
    end
    
    subgraph "BinDiff Components"
        VisualDiff["Visual Diff<br>(SendGuiMessage)"]
        ConfigSetup["Configuration Setup Utility<br>(ConfigSetupMain)"]
    end
    
    IdaConfig --> PluginSetup
    IdaConfig --> IdaProcess
    IdaConfig --> ExportProcess
    
    PluginSetup --> ConfigSetup
    IdaProcess --> ExportProcess
    ExportProcess --> VisualDiff
```

Sources: [tools/config_setup.cc:74-160](), [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java:53-95](), [ida/visual_diff.h:16-36]()

---

