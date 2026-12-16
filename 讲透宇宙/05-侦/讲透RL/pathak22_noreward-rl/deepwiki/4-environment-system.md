<!-- source: DeepWiki mcp.deepwiki.com · repo pathak22/noreward-rl · page 4 Environment System · fetched 2026-12-07 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env_wrapper.py](src/env_wrapper.py)
- [src/envs.py](src/envs.py)

</details>



This document covers the comprehensive environment management system that provides a unified interface for training and running reinforcement learning agents across diverse game environments. The system abstracts away the complexity of different underlying game engines (ViZDoom, FCEUX for Mario, OpenAI Universe) through a sophisticated wrapper architecture and factory pattern.

For specific environment wrapper implementations, see [Environment Wrappers](#4.1). For environment creation logic, see [Environment Factory](#4.2). For ViZDoom-specific details, see [Doom Environments](#4.3) and [Doom Scenarios](#4.4). For Mario Bros setup, see [Mario Environment](#4.5).

## System Architecture

The environment system follows a layered architecture that transforms raw game environments into standardized interfaces suitable for reinforcement learning agents.

### Environment Processing Pipeline

```mermaid
graph TD
    subgraph "Raw Game Engines"
        VIZDOOM["ViZDoom Engine"]
        FCEUX["FCEUX Emulator"]
        UNIVERSE["OpenAI Universe VNC"]
        ATARI["Atari Games"]
    end
    
    subgraph "Environment Factory"
        CREATE_ENV["create_env()"]
        CREATE_DOOM["create_doom()"]
        CREATE_MARIO["create_mario()"]
        CREATE_FLASH["create_flash_env()"]
        CREATE_ATARI["create_atari_env()"]
    end
    
    subgraph "Preprocessing Wrappers"
        MARIO_ENV["MarioEnv"]
        BUFFERED["BufferedObsEnv"]
        SKIP["SkipEnv"]
        NO_NEG["NoNegativeRewardEnv"]
        DYNAMIC["MakeEnvDynamic"]
    end
    
    subgraph "Universe Wrappers"
        VECTORIZE["Vectorize"]
        DIAGNOSTICS["DiagnosticsInfo"]
        UNVECTORIZE["Unvectorize"]
        VISION["Vision"]
        BLOCKING["BlockingReset"]
    end
    
    subgraph "Standardized Interface"
        GYM_API["OpenAI Gym API"]
        OBS_SPACE["84x84 Stacked Frames"]
        ACTION_SPACE["Discrete Actions"]
    end
    
    VIZDOOM --> CREATE_DOOM
    FCEUX --> CREATE_MARIO
    UNIVERSE --> CREATE_FLASH
    ATARI --> CREATE_ATARI
    
    CREATE_ENV --> CREATE_DOOM
    CREATE_ENV --> CREATE_MARIO
    CREATE_ENV --> CREATE_FLASH
    CREATE_ENV --> CREATE_ATARI
    
    CREATE_DOOM --> BUFFERED
    CREATE_MARIO --> MARIO_ENV
    CREATE_FLASH --> VISION
    
    MARIO_ENV --> BUFFERED
    BUFFERED --> SKIP
    SKIP --> NO_NEG
    
    VISION --> BLOCKING
    BLOCKING --> VECTORIZE
    
    NO_NEG --> VECTORIZE
    VECTORIZE --> DIAGNOSTICS
    DIAGNOSTICS --> UNVECTORIZE
    
    UNVECTORIZE --> GYM_API
    GYM_API --> OBS_SPACE
    GYM_API --> ACTION_SPACE
```

Sources: [src/envs.py:19-34](), [src/env_wrapper.py:20-185]()

### Core Environment Factory

The `create_env` function serves as the main entry point for environment creation, routing requests to specialized creator functions based on environment identifiers.

```mermaid
graph LR
    subgraph "Environment Routing"
        ENV_ID["env_id"]
        CREATE_ENV["create_env()"]
        
        DOOM_CHECK{"'doom' or 'labyrinth' in env_id?"}
        MARIO_CHECK{"'mario' in env_id?"}
        FLASH_CHECK{"flashgames tag?"}
        ATARI_VNC_CHECK{"atari + vnc tags?"}
        DEFAULT["Default Atari"]
    end
    
    subgraph "Specialized Creators"
        CREATE_DOOM_FUNC["create_doom()"]
        CREATE_MARIO_FUNC["create_mario()"]
        CREATE_FLASH_FUNC["create_flash_env()"]
        CREATE_VNC_FUNC["create_vncatari_env()"]
        CREATE_ATARI_FUNC["create_atari_env()"]
    end
    
    ENV_ID --> CREATE_ENV
    CREATE_ENV --> DOOM_CHECK
    DOOM_CHECK -->|Yes| CREATE_DOOM_FUNC
    DOOM_CHECK -->|No| MARIO_CHECK
    MARIO_CHECK -->|Yes| CREATE_MARIO_FUNC
    MARIO_CHECK -->|No| FLASH_CHECK
    FLASH_CHECK -->|Yes| CREATE_FLASH_FUNC
    FLASH_CHECK -->|No| ATARI_VNC_CHECK
    ATARI_VNC_CHECK -->|Yes| CREATE_VNC_FUNC
    ATARI_VNC_CHECK -->|No| DEFAULT
    DEFAULT --> CREATE_ATARI_FUNC
```

Sources: [src/envs.py:19-34]()

## Environment Wrapper Architecture

The wrapper system provides modular preprocessing capabilities that can be composed together to create the desired environment behavior.

### Wrapper Composition Chain

```mermaid
graph TD
    subgraph "Core Preprocessing Wrappers"
        BUFFERED_OBS["BufferedObsEnv<br/>Frame stacking & resizing"]
        SKIP_ENV["SkipEnv<br/>Action repetition"]
        NO_NEG_REWARD["NoNegativeRewardEnv<br/>Reward clipping"]
        MARIO_WRAPPER["MarioEnv<br/>Mario-specific logic"]
        MAKE_DYNAMIC["MakeEnvDynamic<br/>Noise injection"]
    end
    
    subgraph "Universe Infrastructure"
        VECTORIZE_WRAP["Vectorize<br/>Batch processing"]
        DIAGNOSTICS_WRAP["DiagnosticsInfo<br/>Logging & metrics"]
        UNVECTORIZE_WRAP["Unvectorize<br/>Single env interface"]
        VISION_WRAP["Vision<br/>VNC visual processing"]
        BLOCKING_WRAP["BlockingReset<br/>Synchronous resets"]
    end
    
    subgraph "Standardized Output"
        FRAME_STACK["4-frame stack"]
        SCALED_OBS["84x84 or 42x42 observations"]
        DISCRETE_ACTIONS["Discrete action space"]
        NORMALIZED_REWARDS["Processed rewards"]
    end
    
    BUFFERED_OBS --> FRAME_STACK
    BUFFERED_OBS --> SCALED_OBS
    SKIP_ENV --> DISCRETE_ACTIONS
    NO_NEG_REWARD --> NORMALIZED_REWARDS
    
    VECTORIZE_WRAP --> DIAGNOSTICS_WRAP
    DIAGNOSTICS_WRAP --> UNVECTORIZE_WRAP
```

Sources: [src/env_wrapper.py:20-185](), [src/envs.py:184-273]()

### Key Wrapper Components

| Wrapper Class | Purpose | Key Parameters | Output Format |
|---------------|---------|----------------|---------------|
| `BufferedObsEnv` | Frame stacking and preprocessing | `n=4`, `skip=4`, `shape=(84,84)` | Stacked grayscale frames |
| `SkipEnv` | Action repetition for temporal efficiency | `skip=4` | Accumulated rewards |
| `MarioEnv` | Mario-specific optimizations | `tilesEnv=False` | Cropped Mario observations |
| `NoNegativeRewardEnv` | Reward clipping for stable training | `neg_clip=0.0` | Non-negative rewards |
| `DiagnosticsInfo` | Performance and diagnostic logging | `log_interval=503` | Enhanced info dict |

Sources: [src/env_wrapper.py:20-185]()

## Environment-Specific Implementations

### Doom Environment Pipeline

```mermaid
graph LR
    subgraph "Doom Setup"
        VIZDOOM_RAW["Raw ViZDoom"]
        PLAYING_MODE["SetPlayingMode('algo')"]
        RESOLUTION["SetResolution('160x120')"]
        TO_DISCRETE["ToDiscrete('minimal')"]
    end
    
    subgraph "Doom Wrappers"
        DOOM_BUFFERED["BufferedObsEnv<br/>shape=(42,42), skip=4"]
        DOOM_SKIP["SkipEnv<br/>skip=4"]
        DOOM_REWARD["NoNegativeRewardEnv<br/>(optional)"]
    end
    
    subgraph "Final Processing"
        DOOM_VECTORIZE["Vectorize"]
        DOOM_DIAGNOSTICS["DiagnosticsInfo"]
        DOOM_UNVECTORIZE["Unvectorize"]
    end
    
    VIZDOOM_RAW --> PLAYING_MODE
    PLAYING_MODE --> RESOLUTION  
    RESOLUTION --> TO_DISCRETE
    TO_DISCRETE --> DOOM_BUFFERED
    DOOM_BUFFERED --> DOOM_SKIP
    DOOM_SKIP --> DOOM_REWARD
    DOOM_REWARD --> DOOM_VECTORIZE
    DOOM_VECTORIZE --> DOOM_DIAGNOSTICS
    DOOM_DIAGNOSTICS --> DOOM_UNVECTORIZE
```

Sources: [src/envs.py:35-87]()

### Mario Environment Pipeline

```mermaid
graph LR
    subgraph "Mario Setup"
        FCEUX_RAW["Raw FCEUX"]
        MARIO_PLAYING["SetPlayingMode('algo')"]
        MARIO_DISCRETE["ToDiscrete()"]
        MARIO_WRAPPER["MarioEnv<br/>Reset optimization"]
    end
    
    subgraph "Mario Wrappers"
        MARIO_BUFFERED["BufferedObsEnv<br/>shape=(42,42), skip=6<br/>maxFrames=False"]
        MARIO_SKIP["SkipEnv<br/>skip=6"]
        MARIO_REWARD["NoNegativeRewardEnv<br/>(optional)"]
    end
    
    subgraph "Final Processing"
        MARIO_VECTORIZE["Vectorize"]
        MARIO_DIAGNOSTICS["DiagnosticsInfo"]
        MARIO_UNVECTORIZE["Unvectorize"]
    end
    
    FCEUX_RAW --> MARIO_PLAYING
    MARIO_PLAYING --> MARIO_DISCRETE
    MARIO_DISCRETE --> MARIO_WRAPPER
    MARIO_WRAPPER --> MARIO_BUFFERED
    MARIO_BUFFERED --> MARIO_SKIP
    MARIO_SKIP --> MARIO_REWARD
    MARIO_REWARD --> MARIO_VECTORIZE
    MARIO_VECTORIZE --> MARIO_DIAGNOSTICS
    MARIO_DIAGNOSTICS --> MARIO_UNVECTORIZE
```

Sources: [src/envs.py:89-128]()

## Observation Processing

The system standardizes observations across different environments through consistent preprocessing pipelines.

### BufferedObsEnv Processing Flow

```mermaid
graph TD
    subgraph "Observation Pipeline"
        RAW_OBS["Raw RGB Observation"]
        MAX_POOL["Max Pooling<br/>(optional)"]
        RGB2Y["RGB to Grayscale<br/>Y = 0.299*R + 0.587*G + 0.114*B"]
        RESIZE["Resize to target shape<br/>(84x84 or 42x42)"]
        BUFFER["Add to circular buffer<br/>deque(maxlen=n)"]
        STACK["Stack n frames<br/>along channel axis"]
        NORMALIZE["Normalize to [0,1]<br/>/ 255.0"]
    end
    
    RAW_OBS --> MAX_POOL
    MAX_POOL --> RGB2Y
    RGB2Y --> RESIZE
    RESIZE --> BUFFER
    BUFFER --> STACK
    STACK --> NORMALIZE
```

Sources: [src/env_wrapper.py:47-91]()

### Frame Stacking Configuration

| Environment | Frame Stack Size | Skip Frames | Output Shape | Max Pooling |
|-------------|------------------|-------------|--------------|-------------|
| Doom | 4 | 4 | (42, 42, 4) | Yes |
| Mario | 4 | 6 | (42, 42, 4) | No |
| Atari | 4 | 4 | (42, 42, 4) | Yes |
| Flash Games | 4 | Variable | (128, 200, 4) | Yes |

Sources: [src/envs.py:75-120](), [src/env_wrapper.py:30-44]()

## Integration with Agent System

The environment system provides a standardized interface that integrates seamlessly with the A3C agent and ICM module.

### Environment-Agent Interface

```mermaid
graph LR
    subgraph "Environment Output"
        OBSERVATIONS["Preprocessed Observations<br/>shape=(42,42,4)"]
        REWARDS["Combined Rewards<br/>extrinsic + intrinsic"]
        DONE["Episode Termination"]
        INFO["Diagnostic Information"]
    end
    
    subgraph "Agent Input Processing"
        LSTM_INPUT["LSTM Policy Network"]
        VALUE_INPUT["Value Function"]
        ICM_INPUT["Intrinsic Curiosity Module"]
    end
    
    subgraph "Agent Output"
        ACTIONS["Discrete Actions"]
        ACTION_PROBS["Action Probabilities"]
        VALUE_EST["State Value Estimates"]
    end
    
    OBSERVATIONS --> LSTM_INPUT
    OBSERVATIONS --> VALUE_INPUT
    OBSERVATIONS --> ICM_INPUT
    
    LSTM_INPUT --> ACTIONS
    LSTM_INPUT --> ACTION_PROBS
    VALUE_INPUT --> VALUE_EST
    
    ACTIONS --> OBSERVATIONS
```

Sources: [src/envs.py:184-273](), [src/env_wrapper.py:47-58]()

The environment system serves as the foundation that enables the curiosity-driven RL system to work across diverse game environments while maintaining consistent interfaces and preprocessing standards. This modular design allows for easy experimentation with different environments and wrapper configurations while ensuring compatibility with the core learning algorithms.

---

