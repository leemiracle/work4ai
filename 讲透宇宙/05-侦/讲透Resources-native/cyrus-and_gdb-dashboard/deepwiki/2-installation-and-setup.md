<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)
- [README.md](README.md)

</details>



This document provides instructions for installing and configuring GDB Dashboard. It covers the installation prerequisites, basic installation steps, initialization process, and configuration options. For information about using dashboard features and commands, see the [Command Reference](#5).

## Installation Prerequisites

Before installing GDB Dashboard, ensure you have:

- GDB with Python support (GDB 7.7 or later recommended)
- Python 2.7+ or Python 3.x
- (Optional) Pygments for syntax highlighting

Sources: [README.md:9-22]()

## Basic Installation

The simplest way to install GDB Dashboard is to download the `.gdbinit` file to your home directory:

```bash
wget -P ~ https://github.com/cyrus-and/gdb-dashboard/raw/master/.gdbinit
```

Alternatively, you can clone the repository and create a symbolic link to the `.gdbinit` file:

```bash
git clone https://github.com/cyrus-and/gdb-dashboard.git
ln -sf $(pwd)/gdb-dashboard/.gdbinit ~/.gdbinit
```

Sources: [README.md:11-15]()

## Optional Components

### Pygments for Syntax Highlighting

To enable syntax highlighting in the dashboard, install the Pygments library:

```bash
pip install pygments
```

The dashboard automatically detects and uses Pygments if available. Syntax highlighting is controlled through the `syntax_highlighting` attribute:

```
dashboard -style syntax_highlighting 'monokai'
```

To see all available highlighting styles:

```
python from pygments.styles import *
python for style in get_all_styles(): print(style)
```

Sources: [README.md:17-21](), [.gdbinit:53-62]()

## Initialization Process

### How GDB Dashboard Starts

When GDB starts, it processes the `.gdbinit` file, which initializes the dashboard through the following steps:

1. The `Dashboard.start()` method creates a global `dashboard` instance
2. Python configuration files are parsed from configuration directories
3. Dashboard modules are loaded via `Dashboard.get_modules()`
4. GDB configuration files are parsed
5. Event handlers are registered for program execution events (continue, stop, exit)
6. GDB's pagination is disabled with `set pagination off`

Sources: [.gdbinit:582-601]()

### Dashboard Initialization Workflow

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant Modules
    
    User->>GDB: Start GDB
    GDB->>Dashboard: Load ".gdbinit"
    Dashboard->>Dashboard: "Dashboard.start()"
    Dashboard->>Dashboard: "Dashboard.parse_inits(True)"
    Dashboard->>Dashboard: "Dashboard.get_modules()"
    Dashboard->>Dashboard: "dashboard.load_modules()"
    Dashboard->>Dashboard: "Dashboard.parse_inits(False)"
    Dashboard->>GDB: "gdb.events.cont.connect(on_continue)"
    Dashboard->>GDB: "gdb.events.stop.connect(on_stop)"
    Dashboard->>GDB: "gdb.events.exited.connect(on_exit)"
    
    User->>GDB: Run/continue program
    GDB->>Dashboard: Fire continue event
    Dashboard->>Dashboard: "dashboard.on_continue()"
    
    GDB->>Dashboard: Fire stop event (breakpoint/step)
    Dashboard->>Dashboard: "dashboard.on_stop()"
    Dashboard->>Dashboard: "dashboard.render()"
    loop For each module
        Dashboard->>Modules: "module.lines(width, height, style_changed)"
        Modules-->>Dashboard: Return content lines
    end
    Dashboard->>User: Display formatted dashboard
```

Sources: [.gdbinit:582-601](), [.gdbinit:424-438](), [.gdbinit:436-439](), [.gdbinit:440-456](), [.gdbinit:492-577]()

## Configuration System

### Configuration Directories

GDB Dashboard searches for configuration files in the following directories (in order):

1. `/etc/gdb-dashboard`
2. `${XDG_CONFIG_HOME}/gdb-dashboard` (defaults to `~/.config/gdb-dashboard`)
3. `~/Library/Preferences/gdb-dashboard`
4. `~/.gdbinit.d`

These directories are searched for both Python files (`.py`) and GDB command files. Python files are loaded first, followed by GDB command files, all in alphabetical order.

Sources: [.gdbinit:640-659]()

### Configuration Flow

```mermaid
flowchart TD
    Start["Start GDB"] --> LoadGDBinit["Load .gdbinit file"]
    LoadGDBinit --> ParsePython["Dashboard.parse_inits(True)"]
    ParsePython --> LoadModules["dashboard.load_modules()"]
    LoadModules --> ParseGDB["Dashboard.parse_inits(False)"]
    ParseGDB --> Ready["Dashboard ready"]
    
    subgraph "Configuration Methods"
        CLI["dashboard -style commands"]
        SaveConfig["Dashboard.ConfigurationCommand"]
        ConfigFiles["Custom .gdbinit.d files"]
    end
    
    subgraph "Configuration Directories"
        EtcDir["/etc/gdb-dashboard"]
        XdgDir["${XDG_CONFIG_HOME}/gdb-dashboard"]
        LibDir["~/Library/Preferences/gdb-dashboard"]
        GdbInitDir["~/.gdbinit.d"]
    end
    
    Ready --> CLI
    CLI --> SaveConfig
    SaveConfig --> ConfigFiles
    
    EtcDir --> ParsePython
    XdgDir --> ParsePython
    LibDir --> ParsePython
    GdbInitDir --> ParsePython
```

Sources: [.gdbinit:640-659](), [.gdbinit:800-861]()

### Dashboard Attributes

The dashboard has various global attributes that can be configured using the `dashboard -style` command. Here are some key attributes:

| Attribute | Description | Default Value | Type |
|-----------|-------------|--------------|------|
| ansi | Control the ANSI output of the dashboard | True | bool |
| syntax_highlighting | Pygments style for syntax highlighting | 'monokai' | string |
| discard_scrollback | Discard the scrollback buffer at each redraw | True | bool |
| compact_values | Display complex objects in a single line | True | bool |
| max_value_length | Maximum length of displayed values before truncation | 100 | int |
| dereference | Annotate pointers with the pointed value | True | bool |
| prompt | GDB prompt format string | '{status}' | string |

Sources: [.gdbinit:42-187]()

### Module-specific Configuration

Each module has its own configurable attributes, accessible via `dashboard <module> -style`:

```
dashboard source -style height 20
dashboard assembly -style opcodes True
```

Each module defines its attributes using the `attributes()` method, which returns a dictionary of available attributes with their documentation, default values, and types.

Sources: [.gdbinit:1124-1148](), [.gdbinit:762]()

### Saving Configuration

You can save your current dashboard configuration to a file using:

```
dashboard -configuration ~/.gdbinit.d/my_config
```

This creates a file with GDB commands that recreate your current setup. When GDB starts next time, it will load this configuration automatically.

Sources: [.gdbinit:800-861]()

## Dashboard Layout Configuration

The dashboard layout can be customized using the `dashboard -layout` command, which accepts a space-separated list of module names. Each module can be prefixed with `!` to disable it by default.

```
dashboard -layout source assembly !variables stack
```

To reset to the default layout:

```
dashboard -layout !
```

To view the current layout:

```
dashboard -layout
```

Sources: [.gdbinit:934-1017]()

## Module Output Configuration

Each module's output can be directed to a specific file or TTY using the `-output` command:

```
dashboard -output /dev/pts/1
dashboard source -output /tmp/source.txt
```

To reset a module to use the default output:

```
dashboard source -output
```

Sources: [.gdbinit:862-906]()

## Verifying Installation

To verify that the dashboard is installed correctly:

1. Start GDB: `gdb`
2. Load a program: `file my_program`
3. Run the program with a breakpoint: `start`
4. The dashboard should appear automatically when the program stops

If the dashboard doesn't appear, you can:
- Check if it's enabled: `dashboard -enabled`
- Manually display it: `dashboard`
- Enable it: `dashboard -enabled on`

Sources: [README.md:23]()

## Troubleshooting

### Dashboard Not Appearing

If the dashboard doesn't appear:

1. Check if GDB has Python support: `python print("Python works")`
2. Ensure the `.gdbinit` file is in your home directory
3. Check if the dashboard is enabled: `dashboard -enabled`
4. Try manually refreshing the dashboard: `dashboard`

### Syntax Highlighting Not Working

If syntax highlighting is not working:

1. Check if Pygments is installed: `pip list | grep Pygments`
2. Verify the `syntax_highlighting` attribute is set to a valid style: `dashboard -style syntax_highlighting`
3. Try a different style: `dashboard -style syntax_highlighting 'default'`

Sources: [.gdbinit:198-216]()

### Custom Configuration Not Loading

If your custom configuration is not being loaded:

1. Check if the configuration files are in one of the recognized directories
2. Ensure the files have the correct permissions
3. Try loading the configuration file directly: `source ~/.gdbinit.d/my_config`

Sources: [.gdbinit:640-659]()

---

