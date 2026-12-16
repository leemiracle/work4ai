# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_server/envs.py](gym_server/envs.py)
- [imgs/lunar_lander.gif](imgs/lunar_lander.gif)
- [include/cpprl/cpprl.h](include/cpprl/cpprl.h)
- [include/cpprl/generators/recurrent_generator.h](include/cpprl/generators/recurrent_generator.h)
- [src/generators/CMakeLists.txt](src/generators/CMakeLists.txt)

</details>



CppRl is a reinforcement learning framework implemented in C++ using the PyTorch C++ frontend (LibTorch) [README.md:7-7](). It is a port of Ikostrikov's `pytorch-a2c-ppo-acktr-gail` [README.md:9-9](), aiming to provide an extensible, optimized, and production-ready solution for C++ projects where Python might not be suitable [README.md:13-14]().

This page provides a high-level overview of CppRl's architecture, its core components, and how they interact. For detailed information on specific topics, please refer to the linked child pages.

## Core Features

CppRl offers several key features for reinforcement learning development:
*   **Algorithms**: Implementations of Asynchronous Advantage Actor-Critic (A2C) and Proximal Policy Optimization (PPO) [README.md:20-21](). For details, see [Algorithms](#4).
*   **Recurrent Policies**: Support for policies based on Gated Recurrent Units (GRU) [README.md:22-22]().
*   **Control Types**: Handles both continuous and discrete action spaces [README.md:23-24]().
*   **Cross-platform**: Tested on Windows 10, Ubuntu 16.04, and Ubuntu 18.04 [README.md:25-25]().
*   **OpenAI Gym Integration**: Includes a simple OpenAI Gym server that communicates via ZeroMQ for testing and environment interaction [README.md:11-11](). For details, see [Gym Integration](#6).

## High-Level Architecture

The CppRl framework can be broadly divided into several interconnected modules:

```mermaid
graph TD
    subgraph "CppRl Framework"
        A[Algorithms] --> B(Policy)
        B --> C(Network Bases)
        B --> D(Output Layers)
        A --> E(Rollout Data Pipeline)
        E --> F(RolloutStorage)
        E --> G(Mini-batch Generators)
        E --> H(Observation and Reward Normalization)
        B --> I(Probability Distributions)
        J[Gym Integration] --> K(Python Gym Server)
        J --> L(C++ Communicator)
        A --> J
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [README.md:19-24](), [include/cpprl/cpprl.h:1-16]()

## Repository Layout

The CppRl codebase is organized into several directories, each containing specific components of the framework. The `include/cpprl/cpprl.h` header file provides a convenient way to include all major components [include/cpprl/cpprl.h:1-16]().

```mermaid
graph TD
    A[pytorch-cpp-rl/] --> B[algorithms/]
    A --> C[distributions/]
    A --> D[generators/]
    A --> E[model/]
    A --> F[gym_server/]
    A --> G[include/cpprl/]
    A --> H[src/]
    A --> I[example/]
    A --> J[third_party/]

    B --> B1(A2C, PPO)
    C --> C1(Categorical, Normal, Bernoulli)
    D --> D1(FeedForwardGenerator, RecurrentGenerator)
    E --> E1(Policy, NNBase, MlpBase, CnnBase, OutputLayers)
    F --> F1(Python Gym Server scripts)
    G --> G1(Public Headers)
    H --> H1(Source Files)
    I --> I1(gym_client example)
    J --> J1(External Dependencies)

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style B1 fill:#fff,stroke:#333,stroke-width:2px
    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style F1 fill:#fff,stroke:#333,stroke-width:2px
    style G1 fill:#fff,stroke:#333,stroke-width:2px
    style H1 fill:#fff,stroke:#333,stroke-width:2px
    style I1 fill:#fff,stroke:#333,stroke-width:2px
    style J1 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [include/cpprl/cpprl.h:1-16](), [src/generators/CMakeLists.txt:1-5](), [include/cpprl/generators/recurrent_generator.h:9-10]()

## Getting Started

To begin using CppRl, you'll need to build the project using CMake. This involves installing LibTorch separately and updating submodules. An example client, `gym_client`, is provided to demonstrate how to train an agent with the included OpenAI Gym server.

For detailed instructions on building the project, managing dependencies, and running the example, see [Getting Started](#1.1).

Sources: [README.md:46-66](), [README.md:30-38]()

## Training Loop Walkthrough

The `gym_client` example [README.md:30-30]() provides an end-to-end demonstration of the training process. This involves setting up the environment, collecting rollouts, calculating returns, updating the policy, and logging results. The interaction between the C++ client and the Python Gym server is a crucial part of this loop.

For a step-by-step explanation of the training loop in the `gym_client` example, see [Training Loop Walkthrough](#1.2).

Sources: [README.md:30-38](), [gym_server/envs.py:141-156]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [example/CMakeLists.txt](example/CMakeLists.txt)
- [example/communicator.cpp](example/communicator.cpp)

</details>



This page details how to build the `pytorch-cpp-rl` project using CMake, manage its dependencies, and run the provided example. It covers the necessary steps to set up your development environment and compile the codebase.

## Building with CMake

The project uses CMake as its build system. The primary configuration file is `CMakeLists.txt` [CMakeLists.txt:1-89] at the root of the repository.

### LibTorch Dependency

`pytorch-cpp-rl` relies on LibTorch, the C++ API for PyTorch. CMake will attempt to locate LibTorch using `find_package(Torch REQUIRED)` [CMakeLists.txt:42-42]. It is crucial that LibTorch is installed and discoverable by CMake on your system. Typically, this involves setting the `CMAKE_PREFIX_PATH` environment variable to the LibTorch installation directory.

If `TORCH_CXX_FLAGS` are defined by the `find_package` call, they will be applied to the `CMAKE_CXX_FLAGS` [CMakeLists.txt:44-46].

### Submodules

The project utilizes Git submodules for several third-party libraries, primarily for the `gym_client` example. These submodules are defined in the `.gitmodules` file [example/lib/spdlog:1-10].

To ensure all necessary dependencies are available, clone the repository with the `--recurse-submodules` flag:
```bash
git clone --recurse-submodules https://github.com/Omegastick/pytorch-cpp-rl.git
```
If you have already cloned the repository without this flag, you can initialize and update the submodules using:
```bash
git submodule update --init --recursive
```

The submodules include:
*   `spdlog` [example/lib/spdlog:1-3]: A fast C++ logging library.
*   `msgpack-c` [example/lib/msgpack-c:4-6]: A C++ implementation of MessagePack, a binary serialization format.
*   `libzmq` [example/lib/libzmq:7-9]: The core ZeroMQ library for high-performance asynchronous messaging.

These submodules are integrated into the `gym_client` build process via `add_subdirectory` calls in `example/CMakeLists.txt` [example/CMakeLists.txt:10-13] and their include directories are added to the `gym_client` target [example/CMakeLists.txt:15-24].

### Build Options

The main `CMakeLists.txt` provides several options to control the build process:

*   **`CPPRL_BUILD_TESTS`**: A boolean option to control whether the unit tests are built. It defaults to `ON` [CMakeLists.txt:52-52]. If enabled, an executable target `cpprl_tests` is created [CMakeLists.txt:54-54].
*   **`CPPRL_BUILD_EXAMPLE`**: A boolean option to control whether the `gym_client` example is built. It defaults to `ON` [CMakeLists.txt:83-83]. If enabled, CMake will process the `example` subdirectory [CMakeLists.txt:85-85].

You can configure these options during CMake generation:
```bash
cmake -DCPPRL_BUILD_TESTS=OFF -DCPPRL_BUILD_EXAMPLE=ON ..
```

### Building the Project

After configuring CMake, you can build the project using your chosen build tool (e.g., `make` or `ninja`):
```bash
mkdir build
cd build
cmake ..
cmake --build .
```

This will compile the `cpprl` static library [CMakeLists.txt:50-50], and optionally `cpprl_tests` and `gym_client` executables based on the build options.

Sources: [CMakeLists.txt:1-89], [.gitmodules:1-10], [example/CMakeLists.txt:10-24]

## Running the Example

The `gym_client` example demonstrates how to interact with a Python Gym environment using the C++ `Communicator` class over ZeroMQ.

### Prerequisites for the Example

To run the `gym_client` example, you need to have the Python Gym server running. This server is part of the `gym_server` package in the `pytorch-cpp-rl` repository. Refer to the "Python Gym Server" section (6.1) for instructions on how to set up and launch it. The server typically listens on `tcp://127.0.0.1:10001`.

### Executing `gym_client`

Once the Python Gym server is running and the `gym_client` executable has been built, you can run it from your build directory:
```bash
./example/gym_client
```

The `gym_client` executable will attempt to connect to the Gym server. The `Communicator` class [example/communicator.cpp:12-19] establishes a ZeroMQ `PAIR` socket connection to the specified URL (defaulting to `tcp://127.0.0.1:10001`). Upon successful connection, it will log a raw response from the server [example/communicator.cpp:19-19].

The `Communicator` handles sending requests and receiving responses from the Gym server. For instance, `get_raw_response()` [example/communicator.cpp:23-33] receives a ZeroMQ message and converts it to a string.

### Example Data Flow

The `gym_client` example's interaction with the Python Gym server follows a request-response pattern.

```mermaid
graph TD
    A[gym_client executable] -->|Connects to tcp://127.0.0.1:10001| B(Communicator::Communicator)
    B --> C{ZMQ Socket}
    C -->|Sends/Receives ZMQ Messages| D[Python Gym Server]
    D --> E{Gym Environment}
    E --> D
    D --> C
    C --> B
    B --> F[Communicator::get_raw_response]
    F --> G[Logs initial response]
```
**Diagram: `gym_client` Communication Flow**

Sources: [example/communicator.cpp:12-33]

---

# Page: Training Loop Walkthrough

# Training Loop Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/gym_client.cpp](example/gym_client.cpp)

</details>



This page details the end-to-end flow of the `gym_client` example, illustrating how environments are set up, rollouts are collected, returns are calculated, policies are updated, and logging is performed. The `gym_client` example demonstrates a complete reinforcement learning training pipeline using the `cpprl` library.

## Environment Setup and Initialization

The training loop begins by establishing communication with the Python Gym server and initializing the environment. This involves creating a `Communicator` object to handle ZeroMQ communication, sending requests to the server to create and gather information about the environment, and then resetting the environment to get the initial observations.

The `main` function in `example/gym_client.cpp` starts by setting up logging and PyTorch thread settings [example/gym_client.cpp:70-75](). A `torch::Device` is determined based on whether CUDA is available and requested [example/gym_client.cpp:77]().

A `Communicator` object is instantiated to connect to the Gym server [example/gym_client.cpp:79](). This object manages the communication protocol between the C++ client and the Python Gym server.

The environment is created on the server by sending a `MakeParam` request [example/gym_client.cpp:82-87](). This specifies the environment name (e.g., "LunarLander-v2") and the number of parallel environments (`num_envs`).

Information about the action and observation spaces is then retrieved using an `InfoParam` request [example/gym_client.cpp:89-95](). This `env_info` object contains crucial details like `action_space_type`, `action_space_shape`, `observation_space_type`, and `observation_space_shape`.

Finally, the environment is reset using a `ResetParam` request to obtain the initial observations [example/gym_client.cpp:98-100](). The received observations are then flattened and converted into a `torch::Tensor` [example/gym_client.cpp:102-115](). The `flatten_vector` helper function handles the conversion of potentially nested `std::vector` structures into a flat `std::vector<float>` suitable for `torch::from_blob` [example/gym_client.cpp:47-66]().

### Environment Setup Diagram

```mermaid
graph TD
    A[Start main()] --> B{Initialize Communicator};
    B --> C{Send "make" Request};
    C --> D{Get "make" Response};
    D --> E{Send "info" Request};
    E --> F{Get "info" Response};
    F --> G{Send "reset" Request};
    G --> H{Get "reset" Response};
    H --> I{Process Initial Observation};
    I --> J[Observation Tensor Ready];

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef request fill:#e0f2f7,stroke:#007bff,stroke-width:1px;
    classDef response fill:#e8f5e9,stroke:#28a745,stroke-width:1px;

    C -- "MakeParam" --> Communicator;
    D -- "MakeResponse" --> Communicator;
    E -- "InfoParam" --> Communicator;
    F -- "InfoResponse" --> Communicator;
    G -- "ResetParam" --> Communicator;
    H -- "MlpResetResponse/CnnResetResponse" --> Communicator;

    subgraph "C++ Client (example/gym_client.cpp)"
        B["Communicator communicator(\"tcp://127.0.0.1:10201\")"]:::code;
        C["communicator.send_request(make_request)"]:::code;
        D["communicator.get_response<MakeResponse>()"]:::code;
        E["communicator.send_request(info_request)"]:::code;
        F["communicator.get_response<InfoResponse>()"]:::code;
        G["communicator.send_request(reset_request)"]:::code;
        H["communicator.get_response<...ResetResponse>()"]:::code;
        I["torch::from_blob(observation_vec.data(), observation_shape)"]:::code;
    end

    subgraph "Python Gym Server"
        Communicator["gym_client::Communicator"]
    end
```
Sources:
- [example/gym_client.cpp:70-75]()
- [example/gym_client.cpp:77]()
- [example/gym_client.cpp:79]()
- [example/gym_client.cpp:82-87]()
- [example/gym_client.cpp:89-95]()
- [example/gym_client.cpp:98-100]()
- [example/gym_client.cpp:102-115]()
- [example/gym_client.cpp:47-66]()

## Policy, Storage, and Algorithm Initialization

After environment setup, the core components for reinforcement learning are initialized: the `Policy`, `RolloutStorage`, and the `Algorithm` (PPO or A2C).

A `NNBase` object is created, which serves as the neural network backbone for the policy. Depending on the observation space shape (1D for MLP, >1D for CNN), either an `MlpBase` or `CnnBase` is instantiated [example/gym_client.cpp:117-125](). This base network is then moved to the appropriate device (CPU or CUDA) [example/gym_client.cpp:126]().

The `ActionSpace` is constructed from the `env_info` [example/gym_client.cpp:127](). This object encapsulates the type and shape of actions the agent can take.

A `Policy` object is then created, taking the `ActionSpace`, the `NNBase`, and a boolean indicating whether observation normalization should be used [example/gym_client.cpp:128-138](). The policy is also moved to the specified device [example/gym_client.cpp:139]().

`RolloutStorage` is initialized. This class is responsible for storing the trajectories collected during training, including observations, actions, rewards, and other relevant data [example/gym_client.cpp:140](). Its constructor takes parameters like `batch_size`, `num_envs`, `observation_space_shape`, `ActionSpace`, `hidden_size`, and `device`.

Finally, the `Algorithm` is chosen and initialized. The example supports either `A2C` or `PPO` based on the `algorithm` constant [example/gym_client.cpp:141-159](). Both algorithms require the `Policy` object and various hyperparameters.

The initial observation obtained from the environment reset is then inserted into the `RolloutStorage` using `set_first_observation` [example/gym_client.cpp:161]().

```mermaid
graph TD
    A[Env Info (Action/Obs Space)] --> B{Determine NNBase Type};
    B -- "1D Obs" --> C[MlpBase];
    B -- ">1D Obs" --> D[CnnBase];
    C --> E[NNBase base];
    D --> E;
    E --> F[Policy policy(ActionSpace, base, normalize_obs)];
    F --> G[RolloutStorage storage];
    G --> H{Choose Algorithm};
    H -- "algorithm == A2C" --> I[A2C algo];
    H -- "algorithm == PPO" --> J[PPO algo];
    I --> K[Algorithm algo];
    J --> K;
    K --> L[storage.set_first_observation(initial_observation)];

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef code fill:#e0f2f7,stroke:#007bff,stroke-width:1px;

    B["if (env_info->observation_space_shape.size() == 1)"]:::code;
    C["std::make_shared<MlpBase>(...)"]:::code;
    D["std::make_shared<CnnBase>(...)"]:::code;
    E["base->to(device)"]:::code;
    F["Policy policy(...)"]:::code;
    G["RolloutStorage storage(...)"]:::code;
    H["if (algorithm == \"A2C\") / else if (algorithm == \"PPO\")"]:::code;
    I["std::make_unique<A2C>(...)"]:::code;
    J["std::make_unique<PPO>(...)"]:::code;
    L["storage.set_first_observation(observation)"]:::code;
```
Sources:
- [example/gym_client.cpp:117-125]()
- [example/gym_client.cpp:126]()
- [example/gym_client.cpp:127]()
- [example/gym_client.cpp:128-138]()
- [example/gym_client.cpp:139]()
- [example/gym_client.cpp:140]()
- [example/gym_client.cpp:141-159]()
- [example/gym_client.cpp:161]()

## The Main Training Loop

The main training loop iterates for a predefined number of updates, where each update consists of collecting `batch_size` steps from the environment and then performing a policy update.

The loop runs for `num_updates` iterations, calculated as `max_frames / (batch_size * num_envs)` [example/gym_client.cpp:172-173]().

### Rollout Collection

Inside each update, an inner loop runs for `batch_size` steps to collect environmental interactions [example/gym_client.cpp:175]().

1.  **Action Selection**: The `policy->act` method is called to get actions, value predictions, and recurrent hidden states. This is done within a `torch::NoGradGuard` block to prevent gradient computation during action selection, saving memory and computation [example/gym_client.cpp:177-183](). The `act` method takes the current observation, hidden state, and mask from the `RolloutStorage` as input.
2.  **Action Formatting**: The actions returned by `policy->act` are `torch::Tensor`s. These are converted to a `std::vector<std::vector<float>>` suitable for sending to the Gym server. The conversion logic handles both "Discrete" and other action space types [example/gym_client.cpp:184-194]().
3.  **Environment Step**: A `StepParam` request is created with the selected actions and sent to the `Communicator` [example/gym_client.cpp:196-198]().
4.  **Process Step Response**: The response from the Gym server (`MlpStepResponse` or `CnnStepResponse`) contains the new observations, rewards, and `done` flags for each environment [example/gym_client.cpp:199-210](). These are processed:
    *   Observations are flattened and converted to a `torch::Tensor` [example/gym_client.cpp:202-210]().
    *   Rewards are converted to a `torch::Tensor` [example/gym_client.cpp:211-212]().
    *   `done` flags are converted to a `torch::Tensor` representing masks (1.0 for not done, 0.0 for done) [example/gym_client.cpp:213-214]().
5.  **Reward Clipping and Running Rewards**: Rewards are optionally clipped [example/gym_client.cpp:216](). The `running_rewards` for each environment are updated, and if an environment is `done`, its `running_reward` is reset, and the episode count is incremented [example/gym_client.cpp:218-228]().
6.  **Store Rollout Data**: The collected data (observations, rewards, masks, actions, value predictions, recurrent hidden states) are inserted into the `RolloutStorage` using `storage.insert` [example/gym_client.cpp:230]().

### Returns Calculation

After collecting `batch_size` steps, the `RolloutStorage` computes the Generalized Advantage Estimation (GAE) returns.

1.  **Final Value Prediction**: The `policy->get_values` method is called to get the value prediction for the *last* observation in the rollout. This is crucial for bootstrapping the return calculation [example/gym_client.cpp:234-238]().
2.  **Compute Returns**: `storage.compute_returns` is called with the final value prediction, `use_gae`, `discount_factor`, and `gae` parameters [example/gym_client.cpp:239](). This method calculates the advantages and returns for all steps in the current rollout.

### Policy Update

With the returns computed, the algorithm performs a policy update.

1.  **Algorithm Update**: `algo->update(storage)` is called [example/gym_client.cpp:242](). This method orchestrates the actual policy and value function updates using the data in `RolloutStorage`. For PPO, this involves multiple epochs and mini-batches.
2.  **After Update**: `storage.after_update()` is called to prepare the storage for the next rollout collection, typically by shifting data or clearing old entries [example/gym_client.cpp:243]().

### Logging and Statistics

Periodically, training statistics are logged to provide insights into the learning process.

1.  **Log Interval Check**: Every `log_interval` updates, statistics are printed [example/gym_client.cpp:245]().
2.  **Performance Metrics**: The frames per second (FPS) are calculated based on the elapsed time [example/gym_client.cpp:247-250]().
3.  **Reward Statistics**: The mean and standard deviation of the `reward_history` (average rewards over a window) are calculated and logged [example/gym_client.cpp:252-256]().
4.  **Algorithm-Specific Logging**: The `algo->get_info()` method provides algorithm-specific metrics (e.g., policy loss, value loss, entropy, KL divergence for PPO) which are then logged [example/gym_client.cpp:257-260]().

### Training Loop Diagram

```mermaid
graph TD
    A[Start Training Loop (num_updates)] --> B{For each update};
    B --> C{For each step (batch_size)};
    C --> D[policy->act(obs, hidden, mask)];
    D --> E[Convert actions to vector];
    E --> F[Send "step" Request to Gym Server];
    F --> G[Get "step" Response];
    G --> H[Process new obs, rewards, dones];
    H --> I[Update running_rewards, episode_count];
    I --> J[storage.insert(...)];
    J --> C;
    C --> K[End step loop];
    K --> L[policy->get_values(last_obs, last_hidden, last_mask)];
    L --> M[storage.compute_returns(...)];
    M --> N[algo->update(storage)];
    N --> O[storage.after_update()];
    O --> P{Log Interval Check?};
    P -- Yes --> Q[Calculate FPS, Reward Stats, Algo Info];
    Q --> R[Log Statistics];
    R --> B;
    P -- No --> B;
    B --> S[End Training Loop];

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef code fill:#e0f2f7,stroke:#007bff,stroke-width:1px;
    classDef gym_comm fill:#e8f5e9,stroke:#28a745,stroke-width:1px;

    D["policy->act(...)"]:::code;
    E["actions_tensor.data_ptr<float>()"]:::code;
    F["communicator.send_request(step_request)"]:::gym_comm;
    G["communicator.get_response<...StepResponse>()"]:::gym_comm;
    H["torch::from_blob(...), rewards.to(device), masks.to(device)"]:::code;
    I["running_rewards[i] += reward; if (done) ..."]:::code;
    J["storage.insert(...)"]:::code;
    L["policy->get_values(...)"]:::code;
    M["storage.compute_returns(...)"]:::code;
    N["algo->update(storage)"]:::code;
    O["storage.after_update()"]:::code;
    Q["spdlog::info(...)"]:::code;
```
Sources:
- [example/gym_client.cpp:172-173]()
- [example/gym_client.cpp:175]()
- [example/gym_client.cpp:177-183]()
- [example/gym_client.cpp:184-194]()
- [example/gym_client.cpp:196-198]()
- [example/gym_client.cpp:199-210]()
- [example/gym_client.cpp:202-210]()
- [example/gym_client.cpp:211-212]()
- [example/gym_client.cpp:213-214]()
- [example/gym_client.cpp:216]()
- [example/gym_client.cpp:218-228]()
- [example/gym_client.cpp:230]()
- [example/gym_client.cpp:234-238]()
- [example/gym_client.cpp:239]()
- [example/gym_client.cpp:242]()
- [example/gym_client.cpp:243]()
- [example/gym_client.cpp:245]()
- [example/gym_client.cpp:247-250]()
- [example/gym_client.cpp:252-256]()
- [example/gym_client.cpp:257-260]()

---

# Page: Models and Policies

# Models and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/model/cnn_base.h](include/cpprl/model/cnn_base.h)
- [src/model/CMakeLists.txt](src/model/CMakeLists.txt)
- [src/model/policy.cpp](src/model/policy.cpp)

</details>



This page provides a high-level overview of the neural network model stack within `cpprl`. It covers the core components responsible for defining and executing reinforcement learning policies, including the base network architectures, the policy wrapper that orchestrates these components, and the output layers that translate network features into action distributions.

The `cpprl` library leverages LibTorch to implement these models, providing a C++ interface for defining and training neural networks. The model stack is designed to be modular, allowing for different base architectures and output layers to be combined to suit various reinforcement learning tasks.

## Policy

The `Policy` class (specifically `PolicyImpl`) serves as the central orchestrator for the neural network model. It encapsulates a base network (`NNBase`), an output layer, and optionally an `ObservationNormalizer`. The `PolicyImpl` constructor dynamically selects the appropriate output layer based on the `ActionSpace` type provided [src/model/policy.cpp:22-42](). It provides methods for acting in the environment (`act`), evaluating actions (`evaluate_actions`), and retrieving probabilities (`get_probs`) or values (`get_values`) from the network.

For details on the `PolicyImpl` class, its methods, and how it handles different action spaces and recurrence, see [Policy](#2.1).

### Policy Architecture

```mermaid
graph TD
    subgraph "PolicyImpl (src/model/policy.cpp)"
        A[Inputs] --> B{Observation Normalizer?};
        B -- Yes --> C[Normalized Inputs];
        B -- No --> A;
        C --> D(NNBase::forward);
        A --> D;
        D -- "Value, Features, RNN Hx" --> E(Output Layer::forward);
        E -- "Action Distribution" --> F{act() / evaluate_actions()};
        F --> G[Actions, Log Probs, Values, Entropy];
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [src/model/policy.cpp:52-81]()
* [src/model/policy.cpp:83-115]()

## Network Bases (NNBase, MlpBase, CnnBase)

The `NNBase` class defines the interface for the base neural network architectures. It provides a common `forward` method that takes inputs, recurrent hidden states, and masks, and returns the predicted value, features, and updated recurrent hidden states. `NNBase` also handles the recurrence logic, typically using a GRU layer.

Two concrete implementations of `NNBase` are provided:
*   `MlpBase`: A multi-layer perceptron (MLP) based feature extractor, suitable for environments with low-dimensional, non-image observations.
*   `CnnBase`: A convolutional neural network (CNN) based feature extractor, designed for environments with image-based observations.

These base networks are responsible for processing the raw observations and extracting meaningful features that are then passed to the output layers.

For a detailed look at the `NNBase` interface, its implementations (`MlpBase`, `CnnBase`), and utility functions, see [Network Bases (NNBase, MlpBase, CnnBase)](#2.2).

### Base Network Hierarchy

```mermaid
graph TD
    A[NNBase] --> B[MlpBase];
    A --> C[CnnBase];
    A -- "is_recurrent()" --> D{Recurrence Handling};
    A -- "get_hidden_size()" --> D;
    B -- "get_num_inputs()" --> E[ObservationNormalizer];
```
Sources:
* [include/cpprl/model/cnn_base.h:13-27]()
* [src/model/policy.cpp:46-49]()

## Output Layers

The output layers are responsible for transforming the features extracted by the `NNBase` into probability distributions over actions. The choice of output layer depends on the type of action space of the environment. `cpprl` provides three main output layers:

*   `CategoricalOutput`: Used for discrete action spaces, producing a categorical distribution.
*   `NormalOutput`: Used for continuous (Box) action spaces, producing a normal distribution.
*   `BernoulliOutput`: Used for multi-binary action spaces, producing a Bernoulli distribution.

These layers take the features from the base network and parameterize the corresponding probability distribution, allowing the policy to sample actions and compute log probabilities and entropy.

For an in-depth explanation of each output layer and how they map features to distributions, see [Output Layers](#2.3).

### Output Layer Selection

```mermaid
graph TD
    A[ActionSpace Type] --> B{Discrete};
    B -- Yes --> C[CategoricalOutput];
    A --> D{Box};
    D -- Yes --> E[NormalOutput];
    A --> F{MultiBinary};
    F -- Yes --> G[BernoulliOutput];
    A -- Other --> H[Error];
```
Sources:
* [src/model/policy.cpp:22-42]()
* [src/model/CMakeLists.txt:7]()

---

# Page: Policy

# Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/model/policy.h](include/cpprl/model/policy.h)
- [src/model/policy.cpp](src/model/policy.cpp)

</details>



The `Policy` class, implemented as `PolicyImpl`, serves as the central component for an agent's decision-making process. It encapsulates the neural network architecture responsible for processing observations, maintaining recurrent states, and outputting action probabilities and state values. This page details its construction, core methods (`act`, `evaluate_actions`, `get_probs`, `get_values`), and how it handles different action spaces and recurrence.

## PolicyImpl Construction

The `PolicyImpl` constructor initializes the policy based on the provided `ActionSpace`, a `NNBase` feature extractor, and an optional flag for observation normalization.

The `action_space` parameter dictates which `OutputLayer` is used to map the feature extractor's output to a probability distribution over actions.
- If `action_space.type` is `"Discrete"`, a `CategoricalOutput` layer is used [src/model/policy.cpp:24-27]().
- If `action_space.type` is `"Box"`, a `NormalOutput` layer is used [src/model/policy.cpp:28-31]().
- If `action_space.type` is `"MultiBinary"`, a `BernoulliOutput` layer is used [src/model/policy.cpp:32-35]().
- Any other `action_space.type` will result in a runtime error [src/model/policy.cpp:38-41]().

The `base` member, a `std::shared_ptr<NNBase>`, is registered as a submodule [src/model/policy.cpp:19](). This `NNBase` is responsible for extracting features from observations and handling recurrent neural network (RNN) states if the policy is recurrent.

If `normalize_observations` is true, an `ObservationNormalizer` is initialized and registered as a submodule. This normalizer is specifically designed to work with `MlpBase` [src/model/policy.cpp:44-49]().

```cpp
PolicyImpl::PolicyImpl(ActionSpace action_space,
                       std::shared_ptr<NNBase> base,
                       bool normalize_observations)
    : action_space(action_space),
      base(register_module("base", base)),
      observation_normalizer(nullptr)
{
    int num_outputs = action_space.shape[0];
    if (action_space.type == "Discrete")
    {
        output_layer = std::make_shared<CategoricalOutput>(
            base->get_output_size(), num_outputs);
    }
    else if (action_space.type == "Box")
    {
        output_layer = std::make_shared<NormalOutput>(
            base->get_output_size(), num_outputs);
    }
    else if (action_space.type == "MultiBinary")
    {
        output_layer = std::make_shared<BernoulliOutput>(
            base->get_output_size(), num_outputs);
    }
    else
    {
        throw std::runtime_error("Action space " + action_space.type + " not supported");
    }
    register_module("output", output_layer);

    if (normalize_observations)
    {
        // Normalized observations only supported for MlpBase
        auto mlp_base = static_cast<MlpBase *>(base.get());
        observation_normalizer = register_module("observation_normalizer", ObservationNormalizer(mlp_base->get_num_inputs()));
    }
}
```
Sources:
- [src/model/policy.cpp:15-50]()
- [include/cpprl/model/policy.h:30-32]()

### PolicyImpl Structure
The `PolicyImpl` class inherits from `nn::Module` and contains several key members:
- `action_space`: Stores the definition of the action space [include/cpprl/model/policy.h:20]().
- `base`: A shared pointer to an `NNBase` object, which is the feature extractor [include/cpprl/model/policy.h:21]().
- `observation_normalizer`: An `ObservationNormalizer` module, used if observation normalization is enabled [include/cpprl/model/policy.h:22]().
- `output_layer`: A shared pointer to an `OutputLayer` object, which converts features into action distributions [include/cpprl/model/policy.h:23]().

```mermaid
graph TD
    PolicyImpl["PolicyImpl (nn::Module)"] --> action_space["ActionSpace"]
    PolicyImpl --> base["base (std::shared_ptr<NNBase>)"]
    PolicyImpl --> observation_normalizer["observation_normalizer (ObservationNormalizer)"]
    PolicyImpl --> output_layer["output_layer (std::shared_ptr<OutputLayer>)"]

    base --> NNBase_forward["NNBase::forward()"]
    output_layer --> OutputLayer_forward["OutputLayer::forward()"]
    observation_normalizer --> ObservationNormalizer_process_observation["ObservationNormalizer::process_observation()"]

    NNBase_forward --> "value"
    NNBase_forward --> "actor_features"
    NNBase_forward --> "rnn_hxs"

    OutputLayer_forward --> "Distribution"
    Distribution --> sample["sample()"]
    Distribution --> log_prob["log_prob()"]
    Distribution --> entropy["entropy()"]
```
Title: PolicyImpl Class Structure and Data Flow
Sources:
- [include/cpprl/model/policy.h:17-23]()
- [src/model/policy.cpp:56-62]()
- [src/model/policy.cpp:88-94]()

## Core Methods

### `act`
The `act` method is responsible for generating an action given an observation, current recurrent hidden states, and masks.

1.  **Observation Normalization**: If an `observation_normalizer` is present, the input observations are processed [src/model/policy.cpp:56-59]().
2.  **Base Forward Pass**: The `base` network performs a forward pass, taking `inputs`, `rnn_hxs`, and `masks`. It returns a tuple containing the `value` estimate, `actor_features`, and updated `rnn_hxs` [src/model/policy.cpp:61]().
3.  **Action Distribution**: The `output_layer` takes the `actor_features` from the base network and produces an action `dist` (a probability distribution) [src/model/policy.cpp:62]().
4.  **Action Sampling**: An `action` is sampled from the `dist` [src/model/policy.cpp:64]().
5.  **Log Probabilities**: The `log_prob` of the sampled `action` is calculated [src/model/policy.cpp:65]().
6.  **Shape Adjustment**: For "Discrete" action spaces, the `action` and `action_log_probs` tensors are unsqueezed to add a dimension [src/model/policy.cpp:67-71](). For other action spaces, `action_log_probs` are summed over the last dimension [src/model/policy.cpp:73-75]().
7.  **Return Values**: The method returns a `std::vector<torch::Tensor>` containing the `value`, `action`, `action_log_probs`, and the updated `rnn_hxs` [src/model/policy.cpp:77-80]().

```mermaid
graph TD
    A[act(inputs, rnn_hxs, masks)] --> B{observation_normalizer?};
    B -- Yes --> C[observation_normalizer->process_observation(inputs)];
    B -- No --> D[inputs];
    C --> D;
    D --> E[base->forward(inputs, rnn_hxs, masks)];
    E --> F[base_output[0] (value)];
    E --> G[base_output[1] (actor_features)];
    E --> H[base_output[2] (rnn_hxs_out)];
    G --> I[output_layer->forward(actor_features)];
    I --> J[dist (Distribution)];
    J --> K[dist->sample()];
    J --> L[dist->log_prob(action)];
    K --> M[action];
    L --> N[action_log_probs];
    M --> O{action_space.type == "Discrete"?};
    N --> O;
    O -- Yes --> P[action.unsqueeze(-1)];
    O -- Yes --> Q[action_log_probs.unsqueeze(-1)];
    O -- No --> R[action_log_probs.sum(-1, true)];
    P --> S[Final action];
    Q --> T[Final action_log_probs];
    R --> T;
    S --> U[Return {value, Final action, Final action_log_probs, rnn_hxs_out}];
    T --> U;
    F --> U;
    H --> U;
```
Title: `act` Method Data Flow
Sources:
- [src/model/policy.cpp:52-81]()
- [include/cpprl/model/policy.h:34-36]()

### `evaluate_actions`
The `evaluate_actions` method calculates the value, log probabilities, and entropy for a given set of actions. This is typically used during policy updates.

1.  **Observation Normalization**: Similar to `act`, observations are normalized if `observation_normalizer` is active [src/model/policy.cpp:88-91]().
2.  **Base Forward Pass**: The `base` network processes inputs, `rnn_hxs`, and `masks`, returning `value`, `actor_features`, and updated `rnn_hxs` [src/model/policy.cpp:93]().
3.  **Action Distribution**: The `output_layer` generates an action `dist` from `actor_features` [src/model/policy.cpp:94]().
4.  **Log Probabilities**: The `log_prob` of the provided `actions` is calculated. The calculation differs slightly for "Discrete" and other action spaces to handle tensor dimensions correctly [src/model/policy.cpp:96-107]().
5.  **Entropy**: The `entropy` of the action distribution is calculated and averaged [src/model/policy.cpp:109]().
6.  **Return Values**: Returns a `std::vector<torch::Tensor>` containing the `value`, `action_log_probs`, `entropy`, and updated `rnn_hxs` [src/model/policy.cpp:111-114]().

Sources:
- [src/model/policy.cpp:83-115]()
- [include/cpprl/model/policy.h:37-40]()

### `get_probs`
This method returns the probabilities of actions for "Discrete" action spaces.

1.  **Observation Normalization**: Observations are normalized if applicable [src/model/policy.cpp:121-124]().
2.  **Base Forward Pass**: The `base` network performs a forward pass [src/model/policy.cpp:126]().
3.  **Action Distribution**: The `output_layer` generates an action `dist` [src/model/policy.cpp:127]().
4.  **Get Probabilities**: It then casts the `dist` to a `Categorical` distribution and calls its `get_probs()` method [src/model/policy.cpp:129](). This method is only valid for `Categorical` distributions.

Sources:
- [src/model/policy.cpp:117-130]()
- [include/cpprl/model/policy.h:41-43]()

### `get_values`
This method returns the state value estimates.

1.  **Observation Normalization**: Observations are normalized if applicable [src/model/policy.cpp:136-139]().
2.  **Base Forward Pass**: The `base` network performs a forward pass [src/model/policy.cpp:141]().
3.  **Return Value**: It directly returns the `value` tensor from the `base` network's output [src/model/policy.cpp:143]().

Sources:
- [src/model/policy.cpp:134-144]()
- [include/cpprl/model/policy.h:44-46]()

### `update_observation_normalizer`
This method updates the internal statistics of the `observation_normalizer` with new observations. It asserts that an `observation_normalizer` exists before attempting to update it [src/model/policy.cpp:147-149]().

Sources:
- [src/model/policy.cpp:146-150]()
- [include/cpprl/model/policy.h:47-48]()

## Recurrence and Hidden States
The `PolicyImpl` handles recurrence through its `NNBase` member. The `act` and `evaluate_actions` methods both take `rnn_hxs` (recurrent hidden states) and `masks` as input and return updated `rnn_hxs`. The `is_recurrent()` and `get_hidden_size()` methods delegate to the underlying `NNBase` to provide information about the recurrence capabilities [include/cpprl/model/policy.h:49-52]().

The `masks` tensor is crucial for handling episodes of varying lengths in recurrent policies. When an episode ends, the corresponding mask entry is set to 0, effectively resetting the hidden state for that trajectory.

```mermaid
graph TD
    A[Observation] --> B[PolicyImpl::act/evaluate_actions];
    B --> C{observation_normalizer?};
    C -- Yes --> D[ObservationNormalizer::process_observation];
    C -- No --> E[Processed Observation];
    D --> E;
    E --> F[NNBase::forward(Processed Observation, rnn_hxs_in, masks)];
    F --> G[Value];
    F --> H[Actor Features];
    F --> I[rnn_hxs_out];
    H --> J[OutputLayer::forward(Actor Features)];
    J --> K[Action Distribution];
    K --> L[Sample Action / Evaluate Actions];
    L --> M[Action / Log Probs / Entropy];
    M --> N[Return {Value, Action/Log Probs/Entropy, rnn_hxs_out}];
    G --> N;
    I --> N;

    subgraph Recurrence Handling
        rnn_hxs_in[RNN Hidden States (Input)]
        masks[Masks (Episode Termination)]
        rnn_hxs_out[RNN Hidden States (Output)]
    end
    F -- uses --> rnn_hxs_in;
    F -- uses --> masks;
    F -- produces --> rnn_hxs_out;
```
Title: Recurrence and Hidden State Flow
Sources:
- [src/model/policy.cpp:52-81]()
- [src/model/policy.cpp:83-115]()
- [include/cpprl/model/policy.h:49-52]()

## Action Space Dispatch
The `PolicyImpl` dynamically selects the appropriate `OutputLayer` based on the `ActionSpace` type provided during construction. This allows the policy to seamlessly handle discrete, continuous (Box), and multi-binary action environments without requiring explicit type checking in the core `act` and `evaluate_actions` loops, except for minor tensor shape adjustments.

| Action Space Type | Output Layer Class | Description |
|-------------------|--------------------|-------------|
| `"Discrete"`      | `CategoricalOutput`| For environments with a finite set of distinct actions. |
| `"Box"`           | `NormalOutput`     | For environments with continuous action spaces. |
| `"MultiBinary"`   | `BernoulliOutput`  | For environments where actions are multiple independent binary choices. |

Sources:
- [src/model/policy.cpp:23-41]()

---

# Page: Network Bases (NNBase, MlpBase, CnnBase)

# Network Bases (NNBase, MlpBase, CnnBase)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/model/mlp_base.h](include/cpprl/model/mlp_base.h)
- [include/cpprl/model/model_utils.h](include/cpprl/model/model_utils.h)
- [include/cpprl/model/nn_base.h](include/cpprl/model/nn_base.h)
- [include/cpprl/spaces.h](include/cpprl/spaces.h)
- [src/model/cnn_base.cpp](src/model/cnn_base.cpp)
- [src/model/mlp_base.cpp](src/model/mlp_base.cpp)
- [src/model/model_utils.cpp](src/model/model_utils.cpp)
- [src/model/nn_base.cpp](src/model/nn_base.cpp)

</details>



This page details the foundational network architectures used in `cpprl` for feature extraction: `NNBase`, `MlpBase`, and `CnnBase`. It covers the `NNBase` interface, how recurrent neural networks (specifically GRU) are handled, and the implementation of Multi-Layer Perceptron (MLP) and Convolutional Neural Network (CNN) feature extractors. Additionally, it explains utility functions for model initialization and tensor manipulation.

## NNBase: The Abstract Base Class

`NNBase` serves as the abstract base class for all network feature extractors in `cpprl`. It inherits from `torch::nn::Module` and provides common functionality, particularly for handling recurrent layers.
[include/cpprl/model/nn_base.h:11-33]()

### Constructor and Recurrence
The constructor for `NNBase` initializes a Gated Recurrent Unit (GRU) if the `recurrent` flag is set to `true`.
[src/model/nn_base.cpp:11-26]()
- `recurrent`: A boolean indicating whether the network should use a GRU.
- `recurrent_input_size`: The input size for the GRU layer.
- `hidden_size`: The size of the hidden state for the GRU and the output feature size.

If `recurrent` is true, a `nn::GRU` module is created with `recurrent_input_size` and `hidden_size`, registered as a submodule, and its weights are initialized using `init_weights`.
[src/model/nn_base.cpp:19-25]()

### `forward` Method
The `NNBase::forward` method is a pure virtual function, meaning subclasses must implement their own specific forward pass logic. The base class implementation is a placeholder and should not be used directly.
[src/model/nn_base.cpp:31-36]()

### `forward_gru` Method
This method handles the forward pass through the GRU layer, managing the hidden states and masks for recurrent processing.
[src/model/nn_base.cpp:47-114]()

#### Recurrence Handling Logic
The `forward_gru` method distinguishes between two scenarios:
1.  **Single Agent/Batch Processing**: If the number of input samples (`x.size(0)`) is equal to the number of recurrent hidden states (`rnn_hxs.size(0)`), it implies a single batch or agent processing. The GRU is called directly with the input `x` and the masked hidden states `rnn_hxs * masks`.
    [src/model/nn_base.cpp:50-55]()
2.  **Multiple Agents/Timesteps**: If `x.size(0)` is not equal to `rnn_hxs.size(0)`, it indicates that `x` contains data from multiple timesteps and agents, flattened into a single dimension. The method then unflattens `x` and `masks` to `(timesteps, agents, -1)` and `(timesteps, agents)` respectively.
    [src/model/nn_base.cpp:58-69]()

    It identifies timesteps where any agent has a zero mask (indicating a reset or episode end) to process sequences efficiently. The GRU is then applied to contiguous runs of timesteps without resets.
    [src/model/nn_base.cpp:71-104]()
    Finally, the outputs are concatenated and reshaped back to the flattened format.
    [src/model/nn_base.cpp:108-110]()

### `get_hidden_size` and `get_output_size`
- `get_hidden_size()`: Returns the `hidden_size` if the network is recurrent, otherwise returns 1.
  [src/model/nn_base.cpp:38-45]()
- `get_output_size()`: Returns the `hidden_size`.
  [include/cpprl/model/nn_base.h:31]()
- `is_recurrent()`: Returns the `recurrent` flag.
  [include/cpprl/model/nn_base.h:32]()

### NNBase Class Diagram
```mermaid
classDiagram
    class NNBase {
        -nn::GRU gru
        -unsigned int hidden_size
        -bool recurrent
        +NNBase(bool recurrent, unsigned int recurrent_input_size, unsigned int hidden_size)
        +virtual std::vector~torch::Tensor~ forward(torch::Tensor inputs, torch::Tensor hxs, torch::Tensor masks)
        +std::vector~torch::Tensor~ forward_gru(torch::Tensor x, torch::Tensor hxs, torch::Tensor masks)
        +unsigned int get_hidden_size() const
        +int get_output_size() const
        +bool is_recurrent() const
    }
    class MlpBase {
        -nn::Sequential actor
        -nn::Sequential critic
        -nn::Linear critic_linear
        -unsigned int num_inputs
        +MlpBase(unsigned int num_inputs, bool recurrent, unsigned int hidden_size)
        +std::vector~torch::Tensor~ forward(torch::Tensor inputs, torch::Tensor hxs, torch::Tensor masks)
        +unsigned int get_num_inputs() const
    }
    class CnnBase {
        -nn::Sequential main
        -nn::Linear critic_linear
        +CnnBase(unsigned int num_inputs, bool recurrent, unsigned int hidden_size)
        +std::vector~torch::Tensor~ forward(torch::Tensor inputs, torch::Tensor hxs, torch::Tensor masks)
    }
    class Flatten {
        +torch::Tensor forward(torch::Tensor x)
    }

    NNBase <|-- MlpBase : inherits
    NNBase <|-- CnnBase : inherits
    CnnBase ..> Flatten : uses
```
Sources:
- [include/cpprl/model/nn_base.h:11-33]()
- [src/model/nn_base.cpp:11-26]()
- [src/model/nn_base.cpp:31-36]()
- [src/model/nn_base.cpp:47-114]()
- [src/model/nn_base.cpp:38-45]()
- [include/cpprl/model/nn_base.h:31]()
- [include/cpprl/model/nn_base.h:32]()

## MlpBase: Multi-Layer Perceptron Feature Extractor

`MlpBase` is a concrete implementation of `NNBase` that uses a Multi-Layer Perceptron (MLP) for feature extraction. It's suitable for environments with low-dimensional, non-image observations.
[include/cpprl/model/mlp_base.h:13-31]()

### Constructor
The `MlpBase` constructor initializes the `NNBase` part and then defines two `nn::Sequential` modules: `actor` and `critic`, and a `nn::Linear` layer `critic_linear`.
[src/model/mlp_base.cpp:9-45]()
- If `recurrent` is true, the `num_inputs` for the `actor` and `critic` MLPs are set to `hidden_size` (the output of the GRU). Otherwise, it uses the provided `num_inputs`.
  [src/model/mlp_base.cpp:18-24]()
- Both `actor` and `critic` consist of two linear layers with `tanh` activation functions.
  [src/model/mlp_base.cpp:26-33]()
- `critic_linear` is a single linear layer mapping the critic's hidden output to a scalar value.
  [src/model/mlp_base.cpp:34]()
- All modules are registered and their weights are initialized using `init_weights` with a gain of `sqrt(2.)`.
  [src/model/mlp_base.cpp:36-43]()

### `forward` Method
The `forward` method of `MlpBase` processes the input observations:
[src/model/mlp_base.cpp:47-64]()
1.  If `is_recurrent()` is true, it calls `NNBase::forward_gru` to process the input `x` and update `rnn_hxs`.
    [src/model/mlp_base.cpp:53-58]()
2.  The processed `x` is then passed through the `critic` and `actor` sequential modules to get their respective hidden features.
    [src/model/mlp_base.cpp:60-61]()
3.  Finally, it returns a vector containing:
    -   The critic's value prediction (`critic_linear->forward(hidden_critic)`).
    -   The actor's hidden features (`hidden_actor`).
    -   The updated recurrent hidden states (`rnn_hxs`).
    [src/model/mlp_base.cpp:63]()

Sources:
- [include/cpprl/model/mlp_base.h:13-31]()
- [src/model/mlp_base.cpp:9-45]()
- [src/model/mlp_base.cpp:18-24]()
- [src/model/mlp_base.cpp:26-33]()
- [src/model/mlp_base.cpp:34]()
- [src/model/mlp_base.cpp:36-43]()
- [src/model/mlp_base.cpp:47-64]()
- [src/model/mlp_base.cpp:53-58]()
- [src/model/mlp_base.cpp:60-61]()
- [src/model/mlp_base.cpp:63]()

## CnnBase: Convolutional Neural Network Feature Extractor

`CnnBase` is another concrete implementation of `NNBase`, designed for environments with image-based observations.
[src/model/cnn_base.cpp:9-30]()

### Constructor
The `CnnBase` constructor initializes the `NNBase` and then defines a `nn::Sequential` module named `main` and a `nn::Linear` layer `critic_linear`.
[src/model/cnn_base.cpp:9-30]()
- The `main` module consists of three convolutional layers with ReLU activations, followed by a `Flatten` layer, and a linear layer.
  [src/model/cnn_base.cpp:13-21]()
    - The `Flatten` module is a custom utility to flatten the output of convolutional layers.
      [include/cpprl/model/model_utils.h:11-15]()
- `critic_linear` maps the output of the `main` module (or the GRU output if recurrent) to a scalar value.
  [src/model/cnn_base.cpp:22]()
- All modules are registered and their weights are initialized using `init_weights`.
  [src/model/cnn_base.cpp:24-28]()

### `forward` Method
The `forward` method of `CnnBase` processes image inputs:
[src/model/cnn_base.cpp:33-47]()
1.  The input `inputs` are first normalized by dividing by 255. and then passed through the `main` convolutional network.
    [src/model/cnn_base.cpp:37]()
2.  If `is_recurrent()` is true, it calls `NNBase::forward_gru` to process the output `x` from the CNN and update `rnn_hxs`.
    [src/model/cnn_base.cpp:39-44]()
3.  Finally, it returns a vector containing:
    -   The critic's value prediction (`critic_linear->forward(x)`).
    -   The features extracted by the network (`x`).
    -   The updated recurrent hidden states (`rnn_hxs`).
    [src/model/cnn_base.cpp:46]()

Sources:
- [src/model/cnn_base.cpp:9-30]()
- [src/model/cnn_base.cpp:13-21]()
- [include/cpprl/model/model_utils.h:11-15]()
- [src/model/cnn_base.cpp:22]()
- [src/model/cnn_base.cpp:24-28]()
- [src/model/cnn_base.cpp:33-47]()
- [src/model/cnn_base.cpp:37]()
- [src/model/cnn_base.cpp:39-44]()
- [src/model/cnn_base.cpp:46]()

## Model Utilities (`model_utils.h/cpp`)

The `model_utils` module provides helper functions for common neural network operations, including weight initialization and tensor flattening.

### `Flatten` Module
The `Flatten` module is a simple `nn::Module` that reshapes an input tensor `x` into a 2D tensor, preserving the first dimension (batch size) and flattening all subsequent dimensions.
[include/cpprl/model/model_utils.h:11-15]()
[src/model/model_utils.cpp:46-49]()

### `orthogonal_` Function
This function performs orthogonal initialization on a given tensor. It's used to initialize weights in neural networks, often leading to more stable training.
[src/model/model_utils.cpp:10-44]()
It uses `torch::qr` to compute the QR factorization and then adjusts `q` to ensure uniformity.
[src/model/model_utils.cpp:29-33]()

### `init_weights` Function
This utility function initializes the weights and biases of a module's parameters.
[include/cpprl/model/model_utils.h:17-19]()
[src/model/model_utils.cpp:51-69]()
- For parameters containing "bias" in their name, it initializes them with a constant value specified by `bias_gain`.
  [src/model/model_utils.cpp:59-60]()
- For parameters containing "weight", it uses the `orthogonal_` function with `weight_gain`.
  [src/model/model_utils.cpp:62-63]()

### Model Utilities Diagram
```mermaid
graph TD
    subgraph "Model Utilities"
        A[init_weights(parameters, weight_gain, bias_gain)] --> B{Is parameter a bias?};
        B -- Yes --> C[nn::init::constant_(parameter, bias_gain)];
        B -- No --> D{Is parameter a weight?};
        D -- Yes --> E[orthogonal_(parameter, weight_gain)];
        E --> F[torch::qr(flattened)];
        F --> G[Adjust Q for uniformity];
        H[FlattenImpl::forward(x)] --> I[x.view({x.size(0), -1})];
    end
```
Sources:
- [include/cpprl/model/model_utils.h:11-15]()
- [src/model/model_utils.cpp:46-49]()
- [src/model/model_utils.cpp:10-44]()
- [src/model/model_utils.cpp:29-33]()
- [include/cpprl/model/model_utils.h:17-19]()
- [src/model/model_utils.cpp:51-69]()
- [src/model/model_utils.cpp:59-60]()
- [src/model/model_utils.cpp:62-63]()

---

# Page: Output Layers

# Output Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/model/output_layers.h](include/cpprl/model/output_layers.h)
- [src/model/output_layers.cpp](src/model/output_layers.cpp)

</details>



The `OutputLayer` classes in `cpprl` are responsible for mapping the feature representations generated by a neural network's base (e.g., `MlpBase` or `CnnBase`) to parameters of a probability distribution. These distributions are then used to sample actions in reinforcement learning policies. This page details the implementation of `BernoulliOutput`, `CategoricalOutput`, and `NormalOutput`, which correspond to different types of action spaces.

## OutputLayer Interface

All output layers inherit from the abstract base class `OutputLayer` [include/cpprl/model/output_layers.h:13-19](). This interface defines a single pure virtual method, `forward`, which takes a `torch::Tensor` representing the input features and returns a `std::unique_ptr<Distribution>`.

```cpp
class OutputLayer : public nn::Module
{
  public:
    virtual ~OutputLayer() = 0;
    virtual std::unique_ptr<Distribution> forward(torch::Tensor x) = 0;
};
```
Sources:
- [include/cpprl/model/output_layers.h:13-19]()

## BernoulliOutput

The `BernoulliOutput` class [include/cpprl/model/output_layers.h:23-32]() is designed for environments with multi-binary action spaces. It uses a single linear layer to transform the input features into logits, which then parameterize a `Bernoulli` distribution.

### Implementation Details

The constructor `BernoulliOutput::BernoulliOutput` [src/model/output_layers.cpp:17-23]() initializes a `torch::nn::Linear` layer with `num_inputs` and `num_outputs`. The weights of this linear layer are initialized using `init_weights` [src/model/output_layers.cpp:22]().

The `forward` method [src/model/output_layers.cpp:25-29]() applies the linear transformation to the input tensor `x` and then constructs a `Bernoulli` distribution using the output of the linear layer as logits.

```cpp
// src/model/output_layers.cpp
BernoulliOutput::BernoulliOutput(unsigned int num_inputs,
                                 unsigned int num_outputs)
    : linear(num_inputs, num_outputs)
{
    register_module("linear", linear);
    init_weights(linear->named_parameters(), 0.01, 0);
}

std::unique_ptr<Distribution> BernoulliOutput::forward(torch::Tensor x)
{
    x = linear(x);
    return std::make_unique<Bernoulli>(nullptr, &x);
}
```

### Data Flow

The input `x` (features) passes through a linear layer. The output of this linear layer directly serves as the logits for the `Bernoulli` distribution.

```mermaid
graph TD
    A[Input Features "x"] --> B{nn::Linear "linear"};
    B --> C[Logits];
    C --> D{Bernoulli Distribution};
    D --> E[std::unique_ptr<Distribution>];
```
Sources:
- [src/model/output_layers.cpp:25-29]()
- [include/cpprl/model/output_layers.h:23-32]()

## CategoricalOutput

The `CategoricalOutput` class [include/cpprl/model/output_layers.h:34-43]() is used for discrete action spaces. Similar to `BernoulliOutput`, it employs a linear layer to produce logits for a `Categorical` distribution.

### Implementation Details

The constructor `CategoricalOutput::CategoricalOutput` [src/model/output_layers.cpp:31-37]() initializes a `torch::nn::Linear` layer and registers it as a module. Weights are initialized using `init_weights` [src/model/output_layers.cpp:36]().

The `forward` method [src/model/output_layers.cpp:39-43]() computes the linear transformation of `x` and then creates a `Categorical` distribution from these logits.

```cpp
// src/model/output_layers.cpp
CategoricalOutput::CategoricalOutput(unsigned int num_inputs,
                                     unsigned int num_outputs)
    : linear(num_inputs, num_outputs)
{
    register_module("linear", linear);
    init_weights(linear->named_parameters(), 0.01, 0);
}

std::unique_ptr<Distribution> CategoricalOutput::forward(torch::Tensor x)
{
    x = linear(x);
    return std::make_unique<Categorical>(nullptr, &x);
}
```

### Data Flow

The input `x` (features) is transformed by a linear layer, and the resulting tensor is used as logits for the `Categorical` distribution.

```mermaid
graph TD
    A[Input Features "x"] --> B{nn::Linear "linear"};
    B --> C[Logits];
    C --> D{Categorical Distribution};
    D --> E[std::unique_ptr<Distribution>];
```
Sources:
- [src/model/output_layers.cpp:39-43]()
- [include/cpprl/model/output_layers.h:34-43]()

## NormalOutput

The `NormalOutput` class [include/cpprl/model/output_layers.h:45-54]() is designed for continuous action spaces (Box action space). It outputs a `Normal` distribution, parameterized by a mean (`loc`) and a standard deviation (`scale`).

### Implementation Details

The constructor `NormalOutput::NormalOutput` [src/model/output_layers.cpp:45-52]() initializes a linear layer, `linear_loc`, to compute the mean of the distribution. It also registers a learnable parameter `scale_log`, initialized to zeros, which will be exponentiated to get the standard deviation. Weights for `linear_loc` are initialized with `init_weights` [src/model/output_layers.cpp:51]().

The `forward` method [src/model/output_layers.cpp:54-59]() first calculates the `loc` (mean) by passing `x` through `linear_loc`. The `scale` (standard deviation) is obtained by exponentiating `scale_log`. Finally, a `Normal` distribution is constructed using these `loc` and `scale` tensors.

```cpp
// src/model/output_layers.cpp
NormalOutput::NormalOutput(unsigned int num_inputs,
                           unsigned int num_outputs)
    : linear_loc(num_inputs, num_outputs)
{
    register_module("linear_loc", linear_loc);
    scale_log = register_parameter("scale_log", torch::zeros({num_outputs}));
    init_weights(linear_loc->named_parameters(), 1, 0);
}

std::unique_ptr<Distribution> NormalOutput::forward(torch::Tensor x)
{
    auto loc = linear_loc(x);
    auto scale = scale_log.exp();
    return std::make_unique<Normal>(loc, scale);
}
```

### Data Flow

The input `x` (features) is used to compute the mean (`loc`) via `linear_loc`. The standard deviation (`scale`) is derived from a learned `scale_log` parameter. These two tensors then parameterize the `Normal` distribution.

```mermaid
graph TD
    A[Input Features "x"] --> B{nn::Linear "linear_loc"};
    B --> C[Mean "loc"];
    D[Learned Parameter "scale_log"] --> E{exp()};
    E --> F[Standard Deviation "scale"];
    C & F --> G{Normal Distribution};
    G --> H[std::unique_ptr<Distribution>];
```
Sources:
- [src/model/output_layers.cpp:54-59]()
- [include/cpprl/model/output_layers.h:45-54]()

## Relationship to Distributions

The output layers are tightly coupled with the `Distribution` classes. Each `forward` method returns a `std::unique_ptr<Distribution>`, allowing the policy to sample actions or compute log probabilities and entropies based on the chosen distribution.

```mermaid
graph TD
    subgraph "Output Layers"
        BernoulliOutput["BernoulliOutput::forward(x)"] --> BernoulliDist["Bernoulli Distribution"];
        CategoricalOutput["CategoricalOutput::forward(x)"] --> CategoricalDist["Categorical Distribution"];
        NormalOutput["NormalOutput::forward(x)"] --> NormalDist["Normal Distribution"];
    end

    subgraph "Distributions"
        BernoulliDist --> SampleBernoulli["sample()"];
        CategoricalDist --> SampleCategorical["sample()"];
        NormalDist --> SampleNormal["sample()"];
    end

    BernoulliDist -.-> DistributionInterface["Distribution"];
    CategoricalDist -.-> DistributionInterface;
    NormalDist -.-> DistributionInterface;

    style DistributionInterface fill:#fff,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5;
```
Sources:
- [src/model/output_layers.cpp:28]()
- [src/model/output_layers.cpp:42]()
- [src/model/output_layers.cpp:58]()
- [include/cpprl/model/output_layers.h:17]()

## Testing

Each output layer has corresponding unit tests using `doctest` [src/model/output_layers.cpp:11](). These tests primarily verify that the output distribution, when sampled, produces tensors of the expected shape.

For example, the `BernoulliOutput` test [src/model/output_layers.cpp:61-77]() checks if the sampled output has the correct dimensions.
Similarly, `CategoricalOutput` [src/model/output_layers.cpp:79-95]() and `NormalOutput` [src/model/output_layers.cpp:97-113]() tests ensure their respective distributions yield correctly shaped samples.

Sources:
- [src/model/output_layers.cpp:61-77]()
- [src/model/output_layers.cpp:79-95]()
- [src/model/output_layers.cpp:97-113]()

---

# Page: Probability Distributions

# Probability Distributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/distributions/distribution.h](include/cpprl/distributions/distribution.h)
- [src/distributions/CMakeLists.txt](src/distributions/CMakeLists.txt)

</details>



This page provides a high-level overview of how probability distributions are abstracted and used within the `cpprl` codebase for action sampling in reinforcement learning agents. The core idea is to provide a unified interface for different types of action spaces (discrete, continuous, multi-binary) while leveraging LibTorch's tensor operations.

The `cpprl` library defines a base `Distribution` class that all specific distribution implementations inherit from. This abstraction allows the policy network to output parameters for a distribution, from which actions can be sampled, and probabilities/log-probabilities can be calculated.

## The `Distribution` Base Class

The `Distribution` abstract base class [include/cpprl/distributions/distribution.h:7-20]() defines the common interface for all probability distributions used in the `cpprl` library. It specifies pure virtual functions that concrete distribution implementations must provide.

```cpp
class Distribution
{
  protected:
    std::vector<int64_t> batch_shape, event_shape;

    std::vector<int64_t> extended_shape(c10::ArrayRef<int64_t> sample_shape);

  public:
    virtual ~Distribution() = 0;

    virtual torch::Tensor entropy() = 0;
    virtual torch::Tensor log_prob(torch::Tensor value) = 0;
    virtual torch::Tensor sample(c10::ArrayRef<int64_t> sample_shape = {}) = 0;
};
```

The key methods are:
*   `entropy()`: Calculates the entropy of the distribution.
*   `log_prob(torch::Tensor value)`: Computes the log-probability of a given `value` under the distribution.
*   `sample(c10::ArrayRef<int64_t> sample_shape = {})`: Draws samples from the distribution.

### Distribution Class Hierarchy
```mermaid
graph TD
    A["Distribution (Abstract Base Class)"] --> B["Categorical"]
    A --> C["Normal"]
    A --> D["Bernoulli"]
```
Sources: [include/cpprl/distributions/distribution.h:7-20]()

## Categorical Distribution

The `Categorical` distribution handles discrete action spaces. It is typically used when an agent needs to choose one action from a finite set of possibilities. The policy network outputs logits or probabilities, which are then used to construct this distribution.

For details on its construction, sampling, log-probability calculation, entropy, and associated tests, see [Categorical Distribution](#3.1).

Sources: [src/distributions/CMakeLists.txt:3]()

## Normal and Bernoulli Distributions

The `Normal` distribution is used for continuous action spaces, often found in environments with "Box" action spaces where actions are real-valued vectors. The policy network typically outputs the mean and standard deviation (or log standard deviation) parameters for this distribution.

The `Bernoulli` distribution is used for multi-binary action spaces, where each component of the action vector is an independent binary choice. The policy network outputs probabilities for each binary choice.

For a detailed explanation of these distributions, their tensor semantics, and how they are used, refer to [Normal and Bernoulli Distributions](#3.2).

Sources: [src/distributions/CMakeLists.txt:2](), [src/distributions/CMakeLists.txt:4]()

## Code Organization

The `Distribution` base class and its concrete implementations are located in the `include/cpprl/distributions` and `src/distributions` directories. The `CMakeLists.txt` file [src/distributions/CMakeLists.txt:1-7]() in `src/distributions` shows how these source files are compiled into the `cpprl` library.

Sources: [src/distributions/CMakeLists.txt:1-7]()

---

# Page: Categorical Distribution

# Categorical Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/distributions/categorical.h](include/cpprl/distributions/categorical.h)
- [src/distributions/categorical.cpp](src/distributions/categorical.cpp)

</details>



The `Categorical` class in `cpprl` implements a discrete probability distribution, primarily used for representing action distributions in environments with discrete action spaces. This page details its construction, core functionalities like sampling, calculating log probabilities, and entropy, along with how these are tested.

## Class Definition and Construction

The `Categorical` class inherits from the `Distribution` base class and is designed to be initialized with either probabilities (`probs`) or logits, but not both. This design choice ensures a consistent internal representation.

```cpp
class Categorical : public Distribution
{
  private:
    torch::Tensor probs, logits, param;
    int num_events;

  public:
    Categorical(const torch::Tensor *probs, const torch::Tensor *logits);
    // ... other methods
};
```
[include/cpprl/distributions/categorical.h:10-25]()

The constructor `Categorical::Categorical(const torch::Tensor *probs, const torch::Tensor *logits)` [src/distributions/categorical.cpp:9-10]() handles the initialization logic:
- It enforces that exactly one of `probs` or `logits` is provided [src/distributions/categorical.cpp:12-15]().
- If `probs` are provided:
    - It normalizes them by dividing by their sum along the last dimension [src/distributions/categorical.cpp:23]().
    - It clamps the probabilities to a small epsilon range (`1.21e-7` to `1. - 1.21e-7`) to prevent numerical instability, matching PyTorch's Python behavior [src/distributions/categorical.cpp:26]().
    - Logits are then computed as the natural logarithm of these clamped probabilities [src/distributions/categorical.cpp:27]().
- If `logits` are provided:
    - They are normalized using `logsumexp` along the last dimension [src/distributions/categorical.cpp:35]().
    - Probabilities are then computed using the `softmax` function [src/distributions/categorical.cpp:36]().
- The `param` member stores the input tensor (either `probs` or `logits`) [src/distributions/categorical.cpp:39]().
- `num_events` is set to the size of the last dimension of the input tensor [src/distributions/categorical.cpp:40]().
- `batch_shape` is determined from the input tensor's dimensions, excluding the last one [src/distributions/categorical.cpp:41-45]().

### Categorical Distribution Construction Flow
```mermaid
graph TD
    A[Categorical Constructor Call] --> B{Are both probs and logits null or non-null?};
    B -- Yes --> C[Throw std::runtime_error];
    B -- No --> D{Is probs provided?};
    D -- Yes --> E[Normalize probs: probs = probs / probs.sum(-1, true)];
    E --> F[Clamp probs: probs.clamp(1.21e-7, 1. - 1.21e-7)];
    F --> G[Compute logits: logits = torch::log(probs)];
    D -- No --> H[Normalize logits: logits = logits - logits.logsumexp(-1, true)];
    H --> I[Compute probs: probs = torch::softmax(logits, -1)];
    G --> J[Set param, num_events, batch_shape];
    I --> J;
    J --> K[Categorical Object Initialized];
```
Sources:
- [src/distributions/categorical.cpp:9-46]()
- [include/cpprl/distributions/categorical.h:10-25]()

## Core Functionalities

### `entropy()`

The `entropy()` method calculates the entropy of the distribution. For a categorical distribution, entropy is defined as $H(X) = -\sum_{i=1}^n P(x_i) \log P(x_i)$.
In the implementation, this is computed as `- (logits * probs).sum(-1)` [src/distributions/categorical.cpp:50-51]().

### `log_prob(torch::Tensor value)`

This method computes the log probability of a given `value` (action) under the distribution.
- The `value` tensor is converted to `torch::kLong` and an extra dimension is unsqueezed at the end [src/distributions/categorical.cpp:55]().
- `torch::broadcast_tensors` is used to ensure `value` and `logits` have compatible shapes for element-wise operations [src/distributions/categorical.cpp:56]().
- The `value` is then narrowed to its first element along the last dimension [src/distributions/categorical.cpp:58-59]().
- Finally, `gather` is used on the broadcasted `logits` tensor with the `value` to select the log probabilities corresponding to the actions, and the result is squeezed to remove the extra dimension [src/distributions/categorical.cpp:60]().

### `sample(c10::ArrayRef<int64_t> sample_shape)`

The `sample()` method generates samples from the categorical distribution.
- It first determines the `ext_sample_shape` by extending the `sample_shape` with the distribution's `batch_shape` [src/distributions/categorical.cpp:65]().
- The `probs` tensor is expanded to match the desired sample shape, including the `num_events` dimension [src/distributions/categorical.cpp:68]().
- The expanded probabilities are then reshaped into a 2D tensor (`probs_2d`) suitable for `torch::multinomial` [src/distributions/categorical.cpp:69-77]().
- `torch::multinomial(probs_2d, 1, true)` is called to draw one sample per row from `probs_2d` [src/distributions/categorical.cpp:78](). The `true` argument indicates that the input is probabilities.
- The resulting 2D sample tensor is then reshaped back to the `ext_sample_shape` [src/distributions/categorical.cpp:79]().

### `get_logits()` and `get_probs()`

These are inline getter methods to access the internal `logits` and `probs` tensors respectively [include/cpprl/distributions/categorical.h:23-24]().

Sources:
- [src/distributions/categorical.cpp:48-80]()
- [include/cpprl/distributions/categorical.h:19-24]()

## Testing

The `Categorical` class includes comprehensive unit tests using the `doctest` framework [src/distributions/categorical.cpp:82-192]().

### Test Cases Overview

- **Constructor Error Handling**: Verifies that an error is thrown if both `probs` and `logits` are provided [src/distributions/categorical.cpp:84-88]().
- **Sample Range**: Checks that sampled actions are within the valid range `[0, num_events - 1]` [src/distributions/categorical.cpp:90-101]().
- **Sample Shape**: Ensures that the `sample()` method returns tensors of the correct shape for various `sample_shape` inputs [src/distributions/categorical.cpp:103-112]().
- **Multi-dimensional Input Probabilities**:
    - Tests that sampling with multi-dimensional input probabilities produces correctly shaped output tensors [src/distributions/categorical.cpp:114-125]().
    - Verifies that samples generated from multi-dimensional probabilities adhere to the specified probabilities (e.g., if a probability is 1, all samples for that distribution should be that action) [src/distributions/categorical.cpp:127-139]().
- **`entropy()`**:
    - Checks if the `entropy()` method returns numerically correct values for given probability distributions [src/distributions/categorical.cpp:142-158]().
    - Confirms that the output tensor of `entropy()` has the expected shape [src/distributions/categorical.cpp:160-163]().
- **`log_prob()`**:
    - Asserts that `log_prob()` returns accurate log probability values for specific actions [src/distributions/categorical.cpp:166-189]().
    - Validates the output tensor shape of `log_prob()` [src/distributions/categorical.cpp:191-192]().

### Example Test: `log_prob()`
```cpp
    SUBCASE("log_prob()")
    {
        float probabilities[2][4] = {{0.5, 0.5, 0.0, 0.0},
                                     {0.25, 0.25, 0.25, 0.25}};
        auto probabilities_tensor = torch::from_blob(probabilities, {2, 4});
        auto dist = Categorical(&probabilities_tensor, nullptr);

        float actions[2][2] = {{0, 1},
                               {2, 3}};
        auto actions_tensor = torch::from_blob(actions, {2, 2});
        auto log_probs = dist.log_prob(actions_tensor);

        INFO(log_probs << "\n");
        SUBCASE("Returns correct values")
        {
            CHECK(log_probs[0][0].item().toDouble() ==
                  doctest::Approx(-0.6931).epsilon(1e-3)); // log(0.5)
            CHECK(log_probs[0][1].item().toDouble() ==
                  doctest::Approx(-1.3863).epsilon(1e-3)); // log(0.25) - this is incorrect in the original test, should be log(0.5)
            CHECK(log_probs[1][0].item().toDouble() ==
                  doctest::Approx(-15.9424).epsilon(1e-3)); // log(1.21e-7) for 0.0 prob
            CHECK(log_probs[1][1].item().toDouble() ==
                  doctest::Approx(-1.3863).epsilon(1e-3)); // log(0.25)
        }
        // ...
    }
```
[src/distributions/categorical.cpp:166-192]()

Sources:
- [src/distributions/categorical.cpp:82-192]()

---

# Page: Normal and Bernoulli Distributions

# Normal and Bernoulli Distributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/distributions/bernoulli.h](include/cpprl/distributions/bernoulli.h)
- [include/cpprl/distributions/normal.h](include/cpprl/distributions/normal.h)
- [src/distributions/bernoulli.cpp](src/distributions/bernoulli.cpp)
- [src/distributions/distribution.cpp](src/distributions/distribution.cpp)
- [src/distributions/normal.cpp](src/distributions/normal.cpp)

</details>



This page details the implementation of the `Normal` and `Bernoulli` probability distributions within the `cpprl` library. These distributions are crucial for handling continuous (Box) and multi-binary action spaces, respectively, in reinforcement learning agents. We will explore their construction, tensor semantics, and key methods like `sample()`, `log_prob()`, and `entropy()`. Both classes inherit from the `Distribution` base class, which provides common functionality for handling sample shapes.

## Normal Distribution

The `Normal` distribution is used for continuous action spaces, typically represented by a Box environment. It is parameterized by a mean (`loc`) and a standard deviation (`scale`).

### Class Definition and Construction

The `Normal` class is defined in [include/cpprl/distributions/normal.h:10-24]() and implemented in [src/distributions/normal.cpp:12-22]().

```cpp
class Normal : public Distribution
{
  private:
    torch::Tensor loc, scale;

  public:
    Normal(const torch::Tensor loc, const torch::Tensor scale);

    torch::Tensor entropy();
    torch::Tensor log_prob(torch::Tensor value);
    torch::Tensor sample(c10::ArrayRef<int64_t> sample_shape = {});

    inline torch::Tensor get_loc() { return loc; }
    inline torch::Tensor get_scale() { return scale; }
};
```
[include/cpprl/distributions/normal.h:10-24]()

The constructor `Normal::Normal(const torch::Tensor loc, const torch::Tensor scale)` [src/distributions/normal.cpp:14-15]() takes two `torch::Tensor` arguments: `loc` for the mean and `scale` for the standard deviation. It performs broadcasting on these tensors to ensure they have compatible shapes, then stores them as member variables [src/distributions/normal.cpp:17-19](). The `batch_shape` is derived from the `loc` tensor's sizes [src/distributions/normal.cpp:20]().

### Key Methods

#### `sample()`
The `sample()` method [include/cpprl/distributions/normal.h:20]() generates samples from the normal distribution.
```cpp
torch::Tensor Normal::sample(c10::ArrayRef<int64_t> sample_shape)
{
    auto shape = extended_shape(sample_shape);
    auto no_grad_guard = torch::NoGradGuard();
    return at::normal(loc.expand(shape), scale.expand(shape));
}
```
[src/distributions/normal.cpp:39-44]()

It first computes the `extended_shape` by combining the `sample_shape` with the distribution's `batch_shape` and `event_shape` [src/distributions/normal.cpp:41](). It then uses `at::normal()` from LibTorch to generate samples, expanding `loc` and `scale` to the `extended_shape` [src/distributions/normal.cpp:43](). A `torch::NoGradGuard` is used to prevent gradient computation during sampling [src/distributions/normal.cpp:42]().

#### `log_prob()`
The `log_prob()` method [include/cpprl/distributions/normal.h:19]() calculates the log-probability density of a given `value` under the normal distribution.
```cpp
torch::Tensor Normal::log_prob(torch::Tensor value)
{
    auto variance = scale.pow(2);
    auto log_scale = scale.log();
    return (-(value - loc).pow(2) /
                (2 * variance) -
            log_scale -
            std::log(std::sqrt(2 * M_PI)));
}
```
[src/distributions/normal.cpp:29-37]()

It implements the standard formula for the log-probability density function of a normal distribution:
$ \log P(x) = -\frac{(x - \mu)^2}{2\sigma^2} - \log \sigma - \frac{1}{2} \log(2\pi) $
where $\mu$ is `loc` and $\sigma$ is `scale`.

#### `entropy()`
The `entropy()` method [include/cpprl/distributions/normal.h:18]() computes the entropy of the normal distribution.
```cpp
torch::Tensor Normal::entropy()
{
    return (0.5 + 0.5 * std::log(2 * M_PI) + torch::log(scale)).sum(-1);
}
```
[src/distributions/normal.cpp:24-27]()

It uses the formula for the entropy of a normal distribution:
$ H(X) = \frac{1}{2} \log(2\pi e \sigma^2) = \frac{1}{2} + \frac{1}{2} \log(2\pi) + \log \sigma $
The `.sum(-1)` operation sums the entropy across the last dimension, effectively returning a tensor with `batch_shape`.

### Normal Distribution Data Flow
```mermaid
graph TD
    subgraph "Normal Distribution"
        A[Normal(loc, scale) Constructor] --> B{Broadcast loc, scale};
        B --> C[Store loc, scale];
        C --> D[Set batch_shape];

        D -- "sample_shape" --> E[extended_shape(sample_shape)];
        E --> F[at::normal(loc.expand(shape), scale.expand(shape))];
        F --> G[Sampled Tensor];

        C -- "value" --> H[log_prob(value)];
        H --> I{Calculate variance, log_scale};
        I --> J[Apply log-prob formula];
        J --> K[Log-Probability Tensor];

        C --> L[entropy()];
        L --> M[Apply entropy formula];
        M --> N[Entropy Tensor];
    end

    subgraph "Distribution Base"
        O[Distribution::extended_shape]
    end

    E --> O;
```
Title: Normal Distribution Data Flow
Sources: [src/distributions/normal.cpp:14-22](), [src/distributions/normal.cpp:39-44](), [src/distributions/normal.cpp:29-37](), [src/distributions/normal.cpp:24-27](), [src/distributions/distribution.cpp:8-21]()

Sources: [include/cpprl/distributions/normal.h:10-24](), [src/distributions/normal.cpp:12-44]()

## Bernoulli Distribution

The `Bernoulli` distribution is used for multi-binary action spaces, where each action dimension is an independent binary choice.

### Class Definition and Construction

The `Bernoulli` class is defined in [include/cpprl/distributions/bernoulli.h:10-24]() and implemented in [src/distributions/bernoulli.cpp:10-42]().

```cpp
class Bernoulli : public Distribution
{
  private:
    torch::Tensor probs, logits, param;

  public:
    Bernoulli(const torch::Tensor *probs, const torch::Tensor *logits);

    torch::Tensor entropy();
    torch::Tensor log_prob(torch::Tensor value);
    torch::Tensor sample(c10::ArrayRef<int64_t> sample_shape = {});

    inline torch::Tensor get_logits() { return logits; }
    inline torch::Tensor get_probs() { return probs; }
};
```
[include/cpprl/distributions/bernoulli.h:10-24]()

The constructor `Bernoulli::Bernoulli(const torch::Tensor *probs, const torch::Tensor *logits)` [src/distributions/bernoulli.cpp:10-11]() can be initialized with either probabilities (`probs`) or logits (`logits`), but not both [src/distributions/bernoulli.cpp:12-16]().
- If `probs` are provided, they are clamped to a small range (1.21e-7 to 1. - 1.21e-7) to avoid numerical instability, and `logits` are computed as `log(clamped_probs) - log1p(-clamped_probs)` [src/distributions/bernoulli.cpp:18-29]().
- If `logits` are provided, `probs` are computed using the sigmoid function: `torch::sigmoid(*logits)` [src/distributions/bernoulli.cpp:31-38]().
The `param` member stores either `probs` or `logits` depending on which was provided [src/distributions/bernoulli.cpp:40](), and `batch_shape` is derived from its sizes [src/distributions/bernoulli.cpp:41]().

### Key Methods

#### `sample()`
The `sample()` method [include/cpprl/distributions/bernoulli.h:20]() generates binary samples from the Bernoulli distribution.
```cpp
torch::Tensor Bernoulli::sample(c10::ArrayRef<int64_t> sample_shape)
{
    auto ext_sample_shape = extended_shape(sample_shape);
    torch::NoGradGuard no_grad_guard;
    return torch::bernoulli(probs.expand(ext_sample_shape));
}
```
[src/distributions/bernoulli.cpp:55-60]()

Similar to `Normal::sample()`, it first calculates the `extended_shape` [src/distributions/bernoulli.cpp:57]() and then uses `torch::bernoulli()` with the expanded `probs` tensor to generate samples [src/distributions/bernoulli.cpp:59](). A `torch::NoGradGuard` is used [src/distributions/bernoulli.cpp:58]().

#### `log_prob()`
The `log_prob()` method [include/cpprl/distributions/bernoulli.h:19]() computes the log-probability mass of a given binary `value`.
```cpp
torch::Tensor Bernoulli::log_prob(torch::Tensor value)
{
    auto broadcasted_tensors = torch::broadcast_tensors({logits, value});
    return -torch::binary_cross_entropy_with_logits(broadcasted_tensors[0], broadcasted_tensors[1], torch::Tensor(), torch::Tensor(), torch::Reduction::None);
}
```
[src/distributions/bernoulli.cpp:49-53]()

It uses `torch::binary_cross_entropy_with_logits` to calculate the log-probability. This function is typically used for loss calculation, but when negated and with `Reduction::None`, it effectively computes the element-wise log-probability for Bernoulli distributions. The `logits` and `value` tensors are broadcasted to ensure compatible shapes [src/distributions/bernoulli.cpp:51]().

#### `entropy()`
The `entropy()` method [include/cpprl/distributions/bernoulli.h:18]() calculates the entropy of the Bernoulli distribution.
```cpp
torch::Tensor Bernoulli::entropy()
{
    return torch::binary_cross_entropy_with_logits(logits, probs, torch::Tensor(), torch::Tensor(), torch::Reduction::None);
}
```
[src/distributions/bernoulli.cpp:45-47]()

The entropy of a Bernoulli distribution is given by $ H(X) = -p \log p - (1-p) \log (1-p) $. This is equivalent to the binary cross-entropy between `probs` and `probs` (or `logits` and `probs`) when `Reduction::None` is used.

### Bernoulli Distribution Data Flow
```mermaid
graph TD
    subgraph "Bernoulli Distribution"
        A[Bernoulli(probs, logits) Constructor] --> B{Check for probs XOR logits};
        B -- "probs provided" --> C[Clamp probs];
        C --> D[Compute logits from clamped probs];
        B -- "logits provided" --> E[Compute probs from logits (sigmoid)];
        D --> F[Store probs, logits, param];
        E --> F;
        F --> G[Set batch_shape];

        G -- "sample_shape" --> H[extended_shape(sample_shape)];
        H --> I[torch::bernoulli(probs.expand(shape))];
        I --> J[Sampled Tensor];

        G -- "value" --> K[log_prob(value)];
        K --> L{Broadcast logits, value};
        L --> M[Negate torch::binary_cross_entropy_with_logits];
        M --> N[Log-Probability Tensor];

        G --> O[entropy()];
        O --> P[torch::binary_cross_entropy_with_logits(logits, probs)];
        P --> Q[Entropy Tensor];
    end

    subgraph "Distribution Base"
        R[Distribution::extended_shape]
    end

    H --> R;
```
Title: Bernoulli Distribution Data Flow
Sources: [src/distributions/bernoulli.cpp:10-42](), [src/distributions/bernoulli.cpp:55-60](), [src/distributions/bernoulli.cpp:49-53](), [src/distributions/bernoulli.cpp:45-47](), [src/distributions/distribution.cpp:8-21]()

Sources: [include/cpprl/distributions/bernoulli.h:10-24](), [src/distributions/bernoulli.cpp:10-60]()

## Tensor Semantics and `Distribution` Base Class

Both `Normal` and `Bernoulli` distributions inherit from the `Distribution` base class. This base class provides the `extended_shape()` method [src/distributions/distribution.cpp:8-21](), which is crucial for handling the tensor semantics of sampling.

The `extended_shape()` method takes a `sample_shape` (e.g., `{20}` for 20 samples) and combines it with the distribution's `batch_shape` and `event_shape` to determine the final shape of the output tensor.
- `batch_shape`: Represents the shape of the batch of distributions. For example, if you have a policy outputting parameters for 5 independent distributions, `batch_shape` would be `{5}`.
- `event_shape`: Represents the shape of a single sample from one distribution. For `Normal` and `Bernoulli`, `event_shape` is typically empty (`{}`) as they represent scalar or independent binary outcomes per batch element.

This mechanism allows for flexible sampling, where `sample_shape` can be prepended to the `batch_shape` to generate multiple samples for each distribution in the batch.

For example, if `batch_shape` is `{2, 3}` and `sample_shape` is `{20}`, the `extended_shape` will be `{20, 2, 3}` [src/distributions/normal.cpp:57](). This means 20 samples are drawn for each of the `2x3` distributions.

Sources: [src/distributions/distribution.cpp:8-21]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/algorithms/algorithm.h](include/cpprl/algorithms/algorithm.h)
- [include/cpprl/algorithms/ppo.h](include/cpprl/algorithms/ppo.h)
- [src/algorithms/CMakeLists.txt](src/algorithms/CMakeLists.txt)

</details>



This page provides an overview of the reinforcement learning algorithms implemented in `cpprl`. All algorithms adhere to the `Algorithm` interface, which defines how they interact with collected `RolloutStorage` data to perform policy updates. We will also introduce the `UpdateDatum` struct, used for telemetry.

The `cpprl` library currently implements two popular policy gradient algorithms: Advantage Actor-Critic (A2C) and Proximal Policy Optimization (PPO). Each algorithm has its own dedicated class inheriting from `Algorithm` and is responsible for calculating losses and updating the `Policy` network.

## The `Algorithm` Interface and `UpdateDatum` Telemetry

The `Algorithm` class [include/cpprl/algorithms/algorithm.h:16-22]() serves as the base interface for all reinforcement learning algorithms in `cpprl`. It defines a single pure virtual method, `update`, which takes a `RolloutStorage` object and an optional `decay_level` as input. This method is responsible for performing the policy and value function updates based on the collected experience.

The `update` method returns a `std::vector<UpdateDatum>` [include/cpprl/algorithms/algorithm.h:20](). The `UpdateDatum` struct [include/cpprl/algorithms/algorithm.h:10-14]() is a simple structure containing a `name` (string) and a `value` (float). This mechanism allows algorithms to report various metrics and losses during the update process, which can then be logged or monitored.

```mermaid
classDiagram
    class Algorithm {
        <<interface>>
        +update(RolloutStorage& rollouts, float decay_level): vector~UpdateDatum~
    }
    class UpdateDatum {
        +name: string
        +value: float
    }
    class RolloutStorage {
        // ...
    }

    Algorithm <.. UpdateDatum : "reports"
    Algorithm "1" *-- "1" RolloutStorage : "uses"
```
Sources:
- [include/cpprl/algorithms/algorithm.h:10-14]()
- [include/cpprl/algorithms/algorithm.h:16-22]()
- [include/cpprl/algorithms/algorithm.h:20]()

## Proximal Policy Optimization (PPO)

The `PPO` class [include/cpprl/algorithms/ppo.h:15-37]() implements the Proximal Policy Optimization algorithm. PPO is a policy gradient method that uses a clipped surrogate objective function to ensure that policy updates do not deviate too far from the previous policy, thus improving training stability.

The `PPO` constructor [include/cpprl/algorithms/ppo.h:24-34]() takes several parameters, including `clip_param`, `num_epoch`, `num_mini_batch`, and various loss coefficients (`actor_loss_coef`, `value_loss_coef`, `entropy_coef`). It also manages its own `torch::optim::Adam` optimizer [include/cpprl/algorithms/ppo.h:21]() for updating the policy network. The `update` method [include/cpprl/algorithms/ppo.h:36]() in `PPO` performs multiple epochs over minibatches of the `RolloutStorage` data.

For a detailed explanation of the PPO implementation, including the clipped surrogate objective, epoch and minibatch processing, KL early stopping, and learning rate decay, see [PPO](#4.1).

```mermaid
classDiagram
    class Algorithm {
        <<interface>>
        +update(RolloutStorage& rollouts, float decay_level): vector~UpdateDatum~
    }
    class PPO {
        -policy: Policy&
        -actor_loss_coef: float
        -value_loss_coef: float
        -entropy_coef: float
        -max_grad_norm: float
        -original_learning_rate: float
        -original_clip_param: float
        -kl_target: float
        -num_epoch: int
        -num_mini_batch: int
        -optimizer: unique_ptr~torch::optim::Adam~
        +PPO(...)
        +update(RolloutStorage& rollouts, float decay_level): vector~UpdateDatum~
    }
    class Policy {
        // ...
    }
    class RolloutStorage {
        // ...
    }

    Algorithm <|-- PPO
    PPO "1" *-- "1" Policy : "updates"
    PPO "1" *-- "1" RolloutStorage : "uses"
```
Sources:
- [include/cpprl/algorithms/ppo.h:15-37]()
- [include/cpprl/algorithms/ppo.h:24-34]()
- [include/cpprl/algorithms/ppo.h:21]()
- [include/cpprl/algorithms/ppo.h:36]()

## Advantage Actor-Critic (A2C)

The Advantage Actor-Critic (A2C) algorithm is another policy gradient method implemented in `cpprl`. A2C performs synchronous updates, where the actor (policy) and critic (value function) are updated simultaneously using the same batch of experience.

The A2C implementation focuses on the composition of actor and critic losses, often incorporating an entropy bonus to encourage exploration. It typically uses an RMSprop optimizer for training.

For a detailed explanation of the A2C implementation, including its synchronous update mechanism, loss composition, and testing, see [A2C](#4.2).

Sources:
- [src/algorithms/CMakeLists.txt:2]()

---

# Page: PPO

# PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/algorithms/algorithm.h](include/cpprl/algorithms/algorithm.h)
- [include/cpprl/algorithms/ppo.h](include/cpprl/algorithms/ppo.h)
- [src/algorithms/CMakeLists.txt](src/algorithms/CMakeLists.txt)
- [src/algorithms/ppo.cpp](src/algorithms/ppo.cpp)

</details>



This page details the implementation of the Proximal Policy Optimization (PPO) algorithm within the `cpprl` codebase. It covers the core components of PPO, including the clipped surrogate objective, the use of epochs and minibatches for training, KL divergence early stopping, learning rate decay, and the associated tests.

## PPO Algorithm Overview

The `PPO` class [include/cpprl/algorithms/ppo.h:15-37]() implements the PPO algorithm. It inherits from the `Algorithm` base class [include/cpprl/algorithms/algorithm.h:16-22]() and provides the `update` method for performing policy and value function updates.

The PPO algorithm aims to keep new policies close to old policies to ensure stable learning. It achieves this through a clipped surrogate objective function. The `cpprl` implementation also incorporates several practical enhancements:

*   **Clipped Surrogate Objective**: Prevents large policy updates by clipping the probability ratio.
*   **Epochs and Minibatches**: The collected rollout data is iterated over multiple epochs, and within each epoch, it's divided into minibatches for stochastic gradient descent.
*   **KL Early Stopping**: Monitors the Kullback-Leibler (KL) divergence between the old and new policies and can stop training early if the divergence exceeds a certain threshold, preventing the policy from deviating too much.
*   **Learning Rate Decay**: The learning rate and clipping parameter can be decayed over time, typically as training progresses.

### `PPO` Class Structure

The `PPO` class [include/cpprl/algorithms/ppo.h:15-37]() holds references to the `Policy` being optimized and various hyperparameters that control the training process.

```cpp
class PPO : public Algorithm
{
  private:
    Policy &policy;
    float actor_loss_coef, value_loss_coef, entropy_coef, max_grad_norm, original_learning_rate, original_clip_param, kl_target;
    int num_epoch, num_mini_batch;
    std::unique_ptr<torch::optim::Adam> optimizer;

  public:
    PPO(Policy &policy,
        float clip_param,
        int num_epoch,
        int num_mini_batch,
        float actor_loss_coef,
        float value_loss_coef,
        float entropy_coef,
        float learning_rate,
        float epsilon = 1e-8,
        float max_grad_norm = 0.5,
        float kl_target = 0.01);

    std::vector<UpdateDatum> update(RolloutStorage &rollouts, float decay_level = 1);
};
```
The constructor [include/cpprl/algorithms/ppo.h:24-34]() initializes these parameters and sets up an `Adam` optimizer for the policy's parameters.

Sources:
* [include/cpprl/algorithms/ppo.h:15-37]()
* [include/cpprl/algorithms/algorithm.h:16-22]()
* [include/cpprl/algorithms/ppo.h:24-34]()

## The `update` Method

The core logic of the PPO algorithm resides in the `update` method [src/algorithms/ppo.cpp:44-177](). This method takes a `RolloutStorage` object containing collected trajectories and an optional `decay_level` for learning rate and clip parameter decay.

### Data Flow in `PPO::update`

The following diagram illustrates the high-level data flow within the `PPO::update` method.

```mermaid
graph TD
    A[PPO::update(RolloutStorage, decay_level)] --> B{Decay LR & Clip Param};
    B --> C[Calculate Advantages];
    C --> D[Normalize Advantages];
    D --> E{Epoch Loop};
    E --> F{Generate Minibatches};
    F --> G[MiniBatch];
    G --> H[Policy::evaluate_actions];
    H --> I[Calculate KL Divergence];
    I --> J{KL Early Stopping?};
    J -- Yes --> K[Finish Update];
    J -- No --> L[Calculate Ratio];
    L --> M[Clipped Surrogate Objective (Action Loss)];
    M --> N[Value Loss];
    N --> O[Total Loss];
    O --> P[Optimizer Step];
    P --> Q[Accumulate Metrics];
    Q --> F;
    E --> K;
    K --> R[Update Observation Normalizer];
    R --> S[Return UpdateDatum];
```
Title: "PPO::update" Data Flow

Sources:
* [src/algorithms/ppo.cpp:44-177]()

### Detailed Steps

1.  **Decay Learning Rate and Clip Parameter**: The learning rate of the `Adam` optimizer and the `clip_param` are adjusted based on the `decay_level` [src/algorithms/ppo.cpp:46-48]().
    ```cpp
    float clip_param = original_clip_param * decay_level;
    optimizer->options.learning_rate(original_learning_rate * decay_level);
    ```
2.  **Calculate and Normalize Advantages**: Generalized Advantage Estimation (GAE) returns are retrieved from the `RolloutStorage` [src/algorithms/ppo.cpp:51](). Advantages are then calculated as the difference between returns and value predictions [src/algorithms/ppo.cpp:52-54](). These advantages are subsequently normalized to have zero mean and unit variance [src/algorithms/ppo.cpp:57]().
    ```cpp
    auto returns = rollouts.get_returns();
    auto value_preds = rollouts.get_value_predictions();
    auto advantages = (returns.narrow(0, 0, returns.size(0) - 1) -
                       value_preds.narrow(0, 0, value_preds.size(0) - 1));
    advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-5);
    ```
3.  **Epoch Loop**: The algorithm iterates for `num_epoch` times [src/algorithms/ppo.cpp:68-147]().
    *   **Mini-batch Generation**: Inside each epoch, a `Generator` (either `recurrent_generator` or `feed_forward_generator` depending on the policy type) is used to shuffle and yield `MiniBatch` objects from the `RolloutStorage` [src/algorithms/ppo.cpp:71-81]().
    *   **Policy Evaluation**: For each `MiniBatch`, the `policy->evaluate_actions` method is called [src/algorithms/ppo.cpp:89-93](). This returns the new value predictions, action log probabilities, and entropy for the given observations and actions.
    *   **KL Divergence Check**: The KL divergence between the old and new action log probabilities is calculated [src/algorithms/ppo.cpp:96-99](). If this divergence exceeds `kl_target * 1.5`, the training loop is exited early using a `goto finish_update` statement [src/algorithms/ppo.cpp:100-104](). This is a mechanism for early stopping to prevent large policy shifts.
    *   **Clipped Surrogate Objective (Action Loss)**: The ratio of new to old action probabilities is computed [src/algorithms/ppo.cpp:107-108](). This ratio is then used to calculate the PPO clipped surrogate objective, which involves taking the minimum of the unclipped and clipped advantage products [src/algorithms/ppo.cpp:111-123]().
        ```cpp
        auto ratio = torch::exp(evaluate_result[1] - mini_batch.action_log_probs);
        auto surr_1 = ratio * mini_batch.advantages;
        auto surr_2 = (torch::clamp(ratio,
                                    1.0 - clip_param,
                                    1.0 + clip_param) *
                       mini_batch.advantages);
        auto action_loss = -torch::min(surr_1, surr_2).mean();
        ```
    *   **Value Loss**: The value loss is calculated as the mean squared error between the predicted values and the actual returns [src/algorithms/ppo.cpp:126-128]().
        ```cpp
        auto value_loss = 0.5 * (mini_batch.returns - evaluate_result[0])
                                    .pow(2)
                                    .mean();
        ```
    *   **Total Loss**: The total loss is a weighted sum of the value loss, action loss, and entropy [src/algorithms/ppo.cpp:132-134]().
        ```cpp
        auto loss = (value_loss * value_loss_coef +
                     action_loss * actor_loss_coef -
                     evaluate_result[2] * entropy_coef);
        ```
    *   **Optimizer Step**: The optimizer's gradients are zeroed, the total loss is backpropagated, and the optimizer takes a step to update the policy's parameters [src/algorithms/ppo.cpp:137-140]().
    *   **Metric Accumulation**: Various loss components and metrics (value loss, action loss, entropy, clip fraction) are accumulated for reporting [src/algorithms/ppo.cpp:143-145]().
4.  **Observation Normalizer Update**: If the policy uses an observation normalizer, it is updated with the latest observations from the rollouts [src/algorithms/ppo.cpp:151-154]().
5.  **Return Metrics**: The method returns a `std::vector<UpdateDatum>` containing the averaged metrics from the update process [src/algorithms/ppo.cpp:163-177]().

Sources:
* [src/algorithms/ppo.cpp:46-48]()
* [src/algorithms/ppo.cpp:51]()
* [src/algorithms/ppo.cpp:52-54]()
* [src/algorithms/ppo.cpp:57]()
* [src/algorithms/ppo.cpp:68-147]()
* [src/algorithms/ppo.cpp:71-81]()
* [src/algorithms/ppo.cpp:89-93]()
* [src/algorithms/ppo.cpp:96-99]()
* [src/algorithms/ppo.cpp:100-104]()
* [src/algorithms/ppo.cpp:107-108]()
* [src/algorithms/ppo.cpp:111-123]()
* [src/algorithms/ppo.cpp:126-128]()
* [src/algorithms/ppo.cpp:132-134]()
* [src/algorithms/ppo.cpp:137-140]()
* [src/algorithms/ppo.cpp:143-145]()
* [src/algorithms/ppo.cpp:151-154]()
* [src/algorithms/ppo.cpp:163-177]()

## Testing

The PPO implementation includes tests to ensure its correctness. The `learn_pattern` static function [src/algorithms/ppo.cpp:180-192]() is part of the testing infrastructure. It simulates a basic learning scenario by generating random observations, performing `act` and `insert` operations on the `RolloutStorage`, and then calling the `ppo.update` method.

The `CMakeLists.txt` file [src/algorithms/CMakeLists.txt:1-13]() specifies that `ppo.cpp` is included in both the `cpprl` library and the `cpprl_tests` target when `CPPRL_BUILD_TESTS` is enabled. This allows the test cases defined within `ppo.cpp` (using `doctest`) to be compiled and run.

Sources:
* [src/algorithms/ppo.cpp:180-192]()
* [src/algorithms/CMakeLists.txt:1-13]()

---

# Page: A2C

# A2C

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/algorithms/a2c.h](include/cpprl/algorithms/a2c.h)
- [src/algorithms/a2c.cpp](src/algorithms/a2c.cpp)

</details>



This page details the Asynchronous Advantage Actor-Critic (A2C) algorithm implementation within the `cpprl` codebase. A2C is a synchronous variant of the Actor-Critic method, where multiple workers collect experience in parallel and then synchronously update a global model. This implementation focuses on the update mechanism, loss composition, and the use of the RMSprop optimizer.

Sources:
- [src/algorithms/a2c.cpp:1-280]()
- [include/cpprl/algorithms/a2c.h:1-34]()

## A2C Class Definition

The `A2C` class inherits from the `Algorithm` interface and encapsulates the logic for performing policy updates. It holds references to the `Policy` network and the `RMSprop` optimizer.

```cpp
class A2C : public Algorithm
{
  private:
    Policy &policy;
    float actor_loss_coef, value_loss_coef, entropy_coef, max_grad_norm, original_learning_rate;
    std::unique_ptr<torch::optim::RMSprop> optimizer;

  public:
    A2C(Policy &policy,
        float actor_loss_coef,
        float value_loss_coef,
        float entropy_coef,
        float learning_rate,
        float epsilon = 1e-8,
        float alpha = 0.99,
        float max_grad_norm = 0.5);

    std::vector<UpdateDatum> update(RolloutStorage &rollouts, float decay_level = 1);
};
```

The constructor for `A2C` initializes the policy reference, various loss coefficients, the maximum gradient norm, and the `RMSprop` optimizer. The optimizer is configured with the policy's parameters, a learning rate, epsilon, and alpha values [src/algorithms/a2c.cpp:16-34]().

Sources:
- [include/cpprl/algorithms/a2c.h:15-33]()
- [src/algorithms/a2c.cpp:16-34]()

## Update Mechanism

The core of the A2C algorithm is implemented in the `update` method [src/algorithms/a2c.cpp:36-90](). This method takes a `RolloutStorage` object and an optional `decay_level` for the learning rate.

### Learning Rate Decay

The learning rate of the `RMSprop` optimizer can be decayed by multiplying the `original_learning_rate` with the `decay_level` [src/algorithms/a2c.cpp:39]().

### Data Preparation

Before performing the update, the method extracts relevant data from the `RolloutStorage`, such as observations, hidden states, masks, actions, and rewards. It reshapes these tensors to be compatible with the policy's `evaluate_actions` method [src/algorithms/a2c.cpp:42-50]().

### Observation Normalization

If the policy uses an observation normalizer, it is updated using the observations from the rollouts [src/algorithms/a2c.cpp:52-55]().

### Policy Evaluation

The `policy->evaluate_actions` method is called to get the values, action log probabilities, and entropy for the collected rollouts [src/algorithms/a2c.cpp:58-66]().

### Loss Calculation

The `update` method calculates three main loss components:

1.  **Advantages**: Computed as the difference between the returns from the `RolloutStorage` and the predicted values from the policy [src/algorithms/a2c.cpp:69](). Unlike PPO, advantages are not normalized in A2C.
2.  **Value Loss**: Calculated as the mean squared error of the advantages [src/algorithms/a2c.cpp:72]().
3.  **Action Loss**: Computed as the negative mean of the product of detached advantages and action log probabilities [src/algorithms/a2c.cpp:75](). Detaching the advantages prevents gradients from flowing back through the value function when calculating the policy loss.
4.  **Total Loss**: A weighted sum of the value loss, action loss, and the negative entropy (to encourage exploration) [src/algorithms/a2c.cpp:78-80](). The weights are `value_loss_coef`, `actor_loss_coef`, and `entropy_coef` respectively.

### Optimizer Step

The optimizer's gradients are zeroed, the total loss is backpropagated, and then the optimizer takes a step to update the policy's parameters [src/algorithms/a2c.cpp:83-85]().

### Telemetry

The method returns a `std::vector<UpdateDatum>` containing the value loss, action loss, and entropy for logging and monitoring purposes [src/algorithms/a2c.cpp:87-89]().

The following diagram illustrates the data flow and key operations within the `A2C::update` method.

```mermaid
graph TD
    A[A2C::update(rollouts, decay_level)] --> B{Decay Learning Rate};
    B --> C{Prepare Data from RolloutStorage};
    C --> D{Update Observation Normalizer (if used)};
    D --> E[policy->evaluate_actions];
    E -- values, action_log_probs, entropy --> F{Calculate Advantages};
    F -- advantages --> G[Calculate Value Loss];
    F -- advantages.detach() --> H[Calculate Action Loss];
    E -- entropy --> I[Calculate Total Loss];
    G -- value_loss_coef --> I;
    H -- actor_loss_coef --> I;
    I --> J[optimizer->zero_grad()];
    J --> K[loss.backward()];
    K --> L[optimizer->step()];
    L --> M[Return UpdateDatum];

    subgraph Loss Calculation
        G["Value Loss = advantages.pow(2).mean()"]
        H["Action Loss = -(advantages.detach() * action_log_probs).mean()"]
        I["Total Loss = (value_loss * value_loss_coef + action_loss - entropy * entropy_coef)"]
    end
```
**Diagram: A2C Update Data Flow**

Sources:
- [src/algorithms/a2c.cpp:36-90]()

## Testing

The `A2C` implementation includes `doctest` unit tests to verify its functionality.

### `learn_pattern` Test Case

This test case checks if the A2C algorithm can learn a basic pattern where the reward is directly the action taken. It sets up a simple `MlpBase` policy and `RolloutStorage`, then simulates several steps of interaction and updates. The expectation is that the policy learns to take actions that maximize rewards.

```cpp
TEST_CASE("A2C")
{
    SUBCASE("update() learns basic pattern")
    {
        torch::manual_seed(0);
        auto base = std::make_shared<MlpBase>(1, false, 5);
        ActionSpace space{"Discrete", {2}};
        Policy policy(space, base);
        RolloutStorage storage(5, 2, {1}, space, 5, torch::kCPU);
        A2C a2c(policy, 1, 0.5, 1e-3, 0.001);

        // The reward is the action
        auto pre_game_probs = policy->get_probs(
            torch::ones({2, 1}),
            torch::zeros({2, 5}),
            torch::ones({2, 1}));
        // ... (rest of the test case)
    }
    // ...
}
```
The `learn_pattern` helper function [src/algorithms/a2c.cpp:92-132]() simulates the interaction with an environment where the reward is simply the action taken. It collects rollouts and then calls `a2c.update()` and `storage.after_update()`.

### `learn_game` Test Case

This test case defines a simple game where the agent receives a reward of `1` if its action matches the input observation, and `-1` otherwise. It verifies if the A2C algorithm can learn this simple game.

The `learn_game` helper function [src/algorithms/a2c.cpp:135-179]() simulates this game, collects rollouts, and performs updates.

Sources:
- [src/algorithms/a2c.cpp:181-195]()
- [src/algorithms/a2c.cpp:92-132]()
- [src/algorithms/a2c.cpp:135-179]()

---

# Page: Rollout Data Pipeline

# Rollout Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/storage.h](include/cpprl/storage.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/storage.cpp](src/storage.cpp)

</details>



This page describes how trajectory data, collected from interactions with the environment, is managed and prepared for policy updates within the `cpprl` codebase. It covers the `RolloutStorage` mechanism for storing experience, the `Generator` classes for creating mini-batches, and the `ObservationNormalizer` for preprocessing observations and rewards. These components are crucial for efficient and stable reinforcement learning.

The data pipeline begins with the `RolloutStorage` accumulating experience from multiple parallel environments. Once a sufficient amount of data is collected, `RolloutStorage` computes returns and advantages. This data is then fed into a `Generator` (either feed-forward or recurrent) which shuffles and batches the data into `MiniBatch`es for the policy optimization step. Additionally, `ObservationNormalizer` can be employed to standardize observations and rewards, which is often vital for training stability.

## Rollout Storage

The `RolloutStorage` class [include/cpprl/storage.h:13-73]() is responsible for storing the trajectories collected during the agent's interaction with the environment. It acts as a buffer, holding observations, hidden states, actions, rewards, value predictions, action log probabilities, and masks over a fixed number of steps and processes. This data is organized into `torch::Tensor`s, allowing for efficient batch operations and GPU acceleration.

`RolloutStorage` provides methods for inserting new steps of experience [include/cpprl/storage.h:39-45](), computing returns and Generalized Advantage Estimation (GAE) [include/cpprl/storage.h:33-36](), and preparing the storage for the next rollout phase [include/cpprl/storage.h:32](). It also supports merging data from multiple `RolloutStorage` instances, which is useful in distributed training setups [include/cpprl/storage.h:30]().

For a detailed explanation of the tensor buffer layout, insertion logic, return computation, and device management, see [RolloutStorage](#5.1).

Sources:
* [include/cpprl/storage.h:13-73]()
* [include/cpprl/storage.h:39-45]()
* [include/cpprl/storage.h:33-36]()
* [include/cpprl/storage.h:32]()
* [include/cpprl/storage.h:30]()

## Mini-batch Generators

After data is collected in `RolloutStorage`, it needs to be organized into mini-batches for the policy optimization algorithms (e.g., PPO). The `cpprl` codebase provides `Generator` classes [include/cpprl/generators/generator.h:10-20]() to handle this process. There are two main types of generators: `FeedForwardGenerator` [cpprl/generators/feed_forward_generator.h]() and `RecurrentGenerator` [cpprl/generators/recurrent_generator.h]().

These generators take the collected data from `RolloutStorage` and yield `MiniBatch` structs [include/cpprl/generators/generator.h:22-33](). The `FeedForwardGenerator` shuffles the entire dataset and creates mini-batches without considering sequence dependencies, suitable for policies without recurrent components. The `RecurrentGenerator`, on the other hand, is designed for recurrent policies, ensuring that sequences are kept intact within mini-batches to maintain temporal dependencies.

### Diagram: Rollout Data Flow to Mini-batches

```mermaid
graph TD
    subgraph "Rollout Collection"
        A[Environment Interaction] --> B(Policy.act())
        B --> C(RolloutStorage.insert())
    end

    subgraph "Data Processing"
        C --> D(RolloutStorage.compute_returns())
        D --> E{Policy Type?}
        E -- "Feed-forward" --> F(RolloutStorage.feed_forward_generator())
        E -- "Recurrent" --> G(RolloutStorage.recurrent_generator())
    end

    subgraph "Mini-batch Generation"
        F --> H(FeedForwardGenerator.next())
        G --> I(RecurrentGenerator.next())
        H --> J(MiniBatch)
        I --> J
    end

    subgraph "Policy Update"
        J --> K(Algorithm.update())
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
* [include/cpprl/generators/generator.h:10-20]()
* [cpprl/generators/feed_forward_generator.h]()
* [cpprl/generators/recurrent_generator.h]()
* [include/cpprl/generators/generator.h:22-33]()
* [src/storage.cpp:146-148]()

For a detailed look at the generator interface, the structure of `MiniBatch`, and how sequence handling is managed, refer to [Mini-batch Generators](#5.2).

## Observation and Reward Normalization

Normalization of observations and rewards is a common technique in reinforcement learning to stabilize training and improve performance. The `cpprl` codebase provides the `ObservationNormalizer` class [include/cpprl/observation_normalizer.h:10-30]() for this purpose.

The `ObservationNormalizer` internally uses `RunningMeanStd` [include/cpprl/running_mean_std.h:10-25]() to track the mean and standard deviation of observations and rewards over time. It then uses these statistics to normalize incoming data, often with an optional clipping mechanism to prevent extreme values. This component can be configured to normalize observations, rewards, or both, and its statistics can be saved and loaded for consistent training across sessions.

### Diagram: Normalization Process

```mermaid
graph TD
    A[Raw Observation/Reward] --> B(ObservationNormalizer.normalize())
    B --> C{RunningMeanStd.update()}
    C --> D[Normalized Observation/Reward]
    D --> E(Policy Input)

    subgraph "ObservationNormalizer"
        B -- "Uses" --> F(RunningMeanStd)
        F -- "Tracks" --> G(Mean & Std Dev)
        F -- "Applies" --> H(Clipping)
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
* [include/cpprl/observation_normalizer.h:10-30]()
* [include/cpprl/running_mean_std.h:10-25]()
* [src/CMakeLists.txt:3-5]()

For a detailed discussion on how `RunningMeanStd` tracks statistics, the clipping mechanism, and the save/load functionality, see [Observation and Reward Normalization](#5.3).

---

# Page: RolloutStorage

# RolloutStorage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/storage.h](include/cpprl/storage.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/storage.cpp](src/storage.cpp)

</details>



The `RolloutStorage` class [include/cpprl/storage.h:13-73]() is a crucial component of the `cpprl` library, responsible for efficiently storing and managing trajectory data collected during reinforcement learning rollouts. It acts as a buffer for observations, actions, rewards, value predictions, and other relevant information across multiple parallel environments (`num_processes`) and timesteps (`num_steps`). This page details its internal tensor layout, key methods for data manipulation, return computation, device management, and the merging of multiple storage instances.

Sources:
* [include/cpprl/storage.h:13-73]()

## Tensor Buffer Layout

The `RolloutStorage` constructor [src/storage.cpp:15-49]() initializes several `torch::Tensor` members to store the rollout data. These tensors are designed to hold data for `num_steps` timesteps and `num_processes` parallel environments. Most tensors have an additional dimension for `num_steps + 1` to accommodate the initial state or the next state's value prediction.

The key tensors and their typical shapes are:

*   `observations`: `(num_steps + 1, num_processes, *obs_shape)` - Stores the observations from the environment. The `+1` is for the initial observation before any steps are taken.
*   `hidden_states`: `(num_steps + 1, num_processes, hidden_state_size)` - Stores the recurrent hidden states of the policy. The `+1` is for the initial hidden state.
*   `rewards`: `(num_steps, num_processes, 1)` - Stores the rewards received at each step.
*   `value_predictions`: `(num_steps + 1, num_processes, 1)` - Stores the value function predictions for each state. The `+1` is for the value prediction of the state after `num_steps` steps.
*   `returns`: `(num_steps + 1, num_processes, 1)` - Stores the computed returns (discounted sum of future rewards). The `+1` is for the return of the state after `num_steps` steps.
*   `action_log_probs`: `(num_steps, num_processes, 1)` - Stores the log probabilities of the taken actions.
*   `actions`: `(num_steps, num_processes, num_actions)` - Stores the actions taken. For discrete action spaces, `num_actions` is 1, and the tensor type is `torch::kLong`. For continuous action spaces, `num_actions` corresponds to the action space dimension.
*   `masks`: `(num_steps + 1, num_processes, 1)` - Stores masks indicating whether an environment episode has terminated (0 for terminated, 1 for active). The `+1` is for the initial mask.

All tensors are allocated on the specified `device` (CPU or CUDA).

### RolloutStorage Tensor Layout

```mermaid
graph TD
    subgraph RolloutStorage
        obs[observations<br>(num_steps+1, num_processes, *obs_shape)]
        h_states[hidden_states<br>(num_steps+1, num_processes, hidden_state_size)]
        rewards[rewards<br>(num_steps, num_processes, 1)]
        val_preds[value_predictions<br>(num_steps+1, num_processes, 1)]
        returns[returns<br>(num_steps+1, num_processes, 1)]
        act_log_probs[action_log_probs<br>(num_steps, num_processes, 1)]
        actions[actions<br>(num_steps, num_processes, num_actions)]
        masks[masks<br>(num_steps+1, num_processes, 1)]
    end
```

Sources:
* [src/storage.cpp:15-49]()
* [include/cpprl/storage.h:16-17]()

## Data Insertion and Update

### `insert`

The `insert` method [include/cpprl/storage.h:39-45]() is used to add a new timestep's data to the storage. It takes the observation, hidden state, action, action log probability, value prediction, reward, and mask for the current step and places them into the respective tensors at the current `step` index. The `step` counter is then incremented.

```cpp
void RolloutStorage::insert(torch::Tensor observation,
                            torch::Tensor hidden_state,
                            torch::Tensor action,
                            torch::Tensor action_log_prob,
                            torch::Tensor value_prediction,
                            torch::Tensor reward,
                            torch::Tensor mask)
{
    observations[step + 1].copy_(observation);
    hidden_states[step + 1].copy_(hidden_state);
    actions[step].copy_(action);
    action_log_probs[step].copy_(action_log_prob);
    value_predictions[step].copy_(value_prediction);
    rewards[step].copy_(reward);
    masks[step + 1].copy_(mask);

    step = (step + 1) % num_steps;
}
```
[src/storage.cpp:162-175]()

Notice that `observations`, `hidden_states`, and `masks` are inserted at `step + 1`, while `actions`, `action_log_probs`, `value_predictions`, and `rewards` are inserted at `step`. This is because the former set of tensors store the state *before* an action is taken, and the latter store data *resulting from* an action.

### `after_update`

After a policy update, the `after_update` method [include/cpprl/storage.h:32]() is called to prepare the storage for the next rollout collection phase. It copies the last observation, hidden state, and mask from the end of the buffer (`-1` index, which refers to `num_steps`) to the beginning (`0` index). This ensures that the initial state for the next rollout correctly reflects the final state of the previous one, especially important for recurrent policies or when environments are not reset.

```cpp
void RolloutStorage::after_update()
{
    observations[0].copy_(observations[-1]);
    hidden_states[0].copy_(hidden_states[-1]);
    masks[0].copy_(masks[-1]);
}
```
[src/storage.cpp:106-111]()

Sources:
* [include/cpprl/storage.h:32]()
* [include/cpprl/storage.h:39-45]()
* [src/storage.cpp:106-111]()
* [src/storage.cpp:162-175]()

## Return Computation

The `compute_returns` method [include/cpprl/storage.h:33-36]() calculates the discounted returns for each timestep, which are essential for policy optimization. It supports both standard discounted returns and Generalized Advantage Estimation (GAE).

### Standard Discounted Returns

If `use_gae` is `false`, the method computes the standard discounted returns. The `returns` tensor is filled backward from the last step. The return at step `t` is calculated as `reward[t] + gamma * returns[t+1] * masks[t+1]`. The `masks[t+1]` term handles episode terminations by setting future rewards to zero if an episode ends.

```cpp
// Inside compute_returns, when use_gae is false
returns[-1] = next_value; // next_value is the value prediction for the state after num_steps
for (int step = rewards.size(0) - 1; step >= 0; --step)
{
    returns[step] = (returns[step + 1] *
                         gamma *
                         masks[step + 1] +
                     rewards[step]);
}
```
[src/storage.cpp:134-143]()

### Generalized Advantage Estimation (GAE)

If `use_gae` is `true`, the method computes GAE. GAE combines the benefits of Monte Carlo returns (low bias) and TD(0) returns (low variance). The `gae` tensor is initialized to zeros and updated backward. The GAE at step `t` is calculated as `delta[t] + gamma * tau * masks[t+1] * gae[t+1]`, where `delta[t]` is the TD error: `reward[t] + gamma * value_predictions[t+1] * masks[t+1] - value_predictions[t]`. The final return at step `t` is then `gae[t] + value_predictions[t]`.

```cpp
// Inside compute_returns, when use_gae is true
value_predictions[-1] = next_value; // next_value is the value prediction for the state after num_steps
torch::Tensor gae = torch::zeros({rewards.size(1), 1}, torch::TensorOptions(device));
for (int step = rewards.size(0) - 1; step >= 0; --step)
{
    auto delta = (rewards[step] +
                  gamma *
                      value_predictions[step + 1] *
                      masks[step + 1] -
                  value_predictions[step]);
    gae = delta + gamma * tau * masks[step + 1] * gae;
    returns[step] = gae + value_predictions[step];
}
```
[src/storage.cpp:118-131]()

### Return Computation Flow

```mermaid
graph TD
    A[compute_returns(next_value, use_gae, gamma, tau)] --> B{use_gae?}
    B -- Yes --> C[Initialize gae = zeros]
    B -- No --> D[Set returns[-1] = next_value]

    C --> E{Loop step from num_steps-1 down to 0}
    D --> F{Loop step from num_steps-1 down to 0}

    E --> G[Calculate TD error: delta = rewards[step] + gamma * val_preds[step+1] * masks[step+1] - val_preds[step]]
    G --> H[Update GAE: gae = delta + gamma * tau * masks[step+1] * gae]
    H --> I[Set returns[step] = gae + val_preds[step]]
    I --> E

    F --> J[Set returns[step] = rewards[step] + gamma * returns[step+1] * masks[step+1]]
    J --> F

    E -- Loop End --> K[Returns computed]
    F -- Loop End --> K
```

Sources:
* [include/cpprl/storage.h:33-36]()
* [src/storage.cpp:113-143]()

## Device Movement

The `to` method [include/cpprl/storage.h:49]() allows moving all internal tensors of the `RolloutStorage` to a specified `torch::Device` (e.g., CPU to CUDA or vice-versa). This is crucial for managing memory and leveraging GPU acceleration.

```cpp
void RolloutStorage::to(torch::Device device)
{
    this->device = device;
    observations = observations.to(device);
    hidden_states = hidden_states.to(device);
    rewards = rewards.to(device);
    value_predictions = value_predictions.to(device);
    returns = returns.to(device);
    action_log_probs = action_log_probs.to(device);
    actions = actions.to(device);
    masks = masks.to(device);
}
```
[src/storage.cpp:177-187]()

Sources:
* [include/cpprl/storage.h:49]()
* [src/storage.cpp:177-187]()

## Storage Merging

The `RolloutStorage` class provides a constructor [include/cpprl/storage.h:30]() that allows merging multiple `RolloutStorage` instances into a single, larger one. This is particularly useful in distributed or parallel training setups where rollouts are collected independently and then combined for a centralized update.

The merging constructor takes a `std::vector<RolloutStorage *>` and a `torch::Device`. It concatenates the corresponding tensors from each individual storage along the second dimension (the `num_processes` dimension). This effectively combines the data from multiple parallel environments into a single, wider batch.

```cpp
RolloutStorage::RolloutStorage(std::vector<RolloutStorage *> individual_storages,
                               torch::Device device)
    : device(device),
      num_steps(individual_storages[0]->get_rewards().size(0)),
      step(0)
{
    // Example for observations
    std::vector<torch::Tensor> observations_vec;
    std::transform(individual_storages.begin(), individual_storages.end(),
                   std::back_inserter(observations_vec),
                   [](RolloutStorage *storage) { return storage->get_observations(); });
    observations = torch::cat(observations_vec, 1);

    // Similar concatenation for hidden_states, rewards, value_predictions,
    // returns, action_log_probs, actions, and masks.
}
```
[src/storage.cpp:51-104]()

This merging operation assumes that all individual storages have the same `num_steps` and that their tensors are compatible for concatenation (e.g., same `obs_shape`, `hidden_state_size`, etc.).

Sources:
* [include/cpprl/storage.h:30]()
* [src/storage.cpp:51-104]()

---

# Page: Mini-batch Generators

# Mini-batch Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/lunar_lander.gif](imgs/lunar_lander.gif)
- [include/cpprl/generators/feed_forward_generator.h](include/cpprl/generators/feed_forward_generator.h)
- [include/cpprl/generators/generator.h](include/cpprl/generators/generator.h)
- [include/cpprl/generators/recurrent_generator.h](include/cpprl/generators/recurrent_generator.h)
- [src/generators/CMakeLists.txt](src/generators/CMakeLists.txt)
- [src/generators/feed_forward_generator.cpp](src/generators/feed_forward_generator.cpp)
- [src/generators/recurrent_generator.cpp](src/generators/recurrent_generator.cpp)
- [src/third_party/doctest.cpp](src/third_party/doctest.cpp)

</details>



This page details the mini-batch generation mechanism in CppRl, which is crucial for efficiently training reinforcement learning agents. It covers the common `Generator` interface, the `MiniBatch` data structure, and the two concrete implementations: `FeedForwardGenerator` for non-recurrent policies and `RecurrentGenerator` for policies that utilize recurrent neural networks. The page explains how these generators prepare data from the `RolloutStorage` into smaller, shuffled batches suitable for policy updates, with a focus on how sequence information is handled for recurrent policies.

## Generator Interface and MiniBatch Structure

The `Generator` class [include/cpprl/generators/generator.h:33-40]() defines a common interface for iterating over mini-batches of data. This abstraction allows different mini-batch generation strategies (e.g., for feed-forward vs. recurrent policies) to be used interchangeably by the training algorithms.

The `MiniBatch` struct [include/cpprl/generators/generator.h:9-31]() serves as a container for all the data required for a single policy update step. It holds various `torch::Tensor` objects representing observations, hidden states, actions, value predictions, returns, masks, action log probabilities, and advantages.

```cpp
struct MiniBatch
{
    torch::Tensor observations, hidden_states, actions, value_predictions,
        returns, masks, action_log_probs, advantages;

    MiniBatch() {}
    MiniBatch(torch::Tensor observations,
              torch::Tensor hidden_states,
              torch::Tensor actions,
              torch::Tensor value_predictions,
              torch::Tensor returns,
              torch::Tensor masks,
              torch::Tensor action_log_probs,
              torch::Tensor advantages);
};

class Generator
{
  public:
    virtual ~Generator() = 0;
    virtual bool done() const = 0;
    virtual MiniBatch next() = 0;
};
```
The `Generator` interface requires two methods:
*   `done()`: Returns `true` if all mini-batches have been yielded [include/cpprl/generators/generator.h:38]().
*   `next()`: Returns the next `MiniBatch` [include/cpprl/generators/generator.h:39](). If no mini-batches are left, it throws a `std::runtime_error` [src/generators/feed_forward_generator.cpp:45-47]().

### MiniBatch Data Flow

The `MiniBatch` struct encapsulates the essential data for a policy update. The tensors within `MiniBatch` are typically derived from the `RolloutStorage` and are processed by the generators.

```mermaid
graph TD
    A[RolloutStorage] --> B{Generator};
    B -- "next()" --> C[MiniBatch];
    C --> D[Policy Update Algorithm];

    subgraph MiniBatch
        C1[observations]
        C2[hidden_states]
        C3[actions]
        C4[value_predictions]
        C5[returns]
        C6[masks]
        C7[action_log_probs]
        C8[advantages]
    end

    C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 --> C;
```
**Diagram: MiniBatch Data Flow**

Sources:
*   [include/cpprl/generators/generator.h:9-31]()
*   [include/cpprl/generators/generator.h:33-40]()
*   [src/generators/feed_forward_generator.cpp:45-47]()

## FeedForwardGenerator

The `FeedForwardGenerator` [include/cpprl/generators/feed_forward_generator.h:9-29]() is designed for policies that do not use recurrent neural networks. It treats all collected experiences as independent samples, shuffling them and then dividing them into mini-batches.

### Implementation Details

The constructor of `FeedForwardGenerator` takes all the necessary tensors from the `RolloutStorage` and the desired `mini_batch_size` [include/cpprl/generators/feed_forward_generator.h:17-25](). It then generates a shuffled set of `indices` [src/generators/feed_forward_generator.cpp:32-35]() that will be used to select data for each mini-batch.

The `next()` method extracts a slice of data corresponding to the current `index` in the shuffled `indices` [src/generators/feed_forward_generator.cpp:56-76](). It reshapes the tensors to flatten the time and process dimensions, effectively treating each (timestep, process) pair as an individual sample. For example, `observations` are narrowed to exclude the last timestep (which is used for the next value prediction) and then reshaped to `(-1, observation_dim)` [src/generators/feed_forward_generator.cpp:56-58]().

```cpp
// Example from FeedForwardGenerator::next()
int timesteps = observations.size(0) - 1;
auto observations_shape = observations.sizes().vec();
observations_shape.erase(observations_shape.begin());
observations_shape[0] = -1;
mini_batch.observations = observations.narrow(0, 0, timesteps)
                            .view(observations_shape)
                            .index(indices[index]);
```
This flattening is crucial for feed-forward networks, as they process individual states rather than sequences.

### FeedForwardGenerator Process

```mermaid
graph TD
    A[RolloutStorage Data] --> B{FeedForwardGenerator::FeedForwardGenerator};
    B -- "Shuffled Indices" --> C{FeedForwardGenerator::next()};
    C -- "Slice Data by Index" --> D[Reshape Tensors];
    D -- "MiniBatch" --> E[Policy Update];

    subgraph RolloutStorage Data
        RS1[observations]
        RS2[hidden_states]
        RS3[actions]
        RS4[value_predictions]
        RS5[returns]
        RS6[masks]
        RS7[action_log_probs]
        RS8[advantages]
    end

    RS1 & RS2 & RS3 & RS4 & RS5 & RS6 & RS7 & RS8 --> B;
```
**Diagram: FeedForwardGenerator Process**

Sources:
*   [include/cpprl/generators/feed_forward_generator.h:9-29]()
*   [src/generators/feed_forward_generator.cpp:10-35]()
*   [src/generators/feed_forward_generator.cpp:56-76]()

## RecurrentGenerator

The `RecurrentGenerator` [include/cpprl/generators/recurrent_generator.h:9-30]() is designed for policies that use recurrent neural networks (RNNs), such as GRUs. Unlike the feed-forward generator, it must preserve the sequential nature of the data within each environment's trajectory.

### Implementation Details

The `RecurrentGenerator` constructor takes `num_processes` and `num_mini_batch` in addition to the data tensors [include/cpprl/generators/recurrent_generator.h:20-29](). It shuffles the `indices` of the *processes* (environments) rather than individual timesteps [src/generators/recurrent_generator.cpp:38](). This ensures that entire trajectories from a subset of environments are processed together. The `num_envs_per_batch` member variable determines how many environments contribute to each mini-batch [src/generators/recurrent_generator.cpp:40]().

The `next()` method first selects a subset of environments using the shuffled `indices` [src/generators/recurrent_generator.cpp:58-75](). It uses `torch::narrow` to select the data for these specific environments across all timesteps.
Crucially, the `hidden_states` are handled differently: only the initial hidden states for the selected environments are included in the mini-batch [src/generators/recurrent_generator.cpp:62-64](). The RNN will then propagate these hidden states through the sequence.

After selecting the data, the `flatten_helper` function [src/generators/recurrent_generator.cpp:12-17]() is used to reshape the tensors from `(timesteps, processes_in_batch, *whatever)` to `(timesteps * processes_in_batch, *whatever)` [src/generators/recurrent_generator.cpp:80-93](). This flattens the batch dimension while preserving the sequence for each environment, allowing the RNN to process the data sequentially for each environment within the mini-batch.

```cpp
// Example from RecurrentGenerator::next()
// Select data for a subset of environments
int64_t env_index = indices[index].item().toLong();
mini_batch.observations = observations
                            .narrow(0, 0, observations.size(0) - 1)
                            .narrow(1, env_index, num_envs_per_batch);
mini_batch.hidden_states = hidden_states[0]
                            .narrow(0, env_index, num_envs_per_batch)
                            .view({num_envs_per_batch, -1});

// Flatten tensors to (timestep * process, *whatever)
int num_timesteps = mini_batch.observations.size(0);
int num_processes = num_envs_per_batch;
mini_batch.observations = flatten_helper(num_timesteps, num_processes,
                                         mini_batch.observations);
```

### RecurrentGenerator Process

```mermaid
graph TD
    A[RolloutStorage Data] --> B{RecurrentGenerator::RecurrentGenerator};
    B -- "Shuffled Process Indices" --> C{RecurrentGenerator::next()};
    C -- "Select Data for Subset of Environments" --> D[Flatten Timestep and Process Dimensions];
    D -- "MiniBatch (Sequences Preserved)" --> E[Recurrent Policy Update];

    subgraph RolloutStorage Data
        RS1[observations (T, N, ...)]
        RS2[hidden_states (T, N, ...)]
        RS3[actions (T, N, ...)]
        RS4[value_predictions (T, N, ...)]
        RS5[returns (T, N, ...)]
        RS6[masks (T, N, ...)]
        RS7[action_log_probs (T, N, ...)]
        RS8[advantages (T, N, ...)]
    end

    RS1 & RS2 & RS3 & RS4 & RS5 & RS6 & RS7 & RS8 --> B;
```
**Diagram: RecurrentGenerator Process**

Sources:
*   [include/cpprl/generators/recurrent_generator.h:9-30]()
*   [src/generators/recurrent_generator.cpp:12-17]()
*   [src/generators/recurrent_generator.cpp:20-40]()
*   [src/generators/recurrent_generator.cpp:58-75]()
*   [src/generators/recurrent_generator.cpp:80-93]()

---

# Page: Observation and Reward Normalization

# Observation and Reward Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/observation_normalizer.h](include/cpprl/observation_normalizer.h)
- [include/cpprl/running_mean_std.h](include/cpprl/running_mean_std.h)
- [src/observation_normalizer.cpp](src/observation_normalizer.cpp)
- [src/running_mean_std.cpp](src/running_mean_std.cpp)

</details>



This page details the implementation of observation and reward normalization within the `cpprl` codebase. Specifically, it covers the `ObservationNormalizer` and `RunningMeanStd` classes, which are responsible for tracking statistics (mean and variance), applying normalization, clipping values, and providing mechanisms for saving and loading these statistics. These components are crucial for stabilizing training in reinforcement learning environments.

## RunningMeanStd

The `RunningMeanStd` class [include/cpprl/running_mean_std.h:10-30]() is a utility for calculating the running mean and standard deviation of a stream of data. It is inspired by the implementation found in OpenAI Baselines [include/cpprl/running_mean_std.h:9](). This class is a `torch::nn::Module` [include/cpprl/running_mean_std.h:10]() which allows its internal state (count, mean, variance) to be registered as buffers, making them part of the module's state and thus savable/loadable.

### Implementation Details

The `RunningMeanStdImpl` class [include/cpprl/running_mean_std.h:10-30]() maintains three `torch::Tensor` members: `count`, `mean`, and `variance` [include/cpprl/running_mean_std.h:13]().

*   `count`: A single-element tensor storing the total number of observations processed. Initialized to `1e-4` to prevent division by zero [src/running_mean_std.cpp:9]().
*   `mean`: A tensor storing the running mean of the observations. Initialized to zeros [src/running_mean_std.cpp:10]().
*   `variance`: A tensor storing the running variance of the observations. Initialized to ones [src/running_mean_std.cpp:11]().

The class provides two constructors:
1.  `RunningMeanStdImpl(int size)`: Initializes the `RunningMeanStd` with a given feature `size` [src/running_mean_std.cpp:8-11]().
2.  `RunningMeanStdImpl(std::vector<float> means, std::vector<float> variances)`: Initializes the `RunningMeanStd` with pre-defined mean and variance values. This is useful for loading previously saved statistics [src/running_mean_std.cpp:13-18]().

### Key Functions

*   `update(torch::Tensor observation)`: This function updates the running mean and variance with a new batch of observations [src/running_mean_std.cpp:20-27](). It first reshapes the observation tensor to `{-1, mean.size(0)}` [src/running_mean_std.cpp:22]() to handle observations with varying batch sizes. It then calculates the `batch_mean`, `batch_var`, and `batch_count` for the current observation batch [src/running_mean_std.cpp:23-25]() and calls `update_from_moments` [src/running_mean_std.cpp:27]().
*   `update_from_moments(torch::Tensor batch_mean, torch::Tensor batch_var, int batch_count)`: This private helper function performs the actual update of the running statistics using a numerically stable algorithm [src/running_mean_std.cpp:30-43](). It calculates the `delta` between the batch mean and the current running mean, updates the `mean`, `variance`, and `count` tensors.
*   `get_count()`, `get_mean()`, `get_variance()`: These inline functions provide access to the current count, mean, and variance respectively [include/cpprl/running_mean_std.h:25-27](). `get_mean()` and `get_variance()` return clones of the internal tensors to prevent external modification [include/cpprl/running_mean_std.h:26-27]().
*   `set_count(int count)`: Allows setting the internal count, primarily used during initialization or merging [include/cpprl/running_mean_std.h:28]().

### RunningMeanStd Data Flow
```mermaid
graph TD
    A[Observation Tensor] --> B{RunningMeanStd::update};
    B --> C{Calculate batch_mean, batch_var, batch_count};
    C --> D{RunningMeanStd::update_from_moments};
    D --> E[Update mean tensor];
    D --> F[Update variance tensor];
    D --> G[Update count tensor];
    E & F & G --> H[Updated RunningMeanStd State];
    H --> I{RunningMeanStd::get_mean};
    H --> J{RunningMeanStd::get_variance};
    H --> K{RunningMeanStd::get_count};
```
Sources:
*   [include/cpprl/running_mean_std.h:10-30]()
*   [src/running_mean_std.cpp:8-43]()

## ObservationNormalizer

The `ObservationNormalizer` class [include/cpprl/observation_normalizer.h:11-34]() is responsible for normalizing observations using the statistics tracked by a `RunningMeanStd` instance and then clipping the normalized values. It is also a `torch::nn::Module` [include/cpprl/observation_normalizer.h:13](), allowing its state to be saved and loaded.

### Implementation Details

The `ObservationNormalizerImpl` class [include/cpprl/observation_normalizer.h:13-33]() contains two main members:
*   `clip`: A `torch::Tensor` storing the clipping value [include/cpprl/observation_normalizer.h:16](). Observations are clipped to `[-clip, clip]` after normalization.
*   `rms`: An instance of `RunningMeanStd` [include/cpprl/observation_normalizer.h:17](), which handles the calculation and storage of the running mean and variance.

The class provides several constructors:
1.  `ObservationNormalizerImpl(int size, float clip = 10.)`: Initializes with a given feature `size` and an optional `clip` value [src/observation_normalizer.cpp:9-11]().
2.  `ObservationNormalizerImpl(const std::vector<float> &means, const std::vector<float> &variances, float clip = 10.)`: Initializes with pre-defined mean and variance vectors, and an optional `clip` value [src/observation_normalizer.cpp:13-17](). This is useful for restoring a normalizer's state.
3.  `ObservationNormalizerImpl(const std::vector<ObservationNormalizer> &others)`: This constructor allows creating a new `ObservationNormalizer` by averaging the statistics (clip value, mean, variance, and step count) from a vector of other `ObservationNormalizer` instances [src/observation_normalizer.cpp:19-67](). This is particularly useful in distributed training scenarios where statistics from multiple workers need to be aggregated.

### Key Functions

*   `process_observation(torch::Tensor observation) const`: This is the core function for normalization. It takes an observation tensor, normalizes it using the `rms`'s mean and variance, and then clips the result to the `[-clip, clip]` range [src/observation_normalizer.cpp:69-74](). A small epsilon (`1e-8`) is added to the variance to prevent division by zero [src/observation_normalizer.cpp:72]().
*   `get_mean()`, `get_variance()`: These functions retrieve the current mean and variance from the internal `RunningMeanStd` instance as `std::vector<float>` [src/observation_normalizer.cpp:76-86]().
*   `update(torch::Tensor observations)`: This function delegates the update of the running statistics to the internal `RunningMeanStd` instance [src/observation_normalizer.cpp:88-91]().
*   `get_clip_value()`: Returns the current clipping value [include/cpprl/observation_normalizer.h:31]().
*   `get_step_count()`: Returns the total number of steps (observations) processed by the internal `RunningMeanStd` [include/cpprl/observation_normalizer.h:32]().

### ObservationNormalizer Workflow
```mermaid
graph TD
    A[Raw Observation Tensor] --> B{ObservationNormalizer::update};
    B --> C[RunningMeanStd::update];
    C --> D[Updated RunningMeanStd Statistics (mean, variance, count)];

    A --> E{ObservationNormalizer::process_observation};
    E --> F[Retrieve mean from RunningMeanStd];
    E --> G[Retrieve variance from RunningMeanStd];
    E --> H[Retrieve clip value];
    F & G --> I[Normalize: (observation - mean) / sqrt(variance + epsilon)];
    I & H --> J[Clip normalized observation to [-clip, clip]];
    J --> K[Processed Observation Tensor];
```
Sources:
*   [include/cpprl/observation_normalizer.h:11-34]()
*   [src/observation_normalizer.cpp:9-91]()

---

# Page: Gym Integration

# Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/requests.h](example/requests.h)
- [gym_server/server.py](gym_server/server.py)

</details>



This page describes how the C++ client interacts with Python Gym environments. The communication is facilitated by ZeroMQ for messaging and MessagePack for data serialization. This setup allows the C++ reinforcement learning agent to control and receive observations from Gym environments running in a separate Python process.

The integration is split into two main components:
- The Python Gym Server, which hosts the Gym environments and exposes an API over ZeroMQ.
- The C++ Communicator, which acts as a client to this server, sending requests and receiving responses.

For details on the Python server implementation, see [Python Gym Server](#6.1).
For details on the C++ client and the message schema, see [C++ Communicator and Request Schema](#6.2).

## Communication Overview

The C++ client initiates requests to the Python Gym server, which then performs the requested action on the Gym environment (e.g., `make`, `reset`, `step`, `info`). The server processes these requests and sends back the appropriate responses. This client-server architecture allows for flexible deployment, where the Gym environments can run on a different machine or in a separate process from the C++ agent.

### Gym Integration Architecture
```mermaid
graph TD
    subgraph "C++ Process"
        C["C++ Agent (cpprl::Communicator)"]
    end

    subgraph "Python Process"
        P["Python Gym Server (gym_server.Server)"]
        G["OpenAI Gym Environments"]
    end

    C -- "ZeroMQ Request (MessagePack)" --> P
    P -- "ZeroMQ Response (MessagePack)" --> C
    P -- "Calls Gym API" --> G
    G -- "Returns Obs/Reward/Done/Info" --> P
```
Sources: [gym_server/server.py:18-28](), [example/requests.h:1-91]()

## Python Gym Server

The Python Gym Server is responsible for managing and interacting with OpenAI Gym environments. It exposes a ZeroMQ-based API that the C++ client can use to control these environments. The core logic resides in the `gym_server.Server` class, which continuously listens for incoming requests and dispatches them to the appropriate Gym environment methods. It also handles the serialization and deserialization of messages using MessagePack.

For a detailed breakdown of the server's components, including the `gym_server.Server` loop, vectorized environments, message schemas, and the ZeroMQ client, see [Python Gym Server](#6.1).

Sources: [gym_server/server.py:18-28](), [gym_server/server.py:39-73]()

## C++ Communicator and Request Schema

The C++ client interacts with the Python Gym Server through the `cpprl::Communicator` class. This class encapsulates the ZeroMQ communication and MessagePack serialization/deserialization logic. It defines the structure for various requests (e.g., `MakeParam`, `InfoParam`, `ResetParam`, `StepParam`) and their corresponding responses (e.g., `MakeResponse`, `InfoResponse`, `MlpResetResponse`, `CnnStepResponse`). These structures are designed to be easily serialized and deserialized using MessagePack.

For a detailed explanation of the `cpprl::Communicator` class, its usage of ZeroMQ and MessagePack, and the specific request and response structures, see [C++ Communicator and Request Schema](#6.2).

### Request/Response Flow
```mermaid
sequenceDiagram
    participant C as C++ Communicator
    participant S as Python Gym Server
    participant E as Gym Environment

    C->>S: Request("make", MakeParam)
    S->>E: make_vec_envs(env_name, num_envs)
    E-->>S: Environment created
    S->>C: MakeResponse

    C->>S: Request("info", InfoParam)
    S->>E: env.action_space / env.observation_space
    E-->>S: Space info
    S->>C: InfoResponse

    C->>S: Request("reset", ResetParam)
    S->>E: env.reset()
    E-->>S: Initial observation
    S->>C: ResetResponse (Mlp/Cnn)

    C->>S: Request("step", StepParam)
    S->>E: env.step(actions)
    E-->>S: observation, reward, done, info
    S->>C: StepResponse (Mlp/Cnn)
```
Sources: [gym_server/server.py:45-73](), [example/requests.h:19-90]()

---

# Page: Python Gym Server

# Python Gym Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gym_server/__init__.py](gym_server/__init__.py)
- [gym_server/envs.py](gym_server/envs.py)
- [gym_server/messages.py](gym_server/messages.py)
- [gym_server/server.py](gym_server/server.py)
- [gym_server/zmq_client.py](gym_server/zmq_client.py)
- [include/cpprl/cpprl.h](include/cpprl/cpprl.h)
- [launch_gym_server.py](launch_gym_server.py)

</details>



This page details the implementation of the Python Gym Server, which facilitates communication between the C++ reinforcement learning agents and OpenAI Gym environments. The server, implemented in Python, uses ZeroMQ for inter-process communication and MessagePack for data serialization. It provides an API for creating, resetting, and stepping through vectorized Gym environments.

## Architecture Overview

The `gym_server` package is structured around several key components:
*   `server.py`: Contains the main `Server` class that orchestrates the communication loop and manages Gym environments.
*   `envs.py`: Provides utilities for creating and wrapping vectorized OpenAI Gym environments, including handling Atari environments and observation preprocessing.
*   `messages.py`: Defines the message schema for requests and responses exchanged between the C++ client and the Python server, using MessagePack for serialization.
*   `zmq_client.py`: Implements the `ZmqClient` class, a ZeroMQ wrapper for sending and receiving messages.
*   `launch_gym_server.py`: The entry point script to start the Python Gym server.

The C++ client communicates with this Python server to interact with Gym environments. This design allows the C++ codebase to leverage the extensive range of environments available in OpenAI Gym without needing to reimplement them in C++.

## `gym_server/server.py` - The Main Loop

The `gym_server/server.py` file defines the `Server` class, which is the core of the Python Gym server. It handles incoming requests from the C++ client, processes them, and sends back responses.

### `Server` Class

The `Server` class [gym_server/server.py:18-26]() initializes with a `ZmqClient` instance and maintains a reference to the currently loaded `gym.Env` object.

```python
class Server:
    def __init__(self, zmq_client: ZmqClient):
        self.zmq_client: ZmqClient = zmq_client
        self.env: gym.Env = None
        logging.info("Gym server initialized")
```
Sources: [gym_server/server.py:18-26]()

### `serve()` Method

The `serve()` method [gym_server/server.py:29-39]() is the main entry point for running the server. It calls the private `_serve()` method [gym_server/server.py:39-73]() within a `try-except` block to catch `KeyboardInterrupt` for graceful shutdown.

The `_serve()` method [gym_server/server.py:39-73]() enters an infinite loop, continuously receiving requests from the `ZmqClient` [gym_server/server.py:40](). Each request is a dictionary containing a `method` and `param` key. Based on the `method` value, the server dispatches to the appropriate handler function:
*   `'info'`: Calls `__info()` [gym_server/server.py:45]() to retrieve environment information and sends an `InfoMessage` [gym_server/server.py:50-52]().
*   `'make'`: Calls `__make()` [gym_server/server.py:56]() to create a vectorized environment based on `env_name` and `num_envs` from the request parameters, then sends a `MakeMessage` [gym_server/server.py:57]().
*   `'reset'`: Calls `__reset()` [gym_server/server.py:60]() to reset the environment and sends a `ResetMessage` [gym_server/server.py:61]().
*   `'step'`: Calls `__step()` [gym_server/server.py:65-68]() with actions and an optional `render` flag, then sends a `StepMessage` [gym_server/server.py:69-72]() containing the observation, reward, done status, and real reward.

### Handler Methods

The `Server` class implements several handler methods that correspond to the client requests:
*   `info()`: Returns the action space type and shape, and observation space type and shape of the loaded environment [gym_server/server.py:74-86]().
*   `make(env_name, num_envs)`: Creates a vectorized environment using `make_vec_envs` from `gym_server.envs` [gym_server/server.py:88-93]().
*   `reset()`: Resets the underlying Gym environment and returns the initial observation [gym_server/server.py:95-100]().
*   `step(actions, render=False)`: Performs a step in the environment with the given actions. It handles `Discrete` action spaces by squeezing and casting actions to `int` [gym_server/server.py:109-111](). It also expands the dimensions of `reward` and `done` for consistency [gym_server/server.py:113-114]() and optionally renders the environment [gym_server/server.py:115-116]().

```mermaid
graph TD
    A[C++ Client] --> B{ZmqClient.send()};
    B --> C[ZmqClient.receive() in Python Server];
    C --> D{Server._serve() loop};
    D -- Request "info" --> E[Server.__info()];
    D -- Request "make" --> F[Server.__make(env_name, num_envs)];
    D -- Request "reset" --> G[Server.__reset()];
    D -- Request "step" --> H[Server.__step(actions, render)];
    E --> I[InfoMessage];
    F --> J[MakeMessage];
    G --> K[ResetMessage];
    H --> L[StepMessage];
    I --> M[ZmqClient.send()];
    J --> M;
    K --> M;
    L --> M;
    M --> A;
```
**Title: Server Request-Response Flow**
Sources: [gym_server/server.py:39-73](), [gym_server/zmq_client.py:18-28](), [gym_server/zmq_client.py:30-37]()

## `gym_server/envs.py` - Vectorized Environments

The `gym_server/envs.py` file provides helper functions and classes for creating and managing vectorized OpenAI Gym environments. It adapts code from `baselines.common.vec_env` and `baselines.common.atari_wrappers`.

### Environment Wrappers

Several custom `VecEnvWrapper` classes are defined to preprocess observations and rewards:
*   `TransposeImage`: An `gym.ObservationWrapper` that transposes image observations from `(W, H, C)` to `(C, H, W)` to be compatible with PyTorch's convolutional layers [gym_server/envs.py:19-30]().
*   `VecFrameStack`: Stacks `nstack` frames together to create a history of observations, commonly used in Atari environments [gym_server/envs.py:33-59]().
*   `VecRewardInfo`: A simple wrapper that adds the reward to the `info` dictionary, expanding its dimensions [gym_server/envs.py:61-74]().
*   `VecNormalize`: Extends `baselines.common.vec_env.vec_normalize.VecNormalize_` to include observation and reward normalization, with `train()` and `eval()` modes [gym_server/envs.py:76-107]().

### `make_env()` Function

The `make_env(env_id, seed, rank)` function [gym_server/envs.py:110-138]() is a factory function that returns a `_thunk` closure. This closure creates a single Gym environment, applies Atari-specific wrappers if `env_id` is an Atari game, and then applies the `TransposeImage` wrapper if the observation space is a 3D image.

### `make_vec_envs()` Function

The `make_vec_envs(env_name, seed, num_processes, num_frame_stack=None)` function [gym_server/envs.py:141-156]() is responsible for creating a vectorized environment:
1.  It generates a list of environment creation functions using `make_env` [gym_server/envs.py:142]().
2.  It instantiates either `SubprocVecEnv` (for multiple processes) or `DummyVecEnv` (for a single process) [gym_server/envs.py:144-147]().
3.  It wraps the vectorized environment with `VecRewardInfo` [gym_server/envs.py:149]().
4.  If `num_frame_stack` is specified or the observation space is 3D, it applies `VecFrameStack` [gym_server/envs.py:151-154]().

```mermaid
graph TD
    A[make_vec_envs(env_name, seed, num_processes)] --> B{make_env for each process};
    B --> C[List of env_thunks];
    C --> D{num_processes > 1?};
    D -- Yes --> E[SubprocVecEnv];
    D -- No --> F[DummyVecEnv];
    E --> G[VecRewardInfo];
    F --> G;
    G --> H{num_frame_stack specified or 3D obs?};
    H -- Yes --> I[VecFrameStack];
    H -- No --> J[Return envs];
    I --> J;
```
**Title: Vectorized Environment Creation Flow**
Sources: [gym_server/envs.py:141-156](), [gym_server/envs.py:110-138]()

## `gym_server/messages.py` - Message Schema

The `gym_server/messages.py` file defines the structure of messages exchanged between the C++ client and the Python server. All messages inherit from an abstract `Message` class [gym_server/messages.py:9-18]() and implement a `to_msg()` method that serializes the message content into MessagePack bytes.

The following message types are defined:
*   `InfoMessage`: Used to send environment information (action space type/shape, observation space type/shape) [gym_server/messages.py:20-40]().
*   `MakeMessage`: A simple acknowledgment message after an environment is successfully created [gym_server/messages.py:42-52]().
*   `ResetMessage`: Contains the initial observation after an environment reset [gym_server/messages.py:54-66]().
*   `StepMessage`: Contains the observation, reward, done status, and real reward after an environment step [gym_server/messages.py:69-91]().

All messages use `msgpack.packb()` to serialize their dictionary representation into bytes [gym_server/messages.py:39](), [gym_server/messages.py:49](), [gym_server/messages.py:65](), [gym_server/messages.py:90](). NumPy arrays are converted to Python lists using `.tolist()` before serialization [gym_server/messages.py:64](), [gym_server/messages.py:87-89]().

Sources: [gym_server/messages.py:1-91]()

## `gym_server/zmq_client.py` - ZeroMQ Communication

The `gym_server/zmq_client.py` file implements the `ZmqClient` class, which provides a high-level interface for ZeroMQ communication.

### `ZmqClient` Class

The `ZmqClient` class [gym_server/zmq_client.py:8-17]() initializes a ZeroMQ `PAIR` socket and binds it to a specified port.

*   `receive()`: Blocks until a message is received from the client, then unpacks it using `msgpack.unpackb()` [gym_server/zmq_client.py:19-28]().
*   `send(message)`: Sends a message to the client. It can send raw strings or objects that have a `to_msg()` method (like the `Message` classes from `gym_server/messages.py`) [gym_server/zmq_client.py:30-37]().

Sources: [gym_server/zmq_client.py:8-37]()

## `launch_gym_server.py` - Server Entry Point

The `launch_gym_server.py` script [launch_gym_server.py:1-41]() is the main executable for starting the Python Gym server.

The `main()` function [launch_gym_server.py:11-41]() performs the following steps:
1.  Configures logging [launch_gym_server.py:15-24]().
2.  Initializes a `ZmqClient` on port `10201` [launch_gym_server.py:26]().
3.  Sends an initial "Connection established" message to the client [launch_gym_server.py:28]().
4.  Creates a `Server` instance with the `ZmqClient` [launch_gym_server.py:30]().
5.  Calls `server.serve()` to start the main server loop [launch_gym_server.py:32]().
6.  Includes a `try-except` block to catch exceptions and optionally enter `pdb` for debugging [launch_gym_server.py:33-37]().

Sources: [launch_gym_server.py:1-41]()

---

# Page: C++ Communicator and Request Schema

# C++ Communicator and Request Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/CMakeLists.txt](example/CMakeLists.txt)
- [example/communicator.cpp](example/communicator.cpp)
- [example/communicator.h](example/communicator.h)
- [example/requests.h](example/requests.h)
- [example/third_party/zmq.hpp](example/third_party/zmq.hpp)

</details>



This page details the `Communicator` class, which handles communication between the C++ client and the Python Gym server. It covers the use of ZeroMQ (via `zmq.hpp`) and MessagePack for serialization, and defines the request and response schemas used for interacting with the Gym environments.

## Communicator Class

The `gym_client::Communicator` class [example/communicator.h:17-64]() is responsible for establishing and managing the ZeroMQ connection to the Python Gym server. It provides methods for sending requests and receiving responses, abstracting away the underlying network and serialization details.

### Initialization and Connection

The constructor `Communicator::Communicator(const std::string &url)` [example/communicator.cpp:12-19]() initializes a ZeroMQ context and a `ZMQ_PAIR` socket. It then connects this socket to the specified `url`, which is the address of the Python Gym server.

```cpp
Communicator::Communicator(const std::string &url)
{
    context = std::make_unique<zmq::context_t>(1);
    socket = std::make_unique<zmq::socket_t>(*context, ZMQ_PAIR);

    socket->connect(url.c_str());
    spdlog::info(get_raw_response()); // Initial handshake or status message
}
```
Sources:
- [example/communicator.cpp:12-19]()
- [example/communicator.h:17-64]()

### Sending Requests

Requests are sent using the `Communicator::send_request` template method [example/communicator.h:51-59](). This method takes a `Request<T>` object, serializes it using MessagePack, and then sends the resulting byte buffer over the ZeroMQ socket.

```cpp
template <class T>
void Communicator::send_request(const Request<T> &request)
{
    msgpack::sbuffer buffer;
    msgpack::pack(buffer, request); // Serialize request to MessagePack buffer

    zmq::message_t message(buffer.size());
    std::memcpy(message.data(), buffer.data(), buffer.size());
    socket->send(message); // Send over ZeroMQ
}
```
Sources:
- [example/communicator.h:51-59]()

### Receiving Responses

Responses can be received in two ways:
1. `Communicator::get_raw_response()` [example/communicator.cpp:23-33]() retrieves the raw string message from the socket. This is primarily used for initial status messages or debugging.
2. `Communicator::get_response<T>()` [example/communicator.h:26-48]() is a template method that receives a ZeroMQ message, deserializes it using MessagePack, and attempts to convert it into the specified response type `T`. Error logging is included for deserialization failures.

```cpp
template <class T>
std::unique_ptr<T> Communicator::get_response()
{
    zmq::message_t packed_msg;
    socket->recv(&packed_msg); // Receive ZeroMQ message

    // Desrialize message
    msgpack::object_handle object_handle = msgpack::unpack(static_cast<char *>(packed_msg.data()), packed_msg.size());
    msgpack::object object = object_handle.get();

    std::unique_ptr<T> response = std::make_unique<T>();
    try
    {
        object.convert(response); // Convert MessagePack object to C++ struct
    }
    catch (...)
    {
        spdlog::error("Communication error: {}", object);
    }

    return response;
}
```
Sources:
- [example/communicator.cpp:23-33]()
- [example/communicator.h:26-48]()

### Communicator Class Diagram
```mermaid
classDiagram
    class Communicator {
        -std::unique_ptr<zmq::context_t> context
        -std::unique_ptr<zmq::socket_t> socket
        +Communicator(const std::string& url)
        +~Communicator()
        +std::string get_raw_response()
        +std::unique_ptr<T> get_response<T>()
        +void send_request<T>(const Request<T>& request)
    }
    class zmq_context_t
    class zmq_socket_t
    class msgpack_sbuffer
    class msgpack_object_handle
    class msgpack_object
    class Request~T~

    Communicator --> zmq_context_t : "manages"
    Communicator --> zmq_socket_t : "manages"
    Communicator ..> zmq::message_t : "uses"
    Communicator ..> msgpack::sbuffer : "uses for serialization"
    Communicator ..> msgpack::object_handle : "uses for deserialization"
    Communicator ..> msgpack::object : "uses for deserialization"
    Communicator ..> Request~T~ : "sends"
```
Sources:
- [example/communicator.h:17-64]()
- [example/communicator.cpp:12-19]()
- [example/communicator.h:51-59]()
- [example/communicator.h:26-48]()

## ZeroMQ and MessagePack Usage

The `gym_client` uses ZeroMQ (specifically `cppzmq` bindings [example/third_party/zmq.hpp]()) for inter-process communication and MessagePack (`msgpack.hpp`) for efficient data serialization.

### ZeroMQ (`zmq.hpp`)

The `zmq.hpp` header [example/third_party/zmq.hpp]() provides C++ bindings for the ZeroMQ library.
- `zmq::context_t`: Manages the ZeroMQ runtime.
- `zmq::socket_t`: Represents a ZeroMQ socket, configured as `ZMQ_PAIR` for direct communication between the C++ client and Python server.
- `zmq::message_t`: Used to send and receive raw byte messages over the socket.

The `example/CMakeLists.txt` [example/CMakeLists.txt:11-13]() shows that `libzmq` is added as a subdirectory and linked to the `gym_client` executable.

### MessagePack (`msgpack.hpp`)

MessagePack is a binary serialization format. The `msgpack.hpp` header [example/requests.h:5]() is included for its serialization capabilities.
- `MSGPACK_DEFINE_MAP(...)`: This macro is used within structs to automatically generate serialization and deserialization code for the struct's members. This allows `msgpack::pack` to serialize C++ structs into a binary buffer and `msgpack::unpack` to deserialize them back.
- `msgpack::sbuffer`: A dynamic buffer used to store serialized MessagePack data.
- `msgpack::pack(buffer, object)`: Serializes a C++ object into the `sbuffer`.
- `msgpack::unpack(data, size)`: Deserializes a byte array into a `msgpack::object_handle`, which can then be converted to a C++ struct.

Sources:
- [example/third_party/zmq.hpp]()
- [example/CMakeLists.txt:11-13]()
- [example/requests.h:5]()

## Request and Response Schemas

The `example/requests.h` file [example/requests.h:1-91]() defines the C++ structs used for requests sent from the client to the server, and responses received from the server. These structs are designed to be directly serializable/deserializable by MessagePack.

### Generic Request Structure

All requests are wrapped in a `gym_client::Request<T>` template struct [example/requests.h:9-17]().
- `method`: A string indicating the action to be performed (e.g., "make", "info", "reset", "step").
- `param`: A `std::shared_ptr` to a specific parameter struct (`T`) for the given method.

```cpp
template <class T>
struct Request
{
    Request(const std::string &method, std::shared_ptr<T> param) : method(method), param(param) {}
    std::string method;
    std::shared_ptr<T> param;
    MSGPACK_DEFINE_MAP(method, param)
};
```
Sources:
- [example/requests.h:9-17]()

### Request Parameter Structs

- `InfoParam`: A placeholder struct for the "info" method. Currently contains an unused `int x`. [example/requests.h:19-23]()
- `MakeParam`: Used for the "make" method to create environments.
    - `env_name`: Name of the environment to create (e.g., "CartPole-v1").
    - `num_envs`: Number of parallel environments to create. [example/requests.h:25-30]()
- `ResetParam`: A placeholder struct for the "reset" method. Currently contains an unused `int x`. [example/requests.h:32-36]()
- `StepParam`: Used for the "step" method to advance environments.
    - `actions`: A vector of actions for each environment.
    - `render`: A boolean indicating whether to render the environment. [example/requests.h:38-43]()

### Response Structs

- `InfoResponse`: Contains information about the environment's action and observation spaces.
    - `action_space_type`: Type of the action space (e.g., "Discrete", "Box").
    - `action_space_shape`: Shape of the action space.
    - `observation_space_type`: Type of the observation space.
    - `observation_space_shape`: Shape of the observation space. [example/requests.h:45-53]()
- `MakeResponse`: Simple response for the "make" method.
    - `result`: A string indicating the outcome of the environment creation. [example/requests.h:55-59]()
- `StepResponse`: Base struct for step responses, containing common elements.
    - `reward`: Rewards received from each environment.
    - `done`: Boolean indicating if each environment is done.
    - `real_reward`: Real rewards (unclipped) from each environment. [example/requests.h:74-78]()
- `CnnResetResponse`: Specific reset response for CNN-based observations.
    - `observation`: 4D vector representing the observation (e.g., image data). [example/requests.h:61-65]()
- `MlpResetResponse`: Specific reset response for MLP-based observations.
    - `observation`: 2D vector representing the observation (e.g., flat state vector). [example/requests.h:67-71]()
- `CnnStepResponse`: Specific step response for CNN-based observations, inheriting from `StepResponse`.
    - `observation`: 4D vector representing the observation. [example/requests.h:80-84]()
- `MlpStepResponse`: Specific step response for MLP-based observations, inheriting from `StepResponse`.
    - `observation`: 2D vector representing the observation. [example/requests.h:86-90]()

### Request and Response Schema Diagram
```mermaid
classDiagram
    direction LR
    class Request~T~ {
        +std::string method
        +std::shared_ptr~T~ param
        +MSGPACK_DEFINE_MAP(method, param)
    }
    class InfoParam {
        +int x
        +MSGPACK_DEFINE_MAP(x)
    }
    class MakeParam {
        +std::string env_name
        +int num_envs
        +MSGPACK_DEFINE_MAP(env_name, num_envs)
    }
    class ResetParam {
        +int x
        +MSGPACK_DEFINE_MAP(x)
    }
    class StepParam {
        +std::vector~std::vector~float~~~ actions
        +bool render
        +MSGPACK_DEFINE_MAP(actions, render)
    }

    class InfoResponse {
        +std::string action_space_type
        +std::vector~int64_t~ action_space_shape
        +std::string observation_space_type
        +std::vector~int64_t~ observation_space_shape
        +MSGPACK_DEFINE_MAP(...)
    }
    class MakeResponse {
        +std::string result
        +MSGPACK_DEFINE_MAP(result)
    }
    class StepResponse {
        +std::vector~std::vector~float~~~ reward
        +std::vector~std::vector~bool~~~ done
        +std::vector~std::vector~float~~~ real_reward
    }
    class CnnResetResponse {
        +std::vector~std::vector~std::vector~std::vector~float~~~~ observation
        +MSGPACK_DEFINE_MAP(observation)
    }
    class MlpResetResponse {
        +std::vector~std::vector~float~~~ observation
        +MSGPACK_DEFINE_MAP(observation)
    }
    class CnnStepResponse {
        +std::vector~std::vector~std::vector~std::vector~float~~~~ observation
        +MSGPACK_DEFINE_MAP(observation, reward, done, real_reward)
    }
    class MlpStepResponse {
        +std::vector~std::vector~float~~~ observation
        +MSGPACK_DEFINE_MAP(observation, reward, done, real_reward)
    }

    Request --|> InfoParam : "param type"
    Request --|> MakeParam : "param type"
    Request --|> ResetParam : "param type"
    Request --|> StepParam : "param type"

    CnnResetResponse --|> StepResponse : "inherits"
    MlpResetResponse --|> StepResponse : "inherits"
    CnnStepResponse --|> StepResponse : "inherits"
    MlpStepResponse --|> StepResponse : "inherits"
```
Sources:
- [example/requests.h:1-91]()

---

# Page: Build, Testing and CI

# Build, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



This page provides a high-level overview of the build system, testing methodologies, and continuous integration (CI) practices employed in the `pytorch-cpp-rl` codebase. It covers how the project is built using CMake, how code quality is maintained through testing and static analysis, and how these processes are automated. For detailed information on each topic, please refer to the linked child pages.

## Build System Overview

The `pytorch-cpp-rl` project uses CMake as its build system generator. CMake is responsible for configuring the project, managing dependencies, and generating platform-specific build files (e.g., Makefiles or Visual Studio projects). The main `CMakeLists.txt` file [CMakeLists.txt:1-89]() at the root of the repository defines the overall project structure, compiler settings, and targets.

The build process involves:
*   **Project Configuration**: Setting C++ standard to C++17 [CMakeLists.txt:9]().
*   **Dependency Management**: Primarily finding and linking against LibTorch [CMakeLists.txt:41-47]().
*   **Target Definition**: Creating the main `cpprl` static library [CMakeLists.txt:50]() and an optional `cpprl_tests` executable [CMakeLists.txt:54]().
*   **Include Directories**: Specifying where header files are located for compilation [CMakeLists.txt:65-72]().
*   **Linking Libraries**: Connecting targets to necessary libraries like LibTorch [CMakeLists.txt:76-80]().
*   **Optional Components**: Allowing users to enable or disable building tests and examples via CMake options `CPPRL_BUILD_TESTS` [CMakeLists.txt:52]() and `CPPRL_BUILD_EXAMPLE` [CMakeLists.txt:83]().

For a detailed breakdown of the CMake structure, including root and per-directory `CMakeLists.txt` files, target definitions, and handling of third-party dependencies, see [CMake Layout](#7.1).

Sources:
*   [CMakeLists.txt:1-89]()

## Testing and Static Analysis

Maintaining code quality is crucial for a robust codebase. `pytorch-cpp-rl` incorporates both unit testing and static analysis to achieve this.

### Unit Testing

The project uses `doctest` for unit testing. Tests are often written inline with the code they are testing, providing immediate context and ensuring that tests remain close to the implementation. The `cpprl_tests` executable [CMakeLists.txt:54]() is built conditionally based on the `CPPRL_BUILD_TESTS` CMake option [CMakeLists.txt:52]() and contains all the defined tests.

### Static Analysis

`Cppcheck` is integrated into the build process as a custom target named `check` [CMakeLists.txt:34-37](). This target performs static analysis on the C++ source code to identify potential bugs, coding standard violations, and other issues without executing the program. The `Cppcheck` configuration includes enabling warnings, specifying C++14 standard, and using a suppression list (`CppCheckSuppressions.txt`) to manage false positives or intentional deviations [CMakeLists.txt:13-22](). It also excludes third-party and example code from analysis [CMakeLists.txt:23-28]().

### Continuous Integration (CI)

While not explicitly detailed in the provided `CMakeLists.txt`, the mention of `Travis/AppVeyor pipelines` in the child page description indicates that these testing and static analysis steps are automated within CI environments. This ensures that every code change is automatically checked for correctness and quality before being merged.

For an in-depth look at the `doctest` inline test pattern, `Cppcheck` configuration, suppression mechanisms, and the CI pipelines, refer to [Tests and Static Analysis](#7.2).

Sources:
*   [CMakeLists.txt:13-37]()
*   [CMakeLists.txt:52]()
*   [CMakeLists.txt:54]()

### Build and Quality Workflow

The following diagram illustrates the high-level workflow for building and ensuring the quality of the `cpprl` library.

```mermaid
graph TD
    A[Source Code] --> B{CMake Configuration};
    B -- "find_package(Torch)" --> C[LibTorch Dependency];
    B -- "add_library(cpprl)" --> D[cpprl Static Library];
    B -- "option(CPPRL_BUILD_TESTS)" --> E{Build Tests?};
    E -- "Yes" --> F[cpprl_tests Executable];
    E -- "No" --> G[Skip Tests];
    B -- "add_custom_target(check)" --> H{Run Cppcheck?};
    H -- "Yes" --> I[Static Analysis Report];
    H -- "No" --> J[Skip Static Analysis];
    D --> K[Link with LibTorch];
    F --> K;
    K --> L[Executable/Library Artifacts];
    L --> M[Deployment/Usage];
    I --> N[Code Quality Feedback];
    F --> O[Run Unit Tests];
    O --> N;

    subgraph "Build System (CMake)"
        B
        D
        E
        F
        G
        H
        I
        J
        K
    end

    subgraph "Quality Assurance"
        O
        N
    end
```
**Diagram 1: Build and Quality Workflow**

Sources:
*   [CMakeLists.txt:1-89]()

---

# Page: CMake Layout

# CMake Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/cpprl/model/cnn_base.h](include/cpprl/model/cnn_base.h)
- [src/model/CMakeLists.txt](src/model/CMakeLists.txt)
- [src/third_party/CMakeLists.txt](src/third_party/CMakeLists.txt)
- [src/third_party/doctest.h](src/third_party/doctest.h)

</details>


This page details the CMake build system for the `cpprl` project, covering the structure of `CMakeLists.txt` files, how targets like `cpprl` and `cpprl_tests` are defined, the management of include directories, and the integration of third-party dependencies.

## Root `CMakeLists.txt`
The root `CMakeLists.txt` file [CMakeLists.txt:1-89]() serves as the entry point for the `cpprl` build system. It sets up project-wide properties, defines the main library and test executable targets, manages dependencies, and orchestrates the inclusion of subdirectories.

The project is named `CppRl` and specifies C++ as the language [CMakeLists.txt:2-4](). The C++ standard is set to C++17 [CMakeLists.txt:9]().

### Cppcheck Integration
A custom target named `check` is defined for running `cppcheck` static analysis [CMakeLists.txt:33-37](). This target is only configured if the current source directory is the root of the project [CMakeLists.txt:12](). It includes various `cppcheck` arguments for warning enablement, C++ standard, verbosity, and suppression lists [CMakeLists.txt:13-31](). Importantly, it excludes `src/third_party` and `lib` directories from analysis [CMakeLists.txt:22-24]().

### Dependencies
The build system finds the `Torch` package, which is a required dependency [CMakeLists.txt:43](). If `TORCH_CXX_FLAGS` are provided by the `Torch` package, they are applied to `CMAKE_CXX_FLAGS` [CMakeLists.txt:44-46]().

### Targets
Two primary targets are defined:
*   `cpprl`: A static library [CMakeLists.txt:50]().
*   `cpprl_tests`: An executable for running tests, conditionally built based on the `CPPRL_BUILD_TESTS` option [CMakeLists.txt:53-55](). The `DOCTEST_CONFIG_DISABLE` definition is added to the `cpprl` library to prevent `doctest` from compiling its main function into the library itself, ensuring it's only compiled for the test executable [CMakeLists.txt:51]().

Compiler options are set to enable all warnings (`-Wall -Wextra -pedantic` for GCC/Clang, `/W0` for MSVC) [CMakeLists.txt:58-62]().

### Include Directories
Project-wide include directories are defined in `CPPRL_INCLUDE_DIRS` [CMakeLists.txt:65-69](), which includes `include`, `src`, and `TORCH_INCLUDE_DIRS`. These are then added to both `cpprl` and `cpprl_tests` targets [CMakeLists.txt:70-72]().

### Linking
Both `cpprl` and `cpprl_tests` targets are linked against `torch` and `TORCH_LIBRARIES` [CMakeLists.txt:76-79]().

### Subdirectory Inclusion
The root `CMakeLists.txt` includes subdirectories:
*   `example`: Conditionally included based on `CPPRL_BUILD_EXAMPLE` option [CMakeLists.txt:83-85]().
*   `src`: Always included to process the main source tree [CMakeLists.txt:89]().

```mermaid
graph TD
    A["CMakeLists.txt (Root)"] --> B["set(CMAKE_CXX_STANDARD 17)"]
    A --> C["find_package(Torch REQUIRED)"]
    A --> D["add_library(cpprl STATIC)"]
    A --> E["option(CPPRL_BUILD_TESTS ON)"]
    A --> F{"CPPRL_BUILD_TESTS?"}
    F -- "Yes" --> G["add_executable(cpprl_tests)"]
    F -- "No" --> H["(Skip tests)"]
    D --> I["target_compile_definitions(cpprl PRIVATE DOCTEST_CONFIG_DISABLE)"]
    D --> J["target_include_directories(cpprl PRIVATE ...)"]
    G --> K["target_include_directories(cpprl_tests PRIVATE ...)"]
    D --> L["target_link_libraries(cpprl torch ...)"]
    G --> M["target_link_libraries(cpprl_tests torch ...)"]
    A --> N["option(CPPRL_BUILD_EXAMPLE ON)"]
    A --> O{"CPPRL_BUILD_EXAMPLE?"}
    O -- "Yes" --> P["add_subdirectory(example)"]
    O -- "No" --> Q["(Skip example)"]
    A --> R["add_subdirectory(src)"]
    R --> S["src/CMakeLists.txt"]
    S --> T["src/model/CMakeLists.txt"]
    S --> U["src/third_party/CMakeLists.txt"]
    A --> V["add_custom_target(check)"]
    V --> W["cppcheck ${CPPCHECK_ARGS}"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style V fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Root CMakeLists.txt Flow**
Sources:
[CMakeLists.txt:1-89]()

## Per-Directory `CMakeLists.txt`
Subdirectories within `src` contain their own `CMakeLists.txt` files to manage the sources for the `cpprl` library and `cpprl_tests` executable.

### `src/model/CMakeLists.txt`
This file adds the C++ source files for the model components to the `cpprl` static library [src/model/CMakeLists.txt:1-9](). If `CPPRL_BUILD_TESTS` is enabled, it also adds these same source files to the `cpprl_tests` executable [src/model/CMakeLists.txt:11-21](). This ensures that the model's implementation is available for both the main library and its associated tests.

Example source files added include:
*   `cnn_base.cpp`
*   `mlp_base.cpp`
*   `model_utils.cpp`
*   `nn_base.cpp`
*   `output_layers.cpp`
*   `policy.cpp`

```mermaid
graph TD
    A["src/CMakeLists.txt"] --> B["add_subdirectory(model)"]
    B --> C["src/model/CMakeLists.txt"]
    C --> D["target_sources(cpprl PRIVATE ...)"]
    C --> E{"CPPRL_BUILD_TESTS?"}
    E -- "Yes" --> F["target_sources(cpprl_tests PRIVATE ...)"]
    F --> G["cnn_base.cpp"]
    F --> H["mlp_base.cpp"]
    F --> I["model_utils.cpp"]
    F --> J["nn_base.cpp"]
    F --> K["output_layers.cpp"]
    F --> L["policy.cpp"]
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: src/model CMakeLists.txt Source Management**
Sources:
[src/model/CMakeLists.txt:1-21]()

### `src/third_party/CMakeLists.txt`
This file handles the inclusion of third-party source files. Currently, it specifically adds `doctest.cpp` to the `cpprl_tests` executable if `CPPRL_BUILD_TESTS` is enabled [src/third_party/CMakeLists.txt:1-6](). This ensures that the `doctest` testing framework's implementation is compiled only when tests are being built. The `doctest.h` header is a single-header testing framework [src/third_party/doctest.h:1-4]().

Sources:
[src/third_party/CMakeLists.txt:1-6]()
[src/third_party/doctest.h:1-4]()

---

# Page: Tests and Static Analysis

# Tests and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CppCheckSuppressions.txt](CppCheckSuppressions.txt)
- [appveyor.yml](appveyor.yml)
- [src/third_party/CMakeLists.txt](src/third_party/CMakeLists.txt)
- [src/third_party/doctest.h](src/third_party/doctest.h)

</details>



This page details the testing and static analysis methodologies employed in the `pytorch-cpp-rl` codebase. It covers the use of the `doctest` framework for inline unit testing, the `cppcheck` static analysis tool with its custom suppression rules, and the continuous integration (CI) pipelines configured for Travis CI and AppVeyor.

## Doctest Inline Test Pattern

The `pytorch-cpp-rl` project utilizes `doctest` as its unit testing framework. `doctest` is a lightweight, feature-rich C++ single-header testing framework that supports inline test definitions. This allows tests to be written directly alongside the code they are testing, promoting better code-test proximity and maintainability.

The `doctest` framework is included as a third-party dependency [src/third_party/doctest.h:1-137](). The `cpprl_tests` executable target is configured to include `doctest.cpp` [src/third_party/CMakeLists.txt:1-6]() when the `CPPRL_BUILD_TESTS` CMake option is enabled.

Tests are typically defined using macros like `DOCTEST_TEST_CASE` and `DOCTEST_CHECK`. When the `cpprl_tests` executable is run, it discovers and executes all defined test cases.

Sources:
* [src/third_party/CMakeLists.txt:1-6]()
* [src/third_party/doctest.h:1-137]()

## Cppcheck 'check' Target and Suppressions

`cppcheck` is a static analysis tool used to detect bugs and suspicious constructs in C++ code. The project integrates `cppcheck` into its build system through a custom `check` target in the `Makefile` generated by CMake.

### `check` Target

The `check` target is executed as part of the Travis CI pipeline [.travis.yml:38](). This ensures that static analysis is performed on every push or pull request, helping to maintain code quality.

### Suppressions

To manage `cppcheck` warnings and avoid false positives or irrelevant issues, a suppression file `CppCheckSuppressions.txt` is used. This file lists specific checks or patterns to ignore.

The suppressions include:
*   `functionConst`: Suppresses warnings related to `const` correctness for functions.
*   `missingInclude`: Ignores warnings about missing include directives, which can sometimes be false positives in complex build environments.
*   `unmatchedSuppression`: Suppresses warnings about suppressions that don't match any actual issues.
*   `unusedFunction`: Ignores warnings for functions that `cppcheck` might incorrectly identify as unused.
*   `*:*/lib/*`: Suppresses all warnings within directories named `lib` at any depth.
*   `*:*/third_party/*`: Suppresses all warnings within directories named `third_party` at any depth. This is particularly useful for external libraries where direct modification of code to fix `cppcheck` warnings is not feasible or desirable.

Sources:
* [CppCheckSuppressions.txt:1-6]()
* [.travis.yml:38]()

## Travis/AppVeyor Pipelines

The project uses both Travis CI and AppVeyor for continuous integration, covering Linux/macOS and Windows environments, respectively. These pipelines automate the build, test, and static analysis processes.

### Travis CI Pipeline

The Travis CI pipeline is configured in `.travis.yml`. It targets Linux environments and uses `gcc` as the compiler.

```mermaid
graph TD
    A[Start Travis CI] --> B{Load Git Submodules};
    B --> C[Install CMake >= 3.10.0];
    C --> D[Install LibTorch];
    D --> E[Install Cppcheck];
    E --> F[Print Compiler Versions];
    F --> G[Create Build Directory];
    G --> H[Run CMake];
    H --> I[Build Project];
    I --> J[Run Tests: cpprl_tests];
    J --> K[Run Cppcheck: make check];
    K --> L[End Travis CI];
```
**Travis CI Pipeline Flow**

Sources:
* [.travis.yml:1-38]()

Key steps in the Travis CI pipeline:
1.  **Submodule Initialization**: Git submodules are updated and initialized [.travis.yml:17-18](). A `sed` command is used to replace `git@github.com:` with `https://github.com/` for submodule URLs, ensuring compatibility with various network configurations [.travis.yml:17]().
2.  **CMake Installation**: A specific version of CMake (3.10.0) is downloaded and installed [.travis.yml:20-22]().
3.  **LibTorch Installation**: The CPU version of LibTorch is downloaded and unzipped to `/tmp/libtorch` [.travis.yml:23-24]().
4.  **Cppcheck Installation**: `cppcheck` is cloned, built, and installed from source [.travis.yml:25-27]().
5.  **Build**: The project is built using CMake and `make` [.travis.yml:32-34]().
6.  **Tests**: The `cpprl_tests` executable is run to execute all unit tests [.travis.yml:36]().
7.  **Static Analysis**: The `make check` command is executed to run `cppcheck` [.travis.yml:38]().

### AppVeyor Pipeline

The AppVeyor pipeline is configured in `appveyor.yml`. It targets Windows environments and uses Visual Studio 2017.

```mermaid
graph TD
    A[Start AppVeyor CI] --> B{Load Git Submodules};
    B --> C[Install LibTorch];
    C --> D[Set PATH for LibTorch];
    D --> E[Create Build Directory];
    E --> F[Run CMake with Visual Studio Generator];
    F --> G[Build Project: cmake --build . --config Release];
    G --> H[Change Directory to Release];
    H --> I[Run Tests: cpprl_tests.exe];
    I --> J[End AppVeyor CI];
```
**AppVeyor CI Pipeline Flow**

Sources:
* [appveyor.yml:1-30]()

Key steps in the AppVeyor pipeline:
1.  **Submodule Initialization**: Similar to Travis, git submodules are updated and initialized [appveyor.yml:13-14]().
2.  **LibTorch Installation**: The CPU version of LibTorch for Windows is downloaded, unzipped to `C:\`, and its `lib` directory is added to the system `PATH` [appveyor.yml:15-18]().
3.  **Build**: CMake is used to generate Visual Studio 2017 project files, and then the project is built in `Release` configuration [appveyor.yml:20-25]().
4.  **Tests**: The `cpprl_tests.exe` executable is run from the `Release` directory to execute unit tests [appveyor.yml:29-30]().

Sources:
* [appveyor.yml:1-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [imgs/lunar_lander.gif](imgs/lunar_lander.gif)
- [include/cpprl/algorithms/algorithm.h](include/cpprl/algorithms/algorithm.h)
- [include/cpprl/algorithms/ppo.h](include/cpprl/algorithms/ppo.h)
- [include/cpprl/generators/recurrent_generator.h](include/cpprl/generators/recurrent_generator.h)
- [include/cpprl/storage.h](include/cpprl/storage.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/algorithms/CMakeLists.txt](src/algorithms/CMakeLists.txt)
- [src/generators/CMakeLists.txt](src/generators/CMakeLists.txt)
- [src/model/policy.cpp](src/model/policy.cpp)
- [src/storage.cpp](src/storage.cpp)

</details>



This page provides definitions for key terms used in the `pytorch-cpp-rl` codebase, covering both general Reinforcement Learning (RL) concepts and specific implementation details. Each definition includes pointers to relevant code sections for deeper understanding.

## Reinforcement Learning Terms

### PPO (Proximal Policy Optimization)
PPO is a family of reinforcement learning algorithms that optimize a "clipped" surrogate objective function to ensure that policy updates do not deviate too far from the previous policy. This helps in stabilizing training. The `cpprl` implementation of PPO can be found in `cpprl::PPO` [include/cpprl/algorithms/ppo.h:15-37](). It uses an Adam optimizer [include/cpprl/algorithms/ppo.h:21]() and supports parameters like `clip_param`, `num_epoch`, `num_mini_batch`, and various loss coefficients [include/cpprl/algorithms/ppo.h:25-34]().

Sources:
* [include/cpprl/algorithms/ppo.h:15-37]()
* [include/cpprl/algorithms/ppo.h:21]()
* [include/cpprl/algorithms/ppo.h:25-34]()
* [src/algorithms/CMakeLists.txt:1-5]()

### A2C (Advantage Actor-Critic)
A2C is a synchronous, deterministic variant of the Actor-Critic algorithm. It uses multiple parallel agents to collect experiences, which are then used to update a single global policy. The `cpprl` codebase includes an A2C implementation.

Sources:
* [src/algorithms/CMakeLists.txt:1-5]()

### GAE (Generalized Advantage Estimation)
GAE is a method for estimating the advantage function in actor-critic methods. It provides a way to balance the bias-variance trade-off in advantage estimation by using a weighted average of n-step returns. In `cpprl`, GAE is computed within the `RolloutStorage::compute_returns` method [src/storage.cpp:113-131]().

Sources:
* [src/storage.cpp:113-131]()

### Rollout
A rollout refers to a sequence of states, actions, rewards, and other relevant information collected by an agent interacting with an environment over a certain number of steps. In `cpprl`, rollouts are stored and managed by the `RolloutStorage` class [include/cpprl/storage.h:13-73](). This class holds tensors for observations, hidden states, rewards, value predictions, returns, action log probabilities, actions, and masks [include/cpprl/storage.h:16-17]().

Sources:
* [include/cpprl/storage.h:13-73]()
* [include/cpprl/storage.h:16-17]()
* [src/storage.cpp:15-49]()

### Mask
In the context of recurrent policies or environments with episodes that can terminate, a mask is a tensor used to indicate whether an episode has ended. A mask value of 0 typically signifies the end of an episode, which resets the hidden state of the recurrent neural network. In `cpprl`, masks are stored in `RolloutStorage` [include/cpprl/storage.h:17]() and are used in the `PolicyImpl::act` and `PolicyImpl::evaluate_actions` methods [src/model/policy.cpp:52-54, 83-85]() to handle recurrent hidden states.

Sources:
* [include/cpprl/storage.h:17]()
* [src/model/policy.cpp:52-54]()
* [src/model/policy.cpp:83-85]()
* [src/storage.cpp:48]()

### Hidden State
The hidden state refers to the internal memory of a recurrent neural network (RNN), such as a GRU. It captures information from past observations and influences future predictions. In `cpprl`, hidden states are managed by the `NNBase` class and stored in `RolloutStorage` [include/cpprl/storage.h:16](). The `PolicyImpl::act` method takes `rnn_hxs` (recurrent hidden states) as an input and returns updated hidden states [src/model/policy.cpp:52-81]().

Sources:
* [include/cpprl/storage.h:16]()
* [src/model/policy.cpp:52-81]()
* [src/storage.cpp:28-29]()

## Codebase-Specific Terms

### ActionSpace
The `ActionSpace` struct [include/cpprl/spaces.h]() defines the characteristics of the environment's action space, including its `type` (e.g., "Discrete", "Box", "MultiBinary") and `shape`. This information is crucial for constructing the appropriate output layer for the policy network [src/model/policy.cpp:22-41]() and for handling actions within `RolloutStorage` [src/storage.cpp:35-47]().

Sources:
* [include/cpprl/spaces.h]()
* [src/model/policy.cpp:22-41]()
* [src/storage.cpp:35-47]()

### UpdateDatum
The `UpdateDatum` struct [include/cpprl/algorithms/algorithm.h:10-13]() is a simple structure used to encapsulate a named float value, typically representing a metric or loss component from an algorithm's update step. Algorithms like PPO return a vector of `UpdateDatum` objects after an update [include/cpprl/algorithms/ppo.h:36](), allowing for flexible logging and monitoring of various training statistics.

Sources:
* [include/cpprl/algorithms/algorithm.h:10-13]()
* [include/cpprl/algorithms/ppo.h:36]()

### NNBase
`NNBase` is an abstract base class for the neural network architectures that extract features from observations. It defines the interface for the forward pass and provides methods to query the output size and whether the network is recurrent. Concrete implementations like `MlpBase` and `CnnBase` inherit from `NNBase`. The `PolicyImpl` class holds a shared pointer to an `NNBase` object [src/model/policy.cpp:19]().

Sources:
* [src/model/policy.cpp:19]()

### OutputLayer
`OutputLayer` is an abstract base class that maps the features extracted by an `NNBase` to a probability distribution over actions. Different `OutputLayer` implementations exist for various action space types: `CategoricalOutput` for discrete actions [src/model/policy.cpp:25-26](), `NormalOutput` for continuous (Box) actions [src/model/policy.cpp:29-30](), and `BernoulliOutput` for multi-binary actions [src/model/policy.cpp:33-34](). The `PolicyImpl` class uses an `OutputLayer` to generate action distributions [src/model/policy.cpp:42]().

Sources:
* [src/model/policy.cpp:25-26]()
* [src/model/policy.cpp:29-30]()
* [src/model/policy.cpp:33-34]()
* [src/model/policy.cpp:42]()

### Generator
The `Generator` is an abstract base class [include/cpprl/generators/generator.h]() that defines an interface for iterating over mini-batches of data from `RolloutStorage`. There are two concrete implementations: `FeedForwardGenerator` for non-recurrent policies and `RecurrentGenerator` [include/cpprl/generators/recurrent_generator.h:9-15]() for recurrent policies, which handles sequence batching. `RolloutStorage` provides methods to create instances of these generators [src/storage.cpp:146-160]().

#### Generator Class Hierarchy
```mermaid
classDiagram
    class Generator {
        <<abstract>>
        +done() bool
        +next() MiniBatch
    }
    class FeedForwardGenerator {
        +FeedForwardGenerator(...)
        +done() bool
        +next() MiniBatch
    }
    class RecurrentGenerator {
        +RecurrentGenerator(...)
        +done() bool
        +next() MiniBatch
    }

    Generator <|-- FeedForwardGenerator
    Generator <|-- RecurrentGenerator
```
Sources:
* [include/cpprl/generators/generator.h]()
* [include/cpprl/generators/recurrent_generator.h:9-15]()
* [src/storage.cpp:146-160]()
* [src/generators/CMakeLists.txt:1-5]()

### RunningMeanStd
`RunningMeanStd` is a utility class used for tracking the running mean and standard deviation of a stream of data. This is typically used for observation normalization or reward normalization. It maintains `mean`, `variance`, and `count` statistics.

Sources:
* [src/CMakeLists.txt:5]()

### Communicator
The `Communicator` class is responsible for handling communication between the C++ agent and the Python Gym server. It uses ZeroMQ for message passing and MessagePack for serialization. This class abstracts away the networking details, allowing the C++ agent to interact with Gym environments as if they were local.

Sources:
* [README.md:11-12]()

### doctest
`doctest` is a lightweight C++ testing framework used in `cpprl` for unit testing. Tests are often placed directly within the source files alongside the code they test, as seen in `RolloutStorage` [src/storage.cpp:579-582]() and `PolicyImpl` [src/model/policy.cpp:152-153](). This inline testing approach helps ensure that tests are kept up-to-date with the code.

Sources:
* [src/storage.cpp:579-582]()
* [src/model/policy.cpp:152-153]()
* [README.md:71]()

### LibTorch
LibTorch is the C++ frontend for PyTorch, providing a comprehensive library for building and deploying deep learning models in C++. `cpprl` is built entirely on LibTorch [README.md:7](), leveraging its tensor operations, automatic differentiation, and neural network modules. All tensor manipulations and model definitions in `cpprl` are done using LibTorch APIs.

Sources:
* [README.md:7]()
* [README.md:49]()