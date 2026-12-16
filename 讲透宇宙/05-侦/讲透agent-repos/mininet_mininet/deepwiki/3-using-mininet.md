<!-- source: DeepWiki mcp.deepwiki.com · repo mininet/mininet · page 3 Using Mininet · fetched 2026-11-19 -->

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

