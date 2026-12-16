<!-- source: DeepWiki mcp.deepwiki.com · repo matsim-org/matsim-libs · page 1 MATSim Overview · fetched 2026-11-24 -->

# MATSim Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-coverage.yaml](.github/workflows/code-coverage.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-dtds.yaml](.github/workflows/deploy-dtds.yaml)
- [.github/workflows/deploy-on-pr-merge.yaml](.github/workflows/deploy-on-pr-merge.yaml)
- [.github/workflows/deploy-on-release-created.yaml](.github/workflows/deploy-on-release-created.yaml)
- [.github/workflows/deploy-weekly.yaml](.github/workflows/deploy-weekly.yaml)
- [.github/workflows/full-integration.yaml](.github/workflows/full-integration.yaml)
- [.github/workflows/verify-push.yaml](.github/workflows/verify-push.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [benchmark/pom.xml](benchmark/pom.xml)
- [codecov.yml](codecov.yml)
- [contribs/README.md](contribs/README.md)
- [contribs/accessibility/pom.xml](contribs/accessibility/pom.xml)
- [contribs/accidents/pom.xml](contribs/accidents/pom.xml)
- [contribs/analysis/pom.xml](contribs/analysis/pom.xml)
- [contribs/av/pom.xml](contribs/av/pom.xml)
- [contribs/av/src/main/java/org/matsim/contrib/av/flow/AvIncreasedCapacityModule.java](contribs/av/src/main/java/org/matsim/contrib/av/flow/AvIncreasedCapacityModule.java)
- [contribs/bicycle/pom.xml](contribs/bicycle/pom.xml)
- [contribs/cadytsIntegration/pom.xml](contribs/cadytsIntegration/pom.xml)
- [contribs/common/pom.xml](contribs/common/pom.xml)
- [contribs/drt/pom.xml](contribs/drt/pom.xml)
- [contribs/dvrp/pom.xml](contribs/dvrp/pom.xml)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/DvrpModeLimitedMaxSpeedTravelTimeModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/DvrpModeLimitedMaxSpeedTravelTimeModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/QSimFreeSpeedTravelTimeWithMaxSpeedLimit.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/QSimFreeSpeedTravelTimeWithMaxSpeedLimit.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/TravelTimeUtils.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/TravelTimeUtils.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java](contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java)
- [contribs/emissions/pom.xml](contribs/emissions/pom.xml)
- [contribs/ev/pom.xml](contribs/ev/pom.xml)
- [contribs/freight/pom.xml](contribs/freight/pom.xml)
- [contribs/hybridsim/pom.xml](contribs/hybridsim/pom.xml)
- [contribs/integration/pom.xml](contribs/integration/pom.xml)
- [contribs/locationchoice/pom.xml](contribs/locationchoice/pom.xml)
- [contribs/minibus/pom.xml](contribs/minibus/pom.xml)
- [contribs/multimodal/pom.xml](contribs/multimodal/pom.xml)
- [contribs/noise/pom.xml](contribs/noise/pom.xml)
- [contribs/otfvis/pom.xml](contribs/otfvis/pom.xml)
- [contribs/parking/pom.xml](contribs/parking/pom.xml)
- [contribs/pom.xml](contribs/pom.xml)
- [contribs/protobuf/pom.xml](contribs/protobuf/pom.xml)
- [contribs/pseudosimulation/pom.xml](contribs/pseudosimulation/pom.xml)
- [contribs/roadpricing/pom.xml](contribs/roadpricing/pom.xml)
- [contribs/sbb-extensions/src/test/java/ch/sbb/matsim/mobsim/qsim/pt/TestQSimModule.java](contribs/sbb-extensions/src/test/java/ch/sbb/matsim/mobsim/qsim/pt/TestQSimModule.java)
- [contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java](contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java)
- [contribs/signals/pom.xml](contribs/signals/pom.xml)
- [contribs/small-scale-traffic-generation/.gitignore](contribs/small-scale-traffic-generation/.gitignore)
- [contribs/small-scale-traffic-generation/README.md](contribs/small-scale-traffic-generation/README.md)
- [contribs/small-scale-traffic-generation/src/main/javadoc/overview.html](contribs/small-scale-traffic-generation/src/main/javadoc/overview.html)
- [contribs/sumo/README.md](contribs/sumo/README.md)
- [contribs/sumo/src/test/java/org/matsim/contrib/sumo/SumoNetworkHandlerTest.java](contribs/sumo/src/test/java/org/matsim/contrib/sumo/SumoNetworkHandlerTest.java)
- [contribs/sumo/src/test/resources/osm.net.xml](contribs/sumo/src/test/resources/osm.net.xml)
- [contribs/taxi/pom.xml](contribs/taxi/pom.xml)
- [contribs/vsp/pom.xml](contribs/vsp/pom.xml)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java)
- [contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java](contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java)
- [examples/pom.xml](examples/pom.xml)
- [matsim/pom.xml](matsim/pom.xml)
- [matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java](matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java](matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](matsim/src/main/java/org/matsim/core/controler/AbstractModule.java)
- [matsim/src/main/java/org/matsim/core/controler/Controler.java](matsim/src/main/java/org/matsim/core/controler/Controler.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java](matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerI.java](matsim/src/main/java/org/matsim/core/controler/ControlerI.java)
- [matsim/src/main/java/org/matsim/core/controler/Injector.java](matsim/src/main/java/org/matsim/core/controler/Injector.java)
- [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java](matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java)
- [matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java)
- [matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java)
- [matsim/src/test/java/org/matsim/core/controler/ControlerIT.java](matsim/src/test/java/org/matsim/core/controler/ControlerIT.java)
- [matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java](matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java)
- [matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java](matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java)
- [pom.xml](pom.xml)

</details>



MATSim (Multi-Agent Transport Simulation) is an open-source framework for implementing large-scale agent-based transport simulations. This page provides a high-level overview of the MATSim system, its architecture, and key components. For detailed installation instructions, see [Installation and Getting Started](#1.1).

## Purpose and Scope

MATSim provides a toolbox for running and implementing large-scale agent-based transport simulations. The framework consists of several modules which can be combined or used independently. The key features of MATSim include:

- Agent-based mobility simulation (traffic flow simulation)
- Demand modeling
- Iterative learning and replanning
- Extensive analysis and visualization capabilities
- Modular architecture with extensible components

Sources: [README.md:7-15](), [matsim/pom.xml:12-14]()

## System Architecture

MATSim follows a modular design with a core framework and extension modules. The system is designed around an evolutionary algorithm where agents iteratively improve their daily plans.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "MATSim Core"
        Config["Config System"]
        Controler["Controler\n(Main simulation orchestrator)"]
        QSim["QSim\n(Queue-based simulation)"]
        Events["EventsManager\n(Event handling)"]
        Scoring["ScoringFunction\n(Utility scoring)"]
        Router["TripRouter\n(Trip planning)"]
        
        Controler --> Config
        Controler --> QSim
        QSim --> Events
        Controler --> Scoring
        Controler --> Router
    end
    
    subgraph "Data Layer"
        Network["Network"]
        Population["Population/Agents"]
        Facilities["Facilities"]
        Vehicles["Vehicles"]
        TransitSchedule["Transit Schedule"]
        
        Network --> QSim
        Population --> QSim
        Facilities --> QSim
        Vehicles --> QSim
        TransitSchedule --> QSim
    end
    
    subgraph "Extension Modules (Contrib)"
        DRT["Demand Responsive Transport (DRT)"]
        Emissions["Emissions"]
        Accessibility["Accessibility"]
        Freight["Freight"]
        OTFVis["Visualization (OTFVis)"]
        
        DRT --> Controler
        Emissions --> Events
        Accessibility --> Controler
        Freight --> Controler
        OTFVis --> QSim
    end
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:62-67](), [matsim/pom.xml:12-14](), [contribs/pom.xml:11-12]()

### Core Components

1. **Controler**: The central component that orchestrates the entire simulation, including initialization, iterations, and output handling. It serves as the entry point for running simulations.

2. **Config**: The configuration system that defines all parameters for the simulation through a hierarchical structure of config groups.

3. **QSim**: The queue-based mobility simulation engine that handles the physical movement of agents through the network.

4. **Events**: The event system that captures all actions during simulation (e.g., vehicle movements, activity starts/ends) for analysis.

5. **Scoring**: The system that evaluates agent plans based on utility functions.

6. **Router**: The component responsible for calculating routes for agents' trips.

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:62-67](), [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java:53-101]()

## Simulation Lifecycle

MATSim operates as an iterative learning process where agents repeatedly try to find the optimal travel plans. The simulation follows a specific cycle:

```mermaid
flowchart TD
    subgraph "Initialization"
        Config["Load Configuration"]
        Network["Load Network"]
        Population["Load Population"]
        PrepareForSim["Prepare For Simulation\n(Route calculation, etc.)"]
        
        Config --> Network
        Config --> Population
        Network --> PrepareForSim
        Population --> PrepareForSim
    end
    
    subgraph "Iteration Loop"
        direction TB
        Replanning["Replanning\n(Strategy selection & execution)"]
        MobSim["Mobility Simulation\n(QSim)"]
        Scoring["Scoring\n(Plan evaluation)"]
        Analysis["Analysis\n(Statistics, visualization)"]
        
        Replanning --> MobSim
        MobSim --> Scoring
        Scoring --> Analysis
        Analysis --> Replanning
    end
    
    subgraph "Output"
        Events["Events Files"]
        Plans["Plans"]
        Stats["Statistics"]
        Visualizations["Visualizations"]
    end
    
    PrepareForSim --> Replanning
    Analysis --> Events
    Analysis --> Plans
    Analysis --> Stats
    Analysis --> Visualizations
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-260](), [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:116-140]()

### Key Phases

1. **Initialization**: Loading configuration and input files, preparing the network and population for simulation.

2. **Iteration Loop**: The core of the simulation consisting of:
   - **Replanning**: Agents select and execute strategies to modify their plans
   - **Mobility Simulation**: Executes the physical movement of agents through the network
   - **Scoring**: Evaluates the executed plans based on utility functions
   - **Analysis**: Collects statistics and prepares visualizations

3. **Output**: Generation of output files including events, plans, and statistics.

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-260](), [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:116-140]()

## Extension System (Contrib Modules)

MATSim's functionality can be extended through contrib modules that add specialized capabilities. The extension system follows a plugin architecture where modules can be added to the core simulation.

```mermaid
graph TD
    subgraph "Core"
        Controler["Controler"]
        AbstractModule["AbstractModule"]
        AbstractQSimModule["AbstractQSimModule"]
        Injector["Injector System"]
        
        AbstractModule --> Controler
        AbstractQSimModule --> Controler
        Injector --> Controler
    end
    
    subgraph "Extension Mechanism"
        addOverridingModule["addOverridingModule()"]
        addQSimModule["addQSimModule()"]
        configureQSimComponents["configureQSimComponents()"]
        
        addOverridingModule --> AbstractModule
        addQSimModule --> AbstractQSimModule
        configureQSimComponents --> Controler
    end
    
    subgraph "Contrib Modules"
        DRT["Demand Responsive Transport"]
        Emissions["Emissions Analysis"]
        Freight["Freight Transport"]
        Accessibility["Accessibility Analysis"]
        Noise["Noise Analysis"]
        
        DRT --> addOverridingModule
        Emissions --> addOverridingModule
        Freight --> addOverridingModule
        Accessibility --> addOverridingModule
        Noise --> addOverridingModule
    end
```

Sources: [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:62-76](), [contribs/pom.xml:11-12](), [matsim/src/main/java/org/matsim/core/controler/Controler.java:472-522]()

### Major Extension Modules

| Module | Purpose | Key Features |
|--------|---------|--------------|
| DRT | Demand Responsive Transport | Simulation of on-demand mobility services |
| Emissions | Environmental impact | Calculation of vehicle emissions and pollution |
| Accessibility | Location accessibility | Measures of accessibility to locations/services |
| Freight | Goods transport | Simulation of freight and logistics movements |
| Noise | Noise pollution | Calculation of traffic-related noise |
| Signals | Traffic signals | Simulation of traffic lights and signaling |
| EV | Electric vehicles | Simulation of electric vehicles, charging, etc. |
| Parking | Parking facilities | Simulation of parking search and occupancy |

Sources: [contribs/pom.xml:58-102](), [contribs/vsp/pom.xml:22-112]()

## Build System and Project Structure

MATSim uses Maven for build automation and dependency management. The project is organized into multiple modules:

```mermaid
graph TD
    Root["matsim-all"]
    Core["matsim\n(Core framework)"]
    Examples["examples\n(Example scenarios)"]
    Benchmark["benchmark\n(Performance testing)"]
    Contribs["contribs\n(Extension modules)"]
    
    Root --> Core
    Root --> Examples
    Root --> Benchmark
    Root --> Contribs
    
    subgraph "Contrib Modules"
        Accessibility["accessibility"]
        DRT["drt"]
        Emissions["emissions"]
        Freight["freight"]
        OTFVis["otfvis"]
        Dvrp["dvrp"]
        Other["...and many others"]
    end
    
    Contribs --> Accessibility
    Contribs --> DRT
    Contribs --> Emissions
    Contribs --> Freight
    Contribs --> OTFVis
    Contribs --> Dvrp
    Contribs --> Other
```

Sources: [pom.xml:9-14](), [matsim/pom.xml:1-14](), [contribs/pom.xml:8-14]()

### Project Modules

- **matsim**: The core framework containing the essential components
- **examples**: Example scenarios and data for tutorials and testing
- **benchmark**: Performance testing infrastructure
- **contribs**: Extension modules that provide additional functionality

The project follows a standardized Maven structure with source code in `src/main/java` and tests in `src/test/java`.

Sources: [pom.xml:9-14](), [matsim/pom.xml:1-14](), [contribs/pom.xml:8-14]()

## Running MATSim

MATSim can be run via command line or by embedding it in your own Java application. The primary entry point is the `Controler` class.

### Command Line Execution

```
java -Xmx2000m -cp matsim.jar org.matsim.run.Controler config.xml
```

### Programmatic Execution

```java
Config config = ConfigUtils.loadConfig("path/to/config.xml");
Scenario scenario = ScenarioUtils.loadScenario(config);
Controler controler = new Controler(scenario);
controler.run();
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:137-147](), [matsim/src/main/java/org/matsim/core/controler/Controler.java:159-174]()

## Key Abstractions and Concepts

### Agent-Based Modeling

MATSim uses an agent-based approach where individuals (agents) make independent decisions based on their own preferences and constraints. Each agent has plans that represent their daily activities and movements.

### Utility Maximization

Agents in MATSim try to maximize their utility (or minimize disutility) through an evolutionary process. Plans are scored based on utility functions, and better plans are more likely to be selected in future iterations.

### Event-Driven Architecture

The simulation operates on an event-driven architecture. Events (like activity starts, link entries, etc.) are generated during the simulation and can be processed by registered event handlers.

### Dependency Injection

MATSim uses Google Guice for dependency injection, allowing for modular and extensible code design. This enables easier testing and swapping of components.

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:118-136](), [matsim/src/main/java/org/matsim/core/controler/Injector.java:52-162]()

## Configuration System

MATSim uses an XML-based configuration system with a hierarchical structure of config groups. The main configuration file (`config.xml`) defines simulation parameters, input files, and algorithm settings.

Example configuration components:

- **Global configuration**: Coordinate system, random seed, etc.
- **Network configuration**: Path to network file, etc.
- **Plans configuration**: Path to population file, activity types, etc.
- **Scoring configuration**: Utility parameters for activities and travel
- **Routing configuration**: Routing algorithm parameters
- **QSim configuration**: Physical simulation parameters
- **Controller configuration**: Iteration settings, output options, etc.

Configuration is handled by the `Config` class hierarchy and is accessed throughout the framework.

Sources: [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java:38-176]()

## Resources

- Project Website: [https://matsim.org/](https://matsim.org/)
- GitHub Repository: [https://github.com/matsim-org/matsim-libs](https://github.com/matsim-org/matsim-libs)
- Maven Repository: [https://repo.matsim.org/](https://repo.matsim.org/)
- Example Project: [https://github.com/matsim-org/matsim-example-project](https://github.com/matsim-org/matsim-example-project)
- Code Examples: [https://github.com/matsim-org/matsim-code-examples](https://github.com/matsim-org/matsim-code-examples)

Sources: [README.md:19-50]()

---

