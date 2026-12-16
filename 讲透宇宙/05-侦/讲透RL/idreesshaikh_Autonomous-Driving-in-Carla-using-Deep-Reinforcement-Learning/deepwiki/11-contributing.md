<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 11 Contributing · fetched 2026-12-07 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the Autonomous Driving in CARLA using Deep Reinforcement Learning project. Whether you're interested in enhancing the reinforcement learning algorithms, improving the simulation environment, or adding new features, this guide will help you understand how to contribute effectively. For information about installation and setup for general use, see the [Installation and Setup](#3) page.

## Project Structure and Contribution Workflow

Understanding the project architecture is essential for making effective contributions:

```mermaid
graph TD
    subgraph "Driver Scripts"
        CD["continuous_driver.py<br/>(PPO Interface)"]
        DD["discrete_driver.py<br/>(DDQN Interface)"]
    end
    
    subgraph "Environment"
        CE["CarlaEnvironment<br/>(simulation/environment.py)"]
        CC["ClientConnection<br/>(simulation/connection.py)"]
        CS["Sensors<br/>(simulation/sensors.py)"]
        SS["Settings<br/>(simulation/settings.py)"]
    end
    
    subgraph "RL Algorithms"
        PPO["PPOAgent<br/>(networks/on_policy/agent.py)"]
        PPOM["PPO Network<br/>(networks/on_policy/ppo.py)"]
        DDQN["DQNAgent<br/>(networks/off_policy/)"]
    end
    
    subgraph "Perception"
        VAE["VariationalAutoencoder<br/>(autoencoder/vae.py)"]
    end
    
    subgraph "Configuration"
        P["Hyperparameters<br/>(parameters.py)"]
    end
    
    CD --> CE
    CD --> PPO
    CD --> VAE
    CD --> P
    
    DD --> CE
    DD --> DDQN
    DD --> VAE
    DD --> P
    
    PPO --> PPOM
    
    CE --> CC
    CE --> CS
    CE --> SS
```

Sources: [continuous_driver.py](), [discrete_driver.py](), [simulation/environment.py](), [networks/on_policy/agent.py](), [autoencoder/vae.py](), [parameters.py]()

The contribution workflow follows these main steps:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Install Dependencies"]
    C --> D["Setup CARLA"]
    D --> E["Create Feature Branch"]
    E --> F["Implement Changes"]
    F --> G["Test Changes"]
    G --> H["Submit Pull Request"]
    
    subgraph "Testing Process"
        T1["Run with PPO"]
        T2["Run with DDQN if applicable"]
        T3["Test in multiple towns"]
        T4["Document performance"]
    end
    
    G --> T1
    G --> T2
    G --> T3
    T1 --> T4
    T2 --> T4
    T3 --> T4
    T4 --> H
```

Sources: [README.md:28-32]()

## Setting Up Development Environment

1. **Fork and Clone**:
   - Fork the repository on GitHub
   - Clone your fork locally

2. **Environment Setup**:
   ```bash
   # Create and activate virtual environment
   python -m venv venv
   source venv/Scripts/activate  # Windows
   # OR
   source venv/bin/activate  # Linux/Mac
   
   # Install dependencies
   pip install -r requirements.txt
   cd poetry/ && poetry update
   ```

3. **CARLA Setup**:
   - Download CARLA 0.9.8 and Additional Maps (especially Town02 and Town07)
   - Copy maps from the Additional Maps directory to the main CARLA directory
   - Start the CARLA server before running the project

4. **Verify Setup**:
   - Run: `python continuous_driver.py --exp-name=test --train=False`

Sources: [README.md:22-32]()

## Specific Contribution Areas

### 1. Reinforcement Learning Algorithms

The core RL implementations are located in the `networks` directory:

```mermaid
classDiagram
    class PPOAgent{
        +learn()
        +get_action()
        +save()
        +load()
    }
    
    class ActorCritic{
        +get_action_and_log_prob()
        +evaluate()
    }
    
    class DQNAgent{
        +get_action()
        +learn()
        +save_model()
        +load_model()
    }
    
    class DuelingDQNetwork{
        +forward()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    PPOAgent --> ActorCritic
    DQNAgent --> DuelingDQNetwork
```

Sources: [networks/on_policy/agent.py](), [networks/on_policy/ppo.py](), [networks/off_policy/ddqn/]()

Potential contributions include:

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| PPO Enhancements | Improve actor-critic architecture, implement PPO-CMA, add curiosity-driven exploration | `networks/on_policy/ppo/`, `networks/on_policy/agent.py` |
| DDQN Improvements | Complete implementation, add prioritized experience replay, implement Rainbow DQN features | `networks/off_policy/ddqn/` |
| New Algorithms | Implement SAC, TD3, or hybrid model-based/model-free approaches | Create new directories under `networks/` |

### 2. Simulation Environment Improvements

The CARLA environment is defined in `simulation/environment.py`:

```mermaid
classDiagram
    class CarlaEnvironment{
        +reset()
        +step(action)
        +create_pedestrians()
        +set_other_vehicles()
        +_get_reward()
    }
    
    class ClientConnection{
        +setup()
    }
    
    class CameraSensor{
        +front_camera
    }
    
    class CollisionSensor{
        +collision_data
    }
    
    CarlaEnvironment --> ClientConnection
    CarlaEnvironment --> CameraSensor
    CarlaEnvironment --> CollisionSensor
```

Sources: [simulation/environment.py](), [simulation/connection.py](), [simulation/sensors.py]()

Potential contributions include:

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Scenario Enhancements | Add diverse traffic scenarios, implement weather variations, create complex navigation tasks | `simulation/environment.py` |
| Sensor Improvements | Add LiDAR or radar sensors, implement depth cameras, create multi-modal sensor fusion | `simulation/sensors.py` |
| Reward Function Development | Enhance reward calculation, implement shaped rewards, create curriculum learning approaches | `simulation/environment.py` |

### 3. Perception Improvements

The perception system is primarily based on the VAE in `autoencoder/vae.py`:

```mermaid
classDiagram
    class VariationalAutoencoder{
        +encoder
        +decoder
        +forward()
        +save()
        +load()
    }
    
    class Encoder{
        +forward()
    }
    
    class Decoder{
        +forward()
    }
    
    VariationalAutoencoder --> Encoder
    VariationalAutoencoder --> Decoder
```

Sources: [autoencoder/vae.py](), [encoder_init.py]()

Potential contributions include:

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Architecture Improvements | Enhance VAE architecture, implement attention mechanisms, add self-supervised learning techniques | `autoencoder/vae.py` |
| Feature Extraction | Develop better latent space representations, create semantic understanding features, implement predictive models | `autoencoder/vae.py`, `encoder_init.py` |

### 4. System Performance Optimization

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Training Efficiency | Optimize training loop, implement parallel environment sampling, add experience replay for on-policy methods | `continuous_driver.py`, `discrete_driver.py` |
| Runtime Performance | Optimize inference pipeline, improve CARLA-Python interface, enhance sensor data processing | `simulation/environment.py`, `simulation/sensors.py` |

Sources: [continuous_driver.py](), [simulation/environment.py]()

### 5. Documentation and Usability

| Area | Description | Files to Modify |
|------|-------------|-----------------|
| Code Documentation | Add comprehensive docstrings, create annotated examples, document hyperparameter effects | All source files |
| Tutorials and Guides | Create step-by-step tutorials, develop benchmark scenarios, write extension guides | `README.md`, Wiki pages |

Sources: [README.md]()

## Contribution Guidelines

### Code Style and Standards

- Follow PEP 8 guidelines for Python code
- Use meaningful variable and function names
- Write docstrings for all functions and classes
- Keep functions focused on single responsibilities
- Add type hints where appropriate

### Testing Requirements

For algorithm improvements:
- Include training curves showing performance improvements
- Compare with baseline implementation
- Document hyperparameter changes

For environment or perception enhancements:
- Demonstrate the effect on training success
- Show example outputs or visualizations
- Measure impact on training speed or final performance

### Pull Request Process

1. **Create a Branch**:
   - Use a descriptive branch name (e.g., `feature/improved-ppo` or `fix/collision-detection`)

2. **Make Your Changes**:
   - Implement your changes following the code style guidelines
   - Add tests and documentation

3. **Test Thoroughly**:
   - Ensure your changes work with both towns (Town02 and Town07)
   - Test with different hyperparameters if relevant
   - Run existing test cases if available

4. **Submit a Pull Request**:
   - Provide a clear description of your changes
   - Reference any related issues
   - Include performance metrics or visualizations if applicable

5. **Address Feedback**:
   - Be responsive to review comments
   - Make requested changes promptly
   - Keep the discussion focused and constructive

## License and Acknowledgments

This project is licensed under the MIT License. By contributing, you agree to license your contributions under the same license. When contributing, please acknowledge the original authors and any sources or papers that influenced your implementation.

Sources: [README.md:144-154](), [.github/FUNDING.yml]()