<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 1 Overview · fetched 2026-11-22 -->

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

