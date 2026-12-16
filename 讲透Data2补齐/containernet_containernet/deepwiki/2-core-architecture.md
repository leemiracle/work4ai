<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/limit.py](examples/limit.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)

</details>



This page provides a technical overview of Containernet's core architecture, explaining the primary components and how they interact to enable container-based network emulation. For information about Docker integration specifically, see [Docker Integration](#2.2). For network and link configuration, see [Network and Link Management](#2.3).

## Core Architecture Overview

Containernet extends [Mininet](https://github.com/mininet/mininet) to provide Docker container support for network emulation. The core architecture follows a modular design pattern that enables clean separation between networking abstractions, node types, and the control interface.

```mermaid
graph TD
    subgraph "Core Architecture Components"
        Mininet["Mininet Class"] --> Network["Network Management"]
        Mininet --> Node["Node System"]
        Mininet --> Topo["Topology System"]
        Mininet --> CLI["Command Line Interface"]
        
        Node --> Host["Host Class"]
        Host --> Docker["Docker Class"]
        Node --> Switch["Switch Class"]
        Node --> Controller["Controller Class"]
    end
    
    Network --> Link["Link System"]
    Link --> TCLink["Traffic Control Link"]
    
    Topo --> TopoDefs["Topology Definitions"]
    TopoDefs --> LinearTopo["LinearTopo"]
    TopoDefs --> TreeTopo["TreeTopo"]
```

Sources: [mininet/net.py:125-192](), [mininet/node.py:79-127](), [mininet/node.py:709-712](), [mininet/node.py:714-950]()

## Class Hierarchy

The core architecture follows an inheritance-based model to establish specialization while maintaining a consistent interface for different components.

```mermaid
classDiagram
    class Node {
        +name
        +intfs
        +ports
        +cmd()
        +sendCmd()
        +waitOutput()
        +startShell()
        +configDefault()
    }
    
    class Host {
    }
    
    class Docker {
        +dimage
        +dcmd
        +resources
        +volumes
        +environment
        +build()
        +updateCpuLimit()
        +updateMemoryLimit()
    }
    
    class Mininet {
        +hosts
        +switches
        +controllers
        +links
        +topo
        +addHost()
        +addDocker()
        +addSwitch()
        +addController()
        +addLink()
        +start()
        +stop()
    }
    
    class Link {
        +intf1
        +intf2
        +makeIntfPair()
    }
    
    class TCLink {
        +bwCmds()
        +delayCmds()
    }
    
    class Topo {
        +addNode()
        +addHost()
        +addSwitch()
        +addLink()
    }
    
    Node <|-- Host
    Host <|-- Docker
    Link <|-- TCLink
```

Sources: [mininet/node.py:79-707](), [mininet/node.py:709-712](), [mininet/node.py:714-950](), [mininet/link.py:37-455](), [mininet/topo.py:102-355]()

## Key Components

### 1. Node System

The Node system is the foundation for all network entities in Containernet, providing a common interface for configuration and command execution.

#### Node Base Class

The `Node` class represents a network node that operates in a network namespace, with:
- Command execution via a shell interface
- Interface management
- Port management
- Configuration for network parameters

```
Node
├── name: identity for the node
├── intfs: mapping of port numbers to interfaces
├── ports: mapping of interfaces to port numbers
├── pid: process ID of the node's shell
└── Methods:
    ├── cmd(): run commands in the node's namespace
    ├── sendCmd(): send a command without waiting
    ├── waitOutput(): wait for command completion
    ├── addIntf(): add network interface
    ├── configDefault(): apply default configuration
    └── terminate(): clean up the node
```

Sources: [mininet/node.py:79-707]()

#### Host Class

The `Host` class extends `Node` to represent hosts in the network. It's a simple subclass in the base Mininet code:

```python
class Host(Node):
    "A host is simply a Node"
    pass
```

But it serves as the parent class for the Docker extension in Containernet.

Sources: [mininet/node.py:709-712]()

#### Docker Class

The `Docker` class extends `Host` to enable Docker container integration, providing:
- Container creation and management via Docker API
- Resource limitations (CPU, memory)
- Volume mounting
- Environment variable configuration
- Network interface management

Sources: [mininet/node.py:714-950]()

### 2. Network Management

The core `Mininet` class orchestrates the entire network emulation environment. It manages:

- Creation and configuration of nodes (hosts, switches, controllers)
- Link establishment between nodes
- Network startup and shutdown
- IP address allocation
- Command execution across nodes

```
Mininet
├── topo: network topology
├── hosts: list of host nodes
├── switches: list of switch nodes
├── controllers: list of controller nodes
├── links: list of links between nodes
├── nameToNode: mapping from names to node objects
└── Methods:
    ├── addHost(): add a host to the network
    ├── addSwitch(): add a switch to the network
    ├── addController(): add a controller to the network
    ├── addLink(): connect nodes with a link
    ├── configHosts(): configure all hosts
    ├── start(): start network components
    ├── stop(): stop network components
    └── build(): construct network from topology
```

Sources: [mininet/net.py:125-726]()

### 3. Link System

The Link system provides connection abstractions between nodes:

- `Intf`: Base interface class for network interfaces
- `TCIntf`: Extends interfaces with traffic control features (bandwidth, delay, loss)
- `Link`: Connects two nodes with a pair of virtual Ethernet interfaces

Links support optional features like:
- Bandwidth limitation
- Delay and jitter
- Packet loss simulation
- Queue size configuration

Sources: [mininet/link.py:37-387](), [mininet/util.py:226-324]()

### 4. Topology System

The Topology system defines network structures:

- `Topo`: Base class for network topologies
- Predefined topology classes (LinearTopo, TreeTopo, etc.)
- Custom topology support

```python
# Example of building a simple topology
topo = Topo()
h1 = topo.addHost('h1')
h2 = topo.addHost('h2')
s1 = topo.addSwitch('s1')
topo.addLink(h1, s1)
topo.addLink(h2, s1)
```

Sources: [mininet/topo.py:102-355]()

### 5. Command-Line Interface

The CLI provides an interactive interface to control the network:

- Command execution on nodes
- Network monitoring commands
- Utility commands (pingall, iperf)
- Python expression evaluation in network context

Sources: [mininet/cli.py:45-505]()

## Network Creation Workflow

The following diagram illustrates how the components interact during network creation and initialization:

```mermaid
sequenceDiagram
    participant User
    participant Mininet
    participant Topo
    participant Node
    participant Docker
    participant Link
    
    User->>Mininet: Create network with topo
    Mininet->>Mininet: build()
    Mininet->>Topo: Query nodes and links
    
    loop For each host
        Mininet->>Mininet: addHost()
        alt Docker container
            Mininet->>Docker: Create container
            Docker->>Docker: Pull/build image
            Docker->>Docker: Start container
        else Regular host
            Mininet->>Node: Create host
        end
    end
    
    loop For each switch
        Mininet->>Mininet: addSwitch()
    end
    
    loop For each link
        Mininet->>Mininet: addLink()
        Mininet->>Link: Create link
        Link->>Node: Add interfaces
    end
    
    Mininet->>Mininet: configHosts()
    User->>Mininet: start()
    
    Mininet->>Mininet: Start controllers
    Mininet->>Mininet: Start switches
    Mininet->>Docker: Execute container CMD/entrypoint
```

Sources: [mininet/net.py:587-653](), [mininet/node.py:714-946]()

## Resource Control and Limitations

A key feature of Containernet is the ability to apply resource limitations to containers:

### Container Resource Controls

| Resource | Control Mechanism | Class | Parameter |
|----------|-------------------|-------|-----------|
| CPU | CPU shares | Docker | cpu_shares |
| CPU | CPU period/quota | Docker | cpu_period, cpu_quota |
| CPU | CPUs (absolute) | Docker | cpus |
| Memory | Memory limit | Docker | mem_limit |
| Memory | Memory+swap limit | Docker | memswap_limit |
| Network | Traffic Control | TCLink | bw, delay, loss, jitter |

Sources: [mininet/node.py:726-772](), [mininet/link.py:243-301](), [examples/limit.py:15-56]()

## Design Principles

Containernet's core architecture demonstrates several key design patterns:

1. **Extension through inheritance**: Containernet extends Mininet's functionality through inheritance (Docker extends Host, which extends Node)

2. **Separation of concerns**: 
   - Node system handles process/container management
   - Link system handles connections 
   - Topology system defines network structure
   - CLI handles user interaction

3. **Pluggable components**: Different node types, link types, and topologies can be swapped without affecting the overall system

4. **Layered architecture**: The system builds abstractions on top of Linux networking primitives, using namespace isolation and virtual interfaces

5. **Network namespace isolation**: Each node operates in a separate network namespace for proper network isolation

Sources: [mininet/net.py:125-138](), [mininet/node.py:79-950](), [README.md:1-46]()

---

