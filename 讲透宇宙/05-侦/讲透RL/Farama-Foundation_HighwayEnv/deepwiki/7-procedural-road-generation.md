<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 7 Procedural Road Generation · fetched 2026-11-13 -->

# Procedural Road Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/random_road_env.py](highway_env/envs/random_road_env.py)
- [highway_env/road/generation/generator.py](highway_env/road/generation/generator.py)

</details>



This page provides a high-level overview of the experimental procedural road-generation subsystem located in `highway_env/road/generation/` [highway_env/road/generation/generator.py:1-](), and the reinforcement learning environment built upon it, `RandomRoadEnv` [highway_env/envs/random_road_env.py:32-40](). Procedural generation allows `highway-env` to dynamically synthesize diverse, complex road networks—complete with arbitrary junctions, dead-ends, and boundaries—offering scalable exploration and navigation testbeds beyond fixed hand-crafted layouts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        GenEngine["Procedural Generation Engine"]
        RandEnv["Random Navigation Environment"]
        SpatialPart["Spatial Partitioning"]
    end
    subgraph "Code Entity Space"
        GenPy["highway_env/road/generation/generator.py"]
        RandEnvPy["highway_env/envs/random_road_env.py"]
        PartRoadPy["highway_env/road/partitioned_road.py"]
    end
    GenEngine --> GenPy
    RandEnv --> RandEnvPy
    SpatialPart --> PartRoadPy

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `highway_env/road/generation/generator.py:1-`, `highway_env/envs/random_road_env.py:32-40`

---

## 7.1. Generation Engine and Algorithms

The generation engine uses an agent-based skeleton growth strategy governed by Perlin-noise-varying parameters [highway_env/road/generation/generator.py:52-82] to construct road lane networks. The pipeline proceeds through multiple automated phases: random swarm skeleton growth, map rectification, twist optimization for smooth lane geometries, boundary generation with junction correction, and obstruction validation [highway_env/road/generation/generator.py:72-116]. 

Configurable parameters are defined via `default_params()` [highway_env/road/generation/generator.py:19-49], which controls target endpoint counts, agent forward speeds, maturity ages, and upper/lower bounds for Perlin-noised jitteriness, max turn speed, replication chance, and spontaneous death chance [highway_env/road/generation/generator.py:22-31]. Serialization utilities (`serialize_lanes`, `unserialize_lanes`, `save_lanes_to_disk`, and `load_lanes_from_disk`) allow generated road maps to be archived and reloaded [highway_env/road/generation/generator.py:121-204].

For deep technical details on the underlying engine code, spatial hashing gridpoint indexing (`spatial_hash.py`), junction corrections, and unit tests, see [Generation Engine and Algorithms](#7.1).

Sources: `highway_env/road/generation/generator.py:19-204`

---

## 7.2. RandomRoadEnv and PartitionedRoadNetwork

`RandomRoadEnv` is an experimental Gymnasium environment [highway_env/envs/random_road_env.py:32-40] where an agent must navigate a procedurally generated road network [highway_env/road/generation/generator.py:52-119] to reach a target `ParkingSpot` landmark [highway_env/envs/random_road_env.py:27-30] while avoiding curbs and other vehicles [highway_env/envs/random_road_env.py:37-40]. 

The environment uses a composite `DictObservation` combining lane lidars, navigation observations, and relative goal vectors [highway_env/envs/random_road_env.py:80-88]. Because procedurally generated networks can contain arbitrary geometries, `PartitionedRoadNetwork` (`partitioned_road.py`) provides spatial partitioning grids (`lane_partition_gridsize`) to optimize proximal lane queries, curb-collision checks, and lane lidars [highway_env/envs/random_road_env.py:73-75, 103]. Because of its experimental nature, instantiating `RandomRoadEnv` triggers a `HighwayEnvExperimentalWarning` [highway_env/envs/random_road_env.py:50-54].

For detailed information on reward shaping, parking score computations, spatial partitioning algorithms, and related tests, see [RandomRoadEnv and PartitionedRoadNetwork](#7.2).

```mermaid
graph TD
    subgraph "Environment and Spatial Space"
        Env["RandomRoadEnv"] --> Obs["DictObservation"]
        Env --> Network["PartitionedRoadNetwork"]
        Network --> SpatialHash["spatial_hash.py"]
        Env --> Spots["ParkingSpot Landmarks"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `highway_env/envs/random_road_env.py:27-105`, `highway_env/road/partitioned_road.py:1-`

---

