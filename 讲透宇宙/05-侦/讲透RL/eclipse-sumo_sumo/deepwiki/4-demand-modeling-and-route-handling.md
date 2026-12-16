<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-sumo/sumo · page 4 Demand Modeling and Route Handling · fetched 2026-11-13 -->

# Demand Modeling and Route Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [build_config/build_req_deb.txt](build_config/build_req_deb.txt)
- [build_config/debian/patches/series](build_config/debian/patches/series)
- [build_config/docker/Dockerfile.jenkins-build](build_config/docker/Dockerfile.jenkins-build)
- [build_config/docker/Dockerfile.ubuntu.1.2.0-minimal](build_config/docker/Dockerfile.ubuntu.1.2.0-minimal)
- [build_config/docker/Dockerfile.ubuntu.git](build_config/docker/Dockerfile.ubuntu.git)
- [docs/web/docs/Car-Following-Models.md](docs/web/docs/Car-Following-Models.md)
- [docs/web/docs/Contributed/SUMOPy.md](docs/web/docs/Contributed/SUMOPy.md)
- [docs/web/docs/Contributed/SUMOPy/GUI/Getting_Started.md](docs/web/docs/Contributed/SUMOPy/GUI/Getting_Started.md)
- [docs/web/docs/Data/Scenarios.md](docs/web/docs/Data/Scenarios.md)
- [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md](docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md)
- [docs/web/docs/Demand/Automatic_Routing.md](docs/web/docs/Demand/Automatic_Routing.md)
- [docs/web/docs/Demand/Dynamic_User_Assignment.md](docs/web/docs/Demand/Dynamic_User_Assignment.md)
- [docs/web/docs/Demand/Shortest_or_Optimal_Path_Routing.md](docs/web/docs/Demand/Shortest_or_Optimal_Path_Routing.md)
- [docs/web/docs/Developer/CodeStyle.md](docs/web/docs/Developer/CodeStyle.md)
- [docs/web/docs/Developer/Docker.md](docs/web/docs/Developer/Docker.md)
- [docs/web/docs/Developer/GitStuff.md](docs/web/docs/Developer/GitStuff.md)
- [docs/web/docs/Developer/HowToRelease.md](docs/web/docs/Developer/HowToRelease.md)
- [docs/web/docs/Developer/How_To/Lane-Changing_Model.md](docs/web/docs/Developer/How_To/Lane-Changing_Model.md)
- [docs/web/docs/Developer/Network_Building_Process.md](docs/web/docs/Developer/Network_Building_Process.md)
- [docs/web/docs/Developer/Profiling.md](docs/web/docs/Developer/Profiling.md)
- [docs/web/docs/Developer/PythonFileTemplate.md](docs/web/docs/Developer/PythonFileTemplate.md)
- [docs/web/docs/Developer/Tests.md](docs/web/docs/Developer/Tests.md)
- [docs/web/docs/Developer/Unit_Tests.md](docs/web/docs/Developer/Unit_Tests.md)
- [docs/web/docs/Developer/Workflow.md](docs/web/docs/Developer/Workflow.md)
- [docs/web/docs/Developer/index.md](docs/web/docs/Developer/index.md)
- [docs/web/docs/Downloads.md](docs/web/docs/Downloads.md)
- [docs/web/docs/Editing_Articles.md](docs/web/docs/Editing_Articles.md)
- [docs/web/docs/FAQ.md](docs/web/docs/FAQ.md)
- [docs/web/docs/Installing/Linux_Build.md](docs/web/docs/Installing/Linux_Build.md)
- [docs/web/docs/Installing/Linux_Build_Libraries.md](docs/web/docs/Installing/Linux_Build_Libraries.md)
- [docs/web/docs/Installing/MacOS_Build.md](docs/web/docs/Installing/MacOS_Build.md)
- [docs/web/docs/Installing/Windows_Build.md](docs/web/docs/Installing/Windows_Build.md)
- [docs/web/docs/Installing/Windows_Libraries.md](docs/web/docs/Installing/Windows_Libraries.md)
- [docs/web/docs/Installing/index.md](docs/web/docs/Installing/index.md)
- [docs/web/docs/Libraries_Licenses.md](docs/web/docs/Libraries_Licenses.md)
- [docs/web/docs/Libsumo.md](docs/web/docs/Libsumo.md)
- [docs/web/docs/Libtraci.md](docs/web/docs/Libtraci.md)
- [docs/web/docs/Models/MMPEVEM.md](docs/web/docs/Models/MMPEVEM.md)
- [docs/web/docs/Netedit/editModesCommon.md](docs/web/docs/Netedit/editModesCommon.md)
- [docs/web/docs/Netedit/elementsAdditional.md](docs/web/docs/Netedit/elementsAdditional.md)
- [docs/web/docs/Netedit/index.md](docs/web/docs/Netedit/index.md)
- [docs/web/docs/Netedit/neteditUsageExamples.md](docs/web/docs/Netedit/neteditUsageExamples.md)
- [docs/web/docs/Networks/Elevation.md](docs/web/docs/Networks/Elevation.md)
- [docs/web/docs/Networks/Import/MATsim.md](docs/web/docs/Networks/Import/MATsim.md)
- [docs/web/docs/Networks/Import/OpenDRIVE.md](docs/web/docs/Networks/Import/OpenDRIVE.md)
- [docs/web/docs/Networks/Import/OpenStreetMap.md](docs/web/docs/Networks/Import/OpenStreetMap.md)
- [docs/web/docs/Networks/Import/OpenStreetMapDownload.md](docs/web/docs/Networks/Import/OpenStreetMapDownload.md)
- [docs/web/docs/Networks/Import/VISUM.md](docs/web/docs/Networks/Import/VISUM.md)
- [docs/web/docs/Networks/PlainXML.md](docs/web/docs/Networks/PlainXML.md)
- [docs/web/docs/Networks/SUMO_Road_Networks.md](docs/web/docs/Networks/SUMO_Road_Networks.md)
- [docs/web/docs/Other/File_Extensions.md](docs/web/docs/Other/File_Extensions.md)
- [docs/web/docs/Other/Glossary.md](docs/web/docs/Other/Glossary.md)
- [docs/web/docs/Other/Links.md](docs/web/docs/Other/Links.md)
- [docs/web/docs/Other/Projects.md](docs/web/docs/Other/Projects.md)
- [docs/web/docs/Publications.md](docs/web/docs/Publications.md)
- [docs/web/docs/SUMO_at_a_Glance.md](docs/web/docs/SUMO_at_a_Glance.md)
- [docs/web/docs/SUMO_edge_type_file.md](docs/web/docs/SUMO_edge_type_file.md)
- [docs/web/docs/Screenshots/index.md](docs/web/docs/Screenshots/index.md)
- [docs/web/docs/Simulation/Basic_Definition.md](docs/web/docs/Simulation/Basic_Definition.md)
- [docs/web/docs/Simulation/Bicycles.md](docs/web/docs/Simulation/Bicycles.md)
- [docs/web/docs/Simulation/Bluetooth.md](docs/web/docs/Simulation/Bluetooth.md)
- [docs/web/docs/Simulation/Calibrator.md](docs/web/docs/Simulation/Calibrator.md)
- [docs/web/docs/Simulation/Emergency.md](docs/web/docs/Simulation/Emergency.md)
- [docs/web/docs/Simulation/GLOSA.md](docs/web/docs/Simulation/GLOSA.md)
- [docs/web/docs/Simulation/Intersections.md](docs/web/docs/Simulation/Intersections.md)
- [docs/web/docs/Simulation/Meso.md](docs/web/docs/Simulation/Meso.md)
- [docs/web/docs/Simulation/Motorways.md](docs/web/docs/Simulation/Motorways.md)
- [docs/web/docs/Simulation/OppositeDirectionDriving.md](docs/web/docs/Simulation/OppositeDirectionDriving.md)
- [docs/web/docs/Simulation/Output/StopOutput.md](docs/web/docs/Simulation/Output/StopOutput.md)
- [docs/web/docs/Simulation/Output/Summary.md](docs/web/docs/Simulation/Output/Summary.md)
- [docs/web/docs/Simulation/Output/VTKOutput.md](docs/web/docs/Simulation/Output/VTKOutput.md)
- [docs/web/docs/Simulation/Output/index.md](docs/web/docs/Simulation/Output/index.md)
- [docs/web/docs/Simulation/ParkingArea.md](docs/web/docs/Simulation/ParkingArea.md)
- [docs/web/docs/Simulation/Pedestrians.md](docs/web/docs/Simulation/Pedestrians.md)
- [docs/web/docs/Simulation/Public_Transport.md](docs/web/docs/Simulation/Public_Transport.md)
- [docs/web/docs/Simulation/Rail_signals.md](docs/web/docs/Simulation/Rail_signals.md)
- [docs/web/docs/Simulation/Railways.md](docs/web/docs/Simulation/Railways.md)
- [docs/web/docs/Simulation/Randomness.md](docs/web/docs/Simulation/Randomness.md)
- [docs/web/docs/Simulation/Rerouter.md](docs/web/docs/Simulation/Rerouter.md)
- [docs/web/docs/Simulation/Routing.md](docs/web/docs/Simulation/Routing.md)
- [docs/web/docs/Simulation/Traffic_Lights.md](docs/web/docs/Simulation/Traffic_Lights.md)
- [docs/web/docs/Simulation/VehicleInsertion.md](docs/web/docs/Simulation/VehicleInsertion.md)
- [docs/web/docs/Simulation/VehiclePermissions.md](docs/web/docs/Simulation/VehiclePermissions.md)
- [docs/web/docs/Simulation/VehicleSpeed.md](docs/web/docs/Simulation/VehicleSpeed.md)
- [docs/web/docs/Simulation/Why_Vehicles_are_teleporting.md](docs/web/docs/Simulation/Why_Vehicles_are_teleporting.md)
- [docs/web/docs/Theory/Traffic_Simulations.md](docs/web/docs/Theory/Traffic_Simulations.md)
- [docs/web/docs/Tools/Assign.md](docs/web/docs/Tools/Assign.md)
- [docs/web/docs/Tools/Detector.md](docs/web/docs/Tools/Detector.md)
- [docs/web/docs/Tools/District.md](docs/web/docs/Tools/District.md)
- [docs/web/docs/Tools/Import/OSM.md](docs/web/docs/Tools/Import/OSM.md)
- [docs/web/docs/Tools/Misc.md](docs/web/docs/Tools/Misc.md)
- [docs/web/docs/Tools/Routes.md](docs/web/docs/Tools/Routes.md)
- [docs/web/docs/Tools/Sumolib.md](docs/web/docs/Tools/Sumolib.md)
- [docs/web/docs/Tools/Turns.md](docs/web/docs/Tools/Turns.md)
- [docs/web/docs/Tools/index.md](docs/web/docs/Tools/index.md)
- [docs/web/docs/TraCI/Change_Inductionloop_State.md](docs/web/docs/TraCI/Change_Inductionloop_State.md)
- [docs/web/docs/TraCI/Change_Lane_Area_Detector_State.md](docs/web/docs/TraCI/Change_Lane_Area_Detector_State.md)
- [docs/web/docs/TraCI/Change_Lane_State.md](docs/web/docs/TraCI/Change_Lane_State.md)
- [docs/web/docs/TraCI/Change_VehicleType_State.md](docs/web/docs/TraCI/Change_VehicleType_State.md)
- [docs/web/docs/TraCI/Change_Vehicle_State.md](docs/web/docs/TraCI/Change_Vehicle_State.md)
- [docs/web/docs/TraCI/Edge_Value_Retrieval.md](docs/web/docs/TraCI/Edge_Value_Retrieval.md)
- [docs/web/docs/TraCI/Interfacing_TraCI_from_Python.md](docs/web/docs/TraCI/Interfacing_TraCI_from_Python.md)
- [docs/web/docs/TraCI/Lane_Value_Retrieval.md](docs/web/docs/TraCI/Lane_Value_Retrieval.md)
- [docs/web/docs/TraCI/Object_Context_Subscription.md](docs/web/docs/TraCI/Object_Context_Subscription.md)
- [docs/web/docs/TraCI/Simulation_Value_Retrieval.md](docs/web/docs/TraCI/Simulation_Value_Retrieval.md)
- [docs/web/docs/TraCI/VehicleType_Value_Retrieval.md](docs/web/docs/TraCI/VehicleType_Value_Retrieval.md)
- [docs/web/docs/TraCI/Vehicle_Value_Retrieval.md](docs/web/docs/TraCI/Vehicle_Value_Retrieval.md)
- [docs/web/docs/Tutorials/2022.md](docs/web/docs/Tutorials/2022.md)
- [docs/web/docs/Tutorials/2023.md](docs/web/docs/Tutorials/2023.md)
- [docs/web/docs/Tutorials/Calibration/Berlin.md](docs/web/docs/Tutorials/Calibration/Berlin.md)
- [docs/web/docs/Tutorials/CityMobil.md](docs/web/docs/Tutorials/CityMobil.md)
- [docs/web/docs/Tutorials/Containerized_SUMO.md](docs/web/docs/Tutorials/Containerized_SUMO.md)
- [docs/web/docs/Tutorials/Containerized_SUMO_GUI.md](docs/web/docs/Tutorials/Containerized_SUMO_GUI.md)
- [docs/web/docs/Tutorials/Driving_in_Circles.md](docs/web/docs/Tutorials/Driving_in_Circles.md)
- [docs/web/docs/Tutorials/FundamentalDiagram.md](docs/web/docs/Tutorials/FundamentalDiagram.md)
- [docs/web/docs/Tutorials/HighwayDetector.md](docs/web/docs/Tutorials/HighwayDetector.md)
- [docs/web/docs/Tutorials/ScenarioGuide.md](docs/web/docs/Tutorials/ScenarioGuide.md)
- [docs/web/docs/Tutorials/TraCI4Traffic_Lights.md](docs/web/docs/Tutorials/TraCI4Traffic_Lights.md)
- [docs/web/docs/Tutorials/TraCIPedCrossing.md](docs/web/docs/Tutorials/TraCIPedCrossing.md)
- [docs/web/docs/Tutorials/index.md](docs/web/docs/Tutorials/index.md)
- [docs/web/docs/Versioning.md](docs/web/docs/Versioning.md)
- [docs/web/docs/images/CMakeConfiguration1.png](docs/web/docs/images/CMakeConfiguration1.png)
- [docs/web/docs/images/plot-running.png](docs/web/docs/images/plot-running.png)
- [docs/web/docs/sumo-gui.md](docs/web/docs/sumo-gui.md)
- [src/netedit/elements/GNEGeneralHandler.cpp](src/netedit/elements/GNEGeneralHandler.cpp)
- [src/netedit/elements/GNEGeneralHandler.h](src/netedit/elements/GNEGeneralHandler.h)
- [src/netedit/elements/additional/GNEAdditionalHandler.cpp](src/netedit/elements/additional/GNEAdditionalHandler.cpp)
- [src/netedit/elements/additional/GNEAdditionalHandler.h](src/netedit/elements/additional/GNEAdditionalHandler.h)
- [src/netedit/elements/data/GNEDataHandler.cpp](src/netedit/elements/data/GNEDataHandler.cpp)
- [src/netedit/elements/data/GNEDataHandler.h](src/netedit/elements/data/GNEDataHandler.h)
- [src/netedit/elements/data/GNEMeanData.cpp](src/netedit/elements/data/GNEMeanData.cpp)
- [src/netedit/elements/data/GNEMeanData.h](src/netedit/elements/data/GNEMeanData.h)
- [src/netedit/elements/data/GNEMeanDataHandler.cpp](src/netedit/elements/data/GNEMeanDataHandler.cpp)
- [src/netedit/elements/data/GNEMeanDataHandler.h](src/netedit/elements/data/GNEMeanDataHandler.h)
- [src/netedit/elements/demand/GNERouteHandler.cpp](src/netedit/elements/demand/GNERouteHandler.cpp)
- [src/netedit/elements/demand/GNERouteHandler.h](src/netedit/elements/demand/GNERouteHandler.h)
- [src/utils/handlers/AdditionalHandler.cpp](src/utils/handlers/AdditionalHandler.cpp)
- [src/utils/handlers/AdditionalHandler.h](src/utils/handlers/AdditionalHandler.h)
- [src/utils/handlers/CommonHandler.cpp](src/utils/handlers/CommonHandler.cpp)
- [src/utils/handlers/CommonHandler.h](src/utils/handlers/CommonHandler.h)
- [src/utils/handlers/DataHandler.cpp](src/utils/handlers/DataHandler.cpp)
- [src/utils/handlers/DataHandler.h](src/utils/handlers/DataHandler.h)
- [src/utils/handlers/GeneralHandler.h](src/utils/handlers/GeneralHandler.h)
- [src/utils/handlers/MeanDataHandler.cpp](src/utils/handlers/MeanDataHandler.cpp)
- [src/utils/handlers/MeanDataHandler.h](src/utils/handlers/MeanDataHandler.h)
- [src/utils/handlers/RouteHandler.cpp](src/utils/handlers/RouteHandler.cpp)
- [src/utils/handlers/RouteHandler.h](src/utils/handlers/RouteHandler.h)
- [tools/req_dev.txt](tools/req_dev.txt)
- [tools/requirements.txt](tools/requirements.txt)

</details>



This page provides an overview of how traffic demand is defined, created, and processed within SUMO. It covers the basic concepts of traffic demand elements (vehicles, routes, trips, etc.), how they are represented internally, and how they are processed during simulation. For more detailed information about specific route definition and management, see [Route Definition and Management](4.1), and for tools to generate traffic demand, see [Demand Generation Tools](4.2).

## Basic Concepts

In SUMO, traffic demand consists of vehicles moving through the road network. A vehicle in SUMO consists of three main components:

1. A **vehicle type** that describes physical properties (length, acceleration, deceleration, etc.)
2. A **route** that defines the path the vehicle takes through the network
3. The **vehicle** itself with departure time and other parameters

All three components can be defined separately. Vehicle types and routes can be shared among multiple vehicles to create efficient and manageable demand definitions.

```mermaid
graph TD
    subgraph "Traffic Demand Components"
        VT["Vehicle Type<br>(physical properties)"]
        R["Route<br>(sequence of edges)"]
        V["Vehicle<br>(departure parameters)"]
        
        V -->|"references"| VT
        V -->|"follows"| R
    end

    subgraph "Alternative Definitions"
        T["Trip<br>(origin/destination)"]
        F["Flow<br>(repeated vehicles)"]
        
        T -->|"router<br>computes path"| R
        F -->|"creates"| V
    end
```

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:18-29](), [src/netedit/elements/demand/GNERouteHandler.cpp:310-542]()

## Demand Definition Formats

Traffic demand in SUMO can be defined in multiple ways:

### Explicit Routes

The most basic way to define routes is by explicitly listing the edges that a vehicle will travel:

```xml
<routes>
    <vType id="type1" accel="2.6" decel="4.5" sigma="0.5" length="5" maxSpeed="70"/>
    
    <route id="route0" edges="edge1 edge2 edge3 edge4"/>
    
    <vehicle id="veh0" type="type1" route="route0" depart="0"/>
</routes>
```

Alternatively, a route can be embedded directly within a vehicle definition:

```xml
<routes>
    <vType id="type1" accel="2.6" decel="4.5" sigma="0.5" length="5" maxSpeed="70"/>
    
    <vehicle id="veh0" type="type1" depart="0">
        <route edges="edge1 edge2 edge3 edge4"/>
    </vehicle>
</routes>
```

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:30-69]()

### Trips and Flows

Instead of defining complete routes, trips specify just origin and destination, allowing SUMO to compute the route:

```xml
<trip id="t1" depart="0" from="edge1" to="edge4"/>
```

Flows define repeated vehicle insertions with the same characteristics:

```xml
<flow id="f1" begin="0" end="3600" period="10" from="edge1" to="edge4"/>
```

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:104-137](), [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:198-220]()

### Traffic Assignment Zones (TAZ)

For origin-destination based demand modeling, vehicles can depart from and arrive at traffic assignment zones:

```xml
<trip id="t1" depart="0" fromTaz="taz1" toTaz="taz2"/>
```

```xml
<additional>
  <taz id="taz1" edges="edge1 edge2 edge3"/>
  <taz id="taz2" edges="edge4 edge5 edge6"/>
</additional>
```

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:222-245]()

## Vehicle Parameters

Vehicles can be configured with a variety of parameters that control how they enter and leave the network:

| Parameter Category | Description | Examples |
|-------------------|-------------|----------|
| Departure Parameters | Control vehicle insertion | depart, departLane, departPos, departSpeed |
| Arrival Parameters | Control vehicle removal | arrivalLane, arrivalPos, arrivalSpeed |
| Routing Parameters | Affect route calculation | via, reroute |
| Visualization | Change vehicle appearance | color |

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:70-102](), [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:267-410]()

## Internal Route Processing

When SUMO processes route definitions, it follows several steps to create the actual vehicle movements:

```mermaid
sequenceDiagram
    participant XML as "XML Route Files"
    participant Handler as "RouteHandler"
    participant Objects as "Demand Objects"
    participant Simulation as "Simulation"

    XML->>Handler: Parse XML elements
    Handler->>Objects: Build vTypes
    Handler->>Objects: Build routes
    Handler->>Objects: Build vehicles/flows/trips
    Objects->>Simulation: Scheduled for insertion
    Simulation->>Simulation: Execute vehicle movement
```

Sources: [src/utils/handlers/RouteHandler.cpp:50-249](), [src/netedit/elements/demand/GNERouteHandler.cpp:66-97]()

### Route Handling Architecture

The route handling system in SUMO consists of several key components that work together to process route definitions:

```mermaid
classDiagram
    class RouteHandler {
        +parseSumoBaseObject()
        +beginParseAttributes()
        +endParseAttributes()
    }
    
    class GNERouteHandler {
        +buildVType()
        +buildRoute()
        +buildVehicleOverRoute()
        +buildTrip()
        +buildFlow()
    }
    
    class SUMOVehicleParameter {
        +id
        +depart
        +routeid
        +departLane
        +departPos
        +departSpeed
    }
    
    class MSRouteHandler {
        +buildVehicle()
        +buildRoute()
    }
    
    RouteHandler <|-- GNERouteHandler
    RouteHandler <|-- MSRouteHandler
    GNERouteHandler --> SUMOVehicleParameter : creates
    MSRouteHandler --> SUMOVehicleParameter : creates
```

Sources: [src/utils/handlers/RouteHandler.h:29-50](), [src/netedit/elements/demand/GNERouteHandler.h:45-100]()

## Route Validation and Requirements

Routes in SUMO must meet certain requirements to be valid:

1. Routes must be connected - each edge must be a successor of the previous edge
2. Vehicles must be allowed to drive on all edges of the route
3. Routes must contain at least one edge
4. Route files should be sorted by departure time for efficient processing

Tools like `routecheck.py` can be used to verify route validity:

```
python tools/route/routecheck.py <net-file> <route-file>
```

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:160-187](), [docs/web/docs/Tools/Routes.md:7-35]()

## Incomplete Routes and Routing

SUMO can work with incomplete route definitions, where only origin and destination are specified:

1. **Trips**: Define start and end edges, with optional via-edges
2. **Flows with from/to**: Similar to trips but for repeated vehicles
3. **TAZ-based routing**: Select edges based on origin and destination zones

When using incomplete routes, SUMO performs routing based on:
- Current network travel times (when loaded directly into SUMO)
- Empty network travel times (when loaded into DUAROUTER)

```mermaid
graph TD
    subgraph "Route Generation Process"
        Trip["Trip Definition<br>from/to edges"]
        Route["Complete Route<br>edge list"]
        Simulation["Vehicle Movement<br>in Simulation"]
        
        Trip -->|"Routing Algorithm<br>(Dijkstra/A*)"| Route
        Route -->|"Vehicle follows"| Simulation
    end
    
    subgraph "Routing Inputs"
        Net["Network"]
        TT["Travel Times"]
        Restrictions["Vehicle Restrictions"]
        
        Net --> Trip
        TT -->|"Edge Weights"| Trip
        Restrictions -->|"Allowed Edges"| Trip
    end
```

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:198-220](), [docs/web/docs/Simulation/Routing.md]()

## Route Handling Implementation

The route handling system in SUMO is implemented through several key classes:

1. **RouteHandler**: Base class that parses XML route definitions
2. **GNERouteHandler**: Extends RouteHandler for use in NETEDIT, allowing visual creation and editing of demand elements
3. **SUMOVehicleParameter**: Stores parameters for vehicle definitions
4. **GNEVehicle**: Represents a vehicle in NETEDIT, including route information

The route parsing process works as follows:

1. XML route definitions are read by the parser
2. `RouteHandler::beginParseAttributes()` processes each XML element
3. Route elements are converted into SUMO base objects
4. `parseSumoBaseObject()` builds corresponding demand objects
5. Objects are either added to the simulation directly or stored for later use

Sources: [src/utils/handlers/RouteHandler.cpp:50-100](), [src/utils/handlers/RouteHandler.cpp:250-518](), [src/netedit/elements/demand/GNERouteHandler.cpp:66-249]()

## Interactive Demand Modeling

Traffic demand can be created and edited interactively using NETEDIT. The process involves:

1. Switching to demand editing mode
2. Creating vehicle types
3. Creating routes by selecting sequences of edges
4. Creating vehicles, trips, or flows that use these routes

The GNERouteHandler class handles these operations internally, translating user actions into the same demand objects that would be created from XML definitions.

Sources: [docs/web/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.md:12-14](), [src/netedit/elements/demand/GNERouteHandler.cpp:310-590]()

## Common Route Handling Tasks

### Transforming Vehicle Definitions

The route handling system supports transforming between different vehicle definition types:

- Converting a vehicle with an embedded route to one that references an external route
- Converting a trip to a vehicle with a complete route
- Converting a vehicle to a flow (repeated vehicle)

These transformations are handled by methods in GNERouteHandler like `transformToVehicle()`, `transformToTrip()`, and `transformToFlow()`.

Sources: [src/netedit/elements/demand/GNERouteHandler.h:183-208]()

### Route Distributions

For modeling stochastic route choice, route distributions can be defined:

```xml
<routeDistribution id="routeDist1">
    <route id="route0" edges="e1 e2 e3" probability="0.4"/>
    <route id="route1" edges="e1 e4 e3" probability="0.6"/>
</routeDistribution>
```

Vehicles can then reference these distributions instead of specific routes.

Sources: [src/netedit/elements/demand/GNERouteHandler.cpp:284-307]()

## Summary

The demand modeling and route handling system in SUMO provides flexible ways to define traffic demand, from explicit route definitions to origin-destination pairs. The system handles various types of demand elements (vehicles, flows, trips) and processes them through a chain of handlers that translate XML definitions into simulation objects.

Understanding these components allows users to effectively create, validate, and manipulate traffic demand for their simulation scenarios, whether through XML file editing or interactive tools like NETEDIT.

---

