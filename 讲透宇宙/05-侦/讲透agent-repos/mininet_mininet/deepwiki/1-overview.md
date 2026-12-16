<!-- source: DeepWiki mcp.deepwiki.com · repo mininet/mininet · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [README.md](README.md)

</details>



Mininet is a network emulator that creates realistic virtual networks on a single machine. This page provides a comprehensive introduction to Mininet's purpose, core architecture, and key capabilities, serving as a starting point for understanding the system.

For detailed information about installing Mininet, see [Installation](#1.2). For using Mininet via command line or Python API, see [Using Mininet](#3).

## What is Mininet?

Mininet enables rapid prototyping of Software Defined Networks (SDN) by emulating a complete network of hosts, links, and switches on a single computer. It creates a realistic virtual network that runs real kernel, switch and application code on a single machine.

Key advantages of Mininet include:

- **Rapid prototyping** - Create and test network designs quickly
- **Scalability** - Networks with hundreds of nodes can run on a single laptop
- **Realism** - Real Linux network stack and OpenFlow-enabled switches
- **Shareability** - Networks can be packaged into VM images for sharing
- **Interactive** - Direct interaction with virtual hosts and switches
- **Programmable** - Python API for custom network creation and automation

Sources: [README.md:10-21]()

## How Mininet Works

Mininet creates virtual networks using process-based virtualization and network namespaces, features available in recent Linux kernels.

### Diagram: Mininet Architecture

```mermaid
graph TD
    subgraph "Host Computer"
        subgraph "Mininet Network"
            H1["Host 1<br>(Process in Namespace)"]
            H2["Host 2<br>(Process in Namespace)"]
            S1["Software Switch<br>(OVS/Reference)"]
            C["SDN Controller<br>(Process)"]
            
            H1 <--> |"Virtual Ethernet Pair"| S1
            H2 <--> |"Virtual Ethernet Pair"| S1
            S1 <--> |"OpenFlow Protocol"| C
        end
        
        K["Linux Kernel<br>Network Stack"]
        
        H1 --- K
        H2 --- K
        S1 --- K
    end
```

In this architecture:
- **Hosts** are emulated as bash processes running in network namespaces
- **Switches** are software-based (like Open vSwitch or OpenFlow reference implementation)
- **Links** are virtual ethernet pairs in the Linux kernel
- **Controllers** manage switches via the OpenFlow protocol

Each host has its own private network interface and can only see its own processes, providing isolation similar to a real network.

Sources: [README.md:23-35]()

## Core Components

Mininet consists of several key Python modules that work together to create and manage virtual networks.

### Diagram: Core System Components

```mermaid
graph TD
    subgraph "Core Components"
        Net["net.py<br>Network Class"]
        Node["node.py<br>Node Base Class"]
        Link["link.py<br>Link Classes"]
        Topo["topo.py<br>Topology Classes"]
        Util["util.py<br>Utility Functions"]
    end
    
    subgraph "User Interface"
        MN["bin/mn<br>Command-line Tool"]
        CLI["cli.py<br>Interactive CLI"]
    end
    
    subgraph "Extension Systems"
        Cluster["cluster.py<br>Multi-server Support"]
        Examples["examples/<br>Sample Networks"]
    end
    
    Net --> Node
    Net --> Link
    Net --> Topo
    MN --> Net
    CLI --> Net
    Node --> Util
    Link --> Util
    Cluster --> Node
    Cluster --> Net
```

The core components of Mininet include:

1. **Network Class (`net.py`)**: Central class that creates and manages the network
2. **Node Classes (`node.py`)**: Base class and subclasses for hosts, switches, and controllers
3. **Link Classes (`link.py`)**: Establish connections between nodes
4. **Topology Classes (`topo.py`)**: Define network topologies (tree, linear, etc.)
5. **Utility Functions (`util.py`)**: Helper functions used throughout the system

The system can be accessed through either the command-line tool (`mn`) or programmatically via the Python API.

Sources: [README.md:39-50]()

## Network Element Hierarchy

Mininet implements network elements as a class hierarchy, allowing for customization and extension.

### Diagram: Element Class Hierarchy

```mermaid
classDiagram
    class Node {
        +name: string
        +intfs: dict
        +ports: dict
        +cmd()
        +sendCmd()
        +popen()
    }
    
    class Host {
        +IP()
        +MAC()
        +setIP()
        +setMAC()
    }
    
    class Switch {
        +dpid: string
        +start()
        +stop()
        +connected()
    }
    
    class Controller {
        +start()
        +stop()
        +checkListening()
    }
    
    class Link {
        +intf1: Intf
        +intf2: Intf
        +makeIntfPair()
        +delete()
    }
    
    class Intf {
        +name: string
        +node: Node
        +config()
        +setIP()
        +setMAC()
    }
    
    Node <|-- Host
    Node <|-- Switch
    Node <|-- Controller
    Node "1" *-- "many" Intf
    Link "1" *-- "2" Intf
```

This hierarchy shows:

- **Node**: Base class for all network entities
- **Host**: End systems that can run applications
- **Switch**: Network switching devices (typically OpenFlow-enabled)
- **Controller**: SDN controllers that manage switches
- **Link**: Connections between nodes
- **Intf**: Network interfaces attached to nodes

Each type can be extended with custom functionality, such as CPU-limited hosts or traffic-shaped links.

Sources: [README.md:51-69]()

## Usage Models

Mininet provides two primary ways to interact with the system:

### Command-Line Interface

The command-line launcher (`mn`) allows quick network creation with predefined topologies:

```
sudo mn --topo tree,depth=2,fanout=3 --switch ovs --controller ryu
```

Once a network is running, the interactive CLI provides commands for testing and debugging:

```
mininet> h1 ping h2
mininet> h1 iperf h2
mininet> pingall
```

### Python API

For more complex scenarios, the Python API provides programmatic control:

```python
from mininet.net import Mininet
from mininet.node import Controller, OVSSwitch
from mininet.topo import TreeTopo
from mininet.cli import CLI

# Create a tree topology
topo = TreeTopo(depth=2, fanout=3)

# Create a network based on that topology
net = Mininet(topo=topo, controller=Controller, switch=OVSSwitch)

# Start the network
net.start()

# Run the CLI
CLI(net)

# Clean up
net.stop()
```

For in-depth information on using Mininet through these interfaces, see [Command Line Interface](#3.1) and [Python API](#3.2).

Sources: [README.md:40-69]()

## Advanced Features

Mininet includes several advanced features that extend its capabilities:

1. **Parametrized Topologies**: Create complex network structures with simple parameters
2. **Performance Control**: Customize CPU, bandwidth, and delay settings
3. **Cluster Mode**: Distribute networks across multiple physical servers
4. **Custom Topologies**: Define your own network topologies
5. **Integration with External Controllers**: Use with popular SDN controllers

For more information on these advanced capabilities, see [Advanced Features](#4).

### Diagram: Usage Workflow

```mermaid
sequenceDiagram
    participant User
    participant mn as "mn CLI Tool"
    participant Topo as "Topology"
    participant Mininet as "Mininet Core"
    participant CLI as "Interactive CLI"
    
    User->>mn: Run with parameters
    mn->>Topo: Create topology
    Topo->>Mininet: Build network
    Mininet->>Mininet: Start network
    Mininet-->>CLI: Pass control
    CLI->>User: Interactive prompt
    
    User->>CLI: Run commands
    CLI->>Mininet: Execute
    Mininet-->>CLI: Return results
    CLI->>User: Display results
    
    User->>CLI: exit
    CLI->>Mininet: stop()
    Mininet->>Mininet: Cleanup
```

Sources: [README.md:100-137]()

## Python Support

As of Mininet 2.3.1b4, the system supports both Python 3 and Python 2. Both versions can be installed side by side, and the tool can be run explicitly with either Python version.

Sources: [README.md:71-86]()

## Summary

Mininet provides a powerful platform for network emulation, particularly for SDN research and development. Its process-based virtualization approach allows it to create realistic networks on a single machine, making it ideal for rapid prototyping, testing, and demonstrations.

The system's modular architecture, built around core concepts of nodes, links, and topologies, enables both simple command-line usage and extensive programmability via the Python API.

For more detailed information on specific aspects of Mininet, please refer to the other sections of this documentation.

Sources: [README.md:1-142](), [.github/workflows/run-tests.yaml:1-52]()

---

