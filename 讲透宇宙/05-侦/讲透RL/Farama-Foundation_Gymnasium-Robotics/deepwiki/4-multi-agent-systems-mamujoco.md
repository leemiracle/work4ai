<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 4 Multi-Agent Systems (MaMuJoCo) · fetched 2026-12-07 -->

# Multi-Agent Systems (MaMuJoCo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/MaMuJoCo/index.md](docs/envs/MaMuJoCo/index.md)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py)

</details>



MaMuJoCo is a framework for converting single-agent MuJoCo environments into multi-agent scenarios through graph-based agent factorization. This system transforms standard Gymnasium MuJoCo environments into multi-agent versions where multiple agents control different parts of the same robot or system, enabling research into cooperative control and multi-agent reinforcement learning.

For detailed information about the core framework architecture, see [MaMuJoCo Framework Architecture](#4.1). For specifics on how environments are factorized and assets generated, see [Environment Factorization and Asset Generation](#4.2). For a complete catalog of available environments, see [Available Multi-Agent Environments](#4.3).

## System Overview

MaMuJoCo operates by taking a single-agent MuJoCo environment and partitioning its action space and observation space across multiple agents based on a graph representation of the robot's structure. Each agent controls a subset of joints and receives observations relevant to their local control region.

### MaMuJoCo Architecture

```mermaid
graph TB
    subgraph "Single-Agent Input"
        SingleEnv["Gymnasium MuJoCo Environment<br/>(e.g., Ant-v5, Humanoid-v5)"]
        GlobalAction["Global Action Space<br/>(all joint controls)"]
        GlobalObs["Global Observation Space<br/>(full state vector)"]
    end
    
    subgraph "Factorization Engine"
        GraphBuilder["get_parts_and_edges()<br/>gymnasium_robotics.mamujoco_v1"]
        NodePartitioner["Agent Partitioning<br/>Node-based factorization"]
        EdgeDefinition["HyperEdge Connections<br/>Inter-agent dependencies"]
    end
    
    subgraph "Multi-Agent Output"
        ParallelEnv["mamujoco_v1.parallel_env<br/>PettingZoo ParallelAPI"]
        AECEnv["mamujoco_v1.aec_env<br/>PettingZoo AECAPI"]
        LocalActions["map_local_actions_to_global_action()"]
        LocalObs["map_global_state_to_local_observations()"]
    end
    
    subgraph "Asset Generation"
        AssetGen["gen_asset() functions<br/>many_segment_ant.py<br/>many_segment_swimmer.py"]
        XMLTemplate["Jinja2 Templates<br/>.xml.template files"]
        CustomXML["Custom MuJoCo XML<br/>Multi-agent variants"]
    end
    
    SingleEnv --> GraphBuilder
    GlobalAction --> NodePartitioner
    GlobalObs --> NodePartitioner
    
    GraphBuilder --> NodePartitioner
    NodePartitioner --> EdgeDefinition
    
    EdgeDefinition --> ParallelEnv
    EdgeDefinition --> AECEnv
    
    ParallelEnv --> LocalActions
    ParallelEnv --> LocalObs
    AECEnv --> LocalActions
    AECEnv --> LocalObs
    
    AssetGen --> XMLTemplate
    XMLTemplate --> CustomXML
    CustomXML --> SingleEnv
```

Sources: [docs/envs/MaMuJoCo/index.md:1-215](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py:1-84](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py:1-67]()

## Core Concepts

### Agent Factorization

MaMuJoCo represents robots as graphs where:
- **Nodes** represent controllable joints or body parts
- **HyperEdges** represent relationships and dependencies between agents
- **Global Nodes** represent observations shared across all agents

The factorization process partitions these nodes into agent-specific groups, with each agent controlling a subset of the robot's degrees of freedom.

### Graph-Based Partitioning

```mermaid
graph TB
    subgraph "Factorization Process"
        UnpartitionedNodes["unpartitioned_nodes<br/>Joint groupings from get_parts_and_edges()"]
        PartitionedNodes["partitioned_nodes<br/>Agent-specific joint assignments"]
        Edges["edges<br/>HyperEdge connections"]
        GlobalNodes["global_nodes<br/>Shared observations"]
    end
    
    subgraph "Node Structure"
        NodeClass["Node(name, qpos_id, qvel_id, act_id)<br/>gymnasium_robotics.envs.multiagent_mujoco.obsk"]
        HyperEdgeClass["HyperEdge(*nodes)<br/>Defines agent relationships"]
        ExtraObs["extra_obs<br/>Custom observation functions"]
    end
    
    subgraph "Agent Factorization"
        AgentPartition["agent_factorization dict<br/>{'partition': parts, 'edges': edges, 'globals': globals}"]
        CustomFactorization["Custom factorizations<br/>User-defined partitioning schemes"]
    end
    
    UnpartitionedNodes --> PartitionedNodes
    PartitionedNodes --> AgentPartition
    Edges --> AgentPartition
    GlobalNodes --> AgentPartition
    
    NodeClass --> UnpartitionedNodes
    HyperEdgeClass --> Edges
    ExtraObs --> NodeClass
    
    AgentPartition --> CustomFactorization
```

Sources: [docs/envs/MaMuJoCo/index.md:57-78](), [docs/envs/MaMuJoCo/index.md:90-182]()

## API Structure

MaMuJoCo implements the PettingZoo API with additional utility functions for mapping between local and global action/observation spaces.

### Core API Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `mamujoco_v1.parallel_env()` | Create parallel multi-agent environment | `gymnasium_robotics.mamujoco_v1` |
| `mamujoco_v1.aec_env()` | Create AEC multi-agent environment | `gymnasium_robotics.mamujoco_v1` |
| `get_parts_and_edges()` | Extract graph structure from environment | `gymnasium_robotics.mamujoco_v1` |
| `map_local_actions_to_global_action()` | Convert agent actions to global action | `gymnasium_robotics.mamujoco_v1.parallel_env` |
| `map_global_action_to_local_actions()` | Convert global action to agent actions | `gymnasium_robotics.mamujoco_v1.parallel_env` |
| `map_global_state_to_local_observations()` | Convert global state to agent observations | `gymnasium_robotics.mamujoco_v1.parallel_env` |
| `map_local_observations_to_global_state()` | Convert agent observations to global state | `gymnasium_robotics.mamujoco_v1.parallel_env` |

Sources: [docs/envs/MaMuJoCo/index.md:18-36](), [docs/envs/MaMuJoCo/index.md:42-44]()

## Environment Types

MaMuJoCo supports two categories of multi-agent environments:

### Factorized Standard Environments

Multi-agent versions of standard Gymnasium MuJoCo environments:
- **Ant**: Various factorizations (2x4, 4x2, 8x1)
- **Humanoid**: Joint-based partitioning
- **HalfCheetah**: Leg-based coordination
- **Swimmer**: Segment-based control
- **Walker2d**: Lower/upper body factorization

### Complex Multi-Agent Environments

Custom environments designed specifically for multi-agent research:
- **ManySegmentSwimmer**: Dynamically generated multi-segment swimmers
- **ManySegmentAnt**: Coupled ant segments with shared locomotion
- **Custom Robot Factorizations**: Support for arbitrary robot models

Sources: [docs/envs/MaMuJoCo/index.md:12-16](), [docs/envs/MaMuJoCo/index.md:200-214]()

## Asset Generation System

For complex multi-agent scenarios, MaMuJoCo includes asset generation utilities that create custom MuJoCo XML files using Jinja2 templating.

### Dynamic Asset Creation

```mermaid
graph LR
    subgraph "Asset Generation Pipeline"
        GenAsset["gen_asset(n_segs, asset_path)<br/>many_segment_*.py"]
        Jinja2["Jinja2 Template Engine<br/>XML template processing"]
        XMLTemplate["*.xml.template files<br/>Parameterized robot definitions"]
        GeneratedXML["Generated MuJoCo XML<br/>Custom robot configurations"]
    end
    
    subgraph "Template Components"
        BodyTemplate["body_str_template<br/>Robot body definitions"]
        ActuatorTemplate["actuator_str_template<br/>Motor and joint controls"]
        ParameterLoop["Parameter loops<br/>Dynamic segment generation"]
    end
    
    GenAsset --> Jinja2
    Jinja2 --> XMLTemplate
    XMLTemplate --> GeneratedXML
    
    BodyTemplate --> XMLTemplate
    ActuatorTemplate --> XMLTemplate
    ParameterLoop --> XMLTemplate
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py:16-67](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py:16-84]()

## Integration with PettingZoo

MaMuJoCo environments implement both PettingZoo APIs:

- **Parallel API**: All agents act simultaneously (`parallel_env`)
- **AEC API**: Agents act sequentially in turns (`aec_env`)

Both APIs maintain consistency with the underlying MuJoCo physics simulation while providing the standard multi-agent environment interface expected by multi-agent reinforcement learning algorithms.

Sources: [docs/envs/MaMuJoCo/index.md:19-37]()

## Version History

The current version (v1) is based on Gymnasium MuJoCo-v5 and includes optimized runtime performance, enhanced mapping functions, and support for environment wrappers. The system evolved from the original `multiagent_mujoco` repository to provide better integration with modern RL frameworks.

Sources: [docs/envs/MaMuJoCo/index.md:186-197]()

---

