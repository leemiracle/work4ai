<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 8 User Interfaces · fetched 2026-12-07 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [README.md](README.md)
- [RL_Environment/__init__.py](RL_Environment/__init__.py)
- [RL_Environment/gamepad_reader.py](RL_Environment/gamepad_reader.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)

</details>



This page documents the various interfaces available for controlling robots in the RL-MPC Locomotion framework. It focuses on how users can interact with the simulated quadruped robots, primarily through gamepad controls and command-line parameters. For information about implementing custom controllers, see [System Architecture](#2).

## Command-line Interface

The RL-MPC Locomotion system provides a command-line interface that allows users to configure the simulation parameters and control options.

```mermaid
flowchart LR
    subgraph "Command Line Arguments"
        Robot["--robot"]
        Mode["--mode"]
        NumEnvs["--num-envs"]
        RenderFPS["--render-fps"]
        DisableGamepad["--disable-gamepad"]
        Checkpoint["--checkpoint"]
    end

    subgraph "Robot Types"
        Aliengo["Aliengo"]
        Go1["Go1"]
        A1["A1"]
    end

    subgraph "Controller Types"
        FSM["Fsm"]
        Min["Min"]
        Policy["Policy"]
    end

    Robot --> Aliengo & Go1 & A1
    Mode --> FSM & Min & Policy
    NumEnvs --> Simulation["Number of robots"]
    RenderFPS --> RenderSpeed["Rendering speed"]
    DisableGamepad --> GamepadOption["Manual control"]
    Checkpoint --> CheckpointFile["Policy weights file"]
```

Sources: [RL_MPC_Locomotion.py:12-21](), [README.md:44-53]()

### Main Command-line Options

| Argument | Description | Default | Choices |
|----------|-------------|---------|---------|
| `--robot` | Robot type to simulate | Aliengo | Aliengo, Go1, A1 |
| `--mode` | Controller type | Fsm | Fsm, Min, Policy |
| `--num-envs` | Number of robot environments | 1 | Any integer |
| `--render-fps` | Rendering speed | 30 | Any integer |
| `--disable-gamepad` | Disable gamepad control | False | Flag |
| `--checkpoint` | Path to policy checkpoint file | None | Any valid path |

Basic usage example:
```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Fsm
```

To run with a trained policy:
```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint
```

Sources: [RL_MPC_Locomotion.py:12-21](), [README.md:44-53]()

## Gamepad Control Interface

The primary method for interactively controlling robots is through an Xbox-like gamepad. The system uses the `inputs` library to process gamepad events and translate them into robot commands.

```mermaid
flowchart TD
    subgraph "Gamepad Components"
        LeftJoystick["Left Joystick"]
        RightJoystick["Right Joystick"]
        LB["Left Bumper (LB)"]
        RB["Right Bumper (RB)"]
        LeftJoystickPress["Left Joystick Press"]
    end

    subgraph "Robot Commands"
        LinearVelocity["Linear Velocity (vx, vy)"]
        AngularVelocity["Angular Velocity (wz)"]
        GaitType["Gait Type"]
        FSMState["FSM State"]
        EStop["Emergency Stop"]
        EStopRelease["E-Stop Release"]
    end

    LeftJoystick --> |"Forward/Backward"| LinearVelocity
    RightJoystick --> |"Left/Right"| AngularVelocity
    LB --> |"Click to cycle"| GaitType
    RB --> |"Click to cycle"| FSMState
    LB & RB --> |"Press both"| EStop
    LeftJoystickPress --> |"Press when in E-Stop"| EStopRelease
```

Sources: [RL_Environment/gamepad_reader.py:19-133](), [README.md:53-56]()

### Gamepad Control Mapping

| Control | Action | Effect |
|---------|--------|--------|
| Left Joystick (Y-axis) | Forward/Backward | Controls robot's forward/backward velocity |
| Right Joystick (X-axis) | Left/Right | Controls robot's rotational velocity |
| LB Button | Click | Cycles through gait types (Trot, Walk, Bound) |
| RB Button | Click | Toggles between FSM states (Locomotion, Recovery Stand) |
| LB + RB | Press both | Triggers emergency stop |
| Left Joystick (Press) | Press when in E-Stop | Releases emergency stop |

Sources: [RL_Environment/gamepad_reader.py:20-26](), [README.md:53-56]()

### Gamepad Implementation

The gamepad functionality is implemented in the `Gamepad` class, which runs a separate thread to continuously poll for gamepad events. It translates raw joystick inputs into scaled velocity commands based on configurable parameters.

```mermaid
classDiagram
    class Gamepad {
        +vx: float
        +vy: float
        +wz: float
        -_vel_scale_x: float
        -_vel_scale_y: float
        -_vel_scale_rot: float
        -_estop_flagged: bool
        +__init__(vel_scale_x, vel_scale_y, vel_scale_rot, max_acc)
        +read_loop()
        +update_command(event)
        +get_command()
        +get_gait()
        +get_mode()
        +stop()
    }

    class GamepadReader["RL_Environment.gamepad_reader"] {
        +Gamepad
        +_interpolate()
    }

    class RobotRunner {
        +run()
    }

    Gamepad --o GamepadReader: contained in
    Gamepad --> RobotRunner: provides commands to
```

Sources: [RL_Environment/gamepad_reader.py:19-135](), [RL_MPC_Locomotion.py:24-28]()

## Command Flow Architecture

The following diagram illustrates how user commands flow through the system from input devices to robot actions:

```mermaid
flowchart TD
    subgraph "User Input"
        GamepadInput["Gamepad Input"]
        CommandLine["Command Line Arguments"]
    end

    subgraph "Input Processing"
        GamepadReader["Gamepad Reader\n(gamepad_reader.py)"]
        ArgumentParser["Argument Parser"]
    end

    subgraph "Controller Selection"
        ControllerType["Controller Type\n(FSM/Min/Policy)"]
    end

    subgraph "Robot Control"
        RobotRunner["RobotRunner"]
        FSM["Control FSM"]
        MPC["MPC Controller"]
        LegController["Leg Controller"]
    end

    subgraph "Robot Simulation"
        IsaacGym["Isaac Gym Simulator"]
    end

    GamepadInput --> GamepadReader
    CommandLine --> ArgumentParser
    ArgumentParser --> ControllerType
    GamepadReader --> |"lin_speed, ang_speed, e_stop"| RobotRunner
    ControllerType --> |"Instantiates"| RobotRunner
    RobotRunner --> |"Manages"| FSM
    FSM --> |"State: Locomotion"| MPC
    MPC --> |"Desired foot positions/forces"| LegController
    LegController --> |"Joint torques"| IsaacGym
```

Sources: [RL_MPC_Locomotion.py:30-102](), [RL_Environment/gamepad_reader.py:115-122]()

## Gamepad to Robot Command Processing

When using a gamepad to control the robot, inputs are processed through several stages before being converted to actual robot movements:

```mermaid
sequenceDiagram
    participant Gamepad as "Gamepad"
    participant GamepadReader as "GamepadReader"
    participant MainLoop as "Main Loop"
    participant Controller as "Robot Controller"
    participant LegController as "Leg Controller"
    participant Simulator as "Isaac Gym"

    Gamepad->>GamepadReader: Raw input events
    GamepadReader->>GamepadReader: update_command()
    GamepadReader->>GamepadReader: Scale and process inputs
    MainLoop->>GamepadReader: get_command()
    GamepadReader->>MainLoop: lin_speed, ang_speed, e_stop
    MainLoop->>GamepadReader: get_gait()
    GamepadReader->>MainLoop: Current gait type
    MainLoop->>GamepadReader: get_mode()
    GamepadReader->>MainLoop: Current FSM mode
    MainLoop->>Controller: commands, Parameters.cmpc_gait, Parameters.control_mode
    Controller->>LegController: Desired foot positions/forces
    LegController->>Simulator: Joint torques
    Simulator->>MainLoop: Updated body and DOF states
```

Sources: [RL_MPC_Locomotion.py:86-104](), [RL_Environment/gamepad_reader.py:86-122]()

### Emergency Stop Feature

The gamepad interface includes an emergency stop feature that immediately halts robot movement when activated:

1. When both LB and RB buttons are pressed simultaneously, the system enters E-Stop mode
2. The robot transitions to RECOVERY_STAND state
3. All velocity commands are zeroed
4. The E-Stop can be released by pressing the left joystick button

This safety feature provides users with a quick way to stop the robot in case of unexpected behavior.

Sources: [RL_Environment/gamepad_reader.py:102-114](), [RL_MPC_Locomotion.py:103-105]()

## Programmatic Interface

For users who want to control the robot programmatically rather than with a gamepad, the system provides interfaces to inject commands directly.

### Disabling Gamepad Control

To run the system without gamepad input:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --disable-gamepad
```

When gamepad is disabled, you can programmatically inject commands by modifying `commands` array in the simulation loop:

```python
commands = np.array([forward_velocity, lateral_velocity, angular_velocity], dtype=DTYPE)
```

Sources: [RL_MPC_Locomotion.py:87-93]()

### Using Trained Policy Control

To use a trained neural network policy to control the robot:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint
```

This will load the trained policy from the checkpoint file and use it to generate weight parameters for the MPC controller.

Sources: [RL_MPC_Locomotion.py:68-69](), [README.md:73-78]()

## Implementation Notes

- The `Gamepad` class uses a separate thread to continuously poll for gamepad events, which allows for responsive controls without blocking the main simulation loop
- Velocity commands are scaled based on configurable parameters to allow for easy tuning of control sensitivity
- The system uses an event-based control model where gamepad events trigger command updates
- Safety features like emergency stop are integrated directly into the gamepad interface

Sources: [RL_Environment/gamepad_reader.py:27-69](), [RL_Environment/gamepad_reader.py:109-113]()

---

