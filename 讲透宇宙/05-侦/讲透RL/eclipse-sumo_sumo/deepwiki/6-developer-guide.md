<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-sumo/sumo · page 6 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [AUTHORS](AUTHORS)
- [CITATION.cff](CITATION.cff)
- [CMakeLists.txt](CMakeLists.txt)
- [build_config/debian/changelog](build_config/debian/changelog)
- [build_config/debian/compat](build_config/debian/compat)
- [build_config/package/sumo.metainfo.xml](build_config/package/sumo.metainfo.xml)
- [data/xsd/routeTypes.xsd](data/xsd/routeTypes.xsd)
- [data/xsd/state_file.xsd](data/xsd/state_file.xsd)
- [docs/web/NOTICE.md](docs/web/NOTICE.md)
- [docs/web/docs/ChangeLog.md](docs/web/docs/ChangeLog.md)
- [docs/web/docs/Tools/Import/VISSIM.md](docs/web/docs/Tools/Import/VISSIM.md)
- [docs/web/docs/Tools/Trip.md](docs/web/docs/Tools/Trip.md)
- [docs/web/docs/TraCI/C++TraCIAPI.md](docs/web/docs/TraCI/C++TraCIAPI.md)
- [docs/web/mkdocs.yml](docs/web/mkdocs.yml)
- [docs/web/requirements.txt](docs/web/requirements.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/config.h.cmake](src/config.h.cmake)
- [src/dfrouter/RODFDetector.cpp](src/dfrouter/RODFDetector.cpp)
- [src/fmi/CMakeLists.txt](src/fmi/CMakeLists.txt)
- [src/guisim/GUIEdge.h](src/guisim/GUIEdge.h)
- [src/guisim/GUIVehicleControl.cpp](src/guisim/GUIVehicleControl.cpp)
- [src/guisim/GUIVehicleControl.h](src/guisim/GUIVehicleControl.h)
- [src/libsumo/CMakeLists.txt](src/libsumo/CMakeLists.txt)
- [src/libtraci/CMakeLists.txt](src/libtraci/CMakeLists.txt)
- [src/mesogui/GUIMEVehicleControl.cpp](src/mesogui/GUIMEVehicleControl.cpp)
- [src/mesogui/GUIMEVehicleControl.h](src/mesogui/GUIMEVehicleControl.h)
- [src/mesosim/MEVehicleControl.cpp](src/mesosim/MEVehicleControl.cpp)
- [src/mesosim/MEVehicleControl.h](src/mesosim/MEVehicleControl.h)
- [src/microsim/MSInsertionControl.cpp](src/microsim/MSInsertionControl.cpp)
- [src/microsim/MSInsertionControl.h](src/microsim/MSInsertionControl.h)
- [src/microsim/MSRouteHandler.cpp](src/microsim/MSRouteHandler.cpp)
- [src/microsim/MSRouteHandler.h](src/microsim/MSRouteHandler.h)
- [src/microsim/MSStateHandler.cpp](src/microsim/MSStateHandler.cpp)
- [src/microsim/MSStateHandler.h](src/microsim/MSStateHandler.h)
- [src/microsim/MSVehicleControl.cpp](src/microsim/MSVehicleControl.cpp)
- [src/microsim/MSVehicleControl.h](src/microsim/MSVehicleControl.h)
- [src/netedit/GNEAttributeProperties.cpp](src/netedit/GNEAttributeProperties.cpp)
- [src/netedit/GNEAttributeProperties.h](src/netedit/GNEAttributeProperties.h)
- [src/netedit/GNETagProperties.cpp](src/netedit/GNETagProperties.cpp)
- [src/netedit/GNETagProperties.h](src/netedit/GNETagProperties.h)
- [src/netedit/GNETagPropertiesDatabase.cpp](src/netedit/GNETagPropertiesDatabase.cpp)
- [src/netedit/GNETagPropertiesDatabase.h](src/netedit/GNETagPropertiesDatabase.h)
- [src/netedit/elements/GNEAttributeCarrier.cpp](src/netedit/elements/GNEAttributeCarrier.cpp)
- [src/netedit/elements/GNEAttributeCarrier.h](src/netedit/elements/GNEAttributeCarrier.h)
- [src/netedit/frames/CMakeLists.txt](src/netedit/frames/CMakeLists.txt)
- [src/netedit/frames/GNEAttributesEditor.cpp](src/netedit/frames/GNEAttributesEditor.cpp)
- [src/netedit/frames/GNEAttributesEditor.h](src/netedit/frames/GNEAttributesEditor.h)
- [src/netedit/frames/GNEAttributesEditorRow.cpp](src/netedit/frames/GNEAttributesEditorRow.cpp)
- [src/netedit/frames/GNEAttributesEditorRow.h](src/netedit/frames/GNEAttributesEditorRow.h)
- [src/netedit/frames/GNEConsecutiveSelector.h](src/netedit/frames/GNEConsecutiveSelector.h)
- [src/netedit/frames/GNEDemandSelector.cpp](src/netedit/frames/GNEDemandSelector.cpp)
- [src/netedit/frames/GNEDemandSelector.h](src/netedit/frames/GNEDemandSelector.h)
- [src/netedit/frames/GNEDrawingShape.h](src/netedit/frames/GNEDrawingShape.h)
- [src/netedit/frames/GNEFrame.cpp](src/netedit/frames/GNEFrame.cpp)
- [src/netedit/frames/GNEFrame.h](src/netedit/frames/GNEFrame.h)
- [src/netedit/frames/GNEMatchAttribute.cpp](src/netedit/frames/GNEMatchAttribute.cpp)
- [src/netedit/frames/GNEMatchAttribute.h](src/netedit/frames/GNEMatchAttribute.h)
- [src/netedit/frames/GNESelectorParent.h](src/netedit/frames/GNESelectorParent.h)
- [src/netedit/frames/GNETagSelector.cpp](src/netedit/frames/GNETagSelector.cpp)
- [src/netedit/frames/common/CMakeLists.txt](src/netedit/frames/common/CMakeLists.txt)
- [src/netedit/frames/common/GNEInspectorFrame.cpp](src/netedit/frames/common/GNEInspectorFrame.cpp)
- [src/netedit/frames/common/GNEInspectorFrame.h](src/netedit/frames/common/GNEInspectorFrame.h)
- [src/netedit/frames/common/GNESelectorFrame.cpp](src/netedit/frames/common/GNESelectorFrame.cpp)
- [src/netedit/frames/common/GNESelectorFrame.h](src/netedit/frames/common/GNESelectorFrame.h)
- [src/netedit/frames/data/GNEMeanDataFrame.cpp](src/netedit/frames/data/GNEMeanDataFrame.cpp)
- [src/netedit/frames/data/GNEMeanDataFrame.h](src/netedit/frames/data/GNEMeanDataFrame.h)
- [src/netedit/frames/demand/CMakeLists.txt](src/netedit/frames/demand/CMakeLists.txt)
- [src/netedit/frames/demand/GNEDistributionFrame.cpp](src/netedit/frames/demand/GNEDistributionFrame.cpp)
- [src/netedit/frames/demand/GNEDistributionFrame.h](src/netedit/frames/demand/GNEDistributionFrame.h)
- [src/netedit/frames/demand/GNERouteDistributionFrame.cpp](src/netedit/frames/demand/GNERouteDistributionFrame.cpp)
- [src/netedit/frames/demand/GNERouteDistributionFrame.h](src/netedit/frames/demand/GNERouteDistributionFrame.h)
- [src/netedit/frames/demand/GNETypeDistributionFrame.cpp](src/netedit/frames/demand/GNETypeDistributionFrame.cpp)
- [src/netedit/frames/demand/GNETypeDistributionFrame.h](src/netedit/frames/demand/GNETypeDistributionFrame.h)
- [src/netedit/frames/demand/GNETypeFrame.cpp](src/netedit/frames/demand/GNETypeFrame.cpp)
- [src/netedit/frames/demand/GNETypeFrame.h](src/netedit/frames/demand/GNETypeFrame.h)
- [src/router/ROPerson.cpp](src/router/ROPerson.cpp)
- [src/router/ROPerson.h](src/router/ROPerson.h)
- [src/router/RORoute.cpp](src/router/RORoute.cpp)
- [src/router/RORoute.h](src/router/RORoute.h)
- [src/router/RORouteDef.cpp](src/router/RORouteDef.cpp)
- [src/router/RORouteDef.h](src/router/RORouteDef.h)
- [src/router/RORouteHandler.cpp](src/router/RORouteHandler.cpp)
- [src/router/RORouteHandler.h](src/router/RORouteHandler.h)
- [src/router/ROVehicle.cpp](src/router/ROVehicle.cpp)
- [src/router/ROVehicle.h](src/router/ROVehicle.h)
- [src/tools/TrajectoriesHandler.cpp](src/tools/TrajectoriesHandler.cpp)
- [src/tools/TrajectoriesHandler.h](src/tools/TrajectoriesHandler.h)
- [src/tools/VTypesHandler.cpp](src/tools/VTypesHandler.cpp)
- [src/tools/VTypesHandler.h](src/tools/VTypesHandler.h)
- [src/traci_testclient/CMakeLists.txt](src/traci_testclient/CMakeLists.txt)
- [src/utils/gui/globjects/GUIGlObject.cpp](src/utils/gui/globjects/GUIGlObject.cpp)
- [src/utils/gui/globjects/GUIGlObject.h](src/utils/gui/globjects/GUIGlObject.h)
- [src/utils/gui/globjects/GUIGlObjectTypes.h](src/utils/gui/globjects/GUIGlObjectTypes.h)
- [src/utils/router/SUMOAbstractRouter.h](src/utils/router/SUMOAbstractRouter.h)
- [src/utils/vehicle/SUMORouteHandler.cpp](src/utils/vehicle/SUMORouteHandler.cpp)
- [src/utils/vehicle/SUMORouteHandler.h](src/utils/vehicle/SUMORouteHandler.h)
- [src/utils/vehicle/SUMOVTypeParameter.cpp](src/utils/vehicle/SUMOVTypeParameter.cpp)
- [src/utils/vehicle/SUMOVTypeParameter.h](src/utils/vehicle/SUMOVTypeParameter.h)
- [src/utils/vehicle/SUMOVehicleParameter.cpp](src/utils/vehicle/SUMOVehicleParameter.cpp)
- [src/utils/vehicle/SUMOVehicleParameter.h](src/utils/vehicle/SUMOVehicleParameter.h)
- [src/utils/vehicle/SUMOVehicleParserHelper.cpp](src/utils/vehicle/SUMOVehicleParserHelper.cpp)
- [src/utils/vehicle/SUMOVehicleParserHelper.h](src/utils/vehicle/SUMOVehicleParserHelper.h)
- [src/utils/xml/SUMOXMLDefinitions.cpp](src/utils/xml/SUMOXMLDefinitions.cpp)
- [src/utils/xml/SUMOXMLDefinitions.h](src/utils/xml/SUMOXMLDefinitions.h)
- [tests/complex/testsuite.complex.libsumo](tests/complex/testsuite.complex.libsumo)
- [tests/complex/traci_java/api/data/APITest.java](tests/complex/traci_java/api/data/APITest.java)
- [tests/complex/traci_java/api/errors.complex](tests/complex/traci_java/api/errors.complex)
- [tests/complex/traci_java/api/options.complex](tests/complex/traci_java/api/options.complex)
- [tests/complex/traci_java/api/output.complex](tests/complex/traci_java/api/output.complex)
- [tests/complex/traci_java/concurrent/data/Main.java](tests/complex/traci_java/concurrent/data/Main.java)
- [tests/complex/traci_java/concurrent/errors.complex](tests/complex/traci_java/concurrent/errors.complex)
- [tests/complex/traci_java/concurrent/options.complex](tests/complex/traci_java/concurrent/options.complex)
- [tests/complex/traci_java/concurrent/output.complex](tests/complex/traci_java/concurrent/output.complex)
- [tests/complex/traci_java/data/config.sumocfg](tests/complex/traci_java/data/config.sumocfg)
- [tests/complex/traci_java/data/loops.xml](tests/complex/traci_java/data/loops.xml)
- [tests/complex/traci_java/data/network.net.xml](tests/complex/traci_java/data/network.net.xml)
- [tests/complex/traci_java/data/poi.xml](tests/complex/traci_java/data/poi.xml)
- [tests/complex/traci_java/data/routes.xml](tests/complex/traci_java/data/routes.xml)
- [tests/complex/traci_java/data/settings.xml](tests/complex/traci_java/data/settings.xml)
- [tests/complex/traci_java/multiclient/data/MultiClient1.java](tests/complex/traci_java/multiclient/data/MultiClient1.java)
- [tests/complex/traci_java/multiclient/data/MultiClient2.java](tests/complex/traci_java/multiclient/data/MultiClient2.java)
- [tests/complex/traci_java/multiclient/errors.complex](tests/complex/traci_java/multiclient/errors.complex)
- [tests/complex/traci_java/runner.py](tests/complex/traci_java/runner.py)
- [tests/complex/traci_java/simple/data/Main.java](tests/complex/traci_java/simple/data/Main.java)
- [tests/complex/traci_java/simple/errors.complex](tests/complex/traci_java/simple/errors.complex)
- [tests/complex/traci_java/simple/output.complex](tests/complex/traci_java/simple/output.complex)
- [tests/complex/traci_java/subscription/data/Subscription.java](tests/complex/traci_java/subscription/data/Subscription.java)
- [tests/complex/traci_java/subscription/errors.complex](tests/complex/traci_java/subscription/errors.complex)
- [tests/complex/traci_java/subscription/output.complex](tests/complex/traci_java/subscription/output.complex)
- [tests/complex/traci_java/testsuite.complex](tests/complex/traci_java/testsuite.complex)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/errors.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/errors.tools)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/options.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/options.tools)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/output.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/output.tools)
- [tests/tools/trip/randomTrips/vehicle_insertion/split_action/trips.tools](tests/tools/trip/randomTrips/vehicle_insertion/split_action/trips.tools)
- [tools/build_config/updateReleaseInfo.py](tools/build_config/updateReleaseInfo.py)
- [tools/pyproject.toml](tools/pyproject.toml)
- [tools/traci/rebuildConstants.py](tools/traci/rebuildConstants.py)
- [unittest/src/microsim/CMakeLists.txt](unittest/src/microsim/CMakeLists.txt)

</details>



This guide provides a comprehensive overview of SUMO's architecture, software components, and code organization for developers who want to understand, extend, or modify the Eclipse SUMO traffic simulation package. It covers the core architectural concepts, design patterns, and extension mechanisms that form the foundation of SUMO's codebase.

For user documentation on how to use SUMO for simulations, see [SUMO Overview](#1). For details on specific simulation components, refer to [Core Simulation Components](#2).

## System Architecture

SUMO is designed around a modular architecture that separates simulation logic from visualization and integrates various transportation models. The architecture follows object-oriented principles with clear separation of concerns between different subsystems.

```mermaid
graph TD
    subgraph "Core Framework"
        MSNet["MSNet<br/>(Simulation Core)"]
        MSEdge["MSEdge<br/>(Road segments)"]
        MSLane["MSLane<br/>(Lanes within roads)"]
        MSJunction["MSJunction<br/>(Intersections)"]
        MSVehicle["MSVehicle<br/>(Vehicle simulation)"]
        MSTrafficLight["MSTrafficLightLogic<br/>(Signal control)"]
        MSRouteHandler["MSRouteHandler<br/>(Route processing)"]
    end
    
    subgraph "GUI Components"
        GUINet["GUINet<br/>(Visualized network)"]
        GUIEdge["GUIEdge<br/>(Visualized edge)"]
        GUILane["GUILane<br/>(Visualized lane)"]
        GUIVehicle["GUIVehicle<br/>(Visualized vehicle)"]
        GUIGlObject["GUIGlObject<br/>(Base for all renderable objects)"]
    end
    
    subgraph "NETEdit Components"
        GNENet["GNENet<br/>(Editable network)"]
        GNEEdge["GNEEdge<br/>(Editable edge)"]
        GNEAttributeCarrier["GNEAttributeCarrier<br/>(Element with attributes)"]
        GNETagProperties["GNETagProperties<br/>(Element metadata)"]
    end
    
    MSNet --> MSEdge
    MSNet --> MSLane
    MSNet --> MSJunction
    MSNet --> MSVehicle
    MSNet --> MSTrafficLight
    MSNet --> MSRouteHandler
    
    GUINet --> GUIEdge
    GUINet --> GUILane
    GUINet --> GUIVehicle
    GUIEdge --> GUIGlObject
    GUILane --> GUIGlObject
    GUIVehicle --> GUIGlObject
    
    GNENet --> GNEEdge
    GNEEdge --> GNEAttributeCarrier
    GNEAttributeCarrier --> GNETagProperties
```

Sources: [src/microsim/MSRouteHandler.cpp], [src/netedit/elements/GNEAttributeCarrier.h], [src/utils/gui/globjects/GUIGlObject.cpp]

### Core Components

The core simulation components in SUMO are organized around several key abstractions:

1. **Network Model**: Represents the road network with edges, lanes, junctions, and connections.
2. **Vehicle Model**: Includes vehicle types, car-following models, and lane-changing models.
3. **Traffic Control**: Traffic lights, rail signals, and other traffic management systems.
4. **Demand Model**: Routes, trips, flows, and other traffic demand specifications.
5. **Additional Elements**: Detectors, bus stops, charging stations, and other infrastructure.

Each of these components interacts through well-defined interfaces and follows consistent design patterns.

Sources: [src/microsim/MSVehicleControl.cpp], [src/microsim/MSRouteHandler.cpp]

## Attribute System

One of the most important architectural patterns in SUMO is the attribute system, which provides a uniform way of handling properties for different types of objects. This is particularly important for the GUI components like netedit, which need to display and edit these attributes.

```mermaid
classDiagram
    class GNEAttributeCarrier {
        +getID() string
        +getAttribute(SumoXMLAttr) string
        +setAttribute(SumoXMLAttr, string, GNEUndoList*)
        +isValid(SumoXMLAttr, string) bool
        +enableAttribute(SumoXMLAttr, GNEUndoList*)
        +disableAttribute(SumoXMLAttr, GNEUndoList*)
        +isAttributeEnabled(SumoXMLAttr) bool
        +getTagProperty() const GNETagProperties*
    }
    
    class GNETagProperties {
        -myTagStr string
        -myXMLTag SumoXMLTag
        -myGUIIcon GUIIcon
        -myType Type
        -myAttributeProperties vector~GNEAttributeProperties*~
        +getTagStr() string
        +getXMLTag() SumoXMLTag
        +getGUIIcon() GUIIcon
        +getAttributeProperties() vector~GNEAttributeProperties*~
        +hasAttribute(SumoXMLAttr) bool
    }
    
    class GNEAttributeProperties {
        -myAttr SumoXMLAttr
        -myAttrStr string
        -myDescription string
        -myTagPropertyParent GNETagProperties*
        -myDefaultValue string
        -myAttrType AttrType
        +getAttr() SumoXMLAttr
        +getAttrStr() string
        +getDescription() string
        +hasDefaultValue() bool
        +getDefaultValue() string
        +isActivatable() bool
        +isUnique() bool
    }
    
    class GNETagPropertiesDatabase {
        -myTagProperties map~SumoXMLTag, GNETagProperties*~
        -mySetTagProperties map~SumoXMLTag, GNETagProperties*~
        +getTagProperty(SumoXMLTag, bool) const GNETagProperties*
        +getTagPropertiesByType(Type) vector~const GNETagProperties*~
    }
    
    GNEAttributeCarrier --> "1" GNETagProperties : accesses
    GNETagProperties --> "*" GNEAttributeProperties : contains
    GNETagPropertiesDatabase --> "*" GNETagProperties : manages
```

Sources: [src/netedit/elements/GNEAttributeCarrier.h], [src/netedit/GNETagProperties.h], [src/netedit/GNEAttributeProperties.cpp], [src/netedit/GNETagPropertiesDatabase.h]

### GNEAttributeCarrier

`GNEAttributeCarrier` is the base class for all objects that have editable attributes in the SUMO GUI. It defines the interface for getting and setting attributes as strings, validating attribute values, and handling attribute enabling/disabling.

Key methods include:
- `getAttribute(SumoXMLAttr key)`: Gets an attribute value as a string
- `setAttribute(SumoXMLAttr key, const std::string& value, GNEUndoList* undoList)`: Sets an attribute value
- `isValid(SumoXMLAttr key, const std::string& value)`: Validates an attribute value
- `enableAttribute(SumoXMLAttr key, GNEUndoList* undoList)`: Enables an attribute
- `disableAttribute(SumoXMLAttr key, GNEUndoList* undoList)`: Disables an attribute
- `isAttributeEnabled(SumoXMLAttr key)`: Checks if an attribute is enabled

These methods must be implemented by all classes that inherit from `GNEAttributeCarrier`.

Sources: [src/netedit/elements/GNEAttributeCarrier.cpp]

### Tag and Attribute Properties

The SUMO codebase uses a system of tag and attribute properties to define the metadata for each type of object and its attributes. This allows for:

1. Dynamic validation of attributes
2. Automatic generation of editor UI
3. Consistent handling of default values

The system is built around:

- `GNETagProperties`: Defines properties for an XML tag (object type)
- `GNEAttributeProperties`: Defines properties for an attribute (field)
- `GNETagPropertiesDatabase`: Manages all tag properties

Sources: [src/netedit/GNETagProperties.cpp], [src/netedit/GNETagPropertiesDatabase.cpp]

## Vehicle and Route System

The vehicle and route system in SUMO handles the definition and management of vehicles, routes, and vehicle types. It converts XML definitions into simulation objects.

```mermaid
classDiagram
    class SUMOVehicleParameter {
        +id string
        +vtypeid string
        +depart SUMOTime
        +departLane DepartLaneDefinition
        +departPos DepartPosDefinition
        +departSpeed DepartSpeedDefinition
        +arrivalLane ArrivalLaneDefinition
        +arrivalPos ArrivalPosDefinition
        +arrivalSpeed ArrivalSpeedDefinition
        +routeid string
        +parametersSet int
        +wasSet(attr) bool
    }
    
    class SUMOVTypeParameter {
        +id string
        +length double
        +minGap double
        +maxSpeed double
        +accel double
        +decel double
        +emergencyDecel double
        +vehicleClass SUMOVehicleClass
        +emissionClass SUMOEmissionClass
        +shape SUMOVehicleShape
        +width double
        +height double
        +color RGBColor
        +lcStrategic double
        +lcCooperative double
        +lcSpeedGain double
        +lcKeepRight double
        +parametersSet int
        +wasSet(attr) bool
    }
    
    class MSVehicleControl {
        -myVTypeDict map~string, MSVehicleType*~
        -myVehicleDict map~string, SUMOVehicle*~
        +loadVType(SUMOVTypeParameter*) void
        +getVType(string) MSVehicleType*
        +insertVehicleIDs(const std::vector~std::string~&) void
        +buildVehicle(SUMOVehicleParameter*, const MSRoute*, MSVehicleType*) SUMOVehicle*
        +getVehicleCounters() int[4]
    }
    
    class MSRouteHandler {
        -myActiveRoute ConstMSEdgeVector
        -myActiveRouteID string
        -myActiveRouteProbability double
        -myActiveRouteColor RGBColor
        -myVehicleParameter SUMOVehicleParameter*
        +parseFromViaTo(SumoXMLTag, SUMOSAXAttributes&) void
        +openVehicleTypeDistribution(const SUMOSAXAttributes&) void
        +closeVehicleTypeDistribution() void
        +addVehicleType(const SUMOSAXAttributes&) void
    }
    
    SUMOVehicleParameter <-- MSRouteHandler : creates
    SUMOVTypeParameter <-- MSRouteHandler : creates
    MSVehicleControl --> SUMOVTypeParameter : manages
    MSVehicleControl --> SUMOVehicleParameter : uses
```

Sources: [src/microsim/MSRouteHandler.cpp], [src/utils/vehicle/SUMOVehicleParameter.cpp], [src/utils/vehicle/SUMOVTypeParameter.cpp], [src/microsim/MSVehicleControl.cpp]

### Vehicle Types and Parameters

Vehicle types define the physical and behavioral characteristics of vehicles. They include:

- Physical dimensions (length, width, height)
- Performance characteristics (maximum speed, acceleration, deceleration)
- Car-following model parameters
- Lane-changing model parameters
- Emission class

The `SUMOVTypeParameter` class stores these parameters, which are later used to create vehicle type objects.

Vehicle parameters define instance-specific properties:

- ID
- Vehicle type reference
- Departure and arrival specifications
- Route

The `SUMOVehicleParameter` class stores these parameters, which are later used to create vehicle objects.

Sources: [src/utils/vehicle/SUMOVehicleParameter.h], [src/utils/vehicle/SUMOVTypeParameter.cpp]

### Route Handler

The `MSRouteHandler` class processes route-related XML elements:

- Routes
- Vehicle types
- Vehicles
- Flows
- Trips
- Stops

It creates vehicle and route objects and adds them to the simulation. The handler maintains state through member variables that track the current route, vehicle, and vehicle type.

Sources: [src/microsim/MSRouteHandler.cpp]

## GUI Framework

SUMO includes a GUI framework based on the FOX toolkit. The framework provides visualization and interaction capabilities for the simulation.

```mermaid
classDiagram
    class GUIGlObject {
        +GLO_NETWORK int
        +GLO_EDGE int
        +GLO_LANE int
        +GLO_JUNCTION int
        +GLO_CROSSING int
        +GLO_ADDITIONAL int
        +getGlID() GUIGlID
        +getTypeID() GUIGlObjectType
        +getGUIGlObjectType() GUIGlObjectType
        +getGlName() string
        +drawGL(s) void
        +getPopUpMenu(app, parent) GUIGLObjectPopupMenu*
        +getParameterWindow(app, parent) GUIParameterTableWindow*
    }
    
    class GNEAttributeCarrier {
        +getAttribute(key) string
        +setAttribute(key, value, undoList) void
        +isValid(key, value) bool
        +enableAttribute(key, undoList) void
        +disableAttribute(key, undoList) void
        +isAttributeEnabled(key) bool
    }
    
    class GNEHierarchicalElement {
        +getHierarchicalParents() vector~GNEHierarchicalElement*~
        +getHierarchicalChildren() vector~GNEHierarchicalElement*~
        +getParentEdges() vector~GNEEdge*~
        +getParentLanes() vector~GNELane*~
        +getParentJunctions() vector~GNEJunction*~
    }
    
    class GNEFrame {
        -myViewNet GNEViewNet*
        -myHeaderLabel FXLabel*
        -myContentFrame FXVerticalFrame*
        -myScrollWindowsContents vector~MFXGroupBoxModule*~
        +show() void
        +hide() void
        +getViewNet() GNEViewNet*
        +getModuleRect() Boundary
        +focusUpperElement() void
    }
    
    class GNEInspectorFrame {
        -myAttributesEditor GNEAttributesEditor*
        -myElementTree GNEElementTree*
        -myTemplateEditor TemplateEditor*
        -myOverlappedInspection GNEOverlappedInspection*
        +inspectElement(attributeCarrier) void
        +inspectMultisection(attributeCarriers) void
        +clearInspectedAC() void
        +getAttributesEditor() GNEAttributesEditor*
    }
    
    GUIGlObject <|-- GNEAttributeCarrier : inherits
    GNEAttributeCarrier <|-- GNEHierarchicalElement : inherits
    GNEFrame <|-- GNEInspectorFrame : inherits
```

Sources: [src/utils/gui/globjects/GUIGlObject.cpp], [src/netedit/elements/GNEAttributeCarrier.h], [src/netedit/frames/common/GNEInspectorFrame.cpp]

### GUIGlObject

`GUIGlObject` is the base class for all objects that can be rendered in the GUI. It provides:

- A unique ID system for objects
- Drawing functionality
- Popup menu creation
- Parameter window creation

Different types of objects (edges, lanes, junctions, vehicles, etc.) have their own object types, defined in the `GUIGlObjectType` enumeration.

Sources: [src/utils/gui/globjects/GUIGlObject.cpp], [src/utils/gui/globjects/GUIGlObjectTypes.h]

### Inspector Frame

The Inspector Frame is a central UI component in netedit. It displays and allows editing of the attributes of selected objects. It includes:

- Attribute editor
- Element tree for hierarchical objects
- Template editor for copying attributes
- Overlapped inspection for selecting objects at the same location

Sources: [src/netedit/frames/common/GNEInspectorFrame.cpp]

## Extension Points

SUMO provides several extension points for developers who want to add new functionality.

### Adding New Elements

To add a new element type to SUMO:

1. Define a new tag in `SUMOXMLDefinitions.h/.cpp`
2. Add tag properties in `GNETagPropertiesDatabase.cpp`
3. Create a new class inheriting from appropriate base classes
4. Implement required methods for attributes, rendering, etc.

```mermaid
flowchart TD
    A["1. Define XML Tag<br/>(SUMOXMLDefinitions.h)"] --> B["2. Add Tag Properties<br/>(GNETagPropertiesDatabase.cpp)"]
    B --> C["3. Create Element Class<br/>(Implement GNEAttributeCarrier)"]
    C --> D["4. Register in Factory<br/>(If applicable)"]
    D --> E["5. Add Drawing Code<br/>(If visible)"]
    E --> F["6. Update Documentation"]
```

Sources: [src/utils/xml/SUMOXMLDefinitions.h], [src/utils/xml/SUMOXMLDefinitions.cpp], [src/netedit/GNETagPropertiesDatabase.cpp]

### Custom Vehicle Models

To add a new vehicle behavior model:

1. For car-following models, create a class inheriting from `MSCFModel`
2. For lane-changing models, create a class inheriting from `MSAbstractLaneChangeModel`
3. Register the model in the appropriate factory system
4. Add model-specific parameters to `SUMOVTypeParameter`

Sources: [src/utils/vehicle/SUMOVTypeParameter.cpp], [data/xsd/routeTypes.xsd]

## Working with the Attribute System

The attribute system is a key extension point for adding properties to objects. Here's how to work with it:

```mermaid
flowchart TD
    A["Define Attribute<br/>(Add to SUMOXMLAttr enum)"] --> B["Add Tag Property<br/>(In GNETagPropertiesDatabase)"]
    B --> C["Add Attribute Property<br/>(GNEAttributeProperties)"]
    C --> D["Implement in AC Class<br/>(getAttribute, setAttribute, isValid)"]
    D --> E["Add XML Support<br/>(If applicable)"]
```

### Attribute Definition

Attributes are defined in the `SUMOXMLAttr` enumeration in `SUMOXMLDefinitions.h`. To add a new attribute:

1. Add a new enum value in `SUMOXMLAttr`
2. Add a string representation in `attrs[]` in `SUMOXMLDefinitions.cpp`
3. Add an attribute property to the appropriate tag(s) in `GNETagPropertiesDatabase.cpp`

The attribute property defines:
- Description
- Default value
- Validation rules (numerical, discrete, positive, etc.)
- Whether it's activatable or unique

Sources: [src/utils/xml/SUMOXMLDefinitions.h], [src/utils/xml/SUMOXMLDefinitions.cpp], [src/netedit/GNEAttributeProperties.cpp]

### Implementing in AttributeCarrier Classes

In your AttributeCarrier class, implement the key attribute methods:

```cpp
// Get attribute value as string
std::string
MyClass::getAttribute(SumoXMLAttr key) const {
    switch (key) {
        case MY_ATTRIBUTE:
            return toString(myValue);
        // ...other attributes
        default:
            throw InvalidArgument("Attribute not supported");
    }
}

// Set attribute from string value
void
MyClass::setAttribute(SumoXMLAttr key, const std::string& value, GNEUndoList* undoList) {
    switch (key) {
        case MY_ATTRIBUTE:
            undoList->begin(getTagProperty()->getGUIIcon(), "change " + getTagStr() + " attribute");
            setAttribute(key, value); // Non-undoable version
            undoList->end();
            break;
        // ...other attributes
        default:
            throw InvalidArgument("Attribute not supported");
    }
}

// Validate attribute value
bool
MyClass::isValid(SumoXMLAttr key, const std::string& value) {
    switch (key) {
        case MY_ATTRIBUTE:
            return canParse<MyType>(value);
        // ...other attributes
        default:
            throw InvalidArgument("Attribute not supported");
    }
}
```

Sources: [src/netedit/elements/GNEAttributeCarrier.cpp], [src/netedit/frames/GNEAttributesEditorRow.cpp]

## Building and Extending SUMO

SUMO uses CMake as its build system. The main configuration file is `CMakeLists.txt` in the root directory.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies<br/>(FOX, Xerces-C, etc.)"]
    B --> C["Run CMake<br/>cmake ."]
    C --> D["Build<br/>make -j"]
    D --> E["Run Tests<br/>make test"]
    E --> F["Install<br/>make install"]
```

### Key Build Options

CMake provides several options for configuring the build:

| Option | Description | Default |
|--------|-------------|---------|
| `PROFILING` | Enable output of profiling data | OFF |
| `COVERAGE` | Enable output of coverage data | OFF |
| `SUMO_UTILS` | Build shared library for utility functions | OFF |
| `FMI` | Generate FMI library for SUMO | ON |
| `NETEDIT` | Build netedit | ON |
| `ENABLE_PYTHON_BINDINGS` | Build Python bindings | ON |
| `ENABLE_JAVA_BINDINGS` | Build Java bindings | ON |
| `ENABLE_CS_BINDINGS` | Build C# bindings | ON |

You can set these options with `-D` when running CMake:

```
cmake -DPROFILING=ON -DNETEDIT=ON .
```

Sources: [CMakeLists.txt], [src/config.h.cmake]

### Dependencies

SUMO has several dependencies:

- FOX toolkit (for GUI)
- Xerces-C++ (for XML parsing)
- Proj (for coordinate transformations)
- Optional:
  - Python (for scripting and tools)
  - JuPedSim (for pedestrian simulation)
  - Googletest (for unit testing)

Sources: [CMakeLists.txt]

## Contributing to SUMO

When contributing to SUMO, follow these guidelines:

1. **Code Style**: Follow the existing code style with proper indentation and naming conventions.
2. **Documentation**: Document your changes in the code and update the ChangeLog.
3. **Testing**: Add tests for new functionality.
4. **License**: Ensure your contributions comply with the Eclipse Public License 2.0.

The development process typically involves:
1. Fork the repository
2. Create a feature branch
3. Make changes
4. Run tests
5. Submit a pull request

Sources: [docs/web/docs/ChangeLog.md]

## Common Development Tasks

### Adding a New Vehicle Type Parameter

To add a new vehicle type parameter:

1. Add the attribute to `SUMOXMLAttr` in `SUMOXMLDefinitions.h`
2. Add the string representation in `SUMOXMLDefinitions.cpp`
3. Add the attribute to `SUMOVTypeParameter` in `SUMOVTypeParameter.h`
4. Update the setter/getter methods in `SUMOVTypeParameter.cpp`
5. Add the attribute to the XML schema in `data/xsd/routeTypes.xsd`
6. If needed, add a tag property in `GNETagPropertiesDatabase.cpp`

Sources: [src/utils/vehicle/SUMOVTypeParameter.h], [src/utils/vehicle/SUMOVTypeParameter.cpp], [data/xsd/routeTypes.xsd]

### Debugging Tips

1. **Use FOX Debug Mode**: Enable FOX_DEBUG for GUI debugging.
2. **Verbose Output**: Use the --verbose option for detailed output.
3. **Debug Builds**: Build with CMAKE_BUILD_TYPE=Debug for debugging symbols.
4. **TraceFile Generation**: Use --traceFile for recording TraCI commands.

```cpp
// Example of adding debug output
WRITE_DEBUG("Processing element: " + getID());
```

Sources: [src/config.h.cmake]

## Summary

This Developer Guide provides an overview of SUMO's architecture and key components. By understanding the attribute system, vehicle model, GUI framework, and extension points, developers can effectively modify and extend SUMO for their needs.

Successful development with SUMO requires understanding how these components interact and following the established design patterns for consistency and compatibility.