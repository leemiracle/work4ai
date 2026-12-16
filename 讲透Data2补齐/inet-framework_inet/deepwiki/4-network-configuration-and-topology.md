<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 4 Network Configuration and Topology · fetched 2026-11-22 -->

# Network Configuration and Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/inet/common/Topology.cc](src/inet/common/Topology.cc)
- [src/inet/common/Topology.h](src/inet/common/Topology.h)
- [src/inet/common/XMLUtils.cc](src/inet/common/XMLUtils.cc)
- [src/inet/common/XMLUtils.h](src/inet/common/XMLUtils.h)
- [src/inet/mobility/single/AnsimMobility.cc](src/inet/mobility/single/AnsimMobility.cc)
- [src/inet/networklayer/common/InterfaceMatcher.cc](src/inet/networklayer/common/InterfaceMatcher.cc)
- [src/inet/networklayer/configurator/base/NetworkConfiguratorBase.cc](src/inet/networklayer/configurator/base/NetworkConfiguratorBase.cc)
- [src/inet/networklayer/configurator/base/NetworkConfiguratorBase.h](src/inet/networklayer/configurator/base/NetworkConfiguratorBase.h)
- [src/inet/networklayer/configurator/base/NetworkConfiguratorBase.ned](src/inet/networklayer/configurator/base/NetworkConfiguratorBase.ned)
- [src/inet/networklayer/configurator/ipv4/Ipv4FlatNetworkConfigurator.ned](src/inet/networklayer/configurator/ipv4/Ipv4FlatNetworkConfigurator.ned)
- [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc](src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc)
- [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.h](src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.h)
- [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.ned](src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.ned)
- [src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.cc](src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.cc)
- [src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.h](src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.h)
- [src/inet/networklayer/configurator/ipv6/Ipv6FlatNetworkConfigurator.ned](src/inet/networklayer/configurator/ipv6/Ipv6FlatNetworkConfigurator.ned)
- [src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.cc](src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.cc)
- [src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.h](src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.h)
- [src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.ned](src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.ned)
- [src/inet/networklayer/internetcloud/MatrixCloudDelayer.cc](src/inet/networklayer/internetcloud/MatrixCloudDelayer.cc)
- [src/inet/networklayer/ipv4/IIpv4RoutingTable.h](src/inet/networklayer/ipv4/IIpv4RoutingTable.h)
- [src/inet/networklayer/ipv4/Ipv4RoutingTable.cc](src/inet/networklayer/ipv4/Ipv4RoutingTable.cc)
- [src/inet/networklayer/ipv4/Ipv4RoutingTable.h](src/inet/networklayer/ipv4/Ipv4RoutingTable.h)
- [src/inet/networklayer/ipv6/Ipv6RoutingTable.cc](src/inet/networklayer/ipv6/Ipv6RoutingTable.cc)
- [src/inet/networklayer/ipv6/Ipv6RoutingTable.h](src/inet/networklayer/ipv6/Ipv6RoutingTable.h)
- [src/inet/networklayer/nexthop/NextHopRoute.cc](src/inet/networklayer/nexthop/NextHopRoute.cc)
- [src/inet/networklayer/nexthop/NextHopRoutingTable.cc](src/inet/networklayer/nexthop/NextHopRoutingTable.cc)

</details>



This page documents INET's automatic network configuration system, which assigns IP addresses, computes static routes, and manages network topology for simulation models. The system provides global configurator modules that extract network topology from the simulation, assign addresses based on XML-defined rules or templates, compute shortest-path routes using Dijkstra's algorithm, and distribute the computed configuration to individual nodes.

The configuration system eliminates manual setup for large networks by automatically:
- Extracting network topology from OMNeT++ modules with `@networkNode` property
- Assigning IPv4/IPv6 addresses to interfaces based on constraint specifications
- Computing shortest-path routes and populating routing tables
- Optimizing routing tables by merging entries to reduce memory footprint

For detailed IPv4 address assignment algorithms, see section 4.2 below. For routing protocols that dynamically modify these tables at runtime, see page 2.2.3 (Routing Protocols and TED). For the protocol implementations that consume these routing tables, see page 2.2 (Network Layer).

---

## System Overview

INET's configuration system is split into two responsibilities:

- **Global configurators** run once during simulation initialization. They extract the network topology, assign addresses to all interfaces, compute static routes using shortest-path algorithms, and store the result in internal data structures.
- **Per-node configurators** read from the global configurator and apply the computed configuration to a node's `InterfaceTable` and `IIpv4RoutingTable`.

This separation allows the global configurator to have a complete view of the network without needing direct connections to individual nodes.

**Key Components:**

| Component | Implementation | Purpose |
|---|---|---|
| `Ipv4NetworkConfigurator` | [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:1-3000]() | Global IPv4 configuration orchestrator |
| `Ipv4NodeConfigurator` | [src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.cc:1-187]() | Per-node configuration agent |
| `NetworkConfiguratorBase` | [src/inet/networklayer/configurator/base/NetworkConfiguratorBase.cc:1-160]() | Base class providing topology extraction |
| `Topology` | [src/inet/common/Topology.cc:1-512]() | Graph representation with Dijkstra algorithm |
| `L3NetworkConfiguratorBase` | [src/inet/networklayer/configurator/base/L3NetworkConfiguratorBase.h]() | Layer-3 configuration base |
| `NextHopNetworkConfigurator` | [src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.cc:1-130]() | Generic next-hop configurator |
| `L3AddressResolver` | [src/inet/networklayer/common/L3AddressResolver.cc:1-576]() | Address string parsing and module lookup |
| `Ipv4RoutingTable` | [src/inet/networklayer/ipv4/Ipv4RoutingTable.cc:1-750]() | Per-node IPv4 route storage |
| `InterfaceTable` | [src/inet/networklayer/common/InterfaceTable.cc:1-408]() | Per-node interface registry |

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.h:1-267](), [src/inet/networklayer/configurator/base/NetworkConfiguratorBase.h:1-98](), [src/inet/common/Topology.h:1-500]()

---

## Architecture

**Configuration system component diagram:**

```mermaid
flowchart TD
  XML["XML config file"]
  subgraph "Global (one instance)"
    INC["Ipv4NetworkConfigurator"]
    NHC["NextHopNetworkConfigurator"]
    NCB["NetworkConfiguratorBase"]
    TOPO["Topology (internal graph)"]
    INC --> NCB
    NHC --> NCB
    NCB --> TOPO
  end
  subgraph "Per node (one per host/router)"
    INC2["Ipv4NodeConfigurator"]
    IFT["InterfaceTable"]
    RT["Ipv4RoutingTable"]
    INC2 --> IFT
    INC2 --> RT
  end
  XML --> INC
  INC -->|"networkConfigurationChangedSignal"| INC2
  INC2 -->|"configureInterface()"| INC
  INC2 -->|"configureRoutingTable()"| INC
```

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.cc:22-54](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:56-77]()

---

## Topology Extraction and Graph Representation

### Topology Class Structure

The `Topology` class ([src/inet/common/Topology.h:51-340]()) provides a directed graph representation for network topology with built-in shortest-path algorithms:

**Topology extraction process:**

```mermaid
flowchart TD
  A["NetworkConfiguratorBase::extractTopology()"] --> B["topology.extractFromNetwork(selectTopologyNode)"]
  B --> C["Find all modules with @networkNode property"]
  C --> D["Create Topology::Node for each network node"]
  D --> E["Iterate each node's IInterfaceTable"]
  E --> F["Follow gate connections to discover links"]
  F --> G["Create Topology::Link for each connection"]
  G --> H["Annotate links with sourceInterface and destinationInterface"]
  H --> I["Build inLinks and outLinks vectors per node"]
  I --> J["Compute networkId for each connected component"]
```

**Node selection predicate:** `Topology::selectTopologyNode()` ([src/inet/common/Topology.cc:137-141]()) returns true for modules having either:
- `@networkNode` property (hosts, routers)
- `@wireJunction` property (bridges, hubs)

**Key data structures:**

| Class | Members | Purpose |
|---|---|---|
| `Topology::Node` | `moduleId`, `weight`, `enabled`, `networkId`, `inLinks`, `outLinks`, `dist`, `outPaths` | Vertex in topology graph |
| `Topology::Link` | `srcNode`, `destNode`, `srcGateId`, `destGateId`, `weight`, `enabled` | Edge in topology graph |
| `NetworkConfiguratorBase::Node` | `module`, `interfaceTable`, `routingTable`, `interfaces` | Extends Node with module pointers |
| `NetworkConfiguratorBase::Link` | `sourceInterface`, `destinationInterface` | Extends Link with interface info |
| `Ipv4NetworkConfigurator::Node` | `staticRoutes`, `staticMulticastRoutes`, `routingTableNetworkInterfaces` | Extends with IPv4-specific route storage |

**Topology class hierarchy:**

```mermaid
classDiagram
  class TopologyNode["Topology::Node"] {
    +int moduleId
    +double weight
    +bool enabled
    +int networkId
    +vector~Link*~ inLinks
    +vector~Link*~ outLinks
    +double dist
    +vector~Link*~ outPaths
    +getNumInLinks()
    +getNumOutLinks()
    +getLinkIn(int)
    +getLinkOut(int)
  }
  
  class TopologyLink["Topology::Link"] {
    +Node* srcNode
    +Node* destNode
    +int srcGateId
    +int destGateId
    +double weight
    +bool enabled
    +getLinkInRemoteNode()
    +getLinkOutRemoteNode()
  }
  
  class ConfiguratorNode["NetworkConfiguratorBase::Node"] {
    +cModule* module
    +IInterfaceTable* interfaceTable
    +IRoutingTable* routingTable
    +vector~Interface*~ interfaces
  }
  
  class ConfiguratorLink["NetworkConfiguratorBase::Link"] {
    +Interface* sourceInterface
    +Interface* destinationInterface
  }
  
  class Ipv4Node["Ipv4NetworkConfigurator::Node"] {
    +vector~Ipv4Route*~ staticRoutes
    +vector~Ipv4MulticastRoute*~ staticMulticastRoutes
    +vector~NetworkInterface*~ routingTableNetworkInterfaces
  }
  
  TopologyNode <|-- ConfiguratorNode
  TopologyLink <|-- ConfiguratorLink
  ConfiguratorNode <|-- Ipv4Node
```

### Shortest Path Algorithms

The `Topology` class provides two Dijkstra implementations:

| Method | Algorithm | Use Case |
|---|---|---|
| `calculateUnweightedSingleShortestPathsTo(Node*)` | BFS with unit weights | Quick paths when all links equal |
| `calculateWeightedSingleShortestPathsTo(Node*)` | Dijkstra with link weights | Datarate-aware path selection |

Both methods populate the `dist` and `outPaths` fields in each `Node`. After computation:
- `node->dist` contains shortest distance to target
- `node->outPaths[0]` points to the first link on the shortest path

**Implementation:** [src/inet/common/Topology.cc:370-477]()

Sources: [src/inet/common/Topology.h:51-340](), [src/inet/common/Topology.cc:19-513](), [src/inet/networklayer/configurator/base/NetworkConfiguratorBase.cc:19-160](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.h:28-55]()

---

## IPv4 Network Configurator

`Ipv4NetworkConfigurator` is the central module responsible for computing the complete IPv4 configuration for all nodes in a simulation. It is instantiated once in the network-level NED file (conventionally named `configurator`).

### Initialization Stages

`Ipv4NetworkConfigurator::initialize()` executes across three stages:

| Stage | Action |
|---|---|
| `INITSTAGE_LOCAL` | Reads NED parameters into booleans (`assignAddressesParameter`, `addStaticRoutesParameter`, etc.) |
| `INITSTAGE_NETWORK_CONFIGURATION` | Calls `ensureConfigurationComputed()` → `computeConfiguration()`. Subscribes to `interfaceStateChangedSignal` if `updateRoutes` is true. |
| `INITSTAGE_LAST` | Calls `dumpConfiguration()` to optionally print topology, links, addresses, and routes. |

Source: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:56-77]()

### `computeConfiguration()` Four-Phase Process

The `computeConfiguration()` method in `Ipv4NetworkConfigurator` executes a multi-phase configuration pipeline:

```mermaid
flowchart TD
  P1["Phase 1: Topology Extraction"] --> P1A["extractTopology(topology)"]
  P1A --> P1B["Build Topology graph with Node and Link objects"]
  
  P2["Phase 2: Address Assignment"] --> P2A["readInterfaceConfiguration(topology)"]
  P2A --> P2B["assignAddresses(topology)"]
  P2B --> P2C["collectCompatibleInterfaces()"]
  P2C --> P2D["generateUniqueHostAddress()"]
  
  P3["Phase 3: Route Generation"] --> P3A["readManualRouteConfiguration(topology)"]
  P3A --> P3B["addStaticRoutes(topology, autorouteElement)"]
  P3B --> P3C["Dijkstra shortest path on Topology"]
  P3C --> P3D["optimizeRoutes() - merge entries"]
  
  P4["Phase 4: Application"] --> P4A["emit(networkConfigurationChangedSignal)"]
  P4A --> P4B["Ipv4NodeConfigurator receives signal"]
  P4B --> P4C["configureInterface() per interface"]
  P4B --> P4D["configureRoutingTable() per node"]
  
  P1B --> P2
  P2D --> P3
  P3D --> P4
```

**Implementation reference:** [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:79-112]()

**Phase breakdown:**
1. **Topology Extraction** (line 85): Walks the module hierarchy to build `Topology` graph
2. **Address Assignment** (lines 86-90): Parses XML constraints and assigns addresses
3. **Route Generation** (lines 93-109): Computes shortest paths and merges routes
4. **Signal Distribution** (line 110): Notifies node configurators to apply changes

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:79-112](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:483-685]()

### NED Parameters

The NED file [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.ned]() documents the following key parameters:

| Parameter | Type | Default | Effect |
|---|---|---|---|
| `assignAddresses` | bool | `true` | Automatically assign IPv4 addresses |
| `assignUniqueAddresses` | bool | `true` | Ensure no two interfaces share an address |
| `assignDisjunctSubnetAddresses` | bool | `true` | Prevent overlapping subnet ranges |
| `addStaticRoutes` | bool | `true` | Run Dijkstra and populate routing tables |
| `addSubnetRoutes` | bool | `true` | Use subnet routes where applicable |
| `addDefaultRoutes` | bool | `true` | Add default routes in stub nodes |
| `addDirectRoutes` | bool | `true` | Add directly-connected interface routes |
| `optimizeRoutes` | bool | `true` | Merge routing table entries to reduce size |
| `updateRoutes` | bool | `true` | Recompute routes when interface state changes |
| `config` | xml | `<config/>` | XML element containing all configuration |

### XML Configuration Format

The `config` parameter accepts an XML element with child elements `<interface>`, `<route>`, `<multicast-route>`, and `<autoroute>`.

**Example interface address configuration:**

```xml
<config>
    <!-- Configure router Ethernet interfaces with 10.0.x.x addresses -->
    <interface hosts="router*" names="eth*" address="10.0.x.x" netmask="255.255.0.0"/>
    
    <!-- Configure host interfaces facing router1 -->
    <interface hosts="host[*]" towards="router1" address="10.1.x.x" netmask="255.255.255.0"/>
    
    <!-- Configure specific subnet with full specification -->
    <interface hosts="area11.lan1.*" address="10.11.1.x" netmask="255.255.255.x"/>
    
    <!-- Hierarchical configuration: configure area routers -->
    <interface hosts="area*.router*" address="10.x.x.x" netmask="x.x.x.x"/>
</config>
```

The `x` character in addresses and netmasks denotes unspecified bits that will be automatically filled by the configurator. The configurator attempts to maximize subnet sizes and minimize address overlap.

**Attribute matching selectors on `<interface>`:**

| Attribute | Meaning |
|---|---|
| `hosts` | Pattern matching module full paths |
| `names` | Interface name patterns (e.g. `eth*`) |
| `towards` | Interfaces facing a given neighbor module |
| `among` | Interfaces among a set of nodes (applied to all pairs) |
| `address` | Address template; `x` means unspecified bit group |
| `netmask` | Netmask template |
| `metric` | Interface metric override |
| `mtu` | MTU override |

Source: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:706-800]()

### Address Assignment Algorithm

The `assignAddresses()` method processes each link in the topology and assigns addresses to interfaces:

**Algorithm steps (per link):**

1. **Group Interfaces by Link** — Interfaces on the same physical link are processed together ([line 537-541]())

2. **Find Compatible Subsets** — `collectCompatibleInterfaces()` merges interface constraints:
   - `addressSpecifiedBits`: mask indicating which address bits are fixed
   - `netmaskSpecifiedBits`: mask indicating which netmask bits are fixed
   - Incompatibility check: two interfaces are incompatible if they require different values for the same bit position
   
3. **Determine Netmask Length** — Select longest valid prefix that accommodates all interfaces ([lines 559-571]()):
   - `minimumNetmaskLength`: derived from specified netmask 1-bits
   - `maximumNetmaskLength`: limited by specified netmask 0-bits and number of interfaces
   - Must leave enough host bits: `interfaceCount ≤ 2^(32 - netmaskLength) - 2`

4. **Select Network Address** — Try netmask lengths from longest to shortest ([lines 579-623]()):
   - Check for overlaps with previously assigned subnets (if `assignDisjunctSubnetAddresses`)
   - Verify sufficient room for all interface addresses

5. **Assign Host Addresses** — `generateUniqueHostAddress()` assigns unique host part to each interface ([lines 508-525]()):
   - Respects specified bits in host part
   - Avoids all-zeros (network address) and all-ones (broadcast address)
   - Ensures uniqueness if `assignUniqueAddresses` is enabled

**Bit specification encoding:**
- Address template `10.0.x.x` → `address=0x0A000000`, `addressSpecifiedBits=0xFFFF0000`
- Netmask template `255.255.x.0` → `netmask=0xFFFF0000`, `netmaskSpecifiedBits=0xFFFF00FF`
- Unspecified bits (`x`) are filled automatically by the algorithm

**Constraint satisfaction example:**
```
Interface A: address="10.0.x.x"   netmask="255.255.255.x"
Interface B: address="10.0.1.x"   netmask="255.255.255.x"
Result: Both placed in 10.0.1.0/24 subnet
        A gets 10.0.1.1, B gets 10.0.1.2
```

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:483-685](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:413-481](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:508-525]()

### Static Route Generation and Optimization

**Route computation using Dijkstra:**

The `addStaticRoutes()` method computes shortest-path routes using the `Topology` graph:

1. **Set Link Weights** — Edge weights are assigned:
   - `weight = C / datarate` where C is a constant (e.g., 1e12)
   - Nodes with IP forwarding disabled: `weight = INFINITY` (prevents transit)
   - Bridge nodes and L2 devices: `weight = 0`

2. **Compute Shortest Paths** — For each source node:
   - Call `topology.calculateWeightedSingleShortestPathsTo(sourceNode)`
   - This populates `outPaths` vector in each `Node` with the next link on the shortest path

3. **Generate Route Entries** — Walk backward from destination to source:
   - Extract next-hop interface and gateway from path
   - Create `Ipv4Route` object with destination, netmask, gateway, interface, metric
   - Store in `node->staticRoutes` vector

4. **Apply Optimizations** — `optimizeRoutes()` reduces routing table size:
   - Groups routes by "color" (same next-hop, interface, metric)
   - Merges adjacent routes with the same color into a single entry with broader prefix
   - Uses `RouteInfo` and `RoutingTableInfo` helper structures

**Route merging example:**
```
Before optimization:
  10.0.1.0/24 via 192.168.1.1 dev eth0
  10.0.2.0/24 via 192.168.1.1 dev eth0
After optimization:
  10.0.0.0/23 via 192.168.1.1 dev eth0
```

**Invariant preserved:** Any packet routed by the original table will be routed identically by the optimized table. However, the optimized table may route additional packets that the original would have dropped.

**Route coloring mechanism:**
- `RouteInfo::color` — Index into array of distinct routing actions (gateway, interface, metric tuple)
- Routes with same color can be merged if their address ranges are adjacent
- The `originalRouteInfos` vector tracks which original routes are covered by a merged entry

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.h:76-113](), [src/inet/common/Topology.cc:422-477](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:1400-2200]()

### Dynamic Reconfiguration

When `updateRoutes` is enabled, `Ipv4NetworkConfigurator` subscribes to `interfaceStateChangedSignal`. When an interface goes up or down (`F_STATE` or `F_CARRIER`), `receiveSignal()` calls `computeConfiguration()` again to recompute the entire topology.

Source: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:310-320]()

---

## Ipv4NodeConfigurator

`Ipv4NodeConfigurator` lives inside each network node (typically as a submodule of the IPv4 network layer compound module). It acts as the bridge between the global `Ipv4NetworkConfigurator` and the node's own `InterfaceTable` and `Ipv4RoutingTable`.

**Initialization stages:**

| Stage | Action |
|---|---|
| `INITSTAGE_NETWORK_CONFIGURATION` | Calls `prepareAllInterfaces()` — adds `Ipv4InterfaceData` to all interfaces, sets default metric from datarate, joins multicast groups. |
| `INITSTAGE_NETWORK_ADDRESS_ASSIGNMENT` | Calls `configureAllInterfaces()` — delegates to `networkConfigurator->configureInterface()` for each interface. |
| `INITSTAGE_STATIC_ROUTING` | Calls `configureRoutingTable()` — delegates to `networkConfigurator->configureRoutingTable()`. Subscribes to interface lifecycle signals. |

On `interfaceStateChangedSignal`: if the interface comes up, it calls `networkConfigurator->addConfigurationToRoutingTable()`; if it goes down, `removeConfigurationFromRoutingTable()`.

On `networkConfigurationChangedSignal` from the global configurator: re-runs `configureAllInterfaces()` and `configureRoutingTable()`.

Source: [src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.cc:22-184]()

---

## InterfaceTable

`InterfaceTable` is a simple module present in every network node. It maintains a collection of `NetworkInterface` objects indexed by integer interface ID (starting at 100).

**Key methods:**

| Method | Description |
|---|---|
| `addInterface(NetworkInterface*)` | Registers a new interface; emits `interfaceCreatedSignal` |
| `deleteInterface(NetworkInterface*)` | Removes an interface; emits `interfaceDeletedSignal` |
| `getInterface(int pos)` | Position-based access |
| `findInterfaceByName(const char*)` | Name-based lookup |
| `findInterfaceByAddress(L3Address)` | Address-based lookup (supports IPv4, IPv6, MAC, module IDs) |
| `isLocalAddress(L3Address)` | Returns true if the address belongs to any interface |
| `findInterfaceByNodeOutputGateId(int)` | Used during topology extraction |

`discoverConnectingGates()` is called on registration and walks the interface module's gates to populate `nodeOutputGateId` and `nodeInputGateId` on the `NetworkInterface` object.

Source: [src/inet/networklayer/common/InterfaceTable.cc:58-408]()

---

## L3AddressResolver

`L3AddressResolver` is a utility class (not a module) used to resolve address strings to `L3Address` values at runtime, and to locate routing and interface tables in host modules.

### Address String Syntax

`tryResolve(const char* s, L3Address&, int addrType)` parses these forms:

```
modulename
modulename%interfacename
modulename>destnode
modulename(ipv4)
modulename%eth0(ipv6)
modulename/          ← returns netmask
```

### Table Discovery Methods

| Method | Locates |
|---|---|
| `interfaceTableOf(cModule*)` | Submodule named `interfaceTable` |
| `findIpv4RoutingTableOf(cModule*)` | Module at path `.ipv4.routingTable` |
| `findIpv6RoutingTableOf(cModule*)` | Module at path `.ipv6.routingTable` |
| `findNextHopRoutingTableOf(cModule*)` | Module at path `.generic.routingTable` |
| `collectNetworkNodes()` | All modules with `@networkNode` property in the simulation |
| `findHostWithAddress(L3Address)` | Scans all network nodes for a matching local address |

`getInterfaceIpv4Address()` has a fallback: if the interface has no assigned address yet, it looks up the module named `configurator` and queries it directly.

Source: [src/inet/networklayer/common/L3AddressResolver.cc:33-576]()

---

## GlobalArp

`GlobalArp` provides an `IArp` implementation that resolves L3→MAC mappings without sending ARP packets. It maintains a simulation-shared static `globalArpCache` map from `L3Address` to `ArpCacheEntry` (which holds a `NetworkInterface*`).

At `INITSTAGE_NETWORK_LAYER`, every `GlobalArp` instance registers all its node's non-loopback interface addresses (IPv4, IPv6, nexthop) into the shared cache.

`resolveL3Address()` handles:
- Unicast: lookup in `globalArpCache`
- Multicast: mapped via `address.mapToMulticastMacAddress()`
- Broadcast: returns `MacAddress::BROADCAST_ADDRESS`

`getL3AddressFor(MacAddress)` performs reverse lookups.

On `interfaceIpv4ConfigChangedSignal` or `interfaceIpv6ConfigChangedSignal`, the cache entry for the changed interface is updated.

Source: [src/inet/networklayer/arp/ipv4/GlobalArp.cc:47-102](), [src/inet/networklayer/arp/ipv4/GlobalArp.h:28-79]()

---

## Ipv4RoutingTable

`Ipv4RoutingTable` stores and manages the unicast and multicast routing tables for a single IPv4 node. It is a passive module with no message handling; it is queried and modified through method calls.

**Initialization:**

- `INITSTAGE_ROUTER_ID_ASSIGNMENT`: reads router ID, parses optional routing file via `RoutingTableParser`.
- `INITSTAGE_NETWORK_LAYER`: rebuilds netmask routes via `updateNetmaskRoutes()`.

**Route lookup:** `findBestMatchingRoute(Ipv4Address dest)` uses a sorted `routes` vector (longest prefix first) with a `routingCache` map for repeated queries. Cache is invalidated by `invalidateCache()` on any structural change.

**Route ordering:** `routeLessThan()` orders by netmask descending, then admin distance, then metric. This allows `findBestMatchingRoute` to stop at the first match.

**Signals emitted on route changes:**

| Signal | When |
|---|---|
| `routeAddedSignal` | Route inserted |
| `routeDeletedSignal` | Route removed |
| `routeChangedSignal` | Route fields modified |
| `mrouteAddedSignal` | Multicast route inserted |
| `mrouteDeletedSignal` | Multicast route removed |
| `mrouteChangedSignal` | Multicast route modified |

Source: [src/inet/networklayer/ipv4/Ipv4RoutingTable.cc:53-192]()

---

## Ipv6RoutingTable

`Ipv6RoutingTable` manages IPv6 routes, destination cache entries, and interface IPv6 data. Unlike the IPv4 configurator, IPv6 interface and route configuration is read directly from a `routes` XML parameter in the NED file at `INITSTAGE_NETWORK_CONFIGURATION` via `parseXmlConfigFile()`.

At `INITSTAGE_LINK_LAYER`, `configureInterfaceForIpv6()` is called for each interface, which:
- Adds `Ipv6InterfaceData` to the interface
- Assigns link-local and required node addresses via `assignRequiredNodeAddresses()`
- Joins `ALL_NODES_2` multicast group; routers also join `ALL_ROUTERS_2`
- Adds a static route for `LINKLOCAL_PREFIX/10`

The destination cache (`destCache`) is a `std::map<Ipv6Address, DestCacheEntry>` used to speed up forwarding by caching next-hop and interface per destination.

Source: [src/inet/networklayer/ipv6/Ipv6RoutingTable.cc:51-113](), [src/inet/networklayer/ipv6/Ipv6RoutingTable.cc:219-245]()

---

## IRoute Interface

`IRoute` is the abstract C++ interface for all route types (`Ipv4Route`, `Ipv6Route`, `NextHopRoute`). It defines a common field set used by the configurator and observability utilities:

| Field | Accessor |
|---|---|
| Destination prefix | `getDestinationAsGeneric()` |
| Prefix length | `getPrefixLength()` |
| Next hop | `getNextHopAsGeneric()` |
| Outgoing interface | `getInterface()` |
| Source type | `getSourceType()` |
| Metric | `getMetric()` |
| Admin distance | `getAdminDist()` |

`SourceType` distinguishes `MANUAL` (configured by the `Ipv4NetworkConfigurator`), `IFACENETMASK` (auto-generated from interface config), and protocol-managed types (`RIP`, `OSPF`, `BGP`, `AODV`, etc.).

Source: [src/inet/networklayer/contract/IRoute.h:24-119]()

---

## RoutingTableRecorder

`RoutingTableRecorder` is an optional module that logs all routing table and interface configuration changes to a text file during simulation. It subscribes globally to:

- `interfaceCreatedSignal`, `interfaceDeletedSignal`, `interfaceConfigChangedSignal`, `interfaceIpv4ConfigChangedSignal`
- `routeAddedSignal`, `routeDeletedSignal`, `routeChangedSignal`

Each event is logged with a tag (`+I`, `-I`, `*I`, `+R`, `-R`, `*R`), event number, simulation time, host path, and the relevant address or route information.

The log file path is set via the `logfile` NED parameter.

Source: [src/inet/networklayer/ipv4/RoutingTableRecorder.cc:56-163]()

---

## NextHopNetworkConfigurator

`NextHopNetworkConfigurator` is a simpler analogue of `Ipv4NetworkConfigurator` for generic (non-IP) next-hop routing. It uses `NextHopRoutingTable` and `NextHopInterfaceData` rather than IPv4-specific types. It extracts topology, runs Dijkstra, and inserts `NextHopRoute` entries with type `IRoute::MANUAL`.

Source: [src/inet/networklayer/configurator/nexthop/NextHopNetworkConfigurator.cc:17-107]()

---

## Data Flow Summary

**From XML to routing table:**

```mermaid
sequenceDiagram
  participant SIM as "OMNeT++ init"
  participant GC as "Ipv4NetworkConfigurator"
  participant TOP as "Topology"
  participant NC as "Ipv4NodeConfigurator"
  participant IFT as "InterfaceTable"
  participant RT as "Ipv4RoutingTable"

  SIM->>GC: "initialize(INITSTAGE_NETWORK_CONFIGURATION)"
  GC->>TOP: "extractTopology()"
  GC->>GC: "readInterfaceConfiguration()"
  GC->>GC: "assignAddresses()"
  GC->>GC: "addStaticRoutes() via Dijkstra"
  GC->>GC: "optimizeRoutes()"
  GC-->>NC: "networkConfigurationChangedSignal"
  NC->>GC: "configureInterface(NetworkInterface*)"
  GC->>IFT: "setIPAddress() / setNetmask()"
  NC->>GC: "configureRoutingTable(IIpv4RoutingTable*)"
  GC->>RT: "addRoute(Ipv4Route*)"
```

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:79-112](), [src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.cc:36-54](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc:216-308]()

---

