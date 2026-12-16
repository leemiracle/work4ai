# Page: Overview

# Overview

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



Containernet is an extension of the Mininet network emulator that enables the use of Docker containers as hosts in emulated network topologies. This overview introduces key concepts, architecture, and capabilities of Containernet, providing a foundation for understanding how it functions and how to use it.

For detailed installation instructions, see [Installation](#3), and for basic usage examples, see [Basic Usage](#4).

## What is Containernet?

Containernet extends the [Mininet](http://mininet.org) network emulator to use Docker containers as hosts within virtual network topologies. While Mininet uses lightweight Linux network namespaces to simulate hosts, Containernet allows you to integrate full Docker containers, enabling more realistic and complex application deployments within the emulated networks.

```mermaid
graph TD
    subgraph "Containernet Architecture"
        direction TB
        Mininet["Mininet Core"] --> ContainerNet["Containernet Extensions"]
        ContainerNet --> DockerIntegration["Docker Integration"]
        
        subgraph "Host Types"
            Host["Host"] --> Docker["Docker Container Host"]
            Host --> RegularHost["Regular Mininet Host"]
        end
        
        subgraph "Network Components"
            Switch["Switches (OVS/Linux Bridge)"]
            Controller["SDN Controllers"]
            Link["Network Links"]
        end
        
        ContainerNet --> Host
        Mininet --> Switch
        Mininet --> Controller
        Mininet --> Link
    end
```

Sources: [README.md:1-42](), [mininet/net.py:1-87](), [mininet/node.py:1-53]()

## Key Features and Capabilities

Containernet enhances Mininet with the following key capabilities:

| Feature | Description |
|---------|-------------|
| Docker Integration | Use Docker containers as hosts in Mininet topologies |
| Dynamic Topology Changes | Add/remove hosts, containers, and links at runtime |
| Resource Limitation | Set CPU, memory, and network limitations for containers |
| Traffic Control | Create links with delay, bandwidth, loss, and jitter parameters |
| Container Configuration | Expose ports and set environment variables through Python API |
| Volume Mounting | Mount host directories into containers for persistent storage |

By combining network emulation with containerization, Containernet enables more realistic testing environments for network research, cloud computing, and network function virtualization (NFV) applications.

Sources: [README.md:8-21]()

## System Architecture

Containernet extends Mininet's architecture by adding Docker container support while preserving compatibility with existing Mininet features and APIs. The diagram below illustrates the core components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        direction TB
        Net["Mininet Class"] --> ContainerNet["Containernet Extensions"]
        Node["Node Base Class"] --> HostClass["Host Class"]
        HostClass --> DockerClass["Docker Class"]
        
        Link["Link Class"] --> TCLink["Traffic Control Link"]
        
        ContainerNet --> DockerIntegration["Docker API Integration"]
        DockerClass --> DockerIntegration
    end
    
    subgraph "External Systems"
        DockerEngine["Docker Engine"]
        LinuxNetworking["Linux Networking Primitives"]
        LinuxNamespaces["Linux Namespaces"]
    end
    
    DockerIntegration --> DockerEngine
    ContainerNet --> LinuxNetworking
    DockerClass --> LinuxNamespaces
```

The architecture consists of these main components:

- **Mininet Core**: Provides the base network emulation functionality
- **Docker Class**: Extends Host to support Docker containers ([mininet/node.py:714-1138]())
- **Containernet Extensions**: Modifications to Mininet to handle Docker containers
- **Linux Networking Primitives**: Used for creating virtual networks
- **Docker Engine**: Manages container lifecycle through Docker API

Sources: [mininet/node.py:1-53](), [mininet/node.py:714-805](), [mininet/net.py:125-194]()

## Class Hierarchy

Containernet implements a clear class hierarchy that extends the Mininet components:

```mermaid
classDiagram
    class Node {
        +name
        +inNamespace
        +start()
        +stop()
        +cmd()
    }
    
    class Host {
        +defaultIntf()
        +config()
    }
    
    class Docker {
        +dimage
        +resources
        +volumes
        +environment
        +updateCpuLimit()
        +updateMemoryLimit()
    }
    
    class Mininet {
        +hosts
        +switches
        +controllers
        +links
        +build()
        +start()
        +stop()
    }
    
    Node <|-- Host
    Host <|-- Docker
    Mininet --> Node : contains
    Mininet --> Docker : contains
```

The `Docker` class extends the `Host` class, which in turn extends the base `Node` class. The Docker containers are managed through the Docker Python API while maintaining the standard Mininet network interfaces.

Sources: [mininet/node.py:79-707](), [mininet/node.py:709-713](), [mininet/node.py:714-1138](), [mininet/net.py:125-259]()

## Docker Integration Implementation

The Docker integration is primarily implemented through the `Docker` class which extends `Host` from Mininet. This class manages the container lifecycle and resource limitations:

1. **Container Creation**: Creates Docker containers with specified parameters using the Docker Python API
2. **Network Integration**: Connects containers to Mininet's virtual network
3. **Resource Limitation**: Manages CPU, memory, and network constraints
4. **Runtime Management**: Provides methods for container execution and monitoring

The integration uses the Docker Python API library to interact with the Docker daemon, creating and managing containers while Mininet handles the network connectivity.

### Resource Limitation

One of Containernet's key features is the ability to set resource limits on Docker containers:

```mermaid
graph TD
    subgraph "Container Resource Limits"
        CPU["CPU Limits"] --> CPUShare["CPU Shares"]
        CPU --> CPUPeriod["CPU Period/Quota"]
        CPU --> CPUs["CPU Cores"]
        
        Memory["Memory Limits"] --> MemLimit["Memory Limit"]
        Memory --> SwapLimit["Swap Limit"]
        
        Network["Network Limits"] --> BW["Bandwidth"]
        Network --> Delay["Delay"]
        Network --> Loss["Packet Loss"]
    end
    
    CPUShare --> DockerAPI["Docker API"]
    CPUPeriod --> DockerAPI
    CPUs --> DockerAPI
    MemLimit --> DockerAPI
    SwapLimit --> DockerAPI
    
    BW --> TCIntf["TC Interface"]
    Delay --> TCIntf
    Loss --> TCIntf
```

The resource limitations are implemented using:
- Docker API for CPU and memory limits ([mininet/node.py:780-787]())
- Traffic Control (TC) for network parameters via the TCIntf class

Sources: [mininet/node.py:726-773](), [mininet/node.py:896-897](), [mininet/link.py:243-351]()

## Network Creation and Management Flow

Creating and managing networks with Docker containers follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Net as Containernet
    participant Docker as Docker Class
    participant DockerAPI as Docker API
    
    User->>Net: Create Containernet instance
    User->>Net: Add Docker container (addDocker)
    Net->>Docker: Create Docker container instance
    Docker->>DockerAPI: Create and start container
    DockerAPI-->>Docker: Return container ID
    
    User->>Net: Add switches (addSwitch)
    User->>Net: Add links (addLink)
    Net->>Docker: Connect container to network
    
    User->>Net: Start network (start)
    Net->>Docker: Configure network interfaces
    
    User->>Net: Interact with containers (CLI)
    Net->>Docker: Execute commands in container
    
    User->>Net: Stop network (stop)
    Net->>Docker: Stop and clean up containers
```

This process combines Mininet's network creation capabilities with Docker container management to create hybrid network environments.

Sources: [mininet/net.py:587-653](), [mininet/node.py:833-886](), [mininet/cli.py:45-166]()

## Command Line Interface

Containernet extends Mininet's CLI to support Docker containers:

```mermaid
graph TD
    subgraph "CLI Components"
        CLI["CLI Class"]
        Commands["Commands"]
        NodeInteraction["Node Interaction"]
        
        CLI --> Commands
        CLI --> NodeInteraction
    end
    
    Commands --> NetworkCommands["Network Commands"]
    Commands --> DockerCommands["Docker Container Commands"]
    
    NetworkCommands --> Ping["ping/pingall"]
    NetworkCommands --> Iperf["iperf"]
    NetworkCommands --> Links["links"]
    
    DockerCommands --> ContainerExec["Execute in Container"]
    DockerCommands --> ContainerStatus["Container Status"]
    
    NodeInteraction --> CommandExecution["Command Execution"]
    NodeInteraction --> OutputCapture["Output Capture"]
```

The CLI allows users to interact with the network topology and containers, execute commands inside containers, and test connectivity between network elements.

Sources: [mininet/cli.py:1-26](), [mininet/cli.py:45-95](), [mininet/cli.py:419-443]()

## Installation Options

Containernet provides two main installation methods:

1. **Bare-metal Installation**: Direct installation on a host system (preferably Ubuntu)
   - Uses Ansible playbooks for dependency management
   - Provides full functionality including resource limitations

2. **Nested Docker Deployment**: Running Containernet within a Docker container
   - Pre-built Docker image available on Docker Hub
   - Easier deployment but with some limitations (e.g., resource limitations)

Detailed instructions for both installation methods are available in the [Installation](#3) section.

Sources: [README.md:25-94](), [INSTALL:1-210]()

## Relationship to Other Projects

Containernet is related to several other network emulation and virtualization projects:

| Project | Relationship | Purpose |
|---------|--------------|---------|
| Mininet | Parent project | Network emulation platform |
| vim-emu | Extension | Multi-PoP NFV emulation platform |
| SONATA-NFV | Uses Containernet | NFV service platform |
| OpenSource MANO | Includes vim-emu | ETSI-compliant NFV MANO |
| Maxinet | Compatible | Distributed Mininet across clusters |

These relationships show Containernet's role in the broader ecosystem of network emulation and NFV research tools.

Sources: [README.md:226-238]()

## Use Cases

Containernet is particularly suited for:

1. **Network Function Virtualization (NFV) Research**: Testing deployment of containerized network functions
2. **Cloud Computing Emulation**: Creating realistic cloud infrastructure testbeds
3. **Fog/Edge Computing Experiments**: Simulating distributed edge computing scenarios
4. **Multi-access Edge Computing (MEC)**: Testing edge application deployment and networking
5. **Network Application Testing**: Evaluating applications in realistic network conditions

Its combination of container technology with network emulation makes it ideal for research and development in modern distributed computing paradigms.

Sources: [README.md:5-6](), [README.md:172-224]()

---

# Page: Core Architecture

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

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/containernet_topology_example.py](examples/containernet_topology_example.py)
- [examples/limit.py](examples/limit.py)
- [examples/nat.py](examples/nat.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/nodelib.py](mininet/nodelib.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/topolib.py](mininet/topolib.py)
- [mininet/util.py](mininet/util.py)

</details>



The Node System is the foundation of Containernet's network virtualization capabilities. It provides the core abstractions for network elements (hosts, switches, controllers) that can be connected together to form virtualized networks. This page documents the Node base class and its subclasses, focusing on their roles, structure, and functionality within the Containernet framework.

For information about Docker container integration specifically, see [Docker Integration](#2.2).

## Node System Overview

The Node System consists of a base `Node` class that defines common functionality, with specialized subclasses for different network elements:

```mermaid
classDiagram
    Node <|-- Host
    Host <|-- Docker
    Node <|-- Switch
    Switch <|-- UserSwitch
    Switch <|-- OVSSwitch
    Switch <|-- OVSBridge
    Switch <|-- IVSSwitch
    Node <|-- Controller
    Controller <|-- RemoteController
    Controller <|-- NOXController
    Controller <|-- OVSController
    Controller <|-- Ryu
    
    class Node {
      +name
      +intfs
      +ports
      +cmd()
      +sendCmd()
      +waitOutput()
      +config()
    }
    
    class Host {
      "Basic host functionality"
    }
    
    class Docker {
      +dimage
      +resources
      +volumes
      +environment
    }
    
    class Switch {
      "Base switch functionality"
    }
    
    class Controller {
      "Base controller functionality"
    }
```

Sources: [mininet/node.py:79-706](), [mininet/node.py:709-711]()

## Core Components

### Node Base Class

The `Node` class is the superclass for all network elements in Containernet. It represents a network node with its own network namespace that can execute commands and configure network interfaces.

```mermaid
graph TD
    subgraph "Node Components"
        Node["Node"]
        Shell["Command Shell"]
        Intf["Network Interfaces"]
        Namespace["Network Namespace"]
        
        Node --- Shell
        Node --- Intf
        Node --- Namespace
    end
```

Key characteristics of the Node class:

| Feature | Description |
|---------|-------------|
| Network namespace | Each node runs in its own isolated network namespace |
| Command execution | Can run commands within its namespace via `cmd()` and `sendCmd()` |
| Interface management | Tracks and manages network interfaces with `intfs`, `ports`, and `nameToIntf` |
| Configuration | Configurable MAC, IP, routes, and other networking parameters |

Sources: [mininet/node.py:79-706]()

### Node Initialization and Shell

When a Node is created, it:

1. Creates a network namespace (if `inNamespace=True`)
2. Starts a shell process in that namespace
3. Sets up communication with the shell via pipes
4. Optionally mounts private directories

```mermaid
sequenceDiagram
    participant A as "Network Code"
    participant B as "Node"
    participant C as "Shell Process"
    participant D as "Network Namespace"
    
    A->>B: __init__(name, inNamespace, ...)
    B->>B: checkSetup()
    B->>D: Create namespace
    B->>C: startShell()
    Note over C: mnexec -cdn bash
    B->>B: mountPrivateDirs()
    B->>A: Return initialized node
```

The shell process is central to Node functionality, allowing commands to be executed within the node's network namespace. It's started with `mnexec` to handle namespace creation and management.

Sources: [mininet/node.py:85-127](), [mininet/node.py:143-190]()

## Command Execution System

Nodes execute commands in their network namespace through their shell using a series of methods:

| Method | Description |
|--------|-------------|
| `sendCmd()` | Sends a command but doesn't wait for completion |
| `monitor()` | Monitors command output |
| `waitOutput()` | Waits for command completion and returns output |
| `cmd()` | Sends command, waits for completion, returns output |
| `popen()` | Returns Popen object in node's namespace |
| `pexec()` | Executes a command using popen and returns outputs |

This command execution system enables network testing, configuration, and application deployment within the virtualized network.

```mermaid
flowchart TD
    A["Node.cmd(command)"] --> B["Node.sendCmd(command)"]
    B --> C["Node.write() to shell"]
    C --> D["Command runs in namespace"]
    D --> E["Node.waitOutput()"]
    E --> F["Return results"]
```

Sources: [mininet/node.py:311-419](), [mininet/node.py:425-461]()

## Interface Management

Nodes manage their network interfaces through several data structures and methods:

```mermaid
graph TD
    subgraph "Node Interface Management"
        Node["Node"] --> Ports["ports: {intf → port#}"]
        Node --> Intfs["intfs: {port# → Intf}"]
        Node --> NameMap["nameToIntf: {name → Intf}"]
        
        Ports --- Connect["Connectivity tracking"]
        Intfs --- Access["Interface access"]
        NameMap --- Lookup["Name-based lookup"]
    end
```

Key interface management methods:

| Method | Description |
|--------|-------------|
| `addIntf()` | Adds interface to node and moves it to namespace |
| `delIntf()` | Removes interface from node's known interfaces |
| `defaultIntf()` | Returns interface for lowest port number |
| `connectionsTo()` | Returns all connections to another node |
| `intfList()` | Returns list of all interfaces sorted by port |
| `intfNames()` | Returns names of all interfaces |

Interface management enables the creation of complex network topologies by connecting nodes with virtual interfaces.

Sources: [mininet/node.py:471-676]()

## Network Configuration

Nodes can configure their network settings through several methods:

| Method | Description |
|--------|-------------|
| `setMAC()` | Sets MAC address for an interface |
| `setIP()` | Sets IP address for an interface |
| `setARP()` | Adds an ARP entry |
| `setHostRoute()` | Adds route to host |
| `setDefaultRoute()` | Sets the default route |
| `config()` | Configures multiple parameters at once |

These methods allow for complete configuration of a node's networking parameters, enabling realistic network emulation.

Sources: [mininet/node.py:559-660]()

## Host Class

The `Host` class extends `Node` and represents an end-host in the network. It's a simple subclass that retains all the functionality of the `Node` class. Hosts are the standard endpoint devices in Containernet networks.

Sources: [mininet/node.py:709-711]()

## Switch Classes

Switches connect hosts and other nodes together in the network. Containernet supports several switch implementations:

- `UserSwitch`: User-space OpenFlow reference implementation
- `OVSSwitch`: Open vSwitch-based implementation
- `OVSBridge`: Ethernet bridge using Open vSwitch
- `IVSSwitch`: Indigo Virtual Switch implementation

Each switch type has different characteristics and capabilities, particularly regarding OpenFlow support and performance.

Sources: [mininet/node.py:21-39]()

## Controller Classes

Controllers implement the OpenFlow control plane functionality and communicate with switches. Containernet supports various controller implementations:

- `Controller`: Default controller from OpenFlow reference implementation
- `OVSController`: Test controller from Open vSwitch
- `NOXController`: The NOX controller
- `Ryu`: The Ryu controller
- `RemoteController`: Custom external controllers

Controllers manage switch behavior through the OpenFlow protocol, enabling software-defined networking experiments.

Sources: [mininet/node.py:34-45]()

## Node Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Node()
    Created --> Configured: config()
    Configured --> Running: Mininet.start()
    Running --> Stopped: stop()/terminate()
    Stopped --> [*]
```

1. **Creation**: Nodes are created through their constructor
2. **Configuration**: Network parameters are configured through the `config()` method
3. **Starting**: The `Mininet.start()` method starts controllers and switches
4. **Running**: Nodes execute commands and communicate
5. **Stopping**: The `stop()` and `terminate()` methods clean up resources

Sources: [mininet/node.py:296-301](), [mininet/net.py:625-692]()

## Integration with the Network System

The Node system forms the building blocks that the Network system (`Mininet` class) uses to create complete networks.

```mermaid
graph TD
    subgraph "Network System Integration"
        Mininet["Mininet/Containernet"] --> Hosts["hosts[]"]
        Mininet --> Switches["switches[]"]
        Mininet --> Controllers["controllers[]"]
        Mininet --> Links["links[]"]
        Mininet --> NameToNode["nameToNode{}"]
        
        Hosts --> NodeH["Node instances"]
        Switches --> NodeS["Node instances"]
        Controllers --> NodeC["Node instances"]
        
        Mininet -- "addHost()" --> Node1["Create Node"]
        Mininet -- "addSwitch()" --> Node2["Create Node"]
        Mininet -- "addController()" --> Node3["Create Node"]
        Mininet -- "addLink()" --> Link["Connect Nodes"]
    end
```

The Network system:
1. Creates nodes of different types (hosts, switches, controllers)
2. Configures them with the proper parameters
3. Connects them with links
4. Manages their lifecycle

Sources: [mininet/net.py:234-257](), [mininet/net.py:298-319](), [mininet/net.py:320-339]()

## CLI Interaction with Nodes

The Command Line Interface (CLI) provides a way to interact with nodes in a running network:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Node
    
    User->>CLI: h1 ifconfig
    CLI->>CLI: Parse command
    CLI->>Node: cmd("ifconfig")
    Node-->>CLI: Output
    CLI-->>User: Display output
```

The CLI enables:
- Running commands on specific nodes
- Examining node state
- Testing connectivity between nodes
- Modifying the network at runtime

Sources: [mininet/cli.py:419-445](), [mininet/cli.py:446-489]()

## Key Node Methods Reference

Here are the most important methods of the Node class for reference:

| Method | Purpose |
|--------|---------|
| `cmd(cmdstr)` | Execute command and return output |
| `sendCmd(cmdstr)` | Send command without waiting for completion |
| `monitor()` | Monitor output from a command |
| `waitOutput()` | Wait for command to complete and return output |
| `popen(*args, **kwargs)` | Return a Popen object in node's namespace |
| `config(**params)` | Configure node parameters |
| `setIP(ip, prefixLen)` | Set IP address |
| `setMAC(mac)` | Set MAC address |
| `setDefaultRoute(route)` | Set default route |
| `intfList()` | Return list of interfaces |
| `connectionsTo(node)` | Return connections to node |

Sources: [mininet/node.py:402-418](), [mininet/node.py:311-350](), [mininet/node.py:637-655]()

## Summary

The Node System provides the foundation for Containernet's network virtualization capabilities. Through the base `Node` class and its specialized subclasses, it enables the creation of realistic network topologies with hosts, switches, and controllers, all running in their own network namespaces. The Node System's command execution, interface management, and network configuration capabilities enable a wide range of networking experiments and applications.

---

# Page: Docker Integration

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/dockerhosts.py](examples/dockerhosts.py)
- [examples/limit.py](examples/limit.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/test/test_containernet.py](mininet/test/test_containernet.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)

</details>



This page explains how Docker containers are integrated into Containernet as network hosts. Containernet extends Mininet's functionality by allowing Docker containers to participate as hosts in the emulated network, enabling more realistic network scenarios with actual containerized applications. For basic Mininet host usage, see [Node System](#2.1), and for advanced features like resource limitations, see [Resource Limitations](#4.2).

## Core Architecture

Docker integration in Containernet is primarily achieved through the `Docker` class, which extends Mininet's `Host` class to wrap and manage Docker containers. This allows containers to be treated as hosts in the network topology while providing additional container-specific functionality.

```mermaid
classDiagram
    class Node {
        +name
        +inNamespace
        +start()
        +stop()
        +cmd()
    }
    class Host {
        +IP()
        +MAC()
        +config()
    }
    class Docker {
        +dimage
        +dcmd
        +resources
        +volumes
        +environment
        +d_client
        +build()
        +updateCpuLimit()
        +updateMemoryLimit()
    }
    Node <|-- Host
    Host <|-- Docker
```

The Docker class adds container-specific functionality while maintaining compatibility with Mininet's host interfaces, allowing containers to be seamlessly incorporated into the network topology.

Sources: [mininet/node.py:714-900]()/[mininet/node.py:79-711]()

## Container Lifecycle Management

When a Docker container is added to a Containernet network, it follows a specific lifecycle from creation to termination:

```mermaid
sequenceDiagram
    participant User
    participant Containernet
    participant DockerClass
    participant DockerAPI

    User->>Containernet: addDocker(name, dimage, ...)
    Containernet->>DockerClass: __init__(name, dimage, ...)
    DockerClass->>DockerAPI: connect to Docker daemon
    DockerClass->>DockerAPI: check/pull image
    
    alt Build image if requested
        DockerClass->>DockerAPI: build image from Dockerfile
    end
    
    DockerClass->>DockerAPI: create container
    DockerClass->>DockerAPI: start container
    DockerClass-->>Containernet: Docker host created
    
    Note over DockerClass: Container running in namespace

    DockerClass->>DockerClass: configure interfaces
    DockerClass->>DockerClass: apply resource limits
    
    Containernet-->>User: Docker container object returned
```

The sequence shows how a Docker container is created, started, and configured to participate in the network topology.

Sources: [mininet/node.py:714-900]()/[mininet/net.py:234-257]()

## Creating Docker Containers

Containers can be added to a Containernet instance using the `addDocker()` method or the `Docker` class directly:

### Method 1: Using addDocker()

```python
d1 = net.addDocker('d1', ip='10.0.0.251', dimage="ubuntu:trusty")
```

### Method 2: Using the Docker class

```python
d3 = net.addHost('d3', ip='11.0.0.253', cls=Docker, dimage="ubuntu:trusty", cpu_shares=20)
```

Both approaches create a Docker container host in the network, with method 1 being more concise and method 2 providing more explicit control.

### Container Image Options

When creating containers, you have several options for specifying the Docker image:

1. **Use existing image**: Provide the image name with `dimage` parameter
2. **Build custom image**: Pass build parameters to create a new image:

```python
d2 = net.addDocker("d2", 
                   build_params={"dockerfile": "Dockerfile.custom",
                                "path": "/path/to/context",
                                "tag": "custom_image"})
```

Sources: [mininet/node.py:720-830]()/[mininet/net.py:234-257]()/[examples/dockerhosts.py:29-35]()

## Network Configuration and Connectivity

Docker containers in Containernet are integrated into the emulated network through virtual Ethernet interfaces, similar to regular Mininet hosts.

```mermaid
graph TB
    subgraph "Container Network Architecture"
        subgraph "Host Operating System"
            NS["Network Namespaces"]
            VE["veth interfaces"]
            
            subgraph "Docker Container 1"
                D1["d1"]
                D1E0["d1-eth0"]
            end
            
            subgraph "Docker Container 2"
                D2["d2"]
                D2E0["d2-eth0"]
                D2E1["d2-eth1"]
            end
            
            SW1["s1 (OVSSwitch)"]
            SW2["s2 (OVSSwitch)"]
        end
        
        D1E0 --- VE
        D2E0 --- VE
        D2E1 --- VE
        VE --- SW1
        VE --- SW2
        
        SW1 --- SW2
    end
```

### Connecting Containers

Containers are connected to the network using the standard `addLink()` method:

```python
# Connect container to a switch
net.addLink(d1, s1)

# Connect two containers directly
net.addLink(d1, d2)

# Connect with specific interface configuration
net.addLink(d2, s2, params1={"ip": "11.0.0.254/8"})
```

### Multiple Network Interfaces

Containers can have multiple network interfaces, each connected to different network segments:

```python
# Add a second interface to d2 with a different subnet
net.addLink(d2, s3, params1={"ip": "11.0.0.254/8"})
```

Sources: [mininet/node.py:477-492]()/[mininet/util.py:238-283]()/[examples/dockerhosts.py:42-50]()

## Resource Limitations

One of the most powerful features of Containernet is the ability to limit container resources, providing more realistic network conditions and application behavior. Resource limitations can be specified during container creation or updated dynamically at runtime.

### CPU Limitations

Three methods for limiting CPU usage are supported:

1. **cpu_shares**: Relative CPU priority (relative to other containers)
2. **cpu_period/cpu_quota**: Absolute CPU time limit
3. **cpuset_cpus**: Bind container to specific CPU cores

```python
# Using shares (relative priority)
d3 = net.addHost('d3', cls=Docker, dimage="ubuntu:trusty", cpu_shares=20)

# Using period/quota (absolute limit of 50%)
d2 = net.addDocker('d2', dimage="ubuntu:trusty", cpu_period=50000, cpu_quota=25000)

# Binding to specific cores
d4 = net.addDocker('d4', dimage="ubuntu:trusty", cpuset_cpus="0,1")
```

### Memory Limitations

Memory can be limited using:

1. **mem_limit**: Memory usage limit
2. **memswap_limit**: Total memory+swap limit

```python
# Limit container to 200MB RAM
d5 = net.addDocker('d5', dimage="ubuntu:trusty", mem_limit="200m")
```

### Dynamic Resource Updates

Resource limits can be updated at runtime:

```python
# Adjust CPU limit dynamically
d1.updateCpuLimit(cpu_quota=10000, cpu_period=50000)

# Adjust memory limit dynamically
d1.updateMemoryLimit(mem_limit="150m")
```

Sources: [mininet/node.py:726-787]()/[mininet/node.py:1022-1068]()

## Dynamic Topology Changes

Containernet supports adding and removing Docker containers dynamically from a running network, enabling experiments with changing topologies.

### Adding Containers During Runtime

```python
# Create a network and start it
net = Containernet(controller=Controller)
net.addController('c0')
s1 = net.addSwitch('s1')
net.start()

# Add a container dynamically
d4 = net.addDocker('d4', dimage="ubuntu:trusty")
net.addLink(d4, s1, params1={"ip": "10.0.0.254/8"})
```

### Removing Containers During Runtime

```python
# Remove a container
net.removeHost('d4')
```

Sources: [mininet/net.py:259-278]()/[examples/dockerhosts.py:62-73]()

## Advanced Container Configuration

Docker containers in Containernet can be customized with various advanced options:

### Volumes and Bind Mounts

Mount host directories or volumes inside containers:

```python
d5 = net.addDocker('d5', dimage="ubuntu:trusty", 
                   volumes=["/host/path:/container/path:rw"])
```

### Port Exposure and Binding

Expose container ports to the host:

```python
d5 = net.addDocker('d5', dimage="ubuntu:trusty", 
                   ports=[80], 
                   port_bindings={80:8080})
```

### Environment Variables

Set environment variables in containers:

```python
d6 = net.addDocker('d6', dimage="ubuntu:trusty", 
                   environment={"VAR1": "value1", "VAR2": "value2"})
```

### Docker Capabilities

Configure container capabilities (security features):

```python
d7 = net.addDocker('d7', dimage="ubuntu:trusty", 
                   cap_add=["NET_ADMIN", "SYS_ADMIN"])
```

Sources: [mininet/node.py:757-804]()/[mininet/node.py:834-857]()/[examples/dockerhosts.py:35]()

## Interacting with Containers

### Via Mininet CLI

Containers can be controlled through the standard Mininet CLI:

```
containernet> d1 ifconfig
containernet> d1 ps aux
containernet> d1 ping -c3 d2
```

### Programmatically

Containers can also be controlled programmatically:

```python
# Execute command in container and get output
output = d1.cmd('ls -la')
print(output)

# Start an application in the container
d1.cmd('python3 /app/server.py &')
```

### Starting Container Services

Containernet automatically starts the container's default command (from Dockerfile CMD or ENTRYPOINT) when the network starts:

```python
# Start the network, which also starts container services
net.start()
```

Sources: [mininet/node.py:910-948]()/[mininet/cli.py:419-445]()

## Limitations and Considerations

When using Docker containers in Containernet, be aware of these limitations:

1. **Nested Docker**: When running Containernet itself inside Docker, container resource limitations may not work properly.

2. **Host Network Access**: By default, containers cannot access the host network directly unless explicitly configured.

3. **Image Availability**: Container images must be available locally or downloadable from a registry.

4. **Root Privileges**: Containernet requires root privileges to create and manage containers and network namespaces.

5. **Container Isolation**: While network connections are emulated, other aspects of container isolation (filesystem, processes) remain intact, which may affect certain experiments.

Sources: [README.md:66-69]()/[mininet/node.py:746-747]()

## Example Usage

Here's a complete example demonstrating Docker integration in Containernet:

```python
from mininet.net import Containernet
from mininet.node import Controller
from mininet.cli import CLI
from mininet.link import TCLink

# Create network
net = Containernet(controller=Controller)
net.addController('c0')

# Add a switch
s1 = net.addSwitch('s1')

# Add regular host
h1 = net.addHost('h1', ip='10.0.0.1/24')

# Add Docker containers
d1 = net.addDocker('d1', ip='10.0.0.2/24', dimage="ubuntu:trusty")
d2 = net.addDocker('d2', ip='10.0.0.3/24', dimage="ubuntu:trusty", 
                   cpu_period=50000, cpu_quota=25000)

# Connect hosts and containers
net.addLink(h1, s1)
net.addLink(d1, s1)
net.addLink(d2, s1)

# Start network
net.start()

# Run CLI
CLI(net)

# Stop network
net.stop()
```

Sources: [examples/dockerhosts.py:16-79]()

---

# Page: Network and Link Management

# Network and Link Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/containernet_topology_example.py](examples/containernet_topology_example.py)
- [examples/limit.py](examples/limit.py)
- [examples/nat.py](examples/nat.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/nodelib.py](mininet/nodelib.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/topolib.py](mininet/topolib.py)
- [mininet/util.py](mininet/util.py)

</details>



This document explains how Containernet creates and manages virtual networks, focusing on the creation, configuration, and manipulation of network links and the underlying traffic control mechanisms. It covers the core abstractions and classes that enable network connectivity, topology creation, and traffic shaping within the virtual network environment.

For information about the Node system that these networks connect, see [Node System](#2.1).
For information about the CLI for interacting with your network, see [CLI and Interaction](#2.4).

## Network Interface Abstractions

Containernet uses Linux network interfaces and virtual Ethernet pairs (veth pairs) to create connections between nodes in the virtual network. These interfaces are managed through several key abstraction classes.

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
        +setIP(ipstr, prefixLen)
        +setMAC(macstr)
        +isUp(setUp)
        +delete()
    }
    
    class TCIntf {
        +bwCmds(bw, speedup)
        +delayCmds(delay, jitter, loss)
        +tc(cmd)
        +config(bw, delay, jitter, loss)
    }
    
    class OVSIntf {
        +type: string
    }
    
    Intf <|-- TCIntf
    Intf <|-- OVSIntf
```

The base `Intf` class ([mininet/link.py:37-242]()) represents a network interface attached to a node. It provides methods to:

- Configure IP addresses using `setIP()`
- Set MAC addresses using `setMAC()`
- Check interface status with `isUp()`
- Remove the interface with `delete()`

The `TCIntf` class extends `Intf` by adding traffic control capabilities, which is crucial for emulating realistic network conditions.

Sources: [mininet/link.py:37-242](), [mininet/link.py:243-417]()

## Link Management

Links in Containernet are created using the `Link` class, which establishes virtual connections between nodes by creating and configuring pairs of interfaces.

### Link Creation Process

```mermaid
sequenceDiagram
    participant Mininet as "Mininet.addLink()"
    participant Link as "Link Constructor"
    participant Util as "makeIntfPair()"
    participant Node1 as "node1"
    participant Node2 as "node2"
    
    Mininet->>Link: Create Link(node1, node2, ...)
    Link->>Util: makeIntfPair(intfName1, intfName2)
    Util-->>Link: Create veth pair in root namespace
    Link->>Node1: node1.addIntf(intf1)
    Link->>Node2: node2.addIntf(intf2)
    Link-->>Mininet: Return new Link object
    Mininet->>Mininet: self.links.append(link)
```

The process involves:

1. Creating a pair of virtual Ethernet interfaces in the root namespace
2. Moving each interface to its respective node's namespace
3. Configuring each interface with the appropriate IP/MAC address
4. Adding the interfaces to their respective nodes

Sources: [mininet/link.py:419-480](), [mininet/net.py:424-459](), [mininet/util.py:238-282]()

### Link Types

The standard `Link` class creates a basic veth pair, but Containernet supports different link types:

| Link Type | Description |
|-----------|-------------|
| `Link` | Basic veth pair link |
| `TCLink` | Link with traffic control capabilities |
| `OVSLink` | Link optimized for Open vSwitch |

To create a link with traffic control capabilities:

```python
# Creating a link with 10 Mbps bandwidth, 5ms delay and 2% packet loss
net.addLink(node1, node2, cls=TCLink, bw=10, delay='5ms', loss=2)
```

Sources: [mininet/link.py:419-680](), [examples/limit.py:15-56]()

## Traffic Control

One of Containernet's most powerful features is its ability to emulate different network conditions using Linux's traffic control (`tc`) mechanisms.

### Traffic Control Hierarchy

```mermaid
graph TD
    subgraph "Traffic Control Stack"
        Interface["Network Interface"]
        QDisc["Queueing Discipline (htb/hfsc/tbf)"]
        Netem["Network Emulation (netem)"]
        
        Interface --> QDisc
        QDisc --> Netem
    end
    
    subgraph "Configurable Parameters"
        BW["Bandwidth Limitation"]
        Delay["Delay"]
        Jitter["Jitter"]
        Loss["Packet Loss"]
        QSize["Queue Size"]
        
        BW --> QDisc
        Delay --> Netem
        Jitter --> Netem
        Loss --> Netem
        QSize --> Netem
    end
```

The `TCIntf` class ([mininet/link.py:243-417]()) uses the following Linux traffic control components:

1. **Queueing Disciplines (qdisc)**: Controls how packets are queued and dequeued
   - HTB (Hierarchical Token Bucket): Default method for bandwidth control
   - HFSC (Hierarchical Fair Service Curve): Alternative scheduler
   - TBF (Token Bucket Filter): Alternative scheduler

2. **Network Emulation (netem)**: Adds delay, jitter, packet loss, and other impairments

Sources: [mininet/link.py:243-301](), [mininet/link.py:303-324](), [examples/limit.py:1-62]()

### Configuring Traffic Control

The `config()` method of `TCIntf` ([mininet/link.py:332-416]()) allows you to set various traffic control parameters:

```python
# Configuring an interface with traffic control parameters
intf.config(
    bw=10,          # Bandwidth in Mbps
    delay='10ms',   # Delay
    jitter='1ms',   # Jitter
    loss=1,         # Packet loss percentage
    max_queue_size=1000  # Maximum queue size
)
```

When applied, the class generates appropriate `tc` commands that are executed on the host operating system.

Sources: [mininet/link.py:332-416](), [examples/limit.py:20-41]()

## Network Creation and Management

The `Mininet` class provides methods for creating and managing the entire network, including adding and removing nodes and links.

### Network Creation Flow

```mermaid
flowchart TD
    A["Mininet.__init__()"] --> B["Mininet.build()"]
    B --> C["Mininet.buildFromTopo()"]
    C --> D1["Mininet.addController()"]
    C --> D2["Mininet.addHost()"]
    C --> D3["Mininet.addSwitch()"]
    C --> D4["Mininet.addLink()"]
    B --> E["Mininet.configHosts()"]
    E --> F["Mininet.start()"]
```

The key methods for link management in the `Mininet` class include:

1. `addLink(node1, node2, ...)`: Creates a new link between nodes
2. `removeLink(link)`: Removes an existing link
3. `linksBetween(node1, node2)`: Returns links between two nodes
4. `delLinkBetween(node1, node2)`: Deletes links between two nodes

Sources: [mininet/net.py:424-459](), [mininet/net.py:462-496](), [mininet/net.py:497-514]()

### Dynamic Network Modification

Containernet extends Mininet by allowing dynamic modification of the network at runtime:

```python
# Add a new host to the network
h3 = net.addHost('h3')

# Add a link between h3 and an existing switch
net.addLink(h3, s1)

# Remove a host from the network
net.removeHost('h1')

# Remove a link between nodes
net.removeLink(link=None, node1='h2', node2='s1')
```

This functionality is particularly useful for emulating dynamic network changes, such as mobile nodes joining and leaving a network.

Sources: [mininet/net.py:234-257](), [mininet/net.py:259-278](), [mininet/net.py:462-496]()

## Network Topology Management

Containernet uses the `Topo` class to define network topologies as a graph of nodes and links.

### Topology Class Structure

```mermaid
classDiagram
    class Topo {
        +g: MultiGraph
        +hopts: dict
        +sopts: dict
        +lopts: dict
        +ports: dict
        +addHost(name, **opts)
        +addSwitch(name, **opts)
        +addLink(node1, node2, **opts)
        +nodes()
        +links()
    }
    
    class MultiGraph {
        +node: dict
        +edge: dict
        +add_node(node, **attrs)
        +add_edge(src, dst, **attrs)
    }
    
    Topo --> MultiGraph : uses
```

The `Topo` class ([mininet/topo.py:102-291]()) provides methods to create a network topology:

- `addHost(name, **opts)`: Add a host to the topology
- `addSwitch(name, **opts)`: Add a switch to the topology
- `addLink(node1, node2, **opts)`: Add a link between nodes

Sources: [mininet/topo.py:102-291](), [mininet/topo.py:132-162]()

### Predefined Topologies

Containernet includes several predefined topology templates:

| Topology | Description | Class |
|----------|-------------|-------|
| Single Switch | One switch connected to multiple hosts | `SingleSwitchTopo` |
| Linear | Chain of switches with hosts | `LinearTopo` |
| Tree | Tree of switches with hosts at leaves | `TreeTopo` |
| Torus | 2D torus topology (with loops) | `TorusTopo` |

For example, creating a tree topology:

```python
# Create a tree topology with depth=2 and fanout=2
topo = TreeTopo(depth=2, fanout=2)
net = Mininet(topo=topo)
```

Sources: [mininet/topolib.py:10-33](), [mininet/topolib.py:73-112](), [mininet/topo.py:295-355]()

## Port Management

Containernet manages port numbering for network interfaces when creating links.

### Port Assignment Process

```mermaid
graph TD
    subgraph "Port Assignment"
        A["Topo.addPort(src, dst, sport, dport)"]
        B["Calculate port number based on existing ports"]
        C["Store port mapping in self.ports dictionary"]
        
        A --> B
        B --> C
    end
    
    subgraph "Port Usage"
        D["Topo.port(src, dst)"]
        E["Return port numbers for the link"]
        
        D --> E
    end
```

The `addPort()` method in `Topo` ([mininet/topo.py:221-238]()) handles port assignment:

```python
def addPort(self, src, dst, sport=None, dport=None):
    # Initialize if necessary
    ports = self.ports
    ports.setdefault(src, {})
    ports.setdefault(dst, {})
    # New port: number of outlinks + base
    if sport is None:
        src_base = 1 if self.isSwitch(src) else 0
        sport = len(ports[src]) + src_base
    if dport is None:
        dst_base = 1 if self.isSwitch(dst) else 0
        dport = len(ports[dst]) + dst_base
    ports[src][sport] = (dst, dport)
    ports[dst][dport] = (src, sport)
    return sport, dport
```

This ensures that each port on a node is uniquely numbered and properly mapped to its corresponding port on the other node.

Sources: [mininet/topo.py:221-238](), [mininet/topo.py:240-253]()

## Advanced Network Features

Containernet supports several advanced networking features through its link and network management system.

### NAT Connectivity

The `NAT` node class ([mininet/nodelib.py:72-154]()) allows Containernet networks to connect to external networks:

```python
# Add NAT to connect to external networks
nat = net.addNAT()
net.addLink(nat, s1)
```

This creates Network Address Translation to allow hosts in the virtual network to communicate with external systems.

Sources: [mininet/net.py:347-369](), [mininet/nodelib.py:72-154](), [examples/nat.py:1-24]()

### Custom Topologies

You can create custom topologies by subclassing the `Topo` class and implementing the `build()` method:

```python
class MyTopo(Topo):
    def build(self, **opts):
        # Add hosts and switches
        h1 = self.addHost('h1')
        h2 = self.addHost('h2')
        s1 = self.addSwitch('s1')
        # Add links
        self.addLink(h1, s1, bw=10, delay='5ms')
        self.addLink(h2, s1, bw=10, delay='5ms')
```

This allows for the creation of arbitrarily complex network topologies.

Sources: [mininet/topo.py:102-123](), [mininet/topo.py:295-355]()

## Summary

Containernet's network and link management system provides a powerful abstraction for creating virtual networks with realistic conditions. The key components are:

1. **Interface Classes**: `Intf` and `TCIntf` for representing and configuring network interfaces
2. **Link Class**: `Link` for creating connections between nodes
3. **Traffic Control**: The ability to emulate bandwidth limitations, delay, jitter, and packet loss
4. **Topology Management**: The `Topo` class for defining network structures
5. **Dynamic Modifications**: Methods for adding and removing nodes and links at runtime

Together, these components enable the creation of complex virtual networks for testing and experimentation.

Sources: [mininet/link.py](), [mininet/net.py](), [mininet/topo.py]()

---

# Page: CLI and Interaction

# CLI and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/consoles.py](examples/consoles.py)
- [examples/emptynet.py](examples/emptynet.py)
- [examples/limit.py](examples/limit.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)

</details>



This document describes how to interact with Containernet networks through the command-line interface and other interaction methods. It covers the CLI architecture, available commands, direct node interaction, and alternative interaction approaches. For information about creating and manipulating networks through the Python API, see [Basic Usage](#4).

## CLI Architecture

The Containernet Command-Line Interface (CLI) provides a powerful way to interact with running networks. It enables users to run commands on specific nodes, monitor network status, and perform network-wide operations.

### Component Structure

```mermaid
classDiagram
    class Cmd {
        +cmdloop()
        +onecmd(line)
        +emptyline()
        +default(line)
    }
    
    class CLI {
        -mn: Mininet
        -locals: dict
        -inPoller: poll
        -inputFile: file
        +run()
        +do_nodes()
        +do_net()
        +do_dump()
        +do_pingall()
        +default(line)
        +waitForNode(node)
    }
    
    class Node {
        +cmd(cmd)
        +sendCmd(cmd)
        +monitor()
        +waitOutput()
    }
    
    class Mininet {
        +hosts: list
        +switches: list
        +controllers: list
        +ping()
        +pingAll()
        +iperf()
    }
    
    Cmd <|-- CLI
    CLI --> Mininet : controls
    CLI --> Node : sends commands to
    Mininet --> Node : contains
```

Sources: [mininet/cli.py:45-99](mininet/cli.py:45-99), [mininet/net.py:125-179](mininet/net.py:125-179), [mininet/node.py:79-137](mininet/node.py:79-137)

### Command Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI class"
    participant Mininet as "Mininet object"
    participant Node as "Node (host/switch)"
    
    User->>CLI: enters command
    
    alt Built-in command
        CLI->>CLI: process built-in command (do_*)
        CLI->>Mininet: execute network operation
        Mininet-->>CLI: return result
    else Node command (h1 ifconfig)
        CLI->>CLI: parse command
        CLI->>Node: node.sendCmd(command)
        CLI->>CLI: waitForNode(node)
        Node-->>CLI: output data
        CLI->>User: display output
    end
```

Sources: [mininet/cli.py:419-446](mininet/cli.py:419-446), [mininet/node.py:311-336](mininet/node.py:311-336), [mininet/node.py:402-418](mininet/node.py:402-418)

## Starting and Using the CLI

The Containernet CLI is typically accessed after creating and starting a network. It has a prompt that looks like `containernet>` and accepts both built-in commands and direct node commands.

### Accessing the CLI

There are two common ways to access the CLI:

1. **Automatic access** when using scripts that end with `CLI(net)`:

```python
from mininet.cli import CLI
from mininet.net import Mininet

net = Mininet()
# Create network...
net.start()
CLI(net)  # This starts the CLI and waits for user input
net.stop()
```

2. **Programmatic control** using input redirection or script files:

```python
CLI(net, script='commands.txt')  # Run commands from a file
```

Sources: [mininet/cli.py:50-73](mininet/cli.py:50-73), [examples/emptynet.py:36-37](examples/emptynet.py:36-37)

### Built-in Commands

The CLI provides numerous built-in commands for network control:

| Command | Description |
|---------|-------------|
| `help` | Display command help |
| `nodes` | List all nodes |
| `net` | List network connections |
| `dump` | Dump node info |
| `links` | Report on links |
| `ports` | Show port information for switches |
| `pingall` | Ping between all hosts |
| `pingpair` | Ping between first two hosts |
| `iperf` | Simple TCP bandwidth test |
| `iperfudp` | Simple UDP bandwidth test |
| `link` | Bring link up or down |
| `xterm` | Spawn xterm for specified nodes |
| `gterm` | Spawn gnome-terminal for nodes |
| `exit`, `quit` | Exit the CLI |
| `source` | Read commands from a file |
| `noecho` | Run command with echoing turned off |
| `sh` | Run an external shell command |
| `py` | Evaluate a Python expression |
| `px` | Execute a Python statement |
| `dpctl` | Run dpctl command on all switches |
| `time` | Measure time for a command |

Sources: [mininet/cli.py:156-387](mininet/cli.py:156-387)

### Direct Node Commands

To execute a command on a specific node, simply prefix the command with the node name:

```
containernet> h1 ifconfig
```

This runs `ifconfig` on host h1. The CLI automatically replaces node names with their IP addresses in commands:

```
containernet> h1 ping h2  # Automatically resolves h2 to its IP address
```

Sources: [mininet/cli.py:419-446](mininet/cli.py:419-446)

## Node Interaction Architecture

Node interaction in Containernet is implemented through a multi-layered command execution system that enables both interactive and non-interactive commands.

```mermaid
flowchart TD
    subgraph "Command Methods"
        node_cmd["node.cmd()"]
        node_cmdPrint["node.cmdPrint()"]
        node_sendCmd["node.sendCmd()"]
        node_monitor["node.monitor()"]
        node_waitOutput["node.waitOutput()"]
        node_popen["node.popen()"]
        node_pexec["node.pexec()"]
    end
    
    subgraph "Command Flow"
        input["Command Input"]
        shell["Node's Shell Process"]
        output["Command Output"]
    end
    
    input --> node_cmd
    input --> node_sendCmd
    
    node_cmd --> node_sendCmd
    node_cmd --> node_waitOutput
    node_sendCmd --> shell
    shell --> node_monitor
    node_monitor --> output
    node_waitOutput --> node_monitor
    
    node_cmdPrint --> node_cmd
    
    node_popen --> shell
    node_pexec --> node_popen
```

Sources: [mininet/node.py:311-336](mininet/node.py:311-336), [mininet/node.py:356-401](mininet/node.py:356-401), [mininet/node.py:402-418](mininet/node.py:402-418), [mininet/node.py:425-461](mininet/node.py:425-461)

### Key Node Command Methods

The Node class provides several methods for executing commands:

1. **node.cmd(command)** - Sends a command to a node, waits for output, and returns it
   ```python
   result = node.cmd('ifconfig')
   ```

2. **node.cmdPrint(command)** - Same as cmd but prints the output
   ```python
   node.cmdPrint('ifconfig')
   ```

3. **node.sendCmd(command)** - Sends a command without waiting for completion
   ```python
   node.sendCmd('python server.py &')
   ```

4. **node.monitor()** and **node.waitOutput()** - Used to collect output from a command sent with sendCmd
   ```python
   node.sendCmd('ls -la')
   output = node.waitOutput()
   ```

5. **node.popen(command)** - Returns a Popen object for more control
   ```python
   process = node.popen('ping', '10.0.0.1')
   ```

6. **node.pexec(command)** - Executes a command with popen and returns stdout, stderr, and exit code
   ```python
   out, err, code = node.pexec('ls -l')
   ```

Sources: [mininet/node.py:311-336](mininet/node.py:311-336), [mininet/node.py:402-424](mininet/node.py:402-424), [mininet/node.py:425-461](mininet/node.py:425-461)

## Alternative Interaction Methods

Besides the standard CLI, Containernet provides several other ways to interact with networks and nodes.

### Terminal-based Interaction

```mermaid
flowchart TD
    subgraph "Terminal Methods"
        xterm["CLI: xterm command"]
        gterm["CLI: gterm command"]
        makeTerms["makeTerms() function"]
        run_x11["runX11() function"]
    end
    
    subgraph "Network Object"
        startTerms["net.startTerms()"]
        stopXterms["net.stopXterms()"]
        net_terms["net.terms list"]
    end
    
    xterm --> makeTerms
    gterm --> makeTerms
    startTerms --> makeTerms
    makeTerms --> net_terms
    stopXterms --> net_terms
    
    run_x11 --> net_terms
```

Sources: [mininet/cli.py:292-321](mininet/cli.py:292-321), [mininet/net.py:601-616](mininet/net.py:601-616)

#### Using xterms

Xterms provide direct terminal access to specific nodes:

```
containernet> xterm h1 h2
```

This opens separate xterm windows for hosts h1 and h2, allowing direct interaction with each node.

You can also use gnome-terminal with the `gterm` command:

```
containernet> gterm h1 h2
```

Sources: [mininet/cli.py:292-304](mininet/cli.py:292-304), [mininet/cli.py:318-321](mininet/cli.py:318-321)

#### X11 Forwarding

The CLI also supports X11 forwarding to run graphical applications on nodes:

```
containernet> x h1 firefox
```

This runs Firefox on host h1, with its display forwarded to your screen.

Sources: [mininet/cli.py:306-317](mininet/cli.py:306-317)

### GUI-based Interaction

Containernet can be extended with graphical user interfaces for interaction. The `examples/consoles.py` demonstrates a Tkinter-based GUI with consoles for each network element:

```python
# Start a GUI console application for the network
from examples.consoles import ConsoleApp
app = ConsoleApp(net)
app.mainloop()
```

This creates separate console widgets for hosts, switches, and controllers, allowing parallel interaction with all nodes through a single interface.

Sources: [examples/consoles.py:278-449](examples/consoles.py:278-449)

## Programmatic Network Monitoring

Containernet provides methods for programmatic monitoring of network elements.

### Network Monitoring

The `Mininet.monitor()` method allows monitoring output from multiple hosts:

```python
for host, line in net.monitor():
    if host:
        print(f"{host.name}: {line}")
    else:
        break  # No more output
```

This is useful for collecting output from multiple hosts simultaneously, such as when running distributed applications.

Sources: [mininet/net.py:701-726](mininet/net.py:701-726)

### Process Monitoring

The `pmonitor()` utility function provides a more general way to monitor multiple processes:

```python
from mininet.util import pmonitor

popens = {}
for host in net.hosts:
    popens[host.name] = host.popen('command')

for name, line in pmonitor(popens):
    if name:
        print(f"{name}: {line}")
```

This approach gives finer control over monitoring individual processes and their output.

Sources: [mininet/util.py:454-495](mininet/util.py:454-495)

## Scripting with the CLI

The CLI supports running commands from a script file, which is useful for automation and testing.

### Command Scripts

Create a text file with CLI commands, one per line:

```
# commands.txt
nodes
h1 ifconfig
h1 ping -c 3 h2
exit
```

Then run it with:

```python
CLI(net, script='commands.txt')
```

Alternatively, use the `source` command from within the CLI:

```
containernet> source commands.txt
```

Sources: [mininet/cli.py:350-368](mininet/cli.py:350-368)

### Python Interaction in CLI

The CLI provides `py` and `px` commands for evaluating Python expressions and executing Python statements:

```
containernet> py 'h1' in net  # Evaluate expression
True
containernet> px print([h.name for h in net.hosts])  # Execute statement
['h1', 'h2']
```

This allows powerful scripting capabilities directly from the CLI.

Sources: [mininet/cli.py:184-208](mininet/cli.py:184-208)

## Best Practices for CLI Interaction

For effective network interaction with Containernet, consider these best practices:

1. **Use node.cmdPrint() for interactive debugging** - This shows command output immediately
2. **Use node.cmd() for scripts** - This captures output without displaying it
3. **Leverage sendCmd/waitOutput for long-running commands** - This avoids blocking your program
4. **Use pmonitor() for parallel monitoring** - For observing multiple hosts simultaneously
5. **Combine CLI scripts with Python code** - For complex automation scenarios
6. **Use xterms for direct interaction** - When troubleshooting specific nodes

Sources: [mininet/node.py:402-424](mininet/node.py:402-424), [mininet/util.py:454-495](mininet/util.py:454-495)

## Summary

Containernet provides multiple ways to interact with your virtual network:

1. **CLI** - Interactive command-line interface with built-in commands and direct node access
2. **Node command methods** - For programmatic control of individual nodes
3. **Terminals** - For direct access to node shells
4. **Monitoring functions** - For collecting output from multiple processes
5. **GUI options** - For visual interaction with the network

These interaction methods provide the flexibility needed for both manual testing and automated experimentation with Containernet networks.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [ansible/install.yml](ansible/install.yml)
- [ansible/install_vagrant.yml](ansible/install_vagrant.yml)
- [examples/bind.py](examples/bind.py)
- [mnexec.c](mnexec.c)
- [util/install.sh](util/install.sh)
- [util/versioncheck.py](util/versioncheck.py)
- [util/vm/build.py](util/vm/build.py)
- [util/vm/install-mininet-vm.sh](util/vm/install-mininet-vm.sh)

</details>



This page provides a comprehensive guide for installing Containernet, an extension of Mininet that allows Docker containers to be used as hosts in network emulations. Containernet offers two primary installation methods: bare-metal installation directly on a host system, and a nested Docker deployment option.

## Installation Methods Overview

```mermaid
flowchart TD
    subgraph "Installation Methods"
        BM["Bare-metal Installation"]
        DD["Docker Deployment"]
    end
    
    subgraph "Bare-metal Process"
        A1["Install Ansible"]
        A2["Clone Repository"]
        A3["Run Ansible Playbook"]
        A4["Install in Virtual Env"]
        A1 --> A2 --> A3 --> A4
    end
    
    subgraph "Docker Process"
        D1["Pull Pre-built Image"]
        D2["Build Image Locally"]
        D3["Run Container"]
        D1 --> D3
        D2 --> D3
    end
    
    BM --> A1
    DD --> D1
    DD --> D2
```

Sources: [README.md:25-95]()

## System Requirements

Before installing Containernet, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Ubuntu 22.04 LTS or newer |
| Python | Python 3 |
| Disk Space | At least 2GB free space |
| RAM | At least 2GB recommended |
| Additional | Docker CE must be installed for container functionality |

Sources: [README.md:31-32]()

## Bare-metal Installation

The bare-metal installation provides the most flexibility and full feature support, including container resource limitations. This method involves installing Containernet directly on your Ubuntu host.

### Step 1: Install Ansible

First, install Ansible which is required to run the installation playbook:

```bash
sudo apt-get install ansible
```

Sources: [README.md:35-37]()

### Step 2: Clone the Repository

Clone the Containernet repository from GitHub:

```bash
git clone https://github.com/containernet/containernet.git
```

Sources: [README.md:39-43]()

### Step 3: Run the Ansible Playbook

The Ansible playbook automates the installation of dependencies:

```bash
sudo ansible-playbook -i "localhost," -c local containernet/ansible/install.yml
```

This playbook performs several key tasks:

```mermaid
flowchart TD
    A["Begin Ansible Playbook"] --> B["Update APT Cache"]
    B --> C["Install Basic Packages"]
    C --> D["Check Docker Installation"]
    D --> E{Docker Installed?}
    E -->|No| F["Install Docker CE"]
    E -->|Yes| G["Skip Docker Installation"]
    F --> H["Install Mininet Dependencies"]
    G --> H
    H --> I["Install Containernet Binaries"]
    I --> J["Pull Docker Image for Examples"]
    J --> K["Complete Installation"]
```

Sources: [ansible/install.yml:1-66](), [util/install.sh:162-199]()

### Step 4: Install Containernet in a Virtual Environment

Starting from Ubuntu 24.04, Containernet must be installed inside a virtual environment due to setuptools limitations:

```bash
python3 -m venv venv
source venv/bin/activate
# If you want to install containernet in "edit" mode
pip install -e . --no-binary :all:
# If you want to install containernet in "normal" mode
pip install .
```

Sources: [README.md:51-60]()

## Docker-based Installation (Nested Container Deployment)

This method runs Containernet within a privileged Docker container. It's simpler to set up but has some limitations.

> **Important Note**: Container resource limitations (e.g., CPU share limits) are not supported in the nested container deployment. Use bare-metal installations if you need these features.

Sources: [README.md:66-69]()

### Option 1: Pull Pre-built Image

The simplest approach is to pull the pre-built image from Docker Hub:

```bash
docker pull containernet/containernet
```

Sources: [README.md:77-80]()

### Option 2: Build Image Locally

Alternatively, you can build the Docker image locally:

```bash
docker build -t containernet/containernet .
```

Sources: [README.md:72-74]()

### Running the Containernet Container

To run the default containernet example:

```bash
docker run --name containernet -it --rm --privileged --pid='host' --net='host' -v /var/run/docker.sock:/var/run/docker.sock containernet/containernet
```

For an interactive container with a shell:

```bash
docker run --name containernet -it --rm --privileged --pid='host' --net='host' -v /var/run/docker.sock:/var/run/docker.sock containernet/containernet /bin/bash
```

Sources: [README.md:82-92]()

If the container takes a long time to create controllers, try adding `--ulimit nofile=524288:524288` to the docker command. This addresses issues with file descriptor handling in mnexec.

Sources: [README.md:94-95](), [mnexec.c:108-110]()

## How the Installation Works

Let's examine the key components that are installed during the process:

```mermaid
graph TD
    subgraph "Containernet Installation Structure"
        CN["Containernet Core"]
        MD["Mininet Dependencies"]
        OVS["Open vSwitch"]
        DC["Docker CE"]
        PY["Python Libraries"]
        
        CN --> MD
        CN --> DC
        CN --> OVS
        CN --> PY
    end
    
    subgraph "Installation Scripts"
        AP["ansible/install.yml"]
        IS["util/install.sh"]
        MF["Makefile"]
        
        AP --> IS
        AP --> MF
    end
    
    subgraph "Key Components Installed"
        MNEXEC["mnexec utility"]
        TCPKG["Traffic Control Tools"]
        NETUTIL["Network Utilities"]
        DPKG["Docker Python Package"]
        
        MD --> MNEXEC
        MD --> TCPKG
        MD --> NETUTIL
        PY --> DPKG
    end
```

Sources: [util/install.sh:162-199](), [Makefile:52-62](), [ansible/install.yml:1-66]()

### Installation Script Functionality

The `install.sh` script handles the installation of Mininet/Containernet dependencies. It performs the following tasks:

1. Detects the Linux distribution and sets up appropriate package managers
2. Installs basic dependencies (gcc, make, socat, Python packages, etc.)
3. Installs Open vSwitch for network virtualization
4. Configures system settings for network emulation
5. Installs additional components if requested

Sources: [util/install.sh:36-75](), [util/install.sh:162-199]()

The Ansible playbook automates this process and also:
1. Updates APT package cache
2. Installs required packages
3. Sets up Docker CE if not already installed
4. Runs the `install.sh` script
5. Installs Containernet binaries
6. Downloads the Ubuntu Docker image for examples

Sources: [ansible/install.yml:1-66]()

## Troubleshooting Installation Issues

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Permission denied errors | Ensure you're using sudo for the appropriate commands |
| Docker socket access problems | Check if your user has access to the Docker socket or use sudo |
| "Error: terminal 'serial' not found" | This is usually fixed automatically by the installation process removing serial console |
| Python setuptools conflicts | Use a virtual environment as recommended (for Ubuntu 22.04+) |
| Docker networking issues in nested deployment | Ensure you're running with `--privileged --pid='host' --net='host'` flags |
| Slow controller creation | Add `--ulimit nofile=524288:524288` to the Docker run command |

### File Descriptor Handling

If you encounter issues with file descriptor handling, it's usually related to the mnexec utility which attempts to close all possible open file descriptors:

Sources: [mnexec.c:108-110](), [README.md:94-95]()

## Using Containernet After Installation

After installation, you can verify the installation by running a basic example:

```bash
sudo python3 examples/containernet_example.py
```

For Ubuntu 24.04 with a virtual environment installation:
```bash
sudo -E env PATH=$PATH python3 examples/containernet_example.py
```

Sources: [README.md:104-111]()

For more information on creating and using networks with Containernet, see [Basic Usage](#4).

## VM-based Installation (Alternative)

While not a primary installation method, Containernet can also be installed in a virtual machine using the VM creation scripts from the original Mininet project. This process creates a fully configured Ubuntu VM with Containernet pre-installed.

Sources: [util/vm/build.py:1-49](), [util/vm/install-mininet-vm.sh:1-50]()

---

# Page: Bare-metal Installation

# Bare-metal Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [ansible/install.yml](ansible/install.yml)
- [ansible/install_vagrant.yml](ansible/install_vagrant.yml)

</details>



This document provides detailed instructions for installing Containernet directly on a host system (bare-metal installation). This installation method offers full functionality, including container resource limitations, which are not available in the nested Docker deployment. For alternative installation methods, see [Docker-based Installation](#3.2) or [VM-based Installation](#3.3).

## Overview

Bare-metal installation deploys Containernet directly on your host operating system, providing the best performance and full access to all features. The installation uses Ansible playbooks to automate the setup process, ensuring all dependencies are properly installed.

```mermaid
flowchart TD
    subgraph "Bare-metal Installation Process"
        A["Prerequisites Check"] --> B["Install Ansible"]
        B --> C["Clone Repository"]
        C --> D["Run Ansible Playbook"]
        D --> E["Create Python Virtual Environment"]
        E --> F["Install Containernet Package"]
        F --> G["Verify Installation"]
    end
```

Sources: [README.md:29-62]()

## Prerequisites

Before beginning installation, ensure your system meets the following requirements:

| Requirement | Minimum Version |
|-------------|----------------|
| Operating System | Ubuntu 22.04 LTS or newer |
| Python | Python 3 |
| User Privileges | Sudo/root access |
| Disk Space | ~2GB for all dependencies |

Sources: [README.md:31]()

## Installation Steps

### 1. Install Ansible

Ansible is used to automate the installation process and ensure all dependencies are properly configured.

```bash
sudo apt-get install ansible
```

Sources: [README.md:33-37]()

### 2. Clone the Repository

Clone the Containernet repository from GitHub to get the source code.

```bash
git clone https://github.com/containernet/containernet.git
```

Sources: [README.md:38-43]()

### 3. Run the Ansible Playbook

The Ansible playbook automates the installation of all dependencies, including Docker, Python packages, and network utilities.

```bash
sudo ansible-playbook -i "localhost," -c local containernet/ansible/install.yml
```

```mermaid
flowchart LR
    subgraph "Ansible Playbook Execution"
        A["Update apt cache"] --> B["Install basic packages"]
        B --> C["Check Docker installation"]
        C --> D["Install Docker if not present"]
        D --> E["Install Mininet dependencies"]
        E --> F["Install Containernet binaries"]
        F --> G["Pull Ubuntu Docker image"]
    end
```

Sources: [ansible/install.yml:1-66](), [README.md:44-49]()

### 4. Create a Python Virtual Environment

Starting from Ubuntu 22.04, Containernet must be installed inside a Python virtual environment due to setuptools issues when installing as root.

```bash
python3 -m venv venv
source venv/bin/activate
```

Sources: [README.md:51-55]()

### 5. Install Containernet Package

Once the virtual environment is activated, install the Containernet package. There are two installation modes:

**Edit mode** (for development):
```bash
pip install -e . --no-binary :all:
```

**Normal mode** (for regular use):
```bash
pip install .
```

Sources: [README.md:56-59]()

## Installation Details

### What the Ansible Playbook Does

The Ansible playbook (`install.yml`) performs several key tasks:

1. Updates the APT package cache
2. Installs essential packages like `python3-dev`, `build-essential`, and network utilities
3. Checks for Docker CE installation and installs it if not present
4. Builds and installs Containernet dependencies using Mininet's installer script
5. Installs Containernet binaries (mnexec and manpages)
6. Downloads the Ubuntu Docker image for examples

```mermaid
graph TD
    subgraph "Components Installed"
        APT["APT Packages"]
        Docker["Docker CE"]
        Mininet["Mininet Components"]
        Containernet["Containernet Extensions"]
        Images["Docker Images"]
        
        APT --> |"Support"| Mininet
        Docker --> |"Container Runtime"| Containernet
        Mininet --> |"Base Framework"| Containernet
        Images --> |"Example Containers"| Containernet
    end
```

Sources: [ansible/install.yml:1-66]()

### System Integration

The installation integrates several components to create the Containernet system:

1. **Mininet Core** - Base network emulation framework
2. **Docker Integration** - Extensions to support Docker containers as hosts
3. **Network Management Tools** - For managing links and topologies
4. **System Utilities** - Tools like iptables for network configuration

Sources: [README.md:7-23]()

## Verifying Installation

After installation, verify that Containernet works correctly by running a basic example:

```bash
sudo -E env PATH=$PATH python3 examples/containernet_example.py
```

This command runs Containernet with root privileges while preserving the Python environment path. If successful, you should see the Containernet CLI prompt, where you can interact with the created containers:

```
containernet>
```

You can try basic commands to verify functionality:

```
containernet> d1 ifconfig  # View container d1's network configuration
containernet> d1 ping -c4 d2  # Ping from container d1 to d2
containernet> exit  # Exit the CLI
```

Sources: [README.md:97-118]()

## Running Containernet

Since Containernet requires root privileges but is installed in a Python virtual environment, you must use the following syntax to run your topologies:

```bash
sudo -E env PATH=$PATH python3 your_topology_script.py
```

The flags ensure that:
- `-E`: Preserves environment variables
- `env PATH=$PATH`: Keeps the current PATH which includes the virtual environment

Sources: [README.md:108-111]()

## Troubleshooting

If you encounter issues during installation or execution, check the following:

1. **Missing Python packages**: Ensure you've activated the virtual environment before running commands
2. **Permission issues**: Make sure you're using `sudo` for running Containernet
3. **Docker errors**: Verify Docker is running with `systemctl status docker`
4. **Network interface conflicts**: Ensure no other network services are using the same interfaces

Sources: [README.md:97-118]()

## Related Pages

- For Docker-based installation, see [Docker-based Installation](#3.2)
- For VM-based installation, see [VM-based Installation](#3.3)
- For basic usage instructions, see [Basic Usage](#4)
- For creating networks with Docker containers, see [Creating Networks with Docker Containers](#4.1)

---

# Page: Docker-based Installation

# Docker-based Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [Dockerfile](Dockerfile)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/bind.py](examples/bind.py)
- [mininet/log.py](mininet/log.py)
- [mnexec.c](mnexec.c)
- [pyproject.toml](pyproject.toml)
- [util/docker/entrypoint.sh](util/docker/entrypoint.sh)
- [util/install.sh](util/install.sh)
- [util/openflow-patches/strlcpy.patch](util/openflow-patches/strlcpy.patch)
- [util/versioncheck.py](util/versioncheck.py)
- [util/vm/build.py](util/vm/build.py)
- [util/vm/install-mininet-vm.sh](util/vm/install-mininet-vm.sh)

</details>



This page covers how to deploy Containernet using Docker, also known as "nested Docker deployment". This deployment method allows you to run Containernet inside a Docker container, which can then create and manage its own Docker containers for network emulation. 

For bare-metal installation on Ubuntu, see [Bare-metal Installation](#3.1) instead. Notably, resource limitations (such as CPU share limits) **are not supported** in the nested container deployment described on this page. If you need those features, use the bare-metal installation.

## Prerequisites

Before proceeding with Docker-based installation, ensure you have:

- Docker installed on your host system
- Sufficient privileges to run Docker containers with the `--privileged` flag
- Accessible Docker socket (typically at `/var/run/docker.sock`)

Sources: [README.md:64-69](), [Dockerfile:17-22]()

## Installation Options

There are two methods to obtain the Containernet Docker image:

### Option 1: Using Pre-built Docker Image

The easiest way to get started is to use the pre-built Docker image from Docker Hub:

```bash
docker pull containernet/containernet
```

Sources: [README.md:76-79]()

### Option 2: Building the Docker Image Locally

Alternatively, you can build the Docker image yourself from the Containernet source code:

```bash
git clone https://github.com/containernet/containernet.git
cd containernet
docker build -t containernet/containernet .
```

Sources: [README.md:71-74](), [Dockerfile:1-39]()

## Nested Container Architecture

The following diagram illustrates how Containernet works when run in a Docker container:

```mermaid
graph TD
    subgraph "Host System"
        DockerEngine["Docker Engine"]
        DockerSocket["Docker Socket"]
    end
    
    subgraph "Containernet Container"
        direction TB
        OVS["Open vSwitch Service"]
        MininetCore["Mininet Core"]
        DockerAPI["Docker API Client"]
    end
    
    subgraph "Emulated Network"
        direction TB
        Container1["Container 1"]
        Container2["Container 2"]
        VirtualSwitch["OVSSwitch"]
        Container1 --- VirtualSwitch
        Container2 --- VirtualSwitch
    end
    
    DockerSocket --> DockerAPI
    DockerEngine --> Container1
    DockerEngine --> Container2
    MininetCore --> VirtualSwitch
    MininetCore --> DockerAPI
    OVS --> VirtualSwitch
```

When using the nested container deployment:
1. The Containernet container starts and initializes OpenVSwitch
2. Containernet uses the Docker API (via the mounted Docker socket) to create containers
3. These containers are integrated into the emulated network

Sources: [util/docker/entrypoint.sh:3-4](), [README.md:66-69]()

## Running Containernet in Docker

Once you have the Containernet image (either pulled or built), you can run it with:

### Run the Default Example

```bash
docker run --name containernet -it --rm --privileged --pid='host' \
  --net='host' -v /var/run/docker.sock:/var/run/docker.sock \
  containernet/containernet
```

This command runs the default example topology.

Sources: [README.md:82-86](), [Dockerfile:38-39]()

### Get an Interactive Shell

```bash
docker run --name containernet -it --rm --privileged --pid='host' \
  --net='host' -v /var/run/docker.sock:/var/run/docker.sock \
  containernet/containernet /bin/bash
```

This gives you a shell where you can run custom commands.

Sources: [README.md:88-92](), [util/docker/entrypoint.sh:16-20]()

## Docker Command Options Explained

The Docker run command includes several important parameters:

| Parameter | Purpose |
|-----------|---------|
| `--name containernet` | Names the container "containernet" |
| `-it` | Makes the container interactive with a terminal |
| `--rm` | Automatically removes the container when it exits |
| `--privileged` | Gives the container extended privileges needed for network manipulation |
| `--pid='host'` | Uses the host's PID namespace |
| `--net='host'` | Uses the host's network namespace |
| `-v /var/run/docker.sock:/var/run/docker.sock` | Mounts the Docker socket for container creation |

Sources: [README.md:82-86](), [README.md:88-92]()

## Installation Process

This diagram shows the complete installation process for both methods:

```mermaid
flowchart TD
    Start["Start Docker-based Installation"]
    
    subgraph "Method 1: Pre-built Image"
        Pull["docker pull containernet/containernet"]
    end
    
    subgraph "Method 2: Local Build"
        Clone["git clone containernet repository"]
        Build["docker build -t containernet/containernet ."]
    end
    
    subgraph "Execution Options"
        Example["Run Default Example:\ndocker run --privileged ... containernet"]
        Shell["Get Interactive Shell:\ndocker run --privileged ... containernet /bin/bash"]
    end
    
    Start --> Method1
    Start --> Method2
    Method1 --> Pull
    Method2 --> Clone
    Clone --> Build
    
    Pull --> Execution
    Build --> Execution
    
    Execution --> Example
    Execution --> Shell
```

Sources: [README.md:71-92]()

## Container Initialization Process

When the Containernet container starts, it follows this process:

```mermaid
sequenceDiagram
    participant Host as Host System
    participant Container as Containernet Container
    participant OVS as Open vSwitch
    participant Mininet as Mininet Core
    
    Container->>OVS: Start OpenVSwitch service
    Container->>Host: Check Docker socket availability
    alt Socket not found
        Container-->>Host: Exit with error
    else Socket available
        Container->>Container: Activate Python virtual env
        alt No command specified
            Container->>Container: Start interactive bash shell
        else Command specified
            Container->>Mininet: Execute specified command
        end
    end
```

Sources: [util/docker/entrypoint.sh:1-20](), [Dockerfile:32-39]()

## Limitations and Considerations

When using the Docker-based installation, be aware of these limitations:

- **Resource Limitations**: Container resource limitations (e.g., CPU share limits) are not supported in nested container deployment. For these features, use [Bare-metal Installation](#3.1).
- **Privileged Mode Required**: The container must run in privileged mode to manipulate network interfaces.
- **Docker Socket Access**: Containernet needs access to the host's Docker socket to create containers.

Sources: [README.md:68-69]()

## Troubleshooting

### Common Issues and Solutions

- **Docker Socket Error**: If you see `Error: the Docker socket file "/var/run/docker.sock" was not found`, check that you've mounted the socket correctly.
  
  Sources: [util/docker/entrypoint.sh:6-10]()

- **Slow Controller Creation**: If controller creation is slow, add `--ulimit nofile=524288:524288` to the Docker command:

  ```bash
  docker run --ulimit nofile=524288:524288 --name containernet -it --rm --privileged --pid='host' --net='host' -v /var/run/docker.sock:/var/run/docker.sock containernet/containernet
  ```

  This increases the file descriptor limit.
  
  Sources: [README.md:94-95]()

- **Network Interface Issues**: Ensure you're using `--net='host'` to access host network interfaces.

- **Permission Problems**: Run Docker with appropriate privileges (using `sudo` if necessary).

Sources: [README.md:94-95](), [util/docker/entrypoint.sh:6-10]()

---

# Page: VM-based Installation

# VM-based Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/bind.py](examples/bind.py)
- [mnexec.c](mnexec.c)
- [util/install.sh](util/install.sh)
- [util/versioncheck.py](util/versioncheck.py)
- [util/vm/build.py](util/vm/build.py)
- [util/vm/install-mininet-vm.sh](util/vm/install-mininet-vm.sh)

</details>



This wiki page describes how to install and run Containernet in a virtual machine (VM) environment. While Containernet officially supports [bare-metal installation](#3.1) and [Docker-based installation](#3.2), VM-based installations provide additional isolation and can be useful for testing, development, and educational purposes.

## Overview of VM-based Installation Approaches

There are two primary approaches to running Containernet in a VM:

1. **Install on a new VM**: Create a fresh Ubuntu VM and install Containernet following the standard installation process
2. **Create a custom VM image**: Build a dedicated VM image with Containernet pre-installed

```mermaid
flowchart TB
    subgraph "VM-based Installation Options"
        direction TB
        A["New Ubuntu VM"] --> B["Standard Installation Process"]
        C["Custom VM Creation"] --> D["Automated Build Process"]
        
        B --> E["Running Containernet"]
        D --> E
    end
```

Sources: [README.md:24-95](), [INSTALL:1-22]()

## Option 1: Install Containernet on a New VM

This approach is straightforward and follows the standard installation process, just performed within a VM environment.

### VM Requirements

- **Operating System**: Ubuntu 22.04 LTS (recommended)
- **RAM**: Minimum 2GB (4GB recommended)
- **Disk Space**: At least 20GB
- **CPU**: 2+ cores recommended
- **Network**: NAT or bridged networking

### Installation Steps

1. **Create a new VM** using your preferred virtualization platform (VirtualBox, VMware, KVM, etc.)
2. **Install Ubuntu 22.04 LTS** on the VM
3. **Update the system**:
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   ```
4. **Install Ansible**:
   ```bash
   sudo apt-get install ansible
   ```
5. **Clone the Containernet repository**:
   ```bash
   git clone https://github.com/containernet/containernet.git
   ```
6. **Run the Ansible playbook**:
   ```bash
   sudo ansible-playbook -i "localhost," -c local containernet/ansible/install.yml
   ```
7. **Install Containernet in a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   # Install in edit mode
   pip install -e . --no-binary :all:
   # Or install in normal mode
   # pip install .
   ```

After installation, you can test Containernet by running one of the example scripts:

```bash
sudo -E env PATH=$PATH python3 examples/containernet_example.py
```

Sources: [README.md:25-117]()

## Option 2: Create a Custom VM Image

For a more reproducible solution, you can create a custom VM image with Containernet pre-installed. This is useful for distributing standardized environments for courses, workshops, or team development.

### Using the VM Build Tools

Containernet does not provide VM-specific build tools, but you can adapt the VM build tools from the original Mininet project.

```mermaid
flowchart TD
    subgraph "VM Build Process"
        direction TB
        A["ISO Download"] --> B["Base Image Creation"]
        B --> C["OS Installation"]
        C --> D["Kernel Extraction"]
        D --> E["VM Boot"]
        E --> F["Containernet Installation"]
        F --> G["VM Finalization"]
    end
```

The build process involves:

1. **Downloading an Ubuntu ISO**
2. **Creating a base disk image**
3. **Installing Ubuntu on the image**
4. **Extracting kernel files**
5. **Booting the VM**
6. **Installing Containernet**
7. **Testing and finalizing the VM**

Sources: [util/vm/build.py:1-45](), [util/vm/build.py:95-250]()

### Adapting install-mininet-vm.sh for Containernet

The Mininet project provides a `install-mininet-vm.sh` script that can be adapted for Containernet. You can modify this script to install Containernet instead of Mininet.

Steps to adapt the script:

1. Create a new Ubuntu VM using your virtualization platform
2. Download the script in the VM:
   ```bash
   wget https://raw.githubusercontent.com/containernet/containernet/master/util/vm/install-mininet-vm.sh
   ```
3. Modify the script to use Containernet:
   ```bash
   # Around line 28, change:
   # git clone https://github.com/mininet/mininet
   # To:
   git clone https://github.com/containernet/containernet
   
   # Around line 41-42, change:
   # time PYTHON=python2 mininet/util/install.sh -n
   # time PYTHON=python3 mininet/util/install.sh
   # To:
   time PYTHON=python3 containernet/util/install.sh -n
   ```
4. Execute the modified script:
   ```bash
   chmod +x install-mininet-vm.sh
   ./install-mininet-vm.sh
   ```

Sources: [util/vm/install-mininet-vm.sh:1-50]()

## VM Configuration Best Practices

### System Configuration

For optimal performance, consider these VM configurations:

1. **Network Configuration**:
   - Use bridged networking for direct network access
   - NAT is sufficient for basic examples

2. **System Resources**:
   - **CPU**: Enable virtualization extensions (VT-x/AMD-V)
   - **Memory**: 4GB+ for complex topologies
   - **Disk**: SSD storage for better performance

3. **VM Settings**:
   - Disable IPv6 to avoid networking issues
   - Set up port forwarding for remote access if needed

### VM Post-Installation Tasks

After installing Containernet, perform these tasks for better usability:

1. **Update the system**:
   ```bash
   sudo apt-get update && sudo apt-get upgrade
   ```

2. **Install additional tools**:
   ```bash
   sudo apt-get install vim tcpdump wireshark git
   ```

3. **Configure SSH for remote access** (optional):
   ```bash
   sudo apt-get install openssh-server
   ```

4. **Create a VM snapshot** after successful installation

Sources: [util/install.sh:650-730]()

## Architecture of a Containernet VM

The following diagram shows the key components of a Containernet VM and how they interact:

```mermaid
flowchart TB
    subgraph "VM Host"
        subgraph "Containernet VM"
            direction TB
            OS["Ubuntu OS"]
            
            subgraph "Containernet Components"
                MinCore["Mininet Core"]
                DockerIntg["Docker Integration"]
                NetworkMgmt["Network Management"]
                CLI["Command Line Interface"]
            end
            
            subgraph "Container Manager"
                Docker["Docker Engine"]
                Images["Docker Images"]
            end
            
            subgraph "Network Stack"
                OVS["Open vSwitch"]
                Namespaces["Network Namespaces"]
                TC["Traffic Control"]
            end
            
            OS --> MinCore
            OS --> Docker
            OS --> OVS
            
            MinCore --> DockerIntg
            MinCore --> NetworkMgmt
            MinCore --> CLI
            
            DockerIntg --> Docker
            NetworkMgmt --> OVS
            NetworkMgmt --> Namespaces
            NetworkMgmt --> TC
            
            Docker --> Images
        end
    end
```

Sources: [README.md:1-20](), [util/install.sh:400-460]()

## VM Image Distribution

If you create a custom VM image with Containernet, you may want to distribute it to others. Here are some recommendations:

1. **Clean the VM before distribution**:
   - Remove unnecessary packages
   - Clear bash history and temporary files
   - Reset SSH keys

2. **Export formats**:
   - **.ova/.ovf**: Compatible with VirtualBox, VMware, and other platforms
   - **.qcow2**: For QEMU/KVM users
   - **.vmdk**: For VMware users

3. **Distribution methods**:
   - File sharing services (for smaller images)
   - Academic/institutional repositories
   - Torrent distribution (for larger user base)

Sources: [util/vm/build.py:779-825](), [util/install.sh:780-828]()

## Common Issues and Troubleshooting

### Networking Issues

1. **No network connectivity within containers**:
   - Ensure Docker is properly installed
   - Check if Open vSwitch is running: `sudo service openvswitch-switch status`
   - Verify the VM has proper network access

2. **Performance problems**:
   - Increase VM memory and CPU allocation
   - Ensure virtualization extensions are enabled

3. **Docker-related issues**:
   - Check Docker service: `sudo service docker status`
   - Verify Docker API access: `docker ps`

### Installation Failures

1. **Ansible playbook errors**:
   - Check internet connectivity
   - Ensure you have sufficient permissions

2. **Python environment issues**:
   - Verify Python version: `python3 --version`
   - Check virtual environment activation

Sources: [README.md:93-117]()

## Conclusion

VM-based installations provide a flexible way to run Containernet in an isolated environment. Whether you choose to install on a new VM or create a custom VM image, this approach offers a good balance of isolation, reproducibility, and ease of use.

For production environments or more advanced use cases, consider the [bare-metal installation](#3.1) option, which provides better performance but requires direct access to the host system.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/dockerhosts.py](examples/dockerhosts.py)
- [examples/limit.py](examples/limit.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)

</details>



This page covers the fundamental operations for creating and interacting with network topologies using Containernet. For installation instructions, see [Installation](#3), and for more advanced features like resource limitations and dynamic topology changes, see [Advanced Features](#5).

## Basic Workflow

Using Containernet involves a sequence of operations to create and manage your network:

```mermaid
flowchart TD
    Create["Create Containernet\nInstance"] --> AddComp["Add Network\nComponents"]
    AddComp --> Link["Create Links\nBetween Components"]
    Link --> Start["Start Network"]
    Start --> Interact["Interact with Network\n(CLI/Commands)"]
    Interact --> Stop["Stop Network"]
```

Sources: [mininet/net.py:125-194](), [README.md:97-119]()

## Creating a Containernet Instance

Containernet extends Mininet to add Docker container support:

```mermaid
classDiagram
    Mininet <|-- Containernet
    class Mininet {
        +__init__(topo, switch, host, controller, etc)
        +addHost()
        +addSwitch()
        +addController()
        +addLink()
        +start()
        +stop()
    }
    class Containernet {
        +addDocker()
        +removeHost()
        +removeLink()
    }
```

To create a basic Containernet instance, you specify parameters like the controller type and IP addressing range:

| Parameter | Description | Default |
|-----------|-------------|---------|
| topo | Topology object | None |
| switch | Default switch class | OVSKernelSwitch |
| host | Default host class | Host |
| controller | Default controller class | DefaultController |
| ipBase | Base IP range | '10.0.0.0/8' |
| inNamespace | Run in namespace | False |
| autoSetMacs | Set MAC addresses automatically | False |
| autoStaticArp | Set static ARP entries | False |

Sources: [mininet/net.py:125-194]()

## Adding Network Components

### Controllers and Switches

Controllers manage the network while switches connect the hosts:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Net as "Containernet"
    participant Ctrl as "Controller"
    participant Sw as "Switch"
    
    App->>Net: addController("c0")
    Net->>Ctrl: Create controller instance
    Net-->>App: Return controller object
    
    App->>Net: addSwitch("s1")
    Net->>Sw: Create switch instance
    Net-->>App: Return switch object
```

Sources: [mininet/net.py:298-320](), [mininet/net.py:320-339]()

### Docker Containers

The primary feature of Containernet is adding Docker containers as hosts:

```mermaid
classDiagram
    Node <|-- Host
    Host <|-- Docker
    
    class Node {
        +cmd(command)
        +sendCmd(command)
        +waitOutput()
    }
    
    class Host {
        +defaultIntf()
        +config(mac, ip, etc)
    }
    
    class Docker {
        +__init__(name, dimage, dcmd, etc)
        +updateCpuLimit(cpu_quota, cpu_period)
        +updateMemoryLimit(mem_limit)
    }
```

Docker containers can be customized with various parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| dimage | Docker image to use | "ubuntu:trusty" |
| dcmd | Command to run in container | "/bin/bash" |
| cpu_quota | CPU quota in microseconds | 25000 |
| cpu_period | CPU period in microseconds | 50000 |
| cpu_shares | CPU shares (relative weight) | 20 |
| mem_limit | Memory limit | "512m" |
| volumes | Mounted volumes | ["/host/path:/container/path:rw"] |
| ports | Exposed ports | [80, 443] |
| environment | Environment variables | {"ENV_VAR": "value"} |

Sources: [mininet/node.py:714-903]()

## Creating Links

Links connect nodes together in the network:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Net as "Containernet"
    participant Link as "Link Class"
    participant N1 as "Node 1"
    participant N2 as "Node 2"
    
    App->>Net: addLink(node1, node2, params...)
    Net->>Link: Create link instance
    Link->>N1: Connect interface to node1
    Link->>N2: Connect interface to node2
    Net-->>App: Return link object
```

Links can be customized with traffic control parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| bw | Bandwidth in Mbps | 10 |
| delay | Link delay | "10ms" |
| loss | Packet loss percentage | 1 |
| max_queue_size | Maximum queue size | 1000 |

Sources: [mininet/net.py:424-458](), [mininet/link.py:36-243](), [mininet/link.py:243-385]()

## Starting the Network

The `start()` method initializes all components and connections:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Net as "Containernet"
    participant Ctrl as "Controllers"
    participant Sw as "Switches"
    participant Host as "Hosts/Containers"
    
    App->>Net: start()
    Net->>Ctrl: Start controllers
    Net->>Sw: Start switches
    Sw->>Ctrl: Connect to controllers
    Net->>Host: Configure hosts
    Net-->>App: Network running
```

This process:
1. Starts all controllers
2. Starts all switches and connects them to controllers
3. Configures hosts/containers
4. Establishes network connections

Sources: [mininet/net.py:625-654]()

## Interacting with the Network

### Command-Line Interface (CLI)

The CLI provides an interactive way to manage the network:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Net as "Containernet"
    participant Node
    
    User->>CLI: Enter command
    CLI->>Net: Parse command
    
    alt Node Command (e.g., "d1 ifconfig")
        Net->>Node: Execute command on node
        Node-->>Net: Return result
        Net-->>CLI: Forward result
    else Network Command (e.g., "pingall")
        Net->>Net: Execute network command
        Net-->>CLI: Return result
    end
    
    CLI-->>User: Display result
```

Common CLI commands:

| Command | Description |
|---------|-------------|
| nodes | List all nodes |
| net | Show network connections |
| dump | Show node information |
| h1 ifconfig | Run 'ifconfig' on host h1 |
| d1 ls | Run 'ls' on Docker container d1 |
| pingall | Test connectivity between all hosts |
| iperf | Test bandwidth between hosts |
| exit | Exit the CLI |

Sources: [mininet/cli.py:45-189](), [mininet/cli.py:419-446]()

### Programmatic Interaction

You can also interact with nodes programmatically:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Node
    participant Net as "Containernet"
    
    App->>Node: cmd("command")
    Node-->>App: Return command output
    
    App->>Net: ping([node1, node2])
    Net->>Node: Execute ping
    Net-->>App: Return ping results
```

The `cmd()` method executes a command on a node and returns the output, while network methods like `ping()` test connectivity between nodes.

Sources: [mininet/node.py:402-418](), [mininet/net.py:751-797]()

## Stopping the Network

The `stop()` method cleans up all resources:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Net as "Containernet"
    participant Ctrl as "Controllers"
    participant Link as "Links"
    participant Sw as "Switches"
    participant Host as "Hosts/Containers"
    
    App->>Net: stop()
    Net->>Ctrl: Stop controllers
    Net->>Link: Stop links
    Net->>Sw: Stop switches
    Net->>Host: Terminate hosts/containers
    Net-->>App: Network stopped
```

This ensures all containers, switches, and controllers are properly terminated.

Sources: [mininet/net.py:655-692]()

## Example Workflows

### Simple Network with Docker Containers

A basic network with two Docker containers connected to a switch:

```mermaid
graph TD
    d1["Docker Container (d1)"] --- s1["Switch (s1)"]
    d2["Docker Container (d2)"] --- s1
```

The example in `dockerhosts.py` demonstrates creating two Docker containers connected through a switch. After network initialization, it verifies connectivity with ping tests and provides CLI access for further interaction.

Sources: [examples/dockerhosts.py:16-79]()

### Resource-Limited Network

A network with resource-constrained Docker containers:

```mermaid
graph TD
    d1["Docker Container (d1)<br>CPU: 50% limited<br>Memory: 512MB"] --- s1["Switch (s1)"]
    d2["Docker Container (d2)<br>CPU shares: 20"] --- s1
```

The `limit.py` example shows how to create network elements with CPU and bandwidth limitations, which is particularly useful for realistic network testing.

Sources: [examples/limit.py:20-56]()

## Common Usage Patterns

### Running Commands on Containers

To execute commands on a Docker container, you can use the CLI with the container name followed by the command:

```
containernet> d1 ifconfig
containernet> d1 ping -c4 d2
```

This executes commands directly within the Docker container's namespace.

Sources: [mininet/cli.py:419-446](), [README.md:113-116]()

### Testing Network Connectivity

Containernet provides built-in methods to test network connectivity:

| Command | Description |
|---------|-------------|
| pingall | Ping between all hosts |
| pingpair | Ping between first two hosts |
| iperf | Test bandwidth between hosts |

These commands help verify that your network is correctly configured and functional.

Sources: [mininet/cli.py:212-268]()

### Inspecting Network State

You can examine the current state of the network using CLI commands:

| Command | Description |
|---------|-------------|
| net | Show node connections |
| intfs | List all interfaces |
| links | Show link status |
| ports | Show port mapping for switches |

These commands provide a comprehensive view of your network's configuration.

Sources: [mininet/cli.py:162-175](), [mininet/cli.py:270-274](), [mininet/cli.py:388-391]()

---

# Page: Creating Networks with Docker Containers

# Creating Networks with Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/dockerhosts.py](examples/dockerhosts.py)

</details>



This document explains how to create and manage network topologies with Docker containers using Containernet. It covers basic network creation, Docker container configuration, and dynamic topology manipulation. For information about resource limitations for Docker containers, see [Resource Limitations](#4.2). For information about dynamic topology changes, see [Dynamic Topology Changes](#4.3).

## Overview of Docker Containers in Containernet

Containernet extends Mininet to enable Docker containers to be used as hosts in network topologies. Unlike traditional Mininet hosts, Docker containers can run complete software stacks with minimal overhead, providing a more realistic network emulation environment.

```mermaid
graph TD
    subgraph "Containernet Architecture"
        Mininet(("Mininet"))
        Containernet(("Containernet"))
        Node(("Node"))
        Host(("Host"))
        Docker(("Docker"))
        
        Mininet --> Containernet
        Mininet --> Node
        Node --> Host
        Host --> Docker
        Containernet --> Docker
    end
```

Sources: [README.md:9-11](), [CONTRIBUTORS:87-89]()

## Basic Network Creation

Creating a network with Docker containers requires using the `Containernet` class instead of standard Mininet and using the `addDocker()` method to add Docker container hosts.

### Creating a Containernet Network

```python
from mininet.net import Containernet
from mininet.node import Controller, Docker
from mininet.cli import CLI
from mininet.log import setLogLevel, info

# Create Containernet instance
net = Containernet(controller=Controller)

# Add controller
net.addController('c0')
```

Sources: [examples/dockerhosts.py:9-23]()

### Adding Docker Containers

Docker containers can be added using the `addDocker()` method or by using the `addHost()` method with the `cls=Docker` parameter.

```mermaid
graph LR
    subgraph "Network Topology"
        C0["Controller (c0)"]
        S1["Switch (s1)"]
        S2["Switch (s2)"]
        H1["Host (h1)"]
        H2["Host (h2)"]
        D1["Docker (d1)"]
        D2["Docker (d2)"]
    end
    
    C0 --- S1
    C0 --- S2
    H1 --- S1
    D1 --- S1
    H2 --- S2
    D2 --- S2
    S1 --- S2
```

Basic syntax for adding Docker containers:

```python
# Add a basic Docker container
d1 = net.addDocker('d1', ip='10.0.0.251', dimage="ubuntu:trusty")

# Alternative syntax using addHost with Docker class
d3 = net.addHost('d3', ip='11.0.0.253', cls=Docker, dimage="ubuntu:trusty")
```

Sources: [examples/dockerhosts.py:29-33](), [README.md:9-10]()

## Docker Container Configuration

### Basic Parameters

When adding Docker containers, you can specify several parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `name` | Container name | 'd1' |
| `ip` | IP address | '10.0.0.251' |
| `dimage` | Docker image | 'ubuntu:trusty' |
| `cpu_period` | CPU period in μs | 50000 |
| `cpu_quota` | CPU quota in μs | 25000 |
| `cpu_shares` | CPU shares | 20 |
| `volumes` | Host volumes to mount | ["/:/mnt/vol1:rw"] |
| `ports` | Container ports to expose | [9999] |
| `port_bindings` | Map container ports to host | {9999:9999} |
| `publish_all_ports` | Publish all ports | True |

Sources: [examples/dockerhosts.py:30-35](), [README.md:16-21]()

### Advanced Container Features

Containernet allows for advanced Docker features like volume mounting and port exposure:

```python
# Container with volume mounting and port exposure
d5 = net.addDocker('d5', 
                  dimage="ubuntu:trusty",
                  volumes=["/:/mnt/vol1:rw"],
                  ports=[9999],
                  port_bindings={9999:9999},
                  publish_all_ports=True)
```

Sources: [examples/dockerhosts.py:35](), [README.md:21]()

## Creating Network Topologies

### Adding Switches and Links

Containernet uses the same methods as Mininet for adding switches and creating links:

```python
# Add switches
s1 = net.addSwitch('s1')
s2 = net.addSwitch('s2')

# Create links
net.addLink(h1, s1)
net.addLink(s1, d1)
net.addLink(h2, s2)
net.addLink(d2, s2)
net.addLink(s1, s2)
```

Traffic control parameters can be added to links:

```python
# Add a link with traffic control parameters
net.addLink(s1, s2, cls=TCLink, delay="100ms", bw=1, loss=10)
```

Sources: [examples/dockerhosts.py:37-48](), [README.md:22]()

### Multi-interface Docker Containers

Docker containers can have multiple network interfaces by adding additional links:

```python
# Add a second interface to a Docker container
net.addLink(d2, s3, params1={"ip": "11.0.0.254/8"})
```

Sources: [examples/dockerhosts.py:50]()

## Dynamic Topology Management

One of Containernet's key features is the ability to modify network topology at runtime.

```mermaid
sequenceDiagram
    participant User
    participant Net as Containernet
    participant Docker as DockerHost
    participant Switch as OVSSwitch
    
    User->>Net: Create network
    User->>Net: Start network
    Note over Net: Network is running
    User->>Net: addDocker('d4', dimage="ubuntu:trusty")
    Net->>Docker: Create Docker container
    Docker-->>Net: Container created
    User->>Net: addLink(d4, s1, params1={"ip": "10.0.0.254/8"})
    Net->>Docker: Create interface
    Net->>Switch: Create interface
    Net->>Net: Connect interfaces
    Note over Net: New container connected
```

### Adding Containers at Runtime

```python
# Add a Docker container at runtime
d4 = net.addDocker('d4', dimage="ubuntu:trusty")

# Add a link with IP address
net.addLink(d4, s1, params1={"ip": "10.0.0.254/8"})

# Alternative ways to set IP
# d4.defaultIntf().ifconfig("10.0.0.254 up")
# d4.setIP("10.0.0.254")
```

Sources: [examples/dockerhosts.py:62-68](), [README.md:13-15]()

## Starting the Network and Testing Connectivity

After configuring your network, you can start it and test connectivity:

```python
# Start the network
net.start()

# Test connectivity between containers
net.ping([d1, d2])

# Custom ping with specific destination IP
net.ping([d1], manualdestip="10.0.0.252")

# Start the CLI
CLI(net)

# Stop the network when done
net.stop()
```

Sources: [examples/dockerhosts.py:53-79](), [README.md:105-117]()

## Complete Example

Here's a reference to a complete example from the Containernet repository that demonstrates creating a network with Docker containers:

[examples/dockerhosts.py:1-84]()

Additionally, the Containernet repository includes a basic client-server example that demonstrates real application usage:

[README.md:120-151]()

This example shows how to create a web server container and a client container and how to make them communicate over the emulated network.

## Integration with Docker Ecosystem

Containernet integrates with the Docker ecosystem by using the Docker Python API to create and manage containers. All standard Docker features are supported, including:

1. Container image selection (any valid Docker image can be used)
2. Resource constraints (CPU, memory)
3. Volume mounting (for persistent storage)
4. Port exposure and mapping (for external access)

Sources: [README.md:5-21]()

## Conclusion

Creating networks with Docker containers in Containernet provides a powerful way to build realistic network emulations using containerized applications. This document covered the basics of creating networks, adding and configuring Docker containers, and dynamically modifying topologies at runtime.

For more advanced use cases, refer to the related wiki pages:
- [Resource Limitations](#4.2) for details on limiting container resources
- [Dynamic Topology Changes](#4.3) for more advanced topology manipulation
- [Advanced Network Examples](#7.3) for complex example topologies

---

# Page: Resource Limitations

# Resource Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/controllers2.py](examples/controllers2.py)
- [examples/cpu.py](examples/cpu.py)
- [examples/dockerhosts.py](examples/dockerhosts.py)
- [examples/linearbandwidth.py](examples/linearbandwidth.py)
- [examples/linuxrouter.py](examples/linuxrouter.py)
- [examples/mobility.py](examples/mobility.py)
- [examples/multitest.py](examples/multitest.py)
- [examples/numberedports.py](examples/numberedports.py)
- [examples/popen.py](examples/popen.py)
- [examples/popenpoll.py](examples/popenpoll.py)
- [examples/scratchnet.py](examples/scratchnet.py)
- [examples/scratchnetuser.py](examples/scratchnetuser.py)
- [examples/sshd.py](examples/sshd.py)
- [examples/treeping64.py](examples/treeping64.py)

</details>



## Overview

This page documents how to apply resource limitations to hosts and containers in Containernet. Resource limitations are crucial for creating realistic network emulations by constraining CPU, memory, and network bandwidth. These limitations allow network designers to simulate real-world scenarios where devices have limited computational capabilities or where network links have specific performance characteristics.

For information about dynamically modifying your topologies at runtime, see [Dynamic Topology Changes](#4.3).

## CPU Limitations

Containernet provides several mechanisms to limit CPU resources for both regular hosts and Docker containers. This allows for realistic emulation of devices with varying computational capabilities.

### CPU Limitations for Docker Containers

When adding Docker containers to your network, you can specify CPU limitations using three primary parameters:

- `cpu_period`: Specifies the period of CPU bandwidth assignment in microseconds
- `cpu_quota`: Specifies the quota of CPU bandwidth available in microseconds
- `cpu_shares`: Sets relative CPU shares between containers

```python
# Example of setting CPU limitations for Docker containers
d2 = net.addDocker('d2', ip='10.0.0.252', dimage="ubuntu:trusty", 
                  cpu_period=50000, cpu_quota=25000)
d3 = net.addHost('d3', ip='11.0.0.253', cls=Docker, 
                dimage="ubuntu:trusty", cpu_shares=20)
```

The `cpu_period` and `cpu_quota` parameters work together to define a CPU bandwidth limit. In the example above, container `d2` is limited to 50% of CPU time (25000/50000 = 0.5 or 50%).

The `cpu_shares` parameter allows for proportional CPU allocation when multiple containers compete for resources. In the example, `d3` has 20 CPU shares, which means it will receive proportionally less CPU time compared to containers with higher share values.

Sources: [examples/dockerhosts.py:30-34]()

### CPU Limitations for Regular Hosts

For regular Mininet hosts, you can use the `CPULimitedHost` class to apply CPU limitations:

```python
from mininet.node import CPULimitedHost

host = custom(CPULimitedHost, sched='cfs', period_us=100000, cpu=0.5)
net = Mininet(topo=topo, host=host)
```

The parameters for `CPULimitedHost` include:
- `sched`: CPU scheduler to use ('rt' for real-time or 'cfs' for completely fair scheduler)
- `period_us`: CPU bandwidth period in microseconds
- `cpu`: CPU allocation as a fraction of total CPU time

Sources: [examples/cpu.py:38-53]()

## Flow of CPU Resource Allocation

```mermaid
flowchart TD
    subgraph "Resource Limitation Methods"
        D["Docker Container Limitation"]
        H["Host CPU Limitation"]
    end
    
    subgraph "Docker Parameters"
        DC["Container Creation"]
        DP["cpu_period"]
        DQ["cpu_quota"]
        DS["cpu_shares"]
        DC --> DP
        DC --> DQ
        DC --> DS
    end
    
    subgraph "Host Parameters"
        HC["CPULimitedHost"]
        HP["period_us"]
        HF["cpu fraction"]
        HS["sched type"]
        HC --> HP
        HC --> HF
        HC --> HS
    end
    
    D --> DC
    H --> HC
    
    subgraph "Linux Kernel"
        CG["cgroups CPU Controller"]
    end
    
    DP --> CG
    DQ --> CG
    DS --> CG
    HP --> CG
    HF --> CG
    HS --> CG
```

Sources: [examples/dockerhosts.py:30-34](), [examples/cpu.py:38-53]()

## Memory Limitations

Containernet supports memory limitations for Docker containers, allowing you to simulate devices with constrained memory resources.

### Memory Limitations for Docker Containers

When adding Docker containers, you can specify memory limitations using the following parameters:

- `mem_limit`: Sets the memory limit for the container (e.g., '128m', '1g')
- `memswap_limit`: Sets the memory+swap limit for the container

```python
# Example of setting memory limitations for Docker containers
d1 = net.addDocker('d1', ip='10.0.0.251', dimage="ubuntu:trusty", 
                  mem_limit='256m', memswap_limit='512m')
```

Sources: [examples/dockerhosts.py:30-35]()

## Network Limitations

Containernet provides extensive support for network limitations, allowing you to control bandwidth, delay, packet loss, and other characteristics of network links.

### Bandwidth and Delay Limitations

The `TCLink` class is used to create links with specific performance characteristics:

```python
from mininet.link import TCLink

# Create a link with bandwidth and delay constraints
net.addLink(h1, s1, cls=TCLink, delay='10ms', bw=10)  # 10 Mbps, 10ms delay
```

Parameters for `TCLink` include:
- `bw`: Bandwidth in Mbps
- `delay`: Added delay in ms
- `loss`: Packet loss as a percentage
- `max_queue_size`: Maximum queue size in packets
- `use_htb`: Use Hierarchical Token Bucket for bandwidth limiting

Sources: [examples/linearbandwidth.py:90-93]()

## Resource Limitation Architecture

```mermaid
graph TD
    subgraph "Containernet Resource Limitation"
        CN["Containernet Network"]
        DN["Docker Node"]
        HN["Host Node"]
        NL["Network Links"]
        
        CN --> DN
        CN --> HN
        CN --> NL
    end
    
    subgraph "CPU Limitation Components"
        CP["CPU Period/Quota"]
        CS["CPU Shares"]
        CL["CPULimitedHost"]
        
        DN --> CP
        DN --> CS
        HN --> CL
    end
    
    subgraph "Memory Limitation Components"
        ML["Memory Limit"]
        MS["Memory Swap Limit"]
        
        DN --> ML
        DN --> MS
    end
    
    subgraph "Network Limitation Components"
        BW["Bandwidth"]
        DL["Delay"]
        PL["Packet Loss"]
        QS["Queue Size"]
        
        NL --> BW
        NL --> DL
        NL --> PL
        NL --> QS
    end
    
    subgraph "Implementation Methods"
        CG["Linux cgroups"]
        TC["Linux Traffic Control"]
        
        CP --> CG
        CS --> CG
        CL --> CG
        ML --> CG
        MS --> CG
        BW --> TC
        DL --> TC
        PL --> TC
        QS --> TC
    end
```

Sources: [examples/dockerhosts.py:30-35](), [examples/cpu.py:38-53](), [examples/linearbandwidth.py:90-93]()

## Combined Resource Limitations Example

You can combine various resource limitations to create realistic emulation scenarios:

```python
# Create Docker container with CPU, memory, and network limitations
d1 = net.addDocker('d1', ip='10.0.0.251', dimage="ubuntu:trusty",
                  cpu_period=50000, cpu_quota=25000,
                  mem_limit='256m')

# Create links with bandwidth and delay constraints
net.addLink(d1, s1, cls=TCLink, delay='30ms', bw=10, loss=2)
```

## Testing Resource Limitations

Containernet provides tools to verify that resource limitations are working correctly:

### Testing CPU Limitations

You can use stress testing tools to verify CPU limitations:

```bash
# Inside a container with CPU limits
stress --cpu 4 --timeout 60
```

Then monitor CPU usage with:

```bash
docker stats
```

### Testing Network Limitations

You can use `iperf` to test bandwidth limitations:

```python
# Test bandwidth between h1 and h2
h1, h2 = net.get('h1', 'h2')
net.iperf((h1, h2))
```

Sources: [examples/cpu.py:105-106](), [examples/linearbandwidth.py:105-109]()

## Resource Limitation Performance Comparison

| Resource Type | Limitation Method | Advantage | Disadvantage |
|---------------|-------------------|-----------|--------------|
| CPU | cpu_period/cpu_quota | Precise CPU percentage | Requires calculating the ratio |
| CPU | cpu_shares | Simple relative allocation | Only applies when CPU is contested |
| CPU | CPULimitedHost | Works with regular hosts | May require root privileges |
| Memory | mem_limit | Direct memory cap | Potential OOM kills |
| Network | TCLink (bw) | Accurate bandwidth control | Overhead for small packets |
| Network | TCLink (delay) | Realistic delay simulation | May increase CPU usage |

## Common Resource Limitation Scenarios

Here are some common scenarios for using resource limitations:

1. **Edge Computing Simulation**: Limit CPU and memory for edge devices while maintaining high-bandwidth, low-latency connections.
2. **IoT Network Simulation**: Create networks with severely constrained devices (low CPU/memory) and limited bandwidth connections.
3. **WAN Simulation**: Normal computing resources but with bandwidth limitations, latency, and packet loss typical of wide-area networks.
4. **Data Center Simulation**: High bandwidth, low latency connections with various CPU and memory allocations for different service tiers.

## Conclusion

Resource limitations in Containernet provide powerful mechanisms for creating realistic network emulations. By carefully configuring CPU, memory, and network constraints, you can simulate a wide variety of devices and network conditions. These capabilities are essential for testing application performance and behavior under different resource constraints.

---

# Page: Dynamic Topology Changes

# Dynamic Topology Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [examples/dockerhosts.py](examples/dockerhosts.py)
- [mininet/test/test_containernet.py](mininet/test/test_containernet.py)

</details>



## Overview

This document explains how to modify a running Containernet topology by adding or removing containers and links dynamically at runtime. This capability is essential for emulating real-world network changes, testing resilience to network modifications, or adapting experiments without restarting the entire network.

For information about resource constraints for containers, see [Resource Limitations](#4.2). For information about specialized network configurations, see [Specialized Network Configurations](#5.3).

Sources: [mininet/test/test_containernet.py:280-283]()

## Dynamic Topology Modification Capabilities

Containernet extends Mininet's functionality by allowing the following operations on a running network:

- Adding new Docker containers
- Removing existing Docker containers
- Adding new links between nodes
- Removing existing links between nodes
- Reconfiguring network settings of existing components

```mermaid
flowchart LR
    subgraph "Dynamic Operations"
        direction LR
        ADD["Add Components"] --> ADD_D["Docker Containers"]
        ADD --> ADD_L["Links"]
        
        REM["Remove Components"] --> REM_D["Docker Containers"]
        REM --> REM_L["Links"]
    end
    
    subgraph "Network State"
        direction TB
        RUNNING["Running Network"]
    end
    
    ADD --> RUNNING
    RUNNING --> REM
```

Sources: [mininet/test/test_containernet.py:286-420]()

## Adding Components at Runtime

### Adding Docker Containers

To add a Docker container to a running network, use the `addDocker()` method of the network object:

```mermaid
sequenceDiagram
    participant User
    participant Network as "Containernet Network"
    participant Docker as "Docker API"
    
    User->>Network: addDocker('name', dimage="image:tag")
    Network->>Docker: Create container
    Docker-->>Network: Container created
    User->>Network: addLink(container, switch, params1={"ip": "x.x.x.x/x"})
    Network->>Docker: Connect container to network
    Docker-->>Network: Connection established
```

When adding a Docker container at runtime, you must:

1. Create the container using `addDocker()`
2. Connect it to the network using `addLink()`
3. Specify an IP address when adding the link

Example:

```python
# Add a Docker container at runtime
d4 = net.addDocker('d4', dimage="ubuntu:trusty")
# Specify an IP address when adding the link
net.addLink(d4, s1, params1={"ip": "10.0.0.254/8"})
```

Sources: [examples/dockerhosts.py:62-66]()

### IP Assignment Options

When adding a container at runtime, you have several options for IP assignment:

1. **Specify IP in `addLink()`** (recommended):
   ```python
   net.addLink(d4, s1, params1={"ip": "10.0.0.254/8"})
   ```

2. **Configure the interface directly**:
   ```python
   d4.defaultIntf().ifconfig("10.0.0.254 up")
   ```

3. **Use the `setIP()` method**:
   ```python
   d4.setIP("10.0.0.254")
   ```

Sources: [examples/dockerhosts.py:65-68]()

## Removing Components at Runtime

### Removing Links

To remove a link between two nodes in a running network, use the `removeLink()` method:

```mermaid
flowchart TD
    subgraph "Before"
        B_C1["Container 1"] --- B_S["Switch"] --- B_C2["Container 2"]
    end
    
    subgraph "After removeLink()"
        A_C1["Container 1"] --- A_S["Switch"]
        A_C2["Container 2"]
    end
    
    B --> A
```

Example:
```python
# Remove the link between container d1 and switch s0
net.removeLink(node1=d1, node2=s0)
```

Sources: [mininet/test/test_containernet.py:330-331]()

### Removing Docker Containers

To remove a Docker container from a running network, you need to:

1. Remove all links to the container
2. Remove the container itself

```mermaid
sequenceDiagram
    participant User
    participant Network as "Containernet Network"
    participant Docker as "Docker API"
    
    User->>Network: removeLink(node1=container, node2=switch)
    Network->>Docker: Disconnect container from network
    Docker-->>Network: Connection removed
    User->>Network: removeDocker(container)
    Network->>Docker: Stop and remove container
    Docker-->>Network: Container removed
```

Example:

```python
# First remove the link
net.removeLink(node1=d1, node2=s0)
# Then remove the Docker container
net.removeDocker(d1)
```

Sources: [mininet/test/test_containernet.py:380-382]()

## Example Scenarios

### Basic Dynamic Addition

This example demonstrates adding a Docker container to a running network:

```mermaid
flowchart LR
    subgraph "Initial Network"
        I_H["h1"] --- I_S["s1"] --- I_D1["d1"]
    end
    
    subgraph "After Dynamic Addition"
        A_H["h1"] --- A_S["s1"] --- A_D1["d1"]
        A_S --- A_D2["d2 (added)"]
    end
    
    I --> A
```

Sequence:
1. Create and start the network with initial components
2. Add a new Docker container at runtime
3. Add a link to connect it to the network
4. Configure IP address on the new link

Sources: [mininet/test/test_containernet.py:286-309]()

### Basic Dynamic Removal

This example demonstrates removing a Docker container from a running network:

```mermaid
flowchart LR
    subgraph "Initial Network"
        I_S["s0"] --- I_D0["d0"]
        I_S --- I_D1["d1"]
    end
    
    subgraph "After Dynamic Removal"
        A_S["s0"] --- A_D0["d0"]
    end
    
    I --> A
```

Sequence:
1. Create and start the network with initial components
2. Remove the link between container d1 and switch s0
3. Remove the Docker container d1 from the network

Sources: [mininet/test/test_containernet.py:311-340]()

### Complex Dynamic Topology Management

This example demonstrates a series of dynamic topology changes:

```mermaid
flowchart TD
    subgraph "Step 1: Initial"
        S1_S["s0"] --- S1_H["h0"]
    end
    
    subgraph "Step 2: After Additions"
        S2_S["s0"] --- S2_H["h0"]
        S2_S --- S2_D0["d0"]
        S2_S --- S2_D1["d1"]
        S2_S --- S2_D2["d2"]
        S2_S --- S2_D3["d3"]
    end
    
    subgraph "Step 3: After Removals"
        S3_S["s0"] --- S3_H["h0"]
        S3_S --- S3_D2["d2"]
        S3_S --- S3_D3["d3"]
    end
    
    subgraph "Step 4: After More Changes"
        S4_S["s0"] --- S4_H["h0"]
        S4_S --- S4_D4["d4"]
    end
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
```

This complex scenario demonstrates:
1. Starting with a minimal network (switch + host)
2. Adding multiple Docker containers
3. Removing some containers
4. Adding a new container
5. Removing all remaining containers

Sources: [mininet/test/test_containernet.py:342-420]()

## Best Practices and Considerations

### IP Addressing

When adding components dynamically, always explicitly specify IP addresses to avoid connectivity issues. The default auto-assignment may not work correctly when adding components to a running network.

```python
# Always specify IP when adding a link to a dynamically added container
net.addLink(newContainer, switch, params1={"ip": "10.0.0.254/8"})
```

### Verify Connectivity

After making dynamic changes, always verify connectivity using ping tests:

```python
# Verify connectivity to a specific IP
net.ping([sourceNode], manualdestip="10.0.0.254")
```

### Timing Considerations

In some cases, you may need to add a delay after making dynamic changes to allow for network convergence:

```python
import time
# Add a container and link
net.addDocker('d4', dimage="ubuntu:trusty")
net.addLink(d4, s1, params1={"ip": "10.0.0.254/8"})
# Wait for network to stabilize
time.sleep(2)
# Now test connectivity
net.ping([d1], manualdestip="10.0.0.254")
```

Sources: [examples/dockerhosts.py:70-73]()

## API Reference for Dynamic Topology Changes

Below is a summary of the main methods used for dynamic topology changes:

| Method | Description | Parameters |
|--------|-------------|------------|
| `net.addDocker()` | Add a Docker container to the network | `name`: Container name<br>`dimage`: Docker image<br>Other optional parameters (CPU, memory) |
| `net.addLink()` | Add a link between nodes | `node1`: First node<br>`node2`: Second node<br>`params1`: Parameters for first node (e.g., IP)<br>`params2`: Parameters for second node |
| `net.removeLink()` | Remove a link from the network | `node1`: First node<br>`node2`: Second node |
| `net.removeDocker()` | Remove a Docker container from the network | `node`: Container to remove |

Sources: [mininet/test/test_containernet.py:301-302](), [mininet/test/test_containernet.py:330-331]()

## Conclusion

Dynamic topology changes in Containernet provide a powerful way to create, modify, and experiment with network topologies without restarting the emulation. This capability is particularly valuable for testing network resilience, dynamic scaling scenarios, and fault tolerance in containerized applications.

The examples provided in this document demonstrate basic and advanced usage patterns that can be extended to meet specific requirements for network emulation experiments.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster.py](examples/cluster.py)
- [examples/limit.py](examples/limit.py)
- [mininet/clean.py](mininet/clean.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/term.py](mininet/term.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)

</details>



Advanced Features in Containernet extend the basic functionality to enable more realistic and complex network emulation scenarios. This page covers three key advanced capabilities: fault injection for testing network resilience, distributed networks for multi-server deployments, and specialized network configurations for complex topologies.

For information about basic usage and creating networks with Docker containers, see [Basic Usage](#4). For development and extending Containernet, see [Development](#9).

## Fault Injection

The fault injection system allows testing network resilience by introducing controlled failures or degradations into the network. This helps evaluate how applications respond to network issues like delays, packet loss, and node failures.

### Fault Injection Architecture

```mermaid
graph TD
    subgraph "Fault Injection System"
        FC["FaultController"] --> LI["LinkInjector"]
        FC --> NI["NodeInjector"]
        FC --> MI["MultiInjector"]
        FC --> FL["FaultLogger"]
    end
    
    subgraph "Fault Types"
        LI --> Delay["Delay"]
        LI --> Loss["PacketLoss"]
        LI --> Corrupt["Corruption"]
        LI --> Down["LinkDown"]
        
        NI --> CPU["CPUStress"]
        NI --> Custom["CustomCommands"]
    end
    
    subgraph "Controller Types"
        RFC["RandomFaultController"]
        MUC["MostUsedLinkController"]
        CFC["ConfigFileFaultController"]
        
        FC --> RFC
        FC --> MUC
        FC --> CFC
    end
```

Sources: `mininet/net.py:650-654`, `mininet/net.py:691-692`

### Enabling Fault Injection

To use fault injection, specify a fault controller and configuration file when creating the network:

```python
from mininet.net import Mininet
from mininet.fault_controllers.ConfigFileFaultController import ConfigFileFaultControllerStarter

net = Mininet(
    topo=topo, 
    faultControllerStarter=ConfigFileFaultControllerStarter,
    faultFilepath='faults.json'
)
```

Sources: `mininet/net.py:130-135`

### Configuration File Format

The `faults.json` file defines what faults to inject, their parameters, and timing:

```json
{
  "faults": [
    {
      "type": "link",
      "target": ["h1", "s1"],
      "delay": "100ms",
      "loss": 5,
      "start": 10,
      "duration": 30
    },
    {
      "type": "node",
      "target": "h2",
      "cpu_limit": 20,
      "start": 20,
      "duration": 15
    }
  ]
}
```

This configuration:
1. Adds 100ms delay and 5% packet loss to the link between h1 and s1, starting 10 seconds after network initialization and lasting for 30 seconds
2. Limits h2's CPU to 20% of capacity, starting 20 seconds after initialization and lasting for 15 seconds

### Checking Fault Status

You can check if fault injection is active using:

```python
if net.isFaultControllerActive():
    print("Fault controller is active")
```

Sources: `mininet/net.py:730-734`

## Distributed Networks

Containernet's cluster edition allows creating networks that span multiple physical machines, enabling larger and more realistic network topologies.

### Distributed Network Architecture

```mermaid
graph TD
    subgraph "Server1"
        H1["Host h1"] --- S1["Switch s1"]
        H2["Host h2"] --- S1
    end
    
    subgraph "Server2"
        H3["Host h3"] --- S2["Switch s2"]
        H4["Host h4"] --- S2
    end
    
    S1 --- Tunnel["SSH/GRE Tunnel"] --- S2
    
    subgraph "Cluster Classes"
        RNode["RemoteNode"]
        RHost["RemoteHost"]
        RSwitch["RemoteOVSSwitch"]
        RLink["RemoteLink"]
        SSHLink["RemoteSSHLink"]
        GRELink["RemoteGRELink"]
    end
```

Sources: `examples/cluster.py:9-15`, `examples/cluster.py:297-307`

### Key Components

1. **RemoteNode**: Base class for nodes on remote servers
2. **RemoteHost**: A host on a remote server
3. **RemoteOVSSwitch**: An OVS switch on a remote server
4. **RemoteLink**: Base class for links between remote nodes
5. **RemoteSSHLink**: Link using SSH tunneling
6. **RemoteGRELink**: Link using GRE tunneling

Sources: `examples/cluster.py:148-532`

### Creating a Distributed Network

```python
from mininet.examples.cluster import RemoteHost, RemoteOVSSwitch, RemoteSSHLink

# Create a network
net = Mininet()

# Add hosts on different servers
h1 = net.addHost('h1', cls=RemoteHost, server='server1')
h2 = net.addHost('h2', cls=RemoteHost, server='server2')

# Add switches on different servers
s1 = net.addSwitch('s1', cls=RemoteOVSSwitch, server='server1')
s2 = net.addSwitch('s2', cls=RemoteOVSSwitch, server='server2')

# Add links within servers
net.addLink(h1, s1)
net.addLink(h2, s2)

# Add link between servers using SSH tunneling
net.addLink(s1, s2, cls=RemoteSSHLink)

# Start the network
net.start()
```

Sources: `examples/cluster.py:483-487`

### Tunneling Options

Containernet supports two tunneling methods for connecting nodes across servers:

1. **SSH Tunnels** (RemoteSSHLink):
   - Encrypted and secure
   - Easier to set up
   - Higher overhead

2. **GRE Tunnels** (RemoteGRELink):
   - Lower overhead
   - Better performance
   - Requires MTU adjustment (typically to 1450)

For GRE tunneling:

```python
from mininet.examples.cluster import RemoteGRELink
net.addLink(s1, s2, cls=RemoteGRELink)
```

Sources: `examples/cluster.py:489-532`

## Specialized Network Configurations

Containernet supports various specialized network configurations for more complex emulation scenarios.

### Network Configuration Options

```mermaid
graph TD
    subgraph "Advanced Configurations"
        TC["Traffic Control<br>(TCIntf)"] --> BW["Bandwidth Limit"]
        TC --> DL["Delay/Jitter"]
        TC --> PL["Packet Loss"]
        TC --> QS["Queue Size"]
        
        RL["Resource<br>Limitations"] --> CPU["CPU Limits"]
        RL --> MEM["Memory Limits"]
        
        NT["Network<br>Types"] --> NAT["NAT Gateway"]
        NT --> ML["Multiple Links"]
        NT --> CR["Custom Routing"]
        
        DT["Dynamic<br>Topology"] --> AH["Add Hosts/Switches"]
        DT --> RH["Remove Hosts/Switches"]
        DT --> AL["Add/Remove Links"]
    end
```

Sources: `mininet/link.py:243-416`, `mininet/net.py:347-368`, `mininet/net.py:259-278`, `mininet/net.py:461-490`

### Traffic Control with TCIntf

Containernet extends Mininet's traffic control capabilities through the TCIntf class:

```python
from mininet.link import TCLink

# Add a link with bandwidth limit, delay, and packet loss
net.addLink(h1, s1, cls=TCLink, delay='10ms', bw=10, loss=1)

# More advanced configuration
net.addLink(h1, s2, cls=TCLink, 
            bw=10,            # 10 Mbps bandwidth
            delay='15ms',     # 15ms delay
            jitter='5ms',     # 5ms jitter
            loss=2,           # 2% packet loss
            max_queue_size=100,  # Queue size limit
            use_htb=True)     # Use Hierarchical Token Bucket
```

Sources: `mininet/link.py:243-416`

The TCIntf class supports numerous parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| bw | Bandwidth in Mbps | 10 |
| delay | Transmission delay | '15ms' |
| jitter | Delay variation | '5ms' |
| loss | Packet loss percentage | 2 |
| max_queue_size | Maximum queue size | 100 |
| use_htb | Use Hierarchical Token Bucket | True |
| use_tbf | Use Token Bucket Filter | True |
| enable_ecn | Enable Explicit Congestion Notification | True |
| enable_red | Enable Random Early Detection | True |

Sources: `mininet/link.py:252-301`, `mininet/link.py:332-416`

### NAT for External Connectivity

You can add Network Address Translation (NAT) to connect your emulated network to external networks:

```python
nat = net.addNAT('nat0', connect=s1)
```

This creates a NAT node connected to switch s1, allowing hosts in your emulated network to access the outside world.

Sources: `mininet/net.py:347-368`

### Docker Container Resource Limitations

For Docker containers, you can limit CPU, memory, and other resources:

```python
d1 = net.addHost('d1', cls=Docker, 
                 cpu_quota=50000,      # in microseconds
                 cpu_period=100000,    # in microseconds
                 cpu_shares=512,       # relative shares
                 cpuset_cpus="0,1",    # bind to specific CPUs
                 mem_limit='512m',     # memory limit
                 memswap_limit='1g')   # memory+swap limit
```

Sources: `mininet/node.py:721-804`

### Multiple Links and Custom Routing

You can create topologies with multiple links between nodes and set up custom routing:

```python
# Create multiple links between nodes with custom interface names
net.addLink(h1, s1, intfName1='h1-eth0')
net.addLink(h1, s2, intfName1='h1-eth1')

# Set up custom routing
h1.cmd('ip route add 10.0.1.0/24 via 10.0.0.1 dev h1-eth0')
h1.cmd('ip route add 10.0.2.0/24 via 10.0.0.2 dev h1-eth1')

# Add static ARP entries to avoid ARP broadcasts
h1.setARP('10.0.0.1', '00:00:00:00:01:01')
h1.setARP('10.0.0.2', '00:00:00:00:01:02')
```

Sources: `mininet/node.py:559-581`

### Dynamic Topology Changes

One of Containernet's powerful features is the ability to modify the network topology at runtime:

```python
# Start with a basic network
net = Mininet()
h1 = net.addHost('h1')
h2 = net.addHost('h2')
s1 = net.addSwitch('s1')
net.addLink(h1, s1)
net.addLink(h2, s1)
net.start()

# Later, add a new host and link
h3 = net.addHost('h3')
net.addLink(h3, s1)
h3.cmd('ifconfig h3-eth0 10.0.0.3/8')

# Or remove a host
net.removeHost('h2')

# Or add/remove links
net.removeLink(node1=h1, node2=s1)
net.addLink(h1, s1)
```

Sources: `mininet/net.py:259-278`, `mininet/net.py:461-490`

This dynamic capability is particularly useful for testing network reconfiguration scenarios, simulating failures and recoveries, or adjusting the network based on changing requirements.

---

# Page: Fault Injection

# Fault Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/faultinjector_examples/__init__.py](examples/faultinjector_examples/__init__.py)
- [examples/faultinjector_examples/cpu_stress_example.py](examples/faultinjector_examples/cpu_stress_example.py)
- [examples/faultinjector_examples/custom_node_command_example.py](examples/faultinjector_examples/custom_node_command_example.py)
- [examples/faultinjector_examples/inject_into_docker_hosts.py](examples/faultinjector_examples/inject_into_docker_hosts.py)
- [examples/faultinjector_examples/inject_into_docker_hosts.yml](examples/faultinjector_examples/inject_into_docker_hosts.yml)
- [examples/faultinjector_examples/interface_down_example.py](examples/faultinjector_examples/interface_down_example.py)
- [examples/faultinjector_examples/link_degradation_example.py](examples/faultinjector_examples/link_degradation_example.py)
- [examples/faultinjector_examples/most_used_example.py](examples/faultinjector_examples/most_used_example.py)
- [examples/faultinjector_examples/most_used_example.yml](examples/faultinjector_examples/most_used_example.yml)
- [examples/faultinjector_examples/multifault_example.py](examples/faultinjector_examples/multifault_example.py)
- [examples/faultinjector_examples/multifault_example.yml](examples/faultinjector_examples/multifault_example.yml)
- [examples/faultinjector_examples/random_link_example.py](examples/faultinjector_examples/random_link_example.py)
- [examples/faultinjector_examples/random_link_example.yml](examples/faultinjector_examples/random_link_example.yml)
- [examples/faultinjector_examples/redirection_example.py](examples/faultinjector_examples/redirection_example.py)
- [examples/faultinjector_examples/single_protocol_redirection_example.py](examples/faultinjector_examples/single_protocol_redirection_example.py)
- [examples/faultinjector_examples/traffic_with_loss_example.py](examples/faultinjector_examples/traffic_with_loss_example.py)
- [mininet/fault_controllers/AgnosticLink.py](mininet/fault_controllers/AgnosticLink.py)
- [mininet/fault_controllers/BaseFaultController.py](mininet/fault_controllers/BaseFaultController.py)
- [mininet/fault_controllers/ConfigFileFaultController.py](mininet/fault_controllers/ConfigFileFaultController.py)
- [mininet/fault_controllers/LogOnlyFaultController.py](mininet/fault_controllers/LogOnlyFaultController.py)
- [mininet/fault_controllers/MostUsedLinkFaultController.py](mininet/fault_controllers/MostUsedLinkFaultController.py)
- [mininet/fault_controllers/RandomLinkFaultController.py](mininet/fault_controllers/RandomLinkFaultController.py)
- [mininet/fault_injectors.py](mininet/fault_injectors.py)

</details>



## Purpose and Scope

The Fault Injection system in Containernet provides capabilities to simulate various network and node faults to test application resilience and fault tolerance. This system allows users to create controlled adverse network conditions such as packet loss, latency, corruption, link failures, CPU stress, and more. The fault injection functionality runs alongside the regular network emulation, allowing testing of applications under realistic failure scenarios.

This document covers the architecture of the fault injection system, available fault types, configuration options, and usage patterns. For information about specialized network configurations that might be used in conjunction with fault injection, see [Specialized Network Configurations](#5.3).

Sources: [mininet/fault_injectors.py:1-2](), [mininet/fault_controllers/ConfigFileFaultController.py:1-4]()

## Fault Injection Architecture

The fault injection system consists of three main components:

1. **Fault Controllers** - Orchestrate when and where faults are injected
2. **Fault Injectors** - Execute specific fault types on nodes or links
3. **Fault Logger** - Records fault events and system state

The following diagram illustrates the high-level architecture of the fault injection system:

```mermaid
graph TD
    subgraph "Mininet/Containernet Network"
        MnNet["Network Instance"]
        MnNode["Nodes (Hosts/Switches)"]
        MnLink["Links"]
    end

    subgraph "Fault Injection System"
        FCtrl["FaultController"]
        FInj["Fault Injectors"]
        FLog["FaultLogger"]
        
        FCtrl -- "coordinates" --> FInj
        FCtrl -- "uses" --> FLog
    end

    MnNet -- "starts" --> FCtrl
    FInj -- "modifies" --> MnNode
    FInj -- "modifies" --> MnLink

    Conf["Configuration File"] -- "configures" --> FCtrl
```

Fault injection operates in a separate process from the main Mininet network, communicating through pipes to avoid interference with the main network operation. When a network is created with fault injection enabled, a controller process is started to manage the injection of faults according to the specified configuration.

Sources: [mininet/fault_controllers/BaseFaultController.py:399-416](), [mininet/fault_controllers/ConfigFileFaultController.py:15-27]()

### Fault Controllers

Fault controllers determine the strategy for injecting faults into the network. There are several controller types available:

```mermaid
classDiagram
    class BaseFaultController {
        +_configByFile(config)
        +go()
        +deactivate_and_send_done_message()
        +listen_for_pipe_messages()
    }
    
    class ConfigFileFaultController {
        +_configByFile(config)
        +go()
    }
    
    class RandomLinkFaultController {
        +_configByFile(config)
        +go()
        +_do_iteration_with_n_links()
    }
    
    class MostUsedLinkFaultController {
        +_configByFile(config)
        +go()
        +_get_traffic_on_link()
    }
    
    class LogOnlyFaultController {
        +_configByFile(config)
        +go()
    }
    
    BaseFaultController <|-- ConfigFileFaultController
    BaseFaultController <|-- RandomLinkFaultController
    BaseFaultController <|-- MostUsedLinkFaultController
    BaseFaultController <|-- LogOnlyFaultController
```

- **ConfigFileFaultController**: Injects faults based on a detailed configuration file
- **RandomLinkFaultController**: Randomly selects links to inject faults into
- **MostUsedLinkFaultController**: Targets the links with the highest traffic volume
- **LogOnlyFaultController**: Only logs system state without injecting faults

Each controller is initiated with a starter class that sets up the communication pipes, loads the configuration, and starts the controller process.

Sources: [mininet/fault_controllers/ConfigFileFaultController.py:15-144](), [mininet/fault_controllers/RandomLinkFaultController.py:14-150](), [mininet/fault_controllers/MostUsedLinkFaultController.py:16-186](), [mininet/fault_controllers/LogOnlyFaultController.py:9-34]()

### Fault Injectors

Fault injectors are responsible for actually applying faults to specific components of the network. There are three main types of injectors:

```mermaid
classDiagram
    class LinkInjector {
        +target_interface
        +namespace_pid
        +fault_type
        +fault_pattern
        +inject_nics()
        +go()
        +do_injection()
    }
    
    class NodeInjector {
        +target_process_pid
        +fault_type
        +fault_pattern
        +execute_command_for_node()
        +go()
        +do_injection()
    }
    
    class MultiInjector {
        +target_process_pid
        +config_string
        +fault_pattern
        +build_start_command()
        +go()
        +do_injection()
    }
```

- **LinkInjector**: Injects faults into network links (interfaces)
- **NodeInjector**: Injects faults into nodes (hosts, switches)
- **MultiInjector**: Injects multiple faults into a link using a complex configuration

These injectors use Linux traffic control (`tc`) and network namespaces to manipulate network conditions. They can be configured to target specific protocols, ports, or all traffic on an interface.

Sources: [mininet/fault_injectors.py:38-168](), [mininet/fault_injectors.py:168-678](), [mininet/fault_injectors.py:680-962]()

## Types of Faults

The fault injection system supports various types of faults that can be applied to both links and nodes.

### Link Faults

Link faults affect the connectivity between nodes by manipulating their network interfaces:

| Fault Type | Description | Implementation |
|------------|-------------|----------------|
| delay | Adds latency to packets | Uses tc netem delay |
| loss | Randomly drops packets | Uses tc netem loss |
| corrupt | Corrupts packet content | Uses tc netem corrupt |
| duplicate | Duplicates packets | Uses tc netem duplicate |
| reorder | Changes packet order | Uses tc netem reorder |
| down | Disables the link | Uses ifconfig down |
| redirect | Redirects traffic to another interface | Uses tc filter and mirred |
| bottleneck | Limits bandwidth | Uses tc tbf rate limiting |

Link faults can target all traffic or be filtered to affect only specific protocols (TCP, UDP, ICMP) or port numbers.

Sources: [mininet/fault_injectors.py:374-485](), [mininet/fault_injectors.py:600-677]()

### Node Faults

Node faults impact the behavior of hosts or switches:

| Fault Type | Description | Implementation |
|------------|-------------|----------------|
| stress_cpu | Consumes CPU resources | Uses stress or stress-ng |
| custom | Executes user-defined commands | Runs arbitrary commands in node's namespace |

Node faults can be used to simulate resource constraints or specific application-level failures.

Sources: [mininet/fault_injectors.py:751-962]()

## Fault Patterns

Faults can be applied in various patterns to simulate different failure scenarios:

```mermaid
graph TD
    subgraph "Fault Patterns"
        P["Pattern"] --> P1["persistent"]
        P --> P2["burst"]
        P --> P3["degradation"]
        P --> P4["random"]
    end
    
    subgraph "Effects"
        P1 --> E1["Continuous fault for duration"]
        P2 --> E2["Alternating fault/normal periods"]
        P3 --> E3["Gradually worsening conditions"]
        P4 --> E4["Probabilistic fault application"]
    end
```

### Persistent Pattern

The persistent pattern applies a continuous fault for a specified duration. For example, a link might experience 100% packet loss for 10 seconds.

Implementation:
```python
# Applies fault continuously for the injection_time period
await self._inject_persistent_or_random_pattern()
```

Sources: [mininet/fault_injectors.py:335-353](), [mininet/fault_injectors.py:146-150]()

### Burst Pattern

The burst pattern alternates between normal operation and fault conditions at regular intervals. This can simulate unstable network conditions.

Implementation:
```python
# Alternates between fault on/off for specified durations
async def _inject_burst_pattern(self):
    burst_duration = float(burst_config[0]) / 1000
    burst_period = float(burst_config[1]) / 1000
    
    for _ in range(burst_num):
        # Enable fault
        self.inject_nics(..., True)
        await asyncio.sleep(burst_duration)
        
        # Disable fault
        self.inject_nics(..., False)
        await asyncio.sleep(burst_period - burst_duration)
```

Sources: [mininet/fault_injectors.py:241-275](), [mininet/fault_injectors.py:125-144]()

### Degradation Pattern

The degradation pattern gradually worsens fault conditions over time. For instance, packet loss might start at 10% and increase to 90% over a period.

Implementation:
```python
# Gradually increases fault severity
async def _inject_degradation_pattern(self):
    degradation_value = start_degradation
    for i in range(number_of_steps):
        self.inject_nics(..., True)
        await asyncio.sleep(degradation_step_length)
        self.inject_nics(..., False)
        
        # Increase degradation for next step
        degradation_value = str(int(degradation_value) + int(degradation_step_size))
```

Sources: [mininet/fault_injectors.py:276-332]()

### Random Pattern

The random pattern applies faults with a certain probability. This is useful for simulating unpredictable network conditions.

Implementation:
```python
# Applied with probability based on fault_pattern_args[0]
if 'random' in fault_pattern:
    command = base_qdisc_netem_command + fault_type + ' ' + str(fault_pattern_args[0]) + '%'
```

Sources: [mininet/fault_injectors.py:393-434]()

## Using Fault Injection

To use the fault injection system, you need to:
1. Create a configuration file
2. Start a Mininet/Containernet network with a fault controller
3. Optionally monitor and control the fault injection process

### Configuration File Format

Fault injection is typically configured using YAML files. The structure depends on the controller used.

#### Config File Controller Configuration

For the `ConfigFileFaultController`, the configuration specifies individual faults:

```yaml
faults:
  - link_fault:  # Fault object
      tag: "loss-fault"  # Unique identifier
      pre_injection_time: 5  # Wait before injection
      injection_time: 10  # Duration of injection
      post_injection_time: 3  # Wait after injection
      type: "link_fault:loss"  # Type of fault
      identifiers:  # Targets
        - "h1->s1"  # Link from h1 to s1
      pattern: "random"  # Fault pattern
      pattern_args: ['50']  # 50% probability
      target_traffic:  # Optional traffic filter
        protocol: "TCP"  # Protocol to target
        dst_port: 80  # Destination port
```

Sources: [mininet/fault_controllers/ConfigFileFaultController.py:29-140](), [examples/faultinjector_examples/inject_into_docker_hosts.yml:1-22]()

#### Random Link Controller Configuration

For the `RandomLinkFaultController`, the configuration describes general fault parameters:

```yaml
fault_type: "link_fault:corrupt"  # Type of fault
type_args: []  # Arguments for the fault
pattern: "random"  # Fault pattern
pattern_args: ["14"]  # Pattern arguments - 14% probability
start_links: 1  # Start with one link
end_links: 3  # Increase to three links
injection_time: 8  # Duration of each injection
mode: "repeating"  # Controller behavior mode
```

Sources: [mininet/fault_controllers/RandomLinkFaultController.py:114-153](), [examples/faultinjector_examples/random_link_example.yml:1-16]()

### Starting Fault Injection

To enable fault injection in your Mininet/Containernet network, provide the fault controller and configuration path when creating the network:

```python
from mininet.fault_controllers.ConfigFileFaultController import ConfigFileFaultControllerStarter

net = Mininet(
    topo=topo,
    faultControllerStarter=ConfigFileFaultControllerStarter,
    faultFilepath="path/to/config.yml"
)
net.start()
```

The fault controller will start automatically, but injections only begin when explicitly triggered:

```python
# Automatic mode - starts immediately
net.faultControllerStarter.go()

# Manual mode - requires explicit triggering
net.faultControllerStarter.start_next_run()

# Stop injection
net.faultControllerStarter.stop()

# Check if still active
while net.isFaultControllerActive():
    continue
```

Sources: [examples/faultinjector_examples/random_link_example.py:69-74](), [examples/faultinjector_examples/most_used_example.py:81-92]()

### Monitoring Faults

The fault logger component can monitor system state during fault injection:

```yaml
log:
  interval: 5  # Log every 5 seconds
  path: "fault_log.json"  # Output file
  commands:  # Commands to run for monitoring
    - command: "ifconfig h1-eth0"  # Check interface state
      host: "h1"  # Run on h1
    - command: "tc qdisc show dev s1-eth1"  # Check traffic control
      host: "s1"  # Run on s1
```

This will execute the specified commands periodically and record their output along with fault status.

Sources: [mininet/fault_controllers/BaseFaultController.py:355-368](), [examples/faultinjector_examples/inject_into_docker_hosts.yml:14-22]()

## Practical Examples

### Link Fault Example

The following example demonstrates injecting packet loss into randomly selected links:

```python
# Create network with random link fault controller
net = Mininet(
    topo=topo,
    faultControllerStarter=RandomLinkFaultControllerStarter,
    faultFilepath="random_link_example.yml"
)
net.start()

# Run traffic test while faults are active
async def degradation_command_test(net):
    h1 = net.hosts[0]
    for i in range(7):
        h1.cmd("ping -w 9 10.0.0.7")  # Shows packet corruption
        time.sleep(3)
        net.faultControllerStarter.start_next_run()  # Start next fault iteration
    net.faultControllerStarter.stop()  # Stop fault injection

asyncio.run(degradation_command_test(net))

# Wait for fault controller to finish
while net.isFaultControllerActive():
    continue
net.stop()
```

Sources: [examples/faultinjector_examples/random_link_example.py:53-78]()

### Traffic Redirection Example

This example demonstrates redirecting traffic from one interface to another:

```python
# Configuration for redirecting ICMP traffic
faults:
  - link_fault:
      type: "link_fault:redirect"
      type_args: ["s1-eth3", "redirect"]  # Redirect to s1-eth3
      pattern: "persistent"
      identifiers:
        - "s1->h1:s1-eth1"  # Target interface
      target_traffic:
        protocol: "ICMP"  # Only redirect ICMP traffic
```

```python
# Test script showing redirection effects
async def redirect_single_protocol_test(net):
    h1 = net.hosts[0]
    h2 = net.hosts[1]
    s1 = net.switches[0]
    
    # Set up IPv6 addresses to demonstrate protocol-specific redirection
    h1.cmd("ifconfig h1-eth0 inet6 add fc00::1/64")
    h2.cmd("ifconfig h2-eth0 inet6 add fc00::2/64")
    
    # Run IPv6 ICMP (should not be redirected)
    h1.cmd("timeout 5 ping -6 -i 0.2 fc00::2")
    
    # Run IPv4 ICMP (should be redirected)
    h1.cmd("timeout 5 ping -i 0.2 10.0.0.2")
```

Sources: [examples/faultinjector_examples/single_protocol_redirection_example.py:36-70]()

### Node CPU Stress Example

This example shows how to inject CPU stress into a host:

```yaml
faults:
  - node_fault:
      tag: "cpu-stress"
      type: "node_fault:stress_cpu"
      identifiers:
        - "h1"  # Target host
      pattern: "persistent"
      type_args: ["50"]  # 50% CPU stress
      injection_time: 30  # 30 second duration
```

This injects CPU load on host h1, causing processes to slow down.

Sources: [examples/faultinjector_examples/cpu_stress_example.py:35-50]()

## Advanced Usage

### Multiple Fault Types

The `MultiInjector` allows applying multiple fault conditions to a single interface using a JSON configuration string:

```yaml
faults:
  - multi_fault:
      type: multi_fault
      pre_injection_time: 3
      injection_time: 3
      post_injection_time: 3
      tc_config: >
        {"s1-eth1": {
          "outgoing": {
              "dst-port=80, protocol=ip": {
                  "filter_id": "800::800",
                  "delay": "2.5ms",
                  "delay-distro": "1.2ms",
                  "loss": "0.01%",
                  "rate": "250Kbps"
                  }
          },
          "incoming": { }
          }
        }
      identifiers:
        - "s1->h1:s1-eth1"
```

This applies delay, packet loss, and bandwidth limiting simultaneously to the interface.

Sources: [mininet/fault_injectors.py:38-167](), [examples/faultinjector_examples/multifault_example.yml:1-51]()

### Most Used Link Targeting

The `MostUsedLinkFaultController` can target the most heavily used links in the network:

```python
# Configuration
fault_type: "link_fault:down"  # Take down links
pattern: "persistent"
end_links: 5  # Target up to 5 links
injection_time: 5  # For 5 seconds each
mode: "manual"  # Require manual triggering
nodes_blacklist: ['h1']  # Never target h1's links
```

```python
# Usage
async def degradation_command_test(net):
    h1 = net.hosts[0]
    
    # Generate traffic on specific paths
    h1.cmd("ping -w 5 -i 0.5 10.0.0.4")
    net.faultControllerStarter.start_next_run()  # Inject on that path
    
    h1.cmd("ping -w 5 -i 0.2 10.0.0.3")
    net.faultControllerStarter.start_next_run()  # Inject on that path
    
    h1.cmd("ping -w 5 -i 0.1 10.0.0.2")
    net.faultControllerStarter.start_next_run()  # Inject on that path
```

This approach is useful for testing how applications respond when the most critical links fail.

Sources: [mininet/fault_controllers/MostUsedLinkFaultController.py:16-101](), [examples/faultinjector_examples/most_used_example.py:46-73]()

## Integration with Docker Containers

The fault injection system works seamlessly with Docker containers in Containernet:

```python
# Create Containernet with fault injection
net = Containernet(waitConnected=True, faultFilepath="inject_into_docker_hosts.yml")
net.addController('c0')
d1 = net.addDocker('d10', ip='10.0.0.251', dimage="ubuntu:jammy")
d2 = net.addDocker('d20', ip='10.0.0.252', dimage="ubuntu:jammy")

# Configure network
s1 = net.addSwitch('s1')
s2 = net.addSwitch('s2')
net.addLink(d1, s1)
net.addLink(s1, s2)
net.addLink(s2, d2)
```

```yaml
# Fault configuration targeting Docker containers
faults:
  - link_fault:
      tag: "loss-fault"
      type: "link_fault:loss"
      identifiers:
        - "d10->s1"  # Docker container to switch link
```

This allows testing containerized applications under fault conditions.

Sources: [examples/faultinjector_examples/inject_into_docker_hosts.py:36-54](), [examples/faultinjector_examples/inject_into_docker_hosts.yml:1-22]()

## Communication Protocol

The fault injection system uses a message-based protocol for communication between the Mininet process and the fault controller process:

```mermaid
sequenceDiagram
    participant MN as "Mininet"
    participant FS as "FaultControllerStarter"
    participant FC as "FaultController"
    
    MN->>FS: Create(config)
    FS->>FC: Start process
    FC->>FS: MESSAGE_SETUP_DONE
    
    MN->>FS: go()
    FS->>FC: MESSAGE_START_INJECTING
    
    Note over FC: Inject faults
    
    alt Manual mode
        MN->>FS: start_next_run()
        FS->>FC: MESSAGE_START_NEXT_RUN
    end
    
    MN->>FS: stop()
    FS->>FC: MESSAGE_SHUTDOWN
    
    FC->>FS: MESSAGE_INJECTION_DONE
```

This protocol allows the fault controller to run independently of the main Mininet process while still being controlled by it.

Sources: [mininet/fault_controllers/BaseFaultController.py:17-23](), [mininet/fault_controllers/BaseFaultController.py:289-327](), [mininet/fault_controllers/BaseFaultController.py:328-354]()

## Summary

The fault injection system provides powerful capabilities for testing network resilience and application behavior under adverse conditions. By systematically injecting faults at the link and node levels, users can verify that their applications can handle failures gracefully and recover properly.

Key capabilities:
- Multiple fault types (delay, loss, corruption, etc.)
- Various fault patterns (persistent, burst, degradation, random)
- Targeted or random fault injection
- Protocol and port-specific fault targeting
- Integration with Docker containers
- Comprehensive logging and monitoring

This makes the fault injection system a valuable tool for resilience testing, chaos engineering, and validating distributed application behavior under network stress.

---

# Page: Distributed Networks

# Distributed Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster.py](examples/cluster.py)
- [mininet/clean.py](mininet/clean.py)
- [mininet/term.py](mininet/term.py)

</details>



## Purpose and Scope

This document describes the distributed networking capabilities in Containernet, which allow users to create network emulations that span multiple physical machines. It covers the cluster architecture, remote node implementation, tunneling mechanisms, and node placement strategies that enable distributed operation. For information about fault injection in distributed networks, see [Fault Injection](#5.1).

## Overview

Containernet's distributed functionality, often referred to as "Mininet: Cluster Edition," extends the basic emulation environment to work across multiple physical servers. This enables larger network emulations that can overcome the resource limitations of a single machine while maintaining the same API and user experience as local deployments.

```mermaid
flowchart TD
    subgraph "Local Server"
        LocalNode["LocalNode"]
        LocalSwitch["LocalSwitch"]
    end
    
    subgraph "Remote Server"
        RemoteNode["RemoteNode"]
        RemoteSwitch["RemoteOVSSwitch"]
    end
    
    LocalNode --- Tunnel["Tunnel Link"] --- RemoteNode
    LocalSwitch --- Tunnel2["Tunnel Link"] --- RemoteSwitch
    
    class LocalNode,LocalSwitch,RemoteNode,RemoteSwitch node
    class Tunnel,Tunnel2 link
```

Sources: [examples/cluster.py:11-15]()

## Core Architecture

The distributed network architecture extends Containernet's basic components to work across multiple servers using remote execution and network tunneling. It includes specialized classes for remote nodes and links, placement algorithms, and a cluster-enhanced version of the Mininet class.

```mermaid
classDiagram
    class Node {
        +startShell()
        +popen()
    }
    
    class RemoteMixin {
        +server: string
        +user: string
        +serverIP: string
        +isRemote: boolean
        +sshcmd: list
        +startShell()
        +finishInit()
        +rpopen()
        +rcmd()
    }
    
    class RemoteNode {
    }
    
    class RemoteHost {
    }
    
    class RemoteOVSSwitch {
        +isOldOVS()
        +batchStartup()
        +batchShutdown()
    }
    
    class Link {
        +makeIntfPair()
        +stop()
    }
    
    class RemoteLink {
        +makeIntfPair()
        +makeTunnel()
        +stop()
    }
    
    class RemoteSSHLink {
    }
    
    class RemoteGRELink {
        +GRE_KEY: int
    }
    
    class Mininet {
        +buildFromTopo()
    }
    
    class MininetCluster {
        +servers: list
        +serverIP: dict
        +placement: class
        +precheck()
        +placeNodes()
        +buildFromTopo()
    }
    
    Node <|-- RemoteMixin
    RemoteMixin <|-- RemoteNode
    RemoteNode <|-- RemoteHost
    RemoteMixin <|-- RemoteOVSSwitch
    Link <|-- RemoteLink
    RemoteLink <|-- RemoteSSHLink
    RemoteLink <|-- RemoteGRELink
    Mininet <|-- MininetCluster
```

Sources: [examples/cluster.py:148-196](), [examples/cluster.py:297-351](), [examples/cluster.py:354-567](), [examples/cluster.py:743-896]()

### Remote Execution Model

The distributed network functionality relies on SSH for remote command execution. The `RemoteMixin` class provides the base functionality for executing commands on remote servers, managing SSH connections, and ensuring proper cleanup.

```mermaid
sequenceDiagram
    participant User
    participant MininetCluster
    participant RemoteNode
    participant SSH as SSH Connection
    participant RemoteServer
    
    User->>MininetCluster: Create network
    MininetCluster->>MininetCluster: precheck()
    MininetCluster->>RemoteServer: Test SSH connection
    RemoteServer-->>MininetCluster: Connection OK
    
    MininetCluster->>MininetCluster: placeNodes()
    MininetCluster->>RemoteNode: Create node
    RemoteNode->>SSH: Establish connection
    SSH->>RemoteServer: Connect
    RemoteServer-->>SSH: Connected
    
    User->>RemoteNode: cmd()
    RemoteNode->>SSH: Send command
    SSH->>RemoteServer: Execute command
    RemoteServer-->>SSH: Result
    SSH-->>RemoteNode: Result
    RemoteNode-->>User: Command output
    
    User->>MininetCluster: stop()
    MininetCluster->>RemoteNode: stop()
    RemoteNode->>SSH: Cleanup commands
    SSH->>RemoteServer: Execute cleanup
    MininetCluster->>SSH: Close connection
```

Sources: [examples/cluster.py:148-196](), [examples/cluster.py:226-283]()

## Remote Classes

### RemoteMixin

The `RemoteMixin` class is the foundation for remote functionality, providing methods to execute commands on remote servers via SSH. It's designed to be mixed into existing Node classes to add remote execution capabilities.

Key features:
- Manages SSH connections to remote servers
- Provides methods for remote command execution (`rcmd`, `rpopen`)
- Handles process environment and signal management
- Supports shared SSH control paths for connection multiplexing

Sources: [examples/cluster.py:148-296]()

### RemoteNode and RemoteHost

`RemoteNode` extends the standard `Node` class with remote execution capabilities by mixing in `RemoteMixin`. `RemoteHost` is simply a renamed version of `RemoteNode` for clarity in topology definitions.

```python
class RemoteNode(RemoteMixin, Node):
    "A node on a remote server"
    pass

class RemoteHost(RemoteNode):
    "A RemoteHost is simply a RemoteNode"
    pass
```

Sources: [examples/cluster.py:297-304]()

### RemoteOVSSwitch

`RemoteOVSSwitch` extends `OVSSwitch` with remote execution capabilities. It includes special handling for batch operations and OVS version detection.

Key features:
- Detects OVS version on remote servers
- Groups switches by server for batch operations
- Optimizes startup and shutdown operations

Sources: [examples/cluster.py:307-351]()

## Link Types and Tunneling

Links between nodes on different servers require tunneling to establish connectivity. Containernet supports two main tunneling mechanisms:

```mermaid
flowchart LR
    subgraph "Server A"
        NodeA["Node A"]
    end
    
    subgraph "Tunnel Types"
        direction TB
        SSH["SSH Tunnel<br>(encrypted)"]
        GRE["GRE Tunnel<br>(performance)"]
    end
    
    subgraph "Server B"
        NodeB["Node B"]
    end
    
    NodeA --- SSH --- NodeB
    NodeA --- GRE --- NodeB
```

Sources: [examples/cluster.py:354-567]()

### RemoteLink

`RemoteLink` is the base class for links that may span multiple servers. It determines whether to create a regular link (if both nodes are on the same server) or a tunnel (if nodes are on different servers).

Key methods:
- `makeIntfPair()`: Creates interfaces either locally or as tunnel endpoints
- `makeTunnel()`: Establishes a tunnel between nodes on different servers
- `moveIntf()`: Moves interfaces to the correct network namespace

Sources: [examples/cluster.py:354-482]()

### SSH Tunnels

`RemoteSSHLink` uses SSH tunneling with the `-w` option to create a secure tunnel between nodes. SSH tunnels provide encryption and authentication but may have higher overhead.

Implementation details:
- Creates tap interfaces on both servers
- Establishes an SSH tunnel with Ethernet tunneling enabled
- Moves and renames interfaces into the appropriate network namespaces

Sources: [examples/cluster.py:483-488](), [examples/cluster.py:412-467]()

### GRE Tunnels

`RemoteGRELink` uses GRE (Generic Routing Encapsulation) tunnels, which typically offer better performance than SSH tunnels but without encryption.

Implementation details:
- Creates GRE tap interfaces on both servers
- Uses a unique GRE key for each tunnel
- Reduces the MTU to 1450 to accommodate GRE header overhead

```python
# GRE tunnel creation code excerpt
def makeTunnel(self, node1, node2, intfname1, intfname2, addr1=None, addr2=None):
    # ...
    tun1 = 'local ' + IP1 + ' remote ' + IP2
    tun2 = 'local ' + IP2 + ' remote ' + IP1
    self.__class__.GRE_KEY += 1
    # Create GRE interface on each node
    for (node, intfname, addr, tun) in [(node1, intfname1, addr1, tun1),
                                       (node2, intfname2, addr2, tun2)]:
        node.rcmd('ip link add name ' + intfname + ' type gretap ' + 
                  tun + ' ttl 64 key ' + str(self.__class__.GRE_KEY))
        # Set MTU for GRE tunnels
        node.rcmd('ip link set dev %s mtu 1450' % intfname)
```

Sources: [examples/cluster.py:489-567]()

## Node Placement Algorithms

Containernet offers several algorithms for placing nodes across multiple servers. Each placement strategy addresses different use cases and optimization goals.

```mermaid
flowchart TD
    subgraph "Placement Algorithms"
        Placer["Placer<br>(Base Class)"]
        RandomPlacer["RandomPlacer<br>(Random Distribution)"]
        RoundRobinPlacer["RoundRobinPlacer<br>(Even Distribution)"]
        SwitchBinPlacer["SwitchBinPlacer<br>(Switch-based Grouping)"]
        HostSwitchBinPlacer["HostSwitchBinPlacer<br>(Separate Host/Switch Bins)"]
    end
    
    Placer --> RandomPlacer
    Placer --> RoundRobinPlacer
    Placer --> SwitchBinPlacer
    Placer --> HostSwitchBinPlacer
    
    subgraph "Servers"
        Server1["Server 1"]
        Server2["Server 2"]
        Server3["Server 3"]
    end
    
    RandomPlacer -.-> Server1
    RandomPlacer -.-> Server2
    RandomPlacer -.-> Server3
    
    RoundRobinPlacer -.-> Server1
    RoundRobinPlacer -.-> Server2
    RoundRobinPlacer -.-> Server3
    
    SwitchBinPlacer -.-> Server1
    SwitchBinPlacer -.-> Server2
    
    HostSwitchBinPlacer -.-> Server2
    HostSwitchBinPlacer -.-> Server3
```

Sources: [examples/cluster.py:572-733]()

### Placer

The `Placer` class is the base class for all placement algorithms. It defines the interface that placement classes must implement.

```python
class Placer(object):
    def __init__(self, servers=None, nodes=None, hosts=None,
                 switches=None, controllers=None, links=None):
        # Initialize with available resources and topology
        
    def place(self, node):
        # Default implementation: run locally
        return 'localhost'
```

Sources: [examples/cluster.py:572-597]()

### RandomPlacer

The `RandomPlacer` assigns nodes to servers randomly, which can lead to an even distribution but potentially inefficient link placement.

```python
def place(self, node):
    return self.servers[randrange(0, len(self.servers))]
```

Sources: [examples/cluster.py:600-607]()

### RoundRobinPlacer

The `RoundRobinPlacer` assigns nodes to servers in a round-robin fashion, ensuring an even distribution across servers.

```python
def place(self, node):
    server = self.servers[self.next]
    self.next = (self.next + 1) % len(self.servers)
    return server
```

Sources: [examples/cluster.py:610-626]()

### SwitchBinPlacer

The `SwitchBinPlacer` is more sophisticated, distributing switches evenly across servers and then co-locating hosts with their switches to minimize cross-server links.

Key features:
- Distributes switches evenly across servers
- Places hosts on the same server as the switch they connect to
- Minimizes the number of cross-server links to improve performance

Sources: [examples/cluster.py:629-694]()

### HostSwitchBinPlacer

The `HostSwitchBinPlacer` places both hosts and switches in evenly-sized bins across servers, which ensures balanced resource utilization but may result in more cross-server links.

Sources: [examples/cluster.py:697-733]()

## MininetCluster

The `MininetCluster` class extends the base `Mininet` class to support distributed operations. It handles server connections, node placement, and network building.

```mermaid
sequenceDiagram
    participant User
    participant MininetCluster
    participant Placer
    participant RemoteNode
    participant RemoteLink
    
    User->>MininetCluster: __init__(servers, placement)
    MininetCluster->>MininetCluster: precheck()
    MininetCluster-->>User: Initialized
    
    User->>MininetCluster: buildFromTopo()
    MininetCluster->>MininetCluster: placeNodes()
    MininetCluster->>Placer: Create placer
    
    loop For each node in topo
        MininetCluster->>Placer: place(node)
        Placer-->>MininetCluster: server
        MininetCluster->>RemoteNode: Create with server info
    end
    
    loop For each link in topo
        MininetCluster->>RemoteLink: Create link
        RemoteLink->>RemoteLink: Check if cross-server
        alt Same server
            RemoteLink->>RemoteLink: Create normal link
        else Different servers
            RemoteLink->>RemoteLink: Create tunnel
        end
    end
    
    MininetCluster->>MininetCluster: Start controllers
    MininetCluster->>MininetCluster: Start switches
    MininetCluster->>MininetCluster: Start hosts
    MininetCluster-->>User: Network built
```

Sources: [examples/cluster.py:743-896]()

### Initialization and Preparation

The `MininetCluster` initializes with a list of servers and performs pre-checks to ensure connectivity:

```python
def __init__(self, *args, **kwargs):
    servers = params.pop('servers', ['localhost'])
    self.servers = servers
    self.serverIP = params.pop('serverIP', {})
    self.user = params.pop('user', findUser())
    if params.pop('precheck'):
        self.precheck()
    self.placement = params.pop('placement', SwitchBinPlacer)
    # ...
```

The `precheck` method tests SSH connectivity to all servers and ensures that sudo access works properly:

```python
def precheck(self):
    for server in self.servers:
        if server == 'localhost':
            continue
        ip = self.serverIP[server]
        dest = '%s@%s' % (self.user, ip)
        cmd = self.sshcmd + ['-n', dest, 'sudo true']
        _out, _err, code = errRun(cmd)
        if code != 0:
            error('server connection check failed')
```

Sources: [examples/cluster.py:743-820]()

### Node Placement and Network Building

The `placeNodes` method assigns servers to nodes using the specified placement algorithm:

```python
def placeNodes(self):
    if not self.servers or not self.topo:
        return
    nodes = self.topo.nodes()
    placer = self.placement(servers=self.servers,
                           nodes=self.topo.nodes(),
                           hosts=self.topo.hosts(),
                           switches=self.topo.switches(),
                           links=self.topo.links())
    for node in nodes:
        config = self.topo.nodeInfo(node)
        server = config.setdefault('server', placer.place(node))
        if server:
            config.setdefault('serverIP', self.serverIP[server])
```

The `buildFromTopo` method extends the standard Mininet method to include node placement:

```python
def buildFromTopo(self, *args, **kwargs):
    info('*** Placing nodes\n')
    self.placeNodes()
    info('\n')
    Mininet.buildFromTopo(self, *args, **kwargs)
```

Sources: [examples/cluster.py:827-896]()

## Example Usage

Here's a simple example of creating a distributed network with two servers:

```python
# Create a tree topology
topo = TreeTopo(depth=3, fanout=3)

# Create a cluster with two servers
servers = ['localhost', 'remote-server']

# Initialize MininetCluster with the SwitchBinPlacer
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

# Stop the network
net.stop()
```

For more complex usage patterns, the code provides several test functions:

1. `testNsTunnels`: Tests basic tunneling between nodes in namespaces
2. `testRemoteNet`: Tests remote node classes using manual network creation
3. `testRemoteTopo`: Tests remote nodes using the Topo API
4. `testRemoteSwitches`: Tests a scenario with local hosts and remote switches
5. `testMininetCluster`: Tests the MininetCluster class with a tree topology

Sources: [examples/cluster.py:1022-1030](), [examples/cluster.py:902-1021]()

## Cleanup and Management

Proper cleanup is essential for distributed networks to prevent resource leaks. The `ClusterCleanup` class manages this process:

```mermaid
flowchart TD
    subgraph "Cleanup Process"
        CC["ClusterCleanup"]
        AddCallback["addCleanupCallback()"]
        Cleanup["cleanup()"]
    end
    
    subgraph "Remote Server Actions"
        KillProcesses["Kill Mininet processes"]
        RemoveInterfaces["Remove interfaces"]
        RemoveOVS["Remove OVS datapaths"]
    end
    
    CC --> AddCallback
    CC --> Cleanup
    Cleanup --> KillProcesses
    Cleanup --> RemoveInterfaces
    Cleanup --> RemoveOVS
```

Sources: [examples/cluster.py:111-139](), [mininet/clean.py:53-177]()

### ClusterCleanup

The `ClusterCleanup` class tracks server-user pairs and runs the Mininet cleanup command on all remote servers:

```python
class ClusterCleanup(object):
    inited = False
    serveruser = {}
    
    @classmethod
    def add(cls, server, user=''):
        if not cls.inited:
            addCleanupCallback(cls.cleanup)
        if not user:
            user = findUser()
        cls.serveruser[server] = user
        
    @classmethod
    def cleanup(cls):
        info('*** Cleaning up cluster\n')
        for server, user in cls.serveruser.items():
            if server == 'localhost':
                # Handled by mininet.clean.cleanup()
                continue
            else:
                cmd = ['su', user, '-c',
                       'ssh %s@%s sudo mn -c' % (user, server)]
                info(quietRun(cmd))
```

Sources: [examples/cluster.py:111-139]()

### General Cleanup

The standard Mininet cleanup functionality (in `mininet/clean.py`) is also used for cluster cleanup:

1. Removes excess controllers, OpenFlow protocols, and datapaths
2. Removes old X11 tunnels
3. Kills stale Mininet node processes
4. Shuts down stale tunnels
5. Removes any remaining Docker containers

Sources: [mininet/clean.py:53-177]()

## X11 Tunneling

For interactive terminal access to remote nodes, Containernet uses X11 tunneling via the `tunnelX11` function in `mininet/term.py`:

```python
def tunnelX11(node, display=None):
    """Create an X11 tunnel from node:6000 to the root host
       display: display on root host (optional)
       returns: node $DISPLAY, Popen object for tunnel"""
    # ...
    port = 6000 + int(float(screen))
    connection = r'TCP\:%s\:%s' % (host, port)
    cmd = ["socat", "TCP-LISTEN:%d,fork,reuseaddr" % port,
           "EXEC:'mnexec -a 1 socat STDIO %s'" % connection]
    return 'localhost:' + screen, node.popen(cmd)
```

Terminal windows for remote nodes are created using the `makeTerm` function, which sets up X11 tunneling if needed.

Sources: [mininet/term.py:14-37](), [mininet/term.py:38-89]()

## Summary

Containernet's distributed networks functionality enables emulating networks that span multiple physical machines while maintaining the same API and user experience as local deployments. Key components include:

1. **Remote Classes**: Extensions of standard Mininet classes that operate on remote servers
2. **Tunneling Mechanisms**: SSH and GRE tunnels for connecting nodes across servers
3. **Placement Algorithms**: Various strategies for distributing nodes across servers
4. **MininetCluster**: Cluster-enhanced version of Mininet that manages distributed operation

This distributed capability allows for larger, more complex network emulations that can overcome the resource limitations of a single machine.

Sources: [examples/cluster.py:9-46]()

---

# Page: Specialized Network Configurations

# Specialized Network Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/containernet_topology_example.py](examples/containernet_topology_example.py)
- [examples/controlnet.py](examples/controlnet.py)
- [examples/multilink.py](examples/multilink.py)
- [examples/nat.py](examples/nat.py)
- [examples/natnet.py](examples/natnet.py)
- [mininet/nodelib.py](mininet/nodelib.py)
- [mininet/topolib.py](mininet/topolib.py)

</details>



## Introduction

This document provides detailed information on creating advanced network configurations in Containernet. It covers specialized network structures including NAT connectivity, bridging, multiple links, control networks, and complex topologies. These configurations enable more realistic network emulations beyond basic topologies.

For information about injecting faults into networks, see [Fault Injection](#5.1). For distributed networks spanning multiple machines, see [Distributed Networks](#5.2).

## NAT Configuration

Network Address Translation (NAT) allows Containernet networks to communicate with external networks, including the internet. This is essential for testing applications that require external connectivity while maintaining network isolation.

### NAT Node Implementation

Containernet provides a specialized `NAT` node class in the NodeLib library that handles all the required iptables and routing configurations.

```mermaid
graph TD
    subgraph "NAT Implementation"
        node1["Node"] --> nat["NAT"]
        nat -->|"config()"|nat_conf["Configure iptables"]
        nat -->|"terminate()"|nat_term["Remove rules"]
    end
    
    subgraph "User Network"
        s1["Switch"] --- h1["Host"]
        s1 --- h2["Host"]
    end
    
    subgraph "External Network"
        internet["Internet"]
    end
    
    nat --- s1
    nat --- internet
```

Sources: [mininet/nodelib.py:72-154]()

The `NAT` class in NodeLib implements:
- IP forwarding activation between interfaces
- iptables rules for masquerading internal addresses
- Network interface configuration management
- Clean teardown on network termination

### Simple NAT Example

The simplest NAT configuration adds internet access to any Containernet topology:

```mermaid
graph LR
    subgraph "Mininet Network"
        switch["s1"] --- h1["h1"]
        switch --- h2["h2"]
        switch --- h3["h3"]
        switch --- h4["h4"]
    end
    
    nat["NAT Node"] --- switch
    nat --- internet["External Network/Internet"]
```

Sources: [examples/nat.py:1-24]()

To add NAT to an existing network:

```python
net = TreeNet(depth=1, fanout=4)
net.addNAT().configDefault()
```

### Multi-NAT Configuration

For more complex scenarios, multiple NAT nodes can be added to create segmented networks with different external access points:

```mermaid
graph TD
    subgraph "Internet Segment"
        inet_switch["s0"] --- inet_host["h0"]
    end
    
    subgraph "Local Network 1"
        s1["s1"] --- h1["h1 (192.168.1.100)"]
    end
    
    subgraph "Local Network 2"
        s2["s2"] --- h2["h2 (192.168.2.100)"]
    end
    
    nat1["NAT1 (192.168.1.1)"] --- inet_switch
    nat1 --- s1
    
    nat2["NAT2 (192.168.2.1)"] --- inet_switch
    nat2 --- s2
```

Sources: [examples/natnet.py:1-70]()

This configuration creates two separate local networks (192.168.1.0/24 and 192.168.2.0/24), each with its own NAT gateway to a common internet segment.

## Linux Bridge Configuration

The Linux bridge provides an alternative to OVS switches with native Linux bridging capabilities and optional spanning tree protocol support for loop prevention.

```mermaid
graph TD
    subgraph "Linux Bridge Implementation"
        switch["Switch"] --> linux_bridge["LinuxBridge"]
        linux_bridge -->|"start()"|bridge_start["Create Linux bridge\nAdd interfaces\nEnable STP"]
        linux_bridge -->|"stop()"|bridge_stop["Remove bridge"]
    end
    
    subgraph "Network Example"
        lb["LinuxBridge (s1)"] --- h1["h1"]
        lb --- h2["h2"]
        lb --- h3["h3"]
    end
```

Sources: [mininet/nodelib.py:13-69]()

Key features of `LinuxBridge`:
- Pure Linux kernel bridge implementation
- Optional spanning tree protocol (STP) support
- Bridge priority configuration
- Compatible with standard Mininet topologies

LinuxBridge is particularly useful for:
- Testing network behavior with STP
- Emulating networks with loops that require STP for protection
- Ensuring compatibility with older network equipment

## Multiple Link Configurations

Creating multiple links between nodes allows for testing link aggregation, redundant paths, and load balancing scenarios.

```mermaid
graph TD
    subgraph "Multiple Links Example"
        s1["s1"]
        h1["h1"] --- |"eth0"|s1
        h1 --- |"eth1"|s1
        h2["h2"] --- |"eth0"|s1
        h2 --- |"eth1"|s1
    end
```

Sources: [examples/multilink.py:1-37]()

The example demonstrates creating multiple interfaces between the same nodes:

```python
def build(self, n, **_kwargs):
    h1, h2 = self.addHost('h1'), self.addHost('h2')
    s1 = self.addSwitch('s1')
    
    for _ in range(n):
        self.addLink(s1, h1)  # Creates multiple links
        self.addLink(s1, h2)
```

Multiple links can be used for:
- Link aggregation (bonding/teaming) testing
- Redundant path creation and failover testing
- Complex routing scenarios with multiple paths

## Control Networks

A control network configuration separates the control plane from the data plane, allowing for testing complex control architectures, SDN deployments, and multi-controller failover scenarios.

```mermaid
graph TD
    subgraph "Control Network"
        cs0["Control Switch (cs0)"]
        c0["Controller (c0)"] --- cs0
        c1["Controller (c1)"] --- cs0
        c2["Controller (c2)"] --- cs0
        c3["Controller (c3)"] --- cs0
        root["Root Namespace"] --- cs0
    end
    
    subgraph "Data Network"
        ds0["Data Switch (s0)"]
        ds1["Data Switch (s1)"]
        ds2["Data Switch (s2)"]
        ds3["Data Switch (s3)"]
        
        ds0 --- ds1
        ds0 --- ds2
        ds1 --- h1["h1"]
        ds1 --- h2["h2"]
        ds2 --- h3["h3"]
        ds2 --- h4["h4"]
        
        c0 -.-> ds0
        c0 -.-> ds1
        c0 -.-> ds2
        c1 -.-> ds0
        c1 -.-> ds1
        c1 -.-> ds2
    end
```

Sources: [examples/controlnet.py:1-162]()

Key components:
1. **Control Network** - A separate Mininet instance for controller communication
2. **Data Network** - The main network carrying user traffic
3. **DataController** - A specialized controller class that connects both networks
4. **MininetFacade** - A unified interface to control both networks from a single CLI

The `MininetFacade` class provides a unified view of all networks, allowing:
- Access to nodes in any network through a single interface
- Management of all networks with a single CLI
- Transparent interaction with nodes regardless of which network they belong to

Sources: [examples/controlnet.py:42-98]()

## Specialized Topologies

Containernet supports several specialized topologies for creating complex network structures.

### Torus Topology

A 2D torus topology creates a mesh-like structure with loops, requiring STP for Ethernet compatibility:

```mermaid
graph TD
    subgraph "3x3 Torus Topology"
        s11["s1x1"] --- s12["s1x2"] --- s13["s1x3"] --- s11
        s21["s2x1"] --- s22["s2x2"] --- s23["s2x3"] --- s21
        s31["s3x1"] --- s32["s3x2"] --- s33["s3x3"] --- s31
        
        s11 --- s21 --- s31 --- s11
        s12 --- s22 --- s32 --- s12
        s13 --- s23 --- s33 --- s13
        
        s11 --- h11["h1x1"]
        s12 --- h12["h1x2"]
        s13 --- h13["h1x3"]
        s21 --- h21["h2x1"]
        s22 --- h22["h2x2"]
        s23 --- h23["h2x3"]
        s31 --- h31["h3x1"]
        s32 --- h32["h3x2"]
        s33 --- h33["h3x3"]
    end
```

Sources: [mininet/topolib.py:73-113]()

⚠️ **Warning:** The torus topology contains loops and requires STP-enabled switches (such as LinuxBridge with STP enabled) to function properly.

### Tree Topologies for Containers

Containernet extends standard tree topologies to support Docker containers as hosts:

```mermaid
graph TD
    subgraph "Container Tree Topology"
        s1["s1"] --- s2["s2"]
        s1 --- s3["s3"]
        
        s2 --- h1["h1 (Docker)"]
        s2 --- h2["h2 (Docker)"]
        s3 --- h3["h3 (Docker)"]
        s3 --- h4["h4 (Docker)"]
    end
```

Sources: [mininet/topolib.py:35-70](), [examples/containernet_topology_example.py:1-22]()

The `ContainerTreeTopo` class extends the standard tree topology to create Docker containers instead of regular hosts:

```python
# Creating a tree network with Docker containers
network = TreeContainerNet(depth=2, fanout=2, dimage="ubuntu:trusty")
```

## Advanced NAT Customization

The NAT class supports several customization options for more complex scenarios:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `subnet` | Internal subnet to NAT | '10.0/8' |
| `localIntf` | Internal interface name | Auto-detected |
| `flush` | Flush existing iptables rules | False |
| `inetIntf` | External interface name | First interface |

Sources: [mininet/nodelib.py:72-154]()

### Manual NAT Configuration Example

For custom NAT scenarios, you can configure NAT rules manually:

```python
# Create a NAT node with specific subnet and interfaces
nat = net.addNode('nat1', cls=NAT, 
                  subnet='192.168.1.0/24',
                  localIntf='nat1-eth1', 
                  inetIntf='nat1-eth0')

# Connect NAT node to internal and external networks
net.addLink(nat, internalSwitch, intfName1='nat1-eth1')
net.addLink(nat, externalSwitch, intfName1='nat1-eth0')
```

## Best Practices

When implementing specialized network configurations:

1. **NAT Usage**:
   - Use `net.addNAT().configDefault()` for simple internet access
   - For multiple subnets, create explicit NAT nodes with custom parameters
   - Consider security implications of exposing internal networks

2. **Linux Bridge vs OVS**:
   - Use OVS for most SDN scenarios
   - Use LinuxBridge when STP is required or for compatibility testing
   - LinuxBridge is useful for testing loop protection mechanisms

3. **Multiple Links**:
   - Define clear interface naming for multiple links
   - Consider using TCLinks for differentiated link properties
   - Remember that interface names will increment (eth0, eth1, etc.)

4. **Control Networks**:
   - Isolate critical control traffic from data traffic
   - Use MininetFacade for unified management
   - Consider controller failover scenarios in your design

5. **Complex Topologies**:
   - For large topologies, use programmatic generation
   - Test performance with smaller instances before scaling
   - Consider using Container-specific topologies when working with Docker

Sources: [examples/natnet.py:1-70](), [examples/multilink.py:1-37](), [examples/controlnet.py:1-162]()

---

# Page: GUI Tools

# GUI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/consoles.py](examples/consoles.py)
- [examples/emptynet.py](examples/emptynet.py)
- [examples/miniedit.py](examples/miniedit.py)

</details>



This page documents the graphical tools available in Containernet that help users create, visualize, and interact with network topologies. These tools provide alternatives to command-line configuration, making it easier to design and manage complex network scenarios. For information about command-line interfaces, see [CLI and Interaction](#2.4).

## Overview

Containernet includes two primary graphical tools:

1. **MiniEdit** - A visual network topology editor that allows users to create and configure networks using drag-and-drop
2. **ConsoleApp** - A multi-window terminal interface for monitoring and interacting with multiple nodes simultaneously

Both tools are built using Python's Tkinter GUI framework and integrate directly with Containernet's core functionality.

## MiniEdit Topology Editor

MiniEdit is a graphical network editor that allows users to visually create, edit, and run Containernet network topologies. It supports all Containernet node types, including Docker containers.

### Architecture

The diagram below shows the main components of MiniEdit and how they interact with Containernet:

```mermaid
flowchart TD
    subgraph "MiniEdit GUI"
        Canvas["Canvas\n(Network Visualization)"]
        Toolbar["Toolbar\n(Node/Link Creation)"]
        MenuBar["MenuBar\n(File/Run Operations)"]
        Dialogs["Configuration Dialogs\n(Host/Switch/Link Properties)"]
    end
    
    subgraph "Containernet Core"
        Net["Mininet/Containernet"]
        NodeSystem["Node System\n(Host, Docker, Switch, Controller)"]
        LinkSystem["Link System\n(Link, TCLink)"]
        TopoSystem["Topology System"]
    end
    
    Canvas --> Net
    Toolbar --> Canvas
    MenuBar --> Canvas
    Dialogs --> NodeSystem
    Dialogs --> LinkSystem
    Canvas --> NodeSystem
    Canvas --> LinkSystem
    Canvas --> TopoSystem
    Net --> NodeSystem
    Net --> LinkSystem
    Net --> TopoSystem
```

Sources: [examples/miniedit.py:1185-1352]()

### Key Components

MiniEdit consists of several key Tkinter GUI components:

```mermaid
classDiagram
    class MiniEdit {
        +createMenubar()
        +createCanvas()
        +createToolbar()
        +addNode()
        +doRun()
        +doStop()
        +saveTopology()
        +loadTopology()
    }
    
    class Canvas {
        +create_window()
        +bind()
    }
    
    class NodeDialog {
        +HostDialog
        +DockerDialog
        +SwitchDialog
        +ControllerDialog
    }
    
    class LinkDialog {
        +apply()
    }
    
    MiniEdit --> Canvas : uses
    MiniEdit --> NodeDialog : opens
    MiniEdit --> LinkDialog : opens
```

Sources: [examples/miniedit.py:1185-1352](), [examples/miniedit.py:445-626](), [examples/miniedit.py:628-717](), [examples/miniedit.py:719-905](), [examples/miniedit.py:990-1055]()

### Node Types

MiniEdit supports creating and configuring all node types available in Containernet:

| Node Type | Description | Configuration Options |
|-----------|-------------|------------------------|
| Host | Standard Mininet host | CPU, cores, IP address, VLAN interfaces, external interfaces |
| Docker | Docker container | Docker image, IP address, multi-interface IPs, start command |
| Switch | Open vSwitch or legacy switch | Switch type, DPID, NetFlow, sFlow, IP address |
| Controller | Network controller | Controller type, IP, port, protocol |

Sources: [examples/miniedit.py:445-626](), [examples/miniedit.py:628-717](), [examples/miniedit.py:719-905](), [examples/miniedit.py:1056-1145]()

### Usage Workflow

The typical workflow for using MiniEdit is illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant MiniEdit
    participant Containernet
    
    User->>MiniEdit: Launch application
    User->>MiniEdit: Add nodes (hosts, switches, controllers)
    User->>MiniEdit: Add links between nodes
    User->>MiniEdit: Configure node properties
    User->>MiniEdit: Configure link properties
    User->>MiniEdit: Save topology
    User->>MiniEdit: Click "Run"
    MiniEdit->>Containernet: Create network with topology
    Containernet->>MiniEdit: Network running
    User->>MiniEdit: Interact with nodes (xterm, ping, etc.)
    User->>MiniEdit: Click "Stop"
    MiniEdit->>Containernet: Stop network
```

Sources: [examples/miniedit.py:1499-1511]()

### Starting MiniEdit

MiniEdit can be launched directly from the command line:

```
sudo python examples/miniedit.py
```

This will open the MiniEdit window with an empty canvas ready for network design.

Sources: [examples/miniedit.py:1-15]()

## ConsoleApp Monitoring Tool

ConsoleApp provides a multi-window terminal interface for monitoring and interacting with multiple nodes simultaneously. It's particularly useful for observing network performance across all nodes in a topology.

### Architecture

The diagram below shows the main components of ConsoleApp:

```mermaid
flowchart TD
    subgraph "ConsoleApp"
        CA["ConsoleApp"]
        MB["MenuBar\n(Hosts/Switches/Controllers/Graph)"]
        CF["Console Frames"]
        G["Graph\n(Bandwidth Visualization)"]
    end
    
    subgraph "Console Components"
        Console["Console\n(Per Node)"]
        Text["Text Widget\n(Command Output)"]
        Button["Node Button\n(Opens Terminal)"]
    end
    
    subgraph "Containernet"
        Net["Mininet/Containernet"]
        Nodes["Network Nodes"]
    end
    
    CA --> MB
    CA --> CF
    CA --> G
    CF --> Console
    Console --> Text
    Console --> Button
    Console ---> Nodes
    G --> Net
    Net --> Nodes
```

Sources: [examples/consoles.py:278-319]()

### Key Components

The ConsoleApp consists of these primary components:

```mermaid
classDiagram
    class ConsoleApp {
        +createMenuBar()
        +createConsoles()
        +select()
        +ping()
        +iperf()
        +stop()
        +quit()
    }
    
    class Console {
        +makeWidgets()
        +bindEvents()
        +handleReadable()
        +sendCmd()
        +clear()
    }
    
    class Graph {
        +createWidgets()
        +addBar()
        +clear()
    }
    
    ConsoleApp --> Console : contains_many
    ConsoleApp --> Graph : contains
```

Sources: [examples/consoles.py:41-169](), [examples/consoles.py:172-276](), [examples/consoles.py:278-449]()

### Features

ConsoleApp provides several useful features for network monitoring:

1. **Multiple Console Views**: Separate tabs for hosts, switches, and controllers
2. **Command Broadcasting**: Send commands to all nodes at once
3. **Performance Testing**: Built-in ping and iperf tests
4. **Bandwidth Visualization**: Graph showing bandwidth usage across the network
5. **Terminal Access**: Direct terminal access to individual nodes

Sources: [examples/consoles.py:371-389](), [examples/consoles.py:405-433]()

### Usage

The typical usage pattern for ConsoleApp is:

```mermaid
sequenceDiagram
    participant User
    participant ConsoleApp
    participant Network
    
    User->>ConsoleApp: Launch application with network
    ConsoleApp->>Network: Connect to nodes
    User->>ConsoleApp: Select "Hosts" tab
    User->>ConsoleApp: Click "Ping" button
    ConsoleApp->>Network: Send ping commands to hosts
    Network->>ConsoleApp: Return ping results
    User->>ConsoleApp: Click "Iperf" button
    ConsoleApp->>Network: Set up iperf servers/clients
    Network->>ConsoleApp: Return bandwidth measurements
    ConsoleApp->>ConsoleApp: Update bandwidth graph
    User->>ConsoleApp: Click "Interrupt" to stop tests
    User->>ConsoleApp: Click "Quit" to exit
```

Sources: [examples/consoles.py:405-449]()

### Starting ConsoleApp

ConsoleApp can be started programmatically after creating a network:

```python
from mininet.log import setLogLevel
from mininet.topolib import TreeNet
from consoles import ConsoleApp

# Set up logging
setLogLevel('info')

# Create a network
network = TreeNet(depth=2, fanout=4)
network.start()

# Launch the ConsoleApp
app = ConsoleApp(network, width=4)
app.mainloop()

# When done, stop the network
network.stop()
```

Sources: [examples/consoles.py:464-470]()

## Integration with Containernet Features

Both GUI tools fully support Containernet's Docker integration, allowing users to create and configure Docker containers graphically.

### Docker Container Support

MiniEdit includes a dedicated Docker tool in its toolbar and specialized configuration dialog for Docker containers, while ConsoleApp can monitor and interact with Docker containers just like regular hosts.

```mermaid
flowchart TD
    subgraph "MiniEdit Docker Support"
        DockerTool["Docker Tool\n(Toolbar Button)"]
        DockerDialog["DockerDialog\n(Configuration UI)"]
        DockerConfig["Docker Configuration\n(Image, Command, IPs)"]
    end
    
    subgraph "Containernet Docker"
        DockerClass["Docker Class\n(extends Host)"]
        DockerNode["DockerNode\n(Runtime Instance)"]
    end
    
    DockerTool --> DockerDialog
    DockerDialog --> DockerConfig
    DockerConfig --> DockerClass
    DockerClass --> DockerNode
```

Sources: [examples/miniedit.py:628-717](), [examples/miniedit.py:1246-1253](), [examples/miniedit.py:1289-1293](), [examples/miniedit.py:1299-1303]()

## Limitations and Considerations

While the GUI tools offer significant advantages in terms of ease of use, there are some limitations to be aware of:

1. **Performance**: For very large topologies, the GUI tools may become slow
2. **Advanced Features**: Some advanced Containernet features may only be accessible through the Python API
3. **Automation**: For automated testing or deployment, command-line scripts are more suitable

## Conclusion

Containernet's GUI tools provide intuitive interfaces for creating, configuring, and monitoring network topologies. MiniEdit offers a complete graphical environment for network design, while ConsoleApp provides powerful monitoring capabilities for running networks. These tools make Containernet more accessible to users who prefer visual interfaces over command-line interactions.

For more complex scenarios or specific requirements, these GUI tools can be combined with direct Python API usage as described in [Basic Usage](#4) and [Advanced Features](#5).

---

# Page: MiniEdit

# MiniEdit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/miniedit.py](examples/miniedit.py)

</details>



MiniEdit is a graphical network editor for Containernet (an extension of Mininet) that provides a user-friendly interface for visually creating, configuring, and running network topologies. Unlike scripting-based approaches, MiniEdit allows users to design networks by dragging and dropping network elements onto a canvas, connecting them with links, and configuring properties through dialog boxes.

For information about the command-line interface and programmatic control of networks, see [CLI and Interaction](#2.4).

## Overview

MiniEdit serves as a graphical frontend for Containernet, allowing users to:
- Create network topologies with various node types (hosts, Docker containers, switches, controllers)
- Configure node and link properties through intuitive dialogs
- Save and load network topologies
- Run networks directly from the GUI
- Export topologies as Python scripts for automation

### Architecture Overview

```mermaid
graph TD
    subgraph "MiniEdit_Application"
        UI["User Interface"]
        Canvas["Canvas"]
        NodeTools["Node Tools"]
        LinkTools["Link Tools"]
        ConfigDialogs["Configuration Dialogs"]
        NetworkModel["Network Model"]
    end
    
    subgraph "Containernet"
        ContainernetAPI["Containernet API"]
        NetworkTopo["Network Topology"]
        Nodes["Network Nodes"]
        Links["Network Links"]
    end
    
    UI --> Canvas
    UI --> NodeTools
    UI --> LinkTools
    UI --> ConfigDialogs
    
    Canvas --> NetworkModel
    NodeTools --> NetworkModel
    LinkTools --> NetworkModel
    ConfigDialogs --> NetworkModel
    
    NetworkModel --> ContainernetAPI
    ContainernetAPI --> NetworkTopo
    NetworkTopo --> Nodes
    NetworkTopo --> Links
```

Sources: [examples/miniedit.py:1185-1967]()

## User Interface

The MiniEdit interface consists of a main window with several key components:

```mermaid
graph TB
    subgraph "MiniEdit_Window"
        Toolbar["Toolbar (Left)"]
        Canvas["Canvas (Center)"]
        Menus["Menus (Top)"]
    end
    
    Toolbar --> Select["Select Tool"]
    Toolbar --> Host["Host Tool"]
    Toolbar --> Docker["Docker Tool"]
    Toolbar --> Switch["Switch Tool"]
    Toolbar --> LegacySwitch["Legacy Switch Tool"]
    Toolbar --> LegacyRouter["Legacy Router Tool"]
    Toolbar --> NetLink["Link Tool"]
    Toolbar --> Controller["Controller Tool"]
    Toolbar --> RunButton["Run Button"]
    Toolbar --> StopButton["Stop Button"]
    
    Menus --> FileMenu["File Menu"]
    Menus --> EditMenu["Edit Menu"]
    Menus --> RunMenu["Run Menu"]
    Menus --> HelpMenu["Help Menu"]
```

Sources: [examples/miniedit.py:1358-1394](), [examples/miniedit.py:1450-1497](), [examples/miniedit.py:1397-1436]()

### Menu Bar
- **File**: New, Open, Save, Export Script
- **Edit**: Cut, Preferences
- **Run**: Run, Stop, Show OVS Summary, Root Terminal
- **Help**: About MiniEdit

Sources: [examples/miniedit.py:1358-1394]()

### Toolbar
The toolbar contains tools for creating network elements:

| Tool | Description |
|------|-------------|
| Select | Select and move network elements |
| Host | Add a standard host |
| Docker | Add a Docker container host |
| Switch | Add an OpenFlow switch |
| LegacySwitch | Add a non-OpenFlow switch |
| LegacyRouter | Add a router without OpenFlow support |
| NetLink | Add links between nodes |
| Controller | Add an OpenFlow controller |
| Run | Start the network |
| Stop | Stop the network |

Sources: [examples/miniedit.py:1245-1253](), [examples/miniedit.py:1450-1497]()

## Network Elements

MiniEdit allows you to create various network elements that correspond to Containernet node types.

### Node Types and Relationships

```mermaid
graph TD
    Node["Node"] --> Host["Host"]
    Node --> Controller["Controller"]
    Node --> Switch["customOvs"]
    
    Host --> CPULimitedHost["CPULimitedHost"]
    Host --> Docker["Docker"]
    
    Controller --> RemoteController["RemoteController"]
    Controller --> OVSController["OVSController"]
    Controller --> InbandController["InbandController"]
    
    Switch --> LegacySwitch["LegacySwitch"]
    Switch --> CustomUserSwitch["CustomUserSwitch"]
    
    Node --> LegacyRouter["LegacyRouter"]
    
    Link["Link"] --> TCLink["TCLink"]
```

Sources: [examples/miniedit.py:32-39](), [examples/miniedit.py:97-177]()

### Supported Node Types

#### Host
A standard Mininet host that can run commands and applications.

#### Docker
A Docker container that can run containerized applications.

#### Switch
An OpenFlow-enabled switch (customOvs, UserSwitch, etc.).

#### LegacySwitch
A non-OpenFlow switch operating in standalone mode.

#### LegacyRouter
A router with IP forwarding enabled.

#### Controller
An OpenFlow controller (Remote, Inband, OVS, Reference).

Sources: [examples/miniedit.py:100-176](), [examples/miniedit.py:2243-2318]()

## Creating and Editing Networks

### Workflow

```mermaid
sequenceDiagram
    participant User
    participant MiniEdit
    participant Containernet
    
    User->>MiniEdit: Create new topology
    User->>MiniEdit: Add hosts and switches
    User->>MiniEdit: Connect with links
    User->>MiniEdit: Configure nodes and links
    User->>MiniEdit: Click Run
    MiniEdit->>Containernet: Build network
    MiniEdit->>Containernet: Start network
    Containernet-->>MiniEdit: Network running
    User->>MiniEdit: Interact with network
    User->>MiniEdit: Click Stop
    MiniEdit->>Containernet: Stop network
    User->>MiniEdit: Save topology
```

Sources: [examples/miniedit.py:1499-1510](), [examples/miniedit.py:3258-3293](), [examples/miniedit.py:3294-3316]()

### Adding Nodes
1. Select the desired node tool from the toolbar (Host, Docker, Switch, etc.)
2. Click on the canvas to place the node
3. Right-click on the node and select "Properties" to configure it

The node will be assigned a default name based on its type (h1, d1, s1, c0, etc.), which can be changed in the properties dialog.

Sources: [examples/miniedit.py:2243-2318]()

### Adding Links
1. Select the NetLink tool from the toolbar
2. Click on the source node
3. Drag to the destination node and release
4. Right-click on the link and select "Properties" to configure it

Control links (between switches and controllers) are automatically created with red dashed lines, while data links are shown as solid blue lines.

Sources: [examples/miniedit.py:2484-2560]()

## Configuration Dialogs

MiniEdit uses dialog classes to configure network elements:

```mermaid
classDiagram
    class CustomDialog {
        +__init__(master, title)
        +body(master)
        +apply()
    }
    
    class HostDialog {
        +__init__(master, title, prefDefaults)
        +body(master)
        +apply()
    }
    
    class DockerDialog {
        +__init__(master, title, prefDefaults)
        +body(master)
        +apply()
    }
    
    class SwitchDialog {
        +__init__(master, title, prefDefaults)
        +body(master)
        +apply()
    }
    
    class LinkDialog {
        +__init__(parent, title, linkDefaults)
        +body(master)
        +apply()
    }
    
    class ControllerDialog {
        +__init__(parent, title, ctrlrDefaults)
        +body(master)
        +apply()
    }
    
    class PrefsDialog {
        +__init__(parent, title, prefDefaults)
        +body(master)
        +apply()
    }
    
    CustomDialog <|-- HostDialog
    CustomDialog <|-- DockerDialog
    CustomDialog <|-- SwitchDialog
```

Sources: [examples/miniedit.py:410-443](), [examples/miniedit.py:445-626](), [examples/miniedit.py:628-717](), [examples/miniedit.py:719-905](), [examples/miniedit.py:990-1055](), [examples/miniedit.py:1056-1144](), [examples/miniedit.py:179-407]()

### Host Configuration Options

| Option | Description |
|--------|-------------|
| Hostname | Name of the host |
| IP Address | IP address for the host |
| Default Route | Default gateway for the host |
| CPU | CPU allocation (for CPULimitedHost) |
| Cores | CPU cores to use |
| Scheduler | CPU scheduling type (host, cfs, rt) |
| External Interfaces | Physical interfaces to bind to the host |
| VLAN Interfaces | VLAN interfaces to create |
| Private Directories | Directories private to this host |
| Start Command | Command to run when starting the host |
| Stop Command | Command to run when stopping the host |

Sources: [examples/miniedit.py:445-626]()

### Docker Configuration Options

| Option | Description |
|--------|-------------|
| Hostname | Name of the Docker container |
| Docker Image | Docker image to use for the container |
| IP Address | IP address for the container |
| Multihoming IPs | Additional IP addresses for multihomed containers |
| Start Command | Command to run when starting the container |

Sources: [examples/miniedit.py:628-717]()

### Switch Configuration Options

| Option | Description |
|--------|-------------|
| Hostname | Name of the switch |
| DPID | Datapath ID for the switch |
| Switch Type | Type of switch (Default, OVS, User, UserNS, IVS) |
| Switch IP | Management IP address for the switch |
| DPCTL Port | Port for dpctl commands |
| NetFlow | Enable/disable NetFlow |
| sFlow | Enable/disable sFlow |
| External Interfaces | Physical interfaces to bind to the switch |
| Start Command | Command to run when starting the switch |
| Stop Command | Command to run when stopping the switch |

Sources: [examples/miniedit.py:719-905]()

### Controller Configuration Options

| Option | Description |
|--------|-------------|
| Name | Name of the controller |
| Controller Type | Type of controller (Remote, In-Band, OpenFlow Reference, OVS) |
| IP Address | Controller IP address |
| Port | Controller port |
| Protocol | Controller protocol (TCP, SSL) |

Sources: [examples/miniedit.py:1056-1144]()

### Link Configuration Options

| Option | Description |
|--------|-------------|
| Bandwidth | Link bandwidth in Mbps |
| Delay | Link delay |
| Loss | Packet loss percentage |
| Max Queue Size | Maximum queue size |
| Jitter | Link jitter |
| Speedup | Link speedup factor |

Sources: [examples/miniedit.py:990-1055]()

## Running Networks

### Building and Starting

When you click the "Run" button, MiniEdit:

1. Creates a Containernet instance
2. Builds nodes (hosts, switches, controllers)
3. Establishes links between nodes
4. Starts the network
5. Applies post-start configuration

During this process, the toolbar tools are disabled to prevent modifications to the running network.

Sources: [examples/miniedit.py:1499-1504](), [examples/miniedit.py:3152-3168](), [examples/miniedit.py:3258-3293]()

### Network Interaction

While the network is running, you can:

- Right-click on a host and select "Terminal" to open a terminal window
- Right-click on a link and select "Link Up" or "Link Down" to change link state
- Right-click on a switch and select "List bridge details" to see switch information
- Select "Show OVS Summary" from the Run menu to see OpenFlow switch details
- Select "Root Terminal" to open a terminal with root privileges

Sources: [examples/miniedit.py:3405-3418](), [examples/miniedit.py:3728-3750](), [examples/miniedit.py:2809-2820](), [examples/miniedit.py:2823-2828]()

### Stopping the Network

When you click the "Stop" button:

1. User-defined stop commands are executed for hosts and switches
2. The network is stopped
3. Terminal screens are cleaned up
4. Toolbar tools are re-enabled

Sources: [examples/miniedit.py:1505-1510](), [examples/miniedit.py:3294-3316]()

## Saving and Loading

### Saving Topologies

Topologies are saved in JSON format with the .mn extension:

1. Select "Save" from the File menu
2. Choose a location and filename
3. The file will contain:
   - Host information (position, options)
   - Switch information (position, options)
   - Controller information (position, options)
   - Link information (endpoints, options)
   - Application preferences

Sources: [examples/miniedit.py:1742-1814]()

### Loading Topologies

To load a saved topology:

1. Select "Open" from the File menu
2. Select a previously saved .mn file
3. MiniEdit will:
   - Clear the current topology
   - Load application preferences
   - Create controllers, hosts, and switches
   - Establish links between nodes

Sources: [examples/miniedit.py:1549-1719]()

### Exporting as Python Scripts

To export the current topology as a Python script:

1. Select "Export Level 2 Script" from the File menu
2. Choose a location and filename (.py extension)
3. The script will include:
   - Necessary Containernet imports
   - Network creation
   - Controller, switch, and host definitions
   - Link establishment
   - Network startup and configuration
   - CLI setup

This allows you to run the topology outside of MiniEdit, modify it programmatically, or integrate it into larger automation systems.

Sources: [examples/miniedit.py:1817-2167]()

## Preferences

MiniEdit's preferences dialog allows configuration of global settings:

| Preference | Description |
|------------|-------------|
| IP Base | Base IP address for the network (default: 10.0.0.0/8) |
| Default Terminal | Terminal type to use (xterm, gterm) |
| Start CLI | Whether to start the Mininet CLI when running the network |
| Default Switch | Switch type to use by default (OVS, IVS, User, UserNS) |
| OpenFlow Versions | OpenFlow versions to enable for OVS switches |
| DPCTL Port | Port for dpctl commands |
| sFlow | sFlow settings for traffic monitoring |
| NetFlow | NetFlow settings for traffic monitoring |

Sources: [examples/miniedit.py:179-407]()

## Conclusion

MiniEdit provides a user-friendly graphical interface for creating, configuring, and running Containernet networks, making network design and testing more accessible without requiring detailed knowledge of the Containernet API or Python scripting.

The tool serves as both an educational resource for learning about network topologies and a practical utility for designing and testing network setups before deploying them in production environments.

Sources: [examples/miniedit.py:1-3967]()

---

# Page: Console Tools

# Console Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/consoles.py](examples/consoles.py)
- [examples/emptynet.py](examples/emptynet.py)

</details>



This document covers the console-based tools available in Containernet for network management, monitoring, and interaction. Console tools provide interfaces for controlling and observing your network, whether through a command-line interface or graphical consoles. For information about graphical network creation tools, see [MiniEdit](#6.1).

## Overview of Console Tools

Containernet provides several ways to interact with your virtual network through console-based interfaces:

1. **Command Line Interface (CLI)**: The primary text-based interface for controlling and monitoring your network
2. **Console Application**: A graphical multi-console interface for monitoring multiple nodes simultaneously
3. **Direct Terminal Access**: Direct shell access to individual nodes

```mermaid
flowchart LR
    User["User"]
    
    subgraph "Console Interfaces"
        CLI["mininet.cli.CLI"]
        ConsoleApp["ConsoleApp<br>(Tkinter-based)"]
        Term["Direct Terminals<br>(makeTerms)"]
    end
    
    subgraph "Network"
        Net["Containernet Network"]
    end
    
    User --> CLI
    User --> ConsoleApp
    User --> Term
    
    CLI --> Net
    ConsoleApp --> Net
    Term --> Net
```

Sources: [examples/consoles.py:1-470](), [examples/emptynet.py:1-46]()

## Command Line Interface (CLI)

The CLI is the default interface when running Containernet. It provides a text-based prompt that allows direct commands to the network and individual nodes.

### Basic CLI Usage

The CLI is launched automatically at the end of your script by calling `CLI(net)` where `net` is your Mininet/Containernet network object:

```python
from mininet.cli import CLI
# After creating and starting your network
CLI(net)
```

### Common CLI Commands

| Command | Description |
|---------|-------------|
| `help` | Display available commands |
| `nodes` | List all nodes in the network |
| `net` | List network connections |
| `dump` | Display network information |
| `<node> cmd` | Run command on node (e.g., `h1 ifconfig`) |
| `pingall` | Ping between all hosts |
| `iperf` | Run iperf between hosts |
| `links` | Display network links |
| `xterm <node>` | Open xterm for specified node |
| `exit` or `quit` | Exit the CLI |

Sources: [examples/emptynet.py:37-37]()

## Graphical Console Application

Containernet includes a Tkinter-based multi-console application that provides a graphical interface for monitoring and interacting with multiple nodes simultaneously. This is particularly useful for observing network behavior across many nodes.

### Console App Architecture

The Console App consists of several key components:

```mermaid
classDiagram
    ConsoleApp -- "n" Console
    ConsoleApp -- "1" Graph
    
    class ConsoleApp {
        net: Mininet network
        consoles: Dict of console groups
        menubar: Frame
        createMenuBar()
        select(groupName)
        ping()
        iperf()
        stop()
        quit()
    }
    
    class Console {
        node: Node reference
        text: Text widget
        prompt: String
        sendCmd(cmd)
        handleReturn(event)
        handleInt(event)
        handleReadable(fds)
        waitOutput()
    }
    
    class Graph {
        barwidth: Int
        gheight: Int
        gwidth: Int
        addBar(yval)
        clear()
        setTitle(text)
    }
```

Sources: [examples/consoles.py:41-170](), [examples/consoles.py:172-276](), [examples/consoles.py:278-449]()

### Using the Console Application

The Console App creates a window with multiple tabs for hosts, switches, controllers, and a bandwidth graph. Each node has its own console for input and output.

```mermaid
flowchart TD
    subgraph "ConsoleApp Window"
        Menu["Menu Bar<br>(Hosts|Switches|Controllers|Graph|Ping|Iperf|Interrupt|Clear|Quit)"]
        
        subgraph "Console Area"
            Hosts["Host Consoles"]
            Switches["Switch Consoles"]
            Controllers["Controller Consoles"]
            Graph["Bandwidth Graph"]
        end
    end
    
    Menu -->|"Select"| Hosts
    Menu -->|"Select"| Switches
    Menu -->|"Select"| Controllers
    Menu -->|"Select"| Graph
    
    Menu -->|"Ping"| RunPing["Run ping between hosts"]
    Menu -->|"Iperf"| RunIperf["Run iperf between hosts"]
    Menu -->|"Interrupt"| StopCommands["Interrupt running commands"]
    Menu -->|"Clear"| ClearConsoles["Clear console output"]
    Menu -->|"Quit"| ExitApp["Exit application"]
```

To launch the Console App:

```python
from examples.consoles import ConsoleApp
# After creating and starting your network
app = ConsoleApp(network)
app.mainloop()
```

### Key Features

1. **Multiple Console Views**: Switch between viewing hosts, switches, or controllers
2. **Command Input**: Type commands directly into any console
3. **Bandwidth Monitoring**: Visual graph displays bandwidth measurements from iperf tests
4. **Pre-configured Tests**: Run ping or iperf tests across all hosts with a single button click
5. **Direct Terminal Access**: Open an xterm for any node by clicking its title button

Sources: [examples/consoles.py:278-344](), [examples/consoles.py:371-389]()

## Node Interaction

### Console Interaction Flow

The console tools provide various ways to interact with nodes, following this general flow:

```mermaid
sequenceDiagram
    actor User
    participant CLI as Command Line Interface
    participant Console as Console Window
    participant Node as Network Node
    
    User->>CLI: Enter command "h1 ping h2"
    CLI->>Node: Execute command on h1
    Node-->>CLI: Return command output
    CLI-->>User: Display output
    
    User->>Console: Enter command in h1 console
    Console->>Node: Send command to h1
    Node-->>Console: Stream output to console
    Console-->>User: Display output in real-time
    
    User->>CLI: Enter "xterm h1"
    CLI->>Node: Open terminal for h1
    Node-->>User: Interactive shell
```

Sources: [examples/consoles.py:119-154]()

### Console Output Monitoring

The console application monitors node output in real-time, parsing it for specific patterns. For example, during iperf tests, bandwidth measurements are extracted and used to update the graph:

```python
# Simplified representation of monitoring
def updateGraph(console, output):
    # Extract bandwidth values from iperf output
    m = re.search(r'(\d+.?\d*) ([KMG]?bits)/sec', output)
    if m:
        val, units = float(m.group(1)), m.group(2)
        # Convert to Gbps and update graph
        graph.addBar(val)
```

Sources: [examples/consoles.py:320-338](), [examples/consoles.py:148-154]()

## Usage Examples

### Basic CLI Example

```python
from mininet.net import Mininet
from mininet.cli import CLI

# Create network
net = Mininet()
# Add nodes and links
# ...
# Start network
net.start()
# Launch CLI
CLI(net)
# After user exits CLI, stop network
net.stop()
```

### Console App Example

```python
from mininet.topolib import TreeNet
from examples.consoles import ConsoleApp

# Create a tree network
network = TreeNet(depth=2, fanout=4)
# Start the network
network.start()
# Launch the console application
app = ConsoleApp(network, width=4)
app.mainloop()
# After console app exits, stop network
network.stop()
```

Sources: [examples/emptynet.py:13-40](), [examples/consoles.py:464-470]()

## Advanced Features

### Custom Output Hooks

The Console App allows registering output hooks to process console output:

```python
# Register function to process output from all host consoles
app.setOutputHook(myProcessingFunction)

# Define processing function
def myProcessingFunction(console, output):
    # Process output text
    print(f"Output from {console.node.name}: {output}")
```

Sources: [examples/consoles.py:340-345](), [examples/consoles.py:320-338]()

### Programmatic Command Execution

Both the CLI and Console App support programmatic execution of commands across multiple nodes:

```python
# In CLI
CLI.do_ping(net.nameToNode, '-c 3 10.0.0.2')

# In Console App
app.ping()  # Ping between all hosts
app.iperf() # Run iperf between all hosts
```

Sources: [examples/consoles.py:405-416](), [examples/consoles.py:417-433]()

## Summary

Containernet's console tools provide flexible interfaces for network interaction:

- The **CLI** offers a simple, powerful command-line interface suitable for most tasks
- The **Console App** provides a graphical view of multiple nodes with built-in analysis tools
- **Direct terminal access** allows detailed interaction with individual nodes

These tools can be used individually or in combination depending on your workflow requirements and the complexity of your network environment.

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dockerhosts.py](examples/dockerhosts.py)
- [examples/linearbandwidth.py](examples/linearbandwidth.py)
- [examples/multitest.py](examples/multitest.py)
- [examples/scratchnet.py](examples/scratchnet.py)
- [examples/scratchnetuser.py](examples/scratchnetuser.py)
- [examples/sshd.py](examples/sshd.py)
- [examples/treeping64.py](examples/treeping64.py)

</details>



This page provides a collection of example scripts and network configurations that demonstrate the various features and capabilities of Containernet. These examples serve as practical references for users who want to learn how to use Containernet for network emulation, particularly with Docker container integration. For information about creating your own custom topologies beyond these examples, see [Core Architecture](#2).

## Overview of Example Scripts

Containernet includes several example scripts that showcase different aspects of the framework. These examples range from simple network configurations to more complex setups with advanced features.

| Example | Purpose | Key Features Demonstrated |
|---------|---------|---------------------------|
| dockerhosts.py | Create networks with Docker containers | Docker integration, resource limitations, dynamic topology changes |
| linearbandwidth.py | Test bandwidth on linear networks | Custom topology creation, performance testing |
| sshd.py | Start SSH daemons on hosts | Connecting to root namespace, running processes on hosts |
| treeping64.py | Test a 64-node tree network | Large-scale networks, connectivity testing |
| scratchnet.py | Build network from scratch | Low-level Mininet primitives |
| multitest.py | Run multiple tests on a network | Network testing capabilities |

Sources: [examples/dockerhosts.py:1-84](), [examples/linearbandwidth.py:1-128](), [examples/sshd.py:1-86](), [examples/treeping64.py:1-45](), [examples/scratchnet.py:1-71](), [examples/multitest.py:1-38]()

## Simple Network Examples

### Tree Network with Ping Test

The `treeping64.py` example creates a 64-node tree network and tests connectivity using ping. It demonstrates how to create networks with different switch implementations and run basic connectivity tests.

```mermaid
graph TD
    subgraph "Tree Network Topology"
        R["Root"] --- S1["Switch 1"]
        S1 --- S2["Switch 2"]
        S1 --- S3["Switch 3"]
        S2 --- H1["Host 1"]
        S2 --- H2["Host 2"]
        S3 --- H3["Host 3"]
        S3 --- H4["Host 4"]
    end
```

Key components in this example:
- Creation of a tree topology with `TreeNet(depth=2, fanout=8)`
- Testing different switch implementations (UserSwitch, OVSKernelSwitch)
- Running the `pingAll()` test to verify connectivity

Sources: [examples/treeping64.py:21-39]()

### Multiple Tests Example

The `multitest.py` example demonstrates how to create a network and run multiple tests on it, showing the flexibility of Containernet for network testing.

```mermaid
flowchart TD
    subgraph "Network Creation and Testing Flow"
        A["Initialize Mininet"] --> B["Create TreeTopo network"]
        B --> C["Start network"]
        C --> D["Run pingAll test"]
        D --> E["Run ifconfig test"]
        E --> F["Start CLI"]
        F --> G["Stop network"]
    end
```

This example shows:
- How to create a simple tree topology
- Running multiple tests sequentially (ping test, ifconfig test)
- Using the CLI to interact with the network

Sources: [examples/multitest.py:14-37]()

## Docker Container Examples

### Basic Docker Container Network

The `dockerhosts.py` example demonstrates how to create a network with Docker containers and traditional Mininet hosts, showcasing Containernet's core functionality.

```mermaid
graph TD
    subgraph "Docker Host Network"
        h1["h1"] --- s1["s1"]
        s1 --- d1["d1 (Docker)"]
        s1 --- s2["s2"]
        s2 --- h2["h2"]
        s2 --- d2["d2 (Docker)"]
        d2 --- s3["s3"]
        s3 --- d3["d3 (Docker)"]
        s1 -.- d4["d4 (Added dynamically)"]
        s1 --- d5["d5 (Docker with volumes)"]
    end
```

Key features demonstrated:
1. **Creating Docker containers**: Adding Docker containers with specific images
   ```python
   d1 = net.addDocker('d1', ip='10.0.0.251', dimage="ubuntu:trusty")
   ```

2. **Resource limitations**: Setting CPU constraints on Docker containers
   ```python
   d2 = net.addDocker('d2', ip='10.0.0.252', dimage="ubuntu:trusty", cpu_period=50000, cpu_quota=25000)
   ```

3. **Advanced Docker features**: Using volumes and exposed ports
   ```python
   d5 = net.addDocker('d5', dimage="ubuntu:trusty", volumes=["/:/mnt/vol1:rw"], ports=[9999], port_bindings={9999:9999}, publish_all_ports=True)
   ```

4. **Dynamic topology changes**: Adding containers and links at runtime
   ```python
   d4 = net.addDocker('d4', dimage="ubuntu:trusty")
   net.addLink(d4, s1, params1={"ip": "10.0.0.254/8"})
   ```

5. **Multiple interfaces**: Adding a second network interface to a Docker container
   ```python
   net.addLink(d2, s3, params1={"ip": "11.0.0.254/8"})
   ```

Sources: [examples/dockerhosts.py:15-69]()

## Advanced Network Examples

### Linear Bandwidth Test

The `linearbandwidth.py` example tests bandwidth on linear networks of varying sizes, using both kernel and user datapaths. It demonstrates how to create custom topologies and run performance tests.

```mermaid
graph LR
    subgraph "Linear Test Topology"
        h1["h1"] --- s1["s1"]
        s1 --- s2["s2"]
        s2 --- s3["s3"]
        s1 --- h2["h2"]
        s2 --- h3["h3"]
        s3 --- h4["h4"]
    end
```

The example creates a custom topology class `LinearTestTopo` that builds a string of N hosts and N-1 switches. It then:
1. Creates networks using different switch implementations
2. Applies TCP configurations
3. Tests connectivity with ping
4. Measures bandwidth using iperf between the first host and others

Sources: [examples/linearbandwidth.py:41-62](), [examples/linearbandwidth.py:65-120]()

### SSH Daemon Example

The `sshd.py` example shows how to create a network and start SSH daemons on each host, demonstrating how to run server processes and connect the host network to the root namespace.

```mermaid
flowchart TD
    subgraph "SSH Network Setup"
        A["Create TreeNet"] --> B["Connect to root namespace"]
        B --> C["Start network"]
        C --> D["Start sshd on all hosts"]
        D --> E["Wait for sshd to start"]
        E --> F["Display host IP addresses"]
        F --> G["Start CLI"]
    end
```

Key features:
1. Creating a convenience function for tree networks
2. Connecting the host network to the root namespace
3. Running server processes (sshd) on hosts
4. Configuring routes between the root namespace and host networks

Sources: [examples/sshd.py:29-75]()

### Building Networks from Scratch

The `scratchnet.py` and `scratchnetuser.py` examples demonstrate how to build networks from scratch using Mininet primitives, providing insights into the low-level components of network creation.

```mermaid
graph TD
    subgraph "Scratch Network"
        c0["c0 (Controller)"] --- s0["s0 (Switch)"]
        s0 --- h0["h0"]
        s0 --- h1["h1"]
    end
```

These examples show:
1. Creating nodes manually
2. Setting up links between nodes
3. Configuring IP addresses
4. Manually setting up OpenFlow switches and controllers
5. Running tests and cleaning up

The `scratchnetuser.py` variant shows how to use the user datapath and create an explicit control network.

Sources: [examples/scratchnet.py:20-63](), [examples/scratchnetuser.py:23-67]()

## Running the Examples

To run any of the example scripts, use the following command from the Containernet root directory:

```
sudo python examples/example_script.py
```

For example, to run the Docker hosts example:

```
sudo python examples/dockerhosts.py
```

Most examples will start a CLI session where you can interact with the network. Common commands include:

- `nodes`: List all nodes in the network
- `net`: Show links between nodes
- `h1 ping h2`: Ping from h1 to h2
- `h1 ifconfig`: Run ifconfig on h1
- `exit`: Exit the CLI and stop the network

Sources: [examples/dockerhosts.py:75-76](), [examples/multitest.py:34-35]()

## Example Workflow Patterns

The following diagram illustrates the common workflow pattern present in most Containernet examples:

```mermaid
flowchart TD
    A["Initialize network (Containernet)"] --> B["Add controller"]
    B --> C["Add hosts and switches"]
    C --> D["Add Docker containers"]
    D --> E["Create links between nodes"]
    E --> F["Start network"]
    F --> G["Run tests (ping, iperf)"]
    G --> H["Start CLI for interactive commands"]
    H --> I["Stop network"]
```

This pattern can be used as a template for creating your own custom networks with Containernet.

Sources: [examples/dockerhosts.py:16-79](), [examples/multitest.py:22-37]()

---

# Page: Simple Network Examples

# Simple Network Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linearbandwidth.py](examples/linearbandwidth.py)
- [examples/multiping.py](examples/multiping.py)
- [examples/multipoll.py](examples/multipoll.py)
- [examples/multitest.py](examples/multitest.py)
- [examples/scratchnet.py](examples/scratchnet.py)
- [examples/scratchnetuser.py](examples/scratchnetuser.py)
- [examples/simpleperf.py](examples/simpleperf.py)
- [examples/sshd.py](examples/sshd.py)
- [examples/treeping64.py](examples/treeping64.py)

</details>



This page provides practical examples of creating and using simple networks with Containernet. These examples demonstrate fundamental concepts including topology creation, network testing, parameter setting, and monitoring. For examples focused specifically on Docker container integration, see [Docker Container Examples](#7.2). For more complex network configurations, see [Advanced Network Examples](#7.3).

## Overview of Example Types

Containernet provides several example scripts that demonstrate different network topologies and features. These examples serve as a starting point for creating your own custom networks.

| Example Type | Purpose | Example Scripts |
|--------------|---------|-----------------|
| Basic Topologies | Create networks with standard topologies | treeping64.py, multitest.py |
| Performance Testing | Test network performance | linearbandwidth.py, simpleperf.py |
| From-Scratch Creation | Build networks using low-level primitives | scratchnet.py, scratchnetuser.py |
| Monitoring | Monitor network activity | multiping.py, multipoll.py |
| Service Hosting | Run network services | sshd.py |

Sources: [examples/treeping64.py](), [examples/multitest.py](), [examples/linearbandwidth.py](), [examples/simpleperf.py](), [examples/scratchnet.py](), [examples/scratchnetuser.py](), [examples/multiping.py](), [examples/multipoll.py](), [examples/sshd.py]()

## Standard Network Topologies

Containernet supports several standard network topologies out of the box. These topologies are implemented as classes that extend the base `Topo` class.

### Topology Class Hierarchy

```mermaid
graph TD
    Topo["Topo (Base Class)"]
    SingleSwitchTopo["SingleSwitchTopo"]
    LinearTopo["LinearTopo"]
    TreeTopo["TreeTopo"]
    LinearTestTopo["LinearTestTopo"]

    Topo --> SingleSwitchTopo
    Topo --> LinearTopo
    Topo --> TreeTopo
    Topo --> LinearTestTopo

    SingleSwitchTopo -- "Used in" --> simpleperf["simpleperf.py"]
    LinearTestTopo -- "Used in" --> linearbandwidth["linearbandwidth.py"]
    TreeTopo -- "Used in" --> treeping64["treeping64.py"]
    TreeTopo -- "Used in" --> multitest["multitest.py"]
```

Sources: [examples/simpleperf.py:25-40](), [examples/linearbandwidth.py:41-62](), [examples/treeping64.py:1-44](), [examples/multitest.py:22-27]()

### Single Switch Topology

The `SingleSwitchTopo` creates a network with one switch connected to multiple hosts. This is the simplest useful topology and is ideal for basic testing.

```mermaid
graph TD
    s1["s1 (Switch)"]
    h1["h1 (Host)"]
    h2["h2 (Host)"]
    h3["h3 (Host)"]
    h4["h4 (Host)"]

    s1 --- h1
    s1 --- h2
    s1 --- h3
    s1 --- h4
```

Example from simpleperf.py:

```
topo = SingleSwitchTopo(n=4, lossy=lossy)
net = Mininet(topo=topo, host=CPULimitedHost, link=TCLink, autoStaticArp=True)
```

Sources: [examples/simpleperf.py:25-40](), [examples/simpleperf.py:43-49]()

### Tree Topology

The `TreeTopo` creates a tree network with a specified depth and fanout. This is useful for simulating hierarchical networks.

```mermaid
graph TD
    r["Root Switch"]
    s1["Switch Layer 1-1"]
    s2["Switch Layer 1-2"]
    h1["Host 1"]
    h2["Host 2"]
    h3["Host 3"]
    h4["Host 4"]

    r --- s1
    r --- s2
    s1 --- h1
    s1 --- h2
    s2 --- h3
    s2 --- h4
```

Example from multitest.py:

```
network = Mininet(TreeTopo(depth=2, fanout=2), switch=OVSKernelSwitch, waitConnected=True)
```

Sources: [examples/multitest.py:26-27](), [examples/treeping64.py:21-44]()

### Linear Topology

The `LinearTestTopo` in linearbandwidth.py creates a network with hosts and switches in a chain, useful for testing performance across multiple hops.

```mermaid
graph LR
    h1["h1"] --- s1["s1"]
    s1 --- s2["s2"]
    s2 --- s3["s3"]
    s1 --- h2["h2"]
    s2 --- h3["h3"]
    s3 --- h4["h4"]
```

Example from linearbandwidth.py:

```
topo = LinearTestTopo(hostCount)
net = Mininet(topo=topo, switch=Switch, controller=Controller, link=link, waitConnected=True)
```

Sources: [examples/linearbandwidth.py:41-62](), [examples/linearbandwidth.py:80-93]()

## Creating Networks: High-level vs. Low-level API

Containernet offers both high-level and low-level APIs for creating networks. The high-level API is more concise and easier to use, while the low-level API provides more flexibility and control.

### Network Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant Topo as "Topology"
    participant Mininet as "Mininet"
    participant Nodes as "Nodes (Hosts/Switches)"
    participant Links as "Links"

    User->>Topo: Create topology
    Topo->>Topo: Define nodes and links
    User->>Mininet: Create network with topology
    Mininet->>Nodes: Create nodes
    Mininet->>Links: Create links
    User->>Mininet: Start network
    User->>Mininet: Run tests
    User->>Mininet: Stop network
```

Sources: [examples/multitest.py:22-37](), [examples/simpleperf.py:43-55]()

### High-level API Example

The high-level API uses the `Topo` class to define the network topology and the `Mininet` class to create and manage the network.

Example from multitest.py:

```
network = Mininet(TreeTopo(depth=2, fanout=2), switch=OVSKernelSwitch, waitConnected=True)
network.start()
network.pingAll()
network.stop()
```

Sources: [examples/multitest.py:26-37]()

### Low-level API Example

The low-level API creates networks from scratch using Mininet primitives directly.

Example from scratchnet.py:

```
controller = Node('c0', inNamespace=False)
switch = Node('s0', inNamespace=False)
h0 = Node('h0')
h1 = Node('h1')
Link(h0, switch)
Link(h1, switch)
```

Sources: [examples/scratchnet.py:23-31](), [examples/scratchnetuser.py:23-38]()

## Setting Network Parameters

Containernet allows you to set various network parameters such as bandwidth, delay, packet loss, and CPU limitations.

### Link Parameters

Using the `TCLink` class, you can set parameters such as bandwidth, delay, and packet loss.

Example from simpleperf.py:

```
self.addLink(host, switch, bw=10, delay='5ms', loss=10, use_htb=True)
```

This creates a link with 10 Mbps bandwidth, 5ms delay, and 10% packet loss.

Sources: [examples/simpleperf.py:33-40]()

### CPU Limitations

Using the `CPULimitedHost` class, you can limit the CPU usage of hosts.

Example from simpleperf.py:

```
host = self.addHost('h%s' % (h + 1), cpu=.5 / n)
```

This limits the host to 50%/n of the system CPU.

Sources: [examples/simpleperf.py:31-32]()

## Running Tests and Monitoring

Containernet provides several ways to test and monitor your network.

### Basic Tests

The simplest tests are `pingAll()` and `iperf()`, which test connectivity and bandwidth respectively.

```
net.pingAll()  # Test connectivity between all hosts
net.iperf((h1, h4))  # Test bandwidth between h1 and h4
```

Sources: [examples/multitest.py:31](), [examples/simpleperf.py:54](), [examples/linearbandwidth.py:106]()

### Monitoring Multiple Hosts

The multiping.py example demonstrates how to monitor multiple hosts using ping.

```mermaid
graph TD
    subgraph "Monitoring System"
        startpings["startpings()"]
        multiping["multiping()"]
        poller["poll()"]
    end

    subgraph "Network"
        h1["Host 1"]
        h2["Host 2"]
        h3["Host 3"]
        h4["Host 4"]
    end

    multiping --> startpings
    startpings --> h1
    startpings --> h2
    startpings --> h3
    startpings --> h4
    h1 --> poller
    h2 --> poller
    h3 --> poller
    h4 --> poller
```

The `multiping()` function creates a network, starts pings on each host, and monitors the output.

Sources: [examples/multiping.py:20-84]()

## Running Services on the Network

The sshd.py example demonstrates how to run services (in this case, SSH servers) on hosts in the network.

Example from sshd.py:

```
for host in network.hosts:
    host.cmd(cmd + ' ' + opts + '&')
```

This starts an SSH daemon on each host in the network, allowing you to SSH into the hosts.

Sources: [examples/sshd.py:51-75]()

## Creating Custom Topologies

You can create custom topologies by extending the `Topo` class and implementing the `build()` method.

Example from linearbandwidth.py:

```python
class LinearTestTopo(Topo):
    "Topology for a string of N hosts and N-1 switches."
    
    def build(self, N, **params):
        # Create switches and hosts
        hosts = [self.addHost('h%s' % h) for h in irange(1, N)]
        switches = [self.addSwitch('s%s' % s) for s in irange(1, N - 1)]
        
        # Wire up switches
        last = None
        for switch in switches:
            if last:
                self.addLink(last, switch)
            last = switch
        
        # Wire up hosts
        self.addLink(hosts[0], switches[0])
        for host, switch in zip(hosts[1:], switches):
            self.addLink(host, switch)
```

Sources: [examples/linearbandwidth.py:41-62]()

## Summary

These simple network examples demonstrate the fundamental concepts of creating and using networks in Containernet. They provide a starting point for creating your own custom networks with specific topologies and requirements.

- Use the high-level API for simple networks with standard topologies
- Use the low-level API for more control over network creation
- Set network parameters to simulate real-world conditions
- Run tests to verify connectivity and performance
- Create custom topologies for specific requirements

For examples focusing specifically on Docker container integration, refer to [Docker Container Examples](#7.2).

---

# Page: Docker Container Examples

# Docker Container Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dockerhosts.py](examples/dockerhosts.py)

</details>



## Purpose and Scope

This page provides practical examples of integrating Docker containers into Containernet networks. It covers basic container creation, configuration options, resource limitations, and dynamic network modifications. For general information about Docker integration architecture, see [Docker Integration](#2.2). For more advanced network configurations with Docker containers, see [Advanced Network Examples](#7.3).

## Basic Docker Container Example

The following example demonstrates how to create a simple network with Docker containers as hosts. This is the fundamental pattern for all Containernet applications.

```mermaid
graph TD
    subgraph "Network Topology"
        c0["c0 (Controller)"]
        s1["s1 (Switch)"]
        s2["s2 (OVSSwitch)"]
        s3["s3 (Switch)"]
        h1["h1 (Host)"]
        h2["h2 (Host)"]
        d1["d1 (Docker Container)"]
        d2["d2 (Docker Container)"]
        d3["d3 (Docker Container)"]
        d4["d4 (Docker Container)"]
        d5["d5 (Docker Container)"]
        
        c0 --- s1
        c0 --- s2
        c0 --- s3
        
        h1 --- s1
        h2 --- s2
        
        s1 --- s2
        
        d1 --- s1
        d2 --- s2
        d2 --- s3
        d3 --- s3
        d4 --- s1
        d5 --- s1
    end
```

### Creating the Network

To create a Containernet network with Docker containers:

1. Initialize a Containernet instance with a controller
2. Add standard hosts (if needed)
3. Add Docker containers with the `addDocker()` method
4. Add switches to connect the network
5. Create links between nodes
6. Start the network

Here's how to initialize a basic Containernet:

[examples/dockerhosts.py:15-24]()

Sources: examples/dockerhosts.py

### Adding Docker Containers

There are multiple ways to add Docker containers to a Containernet network:

1. Using the `addDocker()` method (most common approach)
2. Using the `addHost()` method with `cls=Docker` parameter

```mermaid
flowchart LR
    subgraph "Docker Container Creation Methods"
        A["net.addDocker()"] --> C["Docker Container"]
        B["net.addHost(cls=Docker)"] --> C
    end
```

Examples of both approaches:

[examples/dockerhosts.py:29-35]()

Sources: examples/dockerhosts.py

## Docker Container Configuration

### Basic Configuration Options

When adding Docker containers, you can specify several parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `name` | Container name | `'d1'` |
| `ip` | IP address | `'10.0.0.251'` |
| `dimage` | Docker image to use | `'ubuntu:trusty'` |
| `cls` | Node class (when using `addHost()`) | `Docker` |
| `volumes` | Mount host volumes to container | `["/:/mnt/vol1:rw"]` |
| `ports` | Container ports to expose | `[9999]` |
| `port_bindings` | Map container ports to host ports | `{9999:9999}` |
| `publish_all_ports` | Publish all ports to host | `True` |

Sources: examples/dockerhosts.py

### Resource Limitations

Containernet supports setting resource limitations for Docker containers:

| Resource | Parameter | Description | Example |
|----------|-----------|-------------|---------|
| CPU | `cpu_period` | CPU CFS period | `50000` |
| CPU | `cpu_quota` | CPU CFS quota | `25000` |
| CPU | `cpu_shares` | CPU shares (relative weight) | `20` |
| Memory | `mem_limit` | Memory limit | `'512m'` |
| CPU cores | `cpuset_cpus` | Limit to specific CPUs | `"0,1"` |

Example of setting CPU limits:

[examples/dockerhosts.py:31-33]()

The example above limits `d2` using period/quota approach (setting to 50% CPU) and `d3` using cpu_shares approach (setting relative weight).

Sources: examples/dockerhosts.py

### Volumes and Port Mappings

Docker volumes and port mappings enable integration with the host system:

[examples/dockerhosts.py:35]()

This example:
- Mounts the host's root directory (`/`) to `/mnt/vol1` in the container with read-write permissions
- Exposes container port 9999
- Maps container port 9999 to host port 9999
- Publishes all ports to the host

Sources: examples/dockerhosts.py

## Working with Docker Containers

### Network Connectivity

Containernet provides standard connectivity between Docker containers and other nodes (hosts, switches) in the network:

[examples/dockerhosts.py:42-51]()

The example creates links between:
- Regular hosts and switches
- Docker containers and switches
- Multiple switches to form a larger network

Sources: examples/dockerhosts.py

### Multiple Interfaces on Containers

Docker containers can have multiple network interfaces connected to different switches:

```mermaid
graph LR
    subgraph "Multiple Interfaces"
        d2["d2 (Docker Container)"]
        s2["s2 (Switch)"]
        s3["s3 (Switch)"]
        
        d2 -- "eth0: 10.0.0.252" --- s2
        d2 -- "eth1: 11.0.0.254" --- s3
    end
```

To add a second interface with a specific IP:

[examples/dockerhosts.py:50]()

This adds a second interface to container `d2` with IP address `11.0.0.254/8` connected to switch `s3`.

Sources: examples/dockerhosts.py

### Testing Connectivity

Containernet provides extended ping functionality to test network connectivity:

[examples/dockerhosts.py:56-60]()

The example demonstrates:
- Standard ping between containers
- Extended ping with manually specified destination IP
- Ping across different subnets

Sources: examples/dockerhosts.py

## Dynamic Network Modifications

A key feature of Containernet is the ability to modify the network dynamically during runtime.

### Adding Containers Dynamically

You can add Docker containers to a running network:

[examples/dockerhosts.py:62-65]()

When adding a container dynamically:
1. Create the container with `addDocker()`
2. Add a link to connect it to the network
3. Specify the IP address manually using the `params1` parameter

### Alternative Methods for IP Configuration

There are additional methods to configure the IP address of a container:

[examples/dockerhosts.py:66-68]()

The commented lines show alternative ways to set the IP address:
- Using `defaultIntf().ifconfig()`
- Using `setIP()`

Sources: examples/dockerhosts.py

### Testing Dynamic Changes

After making dynamic changes, you can test connectivity to verify the changes:

[examples/dockerhosts.py:73]()

Note that after making dynamic changes, you might need to add a short delay before testing connectivity to ensure all network changes have propagated.

Sources: examples/dockerhosts.py

## Complete Example Workflow

The complete workflow for creating and manipulating a Docker-based network in Containernet includes:

1. Creating the network with standard hosts and Docker containers
2. Adding switches and links
3. Starting the network
4. Testing connectivity
5. Making dynamic changes (adding containers, links)
6. Running the CLI for interactive control
7. Stopping the network

This workflow is demonstrated in the complete example:

[examples/dockerhosts.py:16-79]()

Sources: examples/dockerhosts.py

## Docker Container Classes and Methods

```mermaid
classDiagram
    class Host {
        +IP
        +MAC
        +defaultIntf()
        +setIP()
    }
    class Docker {
        +dimage
        +volumes
        +ports
        +cpu_period
        +cpu_quota
        +cpu_shares
        +mem_limit
        +defaultIntf()
        +setIP()
    }
    class Containernet {
        +addHost()
        +addDocker()
        +addSwitch()
        +addLink()
        +start()
        +stop()
        +ping()
    }
    Host <|-- Docker
    Containernet --> Docker : creates
```

This diagram shows the relationship between the `Docker` class and other Containernet components. The `Docker` class extends the `Host` class, inheriting basic host functionality while adding Docker-specific capabilities.

Sources: examples/dockerhosts.py

---

# Page: Advanced Network Examples

# Advanced Network Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/controllers2.py](examples/controllers2.py)
- [examples/controlnet.py](examples/controlnet.py)
- [examples/cpu.py](examples/cpu.py)
- [examples/linuxrouter.py](examples/linuxrouter.py)
- [examples/mobility.py](examples/mobility.py)
- [examples/multilink.py](examples/multilink.py)
- [examples/natnet.py](examples/natnet.py)
- [examples/numberedports.py](examples/numberedports.py)
- [examples/popen.py](examples/popen.py)
- [examples/popenpoll.py](examples/popenpoll.py)
- [examples/ray_distributed_learning/Dockerfile](examples/ray_distributed_learning/Dockerfile)
- [examples/ray_distributed_learning/Dockerfile.gpu](examples/ray_distributed_learning/Dockerfile.gpu)
- [examples/ray_distributed_learning/README.md](examples/ray_distributed_learning/README.md)
- [examples/ray_distributed_learning/ray_training.py](examples/ray_distributed_learning/ray_training.py)
- [examples/ray_distributed_learning/setup-mig.sh](examples/ray_distributed_learning/setup-mig.sh)

</details>



## Purpose and Scope

This page documents complex network configurations and advanced features in Containernet that go beyond basic examples. It demonstrates how to create sophisticated network setups including multi-network environments, specialized routing configurations, distributed computing systems, resource management, and dynamic network changes. For basic container examples, see [Docker Container Examples](#7.2), and for simple network topologies, see [Simple Network Examples](#7.1).

## Multi-Network Configurations

### Control Networks

Containernet allows you to create separate control and data networks, where controllers on one network can manage the switches on another. This is useful for simulating out-of-band control planes or creating management networks that are isolated from data traffic.

```mermaid
graph TD
    subgraph "Control Network"
        cc0["Control Network Controller"]
        c0["Data Controller c0"]
        c1["Data Controller c1"]
        c2["Data Controller c2"]
        c3["Data Controller c3"]
        cs0["Control Switch cs0"]
        
        cc0 -->|"controls"| cs0
        c0 --- cs0
        c1 --- cs0
        c2 --- cs0
        c3 --- cs0
        root["Root Namespace"] --- cs0
    end

    subgraph "Data Network"
        s0["s0"]
        s1["s1"]
        s2["s2"]
        s3["s3"]
        h0["h0"]
        h1["h1"]
        h2["h2"]
        h3["h3"]
        
        h0 --- s0
        h1 --- s1
        h2 --- s2
        h3 --- s3
        
        s0 --- s1
        s1 --- s2
        s2 --- s3
    end
    
    c0 -.->|"controls"| s0
    c1 -.->|"controls"| s1
    c2 -.->|"controls"| s2
    c3 -.->|"controls"| s3
```

The example in `controlnet.py` creates two separate Mininet networks:
1. A **control network** with controllers that manage the data network
2. A **data network** with hosts and switches

The key features demonstrated include:
- Multiple network instantiation
- Custom controller classes
- Network facade to manage both networks through a single CLI

The `MininetFacade` class provides a unified interface for interacting with both networks:

```python
mn = MininetFacade(net, cnet=cnet)
CLI(mn)
```

Sources: [examples/controlnet.py:1-161]()

### Distributed Computing Networks

Containernet is particularly useful for emulating distributed computing environments. The Ray distributed learning example shows how to create a network of Docker containers for distributed machine learning workloads.

```mermaid
graph TD
    subgraph "Containernet Environment"
        s1["Switch s1"]
        nat["NAT Gateway"]
        head["Ray Head Node<br>10.0.0.100"]
        worker1["Worker 1<br>10.0.0.101"]
        worker2["Worker 2<br>10.0.0.102"]
        worker3["Worker 3<br>10.0.0.103"]
        
        nat --- s1
        
        head --- s1
        worker1 --- s1
        worker2 --- s1
        worker3 --- s1
        
        Internet["External Network/Internet"] --- nat
    end
    
    head -.->|"Ray cluster<br>communication"| worker1
    head -.->|"Ray cluster<br>communication"| worker2
    head -.->|"Ray cluster<br>communication"| worker3
```

Key features demonstrated:
- Creating containers with specific resource allocations (CPU, GPU)
- Network isolation with NAT for external connectivity
- Volume mounting for data and results sharing
- Controlling link characteristics (delay) between containers

The implementation provides a flexible testbed for distributed computing with:
- Configurable number of nodes
- Customizable link delay to simulate network conditions
- GPU passthrough for hardware acceleration
- Shared filesystem access

Sources: [examples/ray_distributed_learning/ray_training.py:1-209](), [examples/ray_distributed_learning/README.md:1-146]()

## Advanced Routing and Network Services

### Linux Router Implementation

The Linux router example demonstrates how to convert a standard Mininet node into a router by enabling IP forwarding. This allows traffic to be routed between different subnets within the emulated network.

```mermaid
graph TD
    subgraph "Network Topology"
        r0["Linux Router r0"]
        
        subgraph "Subnet 192.168.1.0/24"
            s1["Switch s1"]
            h1["Host h1<br>192.168.1.100"]
            r0s1["r0-eth1<br>192.168.1.1"]
        end
        
        subgraph "Subnet 172.16.0.0/12"
            s2["Switch s2"]
            h2["Host h2<br>172.16.0.100"]
            r0s2["r0-eth2<br>172.16.0.1"]
        end
        
        subgraph "Subnet 10.0.0.0/8"
            s3["Switch s3"]
            h3["Host h3<br>10.0.0.100"]
            r0s3["r0-eth3<br>10.0.0.1"]
        end
        
        h1 --- s1
        h2 --- s2
        h3 --- s3
        
        s1 --- r0s1
        s2 --- r0s2
        s3 --- r0s3
        
        r0s1 --- r0
        r0s2 --- r0
        r0s3 --- r0
    end
```

Key implementation features:
- Custom `LinuxRouter` node class that enables IP forwarding
- Explicit subnet configuration
- Default route configuration for hosts
- Multiple network interfaces on a single node

The router implementation is straightforward:

```python
class LinuxRouter(Node):
    "A Node with IP forwarding enabled."

    def config(self, **params):
        super(LinuxRouter, self).config(**params)
        # Enable forwarding on the router
        self.cmd('sysctl net.ipv4.ip_forward=1')

    def terminate(self):
        self.cmd('sysctl net.ipv4.ip_forward=0')
        super(LinuxRouter, self).terminate()
```

Sources: [examples/linuxrouter.py:1-95]()

### Network Address Translation (NAT)

The NAT example demonstrates how to create network segments with Network Address Translation, allowing hosts in private subnets to communicate with external networks.

```mermaid
graph TD
    subgraph "Internet"
        h0["Internet Host h0"]
        s0["Switch s0"]
    end
    
    subgraph "Subnet 192.168.1.0/24"
        nat1["NAT1"]
        s1["Switch s1"]
        h1["Host h1<br>192.168.1.100"]
        
        nat1 --- s1
        s1 --- h1
    end
    
    subgraph "Subnet 192.168.2.0/24"
        nat2["NAT2"]
        s2["Switch s2"]
        h2["Host h2<br>192.168.2.100"]
        
        nat2 --- s2
        s2 --- h2
    end
    
    s0 --- h0
    s0 --- nat1
    s0 --- nat2
```

Key features demonstrated:
- Multiple private subnets
- NAT interfaces for both internet and local connectivity
- Default route configuration through NAT
- Isolated network segments with shared internet access

The implementation uses Mininet's `NAT` node from the `nodelib` module:

```python
# add NAT to topology
nat = self.addNode('nat%d' % i, cls=NAT, subnet=localSubnet,
                   inetIntf=inetIntf, localIntf=localIntf)
```

Sources: [examples/natnet.py:1-69]()

## Resource Management

### CPU Limiting

Containernet allows precise control over CPU resources allocated to hosts, which is crucial for realistic network emulation. The CPU limiting example shows how different CPU allocations affect network performance.

```mermaid
graph TD
    subgraph "CPU-Limited Network"
        s0["Switch"]
        h1["Host 1<br>CPU Limited"]
        h2["Host 2<br>CPU Limited"]
        
        h1 --- s0
        s0 --- h2
    end
    
    subgraph "Performance Impact"
        CPU["CPU Allocation"] --> Bandwidth["Bandwidth"]
    end
```

The example measures how bandwidth changes across different CPU limitations using two schedulers:
- Real-time scheduler (`rt`)
- Completely Fair Scheduler (`cfs`)

Implementation highlights:
- Custom host creation with specific CPU limits: `host = custom(CPULimitedHost, sched=sched, period_us=period_us, cpu=.5*cpu)`
- Performance measurement using iperf
- Comparative analysis between different CPU allocations

Sources: [examples/cpu.py:1-108]()

## Dynamic Network Changes

### Host Mobility

The mobility example demonstrates how to move hosts between switches at runtime, simulating mobile nodes in a network.

```mermaid
sequenceDiagram
    participant h1 as "Host h1"
    participant s1 as "Switch s1"
    participant s2 as "Switch s2"
    participant s3 as "Switch s3"
    
    Note over h1,s1: Initial connection
    h1->>s1: Connected to port
    
    Note over h1,s2: Move to s2
    h1->>s1: Disconnect
    h1->>s2: Connect to new port
    
    Note over h1,s3: Move to s3
    h1->>s2: Disconnect
    h1->>s3: Connect to new port
    
    Note over h1,s1: Move back to s1
    h1->>s3: Disconnect
    h1->>s1: Connect to new port
```

Key components:
- `MobilitySwitch` class extending `OVSSwitch` with methods for detaching and reattaching interfaces
- `moveHost` function to handle the transition between switches
- Flow table clearing to ensure proper forwarding after moves

Implementation features:
- Interface rename functionality to maintain naming conventions
- Validation of OpenFlow port numbers
- Dynamic topology modifications at runtime

Sources: [examples/mobility.py:1-139]()

## Specialized Network Configurations

### Multi-Controller Networks

Creating networks with multiple controllers allows for more complex control plane arrangements and testing of controller failover scenarios.

```mermaid
graph TD
    subgraph "Multi-Controller Network"
        c1["Controller c1<br>Port 6633"]
        c2["Controller c2<br>Port 6634"]
        
        s1["Switch s1"]
        s2["Switch s2"]
        
        h3["Host h3"]
        h4["Host h4"]
        h5["Host h5"]
        h6["Host h6"]
        
        c1 -->|"OpenFlow"| s1
        c2 -->|"OpenFlow"| s2
        
        s1 --- s2
        
        h3 --- s1
        h4 --- s1
        h5 --- s2
        h6 --- s2
    end
```

Key implementation aspects:
- Multiple controllers with different ports
- Explicit switch-to-controller assignments
- Inter-switch links for controller domain communication

The mid-level API is used for creation and connection:

```python
c1 = net.addController('c1', port=6633)
c2 = net.addController('c2', port=6634)
# ...
s1.start([c1])
s2.start([c2])
```

Sources: [examples/controllers2.py:1-65]()

### Multiple Links Between Nodes

Creating multiple links between the same nodes can be useful for increased bandwidth, link redundancy, or to simulate diverse paths with different characteristics.

```mermaid
graph TD
    subgraph "Multiple Link Network"
        s1["Switch s1"]
        h1["Host h1"]
        h2["Host h2"]
        
        h1 ---|"Link 1"| s1
        h1 ---|"Link 2"| s1
        h2 ---|"Link 1"| s1
        h2 ---|"Link 2"| s1
    end
```

Implementation features:
- Simple topology class that adds multiple links
- Demonstrates how multiple interfaces are created and managed
- Shows how link redundancy works in Mininet

The key code is straightforward:

```python
for _ in range(n):
    self.addLink(s1, h1)
    self.addLink(s1, h2)
```

Sources: [examples/multilink.py:1-37]()

### Numbered Ports

This example demonstrates how to specify explicit port numbers for switch interfaces, which is useful for complex topologies where port numbers need to match a specific design.

```mermaid
graph TD
    subgraph "Numbered Ports Network"
        s1["Switch s1"]
        h1["Host h1<br>Port 1"]
        h2["Host h2<br>Port 2"]
        h3["Host h3<br>Port 3"]
        h4["Host h4<br>Port 4"]
        h5["Host h5<br>Port 9"]
        
        h1 --- s1
        h2 --- s1
        h3 --- s1
        h4 --- s1
        h5 --- s1
    end
```

Key features:
- Custom port number assignment: `net.addLink(h5, s1, port1=1, port2=9)`
- Port validation to ensure OpenFlow ports match Mininet's expectations
- Demonstrates the relationship between interface names and port numbers

Sources: [examples/numberedports.py:1-82]()

## Monitoring Networks

### popen and pmonitor Usage

These examples demonstrate how to monitor multiple hosts concurrently using the `popen()` and `pmonitor()` utilities, which is useful for collecting and analyzing traffic information from multiple sources.

```mermaid
sequenceDiagram
    participant User
    participant Net as "Mininet Network"
    participant Hosts as "Multiple Hosts"
    participant pmonitor as "pmonitor()"
    
    User->>Net: Create network
    Net->>Hosts: Start ping on each host
    Hosts->>Net: Return popen objects
    Net->>pmonitor: Monitor all processes
    loop For duration
        pmonitor->>Hosts: Poll for output
        Hosts->>pmonitor: Return stdout data
        pmonitor->>User: Display host output
    end
    User->>Net: Stop network
```

Implementation highlights:
- Running commands on multiple hosts concurrently
- Collecting and displaying output in real-time
- Time-based or event-based monitoring termination

The core monitoring happens with:

```python
for h, line in pmonitor(popens, timeoutms=500):
    if h:
        info('<%s>: %s' % (h.name, line))
```

Sources: [examples/popen.py:1-39](), [examples/popenpoll.py:1-39]()

## Summary

The advanced network examples in Containernet demonstrate the flexibility and power of the platform for creating complex network scenarios. These examples move beyond basic topologies to enable:

- Multi-network environments with specialized control planes
- Advanced routing and network services including NAT and Linux routing
- Precise resource management for realistic performance modeling
- Dynamic network changes simulating mobility
- Specialized topologies with multiple controllers and links
- Comprehensive network monitoring

These capabilities make Containernet suitable for testing complex network applications, distributed systems, and advanced network configurations in a controlled environment.

---

# Page: Testing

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

# Page: Development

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

# Page: Code Structure

# Code Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [examples/limit.py](examples/limit.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/log.py](mininet/log.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)
- [pyproject.toml](pyproject.toml)
- [util/docker/entrypoint.sh](util/docker/entrypoint.sh)
- [util/openflow-patches/strlcpy.patch](util/openflow-patches/strlcpy.patch)

</details>



This document provides a comprehensive overview of Containernet's codebase organization, focusing on key modules, class hierarchies, and component relationships. It's designed to help developers understand the structure of the code to facilitate contributions or extensions to the system.

This page covers the core components of Containernet, which extends Mininet to add Docker container support for network emulation. For information about extending Containernet with new functionality, see [Extending Containernet](#9.2).

## System Overview

Containernet is structured around an object-oriented design with clear class hierarchies and separation of concerns. The system extends Mininet's capabilities to support Docker containers as hosts within emulated networks.

```mermaid
flowchart TD
    subgraph "Core Systems"
        NodeSystem["Node System"]
        DockerIntegration["Docker Integration"]
        NetworkMgmt["Network Management"]
        LinkSystem["Link System"]
        TopoSystem["Topology System"]
        CLI["Command Line Interface"]
    end
    
    NodeSystem -->|"foundation for"| DockerIntegration
    NodeSystem -->|"used in"| NetworkMgmt
    LinkSystem -->|"connects"| NodeSystem
    TopoSystem -->|"defines"| NetworkMgmt
    CLI -->|"interacts with"| NetworkMgmt
    DockerIntegration -->|"extends"| NetworkMgmt
```

The key components are:
- **Node System**: Abstractions for network nodes (hosts, switches, controllers)
- **Docker Integration**: Extensions that enable Docker containers as hosts
- **Network Management**: Creation and configuration of networks
- **Link System**: Management of connections between nodes
- **Topology System**: Definition of network structures
- **CLI**: Command-line interface for network interaction

Sources: `mininet/node.py`, `mininet/net.py`, `mininet/link.py`, `mininet/topo.py`, `mininet/cli.py`

## Core Module Organization

```mermaid
flowchart TD
    subgraph "Core Modules"
        node_py["node.py"]
        net_py["net.py"]
        link_py["link.py"]
        topo_py["topo.py"]
        cli_py["cli.py"]
        util_py["util.py"]
        log_py["log.py"]
    end
    
    node_py -->|"used by"| net_py
    link_py -->|"used by"| net_py
    topo_py -->|"used by"| net_py
    util_py -->|"used by"| node_py
    util_py -->|"used by"| link_py
    util_py -->|"used by"| net_py
    log_py -->|"used by"| node_py
    log_py -->|"used by"| net_py
    log_py -->|"used by"| cli_py
    cli_py -->|"uses"| net_py
```

The codebase is organized into several Python modules, each with a specific responsibility:

| Module | Description |
|--------|-------------|
| `node.py` | Defines node abstractions (Node, Host, Docker, Switch, Controller) |
| `net.py` | Implements the Mininet/Containernet network class for network management |
| `link.py` | Provides abstractions for network interfaces and links |
| `topo.py` | Defines network topology abstractions |
| `cli.py` | Implements the command-line interface |
| `util.py` | Contains utility functions used throughout the codebase |
| `log.py` | Provides logging functionality |

Sources: `mininet/node.py`, `mininet/net.py`, `mininet/link.py`, `mininet/topo.py`, `mininet/cli.py`, `mininet/util.py`, `mininet/log.py`

## Class Hierarchies

### Node System

```mermaid
flowchart TD
    Node -->|"extends"| Host
    Host -->|"extends"| Docker
    Node -->|"extends"| Switch
    Node -->|"extends"| Controller
```

The Node system provides abstractions for network elements:

- `Node`: Base class for all network nodes, providing shell-based interaction, interface management, and configuration [mininet/node.py:79-707]()
- `Host`: Simple extension of Node representing a virtual host [mininet/node.py:709-711]()
- `Docker`: Extends Host to support Docker containers with resource limitations and Docker-specific features [mininet/node.py:714-1265]()
- `Switch`: Network switch implementation (derived from Node)
- `Controller`: OpenFlow controller (derived from Node)

Sources: `mininet/node.py`

### Network and Link System

```mermaid
flowchart TD
    Intf -->|"extends"| TCIntf
    
    subgraph "Network and Link Classes"
        Mininet["Mininet"]
        Link["Link"]
        Intf["Intf"]
        TCIntf["TCIntf"]
    end
```

The Network and Link system manages network creation and connectivity:

- `Mininet`: Core class representing the entire network, managing nodes and links [mininet/net.py:125-726]()
- `Intf`: Base interface class with configuration capabilities [mininet/link.py:37-241]()
- `TCIntf`: Extends Intf with traffic control features (bandwidth, delay, loss) [mininet/link.py:243-416]()
- `Link`: Connects nodes via interfaces, creating virtual Ethernet pairs [mininet/link.py:419-559]()

Sources: `mininet/net.py`, `mininet/link.py`

### Topology System

```mermaid
flowchart TD
    Topo -->|"extends"| SingleSwitchTopo
    Topo -->|"extends"| LinearTopo
```

The Topology system defines network structures:

- `Topo`: Base topology class with methods to build network topologies [mininet/topo.py:102-289]()
- Various derived classes for specific topologies (e.g., SingleSwitchTopo, LinearTopo) [mininet/topo.py:295-356]()

Sources: `mininet/topo.py`

## Core Classes in Detail

### Node Class

The `Node` class is the foundation of Containernet's node system:

```mermaid
flowchart TD
    subgraph "Node Class"
        shell["Shell Process"]
        namespace["Network Namespace"]
        intfs["Interfaces Dict"]
        ports["Ports Dict"]
    end
    
    subgraph "Key Methods"
        cmd["cmd()"]
        sendCmd["sendCmd()"]
        waitOutput["waitOutput()"]
        config["config()"]
        addIntf["addIntf()"]
    end
    
    shell -->|"runs in"| namespace
    intfs -->|"managed by"| addIntf
    cmd -->|"executes in"| shell
    sendCmd -->|"sends to"| shell
    waitOutput -->|"reads from"| shell
```

Key functionality includes:
- Running a shell in a network namespace
- Managing interfaces and their configuration
- Executing commands within the node's namespace
- Handling routing and network configuration

Important methods:
- `cmd()`: Run a command and wait for output [mininet/node.py:402-418]()
- `sendCmd()`: Send a command without waiting [mininet/node.py:311-350]()
- `waitOutput()`: Wait for a command to complete [mininet/node.py:388-400]()
- `config()`: Configure the node (IP, MAC, etc.) [mininet/node.py:638-655]()
- `addIntf()`: Add an interface to the node [mininet/node.py:477-492]()

Sources: `mininet/node.py`

### Docker Class

The `Docker` class extends `Host` to support Docker containers:

```mermaid
flowchart TD
    subgraph "Docker Class Components"
        container["Docker Container"]
        resources["Resource Settings"]
        network["Network Configuration"]
        volumes["Volume Mounts"]
    end
    
    subgraph "Docker Integration"
        dockerAPI["Docker API Client"]
        namespaces["Linux Namespaces"]
        cgroups["Control Groups"]
    end
    
    container -->|"controlled by"| dockerAPI
    resources -->|"implemented via"| cgroups
    network -->|"integrated with"| namespaces
    volumes -->|"mounted into"| container
```

Key functionality:
- Creates and manages Docker containers [mininet/node.py:721-893]()
- Sets resource limitations (CPU, memory) [mininet/node.py:730-749](), [mininet/node.py:780-786]()
- Integrates container networking with Mininet's virtual network
- Supports additional Docker features (volumes, devices, environment variables)

Important methods:
- `updateResources()`: Update container resource limitations
- `start()`: Start the container and execute commands [mininet/node.py:906-927]()
- `build()`: Build Docker images [mininet/node.py:901-904]()

Sources: `mininet/node.py`

### Mininet Network Class

The `Mininet` class manages the entire network:

```mermaid
flowchart TD
    subgraph "Mininet Components"
        hosts["hosts[]"]
        switches["switches[]"]
        controllers["controllers[]"]
        links["links[]"]
        nameToNode["nameToNode{}"]
    end
    
    subgraph "Key Methods"
        build["build()"]
        start["start()"]
        stop["stop()"]
        addHost["addHost()"]
        addSwitch["addSwitch()"]
        addLink["addLink()"]
    end
    
    build -->|"creates"| hosts
    build -->|"creates"| switches
    build -->|"creates"| links
    addHost -->|"adds to"| hosts
    addHost -->|"adds to"| nameToNode
    addSwitch -->|"adds to"| switches
    addSwitch -->|"adds to"| nameToNode
    addLink -->|"adds to"| links
    start -->|"starts"| controllers
    start -->|"starts"| switches
    stop -->|"stops"| hosts
    stop -->|"stops"| switches
    stop -->|"stops"| links
```

Key functionality:
- Creates and manages nodes (hosts, switches, controllers)
- Manages links between nodes
- Starts and stops the network
- Provides network testing functions (ping, iperf)

Important methods:
- `build()`: Create the network from a topology [mininet/net.py:587-599]()
- `start()`: Start the network [mininet/net.py:625-653]()
- `stop()`: Stop the network [mininet/net.py:655-691]()
- `addHost()`, `addSwitch()`, `addController()`, `addLink()`: Add elements to the network [mininet/net.py:234-257](), [mininet/net.py:298-316](), [mininet/net.py:320-338](), [mininet/net.py:424-459]()

Sources: `mininet/net.py`

### Link and Interface System

The Link system manages connections between nodes:

```mermaid
flowchart LR
    subgraph "Link System"
        Link["Link Class"]
        Intf["Intf Class"]
        TCIntf["TCIntf Class"]
    end
    
    subgraph "Linux Components"
        veth["veth Pairs"]
        tc["Traffic Control"]
        qdisc["Queueing Discipline"]
    end
    
    Link -->|"creates"| veth
    Link -->|"creates"| Intf
    Intf -->|"configures"| veth
    TCIntf -->|"uses"| tc
    TCIntf -->|"configures"| qdisc
```

Key classes:
- `Intf`: Base interface class with configuration capabilities [mininet/link.py:37-241]()
- `TCIntf`: Interface with traffic control support [mininet/link.py:243-416]()
- `Link`: Creates veth pairs to connect nodes [mininet/link.py:419-559]()

Important methods:
- `Intf.config()`: Configure an interface [mininet/link.py:196-212]()
- `TCIntf.config()`: Configure traffic control settings [mininet/link.py:332-416]()
- `Link.__init__()`: Create a link between nodes [mininet/link.py:425-487]()

Sources: `mininet/link.py`

### Command Line Interface

The CLI provides an interactive interface to the network:

```mermaid
flowchart TD
    subgraph "CLI Components"
        prompt["Command Prompt"]
        builtinCmds["Built-in Commands"]
        nodeCmds["Node Commands"]
    end
    
    subgraph "Key Methods"
        do_nodes["do_nodes()"]
        do_net["do_net()"]
        do_pingall["do_pingall()"]
        default["default()"]
    end
    
    prompt -->|"processes"| builtinCmds
    prompt -->|"forwards to"| nodeCmds
    do_nodes -->|"lists"| builtinCmds
    do_net -->|"lists"| builtinCmds
    do_pingall -->|"executes"| builtinCmds
    default -->|"handles"| nodeCmds
```

Key functionality:
- Allows executing commands on nodes
- Provides built-in commands for network management
- Supports running tests on the network

Important methods:
- `do_nodes()`: List all nodes [mininet/cli.py:162-165]()
- `do_net()`: List network connections [mininet/cli.py:171-173]()
- `do_pingall()`: Test connectivity between all hosts [mininet/cli.py:212-214]()
- `default()`: Handle commands for nodes [mininet/cli.py:419-445]()

Sources: `mininet/cli.py`

## Network Creation Flow

The process of creating and using a network in Containernet follows this general flow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Topo as "Topology"
    participant Mininet as "Mininet"
    participant Node as "Nodes"
    participant Link as "Links"
    
    User->>Topo: Create topology
    User->>Mininet: Create network with topology
    Mininet->>Mininet: build()
    Mininet->>Topo: Get hosts, switches, links
    loop For each host
        Mininet->>Mininet: addHost()
    end
    loop For each switch
        Mininet->>Mininet: addSwitch()
    end
    loop For each link
        Mininet->>Mininet: addLink()
        Mininet->>Link: Create link
        Link->>Node: Add interfaces
    end
    User->>Mininet: start()
    Mininet->>Node: Start nodes
    User->>Mininet: Interact (CLI or programmatic)
    User->>Mininet: stop()
    Mininet->>Node: Stop nodes
    Mininet->>Link: Remove links
```

The key steps in network creation are:
1. Define topology (either programmatically or using a pre-defined topology class)
2. Create Mininet instance using the topology
3. Build the network (create nodes and links)
4. Start the network (start controllers and switches)
5. Interact with the network
6. Stop the network when done

Sources: `mininet/net.py`, `mininet/topo.py`

## File Structure

The core functionality of Containernet is organized into the following files:

| File | Purpose |
|------|---------|
| `mininet/node.py` | Node abstractions and Docker integration |
| `mininet/net.py` | Network management |
| `mininet/link.py` | Interface and link abstractions |
| `mininet/topo.py` | Topology definitions |
| `mininet/cli.py` | Command-line interface |
| `mininet/util.py` | Utility functions |
| `mininet/log.py` | Logging functionality |

Additional directories and files include:
- `examples/`: Example scripts demonstrating Containernet functionality
- `util/`: Utility scripts for installation and deployment
- `Dockerfile`: Container definition for running Containernet in a container
- `pyproject.toml`: Python package configuration

Sources: Repository structure

## Docker Integration

```mermaid
flowchart TD
    subgraph "Containernet Components"
        DockerClass["Docker class"]
        HostClass["Host class"]
        NetworkClass["Mininet class"]
    end
    
    subgraph "Docker System"
        DockerAPI["Docker API"]
        DockerEngine["Docker Engine"]
        Containers["Docker Containers"]
    end
    
    DockerClass -->|"extends"| HostClass
    DockerClass -->|"uses"| DockerAPI
    DockerAPI -->|"controls"| DockerEngine
    DockerEngine -->|"manages"| Containers
    NetworkClass -->|"incorporates"| DockerClass
```

Containernet integrates with Docker through the `Docker` class, which:

1. Uses the Docker API to create and manage containers [mininet/node.py:808-809]()
2. Sets up network namespaces for the containers
3. Manages resource limitations using the container's cgroup settings
4. Connects container interfaces to the Mininet network

The Docker integration allows:
- Using existing Docker images in Containernet networks
- Building images on demand
- Setting resource limits (CPU, memory)
- Mounting volumes and sharing devices
- Running custom commands in containers

Sources: `mininet/node.py`, `Dockerfile`

## Configuration and Customization

### Resource Limitations

Containernet provides robust resource limitation capabilities:

For Docker containers:
- CPU limits: `cpu_quota`, `cpu_period`, `cpu_shares` [mininet/node.py:726-736](), [mininet/node.py:780-786]()
- Memory limits: `mem_limit`, `memswap_limit` [mininet/node.py:835-836]()

For links (using TCIntf):
- Bandwidth: `bw` parameter [mininet/link.py:252-301]()
- Delay: `delay` parameter [mininet/link.py:304-322]()
- Packet loss: `loss` parameter [mininet/link.py:304-322]()

Example of setting resource limits:
```python
# Create a Docker container with CPU and memory limits
d1 = net.addHost('d1', cls=Docker, dimage='ubuntu:latest', 
                 cpu_period=100000, cpu_quota=20000, mem_limit='256m')

# Create a bandwidth-limited link
net.addLink(d1, s1, cls=TCLink, bw=10, delay='10ms', loss=1)
```

Sources: `mininet/node.py`, `mininet/link.py`, `examples/limit.py`

### Docker-specific Customization

The `Docker` class provides numerous parameters to customize container behavior:

| Parameter | Description |
|-----------|-------------|
| `dimage` | Docker image to use [mininet/node.py:743]() |
| `dcmd` | Command to run in the container [mininet/node.py:745]() |
| `volumes` | Mount volumes into the container [mininet/node.py:758]() |
| `environment` | Set environment variables [mininet/node.py:793]() |
| `ports` | Expose ports [mininet/node.py:878]() |
| `device_requests` | Request specific devices (e.g., GPUs) |

Sources: `mininet/node.py`

## Version Management

Containernet manages versions in multiple places:

- Mininet version is defined in `mininet/net.py:118` as `VERSION`
- Containernet version is defined in `mininet/net.py:119` as `CONTAINERNET_VERSION`
- Package version for PyPI is dynamically derived from `CONTAINERNET_VERSION` in `pyproject.toml:42`

This versioning system allows for maintaining both Mininet compatibility and Containernet-specific version tracking.

Sources: `mininet/net.py`, `pyproject.toml`

## Conclusion

Containernet's code structure follows a clean, object-oriented design that effectively extends Mininet with Docker container support. Key insights about the codebase:

1. The architecture builds on Mininet's foundation with a clear separation of concerns and well-defined class hierarchies
2. Docker integration is implemented by extending the Host class, maintaining compatibility with existing Mininet features
3. Resource limitation features provide fine-grained control over network emulation characteristics
4. The system is designed to be extensible, allowing for custom node types, topologies, and link types

Understanding this structure is essential for effective contributions and extensions to the codebase.

---

# Page: Extending Containernet

# Extending Containernet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/limit.py](examples/limit.py)
- [examples/ray_distributed_learning/code/train.py](examples/ray_distributed_learning/code/train.py)
- [examples/ray_distributed_learning/code/training_scripts/algorithms/__init__.py](examples/ray_distributed_learning/code/training_scripts/algorithms/__init__.py)
- [examples/ray_distributed_learning/code/training_scripts/algorithms/base_algorithm.py](examples/ray_distributed_learning/code/training_scripts/algorithms/base_algorithm.py)
- [examples/ray_distributed_learning/code/training_scripts/algorithms/parameter_server.py](examples/ray_distributed_learning/code/training_scripts/algorithms/parameter_server.py)
- [examples/ray_distributed_learning/code/training_scripts/data/__init__.py](examples/ray_distributed_learning/code/training_scripts/data/__init__.py)
- [examples/ray_distributed_learning/code/training_scripts/data/data.py](examples/ray_distributed_learning/code/training_scripts/data/data.py)
- [examples/ray_distributed_learning/code/training_scripts/models/__init__.py](examples/ray_distributed_learning/code/training_scripts/models/__init__.py)
- [examples/ray_distributed_learning/code/training_scripts/models/convnet.py](examples/ray_distributed_learning/code/training_scripts/models/convnet.py)
- [examples/ray_distributed_learning/code/training_scripts/utils/__init__.py](examples/ray_distributed_learning/code/training_scripts/utils/__init__.py)
- [examples/ray_distributed_learning/code/training_scripts/utils/argparser.py](examples/ray_distributed_learning/code/training_scripts/utils/argparser.py)
- [examples/ray_distributed_learning/code/training_scripts/utils/utils.py](examples/ray_distributed_learning/code/training_scripts/utils/utils.py)
- [mininet/cli.py](mininet/cli.py)
- [mininet/link.py](mininet/link.py)
- [mininet/net.py](mininet/net.py)
- [mininet/node.py](mininet/node.py)
- [mininet/topo.py](mininet/topo.py)
- [mininet/util.py](mininet/util.py)

</details>



This page explains how to extend Containernet by creating custom components that build upon its existing architecture. It covers the mechanisms for creating custom node types, links, topologies, and interfaces, with practical examples and best practices. For information about using existing Containernet features, see [Basic Usage](#4) and [Advanced Features](#5).

## Extension Architecture

Containernet is designed with extensibility in mind, following object-oriented principles that make it easy to create custom components through inheritance. The system follows a modular design where key components like nodes, links, and topologies can be subclassed to create specialized versions.

```mermaid
classDiagram
    class Node {
        +name
        +inNamespace
        +__init__(name, inNamespace)
        +startShell()
        +cmd(cmdStr)
        +popen(cmdStr)
        +addIntf(intf)
        +config(mac, ip, defaultRoute)
    }
    
    class Host {
        +__init__(name, **params)
    }
    
    class Docker {
        +dimage
        +dcmd
        +resources
        +__init__(name, dimage, dcmd)
        +updateCpuLimit(cpu_quota, cpu_period)
        +updateMemoryLimit(mem_limit)
    }
    
    class Switch {
        +__init__(name, **params)
        +start(controllers)
        +stop()
    }
    
    class Link {
        +intf1
        +intf2
        +__init__(node1, node2)
        +config()
    }
    
    class TCLink {
        +__init__(node1, node2, bw, delay, loss)
    }
    
    class Intf {
        +name
        +node
        +__init__(name, node)
        +config(mac, ip)
        +setIP(ip)
    }
    
    class TCIntf {
        +config(bw, delay, loss)
        +bwCmds(bw)
    }
    
    class Topo {
        +build()
        +addNode(name)
        +addHost(name)
        +addSwitch(name)
        +addLink(node1, node2)
    }
    
    class CLI {
        +run()
        +do_nodes()
        +do_net()
    }
    
    Node <|-- Host
    Host <|-- Docker
    Node <|-- Switch
    
    Intf <|-- TCIntf
    Link <|-- TCLink
    
    Host <.. CustomHost : "extend"
    Switch <.. CustomSwitch : "extend"
    Link <.. CustomLink : "extend"
    Topo <.. CustomTopo : "extend"
    CLI <.. CustomCLI : "extend"
```

Sources: [mininet/node.py:79-707](). [mininet/node.py:714-1053](). [mininet/link.py:37-240](). [mininet/link.py:243-417](). [mininet/link.py:419-503](). [mininet/topo.py:102-290]().

## Extension Process

The typical process for extending Containernet involves:

```mermaid
sequenceDiagram
    participant Developer
    participant CustomClass
    participant Mininet
    participant Network
    
    Developer->>CustomClass: 1. Create custom class by subclassing
    Developer->>Mininet: 2. Initialize Mininet with custom class
    Note over Developer,Mininet: net = Mininet(host=CustomHost, link=CustomLink, ...)
    Mininet->>Network: 3. Build network with custom components
    Mininet->>Network: 4. Start network
    Developer->>Network: 5. Run experiments using custom functionality
```

Sources: [mininet/net.py:126-194]().

## Extending Node Types

Nodes are the most common extension point in Containernet. The `Node` class is the base class for all network elements, with `Host`, `Switch`, and `Controller` as its main subclasses.

### Creating a Custom Host Type

To create a custom host, extend the `Host` class (or the `Docker` class if you need Docker-specific functionality):

```python
from mininet.node import Host

class CustomHost(Host):
    """Custom host with additional capabilities"""
    
    def __init__(self, name, **params):
        # Pass parameters to parent class
        super(CustomHost, self).__init__(name, **params)
        # Add custom initialization
        
    def config(self, **params):
        # Configure standard parameters
        r = super(CustomHost, self).config(**params)
        # Add custom configuration
        return r
```

The `Docker` class itself is an excellent example of how to extend a host type in Containernet. It extends `Host` to support running Docker containers as network hosts.

### Example: Resource-Monitored Host

Here's an example of a custom host that monitors resource usage:

```python
from mininet.node import Host
import time

class MonitoredHost(Host):
    """Host that monitors its resource usage"""
    
    def __init__(self, name, **params):
        super(MonitoredHost, self).__init__(name, **params)
        self.stats = {'cpu': [], 'memory': []}
        
    def startMonitoring(self, interval=1):
        """Start collecting resource stats"""
        self.stopMonitoring = False
        
        def monitor():
            while not self.stopMonitoring:
                # Collect CPU and memory stats
                cpu = self.cmd("top -bn1 | grep 'Cpu(s)' | sed 's/.*, *\\([0-9.]*\\)%* id.*/\\1/' | awk '{print 100 - $1}'")
                mem = self.cmd("free -m | grep Mem | awk '{print $3/$2 * 100.0}'")
                
                self.stats['cpu'].append(float(cpu))
                self.stats['memory'].append(float(mem))
                time.sleep(interval)
        
        from threading import Thread
        self.monitorThread = Thread(target=monitor)
        self.monitorThread.daemon = True
        self.monitorThread.start()
        
    def stopMonitoring(self):
        """Stop collecting resource stats"""
        self.stopMonitoring = True
        
    def getStats(self):
        """Return collected stats"""
        return self.stats
```

This custom host can be used in a network to monitor resource usage during experiments.

Sources: [mininet/node.py:79-193](). [mininet/node.py:709-711](). [mininet/node.py:714-897]().

## Extending Links

The `Link` class represents connections between nodes. Extending it allows you to create specialized link behavior, such as customized bandwidth or latency characteristics.

### Creating a Custom Link Type

To create a custom link, extend the `Link` class:

```python
from mininet.link import Link

class CustomLink(Link):
    """Custom link with specialized behavior"""
    
    def __init__(self, node1, node2, **params):
        super(CustomLink, self).__init__(node1, node2, **params)
        # Custom initialization
        
    def config(self, **params):
        """Configure the link interfaces"""
        result = super(CustomLink, self).config(**params)
        # Add custom configuration
        return result
```

### Example: Auto-Reconnecting Link

Here's an example of a custom link that attempts to automatically reconnect if it fails:

```python
from mininet.link import Link
import time
from threading import Thread

class ReconnectingLink(Link):
    """Link that attempts to reconnect if it goes down"""
    
    def __init__(self, node1, node2, **params):
        super(ReconnectingLink, self).__init__(node1, node2, **params)
        self.monitor_interval = params.get('monitor_interval', 5)
        self.start_monitoring()
        
    def start_monitoring(self):
        """Start monitoring link status"""
        self.keep_monitoring = True
        
        def monitor_link():
            while self.keep_monitoring:
                # Check if link is up
                if not self.intf1.isUp() or not self.intf2.isUp():
                    print(f"Link between {self.intf1.node.name} and {self.intf2.node.name} is down. Reconnecting...")
                    # Attempt to bring interfaces up
                    self.intf1.isUp(setUp=True)
                    self.intf2.isUp(setUp=True)
                time.sleep(self.monitor_interval)
        
        self.monitor_thread = Thread(target=monitor_link)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
    
    def stop(self):
        """Stop the link and monitoring"""
        self.keep_monitoring = False
        super(ReconnectingLink, self).stop()
```

When using this link, it will automatically attempt to reconnect if it detects that the link has gone down.

Sources: [mininet/link.py:419-503](). [mininet/link.py:243-302]().

## Creating Custom Topologies

The `Topo` class provides the base for creating network topologies. Extending it allows you to define reusable network layouts.

### Creating a Custom Topology

To create a custom topology, extend the `Topo` class:

```python
from mininet.topo import Topo

class CustomTopo(Topo):
    """Custom network topology"""
    
    def build(self, **params):
        """Create the network topology"""
        # Access parameters
        host_count = params.get('host_count', 2)
        switch_count = params.get('switch_count', 1)
        
        # Add switches
        switches = []
        for s in range(switch_count):
            switch = self.addSwitch(f's{s+1}')
            switches.append(switch)
            
        # Add hosts and connect them
        for h in range(host_count):
            host = self.addHost(f'h{h+1}')
            # Connect to a switch (round-robin)
            switch_index = h % switch_count
            self.addLink(host, switches[switch_index])
```

### Example: Redundant Network Topology

Here's an example of a custom topology with built-in redundancy:

```python
from mininet.topo import Topo

class RedundantTopo(Topo):
    """Topology with redundant paths between hosts"""
    
    def build(self, host_count=4, **params):
        """Build a topology with redundant paths"""
        # Create two separate switches for redundancy
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        
        # Connect the switches to each other
        self.addLink(s1, s2)
        
        # Create hosts and connect each to both switches
        for i in range(host_count):
            host = self.addHost(f'h{i+1}')
            self.addLink(host, s1)
            self.addLink(host, s2)
```

This topology creates redundant paths between hosts, providing fault tolerance if one of the switches fails.

Sources: [mininet/topo.py:102-150](). [mininet/topo.py:164-186](). [mininet/topo.py:295-356]().

## Extending Interfaces

The `Intf` class represents network interfaces attached to nodes. Extending it allows you to create interfaces with specialized behavior.

### Creating a Custom Interface Type

To create a custom interface, extend the `Intf` class or `TCIntf` class:

```python
from mininet.link import Intf

class CustomIntf(Intf):
    """Custom interface with specialized behavior"""
    
    def __init__(self, name, node=None, **params):
        super(CustomIntf, self).__init__(name, node, **params)
        # Custom initialization
        
    def config(self, **params):
        """Configure the interface"""
        result = super(CustomIntf, self).config(**params)
        # Add custom configuration
        return result
```

### Example: Logging Interface

Here's an example of a custom interface that logs all configuration changes:

```python
from mininet.link import Intf
import time

class LoggingIntf(Intf):
    """Interface that logs all configuration changes"""
    
    def __init__(self, name, node=None, **params):
        self.log_file = params.pop('log_file', f'/tmp/{name}_log.txt')
        super(LoggingIntf, self).__init__(name, node, **params)
        self.log(f"Interface {name} created on node {node.name if node else 'None'}")
        
    def log(self, message):
        """Log a message with timestamp"""
        with open(self.log_file, 'a') as f:
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"[{timestamp}] {message}\n")
            
    def config(self, **params):
        """Configure the interface and log changes"""
        self.log(f"Configuring interface with parameters: {params}")
        result = super(LoggingIntf, self).config(**params)
        return result
        
    def setIP(self, ip, prefixLen=None, **kwargs):
        """Set IP address and log the change"""
        self.log(f"Setting IP address to {ip}/{prefixLen if prefixLen else ''}")
        return super(LoggingIntf, self).setIP(ip, prefixLen, **kwargs)
        
    def setMAC(self, mac):
        """Set MAC address and log the change"""
        self.log(f"Setting MAC address to {mac}")
        return super(LoggingIntf, self).setMAC(mac)
```

This interface can be useful for debugging network configuration issues.

Sources: [mininet/link.py:37-240](). [mininet/link.py:243-417]().

## Extending the CLI

The `CLI` class provides the command-line interface for interacting with Containernet. Extending it allows you to add custom commands.

### Creating a Custom CLI

To create a custom CLI with additional commands, extend the `CLI` class:

```python
from mininet.cli import CLI

class CustomCLI(CLI):
    """CLI with additional commands"""
    
    def do_hello(self, line):
        """Say hello to a node
           Usage: hello [node]"""
        args = line.split()
        if len(args) != 1:
            print("Usage: hello [node]")
            return
        node_name = args[0]
        if node_name not in self.mn:
            print(f"Error: node {node_name} does not exist")
            return
        node = self.mn[node_name]
        print(f"Hello {node_name}!")
        
    def do_custom_stats(self, line):
        """Show custom statistics
           Usage: custom_stats"""
        print("Network Statistics:")
        for host in self.mn.hosts:
            print(f"Host {host.name}: {host.cmd('ifconfig')}")
```

### Using a Custom CLI

To use a custom CLI with Containernet, provide it when running a network:

```python
from mininet.net import Mininet
from mininet.topo import SingleSwitchTopo

# Create a network
net = Mininet(topo=SingleSwitchTopo(k=2))
net.start()

# Use custom CLI instead of default
CustomCLI(net)

net.stop()
```

Sources: [mininet/cli.py:45-62](). [mininet/cli.py:156-161](). [mininet/cli.py:419-445]().

## Practical Example: Extending Containernet for Distributed Learning

Let's look at a practical example from the repository showing how Containernet can be extended to support distributed machine learning with Ray. This demonstrates how custom node types and topologies can be used for advanced use cases.

```mermaid
graph TD
    subgraph "Containernet Extension for Distributed Learning"
        Mininet[Mininet Network]
        CustomTopo[Custom Topology]
        ParameterServer[Parameter Server Node]
        WorkerNode[Worker Node]
        Monitoring[Network Monitoring]
        Experiment[Experiment Runner]
    end
    
    subgraph "Ray Components"
        RayCluster[Ray Cluster]
        PSSync["ParameterServerSync Algorithm"]
        PSAsync["ParameterServerASync Algorithm"]
        Models["ML Models (ConvNet, LeNet)"]
    end
    
    CustomTopo --> Mininet
    ParameterServer --> Mininet
    WorkerNode --> Mininet
    
    Mininet <--> RayCluster
    RayCluster --> PSSync
    RayCluster --> PSAsync
    PSSync --> Models
    PSAsync --> Models
    
    Experiment --> Monitoring
    Experiment --> RayCluster
```

This example shows how you can extend Containernet to create a distributed learning environment, where:

1. Custom node types represent parameter servers and worker nodes
2. A custom topology connects these nodes with specific network characteristics
3. Ray is used to coordinate distributed learning algorithms
4. Network monitoring tracks performance during experiments

The implementation demonstrates how powerful extensions can be built on top of Containernet's base system.

Sources: [examples/ray_distributed_learning/code/train.py:1-36](). [examples/ray_distributed_learning/code/training_scripts/algorithms/parameter_server.py:14-72](). [examples/ray_distributed_learning/code/training_scripts/algorithms/parameter_server.py:127-172]().

## Best Practices for Extending Containernet

When creating extensions for Containernet, follow these best practices:

### 1. Inheritance Structure

- Always extend the appropriate base class (`Node`, `Host`, `Link`, etc.)
- Call the parent class constructor and methods using `super()`
- Maintain the same method signatures and return values when overriding methods

### 2. Parameter Handling

- Use **kwargs to capture unknown parameters
- Pass unprocessed parameters to the parent class
- Document custom parameters

```python
def __init__(self, name, custom_param=None, **params):
    # Handle custom parameters
    self.custom_param = custom_param
    # Pass other parameters to parent
    super(CustomClass, self).__init__(name, **params)
```

### 3. Resource Management

- Properly clean up resources in `stop()` or `terminate()` methods
- Use context managers for resource allocation when appropriate
- Avoid leaving background processes running

### 4. Documentation

- Document the purpose of your extension class
- Document parameters and their expected values
- Provide usage examples

### 5. Testing

- Test your extensions with various network configurations
- Verify that they work with other Containernet components
- Check for resource leaks after network shutdown

Table: Common Extension Methods to Override

| Class | Method | Purpose | When to Override |
|-------|--------|---------|------------------|
| Node/Host | `__init__` | Initialize node | Add custom parameters or properties |
| Node/Host | `config` | Configure network settings | Customize IP, MAC, routes |
| Node/Host | `terminate` | Clean up when stopping | Clean up custom resources |
| Link | `__init__` | Initialize link | Add custom link properties |
| Link | `makeIntfPair` | Create interfaces | Customize interface creation |
| Link | `stop` | Clean up when stopping | Clean up custom link resources |
| Topo | `build` | Create network topology | Define custom topology |
| CLI | `do_*` | Add CLI commands | Add custom CLI commands |

Sources: [mininet/node.py:85-130](). [mininet/node.py:595-668](). [mininet/link.py:424-467](). [mininet/topo.py:120-122](). [mininet/cli.py:155-161]().

## Conclusion

Extending Containernet provides a powerful way to customize network emulation for specific use cases. By creating custom node types, links, topologies, and interfaces, you can build sophisticated network scenarios while leveraging Containernet's core functionality.

The extension mechanisms follow object-oriented principles, making it straightforward to extend existing classes while maintaining compatibility with the rest of the system. From simple customizations like adding CLI commands to complex extensions like creating specialized hosts with advanced capabilities, Containernet's modular design supports a wide range of modifications.

Remember to follow the best practices outlined in this guide to ensure your extensions work seamlessly with the rest of the Containernet ecosystem.

Sources: [mininet/node.py:79-193](). [mininet/link.py:37-110](). [mininet/topo.py:102-130](). [mininet/cli.py:45-62]().