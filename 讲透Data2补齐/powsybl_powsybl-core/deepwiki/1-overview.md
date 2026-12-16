<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Country.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Country.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/Substations.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/Substations.java)
- [iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/MergeTest.java](iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/MergeTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java)
- [pom.xml](pom.xml)
- [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java](time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java)
- [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java](time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java)

</details>



## Purpose and Scope

PowSyBl Core is an open-source framework for building power-system-oriented software. The root Maven project is `powsybl-core`, currently version `7.5.0-SNAPSHOT`, and describes itself as “A framework to build power system oriented software.” [pom.xml:22-28]() This page introduces the project’s main areas at a high level; the linked child pages cover their details.

- For building and using the project, see [Getting Started](#1.1).
- For shared foundations such as commons, configuration, and reporting, see [Commons and Platform Services](#1.2).
- For time-series APIs and scripting, see [Time Series and Scripting](#1.3).

Sources: [pom.xml:22-28]()

## Project Structure

The root POM aggregates modules spanning network modeling, shared utilities, data exchange, computation, analysis APIs, time series, and command-line tooling. Examples include `iidm`, `commons`, `cgmes`, `ucte`, `loadflow`, `computation`, `time-series`, and `tools`. [pom.xml:51-89]() The project targets Java 21. [pom.xml:91-93]()

**Diagram: Project areas mapped to root Maven modules**

```mermaid
flowchart TB
    ROOT["powsybl-core<br/>pom.xml"]
    MODEL["Network modeling<br/>iidm"]
    COMMONS["Shared foundations<br/>commons, math, config-classic"]
    EXCHANGE["Data exchange<br/>cgmes, ucte, matpower, psse, ieee-cdf"]
    ANALYSIS["Analysis and computation<br/>loadflow, contingency, security-analysis, computation"]
    DATA["Time series and scripting<br/>time-series, dsl, scripting"]
    TOOLS["Tools and distribution<br/>tools, distribution-core, itools-packager"]

    ROOT --> MODEL
    ROOT --> COMMONS
    ROOT --> EXCHANGE
    ROOT --> ANALYSIS
    ROOT --> DATA
    ROOT --> TOOLS
```

The diagram groups module names declared by the root POM into architectural areas; it is an orientation aid, not a dependency graph. [pom.xml:51-89]()

Sources: [pom.xml:51-89]()

## High-Level Architecture

The network model provides a common point of reference for parts of the codebase that exchange and analyze power-system data. For example, `NetworkImpl` implements `Network` and manages variants, subnetworks, listeners, and bus views. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:41-70]() The root project also includes converter, analysis, computation, and serialization-related modules, establishing the broader context in which the model is used. [pom.xml:51-89]()

**Diagram: System concepts mapped to code entities**

```mermaid
flowchart LR
    FORMAT["Grid data formats<br/>CGMES, UCTE, MATPOWER"]
    CONVERTER["Converter modules<br/>cgmes, ucte, matpower"]
    MODEL["Network model<br/>Network"]
    IMPLEMENTATION["Network implementation<br/>NetworkImpl"]
    COMPUTATION["Computation and analysis modules<br/>computation, loadflow, security-analysis"]
    EXCHANGE["CGMES export entity<br/>CgmesExport"]
    TIMESERIES["Time-series API entity<br/>TimeSeries"]

    FORMAT --> CONVERTER
    CONVERTER --> MODEL
    MODEL --> IMPLEMENTATION
    MODEL --> COMPUTATION
    MODEL --> EXCHANGE
    TIMESERIES -. "supporting data API" .-> COMPUTATION
```

The codebase names shown here are searchable module or type identifiers: the module set is declared in the root POM, `NetworkImpl` is the IIDM implementation, `CgmesExport` implements `Exporter`, and `TimeSeries` is an API interface. [pom.xml:51-89]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:41-70]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:49-50]() [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75]()

Sources: [pom.xml:51-89](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:41-70](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:49-50](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75]()

## Main Areas

### Network model and data exchange

The `iidm` module supplies the network-model area, while modules such as `cgmes`, `ucte`, `matpower`, `psse`, and `ieee-cdf` identify format-specific areas in the project. [pom.xml:51-89]() For an overview of the model itself, see [IIDM Network Model](#3); for formats and converter architecture, see [Data Exchange](#4).

Sources: [pom.xml:51-89]()

### Shared services, time series, and scripting

The root module list includes `commons`, `math`, `config-classic`, `time-series`, `dsl`, and `scripting`, alongside test-support modules. [pom.xml:58-89]() These provide foundations and supporting APIs used across the project; see [Commons and Platform Services](#1.2) and [Time Series and Scripting](#1.3) for details.

Sources: [pom.xml:58-89]()

### Computation and analysis

The project includes computation-related modules such as `computation` and `computation-local`, as well as analysis areas including `loadflow`, `security-analysis`, `sensitivity-analysis-api`, `shortcircuit-api`, and `dynamic-simulation`. [pom.xml:60-83]() Their individual APIs and relationships are covered in [Power System Analysis](#6).

Sources: [pom.xml:60-83]()

### Build and command-line tooling

The root POM aggregates `tools`, `distribution-core`, and `itools-packager` in addition to the framework’s libraries. [pom.xml:66-86]() For instructions on building, installing, and using the command-line tools, see [Getting Started](#1.1); for build organization, see [Build System](#7).

Sources: [pom.xml:66-86]()

---

