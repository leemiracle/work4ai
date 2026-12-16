<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 7 Examples · fetched 2026-11-22 -->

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

