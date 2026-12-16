<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 3 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [tests/Vagrantfile](tests/Vagrantfile)
- [voltron/config/default.cfg](voltron/config/default.cfg)

</details>



This page guides you through the installation and initial setup of Voltron, a debugger UI toolkit that enhances your debugging experience by enabling the attachment of specialized views to display data from your debugger. For detailed configuration options, see [Configuration](#3.1), and for more comprehensive usage examples, see [Basic Usage](#3.2).

## System Requirements

Voltron supports multiple debuggers across different platforms:

| Debugger | Platform Support |
|----------|-----------------|
| LLDB     | macOS, Linux    |
| GDB      | macOS, Linux    |
| VDB      | Linux           |
| WinDbg/CDB | Windows (via PyKD) |

The following architectures are supported depending on the debugger:

| Architecture | LLDB | GDB | VDB | WinDbg |
|--------------|------|-----|-----|--------|
| x86          | ✓    | ✓   | ✓   | ✓      |
| x86_64       | ✓    | ✓   | ✓   | ✓      |
| ARM          | ✓    | ✓   | ✓   | ✗      |
| ARM64        | ✓    | ✗   | ✗   | ✗      |
| PowerPC      | ✗    | ✓   | ✗   | ✗      |

Sources: [README.md:32-44]()

## Installation

### Using the Install Script

The simplest way to install Voltron is using the provided install script:

```bash
git clone https://github.com/snare/voltron
cd voltron
./install.sh
```

By default, the script installs Voltron into the user's `site-packages` directory. For system-wide installation, use the `-s` flag:

```bash
./install.sh -s
```

For virtual environment installation (LLDB only):

```bash
./install.sh -v /path/to/venv -b lldb
```

Sources: [README.md:46-65]()

### Dependencies

Voltron requires the following Python dependencies, which the install script will attempt to install:

- scruffington (≥0.3.9)
- flask and flask_restful
- blessed
- pygments
- requests and requests_unixsocket
- six
- pysigset
- cursor (Windows only)

Sources: [setup.py:59-72]()

### Platform-Specific Considerations

#### macOS
On macOS, Voltron should be installed using the system Python (/usr/bin/python) if you intend to use it with the LLDB included with Xcode or GDB installed via Homebrew.

#### Linux
On Linux, ensure that the Python version used to install Voltron matches the Python version linked with your debugger. You can check GDB's Python version with:

```bash
gdb -batch -q --nx -ex "pi print(sys.version_info.major)"
```

#### Windows
On Windows, Voltron is supported when run via Bash with a Linux userland. Testing is done with Git Bash and ConEmu.

Sources: [setup.py:10-53](), [README.md:144-147]()

## Initial Setup

### Configuring Debugger Init Scripts

Once Voltron is installed, you need to configure your debugger to load it at startup.

#### LLDB
Add the following line to your `.lldbinit` file:

```
command script import /path/to/voltron/entry.py
```

#### GDB
Add the following line to your `.gdbinit` file:

```
source /path/to/voltron/entry.py
```

#### VDB
Load Voltron after starting VDB:

```
script /path/to/voltron/entry.py
```

#### WinDbg/CDB
Load PyKD and Voltron when launching:

```
cdb -c '.load C:\path\to\pykd.pyd ; !py --global C:\path\to\voltron\entry.py' target_binary
```

Sources: [README.md:70-103]()

## Debugger Integration Flow

```mermaid
flowchart TD
    subgraph "Setup Steps"
        A["Install Voltron"]
        B["Configure Debugger Init Scripts"]
        C["Start Debugger"]
        D["Initialize Voltron (if needed)"]
        E["Start Voltron Views"]
        F["Debug Your Program"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [README.md:67-116]()

## Starting Voltron

The process for starting Voltron varies slightly depending on the debugger:

### LLDB

For recent versions of LLDB, Voltron initializes automatically:

```bash
lldb target_binary
```

For older versions, you need to manually initialize after loading the target:

```bash
lldb target_binary
(lldb) voltron init
```

### GDB

GDB loads Voltron automatically if properly configured in `.gdbinit`:

```bash
gdb target_binary
```

### VDB

For VDB, you need to manually load Voltron after starting:

```bash
./vdbbin target_binary
> script /path/to/voltron/entry.py
```

### WinDbg/CDB

WinDbg requires loading PyKD and Voltron when launching:

```bash
cdb -c '.load C:\path\to\pykd.pyd ; !py --global C:\path\to\voltron\entry.py' target_binary
```

Sources: [README.md:81-103]()

## Voltron Architecture Overview

```mermaid
graph TD
    subgraph "Debugger Host"
        LLDB["LLDB"]
        GDB["GDB"]
        VDB["VDB"]
        WinDbg["WinDbg/CDB"]
    end

    subgraph "Voltron Core"
        Server["Server"]
        Client["Client"]
        entry["entry.py"]
    end

    subgraph "Views"
        RegView["Register View"]
        DisView["Disassembly View"]
        StackView["Stack View"]
        MemView["Memory View"]
        BPView["Breakpoint View"]
        BTView["Backtrace View"]
    end

    LLDB --> entry
    GDB --> entry
    VDB --> entry
    WinDbg --> entry
    
    entry --> Server
    
    RegView --> Client
    DisView --> Client
    StackView --> Client
    MemView --> Client
    BPView --> Client
    BTView --> Client
    
    Client --> Server
    Server --> LLDB
    Server --> GDB
    Server --> VDB
    Server --> WinDbg
```

This diagram illustrates how Voltron integrates with debuggers and how the views communicate with the debugger through Voltron's client-server architecture.

## Starting Views

In a separate terminal, start one or more views:

```bash
voltron view register   # View CPU registers
voltron view stack      # View stack memory
voltron view disasm     # View disassembly
voltron view memory     # View memory
voltron view backtrace  # View call stack
voltron view breakpoints # View breakpoints
```

Views will automatically update when the debugger stops (at breakpoints, after stepping, etc.).

Sources: [README.md:104-116]()

## Basic Debugging Workflow

```mermaid
sequenceDiagram
    participant User
    participant Debugger as "Debugger (LLDB/GDB/etc.)"
    participant Voltron as "Voltron Server"
    participant View as "Voltron Views"
    
    User->>Debugger: Start debugger with target
    Debugger->>Voltron: Load Voltron
    Voltron->>Debugger: Register hooks
    User->>View: Start views in other terminals
    View->>Voltron: Connect to server
    User->>Debugger: Set breakpoint
    User->>Debugger: Run program
    Debugger->>Voltron: Notify stop at breakpoint
    Voltron->>View: Update view data
    View->>User: Display updated information
    User->>Debugger: Step/continue
    Debugger->>Voltron: Notify new state
    Voltron->>View: Update view data
    View->>User: Display updated information
```

This sequence diagram shows the basic workflow when using Voltron with a debugger.

Sources: [README.md:67-116]()

## Configuration Basics

Voltron uses a configuration file located at `~/.voltron/config`. The default configuration includes settings for:

- Server connection (domain socket or TCP)
- View appearance and behavior
- Key mappings for interactive views

A basic configuration file might look like:

```yaml
general:
  debug_logging: false
server:
  listen:
    domain: "~/.voltron/sock"
    tcp:
    - 127.0.0.1
    - 5555
view:
  api_url: http://localhost:5555/api/request
  reconnect: true
```

For a complete configuration reference, see [Configuration](#3.1).

Sources: [voltron/config/default.cfg:1-173]()

## Next Steps

Now that you have Voltron installed and set up:

1. Learn more about configuring Voltron to suit your needs in the [Configuration](#3.1) page
2. Explore detailed usage examples in the [Basic Usage](#3.2) page
3. Try different view combinations to create your ideal debugging environment

Remember that Voltron is designed to complement your existing debugger workflow, not replace it. You can use as many or as few views as you like.

---

