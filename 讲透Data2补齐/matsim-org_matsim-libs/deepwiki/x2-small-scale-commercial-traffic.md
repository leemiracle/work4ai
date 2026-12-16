<!-- source: DeepWiki mcp.deepwiki.com · repo matsim-org/matsim-libs · extra page Small-Scale Commercial Traffic · fetched 2026-11-24 -->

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

