<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-PPO-pytorch · page 4 Models and Performance · fetched 2026-12-07 -->

# Models and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_models/ppo_super_mario_bros_4_4](trained_models/ppo_super_mario_bros_4_4)
- [trained_models/ppo_super_mario_bros_7_4](trained_models/ppo_super_mario_bros_7_4)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the trained PPO models and their performance across the Super Mario Bros game levels. It covers the system's achievement of completing 31 out of 32 levels, analyzes performance patterns across different level types, and examines the technical characteristics of the trained model artifacts.

For detailed technical information about individual model files and their internal architecture, see [Trained Model Artifacts](#4.1). For specific analysis of challenging puzzle levels, see [Puzzle Levels Analysis](#4.2). For visual demonstrations and video results, see [Demonstrations and Results](#5).

## Overall Performance Achievement

The PPO-based Super Mario Bros system demonstrates exceptional performance, successfully completing **31 out of 32 levels** in the game. This represents a significant improvement over previous A3C implementations, which achieved only 19/32 level completions.

### Performance Summary Table

| Metric | Achievement |
|--------|-------------|
| Total Levels Completed | 31/32 (96.9%) |
| Regular Levels | 29/30 (96.7%) |
| Puzzle Levels | 2/2 solved (4-4, 7-4) |
| Unsolved Levels | 1 (8-4) |
| Training Algorithm | PPO (Proximal Policy Optimization) |

**Level-by-Level Performance Breakdown**

The system successfully generates demonstration videos for completed levels, stored in the `demo/` directory with naming convention `video-{world}-{stage}.gif`.

| World | Stages Completed | Status |
|-------|------------------|--------|
| 1 | 1-1, 1-2, 1-3, 1-4 | ✅ All Complete |
| 2 | 2-1, 2-2, 2-3, 2-4 | ✅ All Complete |
| 3 | 3-1, 3-2, 3-3, 3-4 | ✅ All Complete |
| 4 | 4-1, 4-2, 4-3, 4-4 | ✅ All Complete |
| 5 | 5-1, 5-2, 5-3, 5-4 | ✅ All Complete |
| 6 | 6-1, 6-2, 6-3, 6-4 | ✅ All Complete |
| 7 | 7-1, 7-2, 7-3, 7-4 | ✅ All Complete |
| 8 | 8-1, 8-2, 8-3 | ⚠️ 8-4 Unsolved |

Sources: [README.md:7-7](), [README.md:11-43](), [README.md:80-82]()

## Level Classification and Model Architecture

### Level Type Classification

The Super Mario Bros levels can be classified into two distinct categories based on their gameplay mechanics and required strategies:

**Level Type Classification Diagram**

```mermaid
graph TB
    subgraph "SuperMarioBros_Levels"
        A["Regular_Levels"]
        B["Puzzle_Levels"]
    end
    
    subgraph "Regular_Level_Characteristics"
        C["Linear_Progression"]
        D["Standard_Enemies"]
        E["Time_Pressure"]
        F["Direct_Path_Forward"]
    end
    
    subgraph "Puzzle_Level_Characteristics"
        G["Path_Selection_Required"]
        H["Wrong_Path_Loops_Back"]
        I["Spatial_Memory_Needed"]
        J["Navigation_Strategy"]
    end
    
    subgraph "Trained_Models"
        K["ppo_super_mario_bros_4_4"]
        L["ppo_super_mario_bros_7_4"]
        M["Standard_Level_Models"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    
    A --> M
    B --> K
    B --> L
    
    subgraph "Specific_Puzzle_Levels"
        N["Level_4_4"]
        O["Level_7_4"]
        P["Level_8_4_UNSOLVED"]
    end
    
    B --> N
    B --> O
    B --> P
```

Sources: [README.md:80-82]()

### Model Architecture and Training Approach

**PPO Model Training Pipeline**

```mermaid
flowchart TD
    subgraph "Training_Process"
        A["train.py"]
        B["src/env.py"]
        C["PPO_Algorithm"]
    end
    
    subgraph "Environment_Configuration"
        D["--world_parameter"]
        E["--stage_parameter"]
        F["--lr_parameter"]
    end
    
    subgraph "Level_Specific_Models"
        G["ppo_super_mario_bros_1_1"]
        H["ppo_super_mario_bros_4_4"]
        I["ppo_super_mario_bros_7_4"]
        J["trained_models_directory"]
    end
    
    subgraph "Performance_Outputs"
        K["demo/video-4-4.gif"]
        L["demo/video-7-4.gif"]
        M["output/video_4_4.mp4"]
        N["output/video_7_4.mp4"]
    end
    
    A --> B
    A --> C
    D --> A
    E --> A
    F --> A
    
    C --> G
    C --> H
    C --> I
    
    G --> J
    H --> J
    I --> J
    
    H --> K
    H --> M
    I --> L
    I --> N
```

Sources: [README.md:57-58]()

## Performance Analysis by Level Type

### Regular Levels Performance

Regular levels (29/30 completed) follow standard platforming mechanics and respond well to conventional PPO training approaches. The system uses standard learning rates of `1e-3`, `1e-4`, or `1e-5` for most levels.

**Notable Training Challenge: Level 1-3**

Level 1-3 presented unique training difficulties, requiring specialized hyperparameter tuning:
- **Standard Learning Rates**: Failed after 70 training attempts
- **Successful Learning Rate**: `7e-5`
- **Training Methodology**: Extensive hyperparameter experimentation

### Puzzle Levels Performance

Puzzle levels (4-4, 7-4, 8-4) require path selection strategies where incorrect choices result in looping back through previously visited areas.

**Puzzle Level Success Analysis**

| Level | Status | Key Challenge | Solution Approach |
|-------|--------|---------------|-------------------|
| 4-4 | ✅ Solved | Correct path selection | Specialized training with hardcore environment settings |
| 7-4 | ✅ Solved | Complex maze navigation | Level-specific model `ppo_super_mario_bros_7_4` |
| 8-4 | ❌ Unsolved | Most complex puzzle design | Remains unsolved despite specialized training |

**Puzzle Level Training Strategy**

```mermaid
graph TB
    subgraph "Puzzle_Level_Training"
        A["Hardcore_Environment_Settings"]
        B["Extended_Training_Duration"]
        C["Path_Memory_Reinforcement"]
    end
    
    subgraph "Level_4_4_Strategy"
        D["ppo_super_mario_bros_4_4"]
        E["demo/video-4-4.gif"]
        F["Successful_Path_Learning"]
    end
    
    subgraph "Level_7_4_Strategy"
        G["ppo_super_mario_bros_7_4"]
        H["demo/video-7-4.gif"]
        I["Complex_Navigation_Mastery"]
    end
    
    subgraph "Level_8_4_Challenge"
        J["Unsolved_Status"]
        K["Most_Complex_Puzzle"]
        L["Requires_Advanced_Strategy"]
    end
    
    A --> D
    A --> G
    B --> D
    B --> G
    C --> D
    C --> G
    
    D --> E
    D --> F
    G --> H
    G --> I
    
    A --> J
    B --> J
    C --> J
    J --> K
    J --> L
```

Sources: [README.md:80-82]()

## Model Performance Metrics

### Training Configuration and Hyperparameters

The system utilizes level-specific training configurations through command-line parameters:

**Training Command Structure:**
```bash
python train.py --world {world_number} --stage {stage_number} --lr {learning_rate}
```

**Testing Command Structure:**
```bash
python test.py --world {world_number} --stage {stage_number}
```

### Learning Rate Optimization Results

| Level Category | Recommended Learning Rate | Success Rate | Special Cases |
|----------------|---------------------------|--------------|---------------|
| Standard Levels | `1e-3`, `1e-4`, `1e-5` | 96.7% (29/30) | Level 1-3: `7e-5` |
| Puzzle Levels | Custom tuning required | 66.7% (2/3) | 8-4 remains unsolved |

### Model File Organization

The trained models are organized with descriptive naming conventions:

**Model Naming Convention:**
- Format: `ppo_super_mario_bros_{world}_{stage}`
- Examples: `ppo_super_mario_bros_4_4`, `ppo_super_mario_bros_7_4`
- Storage: `trained_models/` directory

Sources: [README.md:57-61]()

## Success Factors and Limitations

### Key Success Factors

1. **Algorithm Choice**: PPO's stability and sample efficiency proved superior to A3C
2. **Hyperparameter Tuning**: Systematic learning rate optimization for difficult levels
3. **Level-Specific Training**: Individual model training for each level
4. **Environment Customization**: Hardcore settings for puzzle levels

### Current Limitations

**Level 8-4 Challenge Analysis**

```mermaid
graph TB
    subgraph "Level_8_4_Complexity"
        A["Most_Complex_Puzzle_Design"]
        B["Multiple_Path_Choices"]
        C["Deep_Looping_Mechanics"]
        D["Advanced_Spatial_Memory_Required"]
    end
    
    subgraph "Current_Limitations"
        E["PPO_Memory_Constraints"]
        F["Environment_Representation"]
        G["Reward_Signal_Challenges"]
    end
    
    subgraph "Potential_Solutions"
        H["Enhanced_Memory_Architecture"]
        I["Improved_State_Representation"]
        J["Advanced_Reward_Shaping"]
    end
    
    A --> E
    B --> F
    C --> E
    D --> F
    
    E --> H
    F --> I
    G --> J
```

### Performance Comparison

| Algorithm | Levels Completed | Improvement |
|-----------|------------------|-------------|
| A3C (Previous) | 19/32 (59.4%) | Baseline |
| PPO (Current) | 31/32 (96.9%) | +63.2% improvement |

Sources: [README.md:48-49](), [README.md:80-82]()

The system's achievement of 31/32 level completion represents a significant advancement in automated Super Mario Bros gameplay, with only the most complex puzzle level (8-4) remaining as a challenge for future research and development.

---

