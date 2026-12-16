<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 3 Residential Module · fetched 2026-11-22 -->

# Residential Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [residential/autotest/data_hpwh_temp.csv](residential/autotest/data_hpwh_temp.csv)
- [residential/autotest/test_commercial_meters.glm](residential/autotest/test_commercial_meters.glm)
- [residential/autotest/test_external_voltage.glm](residential/autotest/test_external_voltage.glm)
- [residential/autotest/test_heatpump_waterheater.glm](residential/autotest/test_heatpump_waterheater.glm)
- [residential/clotheswasher.cpp](residential/clotheswasher.cpp)
- [residential/dishwasher.cpp](residential/dishwasher.cpp)
- [residential/dryer.cpp](residential/dryer.cpp)
- [residential/evcharger.cpp](residential/evcharger.cpp)
- [residential/freezer.cpp](residential/freezer.cpp)
- [residential/house_a.cpp](residential/house_a.cpp)
- [residential/house_a.h](residential/house_a.h)
- [residential/house_e.cpp](residential/house_e.cpp)
- [residential/house_e.h](residential/house_e.h)
- [residential/init.cpp](residential/init.cpp)
- [residential/lights.cpp](residential/lights.cpp)
- [residential/microwave.cpp](residential/microwave.cpp)
- [residential/occupantload.cpp](residential/occupantload.cpp)
- [residential/plugload.cpp](residential/plugload.cpp)
- [residential/range.cpp](residential/range.cpp)
- [residential/refrigerator.cpp](residential/refrigerator.cpp)
- [residential/residential.h](residential/residential.h)
- [residential/residential.vcproj](residential/residential.vcproj)
- [residential/waterheater.cpp](residential/waterheater.cpp)
- [residential/waterheater.h](residential/waterheater.h)
- [residential/zipload.cpp](residential/zipload.cpp)
- [residential/zipload.h](residential/zipload.h)

</details>



The Residential Module in GridLAB-D provides a comprehensive framework for modeling residential buildings and their associated electrical loads. This module simulates various household appliances, HVAC systems, and other residential end-uses to accurately represent residential energy consumption patterns and their impact on the power distribution system.

This page focuses on the core components and functionality of the residential module, including the house model, appliance models, and how they interact with each other and the power system. For information about specific power flow calculations, see [Power Flow Module](#2).

## Overview

The Residential Module consists of several key components:

1. **House Model** - Simulates the thermal characteristics of residential buildings
2. **End-Use Appliances** - Models specific appliances like water heaters, refrigerators, and HVAC systems
3. **Load Profiles** - Represents typical usage patterns for residential loads
4. **Thermal Models** - Calculates heating and cooling requirements based on building characteristics

These components work together to create a realistic representation of residential energy consumption that responds to environmental conditions, occupant behavior, and grid conditions.

Sources: [residential/house_e.h:1-524](), [residential/house_e.cpp:1-559](), [residential/init.cpp:1-100]()

## Module Architecture

```mermaid
graph TD
    subgraph "Residential Module Core"
        ResidentialEnduse["residential_enduse"]
        HouseE["house_e"]
        ImplicitEnduses["implicit_enduses"]
    end
    
    subgraph "Appliance Models"
        WaterHeater["waterheater"]
        Lights["lights"]
        Refrigerator["refrigerator"]
        Freezer["freezer"]
        Microwave["microwave"]
        Range["range"]
        Dryer["dryer"]
        ClothesWasher["clotheswasher"]
        DishWasher["dishwasher"]
        PlugLoad["plugload"]
        ZIPload["zipload"]
        EVCharger["evcharger"]
    end
    
    subgraph "External Interfaces"
        Climate["climate"]
        PowerFlow["powerflow"]
        TripMeter["triplex_meter"]
    end
    
    ResidentialEnduse --> HouseE
    ResidentialEnduse --> WaterHeater
    ResidentialEnduse --> Lights
    ResidentialEnduse --> Refrigerator
    ResidentialEnduse --> Freezer
    ResidentialEnduse --> Microwave
    ResidentialEnduse --> Range
    ResidentialEnduse --> Dryer
    ResidentialEnduse --> ClothesWasher
    ResidentialEnduse --> DishWasher
    ResidentialEnduse --> PlugLoad
    ResidentialEnduse --> ZIPload
    ResidentialEnduse --> EVCharger
    
    HouseE --> ImplicitEnduses
    HouseE --> Climate
    HouseE --> TripMeter
    TripMeter --> PowerFlow
```

Sources: [residential/init.cpp:39-80](), [residential/house_e.h:68-520](), [residential/residential_enduse.h:1-100]()

## Core Classes

### Residential Enduse

The `residential_enduse` class serves as the base class for all residential loads. It provides common functionality for power consumption, voltage sensitivity, and thermal characteristics.

Key properties:
- Power consumption (real and reactive)
- Power factor
- Heat gain fraction
- Voltage sensitivity (ZIP coefficients)
- Circuit connection information

Sources: [residential/residential_enduse.h:1-100](), [residential/residential_enduse.cpp:1-100]()

### House Model

The `house_e` class is the primary building model in the residential module. It simulates the thermal behavior of a residential building and serves as a container for various end-use loads.

```mermaid
graph TD
    subgraph "house_e Class"
        ThermalModel["Thermal Model"]
        Panel["Electrical Panel"]
        HVAC["HVAC System"]
        ImplicitEnduses["Implicit Enduses"]
        ExplicitEnduses["Explicit Enduses"]
    end
    
    subgraph "External Inputs"
        Weather["Weather Data"]
        Voltage["Grid Voltage"]
    end
    
    subgraph "Thermal Calculations"
        EnvelopeUA["Envelope UA"]
        AirchangeUA["Airchange UA"]
        SolarGain["Solar Gain"]
        InternalGain["Internal Gain"]
        HVACGain["HVAC Gain"]
    end
    
    Weather --> ThermalModel
    Voltage --> Panel
    
    ThermalModel --> EnvelopeUA
    ThermalModel --> AirchangeUA
    ThermalModel --> SolarGain
    ThermalModel --> InternalGain
    ThermalModel --> HVACGain
    
    Panel --> HVAC
    Panel --> ImplicitEnduses
    Panel --> ExplicitEnduses
    
    HVAC --> HVACGain
    ImplicitEnduses --> InternalGain
    ExplicitEnduses --> InternalGain
```

Key features:
- Equivalent Thermal Parameter (ETP) model for thermal calculations
- Electrical panel with circuit breakers
- HVAC system with various heating/cooling modes
- Support for implicit and explicit end-uses
- Integration with climate data

Sources: [residential/house_e.h:68-520](), [residential/house_e.cpp:1-559]()

## Thermal Model

The house thermal model uses the Equivalent Thermal Parameter (ETP) approach to simulate the thermal behavior of residential buildings. This model considers:

1. Conduction through exterior walls, roof, and fenestration
2. Air infiltration
3. Solar radiation
4. Internal gains from occupants, lighting, and appliances

The ETP model solves for air temperature and mass temperature simultaneously:

```
dTair/dt = (UAenv * (Tout - Tair) + UAm * (Tm - Tair) + Qgain) / Ca
dTm/dt = (UAm * (Tair - Tm)) / Cm
```

Where:
- Tair = Air temperature
- Tm = Mass temperature
- Tout = Outdoor temperature
- UAenv = Envelope UA value
- UAm = Mass-air heat transfer coefficient
- Qgain = Heat gains (solar, internal, HVAC)
- Ca = Air heat capacity
- Cm = Mass heat capacity

Sources: [residential/house_e.cpp:32-81](), [residential/house_e.cpp:400-487]()

## Appliance Models

The residential module includes models for various household appliances. Each appliance inherits from the `residential_enduse` class and implements specific behavior.

### Water Heater

The water heater model simulates a residential electric or gas water heater. It can use one of several modeling approaches:

1. **One-Node Model** - Treats the tank as a single thermal mass
2. **Two-Node Model** - Models the tank with separate hot and cold water layers
3. **Multi-Layer Model** - Divides the tank into multiple thermal layers for more accurate modeling

```mermaid
graph TD
    subgraph "waterheater Class"
        TankModel["Tank Model"]
        HeatingElement["Heating Element"]
        Thermostat["Thermostat"]
        WaterDraw["Water Draw"]
    end
    
    subgraph "Tank Models"
        OneNode["ONENODE"]
        TwoNode["TWONODE"]
        MultiLayer["MULTILAYER"]
    end
    
    subgraph "Heat Sources"
        Electric["ELECTRIC"]
        GasHeat["GASHEAT"]
        HeatPump["HEAT_PUMP"]
    end
    
    TankModel --> OneNode
    TankModel --> TwoNode
    TankModel --> MultiLayer
    
    HeatingElement --> Electric
    HeatingElement --> GasHeat
    HeatingElement --> HeatPump
    
    Thermostat --> HeatingElement
    WaterDraw --> TankModel
```

Key features:
- Multiple tank models with varying complexity
- Support for electric, gas, and heat pump water heaters
- Thermostatic control
- Water draw profiles
- Heat loss to environment

Sources: [residential/waterheater.h:172-442](), [residential/waterheater.cpp:81-167]()

### HVAC System

The HVAC system is integrated into the house model and provides heating and cooling to maintain the indoor temperature within the thermostat setpoints.

Key features:
- Multiple system types (gas, electric, heat pump)
- Thermostatic control with deadband
- Capacity and COP adjustments based on outdoor temperature
- Fan modeling
- Auxiliary heating for heat pumps

Sources: [residential/house_e.cpp:297-373](), [residential/house_e.h:236-268]()

### Other Appliances

The residential module includes models for various other appliances:

| Appliance | Description | Key Features |
|-----------|-------------|--------------|
| Lights | Lighting loads | Multiple types (incandescent, fluorescent, CFL, SSL) |
| Refrigerator | Refrigerator with freezer | Thermostatic control, defrost cycles |
| Freezer | Standalone freezer | Thermostatic control |
| Range | Electric or gas range | Cooking cycles, thermal model |
| Microwave | Microwave oven | Duty cycle operation |
| Clothes Washer | Clothes washing machine | Multi-state operation, water usage |
| Dryer | Clothes dryer | Heating element, motor model |
| Dishwasher | Dishwashing machine | Multi-state operation, water usage |
| Plug Load | Miscellaneous plug loads | ZIP load model |
| ZIP Load | Generic ZIP load | Adjustable Z, I, P components |
| EV Charger | Electric vehicle charger | Charging profiles, vehicle state model |

Sources: [residential/lights.cpp:29-90](), [residential/refrigerator.cpp:62-167](), [residential/freezer.cpp:62-166](), [residential/range.cpp:25-71](), [residential/microwave.cpp:23-56](), [residential/clotheswasher.cpp:31-47](), [residential/dryer.cpp:32-96](), [residential/dishwasher.cpp:20-39](), [residential/plugload.cpp:23-67](), [residential/zipload.cpp:31-86](), [residential/evcharger.cpp:1-33]()

## Implicit Enduses

The house model can include implicit enduses, which are loads that are automatically created based on statistical data rather than explicitly modeled. These enduses represent background loads like small appliances, entertainment systems, and other miscellaneous loads.

```mermaid
flowchart TD
    subgraph "Implicit Enduse System"
        House["house_e"]
        ImplicitEnduses["implicit_enduses_active"]
        EnduseSources["implicit_enduse_source"]
        
        subgraph "Available Sources"
            ELCAP1990["ELCAP1990"]
            ELCAP2010["ELCAP2010"]
            RBSA2014["RBSA2014"]
        end
        
        subgraph "Available Enduses"
            Lights["LIGHTS"]
            Plugs["PLUGS"]
            Occupancy["OCCUPANCY"]
            Dishwasher["DISHWASHER"]
            Microwave["MICROWAVE"]
            Freezer["FREEZER"]
            Refrigerator["REFRIGERATOR"]
            Range["RANGE"]
            EVCharger["EVCHARGER"]
            WaterHeater["WATERHEATER"]
            ClothesWasher["CLOTHESWASHER"]
            Dryer["DRYER"]
        end
    end
    
    House --> ImplicitEnduses
    ImplicitEnduses --> Lights
    ImplicitEnduses --> Plugs
    ImplicitEnduses --> Occupancy
    ImplicitEnduses --> Dishwasher
    ImplicitEnduses --> Microwave
    ImplicitEnduses --> Freezer
    ImplicitEnduses --> Refrigerator
    ImplicitEnduses --> Range
    ImplicitEnduses --> EVCharger
    ImplicitEnduses --> WaterHeater
    ImplicitEnduses --> ClothesWasher
    ImplicitEnduses --> Dryer
    
    EnduseSources --> ELCAP1990
    EnduseSources --> ELCAP2010
    EnduseSources --> RBSA2014
```

The implicit enduses are configured using global variables:
- `residential::implicit_enduses` - Set of active implicit enduses
- `residential::implicit_enduse_source` - Data source for implicit enduse profiles

Sources: [residential/house_e.cpp:516-535](), [residential/house_e.h:73-76](), [residential/house_e.cpp:161-164]()

## Electrical Panel

The house model includes an electrical panel that connects the house to the power system and distributes power to the various end-uses. The panel supports:

- 120V/240V split-phase service
- Circuit breakers with overcurrent protection
- Automatic reclosing of tripped breakers
- Voltage-dependent load models

```mermaid
graph TD
    subgraph "Electrical Panel"
        Panel["Panel"]
        Circuit1["Circuit 1-3 (120V)"]
        Circuit2["Circuit 2-3 (120V)"]
        Circuit12["Circuit 1-2 (240V)"]
    end
    
    subgraph "Power System"
        TripMeter["triplex_meter"]
        Line1["Line 1"]
        Line2["Line 2"]
        LineN["Line N"]
    end
    
    subgraph "End-Uses"
        HVAC["HVAC (240V)"]
        WaterHeater["Water Heater (240V)"]
        Range["Range (240V)"]
        Dryer["Dryer (240V)"]
        Lights["Lights (120V)"]
        Plugs["Plug Loads (120V)"]
    end
    
    TripMeter --> Line1
    TripMeter --> Line2
    TripMeter --> LineN
    
    Line1 --> Panel
    Line2 --> Panel
    LineN --> Panel
    
    Panel --> Circuit1
    Panel --> Circuit2
    Panel --> Circuit12
    
    Circuit12 --> HVAC
    Circuit12 --> WaterHeater
    Circuit12 --> Range
    Circuit12 --> Dryer
    
    Circuit1 --> Lights
    Circuit2 --> Plugs
```

Sources: [residential/house_e.cpp:12-30](), [residential/house_e.h:71-72]()

## Integration with Other Modules

### Climate Integration

The residential module integrates with the climate module to obtain weather data for thermal calculations:

- Outdoor temperature
- Relative humidity
- Solar radiation

This data is used to calculate:
- Envelope heat transfer
- Solar gains
- HVAC performance adjustments

Sources: [residential/house_e.cpp:467-471](), [residential/house_e.h:467-476]()

### Power Flow Integration

The residential module integrates with the power flow module through:

- Triplex meters for residential service connections
- Voltage-dependent load models
- Circuit breaker models for protection

This integration allows the residential loads to respond to grid conditions such as voltage variations.

Sources: [residential/house_e.cpp:492-506](), [residential/house_e.h:432-454]()

## Usage Examples

### Creating a Basic House

```
object house_e {
    floor_area 2000;
    ceiling_height 8;
    thermal_integrity_level NORMAL;
    heating_setpoint 70;
    cooling_setpoint 75;
    air_temperature 72;
    mass_temperature 72;
}
```

### Adding Appliances

```
object waterheater {
    parent house_1;
    tank_volume 50;
    tank_setpoint 120;
    location INSIDE;
    heat_mode ELECTRIC;
}

object refrigerator {
    parent house_1;
    size 25;
    rated_capacity 800;
}
```

## Conclusion

The Residential Module in GridLAB-D provides a comprehensive framework for modeling residential buildings and their associated electrical loads. By combining detailed thermal models with realistic appliance models, it enables accurate simulation of residential energy consumption patterns and their impact on the power distribution system.

The module's modular design allows for flexible configuration of houses and appliances, making it suitable for a wide range of simulation scenarios, from individual building performance to large-scale distribution system analysis.

---

