<!-- source: DeepWiki mcp.deepwiki.com · repo mininet/mininet · page 4 Advanced Features · fetched 2026-11-19 -->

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

