<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 6 GUI Tools · fetched 2026-11-22 -->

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

