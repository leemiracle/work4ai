<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 7 Submission Systems · fetched 2026-12-07 -->

# Submission Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [examples/submission.py](examples/submission.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)
- [osim/redis/__init__.py](osim/redis/__init__.py)
- [osim/redis/client.py](osim/redis/client.py)
- [osim/redis/messages.py](osim/redis/messages.py)
- [osim/redis/service.py](osim/redis/service.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document describes the three methods available for submitting controller solutions to the osim-rl challenges. These systems enable remote evaluation of controllers on standardized environments, ensuring fair comparison across submissions. For details about specific challenges and their evaluation criteria, see [Challenge Documentation](#9). For information about implementing controllers, see [Control Approaches](#8).

---

## Overview

The osim-rl repository provides three distinct pathways for submitting and evaluating controller solutions:

1. **HTTP Client** - Controller runs locally while environment runs on AIcrowd's remote server
2. **Redis Service** - Message-based architecture for containerized parallel evaluation  
3. **Docker Container** - Package entire controller and dependencies for reproducible evaluation

Each method serves different use cases with trade-offs in deployment complexity, evaluation throughput, and code privacy.

**Sources:** [README.md:81-86](), [examples/submission.py:1-28]()

---

## Submission Method Comparison

| Method | Controller Location | Environment Location | Communication | Use Case | Code Privacy |
|--------|-------------------|---------------------|---------------|----------|-------------|
| HTTP Client | Local machine | AIcrowd server | HTTP/JSON | Quick testing, keep code private | High - code stays local |
| Redis Service | Docker container | Docker container | Redis/msgpack | High-throughput parallel evaluation | Low - runs in evaluator |
| Docker Container | Docker container | Docker container | In-process | Official competition submission | Medium - packaged but isolated |

**Sources:** [README.md:81-86](), [osim/http/client.py:1-109](), [osim/redis/client.py:1-153]()

---

## HTTP Client Submission

### Architecture Overview

```mermaid
graph TB
    subgraph "Local Machine"
        Controller["Controller<br/>my_controller(obs)"]
        HTTPClient["osim.http.client.Client"]
    end
    
    subgraph "AIcrowd Server<br/>osim-rl-grader.aicrowd.com"
        APIEndpoint["/v1/envs/ Endpoints"]
        EnvInstance["Environment Instance<br/>L2M2019Env"]
        Monitor["Monitor System<br/>Episode Recording"]
    end
    
    Controller --> |"action"| HTTPClient
    HTTPClient --> |"POST /v1/envs/<br/>token, env_id"| APIEndpoint
    APIEndpoint --> |"instance_id"| HTTPClient
    
    HTTPClient --> |"POST /v1/envs/{id}/step<br/>action"| APIEndpoint
    APIEndpoint --> |"observation, reward, done"| HTTPClient
    
    HTTPClient --> |"POST /v1/envs/{id}/reset"| APIEndpoint
    EnvInstance --> Monitor
    
    HTTPClient --> |"POST /v1/envs/{id}/monitor/close<br/>submit()"| APIEndpoint
    Monitor --> |"total_reward"| HTTPClient
```

**Sources:** [osim/http/client.py:1-109](), [examples/submission.py:1-28]()

### Client Class Interface

The `osim.http.client.Client` class provides the HTTP-based submission interface:

```python
Client(remote_base)  # remote_base = "http://osim-rl-grader.aicrowd.com/"
```

#### Key Methods

| Method | Route | Parameters | Returns | Description |
|--------|-------|-----------|---------|-------------|
| `env_create(token, env_id)` | `POST /v1/envs/` | token, env_id, version | observation | Creates environment instance with authentication |
| `env_reset()` | `POST /v1/envs/{id}/reset/` | None | observation | Resets current episode |
| `env_step(action, render)` | `POST /v1/envs/{id}/step/` | action, render | [obs, reward, done, info] | Executes one simulation step |
| `submit()` | `POST /v1/envs/{id}/monitor/close/` | None | total_reward | Finalizes submission and retrieves score |

**Sources:** [osim/http/client.py:13-109]()

### Authentication and Session Management

The HTTP client uses token-based authentication and maintains persistent sessions:

- **Token Authentication**: AIcrowd API key passed to `env_create()` [osim/http/client.py:50-61]()
- **Session Management**: Uses `requests.Session()` with `Content-type: application/json` headers [osim/http/client.py:19-20]()
- **Instance Tracking**: Server returns `instance_id` which is stored and used in subsequent requests [osim/http/client.py:59]()
- **Version Validation**: Client sends package version using `pkg_resources.get_distribution("osim-rl").version` [osim/http/client.py:54]()

**Sources:** [osim/http/client.py:17-61]()

### Error Handling

The client includes structured error handling with custom `ServerError` exceptions:

```python
class ServerError(Exception):
    def __init__(self, message, status_code=None)
```

Error detection logic [osim/http/client.py:23-35]():
1. Attempts to parse JSON response
2. If status code ≠ 200 and response contains "message" field, raises `ServerError`
3. Otherwise calls `resp.raise_for_status()` for default HTTP error handling

**Sources:** [osim/http/client.py:23-35](), [osim/http/client.py:102-109]()

### Usage Example

```python
from osim.http.client import Client

remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "your_api_key_here"  # From https://www.aicrowd.com profile

client = Client(remote_base)
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

while True:
    action = my_controller(observation)  # Your controller logic
    [observation, reward, done, info] = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:  # No more episodes
            break

client.submit()  # Finalize and get total reward
```

**Sources:** [examples/submission.py:1-28]()

---

## Redis Service Architecture

### System Components

The Redis-based submission system consists of three components working through a Redis server:

```mermaid
graph TB
    subgraph "Controller Container"
        UserController["User Controller"]
        RedisClient["osim.redis.client.Client"]
    end
    
    subgraph "Redis Server"
        CommandChannel["command_channel<br/>osim-rl::service_id::commands"]
        ResponseChannels["response_channels<br/>osim-rl::service_id::response::{hash}"]
    end
    
    subgraph "Evaluator Container"
        RedisService["OsimRlRedisService"]
        L2M2019["L2M2019Env"]
        SeedMap["Seed Map<br/>11,22,33,..."]
    end
    
    UserController --> |"action"| RedisClient
    RedisClient --> |"LPUSH<br/>msgpack payload"| CommandChannel
    
    CommandChannel --> |"BRPOP<br/>blocking read"| RedisService
    RedisService --> |"env.step()"| L2M2019
    RedisService --> |"uses"| SeedMap
    
    L2M2019 --> |"observation, reward"| RedisService
    RedisService --> |"RPUSH<br/>msgpack response"| ResponseChannels
    ResponseChannels --> |"BLPOP<br/>blocking read"| RedisClient
```

**Sources:** [osim/redis/client.py:1-153](), [osim/redis/service.py:1-325]()

### Redis Client Implementation

The `osim.redis.client.Client` class [osim/redis/client.py:19-153]() provides the client-side interface:

#### Connection Configuration

| Parameter | Default | Environment Variable | Description |
|-----------|---------|---------------------|-------------|
| `remote_host` | `'127.0.0.1'` | - | Redis server hostname |
| `remote_port` | `6379` | - | Redis server port |
| `remote_db` | `0` | - | Redis database number |
| `remote_password` | `None` | - | Redis authentication |
| `service_id` | `"osim_rl_redis_service_id"` | `osim_rl_redis_service_id` | Service identifier |

**Sources:** [osim/redis/client.py:35-42]()

#### Message Protocol

All communication uses msgpack serialization with numpy array support [osim/redis/client.py:7-9]():

```python
import msgpack
import msgpack_numpy as m
m.patch()  # Enables numpy array serialization
```

**Request Structure:**
```python
{
    'type': 'OSIM_RL.ENV_STEP',
    'payload': {'action': [0.5, 0.3, ...]},
    'response_channel': 'osim-rl::service_id::response::random_hash'
}
```

**Response Structure:**
```python
{
    'type': 'OSIM_RL.ENV_STEP_RESPONSE',
    'payload': {
        'observation': [...],
        'reward': 0.1,
        'done': False,
        'info': {}
    }
}
```

**Sources:** [osim/redis/client.py:56-88](), [osim/redis/messages.py:1-13]()

#### Client Methods

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Redis
    participant S as Service
    
    Note over C,S: Handshake
    C->>R: LPUSH PING
    R->>S: BRPOP PING
    S->>R: RPUSH PONG
    R->>C: BLPOP PONG
    
    Note over C,S: Environment Creation
    C->>R: LPUSH ENV_CREATE
    R->>S: BRPOP ENV_CREATE
    S->>S: env = L2M2019Env(seed=seed_map[0])
    S->>R: RPUSH observation
    R->>C: BLPOP observation
    
    Note over C,S: Episode Loop
    loop Each Step
        C->>R: LPUSH ENV_STEP + action
        R->>S: BRPOP ENV_STEP
        S->>S: env.step(action)
        S->>R: RPUSH [obs, reward, done, info]
        R->>C: BLPOP [obs, reward, done, info]
    end
    
    Note over C,S: Reset for Next Simulation
    C->>R: LPUSH ENV_RESET
    R->>S: BRPOP ENV_RESET
    S->>S: env.reset(seed=seed_map[1])
    S->>R: RPUSH observation or False
    R->>C: BLPOP observation or False
    
    Note over C,S: Final Submission
    C->>R: LPUSH ENV_SUBMIT
    R->>S: BRPOP ENV_SUBMIT
    S->>S: Calculate mean_reward
    S->>R: RPUSH {mean_reward, times}
    R->>C: BLPOP results
```

**Sources:** [osim/redis/client.py:90-153](), [osim/redis/service.py:100-298]()

### Redis Service Implementation

The `OsimRlRedisService` class [osim/redis/service.py:22-325]() runs the server-side evaluation logic:

#### Service Configuration

```python
OsimRlRedisService(
    osim_rl_redis_service_id='osim_rl_redis_service_id',
    seed_map=False,           # Comma-separated seeds: "11,22,33"
    max_steps=1000,           # Maximum steps per episode
    remote_host='127.0.0.1',
    remote_port=6379,
    remote_db=0,
    remote_password=None,
    difficulty=1,             # Environment difficulty level
    max_obstacles=10,
    visualize=False,
    report=None,
    verbose=False
)
```

**Sources:** [osim/redis/service.py:23-63]()

#### Seed Map Management

The service uses a seed map to ensure reproducible evaluation across multiple episodes [osim/redis/service.py:65-73]():

- **Initialization**: Parses comma-separated seed string (e.g., "11,22,33") into integer array
- **Episode Tracking**: Uses `simulation_count` as index into `seed_map`
- **Reset Logic**: When `ENV_RESET` is received, increments counter and resets with next seed
- **Completion**: Returns `False` observation when `simulation_count >= len(seed_map)`

**Sources:** [osim/redis/service.py:65-73](), [osim/redis/service.py:175-207]()

#### Timeout Handling

Each step has a 20-minute timeout using the `timeout_decorator` library [osim/redis/service.py:13-19]():

```python
PER_STEP_TIMEOUT = 20*60  # 20 minutes

@timeout_decorator.timeout(PER_STEP_TIMEOUT)
def get_next_command(self, _redis):
    command = _redis.brpop(self.command_channel)[1]
    return command
```

If timeout occurs, raises `TimeoutError` with current step and simulation information [osim/redis/service.py:107-108]().

**Sources:** [osim/redis/service.py:13-19](), [osim/redis/service.py:95-108]()

#### Reward Tracking and Submission

The service tracks cumulative statistics across all simulations [osim/redis/service.py:51-54]():

- `reward`: Total cumulative reward across all simulations
- `simualation_rewards`: List of per-episode total rewards
- `simulation_times`: List of wall-clock time per episode

On `ENV_SUBMIT`, calculates and returns [osim/redis/service.py:269-285]():
```python
{
    'mean_reward': float(total_reward) / len(seed_map),
    'simulation_rewards': [reward1, reward2, ...],
    'simulation_times': [time1, time2, ...]
}
```

**Sources:** [osim/redis/service.py:51-54](), [osim/redis/service.py:269-285]()

#### Command Processing Loop

The service runs an infinite loop processing commands [osim/redis/service.py:100-298]():

1. **Blocking Read**: Waits for command on `command_channel` with timeout
2. **Command Dispatch**: Routes to handler based on message type
3. **State Management**: Tracks whether environment is available (`env_available` flag)
4. **Error Handling**: Catches exceptions and returns ERROR responses
5. **Response Publishing**: Pushes result to client's unique response channel

**Sources:** [osim/redis/service.py:100-298]()

### Message Types Reference

Defined in `osim.redis.messages.OSIM_RL` [osim/redis/messages.py:1-13]():

| Message Type | Direction | Payload | Description |
|-------------|-----------|---------|-------------|
| `PING` | Client → Service | `{}` | Initial handshake request |
| `PONG` | Service → Client | `{}` | Handshake acknowledgment |
| `ENV_CREATE` | Client → Service | `{}` | Create new environment instance |
| `ENV_CREATE_RESPONSE` | Service → Client | `{'observation': [...]}` | Initial observation |
| `ENV_RESET` | Client → Service | `{}` | Reset to next episode |
| `ENV_RESET_RESPONSE` | Service → Client | `{'observation': [...] or False}` | Reset observation or end signal |
| `ENV_STEP` | Client → Service | `{'action': [...]}` | Execute one simulation step |
| `ENV_STEP_RESPONSE` | Service → Client | `{'observation', 'reward', 'done', 'info'}` | Step results |
| `ENV_SUBMIT` | Client → Service | `{}` | Request final results |
| `ENV_SUBMIT_RESPONSE` | Service → Client | `{'mean_reward', 'simulation_rewards', 'simulation_times'}` | Evaluation summary |
| `ERROR` | Service → Client | `error_message` | Error description |

**Sources:** [osim/redis/messages.py:1-13]()

### Running the Service

Command-line usage [osim/redis/service.py:300-325]():

```bash
python -m osim.redis.service \
    --port 6379 \
    --service_id osim_rl_redis_service_id \
    --seed_map "11,22,33"
```

The service will:
1. Connect to Redis at specified port
2. Listen on `osim-rl::osim_rl_redis_service_id::commands`
3. Run 3 evaluations (one per seed)
4. Return mean reward and statistics

**Sources:** [osim/redis/service.py:300-325]()

---

## Docker Container Submission

### Overview

Docker container submission packages the entire controller environment for reproducible evaluation. This is the primary method for official challenge submissions on AIcrowd.

**Container Requirements:**
- Base image with OpenSim and osim-rl installed
- Controller code and dependencies
- Entry point that uses either HTTP client or Redis client
- Environment variables for configuration

### Starter Kit

The official starter kit is located at:
```
https://github.com/stanfordnmbl/neurips2019-learning-to-move-starter-kit
```

Alternatively, use AIcrowd's maintained version:
```
https://github.com/AIcrowd/neurips2019-learning-to-move-starter-kit
```

**Sources:** [README.md:83-86]()

### Environment Variables

Docker containers typically use environment variables for configuration:

| Variable | Purpose | Example |
|----------|---------|---------|
| `osim_rl_redis_service_id` | Redis service identifier | `"osim_rl_redis_service_id"` |
| `CROWDAI_BLOCKING_SUBMIT` | Block container after submission | `"true"` |

The blocking submit feature prevents container termination until evaluator decides [osim/redis/client.py:144-152]():
```python
if os.getenv("CROWDAI_BLOCKING_SUBMIT"):
    while True:
        time.sleep(10)  # Wait indefinitely
```

**Sources:** [osim/redis/client.py:39-41](), [osim/redis/client.py:144-152]()

### Submission Workflow

```mermaid
graph LR
    subgraph "Development"
        LocalCode["Local Controller<br/>Development & Testing"]
        Dockerfile["Dockerfile<br/>+ requirements.txt"]
    end
    
    subgraph "Build & Push"
        DockerBuild["docker build -t<br/>username/controller"]
        DockerPush["docker push<br/>to registry"]
    end
    
    subgraph "AIcrowd Evaluation"
        PullImage["Pull Docker Image"]
        RunContainer["Run Container<br/>with Redis/HTTP client"]
        Evaluate["Evaluate on<br/>Seed Map"]
        Results["Compute Score"]
    end
    
    LocalCode --> Dockerfile
    Dockerfile --> DockerBuild
    DockerBuild --> DockerPush
    DockerPush --> PullImage
    PullImage --> RunContainer
    RunContainer --> Evaluate
    Evaluate --> Results
```

**Sources:** [README.md:83-86]()

---

## Communication Protocols

### HTTP Protocol Details

The HTTP client communicates using REST API endpoints with JSON payloads:

**Request Format:**
```python
POST {remote_base}/v1/envs/
Content-Type: application/json

{
    "env_id": "L2M2019Env",
    "token": "api_key_here",
    "version": "3.0.11"
}
```

**Response Format:**
```python
{
    "instance_id": "unique_id_12345"
}
```

All subsequent requests use the `instance_id` in the URL path.

**Sources:** [osim/http/client.py:37-48](), [osim/http/client.py:50-61]()

### Redis Protocol Details

The Redis-based protocol uses blocking queue operations:

**Client Push (Left Side):**
```python
_redis.lpush(command_channel, msgpack.packb(request))
```

**Service Pop (Right Side):**
```python
command = _redis.brpop(command_channel)[1]  # Blocks until available
```

**Service Push (Right Side):**
```python
_redis.rpush(response_channel, msgpack.packb(response))
```

**Client Pop (Left Side):**
```python
response = _redis.blpop(response_channel)[1]  # Blocks until available
```

This ensures FIFO ordering and thread-safe communication.

**Sources:** [osim/redis/client.py:72-88](), [osim/redis/service.py:96-98]()

### Data Serialization

| Protocol | Format | Library | Array Support | Use Case |
|----------|--------|---------|--------------|----------|
| HTTP | JSON | `json` module | Lists only (converted from numpy) | Human-readable, debugging |
| Redis | msgpack | `msgpack` + `msgpack_numpy` | Native numpy arrays | Performance, binary efficiency |

**msgpack with numpy support** [osim/redis/client.py:7-9]():
```python
import msgpack
import msgpack_numpy as m
m.patch()  # Enables automatic numpy array handling
```

**Sources:** [osim/http/client.py:4](), [osim/redis/client.py:7-9]()

---

## Dependencies

The submission systems require the following packages [setup.py:22](), [requirements.txt:1-6]():

| Package | Version | Purpose |
|---------|---------|---------|
| `requests` | - | HTTP client communication |
| `redis` | ≥2.10.6 | Redis client library |
| `msgpack` | ≥0.6.1 | Binary serialization |
| `msgpack-numpy` | ≥0.4.4.3 | Numpy array serialization |
| `timeout-decorator` | ≥0.4.0 | Step timeout enforcement |

**Sources:** [setup.py:22](), [requirements.txt:1-6]()

---

