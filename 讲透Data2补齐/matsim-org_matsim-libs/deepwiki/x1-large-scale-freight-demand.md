<!-- source: DeepWiki mcp.deepwiki.com · repo matsim-org/matsim-libs · extra page Large-Scale Freight Demand · fetched 2026-11-24 -->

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

