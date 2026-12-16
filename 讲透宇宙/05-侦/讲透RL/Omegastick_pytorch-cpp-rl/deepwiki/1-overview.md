<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 1 Overview · fetched 2026-12-07 -->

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

