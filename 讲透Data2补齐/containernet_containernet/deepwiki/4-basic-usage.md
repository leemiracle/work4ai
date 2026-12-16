<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 4 Basic Usage · fetched 2026-11-22 -->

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

