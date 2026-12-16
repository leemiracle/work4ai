<!-- source: DeepWiki mcp.deepwiki.com · repo matsim-org/matsim-libs · page 5 Advanced Topics · fetched 2026-11-24 -->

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

