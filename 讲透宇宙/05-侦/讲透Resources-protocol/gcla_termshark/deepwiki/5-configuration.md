<!-- source: DeepWiki mcp.deepwiki.com · repo gcla/termshark · page 5 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/profiles/profiles.go](configs/profiles/profiles.go)
- [ui/lastline.go](ui/lastline.go)
- [ui/newprofile.go](ui/newprofile.go)
- [ui/switchterm.go](ui/switchterm.go)
- [utils.go](utils.go)
- [utils_test.go](utils_test.go)

</details>



This page documents termshark's configuration system, including configuration files, profiles, and common settings. Termshark offers a flexible configuration system allowing users to customize their experience through various options and profiles.

For information about key bindings specifically, see [Key Mappings](#5.2).

## Configuration Files and Locations

Termshark stores its configuration in TOML files using the viper configuration library. The main configuration file is named `termshark.toml` and is stored in a platform-specific location:

- Linux: `~/.config/termshark/`
- macOS: `~/Library/Application Support/termshark/`
- Windows: `%APPDATA%\termshark\`

Additional configuration files are stored in subdirectories within this location.

```mermaid
flowchart TD
    subgraph "Configuration System"
        MainConfig["main configuration\ntermshark.toml"]
        Profiles["Profile Configs\n/profiles/*/termshark.toml"]
        Themes["Theme Files\n/themes/*.toml"]
    end

    subgraph "Config Access"
        App["Termshark App"]
        ConfFunctions["Configuration Functions\nConfString, ConfInt, ConfBool"]
        Viper["Viper Library"]
    end

    App -->|"reads using"| ConfFunctions
    ConfFunctions -->|"uses"| Viper
    Viper -->|"reads"| MainConfig
    Viper -->|"reads"| Profiles
    Viper -->|"reads"| Themes
```

Sources: [utils.go:253-256](), [configs/profiles/profiles.go:17-29]()

## Configuration Profiles

Termshark supports multiple configuration profiles, allowing users to maintain different settings for different use cases. Each profile is stored as a separate configuration file in the `profiles` subdirectory.

### Default Profile

Termshark always includes a default profile that is used when no other profile is specified. This profile contains the base settings for the application.

### Creating and Managing Profiles

Profiles can be created, switched between, and deleted using the `:profile` command in the minibuffer or via the UI. When creating a new profile, it inherits settings from the currently active profile.

```mermaid
stateDiagram-v2
    [*] --> DefaultProfile: Initial startup
    DefaultProfile --> CustomProfile: ":profile create"
    CustomProfile --> DefaultProfile: ":profile use default"
    CustomProfile --> AnotherProfile: ":profile create"
    CustomProfile --> [*]: ":profile delete"
    AnotherProfile --> CustomProfile: ":profile use"
```

Sources: [configs/profiles/profiles.go:211-326](), [ui/newprofile.go:38-271](), [ui/lastline.go:632-758]()

### Wireshark Profile Integration

Termshark can link to Wireshark profiles, allowing it to use Wireshark's dissector and display settings. This integration provides a consistent experience between Wireshark and termshark.

```mermaid
flowchart TD
    subgraph "Termshark"
        TermProfile["Termshark Profile"]
    end

    subgraph "Wireshark"
        WireProfile["Wireshark Profile"]
        WireSettings["Dissector Settings\nColumn Layouts\nColor Rules"]
    end

    TermProfile -->|"links to"| WireProfile
    WireProfile -->|"contains"| WireSettings
    WireSettings -->|"affects packet display"| TermProfile
```

Sources: [utils.go:1135-1148](), [ui/lastline.go:665-724]()

## Accessing Configuration

### Command Line Interface

Termshark offers several commands for viewing and modifying configuration through its minibuffer interface:

| Command | Description |
|---------|-------------|
| `:set option value` | Set a configuration option |
| `:profile create` | Create a new profile |
| `:profile use PROFILE` | Switch to the specified profile |
| `:profile delete PROFILE` | Delete a profile |
| `:profile link WIRESHARK_PROFILE` | Link to a Wireshark profile |
| `:profile unlink` | Unlink from Wireshark profile |
| `:theme THEME_NAME` | Change the color theme |

Sources: [ui/lastline.go:361-626]()

### Programmatic Access

Termshark's code accesses configuration values using utility functions provided by the profiles package:

```
profiles.ConfString("key", "default")  // Get string config with default
profiles.ConfInt("key", defaultInt)    // Get integer config with default
profiles.ConfBool("key", defaultBool)  // Get boolean config with default
profiles.SetConf("key", value)         // Set config value
profiles.DeleteConf("key")             // Delete config value
```

Sources: [configs/profiles/profiles.go:92-146]()

## Key Configuration Options

### Main Settings

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `main.tshark` | string | Path to tshark binary | "tshark" |
| `main.dumpcap` | string | Path to dumpcap binary | "dumpcap" |
| `main.capinfos` | string | Path to capinfos binary | "capinfos" |
| `main.capture-command` | string | Command used for capturing packets | OS-dependent |
| `main.term` | string | Terminal type | Environment TERM |
| `main.pager` | string | Pager program for output | system dependent |
| `main.copy-command` | string[] | Command for copying to clipboard | system dependent |
| `main.browse-command` | string[] | Command for opening URLs | system dependent |
| `main.disk-cache-size-mb` | int | Maximum size of pcap cache in MB | -1 (unlimited) |
| `main.pcap-cache-dir` | string | Directory for cached pcap files | ~/.cache/termshark/pcaps |
| `main.wireshark-profile` | string | Linked Wireshark profile name | "" |

Sources: [utils.go:296-354](), [utils.go:879-933]()

### UI Settings

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `main.auto-scroll` | bool | Auto-scroll to new packets | true |
| `main.packet-colors` | bool | Enable packet coloring | true |
| `main.dark-mode` | bool | Use dark mode for UI | terminal dependent |
| `main.disable-shark-fin` | bool | Disable the shark fin screen saver | false |
| `main.suppress-tshark-errors` | bool | Hide tshark error messages | false |
| `main.disable-term-helper` | bool | Disable terminal type suggestions | false |

Sources: [ui/lastline.go:364-434](), [ui/switchterm.go:26-171]()

### Recent Items

Termshark maintains lists of recently used items:

| Setting | Type | Description |
|---------|------|-------------|
| `main.recent-files` | string[] | Recently opened pcap files |
| `main.recent-filters` | string[] | Recently used display filters |
| `main.marks` | JSON | Global position marks |

Sources: [utils.go:625-638](), [utils.go:714-765]()

## Configuration Implementation

Termshark's configuration system is built around the Viper library, with a custom profile management layer:

```mermaid
classDiagram
    class ConfigSystem {
        +vDefault *viper.Viper
        +vProfile *viper.Viper
        +currentName string
        +ConfString(name, default) string
        +ConfInt(name, default) int
        +ConfBool(name, default) bool
        +SetConf(name, value) void
        +DeleteConf(name) void
        +Use(profileName) error
        +Current() *viper.Viper
    }
    
    class ProfileManagement {
        +AllNames() []string
        +CurrentName() string
        +CopyToAndUse(name) error
        +Delete(name) error
    }
    
    class ThemeSystem {
        +Load(name, app) void
    }
    
    ConfigSystem -- ProfileManagement : uses
    ConfigSystem -- ThemeSystem : configures
```

Sources: [configs/profiles/profiles.go:17-326]()

## Practical Examples

### Setting Terminal Type

Termshark can automatically suggest a more feature-rich terminal configuration:

```mermaid
sequenceDiagram
    participant User
    participant Termshark
    participant Config as "Configuration System"
    
    User->>Termshark: Starts application
    Termshark->>Config: Check term settings
    alt No custom term set
        Termshark->>Termshark: Check if better term available
        alt Better term available
            Termshark->>User: Suggest switching TERM
            User->>Termshark: Confirm switch
            Termshark->>Config: Store term preference
        end
    end
```

Sources: [ui/switchterm.go:26-171]()

### Profile Creation

Creating a new profile follows this process:

1. User initiates profile creation via `:profile create` command
2. User enters profile name and optional Wireshark profile link
3. System validates profile name
4. System copies current profile settings to new profile
5. System switches to new profile
6. UI updates to reflect new profile settings

Sources: [ui/newprofile.go:58-271](), [ui/lastline.go:636-758](), [configs/profiles/profiles.go:221-326]()

## Configuration File Example

A typical `termshark.toml` file might contain:

```toml
[main]
auto-scroll = true
dark-mode = true
packet-colors = true
disk-cache-size-mb = 500
pager = "less -R"
recent-files = ["/path/to/recent1.pcap", "/path/to/recent2.pcap"]
theme-256 = "dracula"
wireshark-profile = "MyWiresharkProfile"
```

Sources: [utils.go:253-270](), [configs/profiles/profiles.go:43-70]()

## Disk Cache Management

Termshark manages a disk cache for captured packet files. The cache can be limited to control disk usage:

```mermaid
flowchart TD
    Settings["disk-cache-size-mb setting"]
    PcapDir["PCAP Directory\n~/.cache/termshark/pcaps"]
    CacheLogic["Cache Pruning Logic"]
    
    Settings -->|"configures"| CacheLogic
    CacheLogic -->|"manages"| PcapDir
    CacheLogic -->|"removes oldest files when\ncache exceeds limit"| PcapDir
```

The cache management works by:
1. Checking the current cache size
2. If it exceeds the configured limit, removing the oldest files first
3. Continuing until the cache size is below the limit

Settings in `main.disk-cache-size-mb` control the maximum cache size in megabytes. A value of `-1` disables cache pruning.

Sources: [utils.go:874-933]()

---

