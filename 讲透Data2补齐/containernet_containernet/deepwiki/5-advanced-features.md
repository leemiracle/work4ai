<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 5 Advanced Features · fetched 2026-11-22 -->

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

