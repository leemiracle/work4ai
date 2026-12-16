<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 8 Climate Module · fetched 2026-11-22 -->

# Climate Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [climate/autotest/test_csvreader_elev.glm](climate/autotest/test_csvreader_elev.glm)
- [climate/autotest/weather_elev.csv](climate/autotest/weather_elev.csv)
- [climate/climate.cpp](climate/climate.cpp)
- [climate/climate.h](climate/climate.h)
- [climate/csv_reader.cpp](climate/csv_reader.cpp)
- [climate/csv_reader.h](climate/csv_reader.h)
- [climate/init.cpp](climate/init.cpp)
- [climate/solar_angles.h](climate/solar_angles.h)
- [climate/weather.cpp](climate/weather.cpp)
- [climate/weather.h](climate/weather.h)
- [climate/weather_reader.cpp](climate/weather_reader.cpp)
- [climate/weather_reader.h](climate/weather_reader.h)

</details>



The Climate Module in GridLAB-D provides weather data and solar calculations for power distribution simulations. It handles weather data input from various sources, calculates solar radiation on different surfaces, and supports cloud modeling for more realistic solar generation scenarios.

## Purpose and Scope

This document describes the Climate Module's architecture, components, and functionality. It covers:
- Weather data sources and formats (TMY2, TMY3, CSV)
- Solar position and radiation calculations
- Cloud modeling capabilities
- Integration with other GridLAB-D modules

For information about how the Climate Module interacts with the Residential Module, see [Residential Module](#3).

## Architecture Overview

The Climate Module consists of several key components that work together to provide weather data and solar calculations to other modules in GridLAB-D.

```mermaid
graph TD
    subgraph "Climate Module"
        Climate["climate class"]
        TMY2["tmy2_reader"]
        CSV["csv_reader"]
        Weather["weather class"]
        SolarAngles["SolarAngles"]
        CloudModel["Cloud Model"]
    end

    subgraph "External Interfaces"
        PowerFlow["Powerflow Module"]
        Residential["Residential Module"]
        Generators["Generators Module"]
    end

    Climate --> TMY2
    Climate --> CSV
    Climate --> SolarAngles
    Climate --> CloudModel
    CSV --> Weather
    
    Climate --> PowerFlow
    Climate --> Residential
    Climate --> Generators
    
    TMY2 -.-> Climate
    CSV -.-> Climate
    SolarAngles -.-> Climate
```

Sources: [climate/climate.h:9-272](), [climate/climate.cpp:514-972]()

## Core Components

### Climate Class

The `climate` class is the primary interface for the module. It manages weather data, calculates solar radiation, and provides weather information to other modules.

Key properties include:
- Temperature, humidity, pressure
- Solar radiation (direct, diffuse, global)
- Wind speed and direction
- Cloud model parameters

Key methods include:
- Solar radiation calculations
- Weather data retrieval
- Cloud pattern generation and application

```mermaid
classDiagram
    class climate {
        +double temperature
        +double humidity
        +double solar_flux[9]
        +double solar_direct
        +double solar_diffuse
        +double solar_global
        +double wind_speed
        +double wind_dir
        +double pressure
        +double rainfall
        +double snowdepth
        +char32 city
        +char1024 tmyfile
        +int create()
        +int init(OBJECT *parent)
        +TIMESTAMP presync(TIMESTAMP t0)
        +int get_solar_for_location()
    }
```

Sources: [climate/climate.h:179-272](), [climate/climate.cpp:514-972]()

### Weather Data Sources

The Climate Module supports multiple weather data sources:

1. **TMY2/TMY3 Files**: Typical Meteorological Year data from the National Renewable Energy Laboratory (NREL)
2. **CSV Files**: Custom CSV format for weather data
3. **Manual Control**: Direct setting of weather parameters

```mermaid
graph TD
    subgraph "Weather Data Sources"
        TMY2["TMY2 Files"]
        TMY3["TMY3 Files"]
        CSV["CSV Files"]
        Manual["Manual Control"]
    end

    subgraph "Readers"
        TMY2Reader["tmy2_reader"]
        CSVReader["csv_reader"]
    end

    Climate["climate class"]

    TMY2 --> TMY2Reader
    TMY3 --> TMY2Reader
    CSV --> CSVReader
    Manual --> Climate
    
    TMY2Reader --> Climate
    CSVReader --> Climate
```

Sources: [climate/climate.cpp:252-478](), [climate/csv_reader.cpp:1-587]()

## Weather Data Processing

### TMY2/TMY3 Reader

The `tmy2_reader` class reads and parses TMY2 and TMY3 weather data files. It extracts:
- Location information (city, state, latitude, longitude)
- Temperature, humidity, pressure
- Solar radiation (direct normal, diffuse horizontal, global horizontal)
- Wind speed and direction
- Precipitation data

```mermaid
sequenceDiagram
    participant Climate as climate
    participant TMY as tmy2_reader
    participant File as TMY File
    
    Climate->>TMY: open(filename)
    TMY->>File: fopen()
    File-->>TMY: file handle
    TMY->>File: read header
    File-->>TMY: header data (location, lat/long)
    
    loop For each hour in year
        TMY->>File: next()
        File-->>TMY: raw data line
        TMY->>TMY: read_data()
        TMY-->>Climate: processed weather data
    end
```

Sources: [climate/climate.cpp:252-478](), [climate/climate.h:89-163]()

### CSV Reader

The `csv_reader` class provides a flexible way to import weather data from CSV files. It supports:
- Custom column mapping
- Time format specification
- Property-based configuration

```mermaid
classDiagram
    class csv_reader {
        +char256 filename
        +char256 columns_str
        +char32 timefmt
        +double lat_deg
        +double long_deg
        +int open(const char *file)
        +TIMESTAMP get_data(TIMESTAMP t0, ...)
    }
    
    class weather {
        +double temperature
        +double humidity
        +double solar_dir
        +double solar_diff
        +double solar_global
        +double wind_speed
        +int16 month, day, hour, minute, second
    }
    
    csv_reader --> weather : "creates"
```

Sources: [climate/csv_reader.h:9-74](), [climate/csv_reader.cpp:1-587](), [climate/weather.h:9-42]()

## Solar Calculations

### Solar Position Algorithms

The Climate Module implements two solar position algorithms:

1. **Basic Algorithm**: Calculates solar position based on day of year, latitude, and solar time
2. **SOLPOS Algorithm**: More accurate algorithm from NREL that accounts for atmospheric refraction, pressure, and temperature

```mermaid
graph TD
    subgraph "Solar Position Algorithms"
        Basic["Basic Algorithm"]
        SOLPOS["SOLPOS Algorithm"]
    end
    
    subgraph "Inputs"
        Time["Time (day, hour)"]
        Location["Location (lat, long)"]
        Atmosphere["Atmospheric Conditions"]
    end
    
    subgraph "Outputs"
        Zenith["Solar Zenith Angle"]
        Azimuth["Solar Azimuth"]
        Elevation["Solar Elevation"]
    end
    
    Time --> Basic
    Location --> Basic
    
    Time --> SOLPOS
    Location --> SOLPOS
    Atmosphere --> SOLPOS
    
    Basic --> Zenith
    Basic --> Azimuth
    Basic --> Elevation
    
    SOLPOS --> Zenith
    SOLPOS --> Azimuth
    SOLPOS --> Elevation
```

Sources: [climate/climate.cpp:74-215](), [climate/solar_angles.h:1-254]()

### Solar Radiation Calculation

The module provides several functions to calculate solar radiation on surfaces with different orientations and tilts:

1. `calculate_solar_radiation_degrees/radians`: Basic calculation
2. `calculate_solar_radiation_shading_degrees/radians`: Includes shading factor
3. `calc_solar_solpos_shading_rad`: Uses SOLPOS algorithm with Perez tilt model

```mermaid
sequenceDiagram
    participant User as External Module
    participant Climate as climate
    participant SolarAngles as SolarAngles
    
    User->>Climate: calculate_solar_radiation_shading_degrees(obj, tilt, orientation, shading, &value)
    Climate->>Climate: calculate_solar_radiation_shading_radians(obj, RAD(tilt), RAD(orientation), shading, &value)
    Climate->>Climate: get_solar_for_location(lat, long, &dnr, &ghr, &dhr)
    Climate->>SolarAngles: solar_time(std_time, doy, meridian, longitude)
    Climate->>SolarAngles: cos_incident(latitude, tilt, orientation, solar_time, doy)
    Climate->>Climate: value = (shading*dnr*cos_incident) + dhr*(1+cos(tilt))/2 + ghr*(1-cos(tilt))*ground_reflectivity/2
    Climate-->>User: return value
```

Sources: [climate/climate.cpp:74-215](), [climate/climate.h:70-78]()

## Cloud Modeling

The Climate Module includes a cloud model that simulates the effect of clouds on solar radiation. This is particularly important for realistic modeling of solar generation.

### Cloud Pattern Generation

The cloud model generates a 2D pattern representing cloud cover. Key features:

- Configurable cloud opacity
- Cloud speed and movement
- Multiple cloud layers for realistic effects

```mermaid
graph TD
    subgraph "Cloud Model Parameters"
        Opacity["cloud_opacity"]
        Speed["cloud_speed_factor"]
        Layers["cloud_num_layers"]
        Alpha["cloud_alpha"]
    end
    
    subgraph "Cloud Pattern Generation"
        Init["init_cloud_pattern()"]
        Convert["convert_to_binary_cloud()"]
        Fuzzy["convert_to_fuzzy_cloud()"]
    end
    
    subgraph "Solar Modification"
        GetCloud["get_fuzzy_cloud_value_for_location()"]
        ModifySolar["Modify solar radiation"]
    end
    
    Opacity --> ModifySolar
    Speed --> Init
    Layers --> Fuzzy
    Alpha --> Fuzzy
    
    Init --> Convert
    Convert --> Fuzzy
    Fuzzy --> GetCloud
    GetCloud --> ModifySolar
```

Sources: [climate/climate.cpp:46-71](), [climate/climate.cpp:987-1000](), [climate/climate.h:190-198]()

### Solar Radiation Modification

The cloud model modifies the solar radiation values based on the cloud pattern:

1. Determine cloud value at specific location
2. Apply cloud opacity to direct normal radiation
3. Adjust diffuse radiation based on cloud cover
4. Calculate global radiation as sum of direct and diffuse components

Sources: [climate/climate.cpp:987-1000]()

## Integration with Other Modules

The Climate Module provides weather and solar data to other modules in GridLAB-D:

### Residential Module Integration

The Residential Module uses climate data for:
- Building thermal calculations
- Solar panel generation
- HVAC load modeling

### Generators Module Integration

The Generators Module uses climate data for:
- Solar PV generation
- Wind turbine output calculation
- Temperature effects on generation efficiency

### Published Functions

The Climate Module publishes several functions that can be called by other modules:

| Function | Description |
|----------|-------------|
| `calculate_solar_radiation_degrees` | Calculate solar radiation on a surface with given tilt and orientation (in degrees) |
| `calculate_solar_radiation_radians` | Calculate solar radiation on a surface with given tilt and orientation (in radians) |
| `calculate_solar_radiation_shading_degrees` | Include shading factor in calculation (degrees) |
| `calculate_solar_radiation_shading_radians` | Include shading factor in calculation (radians) |
| `calc_solar_solpos_shading_rad` | Use SOLPOS algorithm with Perez tilt model |

Sources: [climate/climate.cpp:591-598](), [climate/climate.h:70-78]()

## Usage Examples

### Basic Climate Object Configuration

```
object climate {
  name "weather";
  tmyfile "USA_CA_San.Francisco.Intl.AP.724940_TMY3.csv";
  interpolate QUADRATIC;
}
```

### Using CSV Weather Data

```
object csv_reader {
  name "csv_reader";
  filename "weather_data.csv";
}

object climate {
  name "weather";
  reader "csv_reader";
  interpolate LINEAR;
}
```

### Cloud Model Configuration

```
object climate {
  name "weather";
  tmyfile "USA_CA_San.Francisco.Intl.AP.724940_TMY3.csv";
  cloud_model CUMULUS;
  cloud_opacity 0.7;
  cloud_speed_factor 1.2;
  cloud_num_layers 40;
  cloud_alpha 400;
}
```

Sources: [climate/autotest/test_csvreader_elev.glm:1-27]()

## Implementation Details

### Weather Data Structure

The `TMYDATA` structure stores weather data for each hour:

```mermaid
classDiagram
    class TMYDATA {
        +double temp
        +double temp_raw
        +double rh
        +double dnr
        +double dhr
        +double ghr
        +double solar[9]
        +double solar_raw
        +double direct_normal_extra
        +double pressure
        +double windspeed
        +double rainfall
        +double snowdepth
        +double solar_azimuth
        +double solar_elevation
        +double solar_zenith
    }
```

Sources: [climate/climate.h:46-67]()

### Initialization Process

The Climate Module initialization process:

1. Read weather data file (TMY2, TMY3, or CSV)
2. Extract location information (latitude, longitude)
3. Initialize solar angle calculations
4. Set up cloud model if enabled
5. Pre-calculate solar positions for the simulation period

```mermaid
sequenceDiagram
    participant Main as GridLAB-D
    participant Climate as climate
    participant Reader as tmy2_reader/csv_reader
    
    Main->>Climate: init(parent)
    
    alt TMY file specified
        Climate->>Reader: open(tmyfile)
        Reader-->>Climate: location data
        
        loop For each hour in year
            Climate->>Reader: next()
            Reader-->>Climate: weather data
            Climate->>Climate: Calculate solar positions
        end
    else CSV reader specified
        Climate->>Reader: open(filename)
        Reader-->>Climate: location data
    else Manual control
        Climate->>Climate: Set default values
    end
    
    alt Cloud model enabled
        Climate->>Climate: init_cloud_pattern()
        Climate->>Climate: convert_to_binary_cloud()
        Climate->>Climate: convert_to_fuzzy_cloud()
    end
    
    Climate->>Climate: presync(gl_globalclock)
    Climate-->>Main: return 1 (success)
```

Sources: [climate/climate.cpp:602-972]()

## Conclusion

The Climate Module provides essential weather data and solar calculations for GridLAB-D simulations. It supports multiple weather data sources, accurate solar position algorithms, and realistic cloud modeling. These capabilities enable more accurate modeling of weather-dependent systems such as solar generation, building thermal behavior, and HVAC loads.

---

