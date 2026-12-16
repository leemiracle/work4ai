<!-- source: DeepWiki mcp.deepwiki.com · repo mininet/mininet · page 2 Network Components · fetched 2026-11-19 -->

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

