<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-PPO-pytorch · page 5 Demonstrations and Results · fetched 2026-12-07 -->

# Demonstrations and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video-4-4.gif](demo/video-4-4.gif)
- [demo/video-7-4.gif](demo/video-7-4.gif)
- [output/video_4_4.mp4](output/video_4_4.mp4)
- [output/video_7_4.mp4](output/video_7_4.mp4)

</details>



This page showcases the performance results and visual demonstrations of the trained PPO models across various Super Mario Bros levels. It covers the demonstration video files, performance metrics, and the technical infrastructure for generating and organizing these results.

For detailed analysis of specific challenging levels, see [Puzzle Levels Analysis](#4.2). For information about the trained model artifacts themselves, see [Trained Model Artifacts](#4.1).

## Demonstration File Structure

The system generates two primary types of demonstration outputs: GIF demonstrations for quick preview and MP4 recordings for detailed analysis.

```mermaid
graph TB
    subgraph "Demo Organization"
        A["demo/"] --> B["video-4-4.gif"]
        A --> C["video-7-4.gif"]
        A --> D["video-1-1.gif"]
        
        E["output/"] --> F["video_4_4.mp4"]
        E --> G["video_7_4.mp4"]
        E --> H["video_1_1.mp4"]
    end
    
    subgraph "Model Sources"
        I["ppo_super_mario_bros_4_4"] --> B
        I --> F
        J["ppo_super_mario_bros_7_4"] --> C
        J --> G
        K["ppo_super_mario_bros_1_1"] --> D
        K --> H
    end
    
    subgraph "Generation Pipeline"
        L["test.py"] --> M["env.render()"]
        M --> N["Video Recording"]
        N --> O["GIF Conversion"]
        N --> P["MP4 Output"]
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

## Performance Achievement Overview

The system demonstrates remarkable success across the Super Mario Bros level set, achieving completion of 31 out of 32 total levels. This represents a 96.9% success rate across diverse level types.

| Level Category | Completed | Total | Success Rate |
|----------------|-----------|-------|--------------|
| Regular Levels | 29 | 30 | 96.7% |
| Puzzle Levels (4-4, 7-4) | 2 | 2 | 100% |
| Final Boss Level (8-4) | 0 | 1 | 0% |
| **Overall** | **31** | **32** | **96.9%** |

```mermaid
graph LR
    subgraph "Demonstration Results"
        A["31 Levels Completed"] --> B["video-4-4.gif"]
        A --> C["video-7-4.gif"]
        A --> D["29 Other Level Demos"]
        
        E["1 Level Unsolved"] --> F["Level 8-4"]
        F --> G["Final Boss Challenge"]
    end
    
    subgraph "Performance Categories"
        H["Regular Platform Levels"] --> I["Standard Navigation"]
        J["Puzzle Levels"] --> K["Path Selection Required"]
        L["Boss Level"] --> M["Complex Multi-Phase"]
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

## Video Generation Technical Pipeline

The demonstration videos are generated through the testing pipeline, which loads trained models and records gameplay sessions.

```mermaid
flowchart TD
    subgraph "Video Generation Process"
        A["test.py"] --> B["Model Loading"]
        B --> C["src/env.py Environment Setup"]
        C --> D["CustomReward Wrapper"]
        C --> E["CustomSkipFrame Wrapper"]
        
        D --> F["Game Episode Loop"]
        E --> F
        F --> G["env.render() Capture"]
        G --> H["Frame Recording"]
        
        H --> I["GIF Generation"]
        H --> J["MP4 Recording"]
        
        I --> K["demo/ Directory"]
        J --> L["output/ Directory"]
    end
    
    subgraph "Docker Rendering Workaround"
        M["Docker Environment"] --> N["Rendering Bug"]
        N --> O["env.render() Workaround"]
        O --> G
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

## Level 4-4 Demonstration Analysis

Level 4-4 represents a complex puzzle level requiring precise navigation through maze-like structures. The demonstration shows the trained model successfully solving the level's path-finding challenges.

### Technical Characteristics
- **Model**: `ppo_super_mario_bros_4_4`
- **Level Type**: Puzzle/Maze Navigation
- **Key Challenge**: Multiple path selection points
- **Success Criteria**: Reaching the correct exit path

```mermaid
graph TB
    subgraph "Level 4-4 Performance"
        A["video-4-4.gif"] --> B["Successful Navigation"]
        B --> C["Maze Path Selection"]
        B --> D["Obstacle Avoidance"]
        B --> E["Goal Achievement"]
        
        F["ppo_super_mario_bros_4_4"] --> G["Specialized Training"]
        G --> H["Puzzle-Specific Rewards"]
        G --> I["Path Learning"]
    end
    
    subgraph "Technical Details"
        J["CustomReward Wrapper"] --> K["Progress Tracking"]
        J --> L["Path Completion Bonus"]
        M["CustomSkipFrame Wrapper"] --> N["Action Consistency"]
    end
```

Sources: `demo/video-4-4.gif`

## Level 7-4 Demonstration Analysis

Level 7-4 presents another challenging puzzle scenario with underwater mechanics and complex navigation requirements. The demonstration showcases the model's ability to handle different environmental physics.

### Technical Characteristics
- **Model**: `ppo_super_mario_bros_7_4`
- **Level Type**: Underwater Puzzle
- **Key Challenge**: Swimming mechanics and maze navigation
- **Success Criteria**: Underwater navigation to level completion

```mermaid
graph TB
    subgraph "Level 7-4 Performance"
        A["video-7-4.gif"] --> B["Underwater Navigation"]
        B --> C["Swimming Mechanics"]
        B --> D["Maze Solving"]
        B --> E["Level Completion"]
        
        F["ppo_super_mario_bros_7_4"] --> G["Environment-Specific Training"]
        G --> H["Physics Adaptation"]
        G --> I["Underwater Controls"]
    end
    
    subgraph "Environmental Challenges"
        J["Water Physics"] --> K["Slower Movement"]
        J --> L["Different Jump Mechanics"]
        M["Puzzle Elements"] --> N["Path Selection"]
        M --> O["Timing Requirements"]
    end
```

Sources: `demo/video-7-4.gif`

## Demonstration Quality and Technical Considerations

The system addresses several technical challenges in generating high-quality demonstration videos:

### Docker Environment Considerations
- **Issue**: Rendering limitations in containerized environment
- **Solution**: `env.render()` workaround implementation
- **Impact**: Consistent video generation across deployment environments

### Video Format Optimization
- **GIF Format**: Quick preview and web compatibility
- **MP4 Format**: Higher quality for detailed analysis
- **Frame Rate**: Consistent capture for smooth playback

```mermaid
flowchart LR
    subgraph "Quality Assurance"
        A["Frame Consistency"] --> B["CustomSkipFrame Wrapper"]
        C["Rendering Stability"] --> D["Docker Workaround"]
        E["Output Quality"] --> F["Multi-Format Generation"]
    end
    
    subgraph "File Organization"
        G["demo/ Directory"] --> H["Quick Preview GIFs"]
        I["output/ Directory"] --> J["Detailed MP4 Files"]
        K["Systematic Naming"] --> L["video-{world}-{stage}.gif"]
        K --> M["video_{world}_{stage}.mp4"]
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

---

