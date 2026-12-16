<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 7 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing.md](docs/developing.md)
- [docs/fakenet_architecture.png](docs/fakenet_architecture.png)
- [docs/internals.md](docs/internals.md)
- [docs/srs.md](docs/srs.md)
- [docs/testing.md](docs/testing.md)
- [test/test.py](test/test.py)

</details>



This document provides a comprehensive guide for developers who want to extend FakeNet-NG's functionality or contribute to its testing framework. It covers creating new listeners and diverters, understanding the testing architecture, and following development best practices.

For information about the overall system architecture, see [System Architecture](#2). For details about the core application orchestration, see [Core Application](#3).

## Development Overview

FakeNet-NG follows a modular architecture that allows developers to extend functionality through custom listeners and diverters. The development process involves understanding the base classes, implementing required interfaces, and integrating with the testing framework.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Framework"
        DevGuide["docs/developing.md<br/>Development Guidelines"]
        Template["Listener Template<br/>Basic Implementation Pattern"]
    end
    
    subgraph "Base Classes"
        ListenerBase["ListenerBase<br/>fakenet/listeners/listenerbase.py"]
        DiverterBase["DiverterBase<br/>fakenet/diverters/diverterbase.py"]
    end
    
    subgraph "Implementation Requirements"
        StartStop["start() / stop()<br/>Required Methods"]
        Taste["taste(data, dport)<br/>Protocol Detection"]
        Config["Configuration Parsing<br/>INI Settings"]
    end
    
    subgraph "Testing Integration"
        TestFramework["test/test.py<br/>FakeNetTester"]
        TestConfig["Test Configuration<br/>template.ini"]
    end
    
    DevGuide --> ListenerBase
    DevGuide --> DiverterBase
    ListenerBase --> StartStop
    ListenerBase --> Taste
    DiverterBase --> Config
    Template --> StartStop
    TestFramework --> TestConfig
    
    style ListenerBase fill:#e3f2fd
    style DiverterBase fill:#fff3e0
    style TestFramework fill:#e8f5e8
```

**Sources:** [docs/developing.md:1-289](), [test/test.py:1-1000]()

## Creating New Listeners

Listeners are service emulators that handle specific network protocols. All listeners must inherit from the base listener architecture and implement core methods.

### Listener Implementation Requirements

```mermaid
graph LR
    subgraph "Required Methods"
        Init["__init__(config, name, logging_level)"]
        Start["start()<br/>Non-blocking startup"]
        Stop["stop()<br/>Graceful shutdown"]
    end
    
    subgraph "Optional Methods"
        Taste["taste(data, dport)<br/>Protocol detection<br/>Returns confidence score"]
    end
    
    subgraph "Configuration"
        ConfigDict["config dictionary<br/>Port, Protocol, SSL settings"]
        Logger["self.logger<br/>Uniform logging"]
    end
    
    subgraph "Integration"
        ListenersInit["listeners/__init__.py<br/>Add to __all__ list"]
        ConfigFile["Configuration section<br/>[ListenerName]"]
    end
    
    Init --> ConfigDict
    Init --> Logger
    Start --> Taste
    Stop --> ConfigDict
    Taste --> ListenersInit
    ConfigFile --> ConfigDict
    
    style Start fill:#e8f5e8
    style Stop fill:#ffebee
    style Taste fill:#fff3e0
```

**Sources:** [docs/developing.md:15-92]()

### Listener Template Implementation

The basic listener template demonstrates the required structure:

```python
class MyListener():
    def __init__(self, config, name='MyListener', logging_level=logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging_level)
        self.config = config
        self.name = name

    def start(self):
        # Non-blocking listener startup
        # Must use threading to avoid blocking main thread
        pass

    def stop(self):
        # Graceful shutdown with timeouts
        # Ensure reliable cleanup
        pass

    def taste(self, data, dport):
        # Return confidence score (0-100) for protocol detection
        # Used by ProxyListener for intelligent routing
        return score
```

Key implementation requirements:
- **Threading**: The `start()` method must be non-blocking and spawn threads for handling connections
- **Timeouts**: Use connection timeouts to prevent blocking on long-running connections  
- **Logging**: Use `self.logger` for consistent output formatting
- **Configuration**: Parse settings from the provided `config` dictionary

**Sources:** [docs/developing.md:22-66]()

### Listener Configuration Integration

New listeners require configuration file integration and module registration:

| Integration Step | File Location | Required Changes |
|------------------|---------------|------------------|
| Module Registration | `listeners/__init__.py` | Add class name to `__all__` list |
| Configuration Section | Config file (e.g., `default.ini`) | Add `[ListenerName]` section |
| Required Settings | Configuration | `Enabled`, `Port`, `Protocol`, `Listener` |
| Optional Settings | Configuration | `UseSSL`, `Timeout`, custom settings |

Example configuration section:
```ini
[MyAwesomeListener]
Enabled:     True
Port:        1337
Protocol:    TCP
Listener:    MyListener
```

**Sources:** [docs/developing.md:79-92]()

## Creating New Diverters

Diverters handle platform-specific traffic interception and redirection. Development involves understanding the platform abstraction layers and implementing packet manipulation logic.

### Diverter Architecture

```mermaid
graph TB
    subgraph "Platform Implementations"
        WinDiverter["windows.py<br/>Windows Diverter<br/>WinDivert + PyDivert"]
        LinuxDiverter["linux.py<br/>Linux Diverter<br/>NetfilterQueue + iptables"]
    end
    
    subgraph "Base Classes"
        DiverterBase["diverterbase.py<br/>DiverterBase<br/>Common Interface"]
        WinUtilMixin["winutil.py<br/>WinUtilMixin<br/>Windows-specific utilities"]
        LinUtilMixin["linutil.py<br/>LinUtilMixin<br/>Linux-specific utilities"]
    end
    
    subgraph "Helper Classes"
        IptCmdTemplate["IptCmdTemplate<br/>iptables command builder"]
        LinuxDiverterNfqueue["LinuxDiverterNfqueue<br/>NFQUEUE management"]
        PacketHandler["PacketHandler<br/>Packet processing"]
    end
    
    DiverterBase --> WinDiverter
    DiverterBase --> LinuxDiverter
    WinUtilMixin --> WinDiverter
    LinUtilMixin --> LinuxDiverter
    
    LinuxDiverter --> IptCmdTemplate
    LinuxDiverter --> LinuxDiverterNfqueue
    LinuxDiverterNfqueue --> PacketHandler
    
    style DiverterBase fill:#ffebee
    style WinDiverter fill:#f3e5f5
    style LinuxDiverter fill:#e8f5e8
```

**Sources:** [docs/developing.md:94-113](), [docs/internals.md:188-220]()

### Diverter Implementation Components

Platform-specific diverter development requires understanding:

- **Windows**: WinDivert library integration via PyDivert for packet capture and modification
- **Linux**: NetfilterQueue integration with iptables for traffic redirection
- **Common Interface**: Inherit from `DiverterBase` and implement platform abstraction
- **Utility Mixins**: Use platform-specific helper functions from mixin classes

**Sources:** [docs/developing.md:96-112](), [docs/internals.md:203-220]()

## Testing Framework

The testing framework provides comprehensive automated and manual testing capabilities for validating FakeNet-NG functionality across different platforms and configurations.

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Test Controller"
        FakeNetTester["FakeNetTester<br/>Main test orchestrator<br/>Process management"]
        TestSettings["FakeNetTestSettings<br/>Platform-specific constants<br/>IP addresses, ports"]
    end
    
    subgraph "Configuration Management"
        FakeNetConfig["FakeNetConfig<br/>INI file manipulation<br/>Test-specific settings"]
        TemplateConfig["template.ini<br/>Base configuration<br/>Test scenarios"]
    end
    
    subgraph "Test Execution"
        TestGeneric["_testGeneric()<br/>Test suite runner<br/>Result aggregation"]
        TestMethods["Test Methods<br/>_test_sk(), _test_http()<br/>_test_ftp(), _test_dns()"]
    end
    
    subgraph "Test Categories"
        TestGeneral["testGeneral()<br/>Protocol listeners<br/>Traffic redirection"]
        TestNoRedirect["testNoRedirect()<br/>RedirectAllTraffic=No<br/>Bound vs unbound ports"]
        TestBlacklist["testBlacklistProcess()<br/>Process filtering<br/>Whitelist validation"]
    end
    
    FakeNetTester --> TestSettings
    FakeNetTester --> FakeNetConfig
    FakeNetConfig --> TemplateConfig
    FakeNetTester --> TestGeneric
    TestGeneric --> TestMethods
    TestGeneric --> TestGeneral
    TestGeneric --> TestNoRedirect
    TestGeneric --> TestBlacklist
    
    style FakeNetTester fill:#e3f2fd
    style TestMethods fill:#e8f5e8
    style TestGeneral fill:#fff3e0
```

**Sources:** [test/test.py:201-886](), [docs/testing.md:77-124]()

### Test Framework Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `FakeNetTester` | Main controller class | `executeFakenet()`, `stopFakenetAndWait()`, `doTests()` |
| `FakeNetTestSettings` | Platform-specific configuration | `genFakenetCmd()`, IP address management |
| `FakeNetConfig` | Configuration manipulation | `singleHostMode()`, `blacklistProcess()`, `setRedirectAll()` |
| Test Methods | Protocol-specific testing | `_test_sk()`, `_test_http()`, `_test_ftp()`, `_test_dns()` |

**Sources:** [test/test.py:201-886]()

## Automated Testing

The automated test suite validates core FakeNet-NG functionality through programmatic test execution across multiple platforms and network modes.

### Test Suite Categories

```mermaid
graph LR
    subgraph "Test Dimensions"
        Platforms["Platforms<br/>Windows, Linux"]
        NetworkModes["Network Modes<br/>SingleHost, MultiHost"]
        Clients["Client Types<br/>Local, Remote"]
    end
    
    subgraph "Test Suites"
        General["General Suite<br/>Protocol listeners<br/>Traffic routing<br/>Custom responses"]
        NoRedirect["No Redirect Suite<br/>RedirectAllTraffic=No<br/>Port binding behavior"]
        ProcessFilter["Process Filter Suites<br/>Blacklist/Whitelist<br/>Process-based routing"]
    end
    
    subgraph "Test Coverage"
        Protocols["Protocol Coverage<br/>TCP, UDP, HTTP, DNS<br/>FTP, SMTP, IRC, ICMP"]
        Features["Feature Coverage<br/>SSL/TLS, Custom responses<br/>Proxy routing, Blacklists"]
    end
    
    Platforms --> General
    NetworkModes --> NoRedirect
    Clients --> ProcessFilter
    General --> Protocols
    NoRedirect --> Features
    ProcessFilter --> Features
    
    style General fill:#e8f5e8
    style NoRedirect fill:#fff3e0
    style ProcessFilter fill:#ffebee
```

**Sources:** [docs/testing.md:219-263](), [test/test.py:676-835]()

### Running Automated Tests

Test execution supports both local and remote testing scenarios:

```bash
# Local testing (SingleHost mode)
python test.py here

# Remote testing (MultiHost mode)  
python test.py 192.168.1.100

# Selective test execution with regex matching
python test.py here "HTTP.*test"
python test.py here -"IRC.*test"  # Exclude IRC tests
```

The test script provides the following key test suites:

| Test Suite | Method | Purpose |
|------------|--------|---------|
| General | `testGeneral()` | Comprehensive protocol and feature testing |
| No Redirect | `testNoRedirect()` | Traffic handling without redirection |
| Process Blacklist | `testBlacklistProcess()` | Process-based traffic filtering |
| Process Whitelist | `testWhitelistProcess()` | Process-based traffic allowlisting |

**Sources:** [docs/testing.md:90-124](), [test/test.py:319-324]()

### Test Platform Requirements

Different platform combinations require specific testing approaches:

| FakeNet Platform | NetworkMode | Test Client | Client Platform | Notes |
|------------------|-------------|-------------|-----------------|-------|
| Windows | SingleHost | Local | Windows | Standard configuration |
| Linux | SingleHost | Local | Linux | Standard configuration |  
| Linux | MultiHost | Remote | Windows | Primary multi-host scenario |
| Linux | MultiHost | Remote | Linux | Optional extended testing |

**Sources:** [docs/testing.md:201-209]()

## Manual Testing

Some FakeNet-NG features require manual testing due to their complexity or dependency on external factors that cannot be easily automated.

### Manual Test Categories

```mermaid
graph TB
    subgraph "Manual Forever"
        InterfaceRestriction["LinuxRestrictInterface<br/>Interface-specific testing<br/>Multi-interface validation"]
    end
    
    subgraph "Manual But Should Be Automated"
        ExecuteCmd["ExecuteCmd<br/>Command execution testing<br/>Parameter validation"]
        NCSI["Microsoft NCSI<br/>Network connectivity detection<br/>Windows integration"]
    end
    
    subgraph "Manual Low Priority"
        Standalone["Standalone Listeners<br/>Individual listener testing<br/>Python script execution"]
        GracefulTermination["Control-C Handling<br/>Graceful shutdown testing<br/>Resource cleanup"]
        IPCHalt["IPC Halt Control<br/>File-based termination<br/>Automation integration"]
    end
    
    style InterfaceRestriction fill:#ffebee
    style ExecuteCmd fill:#fff3e0
    style Standalone fill:#f0f4c3
```

**Sources:** [docs/testing.md:264-298]()

### Manual Testing Procedures

Key manual tests that require human verification:

1. **LinuxRestrictInterface**: Test FakeNet-NG operation restricted to specific network interfaces in MultiHost mode
2. **ExecuteCmd**: Verify command execution functionality triggered by first packet reception
3. **Microsoft NCSI**: Validate Windows Network Connectivity Status Indicator integration
4. **Control-C Termination**: Ensure graceful shutdown and resource cleanup
5. **Standalone Listeners**: Test individual listeners as standalone Python scripts

**Sources:** [docs/testing.md:269-297]()

## Development Best Practices

### Code Quality and Integration

Follow these practices when developing FakeNet-NG extensions:

1. **Configuration Validation**: Implement proper error handling for invalid configuration settings
2. **Logging Standards**: Use the provided logging framework for consistent output
3. **Threading Safety**: Ensure thread-safe operations in listener implementations
4. **Resource Management**: Implement proper cleanup in `stop()` methods
5. **Test Coverage**: Add automated tests for new features when possible

### Version Management

FakeNet-NG follows specific versioning practices:

| File | Update Requirement |
|------|-------------------|
| `CHANGELOG.txt` | Increment version, add pull request comments |
| `fakenet/fakenet.py` | Update version in banner string |
| `setup.py` | Update `version` parameter in `setup()` call |

Version increments are required for any code or data file changes, excluding documentation, whitespace, and comment modifications.

**Sources:** [docs/developing.md:148-172]()

### Pull Request Requirements

All contributions must include:
- Bulleted list of changes for changelog inclusion
- Updated configuration files under `test/` directory
- Test cases in `test/test.py` for new features (when tractable)
- Version number updates before merging

**Sources:** [docs/developing.md:139-146]()