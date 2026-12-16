<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 9 Commercial Module · fetched 2026-11-22 -->

# Commercial Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GldEditor/GldEditor.vcproj](GldEditor/GldEditor.vcproj)
- [GldEditor/GldEditorDoc.cpp](GldEditor/GldEditorDoc.cpp)
- [GldEditor/GldEditorView.cpp](GldEditor/GldEditorView.cpp)
- [GldEditor/GldEditorView.h](GldEditor/GldEditorView.h)
- [GldEditor/LeftView.cpp](GldEditor/LeftView.cpp)
- [commercial/hvac.cpp](commercial/hvac.cpp)
- [commercial/init.cpp](commercial/init.cpp)
- [commercial/multizone.cpp](commercial/multizone.cpp)
- [commercial/office.cpp](commercial/office.cpp)
- [commercial/office.h](commercial/office.h)

</details>



The Commercial Module in GridLAB-D provides simulation capabilities for commercial buildings, focusing on thermal modeling, HVAC systems, and electrical loads. This module implements a single-zone equivalent thermal parameter (ETP) model to simulate the thermal behavior of commercial office spaces and their energy consumption patterns.

For residential building simulation, see the [Residential Module](#3).

## Overview

The Commercial Module implements a physics-based model for commercial buildings that captures thermal dynamics, HVAC operation, and electrical loads. The primary class in this module is `office`, which represents a single-zone commercial office space with associated thermal properties, HVAC systems, lighting, and plug loads.

```mermaid
graph TD
    subgraph "Commercial Module"
        OFFICE["office"]
        MULTIZONE["multizone"]
        HVAC["hvac"]
        
        subgraph "Office Components"
            ZONE["ZONEDATA"]
            ENDUSE["ENDUSE"]
            HVACCOMP["HVAC"]
            LIGHTS["LIGHTS"]
            PLUGS["PLUGS"]
            CONDITIONS["CONDITIONS"]
            CONTROLS["CONTROLS"]
        end
        
        OFFICE --> ZONE
        ZONE --> ENDUSE
        ZONE --> HVACCOMP
        ZONE --> LIGHTS
        ZONE --> PLUGS
        ZONE --> CONDITIONS
        ZONE --> CONTROLS
        
        MULTIZONE --> OFFICE
    end
    
    subgraph "External Interfaces"
        CLIMATE["Climate Module"]
        POWERFLOW["Powerflow Module"]
    end
    
    CLIMATE --> CONDITIONS
    OFFICE --> POWERFLOW
```

Sources: [commercial/office.h:1-171](), [commercial/office.cpp:1-844](), [commercial/multizone.cpp:1-187]()

## Thermal Model

The Commercial Module uses a second-order equivalent thermal parameter (ETP) model to simulate the thermal behavior of a commercial building. This model represents the building as two thermal masses: the indoor air and the building's internal mass (furniture, interior walls, etc.).

### Mathematical Foundation

The thermal model is based on first-order ordinary differential equations (ODEs):

```mermaid
graph LR
    subgraph "Thermal Model"
        AIR["Indoor Air\nTemperature (Ti)"]
        MASS["Building Mass\nTemperature (Tm)"]
        OUTDOOR["Outdoor\nTemperature (To)"]
        
        QHVAC["HVAC Heat (Qh)"]
        QINTERNAL["Internal Gains (Qi)"]
        QSOLAR["Solar Gains (Qs)"]
        QZONE["Multizone Heat (Qz)"]
        
        OUTDOOR -- "Ua" --> AIR
        AIR -- "Um" --> MASS
        MASS -- "Um" --> AIR
        
        QHVAC --> AIR
        QINTERNAL --> AIR
        QSOLAR --> AIR
        QZONE --> AIR
    end
```

The governing equations for this model are:

- Air temperature: dTi/dt = (1/Ca) × [Um×(Tm-Ti) - Ua×(Ti-To) + Qh + Qi + Qs + Qz]
- Mass temperature: dTm/dt = (Um/Cm) × (Ti-Tm)

Where:
- Ti = indoor air temperature
- Tm = mass temperature
- To = outdoor temperature
- Ua = building envelope UA value (heat transfer coefficient × area)
- Um = internal mass UA value
- Ca = air heat capacity
- Cm = mass heat capacity
- Qh = HVAC heat gain/loss
- Qi = internal heat gains (lights, plugs, people)
- Qs = solar heat gains
- Qz = heat transfer with other zones

Sources: [commercial/office.cpp:7-64](), [commercial/office.cpp:446-583]()

## Office Class

The `office` class is the primary class in the Commercial Module, representing a single-zone commercial office space.

### Properties

The office class has numerous properties organized into several categories:

1. **Design Parameters**:
   - `floor_area` - Floor area in square feet
   - `floor_height` - Floor-to-ceiling height in feet
   - `exterior_ua` - Exterior wall UA value in BTU/°F/h
   - `interior_ua` - Interior mass UA value in BTU/°F/h
   - `interior_mass` - Interior mass heat capacity in BTU/°F
   - `glazing` - Window areas by orientation in square feet
   - `glazing.coefficient` - Solar heat gain coefficient

2. **Thermal State**:
   - `air_temperature` - Indoor air temperature in °F
   - `mass_temperature` - Mass temperature in °F
   - `temperature_change` - Rate of temperature change in °F/h
   - `outdoor_temperature` - Outdoor temperature in °F

3. **HVAC System**:
   - `hvac_mode` - Operating mode (HEAT, AUX, COOL, ECON, VENT, OFF)
   - `hvac.cooling.capacity` - Cooling capacity in BTU/h
   - `hvac.heating.capacity` - Heating capacity in BTU/h
   - `hvac.cooling.cop` - Cooling coefficient of performance
   - `hvac.heating.cop` - Heating coefficient of performance

4. **Electrical Loads**:
   - `lights.capacity` - Lighting capacity in kW
   - `lights.fraction` - Fraction of lighting capacity in use
   - `plugs.capacity` - Plug load capacity in kW
   - `plugs.fraction` - Fraction of plug load capacity in use

5. **Controls**:
   - `cooling_setpoint` - Cooling setpoint in °F
   - `heating_setpoint` - Heating setpoint in °F
   - `thermostat_deadband` - Thermostat deadband in °F
   - `control.ventilation_fraction` - Ventilation rate as fraction of maximum

6. **End-use Data**:
   - `demand` - Total electrical demand in kW
   - `total_load` - Total electrical load in kW
   - `energy` - Total energy consumption in kWh
   - `power_factor` - Power factor of total load

Sources: [commercial/office.h:17-127](), [commercial/office.cpp:103-203]()

### Initialization and Default Values

The `office` class initializes with default values for various parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Floor Area | 10,000 sq ft | Default commercial office size |
| Floor Height | 9 ft | Default ceiling height |
| Interior Mass | 40,000 BTU/°F | Thermal mass of interior elements |
| Interior UA | 1 BTU/°F/h | Heat transfer coefficient for interior mass |
| Exterior UA | 0.375 BTU/°F/h | Heat transfer coefficient for building envelope |
| Cooling Design Temp | 93°F | Design temperature for cooling system sizing |
| Heating Design Temp | -6°F | Design temperature for heating system sizing |
| Minimum ACH | 1.5 | Minimum air changes per hour |
| Heating Setpoint | 70°F | Default heating setpoint |
| Cooling Setpoint | 75°F | Default cooling setpoint |
| Setpoint Deadband | 1°F | Default thermostat deadband |

The HVAC system is automatically sized based on these parameters and the design conditions.

Sources: [commercial/office.cpp:323-419]()

## HVAC System

The HVAC system in the Commercial Module operates in several modes and is modeled with varying efficiency based on outdoor temperature.

### Operating Modes

```mermaid
stateDiagram-v2
    [*] --> OFF
    
    OFF --> HEAT: Ti <= TheatOn
    OFF --> COOL: Ti >= TcoolOn
    
    HEAT --> OFF: Ti >= TheatOff
    HEAT --> AUX: Ti <= Taux
    
    AUX --> HEAT: Ti > Taux
    
    COOL --> OFF: Ti <= TcoolOff
    COOL --> ECON: Tout < Tecon
    
    ECON --> COOL: Tout >= Tecon
    ECON --> OFF: Ti <= TcoolOff
    
    state VENT {
        [*] --> VENT_ACTIVE: Occupied
        VENT_ACTIVE --> [*]: Unoccupied
    }
    
    OFF --> VENT: Occupied
    VENT --> OFF: Unoccupied
    VENT --> HEAT: Ti <= TheatOn
    VENT --> COOL: Ti >= TcoolOn
```

Where:
- `Ti` = Indoor air temperature
- `Tout` = Outdoor temperature
- `TheatOn` = Heating activation temperature (setpoint - deadband)
- `TheatOff` = Heating deactivation temperature (setpoint + deadband)
- `TcoolOn` = Cooling activation temperature (setpoint + deadband)
- `TcoolOff` = Cooling deactivation temperature (setpoint - deadband)
- `Taux` = Auxiliary heating activation temperature
- `Tecon` = Economizer activation temperature

Sources: [commercial/office.h:33-40](), [commercial/office.cpp:696-779](), [commercial/office.cpp:781-842]()

### HVAC Performance

The HVAC system's performance varies with outdoor temperature:

1. **Heating Mode**:
   - Capacity decreases as outdoor temperature decreases
   - COP varies linearly with outdoor temperature
   - Auxiliary heating has fixed COP of 1.0

2. **Cooling Mode**:
   - Capacity decreases as outdoor temperature increases
   - COP decreases as outdoor temperature increases

3. **Economizer Mode**:
   - Uses outdoor air for cooling when temperature is below cutoff
   - Ventilation rate varies based on cooling demand

Sources: [commercial/office.cpp:696-779]()

## Electrical Loads

The Commercial Module models three types of electrical loads:

1. **HVAC Loads**:
   - Power consumption based on heating/cooling capacity and COP
   - Fan power added when ventilation is active

2. **Lighting Loads**:
   - Capacity specified in kW
   - Actual power consumption based on fraction in use
   - Heat gain from lights contributes to internal heat gains

3. **Plug Loads**:
   - Capacity specified in kW
   - Actual power consumption based on fraction in use
   - Heat gain from equipment contributes to internal heat gains

All loads include power factor, energy consumption tracking, and heat gain calculations.

Sources: [commercial/office.cpp:663-693](), [commercial/office.h:17-27]()

## Occupancy and Scheduling

The Commercial Module includes an occupancy scheduling system that affects HVAC operation and internal gains.

### Schedule Syntax

Occupancy schedules use a simple syntax:
```
DAYS HOURS; DAYS HOURS; ...
```

Where:
- `DAYS` is a range of day numbers (0=Sunday, 1=Monday, ..., 7=Holiday)
- `HOURS` is a range of hours (0=midnight to 1am, etc.)

Example: `1-5 8-17` means Monday through Friday, 8am to 5pm

The occupancy state affects:
- Ventilation requirements
- HVAC operating mode
- Internal heat gains

Sources: [commercial/office.cpp:238-320](), [commercial/office.cpp:434-448]()

## Multizone Modeling

The `multizone` class enables heat transfer between multiple office objects, allowing for more complex building simulations.

```mermaid
graph LR
    OFFICE1["office (zone 1)"]
    OFFICE2["office (zone 2)"]
    MULTIZONE["multizone"]
    
    OFFICE1 -- "from" --> MULTIZONE
    MULTIZONE -- "to" --> OFFICE2
    
    MULTIZONE -- "ua" --> HEAT["Heat Transfer"]
    HEAT --> OFFICE1
    HEAT --> OFFICE2
```

The multizone object calculates heat transfer between zones based on:
- Temperature difference between zones
- UA value of the connection
- Rate of temperature change in each zone

Sources: [commercial/multizone.cpp:1-187]()

## Integration with Other Modules

The Commercial Module integrates with other GridLAB-D modules:

1. **Climate Module**:
   - Provides outdoor temperature, humidity, and solar radiation data
   - Used for thermal calculations and HVAC performance

2. **Powerflow Module**:
   - Receives electrical load information from the commercial building
   - Enables analysis of building impacts on the distribution system

Sources: [commercial/office.cpp:377-390](), [commercial/office.cpp:432-433]()

## Simulation Process

The simulation process for the Commercial Module follows these steps:

```mermaid
sequenceDiagram
    participant Core as GridLAB-D Core
    participant Office as office object
    participant Climate as Climate Module
    participant Powerflow as Powerflow Module
    
    Core->>Office: create()
    Core->>Office: init()
    
    loop Simulation
        Core->>Office: presync()
        Office->>Climate: Get weather data
        Office->>Office: Update occupancy
        
        Core->>Office: sync()
        Office->>Office: Update lighting loads
        Office->>Office: Update plug loads
        Office->>Office: Calculate thermal dynamics
        Office->>Office: Update HVAC operation
        Office->>Office: Calculate electrical loads
        Office->>Powerflow: Report electrical loads
        
        Core->>Office: plc()
        Office->>Office: Update control setpoints
        Office->>Office: Determine HVAC mode
    end
```

The simulation uses a second-order ODE solver to calculate the thermal response of the building over time. The solver determines the next event time based on when the system will reach a state change (e.g., HVAC mode change).

Sources: [commercial/office.cpp:422-651](), [commercial/office.cpp:781-842]()

## Usage Example

A typical usage of the Commercial Module involves defining an office object with appropriate parameters and connecting it to climate data:

```
module commercial;
module climate;

object climate {
    name weather;
    tmyfile "CA-San_Francisco.tmy3";
}

object office {
    floor_area 50000 sf;
    floor_height 12 ft;
    exterior_ua 5000 Btu/degF/h;
    interior_ua 2000 Btu/degF/h;
    interior_mass 100000 Btu/degF;
    
    cooling_setpoint 74.0;
    heating_setpoint 70.0;
    thermostat_deadband 1.0;
    
    lights.capacity 50 kW;
    lights.fraction 0.8;
    
    plugs.capacity 75 kW;
    plugs.fraction 0.5;
    
    schedule "1-5 8-18";
}
```

This example creates a 50,000 square foot office building with specified thermal properties, setpoints, and electrical loads. The building is occupied Monday through Friday from 8am to 6pm.

Sources: [commercial/office.cpp:103-203](), [commercial/office.cpp:323-419]()

## Limitations and Considerations

When using the Commercial Module, consider these limitations:

1. **Single-Zone Model**: Each `office` object represents a single thermal zone. Complex buildings require multiple objects connected with `multizone`.

2. **Simplified HVAC**: The HVAC model is simplified and does not include detailed equipment models or air distribution systems.

3. **Default Parameters**: Many parameters have default values that may need adjustment for specific building types or climates.

4. **Thermal Warnings**: The module generates warnings for temperature excursions and undersized equipment, which should be monitored.

Sources: [commercial/office.cpp:486-625]()

## Implementation Details

The Commercial Module is implemented in C++ and follows the GridLAB-D module architecture. Key implementation files include:

- `commercial/office.h` - Header file defining the office class and related structures
- `commercial/office.cpp` - Implementation of the office class
- `commercial/multizone.cpp` - Implementation of the multizone class
- `commercial/init.cpp` - Module initialization

The module uses a combination of explicit and implicit methods to solve the thermal equations, with adaptive time steps based on the rate of temperature change and upcoming events.

Sources: [commercial/office.cpp:1-844](), [commercial/office.h:1-171](), [commercial/multizone.cpp:1-187](), [commercial/init.cpp:1-42]()