<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robotics_transformer · page 4 Model Usage · fetched 2026-11-24 -->

# Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/saved_model.pb](trained_checkpoints/rt1main/saved_model.pb)

</details>



This page provides instructions on how to practically use the pre-trained Robotics Transformer (RT-1) models for inference and deployment on robotic systems. It covers loading models, understanding input/output specifications, and integrating with robot control systems. For information about the underlying model architecture, see [Architecture](#2).

## Loading Pre-trained Checkpoints

RT-1 provides three pre-trained model checkpoints, each stored as TensorFlow SavedModel formats in the repository. These models can be loaded and used for inference following standard TensorFlow patterns.

```mermaid
flowchart TD
    subgraph "Checkpoint Selection"
        direction LR
        checkpoints["RT-1 Checkpoints"]
        rt1main["rt1main<br>700 tasks<br>General purpose"]
        rt1multirobot["rt1multirobot<br>Cross-platform<br>EDR + Kuka data"]
        rt1simreal["rt1simreal<br>Sim-to-real transfer<br>Simulation + real data"]
        
        checkpoints --> rt1main
        checkpoints --> rt1multirobot
        checkpoints --> rt1simreal
    end
    
    subgraph "Loading Process"
        direction TB
        tf["tf.saved_model.load()"]
        model["Loaded RT-1 Model"]
        
        rt1main --> tf
        rt1multirobot --> tf
        rt1simreal --> tf
        
        tf --> model
    end
```

**Diagram: RT-1 Checkpoint Loading Process**

Sources: [README.md:37-43]()

### Loading Code Example

To load a RT-1 model checkpoint:

```python
import tensorflow as tf

# Select one of the available checkpoints
checkpoint_path = "trained_checkpoints/rt1main"  # Or rt1multirobot, rt1simreal

# Load the model
loaded_model = tf.saved_model.load(checkpoint_path)
```

The checkpoint files are organized in the following structure:

| Checkpoint | Path | Description |
|------------|------|-------------|
| RT-1 Main | trained_checkpoints/rt1main | Trained on 700 tasks, general purpose model |
| Multi-robot | trained_checkpoints/rt1multirobot | Trained on EDR and Kuka data for cross-platform use |
| Sim-Real | trained_checkpoints/rt1simreal | Joint training on simulation and real data |

Sources: [README.md:38-41]()

## Model Inference Workflow

Once loaded, the RT-1 model can be used for inference by providing the appropriate inputs and processing the outputs.

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        direction LR
        obs["Observation Data"]
        preproc["Preprocessing"]
        model["RT-1 Model<br>__call__() method"]
        postproc["Postprocessing"]
        actions["Robot Actions"]
        
        obs --> preproc
        preproc --> model
        model --> postproc
        postproc --> actions
    end
    
    subgraph "Observation Data"
        direction TB
        img["Image<br>256×320×3"]
        lang["Language<br>Instruction"]
        state["Robot State"]
        
        img --> obs
        lang --> obs
        state --> obs
    end
    
    subgraph "Robot Actions"
        direction TB
        world_vec["World Vector"]
        rot["Rotation Delta"]
        grip["Gripper Control"]
        base["Base Movement"]
        
        actions --> world_vec
        actions --> rot
        actions --> grip
        actions --> base
    end
```

**Diagram: RT-1 Inference Workflow**

Sources: [README.md:11-13]()

## Input/Output Specification

Understanding the model's input and output formats is essential for properly integrating RT-1 with robot control systems.

### Input Observation Space

The RT-1 model expects inputs in the following format:

```mermaid
flowchart LR
    subgraph "RT-1 Input Space"
        direction TB
        image["Image Input<br>256×320×3 RGB"]
        language["Language Instruction<br>Natural language text"]
        robot_state["Robot State<br>Joint positions, gripper state,<br>base position, etc."]
        
        image --> transformer["RT-1<br>Transformer<br>Model"]
        language --> transformer
        robot_state --> transformer
    end
```

**Diagram: RT-1 Input Specification**

Sources: [README.md:11-12]()

### Input Format Details

| Input Type | Format | Description |
|------------|--------|-------------|
| Image | 256×320×3 RGB array | Robot camera view, normalized to [0,1] |
| Language | Text string | Natural language instruction (e.g., "pick up the blue cube") |
| Robot State | Vector | Contains gripper state, joint positions, and other robot-specific information |

### Output Action Space

The RT-1 model outputs control actions for the robot:

```mermaid
flowchart LR
    subgraph "RT-1 Output Space"
        direction TB
        transformer["RT-1<br>Transformer<br>Model"]
        
        transformer --> world_vector["World Vector<br>3D coordinates<br>Range: [-1,1]"]
        transformer --> rotation["Rotation Delta<br>3D Euler angles<br>Range: [-π/2,π/2]"]
        transformer --> gripper["Gripper Control<br>1D scalar<br>Range: [-1,1]"]
        transformer --> base["Base Movement<br>2D vector + rotation"]
        transformer --> terminate["Episode Termination<br>Boolean flag"]
    end
```

**Diagram: RT-1 Output Specification**

Sources: [README.md:13]()

### Output Format Details

| Output Type | Format | Description |
|------------|--------|-------------|
| World Vector | 3D vector | Specifies target position in world coordinates, normalized to [-1,1] |
| Rotation Delta | 3D vector | Specifies rotation changes in Euler angles, range [-π/2,π/2] |
| Gripper Control | Scalar | Controls gripper state, from -1 (fully closed) to 1 (fully open) |
| Base Movement | 3D vector | Controls robot base movement (x, y position and rotation) |
| Termination | Boolean | Indicates if current episode should be terminated |

## Integration with Robot Control Systems

To effectively use RT-1 models in a real robotic system, integration with the robot's control framework is necessary.

```mermaid
flowchart TB
    subgraph "Robot Control Integration"
        direction TB
        sensors["Robot Sensors<br>Cameras, encoders, etc."]
        preprocessing["Observation Preprocessing<br>Image resizing<br>State normalization"]
        rt1model["RT-1 Model<br>Inference"]
        action_processing["Action Processing<br>Denormalization<br>Safety checks"]
        controller["Robot Controller<br>Low-level motor control"]
        
        sensors --> preprocessing
        preprocessing --> rt1model
        rt1model --> action_processing
        action_processing --> controller
        controller --> robot["Physical Robot"]
    end
```

**Diagram: RT-1 Robot Control Integration**

Sources: [README.md:6-7]()

### Integration Considerations

1. **Observation Preprocessing**
   - Resize camera images to 256×320 pixels
   - Normalize robot state variables according to model expectations
   - Format language instructions appropriately

2. **Action Postprocessing**
   - Convert normalized model outputs to physical robot commands
   - Implement safety checks and limits
   - Handle action smoothing for stable robot motion

3. **Execution Loop**
   - Maintain proper inference timing for real-time control
   - Implement feedback mechanisms for error correction
   - Handle exceptions and edge cases

## Using RT-1 in Practice

A typical usage pattern for the RT-1 model in a robotic control loop:

```python
import tensorflow as tf
import numpy as np
from robot_interface import RobotInterface  # Your robot interface library

# 1. Load the model
model = tf.saved_model.load("trained_checkpoints/rt1main")

# 2. Initialize robot and sensors
robot = RobotInterface()
camera = robot.get_camera()

# 3. Get language instruction
instruction = "pick up the blue cube"

# 4. Main control loop
while robot.is_active():
    # Get observations
    image = camera.get_image()  # Get and preprocess to 256×320×3
    robot_state = robot.get_state()  # Get current robot state
    
    # Prepare inputs for the model
    inputs = {
        "image": tf.convert_to_tensor(image),
        "language_instruction": instruction,
        "robot_state": tf.convert_to_tensor(robot_state)
    }
    
    # Run inference
    outputs = model(inputs)
    
    # Extract and process actions
    world_vector = outputs["world_vector"].numpy()
    rotation = outputs["rotation"].numpy()
    gripper = outputs["gripper"].numpy()
    base_movement = outputs["base_movement"].numpy()
    
    # Apply actions to robot
    robot.set_target_position(world_vector)
    robot.set_target_rotation(rotation)
    robot.set_gripper(gripper)
    robot.move_base(base_movement)
    
    # Check if task is complete
    if outputs["terminate"]:
        break
```

This example demonstrates a basic integration pattern. The actual implementation will depend on your specific robot interface and requirements.

## Common Issues and Troubleshooting

When using RT-1 models, you might encounter these common issues:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Model loading error | Incorrect checkpoint path | Verify the checkpoint path exists |
| Input shape mismatch | Incorrect image size | Ensure images are resized to 256×320×3 |
| Poor performance | Mismatch between training and deployment environments | Use the appropriate checkpoint (rt1main, rt1multirobot, or rt1simreal) |
| Slow inference | Hardware limitations | Consider using accelerated hardware (GPU/TPU) |
| Unexpected robot behavior | Safety limits not implemented | Implement proper action limits and safety checks |

Sources: [README.md:38-41]()

---

