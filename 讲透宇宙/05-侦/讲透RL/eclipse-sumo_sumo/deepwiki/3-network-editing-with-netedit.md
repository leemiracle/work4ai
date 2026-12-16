<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-sumo/sumo · page 3 Network Editing with netedit · fetched 2026-11-13 -->

# Network Editing with netedit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/GUIApplicationWindow.cpp](src/gui/GUIApplicationWindow.cpp)
- [src/gui/GUIApplicationWindow.h](src/gui/GUIApplicationWindow.h)
- [src/guisim_main.cpp](src/guisim_main.cpp)
- [src/netedit/GNEApplicationWindow.cpp](src/netedit/GNEApplicationWindow.cpp)
- [src/netedit/GNEApplicationWindow.h](src/netedit/GNEApplicationWindow.h)
- [src/netedit/GNEApplicationWindowHelper.cpp](src/netedit/GNEApplicationWindowHelper.cpp)
- [src/netedit/GNEApplicationWindowHelper.h](src/netedit/GNEApplicationWindowHelper.h)
- [src/netedit/GNELoadThread.cpp](src/netedit/GNELoadThread.cpp)
- [src/netedit/GNELoadThread.h](src/netedit/GNELoadThread.h)
- [src/netedit/GNENet.cpp](src/netedit/GNENet.cpp)
- [src/netedit/GNENet.h](src/netedit/GNENet.h)
- [src/netedit/GNENetHelper.cpp](src/netedit/GNENetHelper.cpp)
- [src/netedit/GNENetHelper.h](src/netedit/GNENetHelper.h)
- [src/netedit/GNEViewNet.cpp](src/netedit/GNEViewNet.cpp)
- [src/netedit/GNEViewNet.h](src/netedit/GNEViewNet.h)
- [src/netedit/GNEViewNetHelper.cpp](src/netedit/GNEViewNetHelper.cpp)
- [src/netedit/GNEViewNetHelper.h](src/netedit/GNEViewNetHelper.h)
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
- [src/utils/foxtools/MFXButtonTooltip.cpp](src/utils/foxtools/MFXButtonTooltip.cpp)
- [src/utils/foxtools/MFXButtonTooltip.h](src/utils/foxtools/MFXButtonTooltip.h)
- [src/utils/foxtools/MFXCheckableButton.cpp](src/utils/foxtools/MFXCheckableButton.cpp)
- [src/utils/foxtools/MFXCheckableButton.h](src/utils/foxtools/MFXCheckableButton.h)
- [src/utils/foxtools/MFXLCDLabel.cpp](src/utils/foxtools/MFXLCDLabel.cpp)
- [src/utils/foxtools/MFXLCDLabel.h](src/utils/foxtools/MFXLCDLabel.h)
- [src/utils/foxtools/MFXLabelTooltip.cpp](src/utils/foxtools/MFXLabelTooltip.cpp)
- [src/utils/foxtools/MFXLabelTooltip.h](src/utils/foxtools/MFXLabelTooltip.h)
- [src/utils/foxtools/MFXMenuButtonTooltip.cpp](src/utils/foxtools/MFXMenuButtonTooltip.cpp)
- [src/utils/foxtools/MFXMenuButtonTooltip.h](src/utils/foxtools/MFXMenuButtonTooltip.h)
- [src/utils/foxtools/MFXSevenSegment.cpp](src/utils/foxtools/MFXSevenSegment.cpp)
- [src/utils/foxtools/MFXSevenSegment.h](src/utils/foxtools/MFXSevenSegment.h)
- [src/utils/foxtools/MFXStaticToolTip.cpp](src/utils/foxtools/MFXStaticToolTip.cpp)
- [src/utils/foxtools/MFXStaticToolTip.h](src/utils/foxtools/MFXStaticToolTip.h)
- [src/utils/foxtools/MFXTextFieldTooltip.cpp](src/utils/foxtools/MFXTextFieldTooltip.cpp)
- [src/utils/foxtools/MFXTextFieldTooltip.h](src/utils/foxtools/MFXTextFieldTooltip.h)
- [src/utils/foxtools/MFXToggleButtonTooltip.cpp](src/utils/foxtools/MFXToggleButtonTooltip.cpp)
- [src/utils/foxtools/MFXToggleButtonTooltip.h](src/utils/foxtools/MFXToggleButtonTooltip.h)
- [src/utils/gui/cursors/GUICursorSubSys.cpp](src/utils/gui/cursors/GUICursorSubSys.cpp)
- [src/utils/gui/shortcuts/GUIShortcuts.h](src/utils/gui/shortcuts/GUIShortcuts.h)
- [src/utils/gui/shortcuts/GUIShortcutsSubSys.cpp](src/utils/gui/shortcuts/GUIShortcutsSubSys.cpp)
- [src/utils/gui/shortcuts/GUIShortcutsSubSys.h](src/utils/gui/shortcuts/GUIShortcutsSubSys.h)
- [src/utils/gui/windows/GUIAppEnum.h](src/utils/gui/windows/GUIAppEnum.h)
- [src/utils/gui/windows/GUIMainWindow.cpp](src/utils/gui/windows/GUIMainWindow.cpp)
- [src/utils/gui/windows/GUIMainWindow.h](src/utils/gui/windows/GUIMainWindow.h)

</details>



Netedit is SUMO's dedicated graphical network editor that allows users to create, inspect, modify, and validate road networks for traffic simulation. This document provides a comprehensive overview of network editing capabilities within netedit, focusing on core concepts, interface elements, and common editing operations.

For information about demand and data editing in netedit, see [Demand Modeling and Route Handling](#4). For information about visualization settings, see [Visualization and User Interfaces](#5).

## Overview of netedit

Netedit provides a specialized environment for building and editing traffic networks that can be used in SUMO simulations. The application enables precise control over network geometry, traffic rules, connections, and various network attributes through an intuitive graphical interface.

![Netedit Architecture](diagram1.png)

```mermaid
graph TD
    subgraph "netedit Application Structure"
        APP["GNEApplicationWindow<br/>Main application window"]
        VIEWP["GNEViewParent<br/>View container"]
        VIEWN["GNEViewNet<br/>Network view"]
        NET["GNENet<br/>Network data model"]
        UNDOL["GNEUndoList<br/>Undo/redo system"]
        AC["AttributeCarriers<br/>Network elements"]
        PM["PathManagers<br/>Path calculations"]
    end

    APP --> VIEWP
    VIEWP --> VIEWN
    VIEWN --> NET
    APP --> UNDOL
    NET --> AC
    NET --> PM
    VIEWN --> UNDOL
```

Sources: [src/netedit/GNEApplicationWindow.cpp:1-500](), [src/netedit/GNEViewNet.cpp:1-250](). [src/netedit/GNENet.cpp:1-150]()

## User Interface Components

Netedit's interface is organized into several key areas that provide access to different editing functionalities:

### Main Window Structure

The main window consists of toolbars, a network view canvas, and status information panels. These components work together to provide a comprehensive editing environment.

```mermaid
graph TB
    subgraph "Main Window Components"
        MenuBar["Menu Bar<br/>(File, Edit, Processing, etc.)"]
        MainToolbars["Main Toolbars<br/>(Supermodes, Operations)"]
        NetworkView["Network View Canvas<br/>(GNEViewNet)"]
        StatusBar["Status Bar<br/>(Coordinates, Information)"]
    end

    subgraph "Network View Interaction"
        Mouse["Mouse Interactions<br/>(Select, Move, Create)"]
        Keyboard["Keyboard Shortcuts<br/>(Hotkeys)"]
        ContextMenus["Context Menus<br/>(Element-specific operations)"]
    end

    MenuBar --> NetworkView
    MainToolbars --> NetworkView
    NetworkView --> StatusBar
    Mouse --> NetworkView
    Keyboard --> NetworkView
    NetworkView --> ContextMenus
```

Sources: [src/netedit/GNEApplicationWindow.cpp:50-100](). [src/netedit/GNEApplicationWindowHelper.cpp:50-110]()

### Supermodes and Edit Modes

Netedit operates with different supermodes that determine the primary editing context, and within each supermode, specific edit modes are available:

1. **Network Supermode (F2)** - For editing the physical network structure
2. **Demand Supermode (F3)** - For editing traffic demand elements
3. **Data Supermode (F4)** - For editing data elements attached to the network

```mermaid
flowchart TD
    subgraph "Editing Modes Structure"
        SuperMode["Supermodes (F2/F3/F4)"]
        
        subgraph "Network Edit Modes"
            Inspect["Inspect (I)<br/>View/edit attributes"]
            Select["Select (S)<br/>Select elements"]
            Move["Move (M)<br/>Reposition elements"]
            Delete["Delete (D)<br/>Remove elements"]
            CreateEdge["Create Edge (E)<br/>Add new connections"]
            Connect["Connect (C)<br/>Edit connections"]
            TLS["Traffic Lights (T)<br/>Edit signals"]
            Crossing["Crossing (R)<br/>Pedestrian crossings"]
            TAZ["TAZ (Z)<br/>Traffic Analysis Zones"]
            Shape["Polygon/POI (P)<br/>Add shapes"]
        end
    end

    SuperMode --> Inspect
    SuperMode --> Select
    SuperMode --> Move
    SuperMode --> Delete
    SuperMode --> CreateEdge
    SuperMode --> Connect
    SuperMode --> TLS
    SuperMode --> Crossing
    SuperMode --> TAZ
    SuperMode --> Shape
```

Sources: [src/netedit/GNEViewNet.cpp:90-112](). [src/utils/gui/windows/GUIAppEnum.h:35-75]()

## Network Elements

The SUMO network model consists of various interconnected elements that define the road infrastructure. Here's an overview of the key network elements and their hierarchy:

```mermaid
classDiagram
    GNENet "1" -- "*" GNEJunction
    GNENet "1" -- "*" GNEEdge
    GNENet "1" -- "*" GNEConnection
    GNENet "1" -- "*" GNECrossing
    GNENet "1" -- "*" GNEWalkingArea
    
    GNEEdge "1" -- "*" GNELane
    GNEJunction "1" -- "*" GNEConnection
    GNEJunction "1" -- "*" GNECrossing
    GNEJunction "1" -- "*" GNEWalkingArea
    
    class GNENet {
        +AttributeCarriers* getAttributeCarriers()
        +GNEUndoList* getUndoList()
        +computeNetwork()
    }
    
    class GNEJunction {
        +NBNode* getNBNode()
        +Position getPositionInView()
        +updateGeometry()
    }
    
    class GNEEdge {
        +NBEdge* getNBEdge()
        +std::vector getChildLanes()
        +GNEJunction* getFromJunction()
        +GNEJunction* getToJunction()
    }
    
    class GNELane {
        +int getIndex()
        +GNEEdge* getParentEdge()
        +updateGeometry()
    }
    
    class GNEConnection {
        +GNELane* getFromLane()
        +GNELane* getToLane()
        +NBConnection* getNBConnection()
    }
    
    class GNECrossing {
        +NBNode::Crossing* getNBCrossing()
        +std::vector getParentJunctions()
    }
    
    class GNEWalkingArea {
        +updateGeometry()
        +GNEJunction* getParentJunction()
    }
```

Sources: [src/netedit/elements/network/GNEEdge.cpp:1-250](). [src/netedit/elements/network/GNEJunction.cpp:1-150](). [src/netedit/elements/network/GNELane.cpp:1-150](). [src/netedit/GNENet.cpp:1-200]()

### Junctions

Junctions (nodes) represent intersections where edges meet. They are the fundamental connection points in the network.

Key operations:
- **Create**: Click on the junction creation mode and click in the network view
- **Move**: Select and drag with the mouse
- **Delete**: Select and press Delete
- **Edit Shape**: Right-click on a junction and select "Edit Shape"
- **Merge**: Move one junction over another
- **Set Traffic Light**: Right-click and select "Add TLS" or use the TLS editor

Sources: [src/netedit/elements/network/GNEJunction.cpp:63-115](). [src/netedit/GNENet.cpp:263-275]()

### Edges

Edges represent roads or streets connecting two junctions. Each edge has a direction and contains one or more lanes.

Key operations:
- **Create**: Click on the edge creation mode, click on a source junction, then on a target junction
- **Split**: Right-click on an edge and select "Split Edge"
- **Reverse**: Right-click and select "Reverse Edge"
- **Add Reverse Direction**: Right-click and select "Add Reverse Direction"
- **Edit Geometry**: Right-click and select "Edit Shape"

```mermaid
graph LR
    J1["Junction A"] -- "Edge 1 (one-way)" --> J2["Junction B"]
    J2 -- "Edge 2 (one-way)" --> J3["Junction C"]
    
    subgraph "Edge Structure"
        direction-lr
        E1["Edge"]
        L1["Lane 0"]
        L2["Lane 1"]
        L3["Lane 2"]
        
        E1 --- L1
        E1 --- L2
        E1 --- L3
    end
```

Sources: [src/netedit/elements/network/GNEEdge.cpp:78-150](). [src/netedit/GNENet.cpp:278-368]()

### Lanes

Lanes are the parts of an edge where vehicles travel. Each lane has its own attributes including width, speed limit, and allowed vehicle classes.

Key operations:
- **Add Lane**: Right-click on an edge and select "Add Lane"
- **Remove Lane**: Right-click on an edge and select "Remove Lane"
- **Edit Lane Attributes**: Select a lane and use the inspector panel
- **Change Permissions**: Set which vehicle types can use the lane

Sources: [src/netedit/elements/network/GNELane.cpp:66-110](). [src/netedit/elements/network/GNEEdge.cpp:435-460]()

### Connections

Connections define how vehicles can travel from one edge to another across a junction. They specify which incoming lanes connect to which outgoing lanes.

Key operations:
- **Create/Edit**: Use connection mode to manually specify lane-to-lane connections
- **Automatically Compute**: Use junction context menu or the toolbar button
- **Customize TLS**: Edit traffic light phases for specific connections

Sources: [src/netedit/elements/network/GNEConnection.cpp:1-100]()

### Specialized Elements

#### Crossings
Pedestrian crossings allow safe passage across roads at junctions.

#### Walking Areas
Walking areas connect sidewalks and crossings at junctions.

#### Traffic Lights
Traffic light systems manage the right-of-way at junctions through signal phases.

Sources: [src/netedit/elements/network/GNECrossing.cpp:1-100](). [src/netedit/elements/network/GNEWalkingArea.cpp:1-100]()

## Editing Operations

### Creating Network Elements

Netedit provides several ways to create network elements:

1. **Create Junction**: Select junction mode and click on the canvas
2. **Create Edge**: Select edge mode, click on a source junction, then on a target junction
3. **Create Additional Elements**: Use the respective edit mode (crossing, TLS, etc.) and follow the context-specific instructions

```mermaid
sequenceDiagram
    participant User
    participant GNEViewNet
    participant GNENet
    participant UndoList
    
    User->>GNEViewNet: Click to create junction
    GNEViewNet->>GNENet: createJunction(position, undoList)
    GNENet->>UndoList: add(new GNEChange_Junction)
    
    User->>GNEViewNet: Select source junction
    User->>GNEViewNet: Select target junction
    GNEViewNet->>GNENet: createEdge(source, target, undoList)
    GNENet->>UndoList: add(new GNEChange_Edge)
```

Sources: [src/netedit/GNENet.cpp:263-368](). [src/netedit/GNEViewNet.cpp:400-500]()

### Selecting and Editing

Netedit provides various tools for selecting and editing network elements:

1. **Inspect Mode (I)**: View and edit attributes of individual elements
2. **Select Mode (S)**: Select multiple elements for group operations
3. **Move Mode (M)**: Reposition elements

Keys for selection operations:
- **Ctrl+Click**: Add/remove from selection
- **Shift+Click**: Draw rectangle selection
- **Ctrl+A**: Select all elements of current supermode

Sources: [src/netedit/GNEViewNet.cpp:150-200]()

### Geometric Editing

Network elements can be geometrically modified:

1. **Moving Junctions**: Drag a junction to a new position
2. **Reshaping Edges**: Add, move or delete geometry points
3. **Editing Junction Shapes**: Customize the detailed shape of junctions
4. **Editing Connection Geometry**: Fine-tune the paths across junctions

```mermaid
graph TD
    subgraph "Geometric Editing Operations"
        AddPoint["Add geometry point<br/>Click on edge"]
        MovePoint["Move geometry point<br/>Drag existing point"]
        DeletePoint["Delete geometry point<br/>Right-click on point"]
        MoveJunction["Move junction<br/>Drag junction"]
        EditJunctionShape["Edit junction shape<br/>Right-click junction"]
    end
    
    subgraph "Geometric Results"
        StraightEdge["Straight edge<br/>(2 points only)"]
        CurvedEdge["Curved edge<br/>(3+ geometry points)"]
        CustomJunction["Custom junction shape<br/>(polygon)"]
    end
    
    AddPoint --> CurvedEdge
    MovePoint --> CurvedEdge
    DeletePoint --> StraightEdge
    MoveJunction --> StraightEdge
    MoveJunction --> CurvedEdge
    EditJunctionShape --> CustomJunction
```

Sources: [src/netedit/elements/network/GNEEdge.cpp:500-600](). [src/netedit/elements/network/GNEJunction.cpp:127-150]()

### Advanced Operations

Netedit supports advanced network manipulation:

1. **Join Junctions**: Merge two nearby junctions
2. **Split Edges**: Create a new junction on an existing edge
3. **Reverse Edges**: Change the traffic direction
4. **Edit Traffic Light Programs**: Create and modify signal timing
5. **Configure Connection Permissions**: Set vehicle class restrictions

Sources: [src/netedit/GNEViewNet.cpp:156-170](). [src/netedit/elements/network/GNEEdge.cpp:400-450]()

## Network Files and Data Management

### Loading Networks

Netedit can open existing networks from various sources:

- **.net.xml files**: Native SUMO network format
- **.netccfg files**: NETCONVERT configuration files
- **Foreign networks**: Import from formats like OpenStreetMap

The loading process:

```mermaid
sequenceDiagram
    participant User
    participant GNEApp as GNEApplicationWindow
    participant LoadThread as GNELoadThread
    participant NetBuilder as NBNetBuilder
    participant GNENet
    
    User->>GNEApp: Trigger network load
    GNEApp->>LoadThread: Create and start
    LoadThread->>NetBuilder: Load network data
    LoadThread->>GNENet: Build GNE structures
    GNENet-->>GNEApp: Notify completion
    GNEApp-->>User: Display network
```

Sources: [src/netedit/GNEApplicationWindow.cpp:93-110](). [src/netedit/GNELoadThread.cpp:1-100]()

### Saving Networks

Networks can be saved in multiple formats:

1. **SUMO .net.xml**: The primary format for simulation
2. **Plain XML files**: Separate files for nodes, edges, connections, etc.
3. **Configuration files**: Save settings in .netccfg, .sumocfg files

Sources: [src/netedit/GNEApplicationWindow.cpp:242-253](). [src/netedit/GNENetHelper.cpp:445-500]()

### Undo/Redo Functionality

Netedit provides a comprehensive undo/redo system for all network editing operations. Each edit operation is tracked and can be reversed or reapplied:

```mermaid
graph LR
    Op1["Operation 1<br/>Add Junction"] --> Op2["Operation 2<br/>Add Edge"]
    Op2 --> Op3["Operation 3<br/>Edit Attribute"]
    
    UndoRedo["GNEUndoList:<br/>Current Position"]
    
    Op1 -.- UndoRedo
    Op2 -.- UndoRedo
    Op3 -.- UndoRedo
    
    User1["User presses<br/>Ctrl+Z"] --> Undo["Move undo position<br/>backward"]
    User2["User presses<br/>Ctrl+Y"] --> Redo["Move undo position<br/>forward"]
```

Sources: [src/netedit/GNEUndoList.cpp:1-100](). [src/netedit/GNEApplicationWindow.cpp:215-220]()

## Additional Network Editing Features

### Edge Templates

Edge templates allow you to define a set of attributes that can be applied to new edges:

1. **Create Template**: Right-click on an existing edge and select "Use as Template"
2. **Apply Template**: Create new edges which will inherit the template's attributes
3. **Edit Template**: Modify the template to update the attributes for future edges

Sources: [src/netedit/elements/network/GNEEdgeTemplate.cpp:1-100]()

### Validation and Problem Checking

Netedit can identify and help fix various network problems:

1. **Junction Validation**: Check for overlapping, misplaced, or invalid junctions
2. **Connection Checking**: Identify disconnected or invalid connections
3. **Geometry Validation**: Find issues with overlapping elements or invalid shapes

The "Processing" menu provides access to various network validation and repair tools.

Sources: [src/netedit/GNENet.cpp:400-500]()

### Customization Options

Netedit allows customization of various aspects of the editing experience:

1. **View Options**: Control what elements are visible and how they appear
2. **Grid Settings**: Configure snapping and grid alignment
3. **Selection Settings**: Adjust how element selection behaves
4. **Visual Settings**: Change colors, sizes, and other visual attributes

Sources: [src/netedit/GNEViewNetHelper.cpp:225-290]()

## Summary

Netedit provides a comprehensive environment for creating and editing traffic networks for SUMO simulations. Through its intuitive interface and powerful tools, users can construct everything from simple road segments to complex traffic systems with various regulations and configurations.

Key capabilities include:
- Creating and modifying junctions, edges, lanes, and connections
- Defining traffic regulations and restrictions
- Setting up traffic light systems
- Validating network integrity
- Importing and exporting networks in various formats

The network editing capabilities form the foundation for subsequent traffic demand modeling and simulation in the SUMO ecosystem.

---

