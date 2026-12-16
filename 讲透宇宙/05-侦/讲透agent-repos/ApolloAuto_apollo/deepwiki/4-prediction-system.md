<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 4 Prediction System · fetched 2026-11-19 -->

# Prediction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/prediction/common/junction_analyzer.cc](modules/prediction/common/junction_analyzer.cc)
- [modules/prediction/common/junction_analyzer.h](modules/prediction/common/junction_analyzer.h)
- [modules/prediction/common/junction_analyzer_test.cc](modules/prediction/common/junction_analyzer_test.cc)
- [modules/prediction/common/message_process.cc](modules/prediction/common/message_process.cc)
- [modules/prediction/common/message_process.h](modules/prediction/common/message_process.h)
- [modules/prediction/common/prediction_constants.h](modules/prediction/common/prediction_constants.h)
- [modules/prediction/common/prediction_gflags.cc](modules/prediction/common/prediction_gflags.cc)
- [modules/prediction/common/prediction_gflags.h](modules/prediction/common/prediction_gflags.h)
- [modules/prediction/conf/prediction_conf.pb.txt](modules/prediction/conf/prediction_conf.pb.txt)
- [modules/prediction/container/obstacles/obstacle.cc](modules/prediction/container/obstacles/obstacle.cc)
- [modules/prediction/container/obstacles/obstacle.h](modules/prediction/container/obstacles/obstacle.h)
- [modules/prediction/container/obstacles/obstacles_container.cc](modules/prediction/container/obstacles/obstacles_container.cc)
- [modules/prediction/container/obstacles/obstacles_container.h](modules/prediction/container/obstacles/obstacles_container.h)
- [modules/prediction/data/jointly_prediction_planning_vehicle_cpu_model.pt](modules/prediction/data/jointly_prediction_planning_vehicle_cpu_model.pt)
- [modules/prediction/data/jointly_prediction_planning_vehicle_model.pt](modules/prediction/data/jointly_prediction_planning_vehicle_model.pt)
- [modules/prediction/data/pedestrian_interaction_position_embedding.pt](modules/prediction/data/pedestrian_interaction_position_embedding.pt)
- [modules/prediction/data/pedestrian_interaction_prediction_layer.pt](modules/prediction/data/pedestrian_interaction_prediction_layer.pt)
- [modules/prediction/data/pedestrian_interaction_single_lstm.pt](modules/prediction/data/pedestrian_interaction_single_lstm.pt)
- [modules/prediction/data/pedestrian_interaction_social_embedding.pt](modules/prediction/data/pedestrian_interaction_social_embedding.pt)
- [modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.cc](modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.cc)
- [modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.h](modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.h)
- [modules/prediction/evaluator/evaluator.h](modules/prediction/evaluator/evaluator.h)
- [modules/prediction/evaluator/evaluator_manager.cc](modules/prediction/evaluator/evaluator_manager.cc)
- [modules/prediction/evaluator/evaluator_manager.h](modules/prediction/evaluator/evaluator_manager.h)
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc](modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc)
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h](modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h)
- [modules/prediction/evaluator/vehicle/cost_evaluator.cc](modules/prediction/evaluator/vehicle/cost_evaluator.cc)
- [modules/prediction/evaluator/vehicle/cost_evaluator.h](modules/prediction/evaluator/vehicle/cost_evaluator.h)
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc](modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h](modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.cc](modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.cc)
- [modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h](modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.cc](modules/prediction/evaluator/vehicle/junction_map_evaluator.cc)
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.h](modules/prediction/evaluator/vehicle/junction_map_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc](modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h](modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator_test.cc](modules/prediction/evaluator/vehicle/junction_mlp_evaluator_test.cc)
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc](modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc)
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.h](modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.h)
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc](modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc)
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h](modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h)
- [modules/prediction/evaluator/vehicle/mlp_evaluator.cc](modules/prediction/evaluator/vehicle/mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/mlp_evaluator.h](modules/prediction/evaluator/vehicle/mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc](modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc)
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.h](modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.h)
- [modules/prediction/prediction_component.cc](modules/prediction/prediction_component.cc)
- [modules/prediction/prediction_component.h](modules/prediction/prediction_component.h)
- [modules/prediction/predictor/junction/junction_predictor_test.cc](modules/prediction/predictor/junction/junction_predictor_test.cc)
- [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc](modules/prediction/predictor/move_sequence/move_sequence_predictor.cc)
- [modules/prediction/predictor/move_sequence/move_sequence_predictor.h](modules/prediction/predictor/move_sequence/move_sequence_predictor.h)
- [modules/prediction/predictor/predictor_manager.cc](modules/prediction/predictor/predictor_manager.cc)
- [modules/prediction/predictor/predictor_manager.h](modules/prediction/predictor/predictor_manager.h)
- [modules/prediction/predictor/predictor_manager_test.cc](modules/prediction/predictor/predictor_manager_test.cc)
- [modules/prediction/proto/prediction_conf.proto](modules/prediction/proto/prediction_conf.proto)
- [modules/prediction/submodules/evaluator_submodule.cc](modules/prediction/submodules/evaluator_submodule.cc)
- [modules/prediction/submodules/evaluator_submodule.h](modules/prediction/submodules/evaluator_submodule.h)
- [modules/prediction/submodules/predictor_submodule.cc](modules/prediction/submodules/predictor_submodule.cc)
- [modules/prediction/submodules/predictor_submodule.h](modules/prediction/submodules/predictor_submodule.h)
- [modules/prediction/submodules/submodule_output.cc](modules/prediction/submodules/submodule_output.cc)
- [modules/prediction/submodules/submodule_output.h](modules/prediction/submodules/submodule_output.h)
- [modules/tools/prediction/data_pipelines/scripts/records_to_dump_records.sh](modules/tools/prediction/data_pipelines/scripts/records_to_dump_records.sh)

</details>



The Prediction System forecasts the future trajectories and behaviors of detected obstacles in the autonomous vehicle's environment. This system processes perception data to generate probabilistic predictions of where vehicles, pedestrians, and other dynamic objects will move over the next several seconds, enabling the planning system to make informed decisions about the ego vehicle's path.

For information about perception obstacle detection, see [Perception System](#3). For trajectory planning that uses these predictions, see [Planning System](#5).

## System Architecture

The Prediction System operates as a key component in Apollo's perception-planning pipeline, transforming detected obstacles into predicted future trajectories through a multi-stage evaluation and prediction process.

```mermaid
graph TB
    subgraph "Input Sources"
        PERCEPTION[("PerceptionObstacles<br/>obstacle positions, velocities")]
        LOCALIZATION[("LocalizationEstimate<br/>ego vehicle pose")]
        PLANNING_TRAJ[("ADCTrajectory<br/>planned ego trajectory")]
        STORYTELLING[("Stories<br/>scenario context")]
    end
    
    subgraph "Core Processing Pipeline"
        PRED_COMPONENT["PredictionComponent<br/>main entry point"]
        OBSTACLES_CONTAINER["ObstaclesContainer<br/>obstacle lifecycle management"]
        SCENARIO_MANAGER["ScenarioManager<br/>context classification"]
        
        subgraph "Evaluation Stage"
            EVALUATOR_MGR["EvaluatorManager<br/>behavior assessment"]
            CRUISE_EVAL["CruiseMLPEvaluator<br/>highway scenarios"]
            JUNCTION_EVAL["JunctionMLPEvaluator<br/>intersection scenarios"]
            SEMANTIC_EVAL["SemanticLSTMEvaluator<br/>map-aware evaluation"]
            VECTORNET_EVAL["VectornetEvaluator<br/>graph neural networks"]
        end
        
        subgraph "Prediction Stage"
            PREDICTOR_MGR["PredictorManager<br/>trajectory generation"]
            LANE_SEQ_PRED["LaneSequencePredictor<br/>lane-following paths"]
            MOVE_SEQ_PRED["MoveSequencePredictor<br/>lane-change maneuvers"]
            FREE_MOVE_PRED["FreeMovePredictorr<br/>off-road movement"]
        end
    end
    
    subgraph "Output"
        PREDICTION_OBS[("PredictionObstacles<br/>trajectory probabilities")]
    end
    
    PERCEPTION --> PRED_COMPONENT
    LOCALIZATION --> PRED_COMPONENT  
    PLANNING_TRAJ --> PRED_COMPONENT
    STORYTELLING --> PRED_COMPONENT
    
    PRED_COMPONENT --> OBSTACLES_CONTAINER
    OBSTACLES_CONTAINER --> SCENARIO_MANAGER
    SCENARIO_MANAGER --> EVALUATOR_MGR
    
    EVALUATOR_MGR --> CRUISE_EVAL
    EVALUATOR_MGR --> JUNCTION_EVAL
    EVALUATOR_MGR --> SEMANTIC_EVAL
    EVALUATOR_MGR --> VECTORNET_EVAL
    
    EVALUATOR_MGR --> PREDICTOR_MGR
    PREDICTOR_MGR --> LANE_SEQ_PRED
    PREDICTOR_MGR --> MOVE_SEQ_PRED
    PREDICTOR_MGR --> FREE_MOVE_PRED
    
    PREDICTOR_MGR --> PREDICTION_OBS
```

**Sources:** [modules/prediction/prediction_component.cc:1-320](), [modules/prediction/evaluator/evaluator_manager.cc:1-543](), [modules/prediction/predictor/predictor_manager.cc:1-400]()

## Data Processing Flow

The prediction system processes incoming data through a structured pipeline that transforms raw perception data into probabilistic trajectory forecasts.

```mermaid
graph LR
    subgraph "Message Processing"
        MSG_PROC["MessageProcess::OnPerception<br/>coordinate data ingestion"]
        CONTAINER_PROC["ContainerProcess<br/>obstacle lifecycle management"]
    end
    
    subgraph "Obstacle Analysis"
        PRIORITIZER["ObstaclesPrioritizer<br/>assign priority levels"]
        INTERACTION_FILTER["InteractionFilter<br/>detect interactive obstacles"]
        LANE_GRAPH["BuildLaneGraph<br/>analyze lane relationships"]
        JUNCTION_FEATURE["BuildJunctionFeature<br/>junction-specific analysis"]
    end
    
    subgraph "Prediction Pipeline"
        EVALUATOR_RUN["EvaluatorManager::Run<br/>assess obstacle behaviors"]
        PREDICTOR_RUN["PredictorManager::Run<br/>generate trajectories"]
        VALIDATION["ValidationChecker<br/>verify trajectory validity"]
    end
    
    MSG_PROC --> CONTAINER_PROC
    CONTAINER_PROC --> PRIORITIZER
    PRIORITIZER --> INTERACTION_FILTER
    INTERACTION_FILTER --> LANE_GRAPH
    LANE_GRAPH --> JUNCTION_FEATURE
    JUNCTION_FEATURE --> EVALUATOR_RUN
    EVALUATOR_RUN --> PREDICTOR_RUN
    PREDICTOR_RUN --> VALIDATION
```

**Sources:** [modules/prediction/common/message_process.cc:186-257](), [modules/prediction/common/message_process.cc:97-184]()

## Obstacle Management System

The `ObstaclesContainer` manages the complete lifecycle of detected obstacles, maintaining historical data and spatial relationships essential for accurate prediction.

### Obstacle Data Structure

The `Obstacle` class represents individual tracked objects with comprehensive state information:

| Field | Type | Purpose |
|-------|------|---------|
| `id_` | int | Unique identifier from perception |
| `type_` | PerceptionObstacle::Type | VEHICLE, PEDESTRIAN, BICYCLE, etc. |
| `feature_history_` | deque<Feature> | Temporal sequence of observed states |
| `current_lanes_` | vector<LaneInfo> | Associated lane segments |
| `obstacle_conf_` | ObstacleConf | Evaluator/predictor configuration |

**Sources:** [modules/prediction/container/obstacles/obstacle.h:52-353](), [modules/prediction/container/obstacles/obstacle.cc:54-100]()

### Container Operations

```mermaid
graph TB
    subgraph "Obstacle Lifecycle"
        INSERT["Insert<br/>add new perception data"]
        UPDATE["InsertPerceptionObstacle<br/>update existing obstacle"]
        LANE_ANALYSIS["SetCurrentLanes<br/>analyze lane relationships"]
        MOTION_STATUS["SetMotionStatus<br/>classify movement patterns"]
        HISTORY_TRIM["DiscardOutdatedHistory<br/>maintain sliding window"]
    end
    
    subgraph "Spatial Analysis"  
        LANE_GRAPH_BUILD["BuildLaneGraph<br/>construct lane sequences"]
        JUNCTION_BUILD["BuildJunctionFeature<br/>analyze intersection context"]
        NEARBY_OBS["SetNearbyObstacles<br/>identify spatial relationships"]
    end
    
    INSERT --> UPDATE
    UPDATE --> LANE_ANALYSIS
    LANE_ANALYSIS --> MOTION_STATUS
    MOTION_STATUS --> HISTORY_TRIM
    HISTORY_TRIM --> LANE_GRAPH_BUILD
    LANE_GRAPH_BUILD --> JUNCTION_BUILD
    JUNCTION_BUILD --> NEARBY_OBS
```

**Sources:** [modules/prediction/container/obstacles/obstacles_container.cc:220-259](), [modules/prediction/container/obstacles/obstacle.cc:630-704](), [modules/prediction/container/obstacles/obstacle.cc:804-906]()

### Obstacle Classification

The system categorizes obstacles into priority levels and interaction types to optimize computational resources:

```mermaid
graph LR
    subgraph "Priority Classification"
        IGNORE["IGNORE<br/>static or irrelevant"]
        NORMAL["NORMAL<br/>standard processing"]
        CAUTION["CAUTION<br/>high-priority threats"]
    end
    
    subgraph "Interaction Analysis"
        INTERACTIVE["Interactive<br/>affects ego trajectory"]
        NON_INTERACTIVE["Non-interactive<br/>independent movement"]
    end
    
    subgraph "Scenario Context"
        ON_LANE["ON_LANE<br/>following road structure"]
        IN_JUNCTION["IN_JUNCTION<br/>intersection behavior"]
        OFF_LANE["OFF_LANE<br/>unconstrained movement"]
    end
```

**Sources:** [modules/prediction/container/obstacles/obstacle.cc:123-128](), [modules/prediction/scenario/prioritization/obstacles_prioritizer.h:1-100]()

## Trajectory Evaluation Framework

The `EvaluatorManager` coordinates multiple specialized evaluators that assess obstacle behavior patterns and assign probabilities to potential future actions.

### Evaluator Selection Logic

```mermaid
graph TB
    subgraph "Vehicle Evaluation"
        VEHICLE_CHECK{"obstacle->type() == VEHICLE"}
        CAUTION_CHECK{"obstacle->IsCaution()"}
        JUNCTION_CHECK{"obstacle->IsNearJunction()"}
        LANE_CHECK{"obstacle->IsOnLane()"}
        
        VECTORNET["VectornetEvaluator<br/>caution vehicles"]
        CRUISE_MLP["CruiseMLPEvaluator<br/>highway scenarios"]
        JUNCTION_MLP["JunctionMLPEvaluator<br/>intersection scenarios"]
        LANE_SCANNING["LaneScanningEvaluator<br/>multi-lane analysis"]
    end
    
    subgraph "Pedestrian Evaluation"
        PED_CHECK{"obstacle->type() == PEDESTRIAN"}
        SEMANTIC_LSTM["SemanticLSTMEvaluator<br/>map-aware prediction"]
        MULTI_AGENT["MultiAgentEvaluator<br/>interaction modeling"]
    end
    
    VEHICLE_CHECK -->|Yes| CAUTION_CHECK
    CAUTION_CHECK -->|Yes| JUNCTION_CHECK
    JUNCTION_CHECK -->|Yes| VECTORNET
    JUNCTION_CHECK -->|No| VECTORNET
    CAUTION_CHECK -->|No| LANE_CHECK
    LANE_CHECK -->|Yes| CRUISE_MLP
    LANE_CHECK -->|No| JUNCTION_MLP
    
    PED_CHECK -->|Yes| SEMANTIC_LSTM
    SEMANTIC_LSTM --> MULTI_AGENT
```

**Sources:** [modules/prediction/evaluator/evaluator_manager.cc:269-369](), [modules/prediction/conf/prediction_conf.pb.txt:70-130]()

### Machine Learning Models

The evaluators employ various neural network architectures optimized for different prediction scenarios:

| Evaluator | Model Type | Input Features | Use Case |
|-----------|------------|----------------|----------|
| `CruiseMLPEvaluator` | Multi-layer Perceptron | Historical positions, lane features | Highway driving |
| `JunctionMLPEvaluator` | MLP with directional encoding | Position history, junction geometry | Intersection navigation |
| `SemanticLSTMEvaluator` | LSTM with CNN feature extraction | RGB semantic maps, position history | Complex urban scenarios |
| `VectornetEvaluator` | Graph Neural Network | Vectorized road network, agent states | High-priority threats |

**Sources:** [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:47-140](), [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:58-162](), [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc:34-150]()

### Feature Extraction Pipeline

```mermaid
graph LR
    subgraph "Obstacle Features"
        POS_HIST["Position History<br/>trajectory sequence"]
        VEL_FEAT["Velocity Features<br/>speed, heading, acceleration"]
        LANE_FEAT["Lane Features<br/>lane position, angle difference"]
    end
    
    subgraph "Environmental Features"
        LANE_GRAPH["Lane Graph<br/>possible lane sequences"]
        JUNCTION_FEAT["Junction Features<br/>exit points, distances"]
        SEMANTIC_MAP["Semantic Map<br/>RGB feature images"]
    end
    
    subgraph "Interaction Features"
        EGO_REL["Ego Vehicle Relations<br/>relative position, velocity"]
        NEARBY_OBS["Nearby Obstacles<br/>spatial density, interactions"]
    end
    
    POS_HIST --> VEL_FEAT
    VEL_FEAT --> LANE_FEAT
    LANE_GRAPH --> JUNCTION_FEAT
    JUNCTION_FEAT --> SEMANTIC_MAP
    EGO_REL --> NEARBY_OBS
```

**Sources:** [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:177-298](), [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:208-360]()

## Trajectory Prediction Generation

The `PredictorManager` generates concrete trajectory sequences based on evaluator assessments, producing probabilistic paths for each obstacle.

### Predictor Architecture

```mermaid
graph TB
    subgraph "Predictor Selection"
        PRED_SELECT["PredictorManager::PredictObstacle<br/>select appropriate predictor"]
        STATIC_CHECK{"obstacle->IsStill()"}
        IGNORE_CHECK{"obstacle->ToIgnore()"}
        SCENARIO_CHECK{"scenario analysis"}
    end
    
    subgraph "Trajectory Generators"
        EMPTY_PRED["EmptyPredictor<br/>no prediction needed"]
        LANE_SEQ["LaneSequencePredictor<br/>follow lane structure"]
        MOVE_SEQ["MoveSequencePredictor<br/>lane changing maneuvers"]
        FREE_MOVE["FreeMovePredictorr<br/>unconstrained movement"]
        JUNCTION_PRED["JunctionPredictor<br/>intersection behavior"]
    end
    
    subgraph "Output Generation"
        TRAJ_POINTS["Generate TrajectoryPoints<br/>position, velocity, time"]
        PROB_ASSIGN["Assign Probabilities<br/>likelihood weights"]
        VALIDATION_CHECK["Validate Trajectories<br/>physics constraints"]
    end
    
    PRED_SELECT --> STATIC_CHECK
    STATIC_CHECK -->|Yes| EMPTY_PRED
    STATIC_CHECK -->|No| IGNORE_CHECK
    IGNORE_CHECK -->|Yes| EMPTY_PRED
    IGNORE_CHECK -->|No| SCENARIO_CHECK
    
    SCENARIO_CHECK --> LANE_SEQ
    SCENARIO_CHECK --> MOVE_SEQ
    SCENARIO_CHECK --> FREE_MOVE
    SCENARIO_CHECK --> JUNCTION_PRED
    
    LANE_SEQ --> TRAJ_POINTS
    MOVE_SEQ --> TRAJ_POINTS
    FREE_MOVE --> TRAJ_POINTS
    JUNCTION_PRED --> TRAJ_POINTS
    
    TRAJ_POINTS --> PROB_ASSIGN
    PROB_ASSIGN --> VALIDATION_CHECK
```

**Sources:** [modules/prediction/predictor/predictor_manager.cc:232-290](), [modules/prediction/predictor/predictor_manager.cc:145-178]()

### Lane Sequence Prediction

The `LaneSequencePredictor` generates trajectories that follow road structure, incorporating lane-changing possibilities and traffic rule compliance.

**Key Parameters:**
- `FLAGS_prediction_trajectory_time_length`: Prediction horizon (6.0 seconds)
- `FLAGS_prediction_trajectory_time_resolution`: Time step resolution (0.1 seconds)
- `FLAGS_lane_change_dist`: Distance threshold for lane changes (10.0 meters)

**Sources:** [modules/prediction/common/prediction_gflags.cc:24-29](), [modules/prediction/predictor/lane_sequence/lane_sequence_predictor.cc:1-400]()

### Move Sequence Prediction

The `MoveSequencePredictor` models complex maneuvers like lane changes, incorporating polynomial trajectory generation for smooth path planning.

```mermaid
graph LR
    subgraph "Maneuver Planning"
        LANE_ANALYZE["Analyze Current Lane<br/>position, heading, curvature"]
        TARGET_SELECT["Select Target Lane<br/>feasibility assessment"]
        TIMING_OPT["Optimize Timing<br/>time to lane center"]
    end
    
    subgraph "Trajectory Generation"
        POLY_GEN["Polynomial Generation<br/>quintic trajectory curves"]
        LATERAL_PROF["Lateral Profile<br/>smooth lane transition"]
        LONGITUDINAL_PROF["Longitudinal Profile<br/>speed adaptation"]
    end
    
    subgraph "Validation"
        PHYSICS_CHECK["Physics Constraints<br/>acceleration limits"]
        COMFORT_CHECK["Comfort Metrics<br/>jerk minimization"]
        COLLISION_CHECK["Collision Avoidance<br/>safety verification"]
    end
    
    LANE_ANALYZE --> TARGET_SELECT
    TARGET_SELECT --> TIMING_OPT
    TIMING_OPT --> POLY_GEN
    POLY_GEN --> LATERAL_PROF
    LATERAL_PROF --> LONGITUDINAL_PROF
    LONGITUDINAL_PROF --> PHYSICS_CHECK
    PHYSICS_CHECK --> COMFORT_CHECK
    COMFORT_CHECK --> COLLISION_CHECK
```

**Sources:** [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc:38-114](), [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc:116-300]()

## Configuration and Model Management

The system supports configurable evaluator and predictor selection through protobuf configurations and manages multiple machine learning models for different scenarios.

### Configuration Structure

The `PredictionConf` protocol buffer defines obstacle-specific evaluation and prediction strategies:

```protobuf
obstacle_conf {
  obstacle_type: VEHICLE
  obstacle_status: ON_LANE
  priority_type: CAUTION
  evaluator_type: VECTORNET_EVALUATOR
  predictor_type: EXTRAPOLATION_PREDICTOR
}

obstacle_conf {
  obstacle_type: VEHICLE
  obstacle_status: IN_JUNCTION
  priority_type: NORMAL
  evaluator_type: JUNCTION_MLP_EVALUATOR
  predictor_type: LANE_SEQUENCE_PREDICTOR
}
```

**Sources:** [modules/prediction/conf/prediction_conf.pb.txt:70-97](), [modules/prediction/proto/prediction_conf.proto:8-55]()

### Model File Management

The system manages PyTorch model files for different evaluation scenarios:

| Model File | Evaluator | Device Support |
|------------|-----------|----------------|
| `torch_vehicle_cruise_go_file` | CruiseMLPEvaluator | GPU/CPU |
| `torch_vehicle_junction_mlp_file` | JunctionMLPEvaluator | GPU/CPU |
| `torch_vehicle_semantic_lstm_file` | SemanticLSTMEvaluator | GPU/CPU |
| `torch_vehicle_vectornet_file` | VectornetEvaluator | GPU/CPU |

**Sources:** [modules/prediction/common/prediction_gflags.cc:197-211](), [modules/prediction/evaluator/evaluator_manager.cc:477-534]()

### Runtime Configuration Flags

Key system parameters controlled through gflags:

| Flag | Default | Purpose |
|------|---------|---------|
| `enable_semantic_map` | true | Enable semantic map features |
| `enable_multi_thread` | varies | Parallel processing control |
| `max_num_obstacles` | 300 | Container capacity limit |
| `prediction_trajectory_time_length` | 6.0 | Prediction time horizon |

**Sources:** [modules/prediction/common/prediction_gflags.cc:21-386]()

---

