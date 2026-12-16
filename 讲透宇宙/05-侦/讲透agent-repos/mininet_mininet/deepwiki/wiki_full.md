# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/util.py](mininet/util.py)

</details>



This document describes the core architectural components of Mininet and how they interact to create virtual networks. Mininet's architecture is designed to create scalable OpenFlow test networks using process-based virtualization and network namespaces. For information about installation, see [Installation](#1.2), and for details on using the completed networks, see [Using Mininet](#3).

## Overview of Core Components

Mininet's architecture is built around several key components that work together to create virtual networks:

```mermaid
graph TD
    subgraph "Core Components"
        Mininet["Mininet Class"]
        Node["Node Class"]
        Link["Link Class"]
        Intf["Interface Class"]
        Topo["Topology Class"]
    end

    subgraph "Node Types"
        Host["Host"]
        Switch["Switch"]
        Controller["Controller"]
    end

    subgraph "Infrastructure"
        NetNS["Network Namespaces"]
        VethPairs["Veth Pair Interfaces"]
        TC["Traffic Control"]
    end

    Mininet --> Node
    Mininet --> Link
    Mininet --> Topo
    Node --> Host
    Node --> Switch
    Node --> Controller
    Link --> Intf
    Link --> VethPairs
    Intf --> TC
    Host --> NetNS
    Switch --> NetNS
```

Sources: [mininet/net.py:114-178](mininet/net.py:114-178), [mininet/node.py:77-129](mininet/node.py:77-129), [mininet/link.py:36-67](mininet/link.py:36-67)

## Node Abstraction

At the core of Mininet is the `Node` class, which provides a virtual network node abstraction. A node is essentially a shell process running in a network namespace.

```mermaid
classDiagram
    class Node {
        +name: string
        +inNamespace: bool
        +intfs: dict
        +ports: dict
        +params: dict
        +startShell()
        +sendCmd()
        +cmd()
        +popen()
        +addIntf()
        +configDefault()
    }
    
    class Host {
        +IP()
        +MAC()
        +setDefaultRoute()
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
    }
    
    Node <|-- Host
    Node <|-- Switch
    Node <|-- Controller
```

Sources: [mininet/node.py:77-679](mininet/node.py:77-679), [mininet/node.py:680-682](mininet/node.py:680-682), [mininet/node.py:915-988](mininet/node.py:915-988)

The `Node` class provides several key functionalities:
- Shell process creation in a network namespace
- Command execution within the namespace
- Interface management
- Network configuration

Each node has a collection of interfaces (`intfs`) indexed by port number, and a reverse mapping (`ports`) from interfaces to port numbers.

### Host

Hosts are the simplest node type, essentially a basic `Node`. They can be extended with additional functionality like the `CPULimitedHost` class, which allows limiting CPU resources.

Sources: [mininet/node.py:680-682](mininet/node.py:680-682), [mininet/node.py:684-893](mininet/node.py:684-893)

### Switch

Switches forward packets between hosts. Mininet supports various switch implementations, including:
- `UserSwitch`: OpenFlow reference user-space switch
- `OVSSwitch`: Open vSwitch implementation
- `OVSBridge`: Ethernet bridge using Open vSwitch

Sources: [mininet/node.py:915-988](mininet/node.py:915-988)

### Controller

Controllers implement the OpenFlow control protocol to manage switches. Mininet includes several controller implementations:
- Default controller from the OpenFlow reference implementation
- `OVSController`: Open vSwitch test controller
- `RemoteController`: Interface to external OpenFlow controllers

## Network Management

The `Mininet` class is the central component that creates and manages the entire network. It handles the creation of hosts, switches, controllers, and the links between them.

```mermaid
sequenceDiagram
    participant User
    participant Mininet
    participant Topology
    participant Node
    participant Link
    
    User->>Mininet: __init__(topo, ...)
    Mininet->>Mininet: init()
    Note over Mininet: Ensure root access, fix resource limits
    
    User->>Mininet: build()
    Mininet->>Topology: buildFromTopo(topo)
    
    Mininet->>Mininet: addController()
    Mininet->>Mininet: addHost()
    Mininet->>Mininet: addSwitch()
    Mininet->>Mininet: addLink()
    
    Mininet->>Mininet: configHosts()
    
    User->>Mininet: start()
    Mininet->>Node: controller.start()
    Mininet->>Node: switch.start(controllers)
    Mininet->>Mininet: waitConnected()
    
    User->>Mininet: stop()
    Mininet->>Node: controller.stop()
    Mininet->>Link: link.stop()
    Mininet->>Node: switch.stop()
    Mininet->>Node: host.terminate()
```

Sources: [mininet/net.py:114-178](mininet/net.py:114-178), [mininet/net.py:505-517](mininet/net.py:505-517), [mininet/net.py:543-567](mininet/net.py:543-567), [mininet/net.py:568-606](mininet/net.py:568-606)

### Network Creation Process

1. **Initialization**: When a `Mininet` object is created, it initializes the system environment.
2. **Building**: The `build()` method constructs the network from a topology object.
3. **Starting**: The `start()` method launches controllers and switches.
4. **Testing**: Methods like `ping()` and `iperf()` facilitate network testing.
5. **Stopping**: The `stop()` method cleans up all network components.

The `Mininet` class internally maintains lists of hosts, switches, controllers, and links, along with a dictionary mapping names to nodes for easy access.

Sources: [mininet/net.py:114-178](mininet/net.py:114-178), [mininet/net.py:505-517](mininet/net.py:505-517)

## Links and Interfaces

Links in Mininet connect nodes using virtual Ethernet (veth) pairs. Each link creates two interfaces, one for each connected node.

```mermaid
graph TD
    subgraph "Link Creation"
        L["Link Object"]
        VE["makeIntfPair()"]
        I1["Intf Object 1"]
        I2["Intf Object 2"]
        N1["Node 1"]
        N2["Node 2"]
    end
    
    L -->|"creates"| VE
    VE -->|"creates veth pair"| I1
    VE -->|"creates veth pair"| I2
    I1 -->|"attached to"| N1
    I2 -->|"attached to"| N2
    L -->|"stores references"| I1
    L -->|"stores references"| I2
```

Sources: [mininet/link.py:408-521](mininet/link.py:408-521), [mininet/link.py:36-228](mininet/link.py:36-228)

### Interface Class Hierarchy

```mermaid
classDiagram
    class Intf {
        +name: string
        +node: Node
        +link: Link
        +mac: string
        +ip: string
        +prefixLen: int
        +setIP()
        +setMAC()
        +config()
    }
    
    class TCIntf {
        +bwCmds()
        +delayCmds()
        +tc()
        +config(bw, delay, loss, ...)
    }
    
    class OVSIntf {
        +ifconfig()
    }
    
    Intf <|-- TCIntf
    Intf <|-- OVSIntf
```

Sources: [mininet/link.py:36-228](mininet/link.py:36-228), [mininet/link.py:231-405](mininet/link.py:231-405), [mininet/link.py:524-533](mininet/link.py:524-533)

### Link Class Hierarchy

```mermaid
classDiagram
    class Link {
        +intf1: Intf
        +intf2: Intf
        +makeIntfPair()
        +intfName()
        +delete()
        +stop()
    }
    
    class TCLink {
        +__init__()
    }
    
    class OVSLink {
        +isPatchLink: bool
        +makeIntfPair()
    }
    
    Link <|-- TCLink
    Link <|-- OVSLink
```

Sources: [mininet/link.py:408-521](mininet/link.py:408-521), [mininet/link.py:562-567](mininet/link.py:562-567), [mininet/link.py:536-560](mininet/link.py:536-560)

The `Link` class creates a pair of veth interfaces and attaches them to the specified nodes. Specialized link classes include:

- `TCLink`: Adds traffic control capabilities (bandwidth, delay, loss)
- `OVSLink`: Creates patch links between Open vSwitch switches

## Network Namespaces and Process-Based Virtualization

Mininet uses Linux network namespaces to create isolated network environments for each node. This allows each node to have its own network stack, including interfaces, routing tables, and firewall rules.

```mermaid
graph TD
    subgraph "Host System"
        Root["Root Namespace"]
        NS1["Network Namespace 1"]
        NS2["Network Namespace 2"]
        NS3["Network Namespace 3"]
        
        VP1["Veth Pair 1"]
        VP2["Veth Pair 2"]
        
        H1["Host Process 1"]
        H2["Host Process 2"]
        SW["Switch Process"]
    end
    
    Root -->|"contains"| SW
    NS1 -->|"contains"| H1
    NS2 -->|"contains"| H2
    Root -->|"contains"| VP1
    Root -->|"contains"| VP2
    VP1 -->|"one end in"| NS1
    VP1 -->|"one end in"| Root
    VP2 -->|"one end in"| NS2
    VP2 -->|"one end in"| Root
```

Sources: [mininet/node.py:77-112](mininet/node.py:77-112), [mininet/node.py:140-189](mininet/node.py:140-189)

When a node is created in Mininet:

1. A network namespace is created (if `inNamespace=True`)
2. A shell process is started in that namespace
3. Commands are sent to the shell via pipes
4. Interfaces are moved into the namespace

This approach provides process isolation without the overhead of full virtualization.

Sources: [mininet/node.py:140-189](mininet/node.py:140-189)

## Startup Sequence

The following diagram illustrates the sequence of operations during Mininet network startup:

```mermaid
sequenceDiagram
    participant User
    participant MN as Mininet
    participant Node
    participant Link
    
    User->>MN: build()
    Note over MN: Create network from topology
    
    MN->>MN: addController()
    MN->>MN: addHost()
    MN->>MN: addSwitch()
    MN->>MN: addLink()
    MN->>MN: configHosts()
    
    User->>MN: start()
    MN->>Node: controller.start()
    Note over Node: Start controller process
    
    MN->>Node: switch.start(controllers)
    Note over Node: Start switch and connect to controllers
    
    opt Auto-connect wait
        MN->>MN: waitConnected()
        Note over MN: Wait for switches to connect to controllers
    end
    
    User->>MN: CLI(network)
    Note over MN: Interactive control
    
    User->>MN: stop()
    MN->>Node: controller.stop()
    MN->>Link: link.stop()
    MN->>Node: switch.stop()
    MN->>Node: host.terminate()
```

Sources: [mininet/net.py:505-517](mininet/net.py:505-517), [mininet/net.py:543-567](mininet/net.py:543-567), [mininet/net.py:568-606](mininet/net.py:568-606)

## Core API Structure

The table below summarizes the key classes and methods that form Mininet's core API:

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `Mininet` | `addHost()`, `addSwitch()`, `addController()`, `addLink()`, `start()`, `stop()` | Network creation and management |
| `Node` | `cmd()`, `sendCmd()`, `popen()`, `addIntf()` | Base class for network devices |
| `Host` | `IP()`, `MAC()`, `setDefaultRoute()` | End device representation |
| `Switch` | `start()`, `stop()`, `dpid`, `connected()` | Packet forwarding device |
| `Controller` | `start()`, `stop()` | OpenFlow controller management |
| `Link` | `intf1`, `intf2`, `delete()` | Connects two nodes |
| `Intf` | `setIP()`, `setMAC()`, `config()` | Network interface management |
| `TCIntf` | `config(bw, delay, loss, ...)` | Traffic-controlled interface |

Sources: [mininet/net.py:114-178](mininet/net.py:114-178), [mininet/node.py:77-129](mininet/node.py:77-129), [mininet/link.py:36-67](mininet/link.py:36-67)

## Data Flow

The following diagram shows how data flows through a Mininet network:

```mermaid
graph TD
    subgraph "Host 1 Namespace"
        H1["Host 1"]
        Intf1["Interface eth0"]
    end
    
    subgraph "Host 2 Namespace"
        H2["Host 2"]
        Intf2["Interface eth0"]
    end
    
    subgraph "Switch Namespace/Root"
        SW["Switch"]
        SWIntf1["Interface s1-eth1"]
        SWIntf2["Interface s1-eth2"]
    end
    
    H1 -->|"sends packet"| Intf1
    Intf1 -->|"veth pair"| SWIntf1
    SWIntf1 -->|"forwards"| SW
    SW -->|"forwards"| SWIntf2
    SWIntf2 -->|"veth pair"| Intf2
    Intf2 -->|"receives packet"| H2
```

Sources: [mininet/node.py:77-129](mininet/node.py:77-129), [mininet/link.py:408-521](mininet/link.py:408-521)

## Resource Management

Mininet provides mechanisms for managing system resources:

1. **CPU Limitation**: The `CPULimitedHost` class allows restricting CPU usage of hosts using Linux control groups (cgroups)
2. **Bandwidth Control**: `TCLink` and `TCIntf` enable bandwidth limiting and delay simulation using Linux traffic control (tc)
3. **Resource Limits**: The `fixLimits()` function adjusts system resource limits for better performance

Sources: [mininet/node.py:684-893](mininet/node.py:684-893), [mininet/link.py:231-405](mininet/link.py:231-405), [mininet/util.py:524-550](mininet/util.py:524-550)

## Conclusion

Mininet's core architecture provides a flexible and efficient framework for creating virtual networks. The design leverages Linux features like network namespaces and process-based virtualization to create realistic network emulations without the overhead of full virtualization.

The key components—nodes, links, interfaces, and the network management class—work together to provide a comprehensive platform for network experimentation and research.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [util/install.sh](util/install.sh)
- [util/vm/build.py](util/vm/build.py)
- [util/vm/install-mininet-vm.sh](util/vm/install-mininet-vm.sh)

</details>



This page documents the various methods for installing Mininet, a network emulator that creates virtual networks running real kernel, switch, and application code. For information about Mininet's core architecture and components, see [Core Architecture](#1.1).

## Installation Methods Overview

Mininet can be installed using one of the following methods, arranged from easiest to most flexible:

1. Pre-built VM image (recommended for beginners)
2. Ubuntu package installation (quick and simple)
3. Native installation from source (latest features and flexibility)
4. Creating your own Mininet VM (customizable VM environment)

## Installation Method Comparison

| Method | Advantages | Disadvantages | Best For |
|--------|------------|---------------|----------|
| Pre-built VM | No setup required, isolated environment | Resource overhead of VM | Beginners, teaching environments |
| Ubuntu Package | Simple installation | May be older version, limited to Ubuntu | Quick testing on Ubuntu systems |
| From Source | Latest features, customizable components | More complex installation | Development, advanced users |
| Custom VM | Customized environment | Requires VM creation | Custom teaching environments |

## Installation Methods in Detail

### 1. Pre-built VM Image

The easiest way to get started with Mininet is to download and run a pre-built VM:

1. Download a VM image from the [Mininet website](http://mininet.org/)
2. Import it into VirtualBox, VMware, or your preferred virtualization platform
3. Boot the VM and log in with username/password: `mininet/mininet`

Benefits of VM installation:
- Does not modify your native OS installation
- All dependencies pre-configured
- Isolated environment for experimentation

Sources: [INSTALL:15-31]()

### 2. Ubuntu Package Installation

For Ubuntu 16.04 and newer versions, install via apt:

```bash
sudo apt-get install mininet
```

Note: This may install an older version that might not support Python 3. For the latest version, install from source.

Sources: [INSTALL:32-41]()

### 3. Native Installation from Source

For the latest features or more control over installation components:

1. Clone the repository:
   ```bash
   git clone https://github.com/mininet/mininet.git
   ```

2. Run the installation script with appropriate options:
   ```bash
   cd mininet
   util/install.sh -fnv
   ```

Key installation options:
- `-n`: Install Mininet core and dependencies
- `-f`: Install OpenFlow reference implementation
- `-v`: Install Open vSwitch
- `-a`: Install all components (full installation)
- `-s <dir>`: Specify dependency source/build directory

Minimal installation example:
```bash
util/install.sh -nv  # Installs Mininet + Open vSwitch
```

After installation without a controller, use a switch that doesn't require one:
```bash
sudo mn --switch ovsbr --test pingall
```

Sources: [INSTALL:43-110](), [util/install.sh:845-877]()

#### Python Version Selection

Mininet supports both Python 3 and Python 2. By default, the installer uses the system's default Python. To specify a version:

```bash
# Install for Python 3 (recommended)
PYTHON=python3 util/install.sh -fnv

# Install for Python 2 
PYTHON=python2 util/install.sh -fnv

# Install for both Python versions
PYTHON=python2 util/install.sh -fnv
PYTHON=python3 util/install.sh -n
```

Whichever version was installed last will be the default for the `mn` command.

Sources: [INSTALL:111-131]()

### 4. Creating Your Own Mininet VM

Create a custom Ubuntu VM with Mininet installed:

```bash
wget https://raw.github.com/mininet/mininet/master/util/vm/install-mininet-vm.sh
bash install-mininet-vm.sh
```

This script installs Mininet for both Python 2 and Python 3, and performs VM configuration tasks.

Sources: [INSTALL:169-179](), [util/vm/install-mininet-vm.sh:1-50]()

## Installation Components

### Installation Script Options

The `util/install.sh` script supports numerous options for customizing your installation:

| Option | Description |
|--------|-------------|
| `-a` | Install all components (recommended for full setup) |
| `-b` | Install controller benchmark (oflops) |
| `-c` | Clean up after kernel installation |
| `-d` | Delete sensitive files from VM image |
| `-e` | Install Mininet documentation dependencies |
| `-f` | Install OpenFlow |
| `-h` | Print help message |
| `-i` | Install Indigo Virtual Switch |
| `-k` | Install new kernel if necessary |
| `-m` | Install Open vSwitch kernel module from source |
| `-n` | Install Mininet dependencies and core files |
| `-p` | Install POX OpenFlow Controller |
| `-r` | Remove existing Open vSwitch packages |
| `-s <dir>` | Place dependency source/build trees in directory |
| `-t` | Complete other Mininet VM setup tasks |
| `-v` | Install Open vSwitch |
| `-w` | Install OpenFlow Wireshark dissector |
| `-x` | Install NOX Classic OpenFlow controller |
| `-y` | Install Ryu Controller |
| `-0` | Install OpenFlow 1.0 versions (default) |
| `-3` | Install OpenFlow 1.3 versions |

Sources: [util/install.sh:845-876]()

### Verifying Installation

After installation, verify that Mininet works correctly:

```bash
sudo mn --test pingall
```

If the installation was successful, all hosts should be able to ping each other.

Sources: [INSTALL:109-110](), [INSTALL:179]()

## System Requirements and Support

### Supported Linux Distributions

The installation script detects and supports the following distributions:
- Ubuntu (primary support)
- Debian (including Raspbian)
- Fedora (experimental)
- RedHat Enterprise Server (experimental)
- SUSE Linux (experimental)

Sources: [util/install.sh:28-94]()

### System Requirements

Mininet requires:
- A Linux kernel with network namespace support enabled
- Compatible software switch (e.g., Open vSwitch or Linux bridge)
- Python, bash, ping, iperf, etc.
- Root privileges (required for network device access)

Sources: [INSTALL:188-198]()

## Installation Process Diagrams

### Mininet Installation Workflow

```mermaid
graph TD
    A["Installation Start"] --> B{"Choose Installation Method"}
    B -->|"Pre-built VM"| C["Download VM Image"]
    B -->|"Ubuntu Package"| D["apt-get install mininet"]
    B -->|"From Source"| E["Clone mininet/mininet Repository"]
    B -->|"Custom VM"| F["Run install-mininet-vm.sh"]
    
    E --> G["Run util/install.sh"]
    G --> H{"Select Components with Options"}
    
    H -->|"-n"| I["mn_deps()"]
    H -->|"-f"| J["of()"]
    H -->|"-v"| K["ovs()"]
    H -->|"-p"| L["pox()"]
    H -->|"-a"| M["all()"]
    
    I --> N["Install Mininet Core"]
    J --> O["Install OpenFlow"]
    K --> P["Install Open vSwitch"]
    L --> Q["Install POX Controller"]
    M --> R["Install All Components"]
    
    N --> S["Verify Installation"]
    O --> S
    P --> S
    Q --> S
    R --> S
    C --> S
    D --> S
    F --> S
    
    S --> T["sudo mn --test pingall"]
```

Sources: [util/install.sh:162-216](), [util/install.sh:766-791]()

### Installation Script Component Architecture

```mermaid
classDiagram
    class install_sh {
        +kernel()
        +mn_deps()
        +of()
        +of13()
        +ovs()
        +pox()
        +nox()
        +ryu()
        +install_wireshark()
        +cbench()
        +all()
    }
    
    class Distro_Detection {
        +DIST
        +RELEASE
        +CODENAME
        +ARCH
    }
    
    class MinimetCore {
        +mn command
        +Python API
        +Network emulation
    }
    
    class OpenFlow {
        +Reference implementation
        +OF 1.0 support
        +OF 1.3 support
    }
    
    class Virtualization {
        +Open vSwitch
        +Indigo Virtual Switch
        +Kernel modules
    }
    
    class Controllers {
        +POX
        +NOX
        +Ryu
    }
    
    class Utilities {
        +Wireshark dissector
        +cbench
        +oftest
    }
    
    Distro_Detection --> install_sh : informs
    install_sh --> MinimetCore : installs
    install_sh --> OpenFlow : installs
    install_sh --> Virtualization : installs
    install_sh --> Controllers : installs
    install_sh --> Utilities : installs
```

Sources: [util/install.sh:140-147](), [util/install.sh:162-216](), [util/install.sh:232-257](), [util/install.sh:420-473](), [util/install.sh:520-542](), [util/install.sh:627-631]()

## Custom VM Creation Process

When creating a custom Mininet VM using the `install-mininet-vm.sh` script, the following steps are performed:

1. Configure sudo access for the user
2. Set hostname to `mininet-vm`
3. Configure grub to use text mode instead of graphical boot
4. Install git and openssh-server
5. Clone the Mininet repository
6. Install Mininet for both Python 2 and Python 3
7. Run VM finalization (cleanup)

Sources: [util/vm/install-mininet-vm.sh:8-49]()

## Troubleshooting Installation

Common issues and solutions:

1. **Missing dependencies**: The installation script will attempt to install required dependencies, but may fail if your system has package conflicts. Try manually installing dependencies first.

2. **Python version issues**: If you encounter Python-related errors, try specifying the Python version explicitly with the `PYTHON` environment variable.

3. **Root permissions**: Most Mininet operations require root privileges. Use `sudo` when running Mininet commands.

4. **Kernel support**: If your kernel doesn't support network namespaces, you may need to install a new kernel with the `-k` option.

5. **Open vSwitch service**: If Open vSwitch fails to start, try reinstalling it with:
   ```bash
   util/install.sh -r  # Remove existing OVS
   util/install.sh -v  # Install OVS again
   ```

For more comprehensive troubleshooting, consult the [Mininet website](http://mininet.org/) or the mininet-discuss mailing list.

---

# Page: Network Components

# Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/util.py](mininet/util.py)

</details>



This page provides an overview of the key network elements in Mininet's architecture. It covers the fundamental building blocks used to create virtual network topologies, including nodes, links, and interfaces. For detailed information about specific node types, see [Nodes: Hosts, Switches, and Controllers](#2.1). For more information about link types and network interfaces, see [Links and Interfaces](#2.2).

## Core Network Component Architecture

Mininet creates software-defined networks by combining various network components that interact with each other. Understanding these components and their relationships is essential for effectively using and extending Mininet.

```mermaid
classDiagram
    class Node {
        +name: string
        +intfs: dict
        +ports: dict
        +cmd()
        +sendCmd()
        +defaultIntf()
    }
    
    class Host {
        +IP()
        +MAC()
        +setDefaultRoute()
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
        +IP()
        +port: int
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
        +link: Link
        +config()
        +setIP()
        +setMAC()
    }
    
    class Mininet {
        +hosts: list
        +switches: list
        +controllers: list
        +links: list
        +addHost()
        +addSwitch()
        +addController()
        +addLink()
    }
    
    Node <|-- Host
    Node <|-- Switch
    Node <|-- Controller
    Mininet "1" *-- "many" Node
    Mininet "1" *-- "many" Link
    Link "1" *-- "2" Intf
    Node "1" *-- "many" Intf
```

Sources:
- [mininet/node.py:77-679]()
- [mininet/link.py:36-134]()
- [mininet/link.py:408-522]()
- [mininet/net.py:114-179]()

## Nodes

Nodes are the primary building blocks in Mininet. A node is an abstraction of a network device that can run commands in its own namespace. The `Node` class serves as the foundation for all network devices in Mininet.

```mermaid
classDiagram
    class Node {
        +name: string
        +inNamespace: bool
        +intfs: dict
        +ports: dict
        +cmd(cmdstr)
        +sendCmd(cmdstr)
        +waitOutput()
        +config(mac, ip, defaultRoute)
        +connectionsTo(node)
    }
    
    class Host {
        +IP()
        +MAC()
        +setDefaultRoute()
    }
    
    class CPULimitedHost {
        +setCPUFrac(fraction)
        +setCPUs(cores)
        +cgroupSet()
    }
    
    class Switch {
        +dpid: string
        +start(controllers)
        +stop()
        +connected()
        +defaultDpid()
    }
    
    class OVSSwitch {
        +failMode: string
        +vsctl(cmdstr)
        +dpctl(cmdstr)
    }
    
    class UserSwitch {
        +dpctl(cmdstr)
    }
    
    class Controller {
        +port: int
        +start()
        +stop()
        +checkListening()
    }
    
    class RemoteController {
        +checkListening: bool
    }
    
    Node <|-- Host
    Node <|-- Switch
    Node <|-- Controller
    Host <|-- CPULimitedHost
    Switch <|-- OVSSwitch
    Switch <|-- UserSwitch
    Controller <|-- RemoteController
```

Sources:
- [mininet/node.py:77-679]()
- [mininet/node.py:680-682]()
- [mininet/node.py:684-893]()
- [mininet/node.py:915-989]()
- [mininet/node.py:991-1087]()
- [mininet/node.py:1090-1187]()

### Node Base Class

The `Node` class implements the basic functionality shared by all network elements:

- **Process-based virtualization**: Each node runs as a process in its own network namespace
- **Command execution**: Nodes can execute shell commands via the `cmd()` method
- **Interface management**: Nodes maintain collections of network interfaces
- **Configuration**: Methods for setting IP addresses, MAC addresses, and routing

Key methods of the Node class include:

| Method | Description |
|--------|-------------|
| `cmd(cmdstr)` | Run a command and return its output |
| `sendCmd(cmdstr)` | Send a command without waiting for completion |
| `waitOutput()` | Wait for command output to complete |
| `addIntf(intf)` | Add an interface to the node |
| `config(mac, ip, ...)` | Configure node parameters |
| `connectionsTo(node)` | Return interfaces connecting to another node |

Sources:
- [mininet/node.py:77-679]()

## Links and Interfaces

Links connect nodes together in a Mininet network. A link consists of two interfaces (one at each end) that are typically implemented as a virtual Ethernet (veth) pair.

```mermaid
classDiagram
    class Link {
        +intf1: Intf
        +intf2: Intf
        +makeIntfPair()
        +delete()
        +stop()
    }
    
    class Intf {
        +name: string
        +node: Node
        +link: Link
        +ip: string
        +mac: string
        +config()
        +setIP()
        +setMAC()
        +ifconfig()
    }
    
    class TCIntf {
        +bwCmds()
        +delayCmds()
        +config(bw, delay, loss)
    }
    
    class OVSIntf {
        +ifconfig()
    }
    
    class TCLink {
        +__init__()
    }
    
    class OVSLink {
        +isPatchLink: bool
        +makeIntfPair()
    }
    
    Link <|-- TCLink
    Link <|-- OVSLink
    Link "1" *-- "2" Intf
    Intf <|-- TCIntf
    Intf <|-- OVSIntf
    TCLink ..> TCIntf : uses
    OVSLink ..> OVSIntf : uses
```

Sources:
- [mininet/link.py:36-134]()
- [mininet/link.py:231-406]()
- [mininet/link.py:408-522]()
- [mininet/link.py:524-534]()
- [mininet/link.py:536-567]()

### Interface Classes

Interfaces are attached to nodes and serve as the endpoints of links. The basic interface class (`Intf`) provides methods for configuration, but specialized interfaces add additional functionality:

| Interface Class | Description |
|-----------------|-------------|
| `Intf` | Basic interface with configuration methods |
| `TCIntf` | Interface with traffic control (bandwidth, delay, loss) |
| `OVSIntf` | Interface for Open vSwitch patch links |

Sources:
- [mininet/link.py:36-228]()
- [mininet/link.py:231-406]()
- [mininet/link.py:524-534]()

### Link Classes

Links connect pairs of interfaces to join nodes. Different link types provide different features:

| Link Class | Description |
|------------|-------------|
| `Link` | Basic link that creates a veth pair between nodes |
| `TCLink` | Link with traffic control capabilities (bandwidth, delay, loss) |
| `OVSLink` | Specialized link for Open vSwitch connections |

Sources:
- [mininet/link.py:408-522]()
- [mininet/link.py:536-582]()

## Component Integration in Mininet

Mininet integrates all these components to create a complete network emulation environment. The `Mininet` class manages the creation and configuration of all network elements.

```mermaid
sequenceDiagram
    participant User
    participant Mininet as "Mininet Class"
    participant Nodes as "Node Classes"
    participant Links as "Link Classes"
    
    User->>Mininet: Create Mininet object
    User->>Mininet: addHost()
    Mininet->>Nodes: Create Host
    Nodes-->>Mininet: Return Host
    User->>Mininet: addSwitch()
    Mininet->>Nodes: Create Switch
    Nodes-->>Mininet: Return Switch
    User->>Mininet: addController()
    Mininet->>Nodes: Create Controller
    Nodes-->>Mininet: Return Controller
    User->>Mininet: addLink()
    Mininet->>Links: Create Link between nodes
    Links->>Nodes: Add interfaces to nodes
    Links-->>Mininet: Return Link
    User->>Mininet: start()
    Mininet->>Nodes: Start controllers
    Mininet->>Nodes: Start switches
    User->>Mininet: Interact with network (pingAll, etc.)
    Mininet->>Nodes: Execute commands on nodes
    User->>Mininet: stop()
    Mininet->>Nodes: Stop all nodes
    Mininet->>Links: Stop all links
```

Sources:
- [mininet/net.py:114-608]()
- [mininet/net.py:212-271]()
- [mininet/net.py:381-414]()
- [mininet/net.py:543-566]()
- [mininet/net.py:568-606]()

### Network Creation Process

The following diagram illustrates how Mininet creates a network from a topology:

```mermaid
graph TD
    A["Create Mininet object"] --> B["Build network"]
    B --> C["Add controllers"]
    B --> D["Add hosts"]
    B --> E["Add switches"]
    B --> F["Add links"]
    C --> G["Configure hosts"]
    D --> G
    E --> G
    F --> G
    G --> H["Start network"]
    H --> I["Start controllers"]
    I --> J["Start switches"]
    J --> K["Wait for connections"]
```

Sources:
- [mininet/net.py:452-518]()
- [mininet/net.py:543-566]()

## Network Address Management

Mininet automatically assigns IP and MAC addresses to hosts based on their position in the network:

```mermaid
graph TD
    subgraph "Address Assignment"
        A["Host created"] --> B["Assign IP from base subnet\n(default: 10.0.0.0/8)"]
        B --> C["Host h1 gets 10.0.0.1"]
        B --> D["Host h2 gets 10.0.0.2"]
        B --> E["Host h3 gets 10.0.0.3"]
        A --> F["Optional: Auto-generate MAC address\nfrom IP (autoSetMacs=True)"]
        F --> G["Optional: Configure static ARP entries\n(autoStaticArp=True)"]
    end
```

Sources:
- [mininet/net.py:212-235]()
- [mininet/net.py:536-542]()
- [mininet/util.py:375-414]()

## Command Flow in Mininet

Mininet's components work together to enable command execution within the network:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Mininet CLI"
    participant Host as "Host Node"
    participant Network as "Network"
    
    User->>CLI: Enter command (e.g., "h1 ping h2")
    CLI->>Host: Execute command on h1
    Host->>Network: Send packets to h2
    Network->>Host: Return response from h2
    Host-->>CLI: Return command output
    CLI-->>User: Display result
```

Sources:
- [mininet/node.py:298-396]()
- [mininet/net.py:608-770]()

## Summary

Mininet's network components work together to create a flexible and powerful network emulation environment:

- **Nodes** (Host, Switch, Controller) provide process-based virtualization for network elements
- **Interfaces** connect nodes to links and handle network configuration
- **Links** connect pairs of nodes and can model various network characteristics
- **Mininet** class integrates all components and provides methods for creating and interacting with the network

For more detailed information about specific node types and their capabilities, see [Nodes: Hosts, Switches, and Controllers](#2.1). For detailed information about links and interfaces, including traffic control settings, see [Links and Interfaces](#2.2).

Sources:
- [mininet/node.py:1-53]()
- [mininet/link.py:1-25]()
- [mininet/net.py:1-87]()

---

# Page: Nodes: Hosts, Switches, and Controllers

# Nodes: Hosts, Switches, and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)

</details>



This page provides a detailed explanation of the node types in Mininet and how they can be configured and used. Nodes are the fundamental building blocks for creating virtual networks in Mininet. There are three main types of nodes: hosts, switches, and controllers, each playing a specific role in the emulated network. For information about how these nodes are connected, see [Links and Interfaces](#2.2).

## Node Architecture Overview

In Mininet, all nodes share a common base class that provides the core functionality for executing commands, managing interfaces, and participating in the network. The specialized node types extend this base functionality to implement hosts, switches, and controllers.

```mermaid
classDiagram
    class Node {
        +name: string
        +inNamespace: bool
        +intfs: dict
        +ports: dict
        +cmd()
        +sendCmd()
        +popen()
        +setIP()
        +setMAC()
    }
    
    class Host {
        +IP()
        +MAC()
        +defaultIntf()
    }
    
    class CPULimitedHost {
        +setCPUFrac()
        +setCPUs()
        +cgroupSet()
    }
    
    class Switch {
        +dpid: string
        +start(controllers)
        +stop()
        +connected()
    }
    
    class UserSwitch {
        +dpctl()
        +dpopts: string
    }
    
    class OVSSwitch {
        +failMode: string
        +vsctl()
    }
    
    class OVSBridge {
        +stp: bool
    }
    
    class IVSSwitch {
        +verbose: bool
    }
    
    class Controller {
        +ip: string
        +port: int
        +protocol: string
        +start()
        +stop()
    }
    
    class OVSController {
    }
    
    class RemoteController {
        +checkListening()
    }
    
    class Ryu {
        +ryuArgs: string
    }
    
    Node <|-- Host
    Node <|-- Switch
    Node <|-- Controller
    Host <|-- CPULimitedHost
    Switch <|-- UserSwitch
    Switch <|-- OVSSwitch
    Switch <|-- IVSSwitch
    OVSSwitch <|-- OVSBridge
    Controller <|-- OVSController
    Controller <|-- RemoteController
    Controller <|-- Ryu
```

Sources: [mininet/node.py:77-679](). [mininet/node.py:680-893](). [mininet/node.py:915-1389](). [mininet/node.py:1416-1613]().

## Base Node Class

The `Node` class is the foundation for all node types in Mininet. It provides essential functionality for setting up a network namespace, running commands, and managing interfaces.

### Key Features of Base Node

A Node in Mininet is essentially a shell running in a separate network namespace. This encapsulation allows for complete separation between network components while sharing the underlying system kernel.

| Feature | Description |
|---------|-------------|
| Shell Process | Each node runs a shell process in a network namespace |
| Command Execution | Provides methods to run commands in the node's namespace |
| Interface Management | Add, remove, and configure network interfaces |
| ARP/Route Management | Set up ARP entries and routing tables |
| IP/MAC Configuration | Set and retrieve IP and MAC addresses |

Sources: [mininet/node.py:77-150](). [mininet/node.py:435-579]().

### Node Command Execution Model

The `Node` class implements a sophisticated command execution model that allows for running commands inside a node's network namespace.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Node as "Node"
    participant Shell as "Node Shell Process"
    participant System as "OS/Network Namespace"
    
    User->>Node: cmd("command")
    Node->>Node: sendCmd("command")
    Node->>Shell: Write command to stdin
    Node->>Node: waitOutput()
    Shell->>System: Execute in namespace
    System-->>Shell: Command output
    Shell-->>Node: Read output
    Node-->>User: Return output
    
    User->>Node: sendCmd("async_command")
    Node->>Shell: Write command to stdin
    Node-->>User: Return control
    User->>Node: monitor()
    Node->>Shell: Check for output
    Shell-->>Node: Return partial output
    Node-->>User: Return partial output
```

Sources: [mininet/node.py:298-390](). [mininet/node.py:141-287]().

### Key Methods for Working with Nodes

The `Node` class provides a rich API for working with nodes:

| Method | Purpose | Example |
|--------|---------|---------|
| `cmd(cmdstr)` | Execute command, wait for completion, return output | `node.cmd('ifconfig')` |
| `sendCmd(cmdstr)` | Send command without waiting for completion | `node.sendCmd('ping -c5 10.0.0.2')` |
| `monitor()` | Check for output from a background command | `output = node.monitor()` |
| `popen(*args, **kwargs)` | Create a Popen process in node's namespace | `proc = node.popen('python', 'server.py')` |
| `addIntf(intf, port=None)` | Add an interface to the node | `node.addIntf(intf1)` |
| `setIP(ip, prefixLen=8, intf=None)` | Set node's IP address | `node.setIP('10.0.0.1', 24)` |
| `setMAC(mac, intf=None)` | Set node's MAC address | `node.setMAC('00:00:00:00:00:01')` |
| `setARP(ip, mac)` | Add a static ARP entry | `node.setARP('10.0.0.2', '00:00:00:00:00:02')` |
| `setDefaultRoute(intf=None)` | Set the default route | `node.setDefaultRoute('dev h1-eth0')` |

Sources: [mininet/node.py:379-396](). [mininet/node.py:298-327](). [mininet/node.py:531-553]().

## Host Nodes

Hosts in Mininet represent end systems that can run applications and generate network traffic. They are the simplest type of nodes, essentially a `Node` with additional functionality for end-host behaviors.

### Types of Hosts

| Host Type | Description | Key Features |
|-----------|-------------|--------------|
| `Host` | Standard host | Basic end system functionality |
| `CPULimitedHost` | Host with CPU restrictions | Ability to limit CPU usage using CFS or RT scheduling |

Sources: [mininet/node.py:680-682](). [mininet/node.py:684-893]().

### CPU Limited Host

The `CPULimitedHost` extends the basic `Host` class with the ability to limit CPU usage, which is useful for simulating resource constraints:

| Method | Purpose | Example |
|--------|---------|---------|
| `setCPUFrac(f, sched='cfs')` | Set CPU bandwidth limit (fraction of total) | `host.setCPUFrac(0.5)` |
| `setCPUs(cores)` | Pin host to specific CPU cores | `host.setCPUs('0,1')` |

The CPU limiting is implemented using Linux's cgroups and provides two scheduling options:
- `cfs`: Completely Fair Scheduler (default) - suitable for most cases
- `rt`: Real-Time scheduler - for time-critical applications

Sources: [mininet/node.py:684-893]().

### Host Configuration

When hosts are created in a Mininet network, they can be configured with various parameters:

```python
# Example host creation with configuration parameters
h1 = net.addHost('h1', ip='10.0.0.1/8', mac='00:00:00:00:00:01', cores=0)

# Additional configuration can be applied after creation
h1.setIP('10.0.0.2/8')
h1.setMAC('00:00:00:00:00:02')
h1.setDefaultRoute('via 10.0.0.254')
```

Sources: [mininet/net.py:212-235]().

## Switch Nodes

Switches in Mininet are nodes that forward packets between hosts according to the controller's instructions (for OpenFlow switches) or other switching algorithms. There are several switch implementations available, each with different capabilities.

### Types of Switches

| Switch Type | Description | Controller Type | Key Features |
|-------------|-------------|-----------------|--------------|
| `UserSwitch` | OpenFlow reference implementation (user space) | Any OpenFlow controller | Reference correctness, simple |
| `OVSSwitch` | Open vSwitch (kernel space by default) | Any OpenFlow controller | High performance, feature-rich |
| `OVSBridge` | Ethernet bridge using Open vSwitch | None (standalone) | Layer 2 switching, STP support |
| `IVSSwitch` | Indigo Virtual Switch | Any OpenFlow controller | Alternative OpenFlow implementation |

Sources: [mininet/node.py:915-989](). [mininet/node.py:991-1088](). [mininet/node.py:1090-1319](). [mininet/node.py:1324-1343](). [mininet/node.py:1346-1413]().

### Switch Initialization and Configuration

Switches require specific configuration parameters depending on their type:

```mermaid
flowchart TB
    subgraph "Switch Creation"
        A["Create Switch Instance"]
        B["Configure dpid and Options"]
        C["Start Switch"]
        D["Connect to Controller(s)"]
        
        A --> B
        B --> C
        C --> D
    end
    
    subgraph "Switch Configuration Options"
        E["dpid: Datapath ID (identifier for OpenFlow)"]
        F["listenPort: Port for controller to connect"]
        G["inNamespace: Run in separate namespace?"]
        H["Switch-specific options (e.g. protocols, failMode)"]
        
        B --- E
        B --- F
        B --- G
        B --- H
    end
```

Sources: [mininet/node.py:922-932](). [mininet/node.py:1093-1114](). [mininet/net.py:255-271]().

### Key Switch Parameters

Each switch type has specific parameters that control its behavior:

| Parameter | Description | Applicable to | Default |
|-----------|-------------|---------------|---------|
| `dpid` | OpenFlow datapath ID (unique identifier) | All switches | Based on switch name |
| `listenPort` | Port to listen for OpenFlow connections | All switches | Assigned by Mininet |
| `failMode` | Behavior when disconnected from controller | OVSSwitch | 'secure' |
| `datapath` | User space or kernel mode | OVSSwitch | 'kernel' |
| `protocols` | OpenFlow protocol versions | OVSSwitch | OVS default |
| `stp` | Spanning Tree Protocol | OVSBridge | False |
| `dpopts` | Additional datapath options | UserSwitch | '--no-slicing' |

Sources: [mininet/node.py:922-932](). [mininet/node.py:996-1008](). [mininet/node.py:1093-1114]().

## Controller Nodes

Controllers in Mininet are nodes that run OpenFlow controller software to manage the switches. They determine how switches should handle packets by installing flow rules.

### Types of Controllers

| Controller Type | Description | Key Features |
|-----------------|-------------|--------------|
| `Controller` | Default controller (OpenFlow reference) | Basic OpenFlow functionality |
| `OVSController` | Open vSwitch controller | Simple learning switch |
| `Ryu` | Ryu OpenFlow controller | Python-based, extensible |
| `RemoteController` | External controller | Connect to any controller outside Mininet |

Sources: [mininet/node.py:1416-1493](). [mininet/node.py:1495-1507](). [mininet/node.py:1534-1547](). [mininet/node.py:1550-1596]().

### Controller Configuration

When creating a controller, several parameters can be specified:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `ip` | IP address to listen on | '127.0.0.1' |
| `port` | TCP port to listen on | 6653 |
| `protocol` | Connection protocol | 'tcp' |
| `command` | Controller command to run | 'controller' |
| `cargs` | Command arguments | 'ptcp:%d' |

Sources: [mininet/node.py:1420-1437](). [mininet/net.py:277-296]().

### Controller Startup Process

```mermaid
sequenceDiagram
    participant Mininet as "Mininet"
    participant Controller as "Controller"
    participant Switch as "Switch"
    
    Mininet->>Controller: start()
    Controller->>Controller: checkListening()
    Controller->>Controller: Launch controller process
    Mininet->>Switch: start(controllers)
    Switch->>Switch: Configure controller connections
    Switch->>Controller: Connect
    Mininet->>Mininet: waitConnected()
    Mininet->>Switch: Check connected()
    Switch->>Controller: Query connection status
    Controller-->>Switch: Connection status
    Switch-->>Mininet: Connected status
```

Sources: [mininet/node.py:1457-1466](). [mininet/net.py:544-566](). [mininet/node.py:1224-1258]().

## Remote Controller

The `RemoteController` class is especially important as it allows Mininet to connect to external controllers. This is commonly used in SDN experimentation and research, where you might have a controller running separately from Mininet.

```python
# Example of using a remote controller
from mininet.net import Mininet
from mininet.node import RemoteController

# Create a network with an external controller
net = Mininet(controller=RemoteController)
net.addController('c0', ip='192.168.1.100', port=6653)
```

Unlike other controller types, `RemoteController` does not actually start a controller process - it simply tells the switches where to connect.

Sources: [mininet/node.py:1550-1596]().

## Creating and Managing Nodes

Nodes are typically created through the Mininet API rather than directly instantiating the node classes.

### Node Creation in Mininet

```mermaid
flowchart TD
    A["Mininet Instance"] --> B["addHost(name, **params)"]
    A --> C["addSwitch(name, **params)"]
    A --> D["addController(name, **params)"]
    
    B --> E["Host Instance"]
    C --> F["Switch Instance"]
    D --> G["Controller Instance"]
    
    E --> H["Configured in Network"]
    F --> H
    G --> H
    
    H --> I["Links established between nodes\n(addLink method)"]
    I --> J["Network started\n(net.start())"]
```

Sources: [mininet/net.py:212-235](). [mininet/net.py:255-271](). [mininet/net.py:277-296](). [mininet/net.py:381-408]().

### Node Lifecycle

Each node in Mininet goes through a specific lifecycle:

1. **Creation**: Node object instantiated with basic parameters
2. **Configuration**: Network interfaces and parameters configured
3. **Startup**: Node processes started and inserted into network
4. **Operation**: Node performs its function in the network
5. **Shutdown**: Node processes terminated and resources cleaned up

Sources: [mininet/net.py:505-517](). [mininet/net.py:543-566](). [mininet/net.py:568-606]().

## Node Example Usage

Here's a complete example of creating and working with different node types in Mininet:

```python
from mininet.net import Mininet
from mininet.node import Host, OVSSwitch, RemoteController
from mininet.cli import CLI

# Create network with custom node types
net = Mininet(switch=OVSSwitch, controller=RemoteController)

# Add controller
c0 = net.addController('c0', ip='127.0.0.1', port=6653)

# Add switches
s1 = net.addSwitch('s1')
s2 = net.addSwitch('s2')

# Add hosts with custom parameters
h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01')
h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02')

# Connect the nodes
net.addLink(h1, s1)
net.addLink(h2, s2)
net.addLink(s1, s2)

# Start the network
net.start()

# Run commands on nodes
print(h1.cmd('ifconfig'))
print(s1.cmd('ovs-vsctl show'))

# Interact with network
CLI(net)

# Stop the network
net.stop()
```

## Node Implementation Details

### Node Communication Method

Nodes communicate with the Mininet control process through pipes connected to the node's shell. This allows commands to be sent to the node and output to be collected.

```mermaid
flowchart LR
    subgraph "Host OS"
        A["Mininet Process"]
        
        subgraph "Network Namespace 1"
            B["Node Shell Process"]
        end
        
        subgraph "Network Namespace 2"
            C["Node Shell Process"]
        end
        
        A <--"Pseudo-TTY\n(stdin/stdout pipes)"--> B
        A <--"Pseudo-TTY\n(stdin/stdout pipes)"--> C
    end
```

Sources: [mininet/node.py:141-187](). [mininet/node.py:243-287]().

### Network Namespace Management

Mininet uses Linux network namespaces to isolate nodes. When a node is created with `inNamespace=True` (the default for hosts), it runs in a separate network namespace with its own network stack.

A key tool in this process is `mnexec`, which is used to execute commands in network namespaces:

```
mnexec -n bash  # Start a bash shell in a new network namespace
```

This tool is used internally by Mininet when creating nodes.

Sources: [mininet/node.py:147-156](). [mininet/node.py:216-224]().

## Conclusion

Nodes in Mininet (Hosts, Switches, and Controllers) provide the essential building blocks for creating virtual networks. Each node type serves a specific role in the network:

- **Hosts** represent end systems that can run applications
- **Switches** forward packets between hosts according to controller instructions
- **Controllers** manage switches by installing flow rules

Understanding how these components work and interact is fundamental to creating and working with Mininet networks. The different implementations of each node type allow for flexibility in creating various network scenarios.

For more information about connecting these nodes, refer to [Links and Interfaces](#2.2), and for creating network topologies, see [Topologies](#2.3).

---

# Page: Links and Interfaces

# Links and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mininet/link.py](mininet/link.py)
- [mininet/util.py](mininet/util.py)

</details>



This page documents the link and interface abstractions in Mininet, which provide the virtual connections between network nodes. For information about nodes (hosts, switches, and controllers), see [Nodes: Hosts, Switches, and Controllers](#2.1).

## Overview

Mininet's network emulation is built around virtual Ethernet (veth) pairs that connect nodes in the virtual network topology. The link and interface system provides abstractions to create, configure, and manage these connections, allowing for realistic network emulation with features like bandwidth limits, delay, and packet loss.

The system follows a clear division of labor:
- **Nodes**: Know how to execute commands
- **Interfaces (Intfs)**: Know how to configure themselves
- **Links**: Know how to connect nodes together

Sources: [mininet/link.py:1-25]()

## Interface Classes

Interfaces represent network ports on nodes. Each node in Mininet (hosts, switches, controllers) can have multiple interfaces.

### Class Hierarchy

```mermaid
classDiagram
    class Intf {
        +name: string
        +node: Node
        +link: Link
        +mac: string
        +ip: string
        +prefixLen: int
        +params: dict
        +cmd()
        +setIP()
        +setMAC()
        +ifconfig()
        +isUp()
        +delete()
    }
    
    class TCIntf {
        +bwParamMax: int
        +bwCmds()
        +delayCmds()
        +tc()
        +config(bw, delay, jitter, loss, etc)
    }
    
    class OVSIntf {
        +ifconfig()
    }
    
    Intf <|-- TCIntf
    Intf <|-- OVSIntf
```

Sources: [mininet/link.py:36-226](), [mininet/link.py:231-406](), [mininet/link.py:524-533]()

### Base Interface (Intf)

The `Intf` class represents a basic network interface and provides methods to configure itself. Each interface has:
- A name (e.g., "h1-eth0")
- An owning node (the host, switch, or controller it belongs to)
- A parent link (the connection it's part of)
- Optional MAC and IP addresses

Key methods include:
- `setIP(ipstr, prefixLen)`: Set IP address and prefix length
- `setMAC(macstr)`: Set MAC address
- `isUp(setUp)`: Check if interface is up or bring it up
- `delete()`: Remove the interface

Sources: [mininet/link.py:36-226]()

### Traffic Control Interface (TCIntf)

The `TCIntf` class extends the base `Intf` class with traffic control capabilities using Linux's tc (traffic control) utility. This allows:
- Setting bandwidth limits
- Adding delay and jitter
- Simulating packet loss
- Configuring queue size

Configuration parameters include:
- `bw`: Bandwidth in Mbps
- `delay`: Transmission delay (e.g., '1ms')
- `jitter`: Jitter (e.g., '1ms')
- `loss`: Packet loss (e.g., '1%')
- `max_queue_size`: Maximum queue size

Sources: [mininet/link.py:231-406]()

### OVS Interface (OVSIntf)

A special interface type used for patch interfaces on Open vSwitch switches. These interfaces have limited configuration options as they are managed by OVS.

Sources: [mininet/link.py:524-533]()

## Link Classes

Links connect node interfaces together to form the network topology. Mininet provides several types of links for different requirements.

### Class Hierarchy

```mermaid
classDiagram
    class Link {
        +intf1: Intf
        +intf2: Intf
        +makeIntfPair()
        +intfName()
        +delete()
        +stop()
        +status()
    }
    
    class OVSLink {
        +isPatchLink: bool
        +makeIntfPair()
    }
    
    class TCLink {
        
    }
    
    class TCULink {
        
    }
    
    Link <|-- OVSLink
    Link <|-- TCLink
    TCLink <|-- TCULink
```

Sources: [mininet/link.py:408-522](), [mininet/link.py:536-567](), [mininet/link.py:562-582]()

### Basic Link (Link)

The `Link` class creates a veth pair connecting two nodes. It constructs and attaches an interface to each node. Key features:
- Creates two interfaces (one for each end of the link)
- Manages the lifecycle of the interfaces
- Provides methods to delete the link and check its status

Construction parameters:
- `node1`, `node2`: The two nodes to connect
- `port1`, `port2`: Port numbers (optional)
- `intfName1`, `intfName2`: Interface names (optional, defaults to node-ethN)
- `addr1`, `addr2`: MAC addresses (optional)
- `intf`: Default interface class (optional)
- `cls1`, `cls2`: Optional interface-specific constructors

Sources: [mininet/link.py:408-522]()

### OVS Link (OVSLink)

The `OVSLink` class creates special patch links between OVS switches. When both nodes are OVS switches, it creates a patch link instead of a veth pair. These links are managed by OVS rather than the kernel.

Note: The documentation warns that no more than ~64 OVS patch links should be used in a row due to performance limitations.

Sources: [mininet/link.py:536-560]()

### Traffic Control Links (TCLink and TCULink)

- `TCLink`: Uses `TCIntf` interfaces to enable bandwidth, delay, and loss control
- `TCULink`: A specialized version of `TCLink` optimized for UserSwitch with checksum offloading disabled to prevent performance issues

Sources: [mininet/link.py:562-582]()

## Creating and Configuring Links and Interfaces

### How Links are Created

When a link is created between two nodes, the following process occurs:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Link as "Link Class"
    participant makeIntfPair as "makeIntfPair()"
    participant Node1 as "Node 1"
    participant Node2 as "Node 2"
    participant Intf1 as "Interface 1"
    participant Intf2 as "Interface 2"
    
    App->>Link: Create Link(node1, node2, ...)
    Link->>makeIntfPair: Create veth pair
    makeIntfPair-->>Link: Return success
    Link->>Intf1: Create intf1(name, node1, ...)
    Intf1->>Node1: node1.addIntf(intf1)
    Link->>Intf2: Create intf2(name, node2, ...)
    Intf2->>Node2: node2.addIntf(intf2)
    Link-->>App: Return link object
```

Sources: [mininet/link.py:413-474](), [mininet/util.py:249-283]()

### Creating Virtual Ethernet Pairs

Mininet uses the `makeIntfPair` function to create veth pairs, which are virtual Ethernet devices that work in pairs - packets sent to one device are received by the other:

```
makeIntfPair(intf1, intf2, addr1, addr2, node1, node2, deleteIntfs)
```

This function:
1. Deletes any existing interfaces with the same names (if deleteIntfs=True)
2. Creates a new veth pair using the `ip link add` command
3. Moves one end of the pair to the namespace of node2 (if provided)

Sources: [mininet/util.py:249-283]()

### Moving Interfaces Between Namespaces

The `moveIntf` function moves interfaces between network namespaces, which is essential for assigning interfaces to nodes:

```
moveIntf(intf, dstNode, printError, retries, delaySecs)
```

This allows Mininet to place each interface in the correct node's network namespace.

Sources: [mininet/util.py:299-324]()

## Configuring Link Properties

### Bandwidth, Delay, and Loss Configuration

TCLinks allow for realistic network emulation by configuring:

| Parameter | Description | Example |
|-----------|-------------|---------|
| bw | Bandwidth (Mbps) | 10 |
| delay | Transmission delay | '5ms' |
| jitter | Delay variation | '2ms' |
| loss | Packet loss percentage | 1 |
| max_queue_size | Maximum queue size | 1000 |

Example usage in Python:
```python
net.addLink(node1, node2, cls=TCLink, bw=10, delay='5ms', loss=1)
```

The TCIntf class translates these parameters into appropriate tc (traffic control) commands:

```mermaid
flowchart TD
    A["TCLink Creation"] --> B["TCIntf Configuration"]
    B --> C1["Apply Bandwidth Limits\n(HTB/HFSC/TBF)"]
    B --> C2["Apply Delay/Jitter/Loss\n(netem)"]
    C1 --> D["Linux TC Subsystem"]
    C2 --> D
    D --> E["Network Traffic Shaping"]
```

Sources: [mininet/link.py:236-405]()

### Implementation of Traffic Control

When configuring a TCIntf, the following happens:

1. `bwCmds` generates tc commands to set bandwidth using one of these methods:
   - HTB (Hierarchical Token Bucket) - default
   - HFSC (Hierarchical Fair Service Curve)
   - TBF (Token Bucket Filter)

2. `delayCmds` generates tc commands to add delay, jitter, and loss using the netem (Network Emulator) module

3. These commands are executed on the interface, applying the desired network characteristics

For example, a bandwidth limit of 10Mbps and delay of 5ms would generate tc commands similar to:
```
tc qdisc add dev h1-eth0 root handle 5:0 htb default 1
tc class add dev h1-eth0 parent 5:0 classid 5:1 htb rate 10Mbit burst 15k
tc qdisc add dev h1-eth0 parent 5:1 handle 10: netem delay 5ms
```

Sources: [mininet/link.py:235-316]()

## IP and MAC Address Management

Interfaces can be configured with specific IP and MAC addresses. Mininet provides utility functions for IP and MAC address manipulation:

| Function | Description |
|----------|-------------|
| ipStr(ip) | Convert integer to IP address string |
| ipParse(ip) | Convert IP address string to integer |
| ipAdd(i, prefixLen, ipBaseNum) | Generate IP address from base and index |
| macColonHex(mac) | Convert integer to MAC address string |

Interface methods for address configuration:
- `setIP(ipstr, prefixLen)`: Set interface IP address
- `setMAC(macstr)`: Set interface MAC address

Sources: [mininet/util.py:361-414](), [mininet/link.py:76-96]()

## Common Link Types and Use Cases

| Link Type | Use Case | Example |
|-----------|----------|---------|
| Link | Basic connectivity between nodes | net.addLink(h1, s1) |
| TCLink | Testing with bandwidth limits and delay | net.addLink(h1, s1, cls=TCLink, bw=10, delay='5ms') |
| OVSLink | Efficient connections between OVS switches | net.addLink(s1, s2) # When using OVS switches |
| TCULink | Links for UserSwitch with proper checksum handling | net.addLink(h1, s1, cls=TCULink) |

Sources: [mininet/link.py:408-582]()

## Example: Creating a Network with Custom Links

Here's a visualization of how different link types might be used in a network:

```mermaid
graph TD
    h1["Host 1"] --- l1["TCLink (10Mbps, 5ms)"] --- s1["Switch 1"]
    h2["Host 2"] --- l2["TCLink (5Mbps, 10ms)"] --- s1
    s1 --- l3["OVSLink"] --- s2["Switch 2"]
    s2 --- l4["TCLink (100Mbps)"] --- h3["Host 3"]
    s2 --- l5["TCLink (100Mbps)"] --- h4["Host 4"]
```

This network demonstrates:
- TCLinks with different bandwidth and delay settings connecting hosts to switches
- An OVSLink optimizing the connection between two OVS switches
- Higher bandwidth links for hosts 3 and 4

Sources: [mininet/link.py:408-582]()

---

# Page: Topologies

# Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mininet/topo.py](mininet/topo.py)
- [mininet/topolib.py](mininet/topolib.py)

</details>



This document provides comprehensive information about network topologies in Mininet. Topologies define the structure of virtual networks by specifying how hosts, switches, and controllers are connected. For information about the network nodes themselves, see [Nodes: Hosts, Switches, and Controllers](#2.1), and for information about the links between them, see [Links and Interfaces](#2.2).

## 1. Topology System Overview

Mininet's topology system provides a framework for creating and manipulating network topologies. At its core is the `Topo` class, which serves as a base class for all topology definitions.

```mermaid
classDiagram
    class "Topo" {
        +g: MultiGraph
        +hopts: dict
        +sopts: dict
        +lopts: dict
        +ports: dict
        +build()
        +addNode()
        +addHost()
        +addSwitch()
        +addLink()
        +nodes()
        +switches()
        +hosts()
        +links()
    }
    
    class "MultiGraph" {
        +node: dict
        +edge: dict
        +add_node()
        +add_edge()
        +nodes()
        +edges()
    }
    
    class "SingleSwitchTopo" {
        +k: int
        +build(k)
    }
    
    class "LinearTopo" {
        +k: int
        +n: int
        +build(k, n)
    }
    
    class "TreeTopo" {
        +hostNum: int
        +switchNum: int
        +build(depth, fanout)
        +addTree()
    }
    
    class "TorusTopo" {
        +build(x, y, n)
    }
    
    "Topo" *-- "MultiGraph" : contains
    "Topo" <|-- "SingleSwitchTopo" : extends
    "Topo" <|-- "LinearTopo" : extends
    "Topo" <|-- "TreeTopo" : extends
    "Topo" <|-- "TorusTopo" : extends
```

Sources: [mininet/topo.py:102-289](), [mininet/topo.py:19-100](), [mininet/topolib.py:9-33](), [mininet/topolib.py:41-83]()

The `Topo` class maintains:
- A graph representation (`MultiGraph`) of the network
- Default options for hosts, switches, and links
- Port mappings between connected devices

## 2. Base Topology Class

The `Topo` class provides the foundation for creating all network topologies in Mininet. It includes methods for adding and querying network elements.

### 2.1 Core Methods

| Method | Description |
|--------|-------------|
| `addNode(name, **opts)` | Add a generic node to the topology |
| `addHost(name, **opts)` | Add a host to the topology |
| `addSwitch(name, **opts)` | Add a switch to the topology |
| `addLink(node1, node2, port1=None, port2=None, **opts)` | Connect two nodes |
| `build(*args, **params)` | Construct the topology (to be overridden by subclasses) |

The `build()` method is where the actual topology structure is defined in subclasses.

Sources: [mininet/topo.py:102-289]()

### 2.2 Query Methods

The `Topo` class also provides methods to query the topology structure:

| Method | Description |
|--------|-------------|
| `nodes(sort=True)` | Return all nodes in the topology |
| `hosts(sort=True)` | Return only host nodes |
| `switches(sort=True)` | Return only switch nodes |
| `links(sort=False, withKeys=False, withInfo=False)` | Return all links in the topology |
| `port(src, dst)` | Get port numbers between two nodes |
| `nodeInfo(name)` | Return metadata for a node |
| `linkInfo(src, dst, key=None)` | Return metadata for a link |

Sources: [mininet/topo.py:164-279]()

## 3. Built-in Topologies

Mininet provides several built-in topologies that can be used out of the box for common network configurations.

```mermaid
graph TB
    subgraph "Built-in Topologies"
        A["Topo"]
        B["SingleSwitchTopo"]
        C["MinimalTopo"]
        D["LinearTopo"]
        E["TreeTopo"]
        F["TorusTopo"]
        
        A --> B
        A --> D
        B --> C
        A --> E
        A --> F
    end
    
    subgraph "Examples"
        B1["s1"]
        B2["h1"] 
        B3["h2"]
        B4["h3"]
        
        D1["s1"] 
        D2["s2"]
        D3["s3"] 
        D4["h1"] 
        D5["h2"] 
        D6["h3"]
        
        E1["s1"]
        E2["s2"]
        E3["s3"]
        E4["h1"]
        E5["h2"]
        E6["h3"]
        E7["h4"]
    end
    
    B -.- B1
    B1 --- B2
    B1 --- B3
    B1 --- B4
    
    D -.- D1
    D1 --- D2
    D2 --- D3
    D1 --- D4
    D2 --- D5
    D3 --- D6
    
    E -.- E1
    E1 --- E2
    E1 --- E3
    E2 --- E4
    E2 --- E5
    E3 --- E6
    E3 --- E7
```

Sources: [mininet/topo.py:295-357](), [mininet/topolib.py:9-83]()

### 3.1 SingleSwitchTopo

The `SingleSwitchTopo` consists of a single switch connected to a specified number of hosts.

```python
# Example: Creating a SingleSwitchTopo with 5 hosts
topo = SingleSwitchTopo(k=5)
```

This creates a topology with one switch (`s1`) connected to five hosts (`h1` through `h5`).

Sources: [mininet/topo.py:295-305]()

### 3.2 MinimalTopo

The `MinimalTopo` is a simple case of `SingleSwitchTopo` with exactly two hosts.

```python
# Example: Creating a MinimalTopo
topo = MinimalTopo()
```

This creates a topology with one switch (`s1`) connected to two hosts (`h1` and `h2`).

Sources: [mininet/topo.py:323-326]()

### 3.3 LinearTopo

The `LinearTopo` creates a chain of switches, each with a specified number of hosts attached.

```python
# Example: Creating a LinearTopo with 3 switches and 2 hosts per switch
topo = LinearTopo(k=3, n=2)
```

This creates a topology with three switches (`s1`, `s2`, and `s3`) connected in a line. Each switch has two hosts connected to it, for a total of six hosts.

Sources: [mininet/topo.py:329-357]()

### 3.4 TreeTopo

The `TreeTopo` creates a tree-structured network with a specified depth and fanout.

```python
# Example: Creating a TreeTopo with depth 2 and fanout 2
topo = TreeTopo(depth=2, fanout=2)
```

This creates a tree with one root switch connecting to two switches, each of which connects to two hosts, for a total of four hosts.

Sources: [mininet/topolib.py:9-33]()

### 3.5 TorusTopo

The `TorusTopo` creates a 2D torus topology, which contains loops.

```python
# Example: Creating a 3×3 TorusTopo with 1 host per switch
topo = TorusTopo(x=3, y=3, n=1)
```

**Note:** This topology contains loops and requires a controller or switch that supports spanning tree protocol (STP).

Sources: [mininet/topolib.py:41-83]()

## 4. Creating Custom Topologies

Creating custom topologies involves extending the `Topo` class and implementing the `build()` method.

```mermaid
sequenceDiagram
    participant "User Code" as U
    participant "Topo" as T
    participant "MultiGraph" as G
    
    U->>T: Create custom topology
    Note over T: Extends Topo class
    U->>T: build(*args, **kwargs)
    T->>T: addSwitch("s1")
    T->>G: add_node("s1", isSwitch=True)
    T->>T: addHost("h1")
    T->>G: add_node("h1")
    T->>T: addLink("h1", "s1")
    T->>T: addPort("h1", "s1", None, None)
    T->>G: add_edge("h1", "s1", opts)
```

Sources: [mininet/topo.py:102-162]()

### 4.1 Custom Topology Example

Here's a simple example of creating a custom topology:

```python
from mininet.topo import Topo

class CustomTopo(Topo):
    "Custom topology with two switches and three hosts"
    
    def build(self):
        # Add switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        
        # Add hosts
        h1 = self.addHost('h1')
        h2 = self.addHost('h2')
        h3 = self.addHost('h3')
        
        # Add links
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s2)
        self.addLink(s1, s2)
```

This creates a topology with two switches, with two hosts connected to the first switch and one host connected to the second switch. The switches are connected to each other.

### 4.2 Adding Nodes with Custom Options

You can customize nodes by passing additional options:

```python
# Add a host with a specific IP
h1 = self.addHost('h1', ip='10.0.0.1/24')

# Add a switch with a specific datapath ID
s1 = self.addSwitch('s1', dpid='0000000000000001')
```

### 4.3 Adding Links with Custom Options

Similarly, links can be customized:

```python
# Add a link with bandwidth, delay, and loss rate
self.addLink(h1, s1, bw=10, delay='5ms', loss=2)
```

Note that using these parameters requires that you use the appropriate link class when creating your network (e.g., `TCLink`). For more information, see [Links and Interfaces](#2.2).

## 5. Working with Topology Information

Once a topology is created, you can access information about its components.

### 5.1 Accessing Nodes and Links

```python
# Get all nodes in the topology
all_nodes = topo.nodes()

# Get all host nodes
hosts = topo.hosts()

# Get all switch nodes
switches = topo.switches()

# Get all links
links = topo.links()
```

Sources: [mininet/topo.py:164-216]()

### 5.2 Accessing Port Information

```python
# Get the port connecting src to dst
src_port, dst_port = topo.port('s1', 'h1')
```

Sources: [mininet/topo.py:240-253]()

### 5.3 Using Topology with Mininet

Topologies are typically used to create a Mininet network:

```python
from mininet.net import Mininet
from mininet.topo import SingleSwitchTopo

# Create a topology
topo = SingleSwitchTopo(k=3)

# Create a network using the topology
net = Mininet(topo=topo)

# Start the network
net.start()
```

## 6. The MultiGraph Class

Under the hood, the `Topo` class uses `MultiGraph` to store the network structure. This is a lightweight implementation that replaces the dependency on NetworkX.

The `MultiGraph` class provides methods for:
- Adding nodes with attributes
- Adding edges with attributes and keys
- Iterating over nodes and edges
- Converting to other graph formats

Sources: [mininet/topo.py:19-100]()

## 7. Topology Creation Process

When creating a topology:

1. A `Topo` subclass is instantiated
2. The constructor calls the `build()` method with any provided arguments
3. `build()` uses `addHost()`, `addSwitch()`, and `addLink()` to create the network structure
4. The resulting topology can be used to create a Mininet network

```mermaid
flowchart TD
    A["Create Topo subclass"]
    B["Instantiate topology"]
    C["Call build() method"]
    D["Add hosts"]
    E["Add switches"]
    F["Add links"]
    G["Use with Mininet"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
```

Sources: [mininet/topo.py:105-118]()

---

# Page: Using Mininet

# Using Mininet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/mn](bin/mn)
- [mininet/cli.py](mininet/cli.py)
- [mininet/log.py](mininet/log.py)

</details>



This guide provides a comprehensive overview of how to use the Mininet network emulator in practice. It covers the primary methods of interacting with Mininet, including the command-line interface and basic operations. For more detailed information about specific interfaces, see [Command Line Interface](#3.1) and [Python API](#3.2).

## Basic Mininet Usage

Mininet provides two primary interfaces for user interaction:

1. The `mn` command-line tool for creating and starting networks
2. The interactive Mininet CLI for controlling a running network

```mermaid
sequenceDiagram
    participant User
    participant mn as "mn command (bin/mn)"
    participant Net as "Mininet Network"
    participant CLI as "Interactive CLI"
    
    User->>mn: "mn [options]"
    mn->>Net: "Create & configure network"
    mn->>Net: "Start network"
    Net-->>CLI: "Pass control"
    CLI->>User: "mininet> prompt"
    User->>CLI: "Enter commands"
    CLI->>Net: "Execute commands"
    Net-->>CLI: "Return results"
    CLI->>User: "Display output"
    User->>CLI: "exit"
    CLI->>Net: "Stop network"
    Net->>mn: "Cleanup"
    mn->>User: "Exit"
```

Sources: [bin/mn:326-430](), [mininet/cli.py:44-102]()

## Starting a Mininet Network

To start a Mininet network, use the `mn` command. The basic syntax is:

```
sudo mn [options]
```

Mininet requires root privileges to create virtual network interfaces and modify network settings, which is why `sudo` is required.

### Common Command Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `--topo` | Specify the network topology | `--topo single,3` (single switch with 3 hosts) |
| `--switch` | Specify the switch type | `--switch ovs` (Open vSwitch) |
| `--controller` | Specify the controller type | `--controller ref` (reference controller) |
| `--link` | Specify the link type | `--link tc` (with traffic control) |
| `--test` | Run built-in tests | `--test pingall` (test connectivity) |
| `--custom` | Load custom topology or settings | `--custom custom_topo.py` |
| `--nat` | Add NAT for external connectivity | `--nat` |
| `--xterm` | Start xterm for each node | `--xterm` |
| `--mac` | Automatically set host MACs | `--mac` |

Sources: [bin/mn:229-303]()

### Example: Starting a Simple Network

```
sudo mn --topo single,3 --switch ovs --controller ref
```

This creates a network with 3 hosts connected to a single Open vSwitch switch, managed by a reference controller.

```mermaid
graph TD
    C["c0 (Controller)"]
    S["s1 (Switch)"]
    H1["h1 (Host)"]
    H2["h2 (Host)"]
    H3["h3 (Host)"]
    
    C-->S
    S-->H1
    S-->H2
    S-->H3
```

Sources: [bin/mn:396-402]()

### Built-in Topologies

Mininet includes several built-in topologies that can be specified with the `--topo` option:

| Topology | Description | Command |
|----------|-------------|---------|
| `minimal` | Default: 1 switch connected to 2 hosts | `--topo minimal` |
| `single` | Single switch connected to n hosts | `--topo single,n` |
| `linear` | Linear sequence of n switches, each with 1 host | `--topo linear,n` |
| `tree` | Tree topology with specified depth and fanout | `--topo tree,depth,fanout` |
| `torus` | n×m torus topology | `--topo torus,n,m` |

Sources: [bin/mn:55-61]()

## Using the Mininet CLI

After starting a Mininet network, you'll be presented with the Mininet CLI prompt:

```
mininet>
```

This interactive interface allows you to control the network, run commands on nodes, and perform tests.

```mermaid
graph TD
    CLI["mininet> CLI"]
    
    subgraph "Node Commands"
        NC1["h1 command (run on host)"]
        NC2["s1 command (run on switch)"]
        NC3["c0 command (run on controller)"]
    end
    
    subgraph "Network Commands"
        NET1["net (show topology)"]
        NET2["nodes (list nodes)"]
        NET3["links (show links)"]
        NET4["dump (show all info)"]
    end
    
    subgraph "Testing Commands"
        TEST1["pingall (test connectivity)"]
        TEST2["iperf (test bandwidth)"]
    end
    
    subgraph "Control Commands"
        CTRL1["xterm h1 (open terminal)"]
        CTRL2["link s1 h1 down (control links)"]
        CTRL3["exit (quit mininet)"]
    end
    
    CLI-->NC1
    CLI-->NC2
    CLI-->NC3
    CLI-->NET1
    CLI-->NET2
    CLI-->NET3
    CLI-->NET4
    CLI-->TEST1
    CLI-->TEST2
    CLI-->CTRL1
    CLI-->CTRL2
    CLI-->CTRL3
```

Sources: [mininet/cli.py:134-151](), [mininet/cli.py:152-416]()

### Basic CLI Commands

| Command | Description |
|---------|-------------|
| `help` | Display available commands |
| `nodes` | List all nodes in the network |
| `net` | Display network connections |
| `dump` | Dump information about all nodes |
| `intfs` | Show network interfaces for each node |
| `links` | Report on network links |
| `exit` or `quit` | Exit the Mininet CLI |

Sources: [mininet/cli.py:159-173](), [mininet/cli.py:267-276](), [mininet/cli.py:320-332]()

### Running Commands on Nodes

The most common usage pattern is to specify a node name followed by a command:

```
mininet> h1 ifconfig
mininet> h1 ping -c 3 h2
mininet> s1 ovs-ofctl dump-flows s1
```

The CLI automatically substitutes node names with IP addresses when appropriate, so `h1 ping h2` will use the correct IP address for h2.

Sources: [mininet/cli.py:416-442]()

### Testing Network Connectivity

Mininet provides built-in commands for testing network connectivity and performance:

| Command | Description |
|---------|-------------|
| `pingall` | Test ping connectivity between all hosts |
| `pingpair` | Test ping connectivity between first two hosts |
| `iperf` | Run TCP bandwidth test between two hosts |
| `iperfudp` | Run UDP bandwidth test between two hosts |

Sources: [mininet/cli.py:209-266]()

Example usage:

```
mininet> pingall
*** Ping: testing ping reachability
h1 -> h2 h3 
h2 -> h1 h3 
h3 -> h1 h2 
*** Results: 0% dropped (6/6 received)
```

## Managing Network Elements

### Working with Links

You can control the status of links using the `link` command:

```
mininet> link s1 h1 down  # Disable the link between s1 and h1
mininet> link s1 h1 up    # Re-enable the link
```

Sources: [mininet/cli.py:278-287]()

### Working with Switches

You can start or stop switches using the `switch` command:

```
mininet> switch s1 stop  # Stop switch s1
mininet> switch s1 start # Start switch s1
```

Sources: [mininet/cli.py:390-410]()

### Opening Terminal Windows

You can open terminal windows (xterm) for nodes using:

```
mininet> xterm h1 h2  # Open xterm windows for h1 and h2
```

Sources: [mininet/cli.py:289-302]()

## Advanced CLI Features

### Python Commands

You can execute Python expressions and statements using the `py` and `px` commands:

```
mininet> py 'h1' in net        # Evaluate a Python expression
mininet> px print(net.topo)    # Execute a Python statement
```

Sources: [mininet/cli.py:181-206]()

### Running Scripts

You can run commands from a file using the `source` command:

```
mininet> source my_commands.txt
```

Sources: [mininet/cli.py:347-365]()

## Stopping and Cleaning Up

To exit Mininet and clean up:

```
mininet> exit
```

If Mininet doesn't exit cleanly or you need to clean up manually:

```
sudo mn -c
```

This command removes any Mininet runtime files and stops any processes associated with Mininet.

Sources: [bin/mn:337-339]()

## Logging and Output

Mininet uses different verbosity levels for logging:

| Level | Description |
|-------|-------------|
| `debug` | Detailed debugging information |
| `info` | General information messages |
| `output` | Command output (default) |
| `warning` | Warning messages |
| `error` | Error messages |

You can set the logging level with the `-v` option:

```
sudo mn -v info
```

Sources: [mininet/log.py:14-20](), [bin/mn:263-269]()

## Common Usage Examples

### Creating a Custom Topology and Running Tests

```
sudo mn --topo single,4 --test pingall
```

This creates a network with 4 hosts connected to a single switch and runs the pingall test to verify connectivity.

### Setting Custom Parameters

```
sudo mn --link tc,bw=10,delay=10ms
```

This creates a network with links limited to 10 Mbps bandwidth and 10ms delay.

### Using NAT for External Connectivity

```
sudo mn --nat
```

This adds Network Address Translation to allow hosts in the Mininet network to access external networks.

Sources: [bin/mn:280-287](), [bin/mn:404-409]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/mn](bin/mn)
- [mininet/cli.py](mininet/cli.py)
- [mininet/log.py](mininet/log.py)

</details>



This document provides a comprehensive guide to the Command Line Interface (CLI) in Mininet, covering both the `mn` command used to start Mininet and the interactive CLI that runs once a network is created. For information on using Mininet programmatically via its Python API, see [Python API](#3.2).

## Overview

Mininet provides two main interfaces for command-line interaction:

1. **The `mn` Command** - Used to start Mininet with specific topologies, switches, and controllers
2. **The Interactive CLI** - Used to interact with a running Mininet network

```mermaid
sequenceDiagram
    participant User
    participant mn as "mn Command"
    participant Mininet as "Mininet Network"
    participant InteractiveCLI as "Interactive CLI"
    participant Nodes as "Network Nodes"
    
    User->>mn: "mn --topo=single,3 --switch=ovs"
    mn->>Mininet: "Create and configure network"
    Mininet->>mn: "Network created"
    mn->>InteractiveCLI: "Pass control" 
    InteractiveCLI->>User: "mininet> prompt"
    
    User->>InteractiveCLI: "h1 ping h2"
    InteractiveCLI->>Nodes: "Execute command on h1"
    Nodes->>InteractiveCLI: "Return output"
    InteractiveCLI->>User: "Display ping results"
    
    User->>InteractiveCLI: "exit"
    InteractiveCLI->>Mininet: "Stop network"
    Mininet->>mn: "Cleanup"
    mn->>User: "Exit program"
```

Sources: [bin/mn:419-425](), [mininet/cli.py:47-70]()

## The `mn` Command

The `mn` command is used to start Mininet and create network topologies. It offers numerous command-line options for configuring the network.

### Basic Syntax

```
sudo mn [options]
```

The `mn` command must be run with `sudo` privileges since it creates virtual network devices.

### Main Options

| Option | Description | Example |
|--------|-------------|---------|
| `--topo` | Specify the network topology | `--topo=single,3` (single switch with 3 hosts) |
| `--switch` | Set the switch type | `--switch=ovs` (Open vSwitch) |
| `--controller` | Set the controller type | `--controller=remote,ip=127.0.0.1` |
| `--host` | Set the host type | `--host=cfs` (CPU limited host) |
| `--link` | Set the link type | `--link=tc` (traffic control links) |
| `--custom` | Load custom Python code | `--custom=mytopo.py` |
| `--test` | Run built-in tests | `--test=pingall` |
| `--mac` | Set MAC addresses automatically | |
| `--xterm` | Launch xterms for nodes | |
| `--ipbase` | Set IP subnet for hosts | `--ipbase=10.0.0.0/8` |

Sources: [bin/mn:228-302]()

### Built-in Topologies

Mininet includes several built-in topologies that can be specified with the `--topo` option:

```mermaid
graph TB
    subgraph "Built-in Topologies"
        minimal["minimal"]
        single["single,N"]
        linear["linear,N"]
        tree["tree,depth,fanout"]
        torus["torus,x,y"]
        reversed["reversed"]
    end
    
    topo["--topo option"] --> minimal
    topo --> single
    topo --> linear
    topo --> tree
    topo --> torus
    topo --> reversed
```

Sources: [bin/mn:55-61]()

### Example Usage

```
# Start Mininet with a single switch and 3 hosts
sudo mn --topo=single,3

# Use a linear topology with Open vSwitch
sudo mn --topo=linear,4 --switch=ovs

# Run with a remote controller
sudo mn --controller=remote,ip=192.168.1.1

# Run with a tree topology and test connectivity
sudo mn --topo=tree,2,2 --test=pingall
```

Sources: [bin/mn:1-13]()

## The Interactive CLI

Once Mininet starts, it presents an interactive command-line interface that allows you to interact with the emulated network.

### Basic Operations

The CLI prompt appears as:

```
mininet>
```

Commands generally fall into three categories:

1. **Built-in commands** - Commands implemented by the CLI itself
2. **Node commands** - Commands executed on specific nodes (format: `node command [args]`)
3. **Python commands** - Python code executed within the CLI

Sources: [mininet/cli.py:3-26](), [mininet/cli.py:134-151]()

### Node Commands

To run a command on a specific node, prefix the command with the node name:

```
mininet> h1 ifconfig
mininet> s1 ovs-ofctl dump-flows s1
mininet> h2 ping h3
```

The CLI automatically substitutes IP addresses for node names in the command, so `h2 ping h3` will use the correct IP address for h3.

Sources: [mininet/cli.py:416-442]()

### Built-in Commands

The Mininet CLI provides many built-in commands for network management and testing:

#### Network Information

| Command | Description |
|---------|-------------|
| `nodes` | List all nodes |
| `net` | Show network connections |
| `dump` | Display node information |
| `intfs` | Show node interfaces |
| `ports` | Show switch port mapping |
| `links` | Report on links status |

Sources: [mininet/cli.py:159-162](), [mininet/cli.py:168-170](), [mininet/cli.py:267-276](), [mininet/cli.py:385-388]()

#### Network Testing

| Command | Description |
|---------|-------------|
| `pingall` | Ping between all hosts |
| `pingpair` | Ping between first two hosts |
| `pingallfull` | Ping between all hosts with full output |
| `iperf` | Run iperf TCP test between two hosts |
| `iperfudp` | Run iperf UDP test between two hosts |

Sources: [mininet/cli.py:209-265]()

#### Network Management

| Command | Description |
|---------|-------------|
| `link node1 node2 up/down` | Enable/disable a link |
| `switch switch_name start/stop` | Start/stop a switch |
| `dpctl command [args]` | Run OpenFlow command on all switches |
| `wait` | Wait for switches to connect |

Sources: [mininet/cli.py:278-410](), [mininet/cli.py:412-414]()

#### Terminal Management

| Command | Description |
|---------|-------------|
| `xterm node1 [node2...]` | Open xterm for specified nodes |
| `gterm node1 [node2...]` | Open GNOME terminal for specified nodes |
| `x node [cmd args]` | Create an X11 tunnel to a node |
| `noecho cmd [args]` | Run an interactive command with echoing off |

Sources: [mininet/cli.py:289-345]()

#### Miscellaneous

| Command | Description |
|---------|-------------|
| `py expression` | Evaluate a Python expression |
| `px statement` | Execute a Python statement |
| `source file` | Run commands from a file |
| `time command` | Measure execution time of a command |
| `help` | Display command help |
| `exit` or `quit` | Exit Mininet |

Sources: [mininet/cli.py:177-207](), [mininet/cli.py:320-332](), [mininet/cli.py:347-366](), [mininet/cli.py:378-383]()

## CLI Architecture

The Mininet CLI is implemented using Python's `cmd` module and extends the `Cmd` class. This diagram shows the class structure and main components:

```mermaid
classDiagram
    class Cmd {
        +prompt: string
        +cmdloop()
        +onecmd(line)
        +emptyline()
        +default(line)
    }
    
    class CLI {
        +prompt: string = "mininet>"
        +mn: Mininet
        +locals: dict
        +run()
        +do_nodes()
        +do_net()
        +do_pingall()
        +do_iperf()
        +do_link()
        +default(line)
        +waitForNode(node)
    }
    
    Cmd <|-- CLI
    
    CLI --> "1" Mininet: "controls"
    CLI --> "*" Node: "runs commands on"
```

Sources: [mininet/cli.py:44-70](), [mininet/cli.py:102-115]()

## Scripting and Automation

The CLI supports several methods for automation and scripting:

### Script Files

You can create a file with CLI commands and run it with:

```
mininet> source script_file.txt
```

Sources: [mininet/cli.py:347-366]()

### Pre and Post Scripts

The `mn` command accepts `--pre` and `--post` options to specify CLI scripts to run before and after the interactive session:

```
sudo mn --pre=setup.txt --post=cleanup.txt
```

Sources: [bin/mn:273-276](), [bin/mn:414-425]()

### Batch Mode Testing

The `mn` command can run tests without starting the interactive CLI:

```
sudo mn --test=pingall
```

Available tests include: `pingall`, `pingpair`, `iperf`, `iperfudp`, `all`, and `none`.

Sources: [bin/mn:93-117](), [bin/mn:119-136](), [bin/mn:254-255]()

## Logging System

The Mininet CLI integrates with Mininet's logging system, which supports different verbosity levels:

| Level | Description |
|-------|-------------|
| `debug` | Detailed debugging information |
| `info` | General information messages |
| `output` | Command output (default) |
| `warning` | Warning messages |
| `error` | Error messages |

Set the logging level with:

```
sudo mn -v [level]
```

Sources: [mininet/log.py:8-20](), [bin/mn:263-266]()

## Custom Topologies and Extensions

The `--custom` option allows you to load Python modules that define custom topologies, switches, or other components:

```
sudo mn --custom=mytopo.py --topo=mytopo
```

The custom file should define Python classes or dictionaries that are added to Mininet's built-in options.

Sources: [bin/mn:174-212]()

## Integration with Cluster Mode

When using Mininet in cluster mode (`--cluster`), a special CLI called `ClusterCLI` is used instead of the standard CLI:

```mermaid
graph TD
    subgraph "CLI System"
        mininet_cli["mininet.cli.CLI"]
        cluster_cli["mininet.examples.clustercli.ClusterCLI"]
    end
    
    mn["mn command"] -->|"normal mode"| mininet_cli
    mn -->|"--cluster option"| cluster_cli
```

Sources: [bin/mn:389-389]()

## Conclusion

The Mininet Command Line Interface provides a powerful way to create, manage, and test software-defined networks. The combination of the `mn` command for network creation and the interactive CLI for network management offers flexibility for both simple experiments and complex networking scenarios.

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/topolib.py](mininet/topolib.py)

</details>



The Mininet Python API provides programmatic access to create, configure, and control virtual networks. This page documents how to use Mininet through its Python programming interface, enabling more complex and automated network scenarios than what the command line interface offers. For information about the CLI, see [Command Line Interface](#3.1).

## Overview

Mininet's Python API allows you to:
- Create virtual networks with custom topologies
- Add hosts, switches, and controllers programmatically
- Configure network properties like link bandwidth and delay
- Run commands on network nodes
- Test network connectivity and performance
- Build automation tools and network experiments

```mermaid
graph TD
    subgraph "API Entry Points"
        Mininet["Mininet Class (net.py)"]
        Topo["Topo Class (topo.py)"]
    end
    
    subgraph "Network Components"
        Node["Node (node.py)"]
        Host["Host (node.py)"]
        Switch["Switch (node.py)"]
        Controller["Controller (node.py)"]
        Link["Link (link.py)"]
    end
    
    User["Python Script"] --> Mininet
    User --> Topo
    
    Mininet --> Node
    Mininet --> Link
    Mininet --> Topo
    
    Node --> Host
    Node --> Switch
    Node --> Controller
```

Sources: [mininet/net.py:114-154](mininet/net.py:114-154), [mininet/node.py:77-189](mininet/node.py:77-189), [mininet/topo.py:102-124](mininet/topo.py:102-124)

## Core Classes

### The Mininet Class

The `Mininet` class is the primary entry point to create and manage virtual networks. It maintains collections of hosts, switches, links, and controllers, and provides methods to start, stop, and interact with the network.

```python
from mininet.net import Mininet
from mininet.topo import SingleSwitchTopo

# Create a network with a single switch and 3 hosts
topo = SingleSwitchTopo(k=3)
net = Mininet(topo)

# Start the network
net.start()

# Get references to hosts
h1, h2 = net.get('h1', 'h2')

# Run a command on a host
result = h1.cmd('ping -c1', h2.IP())
print(result)

# Stop the network
net.stop()
```

Key constructor parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| topo | Network topology | None |
| switch | Switch class | OVSKernelSwitch |
| host | Host class | Host |
| controller | Controller class | DefaultController |
| link | Link class | Link |
| ipBase | Base IP subnet | 10.0.0.0/8 |
| build | Build network at creation time | True |
| xterms | Open terminals for each node | False |
| cleanup | Clean up before creating | False |
| autoSetMacs | Set MAC addresses automatically | False |
| autoStaticArp | Set static ARP entries | False |

Sources: [mininet/net.py:114-179](mininet/net.py:114-179)

### The Topo Class

The `Topo` class defines network topologies as a graph of connected nodes. You can use it to create custom topologies by subclassing it and implementing the `build()` method.

```python
from mininet.topo import Topo

class MyTopo(Topo):
    def build(self):
        # Add two hosts
        h1 = self.addHost('h1')
        h2 = self.addHost('h2')
        
        # Add a switch
        s1 = self.addSwitch('s1')
        
        # Connect hosts to switch
        self.addLink(h1, s1)
        self.addLink(h2, s1)
```

Sources: [mininet/topo.py:102-124](mininet/topo.py:102-124)

## Creating and Manipulating Networks

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant MN as "Mininet"
    participant Topo as "Topo"
    participant Node as "Network Nodes"
    
    User->>Topo: Create topology
    alt Pre-defined topology
        User->>Topo: topo = SingleSwitchTopo(k=3)
    else Custom topology
        User->>Topo: topo = MyTopo()
    end
    User->>MN: net = Mininet(topo)
    
    User->>MN: net.start()
    MN->>MN: Start controllers
    MN->>MN: Start switches
    MN->>MN: Configure hosts
    
    User->>MN: h1, h2 = net.get('h1', 'h2')
    User->>Node: h1.cmd('ping -c1 10.0.0.2')
    
    User->>MN: net.pingAll()
    MN->>Node: Ping between all hosts
    Node-->>MN: Return results
    
    User->>MN: net.stop()
    MN->>MN: Stop controllers
    MN->>MN: Stop switches
    MN->>MN: Stop hosts
```

Sources: [mininet/net.py:543-606](mininet/net.py:543-606)

### Adding Network Elements

You can add network elements to a Mininet instance directly:

```python
from mininet.net import Mininet
from mininet.node import OVSSwitch, Controller

# Create an empty network
net = Mininet(switch=OVSSwitch)

# Add a controller
c0 = net.addController('c0')

# Add switches
s1 = net.addSwitch('s1')
s2 = net.addSwitch('s2')

# Add hosts
h1 = net.addHost('h1', ip='10.0.0.1')
h2 = net.addHost('h2', ip='10.0.0.2')
h3 = net.addHost('h3', ip='10.0.0.3')
h4 = net.addHost('h4', ip='10.0.0.4')

# Add links
net.addLink(h1, s1)
net.addLink(h2, s1)
net.addLink(h3, s2)
net.addLink(h4, s2)
net.addLink(s1, s2)
```

Sources: [mininet/net.py:212-414](mininet/net.py:212-414)

### Network Lookup Methods

Mininet instances provide several ways to access network elements:

```python
# Get a node by name
h1 = net.get('h1')

# Get multiple nodes
h1, h2, s1 = net.get('h1', 'h2', 's1')

# Dictionary-style lookup
h1 = net['h1']

# Iteration
for host in net.hosts:
    print(host.name, host.IP())

for switch in net.switches:
    print(switch.name, switch.dpid)
```

Sources: [mininet/net.py:330-374](mininet/net.py:330-374)

## Working with Network Nodes

The `Node` class is the base class for all network elements. It provides methods to run commands, configure interfaces, and manage the node's lifecycle.

### Node Hierarchy

```mermaid
classDiagram
    class Node {
        +name: string
        +intfs: dict
        +cmd(command)
        +sendCmd(command)
        +waitOutput()
        +popen(*args)
    }
    
    class Host {
        +IP(): string
        +MAC(): string
        +setDefaultRoute(intf)
    }
    
    class CPULimitedHost {
        +setCPUFrac(fraction)
        +setCPUs(cores)
    }
    
    class Switch {
        +dpid: string
        +start(controllers)
        +stop()
    }
    
    class OVSSwitch {
        +vsctl(*args)
    }
    
    class Controller {
        +start()
        +stop()
    }
    
    Node <|-- Host
    Node <|-- Switch
    Node <|-- Controller
    Host <|-- CPULimitedHost
    Switch <|-- OVSSwitch
```

Sources: [mininet/node.py:77-989](mininet/node.py:77-989)

### Running Commands on Nodes

You can run commands on nodes using the `cmd()` method:

```python
# Run a command and get the output
output = h1.cmd('ifconfig')

# Run a command and print the output in real-time
h1.cmdPrint('ping -c4 10.0.0.2')

# Run a command in the background
h1.sendCmd('python -m SimpleHTTPServer 80')

# Wait for a background command to complete
output = h1.waitOutput()
```

Nodes also provide the `popen()` method to run a command in a subprocess:

```python
# Run a command in a subprocess
proc = h1.popen('tcpdump -i h1-eth0')

# Later, terminate the process
proc.terminate()
```

Sources: [mininet/node.py:297-406](mininet/node.py:297-406)

### Node Configuration

Nodes provide methods to configure their interfaces:

```python
# Set IP address
h1.setIP('192.168.1.1/24')

# Set MAC address
h1.setMAC('00:00:00:00:00:01')

# Set default route
h1.setDefaultRoute('via 192.168.1.254')

# Get IP address
ip = h1.IP()

# Get MAC address
mac = h1.MAC()
```

Sources: [mininet/node.py:556-582](mininet/node.py:556-582)

## Defining Network Topologies

Mininet provides built-in topology classes and allows you to create custom topologies by subclassing the `Topo` class.

### Built-in Topologies

```mermaid
graph TD
    subgraph "Basic Topologies"
        Single["SingleSwitchTopo
        (One switch, multiple hosts)"]
        Linear["LinearTopo
        (Chain of switches with hosts)"]
        Tree["TreeTopo
        (Tree of switches with hosts at leaves)"]
        Torus["TorusTopo
        (2D grid with wraparound)"]
    end
    
    Topo["`Topo
    (Base class)`"] --> Single
    Topo --> Linear
    Topo --> Tree
    Topo --> Torus
```

Sources: [mininet/topo.py:295-357](mininet/topo.py:295-357), [mininet/topolib.py:9-83](mininet/topolib.py:9-83)

Example usage:

```python
from mininet.topo import SingleSwitchTopo, LinearTopo
from mininet.topolib import TreeTopo

# Single switch with 4 hosts
single_topo = SingleSwitchTopo(k=4)

# Linear topology with 3 switches, 2 hosts per switch
linear_topo = LinearTopo(k=3, n=2)

# Tree topology with depth 2, fanout 3
tree_topo = TreeTopo(depth=2, fanout=3)
```

### Custom Topologies

To create a custom topology, subclass `Topo` and implement the `build()` method:

```python
from mininet.topo import Topo

class RingTopo(Topo):
    "Ring topology with a specified number of nodes"
    
    def build(self, n=4):
        # Create n switches in a ring
        switches = []
        for i in range(n):
            switch = self.addSwitch(f's{i+1}')
            # Add a host to each switch
            host = self.addHost(f'h{i+1}')
            self.addLink(host, switch)
            switches.append(switch)
        
        # Connect switches in a ring
        for i in range(n):
            self.addLink(switches[i], switches[(i+1) % n])
```

Sources: [mininet/topo.py:102-124](mininet/topo.py:102-124)

## Testing and Diagnostics

Mininet provides several built-in methods for testing network connectivity and performance.

### Connectivity Testing

```python
# Ping between two specific hosts
net.ping([h1, h2])

# Ping between all hosts
net.pingAll()

# Ping between first two hosts in the network
net.pingPair()

# Get more detailed ping statistics
net.pingFull()
```

Sources: [mininet/net.py:658-786](mininet/net.py:658-786)

### Performance Testing

```python
# Run iperf test between two hosts
bw = net.iperf([h1, h4])

# Run iperf with custom parameters
bw = net.iperf([h1, h4], l4Type='UDP', udpBw='100M', seconds=10)
```

Sources: [mininet/net.py:812-864](mininet/net.py:812-864)

## Complete Examples

### Creating a Simple Network

```python
from mininet.net import Mininet
from mininet.node import Controller
from mininet.topo import SingleSwitchTopo
from mininet.log import setLogLevel
from mininet.cli import CLI

def testNetwork():
    # Create a network with a single switch and 3 hosts
    topo = SingleSwitchTopo(k=3)
    net = Mininet(topo=topo, controller=Controller)
    
    # Start the network
    net.start()
    
    # Run a ping test between all hosts
    print("Testing network connectivity")
    net.pingAll()
    
    # Run a bandwidth test between h1 and h3
    h1, h3 = net.get('h1', 'h3')
    print("Testing bandwidth between h1 and h3")
    net.iperf((h1, h3))
    
    # Drop into the CLI
    CLI(net)
    
    # Stop the network
    net.stop()

if __name__ == '__main__':
    # Set log level
    setLogLevel('info')
    
    # Run the test
    testNetwork()
```

### Creating a Custom Topology

```python
from mininet.net import Mininet
from mininet.node import Controller, OVSSwitch
from mininet.topo import Topo
from mininet.log import setLogLevel
from mininet.cli import CLI

class CustomTopo(Topo):
    "Custom topology with two separate subnets connected by a router"
    
    def build(self):
        # Add switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        
        # Add hosts to first subnet (10.0.1.0/24)
        h1 = self.addHost('h1', ip='10.0.1.1/24')
        h2 = self.addHost('h2', ip='10.0.1.2/24')
        
        # Add hosts to second subnet (10.0.2.0/24)
        h3 = self.addHost('h3', ip='10.0.2.1/24')
        h4 = self.addHost('h4', ip='10.0.2.2/24')
        
        # Connect hosts to switches
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s2)
        self.addLink(h4, s2)
        
        # Connect the switches
        self.addLink(s1, s2)

def testCustomTopo():
    "Create and test a custom topology"
    topo = CustomTopo()
    net = Mininet(topo=topo, controller=Controller, switch=OVSSwitch)
    
    net.start()
    
    # Configure a router to connect the subnets
    net['s1'].cmd('sysctl -w net.ipv4.ip_forward=1')
    
    # Add routing for hosts in subnet 1
    net['h1'].cmd('ip route add 10.0.2.0/24 via 10.0.1.254')
    net['h2'].cmd('ip route add 10.0.2.0/24 via 10.0.1.254')
    
    # Add routing for hosts in subnet 2
    net['h3'].cmd('ip route add 10.0.1.0/24 via 10.0.2.254')
    net['h4'].cmd('ip route add 10.0.1.0/24 via 10.0.2.254')
    
    # Test connectivity
    print("Ping test between h1 and h3 (different subnets):")
    print(net['h1'].cmd('ping -c3 10.0.2.1'))
    
    # Drop into CLI
    CLI(net)
    
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    testCustomTopo()
```

## Advanced Features

### Using Custom Node Classes

You can create custom node classes by extending the base classes:

```python
from mininet.node import Host

class WebHost(Host):
    "Host that runs a web server"
    
    def config(self, **params):
        # Configure the host
        Host.config(self, **params)
        
        # Start a web server
        self.cmd('python -m SimpleHTTPServer 80 &')
    
    def terminate(self):
        # Stop the web server
        self.cmd('kill %python')
        
        # Clean up
        Host.terminate(self)

# Use the custom host class
net = Mininet()
web = net.addHost('web', cls=WebHost)
```

Sources: [mininet/node.py:610-633](mininet/node.py:610-633)

### Resource Limitations

You can limit CPU and bandwidth resources for hosts:

```python
from mininet.node import CPULimitedHost
from mininet.link import TCLink

# Network with CPU limits and bandwidth constraints
net = Mininet(host=CPULimitedHost, link=TCLink)

# Add hosts with CPU limits
h1 = net.addHost('h1', cpu=0.5)  # 50% CPU limit
h2 = net.addHost('h2', cpu=0.3)  # 30% CPU limit

# Add a switch
s1 = net.addSwitch('s1')

# Add bandwidth-limited links
net.addLink(h1, s1, bw=10)    # 10 Mbps link
net.addLink(h2, s1, bw=5)     # 5 Mbps link with 10ms delay and 2% loss
```

Sources: [mininet/node.py:684-893](mininet/node.py:684-893)

## Conclusion

The Mininet Python API provides a powerful and flexible way to create, configure, and control virtual networks. By combining the core classes (`Mininet`, `Topo`, `Node`, etc.) with custom logic, you can build complex network simulations and experiments.

For more advanced features, consider exploring:

- Network Address Translation (NAT) for external connectivity
- Integration with external SDN controllers
- Custom link and interface classes for specialized network behavior
- Cluster mode for distributed simulation

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/consoles.py](examples/consoles.py)
- [examples/controllers2.py](examples/controllers2.py)
- [examples/cpu.py](examples/cpu.py)
- [examples/linearbandwidth.py](examples/linearbandwidth.py)
- [examples/linuxrouter.py](examples/linuxrouter.py)
- [examples/miniedit.py](examples/miniedit.py)
- [examples/mobility.py](examples/mobility.py)
- [examples/numberedports.py](examples/numberedports.py)
- [examples/popen.py](examples/popen.py)
- [examples/popenpoll.py](examples/popenpoll.py)
- [examples/scratchnet.py](examples/scratchnet.py)
- [examples/scratchnetuser.py](examples/scratchnetuser.py)

</details>



This document provides practical examples that demonstrate Mininet's capabilities for network emulation. Each example illustrates specific features and scenarios that can help users better understand how to utilize Mininet for their networking projects.

For broader information about using Mininet through its Python API, see [Python API](#3.2). For advanced capabilities beyond these examples, refer to [Advanced Features](#4).

## 1. Basic Network Creation

Mininet offers multiple approaches to creating virtual networks, from high-level abstractions to low-level primitives. The following examples demonstrate different network creation methods.

### 1.1 Creating a Network from Scratch

The most direct way to understand Mininet's core functionality is to create a network using basic primitives, as shown in the `scratchnet.py` example:

```mermaid
graph LR
    C["c0 (Controller)"] --- |"Control Connection"| S
    S["s0 (OVS Switch)"] --- |"eth1"| H1["h0 (192.168.123.1)"]
    S --- |"eth2"| H2["h1 (192.168.123.2)"]
```

Key aspects demonstrated:
- Manual creation of nodes (controller, switch, hosts)
- Explicit connection with Link objects
- Manual configuration of IPs and Open vSwitch
- Basic connectivity testing

To run this example:
```
sudo python examples/scratchnet.py
```

Sources: [examples/scratchnet.py:20-63]()

### 1.2 User Datapath Example

For users interested in using the user datapath instead of the kernel datapath, the `scratchnetuser.py` example demonstrates creating a network with an explicit control connection:

```mermaid
graph LR
    C["c0 (Controller)"] ---|"Control Network\n10.0.123.1 → 10.0.123.2"| S["s0 (Switch)"]
    S --- |"Data Path"| H1["h0 (192.168.123.1)"]
    S --- |"Data Path"| H2["h1 (192.168.123.2)"]
```

This example shows:
- How to create a control network between controller and switch
- Configuring a user-space OpenFlow datapath
- Using separate namespaces for control and data traffic

Sources: [examples/scratchnetuser.py:18-67]()

### 1.3 Port Numbering Validation

The `numberedports.py` example creates a network with 5 hosts and validates that port numbers match correctly to interface names:

```mermaid
graph TB
    S1["s1"] --- |"Port 1"| H1["h1 (10.0.0.1)"]
    S1 --- |"Port 2"| H2["h2 (10.0.0.2)"]
    S1 --- |"Port 3"| H3["h3 (10.0.0.3)"]
    S1 --- |"Port 4"| H4["h4 (10.0.0.4)"]
    S1 --- |"Port 9"| H5["h5 (10.0.0.5)"]
```

This example demonstrates:
- How to specify custom port numbers for hosts
- Validation of port-to-interface mappings
- Verification of OVS port numbering

Sources: [examples/numberedports.py:14-76]()

## 2. Custom Topologies

Mininet excels at creating custom network topologies to test specific scenarios.

### 2.1 Linear Bandwidth Testing

The `linearbandwidth.py` example creates a linear chain of switches with hosts connected to each, then tests bandwidth across the network:

```mermaid
graph LR
    H1["h1"] --- S1["s1"]
    S1 --- S2["s2"]
    S2 --- S3["s3"]
    S1 --- H2["h2"]
    S2 --- H3["h3"]
    S3 --- H4["h4"]
```

Key features demonstrated:
- Custom topology creation (`LinearTestTopo` class)
- Testing bandwidth with `iperf`
- Comparing different switch implementations
- Collecting and displaying performance results

The example measures how bandwidth is affected by the number of switches in the path:

```
Linear network results for Open vSwitch kernel datapath:
SwitchCount   iperf Results
1             94.5 Mbits/sec
2             94.1 Mbits/sec
3             93.8 Mbits/sec
4             93.4 Mbits/sec
```

Sources: [examples/linearbandwidth.py:41-62](), [examples/linearbandwidth.py:65-118]()

### 2.2 Linux Router

The `linuxrouter.py` example demonstrates how to turn a Mininet node into a Linux router that connects multiple subnets:

```mermaid
graph TB
    R["r0 (LinuxRouter)"] --- |"r0-eth1\n192.168.1.1/24"| S1["s1"]
    R --- |"r0-eth2\n172.16.0.1/12"| S2["s2"]
    R --- |"r0-eth3\n10.0.0.1/8"| S3["s3"]
    S1 --- H1["h1\n192.168.1.100/24"]
    S2 --- H2["h2\n172.16.0.100/12"]
    S3 --- H3["h3\n10.0.0.100/8"]
```

This example shows:
- Creating a custom `LinuxRouter` class that extends Node
- Enabling IP forwarding with `sysctl`
- Configuring multiple IP subnets
- Setting up default routes for hosts
- Testing connectivity between different subnets

The router uses Linux's built-in IP forwarding capabilities, with each subnet connected to a single host through a switch.

Sources: [examples/linuxrouter.py:38-49](), [examples/linuxrouter.py:52-78]()

## 3. Monitoring and Visualization

Mininet provides several ways to monitor and visualize the network.

### 3.1 Graphical Console Monitoring

The `consoles.py` example creates a Tkinter-based GUI for monitoring multiple hosts simultaneously:

```mermaid
graph TD
    subgraph "ConsoleApp"
        MB["Menu Bar\n(Host/Switch/Controller Selection)"]
        HC["Host Consoles"]
        SC["Switch Consoles"]
        CC["Controller Consoles"]
        G["Bandwidth Graph"]
    end
    
    subgraph "Network"
        N["TreeTopo Network"]
    end
    
    MB --> HC
    MB --> SC
    MB --> CC
    MB --> G
    MB --> |"ping/iperf\ncommands"| N
    N --> |"output"| HC
    HC --> |"bandwidth data"| G
```

Key features:
- Creating console windows for each node
- Real-time monitoring of command output
- Interactive command execution
- Bandwidth visualization with iperf tests
- Host/switch/controller organization

The example provides an interactive way to monitor and control a Mininet network, with the ability to run ping and iperf tests and visualize the results.

Sources: [examples/consoles.py:41-166](), [examples/consoles.py:173-276](), [examples/consoles.py:279-450]()

### 3.2 Command-Line Monitoring

For users who prefer command-line interfaces, the `popenpoll.py` and `popen.py` examples demonstrate how to monitor multiple hosts using `popen()` and `pmonitor()`:

```mermaid
sequenceDiagram
    participant User
    participant Mininet
    participant Hosts as "Multiple Hosts"
    
    User->>Mininet: Create SingleSwitchTopo
    Mininet->>Hosts: Start ping processes
    loop For specified time
        Hosts->>Mininet: Output from pings
        Mininet->>User: Display monitored output
    end
    User->>Mininet: SIGINT to stop pings
    Mininet->>User: Stop network
```

These examples show:
- Starting processes on multiple hosts with `host.popen()`
- Monitoring output from all processes simultaneously
- Handling timeouts and process termination

Sources: [examples/popenpoll.py:14-33](), [examples/popen.py:13-29]()

## 4. Performance and Resource Testing

Mininet allows testing of network performance under various resource constraints.

### 4.1 CPU-Limited Performance Testing

The `cpu.py` example tests how bandwidth is affected by different CPU limits:

```mermaid
graph LR
    subgraph "CPU Limits"
        CL["CPULimitedHost\nvarying cpu=10%-50%"]
    end
    
    subgraph "Network"
        H1["h1"] --- S["s1"] --- H2["h2"]
    end
    
    CL --> H1
    CL --> H2
    H1 <-->|"iperf"| H2
```

This example demonstrates:
- Creating CPU-limited hosts with `CPULimitedHost` class
- Testing with different schedulers (RT, CFS)
- Measuring bandwidth with varying CPU allocations
- Collecting and displaying performance results

Sample output showing how bandwidth decreases with lower CPU allocation:

```
sched   cpu     received bits/sec
cfs     50%     9.42e+09
cfs     40%     7.86e+09
cfs     30%     5.73e+09
cfs     20%     3.81e+09
cfs     10%     1.90e+09
```

Sources: [examples/cpu.py:38-87]()

## 5. Advanced Network Features

### 5.1 Host Mobility

The `mobility.py` example demonstrates how to move a host from one switch to another during runtime:

```mermaid
sequenceDiagram
    participant H1 as "h1"
    participant S1 as "s1"
    participant S2 as "s2"
    participant S3 as "s3"
    
    Note over H1,S1: Initial Connection
    H1->>S1: Connected to port
    
    Note over H1,S2: Move to s2
    S1->>S2: moveIntf(h1-intf)
    H1->>S2: Connected to port
    
    Note over H1,S3: Move to s3
    S2->>S3: moveIntf(h1-intf)
    H1->>S3: Connected to port
    
    Note over H1,S1: Move back to s1
    S3->>S1: moveIntf(h1-intf)
    H1->>S1: Connected to port
```

Key aspects demonstrated:
- Custom `MobilitySwitch` class extending `OVSSwitch`
- Functions to detach and reattach interfaces
- Renaming interfaces during movement
- Clearing flow tables after mobility events
- Testing connectivity after each move

This example shows how Mininet can simulate mobile nodes moving through a network topology.

Sources: [examples/mobility.py:30-84](), [examples/mobility.py:100-105]()

### 5.2 Multiple Controllers

The `controllers2.py` example creates a network with multiple controllers, each managing different switches:

```mermaid
graph TD
    C1["c1 (port 6633)"] --- S1["s1"]
    C2["c2 (port 6634)"] --- S2["s2"]
    S1 --- S2
    S1 --- H3["h3"]
    S1 --- H4["h4"]
    S2 --- H5["h5"]
    S2 --- H6["h6"]
```

This example demonstrates:
- Creating multiple controllers on different ports
- Assigning specific controllers to switches
- Configuring a multi-domain network
- Testing connectivity across controller domains

Sources: [examples/controllers2.py:20-59]()

### 5.3 Graphical Network Editor (MiniEdit)

MiniEdit is a graphical tool built on Mininet that allows users to visually design, configure, and launch networks:

```mermaid
graph TD
    subgraph "MiniEdit Tool"
        UI["GUI Interface"]
        NE["Network Editor"]
        PC["Preference Configuration"]
        ND["Node Dialog"]
        LD["Link Dialog"]
    end
    
    subgraph "Mininet Core"
        MN["Mininet"]
        Topo["Topology"]
        Nodes["Nodes\n(Hosts/Switches/Controllers)"]
        Links["Links"]
    end
    
    UI --> NE
    NE --> PC
    NE --> ND
    NE --> LD
    NE --> |"create"| MN
    MN --> Topo
    Topo --> Nodes
    Topo --> Links
```

Key features of MiniEdit:
- Drag-and-drop network design
- Configuration of host, switch, and controller properties
- Link parameter settings (bandwidth, delay, loss)
- Ability to save and load network topologies
- Integration with Mininet CLI

MiniEdit provides a user-friendly way to create and test networks without writing Python code directly.

Sources: [examples/miniedit.py:107-134](), [examples/miniedit.py:177-815]()

## 6. Running the Examples

All examples can be run from the Mininet directory using:

```
sudo python examples/example_name.py
```

Some examples may require additional parameters or have optional arguments to customize behavior. We recommend reading the script documentation at the beginning of each file for specific instructions.

### 6.1 Example Execution Requirements

| Example | Python Version | Additional Requirements |
|---------|----------------|------------------------|
| miniedit.py | Python 2 or 3 | Tkinter |
| consoles.py | Python 2 | Tkinter |
| linearbandwidth.py | Any | iperf |
| cpu.py | Any | iperf |
| linuxrouter.py | Any | None |
| mobility.py | Any | None |
| controllers2.py | Any | None |
| popenpoll.py | Any | None |

### 6.2 Extending the Examples

These examples are designed to be educational and serve as starting points for your own custom networks. You can modify them to test different topologies, network conditions, or applications. Some suggestions for extending the examples:

1. Combine features from multiple examples (e.g., CPU-limited hosts in a router topology)
2. Scale up the number of nodes to test larger networks
3. Add custom traffic patterns or application workloads
4. Implement different network protocols or control logic
5. Create custom visualization or monitoring tools

## 7. Troubleshooting Common Issues

When running the examples, you might encounter the following common issues:

1. **Permission errors**: Most examples need to be run with sudo
   ```
   sudo python examples/example_name.py
   ```

2. **Module not found errors**: Ensure Mininet is installed correctly
   ```
   sudo pip install -e .
   ```

3. **Switch connection timeouts**: May indicate OpenFlow controller issues
   ```
   sudo ovs-vsctl show  # Check switch configuration
   sudo ovs-ofctl show bridge_name  # Check OpenFlow status
   ```

4. **Performance issues**: CPU/memory limits on your system may affect results
   ```
   htop  # Monitor system resources
   ```

These examples showcase Mininet's flexibility and power for network emulation. By studying and extending them, you can build complex network scenarios for teaching, research, and development.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster.py](examples/cluster.py)
- [mininet/clean.py](mininet/clean.py)
- [mininet/term.py](mininet/term.py)

</details>



This page documents the advanced capabilities of Mininet beyond basic network emulation. We cover distributed operation through cluster mode, performance tuning with resource limitations, connecting to external networks with NAT, and graphical network editing with MiniEdit. For basic network creation and usage, see [Using Mininet](#3).

## Cluster Mode

Cluster mode allows Mininet to run across multiple servers, enabling larger and more realistic network topologies that wouldn't fit on a single machine.

### Architecture

Mininet's cluster edition extends the core Mininet framework to operate in a distributed environment through remote node types and tunnel-based connections.

```mermaid
classDiagram
    class RemoteMixin {
        +server: string
        +serverIP: string
        +user: string
        +isRemote: bool
        +sshcmd: list
        +startShell()
        +finishInit()
        +rcmd()
    }
    
    class Node {
        +name: string
        +cmd()
        +popen()
    }
    
    class RemoteNode {
    }
    
    class RemoteHost {
    }
    
    class RemoteOVSSwitch {
        +batchStartup()
        +batchShutdown()
        +isOldOVS()
    }
    
    class Link {
        +makeIntfPair()
        +status()
    }
    
    class RemoteLink {
        +makeTunnel()
        +stop()
    }
    
    class RemoteSSHLink {
    }
    
    class RemoteGRELink {
        +GRE_KEY: int
    }
    
    class MininetCluster {
        +servers: list
        +serverIP: dict
        +user: string
        +placement: Placer
        +precheck()
        +placeNodes()
    }
    
    class Placer {
        +servers: list
        +nodes: list
        +place(node)
    }
    
    class RandomPlacer {
        +place(node)
    }
    
    class SwitchBinPlacer {
        +calculatePlacement()
        +place(node)
    }
    
    RemoteMixin <|-- RemoteNode
    Node <|-- RemoteNode
    RemoteNode <|-- RemoteHost
    RemoteNode <|-- RemoteOVSSwitch
    Link <|-- RemoteLink
    RemoteLink <|-- RemoteSSHLink
    RemoteLink <|-- RemoteGRELink
    Placer <|-- RandomPlacer
    Placer <|-- SwitchBinPlacer
    MininetCluster -- Placer
```

Sources: [examples/cluster.py:147-196](), [examples/cluster.py:296-298](), [examples/cluster.py:301-303](), [examples/cluster.py:306-350](), [examples/cluster.py:353-481](), [examples/cluster.py:483-487](), [examples/cluster.py:489-567](), [examples/cluster.py:572-597](), [examples/cluster.py:600-607](), [examples/cluster.py:629-694](), [examples/cluster.py:744-898]()

### Node Placement Strategies

The cluster implementation includes various placement algorithms to distribute nodes across servers.

```mermaid
graph TD
    subgraph "Placement Algorithms"
        Placer["Placer\n(Base Class)"]
        Random["RandomPlacer\n(Random Distribution)"]
        RoundRobin["RoundRobinPlacer\n(Even Distribution)"]
        SwitchBin["SwitchBinPlacer\n(Group Switches in Bins)"]
        HostSwitch["HostSwitchBinPlacer\n(Group Hosts & Switches)"]
    end
    
    subgraph "MininetCluster"
        MCluster["MininetCluster"]
        Topo["Network Topology"]
        Servers["Server List"]
    end
    
    Placer --> Random
    Placer --> RoundRobin
    Placer --> SwitchBin
    Placer --> HostSwitch
    
    MCluster --> Topo
    MCluster --> Servers
    MCluster --> SwitchBin
    
    SwitchBin -- "places" --> Nodes["Network Nodes"]
    Nodes -- "distributed on" --> Servers
```

Sources: [examples/cluster.py:572-730]()

The placement algorithms include:

1. **Base Placer**: Default placement that runs all nodes locally.
2. **RandomPlacer**: Randomly assigns nodes to servers.
3. **RoundRobinPlacer**: Distributes nodes evenly in round-robin fashion.
4. **SwitchBinPlacer**: Places switches and controllers in evenly-sized bins and co-locates hosts with their switches.
5. **HostSwitchBinPlacer**: Places both hosts and switches in evenly-sized bins.

### Communication Methods

Mininet Cluster supports two main tunneling methods for connecting nodes across different servers:

1. **SSH Tunnels (RemoteSSHLink)**
   - Creates encrypted tunnels using SSH
   - Automatically shares connections with ControlMaster
   - More secure but potentially lower performance

2. **GRE Tunnels (RemoteGRELink)**
   - Uses GRE (Generic Routing Encapsulation) provided by OVS
   - Higher performance but requires more setup
   - Reduces MTU to 1450 bytes to accommodate encapsulation overhead

```mermaid
sequenceDiagram
    participant Server1 as "Server 1"
    participant Node1 as "Node1 on Server1"
    participant Node2 as "Node2 on Server2"
    participant Server2 as "Server 2"
    
    Note over Server1,Server2: SSH Tunnel Creation (RemoteSSHLink)
    Server1->>Server2: SSH connection with -w 9:9 (tunnel device)
    Server1->>Node1: Move tap9 to node namespace
    Server2->>Node2: Move tap9 to node namespace
    Server1->>Node1: Rename tap9 to desired interface name
    Server2->>Node2: Rename tap9 to desired interface name
    
    Note over Server1,Server2: GRE Tunnel Creation (RemoteGRELink)
    Server1->>Server1: Create GRE tunnel endpoint (ip link add type gretap)
    Server2->>Server2: Create GRE tunnel endpoint (ip link add type gretap)
    Server1->>Node1: Move interface to node namespace
    Server2->>Node2: Move interface to node namespace
    Server1->>Node1: Set MTU to 1450 bytes
    Server2->>Node2: Set MTU to 1450 bytes
```

Sources: [examples/cluster.py:412-467](), [examples/cluster.py:532-567]()

### Usage Example

Here's an example of how to use Mininet's cluster mode:

```python
# List of servers to use (including localhost)
servers = ['localhost', 'remote-server']

# Create a topology
topo = TreeTopo(depth=3, fanout=3)

# Create the cluster network with a placement algorithm
net = MininetCluster(
    topo=topo, 
    servers=servers,
    link=RemoteGRELink,
    placement=SwitchBinPlacer
)

# Start the network
net.start()

# Run tests
net.pingAll()

# Clean up
net.stop()
```

Sources: [examples/cluster.py:1024-1032]()

### Cleanup Process

When working with cluster mode, proper cleanup is essential. The `ClusterCleanup` class ensures that remote nodes and tunnels are properly destroyed.

```python
# Clean up cluster resources
ClusterCleanup.cleanup()
```

Sources: [examples/cluster.py:110-138](), [mininet/clean.py:103-113]()

## Performance and Resource Limitations

Mininet allows you to limit CPU and bandwidth resources to simulate realistic network conditions and prevent a single host from consuming all resources.

### CPU Limitations

Mininet can limit CPU usage with the `CPULimitedHost` class. It uses Linux's CPU bandwidth control to allocate a fraction of CPU time to each host.

```python
# Create CPU-limited hosts
h1 = net.addHost('h1', cls=CPULimitedHost, cpu=0.5)  # 50% of one CPU
h2 = net.addHost('h2', cls=CPULimitedHost, cpu=0.25)  # 25% of one CPU
```

The CPU bandwidth control works in two ways:

1. **Relative allocation (`cpu` parameter)**: Assigns a fraction of one CPU
2. **Specific cores (`cores` parameter)**: Pins a host to specific CPU cores

### Bandwidth and Delay Limitations

The `TCLink` class enables bandwidth, delay, and loss limitations by utilizing Linux's Traffic Control (`tc`) subsystem:

```python
# Create a limited bandwidth link with delay and packet loss
net.addLink(h1, s1, cls=TCLink, bw=10, delay='5ms', loss=1)
```

Parameters available:

| Parameter | Description | Example |
|-----------|-------------|---------|
| bw | Bandwidth in Mbps | bw=10 |
| delay | Link delay | delay='5ms' |
| max_queue_size | Maximum queue size | max_queue_size=1000 |
| loss | Packet loss percentage | loss=1 |
| jitter | Delay variation | jitter='2ms' |

## Network Address Translation (NAT)

Mininet provides NAT functionality to connect your emulated network to external networks, including the Internet. This is implemented through the `NAT` class.

```mermaid
graph TD
    subgraph "Mininet Network"
        H1["Host h1\n10.0.0.1"]
        H2["Host h2\n10.0.0.2"]
        S1["Switch s1"]
    end
    
    subgraph "External Network"
        Internet["Internet\nExternal Servers"]
        DNS["DNS\n8.8.8.8"]
    end
    
    NAT["NAT Node\niptables rules\nIP Forwarding"]
    
    H1 --> S1
    H2 --> S1
    S1 --> NAT
    NAT --> Internet
    NAT --> DNS
```

To use NAT in your Mininet network:

```python
# Add NAT to connect the Mininet network to the outside world
nat = net.addNAT()
net.addLink(nat, switch)
```

The NAT implementation:
1. Creates a node with IP forwarding enabled
2. Sets up iptables rules for address translation
3. Provides DNS forwarding to resolve external hostnames

## MiniEdit: Graphical Network Editor

MiniEdit is a graphical tool for creating and editing Mininet networks. It's built on top of Mininet and provides a visual interface for network design.

```mermaid
graph TD
    subgraph "MiniEdit Components"
        GUI["MiniEdit GUI"]
        Canvas["Network Canvas"]
        ToolBar["Component Toolbar"]
        Console["Mininet Console"]
    end
    
    subgraph "Network Elements"
        HostTool["Host Tool"]
        SwitchTool["Switch Tool"]
        ControllerTool["Controller Tool"]
        LinkTool["Link Tool"]
    end
    
    GUI --> Canvas
    GUI --> ToolBar
    GUI --> Console
    
    ToolBar --> HostTool
    ToolBar --> SwitchTool
    ToolBar --> ControllerTool
    ToolBar --> LinkTool
    
    HostTool --> Canvas
    SwitchTool --> Canvas
    ControllerTool --> Canvas
    LinkTool --> Canvas
    
    Canvas --> Console
```

Features of MiniEdit:
- Drag-and-drop interface for creating network topologies
- Support for hosts, switches, controllers, and links
- Configuration of node and link properties
- Interactive Mininet console
- Ability to save and load topologies
- Export to Python scripts

To run MiniEdit:

```bash
sudo mininet/examples/miniedit.py
```

The MiniEdit interface is built using Python's Tkinter library and integrates with Mininet's Python API.

---

# Page: Cluster Mode

# Cluster Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster.py](examples/cluster.py)
- [mininet/clean.py](mininet/clean.py)
- [mininet/term.py](mininet/term.py)

</details>



Cluster Mode extends Mininet to run across multiple physical servers, allowing for larger and more scalable network emulations than what can be achieved on a single machine. This feature enables distributed execution of Mininet topologies while maintaining the same APIs, topologies, and CLI as standard Mininet.

For performance and resource limitations within a single server, see [Performance and Resource Limitations](#4.2).

## 1. Overview

Mininet's Cluster Mode allows you to distribute network nodes (hosts, switches, controllers) across multiple physical servers. This significantly increases the scalability of your emulated network, while maintaining compatibility with existing Mininet code and topologies.

### Key Features

- Run parts of your network topology on different physical servers
- Same Mininet API and CLI experience across distributed environments
- Multiple placement strategies for distributing nodes
- Support for different tunneling mechanisms (SSH, GRE)
- Automatic connection management and cleanup

### Architecture Diagram

```mermaid
graph TD
    subgraph "Standard Mininet"
        Node["Node"]
        Host["Host"]
        Switch["OVSSwitch"]
        Link["Link"]
        Net["Mininet"]
    end

    subgraph "Cluster Extensions"
        RemoteMixin["RemoteMixin"]
        RemoteNode["RemoteNode"]
        RemoteHost["RemoteHost"]
        RemoteOVSSwitch["RemoteOVSSwitch"]
        RemoteLink["RemoteLink"]
        RemoteSSHLink["RemoteSSHLink"]
        RemoteGRELink["RemoteGRELink"]
        MininetCluster["MininetCluster"]
        Placer["Placer"]
    end

    subgraph "Tunneling"
        SSH["SSH Tunnels"]
        GRE["GRE Tunnels"]
    end

    Node --> RemoteMixin
    RemoteMixin --> RemoteNode
    Host --> RemoteHost
    Switch --> RemoteOVSSwitch
    Link --> RemoteLink
    RemoteLink --> RemoteSSHLink
    RemoteLink --> RemoteGRELink
    Net --> MininetCluster
    
    RemoteLink --> SSH
    RemoteGRELink --> GRE
    
    MininetCluster --> Placer
```

Sources: [examples/cluster.py:10-16](), [examples/cluster.py:143-194](), [examples/cluster.py:296-308](), [examples/cluster.py:483-504](), [examples/cluster.py:743-748]()

## 2. Core Components

The Cluster Mode implementation consists of several key components that extend the base Mininet classes for distributed operation.

### 2.1 RemoteMixin

`RemoteMixin` is the foundation of the remote node functionality. It adds remote execution capabilities to Mininet nodes, enabling commands to be executed on remote servers through SSH.

```mermaid
classDiagram
    class RemoteMixin {
        +server: string
        +serverIP: string
        +user: string
        +isRemote: boolean
        +sshcmd: list
        +startShell()
        +finishInit()
        +rpopen()
        +rcmd()
        +_popen()
    }
    
    class Node {
        +name: string
        +cmd()
        +sendCmd()
        +popen()
    }
    
    Node <|-- RemoteMixin : extends functionality
```

Sources: [examples/cluster.py:147-293]()

Key features of `RemoteMixin`:
- Establishes and manages SSH connections to remote servers
- Provides methods for running commands on remote servers
- Handles control paths for multiplexed SSH connections
- Manages shell processes on remote servers

### 2.2 Remote Node Classes

Several node classes extend the base Mininet classes with remote functionality:

1. **RemoteNode**: Basic remote node implementation based on Mininet's `Node` class
2. **RemoteHost**: Remote host implementation extending `RemoteNode`
3. **RemoteOVSSwitch**: Remote Open vSwitch implementation extending Mininet's `OVSSwitch`

These classes allow standard Mininet nodes to operate on remote servers transparently.

Sources: [examples/cluster.py:296-350]()

### 2.3 Remote Link Classes

To connect nodes potentially running on different servers, Mininet Cluster Mode provides:

1. **RemoteLink**: Base link class for connecting nodes that may be on different servers
2. **RemoteSSHLink**: Link that uses SSH tunnels for connectivity
3. **RemoteGRELink**: Link that uses GRE (Generic Routing Encapsulation) tunnels

```mermaid
classDiagram
    class Link {
        +intf1: Intf
        +intf2: Intf
        +makeIntfPair()
        +stop()
    }
    
    class RemoteLink {
        +node1: Node
        +node2: Node
        +tunnel: Popen
        +makeIntfPair()
        +stop()
        +makeTunnel()
        +moveIntf()
    }
    
    class RemoteSSHLink {
    }
    
    class RemoteGRELink {
        +GRE_KEY: int
    }
    
    Link <|-- RemoteLink
    RemoteLink <|-- RemoteSSHLink
    RemoteLink <|-- RemoteGRELink
```

Sources: [examples/cluster.py:353-567]()

## 3. Placement Algorithms

Cluster Mode includes multiple placement algorithms to control how nodes are distributed across servers.

### 3.1 Available Placers

```mermaid
classDiagram
    class Placer {
        +servers: list
        +nodes: list
        +hosts: list
        +switches: list
        +controllers: list
        +links: list
        +place(node)
    }
    
    class RandomPlacer {
        +place(node)
    }
    
    class RoundRobinPlacer {
        +next: int
        +place(node)
    }
    
    class SwitchBinPlacer {
        +placement: dict
        +place(node)
        +calculatePlacement()
        +bin(nodes, servers)
    }
    
    class HostSwitchBinPlacer {
        +hbin: int
        +sbin: int
        +cbin: int
        +place(node)
    }
    
    Placer <|-- RandomPlacer
    Placer <|-- RoundRobinPlacer
    Placer <|-- SwitchBinPlacer
    Placer <|-- HostSwitchBinPlacer
```

Sources: [examples/cluster.py:572-733]()

1. **Placer**: Base class for node placement algorithms
2. **RandomPlacer**: Places nodes randomly on available servers
3. **RoundRobinPlacer**: Places nodes in a round-robin fashion across servers
4. **SwitchBinPlacer**: Places switches into evenly-sized bins on servers, and co-locates hosts with their switches
5. **HostSwitchBinPlacer**: Places both hosts and switches into evenly-sized bins

### 3.2 Placement Strategies

The placement algorithm significantly impacts network performance:

| Placer | Strengths | Considerations |
|--------|-----------|----------------|
| RandomPlacer | Simple, uniform distribution | May create many cross-server links |
| RoundRobinPlacer | Balanced server load | Creates cross-server links between hosts and switches |
| SwitchBinPlacer | Co-locates hosts with their switches | Reduces cross-server traffic | 
| HostSwitchBinPlacer | Evenly distributes all node types | Cross-server links between connected nodes |

Sources: [examples/cluster.py:600-733]()

## 4. MininetCluster Class

The `MininetCluster` class extends the standard `Mininet` class to provide cluster functionality. It manages server connections, node placement, and network creation.

### 4.1 Initialization and Setup

```mermaid
sequenceDiagram
    participant User
    participant MininetCluster
    participant Placer
    participant RemoteNode
    participant RemoteLink

    User->>MininetCluster: Create MininetCluster(topo, servers, placement)
    MininetCluster->>MininetCluster: Initialize servers
    MininetCluster->>MininetCluster: precheck() server connections
    User->>MininetCluster: start()
    MininetCluster->>MininetCluster: placeNodes()
    MininetCluster->>Placer: Create placer instance
    Placer->>MininetCluster: Node placement decisions
    MininetCluster->>RemoteNode: Create nodes on servers
    MininetCluster->>RemoteLink: Create links between nodes
    MininetCluster-->>User: Return running network
```

Sources: [examples/cluster.py:743-898]()

Key aspects of `MininetCluster`:
- Takes a list of servers to use for the cluster
- Sets up SSH multiplexing for efficient communication
- Pre-checks server connectivity before network creation
- Integrates with placement algorithms to distribute nodes
- Creates remote nodes and links as needed

## 5. Setting Up and Using Cluster Mode

### 5.1 Requirements

To use Cluster Mode, you need:

1. Multiple servers with Mininet installed
2. Password-less SSH access between servers
3. Root/sudo access on all servers
4. The same version of Mininet on all servers

Add this to your `/etc/ssh/sshd_config` for better performance:
```
UseDNS: no
```

### 5.2 Basic Usage Example

Here's a simple example of using Cluster Mode with two servers:

```python
from mininet.examples.cluster import MininetCluster, SwitchBinPlacer
from mininet.topo import TreeTopo
from mininet.log import setLogLevel

# Define servers to use
servers = ['localhost', 'server2']

# Create a topology
topo = TreeTopo(depth=2, fanout=2)

# Create the cluster network with the specified placement algorithm
net = MininetCluster(topo=topo, servers=servers, placement=SwitchBinPlacer)

# Start the network
net.start()

# Run tests or CLI
net.pingAll()

# Stop the network
net.stop()
```

Sources: [examples/cluster.py:1024-1032]()

### 5.3 Using Custom Topology

For more control, you can specify which nodes run on which servers:

```python
from mininet.examples.cluster import RemoteHost, RemoteOVSSwitch, RemoteLink
from mininet.net import Mininet

# Create a Mininet instance with remote component support
net = Mininet(host=RemoteHost, switch=RemoteOVSSwitch, link=RemoteLink)

# Add local controller
c0 = net.addController('c0')

# Add local host
h1 = net.addHost('h1')

# Add remote host on server2
h2 = net.addHost('h2', server='server2')

# Add local switch
s1 = net.addSwitch('s1')

# Add remote switch on server2
s2 = net.addSwitch('s2', server='server2')

# Add links
net.addLink(h1, s1)
net.addLink(s1, s2)
net.addLink(h2, s2)

# Start network
net.start()
```

Sources: [examples/cluster.py:919-946]()

## 6. Tunneling Options

Cluster Mode supports different tunneling mechanisms to connect nodes across servers.

### 6.1 SSH Tunnels

SSH tunnels are the default method for connecting remote nodes. They provide secure, encrypted connections between servers.

```mermaid
graph TD
    subgraph "Server1"
        H1["h1"]
        S1["s1"]
        T1["tap interface"]
    end
    
    subgraph "Server2"
        H2["h2"]
        S2["s2"]
        T2["tap interface"]
    end
    
    H1 --- S1
    S1 --- T1
    T1 ===|"SSH Tunnel"| T2
    T2 --- S2
    S2 --- H2
```

Sources: [examples/cluster.py:398-467](), [examples/cluster.py:483-487]()

Key aspects of SSH tunnels:
- Encrypted communication
- Automatically shared with ControlMaster
- Created using `ssh -o Tunnel=Ethernet -w` option
- Uses tap interfaces on both servers

### 6.2 GRE Tunnels

GRE tunnels offer an alternative with potentially better performance but without encryption.

```mermaid
graph TD
    subgraph "Server1"
        H1["h1"]
        S1["s1"]
        G1["GRE interface"]
    end
    
    subgraph "Server2"
        H2["h2"]
        S2["s2"]
        G2["GRE interface"]
    end
    
    H1 --- S1
    S1 --- G1
    G1 ===|"GRE Tunnel"| G2
    G2 --- S2
    S2 --- H2
```

Sources: [examples/cluster.py:489-567]()

Key aspects of GRE tunnels:
- Lower overhead than SSH tunnels
- Created using `ip link add type gretap`
- Requires MTU adjustment (1450) for proper operation
- Uses unique GRE keys to identify tunnels

## 7. Cleanup

When a cluster network is stopped, resources need to be cleaned up across all servers.

```mermaid
graph TD
    subgraph "Local Cleanup"
        LC["Mininet.stop()"]
    end
    
    subgraph "Remote Cleanup"
        RC["ClusterCleanup.cleanup()"]
        SSH["SSH to each server"]
        MNC["Run mn -c remotely"]
    end
    
    LC --> RC
    RC --> SSH
    SSH --> MNC
```

Sources: [examples/cluster.py:110-138](), [mininet/clean.py:44-129]()

The `ClusterCleanup` class:
- Keeps track of which servers and users were used
- Runs `mn -c` on each remote server
- Cleans up tunnels and SSH connections
- Registered as a cleanup callback to run automatically

Additional cleanup operations:
- Removing stale SSH tunnels
- Deleting tunnel interfaces
- Terminating remote processes

## 8. Limitations and Considerations

When using Cluster Mode, keep these considerations in mind:

1. **Network Performance**: Cross-server links have higher latency and lower bandwidth than local links
2. **Placement Impact**: Node placement significantly affects performance
3. **SSH Overhead**: SSH tunnels add encryption overhead
4. **MTU Issues**: GRE tunnels require MTU adjustment to 1450
5. **Root Access**: Requires root/sudo access on all servers
6. **Consistency**: All servers should run the same version of Mininet

Sources: [examples/cluster.py:522-523](), [examples/cluster.py:564]()

## 9. Conclusion

Mininet Cluster Mode provides a powerful way to scale network emulation beyond a single machine. By distributing nodes across multiple servers and using tunnels to connect them, you can create larger and more complex network topologies while maintaining the familiar Mininet API.

The flexibility of different placement algorithms and tunneling options allows you to optimize the cluster configuration for your specific requirements, balancing between performance, resource utilization, and ease of setup.

---

# Page: Performance and Resource Limitations

# Performance and Resource Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/controllers2.py](examples/controllers2.py)
- [examples/controlnet.py](examples/controlnet.py)
- [examples/cpu.py](examples/cpu.py)
- [examples/limit.py](examples/limit.py)
- [examples/linuxrouter.py](examples/linuxrouter.py)
- [examples/mobility.py](examples/mobility.py)
- [examples/multilink.py](examples/multilink.py)
- [examples/natnet.py](examples/natnet.py)
- [examples/numberedports.py](examples/numberedports.py)
- [examples/popen.py](examples/popen.py)
- [examples/popenpoll.py](examples/popenpoll.py)

</details>



## Purpose and Scope

This document describes Mininet's capabilities for limiting computational and network resources to simulate realistic network conditions. It covers CPU limiting for hosts, bandwidth/delay/loss constraints for links, and how these features can be combined to create accurate network emulations. For information about running Mininet across multiple physical servers, see [Cluster Mode](#4.1).

## Overview

Mininet allows fine-grained control over host and link resources to emulate networks with performance constraints. This is essential for realistic network emulation as real-world networks rarely have unlimited bandwidth or processing power.

```mermaid
graph TD
    subgraph "Resource Limitation Controls"
        CPU["CPU Limiting"]
        BW["Bandwidth Limiting"]
        Delay["Link Delay"]
        Loss["Packet Loss"]
    end
    
    subgraph "Implementation Classes"
        CPUHost["CPULimitedHost"]
        TCLink["TCLink"]
        TCIntf["TCIntf"]
    end
    
    subgraph "Linux Mechanisms"
        CGroup["cgroups CPU Control"]
        TC["Traffic Control (tc)"]
    end

    CPU --> CPUHost
    BW --> TCLink
    Delay --> TCLink
    Loss --> TCLink
    
    CPUHost --> CGroup
    TCLink --> TCIntf
    TCIntf --> TC
```

Sources: [examples/cpu.py:31-35](), [examples/limit.py:8-13]()

## CPU Limitations

Mininet provides CPU limitation through the `CPULimitedHost` class, which extends the base `Host` class to add CPU resource controls.

### How CPU Limiting Works

The `CPULimitedHost` class uses Linux control groups (cgroups) to limit the fraction of CPU time allocated to a host's processes. It supports two different CPU schedulers:

1. **CFS (Completely Fair Scheduler)** - The default Linux scheduler
2. **RT (Real-Time)** - A scheduler that provides real-time guarantees

```mermaid
classDiagram
    class Host {
        +name: string
        +IP(): string
        +MAC(): string
        +cmd(): string
    }
    
    class CPULimitedHost {
        +sched: string
        +period_us: int
        +cpu: float
        +setCPUs(cpus): void
        +setCPUFrac(f, sched): void
        +cfsInfo(): string
        +rtInfo(): string
    }
    
    Host <|-- CPULimitedHost
```

Sources: [examples/cpu.py:31-36](), [examples/limit.py:36]()

### Configuring CPU Limits

The `CPULimitedHost` can be configured with the following parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `cpu` | CPU fraction (0.0-1.0) | None |
| `sched` | Scheduler type (`rt` or `cfs`) | `cfs` |
| `period_us` | Scheduler period in microseconds | 100000 |

When using the RT scheduler, ensure it's enabled in your kernel. Otherwise, Mininet will fall back to CFS.

Example usage:

```python
host = custom(CPULimitedHost, sched='cfs', cpu=0.5)
net = Mininet(topo=topo, host=host)
```

Sources: [examples/limit.py:24-41](), [examples/cpu.py:46-58]()

## Bandwidth Limitations

Mininet provides network bandwidth, delay, and loss limiting through the `TCLink` class and `TCIntf` interface class.

### How Bandwidth Limiting Works

```mermaid
flowchart TB
    subgraph "Link Limitation Components"
        direction TB
        TCLink["TCLink"]
        TCIntf["TCIntf (Traffic-Controlled Interface)"]
        TC["Linux Traffic Control (tc)"]
        HTB["Hierarchical Token Bucket (HTB)"]
        Netem["Network Emulator (netem)"]
    end
    
    subgraph "Controllable Parameters"
        direction TB
        BW["Bandwidth (bw)"]
        Delay["Delay"]
        Loss["Packet Loss"]
        Jitter["Jitter"]
        Queue["Queue Size"]
    end
    
    TCLink --> TCIntf
    TCIntf --> TC
    TC --> HTB
    TC --> Netem
    
    BW --> HTB
    Delay --> Netem
    Loss --> Netem
    Jitter --> Netem
    Queue --> HTB
```

Sources: [examples/limit.py:8-9](), [examples/limit.py:24]()

### Configuring Link Parameters

The `TCLink` can be configured with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `bw` | Bandwidth in Mbps | None (unlimited) |
| `delay` | Propagation delay (e.g., '5ms') | None |
| `loss` | Packet loss rate (percentage) | None |
| `max_queue_size` | Maximum queue size | None |
| `jitter` | Delay variation (e.g., '2ms') | None |

Example usage:

```python
intf = custom(TCIntf, bw=10)  # 10 Mbps bandwidth limit
net = Mininet(topo=topo, intf=intf)
```

Sources: [examples/limit.py:24-26](), [examples/limit.py:52-56]()

## Combined Resource Limitations

Both CPU and bandwidth limitations can be combined to create more realistic network emulations.

```mermaid
sequenceDiagram
    participant User
    participant Mininet
    participant CPULimitedHost
    participant TCLink
    participant Linux
    
    User->>Mininet: Create network with limits
    Mininet->>CPULimitedHost: Set CPU fraction = 0.5
    CPULimitedHost->>Linux: Configure cgroups for CPU limits
    Mininet->>TCLink: Set bw=10Mbps, delay=5ms
    TCLink->>Linux: Configure tc rules
    Linux-->>Mininet: Confirm settings
    Mininet-->>User: Network ready
    
    User->>Mininet: Run iperf test
    Mininet->>CPULimitedHost: Run iperf client
    CPULimitedHost->>TCLink: Send traffic
    TCLink->>Linux: Apply bandwidth limit
    Linux-->>Mininet: Traffic shaped to 10Mbps
    Mininet-->>User: Return iperf results
```

Sources: [examples/limit.py:40-41](), [examples/cpu.py:38-86]()

## Example Use Cases

### CPU Limiting Test

The `cpu.py` example demonstrates how varying the CPU limits affects network performance:

```python
# Example from cpu.py
host = custom(CPULimitedHost, sched=sched, period_us=period_us, cpu=.5*cpu)
net = Mininet(topo=topo, host=host)
```

The example tests multiple CPU limits (0.5, 0.4, 0.3, 0.2, 0.1) and measures the achievable bandwidth, demonstrating how limited CPU resources affect network performance.

Sources: [examples/cpu.py:38-87](), [examples/cpu.py:107-112]()

### Simple Bandwidth Limiting

The `limit.py` example demonstrates basic bandwidth limiting:

```python
# Example from limit.py
intf = custom(TCIntf, bw=bw)
net = Mininet(topo=topo, intf=intf)
```

In this example, interfaces are limited to a specific bandwidth (e.g., 10 Mbps).

Sources: [examples/limit.py:20-42](), [examples/limit.py:43-56]()

## Performance Considerations

### System Resource Overhead

When using resource limitations, consider the following:

1. **CPU monitoring overhead** - CPU limiting adds some system overhead
2. **Traffic control overhead** - TC rules add processing overhead per packet
3. **Timer precision** - Very small delays may not be accurately simulated

### Scheduler Differences

The choice of CPU scheduler affects performance:

| Scheduler | Advantages | Disadvantages |
|-----------|------------|---------------|
| CFS | Available on all systems | Less precise timing |
| RT | Better timing precision | Requires kernel support |

The RT scheduler may not be available on all systems. The `limit.py` example checks for RT scheduler support and skips that test if unavailable:

```python
if sched == 'rt':
    release = quietRun('uname -r').strip('\r\n')
    output = quietRun('grep CONFIG_RT_GROUP_SCHED /boot/config-%s' % release)
    if output == '# CONFIG_RT_GROUP_SCHED is not set\n':
        info('*** RT Scheduler is not enabled in your kernel. '
             'Skipping this test\n')
        continue
```

Sources: [examples/limit.py:28-35](), [examples/cpu.py:46-60]()

### Performance Monitoring

Mininet provides utilities to monitor the performance of resource-limited hosts and links:

1. **CPU Limit Testing** - `net.runCpuLimitTest()`
2. **Bandwidth Testing** - `net.iperf()`

These can be used to verify that resource limitations are working as expected.

Sources: [examples/cpu.py:63-87](), [examples/limit.py:40-41]()

## Implementation Details

### CPULimitedHost Implementation

The `CPULimitedHost` class extends the base `Host` class and adds methods to configure CPU limits using Linux cgroups:

1. `setCPUs(cpus)` - Sets specific CPU cores to use
2. `setCPUFrac(f, sched)` - Sets the fraction of CPU time and scheduler

### TCLink and TCIntf Implementation

The `TCLink` class relies on `TCIntf` to configure Linux Traffic Control (tc) with:

1. Hierarchical Token Bucket (HTB) for bandwidth limits
2. Network Emulator (netem) for delay, jitter, and loss

The `TCIntf` class includes methods to configure and verify these settings.

Sources: [examples/limit.py:52-56]()

## Best Practices

1. **Test with realistic limits** - Set CPU and bandwidth limits that reflect real-world conditions
2. **Account for system overhead** - Reserve adequate CPU for system processes (>50% recommended)
3. **Validate resource limits** - Use tools like `iperf` and CPU monitoring to confirm limits are working
4. **Consider scheduler compatibility** - Default to CFS if RT is unavailable

Sources: [examples/cpu.py:10-17](), [examples/limit.py:28-35]()

---

# Page: Network Address Translation

# Network Address Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/controlnet.py](examples/controlnet.py)
- [examples/limit.py](examples/limit.py)
- [examples/multilink.py](examples/multilink.py)
- [examples/nat.py](examples/nat.py)
- [examples/natnet.py](examples/natnet.py)
- [mininet/nodelib.py](mininet/nodelib.py)
- [mininet/test/runner.py](mininet/test/runner.py)
- [mininet/test/test_walkthrough.py](mininet/test/test_walkthrough.py)

</details>



## Purpose and Overview

This document explains Mininet's Network Address Translation (NAT) functionality, which enables communication between Mininet virtual networks and external networks, including the internet. NAT in Mininet allows virtual hosts within an emulated network to access resources outside their local network while maintaining isolation.

For information about general performance and resource limitations in Mininet, see [Performance and Resource Limitations](#4.2).

## NAT Functionality in Mininet

Mininet provides NAT through the `NAT` class, which is a specialized Node that configures Linux's built-in iptables and IP forwarding to enable network address translation. This allows hosts within the Mininet network to access external networks through a designated interface on the host machine.

### NAT Architecture

```mermaid
graph TD
    subgraph "External Network/Internet"
        Internet["Internet"]
    end
    
    subgraph "Host Machine"
        HostIntf["Host Network Interface\ne.g. eth0"]
        NATNode["NAT Node\n(NAT class)"]
        
        subgraph "Mininet Network"
            Switch["Mininet Switch"]
            Host1["Mininet Host 1\n(Private IP)"]
            Host2["Mininet Host 2\n(Private IP)"]
        end
        
        Host1 --- Switch
        Host2 --- Switch
        Switch --- NATNode
        NATNode --- HostIntf
    end
    
    HostIntf --- Internet
```

Sources: [mininet/nodelib.py:72-154]()

### NAT Class Implementation

The `NAT` class extends the base `Node` class and configures the Linux host system to:

1. Enable IP forwarding
2. Set up iptables rules for masquerading (SNAT)
3. Configure correct routing between the internal Mininet network and external networks

Key components of the NAT implementation:

```mermaid
classDiagram
    class Node {
        +name: string
        +config()
        +terminate()
    }
    
    class NAT {
        +subnet: string
        +localIntf: NetworkInterface
        +flush: boolean
        +forwardState: string
        +setManualConfig()
        +config()
        +terminate()
    }
    
    Node <|-- NAT
```

Sources: [mininet/nodelib.py:72-154]()

## Using NAT in Mininet

### Basic NAT Configuration

The simplest way to add NAT to a Mininet network is to use the `addNAT()` method on a `Mininet` object followed by `configDefault()`:

```python
# Create a network with NAT for internet access
net = Mininet()
# Add hosts and switches as needed
# ...
# Add NAT connectivity
nat = net.addNAT()
nat.configDefault()
net.start()
```

This configuration allows Mininet hosts to access the external network through the host machine's default interface.

Sources: [examples/nat.py:13-23]()

### Testing External Connectivity

After configuring NAT, you can test internet connectivity from any Mininet host:

```
mininet> h1 ping -c 3 8.8.8.8
mininet> h1 wget -O - google.com
```

### NAT Configuration Parameters

When creating a NAT node, you can customize these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `subnet` | The internal subnet to NAT | `'10.0/8'` |
| `localIntf` | Interface to the Mininet network | Default interface |
| `flush` | Flush iptables before config | `False` |

Sources: [mininet/nodelib.py:75-85]()

## NAT Implementation Details

### Network Configuration

The NAT implementation in Mininet:

1. Prevents network-manager/networkd from interfering with the NAT interface
2. Configures iptables rules to implement NAT functionality
3. Enables IP forwarding in the Linux kernel

The key iptables rules added by the NAT class include:

```
# Block external traffic to internal subnet
iptables -I FORWARD -i <localIntf> -d <subnet> -j DROP

# Allow internal hosts to initiate connections to external networks
iptables -A FORWARD -i <localIntf> -s <subnet> -j ACCEPT

# Allow return traffic from external networks to internal hosts
iptables -A FORWARD -o <localIntf> -d <subnet> -j ACCEPT

# Perform IP masquerading (SNAT) for outgoing traffic
iptables -t nat -A POSTROUTING -s <subnet> '!' -d <subnet> -j MASQUERADE
```

Sources: [mininet/nodelib.py:108-138]()

### Cleanup on Termination

When a NAT node is terminated, it:

1. Removes the iptables rules it added
2. Restores the original IP forwarding state
3. Calls the parent class termination method

Sources: [mininet/nodelib.py:140-154]()

## Advanced NAT Scenarios

### Multiple NAT Networks

You can create multiple isolated networks with separate NATs in a single Mininet instance. This allows for more complex network topologies that mirror real-world scenarios with multiple private networks.

```mermaid
graph TD
    subgraph "External Network"
        H0["Internet Host (h0)"]
        S0["Internet Switch (s0)"]
    end
    
    subgraph "Network 1"
        NAT1["NAT1\n192.168.1.1/24"]
        S1["Switch 1 (s1)"]
        H1["Host 1 (h1)\n192.168.1.100/24"]
    end
    
    subgraph "Network 2"
        NAT2["NAT2\n192.168.2.1/24"]
        S2["Switch 2 (s2)"]
        H2["Host 2 (h2)\n192.168.2.100/24"]
    end
    
    H0 --- S0
    S0 --- NAT1
    S0 --- NAT2
    NAT1 --- S1
    NAT2 --- S2
    S1 --- H1
    S2 --- H2
```

Sources: [examples/natnet.py:20-57]()

### Example Implementation

The `natnet.py` example demonstrates how to create a topology with:
- A simulated "internet" with a switch and host
- Multiple local networks, each with:
  - A dedicated NAT node
  - A local switch
  - Local hosts with private IP addresses

Each local network uses a different subnet (192.168.1.0/24, 192.168.2.0/24, etc.) and the NAT nodes provide connectivity to the simulated internet.

Sources: [examples/natnet.py:28-57]()

## NAT Performance and Debugging

### Performance Considerations

NAT in Mininet uses the host's Linux kernel NAT implementation, which is efficient but can become a bottleneck in high-throughput scenarios. Consider these performance aspects:

1. The NAT node processes all traffic between internal and external networks
2. CPU limitations on the host machine may affect NAT performance
3. Large numbers of connections through NAT may consume system resources

### Debugging NAT Issues

If you encounter connectivity problems with NAT:

1. Verify the NAT node is properly configured:
   ```
   mininet> px nat.cmd('iptables -t nat -L -v')
   ```

2. Check that IP forwarding is enabled:
   ```
   mininet> px nat.cmd('cat /proc/sys/net/ipv4/ip_forward')
   ```

3. Verify routing on internal hosts:
   ```
   mininet> h1 route -n
   ```

4. Test connectivity step by step (internal, NAT node, external)

## Conclusion

Network Address Translation in Mininet provides a powerful way to connect virtual networks to external networks, enabling complex network emulation scenarios that include internet access. Using the `NAT` class, you can create simple or sophisticated topologies that mirror real-world network configurations with multiple private networks interconnected through NAT devices.

Sources: [mininet/nodelib.py:72-154](), [examples/nat.py:13-23](), [examples/natnet.py:20-57]()

---

# Page: GUI Tool: MiniEdit

# GUI Tool: MiniEdit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/consoles.py](examples/consoles.py)
- [examples/miniedit.py](examples/miniedit.py)

</details>



MiniEdit is a graphical user interface (GUI) tool for creating and editing Mininet network topologies. It provides a visual alternative to writing Python scripts, allowing users to design networks by dragging and dropping components, configuring their properties through dialog boxes, and visualizing the network structure. This document explains how to use MiniEdit, its key features, and integration with Mininet.

For information about programmatically creating Mininet topologies, see [Python API](#3.2).

## Overview and Architecture

MiniEdit is implemented as a Tkinter-based application that uses Mininet's Python API to create and manage virtual networks. It serves as a demonstration of how Mininet can be extended with graphical interfaces.

```mermaid
graph TB
    subgraph "MiniEdit Application"
        MiniEditClass["MiniEdit Class"]
        GUI["Tkinter GUI Components"]
        Dialogs["Configuration Dialogs"]
        Canvas["Network Canvas"]
    end
    
    subgraph "Mininet Core"
        API["Mininet Python API"]
        Net["Mininet.net Class"]
        Nodes["Node Classes\n(Host, Switch, Controller)"]
        Links["Link Class"]
    end
    
    MiniEditClass --> GUI
    MiniEditClass --> Canvas
    MiniEditClass --> Dialogs
    MiniEditClass --> API
    API --> Net
    Net --> Nodes
    Net --> Links
```

Sources: [examples/miniedit.py:1091-1240]()

## Key Features

MiniEdit provides the following capabilities:

1. **Visual Network Design**: Drag-and-drop interface for creating network topologies
2. **Node Configuration**: Configure hosts, switches, and controllers with detailed properties
3. **Link Configuration**: Define link characteristics such as bandwidth, delay, and loss rate
4. **Save and Load**: Save topologies to files (.mn format) and load them later
5. **Export to Python**: Export topologies as runnable Python scripts
6. **Direct Execution**: Run the network directly from the GUI
7. **Terminal Access**: Access node terminals for command execution

Sources: [examples/miniedit.py:1246-1282]()

## MiniEdit Interface

The MiniEdit interface consists of a toolbar on the left, a canvas in the center, and run/stop controls at the bottom of the toolbar.

```mermaid
graph TD
    subgraph "MiniEdit Window"
        Toolbar["Toolbar"]
        Canvas["Canvas Area"]
        MenuBar["Menu Bar"]
    end
    
    subgraph "Toolbar Components"
        SelectTool["Select Tool"]
        HostTool["Host Tool"]
        SwitchTool["Switch Tool"]
        LegacySwitchTool["Legacy Switch Tool"]
        LegacyRouterTool["Legacy Router Tool"]
        ControllerTool["Controller Tool"]
        LinkTool["Link Tool"]
        RunButton["Run Button"]
        StopButton["Stop Button"]
    end
    
    subgraph "Menu Bar Options"
        FileMenu["File Menu\n(New, Open, Save, Export)"]
        EditMenu["Edit Menu\n(Preferences)"]
        RunMenu["Run Menu\n(Run, Stop, OVS Summary)"]
        HelpMenu["Help Menu"]
    end
    
    Toolbar --> SelectTool
    Toolbar --> HostTool
    Toolbar --> SwitchTool
    Toolbar --> LegacySwitchTool
    Toolbar --> LegacyRouterTool
    Toolbar --> ControllerTool
    Toolbar --> LinkTool
    Toolbar --> RunButton
    Toolbar --> StopButton
    
    MenuBar --> FileMenu
    MenuBar --> EditMenu
    MenuBar --> RunMenu
    MenuBar --> HelpMenu
```

Sources: [examples/miniedit.py:1358-1386](), [examples/miniedit.py:1246-1282]()

## Creating Network Topologies

### Adding Nodes

To add nodes to your topology:

1. Click on a node tool in the toolbar (Host, Switch, LegacySwitch, LegacyRouter, or Controller)
2. Click on the canvas where you want to place the node
3. The node will appear with a default name (h1, s1, c0, etc.)

Each node type has specific properties that can be configured:

| Node Type | Properties |
|-----------|------------|
| Host | Hostname, IP, CPU allocation, default route, external interfaces, VLAN interfaces, private directories |
| Switch | Hostname, DPID, switch type (OVS, IVS, user), NetFlow/sFlow settings, IP address |
| Legacy Switch | Similar to Switch but runs in standalone mode |
| Legacy Router | Enables IP forwarding |
| Controller | Controller type (Remote, In-Band, OpenFlow Reference, OVS), IP, port, protocol |

Sources: [examples/miniedit.py:2117-2200](), [examples/miniedit.py:443-623](), [examples/miniedit.py:625-809](), [examples/miniedit.py:962-1050]()

### Adding Links

To create links between nodes:

1. Click the "NetLink" tool in the toolbar
2. Click on the first node you want to connect
3. Click on the second node to complete the link

Links can be configured with parameters such as:

- Bandwidth (Mbps)
- Delay (ms)
- Loss rate (%)
- Max queue size
- Jitter
- Speedup

Sources: [examples/miniedit.py:896-960](), [examples/miniedit.py:2201-2216]()

### Right-Click Menus

Right-clicking on network elements provides context-specific options:

- **Hosts**: View/modify properties, open terminal (when running)
- **Switches**: View/modify properties, list bridge details (when running)
- **Links**: View/modify properties, bring link up/down (when running)
- **Controllers**: View/modify properties

Sources: [examples/miniedit.py:1183-1222]()

## Configuration Dialogs

MiniEdit uses dialog boxes for configuring network elements. These dialogs provide access to all the configurable parameters for each element type.

```mermaid
graph TB
    subgraph "MiniEdit Dialog System"
        MainGUI["MiniEdit Main GUI"]
        PrefsDialog["Preferences Dialog"]
        HostDialog["Host Configuration Dialog"]
        SwitchDialog["Switch Configuration Dialog"]
        ControllerDialog["Controller Configuration Dialog"]
        LinkDialog["Link Configuration Dialog"]
    end
    
    MainGUI -- "Edit > Preferences" --> PrefsDialog
    MainGUI -- "Host Right-Click > Properties" --> HostDialog
    MainGUI -- "Switch Right-Click > Properties" --> SwitchDialog
    MainGUI -- "Controller Right-Click > Properties" --> ControllerDialog
    MainGUI -- "Link Right-Click > Properties" --> LinkDialog
    
    subgraph "Host Dialog Tabs"
        HostProps["Properties\n(IP, CPU, Route)"]
        VLANs["VLAN Interfaces"]
        ExtInts["External Interfaces"]
        PrivDir["Private Directories"]
    end
    
    HostDialog --> HostProps
    HostDialog --> VLANs
    HostDialog --> ExtInts
    HostDialog --> PrivDir
```

Sources: [examples/miniedit.py:177-405](), [examples/miniedit.py:443-623](), [examples/miniedit.py:625-809](), [examples/miniedit.py:896-960](), [examples/miniedit.py:962-1050]()

## Running Simulations

To run a network simulation:

1. Create your topology in the MiniEdit canvas
2. Click the "Run" button in the toolbar
3. MiniEdit will build the network and start it
4. Right-click on hosts to open terminals for interaction
5. Click the "Stop" button when finished to shut down the network

During a running simulation:

- The editing tools are disabled
- Right-click menus offer run-time options (terminals, link up/down)
- The network operates according to specified parameters

Sources: [examples/miniedit.py:1387-1398](), [examples/miniedit.py:1183-1222]()

## Saving and Loading Topologies

MiniEdit can save and load network topologies using its own .mn file format, which is a JSON-based representation of the network.

### Saving a Topology

1. Create your network in MiniEdit
2. Go to File > Save
3. Choose a filename with .mn extension
4. The topology and all configuration settings are saved

### Loading a Topology

1. Go to File > Open
2. Select a .mn file
3. MiniEdit will recreate the topology on the canvas

Sources: [examples/miniedit.py:1432-1596](), [examples/miniedit.py:1617-1689]()

## Exporting to Python Scripts

One of MiniEdit's most powerful features is the ability to export topologies as Python scripts that can be run directly with Mininet:

1. Create and configure your network
2. Go to File > Export Level 2 Script
3. Choose a filename with .py extension
4. The resulting Python script will recreate your topology programmatically

The exported script contains:

- All node definitions with their properties
- Link configurations
- Controller setup
- Network startup code

This allows for:
- Version control of network designs
- Running topologies without the GUI
- Further customization through direct code editing

Sources: [examples/miniedit.py:1690-2042]()

## Flow of Information in MiniEdit

The following diagram shows how information flows through MiniEdit when creating and running a network:

```mermaid
sequenceDiagram
    participant User
    participant MiniEdit
    participant Canvas
    participant Dialogs
    participant MininetAPI
    participant Network
    
    User->>MiniEdit: Select node tool
    User->>Canvas: Click to place node
    MiniEdit->>Canvas: Create node icon
    User->>Canvas: Right-click node
    Canvas->>Dialogs: Open configuration dialog
    User->>Dialogs: Set properties
    Dialogs->>MiniEdit: Store configuration
    
    User->>MiniEdit: Click Run button
    MiniEdit->>MininetAPI: Create Mininet object
    MiniEdit->>MininetAPI: Add nodes
    MiniEdit->>MininetAPI: Add links
    MiniEdit->>MininetAPI: Configure network
    MininetAPI->>Network: Build and start
    
    User->>Canvas: Right-click host
    Canvas->>MiniEdit: Request terminal
    MiniEdit->>Network: Open terminal on node
    Network->>User: Display terminal
    
    User->>MiniEdit: Click Stop button
    MiniEdit->>Network: Stop network
```

Sources: [examples/miniedit.py:1091-1240](), [examples/miniedit.py:1387-1398]()

## Data Storage Model

MiniEdit maintains several internal data structures to manage the network topology:

```mermaid
classDiagram
    class MiniEdit {
        +widgetToItem: dict
        +itemToWidget: dict
        +links: dict
        +hostOpts: dict
        +switchOpts: dict
        +controllers: dict
        +addNode()
        +addLink()
        +saveTopology()
        +loadTopology()
        +exportScript()
        +start()
        +stop()
    }
    
    class NodeIcon {
        +text: string
        +links: dict
    }
    
    class Link {
        +src: NodeIcon
        +dest: NodeIcon
        +type: string
        +linkOpts: dict
    }
    
    MiniEdit "1" -- "*" NodeIcon: creates/manages
    MiniEdit "1" -- "*" Link: creates/manages
    NodeIcon "1" -- "*" Link: connected by
```

Sources: [examples/miniedit.py:1091-1240](), [examples/miniedit.py:1619-1688]()

## Differences from Console-Based Mininet

MiniEdit provides several advantages over console-based Mininet usage:

| Feature | MiniEdit | Console-Based Mininet |
|---------|----------|----------------------|
| Interface | Graphical | Command-line |
| Topology Creation | Drag-and-drop | Python coding |
| Configuration | Dialog boxes | Python dictionaries/parameters |
| Visualization | Network diagram | Text representation |
| Learning Curve | Gentler for beginners | Requires Python knowledge |
| Flexibility | Limited to implemented features | Full programming flexibility |
| Automation | Limited | Fully scriptable |

However, MiniEdit is primarily a demonstration tool showing how Mininet can be used with a GUI. For production or research environments, direct Python scripting often provides more flexibility and reproducibility.

Sources: [examples/miniedit.py:3-14]()

## Alternative GUI Options

While MiniEdit is the built-in GUI for Mininet, there's another example of a GUI-based approach called `consoles.py` that demonstrates:

- Creation of monitoring consoles for Mininet hosts
- Real-time network visualization
- Performance graphs for bandwidth testing

For users interested in more monitoring and visualization capabilities, examining `consoles.py` can provide additional insights.

Sources: [examples/consoles.py:1-27]()

## Tips for Using MiniEdit

1. **Start Simple**: Begin with small topologies to understand the tool
2. **Save Often**: Use the save feature to preserve your work
3. **Export Scripts**: Even if you use the GUI, export scripts for reproducibility
4. **Customize After Export**: For advanced features, export to Python and then customize the code
5. **Check Terminal Output**: When running networks, watch for error messages in the terminal where MiniEdit was launched

MiniEdit is an excellent learning tool that bridges the gap between visual network design and the programmatic power of Mininet.

---

# Page: Development and Testing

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

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/bind.py](examples/bind.py)
- [mnexec.c](mnexec.c)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for compiling and extending Mininet's codebase from source code. It covers the build system, key components, and development options. For installation options including VM images and packages, see [Installation](#1.2).

## Overview of Mininet's Build System

Mininet's build system consists of a Makefile-based compilation process for C components and a Python setuptools-based installation process for Python modules. Building from source allows you to access the latest features, customize the installation, and contribute to development.

```mermaid
graph TD
    subgraph "Build System Components"
        make["Makefile
        Build Orchestration"]
        setuppy["setup.py
        Python Package Configuration"]
        mnexec["mnexec.c
        C Utility"]
        tests["Test Suite"]
    end
    
    subgraph "Build Process"
        clone["Git Clone Repository"]
        compile["Compile C Components"]
        pytest["Package Python Modules"]
        install["Install Components"]
    end
    
    clone --> compile
    compile --> pytest
    pytest --> install
    
    make --> compile
    make --> tests
    setuppy --> pytest
    mnexec --> compile
```

Sources: [Makefile:1-86](), [setup.py:1-44](), [mnexec.c:1-228]()

## Prerequisites

Before building Mininet from source, ensure your system has the following dependencies:

| Requirement | Purpose |
|-------------|---------|
| Git | For cloning the repository |
| Python (2.7 or 3.x) | For running Mininet |
| gcc/cc | For compiling C components |
| make | For running the build system |
| help2man (optional) | For generating man pages |
| doxygen (optional) | For generating documentation |
| pip | For Python package installation |

Additional dependencies might be required for specific controllers (e.g., OpenFlow reference implementation) or features.

Sources: [Makefile:5-17](), [setup.py:39-41]()

## Obtaining the Source Code

Mininet source code can be obtained from the official GitHub repository:

```bash
git clone https://github.com/mininet/mininet.git
cd mininet
```

## The Core Build Process

Building Mininet from source involves several components:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Build mnexec Utility"]
    B --> C["Generate Man Pages"]
    C --> D["Package Python Modules"]
    D --> E["Install Components"]
    
    subgraph "Main Targets"
        F["make all: Run code checks and tests"]
        G["make install: Install all components"]
        H["make develop: Install for development"]
        I["make clean: Remove build artifacts"]
        J["make test: Run core tests"]
    end
```

Sources: [Makefile:21-86]()

### Building the mnexec Utility

The `mnexec` utility is a C program that handles operations that are difficult to perform in Python:

```mermaid
classDiagram
    class mnexec {
        +close file descriptors
        +detach from TTY
        +run in network/mount namespaces
        +print process PID
        +attach to namespaces
        +add to cgroup
        +set RT scheduling
    }
```

The utility is built using the system C compiler:

```bash
make mnexec
```

This compiles `mnexec.c` into the `mnexec` binary, which is essential for Mininet's operation, particularly for namespace operations.

Sources: [mnexec.c:1-228](), [Makefile:49-51]()

### Python Package Installation

Mininet's Python components are installed using setuptools:

```mermaid
classDiagram
    class setup.py {
        +name = "mininet"
        +description = "Process-based OpenFlow emulator"
        +packages = ["mininet", "mininet.examples"]
        +scripts = ["bin/mn"]
    }
```

The setup process handles the Python module installation, including the command-line interface tool `mn`.

Sources: [setup.py:1-44](), [Makefile:59-62]()

## Installation Options

Mininet provides several installation targets:

### Standard Installation

For a standard installation that makes Mininet available system-wide:

```bash
make install
```

This target:
1. Installs the `mnexec` utility to the binary directory (default: `/usr/bin`)
2. Installs man pages
3. Uninstalls any existing Mininet Python package
4. Installs the Mininet Python package using pip

Sources: [Makefile:59-62]()

### Development Installation

For development work, where you want to modify the code and have changes immediately available:

```bash
make develop
```

This target:
1. Installs `mnexec` and man pages
2. Installs the Mininet Python package in "development mode" using the `-e` flag with pip

Development mode creates links to your working directory instead of copying files, so changes to the Python code take effect without reinstallation.

Sources: [Makefile:64-69]()

## Testing the Build

Mininet includes several test suites to verify the build:

| Test Target | Description |
|-------------|-------------|
| `make test` | Runs basic tests of network functionality |
| `make slowtest` | Runs more comprehensive tests including walkthrough and examples |
| `make codecheck` | Performs code style and error checking |
| `make errcheck` | Checks for errors only (faster than full codecheck) |

It's recommended to run at least the basic tests after building:

```bash
make test
```

Sources: [Makefile:26-48]()

## Documentation Generation

Mininet can generate documentation in several formats:

```bash
make man       # Generate man pages only
make doc       # Generate all documentation (requires doxygen)
```

The documentation is generated in both HTML and LaTeX formats and includes man pages for the `mn` command and `mnexec` utility.

Sources: [Makefile:71-85]()

## Customizing the Build

The build system supports several customization options through environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `PYTHON` | `python` | Python interpreter to use |
| `CC` | `cc` | C compiler to use |
| `PREFIX` | `/usr` | Installation prefix |
| `BINDIR` | `$(PREFIX)/bin` | Binary installation directory |
| `MANDIR` | `$(PREFIX)/share/man/man1` | Man page installation directory |

For example, to use Python 3 explicitly and install to a different prefix:

```bash
PYTHON=python3 PREFIX=/usr/local make install
```

Sources: [Makefile:5-16]()

## Building Specific Components

If you only need to build specific components of Mininet, you can use these targets:

### Building mnexec Only

```bash
make mnexec
```

### Installing mnexec Only

```bash
make install-mnexec
```

### Building Man Pages Only

```bash
make man
```

Sources: [Makefile:49-79]()

## Cleaning the Build

To remove all build artifacts and start with a clean state:

```bash
make clean
```

This removes build directories, compiled Python files, documentation, and built binaries.

Sources: [Makefile:23-24]()

## Extending Mininet with Custom Components

When building from source, you may want to extend Mininet with custom components. Mininet's modular architecture allows for extension in several ways:

1. **Custom Node Types**: Extend the `Node`, `Host`, `Switch`, or `Controller` classes
2. **Custom Topologies**: Create new network topologies by extending the `Topo` class
3. **Custom Link Types**: Extend the `Link` class for specialized connections

A common pattern for customization is creating partial functions, as shown in the bind.py example:

Sources: [examples/bind.py:37-56]()

## Troubleshooting Common Build Issues

| Issue | Resolution |
|-------|------------|
| Missing dependencies | Ensure all required packages are installed |
| Permission denied when installing | Use `sudo` with make commands or set appropriate permissions |
| Python version conflicts | Specify the correct Python version with the `PYTHON` variable |
| Test failures | Check system configuration and ensure all dependencies are properly installed |

## Architecture of Built Components

The following diagram shows how the built components interact in a running Mininet system:

```mermaid
graph TD
    subgraph "User Interface"
        mn["mn CLI Tool (Python)"]
        cli["Interactive CLI"]
    end
    
    subgraph "Built Components"
        mnexec["mnexec (C Utility)"]
        pymodules["Mininet Python Modules"]
    end
    
    subgraph "System Operations"
        namespace["Network Namespaces"]
        processes["Process Management"]
        scheduling["RT Scheduling"]
    end
    
    mn --> pymodules
    cli --> pymodules
    pymodules --> mnexec
    mnexec --> namespace
    mnexec --> processes
    mnexec --> scheduling
```

The central component `mnexec` handles low-level operations such as namespace management, while the Python modules provide the high-level API for creating and managing network emulations.

Sources: [mnexec.c:1-228](), [setup.py:13-42]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nat.py](examples/nat.py)
- [mininet/nodelib.py](mininet/nodelib.py)
- [mininet/test/runner.py](mininet/test/runner.py)
- [mininet/test/test_hifi.py](mininet/test/test_hifi.py)
- [mininet/test/test_nets.py](mininet/test/test_nets.py)
- [mininet/test/test_walkthrough.py](mininet/test/test_walkthrough.py)

</details>



## Purpose and Scope

This document describes Mininet's testing framework, which is used to verify the correct operation of Mininet's network emulation capabilities. It covers the test organization, how to run tests, and how to extend the framework with custom tests. For information about building Mininet from source, see [Building from Source](#5.1), and for packaging information, see [Packaging and Distribution](#5.3).

## Overview of the Testing Framework

Mininet's testing framework uses Python's standard `unittest` library to provide systematic verification of core functionality. The tests are designed to detect regressions, validate new features, and ensure performance characteristics meet expectations.

```mermaid
flowchart TD
    subgraph "Test Framework Components"
        Runner["runner.py<br>Test discovery and execution"]
        UnitTests["Python unittest<br>Standard test library"]
        CleanUp["mininet.clean<br>Environment reset"]
        Pexpect["pexpect<br>Command automation"]
    end
    
    subgraph "Test Categories"
        Walk["test_walkthrough.py<br>Basic functionality tests"]
        Nets["test_nets.py<br>Network topology tests"]
        HiFi["test_hifi.py<br>Performance tests"]
        Custom["Custom tests<br>User-defined tests"]
    end
    
    Runner --> UnitTests
    Runner --> CleanUp
    UnitTests --> Walk
    UnitTests --> Nets
    UnitTests --> HiFi
    UnitTests --> Custom
    Walk --> Pexpect
    Nets --> Pexpect
    HiFi --> Pexpect
```

Sources: [mininet/test/runner.py:1-35](), [mininet/test/test_walkthrough.py:1-15](), [mininet/test/test_nets.py:1-15](), [mininet/test/test_hifi.py:1-20]()

## Test Organization

The tests are organized into several categories, each focusing on different aspects of Mininet's functionality:

### Walkthrough Tests

These tests validate the functionality described in the Mininet walkthrough documentation, ensuring that basic features work as expected.

```mermaid
classDiagram
    class testWalkthrough {
        +prompt: String
        +setup()
        +testHelp()
        +testWireshark()
        +testBasic()
        +testHostCommands()
        +testConnectivity()
        +testSimpleHTTP()
        +testRegressionRun()
        +testTopoChange()
        +testLinkChange()
        +testVerbosity()
        +testCustomTopo()
        +testStaticMAC()
        +testSwitches()
        +testBenchmark()
        +testOwnNamespace()
        +testPythonInterpreter()
        +testLink()
        +testRemoteController()
    }
    
    class unittest.TestCase {
        +assertEqual()
        +assertTrue()
        +assertGreater()
        +assertLess()
    }
    
    unittest.TestCase <|-- testWalkthrough
```

Sources: [mininet/test/test_walkthrough.py:28-389]()

### Network Topology Tests

These tests verify that different network topologies can be created and that hosts within these topologies can communicate properly.

```mermaid
classDiagram
    class testSingleSwitchCommon {
        +switchClass: SwitchClass
        +tearDown()
        +testMinimal()
        +testSingle5()
    }
    
    class testLinearCommon {
        +switchClass: SwitchClass
        +testLinear5()
    }
    
    class testSingleSwitchOVSKernel {
        +switchClass: OVSSwitch
    }
    
    class testSingleSwitchOVSUser {
        +switchClass: OVSSwitch(datapath='user')
    }
    
    class testSingleSwitchIVS {
        +switchClass: IVSSwitch
    }
    
    class testSingleSwitchUserspace {
        +switchClass: UserSwitch
    }
    
    class testLinearOVSKernel {
        +switchClass: OVSSwitch
    }
    
    class testLinearOVSUser {
        +switchClass: OVSSwitch(datapath='user')
    }
    
    class testLinearIVS {
        +switchClass: IVSSwitch
    }
    
    class testLinearUserspace {
        +switchClass: UserSwitch
    }
    
    testSingleSwitchCommon <|-- testSingleSwitchOVSKernel
    testSingleSwitchCommon <|-- testSingleSwitchOVSUser
    testSingleSwitchCommon <|-- testSingleSwitchIVS
    testSingleSwitchCommon <|-- testSingleSwitchUserspace
    
    testLinearCommon <|-- testLinearOVSKernel
    testLinearCommon <|-- testLinearOVSUser
    testLinearCommon <|-- testLinearIVS
    testLinearCommon <|-- testLinearUserspace
```

Sources: [mininet/test/test_nets.py:21-103]()

### High Fidelity Tests

These tests validate more advanced features like link options (bandwidth, delay, loss) and CPU limitations.

```mermaid
classDiagram
    class testOptionsTopoCommon {
        +switchClass: SwitchClass
        +tearDown()
        +runOptionsTopoTest()
        +assertWithinTolerance()
        +testCPULimits()
        +testLinkBandwidth()
        +testLinkDelay()
        +testLinkLoss()
        +testMostOptions()
    }
    
    class testOptionsTopoOVSKernel {
        +switchClass: OVSSwitch
    }
    
    class testOptionsTopoOVSUser {
        +switchClass: OVSSwitch(datapath='user')
    }
    
    class testOptionsTopoIVS {
        +switchClass: IVSSwitch
    }
    
    class testOptionsTopoUserspace {
        +switchClass: UserSwitch
    }
    
    testOptionsTopoCommon <|-- testOptionsTopoOVSKernel
    testOptionsTopoCommon <|-- testOptionsTopoOVSUser
    testOptionsTopoCommon <|-- testOptionsTopoIVS
    testOptionsTopoCommon <|-- testOptionsTopoUserspace
```

Sources: [mininet/test/test_hifi.py:39-264]()

## Test Execution Flow

The typical flow of a Mininet test follows this pattern:

```mermaid
sequenceDiagram
    participant TestCase
    participant Runner as "runner.py"
    participant Mininet as "Mininet Network"
    participant Cleanup as "mininet.clean"
    
    TestCase->>Runner: Run test
    Runner->>Cleanup: Ensure clean environment
    Runner->>TestCase: Initialize test
    TestCase->>Mininet: Create network with specific parameters
    TestCase->>Mininet: Execute commands/operations
    Mininet-->>TestCase: Return results
    TestCase->>TestCase: Verify results match expectations
    TestCase->>Mininet: Tear down network
    Mininet->>Cleanup: Clean up resources
    TestCase-->>Runner: Report test results
```

Sources: [mininet/test/runner.py:16-26](), [mininet/test/test_walkthrough.py:33-36](), [mininet/test/test_nets.py:26-30](), [mininet/test/test_hifi.py:45-49]()

## Running Tests

### Running All Tests

To run all Mininet tests, use the `runner.py` script from the test directory:

```bash
sudo python mininet/test/runner.py
```

For verbose output, add the `-v` flag:

```bash
sudo python mininet/test/runner.py -v
```

Sources: [mininet/test/runner.py:29-34]()

### Running Specific Tests

To run a specific test module, you can use Python's unittest framework directly:

```bash
sudo python -m unittest mininet.test.test_walkthrough
```

To run a specific test case:

```bash
sudo python -m unittest mininet.test.test_walkthrough.testWalkthrough.testBasic
```

Sources: [mininet/test/test_walkthrough.py:62-99]()

## Test Cases in Detail

### Basic Functionality Tests

The `testWalkthrough` class in `test_walkthrough.py` contains tests for the most basic Mininet functionality:

| Test Method | Purpose |
|-------------|---------|
| `testHelp` | Verifies the help message is displayed correctly |
| `testBasic` | Tests basic CLI commands like help, nodes, net, and dump |
| `testHostCommands` | Tests host commands like ifconfig and ps |
| `testConnectivity` | Tests connectivity using ping and pingall |
| `testSimpleHTTP` | Tests setting up an HTTP server on one host and accessing it from another |
| `testCustomTopo` | Tests using a custom topology |
| `testStaticMAC` | Verifies that static MAC addresses are set correctly |

Sources: [mininet/test/test_walkthrough.py:39-191](), [mininet/test/test_walkthrough.py:262-283]()

### Network Topology Tests

The tests in `test_nets.py` verify that different network topologies function properly:

| Test Classes | Purpose |
|--------------|---------|
| `testSingleSwitchCommon` | Tests a single switch topology with different switch implementations |
| `testLinearCommon` | Tests a linear network topology with different switch implementations |

Sources: [mininet/test/test_nets.py:21-46](), [mininet/test/test_nets.py:71-81]()

### Performance Tests

The `testOptionsTopoCommon` class in `test_hifi.py` contains tests for performance-related features:

| Test Method | Purpose |
|-------------|---------|
| `testCPULimits` | Verifies that CPU limits are respected |
| `testLinkBandwidth` | Tests bandwidth limitations on links |
| `testLinkDelay` | Tests delay settings on links |
| `testLinkLoss` | Tests packet loss on links |
| `testMostOptions` | Tests a combination of CPU and link options |

Sources: [mininet/test/test_hifi.py:93-236]()

## Test Environment

The testing framework ensures a clean environment for each test by using the `mininet.clean` module to remove any existing Mininet instances.

```mermaid
flowchart LR
    subgraph "Test Environment Setup"
        RunTests["runTests()"]
        EnsureRoot["ensureRoot()"]
        Cleanup["cleanup()"]
        Discover["Discover tests"]
        Execute["Execute tests"]
    end
    
    RunTests --> EnsureRoot
    EnsureRoot --> Cleanup
    Cleanup --> Discover
    Discover --> Execute
```

Sources: [mininet/test/runner.py:16-26]()

## Creating Custom Tests

To create your own tests for Mininet, follow these steps:

1. Create a new Python file in the `mininet/test` directory or in your own project
2. Import the necessary Mininet components and unittest
3. Define a test class that inherits from `unittest.TestCase`
4. Implement test methods that start with "test"

Example structure for a custom test:

```python
from mininet.net import Mininet
from mininet.topo import Topo
from mininet.node import OVSSwitch, Controller
import unittest

class MyCustomTopo(Topo):
    def build(self):
        # Build your custom topology
        pass

class TestMyCustomFeature(unittest.TestCase):
    def setUp(self):
        # Setup code before each test
        self.net = None
        
    def tearDown(self):
        # Clean up after each test
        if self.net:
            self.net.stop()
            
    def testMyFeature(self):
        # Test your feature
        self.net = Mininet(topo=MyCustomTopo(), switch=OVSSwitch, controller=Controller)
        self.net.start()
        # Run tests...
        self.net.stop()
        
if __name__ == '__main__':
    unittest.main()
```

The official Mininet test cases provide good examples of how to structure your tests.

Sources: [mininet/test/test_walkthrough.py:28-389](), [mininet/test/test_nets.py:21-103](), [mininet/test/test_hifi.py:39-264]()

## Common Testing Tools and Utilities

### pexpect

Many Mininet tests use the `pexpect` module to automate interactive sessions:

```python
p = pexpect.spawn('mn -w')
p.expect(self.prompt)
p.sendline('h1 ping -c 1 h2')
p.expect('1 packets transmitted, 1 received')
```

This allows tests to simulate user interactions with the Mininet CLI.

Sources: [mininet/test/test_walkthrough.py:15-15](), [mininet/test/test_walkthrough.py:41-42](), [mininet/test/test_walkthrough.py:155-162]()

### Tolerance Testing

For performance tests, Mininet uses tolerance testing to account for system variability:

```python
def assertWithinTolerance(self, measured, expected, tolerance_frac, msg):
    """Check that a given value is within a tolerance of expected
    tolerance_frac: less-than-1.0 value; 0.8 would yield 20% tolerance.
    """
    upperBound = float(expected) + (1 - tolerance_frac) * float(expected)
    lowerBound = float(expected) * tolerance_frac
    # Assert that measured value is within bounds
```

This is especially important for tests that measure bandwidth, delay, or CPU usage.

Sources: [mininet/test/test_hifi.py:73-91]()

## Conclusion

Mininet's testing framework provides comprehensive validation of the network emulation platform. By using standard Python unittest functionality combined with specialized testing utilities, it ensures that all aspects of Mininet function correctly across different network topologies and with various performance parameters.

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/copyright](debian/copyright)
- [debian/source/format](debian/source/format)
- [setup.py](setup.py)

</details>



This document covers the mechanisms and processes for packaging and distributing Mininet. It explains how Mininet is packaged for both Python package distribution and Debian/Ubuntu package distribution. For information about installing Mininet, see [Installation](#1.2). For building Mininet from source, see [Building from Source](#5.1).

## Distribution Methods

Mininet supports multiple distribution methods to accommodate different user needs and installation preferences:

1. **Python Package Distribution**: Using Python's setuptools for pip installation
2. **Debian/Ubuntu Package**: Native Linux packaging for apt-based systems
3. **VM Image Distribution**: Pre-built virtual machine images

The following diagram illustrates the relationship between these distribution methods:

```mermaid
flowchart TD
    subgraph "Mininet Source Code"
        src["Source Repository"]
    end

    subgraph "Distribution Methods"
        pypi["Python Package (PyPI)"]
        deb["Debian/Ubuntu Package"]
        vm["Virtual Machine Image"]
    end

    subgraph "Installation Methods"
        pip["pip install mininet"]
        apt["apt-get install mininet"]
        vmimg["Download & Run VM"]
    end

    src --> pypi
    src --> deb
    src --> vm
    
    pypi --> pip
    deb --> apt
    vm --> vmimg
```

Sources: [setup.py:1-43](), [debian/control:1-32]()

## Python Package Distribution

Mininet uses Python's setuptools for packaging and distribution as a Python package. This allows users to install Mininet using pip.

### Package Configuration

The Python package configuration is defined in `setup.py`:

```mermaid
classDiagram
    class SetupConfiguration {
        name: "mininet"
        version: VERSION from mininet.net
        description: "Process-based OpenFlow emulator"
        author: "Bob Lantz"
        packages: ["mininet", "mininet.examples"]
        scripts: ["bin/mn"]
        license: "BSD"
        dependencies: ["setuptools"]
    }
```

Sources: [setup.py:17-43]()

The configuration specifies:
- Package name and version (imported from `mininet.net.VERSION`)
- Package metadata including description and author information
- Included packages (`mininet` and `mininet.examples`)
- Scripts to be installed (`bin/mn`)
- License information (BSD)
- Dependencies (only setuptools is explicitly required)

## Debian/Ubuntu Package

Mininet is also distributed as a Debian/Ubuntu package, allowing installation via `apt-get` on Debian-based systems.

### Package Structure

The Debian package configuration is defined in the `debian/` directory:

```mermaid
flowchart TD
    subgraph "debian/"
        control["control\nPackage metadata & dependencies"]
        changelog["changelog\nVersion history"]
        copyright["copyright\nLicense information"]
        source["source/format\nPackage format specification"]
    end

    subgraph "Mininet Package"
        pkg["mininet package"]
    end

    control --> pkg
    changelog --> pkg
    copyright --> pkg
    source --> pkg
```

Sources: [debian/control:1-32](), [debian/changelog:1-34](), [debian/copyright:1-38](), [debian/source/format:1-2]()

### Package Dependencies

The Debian package specifies both build dependencies and runtime dependencies:

| Build Dependencies | Runtime Dependencies |
|--------------------|----------------------|
| debhelper          | openvswitch-switch   |
| help2man           | telnet               |
| python-dev         | socat                |
| python-pkg-resources | iperf              |
| python-setuptools  | cgroup-bin           |
|                    | (Recommends: openvswitch-controller) |

Sources: [debian/control:7-26]()

### Package Versioning

Mininet uses a standard versioning scheme for its Debian packages, as shown in the changelog:

```
mininet (2.1.0-0ubuntu1)
mininet (2.1.0~rc1-0ubuntu1)
mininet (2.0.0-0ubuntu1)
mininet (2.0.0~rc1-0ubuntu1)
mininet (2.0.0~d4-0ubuntu1)
```

Sources: [debian/changelog:1-34]()

## Distribution Workflow

The following diagram illustrates the workflow for packaging and distributing Mininet:

```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant src as "Source Repository"
    participant build as "Build System"
    participant dist as "Distribution Channels"
    participant user as "End User"
    
    dev->>src: Commit code
    dev->>src: Update version in mininet.net
    dev->>src: Update changelog
    dev->>build: Trigger build process
    
    build->>build: Run tests
    build->>build: Build Python package
    build->>build: Build Debian package
    build->>build: Build VM image
    
    build->>dist: Upload to PyPI
    build->>dist: Upload to Debian/Ubuntu repositories
    build->>dist: Upload VM images to website
    
    user->>dist: Download/Install package
```

Sources: [setup.py:1-43](), [debian/changelog:1-34]()

## Python Package Building Process

To build the Python package, the standard setuptools commands are used:

1. Source distribution: `python setup.py sdist`
2. Wheel distribution: `python setup.py bdist_wheel`

The built packages can then be uploaded to PyPI using tools like `twine`.

Sources: [setup.py:1-43]()

## Debian Package Building Process

Building the Debian package involves these steps:

1. Update the `debian/changelog` file with new version information
2. Build the package using `dpkg-buildpackage` or `debuild`
3. Sign the package (for official distribution)
4. Upload to a Debian/Ubuntu repository

Sources: [debian/changelog:1-34](), [debian/control:1-32]()

## License and Distribution Terms

Mininet is distributed under a BSD-style license, as specified in the copyright file. This permissive license allows for broad use, modification, and redistribution with minimal restrictions.

Key points:
- Free to use, modify, and distribute
- Must include the original copyright notice
- Provided "as is" without warranty
- Restrictions on using copyright holders' names for endorsement

Sources: [debian/copyright:1-38](), [setup.py:30-38]()

## Relationship to Installation Methods

```mermaid
graph TD
    subgraph "Distribution Files"
        setup["setup.py"]
        debian["debian/*"]
    end
    
    subgraph "Installation Methods"
        pip["pip install"]
        apt["apt-get install"]
        source["Source Install"]
        vm["VM Image"]
    end
    
    setup -->|used by| pip
    setup -->|used by| source
    debian -->|used by| apt
    setup -->|indirectly used by| vm
    debian -->|indirectly used by| vm
```

Sources: [setup.py:1-43](), [debian/control:1-32]()

## Version Management

Mininet's version is defined in `mininet.net.VERSION` and referenced from both the Python package configuration and the Debian package changelog. Maintaining consistency between these is important for proper package distribution.

Sources: [setup.py:9-11](), [debian/changelog:1-34]()