<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-sumo/sumo · page 2 Core Simulation Components · fetched 2026-11-13 -->

# Core Simulation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/xsd/edges_file.xsd](data/xsd/edges_file.xsd)
- [data/xsd/fcd_file.xsd](data/xsd/fcd_file.xsd)
- [src/guinetload/GUIEdgeControlBuilder.cpp](src/guinetload/GUIEdgeControlBuilder.cpp)
- [src/guinetload/GUIEdgeControlBuilder.h](src/guinetload/GUIEdgeControlBuilder.h)
- [src/guisim/GUIBaseVehicle.cpp](src/guisim/GUIBaseVehicle.cpp)
- [src/guisim/GUIBaseVehicle.h](src/guisim/GUIBaseVehicle.h)
- [src/guisim/GUIContainer.cpp](src/guisim/GUIContainer.cpp)
- [src/guisim/GUIEdge.cpp](src/guisim/GUIEdge.cpp)
- [src/guisim/GUILane.cpp](src/guisim/GUILane.cpp)
- [src/guisim/GUILane.h](src/guisim/GUILane.h)
- [src/guisim/GUIPerson.cpp](src/guisim/GUIPerson.cpp)
- [src/guisim/GUIPerson.h](src/guisim/GUIPerson.h)
- [src/guisim/GUIVehicle.cpp](src/guisim/GUIVehicle.cpp)
- [src/guisim/GUIVehicle.h](src/guisim/GUIVehicle.h)
- [src/mesogui/GUIMEVehicle.cpp](src/mesogui/GUIMEVehicle.cpp)
- [src/mesogui/GUIMEVehicle.h](src/mesogui/GUIMEVehicle.h)
- [src/mesosim/MELoop.cpp](src/mesosim/MELoop.cpp)
- [src/mesosim/MELoop.h](src/mesosim/MELoop.h)
- [src/mesosim/MESegment.cpp](src/mesosim/MESegment.cpp)
- [src/mesosim/MESegment.h](src/mesosim/MESegment.h)
- [src/mesosim/MEVehicle.h](src/mesosim/MEVehicle.h)
- [src/microsim/MSBaseVehicle.cpp](src/microsim/MSBaseVehicle.cpp)
- [src/microsim/MSBaseVehicle.h](src/microsim/MSBaseVehicle.h)
- [src/microsim/MSEdge.cpp](src/microsim/MSEdge.cpp)
- [src/microsim/MSEdge.h](src/microsim/MSEdge.h)
- [src/microsim/MSEdgeControl.cpp](src/microsim/MSEdgeControl.cpp)
- [src/microsim/MSEdgeControl.h](src/microsim/MSEdgeControl.h)
- [src/microsim/MSFrame.cpp](src/microsim/MSFrame.cpp)
- [src/microsim/MSGlobals.cpp](src/microsim/MSGlobals.cpp)
- [src/microsim/MSGlobals.h](src/microsim/MSGlobals.h)
- [src/microsim/MSLane.cpp](src/microsim/MSLane.cpp)
- [src/microsim/MSLane.h](src/microsim/MSLane.h)
- [src/microsim/MSLaneChanger.cpp](src/microsim/MSLaneChanger.cpp)
- [src/microsim/MSLaneChanger.h](src/microsim/MSLaneChanger.h)
- [src/microsim/MSLaneChangerSublane.cpp](src/microsim/MSLaneChangerSublane.cpp)
- [src/microsim/MSLaneChangerSublane.h](src/microsim/MSLaneChangerSublane.h)
- [src/microsim/MSLeaderInfo.cpp](src/microsim/MSLeaderInfo.cpp)
- [src/microsim/MSLeaderInfo.h](src/microsim/MSLeaderInfo.h)
- [src/microsim/MSLink.cpp](src/microsim/MSLink.cpp)
- [src/microsim/MSLink.h](src/microsim/MSLink.h)
- [src/microsim/MSTrainHelper.cpp](src/microsim/MSTrainHelper.cpp)
- [src/microsim/MSTrainHelper.h](src/microsim/MSTrainHelper.h)
- [src/microsim/MSVehicle.cpp](src/microsim/MSVehicle.cpp)
- [src/microsim/MSVehicle.h](src/microsim/MSVehicle.h)
- [src/microsim/devices/MSDevice_Taxi.cpp](src/microsim/devices/MSDevice_Taxi.cpp)
- [src/microsim/devices/MSDevice_Taxi.h](src/microsim/devices/MSDevice_Taxi.h)
- [src/microsim/devices/MSDispatch.cpp](src/microsim/devices/MSDispatch.cpp)
- [src/microsim/devices/MSDispatch.h](src/microsim/devices/MSDispatch.h)
- [src/microsim/devices/MSDispatch_Greedy.cpp](src/microsim/devices/MSDispatch_Greedy.cpp)
- [src/microsim/devices/MSDispatch_GreedyShared.cpp](src/microsim/devices/MSDispatch_GreedyShared.cpp)
- [src/microsim/devices/MSDispatch_RouteExtension.cpp](src/microsim/devices/MSDispatch_RouteExtension.cpp)
- [src/microsim/devices/MSDispatch_TraCI.cpp](src/microsim/devices/MSDispatch_TraCI.cpp)
- [src/microsim/devices/MSDispatch_TraCI.h](src/microsim/devices/MSDispatch_TraCI.h)
- [src/microsim/devices/MSIdling.cpp](src/microsim/devices/MSIdling.cpp)
- [src/microsim/devices/MSIdling.h](src/microsim/devices/MSIdling.h)
- [src/microsim/lcmodels/MSAbstractLaneChangeModel.cpp](src/microsim/lcmodels/MSAbstractLaneChangeModel.cpp)
- [src/microsim/lcmodels/MSAbstractLaneChangeModel.h](src/microsim/lcmodels/MSAbstractLaneChangeModel.h)
- [src/microsim/lcmodels/MSLCHelper.cpp](src/microsim/lcmodels/MSLCHelper.cpp)
- [src/microsim/lcmodels/MSLCHelper.h](src/microsim/lcmodels/MSLCHelper.h)
- [src/microsim/lcmodels/MSLCM_LC2013.cpp](src/microsim/lcmodels/MSLCM_LC2013.cpp)
- [src/microsim/lcmodels/MSLCM_LC2013.h](src/microsim/lcmodels/MSLCM_LC2013.h)
- [src/microsim/lcmodels/MSLCM_SL2015.cpp](src/microsim/lcmodels/MSLCM_SL2015.cpp)
- [src/microsim/lcmodels/MSLCM_SL2015.h](src/microsim/lcmodels/MSLCM_SL2015.h)
- [src/microsim/transportables/MSPModel.cpp](src/microsim/transportables/MSPModel.cpp)
- [src/microsim/transportables/MSPModel.h](src/microsim/transportables/MSPModel.h)
- [src/microsim/transportables/MSPModel_Interacting.cpp](src/microsim/transportables/MSPModel_Interacting.cpp)
- [src/microsim/transportables/MSPModel_Interacting.h](src/microsim/transportables/MSPModel_Interacting.h)
- [src/microsim/transportables/MSPModel_JuPedSim.cpp](src/microsim/transportables/MSPModel_JuPedSim.cpp)
- [src/microsim/transportables/MSPModel_JuPedSim.h](src/microsim/transportables/MSPModel_JuPedSim.h)
- [src/microsim/transportables/MSPModel_NonInteracting.cpp](src/microsim/transportables/MSPModel_NonInteracting.cpp)
- [src/microsim/transportables/MSPModel_NonInteracting.h](src/microsim/transportables/MSPModel_NonInteracting.h)
- [src/microsim/transportables/MSPModel_Striping.cpp](src/microsim/transportables/MSPModel_Striping.cpp)
- [src/microsim/transportables/MSPModel_Striping.h](src/microsim/transportables/MSPModel_Striping.h)
- [src/microsim/transportables/MSPerson.cpp](src/microsim/transportables/MSPerson.cpp)
- [src/microsim/transportables/MSPerson.h](src/microsim/transportables/MSPerson.h)
- [src/microsim/transportables/MSStage.cpp](src/microsim/transportables/MSStage.cpp)
- [src/microsim/transportables/MSStage.h](src/microsim/transportables/MSStage.h)
- [src/microsim/transportables/MSStageDriving.cpp](src/microsim/transportables/MSStageDriving.cpp)
- [src/microsim/transportables/MSStageDriving.h](src/microsim/transportables/MSStageDriving.h)
- [src/microsim/transportables/MSStageMoving.cpp](src/microsim/transportables/MSStageMoving.cpp)
- [src/microsim/transportables/MSStageMoving.h](src/microsim/transportables/MSStageMoving.h)
- [src/microsim/transportables/MSStageTranship.cpp](src/microsim/transportables/MSStageTranship.cpp)
- [src/microsim/transportables/MSStageTrip.cpp](src/microsim/transportables/MSStageTrip.cpp)
- [src/microsim/transportables/MSStageTrip.h](src/microsim/transportables/MSStageTrip.h)
- [src/microsim/transportables/MSStageWaiting.cpp](src/microsim/transportables/MSStageWaiting.cpp)
- [src/microsim/transportables/MSStageWaiting.h](src/microsim/transportables/MSStageWaiting.h)
- [src/microsim/transportables/MSStageWalking.cpp](src/microsim/transportables/MSStageWalking.cpp)
- [src/microsim/transportables/MSStageWalking.h](src/microsim/transportables/MSStageWalking.h)
- [src/microsim/transportables/MSTransportable.cpp](src/microsim/transportables/MSTransportable.cpp)
- [src/microsim/transportables/MSTransportable.h](src/microsim/transportables/MSTransportable.h)
- [src/netedit/elements/additional/GNEAccess.cpp](src/netedit/elements/additional/GNEAccess.cpp)
- [src/netedit/elements/additional/GNEAdditional.cpp](src/netedit/elements/additional/GNEAdditional.cpp)
- [src/netedit/elements/additional/GNEAdditional.h](src/netedit/elements/additional/GNEAdditional.h)
- [src/netedit/elements/additional/GNEBusStop.cpp](src/netedit/elements/additional/GNEBusStop.cpp)
- [src/netedit/elements/additional/GNECalibrator.cpp](src/netedit/elements/additional/GNECalibrator.cpp)
- [src/netedit/elements/additional/GNECalibratorFlow.cpp](src/netedit/elements/additional/GNECalibratorFlow.cpp)
- [src/netedit/elements/additional/GNEChargingStation.cpp](src/netedit/elements/additional/GNEChargingStation.cpp)
- [src/netedit/elements/additional/GNEClosingLaneReroute.cpp](src/netedit/elements/additional/GNEClosingLaneReroute.cpp)
- [src/netedit/elements/additional/GNEClosingReroute.cpp](src/netedit/elements/additional/GNEClosingReroute.cpp)
- [src/netedit/elements/additional/GNEContainerStop.cpp](src/netedit/elements/additional/GNEContainerStop.cpp)
- [src/netedit/elements/additional/GNEDestProbReroute.cpp](src/netedit/elements/additional/GNEDestProbReroute.cpp)
- [src/netedit/elements/additional/GNEEntryExitDetector.cpp](src/netedit/elements/additional/GNEEntryExitDetector.cpp)
- [src/netedit/elements/additional/GNEInductionLoopDetector.cpp](src/netedit/elements/additional/GNEInductionLoopDetector.cpp)
- [src/netedit/elements/additional/GNEInstantInductionLoopDetector.cpp](src/netedit/elements/additional/GNEInstantInductionLoopDetector.cpp)
- [src/netedit/elements/additional/GNELaneAreaDetector.cpp](src/netedit/elements/additional/GNELaneAreaDetector.cpp)
- [src/netedit/elements/additional/GNEOverheadWire.cpp](src/netedit/elements/additional/GNEOverheadWire.cpp)
- [src/netedit/elements/additional/GNEPOI.cpp](src/netedit/elements/additional/GNEPOI.cpp)
- [src/netedit/elements/additional/GNEParkingArea.cpp](src/netedit/elements/additional/GNEParkingArea.cpp)
- [src/netedit/elements/additional/GNEParkingAreaReroute.cpp](src/netedit/elements/additional/GNEParkingAreaReroute.cpp)
- [src/netedit/elements/additional/GNEParkingSpace.cpp](src/netedit/elements/additional/GNEParkingSpace.cpp)
- [src/netedit/elements/additional/GNEPoly.cpp](src/netedit/elements/additional/GNEPoly.cpp)
- [src/netedit/elements/additional/GNERerouterInterval.cpp](src/netedit/elements/additional/GNERerouterInterval.cpp)
- [src/netedit/elements/additional/GNERouteProbReroute.cpp](src/netedit/elements/additional/GNERouteProbReroute.cpp)
- [src/netedit/elements/additional/GNERouteProbe.cpp](src/netedit/elements/additional/GNERouteProbe.cpp)
- [src/netedit/elements/additional/GNEStoppingPlace.cpp](src/netedit/elements/additional/GNEStoppingPlace.cpp)
- [src/netedit/elements/additional/GNEStoppingPlace.h](src/netedit/elements/additional/GNEStoppingPlace.h)
- [src/netedit/elements/additional/GNETAZ.cpp](src/netedit/elements/additional/GNETAZ.cpp)
- [src/netedit/elements/additional/GNEVaporizer.cpp](src/netedit/elements/additional/GNEVaporizer.cpp)
- [src/netedit/elements/additional/GNEVariableSpeedSignStep.cpp](src/netedit/elements/additional/GNEVariableSpeedSignStep.cpp)
- [src/netedit/elements/demand/GNEContainer.cpp](src/netedit/elements/demand/GNEContainer.cpp)
- [src/netedit/elements/demand/GNEContainer.h](src/netedit/elements/demand/GNEContainer.h)
- [src/netedit/elements/demand/GNEDemandElement.cpp](src/netedit/elements/demand/GNEDemandElement.cpp)
- [src/netedit/elements/demand/GNEDemandElement.h](src/netedit/elements/demand/GNEDemandElement.h)
- [src/netedit/elements/demand/GNEDemandElementPlan.cpp](src/netedit/elements/demand/GNEDemandElementPlan.cpp)
- [src/netedit/elements/demand/GNEDemandElementPlan.h](src/netedit/elements/demand/GNEDemandElementPlan.h)
- [src/netedit/elements/demand/GNEPerson.cpp](src/netedit/elements/demand/GNEPerson.cpp)
- [src/netedit/elements/demand/GNEPerson.h](src/netedit/elements/demand/GNEPerson.h)
- [src/netedit/elements/demand/GNEPersonTrip.cpp](src/netedit/elements/demand/GNEPersonTrip.cpp)
- [src/netedit/elements/demand/GNEPersonTrip.h](src/netedit/elements/demand/GNEPersonTrip.h)
- [src/netedit/elements/demand/GNERide.cpp](src/netedit/elements/demand/GNERide.cpp)
- [src/netedit/elements/demand/GNERide.h](src/netedit/elements/demand/GNERide.h)
- [src/netedit/elements/demand/GNERoute.cpp](src/netedit/elements/demand/GNERoute.cpp)
- [src/netedit/elements/demand/GNERoute.h](src/netedit/elements/demand/GNERoute.h)
- [src/netedit/elements/demand/GNEStop.cpp](src/netedit/elements/demand/GNEStop.cpp)
- [src/netedit/elements/demand/GNEStop.h](src/netedit/elements/demand/GNEStop.h)
- [src/netedit/elements/demand/GNETranship.cpp](src/netedit/elements/demand/GNETranship.cpp)
- [src/netedit/elements/demand/GNETranship.h](src/netedit/elements/demand/GNETranship.h)
- [src/netedit/elements/demand/GNETransport.cpp](src/netedit/elements/demand/GNETransport.cpp)
- [src/netedit/elements/demand/GNETransport.h](src/netedit/elements/demand/GNETransport.h)
- [src/netedit/elements/demand/GNEVehicle.cpp](src/netedit/elements/demand/GNEVehicle.cpp)
- [src/netedit/elements/demand/GNEVehicle.h](src/netedit/elements/demand/GNEVehicle.h)
- [src/netedit/elements/demand/GNEWalk.cpp](src/netedit/elements/demand/GNEWalk.cpp)
- [src/netedit/elements/demand/GNEWalk.h](src/netedit/elements/demand/GNEWalk.h)
- [src/netedit/elements/network/GNEConnection.cpp](src/netedit/elements/network/GNEConnection.cpp)
- [src/netedit/elements/network/GNEConnection.h](src/netedit/elements/network/GNEConnection.h)
- [src/netedit/elements/network/GNECrossing.cpp](src/netedit/elements/network/GNECrossing.cpp)
- [src/netedit/elements/network/GNECrossing.h](src/netedit/elements/network/GNECrossing.h)
- [src/netedit/elements/network/GNEEdge.cpp](src/netedit/elements/network/GNEEdge.cpp)
- [src/netedit/elements/network/GNEEdge.h](src/netedit/elements/network/GNEEdge.h)
- [src/netedit/elements/network/GNEEdgeType.cpp](src/netedit/elements/network/GNEEdgeType.cpp)
- [src/netedit/elements/network/GNEInternalLane.cpp](src/netedit/elements/network/GNEInternalLane.cpp)
- [src/netedit/elements/network/GNEJunction.cpp](src/netedit/elements/network/GNEJunction.cpp)
- [src/netedit/elements/network/GNEJunction.h](src/netedit/elements/network/GNEJunction.h)
- [src/netedit/elements/network/GNELane.cpp](src/netedit/elements/network/GNELane.cpp)
- [src/netedit/elements/network/GNELane.h](src/netedit/elements/network/GNELane.h)
- [src/netedit/elements/network/GNELaneType.cpp](src/netedit/elements/network/GNELaneType.cpp)
- [src/netedit/elements/network/GNENetworkElement.cpp](src/netedit/elements/network/GNENetworkElement.cpp)
- [src/netedit/elements/network/GNENetworkElement.h](src/netedit/elements/network/GNENetworkElement.h)
- [src/netedit/elements/network/GNEWalkingArea.cpp](src/netedit/elements/network/GNEWalkingArea.cpp)
- [src/netedit/elements/network/GNEWalkingArea.h](src/netedit/elements/network/GNEWalkingArea.h)
- [src/netload/NLEdgeControlBuilder.cpp](src/netload/NLEdgeControlBuilder.cpp)
- [src/netload/NLEdgeControlBuilder.h](src/netload/NLEdgeControlBuilder.h)
- [src/utils/geom/Position.h](src/utils/geom/Position.h)
- [src/utils/geom/PositionVector.cpp](src/utils/geom/PositionVector.cpp)
- [src/utils/geom/PositionVector.h](src/utils/geom/PositionVector.h)
- [src/utils/gui/div/GUIBaseVehicleHelper.cpp](src/utils/gui/div/GUIBaseVehicleHelper.cpp)
- [src/utils/gui/div/GUIBaseVehicleHelper.h](src/utils/gui/div/GUIBaseVehicleHelper.h)
- [src/utils/vehicle/SUMOTrafficObject.h](src/utils/vehicle/SUMOTrafficObject.h)
- [src/utils/vehicle/SUMOVehicle.h](src/utils/vehicle/SUMOVehicle.h)
- [unittest/src/microsim/MSCFModelTest.cpp](unittest/src/microsim/MSCFModelTest.cpp)
- [unittest/src/microsim/MSCFModel_IDMTest.cpp](unittest/src/microsim/MSCFModel_IDMTest.cpp)
- [unittest/src/utils/geom/PositionVectorTest.cpp](unittest/src/utils/geom/PositionVectorTest.cpp)

</details>



This page documents the essential components that form the foundation of SUMO's microscopic traffic simulation, including the vehicle movement model, network elements, and the interactions between them. These components collectively enable the time-step-based simulation of individual vehicles, pedestrians, and other traffic participants in a road network.

## Vehicle Representation and Movement

The vehicle model is the central element of SUMO's traffic simulation, responsible for determining how vehicles move through the network.

### Vehicle Class Hierarchy

```mermaid
classDiagram
    SUMOVehicle <|-- MSBaseVehicle
    MSBaseVehicle <|-- MSVehicle
    MSBaseVehicle <|-- MEVehicle
    MSVehicle *-- "1" MSAbstractLaneChangeModel
    MSVehicle *-- "1" MSCFModel
    SUMOVehicle: +getID()
    SUMOVehicle: +getSpeed()
    SUMOVehicle: +getRoute()
    MSBaseVehicle: +getDeparture()
    MSBaseVehicle: +getEdge()
    MSBaseVehicle: +getMaxSpeed()
    MSVehicle: -double mySpeed
    MSVehicle: -MSLane* myLane
    MSVehicle: -double myPos
    MSVehicle: +planMove()
    MSVehicle: +executeMove()
    MSVehicle: +updateBestLanes()
```

Each vehicle in SUMO is represented by an instance of `MSVehicle` (or `MEVehicle` in mesoscopic simulation mode), which maintains the vehicle's complete state:

1. **Position Information**:
   - Lane position (`myPos`) - longitudinal position along the lane
   - Lateral position (`myPosLat`) - lateral offset within the lane
   - Speed (`mySpeed`) - current velocity

2. **Route and Navigation**:
   - Route (`myRoute`) - sequence of edges to traverse
   - Best lanes information - optimized lane choices for upcoming trajectory

3. **Physical Characteristics**:
   - Dimensions (length, width, height)
   - Vehicle type information (acceleration/deceleration capabilities)
   - Signal states (blinkers, braking lights)

Sources: [src/microsim/MSVehicle.cpp:138-172](), [src/microsim/MSBaseVehicle.cpp:98-135]()

### Car-Following Models

Car-following models determine how vehicles adjust their speed based on the vehicle ahead and other factors. The base class for all car-following models is `MSCFModel`, with numerous specific implementations:

```mermaid
classDiagram
    MSCFModel <|-- MSCFModel_Krauss
    MSCFModel <|-- MSCFModel_IDM
    MSCFModel <|-- MSCFModel_Wiedemann
    MSCFModel <|-- MSCFModel_CACC
    MSCFModel <|-- MSCFModel_Rail
    MSCFModel: +followSpeed()
    MSCFModel: +stopSpeed()
    MSCFModel: +freeSpeed()
    MSCFModel: +interactionGap()
    MSCFModel_Krauss: +Default model
    MSCFModel_IDM: +Intelligent Driver Model
    MSCFModel_Wiedemann: +Psycho-physical model
    MSCFModel_CACC: +Cooperative ACC
    MSCFModel_Rail: +Train-specific model
```

The key car-following calculations occur in these methods:
- `followSpeed()`: Calculates safe speed considering the leader vehicle
- `stopSpeed()`: Calculates speed for approaching a stop position
- `freeSpeed()`: Calculates speed when no obstacles are ahead
- `interactionGap()`: Determines the minimum safe following distance

These calculations consider:
- The leader's position, speed, and deceleration capability
- Vehicle type-specific parameters (max acceleration, deceleration)
- Driver imperfection (random variations)
- Environmental factors (speed limits, curvature)

Sources: [src/microsim/MSVehicle.cpp:400-673]()

### Lane-Changing Models

Lane-changing models control when and how vehicles change lanes. SUMO offers multiple models with varying levels of detail:

```mermaid
classDiagram
    MSAbstractLaneChangeModel <|-- MSLCM_DK2008
    MSAbstractLaneChangeModel <|-- MSLCM_LC2013
    MSAbstractLaneChangeModel <|-- MSLCM_SL2015
    MSAbstractLaneChangeModel: +wantsChange()
    MSAbstractLaneChangeModel: +inform()
    MSAbstractLaneChangeModel: +prepareStep()
    MSAbstractLaneChangeModel: +changed()
    MSLCM_DK2008: +Basic model
    MSLCM_LC2013: +Advanced model
    MSLCM_SL2015: +Sublane model for heterogeneous traffic
```

Lane changes occur through a process managed by `MSLaneChanger` and are motivated by several factors:
- **Strategic**: Changes needed to follow the vehicle's route
- **Cooperative**: Changes to help other vehicles
- **Tactical**: Changes to gain speed advantage
- **Regulatory**: Changes to comply with rules (e.g., keep right)
- **Sublane movements**: Lateral shifts within the same lane (in sublane model)

The lane-changing process has two phases:
1. **Decision phase**: The model determines if a lane change is desired
2. **Execution phase**: The actual lane change is performed (possibly over multiple time steps)

Sources: [src/microsim/lcmodels/MSLCM_LC2013.cpp](), [src/microsim/lcmodels/MSLCM_SL2015.cpp:37-45](), [src/microsim/MSLaneChanger.cpp]()

## Network Infrastructure

The road network in SUMO consists of a hierarchy of elements that define where and how vehicles can move.

### Network Structure Overview

```mermaid
graph TD
    subgraph "Network Elements"
        Edge["MSEdge<br/>(Road segment)"]
        Lane["MSLane<br/>(Single lane)"]
        Junction["MSJunction<br/>(Intersection)"]
        Link["MSLink<br/>(Connection between lanes)"]
        
        Edge -->|contains| Lane
        Lane -->|connected by| Link
        Junction -->|contains| Link
        Edge -->|connects| Junction
    end
```

### Edges and Lanes

```mermaid
classDiagram
    MSEdge "1" *-- "1..*" MSLane
    MSLane --> "0..*" MSVehicle: contains
    MSEdge --> "2" MSJunction: connects
    MSEdge: +getID()
    MSEdge: +getLanes()
    MSEdge: +getFromJunction()
    MSEdge: +getToJunction()
    MSEdge: +isNormal()
    
    MSLane: +getID()
    MSLane: +getLength()
    MSLane: +getMaxSpeed()
    MSLane: +getShape()
    MSLane: +getFirstFullVehicle()
    MSLane: +getLastFullVehicle()
    MSLane: +planMovements()
    MSLane: +executeMovements()
```

- **Edges** (`MSEdge`): Represent road segments with one or more lanes
  - Connect two junctions (from and to)
  - Have properties like speed limit and allowed vehicle classes
  - May have different types (normal, internal, pedestrian, etc.)

- **Lanes** (`MSLane`): Represent individual lanes within an edge
  - Have physical properties (length, width, shape)
  - Maintain a list of vehicles currently on the lane
  - Handle vehicle movement planning and execution
  - Manage interactions with move reminders (detectors, etc.)

Lanes are responsible for:
- Managing the list of vehicles currently on the lane
- Calculating safe movement of vehicles (via `planMovements()` and `executeMovements()`)
- Handling insertion and removal of vehicles
- Tracking occupancy and other statistics

Sources: [src/microsim/MSLane.cpp:247-342](), [src/microsim/MSEdge.cpp](), [src/netedit/elements/network/GNELane.cpp:197-296](), [src/netedit/elements/network/GNEEdge.cpp:135-188]()

### Junctions and Links

```mermaid
graph TD
    subgraph "Junction and Links"
        J["MSJunction"]
        IL["Internal Lanes"]
        FLane["From Lane"]
        TLane["To Lane"]
        L["MSLink"]
        TLS["Traffic Light State"]
        
        FLane --> L
        L --> TLane
        L --> IL
        L --> TLS
        J --- L
    end
```

- **Junctions** (`MSJunction`): Represent intersections where multiple edges meet
  - Define the geometric layout of the intersection
  - Contain internal lanes for complex intersection modeling
  - Manage traffic rules and right-of-way

- **Links** (`MSLink`): Represent connections between lanes at junctions
  - Define how vehicles traverse from one lane to another
  - Maintain traffic light states and right-of-way rules
  - Handle conflict areas and connection geometry

Links determine the rules for crossing a junction:
- **Traffic Light Control**: Links change state based on traffic light programs
- **Priority Rules**: Right-of-way based on priority attributes
- **Zipper Merging**: Alternating right-of-way for merging traffic

Sources: [src/microsim/MSLink.cpp:114-153](), [src/netedit/elements/network/GNEJunction.cpp:107-126]()

## Simulation Process

The simulation in SUMO is time-step based, where the state of all elements is updated at each discrete time step.

### Simulation Loop

```mermaid
sequenceDiagram
    participant Net as MSNet
    participant EdgeControl as MSEdgeControl
    participant Edge as MSEdge
    participant Lane as MSLane
    participant Vehicle as MSVehicle
    
    Net->>Net: simulationStep()
    Net->>EdgeControl: planMovements()
    EdgeControl->>Edge: planMovements()
    Edge->>Lane: planMovements()
    Lane->>Vehicle: planMove()
    Vehicle-->>Lane: return safe speed
    
    Net->>EdgeControl: executeMovements()
    EdgeControl->>Edge: executeMovements()
    Edge->>Lane: executeMovements()
    Lane->>Vehicle: executeMove()
    Vehicle-->>Lane: update position
    
    Net->>Net: insertNewVehicles()
    Net->>Net: processEvents()
    Net->>Net: collectOutput()
```

The simulation process consists of several phases for each time step:

1. **Movement Planning**:
   - Each vehicle calculates its desired speed based on car-following models
   - Lane changing decisions are made
   - Traffic light states are updated

2. **Movement Execution**:
   - Vehicles are moved to their new positions
   - Lane changes are executed
   - Interactions with detectors and other infrastructure are processed

3. **Vehicle Management**:
   - New vehicles are inserted into the network
   - Completed trips are removed from the simulation
   - Vehicle routes may be updated (e.g., via rerouting devices)

4. **Event Processing**:
   - Time-based events are triggered
   - Output data is collected
   - External control commands are processed

Sources: [src/microsim/MSEdge.cpp](), [src/microsim/MSLane.cpp:454-673]()

### Vehicle Movement Calculation

The movement of vehicles is calculated in two main steps:

1. **`planMove()`**: Determines the maximum safe speed
   - Considers the leader vehicle, speed limits, and junction approaches
   - Applies car-following model to calculate safe following speed
   - Updates lane-change desires and checks for upcoming stops

2. **`executeMove()`**: Updates the vehicle's position
   - Moves the vehicle along the lane
   - Handles lane changes and lane continuation
   - Processes interactions with move reminders
   - Manages vehicle stops and other state changes

This two-step approach ensures that all vehicles make decisions based on the same state, avoiding inconsistencies.

Sources: [src/microsim/MSVehicle.cpp:138-172](), [src/microsim/MSLane.cpp:674-840]()

### Collision Detection and Handling

SUMO can detect and handle collisions between vehicles. The behavior is configurable through the `collision.action` option:

```mermaid
graph TD
    subgraph "Collision Handling"
        CD["Collision Detected"]
        T["Teleport: Vehicle is moved beyond obstruction"]
        W["Warn: Log warning but continue"]
        R["Remove: Vehicle is removed from simulation"]
        N["None: Collision is ignored"]
        
        CD --> T
        CD --> W
        CD --> R
        CD --> N
    end
```

Collisions are detected during the execution of vehicle movements by checking:
- Spatial overlap between vehicles
- Violation of minimum gap requirements
- Illegal maneuvers at junctions

The `MSLane::myCollisionAction` parameter determines how collisions are handled, with options including teleporting, warning, removing vehicles, or ignoring collisions.

Sources: [src/microsim/MSLane.cpp:107-116]()

## Transportable Entities

SUMO simulates not only vehicles but also persons and containers (referred to as "transportables").

### Pedestrian Models

```mermaid
classDiagram
    MSPModel <|-- MSPModel_Striping
    MSPModel <|-- MSPModel_JuPedSim
    MSPModel <|-- MSPModel_NonInteracting
    MSPModel: +add(MSTransportable*, MSStageMoving*, SUMOTime)
    MSPModel: +remove(MSTransportableStateAdapter*)
    MSPModel: +getEdgeVehicleState()
    MSPModel_Striping: +Lane-based model
    MSPModel_JuPedSim: +Detailed simulation
    MSPModel_NonInteracting: +Simple teleporting
```

SUMO includes several pedestrian models with different levels of detail:

1. **Striping Model**: Default pedestrian model
   - Represents pedestrians as "stripes" on sidewalks
   - Models bi-directional pedestrian flow
   - Handles pedestrian crossings and interactions with traffic

2. **JuPedSim Model**: High-fidelity pedestrian simulation
   - Integration with the JuPedSim pedestrian simulation framework
   - More detailed modeling of pedestrian dynamics
   - Supports multiple behavioral models (collision-free speed, social force, etc.)

3. **Non-interacting Model**: Simplified model
   - Pedestrians teleport along their route
   - No interaction between pedestrians or with the environment

Sources: [src/microsim/transportables/MSPModel_JuPedSim.cpp:67-83](), [src/microsim/transportables/MSPModel_JuPedSim.h:74-82]()

### Person and Container Movement

```mermaid
classDiagram
    MSTransportable <|-- MSPerson
    MSTransportable <|-- MSContainer
    MSTransportable --> "1..*" MSStage
    MSStage <|-- MSStageWalking
    MSStage <|-- MSStageWaiting
    MSStage <|-- MSStageDriving
    MSTransportable: +getID()
    MSTransportable: +getPosition()
    MSTransportable: +getCurrentStage()
    MSStage: +getEdge()
    MSStage: +getPosition()
    MSStage: +proceed()
    MSPerson: +Person-specific behavior
    MSContainer: +Container-specific behavior
```

Persons and containers in SUMO move through a series of stages:

1. **Walking**: Movement along edges using a pedestrian model
2. **Waiting**: Stopping at a specific location for a defined duration
3. **Driving**: Riding in a vehicle (car, bus, etc.)

Each stage defines how the transportable entity moves until it reaches the next stage. The movement logic is specific to the stage type and the underlying pedestrian model.

Sources: [src/microsim/transportables/MSPerson.cpp](), [src/netedit/elements/demand/GNEPerson.cpp](), [src/netedit/elements/demand/GNEContainer.cpp]()

## Simulation Control and Events

The simulation is controlled by the central `MSNet` class, which manages time progression and event scheduling.

```mermaid
classDiagram
    MSNet --> MSEventControl
    MSNet --> MSVehicleControl
    MSNet --> MSEdgeControl
    MSNet --> MSJunctionControl
    MSNet --> MSInsertionControl
    MSNet: +getInstance()
    MSNet: +simulationStep()
    MSNet: +loadRoutes()
    MSEventControl: +addEvent(Command*, SUMOTime)
    MSEventControl: +execute(SUMOTime)
    MSVehicleControl: +buildVehicle()
    MSVehicleControl: +removeVehicle()
    MSInsertionControl: +add()
    MSInsertionControl: +determineCandidates()
```

Key components for simulation control include:

1. **MSNet**: Central class that manages the entire simulation
   - Advances simulation time
   - Coordinates movement planning and execution
   - Manages insertion of new vehicles

2. **MSEventControl**: Handles time-based events
   - Schedules events for specific time steps
   - Executes commands when their time is reached
   - Used for various time-dependent operations (vehicle insertion, traffic light changes, etc.)

3. **MSInsertionControl**: Manages vehicle insertion
   - Determines when and where vehicles enter the network
   - Handles different insertion methods (free-flow, max-flow, etc.)
   - Respects flow definitions and one-shot vehicle insertions

Sources: [src/microsim/MSFrame.cpp]()

## Integration with Other Components

The core simulation interacts with various other SUMO systems:

1. **TraCI Interface**: Allows external control of the simulation
2. **Device System**: Extends vehicle functionality with additional capabilities
3. **Output Collectors**: Gather data during simulation for analysis
4. **Routing Components**: Handle dynamic route calculation

These integration points allow the core simulation to be extended and customized for various applications while maintaining the central traffic dynamics model.

Sources: [src/microsim/MSVehicle.cpp:901-956]()

---

