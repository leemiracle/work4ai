<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 7 Element Libraries · fetched 2026-11-22 -->

# Element Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elements/analysis/fromipsumdump.cc](elements/analysis/fromipsumdump.cc)
- [elements/analysis/fromipsumdump.hh](elements/analysis/fromipsumdump.hh)
- [elements/analysis/fromnetflowsumdump.cc](elements/analysis/fromnetflowsumdump.cc)
- [elements/analysis/fromnetflowsumdump.hh](elements/analysis/fromnetflowsumdump.hh)
- [elements/analysis/ipsumdump_anno.cc](elements/analysis/ipsumdump_anno.cc)
- [elements/analysis/ipsumdump_icmp.cc](elements/analysis/ipsumdump_icmp.cc)
- [elements/analysis/ipsumdump_ip.cc](elements/analysis/ipsumdump_ip.cc)
- [elements/analysis/ipsumdump_link.cc](elements/analysis/ipsumdump_link.cc)
- [elements/analysis/ipsumdump_payload.cc](elements/analysis/ipsumdump_payload.cc)
- [elements/analysis/ipsumdump_tcp.cc](elements/analysis/ipsumdump_tcp.cc)
- [elements/analysis/ipsumdump_udp.cc](elements/analysis/ipsumdump_udp.cc)
- [elements/analysis/ipsumdumpinfo.cc](elements/analysis/ipsumdumpinfo.cc)
- [elements/analysis/ipsumdumpinfo.hh](elements/analysis/ipsumdumpinfo.hh)
- [elements/analysis/toipsumdump.cc](elements/analysis/toipsumdump.cc)
- [elements/analysis/toipsumdump.hh](elements/analysis/toipsumdump.hh)
- [elements/grid/dsdvroutetable.cc](elements/grid/dsdvroutetable.cc)
- [elements/grid/dsdvroutetable.hh](elements/grid/dsdvroutetable.hh)
- [elements/grid/filterbyhops.hh](elements/grid/filterbyhops.hh)
- [elements/grid/floodinglocquerier.cc](elements/grid/floodinglocquerier.cc)
- [elements/grid/floodinglocquerier.hh](elements/grid/floodinglocquerier.hh)
- [elements/grid/grid.hh](elements/grid/grid.hh)
- [elements/grid/gridgenericrt.hh](elements/grid/gridgenericrt.hh)
- [elements/grid/gridlogger.hh](elements/grid/gridlogger.hh)
- [elements/grid/gridroutetable.cc](elements/grid/gridroutetable.cc)
- [elements/grid/gridroutetable.hh](elements/grid/gridroutetable.hh)
- [elements/grid/linkstat.cc](elements/grid/linkstat.cc)
- [elements/grid/linkstat.hh](elements/grid/linkstat.hh)
- [elements/grid/linktracker.cc](elements/grid/linktracker.cc)
- [elements/grid/linktracker.hh](elements/grid/linktracker.hh)
- [elements/grid/locqueryresponder.cc](elements/grid/locqueryresponder.cc)
- [elements/grid/locqueryresponder.hh](elements/grid/locqueryresponder.hh)
- [elements/grid/lookupgeogridroute.cc](elements/grid/lookupgeogridroute.cc)
- [elements/grid/lookupgeogridroute.hh](elements/grid/lookupgeogridroute.hh)
- [elements/grid/lookuplocalgridroute.cc](elements/grid/lookuplocalgridroute.cc)
- [elements/grid/lookuplocalgridroute.hh](elements/grid/lookuplocalgridroute.hh)
- [elements/grid/pingpong.cc](elements/grid/pingpong.cc)
- [elements/grid/pingpong.hh](elements/grid/pingpong.hh)
- [elements/grid/printgrid.cc](elements/grid/printgrid.cc)
- [elements/grid/printgrid.hh](elements/grid/printgrid.hh)
- [elements/grid/timeutils.hh](elements/grid/timeutils.hh)
- [elements/grid/updateroutes.cc](elements/grid/updateroutes.cc)
- [elements/grid/updateroutes.hh](elements/grid/updateroutes.hh)
- [elements/ip/ipclassifier.cc](elements/ip/ipclassifier.cc)
- [elements/ip/ipclassifier.hh](elements/ip/ipclassifier.hh)
- [elements/ip/ipfilter.cc](elements/ip/ipfilter.cc)
- [elements/ip/ipfilter.hh](elements/ip/ipfilter.hh)
- [elements/standard/classification.cc](elements/standard/classification.cc)
- [elements/standard/classification.hh](elements/standard/classification.hh)
- [elements/standard/classifier.cc](elements/standard/classifier.cc)
- [elements/standard/classifier.hh](elements/standard/classifier.hh)
- [tools/click-fastclassifier/click-fastclassifier.hh](tools/click-fastclassifier/click-fastclassifier.hh)
- [tools/click-fastclassifier/fc_classifier.cc](tools/click-fastclassifier/fc_classifier.cc)
- [tools/click-fastclassifier/fc_ipclassifier.cc](tools/click-fastclassifier/fc_ipclassifier.cc)

</details>



Element Libraries are collections of packet processing components in FastClick, each one grouping elements with related functionality. Understanding these libraries helps developers locate appropriate elements and compose them into effective router configurations. For information about how to develop custom elements, see [Development and Tools](#9).

## Overview of Element Libraries

FastClick organizes its elements into several main libraries, each focusing on specific functionality domains:

```mermaid
graph TD
    subgraph "FastClick Element Libraries"
        Standard["Standard Elements Library"]
        IP["IP Elements Library"]
        Analysis["Analysis Elements Library"]
        Grid["Grid Routing Elements Library"]
        Other["Other Specialized Libraries"]
    end

    Standard -->|"Basic processing"| IP
    Standard -->|"Provides foundation for"| Analysis
    Standard -->|"Supports"| Grid
    IP -->|"Can be analyzed by"| Analysis
    Grid -->|"Can utilize"| IP
```

Sources: [elements/standard/classifier.cc], [elements/ip/ipfilter.cc], [elements/analysis/fromipsumdump.cc], [elements/grid/dsdvroutetable.cc]

## Library Organization

Elements are organized in directories under the `elements/` folder, with each library having its own directory:

| Library | Directory | Purpose |
|---------|-----------|---------|
| Standard | elements/standard/ | Core packet processing |
| IP | elements/ip/ | IP packet handling |
| Analysis | elements/analysis/ | Traffic analysis and debugging |
| Grid | elements/grid/ | Geographic routing protocols |

Sources: [elements/standard/classifier.hh], [elements/ip/ipfilter.hh], [elements/analysis/fromipsumdump.hh], [elements/grid/dsdvroutetable.hh]

## Standard Elements Library

The Standard Elements library provides fundamental packet processing capabilities, forming the backbone of most Click configurations.

Key elements include:

- **Classifier**: Routes packets based on binary patterns
- **Classification**: Utilities for packet classification

Example usage:
```
Classifier(pattern1, pattern2, ...)
```

The Classifier uses a pattern-matching system where each pattern specifies offset/value/mask combinations to match against packet data.

Sources: [elements/standard/classifier.cc:82-175], [elements/standard/classification.cc:32-54]

## IP Elements Library

The IP Elements library focuses on IP packet processing, providing more sophisticated filtering than the basic Classifier by understanding IP-specific concepts.

Key elements include:

- **IPFilter**: Filters IP packets using tcpdump-like patterns
- **IPClassifier**: Classifies IP packets based on header fields

The IPFilter element supports tcpdump-style syntax:

```
IPFilter(allow src host 192.168.1.1, drop dst port 80, ...)
```

Types of patterns supported include:
- IP protocol types (`ip proto TCP`)
- Host addresses (`src host 192.168.1.1`)
- Network addresses (`dst net 10.0.0.0/8`)
- Port numbers (`tcp port 80`)
- TCP flags (`tcp flags S`)

Sources: [elements/ip/ipfilter.cc:158-175], [elements/ip/ipclassifier.hh:1-39]

## Analysis Elements Library

The Analysis Elements library provides tools for traffic analysis, debugging, and packet dumps.

Key elements include:

- **FromIPSummaryDump**: Reads packet descriptors from files and generates packets
- **ToIPSummaryDump**: Writes packet summaries to files in various formats
- **IPSummaryDumpInfo**: Shared infrastructure for summary dump elements

These elements are especially useful for offline analysis and debugging:

```
FromIPSummaryDump(filename, FIELDS "src dst proto", ...)
ToIPSummaryDump(filename, FIELDS "timestamp ip_src ip_dst", ...)
```

The summary dumps can include various fields like IP addresses, ports, protocols, payload checksums, and more. Both binary and text-based formats are supported.

Sources: [elements/analysis/fromipsumdump.cc:51-236], [elements/analysis/toipsumdump.cc:43-114], [elements/analysis/ipsumdumpinfo.cc:78-112]

## Grid Routing Elements Library

The Grid Routing Elements library implements geographic and mesh routing protocols for wireless networks.

Key elements include:

- **DSDVRouteTable**: Implements the Destination-Sequenced Distance-Vector routing protocol
- **GridRouteTable**: Provides a DSDV-like local routing mechanism
- **LinkStat**: Tracks per-link delivery rates
- **LookupLocalGridRoute**: Routes packets using a local routing table

```mermaid
graph TD
    subgraph "Grid Routing Components"
        DSDV["DSDVRouteTable"]
        GridRT["GridRouteTable"]
        LinkStat["LinkStat"]
        Lookup["LookupLocalGridRoute"]
    end

    LinkStat -->|"Provides metrics to"| DSDV
    LinkStat -->|"Provides metrics to"| GridRT
    DSDV -->|"Consulted by"| Lookup
    GridRT -->|"Consulted by"| Lookup
    
    Lookup -->|"Routes packets"| Output["Network"]
```

The Grid elements implement wireless mesh routing with geographic awareness, supporting location-based services and mobile ad-hoc networks.

Sources: [elements/grid/dsdvroutetable.cc:169-213], [elements/grid/gridroutetable.cc:61-72], [elements/grid/linkstat.cc:30-55], [elements/grid/lookuplocalgridroute.cc:40-72]

## Element Registration and Dependency Management

Elements in FastClick are registered and loaded dynamically using macros in their implementation files:

- **EXPORT_ELEMENT**: Registers an element with the system
- **ELEMENT_REQUIRES**: Specifies dependencies required by the element

For example, in the FromIPSummaryDump element:
```cpp
ELEMENT_REQUIRES(userlevel IPSummaryDumpInfo)
EXPORT_ELEMENT(FromIPSummaryDump)
```

This system allows for modular compilation and loading, ensuring that elements are only loaded when their dependencies are available.

Sources: [elements/analysis/fromipsumdump.cc:933-936], [elements/analysis/toipsumdump.cc:333-334]

## Element Class Hierarchy

Elements within libraries typically inherit from the base `Element` class or specialized subclasses like `BatchElement`.

```mermaid
graph TD
    Element["Element (Base Class)"] --> BatchElement["BatchElement"]
    Element --> Analysis["Analysis Elements"]
    Element --> Grid["Grid Elements"]
    BatchElement --> IPelements["IP Elements"]
    BatchElement --> StandardElements["Some Standard Elements"]
    
    Analysis --> FromIPSD["FromIPSummaryDump"]
    Analysis --> ToIPSD["ToIPSummaryDump"]
    
    IPelements --> IPFilter["IPFilter"]
    IPelements --> IPClass["IPClassifier"]
    
    Grid --> DSDV["DSDVRouteTable"]
    Grid --> GridRT["GridRouteTable"]
    
    StandardElements --> Classifier["Classifier"]
```

This hierarchy allows for specialized functionality while maintaining a consistent API for packet handling.

Sources: [elements/ip/ipfilter.hh:158-175], [elements/standard/classifier.hh:1-20], [elements/analysis/fromipsumdump.hh:161-165]

## Creating Router Configurations with Multiple Libraries

Elements from different libraries can be connected to form a packet processing pipeline:

```mermaid
graph LR
    Input["Input"] --> Cl["Classifier\n(Standard)"]
    Cl -->|"IP packets"| IPF["IPFilter\n(IP)"]
    Cl -->|"Other packets"| Out2["Output 2"]
    IPF -->|"Matched packets"| ToIP["ToIPSummaryDump\n(Analysis)"]
    IPF -->|"Unmatched packets"| RT["DSDVRouteTable\n(Grid)"]
    RT --> Out1["Output 1"]
```

This example shows a configuration that:
1. Uses a Classifier to separate IP packets
2. Passes IP packets to an IPFilter for further filtering
3. Sends matched packets to ToIPSummaryDump for logging
4. Routes other packets using DSDVRouteTable

Such configurations demonstrate how elements from different libraries work together to implement complex router functionality.

Sources: [elements/standard/classifier.cc:20-37], [elements/ip/ipfilter.cc:158-175], [elements/grid/lookuplocalgridroute.cc:40-100]

## Conclusion

Element Libraries in FastClick provide a modular foundation for building custom packet processing systems. By understanding the available libraries and their components, developers can effectively combine elements to create sophisticated routers tailored to specific networking needs.

The consistent element interface allows components from different libraries to interoperate seamlessly, while the library organization helps developers quickly locate appropriate elements for their requirements.

---

