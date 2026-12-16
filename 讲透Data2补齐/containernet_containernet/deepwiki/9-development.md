<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 9 Development · fetched 2026-11-22 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [mininet/__init__.py](mininet/__init__.py)
- [mininet/log.py](mininet/log.py)
- [mininet/test/test_containernet.py](mininet/test/test_containernet.py)
- [pyproject.toml](pyproject.toml)
- [util/docker/entrypoint.sh](util/docker/entrypoint.sh)
- [util/openflow-patches/strlcpy.patch](util/openflow-patches/strlcpy.patch)

</details>



This document provides guidance for developers who want to contribute to or extend Containernet. It covers development environment setup, code structure, testing practices, and guidelines for adding new functionality. For information about using Containernet, refer to [Basic Usage](#4) and [Advanced Features](#5).

## Setting Up a Development Environment

Containernet can be developed in different environments. This section describes how to set up each option.

### Direct Development Environment

For direct development on a host system:

1. Clone the repository:
   ```bash
   git clone https://github.com/containernet/containernet.git
   cd containernet
   ```

2. Install dependencies using the Ansible playbook:
   ```bash
   cd ansible
   sudo ansible-playbook -i "localhost," -c local install.yml
   ```

3. Install the package in development mode:
   ```bash
   cd ..
   sudo make install
   ```

Sources: [Dockerfile:24-32](), [pyproject.toml:1-42]()

### Docker-based Development Environment

For development within a Docker container:

1. Clone the repository
2. Build and run the development container:
   ```bash
   docker build -t containernet:dev .
   docker run --rm -it --privileged --pid='host' -v /var/run/docker.sock:/var/run/docker.sock containernet:dev
   ```

This method uses the entrypoint script to set up the necessary environment within the container.

Sources: [Dockerfile:1-40](), [util/docker/entrypoint.sh:1-21]()

## Development Workflow

The following diagram illustrates the recommended workflow for developing and contributing to Containernet:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Set Up Development Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Implement Changes"]
    E --> F["Run Tests"]
    F --> G{"Tests Pass?"}
    G -->|No| E
    G -->|Yes| H["Submit Pull Request"]
```

Sources: [mininet/test/test_containernet.py:1-744]()

## Code Structure

The Containernet codebase extends Mininet with Docker container support. Understanding the key components and their relationships is essential for development.

```mermaid
graph TD
    subgraph "Core Architecture"
        Mininet["Mininet Core"] --> Containernet["Containernet Class"]
        Mininet --> Node["Node Base Class"]
        Node --> Host["Host Class"]
        Host --> Docker["Docker Class"]
        Mininet --> Link["Link Class"]
        Link --> TCLink["TCLink Class"]
    end
    
    subgraph "Testing Framework"
        TestBase["simpleTestTopology"] --> TestConnectivity["testContainernetConnectivity"]
        TestBase --> TestDynamic["testContainernetDynamicTopologies"]
        TestBase --> TestResources["testContainernetContainerResourceLimitAPI"]
    end
```

### Key Components

| Component | Description | Source Files |
|-----------|-------------|--------------|
| Containernet Class | Extends Mininet to support Docker containers | mininet/net.py |
| Docker Class | Extends Host class to support Docker containers | mininet/node.py |
| TCLink Class | Supports traffic control parameters for links | mininet/link.py |
| Testing Framework | Tests for various Containernet functionalities | mininet/test/ |

Sources: [mininet/test/test_containernet.py:5-11]()

## Testing Framework

Containernet uses a comprehensive testing framework to ensure functionality and prevent regressions. The tests cover various aspects including connectivity, dynamic topology changes, resource limits, and more.

### Test Structure

```mermaid
classDiagram
    class unittest.TestCase{
        +setUp()
        +tearDown()
    }
    
    class simpleTestTopology{
        +net
        +s[] switches
        +h[] hosts
        +d[] dockers
        +docker_cli
        +createNet()
        +startNet()
        +stopNet()
        +getDockerCli()
        +getContainernetContainers()
    }
    
    class testContainernetConnectivity{
        +testHostDocker()
        +testDockerDocker()
        +testHostSwtichDocker()
        +testDockerSwtichDocker()
        +testDockerMultipleInterfaces()
    }
    
    class testContainernetDynamicTopologies{
        +testSimpleAdd()
        +testSimpleRemove()
        +testFullyDynamic()
    }
    
    class testContainernetContainerResourceLimitAPI{
        +testCPUShare()
        +testCPULimitCFSBased()
        +testMemLimits()
        +testRuntimeCPULimitUpdate()
        +testRuntimeMemoryLimitUpdate()
    }
    
    unittest.TestCase <|-- simpleTestTopology
    simpleTestTopology <|-- testContainernetConnectivity
    simpleTestTopology <|-- testContainernetDynamicTopologies
    simpleTestTopology <|-- testContainernetContainerResourceLimitAPI
```

The `simpleTestTopology` class serves as a test helper that sets up basic Containernet topologies and provides utility methods. The specific test classes implement test cases for different features.

Sources: [mininet/test/test_containernet.py:59-105](), [mininet/test/test_containernet.py:139-248](), [mininet/test/test_containernet.py:280-420](), [mininet/test/test_containernet.py:481-622]()

### Running Tests

Tests can be run using pytest:

```bash
cd containernet
python -m pytest mininet/test/test_containernet.py
```

Individual test cases can be run with:

```bash
python -m pytest mininet/test/test_containernet.py::testContainernetConnectivity::testHostDocker
```

After each test, the cleanup process ensures that all Docker containers created by the test are removed:

```python
@staticmethod
def tearDown():
    cleanup()
    # make sure that all pending docker containers are killed
    with open(os.devnull, 'w') as devnull:
        subprocess.call(
            "docker rm -f $(docker ps --filter 'label=com.containernet' -a -q)",
            stdout=devnull,
            stderr=devnull,
            shell=True)
```

Sources: [mininet/test/test_containernet.py:116-129](), [mininet/test/test_containernet.py:726-740]()

## Logging System

Containernet uses a custom logging system that extends Python's standard logging module. Understanding this system is important for debugging and developing features.

```mermaid
classDiagram
    class Logger{
        +setLevel()
        +addHandler()
        +removeHandler()
        +debug()
        +info()
        +warning()
        +error()
        +critical()
    }
    
    class MininetLogger{
        +ch
        +setLogLevel()
        +output()
    }
    
    class StreamHandlerNoNewline{
        +emit()
    }
    
    Logger <|-- MininetLogger
    MininetLogger --> StreamHandlerNoNewline
```

The `MininetLogger` class adds a special `OUTPUT` level between `INFO` and `WARNING` and uses a custom stream handler that doesn't automatically add newlines, making the logger more suitable for interactive use.

Key components:
- `setLogLevel(levelname)`: Sets the logging level (`debug`, `info`, `output`, `warning`, `error`, `critical`)
- Helper functions: `info()`, `warn()`, `error()`, `debug()`, `output()`

Sources: [mininet/log.py:1-178]()

## Extending Containernet

There are several ways to extend Containernet with new functionality:

### 1. Creating New Node Types

To create a new node type, extend the existing classes:

```python
from mininet.node import Host

class MyCustomNode(Host):
    def __init__(self, name, **kwargs):
        Host.__init__(self, name, **kwargs)
        # Custom initialization
        
    def customMethod(self):
        # Implement custom functionality
```

### 2. Adding New Link Types

To create a custom link type, extend the existing link classes:

```python
from mininet.link import TCLink

class MyCustomLink(TCLink):
    def __init__(self, node1, node2, **kwargs):
        TCLink.__init__(self, node1, node2, **kwargs)
        # Custom link setup
```

### 3. Implementing New Topologies

Custom topologies can be created by extending the `Topo` class:

```python
from mininet.topo import Topo

class MyCustomTopo(Topo):
    def build(self, **_opts):
        # Add switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        
        # Add hosts
        h1 = self.addHost('h1')
        d1 = self.addDocker('d1', dimage="ubuntu:trusty")
        
        # Add links
        self.addLink(h1, s1)
        self.addLink(d1, s2)
        self.addLink(s1, s2)
```

## Development Best Practices

1. **Testing**: Always add tests for new functionality. The existing test classes provide examples of how to structure tests.

2. **Documentation**: Document new classes, methods, and functions using docstrings.

3. **Logging**: Use the Containernet logging system for messages:
   ```python
   from mininet.log import info, error, debug
   
   info('Creating network\n')
   error('Something went wrong\n')
   debug('Detailed debugging information\n')
   ```

4. **Compatibility**: Ensure compatibility with different Docker versions and Mininet features.

5. **Resource Cleanup**: Always clean up resources (containers, networks) when they're no longer needed.

Sources: [mininet/test/test_containernet.py:1-744](), [mininet/log.py:1-178]()

---

