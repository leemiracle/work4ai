<!-- source: DeepWiki mcp.deepwiki.com · repo mininet/mininet · page 5 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/bind.py](examples/bind.py)
- [mininet/test/test_hifi.py](mininet/test/test_hifi.py)
- [mininet/test/test_nets.py](mininet/test/test_nets.py)
- [mnexec.c](mnexec.c)

</details>



This page provides comprehensive information for developers who want to work on, test, or extend the Mininet codebase. It covers the development environment, build system, testing framework, and packaging procedures. For details on using Mininet's API to create networks, see [Python API](#3.2).

## Development Workflow

The development workflow for Mininet follows standard open-source practices with some specific aspects tailored to network emulation testing.

```mermaid
flowchart TD
    subgraph "Development Process"
        A["Code Modification"] --> B["Local Testing"]
        B --> C["Code Verification"]
        C -->|"Pass"| D["Pull Request"]
        C -->|"Fail"| A
        D --> E["Code Review"]
        E -->|"Approved"| F["Merge"]
        E -->|"Needs Work"| A
    end

    subgraph "Testing Stages"
        B1["Unit Tests"] --> B
        B2["Basic Network Tests"] --> B
        B3["Performance Tests"] --> B
    end

    subgraph "Verification Tools"
        C1["pyflakes/pyflakes3"] --> C
        C2["pylint"] --> C
        C3["pep8"] --> C
    end
```

Sources: [Makefile:26-32]()

## Building from Source

Mininet uses a Makefile-based build system that handles various aspects of the development process, including compilation, testing, and installation.

### Build System Components

```mermaid
flowchart TD
    subgraph "Build System"
        M["Makefile"] --> CC["Code Checking"]
        M --> T["Testing"]
        M --> B["Binary Compilation"]
        M --> I["Installation"]
        M --> D["Documentation"]
    end

    CC --> CC1["codecheck"]
    CC --> CC2["errcheck"]

    T --> T1["test"]
    T --> T2["slowtest"]

    B --> B1["mnexec"]

    I --> I1["install-mnexec"]
    I --> I2["install-manpages"]
    I --> I3["install"]
    I --> I4["develop"]

    D --> D1["man"]
    D --> D2["doc"]
```

Sources: [Makefile:21-86]()

### Key Makefile Targets

| Target | Description | Command |
|--------|-------------|---------|
| `all` | Run code check and tests | `make all` |
| `clean` | Remove build artifacts | `make clean` |
| `codecheck` | Run style and static analysis | `make codecheck` |
| `errcheck` | Check for errors only | `make errcheck` |
| `test` | Run basic network tests | `make test` |
| `slowtest` | Run comprehensive tests | `make slowtest` |
| `mnexec` | Build the mnexec utility | `make mnexec` |
| `install` | Install Mininet | `make install` |
| `develop` | Install for development | `make develop` |

Sources: [Makefile:21-69]()

### The mnexec Utility

The `mnexec` utility is a C program that performs operations that are difficult or inefficient to implement in Python:

```mermaid
flowchart LR
    subgraph "mnexec Features"
        A["File Descriptor Management"] 
        B["TTY Detachment"]
        C["Network Namespace Handling"]
        D["PID Reporting"]
        E["Namespace Attachment"]
        F["Cgroup Management"]
        G["RT Scheduling"]
    end
```

The utility is compiled during the build process and provides low-level functionality essential for Mininet's operation.

Sources: [mnexec.c:1-227]()

## Testing Framework

Mininet includes a comprehensive testing framework to ensure correct functionality of network emulation features.

### Testing Architecture

```mermaid
classDiagram
    class "unittest.TestCase" {
        +setUp()
        +tearDown()
        +assert methods
    }
    
    class "testSingleSwitchCommon" {
        +switchClass
        +tearDown()
        +testMinimal()
        +testSingle5()
    }
    
    class "testLinearCommon" {
        +switchClass
        +testLinear5()
    }
    
    class "testOptionsTopoCommon" {
        +switchClass
        +tearDown()
        +runOptionsTopoTest()
        +assertWithinTolerance()
        +testCPULimits()
        +testLinkBandwidth()
        +testLinkDelay()
        +testLinkLoss()
        +testMostOptions()
    }
    
    "unittest.TestCase" <|-- "testSingleSwitchOVSKernel"
    "unittest.TestCase" <|-- "testSingleSwitchOVSUser"
    "unittest.TestCase" <|-- "testSingleSwitchIVS"
    "unittest.TestCase" <|-- "testSingleSwitchUserspace"
    "unittest.TestCase" <|-- "testLinearOVSKernel"
    "unittest.TestCase" <|-- "testLinearOVSUser"
    "unittest.TestCase" <|-- "testLinearIVS"
    "unittest.TestCase" <|-- "testLinearUserspace"
    "unittest.TestCase" <|-- "testOptionsTopoOVSKernel"
    "unittest.TestCase" <|-- "testOptionsTopoOVSUser"
    "unittest.TestCase" <|-- "testOptionsTopoIVS"
    "unittest.TestCase" <|-- "testOptionsTopoUserspace"
    
    "testSingleSwitchCommon" <|-- "testSingleSwitchOVSKernel"
    "testSingleSwitchCommon" <|-- "testSingleSwitchOVSUser"
    "testSingleSwitchCommon" <|-- "testSingleSwitchIVS"
    "testSingleSwitchCommon" <|-- "testSingleSwitchUserspace"
    
    "testLinearCommon" <|-- "testLinearOVSKernel"
    "testLinearCommon" <|-- "testLinearOVSUser"
    "testLinearCommon" <|-- "testLinearIVS"
    "testLinearCommon" <|-- "testLinearUserspace"
    
    "testOptionsTopoCommon" <|-- "testOptionsTopoOVSKernel"
    "testOptionsTopoCommon" <|-- "testOptionsTopoOVSUser"
    "testOptionsTopoCommon" <|-- "testOptionsTopoIVS"
    "testOptionsTopoCommon" <|-- "testOptionsTopoUserspace"
```

Sources: [mininet/test/test_nets.py:1-109](), [mininet/test/test_hifi.py:1-269]()

### Basic Network Tests

The basic network tests in `test_nets.py` verify connectivity in simple topologies with different switch implementations:

1. **Single-Switch Topology Tests**:
   - `testMinimal()`: Tests a minimal single-switch topology
   - `testSingle5()`: Tests a single-switch topology with 5 hosts

2. **Linear Topology Tests**:
   - `testLinear5()`: Tests a linear topology with 5 switches

These tests are run across multiple switch implementations:
- OVS kernel switch
- OVS user switch
- IVS switch
- User switch

Sources: [mininet/test/test_nets.py:21-103]()

### Performance and Feature Tests

More advanced tests in `test_hifi.py` validate performance characteristics and specialized features:

| Test | Description |
|------|-------------|
| `testCPULimits()` | Verifies CPU limit enforcement on hosts |
| `testLinkBandwidth()` | Tests bandwidth limiting on links |
| `testLinkDelay()` | Verifies delay enforcement on links |
| `testLinkLoss()` | Tests packet loss behavior |
| `testMostOptions()` | Combines multiple host and link options |

These tests use `CPULimitedHost` and `TCLink` classes to validate resource constraints and network characteristics.

Sources: [mininet/test/test_hifi.py:93-236]()

### Running Tests

To run the test suite:

```bash
# Run basic tests
make test

# Run comprehensive tests including walkthrough and examples
make slowtest
```

The test framework automatically creates networks, runs connectivity tests, and verifies performance characteristics.

Sources: [Makefile:39-47]()

## Extending Mininet

Mininet is designed to be extended with custom components. The following sections outline common extension patterns.

### Extension Architecture

```mermaid
flowchart TD
    subgraph "Core Classes"
        Node["Node"]
        Host["Host"]
        Switch["Switch"]
        Link["Link"]
        Controller["Controller"]
        Topo["Topo"]
    end

    subgraph "Extension Points"
        CustomHost["Custom Host"]
        CustomSwitch["Custom Switch"]
        CustomLink["Custom Link"]
        CustomController["Custom Controller"]
        CustomTopo["Custom Topology"]
    end

    Node --> Host
    Node --> Switch
    Node --> Controller
    
    Host --> CustomHost
    Switch --> CustomSwitch
    Link --> CustomLink
    Controller --> CustomController
    Topo --> CustomTopo
```

### Example: Host with Private Directories

The `bind.py` example demonstrates how to extend Mininet's `Host` class to support private directories:

```python
host = partial(Host, privateDirs=privateDirs)
net = Mininet(topo=topo, host=host)
```

This pattern allows developers to customize host behavior without modifying the core codebase.

Sources: [examples/bind.py:47-62]()

## Packaging and Distribution

Mininet can be packaged for distribution in several ways.

### Distribution Methods

```mermaid
flowchart TD
    subgraph "Packaging Options"
        VM["VM Image"]
        Pkg["Package Installation"]
        Src["Source Distribution"]
    end

    VM --> A["OVA Image"]
    Pkg --> B["Debian/Ubuntu"]
    Src --> C["GitHub Source"]
    
    subgraph "Build Tools"
        Makefile["Makefile"]
        InstallSh["install.sh"]
        VmBuild["vm/build.py"]
    end
    
    VmBuild --> VM
    InstallSh --> Pkg
    Makefile --> Src
```

### Creating a Distribution

To create a distributable package:

1. Ensure all tests pass: `make test`
2. Clean the repository: `make clean`
3. Build required components: `make mnexec`
4. Generate documentation: `make doc`
5. Package the source: `python setup.py sdist`

Sources: [Makefile:21-86]()

## Development Best Practices

When developing for Mininet, follow these guidelines:

1. **Code Quality**:
   - Run `make codecheck` before submitting changes
   - Fix all style issues flagged by pylint and pep8
   - Maintain backward compatibility where possible

2. **Testing**:
   - Add tests for new features
   - Run `make test` and `make slowtest` to verify changes
   - Test across different switch implementations

3. **Documentation**:
   - Document APIs and classes
   - Update man pages for command-line tools
   - Add examples for new features

Sources: [Makefile:26-38]()

---

