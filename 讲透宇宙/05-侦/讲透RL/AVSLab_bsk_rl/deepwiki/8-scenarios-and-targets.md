<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 8 Scenarios and Targets · fetched 2026-12-07 -->

# Scenarios and Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bsk_rl/data/base.py](src/bsk_rl/data/base.py)
- [src/bsk_rl/data/unique_image_data.py](src/bsk_rl/data/unique_image_data.py)
- [src/bsk_rl/scene/targets.py](src/bsk_rl/scene/targets.py)
- [tests/unittest/data/test_data.py](tests/unittest/data/test_data.py)
- [tests/unittest/scene/test_scenario.py](tests/unittest/scene/test_scenario.py)

</details>



## Purpose and Scope

This page documents the scenario system for defining mission context, including ground targets and their generation strategies. Scenarios configure the environment with mission-specific elements such as imaging targets, ground stations, and resident space objects (RSOs). The scenario system integrates with satellite agents to calculate access opportunities and manage target visibility constraints.

For information about reward calculation based on target imaging, see [Reward and Data System](#6). For details on how satellites calculate and use access opportunities, see [AccessSatellite](#3.2).

---

## Scenario Architecture Overview

The scenario system provides a flexible framework for defining mission context that can be shared across multiple satellites. Scenarios are responsible for generating targets, registering them with satellites, and providing mission-specific configuration.

```mermaid
graph TB
    subgraph "Scenario Base Class"
        SCENARIO["Scenario<br/>(Abstract Base)"]
        RESET_METHODS["reset_overwrite_previous()<br/>reset_pre_sim_init()<br/>reset_during_sim_init()<br/>reset_post_sim_init()"]
        LINK["satellites: list<br/>Satellite references"]
    end
    
    subgraph "Target Scenarios"
        UNIFORM["UniformTargets<br/>Random distribution"]
        CITY["CityTargets<br/>Population-based"]
        NADIR["UniformNadirScanning<br/>Continuous scanning"]
    end
    
    subgraph "RSO Scenarios"
        RSO["RSOPoints<br/>Surface inspection"]
    end
    
    subgraph "Target Objects"
        TARGET["Target<br/>name, r_LP_P, priority"]
        RSO_POINT["RSOPoint<br/>Surface location"]
        GS["GroundStation<br/>Communication"]
    end
    
    subgraph "Integration Points"
        REWARDER["GlobalReward<br/>link_scenario()"]
        SAT["Satellite<br/>add_location_for_access_checking()"]
        VIZ["Vizard<br/>Visualization"]
    end
    
    SCENARIO --> UNIFORM
    SCENARIO --> CITY
    SCENARIO --> NADIR
    SCENARIO --> RSO
    
    UNIFORM --> TARGET
    CITY --> TARGET
    RSO --> RSO_POINT
    
    TARGET --> SAT
    RSO_POINT --> SAT
    GS --> SAT
    
    SCENARIO --> REWARDER
    SCENARIO --> VIZ
    
    RESET_METHODS -.called during.-> SCENARIO
    LINK -.provides access to.-> SAT
```

**Sources:** [src/bsk_rl/scene/targets.py:1-225](), [src/bsk_rl/data/base.py:154-160]()

---

## The Scenario Lifecycle

Scenarios follow a four-phase reset lifecycle that integrates with the environment reset process. During these phases, scenarios regenerate targets, register them with satellites, and prepare visualization.

| Phase | Method | Purpose |
|-------|--------|---------|
| **Phase 1** | `reset_overwrite_previous()` | Clear data from previous episode |
| **Phase 2** | `reset_pre_sim_init()` | Generate targets before simulation creation |
| **Phase 3** | `reset_during_sim_init()` | Configure visualization during simulation initialization |
| **Phase 4** | `reset_post_sim_init()` | Final setup after simulation is initialized |

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant SCENARIO as "Scenario"
    participant SAT as "Satellite"
    participant VIZ as "Vizard"
    
    Note over ENV,VIZ: Episode Reset
    ENV->>SCENARIO: reset_overwrite_previous()
    SCENARIO->>SCENARIO: Clear targets list
    
    ENV->>SCENARIO: reset_pre_sim_init()
    SCENARIO->>SCENARIO: regenerate_targets()
    loop For each target
        SCENARIO->>SAT: add_location_for_access_checking()
    end
    
    ENV->>SCENARIO: reset_during_sim_init()
    loop For each target
        SCENARIO->>VIZ: visualize_target()
    end
    
    ENV->>SCENARIO: reset_post_sim_init()
```

**Sources:** [src/bsk_rl/scene/targets.py:95-122]()

---

## Target Objects

The `Target` class represents a ground location with an associated priority value. Targets are identified uniquely by their object id, even if they share the same name and location.

### Target Class Definition

```mermaid
classDiagram
    class Target {
        +str name
        +ndarray r_LP_P
        +float priority
        +str id
        +__hash__()
        +__repr__()
    }
    
    note for Target "r_LP_P: Planet-fixed,<br/>planet-relative location [m]<br/><br/>priority: Value metric<br/>for reward calculation<br/><br/>id: Unique identifier<br/>format: name_objectid"
```

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Human-readable identifier (not necessarily unique) |
| `r_LP_P` | `np.ndarray` | Planet-fixed, planet-relative location [m], shape (3,) |
| `priority` | `float` | Value metric used by reward functions |
| `id` | `str` | Unique identifier combining name and object id |

The `id` property is generated lazily as `f"{self.name}_{id(self)}"`, ensuring each target instance has a unique identifier even if multiple targets share the same name.

**Sources:** [src/bsk_rl/scene/targets.py:28-64](), [tests/unittest/scene/test_scenario.py:12-29]()

---

## UniformTargets: Random Distribution

`UniformTargets` generates targets uniformly distributed on a spherical surface. This provides a simple scenario for testing satellite tasking algorithms without bias toward specific geographic regions.

### Configuration Parameters

```mermaid
graph LR
    PARAMS["UniformTargets<br/>Parameters"]
    
    N_TARGETS["n_targets<br/>int or tuple[int, int]<br/>Number or range"]
    PRIORITY["priority_distribution<br/>Callable<br/>Default: uniform(0,1)"]
    RADIUS["radius<br/>float<br/>Default: REQ_EARTH"]
    
    PARAMS --> N_TARGETS
    PARAMS --> PRIORITY
    PARAMS --> RADIUS
    
    N_TARGETS --> FIXED["Fixed: 10 targets"]
    N_TARGETS --> VARIABLE["Variable: (8, 12)<br/>Randomly select 8-12"]
    
    PRIORITY --> DEFAULT["lambda: np.random.rand()"]
    PRIORITY --> CUSTOM["Custom function<br/>for priority values"]
    
    RADIUS --> EARTH["6378137.0 m<br/>Earth equatorial radius"]
```

### Target Generation Process

The `regenerate_targets()` method creates targets by:
1. Sampling random 3D vectors from a normal distribution
2. Normalizing vectors to unit length
3. Scaling by the specified radius
4. Assigning priorities from the priority distribution

**Sources:** [src/bsk_rl/scene/targets.py:67-156](), [tests/unittest/scene/test_scenario.py:32-73]()

### Example Usage

A `UniformTargets` scenario with 50 targets and custom priority:

```python
scenario = UniformTargets(
    n_targets=50,
    priority_distribution=lambda: np.random.exponential(scale=2.0),
    radius=orbitalMotion.REQ_EARTH * 1e3
)
```

For variable target count scenarios:

```python
scenario = UniformTargets(
    n_targets=(10, 20),  # Randomly generate 10-20 targets per episode
    priority_distribution=lambda: np.random.beta(a=2, b=5)
)
```

---

## CityTargets: Population-Based Distribution

`CityTargets` extends `UniformTargets` to generate targets around real population centers using the simplemaps World Cities Database. This creates more realistic mission scenarios where high-value targets cluster around populated areas.

### Configuration and Database

```mermaid
graph TB
    CT["CityTargets"]
    
    subgraph "Configuration Parameters"
        N_TARGETS["n_targets<br/>int or tuple"]
        N_SELECT["n_select_from<br/>Top N cities<br/>Default: all"]
        OFFSET["location_offset<br/>Offset distance [m]<br/>Default: 0"]
        PRIORITY["priority_distribution<br/>Priority function"]
    end
    
    subgraph "City Database"
        DB["worldcities.csv"]
        FIELDS["city, lat, lng,<br/>iso2, population"]
        SORT["Sorted by<br/>population"]
    end
    
    subgraph "Target Generation"
        SELECT["Select N cities<br/>from top M"]
        LLA["Convert lat/lng<br/>to ECEF"]
        OFFSET_APPLY["Apply random offset"]
        CREATE["Create Target objects"]
    end
    
    CT --> N_TARGETS
    CT --> N_SELECT
    CT --> OFFSET
    CT --> PRIORITY
    
    N_SELECT --> DB
    DB --> FIELDS
    FIELDS --> SORT
    
    N_TARGETS --> SELECT
    N_SELECT --> SELECT
    SELECT --> LLA
    LLA --> OFFSET_APPLY
    OFFSET --> OFFSET_APPLY
    OFFSET_APPLY --> CREATE
    PRIORITY --> CREATE
```

### City Selection Process

The `regenerate_targets()` method:
1. Loads the city database from `_dat/simplemaps_worldcities/worldcities.csv`
2. Selects `n_targets` cities randomly from the top `n_select_from` most populous cities
3. Converts latitude/longitude to ECEF coordinates using `lla2ecef()`
4. Applies random offset if `location_offset > 0`
5. Normalizes to sphere radius
6. Creates `Target` objects with city names

**Sources:** [src/bsk_rl/scene/targets.py:158-221](), [tests/unittest/scene/test_scenario.py:76-153]()

### Example Usage

Generate targets from top 100 cities with 10 km offset:

```python
scenario = CityTargets(
    n_targets=20,
    n_select_from=100,  # Select from 100 most populous cities
    location_offset=10e3,  # 10 km offset from city center
    priority_distribution=lambda: np.random.uniform(0.5, 1.5)
)
```

---

## Target Registration and Access Windows

Targets must be registered with satellites to enable access opportunity calculation. The scenario's `reset_pre_sim_init()` method automatically registers all targets with satellites that have the `add_location_for_access_checking()` method (i.e., `AccessSatellite` and its subclasses).

### Registration Flow

```mermaid
sequenceDiagram
    participant SCENARIO as "UniformTargets<br/>or CityTargets"
    participant SAT as "ImagingSatellite"
    participant LOC_LIST as "locations_for_<br/>access_checking"
    participant TRAJ as "TrajectorySimulator"
    participant OPP as "opportunities<br/>(sorted list)"
    
    Note over SCENARIO,OPP: During reset_pre_sim_init()
    loop For each target
        SCENARIO->>SAT: add_location_for_access_checking(<br/>object=target,<br/>r_LP_P=target.r_LP_P,<br/>min_elev=angle,<br/>type="target")
        SAT->>LOC_LIST: Append location info
    end
    
    Note over SCENARIO,OPP: During reset_post_sim_init()
    SAT->>TRAJ: find_windows(locations)
    TRAJ->>TRAJ: Propagate orbit
    TRAJ->>TRAJ: Calculate access windows
    TRAJ-->>OPP: Return sorted opportunities
    
    Note over SCENARIO,OPP: During episode execution
    SAT->>OPP: Query next opportunities
    OPP-->>SAT: Windows for imaging actions
```

### Minimum Elevation Constraint

During registration, the minimum elevation angle is extracted from `satellite.sat_args_generator["imageTargetMinimumElevation"]`. This constraint filters out access windows where the target is below the horizon or too close to the limb for quality imaging.

**Sources:** [src/bsk_rl/scene/targets.py:107-117]()

---

## Integration with Reward System

Targets integrate tightly with the reward system through the `UniqueImageReward` and `UniqueImageData` classes. The reward system tracks which targets have been imaged and prevents duplicate rewards.

### Target-Reward Integration Architecture

```mermaid
graph TB
    subgraph "Scenario Layer"
        SCENARIO["UniformTargets<br/>or CityTargets"]
        TARGETS["targets: list[Target]"]
    end
    
    subgraph "Reward Layer"
        REWARD["UniqueImageReward"]
        INITIAL["initial_data(satellite)"]
        CALC["calculate_reward(new_data_dict)"]
    end
    
    subgraph "Data Layer"
        DATA["UniqueImageData"]
        KNOWN["known: list[Target]<br/>All targets in scenario"]
        IMAGED["imaged: list[Target]<br/>Already imaged"]
        DUPLICATES["duplicates: int<br/>Re-image count"]
    end
    
    subgraph "Satellite Layer"
        SAT["ImagingSatellite"]
        STORE["data_store:<br/>UniqueImageStore"]
        FILTER["unique_target_filter()"]
    end
    
    SCENARIO --> TARGETS
    TARGETS --> INITIAL
    INITIAL --> KNOWN
    
    REWARD --> STORE
    STORE --> DATA
    DATA --> KNOWN
    DATA --> IMAGED
    DATA --> DUPLICATES
    
    REWARD --> FILTER
    FILTER -.filters.-> IMAGED
    FILTER -.prevents.-> DUPLICATES
    
    CALC -.evaluates.-> IMAGED
    CALC -.uses.-> TARGETS
```

### Initial Data Propagation

When a satellite's data store is created, `UniqueImageReward.initial_data()` furnishes it with complete knowledge of all targets:

```python
def initial_data(self, satellite: "Satellite") -> "UniqueImageData":
    """Furnish data to the scenario.
    
    Currently, it is assumed that all targets are known a priori, so the initial data
    given to the data store is the list of all targets.
    """
    return self.data_type(known=self.scenario.targets)
```

### Access Filtering for Uniqueness

The reward system installs an access filter to prevent satellites from attempting to image targets that have already been imaged:

```python
def unique_target_filter(opportunity):
    if opportunity["type"] == "target":
        return opportunity["object"] not in satellite.data_store.data.imaged
    return True
```

This filter is applied during opportunity calculation, removing already-imaged targets from consideration.

**Sources:** [src/bsk_rl/data/unique_image_data.py:151-168](), [tests/unittest/data/test_data.py:170-216]()

---

## Visualization Support

Scenarios integrate with Basilisk's Vizard visualization tool to display targets in 3D. The `visualize_target()` method is decorated with `@vizard.visualize`, which conditionally executes only when Vizard is enabled.

### Target Visualization Configuration

```mermaid
graph LR
    TARGET["Target Object"]
    
    subgraph "Visualization Properties"
        NAME["stationName<br/>target.name"]
        PARENT["parentBodyName<br/>'earth'"]
        POSITION["r_GP_P<br/>target.r_LP_P"]
        FOV["fieldOfView<br/>arctan(500/800)"]
        COLOR["color<br/>white (initial)<br/>satellite color (after imaging)"]
        RANGE["range<br/>1000 km"]
    end
    
    subgraph "Display Settings"
        CONES["showLocationCones<br/>-1 (show)"]
        COMM["showLocationCommLines<br/>-1 (show)"]
        LABELS["showLocationLabels<br/>-1 (show)"]
    end
    
    TARGET --> NAME
    TARGET --> PARENT
    TARGET --> POSITION
    TARGET --> FOV
    TARGET --> COLOR
    TARGET --> RANGE
    
    NAME --> CONES
    NAME --> COMM
    NAME --> LABELS
```

### Dynamic Color Updates

When a satellite images a target, the `UniqueImageStore.update_target_colors()` method changes the target's color in Vizard to match the satellite's color, providing visual feedback on which satellite imaged each target.

**Sources:** [src/bsk_rl/scene/targets.py:124-141](), [src/bsk_rl/data/unique_image_data.py:113-118]()

---

## Comparison of Target Scenarios

| Feature | UniformTargets | CityTargets |
|---------|---------------|-------------|
| **Distribution** | Uniform random on sphere | Population-weighted around cities |
| **Realism** | Low (pure random) | High (real geographic data) |
| **Configuration Complexity** | Simple | Moderate (database selection) |
| **Target Names** | Generic `tgt-0`, `tgt-1`, ... | Real city names |
| **Use Case** | Algorithm testing, benchmarking | Realistic mission simulation |
| **Database Dependency** | None | Requires `worldcities.csv` |
| **Location Offset** | Not supported | Supported via `location_offset` |
| **Priority Control** | Full control via function | Full control via function |

**Sources:** [src/bsk_rl/scene/targets.py:67-221]()

---

## Advanced: Creating Custom Scenarios

Custom scenarios can be created by subclassing `Scenario` and implementing the reset lifecycle methods. The key steps are:

1. **Subclass `Scenario`**: Inherit from the base `Scenario` class
2. **Override `reset_overwrite_previous()`**: Clear previous episode data
3. **Override `reset_pre_sim_init()`**: Generate targets and register with satellites
4. **Optional: Override `reset_during_sim_init()`**: Configure visualization
5. **Optional: Override `reset_post_sim_init()`**: Final configuration

### Example Pattern

```python
class CustomScenario(Scenario):
    def reset_overwrite_previous(self) -> None:
        self.targets = []
    
    def reset_pre_sim_init(self) -> None:
        # Generate custom target distribution
        self.generate_custom_targets()
        
        # Register with satellites
        for satellite in self.satellites:
            if hasattr(satellite, "add_location_for_access_checking"):
                for target in self.targets:
                    satellite.add_location_for_access_checking(
                        object=target,
                        r_LP_P=target.r_LP_P,
                        min_elev=satellite.sat_args_generator["imageTargetMinimumElevation"],
                        type="target"
                    )
```

For RSO inspection scenarios, see [RSO Inspection Scenarios](#8.3). For ground station scenarios, see [Ground Stations](#8.2).

**Sources:** [src/bsk_rl/scene/targets.py:67-156]()

---

