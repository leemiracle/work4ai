<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 4 Network and Platform Modeling · fetched 2026-11-22 -->

# Network and Platform Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/clusters-multicpu/s4u-clusters-multicpu.cpp](examples/cpp/clusters-multicpu/s4u-clusters-multicpu.cpp)
- [examples/cpp/clusters-multicpu/s4u-clusters-multicpu.tesh](examples/cpp/clusters-multicpu/s4u-clusters-multicpu.tesh)
- [include/simgrid/disk.h](include/simgrid/disk.h)
- [include/simgrid/kernel/routing/ClusterZone.hpp](include/simgrid/kernel/routing/ClusterZone.hpp)
- [include/simgrid/kernel/routing/DijkstraZone.hpp](include/simgrid/kernel/routing/DijkstraZone.hpp)
- [include/simgrid/kernel/routing/DragonflyZone.hpp](include/simgrid/kernel/routing/DragonflyZone.hpp)
- [include/simgrid/kernel/routing/EmptyZone.hpp](include/simgrid/kernel/routing/EmptyZone.hpp)
- [include/simgrid/kernel/routing/FatTreeZone.hpp](include/simgrid/kernel/routing/FatTreeZone.hpp)
- [include/simgrid/kernel/routing/FloydZone.hpp](include/simgrid/kernel/routing/FloydZone.hpp)
- [include/simgrid/kernel/routing/FullZone.hpp](include/simgrid/kernel/routing/FullZone.hpp)
- [include/simgrid/kernel/routing/NetPoint.hpp](include/simgrid/kernel/routing/NetPoint.hpp)
- [include/simgrid/kernel/routing/NetZoneImpl.hpp](include/simgrid/kernel/routing/NetZoneImpl.hpp)
- [include/simgrid/kernel/routing/RoutedZone.hpp](include/simgrid/kernel/routing/RoutedZone.hpp)
- [include/simgrid/kernel/routing/TorusZone.hpp](include/simgrid/kernel/routing/TorusZone.hpp)
- [include/simgrid/kernel/routing/VivaldiZone.hpp](include/simgrid/kernel/routing/VivaldiZone.hpp)
- [include/simgrid/kernel/routing/WifiZone.hpp](include/simgrid/kernel/routing/WifiZone.hpp)
- [include/simgrid/s4u/Disk.hpp](include/simgrid/s4u/Disk.hpp)
- [include/simgrid/s4u/Host.hpp](include/simgrid/s4u/Host.hpp)
- [include/simgrid/s4u/Link.hpp](include/simgrid/s4u/Link.hpp)
- [include/simgrid/s4u/NetZone.hpp](include/simgrid/s4u/NetZone.hpp)
- [src/kernel/resource/DiskImpl.cpp](src/kernel/resource/DiskImpl.cpp)
- [src/kernel/resource/DiskImpl.hpp](src/kernel/resource/DiskImpl.hpp)
- [src/kernel/routing/ClusterZone.cpp](src/kernel/routing/ClusterZone.cpp)
- [src/kernel/routing/DijkstraZone.cpp](src/kernel/routing/DijkstraZone.cpp)
- [src/kernel/routing/DragonflyZone.cpp](src/kernel/routing/DragonflyZone.cpp)
- [src/kernel/routing/EmptyZone.cpp](src/kernel/routing/EmptyZone.cpp)
- [src/kernel/routing/FatTreeZone.cpp](src/kernel/routing/FatTreeZone.cpp)
- [src/kernel/routing/FloydZone.cpp](src/kernel/routing/FloydZone.cpp)
- [src/kernel/routing/FullZone.cpp](src/kernel/routing/FullZone.cpp)
- [src/kernel/routing/NetPoint.cpp](src/kernel/routing/NetPoint.cpp)
- [src/kernel/routing/NetZoneImpl.cpp](src/kernel/routing/NetZoneImpl.cpp)
- [src/kernel/routing/RoutedZone.cpp](src/kernel/routing/RoutedZone.cpp)
- [src/kernel/routing/TorusZone.cpp](src/kernel/routing/TorusZone.cpp)
- [src/kernel/routing/VivaldiZone.cpp](src/kernel/routing/VivaldiZone.cpp)
- [src/kernel/routing/WifiZone.cpp](src/kernel/routing/WifiZone.cpp)
- [src/kernel/xml/sg_platf.cpp](src/kernel/xml/sg_platf.cpp)
- [src/s4u/s4u_Disk.cpp](src/s4u/s4u_Disk.cpp)
- [src/s4u/s4u_Host.cpp](src/s4u/s4u_Host.cpp)
- [src/s4u/s4u_Link.cpp](src/s4u/s4u_Link.cpp)
- [src/s4u/s4u_Netzone.cpp](src/s4u/s4u_Netzone.cpp)

</details>



This page documents how SimGrid models networks and platforms, which forms the foundation for distributed systems simulations. It explains the key components for defining simulation topologies, including hosts, links, network zones, and routing mechanisms. For detailed information about using these constructs in simulations, see the [Actor System](#3) page. For implementation details of the MPI simulation components that build upon this network modeling, see [MPI Simulation (SMPI)](#5).

## Core Components

The SimGrid platform model is built around three fundamental abstractions:

1. **Hosts**: Computing resources with performance characteristics
2. **Links**: Network connections with bandwidth and latency properties 
3. **NetZones**: Containers that organize hosts and links into specific topologies

These components are composed hierarchically to represent complex platforms with various network topologies.

```mermaid
classDiagram
    class Host {
        +get_name()
        +get_speed()
        +get_pstate()
        +route_to(Host* dest)
        +execute(flops)
    }
    
    class Link {
        +get_name()
        +get_bandwidth()
        +get_latency()
        +set_sharing_policy()
        +is_on()
    }
    
    class NetZone {
        +get_name()
        +get_all_hosts()
        +get_all_links()
        +add_route()
        +add_host()
        +add_link()
        +add_router()
    }
    
    class NetPoint {
        +get_name()
        +is_host()
        +is_router()
        +is_netzone()
        +get_englobing_zone()
    }
    
    NetZone --> Host : contains
    NetZone --> Link : contains
    NetZone --> NetZone : contains
    Host --> NetPoint : has
    NetZone --> NetPoint : has
```

Sources: [include/simgrid/s4u/Host.hpp:22-300](), [include/simgrid/s4u/Link.hpp:29-204](), [include/simgrid/s4u/NetZone.hpp:98-146](), [include/simgrid/kernel/routing/NetPoint.hpp]()

## Host Definition and Organization

Hosts are computing entities in the simulated platform. Each host has resources like CPUs, disks, and network interfaces.

### Host Properties

```mermaid
classDiagram
    class Host {
        -pimpl_cpu_: kernel::resource::CpuImpl*
        -pimpl_netpoint_: kernel::routing::NetPoint*
        +get_name(): string
        +get_speed(): double
        +get_core_count(): int
        +get_pstate(): unsigned long
        +set_pstate(pstate_index)
        +route_to(dest): vector~Link*~
        +turn_on()/turn_off()
        +is_on(): bool
    }
    
    class NetPoint {
        -name: string
        -type: NetPointType
        -englobing_zone: NetZoneImpl*
        +is_host(): bool
        +is_router(): bool 
        +is_netzone(): bool
    }
    
    class NetZone {
        +get_hosts(): vector~Host*~
        +add_host(name, speed)
    }
    
    Host --> NetPoint : has
    NetZone --> Host : contains
```

Hosts have the following key properties:
- Computing power (in flops) controlled via power states (pstates)
- Core count for multi-core modeling
- On/off state (can be dynamically toggled)
- Direct access to routing information to other hosts

Sources: [src/s4u/s4u_Host.cpp:34-100](), [src/s4u/s4u_Host.cpp:160-236]()

### Creating Hosts

Hosts are created within NetZones using the `add_host` method:

```cpp
// Create a host with a single speed (flops)
s4u::Host* host = zone->add_host("my_host", 1e9);

// Create a host with multiple power states (pstates)
std::vector<double> speeds = {1e9, 5e8, 2e8};
s4u::Host* host = zone->add_host("multicore_host", speeds);
```

Sources: [src/s4u/s4u_Netzone.cpp:286-305]()

## Network Links

Links are the building blocks of the network topology. They connect hosts and/or routers and define the network performance characteristics.

### Link Properties

```mermaid
classDiagram
    class Link {
        -pimpl_: kernel::resource::LinkImpl*
        +get_bandwidth(): double
        +set_bandwidth(value)
        +get_latency(): double
        +set_latency(value)
        +is_on(): bool
        +turn_on()/turn_off()
        +get_sharing_policy(): SharingPolicy
        +set_sharing_policy(policy)
    }
    
    class SharingPolicy {
        <<enumeration>>
        NONLINEAR
        WIFI
        SPLITDUPLEX
        SHARED
        FATPIPE
    }
    
    class SplitDuplexLink {
        +get_link_up(): Link*
        +get_link_down(): Link*
    }
    
    Link <|-- SplitDuplexLink
    Link --> SharingPolicy
```

Links have these key properties:

- **Bandwidth**: Maximum data transfer rate (in bytes/second)
- **Latency**: Minimum time for data to traverse the link (in seconds)
- **Sharing Policy**: How bandwidth is shared between concurrent communications:
  - **SHARED**: Bandwidth is shared among all communications (default)
  - **FATPIPE**: Each communication can use the full bandwidth
  - **SPLITDUPLEX**: Separate UP and DOWN links with independent bandwidths
  - **WIFI**: Special sharing model for wireless networks 
  - **NONLINEAR**: Custom model where bandwidth depends on the number of flows

Sources: [include/simgrid/s4u/Link.hpp:50-165](), [src/s4u/s4u_Link.cpp:34-120]()

### Creating Links

Links are created within NetZones using the `add_link` method:

```cpp
// Create a simple link
s4u::Link* link = zone->add_link("link1", "1GBps");

// Create a split-duplex link (separate UP and DOWN bandwidths)
s4u::SplitDuplexLink* sdlink = zone->add_split_duplex_link("sdlink", "1GBps", "500MBps");
```

Sources: [src/s4u/s4u_Netzone.cpp:307-363]()

## Network Zones (NetZones)

NetZones are the primary organizational unit for network topology in SimGrid. They provide a hierarchical way to define complex network structures.

### NetZone Hierarchy

```mermaid
graph TD
    subgraph "NetZone Hierarchy"
        RootZone["Root NetZone"]
        Zone1["NetZone 1 (Full)"]
        Zone2["NetZone 2 (Cluster)"]
        Zone3["NetZone 3 (Star)"]
        
        RootZone --> Zone1
        RootZone --> Zone2
        RootZone --> Zone3
        
        Zone2 --> ClusterA["Torus Cluster"]
        Zone2 --> ClusterB["Fat Tree Cluster"]
        
        ClusterA --> HostA1["Host A1"]
        ClusterA --> HostA2["Host A2"]
        
        ClusterB --> HostB1["Host B1"]
        ClusterB --> HostB2["Host B2"]
        
        Zone1 --> Host1["Host 1"]
        Zone1 --> Host2["Host 2"]
        
        Zone3 --> Host3["Host 3"]
        Zone3 --> Host4["Host 4"]
    end
```

Each simulation has a single root NetZone, which can contain other NetZones in a tree structure. This hierarchy allows for modeling complex networks with different topologies at different levels.

Sources: [include/simgrid/s4u/NetZone.hpp:97-147](), [src/s4u/s4u_Netzone.cpp:48-75]()

### NetZone Types

SimGrid provides several built-in NetZone types for modeling different network topologies:

```mermaid
classDiagram
    class NetZone {
        <<interface>>
        +add_route()
        +add_host()
        +add_link()
    }
    
    class FullZone {
        "Full mesh topology"
    }
    
    class StarZone {
        "Central hub with spokes"
    }
    
    class DijkstraZone {
        "Shortest path routing"
    }
    
    class FloydZone {
        "All-pairs shortest paths"
    }
    
    class ClusterBase {
        <<abstract>>
    }
    
    class TorusZone {
        "N-dimensional grid with wraparound"
        +set_topology(dimensions)
    }
    
    class FatTreeZone {
        "Tree with fatter links near root"
        +set_topology(levels, links)
    }
    
    class DragonflyZone {
        "High-performance topology"
        +set_topology(groups, routers, nodes)
    }
    
    class VivaldiZone {
        "Coordinate-based topology"
    }
    
    class WifiZone {
        "Wireless network model"
    }
    
    NetZone <|-- FullZone
    NetZone <|-- StarZone
    NetZone <|-- DijkstraZone
    NetZone <|-- FloydZone
    NetZone <|-- VivaldiZone
    NetZone <|-- WifiZone
    NetZone <|-- ClusterBase
    ClusterBase <|-- TorusZone
    ClusterBase <|-- FatTreeZone
    ClusterBase <|-- DragonflyZone
```

The core types include:

1. **Routing-based zones**:
   - **FullZone**: Full connectivity mesh (every node connected to every other)
   - **StarZone**: Central hub with connections to all nodes
   - **DijkstraZone**: Routes computed using Dijkstra's algorithm
   - **FloydZone**: Routes computed using Floyd-Warshall algorithm
   - **VivaldiZone**: Coordinate-based routing for Internet-like latencies

2. **Specialized HPC topologies**:
   - **TorusZone**: N-dimensional grid with wraparound links (common in supercomputers)
   - **FatTreeZone**: Tree topology with increasing bandwidth toward the root
   - **DragonflyZone**: Modern high-performance interconnect topology

3. **Special-purpose zones**:
   - **WifiZone**: Models wireless networks with signal-based connectivity

Sources: [src/s4u/s4u_Netzone.cpp:248-284](), [src/kernel/routing/TorusZone.cpp](), [src/kernel/routing/FatTreeZone.cpp](), [src/kernel/routing/DragonflyZone.cpp]()

### Creating NetZones

NetZones can be created hierarchically, with specialized topologies:

```cpp
// Create the root zone
s4u::NetZone* root = simgrid::s4u::create_full_zone("Root");

// Add a Torus subzone
std::vector<unsigned long> dimensions = {3, 3, 3}; // 3D torus with 3×3×3 nodes
s4u::NetZone* torus = root->add_netzone_torus("Torus", dimensions, "1GBps", "10us", s4u::Link::SharingPolicy::SHARED);

// Add a Fat-Tree subzone
s4u::NetZone* fattree = root->add_netzone_fatTree("FatTree", 
    2,                          // levels
    {4, 2},                     // down links
    {1, 2},                     // up links
    {1, 1},                     // link counts
    "1GBps", "10us",            // bandwidth, latency
    s4u::Link::SharingPolicy::SHARED
);
```

Sources: [src/s4u/s4u_Netzone.cpp:394-438]()

## Routing System

The routing system in SimGrid determines how network packets travel between hosts through the network topology. It efficiently calculates the set of links that a communication must traverse.

### Routing Mechanisms

```mermaid
graph TD
    subgraph "Routing Process"
        Start["Communication Start"]
        RouteCalc["Route Calculation"]
        GlobalRoute["NetZoneImpl::get_global_route()"]
        LocalRoute["NetZoneImpl::get_local_route()"]
        ZoneCheck["Are Source and Destination<br>in the same NetZone?"]
        SameZone["Use Zone's Local Routing"]
        DiffZone["Find Common Ancestor<br>and Gateway Paths"]
        LinkList["Collect Links<br>and Calculate Latency"]
        End["Communication Setup<br>with Path and Latency"]
        
        Start --> RouteCalc
        RouteCalc --> GlobalRoute
        GlobalRoute --> ZoneCheck
        ZoneCheck -- "Yes" --> SameZone
        ZoneCheck -- "No" --> DiffZone
        SameZone --> LocalRoute
        DiffZone --> LocalRoute
        LocalRoute --> LinkList
        LinkList --> End
    end
```

The routing process follows these steps:

1. **Global Routing**: Find a path between any two hosts in the platform
2. **Local Routing**: Each NetZone implements its own routing algorithm
3. **Gateway Routing**: When communication crosses NetZone boundaries, gateways connect zones
4. **Bypass Routes**: Custom routes can override the standard routing

Sources: [src/kernel/routing/NetZoneImpl.cpp:442-568]()

### Route Representation

Routes in SimGrid are represented by:

- **Link List**: Sequence of links a communication must traverse
- **Gateways**: NetPoints that connect different NetZones
- **Latency**: Sum of all link latencies on the path

```cpp
// Finding the route between two hosts
std::vector<s4u::Link*> links;
double latency = 0;
host1->route_to(host2, links, &latency);

// Alternatively, get both in one call
auto route = host1->route_to(host2);
std::vector<s4u::Link*> links = route.first;
double latency = route.second;
```

Sources: [src/s4u/s4u_Host.cpp:164-192]()

## Specialized Network Topologies

SimGrid provides several specialized NetZone implementations for common network architectures found in high-performance computing systems.

### Torus Topology

A torus is an N-dimensional grid of nodes with wraparound connections. Each node is connected to two neighbors in each dimension.

```mermaid
graph TD
    subgraph "2D Torus (3×3) Example"
        N00["Node(0,0)"]
        N01["Node(0,1)"]
        N02["Node(0,2)"]
        N10["Node(1,0)"]
        N11["Node(1,1)"]
        N12["Node(1,2)"]
        N20["Node(2,0)"]
        N21["Node(2,1)"]
        N22["Node(2,2)"]
        
        %% Horizontal connections (with wraparound)
        N00 --- N01
        N01 --- N02
        N02 --- N00
        
        N10 --- N11
        N11 --- N12
        N12 --- N10
        
        N20 --- N21
        N21 --- N22
        N22 --- N20
        
        %% Vertical connections (with wraparound)
        N00 --- N10
        N10 --- N20
        N20 --- N00
        
        N01 --- N11
        N11 --- N21
        N21 --- N01
        
        N02 --- N12
        N12 --- N22
        N22 --- N02
    end
```

The torus implementation:
- Supports any number of dimensions
- Uses dimensional routing (routes through each dimension consecutively)
- Efficiently finds the shortest path considering the wraparound links

Sources: [src/kernel/routing/TorusZone.cpp:54-72](), [src/kernel/routing/TorusZone.cpp:94-166]()

### Fat Tree Topology

Fat trees are hierarchical networks with increasing bandwidth as you move toward the root. They're common in HPC systems for their good performance properties.

```mermaid
graph TD
    subgraph "Fat Tree Example"
        R["Root"]
        S1["Switch 1"]
        S2["Switch 2"]
        L1["Leaf 1"]
        L2["Leaf 2"]
        L3["Leaf 3"]
        L4["Leaf 4"]
        H1["Host 1"]
        H2["Host 2"]
        H3["Host 3"]
        H4["Host 4"]
        
        R --- S1
        R --- S2
        S1 --- L1
        S1 --- L2
        S2 --- L3
        S2 --- L4
        L1 --- H1
        L2 --- H2
        L3 --- H3
        L4 --- H4
    end
```

The fat tree implementation:
- Supports configurable number of levels
- Allows different numbers of up/down links at each level
- Implements a deterministic routing algorithm

Sources: [src/kernel/routing/FatTreeZone.cpp:125-174](), [src/kernel/routing/FatTreeZone.cpp:45-117]()

### Dragonfly Topology

Dragonfly is a high-performance network topology used in modern supercomputers, characterized by high-radix routers organized into groups.

```mermaid
graph TD
    subgraph "Dragonfly Topology (Simplified)"
        G1["Group 1"]
        G2["Group 2"]
        
        subgraph "Group 1"
            G1R1["Router 1"]
            G1R2["Router 2"]
            G1H1["Host 1"]
            G1H2["Host 2"]
            G1H3["Host 3"]
            G1H4["Host 4"]
            
            G1R1 --- G1R2
            G1R1 --- G1H1
            G1R1 --- G1H2
            G1R2 --- G1H3
            G1R2 --- G1H4
        end
        
        subgraph "Group 2"
            G2R1["Router 1"]
            G2R2["Router 2"]
            G2H1["Host 1"]
            G2H2["Host 2"]
            G2H3["Host 3"] 
            G2H4["Host 4"]
            
            G2R1 --- G2R2
            G2R1 --- G2H1
            G2R1 --- G2H2
            G2R2 --- G2H3
            G2R2 --- G2H4
        end
        
        %% Global links between groups
        G1R1 --- G2R1
    end
```

The dragonfly implementation:
- Models groups, chassis, and blades with routers
- Incorporates three types of connections:
  - Green links (intra-chassis)
  - Black links (intra-group)
  - Blue links (inter-group)
- Uses minimal routing by default

Sources: [src/kernel/routing/DragonflyZone.cpp:42-61](), [src/kernel/routing/DragonflyZone.cpp:118-197](), [src/kernel/routing/DragonflyZone.cpp:198-275]()

## Network Characteristics and Performance

SimGrid models various network performance characteristics that affect communication.

### Link Sharing Policies

Links use different sharing policies that determine how bandwidth is allocated among concurrent communications:

| Sharing Policy | Description | Use Case |
|----------------|-------------|----------|
| SHARED | Bandwidth divided equally among flows | Standard network links |
| FATPIPE | Each flow gets full bandwidth (up to max) | Backbone links |
| SPLITDUPLEX | Separate UP and DOWN links | Asymmetric connections |
| WIFI | Variable bandwidth based on signal strength | Wireless networks |
| NONLINEAR | Custom bandwidth function | Special network models |

Sources: [include/simgrid/s4u/Link.hpp:50-63](), [src/s4u/s4u_Link.cpp:101-113]()

### Bandwidth and Latency

Network performance is modeled with two primary characteristics:

1. **Bandwidth**: Maximum data throughput, affected by:
   - Link capacity
   - Number of concurrent flows
   - Sharing policy
   - External load (can be modeled with profiles)

2. **Latency**: Minimum time for data to traverse links, affected by:
   - Physical distance (base latency)
   - Network congestion (in some models)
   - Sum of all link latencies on a path

Sources: [src/s4u/s4u_Link.cpp:68-95]()

## Platform Creation API

SimGrid provides a flexible API for building network platforms programmatically.

### Creating Basic Platforms

```cpp
// Create the simulation engine
simgrid::s4u::Engine e(&argc, argv);

// Create a root zone
simgrid::s4u::NetZone* root = simgrid::s4u::create_full_zone("Root");

// Add hosts
simgrid::s4u::Host* host1 = root->add_host("Host1", "1Gf");
simgrid::s4u::Host* host2 = root->add_host("Host2", "2Gf");

// Add a link
simgrid::s4u::Link* link = root->add_link("Link1", "10Gbps");

// Add a route
root->add_route(host1, host2, {link});

// Seal the platform when done
root->seal();
```

Sources: [src/s4u/s4u_Netzone.cpp:285-394]()

### Creating Complex Topologies

```cpp
// Create a torus cluster
std::vector<unsigned long> dimensions = {4, 4, 4}; // 4×4×4 torus (64 nodes)
simgrid::s4u::NetZone* torus = root->add_netzone_torus("Torus",
                                                   dimensions,
                                                   "1GBps", "10us",
                                                   simgrid::s4u::Link::SharingPolicy::SHARED);

// Create a dragonfly cluster
simgrid::s4u::NetZone* dragonfly = root->add_netzone_dragonfly("Dragonfly",
                                                        {2, 1},  // groups: count, links
                                                        {3, 1},  // chassis: count, links
                                                        {4, 1},  // routers: count, links
                                                        2,       // nodes per router
                                                        "1GBps", "10us",
                                                        simgrid::s4u::Link::SharingPolicy::SHARED);
```

Sources: [src/s4u/s4u_Netzone.cpp:394-498]()

## Common Patterns and Best Practices

When modeling networks in SimGrid, consider these best practices:

1. **Match topology to workload**: Choose a network topology that reflects your target system
2. **Hierarchical modeling**: Use NetZone nesting to model complex networks efficiently
3. **Routing customization**: Add custom routes for specific communication patterns
4. **Performance tuning**: Adjust bandwidth and latency values based on real-world measurements
5. **Sharing policies**: Select appropriate sharing policies for your network model

Sources: [src/kernel/routing/NetZoneImpl.cpp:323-344](), [src/kernel/routing/NetZoneImpl.cpp:684-707]()

---

Through these abstractions and APIs, SimGrid provides a powerful and flexible system for modeling diverse network topologies and platform configurations for distributed system simulations.

---

