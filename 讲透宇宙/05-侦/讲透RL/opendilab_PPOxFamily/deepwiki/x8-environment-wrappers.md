<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Environment Wrappers · fetched 2026-12-07 -->

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter3_obs/chapter3_application_demo.py](chapter3_obs/chapter3_application_demo.py)
- [chapter3_obs/encoding.py](chapter3_obs/encoding.py)
- [chapter3_obs/gradient.py](chapter3_obs/gradient.py)
- [chapter3_obs/mario_wrapper.py](chapter3_obs/mario_wrapper.py)
- [chapter3_obs/requirements.txt](chapter3_obs/requirements.txt)

</details>



Environment wrappers are specialized components that preprocess observations in reinforcement learning environments without modifying the underlying environment implementation. They transform raw observations into formats more suitable for neural networks and learning algorithms. This document explains how environment wrappers are implemented and used in the PPOxFamily codebase.

For information about encoding methods for observations, see [Encoding Methods](#4.1).
For information about gradient calculation, see [Gradient Calculation](#4.2).

## Purpose and Function

Environment wrappers serve several critical functions in reinforcement learning:

1. **Standardization**: Convert observations of various formats into a consistent representation
2. **Dimensionality Reduction**: Simplify complex observations for more efficient processing
3. **Feature Extraction**: Extract relevant features from raw sensory data
4. **Temporal Information**: Add sequence information to individual observations
5. **Normalization**: Scale observation values to improve training stability

## Types of Environment Wrappers

The PPOxFamily codebase implements several wrappers, primarily for processing image-based observations:

### Standard Wrappers

- **MaxAndSkipWrapper**: Returns the maximum pixel values across consecutive frames to capture motion and reduce the effective frame rate
- **WarpFrameWrapper**: Resizes frames to a standard size (84×84) and converts RGB images to grayscale
- **ScaledFloatFrameWrapper**: Normalizes pixel values to a range of [0, 1]
- **FrameStackWrapper**: Stacks consecutive frames to capture temporal information
- **EvalEpisodeReturnEnv**: Tracks episode returns for evaluation purposes

### Custom Wrappers

- **OpticalFlowWrapper**: Calculates optical flow between consecutive frames to explicitly capture motion information

Sources: [chapter3_obs/mario_wrapper.py:83-107](), [chapter3_obs/mario_wrapper.py:111-135]()

## Wrapper Application Process

### Environment Wrapper Pipeline

The following diagram illustrates how multiple wrappers are applied to an environment:

```mermaid
graph TD
    A["Raw Environment (Mario)"] --> B["MaxAndSkipWrapper (skip=4)"]
    B --> C["WarpFrameWrapper (size=84)"]
    
    C --> D1["FrameStackWrapper (n_frames=4)"]
    C --> D2["OpticalFlowWrapper"]
    
    D1 --> E1["ScaledFloatFrameWrapper"]
    D2 --> E2["ScaledFloatFrameWrapper"]
    
    E1 --> F1["EvalEpisodeReturnEnv"]
    E2 --> F2["EvalEpisodeReturnEnv"]
    
    F1 --> G1["Wrapped Environment with Frame Stacking\nObs Shape: (4, 84, 84)"]
    F2 --> G2["Wrapped Environment with Optical Flow\nObs Shape: (3, 84, 84)"]
```

Sources: [chapter3_obs/mario_wrapper.py:83-107](), [chapter3_obs/mario_wrapper.py:111-135]()

## Implementation of Environment Wrappers

The PPOxFamily repository uses the `DingEnvWrapper` to apply multiple wrappers to an environment. This is accomplished by providing a list of wrapper functions that are applied in sequence.

### Frame Stacking Implementation

The `wrapped_mario_env` function applies a standard frame-stacking pipeline:

```mermaid
graph LR
    A["Original Mario Env"] --> B["JoypadSpace\n(Action Space Restriction)"]
    B --> C["DingEnvWrapper"]
    C --"1"--> D["MaxAndSkipWrapper"]
    D --"2"--> E["WarpFrameWrapper"]
    E --"3"--> F["ScaledFloatFrameWrapper"]
    F --"4"--> G["FrameStackWrapper"]
    G --"5"--> H["EvalEpisodeReturnEnv"]
    H --> I["Final Wrapped Environment"]
```

This function creates a wrapped Mario environment with:
- Action space restricted to two actions: move right and jump
- Frames are skipped and max-pooled (4 frames)
- Image is resized to 84×84 and converted to grayscale
- Pixel values are normalized to [0,1]
- 4 consecutive frames are stacked
- Episode returns are tracked

Sources: [chapter3_obs/mario_wrapper.py:83-107]()

### Optical Flow Implementation

The `wrapped_mario_env_optical` function demonstrates using optical flow instead of frame stacking:

```mermaid
graph LR
    A["Original Mario Env"] --> B["JoypadSpace\n(Action Space Restriction)"]
    B --> C["DingEnvWrapper"]
    C --"1"--> D["MaxAndSkipWrapper"]
    D --"2"--> E["WarpFrameWrapper"]
    E --"3"--> F["OpticalFlowWrapper"]
    F --"4"--> G["ScaledFloatFrameWrapper"]
    G --"5"--> H["EvalEpisodeReturnEnv"]
    H --> I["Final Wrapped Environment"]
```

This wrapper pipeline differs by replacing frame stacking with optical flow processing, which extracts motion information directly.

Sources: [chapter3_obs/mario_wrapper.py:111-135]()

## Custom Wrapper: OpticalFlowWrapper

The `OpticalFlowWrapper` is a custom implementation that adds optical flow information to observations:

```mermaid
classDiagram
    class gym_Wrapper {
        +env
        +reset()
        +step(action)
    }
    class OpticalFlowWrapper {
        +last_frame
        +reset()
        +step(action)
        -_process_obs(obs)
    }
    gym_Wrapper <|-- OpticalFlowWrapper
    
    note for OpticalFlowWrapper "Adds optical flow channels\nto the observation"
```

The implementation follows these key steps:
1. Stores the previous frame as a class variable (`last_frame`)
2. Calculates optical flow between consecutive frames using OpenCV's `calcOpticalFlowFarneback`
3. Adds the optical flow channels to the observation

The result is a 3-channel observation:
- Channel 1: Current frame (grayscale)
- Channels 2-3: Optical flow x and y components

Sources: [chapter3_obs/mario_wrapper.py:16-79]()

## Observation Transformation Process

The following diagram shows how observations are transformed through different wrapper pipelines:

```mermaid
graph LR
    A["Raw RGB Image\n(240x256x3)"] --> B["MaxAndSkipWrapper"]
    B --> C["Max-pooled Image\n(240x256x3)"]
    C --> D["WarpFrameWrapper"]
    D --> E["Grayscale Image\n(84x84)"]
    
    E --> F1["FrameStackWrapper"]
    F1 --> G1["Stacked Frames\n(4x84x84)"]
    G1 --> H1["ScaledFloatFrameWrapper"]
    H1 --> I1["Normalized Stacked Frames\n(4x84x84) in [0,1]"]
    
    E --> F2["OpticalFlowWrapper"]
    F2 --> G2["Image with Optical Flow\n(3x84x84)"]
    G2 --> H2["ScaledFloatFrameWrapper"]
    H2 --> I2["Normalized Image with Optical Flow\n(3x84x84) in [0,1]"]
```

Sources: [chapter3_obs/mario_wrapper.py:16-79](), [chapter3_obs/mario_wrapper.py:83-107](), [chapter3_obs/mario_wrapper.py:111-135]()

## Applications in PPOxFamily

Environment wrappers are used across various reinforcement learning environments in the PPOxFamily repository:

| Environment | Wrapper Usage | Application |
|-------------|--------------|-------------|
| Super Mario Bros | Frame stacking or optical flow | Process pixel observations for CNNs |
| BipedalWalker | Standard wrappers | Continuous control tasks |
| EvoGym | Standard wrappers | Evolutionary robotics |
| DI-Sheep | Custom wrappers | Game AI with complex observation space |
| Procgen | Standard wrappers | Procedurally generated game environments |

Sources: [chapter3_obs/chapter3_application_demo.py:5-61]()

## Conclusion

Environment wrappers provide a modular approach to observation preprocessing in reinforcement learning. The PPOxFamily repository demonstrates both standard wrappers for common preprocessing tasks and custom wrappers like the `OpticalFlowWrapper` for specific needs. 

By properly preprocessing observations, reinforcement learning algorithms can more effectively learn from environments with complex observation spaces. The wrapper design pattern allows for easy composition of different preprocessing steps without modifying the underlying environment code.

---

