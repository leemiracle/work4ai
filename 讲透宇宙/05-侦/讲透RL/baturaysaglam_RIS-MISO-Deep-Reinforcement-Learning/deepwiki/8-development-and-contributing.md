<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 8 Development and Contributing · fetched 2026-12-07 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.idea/vcs.xml](.idea/vcs.xml)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



This document provides guidance for developers who wish to extend, modify, or contribute to the RIS-MISO Deep Reinforcement Learning codebase. It covers repository structure, development workflow, coding conventions, and contribution guidelines.

For information about training experiments and system usage, see [Usage Guide](#4). For technical implementation details of the algorithms, see [Technical Details](#5).

---

## Purpose and Scope

This page addresses:
- Repository organization and file structure
- Setting up a development environment
- Extending the codebase with new features
- Code conventions and patterns used throughout the project
- Contribution workflow and guidelines
- License terms and citation information

**Sources:** [LICENSE:1-22](), [requirements.txt:1-5]()

---

## Repository Structure

The repository follows a flat structure with core modules at the root level and organized output directories for results and models.

### Directory and File Organization

```mermaid
graph TB
    subgraph "Root Directory"
        main["main.py<br/>Training orchestrator"]
        reproduce["reproduce.py<br/>Result reproduction"]
        ddpg["DDPG.py<br/>Agent implementation"]
        env["environment.py<br/>RIS_MISO simulation"]
        utils["utils.py<br/>ExperienceReplayBuffer"]
    end
    
    subgraph "Configuration Files"
        requirements["requirements.txt<br/>Python dependencies"]
        license["LICENSE<br/>MIT License"]
        gitattr[".gitattributes<br/>Git text normalization"]
    end
    
    subgraph "IDE Configuration"
        idea[".idea/<br/>PyCharm/IntelliJ configs"]
        vcs[".idea/vcs.xml<br/>Git VCS mapping"]
    end
    
    subgraph "Output Directories"
        curves["./Learning Curves/<br/>Experiment results"]
        models["./Models/<br/>Network checkpoints"]
        
        curves --> custom["custom/"]
        curves --> power["power/"]
        curves --> ris["rsi_elements/"]
        curves --> lr["learning_rate/"]
        curves --> decay["decay/"]
    end
    
    subgraph "Data Files"
        npy["*.npy<br/>(num_episodes, num_timesteps)<br/>Episode reward arrays"]
        checkpoints["*_actor, *_critic<br/>*_actor_optimizer<br/>*_critic_optimizer<br/>PyTorch state dicts"]
    end
    
    main -.imports.-> ddpg
    main -.imports.-> env
    main -.imports.-> utils
    reproduce -.imports.-> ddpg
    reproduce -.imports.-> env
    
    main --> curves
    main --> models
    
    curves --> npy
    models --> checkpoints
```

**Sources:** [main.py](), [reproduce.py](), [DDPG.py](), [environment.py](), [utils.py](), [requirements.txt:1-5](), [LICENSE:1-22](), [.gitattributes:1-3](), [.idea/vcs.xml:1-6]()

### Core Module Responsibilities

| Module | Primary Classes | Key Functions | Purpose |
|--------|----------------|---------------|---------|
| `main.py` | N/A | `main()`, argument parsing | Training orchestration, experiment execution, data persistence |
| `DDPG.py` | `DDPG`, `Actor`, `Critic` | `select_action()`, `update_parameters()`, `save()`, `load()` | DDPG algorithm implementation with actor-critic networks |
| `environment.py` | `RIS_MISO` | `reset()`, `step()`, channel modeling | Wireless communication system simulation |
| `utils.py` | `ExperienceReplayBuffer` | `add()`, `sample()` | Off-policy experience storage and sampling |
| `reproduce.py` | N/A | `main()`, figure generation | Research paper result reproduction |

**Sources:** High-level architecture diagrams

---

## Development Environment Setup

### Prerequisites

The project requires Python 3.x with the following dependencies specified in [requirements.txt:1-5]():

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.10.0 | Neural network implementation, GPU acceleration |
| `numpy` | 1.21.4 | Array operations, numerical computations |
| `scipy` | 1.5.4 | Scientific computing utilities |
| `matplotlib` | 3.3.4 | Visualization and plotting |

### Installation Steps

```bash
# Clone the repository
git clone https://github.com/baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning
cd RIS-MISO-Deep-Reinforcement-Learning

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import torch; import numpy; import scipy; import matplotlib; print('All dependencies installed')"
```

### IDE Configuration

The repository includes PyCharm/IntelliJ IDEA configuration files in the `.idea/` directory. The [.idea/vcs.xml:1-6]() file configures Git version control integration. These configuration files can be used as-is or customized for your development environment.

**Sources:** [requirements.txt:1-5](), [.idea/vcs.xml:1-6]()

---

## Code Organization Patterns

### Module Interaction Pattern

The codebase follows a clear separation of concerns with minimal coupling between components:

```mermaid
graph LR
    subgraph "Orchestration Layer"
        main_py["main.py"]
        reproduce_py["reproduce.py"]
    end
    
    subgraph "Algorithm Layer"
        DDPG_class["DDPG class"]
        Actor_class["Actor class"]
        Critic_class["Critic class"]
    end
    
    subgraph "Environment Layer"
        RIS_MISO_class["RIS_MISO class"]
    end
    
    subgraph "Utility Layer"
        Buffer_class["ExperienceReplayBuffer class"]
    end
    
    subgraph "Persistence Layer"
        torch_save["torch.save()"]
        numpy_save["numpy.save()"]
    end
    
    main_py -->|"Instantiates"| DDPG_class
    main_py -->|"Instantiates"| RIS_MISO_class
    main_py -->|"Instantiates"| Buffer_class
    
    reproduce_py -->|"Instantiates"| DDPG_class
    reproduce_py -->|"Instantiates"| RIS_MISO_class
    
    DDPG_class -->|"Contains"| Actor_class
    DDPG_class -->|"Contains"| Critic_class
    DDPG_class -->|"Samples from"| Buffer_class
    
    main_py -->|"Saves with"| torch_save
    main_py -->|"Saves with"| numpy_save
    
    DDPG_class -->|"Saves with"| torch_save
```

### Naming Conventions

The codebase follows these naming patterns:

- **Classes**: PascalCase (e.g., `DDPG`, `Actor`, `Critic`, `RIS_MISO`, `ExperienceReplayBuffer`)
- **Functions/Methods**: snake_case (e.g., `select_action()`, `update_parameters()`, `soft_update()`)
- **Variables**: snake_case with descriptive names (e.g., `num_antennas`, `power_t`, `learning_rate`)
- **Constants**: UPPER_CASE for configuration values (e.g., `BUFFER_SIZE` would be used if defined)
- **Neural Network Layers**: Descriptive names indicating layer type and position (e.g., `linear1`, `linear2`, `linear3` in Actor and Critic)

### File Naming for Outputs

The system uses structured naming for experiment outputs:

- **Learning curves**: `{experiment_type}/{parameter_value}.npy`
  - Example: `power/20.npy`, `learning_rate/0.001.npy`
- **Model checkpoints**: `{filename}_{component}`
  - Components: `actor`, `critic`, `actor_optimizer`, `critic_optimizer`
  - Example: `model_actor`, `model_critic`

**Sources:** [main.py](), [DDPG.py](), [environment.py](), [utils.py]()

---

## Extending the Codebase

### Adding New Experiment Types

To add a new experiment type (e.g., varying number of users K):

1. **Modify main.py argument parser** to add the experiment type:
   ```python
   parser.add_argument('--experiment_type', choices=['custom', 'power', 'rsi_elements', 
                                                      'learning_rate', 'decay', 'users'])
   ```

2. **Create output directory** in `./Learning Curves/`:
   ```python
   if experiment_type == 'users':
       for k in [2, 4, 6, 8, 10]:
           # Run training with num_users=k
   ```

3. **Implement parameter sweep logic** following the pattern in `main.py`:
   - Loop over parameter values
   - Initialize environment and agent with new parameter
   - Save results to `./Learning Curves/users/{k}.npy`

4. **Update reproduce.py** to handle the new figure generation if needed

### Modifying Neural Network Architectures

The Actor and Critic networks are defined in the `DDPG` class in [DDPG.py](). To modify architectures:

**Actor Network Modification:**
```python
# Current: 3 fully connected layers (state_dim → 256 → 128 → action_dim)
# To add layers, modify Actor.__init__():
self.linear1 = nn.Linear(state_dim, 512)  # Increase first layer
self.linear2 = nn.Linear(512, 256)        # Add intermediate layer
self.linear3 = nn.Linear(256, 128)
self.linear4 = nn.Linear(128, action_dim)  # New output layer
```

**Critic Network Modification:**
```python
# Current: 3 layers (state_dim + action_dim → 256 → 128 → 1)
# Modify Critic.__init__() similarly
```

**Important Considerations:**
- Update `forward()` methods to include new layers
- Maintain power and phase normalization in Actor's forward pass
- Keep target network structure identical to main network
- Adjust learning rates if network capacity changes significantly

### Implementing New Environments

To create a variant of the RIS_MISO environment:

1. **Inherit from RIS_MISO** or create new class:
   ```python
   class RIS_MISO_Extended(RIS_MISO):
       def __init__(self, additional_params):
           super().__init__(num_antennas, num_RIS_elements, num_users, awgn_var)
   ```

2. **Override key methods**:
   - `reset()`: Initialize different channel models
   - `step()`: Modify reward computation or state transitions
   - Channel modeling functions: Implement alternative fading models

3. **Maintain interface compatibility**:
   - Return same structure from `reset()`: state array
   - Return same structure from `step()`: (next_state, reward, done, info)
   - Ensure `state_dim` and `action_dim` properties are defined

4. **Update main.py** to use the new environment class

**Sources:** [DDPG.py](), [environment.py](), [main.py]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Repository
    participant Test as Test Environment
    participant Git as Git Repository
    
    Dev->>Local: "Edit code<br/>(DDPG.py, environment.py, etc.)"
    Dev->>Local: "Test changes locally"
    Local->>Test: "python main.py --experiment_type custom"
    Test-->>Local: "Verify output in ./Learning Curves/"
    
    alt Changes work correctly
        Dev->>Local: "git add <files>"
        Dev->>Local: "git commit -m 'description'"
        Dev->>Git: "git push"
    else Changes need adjustment
        Dev->>Local: "Debug and refine"
        Local->>Test: "Re-test"
    end
    
    Dev->>Test: "Run full experiment suite"
    Test-->>Dev: "Verify learning curves converge"
    
    Dev->>Git: "Create pull request (if contributing)"
```

### Testing Changes

The repository does not include a formal unit test suite, but changes should be validated through:

1. **Smoke Testing**: Run a short custom experiment
   ```bash
   python main.py --experiment_type custom --num_eps 10 --num_time_steps_per_eps 50
   ```

2. **Verify Output Structure**:
   - Check `./Learning Curves/custom/` directory created
   - Verify `.npy` file shape: `(num_eps, num_time_steps_per_eps)`
   - Ensure rewards are reasonable (positive values indicating sum rate)

3. **Full Training Run**: Test with realistic parameters
   ```bash
   python main.py --experiment_type custom --num_eps 5000 --num_time_steps_per_eps 1000
   ```

4. **Reproduction Test**: Verify existing results still reproduce
   ```bash
   python reproduce.py --figure_num 4
   ```

### Debugging Tips

- **State whitening issues**: Check that state arrays don't contain NaN or Inf values
- **Network divergence**: Monitor critic loss - exponential growth indicates instability (see [Troubleshooting](#9.1))
- **Channel modeling errors**: Verify H_1 and H_2 matrices have correct shapes (N×M, N×K)
- **Action space violations**: Ensure power normalization in Actor network constrains transmit power

**Sources:** [main.py](), [reproduce.py]()

---

## Contributing Guidelines

### How to Contribute

While this repository does not have explicit contribution guidelines documented, standard open-source practices apply:

1. **Fork the Repository**: Create your own fork on GitHub
2. **Create a Feature Branch**: 
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make Changes**: Follow existing code style and patterns
4. **Test Thoroughly**: Run experiments to verify changes
5. **Commit with Clear Messages**: Describe what and why
   ```bash
   git commit -m "Add support for multi-RIS scenarios in environment.py"
   ```
6. **Submit Pull Request**: Describe changes and rationale

### Code Review Considerations

When submitting changes, consider:

- **Backward Compatibility**: Don't break existing experiment types or APIs
- **Performance Impact**: Measure training time before/after if modifying core loops
- **Documentation**: Update relevant wiki pages if changing interfaces
- **Reproducibility**: Ensure changes don't affect deterministic behavior (random seed handling)

### Git Configuration

The repository uses [.gitattributes:1-3]() to enforce LF line endings for cross-platform compatibility:
```
* text=auto
```

The [.idea/vcs.xml:1-6]() configures Git integration:
```xml
<mapping directory="$PROJECT_DIR$" vcs="Git" />
```

**Sources:** [.gitattributes:1-3](), [.idea/vcs.xml:1-6]()

---

## License

The project is licensed under the MIT License, as specified in [LICENSE:1-22]().

### License Terms Summary

**Copyright**: (c) 2021 baturaysaglam

**Permissions**:
- Commercial use
- Modification
- Distribution
- Private use

**Conditions**:
- Include copyright and license notice in all copies or substantial portions

**Limitations**:
- No warranty provided
- No liability for authors

### Full License Text

The complete MIT License text is available in [LICENSE:1-22]():

```
MIT License

Copyright (c) 2021 baturaysaglam

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

[Full text in LICENSE file]
```

**Sources:** [LICENSE:1-22]()

---

## Citation

### How to Cite This Work

If you use this code in your research, please cite the original paper that this implementation accompanies. The system implements the algorithms and reproduces results from Figures 4-12 of the research paper.

**Citation Format** (adapt based on the specific paper):
```
@article{author2021ris,
  title={RIS-Assisted MISO Systems via Deep Reinforcement Learning},
  author={Baturay Saglam and others},
  journal={Journal/Conference Name},
  year={2021}
}
```

### Related Work

For an extended implementation with Phase-Dependent Amplitude (PDA) modeling, see the related repository mentioned in the documentation (see [Advanced Topics](#7.1)).

**Sources:** README.md (referenced in high-level architecture), [LICENSE:1-22]()

---

## Quick Reference: Key Code Entities

### Main Classes

| Class | File | Key Methods | Purpose |
|-------|------|-------------|---------|
| `DDPG` | DDPG.py | `select_action()`, `update_parameters()`, `save()`, `load()`, `soft_update()` | DDPG agent with actor-critic networks |
| `Actor` | DDPG.py | `forward()` | Policy network: state → action |
| `Critic` | DDPG.py | `forward()` | Q-function: (state, action) → value |
| `RIS_MISO` | environment.py | `reset()`, `step()` | Wireless environment simulator |
| `ExperienceReplayBuffer` | utils.py | `add()`, `sample()` | Off-policy experience storage |

### Key Functions

| Function | File | Parameters | Returns |
|----------|------|------------|---------|
| `main()` | main.py | Command-line args | N/A |
| `main()` | reproduce.py | `--figure_num` | N/A |
| `select_action()` | DDPG.py | `state` | `action` (precoding G + phase shifts Φ) |
| `update_parameters()` | DDPG.py | `buffer`, `batch_size`, `actor_update_rate` | N/A |
| `reset()` | environment.py | N/A | `state` (initial channel state) |
| `step()` | environment.py | `action` | `(next_state, reward, done, info)` |

### Configuration Parameters

| Parameter | Type | Default | Configured In |
|-----------|------|---------|---------------|
| `num_antennas` (M) | int | Command-line | main.py args |
| `num_RIS_elements` (N) | int | Command-line | main.py args |
| `num_users` (K) | int | Command-line | main.py args |
| `learning_rate` (lr) | float | Command-line | main.py args |
| `decay` | float | Command-line | main.py args |
| `tau` | float | 0.001 | DDPG.__init__() |
| `buffer_size` | int | 100000 | ExperienceReplayBuffer.__init__() |

**Sources:** [main.py](), [DDPG.py](), [environment.py](), [utils.py]()

---

