<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 3 Hardware Components · fetched 2026-11-13 -->

# Hardware Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the physical hardware components that make up the TidyBot2 system. It describes the main hardware elements, their specifications, and how they interconnect. Detailed explanations for specific components can be found in their respective child pages: [Mobile Base](#3.1), [Robotic Arm](#3.2), and [Cameras](#3.3).

For information about the software architecture that runs on this hardware, see [Software Components](#4).

## System Overview

TidyBot2 is a holonomic mobile manipulator designed for robot learning applications, particularly imitation learning. The system consists of the following core hardware components:

1. **Holonomic Mobile Base** - Features four independently steerable and drivable powered casters, enabling full omnidirectional movement
2. **Robotic Arm** - A 7-DoF manipulator (Kinova Gen3 in the reference implementation) mounted on the mobile base
3. **Cameras** - Two cameras for visual perception: a base-mounted camera for environment sensing and a wrist-mounted camera for manipulation tasks
4. **Onboard Mini PC** - Handles real-time control of the robot hardware
5. **External Devices** - GPU laptop for policy training/inference and mobile phone for teleoperation

### Hardware Architecture Diagram

```mermaid
graph TD
    subgraph "TidyBot2 Hardware"
        subgraph "Mobile Platform"
            MobileBase["Holonomic Base"]
            MiniPC["Onboard Mini PC"]
            BaseCamera["Base Camera<br>(Logitech)"]
            style MobileBase stroke-width:2px
        end
        
        subgraph "Manipulation System"
            Arm["Robotic Arm<br>(Kinova Gen3)"]
            WristCamera["Wrist Camera<br>(Kinova)"]
            Gripper["Gripper"]
            style Arm stroke-width:2px
        end
        
        subgraph "External Devices"
            GPULaptop["GPU Laptop"]
            Phone["Mobile Phone"]
            Router["Wireless Router"]
            style GPULaptop stroke-width:2px
            style Phone stroke-width:2px
        end
        
        MobileBase --> Arm
        MobileBase --> MiniPC
        MobileBase --> BaseCamera
        
        Arm --> WristCamera
        Arm --> Gripper
        
        MiniPC <--> Router
        Router <--> GPULaptop
        Router <--> Phone
    end
```

Sources: [README.md:59-71]()

## Computing Hardware

### Onboard Mini PC

The onboard Mini PC is responsible for real-time control of both the mobile base and the robotic arm. It runs the base and arm controllers in isolated real-time processes to ensure low-latency, deterministic performance.

**Key specifications:**
- Runs real-time controller processes for the robot
- Connected directly to the motor controllers and arm hardware
- Handles camera image acquisition
- Communicates with external devices via wireless network

### External Computing Devices

**GPU Laptop:**
- Handles computationally intensive tasks like policy training and inference
- Runs the diffusion policy model for robot control
- Communicates with the onboard Mini PC via wireless network

**Mobile Phone:**
- Used as the teleoperation interface
- Provides an intuitive way to control the robot for data collection
- Communicates with the Mini PC via wireless network through a web application

### Hardware Communication Architecture

```mermaid
flowchart TD
    subgraph "Physical Hardware"
        MiniPC["Mini PC"]
        BaseControllers["Base Motor Controllers<br>(TalonFX)"]
        ArmController["Arm Controller<br>(Kinova API)"]
        BaseCamera["Base Camera"]
        WristCamera["Wrist Camera"]
    end
    
    subgraph "External Devices"
        Router["Wireless Router"]
        GPULaptop["GPU Laptop"]
        Phone["Mobile Phone"]
        DevMachine["Development Machine"]
    end
    
    MiniPC <-->|"USB/Serial"| BaseControllers
    MiniPC <-->|"Ethernet/USB"| ArmController
    MiniPC <-->|"USB"| BaseCamera
    MiniPC <-->|"USB/GStreamer"| WristCamera
    
    MiniPC <-->|"WiFi"| Router
    Router <-->|"WiFi"| GPULaptop
    Router <-->|"WiFi"| Phone
    Router <-->|"WiFi"| DevMachine
```

Sources: [README.md:52-71]()

## Mobile Base

The mobile base is a holonomic platform featuring four independently steerable and drivable powered casters, providing full omnidirectional movement capabilities.

**Key features:**
- Four independently steerable and drivable casters
- Each caster has two motors: one for steering and one for driving
- Uses TalonFX motors with the Phoenix 6 library for motor control
- Capable of controlling all planar degrees of freedom (x, y, θ) independently and simultaneously
- Maximum velocity parameters can be configured: `(max_vel_x, max_vel_y, max_angular_vel)`

For more detailed information about the mobile base, see [Mobile Base](#3.1).

Sources: [README.md:624-655]()

## Robotic Arm

TidyBot2 is designed to support arbitrary robotic arms, with the reference implementation using a Kinova Gen3 7-DoF manipulator.

**Key features:**
- 7 degrees of freedom (DoF)
- Equipped with a gripper for manipulation tasks
- Uses joint compliant control for smooth motion
- Supports position-based control via inverse kinematics
- Includes torque control with gravity compensation
- Wrist-mounted camera for manipulation tasks

For more detailed information about the robotic arm, see [Robotic Arm](#3.2).

Sources: [README.md:740-799]()

## Cameras

TidyBot2 uses two cameras for visual perception:

**Base Camera (Logitech):**
- Mounted on the mobile base
- Provides a wide-angle view of the environment
- Connected to the Mini PC via USB
- Used for navigation and environment sensing

**Wrist Camera (Kinova):**
- Integrated into the robot arm's wrist
- Provides a close-up view of manipulation tasks
- Connected to the Mini PC and accessed via GStreamer
- Used for precise manipulation and object recognition

For more detailed information about the cameras, see [Cameras](#3.3).

Sources: [README.md:850-886]()

## Hardware Components Summary

The following table summarizes the key hardware components of the TidyBot2 system:

| Component | Description | Specifications |
|-----------|-------------|----------------|
| **Mobile Base** | Holonomic platform with four powered casters | - Four independently steerable and drivable casters<br>- TalonFX motors<br>- Full omnidirectional movement |
| **Robotic Arm** | 7-DoF manipulator (Kinova Gen3) | - 7 degrees of freedom<br>- Joint compliant control<br>- Equipped with a gripper |
| **Base Camera** | Logitech camera mounted on the base | - Connected via USB<br>- Provides wide-angle view of environment |
| **Wrist Camera** | Kinova camera mounted on the arm wrist | - Connected via GStreamer<br>- Provides close-up view for manipulation |
| **Mini PC** | Onboard computer for real-time control | - Runs real-time controllers<br>- Directly interfaces with hardware |
| **GPU Laptop** | External computer for policy training/inference | - Runs diffusion policy model<br>- Handles computationally intensive tasks |
| **Mobile Phone** | Teleoperation interface | - Web-based interface<br>- Used for intuitive robot control |

Sources: [README.md:19-28]()

## Hardware Control Architecture

The following diagram illustrates how the hardware components interact with the control systems:

```mermaid
graph TD
    subgraph "Hardware Devices"
        Motors["TalonFX Motors"]
        KinovaHardware["Kinova Arm Hardware"]
        BaseCamera["Base Camera"]
        WristCamera["Wrist Camera"]
    end
    
    subgraph "Hardware Interface"
        Phoenix6["Phoenix 6 Library"]
        KinovaAPI["Kinova API"]
        CameraDrivers["Camera Drivers"]
    end
    
    subgraph "Controller Layer"
        Vehicle["Vehicle Controller"]
        JointController["Joint Compliant Controller"]
        CameraClasses["Camera Classes"]
    end
    
    subgraph "RPC Layer"
        BaseServer["Base RPC Server"]
        ArmServer["Arm RPC Server"]
    end
    
    subgraph "Client Applications"
        PhoneTeleop["Phone Teleoperation"]
        PolicyInference["Policy Inference"]
    end
    
    Motors <--> Phoenix6
    KinovaHardware <--> KinovaAPI
    BaseCamera <--> CameraDrivers
    WristCamera <--> CameraDrivers
    
    Phoenix6 <--> Vehicle
    KinovaAPI <--> JointController
    CameraDrivers <--> CameraClasses
    
    Vehicle <--> BaseServer
    JointController <--> ArmServer
    CameraClasses --> PhoneTeleop
    CameraClasses --> PolicyInference
    
    BaseServer <--> PhoneTeleop
    BaseServer <--> PolicyInference
    ArmServer <--> PhoneTeleop
    ArmServer <--> PolicyInference
```

Sources: [README.md:295-374]()

---

