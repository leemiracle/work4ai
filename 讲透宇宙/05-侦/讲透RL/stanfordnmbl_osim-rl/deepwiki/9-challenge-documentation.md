<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 9 Challenge Documentation · fetched 2026-12-07 -->

# Challenge Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_docs/faq.md](docs/_docs/faq.md)
- [docs/_docs/models/advanced.md](docs/_docs/models/advanced.md)
- [docs/_docs/models/index.md](docs/_docs/models/index.md)
- [docs/_docs/models/interface.md](docs/_docs/models/interface.md)
- [docs/_docs/nips2018/evaluation.md](docs/_docs/nips2018/evaluation.md)
- [docs/_docs/nips2018/index.md](docs/_docs/nips2018/index.md)
- [docs/_docs/nips2018/submission.md](docs/_docs/nips2018/submission.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [docs/_docs/training.md](docs/_docs/training.md)
- [examples/submission.py](examples/submission.py)

</details>



This document provides an overview of the competitive challenges hosted using the osim-rl platform. Each challenge targets specific locomotion and motor control problems using biomechanically accurate musculoskeletal models. For technical details on environment implementations, see [Environments Reference](#4). For submission mechanics, see [Submission Systems](#7).

---

## Overview of Challenge Series

The osim-rl repository has hosted three major reinforcement learning challenges in collaboration with leading AI conferences, each advancing in complexity and scope:

| Challenge | Conference | Year | Environment | Model Complexity | Duration | Primary Task |
|-----------|-----------|------|-------------|------------------|----------|--------------|
| Learning to Run | NIPS | 2017 | `L2RunEnv` | 9 DOF, 18 muscles | 3 seconds | Maximize distance traveled |
| AI for Prosthetics | NIPS | 2018 | `ProstheticsEnv` | 14 DOF, 19 muscles | 3 seconds | Match target velocity (3 m/s) |
| Learn to Move - Walk Around | NeurIPS | 2019 | `L2M2019Env` | 8 DOF, 22 muscles | 10-25 seconds | Navigate to velocity targets |

Each challenge introduces additional complexity: the 2017 challenge established basic running capabilities, the 2018 challenge added prosthetic modeling and velocity tracking, and the 2019 challenge added 3D navigation with dynamic target fields.

**Sources:** [README.md:1-21](), [docs/_docs/models/index.md:23-43]()

---

## Scientific Objectives

The challenges serve dual purposes across neuromechanics and machine learning research communities:

```mermaid
graph TB
    Challenge["osim-rl Challenge Platform"]
    
    subgraph "Research Domains"
        NM["Neuromechanics Research"]
        ML["Machine Learning Research"]
    end
    
    subgraph "Neuromechanics Topics"
        MotorControl["Motor control models<br/>Reflex circuits<br/>Spinal control"]
        Biomechanics["Musculoskeletal biomechanics<br/>Muscle properties<br/>Joint mechanics"]
        Assistive["Assistive devices<br/>Prosthetics design<br/>Exoskeletons"]
        Pathology["Gait pathology<br/>Muscle deficits<br/>Age-related changes"]
    end
    
    subgraph "Machine Learning Topics"
        RL["Reinforcement learning<br/>Novel algorithms<br/>Sample efficiency"]
        Imitation["Imitation learning<br/>Learning from demonstrations<br/>Human motion data"]
        Rewards["Reward engineering<br/>Natural behavior emergence<br/>Energy efficiency"]
        Control["Control structures<br/>Hierarchical policies<br/>Task decomposition"]
    end
    
    Challenge --> NM
    Challenge --> ML
    
    NM --> MotorControl
    NM --> Biomechanics
    NM --> Assistive
    NM --> Pathology
    
    ML --> RL
    ML --> Imitation
    ML --> Rewards
    ML --> Control
```

**Neuromechanics Objectives:**
- Develop biologically plausible motor control models
- Investigate optimality principles in human locomotion
- Design and evaluate assistive devices
- Model gait pathologies and rehabilitation strategies

**Machine Learning Objectives:**
- Advance reinforcement learning algorithms for high-dimensional continuous control
- Develop sample-efficient learning methods
- Design reward functions that produce natural movement
- Create hierarchical and structured control policies

**Sources:** [docs/_docs/nips2019/track_NM.md:9-21](), [docs/_docs/nips2019/track_ML.md:9-20]()

---

## Competition Structure and Tracks

### NeurIPS 2019 Structure

The most recent challenge features a multi-track structure with separate evaluation criteria:

```mermaid
graph LR
    Competition["NeurIPS 2019<br/>Learn to Move"]
    
    subgraph "Participation Requirements"
        Qualify["Qualify: Top 50 in Round 1"]
        Submit["Submit Technical Paper"]
    end
    
    subgraph "Competition Tracks"
        Performance["Track 1:<br/>Best Performance<br/>Leaderboard ranking"]
        ML["Track 2:<br/>Novel ML Solution<br/>NeurIPS paper format"]
        NM["Track 3:<br/>Novel Biomechanical Solution<br/>JNER paper format"]
    end
    
    subgraph "Prizes"
        P1["General prizes:<br/>Google Cloud credits<br/>Computing resources"]
        P2["ML Track:<br/>2x NVIDIA GPU<br/>$1000 travel grant<br/>NeurIPS workshop paper"]
        P3["NM Track:<br/>Xsens MVN system<br/>$1000 travel grant<br/>JNER paper publication"]
    end
    
    Competition --> Qualify
    Qualify --> Submit
    Submit --> Performance
    Submit --> ML
    Submit --> NM
    
    Performance --> P1
    ML --> P2
    NM --> P3
```

**Track Requirements:**

| Track | Ranking Requirement | Publication Venue | Review Criteria |
|-------|-------------------|-------------------|-----------------|
| Best Performance | Top performance on leaderboard | N/A | Final reward score only |
| Novel ML Solution | Top 50 in Round 1 | NeurIPS workshop format | Novelty, scientific soundness, significance |
| Novel Biomechanical Solution | Top 50 in Round 1 | JNER research article format | Biomechanical insights, physiological plausibility |

**Sources:** [README.md:5-10](), [docs/_docs/nips2019/track_NM.md:10-26](), [docs/_docs/nips2019/track_ML.md:10-26]()

---

## Evaluation and Rounds

### NeurIPS 2019 Evaluation Protocol

```mermaid
graph TB
    Start["Competition Start"]
    
    subgraph "Round 1 Configuration"
        R1Config["L2M2019Env<br/>model='3D'<br/>difficulty=2<br/>project=True<br/>obs_as_dict=True"]
        R1Duration["Duration: 10 seconds<br/>T_max = 1000 timesteps"]
        R1Targets["Target positions:<br/>Right side only<br/>x_tgt > x_pel"]
        R1Reward["Reward:<br/>R_alive + R_step"]
    end
    
    subgraph "Round 2 Configuration"
        R2Config["L2M2019Env<br/>model='3D'<br/>difficulty=3<br/>project=True<br/>obs_as_dict=True"]
        R2Duration["Duration: 25 seconds<br/>T_max = 2500 timesteps"]
        R2Targets["Target positions:<br/>Any direction<br/>Full 360° navigation"]
        R2Reward["Reward:<br/>R_alive + R_step + R_target"]
        R2Bonus["Task bonus: 500 points<br/>2 targets per trial"]
    end
    
    subgraph "Evaluation Process"
        Trials["Multiple trials<br/>Stochastic environment"]
        Mean["Mean reward<br/>across trials"]
        Rank["Leaderboard ranking"]
    end
    
    Start --> R1Config
    R1Config --> R1Duration
    R1Duration --> R1Targets
    R1Targets --> R1Reward
    R1Reward --> R2Config
    
    R2Config --> R2Duration
    R2Duration --> R2Targets
    R2Targets --> R2Reward
    R2Reward --> R2Bonus
    
    R2Bonus --> Trials
    Trials --> Mean
    Mean --> Rank
```

**Round Differences:**

| Parameter | Round 1 | Round 2 |
|-----------|---------|---------|
| `difficulty` | 2 | 3 |
| Duration | 10 seconds (1000 steps) | 25 seconds (2500 steps) |
| Target locations | Right side only | Full 360° |
| Task bonus | None | 500 points (2x per trial) |
| Target achievement time | N/A | 2-4 seconds near target |

**Reward Components:**

Round 1: $$J(\pi) = R_{alive} + R_{step} = \sum_{i} r_{alive} + \sum_{step_i} (w_{step}r_{step} - w_{vel}c_{vel} - w_{eff}c_{eff})$$

Round 2: $$J(\pi) = R_{alive} + R_{step} + R_{target}$$

Where:
- $r_{alive} = 0.1$ per timestep (survival reward)
- $r_{step} = \Delta t_{step_i}$ (duration of footstep)
- $c_{vel} = \| \sum_{i \in step_i} (v_{pel} - v_{tgt})\Delta t_i \|$ (velocity deviation cost)
- $c_{eff} = \sum_{i \in step_i} \sum_m A_m^2 \Delta t_i$ (effort cost, summed over muscles)
- $R_{target} = 500$ (bonus for reaching target and staying 2-4 seconds)

**Sources:** [docs/_docs/nips2019/environment.md:12-68](), [docs/_docs/nips2019/submission.md:12]()

### NIPS 2018 Evaluation

```mermaid
graph LR
    Trial["Trial Start"]
    
    subgraph "Configuration"
        Config["ProstheticsEnv<br/>difficulty levels 0-3<br/>3D or 2D model options"]
        Duration["Duration: 3 seconds<br/>T_max = 300 timesteps"]
        Target["Target: v_x = 3 m/s<br/>Constant velocity"]
    end
    
    subgraph "Reward Calculation"
        Instant["Instantaneous reward:<br/>r_t = 9 - |v_x(s_t) - 3|²"]
        Sum["Total: Σ r_t"]
        Pelvis["Termination:<br/>pelvis_y < 0.6m"]
    end
    
    Trial --> Config
    Config --> Duration
    Duration --> Target
    Target --> Instant
    Instant --> Sum
    Sum --> Pelvis
```

**Objective:** Minimize velocity tracking error $\sum_{t=1}^{T} 9 - |v_x(s_t) - 3|^2$ where $v_x(s_t)$ is the horizontal pelvis velocity at time $t$.

**Sources:** [docs/_docs/nips2018/evaluation.md:9-19]()

---

## Submission Systems

Participants have three submission pathways, each with different trade-offs:

### Option 1: Docker Container Submission

```mermaid
graph TB
    Controller["User Controller Code<br/>my_controller(observation)"]
    
    subgraph "Containerization"
        Dockerfile["Dockerfile<br/>neurips2019-learning-to-move-starter-kit"]
        Build["docker build -t submission"]
        Image["Docker Image<br/>Contains controller + dependencies"]
    end
    
    subgraph "Submission"
        Push["Push to registry"]
        AIcrowd["AIcrowd Platform"]
        Eval["Remote Evaluation<br/>Multiple trials"]
    end
    
    subgraph "Results"
        Score["Mean reward score"]
        Leaderboard["Leaderboard update"]
    end
    
    Controller --> Dockerfile
    Dockerfile --> Build
    Build --> Image
    Image --> Push
    Push --> AIcrowd
    AIcrowd --> Eval
    Eval --> Score
    Score --> Leaderboard
```

**Usage:** Package entire controller and environment into a reproducible container. See [Docker Container Submission](#7.3) for details.

**Sources:** [README.md:83-86]()

### Option 2: HTTP Client Submission

```python
# examples/submission.py demonstrates HTTP client usage
from osim.http.client import Client

remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "YOUR_TOKEN_HERE"  # From aicrowd.com profile

client = Client(remote_base)

# Create remote environment
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

# Control loop
while True:
    action = my_controller(observation)  # Your controller
    observation, reward, done, info = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break

client.submit()  # Finalize submission
```

**Key Classes:**
- `osim.http.client.Client` - HTTP client for remote evaluation
- Methods: `env_create(token, env_id)`, `env_step(action)`, `env_reset()`, `submit()`

**Sources:** [examples/submission.py:1-28]()

### Option 3: Redis Service (Advanced)

For high-throughput parallel evaluation with robust timeout handling. See [Redis Service Architecture](#7.2) for implementation details.

---

## Challenge-Specific Configurations

### Model Specifications

| Challenge | Model File | DOF | Muscles | Key Features |
|-----------|-----------|-----|---------|--------------|
| L2RunEnv (2017) | `gait9dof18musc.osim` | 9 | 18 | Planar running model |
| ProstheticsEnv (2018) | Custom prosthetic model | 14 | 19 | Below-knee prosthesis, 3D |
| L2M2019Env (2019) | `gait14dof22musc.osim` | 8 (internal) | 22 | Full 3D human model |

### Environment Initialization

**NeurIPS 2019 (Round 1):**
```python
from osim.env import L2M2019Env

env = L2M2019Env(
    visualize=False,
    difficulty=2,         # Round 1 configuration
    seed=None            # Randomized
)
observation = env.reset(project=True, obs_as_dict=True)
```

**NIPS 2018:**
```python
from osim.env import ProstheticsEnv

env = ProstheticsEnv(
    visualize=False,
    integrator_accuracy=5e-5
)
observation = env.reset()
```

**Sources:** [docs/_docs/nips2019/environment.md:12](), [docs/_docs/models/index.md:1-44]()

---

## Observation and Action Spaces

### NeurIPS 2019 Observation

```mermaid
graph LR
    Obs["Observation Dictionary"]
    
    subgraph "Components"
        V["v_tgt_field<br/>2×11×11 array<br/>Target velocity map<br/>±5m grid, 0.5m spacing"]
        S["Body state (97D)<br/>Pelvis state<br/>GRF, joint angles/rates<br/>Muscle states"]
    end
    
    Obs --> V
    Obs --> S
```

**Target Velocity Field:** A 2×11×11 matrix representing a 2D vector field on an 11×11 grid. Each grid cell contains a 2D target velocity vector. The grid covers ±5 meters in both x and y directions with 0.5 meter spacing, centered on the pelvis.

**Body State (97D vector):**
- Pelvis position and velocity (3D)
- Ground reaction forces
- Joint angles and angular velocities (8 DOF × 2)
- Muscle states (22 muscles): activations, lengths, velocities, forces

### Action Space

All challenges use muscle activation vectors:
- **NeurIPS 2019:** 22-dimensional, $[0,1]^{22}$
- **NIPS 2018:** 19-dimensional, $[0,1]^{19}$
- **NIPS 2017:** 18-dimensional, $[0,1]^{18}$

Each dimension represents activation level of one muscle.

**Sources:** [docs/_docs/nips2019/environment.md:70-93]()

---

## Prizes and Recognition

### NeurIPS 2019 Prizes

**Track 1: Best Performance**
- Top leaderboard ranking recognition
- Computing resource credits

**Track 2: Novel ML Solution**
- 2× NVIDIA GPU hardware
- Travel grant up to $1,000 (NeurIPS 2019 or Stanford)
- Paper acceptance to NeurIPS Deep RL Workshop

**Track 3: Novel Biomechanical Solution**
- Xsens MVN Awinda motion capture system with MVN Analyze software (1-year license)
- Travel grant up to $1,000 (NeurIPS 2019 or Stanford)
- Paper acceptance (upon revision) to Journal of NeuroEngineering and Rehabilitation with no publication fee

### Challenge Partners

```mermaid
graph LR
    Platform["osim-rl Platform"]
    
    subgraph "Computing Partners"
        Google["Google Cloud<br/>Computing credits"]
        NVIDIA["NVIDIA<br/>GPU hardware"]
    end
    
    subgraph "Research Partners"
        DeepMind["DeepMind"]
        NCSRR["NCSRR<br/>OpenSim development"]
        TRI["Toyota Research Institute"]
    end
    
    Platform --> Google
    Platform --> NVIDIA
    Platform --> DeepMind
    Platform --> NCSRR
    Platform --> TRI
```

**Sources:** [README.md:107-121](), [docs/_docs/nips2019/track_NM.md:22-26](), [docs/_docs/nips2019/track_ML.md:22-26]()

---

## Participation Guidelines

### Getting Started

1. **Install osim-rl** (see [Getting Started](#2))
2. **Test locally:**
```python
from osim.env import L2M2019Env

env = L2M2019Env(visualize=True)
observation = env.reset()

for i in range(200):
    action = my_controller(observation)  # Implement your controller
    observation, reward, done, info = env.step(action)
    if done:
        break
```

3. **Develop controller** using:
   - Model-based approaches (see [Reflex-Based Controller](#8.1))
   - Learning-based approaches (see [DDPG Training](#8.4), [CMA-ES Optimization](#8.5))
   - Hybrid strategies (see [Hybrid Control Strategies](#8.6))

4. **Submit solution** via:
   - Docker container (recommended)
   - HTTP client (see [examples/submission.py:1-28]())

### Rules and Regulations

- Solutions must use provided observation space only
- No modification of environment dynamics during evaluation
- Multiple submissions allowed; best score counts
- Top participants required to resubmit for Round 2 to prevent overfitting
- Organizers reserve right to modify rules as required

**Sources:** [README.md:49-77](), [README.md:88-91](), [docs/_docs/nips2018/evaluation.md:26-31]()

---

## Historical Context

### Evolution Across Challenges

```mermaid
graph TB
    subgraph "2017: Learning to Run"
        L17["2D planar model<br/>Simple running task<br/>Distance maximization<br/>Foundation established"]
    end
    
    subgraph "2018: AI for Prosthetics"
        L18["Prosthetic leg model<br/>Velocity tracking<br/>3D capabilities<br/>Medical applications"]
    end
    
    subgraph "2019: Learn to Move"
        L19["Full 3D navigation<br/>Dynamic targets<br/>Two-round structure<br/>Multi-track competition"]
    end
    
    Progression["Increasing Complexity"]
    
    L17 --> L18
    L18 --> L19
    L19 --> Progression
```

Each challenge built upon lessons from previous years:
- 2017 established basic biomechanical RL framework
- 2018 added real-world medical applications (prosthetics)
- 2019 introduced complex navigation and multi-objective optimization

The progression demonstrates the platform's capability to tackle increasingly sophisticated motor control problems while maintaining biomechanical accuracy.

**Sources:** [README.md:13-21](), [docs/_docs/models/index.md:23-43]()

---

