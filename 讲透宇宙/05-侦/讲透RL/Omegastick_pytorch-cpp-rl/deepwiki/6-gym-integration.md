<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 6 Gym Integration · fetched 2026-12-07 -->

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

