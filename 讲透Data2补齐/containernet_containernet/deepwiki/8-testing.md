<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 8 Testing · fetched 2026-11-22 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [mininet/__init__.py](mininet/__init__.py)
- [mininet/test/test_containernet.py](mininet/test/test_containernet.py)

</details>



This page documents the testing framework for Containernet, including how tests are organized, how to run them, and how to create new tests. The testing framework helps ensure that Containernet's core functionality and Docker container integration work as expected.

## Overview of the Testing Framework

Containernet uses Python's `unittest` framework with some tests leveraging `pytest` for more advanced features. The test suite focuses on validating Docker container integration with Mininet's network emulation capabilities.

The testing system verifies several aspects of Containernet:
- Docker image building and management
- Network connectivity between containers
- Command execution inside containers
- Dynamic topology creation and modification
- Traffic control links with containers
- Resource limitation for containers (CPU, memory)
- Volume mounting and storage options

Sources: [mininet/test/test_containernet.py:1-12]()

## Test Organization

The Containernet test suite is organized into specialized test classes that focus on specific functionality areas:

```mermaid
classDiagram
    class "unittest.TestCase" {
        setUp()
        tearDown()
        assertTrue()
        assertEqual()
    }
    
    class "simpleTestTopology" {
        net: Containernet
        s[]: switches
        h[]: hosts
        d[]: dockers
        createNet()
        startNet()
        stopNet()
        getDockerCli()
        getContainernetContainers()
    }
    
    "unittest.TestCase" <|-- "simpleTestTopology"
    "unittest.TestCase" <|-- "testImageBuilding"
    "unittest.TestCase" <|-- "testCustomTopologies"
    "simpleTestTopology" <|-- "testContainernetConnectivity"
    "simpleTestTopology" <|-- "testContainernetDynamicTopologies"
    "simpleTestTopology" <|-- "testContainernetTCLinks"
    "simpleTestTopology" <|-- "testContainernetContainerResourceLimitAPI"
    "simpleTestTopology" <|-- "testContainernetVolumeAPI"
    "simpleTestTopology" <|-- "testContainernetContainerCommandExecution"
    "simpleTestTopology" <|-- "testContainernetContainerStorageOptAPI"
```

Sources: [mininet/test/test_containernet.py:23-680]()

## Test Categories

### Image Building Tests

Tests Docker image building capabilities within Containernet, verifying that images can be built from Dockerfiles provided at runtime.

Sources: [mininet/test/test_containernet.py:23-56]()

### Connectivity Tests

Validates basic network connectivity between different node types: containers to containers, hosts to containers, and containers connected via switches.

```mermaid
graph TD
    subgraph "Connectivity Test Topologies"
        T1["d1 -- h1"]
        T2["d1 -- d2"]
        T3["d1 -- s1 -- h1"]
        T4["d1 -- s1 -- d2"]
        T5["d1 -- s1 -- d2 -- s2 -- d3"]
    end
```

Sources: [mininet/test/test_containernet.py:139-248]()

### Command Execution Tests

Verifies that commands can be properly executed inside Docker containers through the Mininet API.

Sources: [mininet/test/test_containernet.py:252-276]()

### Dynamic Topology Tests

Tests the ability to add and remove Docker containers and links at runtime.

```mermaid
sequenceDiagram
    participant Net as "Containernet"
    participant D as "Docker Container"
    participant S as "Switch"
    
    Note over Net: Start with basic topology
    Net->>S: Create switch
    Net->>D: addDocker(new container)
    Net->>Net: addLink(container, switch)
    Note over Net: Network with new container
    
    Net->>Net: removeLink(container, switch)
    Net->>Net: removeDocker(container)
    Note over Net: Container removed from network
```

Sources: [mininet/test/test_containernet.py:280-420]()

### TC Link Tests

Tests Traffic Control (TC) link functionality with Docker containers, including custom delay and packet loss.

Sources: [mininet/test/test_containernet.py:424-477]()

### Resource Limit Tests

Validates the ability to set and update resource limits for Docker containers, including CPU shares, CPU period/quota, and memory limits.

Sources: [mininet/test/test_containernet.py:481-622]()

### Volume and Storage Tests

Tests volume mounting and storage options for Docker containers.

Sources: [mininet/test/test_containernet.py:626-680]()

### Custom Topology Tests

Tests specialized topology generators like TreeContainerNet.

Sources: [mininet/test/test_containernet.py:682-741]()

## Test Environment

### Setup and Teardown

Each test class implements `setUp()` and `tearDown()` methods to ensure a clean testing environment. The `tearDown()` method performs critical cleanup operations:

1. Calls Mininet's `cleanup()` function to remove any network components
2. Removes all Docker containers with the 'com.containernet' label
3. Removes all Docker networks with the 'com.containernet' label

These steps ensure tests don't interfere with each other and don't leave behind resources that could affect subsequent tests.

```mermaid
flowchart TD
    subgraph "Test Lifecycle"
        A["setUp()"] --> B["Test Execution"]
        B --> C["tearDown()"]
        C --> D["Run Mininet cleanup()"]
        D --> E["Remove Docker containers"]
        E --> F["Remove Docker networks"]
    end
```

Sources: [mininet/test/test_containernet.py:117-129](), [mininet/test/test_containernet.py:726-740]()

### Helper Class: simpleTestTopology

The `simpleTestTopology` class serves as a foundation for most test classes, providing common functionality:

- Creating basic network topologies with switches, hosts, and Docker containers
- Starting and stopping the network
- Accessing the Docker API
- Getting a list of Containernet-managed containers

This base class simplifies test implementation by handling repetitive setup tasks.

Sources: [mininet/test/test_containernet.py:59-135]()

## Running Tests

### Running All Tests

To run the complete test suite:

```bash
cd containernet
sudo pytest -v mininet/test/test_containernet.py
```

### Running Specific Tests

To run a specific test class:

```bash
sudo pytest -v mininet/test/test_containernet.py::testContainernetConnectivity
```

To run a specific test method:

```bash
sudo pytest -v mininet/test/test_containernet.py::testContainernetConnectivity::testHostDocker
```

## Writing New Tests

### Test Structure

New tests should follow this general structure:

1. Create a new test class that extends either `unittest.TestCase` or `simpleTestTopology`
2. Implement test methods that begin with 'test'
3. Set up the network with the specific configuration to test
4. Perform test assertions
5. Clean up after the test

### Example Test Pattern

```python
def testNewFeature(self):
    # Create network
    self.createNet(nswitches=1, nhosts=1, ndockers=1)
    
    # Set up links
    self.net.addLink(self.h[0], self.s[0])
    self.net.addLink(self.d[0], self.s[0])
    
    # Start the network
    self.startNet()
    
    # Perform test and assertions
    result = self.net.pingAll()
    self.assertTrue(result <= 0.0)
    
    # Stop the network
    self.stopNet()
```

### Test Utilities

Containernet provides several utilities to help with testing:

- `find_test_container()` - Locates example container directories
- `getDockerCli()` - Gets a Docker API client
- `getContainernetContainers()` - Lists all Containernet-managed containers

Sources: [mininet/test/test_containernet.py:13-20](), [mininet/test/test_containernet.py:107-135]()

## Special Testing Considerations

### Nested Docker Environments

Some tests are skipped when running in a nested Docker environment (Containernet running inside a Docker container), particularly resource limit tests that may not work properly in nested configurations.

The `@pytest.mark.skipif` decorator is used with the `CONTAINERNET_NESTED` environment variable to determine whether to skip these tests.

Sources: [mininet/test/test_containernet.py:559-561](), [mininet/test/test_containernet.py:592-594](), [mininet/test/test_containernet.py:692-694]()

### Storage Option Tests

Tests for storage options are skipped by default because they require specific filesystem configurations (XFS with pquota mount options).

Sources: [mininet/test/test_containernet.py:650-680]()

## Integration with Development Workflow

The test system is an essential part of the development workflow for Containernet. When implementing new features or fixing bugs, developers should:

1. Write tests that validate the new functionality
2. Ensure all existing tests pass with the changes
3. Use the test system to verify that changes don't break existing functionality

For more information about the development process, see the [Development](#9) page.

---

