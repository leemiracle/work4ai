<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 5 Planning System · fetched 2026-11-19 -->

# Planning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cyber/conf/example_sched_choreography.conf](cyber/conf/example_sched_choreography.conf)
- [cyber/conf/example_sched_classic.conf](cyber/conf/example_sched_classic.conf)
- [modules/planning/scenarios/lane_follow/BUILD](modules/planning/scenarios/lane_follow/BUILD)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc](modules/planning/scenarios/lane_follow/lane_follow_scenario.cc)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario.h](modules/planning/scenarios/lane_follow/lane_follow_scenario.h)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc](modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc)

</details>



## Purpose and Scope

The Planning System is responsible for generating safe and feasible trajectories for autonomous vehicle navigation. It processes environmental context from the Prediction System and vehicle state information to produce path and speed profiles that the Control System can execute. The planning system operates through a scenario-based architecture, dynamically selecting appropriate planning strategies based on current driving conditions.

For information about trajectory prediction and obstacle behavior forecasting, see [Prediction System](#4). For vehicle control implementation details, see [Control System](#6).

## System Architecture

The Planning System operates as a central component in Apollo's autonomous driving pipeline, receiving inputs from multiple sources and coordinating with downstream control systems.

### Planning System Overview

```mermaid
graph TB
    subgraph "Input Sources"
        PRED["Prediction System<br/>Obstacle trajectories<br/>Behavior forecasts"]
        LOC["Localization<br/>Vehicle state<br/>Position data"]
        MAP["HD Map<br/>Lane geometry<br/>Traffic rules"]
    end
    
    subgraph "Planning Core"
        FRAME["Frame<br/>Current context<br/>Environment state"]
        SCENARIO_MGR["Scenario Manager<br/>LaneFollowScenario<br/>Scenario selection"]
        REF_LINE["Reference Line Info<br/>Lane geometry<br/>Drivable boundaries"]
    end
    
    subgraph "Decision Components"
        PATH_BOUNDS["Path Bounds Decider<br/>Drivable area<br/>Obstacle constraints"]
        SPEED_BOUNDS["Speed Bounds Decider<br/>Speed limits<br/>ST boundaries"]
        TRAJECTORY_GEN["Trajectory Generation<br/>Path planning<br/>Speed profiling"]
    end
    
    subgraph "Output"
        CONTROL_CMD["Control Commands<br/>Path points<br/>Speed profiles"]
    end
    
    PRED --> FRAME
    LOC --> FRAME
    MAP --> REF_LINE
    
    FRAME --> SCENARIO_MGR
    REF_LINE --> SCENARIO_MGR
    
    SCENARIO_MGR --> PATH_BOUNDS
    PATH_BOUNDS --> SPEED_BOUNDS
    SPEED_BOUNDS --> TRAJECTORY_GEN
    
    TRAJECTORY_GEN --> CONTROL_CMD
```

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:30-35](), [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc:29-41]()

## Core Components

### Frame Management

The `Frame` class serves as the central data structure that aggregates all relevant information for a single planning cycle, including vehicle state, environmental context, and reference line information.

### Scenario-Based Planning

The planning system uses a scenario-based architecture where different planning strategies are applied based on current driving conditions. The `Scenario` base class provides the interface for scenario implementations.

### Scenario Manager Implementation

```mermaid
graph TB
    subgraph "Scenario Framework"
        SCENARIO_BASE["Scenario (Base Class)<br/>planning_interface_base"]
        LANE_FOLLOW["LaneFollowScenario<br/>modules/planning/scenarios/lane_follow"]
        OTHER_SCENARIOS["Other Scenarios<br/>Side pass, Park and go"]
    end
    
    subgraph "Scenario Selection Logic"
        TRANSFERABLE["IsTransferable()<br/>Scenario transition logic<br/>Planning command validation"]
        CONTEXT["ScenarioContext<br/>State management<br/>Configuration data"]
    end
    
    subgraph "Plugin System"
        PLUGIN_MGR["CYBER_PLUGIN_MANAGER<br/>Dynamic loading<br/>Scenario registration"]
        FACTORY["Scenario Factory<br/>Runtime instantiation"]
    end
    
    SCENARIO_BASE --> LANE_FOLLOW
    SCENARIO_BASE --> OTHER_SCENARIOS
    
    LANE_FOLLOW --> TRANSFERABLE
    TRANSFERABLE --> CONTEXT
    
    PLUGIN_MGR --> FACTORY
    FACTORY --> LANE_FOLLOW
```

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:40-49](), [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:51-52]()

## Lane Follow Scenario

The `LaneFollowScenario` class represents the most common driving scenario where the vehicle follows lane markings and maintains proper lane positioning.

### Scenario Transferability Logic

The scenario system uses transferability logic to determine when to switch between different planning scenarios:

```mermaid
graph LR
    subgraph "Transfer Conditions"
        CMD_CHECK["Planning Command Check<br/>lane_follow_command()"]
        REF_LINE_CHECK["Reference Line Validation<br/>reference_line_info().empty()"]
        SCENARIO_CHECK["Previous Scenario<br/>other_scenario == nullptr"]
    end
    
    subgraph "LaneFollowScenario::IsTransferable()"
        VALIDATION["Validation Logic<br/>All conditions must pass"]
        RESULT["Transfer Decision<br/>true/false"]
    end
    
    CMD_CHECK --> VALIDATION
    REF_LINE_CHECK --> VALIDATION
    SCENARIO_CHECK --> VALIDATION
    VALIDATION --> RESULT
```

The `IsTransferable` method in `LaneFollowScenario` implements specific logic for determining when the lane follow scenario should be active:

- Validates presence of `lane_follow_command` in the planning command
- Ensures reference line information is available 
- Allows transfer from any previous scenario when conditions are met

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc:29-41]()

### Plugin Architecture Integration

The planning system leverages Apollo's plugin architecture for dynamic scenario loading:

```mermaid
graph TB
    subgraph "Build System"
        APOLLO_PLUGIN["apollo_plugin<br/>liblane_follow_scenario.so"]
        BUILD_DEPS["Build Dependencies<br/>planning_interface_base<br/>common utilities"]
    end
    
    subgraph "Runtime Loading"
        CYBER_PLUGIN["CYBER_PLUGIN_MANAGER_REGISTER_PLUGIN<br/>LaneFollowScenario registration"]
        SCENARIO_FACTORY["Scenario Factory<br/>Dynamic instantiation"]
    end
    
    subgraph "Core Dependencies"
        FRAME_DEP["Frame & ReferenceLineInfo<br/>pnc_point.pb.h<br/>planning.pb.h"]
        STATUS["Common Status<br/>Error handling"]
    end
    
    APOLLO_PLUGIN --> CYBER_PLUGIN
    CYBER_PLUGIN --> SCENARIO_FACTORY
    BUILD_DEPS --> FRAME_DEP
    FRAME_DEP --> STATUS
```

Sources: [modules/planning/scenarios/lane_follow/BUILD:15-40](), [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:51-52]()

## Integration with Cyber RT Framework

The Planning System integrates with Cyber RT's scheduling system to ensure real-time performance and proper task prioritization.

### Scheduler Configuration for Planning Tasks

```mermaid
graph TB
    subgraph "Classic Scheduler Policy"
        CLASSIC_GROUPS["Task Groups<br/>group1, group2"]
        PROCESSOR_CONFIG["Processor Configuration<br/>SCHED_OTHER, SCHED_FIFO<br/>CPU affinity settings"]
        TASK_PRIO["Task Priorities<br/>0-3 priority levels"]
    end
    
    subgraph "Choreography Scheduler Policy"
        CHOREO_PROC["Choreography Processors<br/>SCHED_FIFO priority<br/>Dedicated CPU cores"]
        POOL_PROC["Pool Processors<br/>SCHED_OTHER<br/>General purpose tasks"]
        TASK_ASSIGNMENT["Task Assignment<br/>Processor-specific tasks"]
    end
    
    subgraph "Planning Task Integration"
        PLANNING_TASKS["Planning Tasks<br/>Scenario execution<br/>Trajectory generation"]
        RT_CONSTRAINTS["Real-time Constraints<br/>Deadline guarantees"]
    end
    
    CLASSIC_GROUPS --> PLANNING_TASKS
    CHOREO_PROC --> PLANNING_TASKS
    PLANNING_TASKS --> RT_CONSTRAINTS
```

Sources: [cyber/conf/example_sched_classic.conf:17-56](), [cyber/conf/example_sched_choreography.conf:17-56]()

## Testing and Validation

The planning system includes comprehensive testing infrastructure to validate scenario behavior and integration:

### Test Framework Structure

```mermaid
graph LR
    subgraph "Test Infrastructure"
        TEST_BASE["LaneFollowScenarioTest<br/>::testing::Test base"]
        SETUP["SetUp() method<br/>Test initialization"]
        SCENARIO_INSTANCE["scenario_ member<br/>std::unique_ptr<LaneFollowScenario>"]
    end
    
    subgraph "Test Cases"
        INIT_TEST["Init() test<br/>Dependency injection<br/>Name validation"]
        INTEGRATION["Integration tests<br/>Frame processing<br/>Scenario transitions"]
    end
    
    subgraph "Test Dependencies"
        GTEST["Google Test framework<br/>@com_google_googletest"]
        PLANNING_GFLAGS["Planning GFlags<br/>Configuration validation"]
        DEPENDENCY_INJ["DependencyInjector<br/>Test isolation"]
    end
    
    TEST_BASE --> INIT_TEST
    SETUP --> SCENARIO_INSTANCE
    SCENARIO_INSTANCE --> INIT_TEST
    INIT_TEST --> DEPENDENCY_INJ
    PLANNING_GFLAGS --> INTEGRATION
```

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc:31-44](), [modules/planning/scenarios/lane_follow/BUILD:42-52]()

## Summary

The Planning System provides a robust, scenario-based architecture for autonomous vehicle trajectory planning. The `LaneFollowScenario` serves as the primary planning strategy for normal driving conditions, with extensibility for additional scenarios through the plugin architecture. Integration with Cyber RT ensures real-time performance, while comprehensive testing validates system behavior across different driving conditions.

---

