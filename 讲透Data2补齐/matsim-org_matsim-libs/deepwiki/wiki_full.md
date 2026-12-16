# Page: MATSim Overview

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

# Page: Installation and Getting Started

# Installation and Getting Started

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
- [pom.xml](pom.xml)

</details>



This document provides instructions for installing MATSim and getting started with basic simulations. MATSim (Multi-Agent Transport Simulation) is a Java-based framework for implementing large-scale agent-based transport simulations.

## Prerequisites

Before installing MATSim, ensure your system meets the following requirements:

- **Java Development Kit (JDK)**: Version 21 or higher
- **Maven**: Version 3.8 or higher (for building from source)
- **Memory**: At least 4GB RAM, 8GB or more recommended for larger simulations
- **Disk Space**: At least 1GB for installation, more for simulation outputs
- **Operating System**: Windows, macOS, or Linux

## Installation Options

There are several ways to use MATSim depending on your needs:

### Option 1: Using MATSim as a Library in Your Maven Project

This is the recommended approach for developing custom MATSim applications.

1. Create a Maven project
2. Add the MATSim repository and dependencies to your `pom.xml`:

```xml
<repositories>
    <repository>
        <id>matsim</id>
        <url>https://repo.matsim.org/repository/matsim</url>
    </repository>
</repositories>

<dependencies>
    <dependency>
        <groupId>org.matsim</groupId>
        <artifactId>matsim</artifactId>
        <version>${matsim.version}</version>
    </dependency>
    <!-- Add optional contrib modules as needed -->
    <dependency>
        <groupId>org.matsim.contrib</groupId>
        <artifactId>drt</artifactId>
        <version>${matsim.version}</version>
    </dependency>
</dependencies>
```

For a complete example project structure, see the [matsim-example-project](https://github.com/matsim-org/matsim-example-project).

Sources: [pom.xml:48-65](), [pom.xml:62-65](), [README.md:16-20](), [README.md:47]()

### Option 2: Building from Source

If you need the latest features or want to contribute to MATSim:

1. Clone the repository:
   ```
   git clone https://github.com/matsim-org/matsim-libs.git
   ```

2. Build the project:
   ```
   cd matsim-libs
   mvn package -DskipTests
   ```

3. To install only the core:
   ```
   mvn install --also-make --projects matsim
   ```

Sources: [README.md:30-40]()

### Option 3: Downloading a Pre-built Release

For users who just want to run simulations without development:

1. Visit [https://repo.matsim.org/](https://repo.matsim.org/)
2. Download the latest release JAR file
3. Run using: `java -jar matsim-{version}-release.jar`

## MATSim Project Structure

Understanding MATSim's structure helps when developing custom simulations:

```mermaid
graph TD
    subgraph "Project Structure"
        MATSimRoot["MATSim Root"]
        MATSimRoot --> CoreModule["matsim (Core)"]
        MATSimRoot --> ExamplesModule["examples"]
        MATSimRoot --> BenchmarkModule["benchmark"]
        MATSimRoot --> ContribModule["contribs (Extensions)"]
        
        CoreModule --> API["API"]
        CoreModule --> Core["Core Classes"]
        CoreModule --> Run["Run Classes"]
        
        ContribModule --> DRT["drt"]
        ContribModule --> Emissions["emissions"]
        ContribModule --> Accessibility["accessibility"]
        ContribModule --> Freight["freight"]
        ContribModule --> OtherContribs["30+ other contribs..."]
    end
```

Sources: [pom.xml:9-14](), [contribs/pom.xml:58-103](), [README.md:9-15]()

## Basic Simulation Workflow

MATSim simulations follow this general workflow:

```mermaid
flowchart TD
    subgraph "MATSim Simulation Workflow"
        direction TB
        ConfigFiles["Input Files\n(config.xml, network.xml, plans.xml, etc.)"] --> Config["Configuration\nLoad and validate settings"]
        Config --> Prepare["Preparation\nPrepareForSim"]
        Prepare --> Simulation["Simulation Loop\nIterations of mobility simulation,\nscoring, and replanning"]
        Simulation --> Output["Output\nEvents files, statistics,\nvisualization data"]
    end
```

Sources: [pom.xml:9-14](), [contribs/pom.xml:58-103](), [README.md:9-15]()

## Running Your First Simulation

Let's run a simple MATSim scenario:

### Step 1: Create a Basic MATSim Program

Create a Java class with a main method:

```java
import org.matsim.api.core.v01.Scenario;
import org.matsim.core.config.Config;
import org.matsim.core.config.ConfigUtils;
import org.matsim.core.controler.Controler;
import org.matsim.core.scenario.ScenarioUtils;
import org.matsim.examples.ExamplesUtils;

public class RunMatsim {
    public static void main(String[] args) {
        // Get a sample config file from examples
        String configPath = ExamplesUtils.getTestScenarioURL("equil").toString() + "config.xml";
        
        // Load the config file
        Config config = ConfigUtils.loadConfig(configPath);
        
        // Create a scenario from the config
        Scenario scenario = ScenarioUtils.loadScenario(config);
        
        // Create and run the simulation controller
        Controler controler = new Controler(scenario);
        controler.run();
    }
}
```

### Step 2: Run the Simulation

Run the Java application. The simulation will:
1. Load the configuration and input files
2. Create agents and their plans
3. Execute the simulation loop (multiple iterations)
4. Generate output files

### Step 3: Examine the Output

After running, check the `output` directory for:
- `events.xml.gz`: Contains all events that happened during the simulation
- `plans.xml.gz`: Contains the final plans for all agents
- `scorestats.txt`: Shows how plan scores evolved over iterations
- Various other statistics and visualization data

## Configuration Basics

MATSim uses XML configuration files to control simulation parameters. Here's a minimal example:

```xml
<?xml version="1.0" ?>
<!DOCTYPE config SYSTEM "http://www.matsim.org/files/dtd/config_v2.dtd">
<config>
    <module name="controler">
        <param name="outputDirectory" value="output" />
        <param name="firstIteration" value="0" />
        <param name="lastIteration" value="10" />
    </module>
    
    <module name="qsim">
        <param name="startTime" value="00:00:00" />
        <param name="endTime" value="30:00:00" />
    </module>
    
    <module name="planCalcScore">
        <!-- Scoring parameters here -->
    </module>
    
    <module name="strategy">
        <!-- Replanning strategies here -->
    </module>
</config>
```

The main configuration modules include:
- `controler`: General simulation settings
- `qsim`: Queue simulation parameters
- `planCalcScore`: Scoring function configuration
- `strategy`: Replanning strategies
- Various others for specific functionality

## Key Components of MATSim

To understand MATSim better, here are the main architectural components:

```mermaid
graph TD
    subgraph "MATSim Core Components"
        Controler["Controler\nMain simulation controller"]
        QSim["QSim Engine\nQueue-based simulation"]
        Events["EventsManager\nEvent handling"]
        Scoring["PlanCalcScore\nUtility scoring"]
        Replanning["Strategy\nReplanning"]
        Router["TripRouter\nRoute calculation"]
        
        Controler --> QSim
        Controler --> Scoring
        Controler --> Replanning
        QSim --> Events
        Replanning --> Router
    end
```

Sources: [matsim/pom.xml:81-82](), [pom.xml:26-40]()

### Controler

The central class that orchestrates the simulation. It manages the iteration loop, executes the mobility simulation, scoring, and replanning.

### QSim

The Queue Simulation engine simulates the physical movement of agents through the network.

### EventsManager

Handles all events generated during simulation (departures, arrivals, link entries, etc.).

### PlanCalcScore

Evaluates agent plans by assigning utility scores based on performed activities and trips.

### Strategy

Manages replanning operations like route optimization, time adjustment, and mode choice.

## Using Extension Modules (Contribs)

MATSim provides numerous extension modules for additional functionality:

| Module | Purpose |
|--------|---------|
| drt | Demand-responsive transport simulation |
| emissions | Calculate vehicle emissions |
| accessibility | Evaluate location accessibility |
| freight | Simulate goods transport |
| otfvis | Visualize simulation |
| dvrp | Dynamic vehicle routing |
| taxi | Taxi service simulation |

To use an extension, add it as a Maven dependency:

```xml
<dependency>
    <groupId>org.matsim.contrib</groupId>
    <artifactId>drt</artifactId>
    <version>${matsim.version}</version>
</dependency>
```

Then configure and add it to your code:

```java
// Example for DRT module
MultiModeDrtConfigGroup multiModeDrtConfig = ConfigUtils.addOrGetModule(config, MultiModeDrtConfigGroup.class);
// Configure DRT parameters...

// In your controler setup
Controler controler = new Controler(scenario);
controler.addOverridingModule(new MultiModeDrtModule());
controler.configureQSimComponents(DvrpQSimComponents.activateAllModes(multiModeDrtConfig));
```

Sources: [contribs/pom.xml:58-103](), [contribs/README.md:10-53]()

## Next Steps

After getting familiar with basic MATSim functionality, you might want to:

1. Learn more about the [Core Architecture](#2) to understand how MATSim works internally
2. Explore [Agent Planning and Trip Routing](#2.4) to customize how agents make decisions
3. Try out different [Extension Modules](#3) for specialized simulations
4. Learn about [Performance Optimization](#5.2) for large-scale scenarios

## Troubleshooting

Common issues and solutions:

- **OutOfMemoryError**: Increase Java heap space with `-Xmx` flag, e.g., `java -Xmx8g -jar ...`
- **Long Execution Times**: Reduce the number of iterations or agent population for faster results
- **Unexpected Behavior**: Check if the network and plans files are compatible and correctly formatted
- **Extension Compatibility**: Ensure you're using extensions compatible with your MATSim version

## Resources

- Official website: [https://www.matsim.org/](https://www.matsim.org/)
- GitHub repository: [https://github.com/matsim-org/matsim-libs](https://github.com/matsim-org/matsim-libs)
- Example projects: [https://github.com/matsim-org/matsim-example-project](https://github.com/matsim-org/matsim-example-project)
- Code examples: [https://github.com/matsim-org/matsim-code-examples](https://github.com/matsim-org/matsim-code-examples)
- Maven repository: [https://repo.matsim.org/](https://repo.matsim.org/)

Sources: [README.md:19-49]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java](contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java)
- [contribs/hybridsim/.gitignore](contribs/hybridsim/.gitignore)
- [contribs/hybridsim/README.md](contribs/hybridsim/README.md)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java)
- [contribs/hybridsim/src/main/proto/hybridsim.proto](contribs/hybridsim/src/main/proto/hybridsim.proto)
- [contribs/hybridsim/src/main/resources/corridor_geo.xml](contribs/hybridsim/src/main/resources/corridor_geo.xml)
- [contribs/hybridsim/src/main/resources/corridor_ini.xml](contribs/hybridsim/src/main/resources/corridor_ini.xml)
- [contribs/protobuf/README.md](contribs/protobuf/README.md)
- [contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java](contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java)
- [contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java](contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java](matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java](matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java)
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](matsim/src/main/java/org/matsim/core/controler/AbstractModule.java)
- [matsim/src/main/java/org/matsim/core/controler/Controler.java](matsim/src/main/java/org/matsim/core/controler/Controler.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java](matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerI.java](matsim/src/main/java/org/matsim/core/controler/ControlerI.java)
- [matsim/src/main/java/org/matsim/core/controler/Injector.java](matsim/src/main/java/org/matsim/core/controler/Injector.java)
- [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java](matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java)
- [matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java)
- [matsim/src/test/java/org/matsim/core/controler/ControlerIT.java](matsim/src/test/java/org/matsim/core/controler/ControlerIT.java)
- [matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java](matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java)
- [matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java](matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java)

</details>



This page provides an overview of the core architectural components of MATSim (Multi-Agent Transport Simulation). It covers the fundamental design patterns, key classes, and interactions that form the backbone of the MATSim simulation framework. For installation instructions and getting started, see [Installation and Getting Started](#1.1).

## Overview

MATSim's core architecture consists of several key components that work together to create a transportation simulation system:

```mermaid
flowchart TB
    subgraph "MATSim Core Architecture"
        direction TB
        Controler["Controler<br>(Simulation orchestrator)"]
        QSim["QSim<br>(Mobility simulation)"]
        Config["Configuration System"]
        Routing["Trip Routing"]
        Scoring["Scoring System"]
        Events["EventsManager<br>(Event handling)"]
        
        Controler --> Config
        Controler --> QSim
        Controler --> Routing
        Controler --> Scoring
        QSim --> Events
        
        subgraph "QSim Components"
            QNetwork["QNetwork"]
            QLinks["QLinkImpl/QLinkLanesImpl"]
            QNodes["QNodeImpl"]
            QueueBuffer["QueueWithBuffer"]
            
            QNetwork --- QLinks
            QNetwork --- QNodes
            QLinks --- QueueBuffer
        end
        
        QSim --- QNetwork
    end
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java]()), [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java]())

## The Controller: Simulation Orchestration

The `Controler` class is the central entry point for setting up and running MATSim simulations. It manages the entire simulation lifecycle, from initialization to execution of iterations to shutdown.

```mermaid
classDiagram
    class Controler {
        -Config config
        -Scenario scenario
        -Injector injector
        +run()
        +getEvents()
        +getScenario()
        +addOverridingModule()
        +addQSimModule()
    }
    
    class ControlerI {
        <<interface>>
        +run()
    }
    
    class MatsimServices {
        <<interface>>
        +getEvents()
        +getScenario()
        +getConfig()
    }
    
    Controler ..|> ControlerI
    Controler ..|> MatsimServices
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:68-523]())

Key responsibilities of the `Controler`:

1. **Configuration management**: Loads and manages the simulation configuration
2. **Dependency injection**: Sets up the Guice-based injection system for providing components
3. **Iteration management**: Executes simulation iterations (replanning, simulation, scoring)
4. **Extension points**: Provides hooks for extension via modules and listeners

The `Controler` uses a modular design pattern, allowing extensions through:

- `addOverridingModule()`: Add custom functionality via AbstractModule implementations
- `addQSimModule()`: Add custom QSim components
- `addControlerListener()`: Add listeners for iteration events

Example of the controller initialization from [matsim/src/main/java/org/matsim/core/controler/Controler.java:175-201]():

```
private Controler(final String configFileName, final Config config, Scenario scenario) {
    if (scenario != null) {
        // scenario already loaded (recommended):
        this.config = scenario.getConfig();
        this.config.addConfigConsistencyChecker(new ConfigConsistencyCheckerImpl());
    } else {
        if (configFileName == null) {
            // config should already be loaded:
            if (config == null) {
                throw new IllegalArgumentException("Either the config or the filename of a configfile must be set to initialize the Controler.");
            }
            this.config = config;
        } else {
            // else load config:
            this.config = ConfigUtils.loadConfig(configFileName);
        }
        this.config.addConfigConsistencyChecker(new ConfigConsistencyCheckerImpl());

        // load scenario:
        //scenario  = ScenarioUtils.createScenario(this.config);
        //ScenarioUtils.loadScenario(scenario) ;
    }
    // ...
}
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-259]())

## The Queue-Based Simulation Engine: QSim

The QSim (Queue-based Simulation) is MATSim's mobility simulation engine. It moves agents through the transportation network using a queue-based model. The QSim consists of several key components:

### QNetwork and Link/Node Structure

The QNetwork is composed of QLinks and QNodes that correspond to links and nodes in the transportation network:

```mermaid
classDiagram
    class QNetwork {
        +getNetsimLink()
        +getNetsimNode()
    }
    
    class QLinkI {
        <<interface>>
        +getToNode()
        +addFromUpstream()
        +isNotOfferingVehicle()
        +clearVehicles()
    }
    
    class AbstractQLink {
        -Link link
        -TransitQLink transitQLink
        +addParkedVehicle()
        +letVehicleArrive()
    }
    
    class QLinkImpl {
        -QLaneI qlane
        +doSimStep()
        +moveWaitToRoad()
    }
    
    class QLinkLanesImpl {
        -LinkedHashMap~Id, QLaneI~ laneQueues
        -List~QLaneI~ toNodeLaneQueues
        +doSimStep()
        +moveWaitToRoad()
    }
    
    class QNodeI {
        <<interface>>
        +moveNodes()
        +activateNode()
    }
    
    class QNodeImpl {
        -QLinkI[] inLinksArrayCache
        +moveNodes()
    }
    
    AbstractQLink ..|> QLinkI
    QLinkImpl --|> AbstractQLink
    QLinkLanesImpl --|> AbstractQLink
    QNodeImpl ..|> QNodeI
    
    QNetwork --> QLinkI
    QNetwork --> QNodeI
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java]())

### QueueWithBuffer: Traffic Flow Dynamics

The `QueueWithBuffer` class is the core component that implements traffic flow dynamics in MATSim. It represents lanes on links and manages vehicle movement according to queue-based principles:

```mermaid
classDiagram
    class QLaneI {
        <<interface>>
        +addFromUpstream()
        +isAcceptingFromUpstream()
        +isNotOfferingVehicle()
        +doSimStep()
    }
    
    class QueueWithBuffer {
        -VehicleQ~QVehicle~ vehQueue
        -Queue~Pair~QVehicle,Double~~ buffer
        -double flowCapacityPerTimeStep
        -double storageCapacity
        +moveQueueToBuffer()
        +addFromUpstream()
        +doSimStep()
        +calculateFlowCapacity()
        +calculateStorageCapacity()
    }
    
    QueueWithBuffer ..|> QLaneI
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:78-795]())

The QueueWithBuffer implements three traffic dynamics models, specified in the simulation configuration:

1. **Queue Model**: Simple first-in-first-out queue with capacity constraints
2. **Kinematic Waves**: More realistic traffic flow based on fundamental diagrams
3. **WithHoles** (deprecated): Earlier implementation of kinematic waves

Key elements of QueueWithBuffer:

- **Vehicle Queue**: Stores vehicles on the link
- **Buffer**: Represents vehicles ready to leave the link
- **Flow Capacity**: Maximum throughput of vehicles per time step
- **Storage Capacity**: Maximum number of vehicles that can be on the link

These parameters are calculated based on link properties and configuration settings ([matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:371-468]()):

```
private void calculateFlowCapacity() {
    // we need the flow capacity per sim-tick and multiplied with flowCapFactor
    flowCapacityPerTimeStep = unscaledFlowCapacity_s * context.qsimConfig.getTimeStepSize() * context.qsimConfig.getFlowCapFactor();
    inverseFlowCapacityPerTimeStep = 1.0 / flowCapacityPerTimeStep;

    // start with the base assumption, might be adjusted below depending on the traffic dynamics
    this.effectiveNumberOfLanesUsedInQsim = this.effectiveNumberOfLanes;
    this.maxInflowUsedInQsim = this.flowCapacityPerTimeStep;

    switch (context.qsimConfig.getTrafficDynamics()) {
        case queue:
        case withHoles:
            break;
        case kinematicWaves:
            // [implementation details for kinematic waves]
            break;
        default: throw new RuntimeException("The traffic dynamics "+context.qsimConfig.getTrafficDynamics()+" is not implemented yet.");
    }
}
```

The simulation step logic in QueueWithBuffer ([matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:564-580]()):

```
@Override
public final boolean doSimStep() {
    switch (context.qsimConfig.getTrafficDynamics()) {
        case queue:
            break;
        case withHoles:
            this.processArrivalOfHoles();
            break;
        case kinematicWaves:
            this.accumulatedInflowCap = Math.min(accumulatedInflowCap + maxInflowUsedInQsim, maxInflowUsedInQsim);
            this.processArrivalOfHoles();
            break;
        default: throw new RuntimeException("The traffic dynmics "+context.qsimConfig.getTrafficDynamics()+" is not implemented yet.");
    }
    this.moveQueueToBuffer();
    return true;
}
```

## Configuration System

MATSim's configuration system is organized around the `Config` class and various config groups. For QSim-related settings, the `QSimConfigGroup` contains parameters that control simulation behavior.

```mermaid
classDiagram
    class Config {
        +getModules()
        +checkConsistency()
    }
    
    class QSimConfigGroup {
        +TrafficDynamics trafficDynamics
        +LinkDynamics linkDynamics
        +double flowCapFactor
        +double storageCapFactor
        +double timeStepSize
        +boolean usingFastCapacityUpdate
        +setFlowCapFactor()
        +setTrafficDynamics()
        +setLinkDynamics()
    }
    
    class ConfigConsistencyCheckerImpl {
        +checkConsistency()
    }
    
    Config --> QSimConfigGroup
    Config --> ConfigConsistencyCheckerImpl
```

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:41-721]()), [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java]())

Key configuration parameters for QSim:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `trafficDynamics` | Traffic flow model (`queue`, `withHoles`, `kinematicWaves`) | `queue` |
| `linkDynamics` | Link behavior (`FIFO`, `PassingQ`, `SeepageQ`) | `FIFO` |
| `flowCapFactor` | Factor to scale link capacities | `1.0` |
| `storageCapFactor` | Factor to scale link storage capacities | `1.0` |
| `timeStepSize` | Simulation time step in seconds | `1.0` |
| `numberOfThreads` | Number of threads for parallel simulation | `1` |
| `usingFastCapacityUpdate` | Whether to use fast capacity update algorithm | `true` |

These parameters are used throughout the QSim engine to configure traffic behavior, most notably in the `QueueWithBuffer` class.

## Dependency Injection and Extension Mechanism

MATSim uses Google Guice for dependency injection, which enables modular extension of functionality. The system is built around `AbstractModule` subclasses that can be added to the `Controler`.

```mermaid
classDiagram
    class AbstractModule {
        +install()
        +configureQSimComponents()
        +addQSimModule()
        +addOverridingQSimModule()
        +addEventHandlerBinding()
        +addControlerListenerBinding()
    }
    
    class ControlerDefaultsModule {
        +install()
    }
    
    class Injector {
        +createInjector()
        +createMinimalMatsimInjector()
    }
    
    ControlerDefaultsModule --|> AbstractModule
    AbstractModule --> Injector
```

Sources: [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:76-277]()), [matsim/src/main/java/org/matsim/core/controler/Injector.java]()), [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java]())

The extension mechanism works by:
1. Creating custom modules that extend `AbstractModule`
2. Implementing the `install()` method to configure bindings
3. Adding the module to the `Controler` using `addOverridingModule()`

The default modules provided by `ControlerDefaultsModule` include:
- Event handling system
- Mobility simulation (QSim)
- Travel time calculation
- Scoring functions
- Trip routing
- Analytics modules

## The MATSim Iteration Loop

At the core of MATSim is an evolutionary algorithm that iteratively improves agent plans. The iteration loop is managed by the `Controler` and consists of four main phases:

```mermaid
flowchart TD
    Start["Initialize<br>(load config, scenario)"] --> Iteration
    
    subgraph "Iteration Loop"
        direction TB
        Iteration["Start Iteration"] --> Replanning
        Replanning["Replanning<br>(strategy selection, routing)"] --> Simulation
        Simulation["Mobility Simulation<br>(QSim execution)"] --> Scoring
        Scoring["Scoring<br>(evaluate executed plans)"] --> Analysis
        Analysis["Analysis<br>(collect statistics)"] --> NextIter["Next Iteration?"]
        NextIter -- "Yes" --> Replanning
        NextIter -- "No" --> End
    end
    
    End["Finalize<br>(save results)"]
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-259]()), [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java]()), [matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java]()), [matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java]())

1. **Replanning**: Some agents modify their plans using strategies like re-routing or time mutation
2. **Simulation**: The QSim executes all agent plans and generates events
3. **Scoring**: Plans are scored based on executed activities and travel
4. **Analysis**: Statistics are collected for monitoring convergence

The iteration loop continues until the maximum number of iterations is reached or another termination criterion is met.

## QSim Sequence Diagram

To understand how QSim operates within a single time step, here's a sequence diagram showing the interactions between key components:

```mermaid
sequenceDiagram
    participant C as Controler
    participant QS as QSim
    participant QN as QNetwork
    participant QL as QLinkImpl
    participant QB as QueueWithBuffer
    participant QNo as QNodeImpl
    participant E as EventsManager
    
    C->>QS: run()
    activate QS
    
    loop for each time step
        QS->>QN: doSimStep()
        
        QN->>QL: doSimStep()
        activate QL
        
        alt if insertingWaitingVehiclesBeforeDrivingVehicles
            QL->>QL: moveWaitToRoad()
            QL->>QB: addFromWait()
            QL->>QB: doSimStep()
        else
            QL->>QB: doSimStep()
            QL->>QL: moveWaitToRoad()
            QL->>QB: addFromWait()
        end
        
        QB->>QB: moveQueueToBuffer()
        
        QL-->>QN: return active status
        deactivate QL
        
        QN->>QNo: moveNodes()
        activate QNo
        
        QNo->>QB: getFirstVehicle()
        QB->>QNo: vehicle
        
        QNo->>E: processEvent(LinkLeaveEvent)
        QNo->>QB: popFirstVehicle()
        
        QNo->>QL: addFromUpstream()
        QL->>E: processEvent(LinkEnterEvent)
        
        QNo-->>QN: return active status
        deactivate QNo
    end
    
    QS-->>C: simulation complete
    deactivate QS
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/QSimTest.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java:135-156]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:255-309]())

This diagram shows how vehicles move through the network:
1. Links process vehicles moving along them
2. QueueWithBuffer moves vehicles from the queue to the buffer
3. Nodes move vehicles from outgoing link buffers to incoming links
4. Events are generated for vehicle movements
5. The active status of components determines if they need processing in the next time step

## Summary

MATSim's core architecture is designed around:

1. **Modularity**: Components can be extended or replaced
2. **Event-driven simulation**: Events capture and communicate state changes
3. **Queue-based traffic model**: Efficient representation of traffic flow
4. **Evolutionary optimization**: Iterative improvement of agent plans
5. **Configurability**: Extensive parameter system for simulation behavior

This architecture enables MATSim to simulate large-scale transportation systems with millions of agents while maintaining computational efficiency and allowing customization for various application domains.

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java]()), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java]()), [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java]()), [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java]())

---

# Page: Controler System

# Controler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/application/src/main/java/org/matsim/application/analysis/emissions/AirPollutionSpatialAggregation.java](contribs/application/src/main/java/org/matsim/application/analysis/emissions/AirPollutionSpatialAggregation.java)
- [contribs/application/src/main/java/org/matsim/application/analysis/traffic/LinkStats.java](contribs/application/src/main/java/org/matsim/application/analysis/traffic/LinkStats.java)
- [contribs/application/src/main/java/org/matsim/application/prepare/CreateLandUseShp.java](contribs/application/src/main/java/org/matsim/application/prepare/CreateLandUseShp.java)
- [contribs/application/src/main/java/org/matsim/application/prepare/population/CleanPopulation.java](contribs/application/src/main/java/org/matsim/application/prepare/population/CleanPopulation.java)
- [contribs/application/src/test/java/org/matsim/application/prepare/population/CloseTrajectoriesTest.java](contribs/application/src/test/java/org/matsim/application/prepare/population/CloseTrajectoriesTest.java)
- [contribs/application/test/input/org/matsim/application/prepare/population/persons.xml](contribs/application/test/input/org/matsim/application/prepare/population/persons.xml)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java](contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/events/EmissionEventsReader.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/events/EmissionEventsReader.java)
- [contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchAndEgressTimeEvaluator.java](contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchAndEgressTimeEvaluator.java)
- [contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchEvaluator.java](contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchEvaluator.java)
- [contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java](contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java)
- [contribs/signals/src/main/java/org/matsim/contrib/signals/events/SignalGroupStateChangedEventMapper.java](contribs/signals/src/main/java/org/matsim/contrib/signals/events/SignalGroupStateChangedEventMapper.java)
- [matsim/src/main/java/org/matsim/analysis/TransportPlanningMainModeIdentifier.java](matsim/src/main/java/org/matsim/analysis/TransportPlanningMainModeIdentifier.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonInitializedEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonInitializedEvent.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/handler/PersonInitializedEventHandler.java](matsim/src/main/java/org/matsim/api/core/v01/events/handler/PersonInitializedEventHandler.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java](matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java](matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](matsim/src/main/java/org/matsim/core/controler/AbstractModule.java)
- [matsim/src/main/java/org/matsim/core/controler/Controler.java](matsim/src/main/java/org/matsim/core/controler/Controler.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java](matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerI.java](matsim/src/main/java/org/matsim/core/controler/ControlerI.java)
- [matsim/src/main/java/org/matsim/core/controler/Injector.java](matsim/src/main/java/org/matsim/core/controler/Injector.java)
- [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java](matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForMobsim.java](matsim/src/main/java/org/matsim/core/controler/PrepareForMobsim.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForMobsimImpl.java](matsim/src/main/java/org/matsim/core/controler/PrepareForMobsimImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java](matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java)
- [matsim/src/main/java/org/matsim/core/events/EventsReaderJson.java](matsim/src/main/java/org/matsim/core/events/EventsReaderJson.java)
- [matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java](matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java)
- [matsim/src/main/java/org/matsim/core/events/MatsimEventsReader.java](matsim/src/main/java/org/matsim/core/events/MatsimEventsReader.java)
- [matsim/src/main/java/org/matsim/core/events/MatsimXmlEventsParser.java](matsim/src/main/java/org/matsim/core/events/MatsimXmlEventsParser.java)
- [matsim/src/main/java/org/matsim/core/mobsim/framework/PlanAgent.java](matsim/src/main/java/org/matsim/core/mobsim/framework/PlanAgent.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/HasModifiablePlan.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/HasModifiablePlan.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgent.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgent.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java)
- [matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java](matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java)
- [matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java)
- [matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java)
- [matsim/src/main/java/org/matsim/core/router/FallbackRoutingModule.java](matsim/src/main/java/org/matsim/core/router/FallbackRoutingModule.java)
- [matsim/src/main/java/org/matsim/core/router/FallbackRoutingModuleDefaultImpl.java](matsim/src/main/java/org/matsim/core/router/FallbackRoutingModuleDefaultImpl.java)
- [matsim/src/main/java/org/matsim/core/router/MainModeIdentifierImpl.java](matsim/src/main/java/org/matsim/core/router/MainModeIdentifierImpl.java)
- [matsim/src/main/java/org/matsim/core/router/PlanRouter.java](matsim/src/main/java/org/matsim/core/router/PlanRouter.java)
- [matsim/src/main/java/org/matsim/core/router/TripRouter.java](matsim/src/main/java/org/matsim/core/router/TripRouter.java)
- [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java](matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java)
- [matsim/src/main/java/org/matsim/core/trafficmonitoring/FreeSpeedTravelTime.java](matsim/src/main/java/org/matsim/core/trafficmonitoring/FreeSpeedTravelTime.java)
- [matsim/src/main/java/org/matsim/withinday/mobsim/WithinDayEngine.java](matsim/src/main/java/org/matsim/withinday/mobsim/WithinDayEngine.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/CurrentLegReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/CurrentLegReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/InitialReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/InitialReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/interfaces/WithinDayReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/interfaces/WithinDayReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditPlans.java](matsim/src/main/java/org/matsim/withinday/utils/EditPlans.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java](matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java](matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java)
- [matsim/src/test/java/org/matsim/core/controler/ControlerIT.java](matsim/src/test/java/org/matsim/core/controler/ControlerIT.java)
- [matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java](matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java)
- [matsim/src/test/java/org/matsim/core/controler/PrepareForSimImplTest.java](matsim/src/test/java/org/matsim/core/controler/PrepareForSimImplTest.java)
- [matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java](matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java)
- [matsim/src/test/java/org/matsim/core/events/CustomEventTest.java](matsim/src/test/java/org/matsim/core/events/CustomEventTest.java)
- [matsim/src/test/java/org/matsim/core/events/PersonInitializedEventTest.java](matsim/src/test/java/org/matsim/core/events/PersonInitializedEventTest.java)
- [matsim/src/test/java/org/matsim/core/events/algorithms/EventWriterJsonTest.java](matsim/src/test/java/org/matsim/core/events/algorithms/EventWriterJsonTest.java)
- [matsim/src/test/java/org/matsim/core/router/FallbackRoutingModuleTest.java](matsim/src/test/java/org/matsim/core/router/FallbackRoutingModuleTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java)
- [matsim/src/test/java/org/matsim/withinday/utils/ReplacePlanElementsTest.java](matsim/src/test/java/org/matsim/withinday/utils/ReplacePlanElementsTest.java)
- [matsim/test/input/org/matsim/core/network/NetworkChangeEventsParserWriterTest/testChangeEventsParserWriter/testNetworkChangeEvents.xml](matsim/test/input/org/matsim/core/network/NetworkChangeEventsParserWriterTest/testChangeEventsParserWriter/testNetworkChangeEvents.xml)

</details>



## Purpose and Scope

The Controler System is a central component of MATSim that orchestrates the entire simulation process. It serves as the primary entry point for running simulations and is responsible for:

1. Initializing and loading the configuration and scenario data
2. Setting up and managing the simulation lifecycle
3. Coordinating the execution of iterations
4. Handling replanning between iterations
5. Managing outputs and analyses

This document covers the core design, initialization, and execution flows of the Controler system. For information about the configuration system, see [Configuration System](#2.3), and for QSim Engine details, see [QSim Engine](#2.2).

## Architecture Overview

```mermaid
classDiagram
    class Controler {
        -Config config
        -Scenario scenario
        -Injector injector
        +run()
        +addOverridingModule()
        +setModules()
        +addControlerListener()
    }
    
    class PrepareForSimImpl {
        +run()
        -createAndAddVehiclesForEveryNetworkMode()
        -adaptOutdatedPlansForRoutingMode()
    }
    
    class ControlerListeners {
        StartupListener
        IterationStartsListener
        BeforeMobsimListener
        AfterMobsimListener
        IterationEndsListener
        ShutdownListener
    }
    
    class DumpDataAtEndImpl {
        +notifyShutdown()
        -dumpPlans()
        -dumpNetwork()
        -dumpConfig()
    }
    
    class AbstractModule {
        +install()
        +addControlerListenerBinding()
        +addEventHandlerBinding()
    }
    
    class Injector {
        +createInjector()
        +printInjector()
    }
    
    Controler --> PrepareForSimImpl : uses
    Controler --> ControlerListeners : manages
    Controler --> DumpDataAtEndImpl : uses for output
    Controler --> AbstractModule : configures with
    Controler --> Injector : creates
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java](), [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java](), [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java](), [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](), [matsim/src/main/java/org/matsim/core/controler/Injector.java]()

## Initialization and Configuration

The Controler serves as the main entry point for MATSim simulations. It can be initialized in several ways:

```java
// From a configuration file
Controler controler = new Controler("path/to/config.xml");

// From a Config object
Controler controler = new Controler(config);

// From a pre-loaded Scenario
Controler controler = new Controler(scenario);
```

During initialization, the Controler:
1. Loads the configuration (if not provided)
2. Creates or accepts a scenario
3. Sets up the dependency injection framework using Guice
4. Prepares the output directories

```mermaid
sequenceDiagram
    participant User
    participant Controler
    participant Config
    participant Scenario
    participant Injector
    
    User->>Controler: new Controler(input)
    alt input is configFile
        Controler->>Config: ConfigUtils.loadConfig(file)
    else input is config
        Controler->>Config: use provided config
    else input is scenario
        Controler->>Scenario: use provided scenario
        Controler->>Config: scenario.getConfig()
    end
    
    Controler->>Config: addConfigConsistencyChecker()
    Controler->>Controler: setup overrides
    
    User->>Controler: run()
    Controler->>Controler: createInjector()
    Controler->>Injector: createInjector(config, modules)
    Injector->>Controler: return injector
    
    Controler->>Injector: getInstance(ControlerI.class)
    Injector-->>Controler: return controlerInstance
    Controler->>Controler: controlerInstance.run()
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:159-201](), [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-260]()

## Dependency Injection System

The Controler uses Google Guice for dependency injection, which enables modular design and extensibility. The injection system is configured through `AbstractModule` classes that bind interfaces to implementations.

```mermaid
flowchart TD
    subgraph "Dependency Injection System"
        Controler["Controler"] --> createInjector["createInjector()"]
        createInjector --> StandardModules["Standard Modules"]
        createInjector --> OverrideModules["Override Modules"]
        
        StandardModules --> NewControlerModule["NewControlerModule"]
        StandardModules --> CoreListenersModule["ControlerDefaultCoreListenersModule"]
        StandardModules --> CustomModules["Custom Modules"]
        
        OverrideModules --> UserModules["User Modules"]
    end
    
    subgraph "Default Modules"
        ControlerDefaultsModule["ControlerDefaultsModule"] --> EventsManagerModule["EventsManagerModule"]
        ControlerDefaultsModule --> DefaultMobsimModule["DefaultMobsimModule"]
        ControlerDefaultsModule --> TravelTimeCalculatorModule["TravelTimeCalculatorModule"]
        ControlerDefaultsModule --> TravelDisutilityModule["TravelDisutilityModule"]
        ControlerDefaultsModule --> CharyparNagelScoringModule["CharyparNagelScoringFunctionModule"]
        ControlerDefaultsModule --> TripRouterModule["TripRouterModule"]
        ControlerDefaultsModule --> StrategyManagerModule["StrategyManagerModule"]
    end
    
    StandardModules --> ControlerDefaultsModule
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:208-241](), [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](), [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java]()

## Simulation Lifecycle

The simulation lifecycle is managed by the Controler, which coordinates various phases through a series of steps:

```mermaid
stateDiagram-v2
    [*] --> Startup
    Startup --> IterationStart
    IterationStart --> BeforeMobsim
    BeforeMobsim --> Mobsim
    Mobsim --> AfterMobsim
    AfterMobsim --> Scoring
    Scoring --> Replanning
    Replanning --> IterationEnd
    IterationEnd --> CheckIteration
    
    CheckIteration --> IterationStart: More iterations
    CheckIteration --> Shutdown: All iterations complete
    
    Shutdown --> [*]

    state BeforeMobsim {
        PrepareForSim --> PlanRouter
    }
    
    state Mobsim {
        QSim --> EventsProcessing
    }
    
    state Shutdown {
        WriteResults --> CleanupIterationFiles
    }
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-260]()

### Preparation Phase (PrepareForSim)

Before starting the simulation, the Controler runs the `PrepareForSimImpl` to ensure all necessary preparations are made:

1. Creates a simplified network for routing
2. Sets up activity facilities if needed
3. Creates and assigns vehicles to agents
4. Adapts plans to ensure routing modes are properly set
5. Calculates routes for all trips

```mermaid
flowchart TD
    PrepareForSim["PrepareForSimImpl.run()"] --> CreateNetwork["Create car-only network\nif needed"]
    CreateNetwork --> SetupFacilities["Setup activity facilities"]
    SetupFacilities --> LinkFacilities["Link facilities to network"]
    LinkFacilities --> CreateVehicles["Create and add vehicles\nfor every network mode"]
    CreateVehicles --> AdaptPlans["Adapt outdated plans\nfor routing mode"]
    AdaptPlans --> RunAlgorithms["Run prepare for sim algorithms"]
    RunAlgorithms --> CalculateRoutes["Calculate routes using\nPlanRouter and TripRouter"]
    CalculateRoutes --> LockScenario["Lock scenario components\nto prevent modifications"]
```

Sources: [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:116-216]()

### Iteration Execution

Each iteration consists of:

1. **Iteration Start**: Notifies listeners that a new iteration is starting
2. **Before Mobsim**: Final preparations before the mobility simulation
3. **Mobsim**: Running the mobility simulation (QSim)
4. **After Mobsim**: Processing after the mobility simulation
5. **Scoring**: Evaluating agent plans
6. **Replanning**: Modifying agent plans for the next iteration
7. **Iteration End**: Notifies listeners that an iteration has ended

## Core Components Managed by the Controler

### Trip Router

The TripRouter is responsible for calculating routes between origins and destinations:

```mermaid
classDiagram
    class TripRouter {
        -Map~String, RoutingModule~ routingModules
        -FallbackRoutingModule fallbackRoutingModule
        +calcRoute(mainMode, fromFacility, toFacility, departureTime, person, routingAttributes)
    }
    
    class RoutingModule {
        +calcRoute(routingRequest)
    }
    
    class PlanRouter {
        -TripRouter tripRouter
        +run(plan)
    }
    
    TripRouter --> RoutingModule : uses
    PlanRouter --> TripRouter : uses
```

Sources: [matsim/src/main/java/org/matsim/core/router/TripRouter.java:145-180](), [matsim/src/main/java/org/matsim/core/router/PlanRouter.java:73-97]()

### Events Handling

The Controler manages an EventsManager that handles event processing during simulation:

```mermaid
classDiagram
    class EventsManager {
        +processEvent(event)
        +addHandler(handler)
        +removeHandler(handler)
        +resetHandlers(iteration)
    }
    
    class EventsHandlingImpl {
        -EventsManager eventsManager
        +notifyIterationStarts(event)
        +notifyIterationEnds(event)
        -writeEventsToFile(events, filename)
    }
    
    class Event {
        +getTime()
        +getAttributes()
    }
    
    class EventHandler {
        +handleEvent(event)
    }
    
    EventsManager --> Event : processes
    EventsManager --> EventHandler : registers
    EventsHandlingImpl --> EventsManager : manages
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:327-373](), [matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java](), [matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java]()

### Output Generation

After simulation, the Controler generates outputs through `DumpDataAtEndImpl`:

```mermaid
flowchart TD
    DumpDataAtEnd["DumpDataAtEndImpl.notifyShutdown()"] --> DumpPlans["dumpPlans()"]
    DumpDataAtEnd --> DumpNetwork["dumpNetwork()"]
    DumpDataAtEnd --> DumpConfig["dumpConfig()"]
    DumpDataAtEnd --> DumpFacilities["dumpFacilities()"]
    DumpDataAtEnd --> DumpNetworkChangeEvents["dumpNetworkChangeEvents()"]
    DumpDataAtEnd --> DumpTransitSchedule["dumpTransitSchedule()"]
    DumpDataAtEnd --> DumpTransitVehicles["dumpTransitVehicles()"]
    DumpDataAtEnd --> DumpVehicles["dumpVehicles()"]
    DumpDataAtEnd --> DumpHouseholds["dumpHouseholds()"]
    DumpDataAtEnd --> DumpLanes["dumpLanes()"]
    DumpDataAtEnd --> DumpCounts["dumpCounts()"]
    DumpDataAtEnd --> DumpOutputEvents["dumpOutputEvents(iteration)"]
    DumpDataAtEnd --> DumpOutputTrips["dumpOutputTrips(iteration)"]
    DumpDataAtEnd --> DumpOutputLegs["dumpOutputLegs(iteration)"]
    DumpDataAtEnd --> DumpOutputActivities["dumpOutputActivities(iteration)"]
    DumpDataAtEnd --> DumpExperiencedPlans["dumpExperiencedPlans(iteration)"]
```

Sources: [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:115-140]()

## Agent Execution and Planning

The Controler manages agents during the simulation through various components:

```mermaid
classDiagram
    class PersonDriverAgentImpl {
        -BasicPlanAgentImpl basicAgentDelegate
        -PlanBasedDriverAgentImpl driverAgentDelegate
        +endLegAndComputeNextState()
        +endActivityAndComputeNextState()
    }
    
    class BasicPlanAgentImpl {
        -Plan plan
        -int currentPlanElementIndex
        -State state
        +getCurrentPlanElement()
        +getModifiablePlan()
    }
    
    class PopulationAgentSource {
        +insertAgentsIntoMobsim()
        -insertVehicles(person)
    }
    
    class WithinDayAgentUtils {
        +getModifiablePlan(agent)
        +getCurrentPlanElement(agent)
        +resetCaches(agent)
    }
    
    PersonDriverAgentImpl --> BasicPlanAgentImpl : delegates to
    PopulationAgentSource --> PersonDriverAgentImpl : creates
    WithinDayAgentUtils --> PersonDriverAgentImpl : provides utilities for
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java](), [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java](), [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java](), [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java]()

## Extensibility and Customization

The Controler can be extended and customized in several ways:

### Adding Modules and Listeners

```java
// Add an overriding module
controler.addOverridingModule(new AbstractModule() {
    @Override
    public void install() {
        // Custom bindings here
    }
});

// Add a controller listener
controler.addControlerListener(new MyControlerListener());

// Add a QSim module
controler.addQSimModule(new MyQSimModule());
```

### Customization Points

| Customization | Method | Purpose |
|---------------|--------|---------|
| Add controller listener | `addControlerListener()` | Respond to simulation lifecycle events |
| Add modules | `addOverridingModule()` | Override default implementations |
| Set scoring function | `setScoringFunctionFactory()` | Customize how plans are scored |
| Set QSim components | `configureQSimComponents()` | Customize mobility simulation |
| Set termination criterion | `setTerminationCriterion()` | Define custom simulation stopping conditions |

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:443-522](), [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:119-255]()

## Output Directory Structure

The Controler manages the output directory hierarchy through `OutputDirectoryHierarchy`:

```mermaid
flowchart TD
    OutputDir["OutputDirectory\n(base output folder)"] --> EventsFile["events.xml.gz\nevents.pb.gz\nevents.ndjson\n(event logs)"]
    OutputDir --> ConfigFile["config.xml\n(configuration)"]
    OutputDir --> NetworkFile["network.xml\n(network)"]
    OutputDir --> PopulationFile["plans.xml\n(agent plans)"]
    OutputDir --> IterDir["ITERS/\n(iteration outputs)"]
    
    IterDir --> Iter0["it.0/\n(first iteration)"]
    IterDir --> Iter1["it.1/\n(second iteration)"]
    IterDir --> IterN["it.N/\n(last iteration)"]
    
    Iter0 --> Iter0Events["events, trips, plans...\n(iteration outputs)"]
    Iter1 --> Iter1Events["events, trips, plans...\n(iteration outputs)"]
    IterN --> IterNEvents["events, trips, plans...\n(iteration outputs)"]
```

Sources: [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java](), [matsim/src/main/java/org/matsim/core/controler/Controler.java:73-105]()

## Complete Simulation Flow

```mermaid
sequenceDiagram
    participant User
    participant Controler
    participant PrepareForSim
    participant Listeners
    participant Mobsim
    participant OutputSystem
    
    User->>Controler: new Controler(input)
    User->>Controler: addOverridingModule(module)
    User->>Controler: run()
    
    Controler->>Controler: createInjector()
    Controler->>Listeners: notifyStartup()
    
    loop For each iteration
        Controler->>Listeners: notifyIterationStarts(iter)
        Controler->>PrepareForSim: run()
        PrepareForSim->>PrepareForSim: createAndAddVehiclesForEveryNetworkMode()
        PrepareForSim->>PrepareForSim: adaptOutdatedPlansForRoutingMode()
        PrepareForSim->>PrepareForSim: calculateAllRoutes()
        
        Controler->>Listeners: notifyBeforeMobsim(iter)
        Controler->>Mobsim: run()
        Mobsim->>Mobsim: simulate agents
        
        Controler->>Listeners: notifyAfterMobsim(iter)
        Controler->>Controler: scorePlans()
        Controler->>Controler: replanPlans()
        Controler->>Listeners: notifyIterationEnds(iter)
    end
    
    Controler->>Listeners: notifyShutdown()
    Controler->>OutputSystem: dumpData()
    OutputSystem->>OutputSystem: dumpPlans()
    OutputSystem->>OutputSystem: dumpNetwork()
    OutputSystem->>OutputSystem: dumpOutputEvents()
    OutputSystem->>OutputSystem: dumpOutputTrips()
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:246-260](), [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:116-216](), [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:115-140]()

## Common Use Cases

### Basic Simulation Setup

```java
// Load configuration
Config config = ConfigUtils.loadConfig("config.xml");

// Create controler
Controler controler = new Controler(config);

// Optional: Add custom modules
controler.addOverridingModule(new CustomModule());

// Run simulation
controler.run();
```

### Custom Scoring Function

```java
Controler controler = new Controler(config);
controler.setScoringFunctionFactory(new CustomScoringFunctionFactory());
controler.run();
```

### Adding Event Handlers

```java
Controler controler = new Controler(config);
controler.addOverridingModule(new AbstractModule() {
    @Override
    public void install() {
        addEventHandlerBinding().to(MyEventHandler.class);
    }
});
controler.run();
```

## Summary

The Controler System is the central orchestration component of MATSim that:

1. Manages the entire simulation lifecycle
2. Handles configuration, initialization, and dependency injection
3. Coordinates the iteration loop (prepare, simulation, scoring, replanning)
4. Manages output generation
5. Provides extension points for customization

By understanding the Controler System, users can effectively set up, run, and customize MATSim simulations to fit their particular needs.

---

# Page: QSim Engine

# QSim Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/hybridsim/.gitignore](contribs/hybridsim/.gitignore)
- [contribs/hybridsim/README.md](contribs/hybridsim/README.md)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java)
- [contribs/hybridsim/src/main/proto/hybridsim.proto](contribs/hybridsim/src/main/proto/hybridsim.proto)
- [contribs/hybridsim/src/main/resources/corridor_geo.xml](contribs/hybridsim/src/main/resources/corridor_geo.xml)
- [contribs/hybridsim/src/main/resources/corridor_ini.xml](contribs/hybridsim/src/main/resources/corridor_ini.xml)
- [contribs/protobuf/README.md](contribs/protobuf/README.md)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java)
- [contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java](contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java)
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java)

</details>



The QSim Engine is the core component of MATSim's mobility simulation system. It implements a queue-based traffic flow model that simulates vehicle movements on a transport network. This page covers the technical architecture and implementation details of the QSim engine, including its traffic dynamics models, vehicle movement logic, and configuration options.

## Overview

The QSim Engine implements a mesoscopic queue-based traffic simulation where traffic is represented as flows on links with capacity constraints rather than detailed vehicle-to-vehicle interactions. Key features include:

- Queue-based traffic dynamics on links with buffer system
- Flow capacity and storage capacity constraints
- Multiple traffic dynamics models (queue, withHoles, kinematicWaves)
- Support for various link dynamics (FIFO, passing, seepage)
- Configurable node transition logic for intersection handling

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:61-77]()

## Architecture

```mermaid
classDiagram
    class QNetwork {
        +Map~Id,QNodeI~ nodes
        +Map~Id,QLinkI~ links
    }
    
    class QNetworkFactory {
        <<interface>>
        +createNetsimLink()
        +createNetsimNode()
    }
    
    class QLinkI {
        <<interface>>
        +doSimStep()
        +isNotOfferingVehicle()
        +getAllVehicles()
    }
    
    class QNodeI {
        <<interface>>
        +doSimStep()
        +moveLink()
    }
    
    class QLaneI {
        <<interface>>
        +addFromUpstream()
        +isAcceptingFromUpstream()
        +doSimStep()
    }
    
    class AbstractQLink {
        +clearVehicles()
        +addParkedVehicle()
    }
    
    class QLinkImpl {
        -QLaneI qlane
        +doSimStep()
    }
    
    class QLinkLanesImpl {
        -Map~Id,QLaneI~ laneQueues
        +doSimStep()
    }
    
    class QNodeImpl {
        -QLinkI[] inLinksArrayCache
        +doSimStep()
    }
    
    class QueueWithBuffer {
        -VehicleQ~QVehicle~ vehQueue
        -Queue~Pair~ buffer
        -double flowCapacityPerTimeStep
        -double storageCapacity
        +doSimStep()
    }
    
    QNetworkFactory ..> QNetwork : creates
    QNetworkFactory ..> QLinkI : creates
    QNetworkFactory ..> QNodeI : creates
    QNetwork o-- QLinkI : contains
    QNetwork o-- QNodeI : contains
    QLinkI <|.. AbstractQLink : implements
    AbstractQLink <|-- QLinkImpl : extends
    AbstractQLink <|-- QLinkLanesImpl : extends
    QNodeI <|.. QNodeImpl : implements
    QLinkImpl o-- QLaneI : has
    QLinkLanesImpl o-- QLaneI : has many
    QLaneI <|.. QueueWithBuffer : implements
```

The QSim Engine is structured around several key interfaces and their implementations:

- **QNetwork**: The network consisting of QNodes and QLinks
- **QNetworkFactory**: Creates nodes and links for the simulation
- **QLinkI**: Interface for links in the network
- **QNodeI**: Interface for nodes in the network
- **QLaneI**: Interface for lanes within links
- **QueueWithBuffer**: Main implementation of QLaneI that implements queue-based traffic dynamics

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java:41-67]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java:56-78]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java:38-103]()

## Queue-Based Traffic Model

The core traffic model is implemented in `QueueWithBuffer`, which represents a lane with a queue of vehicles.

```mermaid
flowchart LR
    subgraph "Link Structure"
        direction LR
        A["Link Start"] --> B["Vehicle Queue\n(Moving Vehicles)"]
        B --> C["Buffer\n(Vehicles ready to leave)"]
        C --> D["Link End"]
    end
```

### Main Components of a Link

1. **Vehicle Queue (`vehQueue`)**: 
   - Stores vehicles that are moving along the link
   - Vehicles travel based on free-flow speed
   - Default implementation is FIFO, but can be customized

2. **Buffer (`buffer`)**: 
   - Stores vehicles that have completed their travel time on the link
   - Ready to leave the link in the next time steps
   - Vehicles leave the buffer based on flow capacity constraints

3. **Flow Capacity**:
   - Determines how many vehicles can leave a link per time step
   - Calculated as: `flowCapacityPerTimeStep = unscaledFlowCapacity_s * timeStepSize * flowCapFactor`
   - Flow capacity can accumulate fractionally over time steps

4. **Storage Capacity**:
   - Limits the total number of vehicles on a link
   - Based on link length, number of lanes, and effective cell size
   - Calculated as: `storageCapacity = length * effectiveNumberOfLanes / effectiveCellSize * storageCapFactor`

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:144-178]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:470-549]()

### Traffic Dynamics Models

The QSim Engine supports three traffic dynamics models:

1. **queue**: 
   - Simple queue model without backward congestion effects
   - When a link is full, no more vehicles can enter
   - Congestion at the link exit doesn't affect upstream vehicles until the link is completely full

2. **withHoles**:
   - Implements backward-traveling gaps ("holes")
   - When vehicles leave a link, a "hole" travels upstream at a defined speed
   - Vehicles can only enter a link when a hole reaches the entrance
   - Better models congestion shockwaves

3. **kinematicWaves**:
   - Enhanced version of withHoles
   - Adds inflow capacity constraints based on the fundamental diagram
   - Most realistic representation of traffic flow dynamics

Sources: 
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:461-466]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:565-588]()

### Vehicle Movement Process

The core simulation step in `QueueWithBuffer` consists of:

1. **moveQueueToBuffer()**: 
   - Checks vehicles at the front of the queue
   - If they've completed their travel time, moves them to the buffer
   - Considers flow capacity constraints

2. **addFromUpstream()**: 
   - Adds vehicles to the link from upstream
   - Sets earliest link exit time based on free-flow travel time
   - Updates storage capacity usage

3. **Flow and Storage Capacity Update**:
   - Updates available flow capacity for each time step
   - Can use "fast capacity update" mode for performance
   - Maintains tracking of storage capacity usage

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:255-310]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:590-643]()

## Node Implementation

Nodes in the QSim Engine control how vehicles move from one link to another. The `QNodeImpl` class implements this logic.

```mermaid
flowchart TB
    subgraph "Node Processing"
        direction TB
        A["Check incoming links\nfor vehicles in buffer"] --> B["Select link based on\ncapacity and random factor"]
        B --> C["Try to move vehicles\nfrom selected link"]
        C --> D["Check if next link\naccepts vehicle"]
        D -->|Yes| E["Move vehicle\nto next link"]
        D -->|No| F["Stop processing\ncurrent link"]
    end
```

### Node Transition Logic

The node transition logic determines how vehicles move through intersections:

1. **emptyBufferAfterBufferRandomDistribution_dontBlockNode**:
   - Randomly selects incoming links based on their capacity
   - Processes all vehicles from each selected link's buffer
   - Continues operating even when some outgoing links are full

2. **moveVehByVehRandomDistribution_dontBlockNode**:
   - Moves vehicles individually, randomly selecting from different incoming links
   - More granular and potentially more realistic

3. **moveVehByVehDeterministicPriorities_nodeBlockedWhenSingleOutlinkFull**:
   - Uses deterministic priorities for incoming links based on capacity
   - Blocks node when any outgoing link is full

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java:96-113]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java:200-273]()

## Simulation Step

During each simulation time step, the QSim Engine processes nodes and links:

```mermaid
flowchart TD
    A["Start Time Step"] --> B["Process Links\n(initBeforeSimStep)"]
    B --> C["Process Nodes\n(doSimStep)"]
    C --> D["Process Links\n(doSimStep)"]
    D --> E["End Time Step"]
    
    subgraph "Link Processing (doSimStep)"
        L1["Process arrival of holes\n(if using withHoles/kinematicWaves)"]
        L2["Move vehicles from queue to buffer\n(moveQueueToBuffer)"]
        L3["Move waiting vehicles to queue\n(moveWaitToRoad)"]
    end
    
    D --> L1
    L1 --> L2
    L2 --> L3
```

The simulation process follows these key steps:

1. Initialize link attributes before the time step
2. Process nodes to move vehicles between links
3. Process links to move vehicles along the links
4. At the end of each time step, links are marked active or inactive based on activity

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java:134-147]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:564-580]()

## Configuration Options

The QSim Engine can be configured through the `QSimConfigGroup` with these key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `flowCapFactor` | Scales the flow capacity of links | 1.0 |
| `storageCapFactor` | Scales the storage capacity of links | 1.0 |
| `timeStepSize` | Simulation time step in seconds | 1.0 |
| `trafficDynamics` | Traffic model (queue, withHoles, kinematicWaves) | queue |
| `linkDynamics` | Link model (FIFO, PassingQ, SeepageQ) | FIFO |
| `nodeTransitionLogic` | How vehicles move through nodes | emptyBufferAfterBufferRandomDistribution_dontBlockNode |
| `stuckTime` | Time after which a non-moving vehicle is considered stuck | 10.0 |
| `removeStuckVehicles` | Whether to remove stuck vehicles | false |
| `usingFastCapacityUpdate` | Performance optimization for flow capacity | true |

### Fast Capacity Update

The fast capacity update mode is a performance optimization that changes how flow capacity is tracked:

- When enabled, flow capacity is updated only when a vehicle tries to enter the buffer
- This reduces computational overhead, especially for links with little activity
- Provides approximately 15-20% performance improvement

Sources: 
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:83-106]()
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:461-466]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:326-352]()

## Event Generation

The QSim Engine generates events as vehicles move through the network, which can be processed by registered event handlers:

- `LinkEnterEvent`: When a vehicle enters a link
- `LinkLeaveEvent`: When a vehicle leaves a link
- `VehicleEntersTrafficEvent`: When a vehicle enters the traffic simulation
- `VehicleLeavesTrafficEvent`: When a vehicle leaves the traffic simulation
- `PersonStuckEvent`: When a vehicle is stuck and cannot move

These events are crucial for various analysis purposes including travel time calculation, scoring, emissions analysis, and visualization.

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java:169-186]()
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java:400-418]()

## Extensions and Special Cases

### Multi-Lane Support

The QSim Engine supports multi-lane links through the `QLinkLanesImpl` class:

- Multiple lanes can be defined per link
- Vehicles can be distributed across lanes
- Supports lane-specific flow capacities
- Useful for modeling lane restrictions and turn lanes

### Passing and Seepage

Different link dynamics provide additional capabilities:

- **PassingQ**: Allows faster vehicles to overtake slower ones
- **SeepageQ**: Models how certain modes (e.g., bicycles) can filter through congested traffic

Sources: 
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java:53-106]()
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:145-147]()

This page provides a technical overview of the QSim Engine in MATSim. For information about related components such as the Controler System that orchestrates the simulation, see [Controler System](#2.1).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/av/src/main/java/org/matsim/contrib/av/intermodal/RunTaxiPTIntermodalExample.java](contribs/av/src/main/java/org/matsim/contrib/av/intermodal/RunTaxiPTIntermodalExample.java)
- [contribs/av/src/main/java/org/matsim/contrib/av/robotaxi/run/RunRobotaxiExample.java](contribs/av/src/main/java/org/matsim/contrib/av/robotaxi/run/RunRobotaxiExample.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteUpdater.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteUpdater.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifier.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifier.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigs.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigs.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifierTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifierTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExampleIT.java](contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExampleIT.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/analysis/ExecutedScheduleCollector.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/analysis/ExecutedScheduleCollector.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/OneTaxiModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/OneTaxiModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/RunOneTaxiExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/RunOneTaxiExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxionetruck/RunOneTaxiOneTruckExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxionetruck/RunOneTaxiOneTruckExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/OneTruckModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/OneTruckModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/RunOneTruckExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/RunOneTruckExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/DvrpVehicleLookup.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/DvrpVehicleLookup.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetControlerListener.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetControlerListener.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/VehicleStartLinkToLastLinkUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/VehicleStartLinkToLastLinkUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModal.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModal.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModals.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModals.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/vrpagent/VrpAgentSourceQSimModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/vrpagent/VrpAgentSourceQSimModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/etaxi/run/MultiModeETaxiModule.java](contribs/taxi/src/main/java/org/matsim/contrib/etaxi/run/MultiModeETaxiModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiEventSequenceCollector.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiEventSequenceCollector.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiModeAnalysisModule.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiModeAnalysisModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/benchmark/RunTaxiBenchmark.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/benchmark/RunTaxiBenchmark.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/RunTaxiScenario.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/RunTaxiScenario.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/TaxiOptimizerTests.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/TaxiOptimizerTests.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/assignment/AssignmentTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/assignment/AssignmentTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/fifo/FifoTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/fifo/FifoTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/rules/RuleBasedTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/rules/RuleBasedTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/run/RunTaxiScenarioTestIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/run/RunTaxiScenarioTestIT.java)
- [matsim/src/main/java/org/matsim/analysis/CalcLegTimes.java](matsim/src/main/java/org/matsim/analysis/CalcLegTimes.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogram.java](matsim/src/main/java/org/matsim/analysis/LegHistogram.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogramChart.java](matsim/src/main/java/org/matsim/analysis/LegHistogramChart.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogramListener.java](matsim/src/main/java/org/matsim/analysis/LegHistogramListener.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogramModule.java](matsim/src/main/java/org/matsim/analysis/LegHistogramModule.java)
- [matsim/src/main/java/org/matsim/analysis/LegTimesControlerListener.java](matsim/src/main/java/org/matsim/analysis/LegTimesControlerListener.java)
- [matsim/src/main/java/org/matsim/analysis/LegTimesModule.java](matsim/src/main/java/org/matsim/analysis/LegTimesModule.java)
- [matsim/src/main/java/org/matsim/analysis/VolumesAnalyzerModule.java](matsim/src/main/java/org/matsim/analysis/VolumesAnalyzerModule.java)
- [matsim/src/main/java/org/matsim/core/config/Config.java](matsim/src/main/java/org/matsim/core/config/Config.java)
- [matsim/src/main/java/org/matsim/core/config/ConfigGroup.java](matsim/src/main/java/org/matsim/core/config/ConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/config/ConfigUtils.java](matsim/src/main/java/org/matsim/core/config/ConfigUtils.java)
- [matsim/src/main/java/org/matsim/core/config/groups/ControllerConfigGroup.java](matsim/src/main/java/org/matsim/core/config/groups/ControllerConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/controler/ControllerUtils.java](matsim/src/main/java/org/matsim/core/controler/ControllerUtils.java)
- [matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java](matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java)
- [matsim/src/main/java/org/matsim/counts/CountsControlerListener.java](matsim/src/main/java/org/matsim/counts/CountsControlerListener.java)
- [matsim/src/test/java/org/matsim/core/config/groups/ControllerConfigGroupTest.java](matsim/src/test/java/org/matsim/core/config/groups/ControllerConfigGroupTest.java)
- [matsim/src/test/java/org/matsim/counts/CountsControlerListenerTest.java](matsim/src/test/java/org/matsim/counts/CountsControlerListenerTest.java)

</details>



The MATSim Configuration System provides a flexible and extensible framework for configuring simulation parameters. This page explains how the configuration system is structured, how to use it effectively, and how to extend it for custom modules.

## Purpose and Overview

The configuration system serves as the backbone for controlling all aspects of a MATSim simulation. It provides:

- A consistent interface for accessing simulation parameters
- Type safety and validation for configuration values
- XML serialization and deserialization of configuration
- Extensibility for custom modules
- Command-line parameter overrides

The system is built around a hierarchical structure of configuration groups, each responsible for a specific aspect of the simulation.

## Core Components and Architecture

```mermaid
classDiagram
    class Config {
        -TreeMap~String, ConfigGroup~ modules
        +addCoreModules()
        +getModule(String name)
        +createModule(String name)
        +addModule(ConfigGroup module)
        +checkConsistency()
        +global()
        +controller()
        +network()
        +...other getters()
    }
    
    class ConfigGroup {
        -String name
        -TreeMap~String, String~ params
        -Map~String, Collection~ConfigGroup~~ parameterSetsPerType
        +getName()
        +addParam(String name, String value)
        +getValue(String name)
        +getParams()
        +createParameterSet(String type)
        +addParameterSet(ConfigGroup set)
        +checkConsistency(Config config)
    }
    
    class ReflectiveConfigGroup {
        +Parameter annotations
        +handleUnknownParam()
    }
    
    class CustomConfigGroup {
        +module-specific parameters
        +module-specific methods
    }
    
    Config "1" *-- "many" ConfigGroup : contains
    ConfigGroup <|-- ReflectiveConfigGroup : extends
    ReflectiveConfigGroup <|-- CustomConfigGroup : extends
    ConfigGroup "1" *-- "many" ConfigGroup : parameter sets
```

### Config Class

The `Config` class is the central container for all configuration settings. It:

- Maintains a map of named ConfigGroup objects
- Provides typed access methods to core configuration groups
- Handles consistency checking
- Manages ConfigGroup registration and retrieval

Sources: [matsim/src/main/java/org/matsim/core/config/Config.java:71-474](). 

### ConfigGroup Classes

ConfigGroup is the base class for all configuration groups. It:

- Stores parameters as key-value pairs
- Supports nested parameter sets
- Provides reflection-based parameter handling
- Implements consistency checking

Each config group represents a related set of configuration parameters, such as network settings, controller settings, or specialized module settings.

Sources: [matsim/src/main/java/org/matsim/core/config/ConfigGroup.java:45-674]().

### Parameter System

MATSim uses two mechanisms to store configuration parameters:

1. **Simple Parameters**: Key-value pairs stored in a ConfigGroup
2. **Parameter Sets**: Nested ConfigGroup objects that allow multiple instances of a parameter group

```mermaid
graph TD
    subgraph "Config"
        C["Config Object"]
    end
    
    subgraph "ConfigGroups"
        CG1["DrtConfigGroup"]
        CG2["TaxiConfigGroup"]
        CG3["NetworkConfigGroup"]
    end
    
    subgraph "Parameters"
        P1["mode = 'drt'"]
        P2["stopDuration = 60"]
        P3["vehiclesFile = 'path/to/file'"]
    end
    
    subgraph "Parameter Sets"
        PS1["DrtOptimizationConstraintsParams"]
        PS2["RebalancingParams"]
        PS3["DrtInsertionSearchParams"]
    end
    
    C --> CG1
    C --> CG2
    C --> CG3
    
    CG1 --> P1
    CG1 --> P2
    CG1 --> P3
    
    CG1 --> PS1
    CG1 --> PS2
    CG1 --> PS3
    
    PS1 --> PSP1["maxWaitTime = 1200"]
    PS1 --> PSP2["maxTravelTimeAlpha = 1.5"]
```

Parameter sets are extensively used in modules like DRT (Demand Responsive Transport) to group related parameters. They allow for more structured configuration and support having multiple instances of the same parameter type.

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:63-677]().

## Loading and Using Configuration

### Loading Configuration

MATSim provides several methods to load and create configuration:

```mermaid
graph TD
    Start["Start"] --> A["Using ConfigUtils"]
    A --> B1["createConfig()"]
    A --> B2["loadConfig(filename)"]
    A --> B3["loadConfig(filename, customModules...)"]
    A --> B4["loadConfig(args, customModules...)"]
    
    B1 --> C1["Empty Config with core modules"]
    B2 --> C2["Config from file with core modules"]
    B3 --> C3["Config from file with core + custom modules"]
    B4 --> C4["Config from file with command line overrides"]
    
    C1 --> D["Configure programmatically"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Use in simulation"]
```

The `ConfigUtils` class provides helper methods for loading and creating configuration objects:

```java
// Create an empty configuration with core modules
Config config = ConfigUtils.createConfig();

// Load configuration from a file
Config config = ConfigUtils.loadConfig("path/to/config.xml");

// Load with custom modules
Config config = ConfigUtils.loadConfig("path/to/config.xml", 
    new DrtConfigGroup(), new DvrpConfigGroup());

// Load with command line overrides
Config config = ConfigUtils.loadConfig(args, 
    new MultiModeTaxiConfigGroup(), new DvrpConfigGroup());
```

Sources: [matsim/src/main/java/org/matsim/core/config/ConfigUtils.java:41-342]().

### Accessing Configuration

The `Config` object provides typed access to core config groups:

```java
// Access core config groups
NetworkConfigGroup networkCfg = config.network();
ControllerConfigGroup controllerCfg = config.controller();
GlobalConfigGroup globalCfg = config.global();

// Access custom config groups
DrtConfigGroup drtCfg = ConfigUtils.addOrGetModule(config, DrtConfigGroup.class);
TaxiConfigGroup taxiCfg = TaxiConfigGroup.getSingleModeTaxiConfig(config);
```

For multi-modal setups, MATSim provides special "MultiMode" config groups that contain multiple configurations for the same module type:

```java
// Get multi-mode configuration
MultiModeDrtConfigGroup multiModeDrtCfg = MultiModeDrtConfigGroup.get(config);
Collection<DrtConfigGroup> drtConfigs = multiModeDrtCfg.getModalElements();
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java:37-90](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java:37-91]().

## Extending the Configuration System

Custom modules can extend the configuration system by creating new ConfigGroup classes. This is typically done for specialized simulation components like DRT, Taxi, or other extensions.

### Creating a Custom ConfigGroup

```mermaid
graph TD
    A["Identify configuration needs"] --> B["Create ConfigGroup class"]
    B --> C["Define parameters with @Parameter annotations"]
    C --> D["Implement getters/setters"]
    D --> E["Add parameter sets"]
    E --> F["Implement consistency checking"]
    F --> G["Register with Config"]
```

Here's an example based on how existing config groups are implemented:

```java
public class MyCustomConfigGroup extends ReflectiveConfigGroup {
    public static final String GROUP_NAME = "myCustomModule";
    
    @Parameter
    @Comment("Description of the parameter")
    private String parameterName = "defaultValue";
    
    // Constructor
    public MyCustomConfigGroup() {
        super(GROUP_NAME);
    }
    
    // Getter and setter
    public String getParameterName() {
        return parameterName;
    }
    
    public void setParameterName(String value) {
        this.parameterName = value;
    }
    
    // Parameter set handling
    @Override
    public ConfigGroup createParameterSet(String type) {
        if (type.equals(MyParameterSet.SET_NAME)) {
            return new MyParameterSet();
        }
        throw new IllegalArgumentException("Unsupported parameter set type: " + type);
    }
    
    // Consistency checking
    @Override
    protected void checkConsistency(Config config) {
        super.checkConsistency(config);
        // Add custom consistency checks
    }
}
```

### Parameter Annotations

The `ReflectiveConfigGroup` class provides a way to define parameters using annotations:

- `@Parameter` - Marks a field as a configuration parameter
- `@Comment` - Provides a description for the parameter
- `@NotBlank`, `@NotNull`, `@Positive` - Validation constraints

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:63-677](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java:49-194]().

## Modal Configuration Pattern

MATSim uses a special pattern for handling multiple configurations of the same type, especially for transportation modes. This is implemented through:

1. **Single-mode configuration**: `DrtConfigGroup`, `TaxiConfigGroup`, etc.
2. **Multi-mode container**: `MultiModeDrtConfigGroup`, `MultiModeTaxiConfigGroup`, etc.

```mermaid
graph TD
    A["Config"] --> B["MultiModeDrtConfigGroup"]
    B --> C1["DrtConfigGroup (mode='drt1')"]
    B --> C2["DrtConfigGroup (mode='drt2')"]
    B --> C3["DrtConfigGroup (mode='drt3')"]
    
    C1 --> D1["DrtOptimizationConstraintsParams"]
    C1 --> D2["RebalancingParams"]
    
    C2 --> E1["DrtOptimizationConstraintsParams"]
    C2 --> E2["RebalancingParams"]
```

The multi-mode pattern allows:
- Configuring multiple instances of the same mode type (e.g., multiple DRT services)
- Mode-specific parameters for each instance
- Common handling of different mode instances

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java:37-90](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java:37-91]().

## Configuration Module Registration

MATSim modules need to register their configuration groups with the main `Config` object to be recognized. This is typically done through constructors that take custom config groups as parameters:

```java
// Load with explicit module registration
Config config = ConfigUtils.loadConfig("path/to/config.xml", 
    new DrtConfigGroup(), new DvrpConfigGroup());

// Or programmatically
Config config = ConfigUtils.createConfig();
config.addModule(new DrtConfigGroup());
```

For multi-modal configuration, you typically use the specialized multi-mode config groups:

```java
Config config = ConfigUtils.loadConfig("path/to/config.xml", 
    new MultiModeDrtConfigGroup(), new DvrpConfigGroup());
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java:41-42](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java:34-36]().

## Consistency Checking

The configuration system includes mechanisms to check the consistency of configuration settings:

```mermaid
graph TD
    A["Config.checkConsistency()"] --> B["Call checkConsistency on each ConfigGroup"]
    B --> C["Run global consistency checkers"]
    
    D["ConfigGroup.checkConsistency(Config)"] --> E["Check parameter values"]
    D --> F["Check relationships between parameters"]
    D --> G["Call checkConsistency on parameter sets"]
```

Configuration groups implement `checkConsistency` methods to validate:
- Individual parameter values (e.g., ensuring numeric values are positive)
- Relationships between parameters (e.g., ensuring maxWaitTime >= stopDuration)
- Required parameters for specific modes

Examples of consistency checks:

```java
@Override
protected void checkConsistency(Config config) {
    super.checkConsistency(config);
    
    Verify.verify(getOperationalScheme() != OperationalScheme.stopbased || getTransitStopFile() != null,
            "transitStopFile must not be null when operationalScheme is " + OperationalScheme.stopbased);
            
    Verify.verify(getNumberOfThreads() <= Runtime.getRuntime().availableProcessors(),
            "numberOfThreads is higher than the number of logical cores available to JVM");
}
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:383-433](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java:171-179]().

## Example: DRT Configuration

Here's a detailed example of how the DRT module uses the configuration system:

```mermaid
graph TD
    subgraph "Config Hierarchy"
        Config --> MultiModeDrtConfigGroup
        MultiModeDrtConfigGroup --> DrtConfigGroup1["DrtConfigGroup (mode=drt1)"]
        MultiModeDrtConfigGroup --> DrtConfigGroup2["DrtConfigGroup (mode=drt2)"]
        
        DrtConfigGroup1 --> Params1["Basic parameters:<br>mode, stopDuration, etc."]
        DrtConfigGroup1 --> OptConstraints["DrtOptimizationConstraintsParams"]
        DrtConfigGroup1 --> Rebalancing["RebalancingParams"]
        DrtConfigGroup1 --> Insertion["DrtInsertionSearchParams"]
        DrtConfigGroup1 --> Fare["DrtFareParams"]
        
        OptConstraints --> Constraints["maxWaitTime<br>maxTravelTimeAlpha<br>maxTravelTimeBeta<br>etc."]
    end
```

The DRT configuration includes:

1. Basic parameters like mode name, operational scheme, stop duration
2. Nested parameter sets for:
   - Optimization constraints (wait times, travel times)
   - Rebalancing strategies
   - Vehicle insertion algorithms
   - Fare calculation

The DrtConfigGroup initializes these parameter sets in its constructor:

```java
private void initSingletonParameterSets(Supplier<DrtOptimizationConstraintsSet> constraintsSetSupplier) {
    //optimization constraints (mandatory)
    addDefinition(DrtOptimizationConstraintsParams.SET_NAME, 
            () -> new DrtOptimizationConstraintsParams(constraintsSetSupplier),
            () -> drtOptimizationConstraintsParams,
            params -> drtOptimizationConstraintsParams = (DrtOptimizationConstraintsParams) params);

    //rebalancing (optional)
    addDefinition(RebalancingParams.SET_NAME, RebalancingParams::new, 
            () -> rebalancingParams,
            params -> rebalancingParams = (RebalancingParams)params);
    
    //insertion search params (one of: extensive, selective, repeated selective)
    addDefinition(ExtensiveInsertionSearchParams.SET_NAME, ExtensiveInsertionSearchParams::new,
            () -> drtInsertionSearchParams,
            params -> drtInsertionSearchParams = (ExtensiveInsertionSearchParams)params);
    // ...other parameter set definitions
}
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:277-351]().

## Loading and Applying Configuration

The configuration loading flow typically follows this pattern:

```mermaid
graph TD
    A["ConfigUtils.loadConfig()"] --> B["Create Config with core modules"]
    B --> C["Add custom modules"]
    C --> D["Parse XML file"]
    D --> E["Check consistency"]
    E --> F["Use in simulation"]
```

For example, the DRT module uses this pattern:

```java
// Load configuration with custom modules
Config config = ConfigUtils.loadConfig(configUrl, 
    new MultiModeDrtConfigGroup(), new DvrpConfigGroup(), new OTFVisConfigGroup());

// Set additional parameters
config.controller().setLastIteration(lastIteration);

// Create controller with this config
Controler controler = DrtControlerCreator.createControler(config, otfvis);

// Run the simulation
controler.run();
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java:41-63]().

## Best Practices

### 1. Use Typed Access Methods

Instead of generic access:
```java
// Avoid this generic access
ConfigGroup cg = config.getModule("controller");
String value = cg.getValue("lastIteration");
```

Use typed methods:
```java
// Prefer typed access
int lastIteration = config.controller().getLastIteration();
```

### 2. Use Parameter Annotations

When creating custom config groups, use annotations for better documentation and validation:

```java
@Parameter
@Comment("Maximum passenger wait time in seconds")
@Positive
private double maxWaitTime = 600;
```

### 3. Implement Thorough Consistency Checks

Add comprehensive consistency checks to catch configuration errors early:

```java
@Override
protected void checkConsistency(Config config) {
    super.checkConsistency(config);
    
    // Check relationships between parameters
    Verify.verify(maxWaitTime >= stopDuration,
        "maxWaitTime must not be smaller than stopDuration");
}
```

### 4. Use Multi-Mode Pattern for Multiple Instances

When your module supports multiple modes or instances, use the multi-mode pattern:

```java
// Create multi-mode config group
MultiModeDrtConfigGroup multiModeDrtCfg = new MultiModeDrtConfigGroup();

// Create and configure individual mode configs
DrtConfigGroup drtCfg1 = new DrtConfigGroup();
drtCfg1.setMode("drt1");
// ... set other parameters

// Add to multi-mode container
multiModeDrtCfg.addParameterSet(drtCfg1);

// Add to main config
config.addModule(multiModeDrtCfg);
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java:37-90](), [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:383-433]().

## Summary

The MATSim Configuration System provides a flexible, extensible, and type-safe way to configure simulations. Key components include:

1. The central `Config` class as a container for all config groups
2. `ConfigGroup` classes for different aspects of the simulation
3. Parameter sets for structured nested configuration
4. Consistency checking mechanisms
5. XML serialization/deserialization
6. Multi-mode patterns for handling multiple instances of the same module type

By following the patterns and best practices shown in this document, you can effectively use and extend the configuration system for your own MATSim modules.

Sources: [matsim/src/main/java/org/matsim/core/config/Config.java:71-474](), [matsim/src/main/java/org/matsim/core/config/ConfigUtils.java:41-342](), [matsim/src/main/java/org/matsim/core/config/ConfigGroup.java:45-674](), [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:63-677]().

---

# Page: Agent Planning and Trip Routing

# Agent Planning and Trip Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/application/src/main/java/org/matsim/application/analysis/emissions/AirPollutionSpatialAggregation.java](contribs/application/src/main/java/org/matsim/application/analysis/emissions/AirPollutionSpatialAggregation.java)
- [contribs/application/src/main/java/org/matsim/application/analysis/traffic/LinkStats.java](contribs/application/src/main/java/org/matsim/application/analysis/traffic/LinkStats.java)
- [contribs/application/src/main/java/org/matsim/application/prepare/CreateLandUseShp.java](contribs/application/src/main/java/org/matsim/application/prepare/CreateLandUseShp.java)
- [contribs/application/src/main/java/org/matsim/application/prepare/population/CleanPopulation.java](contribs/application/src/main/java/org/matsim/application/prepare/population/CleanPopulation.java)
- [contribs/application/src/test/java/org/matsim/application/prepare/population/CloseTrajectoriesTest.java](contribs/application/src/test/java/org/matsim/application/prepare/population/CloseTrajectoriesTest.java)
- [contribs/application/test/input/org/matsim/application/prepare/population/persons.xml](contribs/application/test/input/org/matsim/application/prepare/population/persons.xml)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/events/EmissionEventsReader.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/events/EmissionEventsReader.java)
- [contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchAndEgressTimeEvaluator.java](contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchAndEgressTimeEvaluator.java)
- [contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchEvaluator.java](contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchEvaluator.java)
- [contribs/signals/src/main/java/org/matsim/contrib/signals/events/SignalGroupStateChangedEventMapper.java](contribs/signals/src/main/java/org/matsim/contrib/signals/events/SignalGroupStateChangedEventMapper.java)
- [matsim/src/main/java/org/matsim/analysis/TransportPlanningMainModeIdentifier.java](matsim/src/main/java/org/matsim/analysis/TransportPlanningMainModeIdentifier.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonInitializedEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonInitializedEvent.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/handler/PersonInitializedEventHandler.java](matsim/src/main/java/org/matsim/api/core/v01/events/handler/PersonInitializedEventHandler.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForMobsim.java](matsim/src/main/java/org/matsim/core/controler/PrepareForMobsim.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForMobsimImpl.java](matsim/src/main/java/org/matsim/core/controler/PrepareForMobsimImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java](matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java)
- [matsim/src/main/java/org/matsim/core/events/EventsReaderJson.java](matsim/src/main/java/org/matsim/core/events/EventsReaderJson.java)
- [matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java](matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java)
- [matsim/src/main/java/org/matsim/core/events/MatsimEventsReader.java](matsim/src/main/java/org/matsim/core/events/MatsimEventsReader.java)
- [matsim/src/main/java/org/matsim/core/events/MatsimXmlEventsParser.java](matsim/src/main/java/org/matsim/core/events/MatsimXmlEventsParser.java)
- [matsim/src/main/java/org/matsim/core/mobsim/framework/PlanAgent.java](matsim/src/main/java/org/matsim/core/mobsim/framework/PlanAgent.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/HasModifiablePlan.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/HasModifiablePlan.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgent.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgent.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java)
- [matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java](matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java)
- [matsim/src/main/java/org/matsim/core/router/FallbackRoutingModule.java](matsim/src/main/java/org/matsim/core/router/FallbackRoutingModule.java)
- [matsim/src/main/java/org/matsim/core/router/FallbackRoutingModuleDefaultImpl.java](matsim/src/main/java/org/matsim/core/router/FallbackRoutingModuleDefaultImpl.java)
- [matsim/src/main/java/org/matsim/core/router/MainModeIdentifierImpl.java](matsim/src/main/java/org/matsim/core/router/MainModeIdentifierImpl.java)
- [matsim/src/main/java/org/matsim/core/router/PlanRouter.java](matsim/src/main/java/org/matsim/core/router/PlanRouter.java)
- [matsim/src/main/java/org/matsim/core/router/TripRouter.java](matsim/src/main/java/org/matsim/core/router/TripRouter.java)
- [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java](matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java)
- [matsim/src/main/java/org/matsim/core/trafficmonitoring/FreeSpeedTravelTime.java](matsim/src/main/java/org/matsim/core/trafficmonitoring/FreeSpeedTravelTime.java)
- [matsim/src/main/java/org/matsim/withinday/mobsim/WithinDayEngine.java](matsim/src/main/java/org/matsim/withinday/mobsim/WithinDayEngine.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/CurrentLegReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/CurrentLegReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/InitialReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/InitialReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/interfaces/WithinDayReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/interfaces/WithinDayReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditPlans.java](matsim/src/main/java/org/matsim/withinday/utils/EditPlans.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java](matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java](matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java)
- [matsim/src/test/java/org/matsim/core/controler/PrepareForSimImplTest.java](matsim/src/test/java/org/matsim/core/controler/PrepareForSimImplTest.java)
- [matsim/src/test/java/org/matsim/core/events/CustomEventTest.java](matsim/src/test/java/org/matsim/core/events/CustomEventTest.java)
- [matsim/src/test/java/org/matsim/core/events/PersonInitializedEventTest.java](matsim/src/test/java/org/matsim/core/events/PersonInitializedEventTest.java)
- [matsim/src/test/java/org/matsim/core/events/algorithms/EventWriterJsonTest.java](matsim/src/test/java/org/matsim/core/events/algorithms/EventWriterJsonTest.java)
- [matsim/src/test/java/org/matsim/core/router/FallbackRoutingModuleTest.java](matsim/src/test/java/org/matsim/core/router/FallbackRoutingModuleTest.java)
- [matsim/src/test/java/org/matsim/withinday/utils/ReplacePlanElementsTest.java](matsim/src/test/java/org/matsim/withinday/utils/ReplacePlanElementsTest.java)
- [matsim/test/input/org/matsim/core/network/NetworkChangeEventsParserWriterTest/testChangeEventsParserWriter/testNetworkChangeEvents.xml](matsim/test/input/org/matsim/core/network/NetworkChangeEventsParserWriterTest/testChangeEventsParserWriter/testNetworkChangeEvents.xml)

</details>



## Introduction

This document explains the agent planning and trip routing systems in MATSim, which form a critical part of the simulation framework. These systems handle how agent movement plans are created, routed, and modified. Specifically, this page covers:

- The structure of agent plans and trips
- How routes are calculated for trips 
- The preparation process that ensures plans are ready for simulation
- The routing mode concept and its implementation
- Within-day replanning capabilities for dynamic agent behavior

These systems connect the [Configuration System](#2.3) with the [QSim Engine](#2.2) and are essential for preparing agents before the actual mobility simulation begins.

## Key Concepts and Data Structures

### Plan Structure

In MATSim, an agent's plan consists of a sequence of alternating activities and legs. Activities represent places where agents spend time (home, work, shopping, etc.), while legs represent trips between activities using different transport modes.

```mermaid
graph LR
    subgraph "Plan Structure"
        A1["Activity\n(home)"] --> L1["Leg\n(car)"] 
        L1 --> A2["Activity\n(work)"]
        A2 --> L2["Leg\n(pt)"]
        L2 --> A3["Activity\n(leisure)"]
        A3 --> L3["Leg\n(walk)"] 
        L3 --> A4["Activity\n(home)"]
    end
```

Sources: [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java:54-627](), [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:63-503]()

### Trip Structure

A trip in MATSim is a journey between two non-stage activities. It may consist of multiple legs with stage activities in between (like waiting at a transit stop). The `Trip` class encapsulates this concept:

```mermaid
graph LR
    subgraph "Multi-modal Trip"
        A1["Activity\n(home)"] --> L1["Leg\n(walk)"]
        L1 --> SA1["StageActivity\n(pt interaction)"]
        SA1 --> L2["Leg\n(pt)"]
        L2 --> SA2["StageActivity\n(pt interaction)"]
        SA2 --> L3["Leg\n(walk)"]
        L3 --> A2["Activity\n(work)"]
    end
```

Sources: [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java:382-448](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java:61-404]()

### Routes and Routing Modes

Each leg has a route and a routing mode:
- **Route**: Defines the specific path taken, with different implementations for different transport modes (NetworkRoute, TransitPassengerRoute, etc.)
- **Routing Mode**: Identifies which router should handle the trip, enabling consistent handling of multi-modal trips

```mermaid
graph TD
    subgraph "Leg Detail"
        legMode["Leg Mode: walk"] --- route["Route: GenericRoute"]
        legMode --- routingMode["Routing Mode: pt"]
    end
```

Sources: [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java:598-629](). [matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java:63-285]()

## Plan Preparation Process

Before simulation begins, MATSim ensures all agent plans are valid through the `PrepareForSimImpl` class:

```mermaid
flowchart TD
    subgraph "PrepareForSimImpl.run()"
        createFacilities["Create Facilities\n(if needed)"] --> xy2links["XY2Links\n(link facilities to network)"]
        xy2links --> createVehicles["Create Vehicles\nfor Agents"]
        createVehicles --> adaptPlans["Adapt Outdated Plans\n(fix routing modes)"]
        adaptPlans --> addVehicleIds["Add Vehicle IDs\nto Routes"]
        addVehicleIds --> routeCalculation["Route Calculation\n(PersonPrepareForSim)"]
    end
    
    scenario["Scenario\n(population, network)"] --> createFacilities
    
    routeCalculation --> readyForSim["Plans Ready\nfor Simulation"]
```

The preparation process handles several critical tasks:

1. **Facility Creation**: Creates activity facilities from population data if needed
2. **XY2Links**: Assigns network links to facilities that lack them
3. **Vehicle Creation**: Creates vehicles for agents according to QSim settings
4. **Plan Adaptation**: Fixes outdated plans, especially regarding routing modes
5. **Route Calculation**: Ensures all legs have valid routes using the appropriate routers

Sources: [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:116-216](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java:72-237]()

## The Trip Routing System

The central component for trip routing is the `TripRouter` class, which orchestrates the routing process:

```mermaid
graph TD
    client["Client\n(e.g., PrepareForSim)"] -- "calcRoute(mode, from, to, time, person)" --> tripRouter["TripRouter"]

    subgraph "TripRouter"
        getModule["Get RoutingModule\nfor routing mode"] --> routeCalc["Calculate Route"]
        routeCalc --> setRoutingMode["Set routing mode\non all legs"]
    end
    
    tripRouter -- "List<PlanElement>" --> client
    
    getModule --> rm1["RoutingModule\n(car)"]
    getModule --> rm2["RoutingModule\n(pt)"]
    getModule --> rm3["RoutingModule\n(walk)"]
    getModule --> fallback["FallbackRoutingModule"]
```

The routing process follows these steps:

1. A client requests a route via `TripRouter.calcRoute()`
2. `TripRouter` selects the appropriate `RoutingModule` based on the specified mode
3. The `RoutingModule` calculates a sequence of legs and possibly stage activities
4. `TripRouter` sets the routing mode on all legs in the trip
5. The trip elements are returned to the client

Sources: [matsim/src/main/java/org/matsim/core/router/TripRouter.java:60-286](). [matsim/src/main/java/org/matsim/core/router/PlanRouter.java:48-141]()

## Routing Mode Concept

The routing mode concept is crucial for handling multi-modal trips consistently. Each leg has:
- A **transport mode** (car, pt, walk, etc.) that determines how the agent travels
- A **routing mode** that identifies which router calculated the trip, ensuring consistency across all legs in a trip

Routing modes solve several problems:
- Ensuring all legs in a trip are handled by the same router
- Managing complex multi-modal trips with access/egress legs
- Supporting fallback modes when a router can't find a route

```mermaid
graph LR
    subgraph "Trip with Routing Mode pt"
        A1["Activity\n(home)"] --> L1["Leg\nmode: walk\nroutingMode: pt"]
        L1 --> S1["StageActivity\n(pt interaction)"]
        S1 --> L2["Leg\nmode: pt\nroutingMode: pt"]
        L2 --> S2["StageActivity\n(pt interaction)"]
        S2 --> L3["Leg\nmode: walk\nroutingMode: pt"]
        L3 --> A2["Activity\n(work)"]
    end
```

During the preparation process, `PrepareForSimImpl` ensures all legs have appropriate routing modes by:
- Setting missing routing modes based on leg modes or trip structure
- Converting legacy modes like `transit_walk` to modern equivalents
- Handling fallback modes like `drt_fallback`

Sources: [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:336-502](). [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java:598-626]()

## PersonPrepareForSim Algorithm

The `PersonPrepareForSim` algorithm ensures each person's plans are ready for simulation:

```mermaid
flowchart TD
    subgraph "PersonPrepareForSim.run()"
        checkRoutingMode["Check/Add Routing Modes"] --> needsXY2Links{"Activity\nLinks Missing?"}
        needsXY2Links -->|Yes| runXY2Links["Run XY2Links"]
        needsXY2Links -->|No| routesValid{"All Routes\nValid?"}
        runXY2Links --> routesValid
        routesValid -->|No| runRouter["Run PlanRouter\nto calculate routes"]
        routesValid -->|Yes| done["Plan Ready"]
        runRouter --> done
    end
```

For each plan element, it checks:
- For activities: if they have valid link IDs
- For legs: if they have valid routes and consistent routing modes

If needed, it triggers:
- **XY2Links**: To assign network links to activities
- **Router**: To calculate routes for legs with missing or invalid routes

Sources: [matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java:105-147](). [matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java:151-220]()

## Within-day Replanning

MATSim supports within-day replanning to modify agent plans during simulation. This is handled through utility classes:

```mermaid
graph TD
    subgraph "Within-day Replanning"
        replanner["WithinDayReplanner"] --> editTrips["EditTrips"]
        replanner --> editRoutes["EditRoutes"]
        replanner --> editPlans["EditPlans"]
        
        editTrips --> tripRouter["TripRouter"]
        editTrips --> agentUtils["WithinDayAgentUtils"]
        
        editRoutes --> lcp["LeastCostPathCalculator"]
        editRoutes --> agentUtils
        
        editPlans --> editTrips
    end
```

Key components include:

- **EditTrips**: Replans entire trips, replacing all legs and stage activities
- **EditRoutes**: Modifies individual routes, useful for detours or lane changes
- **EditPlans**: Higher-level utilities for modifying plans (adding/removing activities)
- **WithinDayAgentUtils**: Helper methods to access agent state during simulation

The replanning process typically follows these steps:
1. Identify the current plan element of the agent
2. Create a new route or trip using the appropriate router
3. Replace the relevant part of the plan
4. Update agent caches and state

Sources: [matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java:82-686](). [matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java:57-779](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java:64-408]()

## Agent Implementation

MATSim implements agent behavior through a hierarchy of classes:

```mermaid
graph TD
    subgraph "Agent Implementation Hierarchy"
        basicAgent["BasicPlanAgentImpl"] --> driverImpl["PlanBasedDriverAgentImpl"]
        driverImpl --> personDriverAgent["PersonDriverAgentImpl"]
        personDriverAgent --> modeSpecific["Mode-Specific Agents\n(e.g., TransitAgent)"]
    end
    
    basicAgent -.- planInterface["PlanAgent Interface"]
    driverImpl -.- driverInterface["DriverAgent Interface"]
    personDriverAgent -.- passengerInterface["PassengerAgent Interface"]
```

The `BasicPlanAgentImpl` contains core functionality:
- Plan element advancement
- Activity end time calculation
- State management (activity, leg, arrival, etc.)

Specialized agent implementations add mode-specific behavior while reusing the core plan execution logic.

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java:61-404](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java:47-218](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java:40-430]()

## Integration with MATSim

The agent planning and trip routing systems integrate with other MATSim components:

```mermaid
flowchart TB
    config["Configuration System"] --> controller
    
    subgraph "MATSim Controller Lifecycle"
        controller["Controller"] --> prepForSim["PrepareForSim"]
        prepForSim --> qsim["QSim Engine"]
        qsim --> scoring["Scoring"]
        scoring --> replanning["Replanning"]
        replanning --> prepForSim
    end
    
    tripRouter["TripRouter"] <--> prepForSim
    tripRouter <--> replanning
    withinDayReplanning["Within-day Replanning"] <--> qsim
```

During simulation startup:
1. The `Controller` creates all necessary components including `TripRouter`
2. `PrepareForSimImpl` uses `TripRouter` to ensure all routes are valid
3. Plans are passed to `QSim` for execution

During iteration:
1. `QSim` executes plans, possibly with within-day replanning
2. After scoring, the replanning modules may create new trips
3. Before the next iteration, `PrepareForSim` ensures all plans are again valid

Sources: [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:63-503](). [matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java:46-80]()

## Summary

The agent planning and trip routing system in MATSim provides a comprehensive framework for:
- Defining agent plans as sequences of activities and legs
- Calculating routes for various transport modes
- Managing complex multi-modal trips through the routing mode concept
- Supporting dynamic replanning during simulation

These components ensure that agents have valid plans before and during simulation, allowing for realistic mobility patterns within the transportation network.

---

# Page: Scoring and Utility System

# Scoring and Utility System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [matsim/src/main/java/org/matsim/analysis/CalcLegTimes.java](matsim/src/main/java/org/matsim/analysis/CalcLegTimes.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogram.java](matsim/src/main/java/org/matsim/analysis/LegHistogram.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogramChart.java](matsim/src/main/java/org/matsim/analysis/LegHistogramChart.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogramListener.java](matsim/src/main/java/org/matsim/analysis/LegHistogramListener.java)
- [matsim/src/main/java/org/matsim/analysis/LegHistogramModule.java](matsim/src/main/java/org/matsim/analysis/LegHistogramModule.java)
- [matsim/src/main/java/org/matsim/analysis/LegTimesControlerListener.java](matsim/src/main/java/org/matsim/analysis/LegTimesControlerListener.java)
- [matsim/src/main/java/org/matsim/analysis/LegTimesModule.java](matsim/src/main/java/org/matsim/analysis/LegTimesModule.java)
- [matsim/src/main/java/org/matsim/analysis/VolumesAnalyzerModule.java](matsim/src/main/java/org/matsim/analysis/VolumesAnalyzerModule.java)
- [matsim/src/main/java/org/matsim/core/config/Config.java](matsim/src/main/java/org/matsim/core/config/Config.java)
- [matsim/src/main/java/org/matsim/core/config/ConfigGroup.java](matsim/src/main/java/org/matsim/core/config/ConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/config/ConfigUtils.java](matsim/src/main/java/org/matsim/core/config/ConfigUtils.java)
- [matsim/src/main/java/org/matsim/core/config/groups/ControllerConfigGroup.java](matsim/src/main/java/org/matsim/core/config/groups/ControllerConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/controler/ControllerUtils.java](matsim/src/main/java/org/matsim/core/controler/ControllerUtils.java)
- [matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java](matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java)
- [matsim/src/main/java/org/matsim/counts/CountsControlerListener.java](matsim/src/main/java/org/matsim/counts/CountsControlerListener.java)
- [matsim/src/test/java/org/matsim/core/config/groups/ControllerConfigGroupTest.java](matsim/src/test/java/org/matsim/core/config/groups/ControllerConfigGroupTest.java)
- [matsim/src/test/java/org/matsim/counts/CountsControlerListenerTest.java](matsim/src/test/java/org/matsim/counts/CountsControlerListenerTest.java)

</details>



## Introduction and Purpose
The Scoring and Utility System is a cornerstone of MATSim's evolutionary approach to transport simulation. It assigns utility values to agent plans based on their activities and travel experiences, enabling the selection of better-performing plans in future iterations. This iterative learning process allows agents to optimize their behavior over time, making MATSim simulations more realistic as they progress.

For information about the broader agent planning and trip routing that generates the plans that are scored, see [Agent Planning and Trip Routing](#2.4).

Sources: [matsim/src/main/java/org/matsim/core/config/Config.java:124-124](), [matsim/src/main/java/org/matsim/core/config/Config.java:325-327]()

## System Architecture

```mermaid
graph TD
    subgraph "MATSim Iteration Cycle"
        Config["Config"] --> ScoringConfigGroup["ScoringConfigGroup"]
        Controller["Controler"] --> ScoringSystem["ScoringFunctionFactory"]
        EventsManager["EventsManager"] --> ScoringSystem
        ScoringSystem --> PlanScores["Plan Utility Scores"]
        PlanScores --> PlanSelection["Plan Selection"]
        PlanSelection --> NextIteration["Next Iteration"]
    end
```

The Scoring System sits at a critical junction in MATSim's iteration cycle. It receives events from the simulation, evaluates agent experiences according to configured utility functions, and produces scores that influence which plans are selected for future iterations.

Sources: [matsim/src/main/java/org/matsim/core/config/Config.java:124-124](), [matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java:62-304]()

## Core Components

```mermaid
graph TD
    subgraph "Scoring System Components"
        ScoringConfigGroup["ScoringConfigGroup"] --> ScoringParameters["ScoringParameters"]
        ScoringFunctionFactory["ScoringFunctionFactory"] --> ScoringFunction["ScoringFunction"]
        ScoringFunction --> ActivityScoring["ActivityScoring"]
        ScoringFunction --> LegScoring["LegScoring"]
        ScoringFunction --> MoneyScoring["MoneyScoring"]
        EventsToActivities["EventsToActivities"] --> ActivityScoring
        EventsToLegs["EventsToLegs"] --> LegScoring
        PersonMoneyEvents["PersonMoneyEvents"] --> MoneyScoring
    end
```

The scoring system consists of several specialized components that together evaluate different aspects of an agent's plan:

| Component | Purpose |
|-----------|---------|
| ScoringConfigGroup | Configures all scoring parameters |
| ScoringFunctionFactory | Creates scoring functions for agents |
| ActivityScoring | Evaluates utility of activities (e.g., time spent at home or work) |
| LegScoring | Evaluates utility of travel (e.g., time, distance, mode) |
| MoneyScoring | Evaluates monetary costs (e.g., tolls, fares) |

Sources: [matsim/src/main/java/org/matsim/core/config/Config.java:124-124](), [matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java:280-282]()

## Configuration

The scoring system is initialized as part of MATSim's core modules and can be configured through the ScoringConfigGroup:

```
// From Config.java
this.modules.put(ScoringConfigGroup.GROUP_NAME, new ScoringConfigGroup());
```

This configuration can be accessed through the Config.scoring() method:

```
// From Config.java
public final ScoringConfigGroup scoring() {
    return (ScoringConfigGroup) this.getModule(ScoringConfigGroup.GROUP_NAME);
}
```

While the specific parameters aren't visible in the provided files, the ScoringConfigGroup typically allows configuration of:

- Activity utility parameters (e.g., marginal utility of time spent at different activity types)
- Travel utility parameters (e.g., marginal utility of travel time for different modes)
- Monetary conversion factors (e.g., marginal utility of money)
- Late arrival and early departure penalties

Sources: [matsim/src/main/java/org/matsim/core/config/Config.java:124-124](), [matsim/src/main/java/org/matsim/core/config/Config.java:325-327]()

## Scoring Process

The scoring process in MATSim follows a sequence from event generation to plan evaluation:

1. **Event Generation**: During simulation, the mobility simulation (e.g., QSim) generates events as agents move through the network and perform activities.

2. **Event Processing**: The EventsManager processes these events and passes them to registered handlers, including those related to scoring.

   ```
   // From EventsManagerImpl.java
   public void processEvent(final Event event) {
       this.counter++;
       // ...
       for (HandlerInfo info : getHandlersForClass(event.getClass())) {
           // ...
           info.method.invoke(info.eventHandler, event);
           // ...
       }
   }
   ```

3. **Scoring Calculation**: Based on the events, scoring functions calculate utility scores for:
   - Activities (utility gained from performing activities)
   - Legs (disutility of travel time, distance, and costs)
   - Monetary transactions (tolls, fares, etc.)

4. **Plan Scoring**: The individual component scores are combined into a total utility score for each plan.

The Controller determines when scoring functions are created during the simulation through the EventTypeToCreateScoringFunctions enum:

| Creation Point | Description |
|----------------|-------------|
| IterationStarts | Create scoring functions at iteration start |
| BeforeMobsim | Create scoring functions before mobility simulation |

Sources: [matsim/src/main/java/org/matsim/core/events/EventsManagerImpl.java:111-132](), [matsim/src/main/java/org/matsim/core/config/groups/ControllerConfigGroup.java:39-39]()

## Utility Theory in MATSim

MATSim's scoring system is based on utility theory from economics, which posits that individuals make choices to maximize their utility. In MATSim:

1. Each agent has a set of plans representing different daily patterns
2. Plans are scored based on the utility they provide
3. Higher-scoring plans have a greater probability of being selected in future iterations
4. Over multiple iterations, agents' plan sets evolve toward higher utility

The utility function typically follows this general form:

Utility = Σ(Activity utilities) + Σ(Travel disutilities) + Σ(Monetary effects)

This framework allows MATSim to model trade-offs such as:
- Spending more time at valued activities vs. travel time
- Choosing faster but more expensive routes vs. slower but cheaper alternatives
- Timing activities to avoid congestion

Sources: [matsim/src/main/java/org/matsim/counts/CountsControlerListenerTest.java:63-479]() (provides context for how scoring affects behavior in tests)

## Analysis Tools Related to Scoring

Several analysis tools in MATSim help understand the effects of the scoring system:

| Tool | Purpose | Key Methods |
|------|---------|-------------|
| LegHistogram | Analyzes departure and arrival patterns | handleEvent(), write() |
| CalcLegTimes | Calculates leg duration statistics | handleEvent(), writeStats() |
| VolumesAnalyzer | Measures traffic volumes on links | getVolumesPerHourForLink() |

These tools provide insights into how agent behaviors evolve in response to scoring across iterations.

```mermaid
graph TD
    ScoringSystem["Scoring System"] --> PlanSelection["Plan Selection"]
    PlanSelection --> AgentBehavior["Agent Behavior Changes"]
    AgentBehavior --> AnalysisTools["Analysis Tools"]
    AnalysisTools --> LegHistogram["LegHistogram\n(Trip timing patterns)"]
    AnalysisTools --> CalcLegTimes["CalcLegTimes\n(Travel duration statistics)"]
    AnalysisTools --> VolumesAnalyzer["VolumesAnalyzer\n(Link volumes)"]
```

Sources: [matsim/src/main/java/org/matsim/analysis/LegHistogram.java:57-299](), [matsim/src/main/java/org/matsim/analysis/CalcLegTimes.java:54-185]()

## Summary

The Scoring and Utility System is a fundamental component of MATSim that drives the evolutionary learning process. By evaluating agent plans based on their executed activities and trips, it enables the simulation to realistically model how travelers adapt their behavior in response to transport system conditions. 

While this document outlines the architecture and integration points of the scoring system, for detailed implementation of specific scoring algorithms and utility functions, refer to the ScoringConfigGroup and associated classes in the MATSim codebase.

---

# Page: Extension Modules (Contribs)

# Extension Modules (Contribs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
- [contribs/accessibility/pom.xml](contribs/accessibility/pom.xml)
- [contribs/accidents/pom.xml](contribs/accidents/pom.xml)
- [contribs/analysis/pom.xml](contribs/analysis/pom.xml)
- [contribs/av/pom.xml](contribs/av/pom.xml)
- [contribs/av/src/main/java/org/matsim/contrib/av/flow/AvIncreasedCapacityModule.java](contribs/av/src/main/java/org/matsim/contrib/av/flow/AvIncreasedCapacityModule.java)
- [contribs/av/src/main/java/org/matsim/contrib/av/intermodal/RunTaxiPTIntermodalExample.java](contribs/av/src/main/java/org/matsim/contrib/av/intermodal/RunTaxiPTIntermodalExample.java)
- [contribs/av/src/main/java/org/matsim/contrib/av/robotaxi/run/RunRobotaxiExample.java](contribs/av/src/main/java/org/matsim/contrib/av/robotaxi/run/RunRobotaxiExample.java)
- [contribs/bicycle/pom.xml](contribs/bicycle/pom.xml)
- [contribs/cadytsIntegration/pom.xml](contribs/cadytsIntegration/pom.xml)
- [contribs/common/pom.xml](contribs/common/pom.xml)
- [contribs/drt/pom.xml](contribs/drt/pom.xml)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteUpdater.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteUpdater.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifier.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifier.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigs.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigs.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifierTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifierTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExampleIT.java](contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExampleIT.java)
- [contribs/dvrp/pom.xml](contribs/dvrp/pom.xml)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/analysis/ExecutedScheduleCollector.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/analysis/ExecutedScheduleCollector.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/OneTaxiModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/OneTaxiModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/RunOneTaxiExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/RunOneTaxiExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxionetruck/RunOneTaxiOneTruckExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxionetruck/RunOneTaxiOneTruckExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/OneTruckModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/OneTruckModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/RunOneTruckExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/RunOneTruckExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/DvrpVehicleLookup.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/DvrpVehicleLookup.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetControlerListener.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetControlerListener.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/VehicleStartLinkToLastLinkUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/VehicleStartLinkToLastLinkUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModal.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModal.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModals.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModals.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/DvrpModeLimitedMaxSpeedTravelTimeModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/DvrpModeLimitedMaxSpeedTravelTimeModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/QSimFreeSpeedTravelTimeWithMaxSpeedLimit.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/QSimFreeSpeedTravelTimeWithMaxSpeedLimit.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/TravelTimeUtils.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/trafficmonitoring/TravelTimeUtils.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/vrpagent/VrpAgentSourceQSimModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/vrpagent/VrpAgentSourceQSimModule.java)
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
- [contribs/signals/pom.xml](contribs/signals/pom.xml)
- [contribs/taxi/pom.xml](contribs/taxi/pom.xml)
- [contribs/taxi/src/main/java/org/matsim/contrib/etaxi/run/MultiModeETaxiModule.java](contribs/taxi/src/main/java/org/matsim/contrib/etaxi/run/MultiModeETaxiModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiEventSequenceCollector.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiEventSequenceCollector.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiModeAnalysisModule.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiModeAnalysisModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/benchmark/RunTaxiBenchmark.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/benchmark/RunTaxiBenchmark.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/RunTaxiScenario.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/RunTaxiScenario.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/TaxiOptimizerTests.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/TaxiOptimizerTests.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/assignment/AssignmentTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/assignment/AssignmentTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/fifo/FifoTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/fifo/FifoTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/rules/RuleBasedTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/rules/RuleBasedTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/run/RunTaxiScenarioTestIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/run/RunTaxiScenarioTestIT.java)
- [contribs/vsp/pom.xml](contribs/vsp/pom.xml)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java)
- [contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java](contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java)
- [examples/pom.xml](examples/pom.xml)
- [matsim/pom.xml](matsim/pom.xml)
- [pom.xml](pom.xml)

</details>



## Overview and Purpose

MATSim Extension Modules (also known as "contribs") are specialized components that extend the core MATSim functionality, providing additional simulation capabilities, transport modes, analysis tools, and integration with external systems. Unlike the core MATSim framework, which maintains a stable API and core functionality, extension modules allow for more specialized and experimental features that can be optionally included in simulations.

This page provides an overview of the extension module system, its architecture, and the major available extensions. For details on creating custom extensions, see [Advanced Topics: Custom Extensions](#5.1).

## Extension Module Architecture

Extension modules follow a modular architecture pattern that allows them to integrate seamlessly with the MATSim core while maintaining separation of concerns.

```mermaid
graph TD
    subgraph "MATSim Core"
        Core["MATSim Core"]
        Config["Configuration System"]
        Controller["Controler"]
        Events["Events System"]
        QSim["QSim Engine"]
    end
    
    subgraph "Extension Modules"
        ExtModules["Extension Modules"]
        ExtModules --> DRT["DRT<br>(Demand Responsive Transport)"]
        ExtModules --> Taxi["Taxi"]
        ExtModules --> Emissions["Emissions"]
        ExtModules --> Accessibility["Accessibility"]
        ExtModules --> Freight["Freight"]
        ExtModules --> DVRP["DVRP<br>(Dynamic Vehicle Routing)"]
        ExtModules --> Signals["Traffic Signals"]
        ExtModules --> OtfVis["OTFVis<br>(Visualization)"]
        ExtModules --> Others["Other Extensions..."]
    end
    
    Controller -- "integrates" --> ExtModules
    Events -- "provides events to" --> ExtModules
    ExtModules -- "extends" --> Core
    ExtModules -- "uses" --> Config
    DRT -- "extends" --> DVRP
    Taxi -- "extends" --> DVRP
```

Sources: [contribs/pom.xml](), [pom.xml:9-14](), [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java]()

### Project Structure

Extension modules are organized as Maven modules within the MATSim project structure:

```mermaid
graph TD
    MatsimAll["matsim-all<br>(root)"] --> Matsim["matsim<br>(core)"]
    MatsimAll --> Examples["examples"]
    MatsimAll --> Benchmark["benchmark"]
    MatsimAll --> Contribs["contribs<br>(extension modules)"]
    
    Contribs --> DRT["drt"]
    Contribs --> DVRP["dvrp"]
    Contribs --> Taxi["taxi"]
    Contribs --> Emissions["emissions"]
    Contribs --> Accessibility["accessibility"]
    Contribs --> Freight["freight"]
    Contribs --> OtherContribs["... (35+ other modules)"]
```

Sources: [pom.xml:9-14](), [contribs/pom.xml:58-103]()

### Integration with MATSim Core

Extension modules integrate with the MATSim core through:

1. **Dependency Injection**: Using Google Guice for component registration and wiring
2. **Controller Modules**: Extension modules are added to the MATSim Controler
3. **Event Handlers**: Extensions can listen to and process simulation events
4. **QSim Components**: Extensions can add new components to the simulation engine

A typical pattern for integrating an extension module is:

```java
// Example: Adding the DRT and Taxi extensions to a simulation
Controler controler = new Controler(scenario);
controler.addOverridingModule(new DvrpModule());       // Base module for vehicle routing
controler.addOverridingModule(new MultiModeDrtModule()); // DRT extension
controler.addOverridingModule(new MultiModeTaxiModule()); // Taxi extension
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java:44-57]()

## Major Extension Categories

Extension modules can be categorized into several major groups based on their functionality:

### 1. Transport Mode Extensions

```mermaid
flowchart LR
    subgraph "Transport Mode Extensions"
        DVRP["DVRP<br>(Dynamic Vehicle Routing)"]
        DRT["DRT<br>(Demand Responsive Transport)"]
        Taxi["Taxi"]
        EV["Electric Vehicles"]
        Freight["Freight"]
        Bicycle["Bicycle"]
        Minibus["Minibus/Paratransit"]
    end
    
    DRT --> DVRP
    Taxi --> DVRP
    EV --> DVRP
```

Sources: [contribs/dvrp/pom.xml](), [contribs/drt/pom.xml](), [contribs/taxi/pom.xml](), [contribs/ev/pom.xml](), [contribs/freight/pom.xml]()

### 2. Analysis Tools

```mermaid
flowchart LR
    subgraph "Analysis Tools"
        Emissions["Emissions<br>(Environmental Impact)"]
        Accessibility["Accessibility<br>(Location Reachability)"]
        Noise["Noise<br>(Sound Pollution)"]
        Analysis["Analysis<br>(General Tools)"]
    end
    
    MATSim --> Analysis
    Analysis --> Emissions
    Analysis --> Accessibility
    Analysis --> Noise
```

Sources: [contribs/emissions/pom.xml](), [contribs/accessibility/pom.xml](), [contribs/noise/pom.xml](), [contribs/analysis/pom.xml]()

### 3. Infrastructure Simulations

```mermaid
flowchart LR
    subgraph "Infrastructure"
        Signals["Traffic Signals"]
        Parking["Parking Search"]
        RoadPricing["Road Pricing<br>(Tolls)"]
    end
    
    MATSim --> Infrastructure
```

Sources: [contribs/signals/pom.xml](), [contribs/parking/pom.xml](), [contribs/roadpricing/pom.xml]()

### 4. Integration and Visualization

```mermaid
flowchart LR
    subgraph "Supporting Tools"
        OTFVis["OTFVis<br>(Visualization)"]
        Protobuf["Protobuf<br>(Serialization)"]
        HybridSim["HybridSim<br>(Co-Simulation)"]
        Integration["Integration<br>(External Systems)"]
    end
```

Sources: [contribs/otfvis/pom.xml](), [contribs/protobuf/pom.xml](), [contribs/hybridsim/pom.xml](), [contribs/integration/pom.xml]()

## Extension Module Configuration Pattern

Most extension modules follow a similar configuration pattern using ConfigGroups and extension-specific parameters:

```mermaid
classDiagram
    class ConfigGroup {
        +String getName()
        +void checkConsistency()
    }
    
    class ReflectiveConfigGroup {
        +addParameterSet(ConfigGroup)
        +getParameterSets(String)
    }
    
    class MultiModalConfigGroup {
        +Collection getModalElements()
    }
    
    class ExtensionConfigGroup {
        +String mode
        +boolean specificOption
    }
    
    ConfigGroup <|-- ReflectiveConfigGroup
    ReflectiveConfigGroup <|-- MultiModalConfigGroup
    MultiModalConfigGroup <|-- MultiModeDrtConfigGroup
    MultiModalConfigGroup <|-- MultiModeTaxiConfigGroup
    ReflectiveConfigGroup <|-- ExtensionConfigGroup
    ExtensionConfigGroup <|-- DrtConfigGroup
    ExtensionConfigGroup <|-- TaxiConfigGroup
    
    MultiModeDrtConfigGroup o-- DrtConfigGroup : contains
    MultiModeTaxiConfigGroup o-- TaxiConfigGroup : contains
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java](), [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java]()

## Key Extension Modules

The following table summarizes some of the most commonly used extension modules:

| Extension Module | Purpose | Key Components | Dependencies |
|------------------|---------|----------------|-------------|
| DRT | Demand Responsive Transport simulation | DrtConfigGroup, DrtModeModule | DVRP, Common |
| DVRP | Dynamic Vehicle Routing foundation | DvrpModule, FleetModule | Common, OTFVis |
| Taxi | Taxi service simulation | TaxiConfigGroup, MultiModeTaxiModule | DVRP, DRT |
| Emissions | Environmental impact analysis | EmissionsModule | Analysis |
| Accessibility | Location accessibility metrics | AccessibilityModule | MatrixBasedPtRouter |
| Freight | Cargo transportation simulation | FreightModule | JSprit library |
| Signals | Traffic signal simulation | SignalsModule | - |
| OTFVis | Visualization | OTFVisLiveModule | JOGL libraries |
| EV | Electric vehicle simulation | EVModule | DVRP |

Sources: [contribs/pom.xml:58-103](), [contribs/drt/pom.xml:12-90](), [contribs/dvrp/pom.xml:12-56](), [contribs/freight/pom.xml:11-119](), [contribs/emissions/pom.xml:11-66]()

## Using Extension Modules

To use an extension module in a MATSim simulation, you typically:

1. Add the module as a Maven dependency to your project
2. Create and configure the extension's ConfigGroup
3. Add the extension's Module to the MATSim Controler

Here's an example for integrating the DRT extension:

```java
// 1. Load configuration with DRT extension config group
Config config = ConfigUtils.loadConfig(configUrl, new MultiModeDrtConfigGroup(), new DvrpConfigGroup());

// 2. Create scenario and controler
Scenario scenario = ScenarioUtils.loadScenario(config);
Controler controler = new Controler(scenario);

// 3. Add required DVRP module (base for DRT)
controler.addOverridingModule(new DvrpModule());

// 4. Add the DRT module
controler.addOverridingModule(new MultiModeDrtModule());

// 5. Configure QSim components for DRT
controler.configureQSimComponents(DvrpQSimComponents.activateAllModes(MultiModeDrtConfigGroup.get(config)));

// 6. Run the simulation
controler.run();
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java]()

## Example: Multi-Modal Extensions

Extensions can be combined to create complex multi-modal simulations. Here's a simplified architecture of a simulation using both DRT and Taxi extensions:

```mermaid
flowchart TB
    subgraph "MATSim Core"
        Controller["Controler"]
        QSim["QSim Engine"]
        Events["Events Manager"]
    end
    
    subgraph "DVRP Extension"
        DvrpModule["DvrpModule"]
        FleetModule["FleetModule"]
        VrpOptimizer["VrpOptimizer"]
    end
    
    subgraph "DRT Extension"
        DrtModule["MultiModeDrtModule"]
        DrtConfig["DrtConfigGroup"]
        DrtOptimizer["DrtOptimizer"]
        DrtRouting["DrtRouting"]
    end
    
    subgraph "Taxi Extension"
        TaxiModule["MultiModeTaxiModule"]
        TaxiConfig["TaxiConfigGroup"]
        TaxiOptimizer["TaxiOptimizer"]
        TaxiDispatch["TaxiDispatcher"]
    end
    
    Controller --> DvrpModule
    Controller --> DrtModule
    Controller --> TaxiModule
    
    DrtModule --> DvrpModule
    TaxiModule --> DvrpModule
    
    QSim --> DrtOptimizer
    QSim --> TaxiOptimizer
    DrtOptimizer --> VrpOptimizer
    TaxiOptimizer --> VrpOptimizer
    
    Events --> "Analytics/Visualization"
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java:40-48](), [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java:37-109](), [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java:59-141]()

## Extension Module Development Dependencies

Many extension modules have shared dependencies and build upon each other. The diagram below shows key dependency relationships:

```mermaid
flowchart TB
    subgraph "Core Components"
        Matsim["matsim-core"]
        Common["common"]
    end
    
    subgraph "Base Extensions"
        DVRP["dvrp"]
        OTFVis["otfvis"]
        Analysis["analysis"]
    end
    
    subgraph "Mode Extensions"
        DRT["drt"]
        Taxi["taxi"]
        EV["ev"]
        Freight["freight"]
        Bicycle["bicycle"]
    end
    
    subgraph "Analysis Extensions"
        Emissions["emissions"]
        Accessibility["accessibility"]
        Noise["noise"]
    end
    
    Matsim --> Common
    Common --> DVRP
    DVRP --> DRT
    DVRP --> Taxi
    DVRP --> EV
    
    OTFVis --> DVRP
    OTFVis --> DRT
    
    Analysis --> Emissions
    Analysis --> Accessibility
    Analysis --> Noise
    
    Matsim --> Analysis
    
    DRT --> Taxi
```

Sources: [contribs/drt/pom.xml:12-90](), [contribs/taxi/pom.xml:25-51](), [contribs/dvrp/pom.xml:12-56](), [contribs/emissions/pom.xml:55-66](), [contribs/freight/pom.xml:16-108]()

## Key Takeaways

1. **Modular Design**: Extension modules follow a consistent modular design pattern with ConfigGroups, Modules, and Components.

2. **Dependency Hierarchy**: Many extensions build upon foundational modules (especially DVRP for vehicle-based services).

3. **Integration Pattern**: Extensions integrate with MATSim through the Controler system and event handling mechanisms.

4. **Configuration System**: Each extension typically provides ConfigGroup classes that handle extension-specific parameters.

5. **Multi-Modal Support**: Extensions are designed to work together, allowing for complex multi-modal simulations.

The Extension Module system provides MATSim with significant flexibility and extensibility while maintaining a clean separation between core functionality and specialized features.

---

# Page: Demand Responsive Transport (DRT)

# Demand Responsive Transport (DRT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/av/src/main/java/org/matsim/contrib/av/intermodal/RunTaxiPTIntermodalExample.java](contribs/av/src/main/java/org/matsim/contrib/av/intermodal/RunTaxiPTIntermodalExample.java)
- [contribs/av/src/main/java/org/matsim/contrib/av/robotaxi/run/RunRobotaxiExample.java](contribs/av/src/main/java/org/matsim/contrib/av/robotaxi/run/RunRobotaxiExample.java)
- [contribs/drt-extensions/src/main/java/org/matsim/contrib/drt/extension/edrt/run/EDrtModeOptimizerQSimModule.java](contribs/drt-extensions/src/main/java/org/matsim/contrib/drt/extension/edrt/run/EDrtModeOptimizerQSimModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DrtModeOptimizerQSimModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DrtModeOptimizerQSimModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImpl.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImpl.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleEntry.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleEntry.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/constraints/DrtRouteConstraints.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/constraints/DrtRouteConstraints.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/Depots.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/Depots.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/NearestStartLinkAsDepot.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/NearestStartLinkAsDepot.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinder.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinder.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategy.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategy.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultInsertionCostCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultInsertionCostCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionWithDetourData.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionWithDetourData.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DefaultOfferAcceptor.java](contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DefaultOfferAcceptor.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequest.java](contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequest.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequestCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequestCreator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteConstraintsCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteConstraintsCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteUpdater.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteUpdater.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRoute.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRoute.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteCreator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteFactory.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteFactory.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifier.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifier.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigs.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigs.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeRoutingModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeRoutingModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/schedule/DrtRoutingDriveTaskUpdater.java](contribs/drt/src/main/java/org/matsim/contrib/drt/schedule/DrtRoutingDriveTaskUpdater.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/DrtScheduleInquiry.java](contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/DrtScheduleInquiry.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/EmptyVehicleRelocator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/EmptyVehicleRelocator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/RequestInsertionScheduler.java](contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/RequestInsertionScheduler.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/vrpagent/DrtActionCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/vrpagent/DrtActionCreator.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImplTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImplTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinderTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinderTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategyTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategyTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserterTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserterTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimatorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimatorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculatorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculatorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculatorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculatorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGeneratorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGeneratorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/routing/DrtRoutingModuleTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/routing/DrtRoutingModuleTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifierTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/routing/MultiModeDrtMainModeIdentifierTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunDrtExampleIT.java](contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunDrtExampleIT.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExampleIT.java](contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExampleIT.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/scheduler/DefaultRequestInsertionSchedulerTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/scheduler/DefaultRequestInsertionSchedulerTest.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/analysis/ExecutedScheduleCollector.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/analysis/ExecutedScheduleCollector.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/OneTaxiModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/OneTaxiModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/RunOneTaxiExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxi/RunOneTaxiExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxionetruck/RunOneTaxiOneTruckExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetaxionetruck/RunOneTaxiOneTruckExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/OneTruckModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/OneTruckModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/RunOneTruckExample.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/examples/onetruck/RunOneTruckExample.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/DvrpVehicleLookup.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/DvrpVehicleLookup.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetControlerListener.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetControlerListener.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/FleetModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/VehicleStartLinkToLastLinkUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/fleet/VehicleStartLinkToLastLinkUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/DvrpModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModal.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModal.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModals.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/run/MultiModals.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/AbstractRoutingDriveTaskUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/AbstractRoutingDriveTaskUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/DriveTaskUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/DriveTaskUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/ScheduleTimingUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/ScheduleTimingUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/vrpagent/VrpAgentSourceQSimModule.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/vrpagent/VrpAgentSourceQSimModule.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/zone/skims/TravelTimeMatrix.java](contribs/dvrp/src/main/java/org/matsim/contrib/zone/skims/TravelTimeMatrix.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/etaxi/run/MultiModeETaxiModule.java](contribs/taxi/src/main/java/org/matsim/contrib/etaxi/run/MultiModeETaxiModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiEventSequenceCollector.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiEventSequenceCollector.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiModeAnalysisModule.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/analysis/TaxiModeAnalysisModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/benchmark/RunTaxiBenchmark.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/benchmark/RunTaxiBenchmark.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiConfigGroup.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/MultiModeTaxiModule.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/RunTaxiScenario.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/RunTaxiScenario.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiConfigGroup.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/TaxiControlerCreator.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunMultiModeTaxiExample.java)
- [contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java](contribs/taxi/src/main/java/org/matsim/contrib/taxi/run/examples/RunTaxiExample.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/TaxiOptimizerTests.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/TaxiOptimizerTests.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/assignment/AssignmentTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/assignment/AssignmentTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/fifo/FifoTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/fifo/FifoTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/rules/RuleBasedTaxiOptimizerIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/optimizer/rules/RuleBasedTaxiOptimizerIT.java)
- [contribs/taxi/src/test/java/org/matsim/contrib/taxi/run/RunTaxiScenarioTestIT.java](contribs/taxi/src/test/java/org/matsim/contrib/taxi/run/RunTaxiScenarioTestIT.java)

</details>



Demand Responsive Transport (DRT) is a MATSim extension that enables simulation of on-demand transportation services such as ride-hailing, ride-sharing, or flexible transit systems. Unlike conventional public transport with fixed routes and schedules, DRT vehicles dynamically respond to passenger requests, providing door-to-door or stop-to-stop service based on configured operational schemes.

This documentation covers the core components, configuration options, and operational aspects of the DRT extension in MATSim. For taxi-specific simulations, see [Taxi](#3.2). For general Dynamic Vehicle Routing Problem (DVRP) framework details, see [DVRP Framework](#2.4).

## Architecture Overview

### DRT System Components

```mermaid
graph TD
    subgraph "DRT Core"
        DrtConfigGroup["DrtConfigGroup\nConfiguration parameters"]
        DrtModeModule["DrtModeModule\nDRT mode setup"]
        DefaultDrtOptimizer["DefaultDrtOptimizer\nRequest handling & optimization"]
        UnplannedRequestInserter["DefaultUnplannedRequestInserter\nRequest insertion"]
        InsertionGenerator["InsertionGenerator\nGenerate insertion points"]
        DrtRequestCreator["DrtRequestCreator\nCreate request objects"]
    end
    
    subgraph "Vehicle Management"
        VehicleEntry["VehicleEntry\nVehicle state representation"]
        VehicleEntryFactory["VehicleDataEntryFactoryImpl\nCreates vehicle entries"]
        EmptyVehicleRelocator["EmptyVehicleRelocator\nRepositions idle vehicles"]
    end
    
    subgraph "Routing"
        DrtRoute["DrtRoute\nDRT trip representation"]
        DrtRouteCreator["DrtRouteCreator\nCreate DRT routes"]
        DefaultRouteUpdater["DefaultDrtRouteUpdater\nUpdate DRT routes"]
    end
    
    DrtConfigGroup --> DrtModeModule
    DrtModeModule --> DefaultDrtOptimizer
    DefaultDrtOptimizer --> UnplannedRequestInserter
    UnplannedRequestInserter --> InsertionGenerator
    UnplannedRequestInserter --> DrtRequestCreator
    InsertionGenerator --> VehicleEntry
    DefaultDrtOptimizer --> EmptyVehicleRelocator
    VehicleEntryFactory --> VehicleEntry
    DrtRequestCreator --> DrtRoute
    DrtRouteCreator --> DrtRoute
    DefaultRouteUpdater --> DrtRoute
```

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:64-677]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java:61-135]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java:51-158]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java:54-181]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java:71-424]()

### DRT Request Flow

```mermaid
sequenceDiagram
    participant Passenger
    participant DrtRequestCreator
    participant DefaultDrtOptimizer
    participant UnplannedRequestInserter
    participant InsertionGenerator
    participant Vehicle
    
    Passenger->>DrtRequestCreator: Submit trip request
    DrtRequestCreator->>DefaultDrtOptimizer: Create DrtRequest
    DefaultDrtOptimizer->>UnplannedRequestInserter: Process unplanned request
    UnplannedRequestInserter->>InsertionGenerator: Generate insertion points
    InsertionGenerator->>UnplannedRequestInserter: Return possible insertions
    UnplannedRequestInserter->>UnplannedRequestInserter: Calculate insertion costs
    UnplannedRequestInserter->>UnplannedRequestInserter: Select best insertion
    UnplannedRequestInserter->>Vehicle: Update schedule
    Vehicle->>Passenger: Pickup and dropoff
```

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequestCreator.java:43-108]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java:85-94]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java:101-166]()

## Configuration

DRT is configured using the `DrtConfigGroup` class, which can be part of a `MultiModeDrtConfigGroup` for simulations with multiple DRT services.

### Configuration Structure

```mermaid
graph TD
    MultiModeDrtConfigGroup["MultiModeDrtConfigGroup\nMulti-mode configuration"] --> DrtConfigGroup
    
    DrtConfigGroup["DrtConfigGroup\nDRT configuration"] --> BasicParams["Basic Parameters\n- mode\n- stopDuration\n- numberOfThreads"]
    DrtConfigGroup --> SchemeParams["Operational Scheme\n- door2door\n- stopbased\n- serviceAreaBased"]
    DrtConfigGroup --> FleetParams["Fleet Parameters\n- vehiclesFile\n- transitStopFile\n- drtServiceAreaShapeFile"]
    
    DrtConfigGroup --> OptimizationParams["Optimization Parameters"]
    OptimizationParams --> ConstraintsParams["DrtOptimizationConstraints\n- maxWaitTime\n- maxTravelTimeAlpha\n- maxTravelTimeBeta"]
    OptimizationParams --> InsertionParams["Insertion Search Strategies"]
    
    InsertionParams --> ExtensiveSearch["ExtensiveInsertionSearchParams"]
    InsertionParams --> SelectiveSearch["SelectiveInsertionSearchParams"]
    InsertionParams --> RepeatedSearch["RepeatedSelectiveInsertionSearchParams"]
    
    DrtConfigGroup --> OptionalParams["Optional Parameters"]
    OptionalParams --> RebalancingParams["RebalancingParams"]
    OptionalParams --> FareParams["DrtFareParams"]
    OptionalParams --> SpeedUpParams["DrtSpeedUpParams"]
    OptionalParams --> RetryParams["DrtRequestInsertionRetryParams"]
    OptionalParams --> PrebookingParams["PrebookingParams"]
```

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:64-677]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java:37-90]()

### Key Configuration Parameters

#### Basic Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `mode` | Mode identifier for DRT service | "drt" |
| `stopDuration` | Minimum duration for vehicle stops (seconds) | Required |
| `numberOfThreads` | Number of threads for parallel insertion calculation | Available processors |
| `operationalScheme` | Service scheme: door2door, stopbased, or serviceAreaBased | door2door |

#### Operational Schemes

DRT supports three operational schemes, defined by the `operationalScheme` parameter:

1. **door2door**: Provides direct pickup and dropoff at requested locations
2. **stopbased**: Services between predefined stops (requires `transitStopFile`)
3. **serviceAreaBased**: Service within a defined area (requires `drtServiceAreaShapeFile`)

#### Fleet Parameters

- **vehiclesFile**: XML file specifying the vehicle fleet (format according to dvrp_vehicles_v1.dtd)
- **transitStopFile**: For stopbased scheme, defines available stops
- **drtServiceAreaShapeFile**: For serviceAreaBased scheme, defines service area boundary

#### Optimization Constraints

The optimization constraints control the quality of service provided to passengers:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `maxWaitTime` | Maximum passenger wait time (seconds) | Required |
| `maxTravelTimeAlpha` | Factor for maximum travel time calculation | Required |
| `maxTravelTimeBeta` | Constant for maximum travel time calculation (seconds) | Required |
| `rejectRequestIfMaxWaitOrTravelTimeViolated` | Whether to reject requests violating constraints | true |

The maximum travel time for a passenger is calculated as:
```
maxTravelTime = maxTravelTimeAlpha * directTravelTime + maxTravelTimeBeta
```

#### Insertion Search Strategies

DRT provides three insertion search strategies:

1. **ExtensiveInsertionSearch**: Examines all possible insertion points (slower but complete)
2. **SelectiveInsertionSearch**: Uses heuristics to reduce the search space (faster)
3. **RepeatedSelectiveInsertionSearch**: Applies selective search multiple times with relaxed constraints

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:79-193]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/extensive/ExtensiveInsertionSearchParams.java]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/selective/SelectiveInsertionSearchParams.java]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/repeatedselective/RepeatedSelectiveInsertionSearchParams.java]()

## DRT Operations

### Request Handling Process

```mermaid
graph TD
    Request["DrtRequest Creation"] --> Inserter["DefaultUnplannedRequestInserter"]
    Inserter --> Generator["InsertionGenerator"]
    
    Generator --> Filter["Filter Vehicles\nRemove infeasible vehicles"]
    Filter --> Find["Find Insertions\nGenerate feasible pickup-dropoff pairs"]
    Find --> Calculate["Calculate Costs\nCompute detour and cost"]
    
    Calculate --> Best["Select Best\nChoose lowest-cost insertion"]
    Best --> Schedule["Update Schedule\nAdd pickup and dropoff tasks"]
    
    subgraph "Insertion Constraints"
        CapacityCheck["Check vehicle capacity"]
        TimeWindowCheck["Check time windows"]
        DetourCheck["Check maximum detour"]
        WaitTimeCheck["Check maximum wait time"]
    end
    
    Filter --> CapacityCheck
    Find --> TimeWindowCheck
    Calculate --> DetourCheck
    Calculate --> WaitTimeCheck
```

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java:100-180]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java:159-244]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculator.java:30-34]()

### Insertion Process Details

When a DRT request is submitted, the system performs the following steps to handle it:

1. **Request Creation**: A `DrtRequest` object is created with pickup/dropoff locations and time constraints
2. **Vehicle Filtering**: Infeasible vehicles (e.g., those too far away or fully occupied) are filtered out
3. **Insertion Point Generation**: For each feasible vehicle, possible pickup and dropoff insertion points are generated
4. **Cost Calculation**: For each insertion option, the system calculates:
   - Detour time (additional travel time for the vehicle)
   - Waiting time for the passenger
   - Delay impact on existing passengers
5. **Best Insertion Selection**: The insertion with the lowest cost is selected
6. **Schedule Update**: The selected vehicle's schedule is updated with new pickup and dropoff tasks

#### Insertion Point Indexing

The `InsertionGenerator` uses a specific indexing system for pickup and dropoff points:

Pickup insertion points are indexed as follows:
- `pickupIdx == 0`: Pickup at/after the current vehicle position
- `0 < pickupIdx <= stops.size()`: Pickup at/after stop `pickupIdx - 1`

Dropoff insertion points are indexed as follows:
- `dropoffIdx == pickupIdx`: Dropoff directly after pickup
- `pickupIdx < dropoffIdx <= stops.size()`: Dropoff at/after stop `dropoffIdx - 1`

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java:71-96]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java:159-244]()

### Vehicle Management

#### Vehicle Entry

The `VehicleEntry` class represents the current state of a DRT vehicle, including:
- Current location and time
- Occupancy status (current and at future stops)
- Planned stops sequence
- Available slack time

The system tracks vehicles through the `VehicleDataEntryFactoryImpl`, which creates `VehicleEntry` objects that encapsulate all relevant information for insertion calculations.

#### Vehicle Scheduling

The DRT system manages vehicle schedules through the following task types:
- **StayTask**: Vehicle waiting at a location
- **StopTask**: Vehicle serving passengers (pickup/dropoff)
- **DriveTask**: Vehicle moving between locations

When a request is inserted into a vehicle's schedule, the system may:
- Add new stop tasks for pickup and dropoff
- Modify existing stop tasks (if pickup/dropoff occurs at the same location)
- Add or adjust drive tasks between stops

#### Idle Vehicle Management

Idle vehicles are managed in several ways:
- **Stay in place**: Vehicles can wait at their current location
- **Return to depot**: After a specified timeout (`returnToDepotTimeout`), vehicles can return to designated depots
- **Rebalancing**: Vehicles can be proactively relocated to areas with expected demand

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImpl.java:42-151]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/EmptyVehicleRelocator.java:42-85]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java:96-123]()

## Advanced Features

### Rebalancing

Rebalancing is the process of repositioning idle vehicles to areas with expected future demand. It's configured through `RebalancingParams`:

```xml
<parameterset type="rebalancing">
    <param name="interval" value="1800"/>
    <!-- Other rebalancing parameters -->
</parameterset>
```

The rebalancing process occurs at specified intervals (configurable via the `interval` parameter) and involves:
1. Identifying idle vehicles available for rebalancing
2. Determining target zones based on expected demand or historical patterns
3. Assigning vehicles to zones to minimize total relocation distance

The `DefaultDrtOptimizer` calls the rebalancing strategy at regular intervals specified in the configuration, and the `EmptyVehicleRelocator` handles the actual movement of vehicles to their target locations.

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/rebalancing/RebalancingParams.java]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java:109-123]()

### Pre-booking

DRT supports pre-booked requests through the `PrebookingParams` configuration:

```xml
<parameterset type="prebooking">
    <param name="prebookingTimeBoundary" value="900"/>
    <param name="bookingReconsiderationInterval" value="60"/>
</parameterset>
```

Pre-booked requests allow passengers to book their trips in advance. These requests are:
1. Submitted ahead of the desired departure time
2. Initially assigned to vehicles based on the current state
3. Periodically reconsidered as new real-time requests arrive

This feature is particularly useful for simulating services that handle both immediate and advance bookings, such as many real-world DRT systems.

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/prebooking/PrebookingParams.java]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:323-326]()

### Request Retry

If a request cannot be immediately accommodated, it can be placed in a retry queue using `DrtRequestInsertionRetryParams`:

```xml
<parameterset type="drtRequestInsertionRetry">
    <param name="maxRequestAge" value="900"/>
    <param name="reevaluationInterval" value="60"/>
</parameterset>
```

The retry mechanism:
- Keeps requests in a queue for up to `maxRequestAge` seconds
- Attempts to insert them at regular intervals (`reevaluationInterval`)
- Rejects them permanently if they exceed the maximum age

This feature helps improve service rates during peak demand and handle temporarily unavailable vehicles.

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DrtRequestInsertionRetryParams.java]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java:168-180]()

### DRT Speed-Up

For large-scale simulations, DRT offers performance optimizations through `DrtSpeedUpParams`:

```xml
<parameterset type="drtSpeedUp">
    <param name="intervalDetailedIteration" value="10"/>
    <param name="intervalDetailedBeforeIteration" value="3"/>
</parameterset>
```

This feature allows for:
- Teleporting vehicles instead of simulating detailed movement in certain iterations
- Estimating trip times based on previous iterations
- Significantly reducing computational load while maintaining realistic results

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:90-96]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeModule.java:90-96]()

## Running DRT Simulations

### Basic Setup

To run a basic DRT simulation:

```java
// Load configuration
Config config = ConfigUtils.loadConfig(configPath, new MultiModeDrtConfigGroup(), new DvrpConfigGroup());

// Create controller
Controler controler = DrtControlerCreator.createControler(config, false);

// Run simulation
controler.run();
```

The `DrtControlerCreator` handles all the necessary setup, including:
- Creating a scenario with DRT route factories
- Adding the required modules (DvrpModule, MultiModeDrtModule)
- Configuring QSim components

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java:39-90]()
- [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunDrtExampleIT.java:98-112]()

### Multi-Mode Configuration

For simulations with multiple DRT services (e.g., different fleet types or service areas):

```java
MultiModeDrtConfigGroup multiModeDrtConfig = new MultiModeDrtConfigGroup();

// First DRT service
DrtConfigGroup drtConfig1 = new DrtConfigGroup();
drtConfig1.setMode("drt_premium");
// Configure service 1
multiModeDrtConfig.addParameterSet(drtConfig1);

// Second DRT service
DrtConfigGroup drtConfig2 = new DrtConfigGroup();
drtConfig2.setMode("drt_pooled");
// Configure service 2
multiModeDrtConfig.addParameterSet(drtConfig2);

// Load configuration with multiple DRT services
Config config = ConfigUtils.loadConfig(configPath, multiModeDrtConfig, new DvrpConfigGroup());
```

The `MultiModeDrtModule` will ensure that all configured DRT services are properly set up and can operate simultaneously in the simulation.

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtConfigGroup.java:37-90]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/MultiModeDrtModule.java:34-49]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/examples/RunMultiModeDrtExample.java:40-64]()

## Summary

The DRT extension provides a flexible framework for simulating various types of on-demand transportation services. Key features include:

1. **Flexible Operational Schemes**:
   - Door-to-door service
   - Stop-based service (similar to flexible transit)
   - Service area-based operations

2. **Advanced Request Handling**:
   - Sophisticated insertion algorithms
   - Request retry capabilities
   - Pre-booking support

3. **Vehicle Management**:
   - Dynamic scheduling and rerouting
   - Rebalancing strategies
   - Depot return for idle vehicles

4. **Performance Optimization**:
   - Multi-threaded request processing
   - Selective insertion search strategies
   - Simulation speed-up options

5. **Multi-Mode Support**:
   - Multiple DRT services can operate simultaneously
   - Services can be configured with different parameters

By configuring these features appropriately, DRT can model a wide range of transportation services from simple taxis to complex ride-sharing and demand-responsive transit systems.

Sources:
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtConfigGroup.java:64-677]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java:51-158]()
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java:54-181]()

---

# Page: Emissions Analysis

# Emissions Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionAnalysisModule.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionAnalysisModule.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionHandler.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionHandler.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionModule.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionModule.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionUtils.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionUtils.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaColdEmissionFactor.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaColdEmissionFactor.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaColdEmissionFactorKey.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaColdEmissionFactorKey.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaVehicleAttributes.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaVehicleAttributes.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaWarmEmissionFactor.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaWarmEmissionFactor.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaWarmEmissionFactorKey.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaWarmEmissionFactorKey.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionAnalysisModule.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionAnalysisModule.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionHandler.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionHandler.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/CreateEmissionConfig.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/CreateEmissionConfig.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/RunAverageEmissionToolOfflineExample.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/RunAverageEmissionToolOfflineExample.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/RunDetailedEmissionToolOfflineExample.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/RunDetailedEmissionToolOfflineExample.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/package-info.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/package-info.java)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/utils/EmissionsConfigGroup.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/utils/EmissionsConfigGroup.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModule.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModule.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase1.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase1.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase2.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase2.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase3.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase3.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase4.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase4.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase6.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestColdEmissionAnalysisModuleCase6.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestHbefaColdEmissionFactorKey.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestHbefaColdEmissionFactorKey.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestHbefaVehicleAttributes.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestHbefaVehicleAttributes.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestHbefaWarmEmissionFactorKey.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestHbefaWarmEmissionFactorKey.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModule.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModule.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase1.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase1.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase2.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase2.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase3.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase3.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase4.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase4.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase5.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleCase5.java)
- [contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleTrafficSituations.java](contribs/emissions/src/test/java/org/matsim/contrib/emissions/TestWarmEmissionAnalysisModuleTrafficSituations.java)

</details>



## Purpose and Scope

The Emissions Analysis module allows MATSim to calculate vehicle emissions during transport simulations. It integrates the Handbook Emission Factors for Road Transport (HBEFA) methodology to analyze both warm emissions (during normal vehicle operation) and cold emissions (from vehicle cold starts). This module enables environmental impact assessment of different transport scenarios by generating emission events that can be analyzed alongside other simulation outputs.

For information about accessibility analysis which may also be of interest for environmental assessment, see [Accessibility Analysis](#3.3).

## System Architecture

The emissions module consists of several core components that work together to calculate and output emission data during simulations:

```mermaid
flowchart TD
    subgraph "Core Components"
        direction TB
        EM["EmissionModule"] --> WEH["WarmEmissionHandler"]
        EM --> CEH["ColdEmissionHandler"]
        WEH --> WEAM["WarmEmissionAnalysisModule"]
        CEH --> CEAM["ColdEmissionAnalysisModule"]
    end

    subgraph "Input Data"
        EFT["Emission Factor Tables"] --> |"Load factors"| EM
        subgraph "Vehicle Information"
            VT["VehicleTypes"]
            VA["HbefaVehicleAttributes"]
        end
        VT --> |"Provides\nvehicle data"| WEAM
        VT --> |"Provides\nvehicle data"| CEAM
        VA --> |"Used to\ncategorize"| WEAM
        VA --> |"Used to\ncategorize"| CEAM
        RTM["Road Type Mapping"] --> |"Provides\nroad types"| WEAM
    end

    subgraph "MATSim Core"
        EM <--> |"Registers\nhandlers"| EventsManager
        EventsManager --> |"Link/Vehicle\nevents"| WEH
        EventsManager --> |"Vehicle traffic\nevents"| CEH
        WEAM --> |"Emission\nevents"| EventsManager
        CEAM --> |"Emission\nevents"| EventsManager
    end

    subgraph "Configuration"
        ECG["EmissionsConfigGroup"] --> |"Controls\ncalculation"| EM
        ECG --> |"Controls\nlookup behavior"| WEAM
        ECG --> |"Controls\nlookup behavior"| CEAM
    end
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionModule.java](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionHandler.java](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionHandler.java](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionAnalysisModule.java](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionAnalysisModule.java]()

## Emission Calculation Process

The emissions module calculates two types of emissions:

1. **Warm Emissions**: Emitted during normal vehicle operation
2. **Cold Emissions**: Produced after a vehicle cold start

### Warm Emission Calculation Flow

```mermaid
sequenceDiagram
    participant EV as EventsManager
    participant WEH as WarmEmissionHandler
    participant WEAM as WarmEmissionAnalysisModule
    participant EFT as EmissionFactorTables

    EV->>WEH: LinkEnterEvent
    WEH->>WEH: Store linkId and time
    EV->>WEH: LinkLeaveEvent
    WEH->>WEH: Calculate travelTime
    WEH->>WEAM: checkVehicleInfoAndCalculateWarmEmissions()
    WEAM->>WEAM: Extract vehicle information
    WEAM->>WEAM: Determine traffic situation
    WEAM->>EFT: Look up emission factors
    WEAM->>WEAM: Calculate emissions 
    WEAM->>EV: throwWarmEmissionEvent()
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionHandler.java:82-193](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionAnalysisModule.java:209-344]()

### Cold Emission Calculation Flow

```mermaid
sequenceDiagram
    participant EV as EventsManager
    participant CEH as ColdEmissionHandler
    participant CEAM as ColdEmissionAnalysisModule
    participant EFT as EmissionFactorTables

    EV->>CEH: VehicleLeavesTrafficEvent
    CEH->>CEH: Store stopEngineTime
    EV->>CEH: VehicleEntersTrafficEvent
    CEH->>CEH: Calculate parkingDuration
    CEH->>CEAM: checkVehicleInfoAndCalculateWColdEmissions()
    CEAM->>CEAM: Extract vehicle information
    CEAM->>EFT: Look up emission factors
    CEAM->>CEAM: Calculate emissions
    CEAM->>EV: throwColdEmissionEvent()
    EV->>CEH: LinkLeaveEvent
    CEH->>CEH: Track accumulated distance
    CEH->>CEAM: Calculate distance-based emissions
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionHandler.java:85-123](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionAnalysisModule.java:103-193]()

### Emission Factor Lookup

The module supports two main approaches for emission factor lookup:

1. **Detailed lookup**: Using specific vehicle attributes (technology, size class, emission concept)
2. **Average lookup**: Using average emission factors for vehicle categories

```mermaid
flowchart TD
    Start[Start lookup] --> Config{Lookup\nBehavior?}
    Config -->|onlyTryDetailedElseAbort| Detailed[Try detailed table]
    Config -->|tryDetailedThenTechnologyAverageElseAbort| Detailed
    Config -->|tryDetailedThenTechnologyAverageThenAverageTable| Detailed
    Config -->|directlyTryAverageTable| Average[Try average table]
    
    Detailed --> DetailedFound{Found?}
    DetailedFound -->|Yes| ReturnDetailed[Return detailed factor]
    DetailedFound -->|No| TryHbefa4[Try Hbefa4 conversion]
    
    TryHbefa4 --> Hbefa4Found{Found?}
    Hbefa4Found -->|Yes| ReturnHbefa4[Return converted factor]
    Hbefa4Found -->|No| TechAvg{Try technology\naverage?}
    
    TechAvg -->|Yes| TryTechAvg[Try '<technology>;average;average']
    TechAvg -->|No| Abort[Abort with exception]
    
    TryTechAvg --> TechAvgFound{Found?}
    TechAvgFound -->|Yes| ReturnTechAvg[Return tech-avg factor]
    TechAvgFound -->|No| TryAvgTable{Try average\ntable?}
    
    TryAvgTable -->|Yes| Average
    TryAvgTable -->|No| Abort
    
    Average --> AverageFound{Found?}
    AverageFound -->|Yes| ReturnAverage[Return average factor]
    AverageFound -->|No| Abort
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionAnalysisModule.java:366-546](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/ColdEmissionAnalysisModule.java:195-392]()

## Emission Calculation Methods

The module supports two computation methods for warm emissions:

### 1. Average Speed Method

This method determines the traffic situation based on the average speed and then applies the corresponding emission factors.

```mermaid
flowchart LR
    AvgSpeed[Average Speed] --> TrafficSit[Determine Traffic Situation]
    TrafficSit --> |FREEFLOW/HEAVY/SATURATED/STOPANDGO| EF[Apply Emission Factors]
    EF --> Calculate[Calculate Emissions]
```

### 2. Stop-and-Go Fraction Method

This method calculates what fraction of the link was traversed in free-flow versus stop-and-go conditions, and applies emission factors accordingly.

```mermaid
flowchart LR
    Link[Link Travel] --> FracCalc[Calculate Stop&Go Fraction]
    FracCalc --> |Free-flow Portion| FF[Apply Free-flow Factors]
    FracCalc --> |Stop&Go Portion| SG[Apply Stop&Go Factors]
    FF --> Combine[Combine Emissions]
    SG --> Combine
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/WarmEmissionAnalysisModule.java:285-326](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/utils/EmissionsConfigGroup.java:56-58]()

## Vehicle Categories and Attributes

HBEFA classifies vehicles into categories and attributes:

### Vehicle Categories

```mermaid
classDiagram
    class HbefaVehicleCategory {
        <<enumeration>>
        PASSENGER_CAR
        HEAVY_GOODS_VEHICLE
        LIGHT_COMMERCIAL_VEHICLE
        MOTORCYCLE
        COACH
        URBAN_BUS
        NON_HBEFA_VEHICLE
    }
```

### Vehicle Attributes Structure

```mermaid
classDiagram
    class HbefaVehicleAttributes {
        String hbefaTechnology
        String hbefaSizeClass
        String hbefaEmConcept
        setHbefaTechnology()
        setHbefaSizeClass()
        setHbefaEmConcept()
        getHbefaTechnology()
        getHbefaSizeClass()
        getHbefaEmConcept()
    }
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/HbefaVehicleAttributes.java](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionUtils.java:312-340]()

## Configuration Options

The emissions module is highly configurable through the `EmissionsConfigGroup`:

| Configuration Parameter | Description | Values |
|------------------------|-------------|--------|
| `emissionsComputationMethod` | Method for calculating warm emissions | `StopAndGoFraction`, `AverageSpeed` |
| `detailedVsAverageLookupBehavior` | Controls how emission factors are looked up | `onlyTryDetailedElseAbort`, `tryDetailedThenTechnologyAverageElseAbort`, `tryDetailedThenTechnologyAverageThenAverageTable`, `directlyTryAverageTable` |
| `averageWarmEmissionFactorsFile` | Path to average warm emission factors file | file path |
| `averageColdEmissionFactorsFile` | Path to average cold emission factors file | file path |
| `detailedWarmEmissionFactorsFile` | Path to detailed warm emission factors file | file path |
| `detailedColdEmissionFactorsFile` | Path to detailed cold emission factors file | file path |
| `hbefaTableConsistencyCheckingLevel` | Controls validation of HBEFA tables | `allCombinations`, `consistent`, `none` |
| `nonScenarioVehicles` | Handling of vehicles not in scenario | `ignore`, `abort` |
| `writingEmissionsEvents` | Whether to write emission events to output | `true`, `false` |
| `handleHighAverageSpeeds` | Whether to cap speeds higher than free-flow | `true`, `false` |

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/utils/EmissionsConfigGroup.java:56-314]()

## Setting Up the Emissions Module

To use the emissions module, you need:

1. **HBEFA Emission Factor Tables**: Files containing emission factors for different vehicle types, road types, and traffic situations
2. **Vehicle Type Definitions**: Vehicles with appropriate HBEFA attributes
3. **Road Type Mapping**: Each network link must have an HBEFA road type attribute

### Configuration Example

```xml
<module name="emissions">
  <!-- Emission factors files -->
  <param name="averageWarmEmissionFactorsFile" value="path/to/average_warm_factors.txt" />
  <param name="averageColdEmissionFactorsFile" value="path/to/average_cold_factors.txt" />
  <param name="detailedWarmEmissionFactorsFile" value="path/to/detailed_warm_factors.txt" />
  <param name="detailedColdEmissionFactorsFile" value="path/to/detailed_cold_factors.txt" />
  
  <!-- Configuration options -->
  <param name="emissionsComputationMethod" value="AverageSpeed" />
  <param name="detailedVsAverageLookupBehavior" value="tryDetailedThenTechnologyAverageThenAverageTable" />
  <param name="nonScenarioVehicles" value="abort" />
  <param name="writingEmissionsEvents" value="true" />
</module>
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/CreateEmissionConfig.java:112-134]()

### Vehicle Definitions

Vehicles must have appropriate HBEFA attributes:

```java
// Example of setting up a vehicle with emission attributes
VehicleType vehicleType = VehicleUtils.getFactory().createVehicleType(Id.create("car", VehicleType.class));
EngineInformation engineInfo = vehicleType.getEngineInformation();

// Set HBEFA attributes
VehicleUtils.setHbefaVehicleCategory(engineInfo, "PASSENGER_CAR");
VehicleUtils.setHbefaTechnology(engineInfo, "petrol");
VehicleUtils.setHbefaSizeClass(engineInfo, "<1,4L");
VehicleUtils.setHbefaEmissionsConcept(engineInfo, "PC-P-Euro-4");

// Create vehicle with this type
Vehicle vehicle = VehicleUtils.getFactory().createVehicle(
    Id.create("vehicle1", Vehicle.class), vehicleType);
```

### Network Setup

All links must have an HBEFA road type:

```java
// Setting HBEFA road type on a link
Link link = network.getLinks().get(Id.createLinkId("link1"));
EmissionUtils.setHbefaRoadType(link, "URB");
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionUtils.java:52-58]()

## Integration into MATSim Workflow

The emissions module can be used in two ways:

### Online Analysis (During Simulation)

```mermaid
flowchart LR
    Config["Configuration"] --> Controler["Controler"]
    Controler --> EM["EmissionModule"]
    EM --> WEH["WarmEmissionHandler"]
    EM --> CEH["ColdEmissionHandler"]
    WEH --> |"Register"| EventsManager["EventsManager"]
    CEH --> |"Register"| EventsManager
    EventsManager --> |"Emission Events"| Output["Output Events File"]
```

### Offline Analysis (Post-Processing)

```mermaid
flowchart LR
    Config["Configuration"] --> EM["EmissionModule"]
    Events["Input Events File"] --> EventsManager["EventsManager"]
    EM --> WEH["WarmEmissionHandler"]
    EM --> CEH["ColdEmissionHandler"]
    WEH --> |"Register"| EventsManager
    CEH --> |"Register"| EventsManager
    EventsManager --> |"Emission Events"| Output["Output Events File"]
```

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/RunDetailedEmissionToolOfflineExample.java:68-97](), [contribs/emissions/src/main/java/org/matsim/contrib/emissions/example/RunAverageEmissionToolOfflineExample.java]()

## HBEFA Tables Format Requirements

The emission module requires HBEFA tables in specific formats:

### Warm Emission Factors Table Structure

The warm emission factors file must contain the following columns:

| Column Name | Description |
|-------------|-------------|
| `VehCat` | Vehicle category (e.g., "PASSENGER_CAR") |
| `Technology` | Engine technology (e.g., "petrol") |
| `SizeClass` | Vehicle size class (e.g., "<1,4L") |
| `Concept` | Emission concept/standard (e.g., "PC-P-Euro-4") |
| `Component` | Pollutant (e.g., "NOx", "PM", "CO2(total)") |
| `RoadCat` | Road category (e.g., "URB", "RUR") |
| `TrafficSit` | Traffic situation (e.g., "Freeflow", "Stop&Go") |
| `V` | Average speed for this traffic situation (km/h) |
| `EF` | Emission factor (g/km) |

### Cold Emission Factors Table Structure

The cold emission factors file must contain:

| Column Name | Description |
|-------------|-------------|
| `VehCat` | Vehicle category |
| `Technology` | Engine technology |
| `SizeClass` | Vehicle size class |
| `Concept` | Emission concept/standard |
| `Component` | Pollutant |
| `ParkingTime` | Parking duration category (hours, 1-13) |
| `Distance` | Distance driven after cold start (km, 1-2) |
| `EF` | Emission factor (g/start) |

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/package-info.java:13-40]()

## Supported Pollutants

The emissions module supports various pollutants defined in the `Pollutant` enum:

| Pollutant | Description |
|-----------|-------------|
| `CO` | Carbon monoxide |
| `CO2_TOTAL` | Total carbon dioxide |
| `FC` | Fuel consumption |
| `HC` | Hydrocarbons |
| `NMHC` | Non-methane hydrocarbons |
| `NOX` | Nitrogen oxides |
| `NO2` | Nitrogen dioxide |
| `PM` | Particulate matter |
| `PM2_5` | Particulate matter (< 2.5 μm) |
| `SO2` | Sulfur dioxide |
| And others | Various additional pollutants |

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/Pollutant.java]()

## Troubleshooting

### Common Issues

1. **Missing Emission Factors**: If the module cannot find appropriate emission factors, check:
   - Correct vehicle attributes in your vehicle types
   - Complete emission factor tables
   - Appropriate `detailedVsAverageLookupBehavior` setting

2. **Zero Emissions**: Check if:
   - Links have proper HBEFA road types
   - Vehicles have valid HBEFA attributes

3. **Performance Issues**: For large simulations, consider:
   - Setting `writingEmissionsEvents` to `false` during simulation, then use offline analysis
   - Using the `AverageSpeed` computation method which is generally faster than `StopAndGoFraction`

### Validation

To ensure correct emissions calculation:

1. Check the summary output from `writeEmissionInformation()` which provides statistics on emissions calculations
2. Validate that emission events are generated for expected vehicles and links
3. Compare emission totals with expected ranges for your scenario

Sources: [contribs/emissions/src/main/java/org/matsim/contrib/emissions/EmissionModule.java:107-122]()

---

# Page: Accessibility Analysis

# Accessibility Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/accessibility/examples/RunAccessibilityExample/config.xml](contribs/accessibility/examples/RunAccessibilityExample/config.xml)
- [contribs/accessibility/examples/RunAccessibilityExample/facilities.xml](contribs/accessibility/examples/RunAccessibilityExample/facilities.xml)
- [contribs/accessibility/examples/RunAccessibilityExample/network.xml](contribs/accessibility/examples/RunAccessibilityExample/network.xml)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityAggregator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityAggregator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationNairobiLandUseLocalCopy.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationNairobiLandUseLocalCopy.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationShutdownListener.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationShutdownListener.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityConfigGroup.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityConfigGroup.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityContributionCalculator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityContributionCalculator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityModule.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityModule.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/ConstantSpeedAccessibilityExpContributionCalculator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/ConstantSpeedAccessibilityExpContributionCalculator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/FacilityDataExchangeInterface.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/FacilityDataExchangeInterface.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/LeastCostPathCalculatorAccessibilityContributionCalculator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/LeastCostPathCalculatorAccessibilityContributionCalculator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/NetworkModeAccessibilityExpContributionCalculator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/NetworkModeAccessibilityExpContributionCalculator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/SpatialGridAggregator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/SpatialGridAggregator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/TripRouterAccessibilityContributionCalculator.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/TripRouterAccessibilityContributionCalculator.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/run/RunAccessibilityExample.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/run/RunAccessibilityExample.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/run/package-info.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/run/package-info.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/AggregationObject.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/AggregationObject.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/Distances.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/Distances.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/GeoserverUpdater.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/GeoserverUpdater.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/LeastCostPathTreeExtended.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/LeastCostPathTreeExtended.java)
- [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/NetworkUtil.java](contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/NetworkUtil.java)
- [contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest.java](contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest.java)
- [contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/NetworkUtilTest.java](contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/NetworkUtilTest.java)
- [contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/TinyAccessibilityTest.java](contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/TinyAccessibilityTest.java)
- [contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/TinyMultimodalAccessibilityTest.java](contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/TinyMultimodalAccessibilityTest.java)
- [contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithBoundingBoxConfigFile/config.xml](contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithBoundingBoxConfigFile/config.xml)
- [contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithBoundingBoxConfigFile/facilities.xml](contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithBoundingBoxConfigFile/facilities.xml)
- [contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithBoundingBoxConfigFile/network.xml](contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithBoundingBoxConfigFile/network.xml)
- [contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithFile/pointFile.csv](contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest/testWithFile/pointFile.csv)
- [contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/TinyAccessibilityTest/output_events.xml.gz](contribs/accessibility/test/input/org/matsim/contrib/accessibility/run/TinyAccessibilityTest/output_events.xml.gz)
- [matsim/src/main/java/org/matsim/matrices/Entry.java](matsim/src/main/java/org/matsim/matrices/Entry.java)

</details>



## Purpose and Scope

The Accessibility Analysis module provides functionality for calculating and analyzing the accessibility of locations in a transport network. Accessibility in this context measures how easily opportunities (such as workplaces, shops, or schools) can be reached from different locations using various transportation modes. This module enables planners and researchers to evaluate the spatial distribution of accessibility and assess the impact of transport infrastructure changes on location accessibility.

This page describes the accessibility module implementation, configuration options, and usage. For information about other analysis tools, see [Emissions Analysis](#3.2) and [Freight Transport](#3.4).

## System Architecture

The accessibility module is implemented as a contribution to the MATSim framework. It integrates with the MATSim controller system and operates primarily after the simulation is complete.

```mermaid
flowchart TD
    subgraph "MATSim Core"
        Controler["Controler"]
        Config["Config"]
        Events["EventsManager"]
        Facilities["ActivityFacilities"]
        Network["Network"]
    end
    
    subgraph "Accessibility Module"
        AccModule["AccessibilityModule"]
        AccConfig["AccessibilityConfigGroup"]
        AccListener["AccessibilityComputationShutdownListener"]
        ContribCalcs["AccessibilityContributionCalculators"]
        FacDataListeners["FacilityDataExchangeListeners"]
    end
    
    subgraph "Calculators"
        NetworkMode["NetworkModeAccessibilityExpContributionCalculator"]
        ConstantSpeed["ConstantSpeedAccessibilityExpContributionCalculator"]
        TripRouter["TripRouterAccessibilityContributionCalculator"]
    end
    
    subgraph "Output"
        CSVWriter["CSVWriter"]
        GeoserverUpdater["GeoserverUpdater"]
    end
    
    Controler --> AccModule
    Config --> AccConfig
    AccConfig --> AccModule
    AccModule --> AccListener
    AccListener --> ContribCalcs
    ContribCalcs --> NetworkMode
    ContribCalcs --> ConstantSpeed
    ContribCalcs --> TripRouter
    AccListener --> FacDataListeners
    FacDataListeners --> CSVWriter
    FacDataListeners --> GeoserverUpdater
    Network --> ContribCalcs
    Facilities --> AccListener
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityModule.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityConfigGroup.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationShutdownListener.java]()

## Accessibility Computation Process

The following diagram illustrates the process flow for accessibility calculations:

```mermaid
sequenceDiagram
    participant Controler
    participant AccessibilityModule
    participant ShutdownListener as AccessibilityComputationShutdownListener
    participant Calculator as AccessibilityContributionCalculator
    participant DataExchange as FacilityDataExchangeInterface
    
    Controler->>AccessibilityModule: install()
    AccessibilityModule->>Controler: addOverridingModule()
    Controler->>ShutdownListener: notifyShutdown()
    ShutdownListener->>Calculator: initialize(measuringPoints, opportunities)
    loop For each origin node
        ShutdownListener->>Calculator: notifyNewOriginNode(nodeId, departureTime)
        loop For each measuring point
            ShutdownListener->>Calculator: computeContributionOfOpportunity(origin, opportunities, departureTime)
            Calculator-->>ShutdownListener: return expSum
            ShutdownListener->>ShutdownListener: calculate accessibility
            ShutdownListener->>DataExchange: setFacilityAccessibilities(facility, time, mode, accessibility)
        end
    end
    ShutdownListener->>DataExchange: finish()
    ShutdownListener->>ShutdownListener: writeCSVFile()
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationShutdownListener.java:90-113](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityModule.java:66-212]()

## Key Components

### AccessibilityModule

The `AccessibilityModule` is the main entry point for accessibility calculations. It extends MATSim's `AbstractModule` and is registered with the controller system. It sets up the accessibility calculation workflow and manages the various components involved.

Key responsibilities:
- Configuring the analysis area (boundary box, network extent, etc.)
- Setting up measuring points
- Registering the appropriate accessibility calculators for each mode
- Configuring output handlers

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityModule.java]()

### AccessibilityConfigGroup

The `AccessibilityConfigGroup` contains all the configuration parameters for accessibility calculations. It extends MATSim's `ReflectiveConfigGroup`.

```mermaid
classDiagram
    class AccessibilityConfigGroup {
        +GROUP_NAME: String
        -accessibilityMeasureType: AccessibilityMeasureType
        -areaOfAccessibilityComputation: AreaOfAccesssibilityComputation
        -boundingBoxTop: double
        -boundingBoxLeft: double
        -boundingBoxRight: double
        -boundingBoxBottom: double
        -tileSize_m: Integer
        -isComputingMode: Set~Modes4Accessibility~
        +setComputingAccessibilityForMode(mode, val)
        +getIsComputingMode()
        +getModes()
        +getTileSize()
        +setTileSize_m(value)
    }

    class AccessibilityMeasureType {
        <<enumeration>>
        logSum
        rawSum
        gravity
    }

    class AreaOfAccesssibilityComputation {
        <<enumeration>>
        fromNetwork
        fromBoundingBox
        fromBoundingBoxHexagons
        fromShapeFile
        fromFacilitiesFile
        fromFacilitiesObject
    }

    class Modes4Accessibility {
        <<enumeration>>
        freespeed
        car
        bike
        walk
        pt
        matrixBasedPt
    }

    AccessibilityConfigGroup --> AccessibilityMeasureType
    AccessibilityConfigGroup --> AreaOfAccesssibilityComputation
    AccessibilityConfigGroup --> Modes4Accessibility
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityConfigGroup.java]()

### Accessibility Contribution Calculators

The module provides different calculators for different modes of transport:

1. **NetworkModeAccessibilityExpContributionCalculator**: Used for network-based modes like car and freespeed. Computes accessibility based on network travel times.

2. **ConstantSpeedAccessibilityExpContributionCalculator**: Used for modes like walk and bike. Assumes constant speed travel.

3. **TripRouterAccessibilityContributionCalculator**: Uses MATSim's trip router for calculation, can be used for more complex routing scenarios.

All calculators implement the `AccessibilityContributionCalculator` interface.

```mermaid
classDiagram
    class AccessibilityContributionCalculator {
        <<interface>>
        +initialize(measuringPoints, opportunities)
        +notifyNewOriginNode(fromNodeId, departureTime)
        +computeContributionOfOpportunity(origin, opportunities, departureTime)
        +getAggregatedMeasurePoints()
        +getAgregatedOpportunities()
        +duplicate()
    }

    class NetworkModeAccessibilityExpContributionCalculator {
        -mode: String
        -travelDisutilityFactory: TravelDisutilityFactory
        -travelTime: TravelTime
        -subNetwork: Network
        +initialize(measuringPoints, opportunities)
        +notifyNewOriginNode(fromNodeId, departureTime)
        +computeContributionOfOpportunity(origin, opportunities, departureTime)
    }

    class ConstantSpeedAccessibilityExpContributionCalculator {
        -mode: String
        -modeSpeed_m_h: double
        +initialize(measuringPoints, opportunities)
        +notifyNewOriginNode(fromNodeId, departureTime)
        +computeContributionOfOpportunity(origin, opportunities, departureTime)
    }

    class TripRouterAccessibilityContributionCalculator {
        -tripRouter: TripRouter
        -mode: String
        +initialize(measuringPoints, opportunities)
        +notifyNewOriginNode(fromNodeId, departureTime)
        +computeContributionOfOpportunity(origin, opportunities, departureTime)
    }

    AccessibilityContributionCalculator <|.. NetworkModeAccessibilityExpContributionCalculator
    AccessibilityContributionCalculator <|.. ConstantSpeedAccessibilityExpContributionCalculator
    AccessibilityContributionCalculator <|.. TripRouterAccessibilityContributionCalculator
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityContributionCalculator.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/NetworkModeAccessibilityExpContributionCalculator.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/ConstantSpeedAccessibilityExpContributionCalculator.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/TripRouterAccessibilityContributionCalculator.java]()

### Data Exchange Listeners

The `FacilityDataExchangeInterface` provides a way to consume and process accessibility results. The module includes several implementations:

1. **CSVWriter**: Writes accessibility values to CSV files.
2. **GeoserverUpdater**: Pushes accessibility data to a GeoServer instance for web visualization.
3. **AccessibilityAggregator**: Aggregates accessibility values.

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/FacilityDataExchangeInterface.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/GeoserverUpdater.java](), [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityAggregator.java]()

## Configuring Accessibility Analysis

The accessibility analysis can be configured using the `AccessibilityConfigGroup`. Below are the key configuration options:

### Analysis Area Configuration

The area for accessibility computation can be defined in multiple ways:

1. **From Network**: Uses the extents of the network
2. **From Bounding Box**: Uses a user-defined bounding box
3. **From Bounding Box Hexagons**: Similar to bounding box but creates hexagon cells
4. **From Shape File**: Uses a shape file to define the area
5. **From Facilities File**: Uses points from a facilities file
6. **From Facilities Object**: Uses facilities provided directly as an object

Example configuration:

```xml
<module name="accessibility">
    <param name="areaOfAccessibilityComputation" value="fromBoundingBox" />
    <param name="boundingBoxBottom" value="0.0" />
    <param name="boundingBoxLeft" value="0.0" />
    <param name="boundingBoxRight" value="200.0" />
    <param name="boundingBoxTop" value="200.0" />
    <param name="tileSize_m" value="100" />
</module>
```

### Transport Modes Configuration

The module can compute accessibility for different transport modes:

```xml
<module name="accessibility">
    <!-- Setting modes to compute -->
    <param name="useCarForAccessibility" value="true" />
    <param name="useBikeForAccessibility" value="true" />
    <param name="useWalkForAccessibility" value="true" />
    <param name="usePtForAccessibility" value="false" />
</module>
```

In code, modes are configured using:

```java
AccessibilityConfigGroup acg = ConfigUtils.addOrGetModule(config, AccessibilityConfigGroup.class);
acg.setComputingAccessibilityForMode(Modes4Accessibility.freespeed, true);
acg.setComputingAccessibilityForMode(Modes4Accessibility.car, true);
acg.setComputingAccessibilityForMode(Modes4Accessibility.bike, true);
acg.setComputingAccessibilityForMode(Modes4Accessibility.walk, true);
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityConfigGroup.java:147-164](), [contribs/accessibility/src/test/java/org/matsim/contrib/accessibility/run/AccessibilityIntegrationTest.java:392-398]()

## Running Accessibility Analysis

To run accessibility analysis, you need to create an `AccessibilityModule` instance, configure it, and add it to the MATSim controller.

### Basic Example

Here's a basic example of setting up accessibility analysis:

```java
// 1. Create an AccessibilityConfigGroup
AccessibilityConfigGroup acg = ConfigUtils.addOrGetModule(config, AccessibilityConfigGroup.class);
acg.setAreaOfAccessibilityComputation(AreaOfAccesssibilityComputation.fromBoundingBox);
acg.setBoundingBoxBottom(0.0);
acg.setBoundingBoxTop(200.0);
acg.setBoundingBoxLeft(0.0);
acg.setBoundingBoxRight(200.0);
acg.setComputingAccessibilityForMode(Modes4Accessibility.freespeed, true);

// 2. Set up the controller with a scenario
Controler controler = new Controler(scenario);

// 3. Create and configure an AccessibilityModule
AccessibilityModule module = new AccessibilityModule();
module.setConsideredActivityType("work"); // Set the type of opportunities to consider

// 4. Add the module to the controller
controler.addOverridingModule(module);

// 5. Run the simulation
controler.run();
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/run/RunAccessibilityExample.java:48-68]()

### Advanced Usage

For more advanced usage, you can:

1. **Add custom data exchange listeners**:
   ```java
   module.addFacilityDataExchangeListener(new MyDataListener());
   ```

2. **Add additional facility data**:
   ```java
   ActivityFacilities densityFacilities = AccessibilityUtils.createFacilityForEachLink(Labels.DENSITIY, scenario.getNetwork());
   module.addAdditionalFacilityData(densityFacilities);
   ```

3. **Configure GeoServer output**:
   ```java
   module.setPushing2Geoserver(true);
   module.setCreateQGisOutput(true);
   ```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationNairobiLandUseLocalCopy.java:84-89]()

## Mathematical Formulation

The accessibility calculation is typically based on a logsum formulation:

$$A_i = \frac{1}{\beta} \ln \left( \sum_j e^{\beta V_{ij}} \right)$$

Where:
- $A_i$ is the accessibility at location $i$
- $\beta$ is the logit scale parameter (from the scoring config)
- $V_{ij}$ is the utility of traveling from $i$ to $j$
- $j$ represents all opportunities

The accessibility can be computed using different formulations:

1. **LogSum**: The default formulation shown above.
2. **RawSum**: Simply sums the utilities without the logsum transformation.
3. **Gravity**: (Currently not implemented) A gravity-based formulation.

The utility calculation varies by mode:
- For **network-based modes** (car, freespeed): Uses network travel times and distances
- For **constant speed modes** (walk, bike): Uses a constant speed for travel time calculation
- For **PT**: Can use either a matrix-based approach or a more detailed simulation

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationShutdownListener.java:198-206]()

## Spatial Analysis Configuration

The module supports different spatial configurations for measuring points:

### Grid-Based Analysis

By default, accessibility is computed on a regular grid of points. The grid cell size is configurable:

```java
acg.setTileSize_m(500); // Set grid cell size to 500 meters
```

### Hexagon-Based Analysis

Instead of square grid cells, hexagons can be used:

```java
acg.setAreaOfAccessibilityComputation(AreaOfAccesssibilityComputation.fromBoundingBoxHexagons);
acg.setTileSize_m(500); // Set hexagon size to 500 meters
```

### Custom Measuring Points

You can also provide custom measuring points:

```java
// Load measuring points from a facilities file
acg.setAreaOfAccessibilityComputation(AreaOfAccesssibilityComputation.fromFacilitiesFile);
acg.setMeasuringPointsFile("measuringPoints.xml");

// Or directly set a facilities object
acg.setAreaOfAccessibilityComputation(AreaOfAccesssibilityComputation.fromFacilitiesObject);
acg.setMeasuringPointsFacilities(measuringPoints);
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityModule.java:90-132]()

## Output and Visualization

### CSV Output

By default, accessibility results are written to CSV files with the following format:

| id | x_coordinate | y_coordinate | time | freespeed_accessibility | car_accessibility | bike_accessibility | walk_accessibility | additional_data |
|----|--------------|--------------|------|------------------------|-------------------|-------------------|-------------------|----------------|
| 1  | 50.0         | 50.0         | 28800| 2.207                  | 2.205             | 2.264             | 1.869             | ...            |
| 2  | 50.0         | 150.0        | 28800| 2.207                  | 2.207             | 2.264             | 1.869             | ...            |
| ...| ...          | ...          | ...  | ...                    | ...               | ...               | ...               | ...            |

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationShutdownListener.java:216-260]()

### GeoServer Integration

For web visualization, the module can push data to a GeoServer instance:

```java
module.setPushing2Geoserver(true);
```

This creates a PostGIS-compatible database that can be visualized through GeoServer. The data includes accessibility values for each mode as attributes of the geometry features.

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/utils/GeoserverUpdater.java:177-208]()

### QGIS Output

For desktop GIS analysis, the module can create QGIS-compatible shapefiles:

```java
module.setCreateQGisOutput(true);
```

You can also create standardized visualizations:

```java
VisualizationUtils.createQGisOutputRuleBasedStandardColorRange(
    actType,
    mode.toString(),
    envelope,
    workingDirectory,
    scenarioCRS,
    -3.5, // Lower bound
    3.5,  // Upper bound
    9,    // Range
    10    // Population threshold
);
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/AccessibilityComputationNairobiLandUseLocalCopy.java:94-110]()

## Example: Running Accessibility Analysis

Below is a complete example of setting up and running accessibility analysis:

```java
// 1. Create a config with accessibility configuration
Config config = ConfigUtils.createConfig(new AccessibilityConfigGroup());
AccessibilityConfigGroup acg = ConfigUtils.addOrGetModule(config, AccessibilityConfigGroup.class);

// 2. Configure the area of computation (using a bounding box)
acg.setAreaOfAccessibilityComputation(AreaOfAccesssibilityComputation.fromBoundingBox);
acg.setBoundingBoxBottom(0.0);
acg.setBoundingBoxTop(200.0);
acg.setBoundingBoxLeft(0.0);
acg.setBoundingBoxRight(200.0);

// 3. Set grid/tile size
acg.setTileSize_m(100);

// 4. Configure transport modes
acg.setComputingAccessibilityForMode(Modes4Accessibility.freespeed, true);
acg.setComputingAccessibilityForMode(Modes4Accessories.car, true);
acg.setComputingAccessibilityForMode(Modes4Accessories.bike, true);
acg.setComputingAccessibilityForMode(Modes4Accessories.walk, true);

// 5. Set up the scenario
Scenario scenario = ScenarioUtils.loadScenario(config);

// 6. Get all facility types to analyze
List<String> activityTypes = AccessibilityUtils.collectAllFacilityOptionTypes(scenario);

// 7. Create and configure the controller
Controler controler = new Controler(scenario);

// 8. Set up an accessibility module for each activity type
for (String actType : activityTypes) {
    AccessibilityModule module = new AccessibilityModule();
    module.setConsideredActivityType(actType);
    controler.addOverridingModule(module);
}

// 9. Run the simulation
controler.run();
```

Sources: [contribs/accessibility/src/main/java/org/matsim/contrib/accessibility/run/RunAccessibilityExample.java:40-69]()

## Conclusion

The Accessibility Analysis module provides a powerful framework for evaluating location accessibility in MATSim simulations. It supports multiple transport modes, different spatial configurations, and various output formats for further analysis and visualization. By integrating seamlessly with the MATSim controller system, it enables accessibility analysis to be part of the simulation workflow.

---

# Page: Freight Transport

# Freight Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DefaultDemandGenerationSpecification.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DefaultDemandGenerationSpecification.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecification.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecification.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecificationForParcelDelivery.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecificationForParcelDelivery.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtils.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtils.java)
- [contribs/application/src/test/java/org/matsim/freightDemandGeneration/DemandReaderFromCSVTest.java](contribs/application/src/test/java/org/matsim/freightDemandGeneration/DemandReaderFromCSVTest.java)
- [contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationTest.java](contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationTest.java)
- [contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtilsTest.java](contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtilsTest.java)
- [contribs/application/test/input/org/matsim/freightDemandGeneration/testCarrierCSV_parcels.csv](contribs/application/test/input/org/matsim/freightDemandGeneration/testCarrierCSV_parcels.csv)
- [contribs/application/test/input/org/matsim/freightDemandGeneration/testDemandCSV_parcels.csv](contribs/application/test/input/org/matsim/freightDemandGeneration/testDemandCSV_parcels.csv)
- [contribs/application/test/input/org/matsim/freightDemandGeneration/testPopulation.xml](contribs/application/test/input/org/matsim/freightDemandGeneration/testPopulation.xml)
- [contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/ChangeCommercialJobOperatorTest.java](contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/ChangeCommercialJobOperatorTest.java)
- [contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/DefaultCommercialServiceScoreTest.java](contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/DefaultCommercialServiceScoreTest.java)
- [contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/IsTheRightCustomerScoredTest.java](contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/IsTheRightCustomerScoredTest.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierCapabilities.java](contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierCapabilities.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierPlanWriter.java](contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierPlanWriter.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunChessboard.java](contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunChessboard.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunPassengerAlongWithCarriers.java](contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunPassengerAlongWithCarriers.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/CreateDifferentPlansForFreightPopulation.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/CreateDifferentPlansForFreightPopulation.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultIntegrateExistingTrafficToSmallScaleCommercialImpl.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultIntegrateExistingTrafficToSmallScaleCommercialImpl.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/IntegrateExistingTrafficToSmallScaleCommercial.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/IntegrateExistingTrafficToSmallScaleCommercial.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrix.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrix.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleAvailabilityAllocator.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleAvailabilityAllocator.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleSelection.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleSelection.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/data/GetGenerationRates.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/data/GetGenerationRates.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysis.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysis.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreator.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreator.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreatorForOSM_Data.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreatorForOSM_Data.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SCTUtils.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SCTUtils.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtilsTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtilsTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGenerationTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGenerationTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrixTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrixTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysisTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysisTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/RunCreateDataDistributionOfStructureDataTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/RunCreateDataDistributionOfStructureDataTest.java)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_startPerZone_10pt.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_startPerZone_10pt.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_stopPerZone_10pt.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_stopPerZone_10pt.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/dataDistributionPerZone.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/dataDistributionPerZone.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose1.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose1.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose2.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose2.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose3.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose3.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose4.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose4.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose5.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose5.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/commercialFacilities.xml.gz](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/commercialFacilities.xml.gz)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/test.output_events.xml.gz](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/test.output_events.xml.gz)

</details>



This page documents MATSim's freight transport capabilities, which allow for detailed simulation of goods movement and commercial traffic. The module provides a carrier-based simulation framework for modeling freight transportation, including large-scale shipments and small-scale commercial traffic. For passenger transport simulation, see [MATSim Overview](#1).

## Core Freight Concepts

The freight module in MATSim is built around a carrier-based system where freight movement is conducted by carriers that have vehicles, service requests or shipments, and optimized plans.

```mermaid
graph TD
    subgraph "Freight Core Concepts"
        Carrier["Carrier"]
        CarrierCapabilities["CarrierCapabilities"]
        CarrierVehicles["CarrierVehicle(s)"]
        CarrierVehicleTypes["CarrierVehicleType(s)"]
        CarrierServices["CarrierService(s)"]
        CarrierShipments["CarrierShipment(s)"]
        CarrierPlan["CarrierPlan"]
        ScheduledTour["ScheduledTour(s)"]
        VRP["Vehicle Routing Problem"]
        
        Carrier --> CarrierCapabilities
        Carrier --> CarrierServices
        Carrier --> CarrierShipments
        Carrier --> CarrierPlan
        
        CarrierCapabilities --> CarrierVehicles
        CarrierVehicles --> CarrierVehicleTypes
        
        CarrierPlan --> ScheduledTour
        ScheduledTour --> VRP
    end
```

Sources: [contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierCapabilities.java:1-6]()

### Carrier

A carrier represents a company or entity that handles goods transport. Each carrier has:
- A unique ID
- A set of vehicles (fleet)
- A set of services to perform or shipments to transport
- An optimized plan for executing services

### CarrierCapabilities

Defines the operational capabilities of a carrier, including:
- Fleet size (FINITE or INFINITE)
- Available vehicles with their types and locations

### CarrierVehicle

Represents a vehicle belonging to a carrier, with:
- A vehicle type (defining capacity, costs, etc.)
- A depot location (link)
- Time constraints (earliest start, latest end)

### Services vs. Shipments

The freight module supports two types of transport tasks:

1. **CarrierService**: A service to be performed at a specific location
   - Location (link ID)
   - Capacity demand
   - Service duration
   - Time window

2. **CarrierShipment**: Transport of goods from one location to another
   - Pickup location and time window
   - Delivery location and time window
   - Pickup and delivery durations
   - Capacity demand

```mermaid
classDiagram
    class Carrier {
        +Id~Carrier~ id
        +Set~CarrierService~ services
        +Set~CarrierShipment~ shipments
        +CarrierPlan selectedPlan
        +CarrierCapabilities capabilities
    }
    
    class CarrierService {
        +Id~CarrierService~ id
        +Id~Link~ serviceLinkId
        +int capacityDemand
        +double serviceDuration
        +TimeWindow timeWindow
    }
    
    class CarrierShipment {
        +Id~CarrierShipment~ id
        +Id~Link~ pickupLinkId
        +Id~Link~ deliveryLinkId
        +int capacityDemand
        +double pickupDuration
        +double deliveryDuration
        +TimeWindow pickupTimeWindow
        +TimeWindow deliveryTimeWindow
    }
    
    class CarrierVehicle {
        +Id~Vehicle~ id
        +Id~Link~ locationId
        +VehicleType type
        +double earliestStartTime
        +double latestEndTime
    }
    
    Carrier "1" -- "*" CarrierService: has
    Carrier "1" -- "*" CarrierShipment: has
    Carrier "1" -- "1" CarrierCapabilities: has
    CarrierCapabilities "1" -- "*" CarrierVehicle: contains
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:59-133]()

## Freight Module Integration

The freight module integrates with MATSim through the `CarrierModule` and several extension points:

```mermaid
flowchart TD
    subgraph "MATSim Core"
        Controller["Controler"]
        Events["EventsManager"]
        Scoring["ScoringFunctionFactory"]
        Replanning["StrategyManagerFactory"]
    end
    
    subgraph "Freight Module"
        CarrierModule["CarrierModule"]
        CarrierAgent["CarrierAgent"]
        FreightConfigGroup["FreightCarriersConfigGroup"]
        CarrierPlanStrategyManager["CarrierStrategyManager"]
        CarrierScoringFunction["CarrierScoringFunction"]
        JspritBuilder["JspritBuilder"]
    end
    
    Controller -->|"addOverridingModule()"| CarrierModule
    CarrierModule -->|"binds"| CarrierAgent
    CarrierModule -->|"registers"| Events
    
    CarrierModule -->|"binds"| CarrierPlanStrategyManager
    CarrierModule -->|"binds"| CarrierScoringFunction
    
    FreightConfigGroup -->|"configures"| CarrierModule
    JspritBuilder -->|"solves VRP for"| CarrierAgent
```

Sources: [contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunPassengerAlongWithCarriers.java:1-5](), [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:576-586]()

### Configuration Setup

To use the freight module, you need to add the `FreightCarriersConfigGroup` to your MATSim configuration:

```java
// Add freight config group
FreightCarriersConfigGroup freightConfig = ConfigUtils.addOrGetModule(config, FreightCarriersConfigGroup.class);

// Configure freight settings
freightConfig.setCarriersFile("path/to/carriers.xml");
freightConfig.setCarriersVehicleTypesFile("path/to/vehicleTypes.xml");
freightConfig.setTimeWindowHandling(FreightCarriersConfigGroup.TimeWindowHandling.enforceBeginnings);
freightConfig.setTravelTimeSliceWidth(1800);
```

Then add the `CarrierModule` to your controller:

```java
controller.addOverridingModule(new CarrierModule());
controller.addOverridingModule(new AbstractModule() {
    @Override
    public void install() {
        bind(CarrierStrategyManager.class).toProvider(new YourCarrierStrategyManagerFactory());
        bind(CarrierScoringFunctionFactory.class).to(YourCarrierScoringFunctionFactory.class);
    }
});
```

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:578-586](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:251-266]()

## Freight Demand Generation

MATSim provides tools for generating freight demand, either from CSV input files or through algorithmic generation.

### CSV-based Demand Generation

The `FreightDemandGeneration` tool allows reading carrier and demand information from CSV files:

```mermaid
flowchart TD
    InputCSV["Carrier/Demand CSV Files"] --> DemandReader["DemandReaderFromCSV/CarrierReaderFromCSV"]
    DemandReader --> CheckConsistency["Check Demand Consistency"]
    CheckConsistency --> GenerateDemand["Generate Carriers and Demand"]
    GenerateDemand --> CarriersPlan["Carriers with Services/Shipments"]
    CarriersPlan --> SolveVRP["Solve VRP (JSprit)"]
    SolveVRP --> SimulationReady["Simulation-Ready Carriers"]
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:57-61](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:53-54]()

#### Carrier CSV Format

The carrier CSV file requires the following columns:
- `carrierName`: Unique identifier for the carrier
- `vehicleTypes`: Semicolon-separated list of vehicle types used
- `numberOfDepots`: Number of depots for this carrier
- `selectedVehicleDepots`: Optional specific depot locations (link IDs)
- `areaOfAdditionalDepots`: Optional areas for placing depots
- `fleetSize`: Either "finite" or "infinite"
- `vehicleStartTime`: Earliest start time for vehicles
- `vehicleEndTime`: Latest end time for vehicles
- `jspritIterations`: Number of iterations for routing optimization

#### Demand CSV Format

The demand CSV file requires:
- `carrierName`: Which carrier handles this demand
- `demandToDistribute`: Total demand units to distribute
- `numberOfJobs`: Number of service/shipment jobs
- Additional columns for locations, time windows, etc.

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java:246-254](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:363-372]()

### Algorithmic Demand Generation

For more complex scenarios, demand can be generated algorithmically using:

1. **SmallScaleCommercialTrafficGeneration**: For local delivery and service traffic
2. **Custom demand generators**: For specific freight patterns

```mermaid
flowchart TD
    subgraph "Input Data"
        LanduseData["Land Use Data"]
        ZoningData["Zoning Data"]
        EmploymentData["Employment Data"]
        NetworkData["Network Data"]
    end
    
    subgraph "Demand Generation"
        TrafficVolume["TrafficVolumeGeneration"]
        TripDistribution["TripDistributionMatrix"]
        CreateCarriers["Create Carriers"]
        CreateServices["Create Services/Shipments"]
    end
    
    LanduseData --> TrafficVolume
    ZoningData --> TrafficVolume
    EmploymentData --> TrafficVolume
    
    TrafficVolume --> TripDistribution
    NetworkData --> TripDistribution
    
    TripDistribution --> CreateCarriers
    CreateCarriers --> CreateServices
    
    CreateServices --> SolveVRP["Solve VRP (JSprit)"]
    SolveVRP --> OptimizedPlans["Optimized Carrier Plans"]
```

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:93-102](), [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java:1-15]()

## Small-Scale Commercial Traffic Generation

The small-scale commercial traffic module extends the freight framework to model:

1. **Commercial Person Traffic**: Business-related person movement (e.g., service calls)
2. **Goods Traffic**: Small-scale goods transport (e.g., package delivery)

### Workflow

```mermaid
flowchart TD
    subgraph "Input"
        ShapeFiles["Zone/Landuse/Building Shapefiles"]
        DataDistribution["Data Distribution per Zone"]
        VehicleTypes["Vehicle Types"]
        Network["Network"]
    end
    
    subgraph "Processing"
        CreateTrafficVolume["TrafficVolumeGeneration"]
        DistributeTrips["TripDistribution"]
        CreateCarriers["CreateCarriers"]
        SolveVRP["Solve Vehicle Routing (JSprit)"]
        HandleUnserved["Handle Unserved Services"]
    end
    
    subgraph "Output"
        OptimizedCarriers["Carriers with Optimized Plans"]
        GeneratedPlans["Population Plans"]
    end
    
    ShapeFiles --> CreateTrafficVolume
    DataDistribution --> CreateTrafficVolume
    Network --> DistributeTrips
    
    CreateTrafficVolume --> DistributeTrips
    DistributeTrips --> CreateCarriers
    VehicleTypes --> CreateCarriers
    
    CreateCarriers --> SolveVRP
    SolveVRP --> HandleUnserved
    HandleUnserved --> OptimizedCarriers
    
    OptimizedCarriers --> GeneratedPlans
```

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:180-321]()

### Traffic Volume Generation

Traffic volumes are generated based on:
- Employment data by sector
- Land use patterns
- Zone characteristics

For each zone and purpose, a traffic volume is calculated for:
- Origin trips (starting in the zone)
- Destination trips (ending in the zone)

### Trip Distribution

Trips are distributed between zones using a gravity model:
- Trips from zone i to zone j depend on the "mass" of both zones
- Distance decay function with a resistance factor

### Example Usage

To generate small-scale commercial traffic:

```
java -cp matsim-libs.jar org.matsim.smallScaleCommercialTrafficGeneration.GenerateSmallScaleCommercialTrafficDemand \
  /path/to/config.xml \
  --pathToDataDistributionToZones data/distribution.csv \
  --pathToCommercialFacilities facilities.xml.gz \
  --sample 0.1 \
  --jspritIterations 100 \
  --creationOption createNewCarrierFile \
  --smallScaleCommercialTrafficType completeSmallScaleCommercialTraffic \
  --zoneShapeFileName zones.shp \
  --zoneShapeFileNameColumn name \
  --shapeCRS EPSG:3857
```

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:231-234](), [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java:82-96]()

## Solving the Vehicle Routing Problem

After generating demand, MATSim uses the JSprit library to solve the Vehicle Routing Problem (VRP) for each carrier.

### JSprit Integration

```mermaid
flowchart TD
    subgraph "Carrier Data"
        CarrierVehicles["Carrier Vehicles"]
        CarrierServices["Carrier Services"]
        CarrierShipments["Carrier Shipments"]
    end
    
    subgraph "JSprit VRP Solver"
        BuildVRP["Build VRP Problem"]
        ConfigureAlgorithm["Configure Algorithm"]
        RunOptimization["Run Optimization"]
        ExtractSolution["Extract Solution"]
    end
    
    subgraph "MATSim Simulation"
        CarrierPlan["Create Carrier Plan"]
        ScheduledTours["Create Scheduled Tours"]
        PopulationPlans["Generate Population Plans"]
    end
    
    CarrierVehicles --> BuildVRP
    CarrierServices --> BuildVRP
    CarrierShipments --> BuildVRP
    
    BuildVRP --> ConfigureAlgorithm
    ConfigureAlgorithm --> RunOptimization
    RunOptimization --> ExtractSolution
    
    ExtractSolution --> CarrierPlan
    CarrierPlan --> ScheduledTours
    ScheduledTours --> PopulationPlans
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:513-520](), [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:346-404]()

### Handling Unhandled Services

Sometimes not all services can be handled by the initial optimization. The `UnhandledServicesSolution` interface provides strategies to resolve this:

1. Identify carriers with unhandled services
2. Adjust service durations or vehicle operating times
3. Re-solve the VRP
4. Repeat until all services are handled or maximum iterations reached

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java:46-121](), [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java:1-22]()

## Converting Carrier Plans to MATSim Population

To integrate with MATSim's simulation, carrier plans are converted to population plans:

```mermaid
flowchart TD
    subgraph "Carrier Plans"
        CarrierPlan["Carrier Plan"]
        ScheduledTour["Scheduled Tour"]
        TourActivities["Tour Activities"]
    end
    
    subgraph "Population Plans"
        Person["Person (Driver)"]
        Plan["Plan"]
        Activities["Activities and Legs"]
        Vehicle["Vehicle"]
    end
    
    CarrierPlan --> ScheduledTour
    ScheduledTour --> TourActivities
    
    TourActivities --> Activities
    ScheduledTour --> Vehicle
    
    Activities --> Plan
    Vehicle --> Person
    Plan --> Person
```

Each driver (person) in the population gets:
- A plan with activities corresponding to the carrier's tour
- Vehicle assignment
- Activity types: commercial_start, service, pickup, delivery, commercial_end

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java:182-262]()

## Customizing Freight Simulation

### Custom Vehicle Selection

Implement the `VehicleSelection` interface to define custom vehicle selection logic:

```java
public class YourCustomVehicleSelection implements VehicleSelection {
    @Override
    public List<String> getAllCategories() {
        // Define your categories
    }
    
    @Override
    public OdMatrixEntryInformation getOdMatrixEntryInformation(int purpose, 
                                                               String modeORvehType, 
                                                               String smallScaleCommercialTrafficType) {
        // Define your vehicle selection logic
    }
}
```

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java:1-80](), [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleSelection.java:1-10]()

### Custom Unhandled Services Solution

Implement the `UnhandledServicesSolution` interface to customize how unhandled services are resolved:

```java
public class YourCustomUnhandledServicesSolution implements UnhandledServicesSolution {
    @Override
    public void tryToSolveAllCarriersCompletely(Scenario scenario, 
                                               List<Carrier> nonCompleteSolvedCarriers) {
        // Your custom logic
    }
    
    @Override
    public int changeServiceTimePerStop(Carrier carrier, 
                                      CarrierAttributes attributes,
                                      ServiceDurationPerCategoryKey key,
                                      int additionalTravelBufferPerIterationInMinutes) {
        // Your custom logic
    }
}
```

Sources: [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java:18-185](), [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java:8-30]()

## Conclusion

The freight transport module in MATSim provides a flexible framework for simulating goods movement and commercial traffic. From large-scale logistics to small-scale local deliveries, the carrier-based system allows modeling realistic freight patterns. By integrating with JSprit for vehicle routing optimization and MATSim's event-based simulation, it enables detailed analysis of freight operations and their impacts on the transportation system.

For detailed examples and more specific freight applications, see [Small-Scale Commercial Traffic](#3.4.2) and [Large-Scale Freight Demand](#3.4.1).

---

# Page: Large-Scale Freight Demand

# Large-Scale Freight Demand

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DefaultDemandGenerationSpecification.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DefaultDemandGenerationSpecification.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecification.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecification.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecificationForParcelDelivery.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecificationForParcelDelivery.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java)
- [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtils.java](contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtils.java)
- [contribs/application/src/test/java/org/matsim/freightDemandGeneration/DemandReaderFromCSVTest.java](contribs/application/src/test/java/org/matsim/freightDemandGeneration/DemandReaderFromCSVTest.java)
- [contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationTest.java](contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationTest.java)
- [contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtilsTest.java](contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtilsTest.java)
- [contribs/application/test/input/org/matsim/freightDemandGeneration/testCarrierCSV_parcels.csv](contribs/application/test/input/org/matsim/freightDemandGeneration/testCarrierCSV_parcels.csv)
- [contribs/application/test/input/org/matsim/freightDemandGeneration/testDemandCSV_parcels.csv](contribs/application/test/input/org/matsim/freightDemandGeneration/testDemandCSV_parcels.csv)
- [contribs/application/test/input/org/matsim/freightDemandGeneration/testPopulation.xml](contribs/application/test/input/org/matsim/freightDemandGeneration/testPopulation.xml)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierCapabilities.java](contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierCapabilities.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierPlanWriter.java](contribs/freight/src/main/java/org/matsim/freight/carriers/CarrierPlanWriter.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunChessboard.java](contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunChessboard.java)
- [contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunPassengerAlongWithCarriers.java](contribs/freight/src/main/java/org/matsim/freight/carriers/usecases/chessboard/RunPassengerAlongWithCarriers.java)

</details>



This page describes how to generate and simulate large-scale freight transportation demand within MATSim. It focuses on the FreightDemandGeneration system, which enables users to create realistic freight demand based on input data such as carriers, vehicle types, and demand specifications. For small-scale commercial traffic simulation, see [Small-Scale Commercial Traffic](#3.4.2).

## 1. System Overview

The large-scale freight demand generation system enables the creation of freight carriers and demand patterns for simulation. It supports both service-based operations (single delivery locations) and shipment-based operations (pickup and delivery pairs).

### Architecture

```mermaid
graph TD
    subgraph "Input Files"
        CSV1["Carrier CSV"]
        CSV2["Demand CSV"]
        NET["Network"]
        POP["Population\n(optional)"]
        SHP["Shape File\n(optional)"]
        VEH["Carrier Vehicle Types"]
    end

    subgraph "FreightDemandGeneration System"
        FDG["FreightDemandGeneration"]
        CCR["CarrierReaderFromCSV"]
        DRF["DemandReaderFromCSV"]
        SPEC["DemandGenerationSpecification"]
        UTIL["FreightDemandGenerationUtils"]
    end

    subgraph "Output"
        CAR["Carriers"]
        SERV["CarrierServices"]
        SHIP["CarrierShipments"]
        PLAN["CarrierPlans\n(when solving VRP)"]
    end

    CSV1 --> CCR
    CSV2 --> DRF
    NET --> FDG
    POP --> FDG
    SHP --> FDG
    VEH --> FDG

    FDG --> CCR
    FDG --> DRF
    FDG --> SPEC
    FDG --> UTIL

    CCR --> CAR
    DRF --> SERV
    DRF --> SHIP
    FDG --> PLAN

    CAR --> MATSim["MATSim Simulation"]
    SERV --> MATSim
    SHIP --> MATSim
    PLAN --> MATSim
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:62-107](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:53-62](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java:51-53]()

## 2. Core Components

The system consists of several core components working together to generate freight demand:

### Components Overview

```mermaid
classDiagram
    class FreightDemandGeneration {
        +call()
        +createCarrier()
        +createDemand()
        +solveSelectedSolution()
    }
    
    class DemandReaderFromCSV {
        +readAndCreateDemand()
        +readDemandInformation()
        +createDemandForCarriers()
        +createServices()
        +createShipments()
    }
    
    class CarrierReaderFromCSV {
        +readAndCreateCarrierFromCSV()
        +readCarrierInformation()
        +createNewCarrierAndAddVehicleTypes()
    }
    
    class DemandGenerationSpecification {
        <<interface>>
        +getDemandToDistribute()
        +calculateServiceDuration()
        +calculatePickupDuration()
        +calculateDeliveryDuration()
    }
    
    class DefaultDemandGenerationSpecification {
        +calculateServiceDuration()
        +calculatePickupDuration()
        +calculateDeliveryDuration()
    }
    
    class Carrier {
        +CarrierCapabilities capabilities
        +Map~Id, CarrierService~ services
        +Map~Id, CarrierShipment~ shipments
    }
    
    FreightDemandGeneration --> DemandReaderFromCSV: uses
    FreightDemandGeneration --> CarrierReaderFromCSV: uses
    FreightDemandGeneration --> DemandGenerationSpecification: uses
    DemandGenerationSpecification <|.. DefaultDemandGenerationSpecification: implements
    DemandReaderFromCSV ..> Carrier: modifies
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:61-168](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecification.java:11-72]()

### Key Files and Classes

| Component | Purpose |
|-----------|---------|
| `FreightDemandGeneration` | Main command-line tool that orchestrates the entire process |
| `CarrierReaderFromCSV` | Reads carrier information from CSV and creates carrier entities |
| `DemandReaderFromCSV` | Reads demand information and creates services/shipments |
| `DemandGenerationSpecification` | Interface for calculating demand and durations |
| `DefaultDemandGenerationSpecification` | Default implementation of demand calculations |
| `FreightDemandGenerationUtils` | Utility methods for demand generation |

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:61-62](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java:51-52](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:53-54]()

## 3. Input Data Requirements

The freight demand generation requires specific input data files to function properly.

### Carrier CSV Format

The carrier CSV file contains information about logistics operators (carriers) and their fleets. The required columns include:

| Column | Description |
|--------|-------------|
| `carrierName` | Unique identifier for the carrier |
| `vehicleTypes` | Semicolon-separated list of vehicle types this carrier can use |
| `numberOfDepots` | Number of depots for this carrier |
| `selectedVehicleDepots` | Specific link IDs for depots (optional) |
| `areaOfAdditionalDepots` | Areas where additional depots can be located (optional) |
| `fleetSize` | "finite" or "infinite" fleet size setting |
| `vehicleStartTime` | Time when vehicles start their operations (seconds) |
| `vehicleEndTime` | Time when vehicles end their operations (seconds) |
| `jspritIterations` | Number of iterations for the routing algorithm |

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java:61-98](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/CarrierReaderFromCSV.java:262-303]()

### Demand CSV Format

The demand CSV file specifies the freight demand to be generated:

| Column | Description |
|--------|-------------|
| `carrierName` | Carrier that handles this demand |
| `demandToDistribute` | Total amount of demand to distribute (e.g., number of packages) |
| `numberOfJobs` | Number of service/shipment jobs to create |
| `shareOfPopulationWithFirstJobElement` | Share of population to assign service/pickup |
| `areasFirstJobElement` | Areas for service/pickup locations |
| `firstJobElementTimePerUnit` | Time needed per demand unit for service/pickup |
| `firstJobElementStartTime`/`EndTime` | Time window for service/pickup |
| `shareOfPopulationWithSecondJobElement` | Share of population for delivery (only for shipments) |
| `areasSecondJobElement` | Areas for delivery locations (only for shipments) |
| `secondJobElementTimePerUnit` | Time needed per demand unit for delivery |
| `secondJobElementStartTime`/`EndTime` | Time window for delivery |

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:67-133](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:382-436]()

### Vehicle Types File

A standard MATSim carriers vehicle types XML file is required to define the vehicle types used by carriers.

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:292-301]()

## 4. Demand Generation Process

The demand generation process consists of several steps as illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant FDG as FreightDemandGeneration
    participant CReader as CarrierReaderFromCSV
    participant DReader as DemandReaderFromCSV
    participant JSprit as JSprit Solver
    participant MATSim as MATSim Simulation

    User->>FDG: Execute with configuration
    FDG->>FDG: Prepare config and scenario
    FDG->>CReader: Read/create carriers
    CReader->>CReader: Read carrier information
    CReader->>CReader: Check carrier consistency
    CReader->>CReader: Create carriers with vehicles
    CReader-->>FDG: Return carriers
    
    FDG->>DReader: Read/create demand
    DReader->>DReader: Read demand information
    DReader->>DReader: Check demand consistency
    
    alt Service-based demand
        DReader->>DReader: Create services
    else Shipment-based demand
        DReader->>DReader: Create shipments
    end
    
    DReader-->>FDG: Return with demand added to carriers
    
    opt Solve VRP
        FDG->>JSprit: Run JSprit for route optimization
        JSprit-->>FDG: Return optimized carrier plans
    end
    
    opt Run MATSim
        FDG->>MATSim: Run simulation
        MATSim-->>FDG: Return simulation results
    end
    
    FDG-->>User: Return completed scenario
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:179-230]()

### 1. Configuration and Initialization

The process begins with configuration setup:

```java
Config config = prepareConfig(lastMATSimIteration, networkCRS);
// Set network and network change events
setNetworkAndNetworkChangeEvents(config, networkPathOfOtherNetwork, networkChangeEventsFilePath);
// Prepare vehicles
prepareVehicles(config, vehicleTypesFileLocation);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:186-197]()

### 2. Carrier Creation

Carriers are created based on the CSV input or loaded from an existing file:

```java
createCarrier(scenario, selectedCarrierInputOption, csvCarrierPath, indexShape,
    defaultJspritIterations, crsTransformationFromNetworkAndShape);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:213-216](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:314-347]()

### 3. Demand Creation

Demand (services or shipments) is created and assigned to carriers:

```java
createDemand(selectedDemandGenerationOption, scenario, csvDemandPath, indexShape, populationFilePath,
    selectedPopulationSamplingOption, selectedPopulationOption, Boolean.parseBoolean(combineSimilarJobs),
    crsTransformationFromNetworkAndShape);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:219-221](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:364-448]()

### 4. Solving and Simulation

Finally, the vehicle routing problem is solved and optionally simulated:

```java
Controller controller = prepareController(scenario);
solveSelectedSolution(selectedSolution, config, controller);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:223-227](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:479-503]()

## 5. Service vs. Shipment Demand Types

The system supports two main types of freight demand: services and shipments.

### Services

Services represent a single location where a delivery or other service is performed:

```mermaid
graph LR
    Depot[("Depot\nLink")] --> Service[("Service Location\nLink")]
    Service --> Depot
    
    class Depot round
    class Service round
```

Service creation is handled by:

```java
if (newDemandInformationElement.getTypeOfDemand().equals("service"))
    createServices(scenario, newDemandInformationElement, indexShape, population,
            crsTransformationNetworkAndShape, demandGenerationSpecification);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:591-593](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:613-741]()

### Shipments

Shipments represent a pickup and delivery operation with distinct locations:

```mermaid
graph LR
    Depot[("Depot\nLink")] --> Pickup[("Pickup Location\nLink")]
    Pickup --> Delivery[("Delivery Location\nLink")]
    Delivery --> Depot
    
    class Depot round
    class Pickup round
    class Delivery round
```

Shipment creation is handled by:

```java
else if (newDemandInformationElement.getTypeOfDemand().equals("shipment"))
    createShipments(scenario, newDemandInformationElement, indexShape, population,
            crsTransformationNetworkAndShape, demandGenerationSpecification);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:594-596]()

## 6. Demand Distribution Strategies

The system offers several strategies for distributing demand across the network:

### Link-Based Distribution

Demand can be distributed directly to specific links in the network:

```java
if (!record.get("locationsOfFirstJobElement").isBlank())
    builder.setLocationsOfFirstJobElement(record.get("locationsOfFirstJobElement").split(";"));
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:406-407](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:666-673]()

### Area-Based Distribution

Demand can be distributed within specific areas defined by a shapefile:

```java
if (!record.get("areasFirstJobElement").isBlank())
    builder.setAreasFirstJobElement(record.get("areasFirstJobElement").split(";"));
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:401-402](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:478-494]()

### Population-Based Distribution

Demand can be distributed based on population attributes:

```java
if (shareOfPopulationWithThisService == null) {
    numberOfJobs = newDemandInformationElement.getNumberOfJobs();
    if (population != null)
        log.warn("You have a population but no share of the population for the demand. The number of jobs will be set to the number of jobs you set in the csv file. The population will not be used for the demand generation.");
}
else if (population == null)
    throw new RuntimeException("No population found although input parameter <ShareOfPopulationWithThisDemand> is set");
else {
    double sampleSizeInputPopulation = (double) population.getAttributes().getAttribute("sampleSize");
    double sampleTo = (double) population.getAttributes().getAttribute("samplingTo");
    String samplingOption = String.valueOf(population.getAttributes().getAttribute("samplingOption"));
    
    if (areasForServiceLocations != null)
        possiblePersonsForService = findPossiblePersons(population, areasForServiceLocations, indexShape,
            crsTransformationNetworkAndShape);
    else
        possiblePersonsForService.putAll(population.getPersons());
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandReaderFromCSV.java:630-648](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtils.java:66-116]()

## 7. Command-Line Options

The freight demand generation tool can be run from the command line with various options:

| Option | Description |
|--------|-------------|
| `--output` | Path to output folder |
| `--carrierOption` | How to get/create carriers: `readCarrierFile`, `createCarriersFromCSV`, `addCSVDataToExistingCarrierFileData` |
| `--demandOption` | Demand generation method: `useDemandFromCarrierFile`, `createDemandFromCSV`, `createDemandFromCSVAndUsePopulation` |
| `--populationOption` | Population usage: `useHolePopulation`, `usePopulationInShape`, `useNoPopulation` |
| `--populationSamplingOption` | Sampling method: `createMoreLocations`, `increaseDemandOnLocation`, `noPopulationSampling` |
| `--VRPSolutionsOption` | Solving method: `runJspritAndMATSim`, `runJsprit`, `createNoSolutionAndOnlyWriteCarrierFile` |
| `--network` | Path to network file |
| `--shapeFileLocation` | Path to shapefile for spatial distribution |
| `--inputDemandCSV` | Path to demand CSV file |
| `--inputCarrierCSV` | Path to carrier CSV file |

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:96-160]()

Example usage:

```bash
java -jar matsim-application.jar generate-freight-demand \
  --output ./output \
  --carrierOption createCarriersFromCSV \
  --demandOption createDemandFromCSVAndUsePopulation \
  --populationOption usePopulationInShape \
  --populationSamplingOption createMoreLocations \
  --VRPSolutionsOption runJspritAndMATSim \
  --carrierVehicleFileLocation vehicleTypes.xml \
  --network network.xml \
  --inputCarrierCSV carriers.csv \
  --inputDemandCSV demand.csv \
  --populationFileLocation population.xml
```

Sources: [contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationTest.java:32-55]()

## 8. Customization with DemandGenerationSpecification

For advanced use cases, the demand generation behavior can be customized by implementing the `DemandGenerationSpecification` interface:

```java
public interface DemandGenerationSpecification {
    int getDemandToDistribute(DemandReaderFromCSV.DemandInformationElement demandInformationElement,
                          HashMap<Id<Person>, Person> possiblePersonsFirstJobElement, 
                          HashMap<Id<Person>, Person> possiblePersonsSecondJobElement);
    double calculateServiceDuration(Integer serviceDurationPerUnit, int demandForThisService);
    double calculatePickupDuration(Integer pickupDurationPerUnit, int demandForThisShipment);
    double calculateDeliveryDuration(Integer deliveryDurationPerUnit, int demandForThisShipment);
    // Additional methods...
}
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecification.java:11-72]()

A specialized example is the `DemandGenerationSpecificationForParcelDelivery` class, which implements custom demand distribution for parcel deliveries:

```java
DemandGenerationSpecification demandGenerationSpecificationForParcelDelivery = 
    new DemandGenerationSpecificationForParcelDelivery(0.5, 2.0, true);
new FreightDemandGeneration(demandGenerationSpecificationForParcelDelivery).execute(...);
```

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/DemandGenerationSpecificationForParcelDelivery.java:30-35](), [contribs/application/src/test/java/org/matsim/freightDemandGeneration/FreightDemandGenerationTest.java:63-98]()

## 9. Practical Examples

### Basic Example: Creating Carriers and Demand

```java
// Create a basic configuration
Config config = ConfigUtils.createConfig();
config.network().setInputFile("network.xml");

// Set up freight carriers configuration
FreightCarriersConfigGroup freightConfig = ConfigUtils.addOrGetModule(config, FreightCarriersConfigGroup.class);
freightConfig.setCarriersVehicleTypesFile("vehicleTypes.xml");

// Load scenario
Scenario scenario = ScenarioUtils.loadScenario(config);

// Create carriers and demand from CSV files
Path carrierCSV = Path.of("carriers.csv");
Path demandCSV = Path.of("demand.csv");
ShpOptions.Index shapeIndex = null; // No shape file in this example

// Read carriers
CarrierReaderFromCSV.readAndCreateCarrierFromCSV(
    scenario, freightConfig, carrierCSV, shapeIndex, 
    100, null, null);

// Read demand
DemandReaderFromCSV.readAndCreateDemand(
    scenario, demandCSV, shapeIndex, true, 
    null, null, null, new DefaultDemandGenerationSpecification());

// Prepare controller and run
Controller controller = ControllerUtils.createController(scenario);
controller.addOverridingModule(new CarrierModule());
controller.run();
```

Sources: [contribs/application/src/test/java/org/matsim/freightDemandGeneration/DemandReaderFromCSVTest.java:38-43](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:458-466]()

### Population-Based Demand Example

```java
// Load population
Population population = PopulationUtils.readPopulation("population.xml");

// Prepare population for freight demand
FreightDemandGenerationUtils.preparePopulation(
    population, 0.5, 1.0, "changeNumberOfLocationsWithDemand");

// Optional: Reduce population to shape area
ShpOptions shp = new ShpOptions(Path.of("shapefile.shp"), "WGS84", null);
ShpOptions.Index index = shp.createIndex("DISTRICT");
FreightDemandGenerationUtils.reducePopulationToShapeArea(population, index);

// Create demand using population
DemandReaderFromCSV.readAndCreateDemand(
    scenario, demandCSV, index, false, 
    null, population, "DISTRICT", new DefaultDemandGenerationSpecification());
```

Sources: [contribs/application/src/test/java/org/matsim/freightDemandGeneration/DemandReaderFromCSVTest.java:76-80](), [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGenerationUtils.java:177-199]()

## 10. Summary

The MATSim large-scale freight demand generation system provides a flexible framework for creating realistic freight transportation demand. Key features include:

1. Support for both services (single-point operations) and shipments (pickup-delivery pairs)
2. Multiple demand distribution strategies (link-based, area-based, population-based)
3. Integration with population data for more realistic demand patterns
4. Customizable demand generation through the `DemandGenerationSpecification` interface
5. Integration with JSprit for vehicle routing problem solutions
6. Full integration with MATSim for complete transportation simulation

By combining these capabilities, users can generate and simulate complex freight transportation scenarios at large scales.

Sources: [contribs/application/src/main/java/org/matsim/freightDemandGeneration/FreightDemandGeneration.java:57-61]()

---

# Page: Small-Scale Commercial Traffic

# Small-Scale Commercial Traffic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/ChangeCommercialJobOperatorTest.java](contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/ChangeCommercialJobOperatorTest.java)
- [contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/DefaultCommercialServiceScoreTest.java](contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/DefaultCommercialServiceScoreTest.java)
- [contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/IsTheRightCustomerScoredTest.java](contribs/commercialTrafficApplications/src/test/java/org/matsim/contrib/commercialTrafficApplications/jointDemand/IsTheRightCustomerScoredTest.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/CreateDifferentPlansForFreightPopulation.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/CreateDifferentPlansForFreightPopulation.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultIntegrateExistingTrafficToSmallScaleCommercialImpl.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultIntegrateExistingTrafficToSmallScaleCommercialImpl.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/IntegrateExistingTrafficToSmallScaleCommercial.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/IntegrateExistingTrafficToSmallScaleCommercial.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrix.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrix.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleAvailabilityAllocator.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleAvailabilityAllocator.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleSelection.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleSelection.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/data/GetGenerationRates.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/data/GetGenerationRates.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysis.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysis.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreator.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreator.java)
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreatorForOSM_Data.java](contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreatorForOSM_Data.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SCTUtils.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SCTUtils.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtilsTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtilsTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGenerationTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGenerationTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrixTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrixTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysisTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysisTest.java)
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/RunCreateDataDistributionOfStructureDataTest.java](contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/RunCreateDataDistributionOfStructureDataTest.java)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_startPerZone_10pt.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_startPerZone_10pt.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_stopPerZone_10pt.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/TrafficVolume_commercialPersonTraffic_stopPerZone_10pt.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/dataDistributionPerZone.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/dataDistributionPerZone.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose1.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose1.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose2.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose2.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose3.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose3.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose4.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose4.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose5.csv](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/calculatedData/odMatrix_commercialPersonTraffic_total_purpose5.csv)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/commercialFacilities.xml.gz](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/commercialFacilities.xml.gz)
- [contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/test.output_events.xml.gz](contribs/small-scale-traffic-generation/test/input/org/matsim/smallScaleCommercialTrafficGeneration/test.output_events.xml.gz)

</details>



The Small-Scale Commercial Traffic module provides functionality for generating and simulating local commercial vehicle movements, including delivery services and business trips. This module is part of the MATSim freight simulation ecosystem and complements the larger-scale freight transport modeling (see [Freight Transport](#3.4)).

## Purpose and Scope

This module:
- Generates commercial traffic demand based on spatial data (buildings, land use, zones)
- Creates realistic tour plans for commercial vehicles serving multiple stops
- Supports both commercial person traffic (business trips) and goods delivery traffic
- Integrates with MATSim's freight carrier system for detailed operational modeling
- Produces MATSim-compatible population files that can be used in simulations

The model focuses specifically on small-scale commercial trips like local deliveries, service visits, and business meetings, which are typically not captured in large-scale freight models.

## System Overview

```mermaid
flowchart TD
    subgraph "Input Data"
        config["Config File"]
        zones["Zone Shape File"]
        landuse["Landuse Data"]
        buildings["Buildings Data"]
        dataDistribution["Data Distribution to Zones"]
        facilities["Commercial Facilities"]
    end

    subgraph "Generation Process"
        analysis["Data Analysis\nCreateDataDistributionOfStructureData"]
        volumeGen["Traffic Volume Generation\nTrafficVolumeGeneration"]
        tripDistribution["Trip Distribution\nTripDistributionMatrix"]
        carrierCreation["Carrier Creation"]
        serviceGeneration["Service Generation"]
        vrpSolving["VRP Solving\nsolveSeparatedVRPs()"]
        planCreation["Plan Creation\ncreateCarriersAndDemand()"]
    end

    subgraph "Output"
        carriers["Carrier Files"]
        population["Population File"]
        events["Events"]
    end

    Input --> analysis
    analysis --> volumeGen
    volumeGen --> tripDistribution
    tripDistribution --> carrierCreation
    carrierCreation --> serviceGeneration
    serviceGeneration --> vrpSolving
    vrpSolving --> planCreation
    planCreation --> Output
```

Sources: 
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:94-323]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java:26-141]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java:44-159]()

## Main Components

### Data Preparation and Distribution

The first step in generating small-scale commercial traffic is preparing and analyzing spatial data to determine the distribution of commercial activities.

```mermaid
graph TD
    subgraph "Spatial Data Analysis"
        direction LR
        zones["Zone Shapes"]
        buildings["Building Shapes"] 
        landuse["Landuse Shapes"]
        regions["Region Shapes"]
        
        zones --> indexZones["Index Creation\ngetIndexZones()"]
        buildings --> indexBuildings["Index Creation\ngetIndexBuildings()"]
        landuse --> indexLanduse["Index Creation\ngetIndexLanduse()"]
        regions --> indexRegions["Index Creation\ngetIndexRegions()"]
        
        indexZones --> analysis["LanduseBuildingAnalysis\ncreateInputDataDistribution()"]
        indexBuildings --> analysis
        indexLanduse --> analysis
        indexRegions --> analysis
        
        analysis --> dataDistribution["Data Distribution Per Zone"]
        analysis --> facilities["Commercial Facilities"]
    end
```

The `CreateDataDistributionOfStructureData` class processes GIS shape files to extract information about the spatial distribution of different activities:

- Zone shapes define the spatial units for traffic generation
- Building shapes provide information about commercial activity locations
- Landuse shapes give information about area usage types
- Region shapes define broader areas containing multiple zones

The system converts this spatial data into a distribution of employees, businesses, and other relevant data per zone, which is then used for traffic generation.

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java:26-141]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysis.java:50-416]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java:80-132]()

### Traffic Volume Generation

The next step is generating traffic volumes for each zone based on the data distribution:

```mermaid
flowchart TD
    dataDistribution["Data Distribution Per Zone"] --> trafficVolume["TrafficVolumeGeneration"]
    trafficVolume --> volumeStart["Start Trip Volumes\ncreateTrafficVolume_start()"]
    trafficVolume --> volumeStop["Stop Trip Volumes\ncreateTrafficVolume_stop()"]
    
    volumeStart --> |"per zone, mode, purpose"| startVolume["Zone Start Volumes"]
    volumeStop --> |"per zone, mode, purpose"| stopVolume["Zone Stop Volumes"]
    
    startVolume --> tripMatrix["TripDistributionMatrix"]
    stopVolume --> tripMatrix
    
    tripMatrix --> |"gravity model"| odMatrix["Origin-Destination Matrix"]
```

The traffic volume generation system:

1. Takes the data distribution (employees, businesses, etc.) by zone
2. Applies generation rates to create start and stop trip volumes
3. Separates volumes by purpose (e.g., delivery, service, business meetings)
4. Produces separate volumes for different vehicle types/modes
5. Creates a trip distribution matrix to determine where trips go between zones

The system supports two main traffic types:
- `commercialPersonTraffic`: Business-related person movements
- `goodsTraffic`: Deliveries and goods transport

Each traffic type has different generation rates, vehicle types, and trip purposes.

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGeneration.java:44-159]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/TripDistributionMatrix.java:59-190]()
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGenerationTest.java:52-186]()

### Carrier and Service Generation

Once the traffic volumes and distributions are determined, the system creates carriers and services:

```mermaid
graph TD
    subgraph "Carrier Generation"
        odMatrix["O-D Matrix"] --> carrierGen["generateSmallScaleCommercialTrafficDemand\ncreateCarriers()"]
        carrierGen --> carriers["Carriers"]
        
        carriers --> serviceGen["Service Generation\ncreateServices()"]
        serviceGen --> services["CarrierServices"]
        
        subgraph "Vehicle Types"
            vehTypes["Vehicle Types Selection"]
            vehTypesFile["Vehicle Types File"]
            vehTypesFile --> vehTypes
            vehTypes --> carriers
        end
        
        serviceGen --> |"Tour Creation"| tours["Carrier Tours"]
    end
```

For each origin-destination pair in the trip matrix, the system:

1. Creates carrier objects representing companies/service providers
2. Assigns appropriate vehicle types based on the traffic type and purpose
3. Creates services (deliveries/visits) at the destination locations
4. Associates services with carriers based on the trip matrix

This process produces a full set of carriers with their associated services and vehicles, ready for routing.

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:494-711]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java:6-82]()

### Vehicle Routing and Plan Creation

The final step is solving the vehicle routing problems and creating plans:

```mermaid
flowchart TD
    carriers["Carriers with Services"] --> vrpSolving["solveSeparatedVRPs()"]
    vrpSolving --> |"jsprit solver"| routes["Carrier Routes"]
    
    routes --> |"Replanning for unhandled"| unhandled["UnhandledServicesSolution"]
    unhandled --> |"Adjust service times"| resolvedRoutes["Complete Routes"]
    
    resolvedRoutes --> planCreation["createPlansBasedOnCarrierPlans()"]
    planCreation --> population["MATSim Population"]
```

The system:

1. Takes the carriers with their services
2. Uses the jsprit library to solve the vehicle routing problems
3. Handles services that couldn't be assigned in the initial solution
4. Creates a MATSim population file with agents and plans based on the carrier routes

The system includes a mechanism for handling unhandled services through the `UnhandledServicesSolution` interface, which can adjust service times or make other modifications to ensure all services are handled.

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:346-492]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultUnhandledServicesSolution.java:18-184]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java:181-262]()

## Key Classes and Their Responsibilities

| Class | Responsibility |
|-------|----------------|
| `GenerateSmallScaleCommercialTrafficDemand` | Main command-line tool for generating demand |
| `CreateDataDistributionOfStructureData` | Processes GIS data to create activity distributions |
| `LanduseBuildingAnalysis` | Analyzes landuse and building data |
| `TrafficVolumeGeneration` | Creates traffic volumes by zone and purpose |
| `TripDistributionMatrix` | Distributes trips between zones using gravity models |
| `DefaultVehicleSelection` | Selects appropriate vehicle types |
| `DefaultUnhandledServicesSolution` | Handles services that couldn't be assigned in routes |
| `SmallScaleCommercialTrafficUtils` | Utility methods for various operations |

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:94-323]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/CreateDataDistributionOfStructureData.java:26-141]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseBuildingAnalysis.java:50-416]()

## Traffic Type Definitions

The module supports two main traffic types:

### Commercial Person Traffic

Represents business-related person movements like service calls, business meetings, etc. These are modeled with passenger vehicles like cars.

Key characteristics:
- Single "total" mode for all vehicle types
- Five trip purposes representing different business activities
- Uses car-like vehicles (e.g., `vwCaddy`, `golf1.4`, `e_SpaceTourer`)
- Higher occupancy rates (1.2-1.7 persons per vehicle)

### Goods Traffic

Represents delivery and goods transport activities. These are modeled with a range of commercial vehicles from vans to medium trucks.

Key characteristics:
- Five vehicle types from small vans to trucks (`vehTyp1` to `vehTyp5`)
- Six trip purposes representing different delivery types
- Uses appropriate vehicle types from vans to trucks
- Occupancy rate typically 1 (driver only)

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/DefaultVehicleSelection.java:6-82]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:111-117]()
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/TrafficVolumeGenerationTest.java:58-186]()

## Usage Example

### Command-Line Usage

```
java -jar matsim-libs.jar generate-small-scale-commercial-traffic <CONFIG_PATH> [options]
```

### Required Parameters:

```
--pathToDataDistributionToZones      Path to the data distribution to zones
--pathToCommercialFacilities         Path to the commercial facilities
--sample                             Scaling factor (0-1)
--jspritIterations                   Number of jsprit iterations
--smallScaleCommercialTrafficType    Traffic type (commercialPersonTraffic, goodsTraffic, completeSmallScaleCommercialTraffic)
--zoneShapeFileName                  Path to zone shape file
--zoneShapeFileNameColumn            Name column in zone shape file
--shapeCRS                           Coordinate reference system
```

### Optional Parameters:

```
--carrierFilePath                     Path to existing carrier file
--creationOption                      How to create carriers (useExistingCarrierFileWithSolution, createNewCarrierFile, etc.)
--includeExistingModels               Whether to include existing models
--additionalTravelBufferPerIterationInMinutes  Buffer time for travel
--maxReplanningIterations             Max iterations for replanning
--nameOutputPopulation                Name of output population file
--numberOfPlanVariantsPerAgent        How many plan variants to generate
--resistanceFactor                    Resistance factor for trip distribution (default 0.005)
--network                             Override network file in config
--pathOutput                          Output path
```

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:94-147]()
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java:62-96]()

## Extension Points

The Small-Scale Commercial Traffic module provides several extension points for customization:

```mermaid
graph TD
    subgraph "Extension Interfaces"
        VehicleSelection["VehicleSelection\nCustomize vehicle types and selection"]
        UnhandledServicesSolution["UnhandledServicesSolution\nCustomize handling of unassignable services"]
        IntegrateExistingTraffic["IntegrateExistingTrafficToSmallScaleCommercial\nCustomize integration with existing models"]
        LanduseDataConnection["LanduseDataConnectionCreator\nCustomize landuse to data mapping"]
    end
    
    subgraph "Default Implementations"
        DefaultVehicleSelection["DefaultVehicleSelection"]
        DefaultUnhandledServicesSolution["DefaultUnhandledServicesSolution"]
        DefaultIntegrateExistingTraffic["DefaultIntegrateExistingTrafficToSmallScaleCommercialImpl"]
        DefaultLanduseDataConnection["LanduseDataConnectionCreatorForOSM_Data"]
    end
    
    VehicleSelection --> DefaultVehicleSelection
    UnhandledServicesSolution --> DefaultUnhandledServicesSolution
    IntegrateExistingTraffic --> DefaultIntegrateExistingTraffic
    LanduseDataConnection --> DefaultLanduseDataConnection
```

These interfaces allow customization of various aspects of the generation process:

1. `VehicleSelection` - Customize which vehicle types are used for different purposes
2. `UnhandledServicesSolution` - Customize how to handle services that can't be assigned in routes
3. `IntegrateExistingTrafficToSmallScaleCommercial` - Customize how existing models are integrated
4. `LanduseDataConnectionCreator` - Customize mapping between landuse types and data categories

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/VehicleSelection.java:10-31]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/UnhandledServicesSolution.java:12-33]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/prepare/LanduseDataConnectionCreator.java:12-30]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:189-229]()

## Output Files

The module generates several output files:

1. **Carrier Files**:
   - `output_carriers_noPlans.xml` - Carriers before VRP solving
   - `output_carriers_withPlans.xml` - Carriers with solved routes
   - `output_carriersVehicleTypes.xml.gz` - Vehicle types for carriers

2. **Population Files**:
   - `{modelName}_{trafficType}_{sample}pct_plans.xml.gz` - MATSim population with plans

3. **Analysis Data**:
   - Traffic volume data in the `calculatedData` subdirectory
   - OD matrices in the `calculatedData` subdirectory

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:303-320]()
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/SmallScaleCommercialTrafficUtils.java:181-260]()

## Integration with MATSim

The Small-Scale Commercial Traffic module integrates with MATSim's freight system:

```mermaid
graph TD
    subgraph "MATSim Core"
        Controller["Controller"]
        Config["Config"]
        Scenario["Scenario"]
    end
    
    subgraph "Freight Framework"
        CarrierModule["CarrierModule"]
        CarrierVehicles["CarrierVehicles"]
        CarrierPlans["CarrierPlans"]
    end
    
    subgraph "Small-Scale Commercial Traffic"
        Generator["GenerateSmallScaleCommercialTrafficDemand"]
        TrafficVolumeGen["TrafficVolumeGeneration"]
        VehicleTypes["DefaultVehicleSelection"]
    end
    
    Generator --> Config
    Generator --> Scenario
    Generator --> CarrierVehicles
    Generator --> CarrierPlans
    
    Controller --> CarrierModule
    CarrierModule --> CarrierVehicles
    CarrierModule --> CarrierPlans
```

The generated carriers and population can be:

1. Used directly in a MATSim simulation by adding the carrier module to the controller
2. Combined with other demand sources for a complete simulation
3. Further processed or analyzed using MATSim's analysis tools

The module adds a `CarrierModule` to the MATSim controller and provides custom scoring and strategy modules for carrier operations.

Sources:
- [contribs/small-scale-traffic-generation/src/main/java/org/matsim/smallScaleCommercialTrafficGeneration/GenerateSmallScaleCommercialTrafficDemand.java:578-590]()
- [contribs/small-scale-traffic-generation/src/test/java/org/matsim/smallScaleCommercialTrafficGeneration/RunGenerateSmallScaleCommercialTrafficTest.java:98-153]()

---

# Page: Development Infrastructure

# Development Infrastructure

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
- [pom.xml](pom.xml)

</details>



This page provides an overview of the infrastructure and tooling that powers MATSim's development ecosystem. It covers the build system, project structure, continuous integration, testing framework, and release management processes. For information about extending MATSim with custom modules, see [Custom Extensions](#5.1).

## Project Structure

MATSim is organized as a multi-module Maven project with a hierarchical structure. The codebase is divided into several main components:

```mermaid
graph TD
    subgraph "Main Components"
        root["matsim-all (Root Project)"] --> matsim["matsim (Core)"]
        root --> examples["matsim-examples"]
        root --> benchmark["matsim-benchmark"]
        root --> contribs["contribs (Extensions)"]
    end

    subgraph "Contrib Modules"
        contribs --> accessibility["accessibility"]
        contribs --> drt["drt (Demand Responsive Transport)"]
        contribs --> emissions["emissions"]
        contribs --> freight["freight"]
        contribs --> otfvis["otfvis (Visualization)"]
        contribs --> dots["...other contribs"]
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [pom.xml:9-14](). [contribs/pom.xml:58-103]()

### Core Module Structure

The core MATSim module (`matsim`) contains the fundamental simulation infrastructure and APIs. The contrib modules add specialized functionality on top of the core.

Each module has a standardized Maven structure:
- `src/main/java` - Source code
- `src/main/resources` - Configuration files, data
- `src/test/java` - Test code
- `src/test/resources` - Test data

Sources: [matsim/pom.xml:11-12](), [pom.xml:9-14]()

## Build System

MATSim uses Maven as its build system to manage dependencies, compile code, run tests, and create deployable artifacts.

### Maven Configuration

The root `pom.xml` defines project-wide settings, including:

1. **Java Version**: JDK 21 is used for development
2. **Dependency Management**: Centralized version management for all dependencies
3. **Plugin Configuration**: Build plugins with standardized settings
4. **Build Profiles**: Special configurations for scenarios like releases and code coverage analysis

```mermaid
flowchart TD
    subgraph "Maven Build Process"
        compile["Compile Code"] --> test["Run Tests"]
        test --> package["Package JARs"]
        package --> verify["Run Integration Tests"]
        verify --> install["Install Locally"]
        install --> deploy["Deploy to Repository"]
    end

    subgraph "Maven Profiles"
        release["release"]
        jacoco["jacoco"]
    end

    release -.-> package
    jacoco -.-> test
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key Maven commands used in the project:
- `mvn package`: Builds JARs without running tests
- `mvn install`: Builds and installs JARs in local repository
- `mvn verify`: Runs integration tests
- `mvn deploy`: Publishes artifacts to remote repository

Sources: [pom.xml:388-496](), [pom.xml:498-549](), [README.md:30-41]()

### Dependencies

MATSim manages dependencies through the root `pom.xml` to ensure consistency across modules. Key dependencies include:

- Geographic tools: GeoTools, JTS
- Dependency injection: Google Guice
- Utility libraries: Apache Commons, Guava
- Testing: JUnit 5, Mockito, AssertJ
- Visualization libraries: JOGL, JFreeChart

The dependency versions are centralized in the properties section and dependency management section of the root POM.

Sources: [pom.xml:26-40](), [pom.xml:100-386]()

## Continuous Integration and Deployment

MATSim uses GitHub Actions for continuous integration and deployment. Several workflows automate testing, building, and releasing.

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Tests (verify-push)"]
    CI -- "Pass" --> Review["Code Review"]
    Review -- "Approved & Merged" --> Merge["PR Merged to main"]
    
    Merge --> PR_Deploy["PR-Based Release (deploy-on-pr-merge)"]
    PR_Deploy --> PR_Maven["PR Maven Artifacts"]
    
    Schedule["Weekly Schedule"] --> Weekly["Weekly Build (deploy-weekly)"]
    Weekly --> Weekly_Maven["Weekly Maven Artifacts"]
    
    Release["GitHub Release Created"] --> Release_Build["Release Build (deploy-on-release-created)"]
    Release_Build --> |"Release Profile"| Maven_Repo["Release to Maven Repository"]
    Release_Build --> GitHub_Assets["Upload Zipped Release to GitHub"]
    
    Periodic["Daily/Weekly Schedule"] --> Code_Coverage["Code Coverage Analysis"]
    Code_Coverage --> Codecov["Upload to Codecov"]
    
    Periodic --> Full_Integration["Full Integration Tests"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key CI Workflows

1. **PR Verification (`verify-push.yaml`)**:
   - Triggered on pull requests and pushes to non-main branches
   - Builds and tests individual modules in parallel
   - Verifies code compatibility and correctness

2. **PR-based Deployment (`deploy-on-pr-merge.yaml`)**:
   - Triggered when PRs are merged to main
   - Creates a versioned artifact with PR number
   - Deploys to MATSim's Maven repository

3. **Weekly Deployment (`deploy-weekly.yaml`)**:
   - Runs every Monday
   - Creates a weekly release with year/week number
   - Deploys to MATSim's Maven repository

4. **Release Deployment (`deploy-on-release-created.yaml`)**:
   - Triggered when a release is created on GitHub
   - Builds with the release profile
   - Deploys to MATSim's Maven repository
   - Uploads the core module assembly to GitHub

5. **Code Coverage (`code-coverage.yaml`)**:
   - Generates code coverage reports
   - Uploads to Codecov

6. **Full Integration Testing (`full-integration.yaml`)**:
   - Runs complete integration tests
   - Tests on multiple operating systems

Sources: [.github/workflows/verify-push.yaml](), [.github/workflows/deploy-on-pr-merge.yaml](), [.github/workflows/deploy-weekly.yaml](), [.github/workflows/deploy-on-release-created.yaml](), [.github/workflows/code-coverage.yaml](), [.github/workflows/full-integration.yaml]()

## Repository Management

MATSim uses its own Maven repository for dependency management and artifact distribution.

### Repository Configuration

The MATSim repository is structured with separate sections for releases and snapshots:

- Releases: `https://repo.matsim.org/repository/matsim-releases/`
- Snapshots: `https://repo.matsim.org/repository/matsim-snapshots/`

External repositories are also referenced for specific dependencies:
- OSGeo repository for GeoTools dependencies
- JoGAMP repository for JOGL visualization dependencies

Sources: [pom.xml:49-72](), [pom.xml:74-85]()

## Testing Framework

MATSim has a comprehensive testing framework that includes:

1. **Unit Tests**: For testing individual components
2. **Integration Tests**: For testing component interactions
3. **Performance Tests**: In the benchmark module

The test configuration is managed through Maven plugins:

- `maven-surefire-plugin`: For unit tests
- `maven-failsafe-plugin`: For integration tests
- `jacoco-maven-plugin`: For code coverage analysis

Special configuration is used for memory requirements and parallel test execution.

Sources: [matsim/pom.xml:51-65](), [matsim/pom.xml:100-109](), [pom.xml:399-435](), [pom.xml:524-548]()

## Release Process

MATSim supports multiple release types, each with specific versioning:

1. **Regular Releases**: Versioned with year (e.g., `2025.0`)
2. **PR-based Releases**: Tagged with PR number (e.g., `2025.0PR123`)
3. **Weekly Releases**: Tagged with year and week (e.g., `2025.0w23`)

### Release Profile

The `release` Maven profile is activated for official releases and adds:
- Javadoc generation with proper grouping and styling
- Assembly creation for downloadable distribution
- Source attachment

```mermaid
flowchart TD
    Release["Create GitHub Release"] --> Action["GitHub Action Triggered"]
    Action --> Version["Set Version from Tag"]
    Version --> Build["Build with release profile"]
    Build --> Deploy["Deploy to Maven Repository"]
    Deploy --> Upload["Upload Assembly to GitHub"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [pom.xml:498-522](), [.github/workflows/deploy-on-release-created.yaml](), [matsim/pom.xml:318-396]()

## Key Development Tooling

In addition to the main infrastructure, MATSim uses several tools to support development:

1. **Code Quality**:
   - CodeQL analysis for security vulnerabilities
   - Codecov for test coverage tracking
   - Maven enforcer plugin for dependency checks

2. **Protocol Buffers**:
   - Used in specific modules (protobuf, hybridsim)
   - Custom Maven plugin configuration for generating Java code

3. **Documentation**:
   - Javadoc generation with custom configurations
   - Maven site for documentation generation

Sources: [contribs/protobuf/pom.xml:31-66](), [contribs/hybridsim/pom.xml:44-81](), [pom.xml:472-475](), [.github/workflows/codeql.yml]()

## Version Management

MATSim follows a year-based versioning scheme. The main versioning principles are:

1. **Snapshot Development**: Uses `YYYY.0-SNAPSHOT` format
2. **Releases**: Uses `YYYY.0` format for regular releases
3. **Special Releases**: Use suffixes for weekly builds and PR-based builds

The current development version is set in the root `pom.xml` (`<version>` tag).

Sources: [pom.xml:7](), [.github/workflows/deploy-on-pr-merge.yaml:33](), [.github/workflows/deploy-weekly.yaml:28](), [.github/workflows/deploy-on-release-created.yaml:27]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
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
- [contribs/signals/pom.xml](contribs/signals/pom.xml)
- [contribs/taxi/pom.xml](contribs/taxi/pom.xml)
- [contribs/vsp/pom.xml](contribs/vsp/pom.xml)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/LinkTurnDirectionAttributesFromGraphHopper.java)
- [contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java](contribs/vsp/src/main/java/playground/vsp/flowEfficiency/SituationalFlowEfficiencyImpact.java)
- [contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java](contribs/vsp/src/test/java/playground/vsp/flowEfficiency/HierarchicalFLowEfficiencyCalculatorTest.java)
- [examples/pom.xml](examples/pom.xml)
- [matsim/pom.xml](matsim/pom.xml)
- [pom.xml](pom.xml)

</details>



This page provides a detailed explanation of the MATSim project's organization, build system, and module structure. It focuses on the technical aspects of how the codebase is structured, how modules relate to each other, and how the build system works. For information about the actual simulation architecture, see [Core Architecture](#2).

## Overview of the Project Organization

MATSim follows a modular Maven-based project structure with a clear separation between core functionality and extensions. The project is organized into several main components with a hierarchical structure.

```mermaid
graph TD
    subgraph "MATSim Project Structure"
        root["matsim-all\n(Root Project)"] --> core["matsim\n(Core Module)"]
        root --> examples["matsim-examples\n(Example Scenarios)"]
        root --> benchmark["matsim-benchmark\n(Performance Testing)"]
        root --> contribs["contrib\n(Extension Modules)"]

        contribs --> access["accessibility"]
        contribs --> accidents["accidents"]
        contribs --> drt["drt\n(Demand Responsive Transport)"]
        contribs --> dvrp["dvrp\n(Dynamic Vehicle Routing)"]
        contribs --> ev["ev\n(Electric Vehicles)"]
        contribs --> emissions["emissions"]
        contribs --> freight["freight"]
        contribs --> noise["noise"]
        contribs --> otfvis["otfvis\n(Visualization)"]
        contribs --> signals["signals\n(Traffic Signals)"]
        contribs --> other["...and many more"]
    end
```

Sources: [pom.xml:9-14](), [contribs/pom.xml:58-103]()

## Maven Build System

MATSim uses Apache Maven as its build system. The project follows Maven's standard multi-module structure with parent-child relationships between POMs (Project Object Models).

### POM Hierarchy

```mermaid
graph TD
    parent["matsim-all (Parent POM)"] --> core["matsim (Core)"]
    parent --> examples["matsim-examples"]
    parent --> benchmark["matsim-benchmark"]
    parent --> contribs["contrib (Parent of Extensions)"]
    
    contribs --> drt["drt"]
    contribs --> dvrp["dvrp"]
    contribs --> emissions["emissions"]
    contribs --> otfvis["otfvis"]
    contribs --> others["...many more"]
    
    classDef pom fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class parent,core,examples,benchmark,contribs,drt,dvrp,emissions,otfvis,others pom;
```

Sources: [pom.xml:4-14](), [matsim/pom.xml:4-8](), [contribs/pom.xml:3-7]()

### Key Maven Configuration Elements

The root POM defines the following important elements:

1. **Project Coordinates**:
   - GroupId: `org.matsim`
   - ArtifactId: `matsim-all`
   - Version: Development versions use snapshot format (e.g., `2026.0-SNAPSHOT`)

2. **Properties**:
   - Java version: 21
   - Dependency versions for common libraries
   - Build configurations

3. **Dependency Management**:
   - Centralized dependency version control
   - Common libraries used across modules

4. **Build Plugins**:
   - Compiler settings
   - Testing frameworks
   - Code quality tools
   - Packaging configurations

Sources: [pom.xml:3-47](), [pom.xml:100-163](), [pom.xml:388-495]()

## Core Module

The core `matsim` module contains the fundamental simulation functionality. It defines the base classes, algorithms, and interfaces that the extension modules build upon.

Key configuration details for the core module:

- Contains core simulation components
- Packaged as a JAR file with main class `org.matsim.run.gui.Gui`
- Explicitly defines groups in Javadoc for documentation organization

Sources: [matsim/pom.xml:10-15](), [matsim/pom.xml:75-85](), [matsim/pom.xml:124-316]()

## Extension Modules (Contribs)

The `contribs` directory contains numerous extension modules that add specific functionality to the core simulation. Each contrib module:

1. Is a separate Maven module
2. Has its own POM file
3. Depends on the core MATSim module
4. May depend on other contrib modules
5. Potentially has specialized dependencies

### Common Extension Modules

The repository includes many extension modules, including:

| Extension Module | Purpose | Key Dependencies |
|------------------|---------|------------------|
| accessibility | Location accessibility analysis | matrixbasedptrouter, roadpricing |
| drt | Demand responsive transport services | dvrp, common |
| dvrp | Dynamic vehicle routing problem | otfvis, common, ev |
| emissions | Pollution calculation | analysis |
| ev | Electric vehicles simulation | common |
| freight | Freight transport modeling | jsprit (VRP solver) |
| noise | Traffic noise modeling | analysis |
| otfvis | Visualization tools | jogl, jxmapviewer2 |

Sources: [contribs/pom.xml:58-103](), [contribs/accessibility/pom.xml:36-69](), [contribs/drt/pom.xml:12-89](), [contribs/emissions/pom.xml:55-65](), [contribs/freight/pom.xml:17-108]()

### Module Dependencies

The extension modules have varying dependencies on each other and external libraries. Below is a diagram showing some of the key dependencies between modules:

```mermaid
graph TD
    matsim["matsim\n(Core Module)"] --> examples["matsim-examples"]
    
    subgraph "Base Extensions"
        common["common\n(Shared Utilities)"]
        otfvis["otfvis\n(Visualization)"]
        analysis["analysis\n(Result Processing)"]
    end
    
    subgraph "Transport Extensions"
        dvrp["dvrp\n(Dynamic Vehicle Routing)"]
        drt["drt\n(Demand Responsive Transport)"]
        taxi["taxi"]
        ev["ev\n(Electric Vehicles)"]
        freight["freight\n(Cargo Transport)"]
    end
    
    subgraph "Environmental Extensions"
        emissions["emissions"]
        noise["noise"]
    end
    
    matsim --> common
    matsim --> otfvis
    matsim --> analysis
    
    common --> dvrp
    dvrp --> drt
    dvrp --> taxi
    dvrp --> ev
    
    analysis --> emissions
    analysis --> noise
    analysis --> accessibility["accessibility"]
    
    matsim --> freight
    
    drt --> taxi
```

Sources: [contribs/drt/pom.xml:15-17](), [contribs/taxi/pom.xml:26-40](), [contribs/emissions/pom.xml:55-65](), [contribs/accessibility/pom.xml:36-69](), [contribs/freight/pom.xml:17-108]()

## Examples and Benchmarks

In addition to the core and contrib modules, MATSim includes:

1. **Examples Module (matsim-examples)**:
   - Provides sample scenarios and test data
   - Contains a directory structure with example scenarios
   - Referenced by tests in other modules

2. **Benchmark Module (matsim-benchmark)**:
   - Offers performance testing tools
   - Main class: `org.matsim.benchmark.Benchmark`

Sources: [examples/pom.xml:12-14](), [examples/pom.xml:15-22](), [benchmark/pom.xml:13-14](), [benchmark/pom.xml:18-28]()

## Dependencies Management

MATSim manages its dependencies centrally through the parent POM's `dependencyManagement` section. This ensures consistent versions across all modules.

### Key External Dependencies

MATSim relies on several external libraries for various functionalities:

1. **Geospatial Processing**:
   - GeoTools (version controlled by `geotools.version` property)
   - JTS (Java Topology Suite)

2. **Utility Libraries**:
   - Google Guava
   - Apache Commons (math, lang, compress, etc.)
   - Jackson for JSON processing

3. **Visualization**:
   - JOGL (Java OpenGL) for 3D visualization
   - JFreeChart for charts

4. **Testing**:
   - JUnit Jupiter (JUnit 5)
   - AssertJ
   - Mockito

5. **Specialized Libraries**:
   - jsprit for vehicle routing problems (used in freight module)
   - Osmosis for OpenStreetMap data processing
   - Protocol Buffers (protobuf) for some contrib modules

Sources: [pom.xml:26-39](), [pom.xml:100-385](), [contribs/freight/pom.xml:12-15](), [contribs/hybridsim/pom.xml:12-15](), [contribs/protobuf/pom.xml:12-14]()

## Testing Infrastructure

MATSim employs a comprehensive testing approach using JUnit 5:

1. **Unit Tests**: Regular tests defined across all modules
2. **Integration Tests**: Using Maven Failsafe plugin
3. **Special Testing Configurations**:
   - Some modules have custom test configurations
   - The `integration` module supports daily/weekly testing profiles

Sources: [pom.xml:428-435](), [matsim/pom.xml:100-110](), [contribs/integration/pom.xml:14-75]()

## Repository and Distribution Management

MATSim defines repositories for sourcing dependencies and distributing artifacts:

1. **Source Code Repository**:
   - GitHub: https://github.com/matsim-org/matsim

2. **Artifact Repositories**:
   - MATSim repository: https://repo.matsim.org/repository/matsim
   - OSGeo repository for geospatial libraries
   - JOGL repository for visualization

3. **Distribution Management**:
   - MATSim releases: https://repo.matsim.org/repository/matsim-releases/
   - MATSim snapshots: https://repo.matsim.org/repository/matsim-snapshots/

Sources: [pom.xml:42-72](), [pom.xml:74-85]()

## Build Profiles

The project defines several Maven profiles for different build scenarios:

1. **release**: Generates Javadoc JAR files and prepares for release
2. **jacoco**: Enables code coverage analysis
3. **daily/weekly** (in integration module): For running time-intensive tests

Sources: [pom.xml:498-548](), [matsim/pom.xml:318-396](), [contribs/integration/pom.xml:43-76]()

## Versioning Strategy

MATSim uses a year-based versioning scheme:

- Version format: `YYYY.N[-SNAPSHOT]`
- Example: `2026.0-SNAPSHOT` for development versions
- Release versions omit the `-SNAPSHOT` suffix

Sources: [pom.xml:7](), [matsim/pom.xml:7]()

## Summary

The MATSim project follows a well-organized Maven-based modular structure that separates core simulation functionality from extension modules. This design allows for:

1. Clear separation of concerns
2. Independent development of extensions
3. Manageable dependencies
4. Consistent build processes
5. Scalable project growth

The extensive use of Maven provides standardized build, test, and deployment processes, making it easier for developers to contribute to and use the MATSim ecosystem.

---

# Page: Continuous Integration

# Continuous Integration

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
- [codecov.yml](codecov.yml)
- [contribs/README.md](contribs/README.md)
- [contribs/sbb-extensions/src/test/java/ch/sbb/matsim/mobsim/qsim/pt/TestQSimModule.java](contribs/sbb-extensions/src/test/java/ch/sbb/matsim/mobsim/qsim/pt/TestQSimModule.java)
- [contribs/small-scale-traffic-generation/.gitignore](contribs/small-scale-traffic-generation/.gitignore)
- [contribs/small-scale-traffic-generation/README.md](contribs/small-scale-traffic-generation/README.md)
- [contribs/small-scale-traffic-generation/src/main/javadoc/overview.html](contribs/small-scale-traffic-generation/src/main/javadoc/overview.html)
- [contribs/sumo/README.md](contribs/sumo/README.md)
- [contribs/sumo/src/test/java/org/matsim/contrib/sumo/SumoNetworkHandlerTest.java](contribs/sumo/src/test/java/org/matsim/contrib/sumo/SumoNetworkHandlerTest.java)
- [contribs/sumo/src/test/resources/osm.net.xml](contribs/sumo/src/test/resources/osm.net.xml)

</details>



This page documents the Continuous Integration (CI) infrastructure used in the MATSim codebase. It explains the automated build, test, and deployment processes that ensure code quality and reliability. For information about the project structure and organization, see [Project Structure](#4.1).

## Purpose and Overview

MATSim's CI infrastructure serves several key purposes:

- Automatically verify code changes through comprehensive testing
- Deploy artifacts to the MATSim Maven repository based on different triggers
- Generate code coverage reports to monitor test quality
- Perform static code analysis to catch potential issues
- Provide automated release mechanisms

All CI/CD processes are implemented using GitHub Actions with workflow definitions in the `.github/workflows` directory.

```mermaid
flowchart TD
    subgraph "CI/CD Overview"
        direction TB
        code["Code Changes"] --> verification["Verification\n(Build & Test)"]
        verification --> |"PR merge"| prDeploy["PR-based Deployment"]
        verification --> |"Release tag"| releaseDeploy["Release Deployment"]
        verification --> |"Schedule: Weekly"| weeklyDeploy["Weekly Deployment"]
        verification --> |"Schedule: Daily"| fullTest["Full Integration Test"]
        verification --> |"Schedule: Weekly"| coverage["Code Coverage Analysis"]
        verification --> |"Main branch push"| codeql["CodeQL Analysis"]
    end
```

Sources: [.github/workflows/verify-push.yaml](), [.github/workflows/deploy-on-pr-merge.yaml](), [.github/workflows/deploy-on-release-created.yaml](), [.github/workflows/deploy-weekly.yaml](), [.github/workflows/full-integration.yaml](), [.github/workflows/code-coverage.yaml](), [.github/workflows/codeql.yml]()

## CI Workflow Types

MATSim's CI system consists of several different workflows for specific purposes:

### Verification Workflows

The verification workflow is triggered by pushes to non-main branches and pull requests. It builds and tests specific modules based on changes made.

```mermaid
flowchart TD
    subgraph "Verification Workflow"
        push["Push or PR"] --> detectChanges["Detect Changes"]
        detectChanges --> splitModules["Split Build by Modules"]
        
        subgraph "Matrix Build"
            direction TB
            matsimCore["MATSim Core"]
            drt["DRT Contrib"]
            emissions["Emissions Contrib"]
            vsp["VSP Contrib"]
            others["Other Contribs..."]
        end
        
        splitModules --> "Matrix Build"
        "Matrix Build" --> verify["Verify Success"]
        verify --> |"Success"| ready["Ready for Review"]
    end
```

Sources: [.github/workflows/verify-push.yaml]()

### Deployment Workflows

MATSim has three primary deployment workflows:

1. **PR-based Deployment**: When a PR is merged to main, it creates and deploys a version with the PR number
2. **Weekly Deployment**: Scheduled weekly task that creates a version with the week number
3. **Release Deployment**: Triggered when a GitHub release is created

```mermaid
flowchart LR
    subgraph "Deployment Workflows"
        prMerge["PR Merge"] --> prVersion["Set Version:\nPR{number}"]
        prVersion --> prBuild["Build JARs"]
        prBuild --> prDeploy["Deploy to\nMaven Repo"]
        
        schedule["Weekly Schedule"] --> weeklyVersion["Set Version:\n{version}w{week}"]
        weeklyVersion --> weeklyBuild["Build & Verify JARs"]
        weeklyBuild --> weeklyDeploy["Deploy to\nMaven Repo"]
        
        release["Release Created"] --> releaseVersion["Set Version:\n{tag}"]
        releaseVersion --> releaseBuild["Build JARs"]
        releaseBuild --> releaseDeploy["Deploy to\nMaven Repo"]
        releaseDeploy --> uploadAsset["Upload as\nRelease Asset"]
    end
```

Sources: [.github/workflows/deploy-on-pr-merge.yaml](), [.github/workflows/deploy-weekly.yaml](), [.github/workflows/deploy-on-release-created.yaml]()

### Testing and Analysis Workflows

Additional workflows focus on comprehensive testing and analysis:

1. **Full Integration**: Daily tests that build and verify the entire codebase
2. **Code Coverage**: Weekly generation of code coverage reports
3. **CodeQL Analysis**: Security vulnerability scanning on the main branch

```mermaid
flowchart TD
    subgraph "Testing and Analysis Workflows"
        schedule1["Daily Schedule"] --> fullIntegration["Full Integration Build"]
        fullIntegration --> multiOS["Run on Multiple OS\n(Ubuntu, Windows)"]
        multiOS --> releaseProfile["Test with Release Profile"]
        
        schedule2["Weekly Schedule"] --> coverage["Generate Coverage Report"]
        coverage --> uploadCoverage["Upload to CodeCov"]
        
        mainPush["Push to Main"] --> codeQL["Initialize CodeQL"]
        codeQL --> analyze["Analyze Code"]
        analyze --> securityEvents["Report Security Events"]
    end
```

Sources: [.github/workflows/full-integration.yaml](), [.github/workflows/code-coverage.yaml](), [.github/workflows/codeql.yml]()

## CI Architecture and Components

The CI system is composed of the following components:

| Component | Purpose | Used In |
|-----------|---------|---------|
| GitHub Actions | CI/CD platform | All workflows |
| Maven | Build system | Compilation, testing, and deployment |
| JUnit | Testing framework | All test executions |
| Codecov | Code coverage reporting | Weekly coverage workflow |
| CodeQL | Static code analysis | Security scanning workflow |

### GitHub Actions Configuration

All GitHub Actions workflows are defined in YAML files in the `.github/workflows/` directory:

```mermaid
flowchart TD
    subgraph "GitHub Actions Configuration"
        direction TB
        yaml["Workflow YAML Files"] --> triggers["Triggers\n(push, PR, schedule, etc.)"]
        triggers --> jobs["Jobs"]
        jobs --> steps["Steps"]
        steps --> actions["GitHub Actions\n(checkout, setup-java, etc.)"]
        
        subgraph "Main Workflow Files"
            direction TB
            verify["verify-push.yaml"]
            prDeploy["deploy-on-pr-merge.yaml"]
            releaseDeploy["deploy-on-release-created.yaml"]
            weeklyDeploy["deploy-weekly.yaml"]
            fullIntegration["full-integration.yaml"]
            codeCoverage["code-coverage.yaml"]
            codeQL["codeql.yml"]
            dtds["deploy-dtds.yaml"]
        end
    end
```

Sources: [.github/workflows/verify-push.yaml](), [.github/workflows/deploy-on-pr-merge.yaml](), [.github/workflows/deploy-on-release-created.yaml](), [.github/workflows/deploy-weekly.yaml](), [.github/workflows/full-integration.yaml](), [.github/workflows/code-coverage.yaml](), [.github/workflows/codeql.yml](), [.github/workflows/deploy-dtds.yaml]()

## Verification Process in Detail

When changes are pushed or a PR is created, the verification workflow runs. This workflow is optimized to test only necessary modules:

1. For the core `matsim` module, it checks if changes affect non-contrib files
2. For contrib modules, it tests each module separately in parallel

```mermaid
flowchart TD
    subgraph "Verification Process"
        direction TB
        push["Code Push"] --> checkout["Checkout Repository"]
        checkout --> detectChanges["Detect Changes\noutside-contribs Filter"]
        detectChanges --> setupJava["Setup Java Environment"]
        setupJava --> buildDeps["Build Module with Dependencies"]
        buildDeps --> runTests["Run Module Tests"]
        runTests --> verifySuccess["Verify All Jobs Successful"]
    end
```

Sources: [.github/workflows/verify-push.yaml:12-127]()

### Module Matrix Strategy

The verify-push workflow uses a matrix strategy to parallelize testing across different modules:

```
strategy:
  fail-fast: false
  matrix:
    module:
      - matsim
      - contribs/vsp
      - contribs/common
      - contribs/taxi
      # ... and many other modules
```

This approach allows for:
- Faster test execution through parallelization
- Isolation of failures to specific modules
- Efficient use of CI resources

Sources: [.github/workflows/verify-push.yaml:19-70]()

## Deployment Process in Detail

### PR-Based Deployment

When a PR is merged to the main branch, a special version is created and deployed:

```mermaid
flowchart TD
    subgraph "PR-Based Deployment"
        direction TB
        prMerged["PR Merged"] --> checkout["Checkout Repository"]
        checkout --> setupJava["Setup Java with\nMaven Credentials"]
        setupJava --> setVersion["Set Version:\n{base}PR{number}"]
        setVersion --> buildJars["Build JARs"]
        buildJars --> deployJars["Deploy JARs to\nMatsim Maven Repo"]
        deployJars --> dependencyGraph["Submit Dependency Graph"]
    end
```

The version is set by modifying the SNAPSHOT version:
```
mvn versions:set -DnewVersion=$(mvn help:evaluate -Dexpression=project.version -q -DforceStdout | sed 's/SNAPSHOT//')PR${{ github.event.pull_request.number }}
```

Sources: [.github/workflows/deploy-on-pr-merge.yaml:1-53]()

### Weekly Deployment

Weekly deployments are scheduled to run every Monday at 0:30 UTC:

```mermaid
flowchart TD
    subgraph "Weekly Deployment"
        direction TB
        schedule["Weekly Schedule\n(Monday 0:30 UTC)"] --> checkout["Checkout Repository"]
        checkout --> setupJava["Setup Java with\nMaven Credentials"]
        setupJava --> setVersion["Set Version:\n{base}{year}w{week}"]
        setVersion --> buildJars["Build & Verify JARs"]
        buildJars --> deployJars["Deploy JARs to\nMatsim Maven Repo"]
    end
```

The version is set using the year and week number:
```
mvn versions:set -DnewVersion=$(mvn help:evaluate -Dexpression=project.version -q -DforceStdout | sed 's/SNAPSHOT//')$(date +"%Yw%V")
```

Sources: [.github/workflows/deploy-weekly.yaml:1-43]()

### Release Deployment

When a GitHub release is created, the corresponding version is built and deployed:

```mermaid
flowchart TD
    subgraph "Release Deployment"
        direction TB
        releaseCreated["Release Created"] --> checkout["Checkout Repository"]
        checkout --> setupJava["Setup Java with\nMaven Credentials"]
        setupJava --> setVersion["Set Version:\n{release.tag_name}"]
        setVersion --> buildJars["Build JARs"]
        buildJars --> deployJars["Deploy JARs with\nRelease Profile"]
        deployJars --> uploadAsset["Upload Core Assembly\nas Release Asset"]
    end
```

The version is set directly from the release tag:
```
mvn versions:set -DnewVersion=${{ github.event.release.tag_name }}
```

Sources: [.github/workflows/deploy-on-release-created.yaml:1-48]()

## Testing and Analysis Details

### Full Integration Testing

Daily full integration tests run on both Ubuntu and Windows to ensure cross-platform compatibility:

```mermaid
flowchart TD
    subgraph "Full Integration Testing"
        direction TB
        schedule["Daily Schedule\n(0:30 UTC)"] --> gitConfig["Configure Git\n(CRLF settings)"]
        gitConfig --> checkout["Checkout Repository"]
        checkout --> setupJava["Setup Java"]
        setupJava --> verifyRelease["Run Verify with\nRelease Profile"]
        verifyRelease --> checkSuccess["Verify Success"]
    end
```

The workflow uses a matrix to test on multiple operating systems:
```
strategy:
  fail-fast: false
  matrix:
    os: [ubuntu-latest, windows-latest]
```

Sources: [.github/workflows/full-integration.yaml:1-54]()

### Code Coverage Analysis

Weekly code coverage analysis is scheduled for Sunday at 3:30 UTC:

```mermaid
flowchart TD
    subgraph "Code Coverage Analysis"
        direction TB
        schedule["Weekly Schedule\n(Sunday 3:30 UTC)"] --> checkout["Checkout Repository"]
        checkout --> setupJava["Setup Java"]
        setupJava --> createReport["Create Coverage Report\nwith Jacoco Profile"]
        createReport --> pushToCodecov["Push Coverage to Codecov"]
    end
```

The workflow uses the Jacoco Maven profile to generate coverage reports:
```
mvn install -P jacoco
```

Sources: [.github/workflows/code-coverage.yaml:1-41]()

### CodeQL Analysis

CodeQL analysis runs on pushes to the main branch to detect security issues:

```mermaid
flowchart TD
    subgraph "CodeQL Analysis"
        direction TB
        push["Push to Main"] --> checkout["Checkout Repository"]
        checkout --> setupJava["Setup Java"]
        setupJava --> initCodeQL["Initialize CodeQL"]
        initCodeQL --> autoBuild["Auto-build Project"]
        autoBuild --> analyze["Perform CodeQL Analysis"]
    end
```

Sources: [.github/workflows/codeql.yml:1-50]()

## CI Status and Badges

MATSim uses badges in the README to show the current status of various CI workflows:

| Badge | Workflow | Description |
|-------|----------|-------------|
| deploy-on-pr-merge | PR-based deployment | Shows status of PR deployments |
| deploy-weekly | Weekly deployment | Shows status of weekly releases |
| full-integration | Daily full tests | Shows status of comprehensive tests |
| weekly-code-coverage | Code coverage | Shows code coverage workflow status |
| codecov | Code coverage metrics | Shows actual code coverage percentage |

These badges are defined in the README.md file and link to the corresponding GitHub Actions workflows.

Sources: [README.md:1-5]()

## Troubleshooting CI Issues

When encountering CI failures, consider the following troubleshooting steps:

1. **Verify-Push Failures**:
   - Check which specific module failed
   - Look at the test logs for that module
   - Fix the failing tests and push changes

2. **Deployment Failures**:
   - Check if there are Maven build errors
   - Ensure the version can be set correctly
   - Verify that the artifacts can be published

3. **Integration Test Failures**:
   - Check if the failure is OS-specific (Ubuntu vs. Windows)
   - Look for platform-specific issues in the code
   - Fix cross-platform compatibility issues

For more complex issues, consult the GitHub Actions workflow files to understand the exact build and test configurations.

## Maven Repository Deployments

All successful deployments are published to the MATSim Maven repository at `https://repo.matsim.org/`. The repository contains:

- PR-labeled versions (e.g., 14.0-PR1234)
- Weekly versions (e.g., 14.0-2023w15)
- Release versions (e.g., 14.0)

To use these artifacts in your own projects, configure the MATSim repository in your Maven settings:

```xml
<repository>
    <id>matsim</id>
    <url>https://repo.matsim.org/repository/matsim/</url>
</repository>
```

Sources: [README.md:45-49]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java](contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java)
- [contribs/hybridsim/.gitignore](contribs/hybridsim/.gitignore)
- [contribs/hybridsim/README.md](contribs/hybridsim/README.md)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java)
- [contribs/hybridsim/src/main/proto/hybridsim.proto](contribs/hybridsim/src/main/proto/hybridsim.proto)
- [contribs/hybridsim/src/main/resources/corridor_geo.xml](contribs/hybridsim/src/main/resources/corridor_geo.xml)
- [contribs/hybridsim/src/main/resources/corridor_ini.xml](contribs/hybridsim/src/main/resources/corridor_ini.xml)
- [contribs/protobuf/README.md](contribs/protobuf/README.md)
- [contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java](contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java)
- [contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java](contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java](matsim/src/main/java/org/matsim/core/config/consistency/BeanValidationConfigConsistencyChecker.java)
- [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java](matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java)
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](matsim/src/main/java/org/matsim/core/controler/AbstractModule.java)
- [matsim/src/main/java/org/matsim/core/controler/Controler.java](matsim/src/main/java/org/matsim/core/controler/Controler.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java](matsim/src/main/java/org/matsim/core/controler/ControlerDefaultsModule.java)
- [matsim/src/main/java/org/matsim/core/controler/ControlerI.java](matsim/src/main/java/org/matsim/core/controler/ControlerI.java)
- [matsim/src/main/java/org/matsim/core/controler/Injector.java](matsim/src/main/java/org/matsim/core/controler/Injector.java)
- [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java](matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/EventsHandlingImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java](matsim/src/main/java/org/matsim/core/controler/corelisteners/PlansDumpingImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/GenericPlanStrategy.java)
- [matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java](matsim/src/main/java/org/matsim/core/replanning/PlanStrategy.java)
- [matsim/src/test/java/org/matsim/core/controler/ControlerIT.java](matsim/src/test/java/org/matsim/core/controler/ControlerIT.java)
- [matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java](matsim/src/test/java/org/matsim/core/controler/OutputDirectoryHierarchyTest.java)
- [matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java](matsim/src/test/java/org/matsim/core/controler/corelisteners/ListenersInjectionTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimFileTypeGuesserTest.java)
- [matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java](matsim/src/test/java/org/matsim/core/utils/io/MatsimXmlParserTest.java)

</details>



This page covers advanced MATSim customization and optimization techniques for users who are already familiar with the basic MATSim framework. It explains how to customize simulation behavior, create extensions, optimize performance, and configure advanced simulation parameters. For information on basic MATSim usage, refer to [MATSim Overview](#1). For details about developing custom extensions, see [Custom Extensions](#5.1), and for specific performance optimization techniques, see [Performance Optimization](#5.2).

## Traffic Dynamics Configuration

MATSim offers different traffic dynamics models that affect how vehicles propagate through the network and how congestion forms. Understanding and properly configuring these is crucial for realistic simulations.

### Traffic Dynamics Models

```mermaid
flowchart TD
    subgraph "QSimConfigGroup.TrafficDynamics"
        Queue["queue\n(Default, simple FIFO)"]
        WithHoles["withHoles\n(Deprecated)"]
        KinematicWaves["kinematicWaves\n(Incorporates backward wave propagation)"]
    end

    subgraph "Technical Implementation"
        QueueWithBuffer["QueueWithBuffer class"]
        FlowCap["Flow capacity\ncalculation"]
        StorageCap["Storage capacity\ncalculation"]
        HolesLogic["Holes movement\nlogic"]
    end

    Queue --> QueueWithBuffer
    WithHoles --> QueueWithBuffer
    KinematicWaves --> QueueWithBuffer

    KinematicWaves --> HolesLogic
    KinematicWaves --> FlowCap
    QueueWithBuffer --> FlowCap
    QueueWithBuffer --> StorageCap
```

The traffic dynamics models determine how congestion forms and propagates:

- **queue**: The default model where vehicles are processed in FIFO order.
- **kinematicWaves**: Implements a more realistic traffic flow, including backward congestion wave propagation.
- **withHoles**: Deprecated, use kinematicWaves instead.

Example configuration:

```xml
<module name="qsim">
    <param name="trafficDynamics" value="kinematicWaves" />
    <param name="linkDynamics" value="FIFO" />
    <param name="flowCapacityFactor" value="1.0" />
    <param name="storageCapacityFactor" value="1.0" />
</module>
```

When using kinematicWaves, the simulator automatically calculates appropriate inflow capacity and storage capacity for each link based on the fundamental diagram of traffic flow.

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:461-465](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:461-465), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:383-464](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:383-464)

### Link Dynamics Options

```mermaid
flowchart TD
    subgraph "QSimConfigGroup.LinkDynamics"
        FIFO["FIFO\n(Default)"]
        PassingQ["PassingQ\n(Allows overtaking)"]
        SeepageQ["SeepageQ\n(Allows specific modes to seep through)"]
    end

    subgraph "Implementation"
        QueueWithBuffer["QueueWithBuffer"]
        VehicleQ["VehicleQ interface"]
        FIFOVehicleQ["FIFOVehicleQ"]
        PassingVehicleQ["PassingVehicleQ"]
    end

    FIFO --> FIFOVehicleQ
    PassingQ --> PassingVehicleQ
    SeepageQ --> QueueWithBuffer

    FIFOVehicleQ --> VehicleQ
    PassingVehicleQ --> VehicleQ
    VehicleQ --> QueueWithBuffer
```

Link dynamics control how vehicles interact on a link:

- **FIFO**: First-in-first-out, no overtaking.
- **PassingQ**: Allows overtaking (useful for modeling mixed traffic).
- **SeepageQ**: Allows specific modes (e.g., bicycles) to "seep" through congestion.

Configuration for seepage:

```xml
<module name="qsim">
    <param name="linkDynamics" value="SeepageQ" />
    <param name="seepMode" value="bike" />
    <param name="isSeepModeStorageFree" value="false" />
    <param name="isRestrictingSeepage" value="true" />
</module>
```

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:145-147](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:145-147), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:629-643](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:629-643)

## Node Transition Logic

Node transition logic determines how vehicles move between links. This affects intersection behavior and can have significant impact on network capacity.

```mermaid
flowchart LR
    subgraph "QSimConfigGroup.NodeTransition"
        direction TB
        Logic1["emptyBufferAfterBufferRandomDistribution_dontBlockNode"]
        Logic2["emptyBufferAfterBufferRandomDistribution_nodeBlockedWhenSingleOutlinkFull"]
        Logic3["moveVehByVehRandomDistribution_dontBlockNode"]
        Logic4["moveVehByVehRandomDistribution_nodeBlockedWhenSingleOutlinkFull"]
        Logic5["moveVehByVehDeterministicPriorities_nodeBlockedWhenSingleOutlinkFull"]
    end
    
    subgraph "QNodeImpl Implementation"
        direction TB
        MoveNode["moveNode() method"]
        BufferLogic["Buffer emptying logic"]
        BlockingLogic["Node blocking logic"]
        PriorityLogic["Turn priorities"]
    end
    
    Logic1 ---> BufferLogic
    Logic2 ---> BufferLogic
    Logic2 ---> BlockingLogic
    Logic3 ---> MoveNode
    Logic4 ---> MoveNode
    Logic4 ---> BlockingLogic
    Logic5 ---> MoveNode
    Logic5 ---> PriorityLogic
```

Node transition options:
- **Buffer-based**: Entire link buffers are processed at once
- **Vehicle-by-vehicle**: Each vehicle is processed individually
- **Node blocking**: Whether a node stops processing when any outlink is full
- **Priorities**: How conflicting movements are resolved

Configuring node transition:

```xml
<module name="qsim">
    <param name="nodeTransitionLogic" value="moveVehByVehRandomDistribution_dontBlockNode" />
</module>
```

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:253-258](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:253-258), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java:98-110](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java:98-110)

## Creating and Configuring Extensions

MATSim provides a flexible extension framework based on dependency injection. Understanding this framework is essential for creating custom behavior.

### Module Framework Architecture

```mermaid
flowchart TD
    subgraph "Core Extension Framework"
        AbstractModule["AbstractModule\n(Base class for extensions)"]
        Controler["Controler\n(Main orchestration)"]
        Injector["Injector\n(Dependency injection)"]
    end

    subgraph "QSim Extensions"
        AbstractQSimModule["AbstractQSimModule"]
        QSimComponentsConfig["QSimComponentsConfig"]
        QSimBuilder["QSimBuilder"]
    end

    subgraph "Extension Points"
        MobsimListeners["MobsimListeners"]
        EventHandlers["EventHandlers"]
        ControlerListeners["ControlerListeners"]
        RoutingModules["RoutingModules"]
        ScoringFunctions["ScoringFunctions"]
    end

    AbstractModule --> Controler
    Controler --> Injector
    AbstractModule --> AbstractQSimModule
    AbstractQSimModule --> QSimComponentsConfig
    QSimComponentsConfig --> QSimBuilder
    
    AbstractModule --> MobsimListeners
    AbstractModule --> EventHandlers
    AbstractModule --> ControlerListeners
    AbstractModule --> RoutingModules
    AbstractModule --> ScoringFunctions
```

To create custom extensions:

1. Create a class extending `AbstractModule`
2. Override the `install()` method
3. Use binding methods to register components
4. Add the module to the Controler

Example of a custom module:

```java
public class MyCustomModule extends AbstractModule {
    @Override
    public void install() {
        // Add controller listener
        addControlerListenerBinding().to(MyCustomListener.class);
        
        // Add event handler
        addEventHandlerBinding().to(MyCustomHandler.class);
        
        // Add QSim module
        installQSimModule(new MyCustomQSimModule());
    }
}

// Adding to the Controler
Controler controler = new Controler(scenario);
controler.addOverridingModule(new MyCustomModule());
```

For QSim-specific extensions:

```java
public class MyCustomQSimModule extends AbstractQSimModule {
    @Override
    protected void configureQSim() {
        // Custom bindings for QSim
        bind(MyCustomComponent.class).to(MyCustomComponentImpl.class);
        
        // Add mobsim listener
        addMobsimListenerBinding().to(MyCustomMobsimListener.class);
    }
}
```

Sources: [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:76-128](matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:76-128), [matsim/src/main/java/org/matsim/core/controler/Controler.java:489-505](matsim/src/main/java/org/matsim/core/controler/Controler.java:489-505)

### Customizing Network Elements

You can create custom implementations of network elements (links, nodes) by implementing custom factories:

```mermaid
flowchart TD
    subgraph "Factory Interfaces"
        QNetworkFactory["QNetworkFactory"]
        LinkFactory["Link Factory"]
        NodeFactory["Node Factory"]
    end

    subgraph "Default Implementations"
        DefaultQNetworkFactory["DefaultQNetworkFactory"]
        ConfigurableQNetworkFactory["ConfigurableQNetworkFactory"]
        QLanesNetworkFactory["QLanesNetworkFactory"]
    end

    subgraph "Custom Implementation"
        CustomQNetworkFactory["CustomQNetworkFactory"]
        CustomLinkFactory["CustomLinkFactory"]
        CustomNodeFactory["CustomNodeFactory"]
        CustomQLink["CustomQLink"]
        CustomQNode["CustomQNode"]
    end

    QNetworkFactory --> DefaultQNetworkFactory
    QNetworkFactory --> ConfigurableQNetworkFactory
    QNetworkFactory --> QLanesNetworkFactory
    QNetworkFactory --> CustomQNetworkFactory

    CustomQNetworkFactory --> CustomLinkFactory
    CustomQNetworkFactory --> CustomNodeFactory
    CustomLinkFactory --> CustomQLink
    CustomNodeFactory --> CustomQNode
```

Example of registering a custom network factory:

```java
public class MyCustomQSimModule extends AbstractQSimModule {
    @Override
    protected void configureQSim() {
        bind(QNetworkFactory.class).to(MyCustomQNetworkFactory.class);
    }
}
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java:43-63](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java:43-63), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java:24-50](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java:24-50)

## Performance Optimization

MATSim simulations can be computationally intensive. Several options are available to optimize performance.

### Multi-threading Configuration

```mermaid
flowchart TD
    subgraph "Threading Configuration"
        ThreadConfig["QSimConfigGroup\nnumberOfThreads parameter"]
        ThreadPool["QNetsimEngineWithThreadpool"]
        Partitioning["Network partitioning"]
    end

    subgraph "Thread-Safe Components"
        ConcurrentMaps["ConcurrentHashMap\nfor vehicle storage"]
        ThreadLocalRandom["Thread-local random\nnumbers"]
        AtomicOperations["Atomic operations\nfor counters"]
    end

    ThreadConfig --> ThreadPool
    ThreadPool --> Partitioning
    Partitioning --> ConcurrentMaps
    ThreadPool --> ThreadLocalRandom
    ThreadPool --> AtomicOperations
```

Configure multi-threading:

```xml
<module name="qsim">
    <param name="numberOfThreads" value="4" />
</module>
```

Best practices for multi-threading:
- Set threads to the number of physical CPU cores
- Ensure that your custom extensions are thread-safe
- Be aware that random number generation is affected by threading

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:496-507](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:496-507), [matsim/src/main/java/org/matsim/core/mobsim/qsim/QSimTest.java:102-107](matsim/src/main/java/org/matsim/core/mobsim/qsim/QSimTest.java:102-107)

### Fast Capacity Update

The fast capacity update option optimizes flow capacity calculations:

```mermaid
flowchart TD
    subgraph "Capacity Update Options"
        FastUpdate["Fast Capacity Update\n(Only update when needed)"]
        SlowUpdate["Slow Capacity Update\n(Update every time step)"]
    end

    subgraph "Implementation"
        FlowcapAccumulate["flowcap_accumulate\nvariable"]
        UpdateFastFlowAccumulation["updateFastFlowAccumulation()\nmethod"]
        UpdateSlowFlowAccumulation["updateSlowFlowAccumulation()\nmethod"]
    end

    FastUpdate --> UpdateFastFlowAccumulation
    SlowUpdate --> UpdateSlowFlowAccumulation
    UpdateFastFlowAccumulation --> FlowcapAccumulate
    UpdateSlowFlowAccumulation --> FlowcapAccumulate
```

Configure fast capacity update:

```xml
<module name="qsim">
    <param name="usingFastCapacityUpdate" value="true" />
</module>
```

The fast capacity update option:
- Updates flow capacity accumulation only when needed
- Can improve performance for large simulations
- May slightly alter traffic dynamics compared to slow update

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:344-346](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:344-346), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:326-342](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:326-342)

### Memory Optimization

MATSim can be memory-intensive. Optimizing memory usage can improve performance:

| Optimization Technique | Implementation | Configuration |
|------------------------|----------------|---------------|
| Link/lane buffer size | Smaller buffer size reduces memory usage | Adjust `storageCapacityFactor` |
| Vehicle representation | Lightweight vehicle objects | Custom vehicle implementation |
| Network simplification | Remove unnecessary nodes/links | Preprocessing step |
| Event handling | Limiting event types | Configure event writers |
| Output files | Disable unnecessary outputs | Configure controller settings |

Example configuration for reducing memory usage:

```xml
<module name="controler">
    <param name="writeEventsInterval" value="10" />
    <param name="writePlansInterval" value="10" />
    <param name="dumpDataAtEnd" value="true" />
</module>
```

Sources: [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:116-140](matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:116-140), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java:78-81](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java:78-81)

## Advanced QSim Configuration Options

The QSim module offers numerous configuration parameters for advanced customization.

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `trafficDynamics` | Traffic flow dynamics model | queue | queue, kinematicWaves |
| `linkDynamics` | How vehicles interact on links | FIFO | FIFO, PassingQ, SeepageQ |
| `nodeTransitionLogic` | How vehicles move between links | emptyBufferAfterBufferRandomDistribution_dontBlockNode | Multiple options |
| `flowCapacityFactor` | Scales network flow capacity | 1.0 | Positive values |
| `storageCapacityFactor` | Scales network storage capacity | 1.0 | Positive values |
| `stuckTime` | Time until vehicle considered stuck | 10.0 | Positive values |
| `removeStuckVehicles` | Whether to remove stuck vehicles | false | true, false |
| `insertingWaitingVehiclesBeforeDrivingVehicles` | Order of vehicle processing | true | true, false |
| `snapshotStyle` | Visualization style | queue | queue, equiDist, withHoles, kinematicWaves |
| `numberOfThreads` | Parallel processing threads | 1 | Positive integer |
| `usingFastCapacityUpdate` | Optimize flow capacity calculations | true | true, false |
| `vehiclesSource` | How vehicles are created | defaultVehicle | defaultVehicle, fromVehiclesData, modeVehicleTypesFromVehiclesData |

This table shows only a subset of the most important parameters. For a complete list, refer to the `QSimConfigGroup` class.

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:76-142](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:76-142), [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java:47-55](matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java:47-55)

## Debugging Advanced Configurations

When working with advanced configurations, debugging tools can be essential.

### Diagnosing Issues with Traffic Dynamics

```mermaid
flowchart TD
    subgraph "Common Issues"
        GridlockIssue["Gridlock\n(vehicles stuck)"]
        UnrealisticThroughput["Unrealistic\nthroughput"]
        WrongCongestion["Incorrect congestion\npatterns"]
    end

    subgraph "Diagnosis Tools"
        LoggingTools["Logging critical\nparameters"]
        EventAnalysis["Event analysis"]
        VisualInspection["Visual inspection\nvia Visualizer"]
        LinkAttributes["Link attributes\ndumped to network"]
    end

    subgraph "Relevant Attributes"
        FlowCap["flowCapacityPerTimeStep"]
        StorageCap["storageCapacity"]
        MaxInflowUsed["maxInflowUsedInQsim"]
        EffectiveNumberOfLanes["effectiveNumberOfLanesUsedInQsim"]
    end

    GridlockIssue --> LoggingTools
    UnrealisticThroughput --> EventAnalysis
    WrongCongestion --> VisualInspection
    
    LoggingTools --> FlowCap
    LoggingTools --> StorageCap
    VisualInspection --> LinkAttributes
    LinkAttributes --> MaxInflowUsed
    LinkAttributes --> EffectiveNumberOfLanes
```

Tips for debugging traffic dynamics:
- Check for warnings in the log about flow capacity or storage capacity
- Inspect link attributes dumped to the output network file
- Use event analysis to track when and where vehicles get stuck
- Enable detailed logging for specific components
- Run with a small sample size first

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:503-516](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:503-516), [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:424-456](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:424-456)

### Output Directory Structure

Understanding the output directory structure helps with debugging:

```
outputDirectory/
├── config.xml                 # Final configuration
├── network.xml                # Final network
├── plans.xml                  # Final population
├── ITERS/                     # Iteration outputs
│   └── it.{iteration}/        # Output for specific iteration
│       ├── events.xml         # Events file
│       ├── {iteration}.leg_histogram.png
│       ├── {iteration}.logsum.png
│       ├── {iteration}.scorestats.png
│       └── {iteration}.traveldist.png
└── output_events.xml          # Final iteration events
```

The OutputDirectoryHierarchy class manages this structure. You can configure:

```xml
<module name="controler">
    <param name="outputDirectory" value="./output" />
    <param name="overwriteFiles" value="deleteDirectoryIfExists" />
    <param name="createGraphs" value="true" />
    <param name="writeEventsInterval" value="10" />
    <param name="writePlansInterval" value="10" />
</module>
```

Sources: [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java:44-58](matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java:44-58), [matsim/src/main/java/org/matsim/core/controler/Controler.java:76-98](matsim/src/main/java/org/matsim/core/controler/Controler.java:76-98)

## Summary

Advanced MATSim usage involves:

1. **Traffic Dynamics Configuration**: Customizing how vehicles move through the network and how congestion forms
2. **Node and Link Behavior**: Customizing intersection and link behavior for realistic traffic flow
3. **Extension Development**: Creating custom extensions using the AbstractModule framework
4. **Performance Optimization**: Using multi-threading, fast capacity updates, and memory optimizations
5. **Advanced Configuration**: Leveraging the extensive QSim configuration options
6. **Debugging**: Understanding how to diagnose and fix issues with advanced configurations

Understanding these advanced topics enables you to customize MATSim for specific research or application needs while maintaining good performance.

---

# Page: Custom Extensions

# Custom Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/drt-extensions/src/main/java/org/matsim/contrib/drt/extension/edrt/run/EDrtModeOptimizerQSimModule.java](contribs/drt-extensions/src/main/java/org/matsim/contrib/drt/extension/edrt/run/EDrtModeOptimizerQSimModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DefaultDrtOptimizer.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DrtModeOptimizerQSimModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DrtModeOptimizerQSimModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImpl.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImpl.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleEntry.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/VehicleEntry.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/constraints/DrtRouteConstraints.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/constraints/DrtRouteConstraints.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/Depots.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/Depots.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/NearestStartLinkAsDepot.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/depot/NearestStartLinkAsDepot.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinder.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinder.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategy.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategy.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultInsertionCostCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultInsertionCostCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserter.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGenerator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionWithDetourData.java](contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/insertion/InsertionWithDetourData.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DefaultOfferAcceptor.java](contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DefaultOfferAcceptor.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequest.java](contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequest.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequestCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/passenger/DrtRequestCreator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteConstraintsCalculator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DefaultDrtRouteConstraintsCalculator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRoute.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRoute.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteCreator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteFactory.java](contribs/drt/src/main/java/org/matsim/contrib/drt/routing/DrtRouteFactory.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeRoutingModule.java](contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtModeRoutingModule.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/schedule/DrtRoutingDriveTaskUpdater.java](contribs/drt/src/main/java/org/matsim/contrib/drt/schedule/DrtRoutingDriveTaskUpdater.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/DrtScheduleInquiry.java](contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/DrtScheduleInquiry.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/EmptyVehicleRelocator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/EmptyVehicleRelocator.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/RequestInsertionScheduler.java](contribs/drt/src/main/java/org/matsim/contrib/drt/scheduler/RequestInsertionScheduler.java)
- [contribs/drt/src/main/java/org/matsim/contrib/drt/vrpagent/DrtActionCreator.java](contribs/drt/src/main/java/org/matsim/contrib/drt/vrpagent/DrtActionCreator.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImplTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/VehicleDataEntryFactoryImplTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinderTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/BestInsertionFinderTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategyTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/CostCalculationStrategyTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserterTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DefaultUnplannedRequestInserterTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimatorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/DetourTimeEstimatorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculatorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionCostCalculatorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculatorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionDetourTimeCalculatorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGeneratorTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/optimizer/insertion/InsertionGeneratorTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/routing/DrtRoutingModuleTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/routing/DrtRoutingModuleTest.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunDrtExampleIT.java](contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunDrtExampleIT.java)
- [contribs/drt/src/test/java/org/matsim/contrib/drt/scheduler/DefaultRequestInsertionSchedulerTest.java](contribs/drt/src/test/java/org/matsim/contrib/drt/scheduler/DefaultRequestInsertionSchedulerTest.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/AbstractRoutingDriveTaskUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/AbstractRoutingDriveTaskUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/DriveTaskUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/DriveTaskUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/ScheduleTimingUpdater.java](contribs/dvrp/src/main/java/org/matsim/contrib/dvrp/schedule/ScheduleTimingUpdater.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java](contribs/dvrp/src/main/java/org/matsim/contrib/dynagent/run/DynQSimConfigConsistencyChecker.java)
- [contribs/dvrp/src/main/java/org/matsim/contrib/zone/skims/TravelTimeMatrix.java](contribs/dvrp/src/main/java/org/matsim/contrib/zone/skims/TravelTimeMatrix.java)
- [contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java](contribs/shared_mobility/src/test/java/org/matsim/contrib/shared_mobility/RunIT.java)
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

</details>



This document explains how to create custom extensions for MATSim to add new features or functionality beyond what is available in the core framework. It provides a technical guide to the extension mechanisms and how to integrate custom components into the MATSim simulation framework.

For information about configuration options, see the Configuration System page [2.3](#2.3). For information about the core architecture of MATSim, see the Core Architecture page [2](#2).

## Overview of Extension Mechanisms

MATSim provides several mechanisms for extending its functionality:

1. **Module Extensions**: Using `AbstractModule` to bind custom components into MATSim's dependency injection system
2. **QSim Extensions**: Extending the mobility simulation behavior using `AbstractQSimModule`
3. **Controller Listeners**: Adding hooks into the simulation lifecycle
4. **Custom Algorithms**: Implementing specialized algorithms for routing, optimization, etc.

These extension mechanisms are underpinned by the Guice dependency injection framework, which lets you wire together custom components with MATSim's core systems.

```mermaid
flowchart TD
    subgraph "MATSim Core"
        Controller["Controler\n(Main coordination)"]
        Injector["Injector\n(Dependency management)"]
        QSim["QSim\n(Mobility simulation)"]
    end
    
    subgraph "Extension Points"
        AM["AbstractModule\n(Service bindings)"]
        AQM["AbstractQSimModule\n(Simulation behavior)"]
        CL["ControlerListener\n(Lifecycle hooks)"]
    end
    
    subgraph "Custom Components"
        CM["Custom Modules"]
        CQM["Custom QSim Modules"]
        CCL["Custom Listeners"]
        CS["Custom Services"]
    end
    
    Controller --> Injector
    Controller --> QSim
    
    AM --> Injector
    AQM --> QSim
    CL --> Controller
    
    CM --> AM
    CQM --> AQM
    CCL --> CL
    CM --> CS
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java](https://github.com/matsim-org/matsim-libs), [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java](https://github.com/matsim-org/matsim-libs), [matsim/src/main/java/org/matsim/core/controler/Injector.java](https://github.com/matsim-org/matsim-libs)

## The Controler and Module System

The `Controler` class is the central orchestration component in MATSim. It handles the initialization, execution, and cleanup of the simulation. It also provides methods for registering custom components:

```mermaid
classDiagram
    class Controler {
        +addOverridingModule(AbstractModule)
        +addQSimModule(AbstractQSimModule)
        +addOverridingQSimModule(AbstractQSimModule)
        +configureQSimComponents(QSimComponentsConfigurator)
        +addControlerListener(ControlerListener)
    }
    
    class AbstractModule {
        +install()
        +bind()
        +addEventHandlerBinding()
        +installQSimModule()
        +addMobsimListenerBinding()
    }
    
    class CustomModule {
        +install()
    }
    
    Controler --> AbstractModule: installs
    AbstractModule <|-- CustomModule: extends
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:471-495](https://github.com/matsim-org/matsim-libs), [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:118-150](https://github.com/matsim-org/matsim-libs)

### Adding a Custom Module

The main way to extend MATSim is to create a custom module by extending `AbstractModule` and registering it with the `Controler`:

```java
// Create a custom module
final AbstractModule customModule = new AbstractModule() {
    @Override
    public void install() {
        // Bind your custom services here
        bind(MyCustomService.class).to(MyCustomServiceImpl.class);
        
        // Add event handlers
        addEventHandlerBinding().to(MyCustomEventHandler.class);
        
        // Install QSim modules
        installQSimModule(new MyCustomQSimModule());
    }
};

// Register it with the controller
controler.addOverridingModule(customModule);
```

The `AbstractModule` class provides several methods for binding custom components:

- `bind()`: Binds a service interface to an implementation
- `addEventHandlerBinding()`: Registers an event handler
- `installQSimModule()`: Adds a QSim module
- `addMobsimListenerBinding()`: Adds a mobility simulation listener

Sources: [matsim/src/main/java/org/matsim/core/controler/AbstractModule.java:129-138](https://github.com/matsim-org/matsim-libs)

### QSim Extensions

To extend the mobility simulation (QSim), you can create a custom `AbstractQSimModule`:

```java
final AbstractQSimModule customQSimModule = new AbstractQSimModule() {
    @Override
    protected void configureQSim() {
        // Configure QSim components
        bind(MyCustomQSimComponent.class).to(MyCustomQSimComponentImpl.class);
    }
};

// Register it with the controller
controler.addQSimModule(customQSimModule);
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:496-505](https://github.com/matsim-org/matsim-libs)

## Dependency Injection System

MATSim uses Google Guice for dependency injection, which allows for loosely coupled components. The `Injector` class creates a Guice injector with MATSim-specific configuration:

```mermaid
flowchart LR
    subgraph "Dependency Injection"
        MM["MATSim Module"]
        CM["Custom Module"]
        Inj["Injector"]
        Comp["Components"]
    end
    
    MM --> Inj
    CM --> Inj
    Inj --> Comp: creates/injects
```

The injector resolves dependencies at runtime, allowing you to focus on implementing the components without worrying about instantiation or dependency management.

Sources: [matsim/src/main/java/org/matsim/core/controler/Injector.java:58-77](https://github.com/matsim-org/matsim-libs)

## Real-World Example: DRT Extension

The Demand Responsive Transport (DRT) extension is a good example of a comprehensive MATSim extension. It implements on-demand transportation services:

```mermaid
flowchart TD
    subgraph "DRT Extension Architecture"
        DC["DrtControlerCreator"]
        DM["DrtModule"]
        DO["DrtOptimizer"]
        UI["UnplannedRequestInserter"]
        IG["InsertionGenerator"]
        CC["InsertionCostCalculator"]
        
        DC --> DM
        DM --> DO
        DO --> UI
        UI --> IG
        UI --> CC
    end
    
    subgraph "Integration with MATSim"
        Controler["Controler"]
        QSim["QSim"]
        
        DC --> Controler: creates
        Controler --> QSim: configures
    end
```

### DRT Controller Creation

The `DrtControlerCreator` shows how to create a custom controller with specific modules:

```java
public static Controler createControler(Config config, Scenario scenario, boolean otfvis) {
    // Create a Controler with the scenario
    Controler controler = new Controler(scenario);
    
    // Add DVRP module
    controler.addOverridingModule(new DvrpModule());
    
    // Add DRT-specific module
    controler.addOverridingModule(new MultiModeDrtModule());
    
    // Configure QSim components
    controler.configureQSimComponents(DvrpQSimComponents.activateAllModes(multiModeDrtConfig));
    
    return controler;
}
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java:76-89](https://github.com/matsim-org/matsim-libs)

### DRT Optimization Components

The DRT extension provides several components for optimizing transportation services:

- `DefaultDrtOptimizer`: Manages the overall optimization process
- `UnplannedRequestInserter`: Inserts new ride requests into vehicle schedules
- `InsertionGenerator`: Generates possible insertion points for requests
- `InsertionCostCalculator`: Evaluates the cost of different insertions

These components are wired together through the dependency injection system:

```java
// Example from DrtModeOptimizerQSimModule
bindModal(UnplannedRequestInserter.class).toProvider(modalProvider(
    getter -> new DefaultUnplannedRequestInserter(drtCfg, getter.getModal(Fleet.class),
        getter.get(MobsimTimer.class), getter.get(EventsManager.class),
        getter.getModal(RequestInsertionScheduler.class),
        getter.getModal(VehicleEntry.EntryFactory.class), getter.getModal(DrtInsertionSearch.class),
        getter.getModal(DrtRequestInsertionRetryQueue.class), getter.getModal(DrtOfferAcceptor.class),
        getter.getModal(QSimScopeForkJoinPoolHolder.class).getPool(),
        getter.getModal(PassengerStopDurationProvider.class), getter.getModal(RequestFleetFilter.class)))).asEagerSingleton();
```

Sources: [contribs/drt/src/main/java/org/matsim/contrib/drt/optimizer/DrtModeOptimizerQSimModule.java:112-119](https://github.com/matsim-org/matsim-libs)

## Creating Your Own Extension

Here's a step-by-step guide to creating your own MATSim extension:

### 1. Design Your Extension

Identify what functionality you want to add and which MATSim components you need to extend or integrate with.

### 2. Create Custom Modules

Create one or more `AbstractModule` subclasses to bind your custom components:

```java
public class MyExtensionModule extends AbstractModule {
    @Override
    public void install() {
        // Bind your services
        bind(MyService.class).to(MyServiceImpl.class);
        
        // Add event handlers
        addEventHandlerBinding().to(MyEventHandler.class);
        
        // For mode-specific extensions, use mode annotation
        bind(TravelTime.class).annotatedWith(Names.named("myMode")).to(MyTravelTime.class);
    }
}
```

### 3. Create QSim Modules (if needed)

If your extension modifies simulation behavior, create an `AbstractQSimModule`:

```java
public class MyQSimModule extends AbstractQSimModule {
    @Override
    protected void configureQSim() {
        // Configure QSim components
        bind(MyQSimComponent.class).to(MyQSimComponentImpl.class);
    }
}
```

### 4. Create Controller Listeners (if needed)

To hook into the simulation lifecycle, implement the `ControlerListener` interface:

```java
public class MyListener implements BeforeMobsimListener {
    @Override
    public void notifyBeforeMobsim(BeforeMobsimEvent event) {
        // Do something before each mobsim iteration
    }
}
```

### 5. Register with the Controler

Register your components with the `Controler`:

```java
Controler controler = new Controler(scenario);
controler.addOverridingModule(new MyExtensionModule());
controler.addQSimModule(new MyQSimModule());
controler.addControlerListener(new MyListener());
```

Sources: [matsim/src/main/java/org/matsim/core/controler/Controler.java:442-495](https://github.com/matsim-org/matsim-libs), [contribs/drt/src/main/java/org/matsim/contrib/drt/run/DrtControlerCreator.java:76-89](https://github.com/matsim-org/matsim-libs)

## Extension Output Files

Custom extensions often generate output files. MATSim provides an `OutputDirectoryHierarchy` class to manage output directories:

```java
// Get the output directory handler from the controller
OutputDirectoryHierarchy outputDir = controler.getControlerIO();

// Generate output files in the correct directories
String outputFile = outputDir.getOutputFilename("myExtension.csv");
```

The `DumpDataAtEndImpl` class shows how to properly write output files during shutdown:

```java
@Override
public void notifyShutdown(ShutdownEvent event) {
    // Only write data if shutdown was expected
    if (!event.isUnexpected()) {
        // Write your data
        writeMyData(controlerIO.getOutputFilename("myData.csv"));
    }
}
```

Sources: [matsim/src/main/java/org/matsim/core/controler/OutputDirectoryHierarchy.java:140-148](https://github.com/matsim-org/matsim-libs), [matsim/src/main/java/org/matsim/core/controler/corelisteners/DumpDataAtEndImpl.java:115-141](https://github.com/matsim-org/matsim-libs)

## Best Practices

### 1. Use Dependency Injection

Rather than creating components directly, let Guice handle instantiation:

```java
// In your module
bind(MyService.class).to(MyServiceImpl.class);

// In your service implementation
@Inject
private MyServiceImpl(Dependency1 dep1, Dependency2 dep2) {
    // Use dependencies
}
```

### 2. Extend Existing Components

When possible, extend existing MATSim components rather than creating entirely new ones:

```java
public class MyCustomRouter extends DefaultLeastCostPathCalculator {
    // Override methods to customize behavior
}
```

### 3. Follow MATSim Event System

Use the event system for communication between components:

```java
// Create and emit a custom event
MyCustomEvent event = new MyCustomEvent(time, id);
eventsManager.processEvent(event);

// Handle events
public class MyEventHandler implements MyCustomEventHandler {
    @Override
    public void handleEvent(MyCustomEvent event) {
        // Process the event
    }
}
```

### 4. Check Configuration Consistency

Implement a `ConfigConsistencyChecker` to validate your extension's configuration:

```java
public class MyConfigConsistencyChecker implements ConfigConsistencyChecker {
    @Override
    public void checkConsistency(Config config) {
        // Check configuration parameters
        MyConfigGroup myConfig = (MyConfigGroup) config.getModule("myExtension");
        if (myConfig.getParameter() < 0) {
            throw new RuntimeException("Parameter must be non-negative");
        }
    }
}

// Register the checker
config.addConfigConsistencyChecker(new MyConfigConsistencyChecker());
```

Sources: [matsim/src/main/java/org/matsim/core/config/consistency/ConfigConsistencyCheckerImpl.java:47-67](https://github.com/matsim-org/matsim-libs)

## Testing Your Extension

MATSim provides testing utilities to help verify your extension's functionality:

```java
@Test
public void testMyExtension() {
    // Create a test configuration
    Config config = ConfigUtils.createConfig();
    
    // Configure your extension
    config.addModule(new MyConfigGroup());
    
    // Create a controller with the test configuration
    Controler controler = new Controler(config);
    
    // Add your extension
    controler.addOverridingModule(new MyExtensionModule());
    
    // Run the simulation
    controler.run();
    
    // Verify results
    // ...
}
```

See the `RunDrtExampleIT` class for a comprehensive example of testing an extension.

Sources: [contribs/drt/src/test/java/org/matsim/contrib/drt/run/examples/RunDrtExampleIT.java:85-122](https://github.com/matsim-org/matsim-libs)

## Summary

Creating custom extensions for MATSim involves:

1. Extending `AbstractModule` to bind your custom components
2. Creating QSim modules if you need to modify simulation behavior
3. Implementing controller listeners to hook into the simulation lifecycle
4. Registering your components with the `Controler`

The DRT contrib package provides a real-world example of a comprehensive extension, demonstrating how to implement custom algorithms, modules, and integration with MATSim's core components.

By following these guidelines, you can create powerful extensions that enhance MATSim's functionality to address specific transportation simulation needs.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contribs/application/src/main/java/org/matsim/application/analysis/emissions/AirPollutionSpatialAggregation.java](contribs/application/src/main/java/org/matsim/application/analysis/emissions/AirPollutionSpatialAggregation.java)
- [contribs/application/src/main/java/org/matsim/application/analysis/traffic/LinkStats.java](contribs/application/src/main/java/org/matsim/application/analysis/traffic/LinkStats.java)
- [contribs/application/src/main/java/org/matsim/application/prepare/CreateLandUseShp.java](contribs/application/src/main/java/org/matsim/application/prepare/CreateLandUseShp.java)
- [contribs/application/src/main/java/org/matsim/application/prepare/population/CleanPopulation.java](contribs/application/src/main/java/org/matsim/application/prepare/population/CleanPopulation.java)
- [contribs/application/src/test/java/org/matsim/application/prepare/population/CloseTrajectoriesTest.java](contribs/application/src/test/java/org/matsim/application/prepare/population/CloseTrajectoriesTest.java)
- [contribs/application/test/input/org/matsim/application/prepare/population/persons.xml](contribs/application/test/input/org/matsim/application/prepare/population/persons.xml)
- [contribs/emissions/src/main/java/org/matsim/contrib/emissions/events/EmissionEventsReader.java](contribs/emissions/src/main/java/org/matsim/contrib/emissions/events/EmissionEventsReader.java)
- [contribs/hybridsim/.gitignore](contribs/hybridsim/.gitignore)
- [contribs/hybridsim/README.md](contribs/hybridsim/README.md)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventImpl.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/events/XYVxVyEventsHandler.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/grpc/GRPCExternalClient.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/run/RunExample.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/ExternalEngine.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/simulation/HybridMobsimProvider.java)
- [contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java](contribs/hybridsim/src/main/java/org/matsim/contrib/hybridsim/utils/IdIntMapper.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/HybridNetworkFactory.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkInternalIAdapter.java)
- [contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java](contribs/hybridsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QSimExternalTransitionLink.java)
- [contribs/hybridsim/src/main/proto/hybridsim.proto](contribs/hybridsim/src/main/proto/hybridsim.proto)
- [contribs/hybridsim/src/main/resources/corridor_geo.xml](contribs/hybridsim/src/main/resources/corridor_geo.xml)
- [contribs/hybridsim/src/main/resources/corridor_ini.xml](contribs/hybridsim/src/main/resources/corridor_ini.xml)
- [contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchAndEgressTimeEvaluator.java](contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchAndEgressTimeEvaluator.java)
- [contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchEvaluator.java](contribs/parking/src/main/java/org/matsim/contrib/parking/parkingsearch/evaluation/ParkingSearchEvaluator.java)
- [contribs/protobuf/README.md](contribs/protobuf/README.md)
- [contribs/signals/src/main/java/org/matsim/contrib/signals/events/SignalGroupStateChangedEventMapper.java](contribs/signals/src/main/java/org/matsim/contrib/signals/events/SignalGroupStateChangedEventMapper.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/SignalTurnAcceptanceLogic.java)
- [contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java](contribs/signals/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/UnprotectedLeftTurnAcceptanceLogic.java)
- [contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java](contribs/signals/src/test/java/org/matsim/contrib/signals/data/conflicts/AnalyzeSingleIntersectionLeftTurnDelays.java)
- [matsim/src/main/java/org/matsim/analysis/TransportPlanningMainModeIdentifier.java](matsim/src/main/java/org/matsim/analysis/TransportPlanningMainModeIdentifier.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonInitializedEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonInitializedEvent.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java](matsim/src/main/java/org/matsim/api/core/v01/events/PersonStuckAndContinueEvent.java)
- [matsim/src/main/java/org/matsim/api/core/v01/events/handler/PersonInitializedEventHandler.java](matsim/src/main/java/org/matsim/api/core/v01/events/handler/PersonInitializedEventHandler.java)
- [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java](matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForMobsim.java](matsim/src/main/java/org/matsim/core/controler/PrepareForMobsim.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForMobsimImpl.java](matsim/src/main/java/org/matsim/core/controler/PrepareForMobsimImpl.java)
- [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java](matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java)
- [matsim/src/main/java/org/matsim/core/events/EventsReaderJson.java](matsim/src/main/java/org/matsim/core/events/EventsReaderJson.java)
- [matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java](matsim/src/main/java/org/matsim/core/events/EventsReaderXMLv1.java)
- [matsim/src/main/java/org/matsim/core/events/MatsimEventsReader.java](matsim/src/main/java/org/matsim/core/events/MatsimEventsReader.java)
- [matsim/src/main/java/org/matsim/core/events/MatsimXmlEventsParser.java](matsim/src/main/java/org/matsim/core/events/MatsimXmlEventsParser.java)
- [matsim/src/main/java/org/matsim/core/mobsim/framework/PlanAgent.java](matsim/src/main/java/org/matsim/core/mobsim/framework/PlanAgent.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/BasicPlanAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/HasModifiablePlan.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/HasModifiablePlan.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PersonDriverAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PlanBasedDriverAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgent.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgent.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgentImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/TransitAgentImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/WithinDayAgentUtils.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQNode.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/ConfigurableQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultQNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/DefaultTurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/NetElementActivationRegistry.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLaneI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLanesNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetwork.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNetworkFactory.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeI.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/RunFlexibleQNetworkFactoryExample.java)
- [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java](matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/TurnAcceptanceLogic.java)
- [matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java](matsim/src/main/java/org/matsim/core/population/algorithms/PersonPrepareForSim.java)
- [matsim/src/main/java/org/matsim/core/router/FallbackRoutingModule.java](matsim/src/main/java/org/matsim/core/router/FallbackRoutingModule.java)
- [matsim/src/main/java/org/matsim/core/router/FallbackRoutingModuleDefaultImpl.java](matsim/src/main/java/org/matsim/core/router/FallbackRoutingModuleDefaultImpl.java)
- [matsim/src/main/java/org/matsim/core/router/MainModeIdentifierImpl.java](matsim/src/main/java/org/matsim/core/router/MainModeIdentifierImpl.java)
- [matsim/src/main/java/org/matsim/core/router/PlanRouter.java](matsim/src/main/java/org/matsim/core/router/PlanRouter.java)
- [matsim/src/main/java/org/matsim/core/router/TripRouter.java](matsim/src/main/java/org/matsim/core/router/TripRouter.java)
- [matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java](matsim/src/main/java/org/matsim/core/router/TripStructureUtils.java)
- [matsim/src/main/java/org/matsim/core/trafficmonitoring/FreeSpeedTravelTime.java](matsim/src/main/java/org/matsim/core/trafficmonitoring/FreeSpeedTravelTime.java)
- [matsim/src/main/java/org/matsim/withinday/mobsim/WithinDayEngine.java](matsim/src/main/java/org/matsim/withinday/mobsim/WithinDayEngine.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/CurrentLegReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/CurrentLegReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/InitialReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/InitialReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/replanning/replanners/interfaces/WithinDayReplanner.java](matsim/src/main/java/org/matsim/withinday/replanning/replanners/interfaces/WithinDayReplanner.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditPlans.java](matsim/src/main/java/org/matsim/withinday/utils/EditPlans.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java](matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java)
- [matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java](matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java)
- [matsim/src/test/java/org/matsim/core/controler/PrepareForSimImplTest.java](matsim/src/test/java/org/matsim/core/controler/PrepareForSimImplTest.java)
- [matsim/src/test/java/org/matsim/core/events/CustomEventTest.java](matsim/src/test/java/org/matsim/core/events/CustomEventTest.java)
- [matsim/src/test/java/org/matsim/core/events/PersonInitializedEventTest.java](matsim/src/test/java/org/matsim/core/events/PersonInitializedEventTest.java)
- [matsim/src/test/java/org/matsim/core/events/algorithms/EventWriterJsonTest.java](matsim/src/test/java/org/matsim/core/events/algorithms/EventWriterJsonTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/QSimTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/LinkSpeedCalculatorIntegrationTest.java)
- [matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java](matsim/src/test/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkTest.java)
- [matsim/src/test/java/org/matsim/core/router/FallbackRoutingModuleTest.java](matsim/src/test/java/org/matsim/core/router/FallbackRoutingModuleTest.java)
- [matsim/src/test/java/org/matsim/withinday/utils/ReplacePlanElementsTest.java](matsim/src/test/java/org/matsim/withinday/utils/ReplacePlanElementsTest.java)
- [matsim/test/input/org/matsim/core/network/NetworkChangeEventsParserWriterTest/testChangeEventsParserWriter/testNetworkChangeEvents.xml](matsim/test/input/org/matsim/core/network/NetworkChangeEventsParserWriterTest/testChangeEventsParserWriter/testNetworkChangeEvents.xml)

</details>



This document provides guidance on optimizing MATSim simulations for better computational performance. It covers key configuration options, architectural optimizations, and best practices for running large-scale simulations efficiently. For information about custom extensions, see [Custom Extensions](#5.1).

## Core Configuration Options for Performance

MATSim offers several configuration options that significantly impact simulation performance. These can be set in the config file or programmatically in the `QSimConfigGroup`.

### Threading and Parallelization

One of the most direct ways to improve simulation speed is to use multiple threads:

```xml
<module name="qsim">
    <param name="numberOfThreads" value="4" />
</module>
```

The `numberOfThreads` parameter determines how many threads the QSim will use for the simulation. Set this to the number of available CPU cores for optimal performance, though in some cases slightly fewer threads than cores may perform better due to reduced context switching.

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:496-507](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/QSimTest.java:101-107]().

### Fast Capacity Update

The fast capacity update mechanism optimizes link flow capacity calculations:

```xml
<module name="qsim">
    <param name="usingFastCapacityUpdate" value="true" />
</module>
```

When enabled (which is the default), flow capacities are updated only when an agent attempts to enter a link or is added to the buffer, rather than in every time step. This can significantly improve performance for large networks.

```mermaid
flowchart TD
    subgraph "Flow Capacity Update Strategies"
        FastUpdate["Fast Capacity Update\n(Reactive)"]
        SlowUpdate["Slow Capacity Update\n(Every time step)"]
    end
    
    FastUpdate -->|"If agent wants to enter link"| UpdateCap["Update flow accumulation"]
    FastUpdate -->|"If agent is added to buffer"| UpdateCap
    SlowUpdate -->|"Every time step"| UpdateCap
    
    UpdateCap --> Simulation["Continue Simulation"]
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:326-342](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:344-353](). [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:343-346]().

### Traffic Dynamics Selection

The traffic dynamics setting significantly impacts both computational performance and simulation accuracy:

```xml
<module name="qsim">
    <param name="trafficDynamics" value="queue" />
</module>
```

MATSim supports three traffic dynamics models:

1. `queue` - Simplest and fastest model, but less realistic
2. `withHoles` - Deprecated; includes spatial limitations 
3. `kinematicWaves` - Most realistic; models backward-moving congestion waves but has higher computational cost

For large-scale simulations where performance is critical, the `queue` option provides the best performance. For more realistic congestion modeling, `kinematicWaves` should be used despite its higher computational cost.

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:461-466](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:382-464]().

### Link Dynamics Configuration

The link dynamics setting determines how vehicles interact on links:

```xml
<module name="qsim">
    <param name="linkDynamics" value="FIFO" />
</module>
```

Available options:
- `FIFO` - First-In-First-Out; simplest and most efficient
- `PassingQ` - Allows faster vehicles to overtake; more realistic but computationally more expensive
- `SeepageQ` - Allows designated modes (like bicycles) to "seep" through congestion; most realistic but most computationally intensive

For maximum performance, use `FIFO`. This is especially impactful for congested networks.

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:145-147](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkLanesImpl.java:390-395]().

## Architectural Optimizations

### Node and Link Activation/Deactivation

MATSim implements an optimization where nodes and links are deactivated when they have no vehicles or pending activities. This significantly reduces the computational load by avoiding processing inactive parts of the network.

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Active: Vehicle enters\nor waiting list\nnot empty
    Active --> Inactive: No vehicles\nand nothing waiting
    
    note right of Active: Processed every time step
    note right of Inactive: Skipped during processing
```

This optimization happens automatically and is most effective in scenarios with unevenly distributed traffic.

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java:150-156](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QLinkImpl.java:262-269]().

### Memory Management and Object Reuse

MATSim implements several strategies to minimize memory consumption and garbage collection overhead:

1. **Vehicle Reuse**: Vehicles are created once and reused rather than creating new instances for each trip
2. **Concurrent Collections**: Thread-safe collections like `ConcurrentHashMap` are used to manage vehicles and agents
3. **Plan Modification**: Agents modify copies of plans rather than creating new ones each time

```mermaid
flowchart LR
    subgraph "Memory Optimization Strategy"
        CreateVehicles["Create Vehicles\n(once during PrepareForSim)"]
        ReuseVehicles["Reuse Vehicles\n(during simulation)"]
        VehiclePool["Vehicle Pool\n(parkedVehicles map)"]
    end
    
    CreateVehicles --> VehiclePool
    VehiclePool <--> ReuseVehicles
```

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/agents/PopulationAgentSource.java:85-96](). [matsim/src/main/java/org/matsim/core/controler/PrepareForSimImpl.java:173-196](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/AbstractQLink.java:78-85]().

## Advanced Performance Optimization Techniques

### Efficient Agent Planning

#### Minimizing Plan Modification During Simulation

When implementing within-day replanning (modifying agent plans during simulation), performance can be significantly affected. Key strategies to maintain performance:

1. **Limit replanning frequency**: Only modify plans when necessary
2. **Target specific agents**: Apply replanning to selected agents rather than the entire population
3. **Cache route calculations**: Use memoization for previously calculated routes

```mermaid
sequenceDiagram
    participant Agent
    participant TripRouter
    participant RouteCache
    
    Agent->>TripRouter: Request route
    TripRouter->>RouteCache: Check cache
    alt Route in cache
        RouteCache->>TripRouter: Return cached route
        TripRouter->>Agent: Return route
    else Route not in cache
        RouteCache->>TripRouter: Cache miss
        TripRouter->>TripRouter: Calculate route
        TripRouter->>RouteCache: Store in cache
        TripRouter->>Agent: Return route
    end
```

Sources: [matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java:145-172](). [matsim/src/main/java/org/matsim/core/router/TripRouter.java:146-180](). [matsim/src/main/java/org/matsim/withinday/utils/EditRoutes.java:1-50]().

### Queue Implementation Optimization

The queue implementation used for link buffers significantly impacts performance:

```xml
<module name="qsim">
    <param name="flowCapacityFactor" value="1.0" />
    <param name="storageCapacityFactor" value="1.0" />
</module>
```

These parameters scale the flow and storage capacities of the network:
- Reducing these values for sample populations proportionally reduces computational load
- The `flowCapacityFactor` affects how many vehicles can enter/exit a link per time step
- The `storageCapacityFactor` affects how many vehicles can be on a link at once

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:376-377](). [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:383-401]().

### Flow Capacity Easing

For simulations with specific modes like public transit, flow capacity easing can improve performance:

```xml
<module name="qsim">
    <param name="pcuThresholdForFlowCapacityEasing" value="0.3" />
</module>
```

This allows smaller vehicles (< threshold in PCU) to enter links even when flow capacity is exhausted, which can be particularly useful for preventing buses from being delayed behind private cars in subsampled scenarios.

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:696-700](). [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:699-704]().

## Performance Profiling and Measurement

### Monitoring Simulation Performance

To optimize performance, it's important to identify bottlenecks. Key metrics to monitor:

1. **Iteration Times**: Track time per iteration to identify performance degradation
2. **Memory Usage**: Monitor heap size to identify potential memory leaks
3. **Thread Utilization**: Ensure threads are properly utilized
4. **Link Activity**: Identify heavily congested links that may be performance bottlenecks

```mermaid
flowchart TD
    Profiling["Performance Profiling Process"]
    Measurement["Measure baseline\nperformance"]
    Config["Apply configuration\nchanges"]
    Test["Run test\nsimulation"]
    Evaluate["Evaluate metrics\nand comparison"]
    Decision{"Improvement?"}
    Accept["Accept changes"]
    Reject["Reject changes"]
    
    Profiling --> Measurement
    Measurement --> Config
    Config --> Test
    Test --> Evaluate
    Evaluate --> Decision
    Decision -->|Yes| Accept
    Decision -->|No| Reject
```

### Balancing Accuracy and Performance

In large-scale simulations, it's often necessary to trade some accuracy for performance:

1. **Sample Populations**: Use a sample of the population (e.g., 10%) and adjust flow/storage capacities accordingly
2. **Simplified Networks**: Remove unnecessary details from the network
3. **Aggregated Demand**: Group similar trips to reduce computational load
4. **Time Step Size**: Increasing the time step can improve performance but reduce temporal resolution

```xml
<module name="qsim">
    <param name="timeStepSize" value="1.0" />
</module>
```

The `timeStepSize` parameter defines the simulation's temporal resolution in seconds. Larger values improve performance but reduce accuracy, particularly for congestion dynamics.

Sources: [matsim/src/main/java/org/matsim/core/config/groups/QSimConfigGroup.java:367-370](). [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QueueWithBuffer.java:490-504]().

## Practical Configuration Examples

### High Performance Configuration (Prioritizing Speed)

```xml
<module name="qsim">
    <param name="numberOfThreads" value="8" />
    <param name="usingFastCapacityUpdate" value="true" />
    <param name="trafficDynamics" value="queue" />
    <param name="linkDynamics" value="FIFO" />
    <param name="flowCapacityFactor" value="0.1" />
    <param name="storageCapacityFactor" value="0.1" />
    <param name="timeStepSize" value="1.0" />
</module>
```

### Balanced Configuration (Performance and Accuracy)

```xml
<module name="qsim">
    <param name="numberOfThreads" value="8" />
    <param name="usingFastCapacityUpdate" value="true" />
    <param name="trafficDynamics" value="kinematicWaves" />
    <param name="linkDynamics" value="PassingQ" />
    <param name="flowCapacityFactor" value="0.1" />
    <param name="storageCapacityFactor" value="0.1" />
    <param name="timeStepSize" value="1.0" />
</module>
```

### High Accuracy Configuration (Prioritizing Realism)

```xml
<module name="qsim">
    <param name="numberOfThreads" value="8" />
    <param name="usingFastCapacityUpdate" value="false" />
    <param name="trafficDynamics" value="kinematicWaves" />
    <param name="linkDynamics" value="SeepageQ" />
    <param name="flowCapacityFactor" value="1.0" />
    <param name="storageCapacityFactor" value="1.0" />
    <param name="timeStepSize" value="1.0" />
</module>
```

## Common Performance Pitfalls

### Overutilization of Threads

Setting too many threads can lead to excessive context switching and reduced performance. As a general rule, set `numberOfThreads` to the number of available CPU cores, or slightly less for I/O-bound simulations.

### Excessive Within-Day Replanning

Modifying agent plans during simulation can be extremely computationally expensive. Limit replanning to critical agents or decision points to maintain performance.

Sources: [matsim/src/main/java/org/matsim/withinday/utils/EditTrips.java:82-116](). [matsim/src/main/java/org/matsim/withinday/replanning/replanners/NextLegReplanner.java:1-20]().

### Memory Leaks in Custom Extensions

When creating custom extensions, be mindful of potential memory leaks, especially when storing agent states or routes. Always use weak references when caching agent information for long periods.

### Network Design Issues

Extremely small links or very high densities of nodes can create performance bottlenecks. During network preparation, consider consolidating short links and simplifying complex intersections.

Sources: [matsim/src/main/java/org/matsim/core/mobsim/qsim/qnetsimengine/QNodeImpl.java:20-30]().

By applying the configuration options and strategies described in this document, you can significantly improve the performance of your MATSim simulations while maintaining an appropriate level of accuracy for your specific use case.