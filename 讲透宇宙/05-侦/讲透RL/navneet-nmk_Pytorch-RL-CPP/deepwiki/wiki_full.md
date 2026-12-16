# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



**Pytorch-RL-CPP** is a high-performance reinforcement learning (RL) framework developed using the [PyTorch C++ frontend (LibTorch)](https://pytorch.org/cppdocs/frontend.html) [README.md:9-9](). It is designed to be an extensible, production-ready alternative to Python-based RL libraries, specifically targeting environments where Python is not viable or where native C++ performance is required [README.md:11-12]().

The framework integrates the **Arcade Learning Environment (ALE)** to provide a robust interface for training agents on classic Atari 2600 games [README.md:14-14]().

### System Goals and Purpose

*   **Production Readiness:** Facilitate the deployment of RL models in desktop applications with minimal client-side setup [README.md:11-12]().
*   **Performance:** Leverage the efficiency of C++ and LibTorch for high-throughput training and inference.
*   **Extensibility:** Provide a modular structure where new algorithms and network architectures can be integrated easily.
*   **Educational & Research Value:** Implement a wide array of DQN-based improvements to serve as a reference for C++ reinforcement learning [README.md:16-17]().

### System Context Diagram

The following diagram illustrates the relationship between the core C++ components and the external dependencies.

**System Integration Overview**
```mermaid
graph TD
    subgraph "External Dependencies"
        ["LibTorch (PyTorch C++ API)"] -- "Tensor Operations & Autograd" --> ["Reinforcement_CPP"]
        ["Arcade Learning Environment (ALE)"] -- "Game State & ROMs" --> ["Reinforcement_CPP"]
    end

    subgraph "Reinforcement_CPP (Core System)"
        ["main.cpp"] --> ["Trainer Class"]
        ["Trainer Class"] --> ["DQN / CategoricalDQN"]
        ["Trainer Class"] --> ["ExperienceReplay"]
        ["Trainer Class"] --> ["ALE Interface"]
    end

    ["ALE Interface"] -.-> ["atari_roms/ (63 ROM files)"]
```
Sources: [README.md:9-14](), [main.cpp:1-12]()

### Supported Algorithms

The repository focuses on modern extensions of the Deep Q-Network (DQN) algorithm. These improvements address issues like overestimation bias, exploration efficiency, and distributional learning.

| Algorithm | Key Feature | Reference |
| :--- | :--- | :--- |
| **DQN** | Baseline Deep Q-Learning | [Mnih et al., 2013] [README.md:19-19]() |
| **Double DQN** | Reduces overestimation bias | [Hasselt et al., 2015] [README.md:20-20]() |
| **Dueling DQN** | Separates state value and action advantage | [Wang et al., 2015] [README.md:21-21]() |
| **Rainbow** | Combined DQN improvements | [Hessel et al., 2017] [README.md:25-25]() |
| **C51** | Distributional RL perspective | [Bellemare et al., 2017] [README.md:24-24]() |

For a full list of the ten supported algorithms and their implementation status, see [Supported Algorithms and Research Background](#1.1).

### Supported Environments

The primary training ground for Pytorch-RL-CPP is the Atari 2600 suite via the ALE. The project includes 63 bundled ROM files located in the `atari_roms/` directory.

**Key Highlighted Environments:**
*   **Pong:** Used for primary benchmarking and results [README.md:30-31]().
*   **Breakout:** Standard baseline for DQN.
*   **Montezuma's Revenge:** Targeted for advanced exploration research [README.md:37-37]().
*   **CarRacing:** Continuous-style control within the Atari framework.

For details on configuring ROM paths and ALE settings, see [Supported Environments and Atari ROMs](#1.2).

### Architecture at a Glance

The system is orchestrated by the `Trainer` class, which manages the interaction between the neural network (defined in `dqn.h` or `categorical_dqn.h`) and the environment.

**Trainer Orchestration Flow**
```mermaid
sequenceDiagram
    participant M as "main.cpp"
    participant T as "Trainer::train()"
    participant E as "ALE Interface"
    participant B as "ExperienceReplay"
    participant N as "DQN (Neural Network)"

    M->>T: "Instantiate & Start Training"
    loop "Training Steps"
        T->>N: "act(state)"
        N-->>T: "selected_action"
        T->>E: "act(selected_action)"
        E-->>T: "reward, next_state, done"
        T->>B: "push(transition)"
        T->>B: "sample_queue(batch_size)"
        B-->>T: "batch"
        T->>N: "compute_td_loss(batch)"
        N-->>T: "loss"
        T->>N: "optimizer.step()"
    end
```
Sources: [main.cpp:7-12](), [README.md:91-93]()

### Getting Started
To begin working with the codebase, you will need to set up the build environment. This involves configuring `CMakeLists.txt` to point to your local `LibTorch` and `ALE` installations.

*   For build instructions and dependency management, see [Build System and Project Setup](#2).
*   For a deep dive into the internal class structures, see [Core Architecture](#3).

---

# Page: Supported Algorithms and Research Background

# Supported Algorithms and Research Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [README.md](README.md)

</details>



This page provides a technical deep dive into the reinforcement learning algorithms supported by Pytorch-RL-CPP. The project implements state-of-the-art extensions to the Deep Q-Network (DQN) framework using the PyTorch C++ frontend (LibTorch).

## Purpose and Scope
The primary goal of this repository is to provide a production-ready C++ implementation of complex RL algorithms for environments where Python overhead is undesirable [README.md:9-12](). The framework focuses on value-based methods, specifically those optimized for the Arcade Learning Environment (ALE) [README.md:14-14]().

---

## Algorithm Roadmap and Research Status

The following table summarizes the supported algorithms, their primary research papers, and their implementation status within the current codebase.

| Algorithm | Research Paper | Status | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **DQN** | [Mnih et al., 2013](https://www.cs.toronto.edu/~vmnih/docs/dqn.pdf) | Implemented | `DQN` struct, `ExperienceReplay` |
| **Double DQN** | [van Hasselt et al., 2015](https://arxiv.org/abs/1509.06461) | Implemented | `Trainer::compute_td_loss` |
| **Dueling Networks** | [Wang et al., 2015](https://arxiv.org/abs/1511.06581) | Supported | `DQN` architecture |
| **PER** | [Schaul et al., 2015](https://arxiv.org/abs/1511.05952) | Implemented | `PrioritizedExperienceReplay` |
| **Noisy Networks** | [Fortunato et al., 2017](https://arxiv.org/abs/1706.10295) | Implemented | `NoisyLinear` struct |
| **C51 (Dist. RL)** | [Bellemare et al., 2017](https://arxiv.org/pdf/1707.06887.pdf) | Implemented | `CategoricalDQN` |
| **Rainbow** | [Hessel et al., 2017](https://arxiv.org/abs/1710.02298) | Supported | Integration of above components |
| **QR-DQN** | [Dabney et al., 2017](https://arxiv.org/pdf/1710.10044.pdf) | Planned | Research Track |
| **HDRL** | [Kulkarni et al., 2016](https://arxiv.org/abs/1604.06057) | Planned | Research Track |
| **NEC** | [Pritzel et al., 2017](https://arxiv.org/pdf/1703.01988.pdf) | Planned | Research Track |

**Sources:** [README.md:16-28](), [README.md:95-99]()

---

## Technical Implementations

### 1. Deep Q-Network (DQN)
The base DQN architecture consists of three convolutional layers followed by fully connected layers. It uses a replay buffer to break temporal correlations in experience.

**Data Flow in DQN:**
1. Observation (Tensor) → `conv1` → `conv2` → `conv3` [dqn.h:20-22]()
2. Flattened Feature Map → `fc1` (512 units) [dqn.h:23-23]()
3. `fc1` → `fc2` (Output: `num_actions`) [dqn.h:24-24]()

**Sources:** [dqn.h:12-40]()

### 2. Double DQN (DDQN)
DDQN addresses the overestimation bias of standard DQN by decoupling action selection from action evaluation. In this implementation, the online network (`model`) selects the best action for the next state, while the `target_model` evaluates the Q-value for that action.

**Logic Diagram:**
Title: Double DQN Loss Computation Logic
```mermaid
graph TD
    subgraph "Trainer::compute_td_loss"
        A["Sample Batch"] --> B["online_net.forward(next_states)"]
        B --> C["Get argmax(Actions)"]
        C --> D["target_net.forward(next_states)"]
        D --> E["Gather Q-values using online_net Actions"]
        E --> F["Compute Bellman Target"]
        F --> G["MSE Loss vs online_net(current_states)"]
    end
```
**Sources:** [Trainer.cpp:115-150](), [Trainer.h:35-35]()

### 3. Categorical DQN (C51)
Instead of estimating the mean 1-step return, C51 estimates the distribution of returns over a fixed set of atoms (support).

**Key Components:**
* **Support:** A linear space of values representing possible rewards [categorical_dqn.h:46-46]().
* **Softmax Output:** The network outputs probabilities for each atom per action [categorical_dqn.h:51-51]().
* **Projection:** The `act()` method projects the distribution back to a scalar value using a dot product for greedy selection [categorical_dqn.h:57-61]().

**Sources:** [categorical_dqn.h:11-64]()

### 4. Noisy Networks for Exploration
NoisyLinear layers replace epsilon-greedy exploration by adding learnable Gaussian noise to the weights.

**Implementation Detail:**
* **Parameters:** `W_mu`, `W_sigma`, `b_mu`, `b_sigma` [noisy.h:20-23]().
* **Noise Generation:** `reset_noise()` generates factorized Gaussian noise using `scale_noise` helper [noisy.h:55-75]().
* **Execution:** During `forward()`, noise is applied only if the module is in training mode [noisy.h:44-50]().

**Sources:** [noisy.h:11-80]()

---

## System Entity Mapping

The following diagrams bridge the gap between high-level RL concepts and the specific C++ classes/files in the codebase.

### Training Pipeline Mapping
Title: RL Pipeline to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Env["Environment"]
        Agent["Agent/Model"]
        Mem["Memory"]
        Loop["Training Loop"]
    end

    subgraph "Code Entity Space"
        ALE["ALE::AtariEnv"]
        DQN_C["dqn.h :: DQN"]
        ER["ExperienceReplay.cpp :: ExperienceReplay"]
        TR["Trainer.cpp :: Trainer::train()"]
    end

    Env -.-> ALE
    Agent -.-> DQN_C
    Mem -.-> ER
    Loop -.-> TR
```
**Sources:** [main.cpp:1-50](), [Trainer.h:13-40](), [ExperienceReplay.h:15-35]()

### Distributional RL Data Flow
Title: Distributional RL Data Flow (CategoricalDQN)
```mermaid
graph TD
    Input["Input Tensor (84x84x4)"] --> Conv["DQN Conv Layers"]
    Conv --> FC["Linear Layers"]
    FC --> Noisy["noisy.h :: NoisyLinear"]
    Noisy --> Dist["categorical_dqn.h :: CategoricalDQN::forward()"]
    Dist --> Softmax["torch::softmax(dim=-1)"]
    Softmax --> Output["Probabilities (Atoms x Actions)"]
```
**Sources:** [categorical_dqn.h:35-55](), [noisy.h:40-52]()

---

## Memory Management

The project supports two types of replay buffers:
1. **Uniform Replay:** A circular buffer using `std::deque<Transition>` that samples transitions with equal probability [ExperienceReplay.h:25-35]().
2. **Prioritized Replay (PER):** A buffer that uses a `std::priority_queue` to store transitions based on their TD-error, ensuring the agent learns more from "surprising" transitions [PrioritizedExperienceReplay.h:35-45]().

**Note on PER Implementation:** In this codebase, the `sample_queue()` method for PER is destructive; it pops the highest priority elements from the queue during sampling [PrioritizedExperienceReplay.cpp:45-55]().

**Sources:** [ExperienceReplay.cpp:5-25](), [PrioritizedExperienceReplay.cpp:10-60]()

---

# Page: Supported Environments and Atari ROMs

# Supported Environments and Atari ROMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/dqn_pong_results.png](assets/dqn_pong_results.png)
- [assets/pong_dqn.gif](assets/pong_dqn.gif)
- [main.cpp](main.cpp)

</details>



This page details the integration of the Arcade Learning Environment (ALE) within the `Pytorch-RL-CPP` framework. It covers the bundled Atari 2600 ROMs, the specific environments used for benchmarking, and the technical implementation of environment configuration and observation data flow.

## Arcade Learning Environment (ALE) Integration

The project utilizes the C++ port of the **Arcade Learning Environment** as its primary simulation engine [README.md:14-14](). ALE provides a standardized interface to hundreds of Atari 2600 games, serving as a robust benchmark for the implemented Reinforcement Learning algorithms.

### Technical Dependency and Headers
Due to namespace collisions between the ALE and LibTorch libraries (specifically regarding the `std` namespace), the project enforces a strict include ordering in the application entry point. LibTorch headers or the `Trainer.h` wrapper must be included before `ale_interface.hpp` [main.cpp:1-4]().

### Data Flow: From ROM to Tensor
The environment lifecycle is managed within the `Trainer` class. The system loads a binary ROM file, steps through frames based on agent actions, and converts the raw pixel data into a format suitable for PyTorch convolutional layers.

**Environment Interaction Flow**
```mermaid
graph TD
    subgraph "Application Layer (main.cpp)"
        START["main()"] --> INIT_T["Trainer trainer(3, 18, 100000)"]
        INIT_T --> CALL_TRAIN["trainer.train(seed, rom_path, limit)"]
    end

    subgraph "Trainer Core (Trainer.cpp)"
        CALL_TRAIN --> LOAD_ROM["ALEInterface::loadROM(rom_path)"]
        LOAD_ROM --> LOOP["Training Loop"]
        LOOP --> ACT["Select Action (epsilon-greedy)"]
        ACT --> STEP["ALEInterface::act(action)"]
        STEP --> OBS["ALEInterface::getScreenRGB"]
        OBS --> TENSOR["get_tensor_observation()"]
        TENSOR --> BUFFER["Store in ExperienceReplay"]
    end

    subgraph "Hardware/Binary"
        LOAD_ROM -.-> BIN["atari_roms/*.bin"]
    end
```
Sources: [main.cpp:7-12](), [README.md:14-15]()

---

## Bundled Atari ROMs

The repository includes a collection of **63 Atari ROM files** located in the `atari_roms/` directory. These files allow for immediate training across a wide variety of game dynamics without external downloads.

### Highlighted Environments
While dozens of ROMs are provided, the following environments are specifically highlighted in the project documentation for research and testing [README.md:34-41]():

| Environment | Key Challenge | Implementation Status |
| :--- | :--- | :--- |
| **Pong** | Basic control, sparse reward | Primary benchmark; results documented [README.md:30-31]() |
| **Breakout** | Precision, long-term planning | Supported [README.md:35-35]() |
| **Montezuma's Revenge** | Sparse rewards, exploration | Current Research focus [README.md:37-37]() |
| **Pitfall** | Complex navigation | Supported [README.md:38-38]() |
| **Gravitar** | Physics-based movement | Supported [README.md:39-39]() |
| **CarRacing** | Continuous-like discrete control | Supported [README.md:40-40]() |

Sources: [README.md:34-41](), [main.cpp:10-10]()

---

## Configuration and ROM Selection

The specific environment used during a training run is configured at runtime via the `trainer.train()` method.

### Configuring the ROM Path
The path to the `.bin` file must be provided as the second argument to the `train` function. In the default `main.cpp`, this points to the `pong.bin` file within the local project structure [main.cpp:10-10]().

### Action Space and Channels
When instantiating the `Trainer`, the user must specify parameters that match the Atari environment's requirements:
* **Input Channels**: Typically `3` for RGB screen observations [main.cpp:9-9]().
* **Number of Actions**: Set to `18` to cover the full legal action set of the Atari controller (8 directions + button combinations) [main.cpp:9-9]().

**System Configuration Association**
```mermaid
classDiagram
    class Main {
        +trainer: Trainer
        +main()
    }
    class Trainer {
        +input_channels: int
        +num_actions: int
        +capacity: int
        +train(seed, rom_path, frames)
    }
    class ALEInterface {
        +loadROM(string path)
        +act(int action)
        +getScreenRGB()
    }

    Main --> Trainer : Instantiates with (3, 18, 100000)
    Trainer --> ALEInterface : Loads rom_path from train() call
```
Sources: [main.cpp:7-12](), [README.md:9-14]()

---

## Setup and Dependencies

To enable Atari support, the Arcade Learning Environment must be built with SDL support to allow for visual rendering (optional but recommended for debugging).

### Prerequisites
The following system libraries are required for ALE to function correctly within the project [README.md:47-50]():
* `libsdl1.2-dev`
* `libsdl-gfx1.2-dev`
* `libsdl-image1.2-dev`

### Build Configuration
During the CMake configuration phase, the `libale.so` (or `.lib`) generated after building ALE must be linked to the `Reinforcement_CPP` executable to resolve environment symbols [README.md:88-93]().

Sources: [README.md:47-58](), [README.md:88-93]()

---

# Page: Build System and Project Setup

# Build System and Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This section provides a high-level overview of the build system and environment configuration for the **Pytorch-RL-CPP** project. The project utilizes **CMake** to manage its compilation process, linking the PyTorch C++ frontend (**LibTorch**) with the **Arcade Learning Environment (ALE)** to facilitate high-performance reinforcement learning in C++17.

## System Requirements and Tools

The project is structured to be built using standard C++ build tools. The following core components define the project setup:

*   **CMake (Minimum 3.14):** The build process is orchestrated by `CMakeLists.txt`, which handles dependency discovery and target generation [CMakeLists.txt:1-6]().
*   **C++17 Standard:** The codebase utilizes modern C++ features, requiring a compiler compatible with the C++17 standard [CMakeLists.txt:8-8]().
*   **Artifact Management:** The repository includes configurations to ensure that generated build artifacts (e.g., in `cmake-build-debug/` or `build/`) are ignored by version control statistics and diffs [ .gitattributes:1-2]().

## Build Infrastructure Overview

The build system is responsible for aggregating source files and linking against specialized external libraries.

### CMake Configuration
The `Reinforcement_CPP` executable is the primary build target. It compiles the core RL logic, including the `Trainer`, neural network modules (`dqn`, `categorical_dqn`, `noisy`), and memory buffers (`ExperienceReplay`, `PrioritizedExperienceReplay`) [CMakeLists.txt:20-20](). The build system requires explicit paths to be set for `Torch_DIR` and the `ALE` library location to resolve dependencies during the `find_package` and `find_library` phases [CMakeLists.txt:10-18, 25-25]().

For a detailed walkthrough of the variables, include directories, and linking logic, see [CMake Configuration](#2.1).

### Dependency Integration
There are two critical external dependencies that must be manually installed and configured before the project can be built:
1.  **LibTorch:** The PyTorch C++ distribution.
2.  **Arcade Learning Environment (ALE):** Used for Atari 2600 emulation.

A known technical challenge in this project is a namespace collision between ALE and LibTorch, which requires specific header inclusion ordering in `main.cpp`. 

For step-by-step installation instructions and details on resolving header conflicts, see [Installing Dependencies](#2.2).

## Project Structure Diagram

The following diagram illustrates how the build system connects the source code entities to the external library requirements.

**Build System Dependency Map**
```mermaid
graph TD
    subgraph "External Dependencies"
        ["libtorch (Torch_DIR)"]
        ["libale (LIBALE)"]
    end

    subgraph "Source Files (Reinforcement_CPP Target)"
        [main.cpp]
        [Trainer.cpp]
        [dqn.cpp]
        [ExperienceReplay.cpp]
        [PrioritizedExperienceReplay.cpp]
    end

    subgraph "Include Directories"
        ["/include"]
        ["/src"]
    end

    [main.cpp] --> ["libtorch (Torch_DIR)"]
    [main.cpp] --> ["libale (LIBALE)"]
    [Trainer.cpp] --> [dqn.cpp]
    [Trainer.cpp] --> [ExperienceReplay.cpp]
    
    ["/include"] -.-> [main.cpp]
    ["/src"] -.-> [main.cpp]

    ["CMakeLists.txt"] -- "target_link_libraries" --> ["libtorch (Torch_DIR)"]
    ["CMakeLists.txt"] -- "target_link_libraries" --> ["libale (LIBALE)"]
```
**Sources:** [CMakeLists.txt:10-26](), [main.cpp:1-20]()

## Code Entity to Build Target Mapping

This table maps the primary code entities to their respective roles within the build system.

| Code Entity | File Path | Role in Build System |
| :--- | :--- | :--- |
| **Executable Target** | `Reinforcement_CPP` | The final binary produced by `add_executable` [CMakeLists.txt:20-20](). |
| **Include Path** | `CPPRL_INCLUDE_DIRS` | Defines internal search paths for headers in `include/` and `src/` [CMakeLists.txt:13-16](). |
| **PyTorch Linkage** | `${TORCH_LIBRARIES}` | Linked via `target_link_libraries` after `find_package(Torch)` [CMakeLists.txt:18-26](). |
| **ALE Linkage** | `${LIBALE}` | Linked via `find_library` pointing to `libale.so` [CMakeLists.txt:25-26](). |

**Sources:** [CMakeLists.txt:1-27]()

---

# Page: CMake Configuration

# 2.1. CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build/CMakeFiles/CMakeOutput.log](build/CMakeFiles/CMakeOutput.log)
- [build/CMakeFiles/Reinforcement_CPP.dir/Trainer.cpp.o](build/CMakeFiles/Reinforcement_CPP.dir/Trainer.cpp.o)
- [build/CMakeFiles/Reinforcement_CPP.dir/main.cpp.o](build/CMakeFiles/Reinforcement_CPP.dir/main.cpp.o)
- [build/Reinforcement_CPP](build/Reinforcement_CPP)

</details>



This page provides a detailed walkthrough of the build system configuration for the Pytorch-RL-CPP project. The project uses CMake (version 3.14+) to manage dependencies, compiler standards, and the compilation of the reinforcement learning agents.

## Build Requirements

The project configuration defines several mandatory requirements for the build environment:

*   **CMake Version**: minimum version 3.14 is required [CMakeLists.txt:1-1]().
*   **C++ Standard**: The project is compiled using the C++17 standard [CMakeLists.txt:8-8]().
*   **Compiler Identification**: The build has been verified on Darwin systems using AppleClang (Clang 10.0.1) [build/CMakeFiles/CMakeOutput.log:1-35]().

## Dependency Resolution

The build system relies on two primary external libraries: **LibTorch** (the PyTorch C++ frontend) and the **Arcade Learning Environment (ALE)**.

### 1. PyTorch (LibTorch)
The `find_package(Torch REQUIRED)` command is used to load the necessary PyTorch configurations [CMakeLists.txt:18-18](). For this to succeed, the `Torch_DIR` must point to the specific CMake directory within the LibTorch installation [CMakeLists.txt:10-10]().

### 2. Arcade Learning Environment (ALE)
The system locates the ALE library file (`libale.so`) using the `find_library` command, searching in the specified installation path [CMakeLists.txt:25-25]().

## Project Structure and Compilation

The project defines a single executable target named `Reinforcement_CPP` [CMakeLists.txt:2-2]().

### Source Files
The following files are compiled into the final executable [CMakeLists.txt:20-20]():
*   `main.cpp`: Application entry point.
*   `Trainer.cpp` / `Trainer.h`: Training loop orchestration.
*   `dqn.cpp` / `dqn.h`: Deep Q-Network architecture.
*   `ExperienceReplay.cpp` / `ExperienceReplay.h`: Standard circular buffer.
*   `PrioritizedExperienceReplay.cpp` / `PrioritizedExperienceReplay.h`: Priority-based sampling.
*   `noisy.h`: NoisyLinear layer implementation.
*   `categorical_dqn.h`: Distributional RL architecture.

### Include Directories
The build system includes the `include` and `src` directories to resolve header files [CMakeLists.txt:13-16](), [CMakeLists.txt:23-23]().

### Linking
The executable is linked against both the ALE library and the Torch libraries [CMakeLists.txt:26-26]().

## Build Artifacts and Data Flow

### Build Process Diagram
The following diagram illustrates how the CMake configuration transforms source code and external libraries into the final binary.

**Title: CMake Build Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["Source Files (.cpp, .h)"]
        MAIN["main.cpp"]
        TRAIN["Trainer.cpp"]
        DQN["dqn.cpp"]
    end

    subgraph "External Dependencies"
        TORCH["LibTorch (Torch_DIR)"]
        ALE["libale.so (LIBALE)"]
    end

    subgraph "CMake Configuration"
        CML["CMakeLists.txt"]
        STD["set(CMAKE_CXX_STANDARD 17)"]
        FIND_T["find_package(Torch)"]
        FIND_A["find_library(LIBALE)"]
    end

    SRC --> CML
    TORCH --> FIND_T
    ALE --> FIND_A
    CML --> EXE["Reinforcement_CPP (Executable)"]
    
    style EXE stroke-width:4px
```
Sources: [CMakeLists.txt:1-27](), [build/CMakeFiles/CMakeOutput.log:1-35]()

### Linking Architecture
This diagram maps the code entities to the linked libraries and the resulting binary structure.

**Title: Linker and Artifact Mapping**
```mermaid
graph LR
    subgraph "Binary Entity: Reinforcement_CPP"
        OBJ1["Trainer.cpp.o"]
        OBJ2["main.cpp.o"]
        SYM["__text (Code Section)"]
    end

    subgraph "Linked Libraries"
        LIBT["libtorch.dylib / libtorch.so"]
        LIBA["libale.so"]
    end

    OBJ1 --> SYM
    OBJ2 --> SYM
    SYM -.-> LIBT
    SYM -.-> LIBA
    
    subgraph "Output Directory: build/"
        BIN["Reinforcement_CPP"]
        LOG["CMakeOutput.log"]
    end

    SYM --> BIN
```
Sources: [CMakeLists.txt:20-26](), [build/CMakeFiles/Reinforcement_CPP.dir/Trainer.cpp.o:1-1](), [build/Reinforcement_CPP:1-5]()

## Generated Artifacts

Upon successful execution of the build system, the following artifacts are generated in the `build/` directory:

| Artifact | Description |
| :--- | :--- |
| `Reinforcement_CPP` | The final compiled executable [build/Reinforcement_CPP:1-5](). |
| `CMakeFiles/` | Internal CMake metadata and object files (e.g., `main.cpp.o`, `Trainer.cpp.o`) [build/CMakeFiles/Reinforcement_CPP.dir/main.cpp.o:1-1](). |
| `CMakeOutput.log` | Detailed log of the compiler detection and system checks [build/CMakeFiles/CMakeOutput.log:1-13](). |

The `.gitattributes` file is configured to treat these build artifacts as vendored, ensuring they do not clutter repository statistics [Section 6.2 Overview]().

Sources: [CMakeLists.txt:1-27](), [build/CMakeFiles/CMakeOutput.log:1-35](), [build/Reinforcement_CPP:1-5](), [build/CMakeFiles/Reinforcement_CPP.dir/Trainer.cpp.o:1-1]()

---

# Page: Installing Dependencies

# Installing Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



This page provides a detailed technical guide for installing and configuring the two primary external dependencies required by the Pytorch-RL-CPP framework: the **Arcade Learning Environment (ALE)** and **LibTorch** (the PyTorch C++ frontend). 

The project is designed to bridge high-performance reinforcement learning with a C++ native environment, necessitating specific build-time configurations and careful header management to avoid namespace conflicts.

## 1. Arcade Learning Environment (ALE)

The Arcade Learning Environment serves as the interface for Atari 2600 games. For this project, it must be built with SDL support enabled to facilitate potential rendering and interface capabilities.

### System Prerequisites
Before building ALE, the following SDL development libraries must be installed on the host system:
*   `libsdl1.2-dev`
*   `libsdl-gfx1.2-dev`
*   `libsdl-image1.2-dev`

### Building from Source
The ALE is integrated into the project by linking against its shared object file (`libale.so`). The recommended build process is as follows:

```bash
mkdir build && cd build
cmake -DUSE_SDL=ON -DUSE_RLGLUE=OFF -DBUILD_EXAMPLES=ON ..
make -j 4
```

### Integration in CMake
Once built, the path to the resulting library must be specified in the project's root `CMakeLists.txt` so that the linker can locate the ALE symbols.

| Configuration Item | Code Entity | Description |
| :--- | :--- | :--- |
| Library Search | `find_library` | Locates `libale.so` in the specified directory [CMakeLists.txt:25-25](). |
| Linker Target | `target_link_libraries` | Links the `${LIBALE}` variable to the `Reinforcement_CPP` executable [CMakeLists.txt:26-26](). |

**Sources:** [README.md:45-58](), [CMakeLists.txt:25-26]()

---

## 2. LibTorch (PyTorch C++ Frontend)

LibTorch provides the tensor computation and automatic differentiation engine used by the models in `dqn.h` and `categorical_dqn.h`.

### Installation and Path Configuration
LibTorch should be downloaded as a pre-compiled zip from the official PyTorch website. Unlike standard libraries, its location is manually specified in the build system:

1.  **Set Torch Directory**: Update the `Torch_DIR` variable in `CMakeLists.txt` to point to the `share/cmake/Torch` directory within your LibTorch installation [CMakeLists.txt:10-10]().
2.  **Environment Variables**: Ensure `libtorch/lib` is added to your `PATH` (or `LD_LIBRARY_PATH` on Linux) to allow the executable to find the dynamic libraries at runtime [README.md:86-87]().

### Build Workflow
The project uses `find_package(Torch REQUIRED)` to load the necessary CMake configurations provided by LibTorch [CMakeLists.txt:18-18]().

**Sources:** [README.md:72-87](), [CMakeLists.txt:10-18]()

---

## 3. Critical Include Ordering and Namespace Collision

A significant technical constraint exists when integrating ALE and LibTorch within the same translation unit. The ALE headers utilize the `std` namespace in a manner that can interfere with the template-heavy LibTorch headers if not managed correctly.

### The Conflict
The `ale_interface.hpp` file can cause namespace collisions if included before or simultaneously with certain Torch components. To resolve this, the application entry point `main.cpp` enforces a strict include order.

### Implementation in main.cpp
The `Trainer.h` header (which includes `torch/torch.h`) must be declared before the ALE interface.

```cpp
// main.cpp
#include "Trainer.h" // Contains LibTorch imports
#include <iostream>

// Move torch imports before ale because ale uses namespace std 
// which interferes with the torch imports.
#include "path/to/ale_interface.hpp" 
```

### Data Flow: Dependency Integration
The following diagram illustrates how the dependencies are mapped to the code entities and the build process.

**Dependency to Code Entity Mapping**
```mermaid
graph TD
    subgraph "External Dependencies"
        [libtorch_zip] --> |"find_package(Torch)"| B["${TORCH_LIBRARIES}"]
        [ALE_Source] --> |"make -j4"| C["libale.so"]
    end

    subgraph "Code Entity Space"
        B --> |"target_link_libraries"| EXE["Reinforcement_CPP"]
        C --> |"target_link_libraries"| EXE
        
        HDR1["dqn.h"] --> |"uses"| B
        HDR2["Trainer.h"] --> |"uses"| B
        MAIN["main.cpp"] --> |"includes"| HDR2
        MAIN --> |"includes"| ALE_HDR["ale_interface.hpp"]
    end

    subgraph "Constraint Space"
        HDR2 -.-> |"Must precede"| ALE_HDR
    end
```

**Sources:** [main.cpp:1-4](), [CMakeLists.txt:25-26]()

---

## 4. Build System Summary

The build process is orchestrated by CMake, requiring version 3.14 or higher [CMakeLists.txt:1-1](). The following table summarizes the key files involved in the build and their roles:

| File | Role |
| :--- | :--- |
| `CMakeLists.txt` | Defines `CPPRL_INCLUDE_DIRS`, links `LIBALE` and `TORCH_LIBRARIES` [CMakeLists.txt:13-26](). |
| `main.cpp` | Entry point; instantiates `Trainer` and configures the Atari ROM path [main.cpp:7-12](). |
| `Trainer.cpp` | Orchestrates the training loop using both ALE and LibTorch [Trainer.h:1-10](). |

**Dependency Interaction Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Neural Network Logic"
        "Game Environment"
        "Build Orchestrator"
    end

    subgraph "Code Entity Space"
        "Neural Network Logic" --> DQN_H["dqn.h"]
        "Neural Network Logic" --> CDQN_H["categorical_dqn.h"]
        "Game Environment" --> ALE["ale_interface.hpp"]
        "Build Orchestrator" --> CM["CMakeLists.txt"]
    end

    DQN_H --> |"Depends on"| LT["LibTorch"]
    CDQN_H --> |"Depends on"| LT["LibTorch"]
    ALE --> |"Linked via"| LALE["libale.so"]
    CM --> |"Configures"| LT
    CM --> |"Locates"| LALE
```

**Sources:** [CMakeLists.txt:1-27](), [main.cpp:1-12](), [README.md:88-94]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [Trainer.h](Trainer.h)

</details>



The Pytorch-RL-CPP system is designed with a modular approach to Reinforcement Learning, separating environment interaction, neural network modeling, and experience storage. At the center of this architecture is the `Trainer` class, which orchestrates the data flow between the Arcade Learning Environment (ALE), the LibTorch-based neural networks, and the replay buffers.

### System Overview Diagram

This diagram illustrates how the primary code entities interact during a training step, bridging the gap between high-level RL concepts and the specific classes implemented in the codebase.

**Component Interaction Map**
```mermaid
graph TD
    subgraph "Entrypoint"
        [main.cpp] -- "instantiates" --> [Trainer]
    end

    subgraph "Trainer Orchestration (Trainer.h)"
        [Trainer] -- "manages" --> [ALEInterface]
        [Trainer] -- "updates" --> [DQN_online]
        [Trainer] -- "syncs to" --> [DQN_target]
        [Trainer] -- "pushes to" --> [ExperienceReplay]
    end

    subgraph "Neural Networks"
        [DQN_online] -- "inherits" --> [torch::nn::Module]
        [DQN_target] -- "inherits" --> [torch::nn::Module]
    end

    subgraph "Memory"
        [ExperienceReplay] -- "stores" --> [Transition_Tuples]
    end

    [Trainer] -- "calls train()" --> [ALEInterface]
    [ALEInterface] -- "returns raw pixels" --> [get_tensor_observation]
    [get_tensor_observation] -- "returns torch::Tensor" --> [Trainer]
```
**Sources:** [Trainer.h:14-40](), [main.cpp:1-11](), [dqn.h:10-15]()

---

## [Application Entrypoint (main.cpp)](#3.1)

The `main.cpp` file serves as the bootstrap for the entire application. It handles the initial configuration of hyperparameters, such as the replay buffer `capacity` and the environment's `num_actions`. Crucially, it manages the specific include order required to prevent namespace collisions between the Arcade Learning Environment and LibTorch.

For details, see [Application Entrypoint (main.cpp)](#3.1).

**Sources:** [main.cpp:1-11]()

---

## [Trainer: Training Loop Orchestration](#3.2)

The `Trainer` class is the central engine of the repository. Defined in `Trainer.h` and implemented in `Trainer.cpp`, it holds the `ALEInterface` for Atari emulation and two instances of the `DQN` class: the online network for action selection and the target network for stable Q-value estimation.

**Key Responsibilities:**
*   **Observation Processing:** Converting raw pixel data from ALE into `torch::Tensor` format via `get_tensor_observation()`.
*   **Action Selection:** Implementing epsilon-greedy exploration using `epsilon_by_frame()`.
*   **Network Synchronization:** Periodically updating the target network weights using the `loadstatedict()` utility.

**Trainer Architecture Diagram**
```mermaid
graph LR
    subgraph "Trainer::train()"
        A["ale.act()"] --> B["get_tensor_observation()"]
        B --> C["buffer.push()"]
        C --> D["compute_td_loss()"]
        D --> E["dqn_optimizer.step()"]
    end
    
    subgraph "Trainer State"
        F["ALEInterface ale"]
        G["DQN network"]
        H["DQN target_network"]
        I["ExperienceReplay buffer"]
    end
```
For details, see [Trainer: Training Loop Orchestration](#3.2).

**Sources:** [Trainer.h:14-34](), [Trainer.cpp:1-128]()

---

## [Double DQN Optimization (compute_td_loss)](#3.3)

The optimization logic is encapsulated within the `compute_td_loss()` method of the `Trainer` class. This method implements the Double DQN algorithm to mitigate overestimation bias. It samples batches from the `ExperienceReplay` buffer and uses both the online and target networks to calculate the temporal difference (TD) error.

**Core Logic Flow:**
1.  **Sampling:** Retrieve a random batch of transitions from the buffer.
2.  **Selection:** The online `network` chooses the best action for the next state.
3.  **Evaluation:** The `target_network` evaluates the Q-value of that chosen action.
4.  **Backpropagation:** Compute Mean Squared Error (MSE) loss and update the online network parameters via the `dqn_optimizer`.

For details, see [Double DQN Optimization (compute_td_loss)](#3.3).

**Sources:** [Trainer.h:28-28](), [Trainer.cpp:8-25]()

---

## System Components Table

| Component | File(s) | Role |
| :--- | :--- | :--- |
| **Trainer** | `Trainer.h`, `Trainer.cpp` | Orchestrates training loop and loss computation. |
| **DQN** | `dqn.h` | Defines the Convolutional Neural Network architecture. |
| **ExperienceReplay** | `ExperienceReplay.h`, `.cpp` | Circular buffer for storing and sampling transitions. |
| **ALE Interface** | `ale_interface.hpp` | External dependency providing the Atari environment. |
| **Optimizer** | `Trainer.h` | `torch::optim::Adam` used for weight updates. |

**Sources:** [Trainer.h:16-19](), [dqn.h:10-15](), [ExperienceReplay.h:13-20]()

---

# Page: Application Entrypoint (main.cpp)

# Application Entrypoint (main.cpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)

</details>



The `main.cpp` file serves as the bootstrap mechanism for the entire reinforcement learning system. Its primary responsibilities are the instantiation of the `Trainer` class with global hyperparameters, the specification of the target Atari ROM environment, and the execution of the training lifecycle.

### Inclusion Order and Namespace Collision

A critical technical constraint in `main.cpp` involves the sequence of header inclusions. The project integrates the **Arcade Learning Environment (ALE)** and **LibTorch**. Because ALE utilizes `namespace std` in a manner that can conflict with LibTorch's internal templates and types, LibTorch-related headers (via `Trainer.h`) must be included before the ALE interface.

| Header | Purpose | Requirement |
| :--- | :--- | :--- |
| `Trainer.h` | Core training logic and LibTorch dependencies | Must be included first [main.cpp:1-3]() |
| `ale_interface.hpp` | ALE environment interface | Must be included after Torch-related headers [main.cpp:4-4]() |

**Sources:**
* [main.cpp:1-4]()

---

### Bootstrapping the Trainer

The application entrypoint initializes the `Trainer` object, which encapsulates the neural networks (DQN), the experience replay buffer, and the optimization logic. During instantiation, specific architectural hyperparameters are defined that determine the shape of the input tensors and the capacity of the memory systems.

#### Hyperparameter Configuration
The `Trainer` constructor in `main.cpp` is called with the following hardcoded parameters:

*   **Input Channels (3):** Corresponds to the RGB channels of the Atari frames [main.cpp:9-9]().
*   **Number of Actions (18):** Represents the standard full action set for the Atari 2600 joystick [main.cpp:9-9]().
*   **Buffer Capacity (100,000):** Sets the maximum number of transitions stored in the `ExperienceReplay` or `PrioritizedExperienceReplay` buffer [main.cpp:9-9]().

#### Execution Flow: main() to Trainer::train()
The entrypoint initiates the training process by calling `trainer.train()`. This method requires three specific arguments:
1.  **Seed:** An integer used for reproducibility across the environment and network initializations [main.cpp:10-10]().
2.  **ROM Path:** A string literal pointing to the specific Atari `.bin` file to be loaded by the ALE [main.cpp:10-10]().
3.  **Frame Count:** The total number of environment steps (frames) the agent will experience during the training session (set to 1,000,000) [main.cpp:10-10]().

**Sources:**
* [main.cpp:7-12]()
* [Trainer.h:1-15]() (referenced via main.cpp)

---

### Data Flow and Initialization Diagram

The following diagram illustrates how `main.cpp` acts as the bridge between the filesystem (ROMs), the RL Engine (`Trainer`), and the external dependencies.

**System Bootstrap Sequence**
```mermaid
graph TD
    subgraph "Application Entrypoint (main.cpp)"
        START["main()"]
        INIT["Instantiate Trainer(3, 18, 100000)"]
        EXEC["trainer.train(123, ROM_PATH, 1000000)"]
    end

    subgraph "Core RL Engine"
        Trainer["class Trainer"]
        DQN["struct DQN / CategoricalDQN"]
        ER["class ExperienceReplay"]
    end

    subgraph "External Dependencies"
        ALE["ALEInterface (ale_interface.hpp)"]
        TORCH["LibTorch (torch/torch.h)"]
        ROM[("pong.bin")]
    end

    START --> INIT
    INIT --> Trainer
    Trainer --> DQN
    Trainer --> ER
    EXEC --> ALE
    ALE --> ROM
    EXEC -.-> TORCH
```
**Sources:**
* [main.cpp:7-12]()
* [CMakeLists.txt:20-26]()

---

### Entity Mapping: Natural Language to Code

This table maps high-level system requirements described in the documentation to the specific code entities found in the `main.cpp` and the build configuration.

| System Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| **Bootstrap Function** | `int main()` | [main.cpp:7-12]() |
| **Environment Driver** | `ALEInterface` | [main.cpp:4-4]() |
| **Agent Controller** | `Trainer trainer` | [main.cpp:9-9]() |
| **ROM Resource** | `"/.../atari_roms/pong.bin"` | [main.cpp:10-10]() |
| **Linker Target** | `Reinforcement_CPP` | [CMakeLists.txt:20-20]() |
| **Library Linkage** | `${LIBALE}`, `${TORCH_LIBRARIES}` | [CMakeLists.txt:26-26]() |

**Sources:**
* [main.cpp:1-12]()
* [CMakeLists.txt:1-27]()

---

### Build and Linkage Context

While `main.cpp` contains the logic, the `CMakeLists.txt` file ensures that the entrypoint is correctly compiled and linked against the necessary libraries. The executable `Reinforcement_CPP` is composed of `main.cpp` and its supporting implementation files.

**Key Build Directives for main.cpp:**
*   **Executable Definition:** `add_executable(Reinforcement_CPP main.cpp ...)` [CMakeLists.txt:20-20]().
*   **Library Linking:** The entrypoint requires `libale.so` and the `TORCH_LIBRARIES` to resolve symbols for the environment and neural networks respectively [CMakeLists.txt:25-26]().

**Sources:**
* [CMakeLists.txt:20-26]()

---

# Page: Trainer: Training Loop Orchestration

# Trainer: Training Loop Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Trainer.cpp](Trainer.cpp)
- [Trainer.h](Trainer.h)

</details>



The `Trainer` class is the central orchestrator of the reinforcement learning pipeline. It manages the interaction between the agent's neural networks, the experience replay buffer, and the Arcade Learning Environment (ALE). It handles the transition from raw environment observations to PyTorch tensors, executes the training loop, and manages the synchronization of the target network.

## Class Initialization and Components

The `Trainer` constructor initializes the primary components required for Deep Q-Learning. It instantiates two identical `DQN` architectures—the online `network` and the `target_network`—and configures the `Adam` optimizer with a learning rate of `0.0001` and `beta1` of `0.5` [Trainer.cpp:12-17]().

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Experience Buffer** | `buffer` | An `ExperienceReplay` instance for storing transitions [Trainer.h:16](). |
| **Online Network** | `network` | The primary DQN used for action selection and gradient updates [Trainer.h:17](). |
| **Target Network** | `target_network` | A secondary DQN used to provide stable Q-value targets [Trainer.h:17](). |
| **Optimizer** | `dqn_optimizer` | PyTorch Adam optimizer applied to `network.parameters()` [Trainer.cpp:16-17](). |
| **Environment** | `ale` | The `ALEInterface` for interacting with Atari ROMs [Trainer.h:19](). |

**Sources:** [Trainer.h:14-25](), [Trainer.cpp:12-17]()

## The Training Lifecycle (train)

The `train()` method implements the main reinforcement learning loop. It follows a standard agent-environment interaction cycle: observing the state, selecting an action via an epsilon-greedy strategy, executing the action in ALE, and storing the resulting transition in the replay buffer [Trainer.cpp:114-179]().

### Action Selection and Epsilon Decay
Exploration is managed via `epsilon_by_frame()`, which calculates an exponential decay from `epsilon_start` (1.0) to `epsilon_final` (0.01) based on the current frame ID and a decay constant of 30,000 [Trainer.cpp:78-80](). 

*   **Exploration:** If a random value is less than epsilon, a random action is sampled from `ale.getLegalActionSet()` [Trainer.cpp:129-131]().
*   **Exploitation:** Otherwise, the online `network` predicts Q-values via `network.act(state_tensor)`, and the action with the highest value is selected [Trainer.cpp:133-135]().

### Observation Processing
The environment provides raw RGB data via `ale.getScreenRGB()`. The `get_tensor_observation()` method converts this `std::vector<unsigned char>` into a `torch::Tensor` with dimensions `{1, 3, 210, 160}` [Trainer.cpp:82-92](). This conversion involves casting the unsigned chars to `int64_t` before creating the blob [Trainer.cpp:86-90]().

### Environment and Code Entity Mapping
The following diagram illustrates how the `Trainer::train` loop bridges the gap between the ALE environment and the PyTorch models.

**Trainer Orchestration Flow**
```mermaid
graph TD
    subgraph "ALE Environment Space"
        ALE_ACT["ale.act(a)"]
        ALE_SCREEN["ale.getScreenRGB(state)"]
        ALE_DONE["ale.game_over()"]
    end

    subgraph "Trainer Logic (Trainer.cpp)"
        T_TRAIN["train() loop"]
        T_EPS["epsilon_by_frame()"]
        T_OBS["get_tensor_observation()"]
        T_PUSH["buffer.push()"]
        T_LOSS["compute_td_loss()"]
    end

    subgraph "Model Space (dqn.h)"
        DQN_ACT["network.act(state_tensor)"]
    end

    T_TRAIN --> T_EPS
    T_TRAIN --> T_OBS
    ALE_SCREEN -.-> T_OBS
    T_OBS --> DQN_ACT
    DQN_ACT --> ALE_ACT
    ALE_ACT --> ALE_DONE
    ALE_DONE --> T_PUSH
    T_TRAIN --> T_LOSS
```
**Sources:** [Trainer.cpp:114-172](), [Trainer.cpp:82-92](), [Trainer.cpp:78-80]()

## Target Network Synchronization

To stabilize training, the `target_network` parameters are periodically updated to match the online `network`. This occurs every 1,000 epochs within the `train()` loop [Trainer.cpp:167-170]().

The synchronization is performed by `loadstatedict()`, which manually copies parameters and buffers from the source model to the target model [Trainer.cpp:94-112]().
1.  **Disable Gradients:** `torch::autograd::GradMode::set_enabled(false)` is called to ensure the copy operation does not interfere with the autograd graph [Trainer.cpp:96]().
2.  **Iterate Parameters:** It retrieves `named_parameters()` from both models [Trainer.cpp:97-98]().
3.  **Copy Tensors:** For each parameter name in the target model, it finds the corresponding tensor in the source model's parameters or buffers and performs an in-place `copy_()` [Trainer.cpp:100-111]().

**Sources:** [Trainer.cpp:94-112](), [Trainer.cpp:167-170]()

## Data Flow: From Environment to Buffer

The data flow within the `Trainer` ensures that every transition is captured in a format suitable for batch training.

**Transition Data Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        RGB["ale.getScreenRGB()"] --> VEC["std::vector<unsigned char>"]
        VEC --> TOBS["get_tensor_observation()"]
        TOBS --> ST["torch::Tensor (State)"]
    end

    subgraph "Transition Storage"
        ST --> PUSH["buffer.push()"]
        ACT["Action (a)"] --> PUSH
        REW["Reward (float)"] --> PUSH
        DONE["Done (bool)"] --> PUSH
    end

    subgraph "Replay Buffer (ExperienceReplay.cpp)"
        PUSH --> DEQUE["std::deque<Transition>"]
    end
```

### Key Training Constraints
*   **Buffer Warmup:** Optimization via `compute_td_loss()` only begins once the buffer contains at least 10,000 transitions [Trainer.cpp:162-165]().
*   **Batch Size:** Training uses a fixed batch size of 32 transitions [Trainer.h:23]().
*   **Discount Factor:** The future reward discount (`gamma`) is set to 0.99 [Trainer.h:24]().

**Sources:** [Trainer.cpp:151-165](), [Trainer.h:20-25](), [Trainer.cpp:82-92]()

---

# Page: Double DQN Optimization (compute_td_loss)

# Double DQN Optimization (compute_td_loss)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Trainer.cpp](Trainer.cpp)
- [Trainer.h](Trainer.h)

</details>



The `compute_td_loss` method is the core optimization routine within the `Trainer` class. It implements the Double Deep Q-Network (Double DQN) algorithm to mitigate the overestimation bias of standard DQN. This method handles the transition from raw experience storage to gradient-based parameter updates using Libtorch.

### Data Flow and Batch Processing

Optimization begins by sampling a random mini-batch from the `ExperienceReplay` buffer. The sampled transitions, stored as a vector of tuples, are decomposed and concatenated into contiguous tensors to enable efficient GPU/CPU batch processing.

| Data Stage | Description | Code Reference |
| :--- | :--- | :--- |
| **Sampling** | Retrieves a vector of tuples containing (state, next_state, action, reward, done). | [Trainer.cpp:20-21]() |
| **Decomposition** | Iterates through the batch to separate components into individual vectors. | [Trainer.cpp:29-35]() |
| **Concatenation** | Uses `torch::cat` to transform vectors of tensors into high-dimensional batch tensors. | [Trainer.cpp:44-48]() |

**Diagram: Batch Preparation Workflow**
```mermaid
graph TD
    subgraph "Memory Space"
        B["ExperienceReplay::buffer"]
    end

    subgraph "compute_td_loss Processing"
        S["sample_queue(batch_size)"] --> V["std::vector of tuples"]
        V --> L["Loop & push_back"]
        L --> C["torch::cat()"]
    end

    B -- "Random Samples" --> S
    C -- "Result" --> BT["states_tensor, rewards_tensor, etc."]
```
Sources: [Trainer.cpp:19-49](), [Trainer.h:16]()

### Double DQN Logic

The implementation follows the Double DQN principle where the selection of the best action for the next state is decoupled from the evaluation of that action. This is achieved using two distinct networks:
1.  **Online Network (`network`)**: Used to select the action with the highest Q-value for the next state.
2.  **Target Network (`target_network`)**: Used to calculate the Q-value (evaluation) of the action selected by the online network.

The expected Q-value is calculated using the Bellman equation:
$Q_{expected} = Reward + \gamma \cdot Q_{target}(s', \text{argmax}_{a'} Q_{online}(s', a')) \cdot (1 - Done)$

**Diagram: Double DQN Tensor Operations**
```mermaid
graph TD
    subgraph "Action Selection (Online Network)"
        NS["new_states_tensor"] --> N_FWD["network.forward()"]
        N_FWD --> MAX["max(1)"]
        MAX --> MAX_IDX["maximum (indices)"]
    end

    subgraph "Action Evaluation (Target Network)"
        NS --> T_FWD["target_network.forward()"]
        T_FWD --> GATH["gather()"]
        MAX_IDX --> GATH
        GATH --> NQV["next_q_value"]
    end

    subgraph "Loss Computation"
        NQV --> BELL["Bellman Equation"]
        R["rewards_tensor"] --> BELL
        D["dones_tensor"] --> BELL
        BELL --> EXP["expected_q_value"]
        EXP --> MSE["torch::mse_loss"]
        Q["current q_value"] --> MSE
    end
```
Sources: [Trainer.cpp:51-61](), [Trainer.h:17]()

### Loss Computation and Backpropagation

The final stage of the optimization step involves calculating the Mean Squared Error (MSE) between the predicted Q-values of the actions actually taken and the target Q-values calculated via the Double DQN logic.

1.  **Current Q-Value Extraction**: The code uses `gather(1, actions_tensor.unsqueeze(1))` to extract the specific Q-values corresponding to the actions stored in the replay buffer [Trainer.cpp:57]().
2.  **MSE Loss**: `torch::mse_loss` is calculated between the current `q_value` and the `expected_q_value` [Trainer.cpp:61]().
3.  **Optimizer Step**: The `dqn_optimizer` (an instance of `torch::optim::Adam`) performs the parameter update [Trainer.cpp:63-65]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `dqn_optimizer` | Adam optimizer initialized with learning rate 0.0001 and beta1 0.5. | [Trainer.cpp:16-17]() |
| `zero_grad()` | Clears gradients from the previous iteration. | [Trainer.cpp:63]() |
| `backward()` | Computes gradients via autograd. | [Trainer.cpp:64]() |
| `step()` | Updates `network` weights based on computed gradients. | [Trainer.cpp:65]() |

Sources: [Trainer.cpp:51-67](), [Trainer.h:18]()

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categorical_dqn.h](categorical_dqn.h)
- [dqn.h](dqn.h)
- [noisy.h](noisy.h)

</details>



This page provides an overview of the neural network architectures implemented in the Pytorch-RL-CPP library. These modules define how agents process environment observations—ranging from raw pixel data to abstract state vectors—and how they determine the optimal actions or value distributions.

The architectures are implemented as `torch::nn::Module` structs, leveraging the Libtorch C++ frontend to provide high-performance forward passes and gradient computations.

### Architectural Overview

The library supports three primary architectural components that can be composed to form various Reinforcement Learning agents:

1.  **Convolutional Q-Networks**: Standard architectures for processing spatial data (Atari frames).
2.  **Distributional Networks**: Networks that output a probability distribution over possible return values rather than a single scalar mean.
3.  **Noisy Layers**: Specialized linear layers that inject learnable noise to facilitate exploration.

The following diagram illustrates the relationship between these architectural components and the core RL entities in the codebase:

**Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Neural Network Modules"
        DQN["struct DQN (dqn.h)"]
        CDQN["struct CategoricalDQN (categorical_dqn.h)"]
        NL["struct NoisyLinear (noisy.h)"]
    end

    subgraph "Core Components"
        TR["Trainer (Trainer.h)"]
        OPT["torch::optim::Adam"]
    end

    TR -->|"instantiates"| DQN
    TR -->|"instantiates"| CDQN
    CDQN -->|"uses"| NL
    DQN -.->|"gradient descent"| OPT
    CDQN -.->|"gradient descent"| OPT
```
Sources: [dqn.h:10-10](), [categorical_dqn.h:12-12](), [noisy.h:11-11](), [Trainer.h:1-20]()

---

### DQN: Convolutional Q-Network
The `DQN` struct implements the classic architecture used for Atari games. It utilizes three convolutional layers to extract spatial features from input frames, followed by fully connected layers to map these features to action-specific Q-values.

*   **Feature Extraction**: Three `torch::nn::Conv2d` layers with decreasing kernel sizes and varying strides.
*   **Decision Making**: A large hidden linear layer (`64*22*16` to `512`) followed by an output layer representing `num_actions`.
*   **Action Selection**: The `act()` method performs a greedy selection by taking the `argmax` of the forward pass results.

For details, see [DQN: Convolutional Q-Network](#4.1).

Sources: [dqn.h:11-24](), [dqn.h:37-41]()

---

### CategoricalDQN: Distributional RL (C51)
The `CategoricalDQN` struct implements the C51 algorithm's architecture. Instead of predicting a single expected value for each action, it predicts a categorical distribution across a fixed set of "atoms" representing different possible reward outcomes.

*   **Hybrid Layers**: Combines standard `torch::nn::Linear` layers with `NoisyLinear` layers for exploration.
*   **Distributional Output**: The final output is reshaped and normalized via `torch::softmax` to produce probabilities across the support defined by `Vmin`, `Vmax`, and `num_atoms`.
*   **Projection**: The `act()` method calculates the expected value by performing a dot product between the predicted distribution and a `linspace` of the support atoms.

For details, see [CategoricalDQN: Distributional Reinforcement Learning (C51)](#4.2).

Sources: [categorical_dqn.h:13-24](), [categorical_dqn.h:32-34](), [categorical_dqn.h:36-41]()

---

### NoisyLinear: Factorized Gaussian Noise
`NoisyLinear` is a drop-in replacement for standard linear layers designed to replace $\epsilon$-greedy exploration with parameter-space noise. It maintains both "mean" and "sigma" weights, allowing the agent to learn the appropriate level of exploration for different states.

*   **Noise Buffers**: Uses `W_epsilon` and `b_epsilon` buffers to store stochastic noise generated via `scale_noise()`.
*   **Training vs. Eval**: In training mode, noise is added to the weights; in evaluation mode, the layer acts deterministically using only the learned means.
*   **Parameter Initialization**: Uses specialized `reset_params` and `reset_noise` methods to maintain stability during training.

For details, see [NoisyLinear: Factorized Gaussian Noise for Exploration](#4.3).

Sources: [noisy.h:11-23](), [noisy.h:25-38](), [noisy.h:49-56]()

---

### Data Flow and Layer Interactions

The following diagram demonstrates how data flows through a complex architecture like the `CategoricalDQN`, which incorporates both standard and noisy components.

**CategoricalDQN Data Flow**
```mermaid
sequenceDiagram
    participant I as Input Tensor
    participant L as Linear1/2 (ReLU)
    participant N as NoisyLinear1 (ReLU)
    participant O as NoisyLinear2 (Output)
    participant S as Softmax/View
    
    I->>L: [batch, num_inputs]
    L->>N: [batch, 128]
    Note over N: reset_noise() called per step
    N->>O: [batch, 512]
    O->>S: [batch, num_actions * num_atoms]
    S->>S: view({-1, num_atoms})
    Note right of S: Distributional mapping
    S->>I: [batch, num_actions, num_atoms]
```
Sources: [categorical_dqn.h:26-34](), [noisy.h:25-38]()

---

# Page: DQN: Convolutional Q-Network

# DQN: Convolutional Q-Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [dqn.h](dqn.h)

</details>



The `DQN` struct implements a Deep Q-Network designed for visual input, such as frames from the Arcade Learning Environment. It utilizes a series of convolutional layers to extract spatial features followed by fully-connected layers to estimate Q-values for each possible action.

### Implementation Overview

The network is implemented as a `torch::nn::Module` [dqn.h:10-10](). It consists of three convolutional layers and two linear (fully-connected) layers. The architecture is designed to process input tensors (typically image frames) and output a vector of Q-values representing the expected future rewards for each action.

#### Layer Configuration
The network uses the following layer specifications [dqn.h:13-24]():

| Layer | Type | Input Channels/Features | Output Channels/Features | Kernel Size | Stride |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `conv1` | Conv2d | `input_channels` | 32 | 8 | 4 |
| `conv2` | Conv2d | 32 | 64 | 4 | 2 |
| `conv3` | Conv2d | 64 | 64 | 3 | 1 |
| `linear1`| Linear | 22,528 (64 * 22 * 16) | 512 | N/A | N/A |
| `output` | Linear | 512 | `num_actions` | N/A | N/A |

**Sources:** [dqn.h:10-25](), [dqn.h:43-44]()

### Data Flow and Forward Pass

The `forward()` method defines how input tensors transition through the network layers to produce action-value estimates.

1.  **Feature Extraction**: The input tensor passes through three `Conv2d` layers (`conv1`, `conv2`, `conv3`), each followed by a `torch::relu` activation function [dqn.h:27-29]().
2.  **Flattening**: The spatial output from the final convolutional layer is flattened into a 1D vector per batch item using `input.view({input.size(0), -1})` [dqn.h:31-31]().
3.  **Hidden Representation**: The flattened vector (size 22,528) is passed through `linear1` and another `torch::relu` activation to produce a 512-dimensional hidden state [dqn.h:32-32]().
4.  **Output Generation**: The hidden state is mapped to the final action space via the `output` layer, resulting in a tensor of size `num_actions` [dqn.h:33-34]().

#### Structural Mapping
The following diagram maps the logical flow of data to the C++ entities defined in `dqn.h`.

**DQN Data Flow Diagram**
```mermaid
graph TD
    subgraph "Input Processing"
        INPUT["torch::Tensor (input)"] --> CONV1["conv1 (Conv2d)"]
    end

    subgraph "Feature Extraction"
        CONV1 --> RELU1["torch::relu"]
        RELU1 --> CONV2["conv2 (Conv2d)"]
        CONV2 --> RELU2["torch::relu"]
        RELU2 --> CONV3["conv3 (Conv2d)"]
        CONV3 --> RELU3["torch::relu"]
    end

    subgraph "Dimensionality Reduction"
        RELU3 --> VIEW["input.view() (Flatten)"]
    end

    subgraph "Q-Value Estimation"
        VIEW --> LIN1["linear1 (Linear)"]
        LIN1 --> RELU4["torch::relu"]
        RELU4 --> OUT["output (Linear)"]
    end

    OUT --> RESULT["torch::Tensor (Q-values)"]
```
**Sources:** [dqn.h:26-35](), [dqn.h:43-44]()

### Action Selection

The `act()` method provides a high-level interface for greedy action selection based on the current network weights.

*   **Greedy Selection**: It first performs a `forward()` pass to obtain Q-values for the given state [dqn.h:38-38]().
*   **Max Value Index**: It uses `q_value.max(1)` to find the maximum Q-value along the action dimension (dimension 1). It extracts the index of this maximum value (the action) using `std::get<1>(...)` [dqn.h:39-39]().
*   **Return**: Returns the selected action as a `torch::Tensor` [dqn.h:40-40]().

#### Logic to Code Entity Mapping
This diagram bridges the conceptual "Greedy Action Selection" to the specific implementation details in the `DQN` struct.

**Action Selection Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Input State"]
        S2["Calculate Values"]
        S3["Find Best Action"]
    end

    subgraph "Code Entity Space (dqn.h)"
        E1["state (torch::Tensor)"]
        E2["forward(state)"]
        E3["q_value.max(1)"]
        E4["act(state)"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    E4 --> E2
    E2 --> E3
```
**Sources:** [dqn.h:37-41]()

### Usage in the System

The `DQN` network is instantiated within the `Trainer` class [Trainer.h:22-22](). During the training loop, the `Trainer` maintains two instances:
1.  **Online Network**: Used for selecting actions via `act()` and calculating current Q-values.
2.  **Target Network**: A periodically updated copy used to provide stable Q-value targets for the Bellman equation during the `compute_td_loss` phase [Trainer.cpp:8-8]().

**Sources:** [dqn.h:1-45](), [Trainer.h:22-22](), [Trainer.cpp:8-8]()

---

# Page: CategoricalDQN: Distributional Reinforcement Learning (C51)

# CategoricalDQN: Distributional Reinforcement Learning (C51)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categorical_dqn.h](categorical_dqn.h)
- [noisy.h](noisy.h)

</details>



The `CategoricalDQN` struct implements the C51 algorithm, a distributional approach to Reinforcement Learning. Unlike standard DQN which predicts a single scalar Q-value for each action, Categorical DQN predicts a probability distribution over a discrete set of reward values (atoms). This allows the agent to model the inherent uncertainty and multimodality of returns in complex environments.

### Architecture Overview

The network architecture combines standard linear layers with `NoisyLinear` layers to facilitate exploration through parameter noise rather than epsilon-greedy strategies. The output layer is specialized to produce a distribution of size `num_actions * num_atoms`.

#### Layer Composition
1.  **Standard Feature Extraction**: Two fully connected `torch::nn::Linear` layers with 128 hidden units each [categorical_dqn.h:19-20]().
2.  **Noisy Exploration Layers**: Two `NoisyLinear` layers. The first maps to 512 units, and the second maps to the final distributional output [categorical_dqn.h:21-22]().
3.  **Activation**: ReLU activations are applied between all layers except the final output [categorical_dqn.h:28-30]().

#### Data Flow and Structural Mapping
The following diagram illustrates how the `CategoricalDQN` class translates the C51 mathematical concept into code entities.

**Diagram: CategoricalDQN Structural Mapping**
```mermaid
graph TD
    subgraph "Input Processing"
        IN["Input Tensor"] --> L1["linear1 (Linear 128)"]
        L1 --> R1["torch::relu"]
        R1 --> L2["linear2 (Linear 128)"]
        L2 --> R2["torch::relu"]
    end

    subgraph "Noisy Exploration"
        R2 --> N1["noisy1 (NoisyLinear 512)"]
        N1 --> R3["torch::relu"]
        R3 --> N2["noisy2 (NoisyLinear num_actions * num_atoms)"]
    end

    subgraph "Distributional Output"
        N2 --> VIEW1["view({-1, num_atoms})"]
        VIEW1 --> SOFT["torch::softmax(dim=1)"]
        SOFT --> VIEW2["view({-1, num_actions, num_atoms})"]
    end

    Sources["Sources: categorical_dqn.h:12-34"]
```

**Sources:**
- [categorical_dqn.h:12-24]()
- [categorical_dqn.h:26-34]()

---

### Distributional Output and Softmax Normalization

The core of C51 is the representation of the value function as a discrete distribution. The network outputs a tensor of size `num_actions * num_atoms`. To ensure these values represent valid probabilities, the `forward()` method performs a specific reshaping and normalization sequence:

1.  **Reshaping for Normalization**: The raw output is reshaped to `{-1, num_atoms}` [categorical_dqn.h:32]().
2.  **Softmax**: A softmax is applied across the `num_atoms` dimension to ensure the sum of probabilities for each action equals 1 [categorical_dqn.h:32]().
3.  **Final Reshape**: The tensor is reshaped back to `{-1, num_actions, num_atoms}` to separate the action and atom dimensions [categorical_dqn.h:32]().

**Sources:**
- [categorical_dqn.h:32-33]()

---

### Action Selection (act method)

The `act()` method is responsible for projecting the predicted probability distributions back into scalar values to make a greedy decision. This is achieved by calculating the expectation of the distribution for each action.

#### The Support Linspace
The algorithm uses a "support" range defined by `Vmin` and `Vmax`. The `torch::linspace(Vmin, Vmax, num_atoms)` function creates a vector of discrete values representing the rewards associated with each atom [categorical_dqn.h:38]().

#### Decision Logic
1.  **Compute Distribution**: Calls `forward(state)` to get probabilities [categorical_dqn.h:37]().
2.  **Dot Product**: Multiplies the probability distribution by the support linspace [categorical_dqn.h:38]().
3.  **Summation**: Sums the results across the atom dimension to get the expected Q-value for every action [categorical_dqn.h:39]().
4.  **Argmax**: Selects the action index with the highest expected value [categorical_dqn.h:39]().

**Diagram: Action Selection Flow**
```mermaid
graph LR
    subgraph "CategoricalDQN::act()"
        DIST["dist (Tensor: actions x atoms)"]
        SUPP["torch::linspace(Vmin, Vmax, num_atoms)"]
        PROD["dist * support"]
        SUM["dist.sum(2) (Expected Q-values)"]
        MAX["max(1) (Argmax Action)"]

        DIST --> PROD
        SUPP --> PROD
        PROD --> SUM
        SUM --> MAX
    end

    Sources["Sources: categorical_dqn.h:36-41"]
```

**Sources:**
- [categorical_dqn.h:36-41]()
- [categorical_dqn.h:43-46]()

---

### Integration with NoisyLinear

`CategoricalDQN` utilizes `NoisyLinear` layers for its fully connected stages [categorical_dqn.h:21-22](). These layers maintain their own noise buffers (`W_epsilon`, `b_epsilon`) and learnable parameters for mean and variance (`W_mu`, `W_sigma`) [noisy.h:64]().

During the `forward()` pass of `CategoricalDQN`, the `NoisyLinear` layers check the module's training state:
- **Training Mode**: Weights are sampled using `W_mu + W_sigma * W_epsilon` [noisy.h:29-30]().
- **Inference Mode**: Weights use only the mean `W_mu`, providing deterministic behavior [noisy.h:33-34]().

**Sources:**
- [categorical_dqn.h:10]()
- [noisy.h:11-38]()

---

# Page: NoisyLinear: Factorized Gaussian Noise for Exploration

# NoisyLinear: Factorized Gaussian Noise for Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categorical_dqn.h](categorical_dqn.h)
- [noisy.h](noisy.h)

</details>



The `NoisyLinear` module implements Noisy Networks for exploration, replacing standard epsilon-greedy strategies with learnable noise in the network weights. By adding parametric noise to the linear layers, the agent learns to explore the environment in a state-dependent manner. This implementation specifically utilizes **Factorized Gaussian Noise** to reduce the computational overhead of generating independent noise for every weight.

### Data Structures and Parameters

The `NoisyLinear` struct distinguishes between learnable parameters, which are updated via backpropagation, and noise buffers, which are sampled periodically to inject stochasticity.

| Category | Member Variable | Type | Description |
| :--- | :--- | :--- | :--- |
| **Learnable Parameters** | `W_mu` | `torch::Tensor` | Mean weights for the linear transformation. |
| | `W_sigma` | `torch::Tensor` | Standard deviation (noise scale) for weights. |
| | `b_mu` | `torch::Tensor` | Mean bias for the linear transformation. |
| | `b_sigma` | `torch::Tensor` | Standard deviation (noise scale) for bias. |
| **Noise Buffers** | `W_epsilon` | `torch::Tensor` | The actual noise applied to weights (non-trainable). |
| | `b_epsilon` | `torch::Tensor` | The actual noise applied to bias (non-trainable). |

**Sources:**
- `noisy.h`: [11-23]()
- `noisy.h`: [64-64]()

---

### Implementation Logic

#### 1. Initialization (`reset_params`)
The parameters are initialized using a uniform distribution based on the input features to maintain variance across layers.
- `mu_range` is calculated as $1 / \sqrt{\text{in\_features}}$ [noisy.h:41]().
- `W_mu` and `b_mu` are initialized with `uniform_(-mu_range, mu_range)` [noisy.h:42-45]().
- `W_sigma` and `b_sigma` are filled with a scaled `std_init` value: $\frac{\text{std\_init}}{\sqrt{\text{features}}}$ [noisy.h:43-46]().

#### 2. Factorized Noise Generation (`reset_noise`)
To avoid generating $N \times M$ random variables for a weight matrix, `NoisyLinear` uses two smaller vectors of noise, $\epsilon_{in}$ and $\epsilon_{out}$.
- `scale_noise` is a helper function that applies the transformation $f(x) = sign(x)\sqrt{|x|}$ to standard normal noise [noisy.h:58-62]().
- `W_epsilon` is populated using the **outer product** (`ger`) of `epsilon_out` and `epsilon_in` [noisy.h:53]().
- `b_epsilon` is populated directly from `epsilon_out` [noisy.h:54]().

#### 3. Forward Pass
The behavior of the forward pass depends on whether the module is in training or evaluation mode:
- **Training Mode**: Weights and biases are perturbed by noise: $W = W_{\mu} + W_{\sigma} \odot W_{\epsilon}$ [noisy.h:29-30]().
- **Evaluation Mode**: The noise is ignored, and only the mean values ($W_{\mu}, b_{\mu}$) are used for deterministic inference [noisy.h:33-34]().
- The final output is calculated via `torch::addmm(bias, input, weight)` [noisy.h:37]().

**Sources:**
- `noisy.h`: [25-38]()
- `noisy.h`: [40-48]()
- `noisy.h`: [49-56]()

---

### Architectural Mapping

The following diagrams illustrate how the `NoisyLinear` struct maps mathematical exploration concepts to C++ code entities and how it integrates into larger architectures like `CategoricalDQN`.

#### Entity Relationship: Exploration Components
This diagram maps the components of the Noisy Linear equation to the specific `torch::Tensor` members in `noisy.h`.

```mermaid
graph TD
    subgraph "Mathematical Concept"
        Formula["Output = (W_mu + W_sigma * W_epsilon) * x + (b_mu + b_sigma * b_epsilon)"]
    end

    subgraph "NoisyLinear Struct (noisy.h)"
        W_mu["W_mu (Parameter)"]
        W_sigma["W_sigma (Parameter)"]
        W_eps["W_epsilon (Buffer)"]
        b_mu["b_mu (Parameter)"]
        b_sigma["b_sigma (Parameter)"]
        b_eps["b_epsilon (Buffer)"]
    end

    Formula --> W_mu
    Formula --> W_sigma
    Formula --> W_eps
    Formula --> b_mu
    Formula --> b_sigma
    Formula --> b_eps

    style W_eps stroke-dasharray: 5 5
    style b_eps stroke-dasharray: 5 5
```
**Sources:**
- `noisy.h`: [13-18]()
- `noisy.h`: [29-30]()

#### Integration: CategoricalDQN Pipeline
This diagram shows how `NoisyLinear` is utilized within the `CategoricalDQN` architecture for distributional reinforcement learning.

```mermaid
graph LR
    subgraph "CategoricalDQN (categorical_dqn.h)"
        IN["Input State"] --> L1["linear1 (torch::nn::Linear)"]
        L1 --> L2["linear2 (torch::nn::Linear)"]
        L2 --> N1["noisy1 (NoisyLinear)"]
        N1 --> N2["noisy2 (NoisyLinear)"]
        N2 --> SOFT["torch::softmax"]
        SOFT --> OUT["Action Distributions"]
    end

    subgraph "NoisyLinear Methods (noisy.h)"
        N1 -- "calls" --> FWD["forward()"]
        FWD -- "checks" --> IST["is_training()"]
        IST -- "true" --> NOISE["Apply W_epsilon"]
        IST -- "false" --> MU["Use W_mu only"]
    end
```
**Sources:**
- `categorical_dqn.h`: [21-22]()
- `categorical_dqn.h`: [30-31]()
- `noisy.h`: [25-35]()

---

### Summary of Key Functions

| Function | Signature | Role |
| :--- | :--- | :--- |
| `reset_params` | `void(float_t std_init)` | Initializes `W_mu` and `b_mu` with uniform distribution and `W_sigma`/`b_sigma` with constant values [noisy.h:40-48](). |
| `reset_noise` | `void(int64_t in, int64_t out)` | Generates new factorized noise tensors and updates `W_epsilon` and `b_epsilon` buffers [noisy.h:49-56](). |
| `scale_noise` | `torch::Tensor(int64_t size)` | Helper to generate transformed Gaussian noise for factorized calculations [noisy.h:58-62](). |
| `forward` | `torch::Tensor(torch::Tensor input)` | Performs linear transformation with or without noise based on `is_training()` status [noisy.h:25-38](). |

**Sources:**
- `noisy.h`: [11-65]()

---

# Page: Experience Replay Memory

# Experience Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExperienceReplay.cpp](ExperienceReplay.cpp)
- [ExperienceReplay.h](ExperienceReplay.h)
- [PrioritizedExperienceReplay.cpp](PrioritizedExperienceReplay.cpp)
- [PrioritizedExperienceReplay.h](PrioritizedExperienceReplay.h)

</details>



Experience Replay is a fundamental technique in Deep Reinforcement Learning that allows agents to store and reuse past transitions. By breaking the temporal correlation of sequential observations, the agent can learn more efficiently from a diverse set of experiences stored in a buffer.

This codebase provides two distinct implementations of replay memory to support different training strategies: a uniform circular buffer for standard DQN and a priority-based buffer for Prioritized Experience Replay (PER).

### Replay Buffer Architecture

The following diagram illustrates how the training loop interacts with the memory systems. The `Trainer` pushes transitions into the buffers and later samples them to compute Temporal Difference (TD) loss.

**Memory Interaction Diagram**
```mermaid
graph TD
    subgraph "Trainer Logic"
        [Trainer::train] --> |"push()"| B
        [Trainer::compute_td_loss] --> |"sample_queue()"| B
    end

    subgraph "Memory Implementations"
        B{Replay Buffer}
        B --> |"Uniform Sampling"| ER["ExperienceReplay (std::deque)"]
        B --> |"Priority Sampling"| PER["PrioritizedExperienceReplay (std::priority_queue)"]
    end

    subgraph "Data Structures"
        ER --- T1["std::tuple<torch::Tensor...>"]
        PER --- E1["struct element"]
        E1 --- T2["std::tuple<torch::Tensor...>"]
    end
```
Sources: [ExperienceReplay.h:19-26](), [PrioritizedExperienceReplay.h:18-50]()

---

### ExperienceReplay: Uniform Circular Buffer

The `ExperienceReplay` class implements a standard circular buffer using `std::deque` [ExperienceReplay.h:19](). It stores transitions as tuples containing the current state, next state, action, reward, and terminal flag as `torch::Tensor` objects [ExperienceReplay.h:23-24]().

When the buffer reaches its defined `capacity`, it enforces a First-In-First-Out (FIFO) policy by calling `pop_front()` before adding new transitions [ExperienceReplay.cpp:32-34](). Sampling is performed uniformly across the entire buffer using `std::sample` [ExperienceReplay.cpp:42-44]().

For details, see [ExperienceReplay: Uniform Circular Buffer](#5.1).

**Sources:** [ExperienceReplay.h:16-29](), [ExperienceReplay.cpp:19-51]()

---

### PrioritizedExperienceReplay: TD-Error Priority Queue

The `PrioritizedExperienceReplay` class implements a memory system where transitions are sampled based on their "importance," defined by their TD-error [PrioritizedExperienceReplay.h:18-21](). Unlike the uniform buffer, this implementation uses a `std::priority_queue` to maintain a max-heap of `element` structs [PrioritizedExperienceReplay.h:43]().

The `element` struct overrides the `<` operator to ensure that transitions with higher `td_error` values are positioned at the top of the heap [PrioritizedExperienceReplay.h:30-36](). Sampling in this implementation is destructive: `sample_queue()` retrieves and removes the top elements from the buffer [PrioritizedExperienceReplay.cpp:50-55]().

For details, see [PrioritizedExperienceReplay: TD-Error Priority Queue](#5.2).

**Sources:** [PrioritizedExperienceReplay.h:18-53](), [PrioritizedExperienceReplay.cpp:24-62]()

---

### Implementation Comparison

| Feature | ExperienceReplay | PrioritizedExperienceReplay |
| :--- | :--- | :--- |
| **Underlying Container** | `std::deque` [ExperienceReplay.h:19]() | `std::priority_queue` [PrioritizedExperienceReplay.h:43]() |
| **Storage Type** | `std::tuple<torch::Tensor...>` | `struct element` (Tuple + Metadata) |
| **Sampling Method** | Uniform (`std::sample`) [ExperienceReplay.cpp:42]() | Priority-based (`buffer.top()`) [PrioritizedExperienceReplay.cpp:51]() |
| **Persistence** | Non-destructive sampling | Destructive sampling (popped on sample) |
| **Eviction Policy** | FIFO (Oldest first) [ExperienceReplay.cpp:33]() | Lowest TD-Error first (via heap) |

**Entity Mapping: Transition Storage**
```mermaid
classDiagram
    class ExperienceReplay {
        +int64_t capacity
        +deque buffer
        +push(state, next_state, action, done, reward)
        +sample_queue(batch_size)
    }
    class PrioritizedExperienceReplay {
        +int64_t capacity
        +priority_queue buffer
        +push(state, next_state, action, done, reward, td_error, index)
        +sample_queue(batch_size)
    }
    class element {
        +float_t td_error
        +int64_t index
        +tuple transition
    }
    PrioritizedExperienceReplay *-- element : contains
```
Sources: [ExperienceReplay.h:16-29](), [PrioritizedExperienceReplay.h:18-53]()

---

# Page: ExperienceReplay: Uniform Circular Buffer

# ExperienceReplay: Uniform Circular Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExperienceReplay.cpp](ExperienceReplay.cpp)
- [ExperienceReplay.h](ExperienceReplay.h)
- [Trainer.cpp](Trainer.cpp)

</details>



The `ExperienceReplay` class provides a standard, uniform sampling replay memory used to break the temporal correlation between consecutive samples in Reinforcement Learning. It is implemented as a circular buffer using a `std::deque` to store transitions as tuples of PyTorch tensors.

### Class Definition and Data Structures

The class manages a fixed-size buffer of transitions. Each transition is stored as a `std::tuple` containing five `torch::Tensor` objects: the current state, the resulting state, the action taken, the reward received, and the terminal state flag.

| Member | Type | Description |
| :--- | :--- | :--- |
| `capacity` | `int64_t` | The maximum number of transitions the buffer can hold. |
| `buffer` | `std::deque<std::tuple<...>>` | The underlying container for storing experience tuples. |

**Sources:** [ExperienceReplay.h:16-29](), [ExperienceReplay.cpp:19-22]()

### Logical Architecture

The following diagram illustrates the relationship between the `ExperienceReplay` class and the broader training orchestration in `Trainer.cpp`.

**Experience Replay System Context**
```mermaid
graph TD
    subgraph "Trainer Context"
        T["Trainer::train()"] -- "push()" --> ER["ExperienceReplay"]
        T -- "sample_queue(batch_size)" --> ER
        CTL["Trainer::compute_td_loss()"] -- "Requests Batch" --> ER
    end

    subgraph "ExperienceReplay Internal"
        ER_B["std::deque buffer"]
        ER_P["push(s, s', a, d, r)"]
        ER_S["sample_queue()"]
        
        ER_P -- "pop_front() if full" --> ER_B
        ER_P -- "push_back()" --> ER_B
        ER_B -- "std::sample" --> ER_S
    end

    ER_S -- "std::vector of tuples" --> CTL
```
**Sources:** [ExperienceReplay.h:16-29](), [Trainer.cpp:19-21](), [Trainer.cpp:151-151]()

### Key Methods

#### `push()`
The `push` method inserts a new experience tuple into the buffer. It enforces the `capacity` constraint by removing the oldest elements (FIFO) when the buffer is full.

*   **Logic:** If `buffer.size()` exceeds `capacity`, it calls `pop_front()` until space is available, then performs a `push_back()`.
*   **Tuple Structure:** `(state, new_state, action, reward, done)`.

**Sources:** [ExperienceReplay.cpp:24-37]()

#### `sample_queue()`
Retrieves a random batch of transitions for training. It utilizes `std::sample` from the C++ standard library to perform uniform sampling without replacement.

*   **Implementation:** It uses `std::mt19937` seeded with `std::random_device` as the random number engine.
*   **Return Type:** A `std::vector` containing the sampled tuples.

**Sources:** [ExperienceReplay.cpp:39-46]()

#### `size_buffer()`
A simple utility method that returns the current number of elements stored in the `std::deque`.

**Sources:** [ExperienceReplay.cpp:48-51]()

### Data Flow and Transition Lifecycle

The lifecycle of an experience starts in the `Trainer::train` loop and ends when it is sampled for loss computation or evicted due to capacity limits.

**Transition Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant ALE as Arcade Learning Environment
    participant T as Trainer::train
    participant ER as ExperienceReplay::buffer
    participant CTL as Trainer::compute_td_loss

    ALE->>T: getScreenRGB (state)
    T->>ALE: act(action)
    ALE->>T: reward, new_state, done
    T->>ER: push(state, new_state, action, done, reward)
    Note over ER: If size > capacity, pop_front()
    T->>CTL: compute_td_loss(batch_size)
    CTL->>ER: sample_queue(batch_size)
    ER-->>CTL: std::vector<std::tuple<...>>
    Note over CTL: torch::cat() into batch tensors
```
**Sources:** [Trainer.cpp:114-172](), [Trainer.cpp:19-48](), [ExperienceReplay.cpp:24-46]()

### Integration in Training Loop

In `Trainer.cpp`, the `ExperienceReplay` instance is initialized via the constructor with a specific `capacity` (typically 100,000 as defined in `main.cpp`). 

1.  **Storage:** During each epoch, after the agent interacts with the ALE environment, the resulting tensors are pushed to the buffer: `buffer.push(state_tensor, new_state_tensor, action_tensor_new, done_tensor, reward_tensor)`. [Trainer.cpp:151-151]()
2.  **Threshold:** Training (loss computation) only begins once the buffer contains a minimum number of samples (10,000). [Trainer.cpp:162-162]()
3.  **Sampling:** Inside `compute_td_loss`, the buffer provides a random batch which is then decomposed and concatenated into large tensors for GPU/CPU processing. [Trainer.cpp:19-48]()

**Sources:** [Trainer.cpp:12-17](), [Trainer.cpp:151-165](), [ExperienceReplay.h:19-26]()

---

# Page: PrioritizedExperienceReplay: TD-Error Priority Queue

# PrioritizedExperienceReplay: TD-Error Priority Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [PrioritizedExperienceReplay.cpp](PrioritizedExperienceReplay.cpp)
- [PrioritizedExperienceReplay.h](PrioritizedExperienceReplay.h)

</details>



The `PrioritizedExperienceReplay` class provides an alternative to uniform experience sampling by prioritizing transitions with higher Temporal Difference (TD) errors. Unlike standard circular buffers, this implementation uses a max-heap structure to ensure that transitions the agent can learn the most from (those with the highest error) are prioritized for training.

## Data Structure: The `element` Struct

The fundamental unit of the buffer is the `element` struct, which encapsulates a single transition along with its priority metadata.

### Properties and Ordering
The `element` struct stores the TD-error, a unique index, and the transition tuple containing `torch::Tensor` objects for state, next state, action, reward, and done flags [PrioritizedExperienceReplay.h:18-21]().

To facilitate the use of a max-priority queue, the struct implements `operator<`. This operator defines the priority logic:
1. Primary Sort: `td_error`. Elements with higher errors are considered "greater" [PrioritizedExperienceReplay.h:31-32]().
2. Secondary Sort: `index`. If errors are equal, the index is used as a tie-breaker [PrioritizedExperienceReplay.h:34-35]().

### Transition Schema
The transition is stored as a `std::tuple` of five tensors:
`std::tuple<torch::Tensor, torch::Tensor, torch::Tensor, torch::Tensor, torch::Tensor>` [PrioritizedExperienceReplay.h:21]().

**Sources:** [PrioritizedExperienceReplay.h:18-37]()

## Buffer Implementation

The `PrioritizedExperienceReplay` class manages the lifecycle of these elements using a `std::priority_queue` [PrioritizedExperienceReplay.h:43]().

### Buffer Logic Flow
The following diagram illustrates how transitions are processed through the priority queue.

**Prioritized Buffer Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["New Transition (Tensors)"]
        B["TD-Error (float)"]
    end

    subgraph "PrioritizedExperienceReplay::push()"
        C["Create element struct"]
        D{"buffer.size() < capacity?"}
        E["buffer.push(element)"]
        F["buffer.pop() (Lowest Priority)"]
    end

    subgraph "Internal Storage"
        G["std::priority_queue&lt;element&gt; buffer"]
    end

    A --> C
    B --> C
    C --> D
    D -- "Yes" --> E
    D -- "No" --> F
    F --> E
    E --> G
```
**Sources:** [PrioritizedExperienceReplay.cpp:28-44](), [PrioritizedExperienceReplay.h:43-48]()

### Key Methods

| Method | Description | Implementation Details |
| :--- | :--- | :--- |
| `push()` | Adds a new transition to the buffer. | If `capacity` is reached, it pops the current top element before pushing the new one to maintain size [PrioritizedExperienceReplay.cpp:35-43](). |
| `sample_queue()` | Retrieves a batch of transitions. | This is a **destructive** operation. It pops the top `batch_size` elements from the priority queue [PrioritizedExperienceReplay.cpp:50-55](). |
| `size_buffer()` | Returns current size. | Returns `buffer.size()` [PrioritizedExperienceReplay.cpp:59-62](). |

**Sources:** [PrioritizedExperienceReplay.cpp:28-62]()

## Architectural Mapping

This section bridges the high-level prioritized replay concepts to the specific C++ entities implemented in the codebase.

**Entity Mapping: Replay Logic to Code**
```mermaid
classDiagram
    class PrioritizedExperienceReplay {
        +int64_t capacity
        +std::priority_queue&lt;element&gt; buffer
        +push(state, next_state, action, done, reward, td_error, index)
        +sample_queue(batch_size)
    }
    class element {
        +float_t td_error
        +int64_t index
        +tuple transition
        +operator<()
    }
    PrioritizedExperienceReplay "1" *-- "many" element : contains
    element --> "std::tuple" : transition
```
**Sources:** [PrioritizedExperienceReplay.h:18-53]()

## Sampling Behavior
A critical architectural detail of this implementation is that `sample_queue()` removes elements from the buffer [PrioritizedExperienceReplay.cpp:52](). In standard PER implementations, transitions are typically sampled and then updated/re-inserted. In this codebase:
1. Elements are retrieved via `buffer.top()` [PrioritizedExperienceReplay.cpp:51]().
2. They are immediately removed via `buffer.pop()` [PrioritizedExperienceReplay.cpp:52]().
3. The transitions are returned as a `std::vector` of tuples [PrioritizedExperienceReplay.cpp:56]().

This design ensures that the most "surprising" transitions (high TD-error) are trained on immediately and removed, preventing the agent from getting stuck repeatedly sampling the same high-error transition without updating its priority in-place.

**Sources:** [PrioritizedExperienceReplay.cpp:46-57]()

---

# Page: Development Environment and Tooling

# Development Environment and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.idea/vcs.xml](.idea/vcs.xml)
- [.idea/workspace.xml](.idea/workspace.xml)

</details>



This section provides an overview of the development ecosystem used for the `Pytorch-RL-CPP` project. The repository is structured to support C++ development within the JetBrains CLion IDE, utilizing CMake for build orchestration and specific Git attributes to maintain repository hygiene.

## IDE and Project Configuration

The project is configured primarily for **CLion** (or other IntelliJ-based IDEs with C++ support). The `.idea/` directory contains the necessary metadata to synchronize the IDE with the underlying CMake build system, manage run configurations, and track project modules.

The IDE configuration ensures that the `Reinforcement_CPP` target is correctly identified and mapped to the project's source files. It also manages the `CMakeSettings` to define build profiles, such as the default `Debug` configuration.

### Tooling Integration Workflow

The following diagram illustrates how the IDE metadata bridges the gap between the physical source files and the logical build targets.

**IDE to Build System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        IDE["CLion / IntelliJ IDE"]
        BuildSystem["CMake Build System"]
    end

    subgraph "Code Entity Space"
        Workspace[".idea/workspace.xml"]
        VCS[".idea/vcs.xml"]
        IML["Reinforcement_CPP.iml"]
        CMakeLists["CMakeLists.txt"]
        Target["targetName: Reinforcement_CPP"]
    end

    IDE --> Workspace
    IDE --> VCS
    IDE --> IML
    Workspace --> Target
    Target -.-> CMakeLists
    BuildSystem --> CMakeLists
```

For details on specific XML configurations and IDE-side environment variables, see [CLion / IntelliJ Project Configuration](#6.1).

**Sources:**
- [.idea/workspace.xml:3-12]()
- [.idea/vcs.xml:1-6]()

---

## Repository Hygiene and Version Control

The repository utilizes standard Git integration, with the root directory explicitly mapped as a Git VCS root. To maintain clean repository statistics and efficient diffing, specific attributes are applied to generated artifacts.

### Generated Artifact Management

A `.gitattributes` file is used to mark build directories as "vendored." This prevents generated binaries, object files, and temporary CMake files from cluttering GitHub's language statistics or appearing in large, unreadable diffs.

| Path | Attribute | Purpose |
| :--- | :--- | :--- |
| `cmake-build-debug/*` | `linguist-vendored` | Excludes CLion's default debug build output from language stats. |
| `build/*` | `linguist-vendored` | Excludes manual CMake build artifacts. |

### Repository Structure Bridge

The following diagram maps the repository configuration files to the version control entities they govern.

**VCS and Attribute Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        VCS_Root["Git Repository Root"]
        Linguist["GitHub Language Statistics"]
    end

    subgraph "Code Entity Space"
        VCS_XML[".idea/vcs.xml"]
        GitAttr[".gitattributes"]
        BuildDir["cmake-build-debug/"]
    end

    VCS_Root -- "Mapped in" --> VCS_XML
    Linguist -- "Reads" --> GitAttr
    GitAttr -- "Ignores contents of" --> BuildDir
```

For details on how these attributes affect the repository's appearance on GitHub and within the IDE, see [Repository Configuration (.gitattributes)](#6.2).

**Sources:**
- [.gitattributes:1-2]()
- [.idea/vcs.xml:3-5]()
- [.idea/workspace.xml:19-19]()

---

# Page: CLion / IntelliJ Project Configuration

# CLion / IntelliJ Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/vcs.xml](.idea/vcs.xml)
- [.idea/workspace.xml](.idea/workspace.xml)

</details>



This page details the IDE-specific configuration files located in the `.idea/` directory for the `Pytorch-RL-CPP` project. These files enable seamless integration between JetBrains IDEs (primarily CLion) and the underlying CMake build system, ensuring that run configurations, compiler settings, and version control are correctly mapped.

## IDE and Build System Integration

The project relies on CLion's ability to parse `CMakeLists.txt` to provide intelligent coding assistance and build management. The `.idea` directory stores the metadata that bridges the gap between the raw source code and the IDE's interactive features.

### Workspace and Run Configurations
The `workspace.xml` file is the central hub for the IDE's state. It manages the primary executable targets and the association with CMake profiles.

*   **CMake Manager**: Tracks the project name `Reinforcement_CPP` and the primary target `Reinforcement_CPP` [.idea/workspace.xml:3-7]().
*   **Build Profiles**: Defines a `Debug` configuration by default, which corresponds to the `cmake-build-debug/` directory [.idea/workspace.xml:8-12]().
*   **Editor State**: Maintains the `FileEditorManager` which tracks open files such as `main.cpp`, `dqn.h`, and `categorical_dqn.h` to preserve the developer's context across sessions [.idea/workspace.xml:30-143]().

### Project Structure and Modules
The IDE treats the C++ project as a module. This is defined through two primary files:
*   **modules.xml**: (Implicitly referenced) Links the project root to the module definition.
*   **Reinforcement_CPP.iml**: The module file that describes the project structure for the IntelliJ platform.

### Version Control Mapping
The project uses Git for version control. The IDE is explicitly told to treat the project root as a Git repository via the `vcs.xml` configuration.

*   **VCS Root**: The directory `$PROJECT_DIR$` is mapped to `Git` [.idea/vcs.xml:1-6](). This enables the IDE's internal diff viewers, history logs, and the `ChangeListManager` seen in the workspace settings [.idea/workspace.xml:13-25]().

### Conceptual Configuration Flow

The following diagram illustrates how the IDE configuration files interact with the physical project structure and the build tools.

**IDE Configuration Architecture**
```mermaid
graph TD
    subgraph "JetBrains IDE (.idea/)"
        W["workspace.xml"]
        V["vcs.xml"]
        M["misc.xml / modules.xml"]
        IML["Reinforcement_CPP.iml"]
    end

    subgraph "Build System"
        C["CMakeLists.txt"]
        CBD["cmake-build-debug/"]
    end

    subgraph "Source Code"
        MAIN["main.cpp"]
        DQN["dqn.h"]
    end

    W -- "tracks targets" --> C
    W -- "manages" --> CBD
    V -- "maps root to Git" --> MAIN
    IML -- "defines module" --> MAIN
    C -- "generates artifacts" --> CBD
```
Sources: [.idea/workspace.xml:1-12](), [.idea/vcs.xml:1-6](), [.idea/workspace.xml:30-52]()

## Component Breakdown

### CMake Integration (`workspace.xml`)
The `CMakeRunConfigurationManager` component is responsible for ensuring the IDE recognizes the targets defined in the top-level `CMakeLists.txt`.

| Component | Function | Code Reference |
| :--- | :--- | :--- |
| `projectName` | Identifies the project as `Reinforcement_CPP` | [.idea/workspace.xml:5]() |
| `targetName` | Specifies the executable to be built | [.idea/workspace.xml:5]() |
| `CONFIG_NAME` | Sets the default build type (e.g., `Debug`) | [.idea/workspace.xml:10]() |
| `ignored path` | Prevents the IDE from indexing build artifacts | [.idea/workspace.xml:19]() |

### VCS Root Mapping (`vcs.xml`)
The `VcsDirectoryMappings` component ensures that the IDE's version control GUI is active. Without this mapping, Git features like "Annotate with Blame" or the "Commit" tool window would not function correctly within the IDE.

**VCS to Code Entity Mapping**
```mermaid
graph LR
    subgraph "IDE Logic"
        VCS_COMP["VcsDirectoryMappings"]
        CH_LIST["ChangeListManager"]
    end

    subgraph "Git Entity"
        ROOT["$PROJECT_DIR$"]
        ATTRS[".gitattributes"]
    end

    VCS_COMP -- "maps to" --> ROOT
    CH_LIST -- "tracks changes in" --> ATTRS
    CH_LIST -- "tracks changes in" --> ROOT
```
Sources: [.idea/vcs.xml:3-5](), [.idea/workspace.xml:13-25](), [.idea/workspace.xml:33-40]()

### Editor and Tooling State
The `workspace.xml` also contains metadata for C++ specific tooling:
*   **Clangd Settings**: The IDE is configured to handle formatting via its internal engine or `clangd` [.idea/workspace.xml:26-28]().
*   **File Templates**: Manages templates for new files, including support for Python scripts if needed for auxiliary tasks [.idea/workspace.xml:145-151]().

Sources: [.idea/workspace.xml:26-28](), [.idea/workspace.xml:145-151]()

---

# Page: Repository Configuration (.gitattributes)

# Repository Configuration (.gitattributes)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)

</details>



The `.gitattributes` file in the `Pytorch-RL-CPP` repository is a configuration file used to define attributes for specific paths. In this project, it is primarily utilized to manage how GitHub's open-source "Linguist" library treats generated build artifacts and temporary IDE directories.

## Purpose and Scope

The primary goal of the `.gitattributes` configuration is to maintain repository hygiene by ensuring that auto-generated binaries, object files, and build metadata do not interfere with repository statistics or code review processes. 

By applying the `linguist-vendored` attribute, the project achieves the following:
1.  **Language Statistics Accuracy**: Prevents generated C++ or build-system files within build directories from skewing the repository's language distribution (e.g., misrepresenting the ratio of C++ to other languages).
2.  **Diff Suppression**: By default, GitHub will hide diffs for files marked as vendored in Pull Requests, reducing noise during code reviews.
3.  **Search Indexing**: Vendored files are typically excluded from the default search index, ensuring that searches for symbols like `Trainer` or `DQN` return source code results rather than matches in generated build logs or binary artifacts.

## Implementation Details

The implementation consists of two specific pattern matches targeting the standard output directories for CMake and the CLion IDE.

| Pattern | Attribute | Impact |
| :--- | :--- | :--- |
| `cmake-build-debug/*` | `linguist-vendored` | Excludes all artifacts generated by the CLion/IntelliJ CMake integration [/.gitattributes:1-1](). |
| `build/*` | `linguist-vendored` | Excludes all artifacts generated by manual CMake builds (e.g., `mkdir build && cd build && cmake ..`) [/.gitattributes:2-2](). |

### Data Flow: GitHub Linguist Integration

The following diagram illustrates how the `.gitattributes` file interacts with the GitHub ecosystem to filter the "Code Entity Space" (source files) from the "Build Artifact Space" (generated files).

**Diagram: Repository Metadata Filtering Flow**
```mermaid
graph TD
    subgraph "Source_Code_Space"
        A["main.cpp"]
        B["Trainer.cpp"]
        C["dqn.h"]
    end

    subgraph "Build_Artifact_Space"
        D["cmake-build-debug/Reinforcement_CPP.exe"]
        E["build/CMakeFiles/"]
        F["build/Makefile"]
    end

    subgraph "GitHub_Linguist_Engine"
        G{".gitattributes Check"}
        H["Include in Statistics"]
        I["Mark as Vendored / Hide"]
    end

    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G

    G -- "No Match" --> H
    G -- "Match: cmake-build-debug/*" --> I
    G -- "Match: build/*" --> I
```
**Sources:** [/.gitattributes:1-2]()

## Code Entity Mapping

While `.gitattributes` is a configuration file, it directly references the output paths defined by the project's build system and IDE configuration.

| Code/System Entity | Path Referenced | Relation |
| :--- | :--- | :--- |
| **CMake Build Directory** | `build/` | Target of the `linguist-vendored` attribute to ignore standard CLI build outputs [/.gitattributes:2-2](). |
| **CLion Debug Directory** | `cmake-build-debug/` | Target of the `linguist-vendored` attribute to ignore IDE-specific build outputs [/.gitattributes:1-1](). |
| **Project Executable** | `Reinforcement_CPP` | The binary produced within these directories that is filtered from the repository view. |

**Diagram: Association between Build Targets and Attributes**
```mermaid
classDiagram
    class RepositoryRoot {
        +File .gitattributes
        +Directory build
        +Directory cmake_build_debug
    }
    class GitAttributes {
        +linguist-vendored: cmake-build-debug/*
        +linguist-vendored: build/*
    }
    class BuildSystem {
        +Target: Reinforcement_CPP
        +Generator: Makefile
    }

    RepositoryRoot --> GitAttributes : defines
    RepositoryRoot --> BuildSystem : produces_artifacts_in
    GitAttributes ..> BuildSystem : masks_artifacts
```
**Sources:** [/.gitattributes:1-2]()

## Technical Considerations

*   **Interaction with .gitignore**: While `.gitignore` prevents these files from being tracked in the Git index, `.gitattributes` serves as a secondary layer for repository metadata. If a user accidentally forces a commit of a file within the `build/` directory, the `linguist-vendored` flag ensures it still does not pollute the repository's language statistics.
*   **Path Specificity**: The use of the wildcard `*` ensures that all subdirectories, including `CMakeFiles/` and internal build logs, are covered by the policy.

**Sources:**
- [/.gitattributes:1-2]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/workspace.xml](.idea/workspace.xml)
- [ExperienceReplay.cpp](ExperienceReplay.cpp)
- [ExperienceReplay.h](ExperienceReplay.h)
- [PrioritizedExperienceReplay.cpp](PrioritizedExperienceReplay.cpp)
- [PrioritizedExperienceReplay.h](PrioritizedExperienceReplay.h)
- [README.md](README.md)
- [Trainer.cpp](Trainer.cpp)
- [Trainer.h](Trainer.h)
- [categorical_dqn.h](categorical_dqn.h)
- [dqn.h](dqn.h)
- [main.cpp](main.cpp)
- [noisy.h](noisy.h)

</details>



This page provides definitions for codebase-specific terms, Reinforcement Learning (RL) jargon, and domain concepts utilized throughout the **Pytorch-RL-CPP** framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Reinforcement Learning Concepts

### Experience Replay
A mechanism to store and reuse past transitions to break the correlation between consecutive samples in a temporal sequence.
*   **Implementation**: Handled by `ExperienceReplay` using a `std::deque` as a circular buffer [ExperienceReplay.h:16-19]().
*   **Data Flow**: Transitions consisting of `(state, new_state, action, reward, done)` are pushed into the buffer during the training loop [Trainer.cpp:151-151]().
*   **Sampling**: Random batches are retrieved using `std::sample` to train the neural networks [ExperienceReplay.cpp:39-45]().

### Prioritized Experience Replay (PER)
An evolution of experience replay that prioritizes transitions with higher Temporal Difference (TD) error, suggesting the agent has more to learn from them.
*   **Implementation**: Uses a `std::priority_queue` containing `element` structs [PrioritizedExperienceReplay.h:39-43]().
*   **Ordering**: The `element` struct implements `operator<` to ensure the max-heap is ordered by `td_error` [PrioritizedExperienceReplay.h:30-37]().
*   **Sampling**: Unlike the uniform buffer, sampling from this implementation is destructive; it pops the top elements from the priority queue [PrioritizedExperienceReplay.cpp:46-57]().

### Double DQN (DDQN)
An algorithm that reduces overestimation of Q-values by decoupling the action selection from the action evaluation.
*   **Code Entity**: Managed within `Trainer::compute_td_loss` [Trainer.cpp:19-69]().
*   **Logic**: The "online" `network` selects the best action for the next state, while the `target_network` evaluates that action to provide the target Q-value [Trainer.cpp:58-59]().

### Distributional RL (C51)
An RL approach that learns the distribution of returns rather than just the expected mean value.
*   **Implementation**: Defined in the `CategoricalDQN` struct [categorical_dqn.h:12-51]().
*   **Atoms**: The range of possible returns is discretized into a fixed set of "atoms" (`num_atoms`) [categorical_dqn.h:15-15]().
*   **Projection**: The `act()` function calculates the expected value by performing a dot product between the probability distribution and a `linspace` support [categorical_dqn.h:36-41]().

---

## Codebase Entities and Data Structures

### Network Architectures to Code Mapping
The following diagram bridges the mathematical concepts of RL layers to the specific C++ structs and LibTorch modules implemented in the codebase.

**RL Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Convolutional Q-Network"]
        B["Distributional Q-Network"]
        C["Noisy Exploration Layer"]
    end

    subgraph "Code Entity Space"
        A --> D["struct DQN (dqn.h)"]
        B --> E["struct CategoricalDQN (categorical_dqn.h)"]
        C --> F["struct NoisyLinear (noisy.h)"]
        
        D --> D1["conv1, conv2, conv3 (torch::nn::Conv2d)"]
        D --> D2["linear1, output (torch::nn::Linear)"]
        
        E --> E1["linear1, linear2"]
        E --> E2["noisy1, noisy2 (NoisyLinear)"]
        
        F --> F1["W_mu, W_sigma (Parameters)"]
        F --> F2["W_epsilon (Buffer)"]
    end
```
Sources: [dqn.h:10-45](), [categorical_dqn.h:12-51](), [noisy.h:11-65]()

### Training Lifecycle Entities
The `Trainer` class orchestrates the interaction between the environment (ALE) and the learning components.

**Trainer Data Flow and Interaction**
```mermaid
graph LR
    subgraph "Environment Interaction"
        ALE["ALEInterface (ale)"]
        OBS["get_tensor_observation()"]
    end

    subgraph "Optimization Loop"
        TR["Trainer::train()"]
        LOSS["compute_td_loss()"]
        BUFF["ExperienceReplay (buffer)"]
    end

    subgraph "Model Management"
        NET["network (DQN)"]
        TNET["target_network (DQN)"]
        SYNC["loadstatedict()"]
    end

    ALE -- "Raw RGB" --> OBS
    OBS -- "torch::Tensor" --> TR
    TR -- "Push Transition" --> BUFF
    BUFF -- "Sample Batch" --> LOSS
    LOSS -- "Update" --> NET
    NET -- "Sync every N frames" --> SYNC
    SYNC -- "Copy Weights" --> TNET
```
Sources: [Trainer.h:14-40](), [Trainer.cpp:114-179](), [Trainer.cpp:19-69](), [Trainer.cpp:94-112]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ALE** | Arcade Learning Environment. The C++ interface used to interact with Atari 2600 ROMs. | [Trainer.h:19](), [main.cpp:4]() |
| **Epsilon Greedy** | An exploration strategy where the agent chooses a random action with probability $\epsilon$ and the best-known action otherwise. | [Trainer.cpp:78-80](), [Trainer.cpp:125-137]() |
| **Target Network** | A copy of the Q-network used to provide stable targets during the TD-loss calculation. | [Trainer.h:17](), [Trainer.cpp:169-170]() |
| **TD Error** | Temporal Difference Error. The difference between the estimated Q-value and the target Q-value. | [PrioritizedExperienceReplay.h:19](), [Trainer.cpp:61-61]() |
| **NoisyLinear** | A linear layer that adds learnable Gaussian noise to the weights for parameter-space exploration. | [noisy.h:11-12]() |
| **loadstatedict** | A custom function to copy parameters and buffers from one `torch::nn::Module` to another, mimicking Python's `load_state_dict`. | [Trainer.cpp:94-112]() |
| **Vmin / Vmax** | The boundaries of the support for the value distribution in Distributional RL. | [categorical_dqn.h:45-46]() |

---

## Domain Concepts

### Factorized Gaussian Noise
Used in `NoisyLinear` to reduce the number of random variables needed. Instead of generating noise for every weight ($I \times O$), it generates noise for inputs ($I$) and outputs ($O$) and uses their outer product.
*   **Logic**: The noise is scaled using the `scale_noise` function: $f(x) = sgn(x)\sqrt{|x|}$ [noisy.h:58-62]().
*   **Reset**: Noise is regenerated at specific intervals using `reset_noise()` [noisy.h:49-56]().

### State Observation
In this codebase, Atari frames are converted from raw RGB vectors into 4D Tensors for PyTorch.
*   **Dimensions**: `{1, 3, 210, 160}` representing `[Batch, Channels, Height, Width]` [Trainer.cpp:90-91]().
*   **Type Conversion**: Raw `unsigned char` data from ALE is cast to `int64_t` before tensor creation [Trainer.cpp:82-92]().

Sources: [noisy.h:11-65](), [Trainer.cpp:82-92](), [categorical_dqn.h:12-51](), [ExperienceReplay.h:16-29](), [PrioritizedExperienceReplay.h:18-37]()