<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 4 Environment Configuration · fetched 2026-12-07 -->

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/doc_theme.css](docs/source/_static/doc_theme.css)
- [docs/source/_static/reward_structure.png](docs/source/_static/reward_structure.png)
- [docs/source/_static/reward_terms.png](docs/source/_static/reward_terms.png)
- [docs/source/pages/buildings.rst](docs/source/pages/buildings.rst)
- [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml](sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml)
- [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml](sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml)
- [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml](sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml)
- [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml](sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml)
- [sinergym/data/default_configuration/ShopWithPVandBattery.yaml](sinergym/data/default_configuration/ShopWithPVandBattery.yaml)
- [sinergym/data/default_configuration/radiant_residential_building.yaml](sinergym/data/default_configuration/radiant_residential_building.yaml)

</details>



This page provides a comprehensive guide to configuring simulation environments in Sinergym. It covers the YAML-based configuration system that defines building models, weather specifications, observation and action spaces, and reward functions. For specific information about available building models and their characteristics, see [Building Models](#4.1). For detailed information about defining and customizing action and observation spaces, see [Action and Observation Spaces](#4.2).

## Configuration System Overview

Sinergym uses a YAML-based configuration system to define simulation environments. Each environment is specified through a configuration file that integrates multiple components: building models, weather data, observation variables, action spaces, and reward functions. The configuration system provides a declarative approach to environment setup, enabling reproducible and customizable simulations.

## Configuration Architecture

```mermaid
graph TD
    A["YAML Configuration Files"] --> B["ModelJSON Manager"]
    B --> C["Building Model Loader"]
    B --> D["Weather Data Processor"]
    B --> E["Variable Manager"]
    B --> F["Action Space Definition"]
    
    C --> |"building_file"| G["EnergyPlus Building Models"]
    D --> |"weather_specification"| H["Weather Files (.epw)"]
    E --> |"variables, meters"| I["Observation Space"]
    F --> |"actuators, action_space"| J["Action Space"]
    
    G --> K["EplusEnv Environment"]
    H --> K
    I --> K
    J --> K
    
    L["Reward Configuration"] --> |"reward, reward_kwargs"| M["Reward Functions"]
    M --> K
    
    N["Context Variables"] --> |"context"| K
    O["Weather Variability"] --> |"weather_variability"| D
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:1-153](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:1-231]()

## YAML Configuration Structure

The configuration files follow a standardized structure with clearly defined sections. Each section serves a specific purpose in the environment setup process.

### Core Configuration Sections

| Section | Purpose | Required |
|---------|---------|----------|
| `id_base` | Environment identifier base name | Yes |
| `building_file` | EnergyPlus building model file | Yes |
| `weather_specification` | Weather files and climate zones | Yes |
| `variables` | Observation variables from EnergyPlus | Yes |
| `actuators` | Controllable building systems | Yes |
| `action_space` | RL action space definition | Yes |
| `reward` | Reward function specification | Yes |
| `building_config` | Building model modifications | No |
| `weather_variability` | Stochastic weather parameters | No |
| `context` | Dynamic runtime variables | No |

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:1-153](), [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml:1-178]()

## Configuration Workflow

```mermaid
flowchart TD
    A["Environment Creation Request"] --> B["Load YAML Configuration"]
    B --> C["Parse Configuration Sections"]
    C --> D["Validate Building File"]
    C --> E["Process Weather Specification"]
    C --> F["Define Observation Variables"]
    C --> G["Configure Action Actuators"]
    
    D --> |"building_file"| H["building_file: '5ZoneAutoDXVAV.epJSON'"]
    E --> |"weather_specification"| I["weather_files: ['USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw']"]
    F --> |"variables"| J["'Zone Air Temperature': air_temperature"]
    G --> |"actuators"| K["'HTG-SETP-SCH': Heating_Setpoint_RL"]
    
    H --> L["ModelJSON Manager"]
    I --> L
    J --> L
    K --> L
    
    L --> M["Create EplusEnv Instance"]
    M --> N["Apply Reward Configuration"]
    N --> O["Setup Action/Observation Spaces"]
    O --> P["Environment Ready"]
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:10-115](), [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml:10-143]()

## Building and Weather Configuration

### Building Specification

The `building_file` parameter specifies the EnergyPlus model file (.epJSON format) that defines the building's physical characteristics, systems, and schedules.

```yaml
building_file: 5ZoneAutoDXVAV.epJSON
```

### Weather Specification

The `weather_specification` section defines multiple weather files and associated climate zone keys, enabling the creation of environment variants for different climates.

```yaml
weather_specification:
  weather_files:
    - USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw
    - USA_NY_New.York-J.F.Kennedy.Intl.AP.744860_TMY3.epw
    - USA_WA_Port.Angeles-William.R.Fairchild.Intl.AP.727885_TMY3.epw
  keys:
    - hot
    - mixed
    - cool
```

### Weather Variability

Optional stochastic weather modifications can be applied to create probabilistic environments:

```yaml
weather_variability:
  Dry Bulb Temperature:
    - 1.0  # sigma
    - 0.0  # mu
    - 24.0 # tau
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:13-37](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:13-37]()

## Observation Variables Configuration

The observation space is defined through three categories of variables that provide environmental state information to the RL agent.

### Time Variables

EnergyPlus simulation time information:

```yaml
time_variables:
  - month
  - day_of_month
  - hour
```

### Output Variables

EnergyPlus output variables with custom naming and key specifications:

```yaml
variables:
  Site Outdoor Air DryBulb Temperature:
    variable_names: outdoor_temperature
    keys: Environment
  Zone Air Temperature:
    variable_names: air_temperature
    keys: SPACE5-1
```

### Meters

EnergyPlus meter variables for energy consumption tracking:

```yaml
meters:
  Electricity:HVAC: total_electricity_HVAC
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:48-100](), [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml:48-113]()

## Action Space Configuration

### Actuators

Controllable building systems are defined through EnergyPlus actuators:

```yaml
actuators:
  HTG-SETP-SCH:
    variable_name: Heating_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value
  CLG-SETP-SCH:
    variable_name: Cooling_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value
```

### Action Space Definition

The action space defines the valid range and structure of control actions:

```yaml
action_space: gym.spaces.Box(low=np.array([12.0, 23.25], dtype=np.float32), high=np.array([23.25, 30.0], dtype=np.float32), shape=(2,), dtype=np.float32)

action_space_discrete: gym.spaces.Discrete(10)
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:106-126](), [sinergym/data/default_configuration/radiant_residential_building.yaml:209-247]()

## Reward Configuration

### Reward Function Specification

The reward function class and its parameters are defined to guide the RL agent's learning process:

```yaml
reward: sinergym.utils.rewards:LinearReward

reward_kwargs:
  temperature_variables:
    - air_temperature
  energy_variables:
    - HVAC_electricity_demand_rate
  range_comfort_winter:
    - 20.0
    - 23.5
  range_comfort_summer:
    - 23.0
    - 26.0
  energy_weight: 0.5
  lambda_energy: 1.0e-4
  lambda_temperature: 1.0
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:131-152](), [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml:138-159]()

## Advanced Configuration Features

### Context Variables

Dynamic variables that can be modified during runtime:

```yaml
context: {}
```

### Building Configuration Modifications

Optional modifications to building model parameters:

```yaml
building_config: null
```

### Episode Storage Management

Control over the number of stored episode directories:

```yaml
max_ep_store: 3
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:26-119](), [sinergym/data/default_configuration/ShopWithPVandBattery.yaml:26-151]()

## Configuration Examples by Building Type

### Simple Building (5Zone)

A basic single-zone building with heating and cooling control:

```yaml
id_base: 5zone
building_file: 5ZoneAutoDXVAV.epJSON
action_space: gym.spaces.Box(low=np.array([12.0, 23.25]), high=np.array([23.25, 30.0]))
```

### Complex Building (Office Grid Storage)

A multi-zone office building with battery storage control:

```yaml
id_base: officegrid
building_file: LrgOff_GridStorageScheduled.epJSON
action_space: gym.spaces.Box(low=np.array([15.0, 22.5, 0.0, 0.0]), high=np.array([22.5, 30.0, 1.0, 1.0]))
```

### Specialized Building (Radiant Heating)

A residential building with radiant heating system:

```yaml
id_base: radiant
building_file: radiant_residential_building.epJSON
action_space: gym.spaces.Box(low=np.array([0.0, 0.0, 0.0, 0.0, 0.0, 25.0]), high=np.array([1.0, 1.0, 1.0, 1.0, 1.0, 45.0]))
only_discrete: true
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:5-126](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:5-186](), [sinergym/data/default_configuration/radiant_residential_building.yaml:5-247]()

---

