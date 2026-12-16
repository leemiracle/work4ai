<!-- source: DeepWiki mcp.deepwiki.com · repo matsim-org/matsim-libs · page 2 Core Architecture · fetched 2026-11-24 -->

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

