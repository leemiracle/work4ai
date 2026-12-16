<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 11 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multiagent_envs.ipynb](examples/multiagent_envs.ipynb)
- [src/bsk_rl/utils/orbital.py](src/bsk_rl/utils/orbital.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/act/test_int_actions_discrete.py](tests/integration/act/test_int_actions_discrete.py)
- [tests/unittest/utils/test_orbital.py](tests/unittest/utils/test_orbital.py)

</details>



This document describes the utility modules provided by `bsk_rl` for orbital mechanics calculations, trajectory propagation, and coordinate transformations. These utilities support environment configuration, constellation design, and opportunity calculation, but do not directly interface with the RL training loop.

For information about how these utilities integrate with satellite agents and opportunity tracking, see [Satellite Agents](#3). For scenario and target generation, see [Scenarios and Targets](#8).

---

## Purpose and Scope

The `bsk_rl.utils` module provides standalone functions and classes for:

- **Orbital element generation**: Creating randomized or deterministic orbit specifications
- **Constellation design**: Walker-delta configurations and relative motion initialization  
- **Trajectory propagation**: Standalone orbit simulation with eclipse detection
- **Coordinate transformations**: Converting between inertial, Hill frame, planet-fixed, and geographic coordinate systems

These utilities are primarily used during environment initialization to configure satellite orbits and during simulation for calculating access opportunities and relative states.

---

## Module Organization

The utilities are organized in the `bsk_rl.utils.orbital` module, which contains three functional categories:

```mermaid
graph TB
    subgraph "bsk_rl.utils.orbital"
        ORBIT["Orbit Generation"]
        TRAJ["Trajectory Simulation"]
        COORD["Coordinate Transformations"]
    end
    
    subgraph "Orbit Generation Functions"
        RANDOM_ORBIT["random_orbit()"]
        RANDOM_CIRC["random_circular_orbit()"]
        RANDOM_EPOCH["random_epoch()"]
        WALKER["walker_delta()"]
        WALKER_ARGS["walker_delta_args()"]
        RELATIVE["relative_to_chief()"]
        ELEVATION["elevation()"]
        FIBONACCI["fibonacci_sphere()"]
    end
    
    subgraph "Trajectory Simulation"
        TRAJ_CLASS["TrajectorySimulator"]
        TRAJ_EXTEND["extend_to()"]
        TRAJ_ECLIPSE["next_eclipse()"]
        TRAJ_R_BN["r_BN_N property"]
        TRAJ_R_BP["r_BP_P property"]
    end
    
    subgraph "Coordinate Transformations"
        LLA2ECEF["lla2ecef()"]
        RV2HN["rv2HN()"]
        RV2OMEGA["rv2omega()"]
        CD2HILL["cd2hill()"]
        HILL2CD["hill2cd()"]
    end
    
    ORBIT --> RANDOM_ORBIT
    ORBIT --> RANDOM_CIRC
    ORBIT --> RANDOM_EPOCH
    ORBIT --> WALKER
    ORBIT --> WALKER_ARGS
    ORBIT --> RELATIVE
    ORBIT --> ELEVATION
    ORBIT --> FIBONACCI
    
    TRAJ --> TRAJ_CLASS
    TRAJ_CLASS --> TRAJ_EXTEND
    TRAJ_CLASS --> TRAJ_ECLIPSE
    TRAJ_CLASS --> TRAJ_R_BN
    TRAJ_CLASS --> TRAJ_R_BP
    
    COORD --> LLA2ECEF
    COORD --> RV2HN
    COORD --> RV2OMEGA
    COORD --> CD2HILL
    COORD --> HILL2CD
```

**Sources:** [src/bsk_rl/utils/orbital.py:1-701]()

---

## Orbital Element Generation

### Random Orbit Functions

The module provides functions to generate orbital elements with controlled randomization:

| Function | Purpose | Key Parameters | Returns |
|----------|---------|----------------|---------|
| `random_orbit()` | Generate orbital elements with selective randomization | `i`, `a`, `e`, `Omega`, `omega`, `f` | `ClassicElements` |
| `random_circular_orbit()` | Generate circular orbit elements | `i`, `alt`, `r_body`, `Omega`, `f` | `ClassicElements` |
| `random_epoch()` | Generate random UTC epoch string | `start`, `end` (years) | String in UTC format |

**Fixed vs. Randomized Parameters**: If a parameter is specified, it is fixed. If `None`, it is randomized within a predefined range. This enables partial randomization for exploration during training.

```mermaid
graph LR
    subgraph "random_orbit() Parameter Flow"
        INPUT["Input Parameters<br/>i, a, e, Omega, omega, f"]
        CHECK{"Parameter<br/>is None?"}
        FIXED["Use Fixed Value<br/>(convert deg to rad)"]
        RANDOM["Randomize Value<br/>(uniform distribution)"]
        OUTPUT["ClassicElements<br/>oe.a, oe.e, oe.i, etc."]
    end
    
    INPUT --> CHECK
    CHECK -->|No| FIXED
    CHECK -->|Yes| RANDOM
    FIXED --> OUTPUT
    RANDOM --> OUTPUT
```

**Sources:** [src/bsk_rl/utils/orbital.py:33-111](), [tests/unittest/utils/test_orbital.py:11-39]()

**Unit Conversions**: Angular parameters (`i`, `Omega`, `omega`, `f`) are specified in degrees and converted to radians. Semi-major axis `a` is specified in kilometers and converted to meters.

**Example Usage** (from test file):
```python
# Fully randomized orbit
oe = random_orbit(i=None, Omega=None, omega=None, f=None)

# Fixed inclination, randomized other parameters  
oe = random_orbit(i=90.0, Omega=None, omega=None, f=None)

# Circular orbit at 500 km altitude
oe = random_circular_orbit(i=45.0, alt=500)
```

**Sources:** [tests/unittest/utils/test_orbital.py:11-38]()

---

## Constellation Configuration

### Walker-Delta Constellation

The `walker_delta()` function computes initial orbital elements for a Walker-delta constellation, a symmetric satellite distribution pattern commonly used for global coverage.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_spacecraft` | `int` | Total number of satellites |
| `n_planes` | `int` | Number of orbital planes |
| `rel_phasing` | `float` | [deg] Relative phasing between planes |
| `altitude` | `float` | [m] Altitude above Earth's surface |
| `inc` | `float` | [deg] Inclination |
| `clustersize` | `int` | Satellites per cluster (default: 1) |
| `clusterspacing` | `float` | [deg] Spacing within clusters (default: 0) |

**Algorithm**: The function distributes satellites evenly across planes and within each plane, using `rel_phasing` to control inter-plane phase relationships:

```mermaid
graph TB
    INPUT["Walker-Delta Parameters<br/>n_spacecraft, n_planes, rel_phasing, altitude, inc"]
    
    LOOP["For each satellite index"]
    PLANE["Calculate plane_num<br/>= floor(idx / spacecraft_per_plane)"]
    OMEGA["Set LAN<br/>Omega = plane_num * 360 / n_planes"]
    OMEGA_ADJ["Apply relative phasing<br/>omega = plane_num * rel_phasing * 360 / n_planes"]
    F["Set true anomaly<br/>f = in-plane position + cluster offset"]
    OE["Create ClassicElements<br/>with a, e=0, i"]
    OUTPUT["List of orbital elements"]
    
    INPUT --> LOOP
    LOOP --> PLANE
    PLANE --> OMEGA
    OMEGA --> OMEGA_ADJ
    OMEGA_ADJ --> F
    F --> OE
    OE --> LOOP
    LOOP --> OUTPUT
```

**Sources:** [src/bsk_rl/utils/orbital.py:180-236]()

### Environment Integration: `walker_delta_args()`

The `walker_delta_args()` function creates a callable that generates randomized Walker-delta configurations for use with environment `sat_arg_randomizer` parameter.

**Key Features:**
- Returns a function that accepts a list of satellites and returns a dictionary mapping satellites to orbital element arguments
- Optionally adds random phase offsets to `f` (true anomaly) and `Omega` (LAN) that are consistent across all constellation members
- Enables training with varied constellation geometries while maintaining structural properties

```python
# Configuration function
sat_arg_randomizer = walker_delta_args(
    n_planes=3,
    rel_phasing=1.0,
    altitude=800.0,  # km
    inc=60.0,  # deg
    randomize_true_anomaly=True,
    randomize_lan=True
)

# Environment uses this during reset
env = ConstellationTasking(
    satellites=[...],
    sat_arg_randomizer=sat_arg_randomizer  # Applied during reset
)
```

**Sources:** [src/bsk_rl/utils/orbital.py:239-287](), [examples/multiagent_envs.ipynb:62-78]()

### Relative Orbit Configuration: `relative_to_chief()`

The `relative_to_chief()` function generates satellite configurations for formation flying scenarios where deputy satellites are positioned relative to a chief satellite.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `chief_name` | `str` | Name of the chief satellite |
| `chief_orbit` | `ClassicElements` or callable | Chief's orbital elements or randomizing function |
| `deputy_relative_state` | `dict[str, np.ndarray]` | Deputy names mapped to 6D relative state `[rho_H, rho_dot_H]` |

**Workflow:**
1. The chief orbit is set (fixed or randomized)
2. Deputy relative states in Hill frame are converted to inertial coordinates
3. Deputy orbital elements are computed from inertial state vectors

```mermaid
graph TB
    INPUT["Chief Orbit<br/>Deputy Relative States"]
    CHIEF["Set Chief Orbit<br/>oe_chief"]
    CHIEF_RV["Convert to r_c, v_c<br/>elem2rv()"]
    
    DEPUTY_LOOP["For each deputy"]
    REL_STATE["Get rho_H, rho_dot_H<br/>(Hill frame relative state)"]
    HILL2CD["Convert to inertial<br/>hill2cd()"]
    RV2ELEM["Convert to orbital elements<br/>rv2elem()"]
    
    OUTPUT["Satellite argument map<br/>{satellite: {'oe': ...}}"]
    
    INPUT --> CHIEF
    CHIEF --> CHIEF_RV
    CHIEF_RV --> DEPUTY_LOOP
    DEPUTY_LOOP --> REL_STATE
    REL_STATE --> HILL2CD
    HILL2CD --> RV2ELEM
    RV2ELEM --> DEPUTY_LOOP
    DEPUTY_LOOP --> OUTPUT
```

**Sources:** [src/bsk_rl/utils/orbital.py:290-342](), [tests/unittest/utils/test_orbital.py:84-116]()

---

## TrajectorySimulator Class

The `TrajectorySimulator` class provides standalone trajectory propagation using Basilisk's simulation engine, independent of the main environment simulation. It is used primarily by satellites to pre-compute access opportunities.

### Initialization

```python
TrajectorySimulator(
    utc_init: str,                    # Simulation start time
    rN: Optional[Iterable[float]],    # Initial position [m], OR
    vN: Optional[Iterable[float]],    # Initial velocity [m/s], OR
    oe: Optional[ClassicElements],    # Orbital elements
    mu: Optional[float],              # Gravitational parameter
    dt: float = 30.0                  # Simulation timestep [s]
)
```

**Initialization Requirements:** Specify **either** `(rN, vN)` **or** `(oe, mu)`. Specifying both or neither raises a `ValueError`.

**Sources:** [src/bsk_rl/utils/orbital.py:345-395]()

### Architecture and Simulation Backend

The `TrajectorySimulator` inherits from `SimulationBaseClass.SimBaseClass` and creates a minimal Basilisk simulation with:
- Spacecraft dynamics model with initial state
- Earth gravity with spherical harmonics (GGM03S, degree 10)
- SPICE ephemeris interface for Sun position
- Eclipse model for shadow calculations
- Recorders for position, planet rotation, and eclipse state

```mermaid
graph TB
    subgraph "TrajectorySimulator Internal Structure"
        SIMBASE["SimulationBaseClass.SimBaseClass<br/>(Basilisk)"]
        INIT["_init_simulator()"]
        
        subgraph "Simulation Components"
            SC["spacecraft.Spacecraft<br/>scObject"]
            GRAV["gravBodyFactory<br/>Earth + Sun"]
            SPICE["spiceObject<br/>Ephemeris"]
            ECLIPSE["eclipse.Eclipse<br/>eclipseObject"]
        end
        
        subgraph "Recorders"
            SC_LOG["sc_state_log<br/>(position, velocity)"]
            PLANET_LOG["planet_state_log<br/>(J20002Pfix DCM)"]
            ECLIPSE_LOG["eclipse_log<br/>(shadowFactor)"]
        end
        
        subgraph "Cached Data"
            TIME_LOG["_time_log"]
            R_BN_LOG["_r_BN_N_log"]
            J2P_LOG["_J20002Pfix_log"]
            SHADOW_LOG["_shadowFactor_log"]
            ECLIPSE_STARTS["_eclipse_starts"]
            ECLIPSE_ENDS["_eclipse_ends"]
        end
    end
    
    SIMBASE -.inherits.-> INIT
    INIT --> SC
    INIT --> GRAV
    INIT --> SPICE
    INIT --> ECLIPSE
    
    SC --> SC_LOG
    SPICE --> PLANET_LOG
    ECLIPSE --> ECLIPSE_LOG
    
    SC_LOG -.extends.-> TIME_LOG
    SC_LOG -.extends.-> R_BN_LOG
    PLANET_LOG -.extends.-> J2P_LOG
    ECLIPSE_LOG -.extends.-> SHADOW_LOG
    
    SHADOW_LOG -.processes.-> ECLIPSE_STARTS
    SHADOW_LOG -.processes.-> ECLIPSE_ENDS
```

**Sources:** [src/bsk_rl/utils/orbital.py:397-454]()

### Key Methods and Properties

#### `extend_to(t: float)`

Propagates the trajectory up to time `t` seconds. If `t < sim_time`, the method returns immediately. Otherwise, the simulation executes and appends new data to internal logs.

**Sources:** [src/bsk_rl/utils/orbital.py:466-482]()

#### `next_eclipse(t: float, max_tries: int = 100) -> tuple[float, float]`

Finds the soonest eclipse start and end times after time `t`. The returned values may not correspond to the same eclipse event (e.g., if search starts during eclipse).

**Algorithm:**
1. Check if eclipse transitions exist in cached data after time `t`
2. If not found, extend trajectory and process eclipse data
3. Repeat up to `max_tries` times
4. Return `(1.0, 1.0)` if no eclipse found (e.g., high-inclination orbits)

**Sources:** [src/bsk_rl/utils/orbital.py:497-523]()

#### Position Interpolators

| Property | Returns | Coordinate System |
|----------|---------|-------------------|
| `r_BN_N` | `scipy.interpolate.interp1d` | Inertial (ECI) frame |
| `r_BP_P` | `scipy.interpolate.interp1d` | Planet-fixed (ECEF) frame |

Both interpolators use cubic interpolation and allow extrapolation. They automatically extend the trajectory to at least `3 * dt` seconds if insufficient data exists.

**Sources:** [src/bsk_rl/utils/orbital.py:525-552]()

### Usage Pattern

```python
# Initialize
ts = TrajectorySimulator(
    utc_init="2005 JUL 24 20:50:33.771 (UTC)",
    oe=random_orbit(i=45.0),
    mu=0.3986004415e15
)

# Query position at arbitrary time
position = ts.r_BN_N(1234.5)  # Interpolated position at t=1234.5s

# Find next eclipse
eclipse_start, eclipse_end = ts.next_eclipse(t=500.0)
```

**Sources:** [tests/unittest/utils/test_orbital.py:152-218]()

---

## Coordinate Transformations

The module provides functions for converting between coordinate systems commonly used in spacecraft operations.

### Geographic to Cartesian: `lla2ecef()`

Converts latitude-longitude-altitude to Earth-Centered, Earth-Fixed (ECEF) Cartesian coordinates.

**Function Signature:**
```python
def lla2ecef(lat: float, long: float, radius: float) -> np.ndarray
```

| Parameter | Unit | Description |
|-----------|------|-------------|
| `lat` | [deg] | Latitude |
| `long` | [deg] | Longitude |
| `radius` | [any] | Distance from Earth center |

**Returns:** 3D position vector in ECEF frame.

**Sources:** [src/bsk_rl/utils/orbital.py:562-574]()

### Inertial to Hill Frame

The Hill (LVLH) frame is a local orbital reference frame with:
- **x-axis**: Radial direction (toward Earth)
- **y-axis**: Along-track direction (velocity direction in circular orbit)
- **z-axis**: Cross-track direction (orbit normal)

#### `rv2HN(r_N, v_N)` - Rotation Matrix

Computes the Hill frame rotation matrix from inertial position and velocity vectors.

**Algorithm:**
```
o_r = r / |r|                          (radial unit vector)
h = r × v                               (angular momentum)
o_h = h / |h|                          (normal unit vector)
o_theta = o_h × o_r                    (along-track unit vector)
HN = [o_r; o_theta; o_h]               (rotation matrix)
```

**Sources:** [src/bsk_rl/utils/orbital.py:577-591]()

#### `rv2omega(r_N, v_N)` - Angular Velocity

Computes the angular velocity of the Hill frame with respect to the inertial frame.

**Sources:** [src/bsk_rl/utils/orbital.py:594-608]()

### Chief-Deputy Relative State Transformations

For formation flying and proximity operations, these functions convert between inertial and Hill frame relative states.

```mermaid
graph LR
    subgraph "Inertial Frame"
        RC["Chief State<br/>r_c, v_c"]
        RD["Deputy State<br/>r_d, v_d"]
    end
    
    subgraph "Hill Frame"
        RHO["Relative Position<br/>rho_H"]
        RHO_DOT["Relative Velocity<br/>rho_dot_H"]
    end
    
    RC --> CD2HILL["cd2hill()"]
    RD --> CD2HILL
    CD2HILL --> RHO
    CD2HILL --> RHO_DOT
    
    RC --> HILL2CD["hill2cd()"]
    RHO --> HILL2CD
    RHO_DOT --> HILL2CD
    HILL2CD --> RD
```

#### `cd2hill(rc_N, vc_N, rd_N, vd_N)`

Converts chief and deputy inertial states to Hill frame relative state.

**Algorithm:**
1. Compute Hill frame rotation matrix `HN` from chief state
2. Compute Hill frame angular velocity `omega_HN_N`
3. Transform relative position: `rho_H = HN @ (rd_N - rc_N)`
4. Transform relative velocity with velocity composition: `rho_dot_H = HN @ (vd_N - vc_N) - omega × rho_H`

**Sources:** [src/bsk_rl/utils/orbital.py:611-636]()

#### `hill2cd(rc_N, vc_N, rho_H, rho_dot_H)`

Inverse transformation from Hill frame relative state to deputy inertial state.

**Algorithm:**
1. Compute Hill frame rotation matrix `HN` and angular velocity `omega_HN_N`
2. Transform relative position: `rd_N = rc_N + HN.T @ rho_H`
3. Transform relative velocity: `vd_N = vc_N + HN.T @ (rho_dot_H + omega × rho_H)`

**Sources:** [src/bsk_rl/utils/orbital.py:639-664]()

**Round-Trip Consistency**: The transformations are inverses, as verified by unit tests:

```python
# Forward and backward transformation
rho_H, rho_dot_H = cd2hill(rc_N, vc_N, rd_N, vd_N)
rd_N_new, vd_N_new = hill2cd(rc_N, vc_N, rho_H, rho_dot_H)
# rd_N_new ≈ rd_N, vd_N_new ≈ vd_N
```

**Sources:** [tests/unittest/utils/test_orbital.py:220-249]()

---

## Auxiliary Functions

### `elevation(r_sat, r_target)` - Elevation Angle Calculation

Computes the elevation angle from a target on the ground to a satellite. Used extensively in access opportunity calculations to determine visibility.

**Function Signature:**
```python
def elevation(r_sat: np.ndarray, r_target: np.ndarray) -> np.ndarray
```

**Parameters:**
- `r_sat`: Satellite position(s), can be single 3D vector or array of shape `(n, 3)`
- `r_target`: Target position, single 3D vector

**Returns:** Elevation angle(s) in radians. Returns scalar for single satellite, array for multiple.

**Geometry:**
```
elevation = π/2 - arccos(r_target · (r_sat - r_target) / (|r_target| |r_sat - r_target|))
```

**Sources:** [src/bsk_rl/utils/orbital.py:158-177](), [tests/unittest/utils/test_orbital.py:137-149]()

### `fibonacci_sphere(n_points)` - Spherical Point Distribution

Generates approximately uniform point distribution on a unit sphere using the Fibonacci spiral method. Used for generating target distributions in scenarios.

**Algorithm:** Uses golden angle to create spiral pattern with points evenly distributed in both latitude and longitude.

**Sources:** [src/bsk_rl/utils/orbital.py:667-681]()

### `random_unit_vector()` - Random Direction Generator

Generates a random unit vector with uniform distribution over the unit sphere. Used for randomizing satellite orientations or perturbation directions.

**Sources:** [src/bsk_rl/utils/orbital.py:23-30]()

---

## Integration with Environment System

The utilities integrate with the broader `bsk_rl` system during environment initialization and satellite operation:

```mermaid
graph TB
    subgraph "Environment Initialization"
        ENV["GeneralSatelliteTasking<br/>or ConstellationTasking"]
        SAT_ARG_RAND["sat_arg_randomizer<br/>(walker_delta_args or relative_to_chief)"]
        SATELLITES["List of Satellites"]
    end
    
    subgraph "Satellite Configuration"
        SAT_ARGS["Satellite.sat_args_generator"]
        OE["Orbital Elements (oe)"]
        DYN["DynamicsModel"]
    end
    
    subgraph "Opportunity Calculation"
        ACCESS["AccessSatellite"]
        TRAJ_SIM["TrajectorySimulator"]
        ACCESS_CALC["calculate_access_windows()"]
        ELEVATION_CHECK["elevation() filter"]
        OPPORTUNITIES["opportunities list"]
    end
    
    ENV --> SAT_ARG_RAND
    SAT_ARG_RAND --> SATELLITES
    SATELLITES --> SAT_ARGS
    SAT_ARGS --> OE
    OE --> DYN
    
    ACCESS --> TRAJ_SIM
    TRAJ_SIM --> ACCESS_CALC
    ACCESS_CALC --> ELEVATION_CHECK
    ELEVATION_CHECK --> OPPORTUNITIES
```

**Key Integration Points:**

1. **Environment Reset:** `sat_arg_randomizer` is called with the list of satellites, returning orbital elements for each satellite via `walker_delta_args()` or `relative_to_chief()`

2. **Opportunity Calculation:** `AccessSatellite` uses `TrajectorySimulator` to propagate orbit and calculate access windows to targets, filtered by `elevation()` and other constraints

3. **Relative State Observations:** `cd2hill()` and `hill2cd()` are used by relative motion dynamics models to convert between coordinate systems for multi-satellite scenarios

**Sources:** [examples/multiagent_envs.ipynb:62-78](), [src/bsk_rl/utils/orbital.py:239-342]()

---

## Summary Table

| Category | Function/Class | Purpose |
|----------|----------------|---------|
| **Orbit Generation** | `random_orbit()` | Generate orbital elements with selective randomization |
| | `random_circular_orbit()` | Generate circular orbit elements |
| | `random_epoch()` | Generate random UTC epoch |
| | `walker_delta()` | Compute Walker-delta constellation |
| | `walker_delta_args()` | Create randomized Walker-delta configurator |
| | `relative_to_chief()` | Create relative orbit configurator |
| **Trajectory** | `TrajectorySimulator` | Standalone trajectory propagation class |
| | `extend_to()` | Extend trajectory to specified time |
| | `next_eclipse()` | Find upcoming eclipse transitions |
| | `r_BN_N`, `r_BP_P` | Position interpolators |
| **Coordinates** | `lla2ecef()` | Geographic to ECEF conversion |
| | `rv2HN()` | Inertial to Hill frame rotation matrix |
| | `rv2omega()` | Hill frame angular velocity |
| | `cd2hill()` | Chief-deputy to Hill frame relative state |
| | `hill2cd()` | Hill frame to chief-deputy state |
| **Auxiliary** | `elevation()` | Calculate elevation angles |
| | `fibonacci_sphere()` | Generate spherical point distribution |
| | `random_unit_vector()` | Generate random unit vector |

**Sources:** [src/bsk_rl/utils/orbital.py:684-700]()

---

