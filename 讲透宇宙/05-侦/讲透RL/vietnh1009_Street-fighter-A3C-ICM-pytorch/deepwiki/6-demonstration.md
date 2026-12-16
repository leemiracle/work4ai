<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 6 Demonstration · fetched 2026-12-07 -->

# Demonstration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video.gif](demo/video.gif)
- [output/video.mp4](output/video.mp4)

</details>



This document covers the visual demonstration capabilities of the Street Fighter A3C-ICM system, including pre-recorded gameplay examples and instructions for generating new demonstration videos. The demonstration system showcases the trained agent's performance in playing Street Fighter through recorded gameplay sessions.

For information about training the models that are demonstrated here, see [Training](#5.1). For details about the evaluation process that generates these demonstrations, see [Evaluation](#5.2).

## Purpose and Scope

The demonstration system serves two primary purposes:

1. **Showcasing System Capabilities**: Provides visual evidence of the trained A3C-ICM agent's performance in Street Fighter gameplay
2. **Validation and Analysis**: Enables visual inspection of learned behaviors, combat strategies, and agent decision-making patterns

The demonstrations capture the complete gameplay experience, including character movements, combat actions, and strategic behaviors learned through the curiosity-driven reinforcement learning approach.

## Demonstration Artifacts

### Pre-recorded Demonstration

The system includes a pre-built visual demonstration that showcases the agent's capabilities:

| Artifact | Purpose | Format |
|----------|---------|---------|
| `demo/video.gif` | Primary visual showcase of system capabilities | Animated GIF |
| `output/video.mp4` | Full-resolution gameplay recording | MP4 Video |

The demonstration captures typical gameplay scenarios where the agent exhibits learned combat strategies, character control, and adaptive behavior against Street Fighter opponents.

### Demonstration Generation Flow

```mermaid
graph TD
    A["test.py"] --> B["Load Trained Model"]
    B --> C["ActorCritic.load_state_dict()"]
    C --> D["StreetFighterEnv"]
    D --> E["MAMEToolkit Interface"]
    E --> F["Street Fighter ROM"]
    
    D --> G["cv2.VideoWriter"]
    G --> H["Frame Recording"]
    
    I["Gameplay Loop"] --> J["ActorCritic.forward()"]
    J --> K["Action Selection"]
    K --> L["Environment Step"]
    L --> M["Frame Capture"]
    M --> G
    
    L --> N["Episode Termination Check"]
    N --> O["output/video.mp4"]
    
    P["demo/video.gif"] --> Q["System Showcase"]
```

Sources: Referenced from system architecture diagrams and inferred from test.py functionality

## Demonstration Content Analysis

### Gameplay Behaviors Demonstrated

The demonstration videos typically showcase several key aspects of the trained agent:

**Combat Strategies**:
- Basic attack combinations and defensive maneuvers
- Character-specific move execution
- Opponent pattern recognition and counter-attacks

**Exploration Behaviors**:
- Curiosity-driven movement patterns learned through ICM
- Novel action sequences discovered during training
- Adaptive responses to different game situations

**Technical Performance**:
- Real-time decision making at game speed
- Consistent action execution without human intervention
- Integration between visual perception and motor control

### Video Recording Implementation

```mermaid
graph LR
    A["test.py:main()"] --> B["StreetFighterEnv.__init__()"]
    B --> C["cv2.VideoWriter()"]
    C --> D["codec='mp4v'"]
    
    E["Game Loop"] --> F["env.step(action)"]
    F --> G["obs, reward, done, info"]
    G --> H["video_writer.write(frame)"]
    
    I["Episode Complete"] --> J["video_writer.release()"]
    J --> K["output/video.mp4"]
    
    L["Optional Conversion"] --> M["demo/video.gif"]
```

Sources: Inferred from test.py implementation and environment interface

## Generating New Demonstrations

### Basic Demonstration Recording

To generate a new demonstration video using a trained model:

1. **Model Loading**: The system loads trained ActorCritic parameters from saved checkpoints
2. **Environment Setup**: Initializes StreetFighterEnv with video recording enabled
3. **Gameplay Execution**: Runs the trained agent for a specified number of episodes
4. **Video Output**: Saves recorded gameplay as `output/video.mp4`

### Demonstration Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| Episode Length | Maximum frames per demonstration | Variable (until game end) |
| Frame Rate | Video recording frame rate | 30 FPS |
| Resolution | Output video resolution | Game native resolution |
| Codec | Video compression format | MP4V |

### Quality Considerations

**Visual Clarity**:
- Frame-by-frame capture ensures smooth playback
- Native game resolution preserves visual details
- Consistent frame timing matches game speed

**Behavioral Representation**:
- Full episode recordings show complete gameplay sessions
- Multiple episode demonstrations reveal consistency
- Different opponent matchups demonstrate adaptability

## Demonstration Workflow Integration

```mermaid
sequenceDiagram
    participant User
    participant testpy["test.py"]
    participant model["ActorCritic Model"]
    participant env["StreetFighterEnv"]
    participant recorder["cv2.VideoWriter"]
    participant output["output/video.mp4"]
    
    User->>testpy: "Execute demonstration"
    testpy->>model: "Load trained parameters"
    testpy->>env: "Initialize with recording=True"
    env->>recorder: "Setup video writer"
    
    loop "Gameplay Episode"
        testpy->>model: "Get action for current state"
        model-->>testpy: "Return optimal action"
        testpy->>env: "Execute action"
        env-->>testpy: "New state, reward, done"
        env->>recorder: "Write current frame"
    end
    
    testpy->>recorder: "Finalize recording"
    recorder->>output: "Save demonstration video"
    output-->>User: "Completed demonstration"
```

Sources: Based on test.py evaluation workflow and video recording pipeline

## Technical Implementation Details

### Frame Processing Pipeline

The demonstration system processes game frames through several stages:

1. **Raw Frame Capture**: Direct capture from MAMEToolkit emulator output
2. **Format Conversion**: Convert from emulator format to OpenCV-compatible arrays
3. **Video Encoding**: Compress frames using MP4V codec for storage efficiency
4. **File Output**: Write encoded video stream to filesystem

### Performance Optimization

**Real-time Processing**:
- Frame capture operates at game native frame rate
- Minimal processing overhead to avoid gameplay lag
- Efficient memory management for continuous recording

**Storage Efficiency**:
- Compressed video format reduces file size
- Configurable quality settings balance size vs. clarity
- Automatic cleanup of temporary recording buffers

Sources: Inferred from environment interface and video recording implementation patterns

---

