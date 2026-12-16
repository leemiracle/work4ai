<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 3 Core Application · fetched 2026-11-16 -->

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/fakenet.py](fakenet/fakenet.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Core Application encompasses the main orchestration logic, startup/shutdown lifecycle, and configuration management for FakeNet-NG. This document covers the `Fakenet` class, command-line interface, configuration parsing, and the overall application lifecycle. For details about traffic interception, see [Traffic Diverters](#4). For information about service emulation, see [Listeners System](#5).

## Application Architecture

The core application is built around the `Fakenet` class which serves as the central orchestrator. It manages configuration parsing, coordinates the startup of diverters and listeners, and handles the application lifecycle.

### Core Application Components

```mermaid
graph TB
    main["main()"]
    CLI["Command Line Parser<br/>OptionParser"]
    Logging["Logging System<br/>StreamHandler/SysLogHandler"]
    FakenetClass["Fakenet Class<br/>Core Orchestrator"]
    ConfigParser["Configuration Parser<br/>INI File Processing"]
    IfaceInfo["IfaceIpInfo<br/>Network Interface Detection"]
    
    main --> CLI
    main --> Logging
    main --> FakenetClass
    FakenetClass --> ConfigParser
    FakenetClass --> IfaceInfo
    
    subgraph "External Dependencies"
        DiverterModule["Diverter Module<br/>Platform-specific"]
        ListenerModules["Listener Modules<br/>Protocol-specific"]
    end
    
    FakenetClass --> DiverterModule
    FakenetClass --> ListenerModules
```

Sources: [fakenet/fakenet.py:39-288](), [fakenet/fakenet.py:290-340](), [fakenet/fakenet.py:342-456]()

### Application State Management

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> ConfigParsing: parse_config()
    ConfigParsing --> ComponentSetup: start()
    ComponentSetup --> Running
    Running --> Shutdown: stop() or KeyboardInterrupt
    Shutdown --> [*]
    
    state ComponentSetup {
        [*] --> DiverterSetup
        DiverterSetup --> ListenerSetup
        ListenerSetup --> ComponentLinking
        ComponentLinking --> [*]
    }
    
    state Running {
        [*] --> MainLoop
        MainLoop --> StopFlagCheck
        StopFlagCheck --> MainLoop: continue
        StopFlagCheck --> [*]: stop flag found
    }
```

Sources: [fakenet/fakenet.py:138-287](), [fakenet/fakenet.py:279-287](), [fakenet/fakenet.py:433-452]()

## Main Entry Point

The application starts through the `main()` function which handles command-line argument parsing, logging configuration, and application lifecycle management.

### Command Line Interface

| Option | Description | Default |
|--------|-------------|---------|
| `-c, --config-file` | Configuration filename | `configs/default.ini` |
| `-v, --verbose` | Enable verbose logging | `False` |
| `-l, --log-file` | Log to file | None |
| `-s, --log-syslog` | Log to syslog | `False` |
| `-f, --stop-flag` | Stop flag file path | None |
| `-n, --no-console-output` | Suppress console output | `False` |

### Logging Configuration

The application supports multiple logging destinations:
- Console output (default)
- File logging via `StreamHandler`
- Syslog via `SysLogHandler` (Linux) or `NTEventLogHandler` (Windows)

The logging format includes timestamp, logger name, and message: `%(asctime)s [%(name)18s] %(message)s`

Sources: [fakenet/fakenet.py:342-456](), [fakenet/fakenet.py:359-422]()

## Fakenet Class

The `Fakenet` class is the core orchestrator that manages all FakeNet-NG components. It maintains references to the diverter, listeners, and configuration data.

### Class Structure

```python
class Fakenet(object):
    def __init__(self, logging_level = logging.INFO)
    def parse_config(self, config_filename)
    def expand_ports(self, ports_list)
    def expand_listeners(self, listeners_config)
    def start(self)
    def stop(self)
```

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `diverter` | Platform-specific Diverter | Traffic interception component |
| `fakenet_config` | `dict` | FakeNet section configuration |
| `diverter_config` | `dict` | Diverter section configuration |
| `listeners_config` | `OrderedDict` | Listener configurations |
| `running_listener_providers` | `list` | Active listener instances |
| `fakenet_config_dir` | `str` | Configuration directory path |

Sources: [fakenet/fakenet.py:39-63]()

## Configuration System

The configuration system parses INI files and organizes settings into three main categories: FakeNet settings, Diverter settings, and Listener settings.

### Configuration File Processing

```mermaid
flowchart TD
    ConfigFile["Configuration File<br/>INI Format"]
    ConfigParser["ConfigParser<br/>Python Standard Library"]
    
    ConfigFile --> ConfigParser
    ConfigParser --> SectionParsing["Section Processing"]
    
    SectionParsing --> FakeNetSection["FakeNet Section<br/>fakenet_config"]
    SectionParsing --> DiverterSection["Diverter Section<br/>diverter_config"]
    SectionParsing --> ListenerSections["Listener Sections<br/>listeners_config"]
    
    ListenerSections --> EnabledCheck["Enabled Check<br/>config.getboolean(section, 'enabled')"]
    EnabledCheck --> PortExpansion["Port Expansion<br/>expand_ports()"]
    PortExpansion --> ListenerExpansion["Listener Expansion<br/>expand_listeners()"]
    
    ListenerExpansion --> FinalConfig["Final Configuration<br/>OrderedDict"]
```

### Port Range Expansion

The `expand_ports()` method converts port specifications like `"80,443,8080-8090"` into individual port numbers. The `expand_listeners()` method creates separate listener configurations for each port when multiple ports are specified.

```python
# Example: Port range "80-82" becomes [80, 81, 82]
# Listener "HTTPListener_80", "HTTPListener_81", "HTTPListener_82"
```

Sources: [fakenet/fakenet.py:64-136](), [fakenet/fakenet.py:107-116](), [fakenet/fakenet.py:117-136]()

## Startup Lifecycle

The startup process follows a specific sequence to ensure proper component initialization and dependency resolution.

### Startup Sequence

```mermaid
sequenceDiagram
    participant Main as main()
    participant FN as Fakenet
    participant Config as ConfigParser
    participant Diverter as Platform Diverter
    participant Listeners as Listener Providers
    participant Callbacks as DiverterListenerCallbacks
    
    Main->>FN: Fakenet(logging_level)
    Main->>FN: parse_config(config_file)
    FN->>Config: ConfigParser.read()
    Config-->>FN: Configuration sections
    
    Main->>FN: start()
    
    alt Traffic Diversion Enabled
        FN->>Diverter: Create platform-specific diverter
        Note over FN,Diverter: Windows: WinDivert<br/>Linux: NetfilterQueue
    end
    
    FN->>Callbacks: DiverterListenerCallbacks(diverter)
    
    loop For each enabled listener
        FN->>Listeners: Create listener instance
        FN->>Listeners: listener.start()
    end
    
    FN->>Diverter: diverter.start()
    
    loop For each running listener
        FN->>Listeners: acceptListeners(running_listeners)
        FN->>Listeners: acceptDiverter(diverter)
        FN->>Listeners: acceptDiverterListenerCallbacks(callbacks)
    end
```

### Platform-Specific Diverter Selection

The application automatically selects the appropriate diverter based on the platform:

- **Windows**: Uses `fakenet.diverters.windows.Diverter` with WinDivert
- **Linux**: Uses `fakenet.diverters.linux.Diverter` with NetfilterQueue

Network mode configuration is also platform-specific:
- Windows: Defaults to `singlehost` mode
- Linux: Defaults to `multihost` mode

### Listener Instantiation

Listeners are instantiated dynamically using reflection:

```python
listener_module = getattr(listeners, listener_config['listener'])
listener_provider = getattr(listener_module, listener_config['listener'])
listener_provider_instance = listener_provider(config, name, logging_level)
```

Sources: [fakenet/fakenet.py:138-277](), [fakenet/fakenet.py:150-207](), [fakenet/fakenet.py:214-250]()

## Shutdown Process

The shutdown process ensures clean termination of all components in the correct order.

### Shutdown Sequence

```mermaid
flowchart TD
    ShutdownTrigger["Shutdown Trigger<br/>KeyboardInterrupt or Stop Flag"]
    StopMethod["Fakenet.stop()"]
    
    ShutdownTrigger --> StopMethod
    StopMethod --> StopListeners["Stop All Listeners<br/>running_listener_providers"]
    StopListeners --> StopDiverter["Stop Diverter<br/>diverter.stop()"]
    StopDiverter --> CleanupFlag["Remove Stop Flag<br/>if exists"]
    CleanupFlag --> Exit["sys.exit(0)"]
```

### Stop Flag Mechanism

The application supports a stop flag file mechanism for automated shutdown:

```python
# Main loop checks for stop flag existence
if options.stop_flag and os.path.exists(options.stop_flag):
    fakenet.logger.info('Stop flag found at %s' % (options.stop_flag))
    break
```

Sources: [fakenet/fakenet.py:279-287](), [fakenet/fakenet.py:433-452]()

## Network Interface Management

The `IfaceIpInfo` class provides network interface enumeration and IP address resolution using the `netifaces` library.

### Interface Detection Architecture

```mermaid
classDiagram
    class IfaceIpInfo {
        +List~str~ ifaces
        +List~IfaceIp~ ips
        +Dict _ver_to_spec
        +List _valid_ipvers
        +__init__()
        +get_ips(ipvers, iface=None)
        -_tabulate_iface(iface, addrs, ipver)
        -_tabulate_link(iface, link, ipver)
    }
    
    class IfaceIp {
        +str iface
        +str ip
        +int ver
    }
    
    IfaceIpInfo --> IfaceIp : contains
    IfaceIpInfo --> netifaces : uses
```

### IP Address Resolution

The `get_ips()` method filters IP addresses based on version (IPv4/IPv6) and optional interface restrictions:

```python
# Get all IPv4 addresses
ipv4_addrs = iface_info.get_ips([4])

# Get IPv4 addresses for specific interface
eth0_addrs = iface_info.get_ips([4], 'eth0')
```

This functionality is crucial for:
- Determining the FakeNet bind address (`fn_addr`)
- Interface restriction in Linux multihost mode
- IP address validation for diverter configuration

Sources: [fakenet/fakenet.py:290-340]()

---

