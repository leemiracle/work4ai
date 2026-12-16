<!-- source: DeepWiki mcp.deepwiki.com · repo EvolutionGym/evogym · page 5 Tutorials and Examples · fetched 2026-12-07 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [tutorials/README.md](tutorials/README.md)

</details>



This page provides a comprehensive guide to the tutorials and examples available in Evolution Gym. These resources help users understand the framework's capabilities and learn how to use it effectively for robot design and control co-optimization. 

For installation instructions, please refer to [Installation](#1.1). For details about the core architecture and components, see [Architecture](#2).

## Overview

Evolution Gym includes tutorials that demonstrate basic functionality and examples that showcase more complex applications like control optimization and co-design experiments. This documentation will help you navigate these resources and choose the appropriate starting point based on your needs.

```mermaid
graph TD
    subgraph "Learning Path"
        Start["Start Here"] --> BasicAPI["Basic API Tutorial"]
        BasicAPI --> RenderOptions["Rendering Options Tutorial"]
        RenderOptions --> CustomEnv["Custom Environment Tutorial"]
        CustomEnv --> SimpleExamples["Simple Examples"]
        SimpleExamples --> CoDesign["Co-Design Examples"]
    end

    subgraph "Documentation Resources"
        Tutorials["Tutorials Directory"]
        Examples["Examples Directory"]
        VisTools["Visualization Tools"]
    end

    Tutorials --> BasicAPI
    Tutorials --> RenderOptions
    Tutorials --> CustomEnv
    Examples --> SimpleExamples
    Examples --> CoDesign
    Examples --> VisTools
```

Sources: [tutorials/README.md:1-25](), [examples/README.md:1-7]()

## Tutorials

### Basic API Usage

The basic API tutorial demonstrates how to create, step, and render an EvoGym simulator with objects of your choice. This tutorial provides the foundation for understanding how the Evolution Gym simulator works.

Key concepts covered:
- Creating an EvoGym simulator
- Adding objects to the simulation
- Stepping through simulation
- Basic rendering

```mermaid
graph LR
    subgraph "Basic API Tutorial Flow"
        Create["Create Simulator"] --> AddObjects["Add Objects"]
        AddObjects --> StepSim["Step Simulation"]
        StepSim --> RenderSim["Render Simulation"]
    end

    subgraph "Code Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
    end

    Create -.-> EvoWorld
    AddObjects -.-> EvoWorld
    StepSim -.-> EvoSim
    RenderSim -.-> EvoViewer
```

You can find this tutorial in the file `basic_api.py` within the tutorials directory.

Sources: [tutorials/README.md:9-11]()

### Rendering Options

Evolution Gym provides various rendering options that you can explore in the rendering options tutorial. This tutorial helps you understand the different visualization capabilities of the framework.

| Rendering Option | Description |
|------------------|-------------|
| to-debug-screen  | Render to EvoGym's default viewer |
| to-numpy-array   | Render to a numpy array (visualized with OpenCV) |
| special-options  | Render with special flags (for pretty visualization) |
| very-fast        | Render without FPS limit |

You can run the tutorial with different options using:
```
python rendering_options.py --render-option [option]
```

Sources: [tutorials/README.md:13-25]()

### Custom Environment Creation

Evolution Gym allows you to create custom environments for specific tasks. The tutorial demonstrates how to:
- Define a custom environment
- Register it with EvoGym
- Visualize the environment

There is an example of custom environment creation in `envs/simple_env.py`, which is registered in `envs/__init__.py`. You can visualize this environment by running `visualize_simple_env.py`.

```mermaid
graph TD
    subgraph "Custom Environment Creation"
        Define["Define Environment Class"] --> Register["Register Environment"]
        Register --> Use["Use Environment in Simulation"]
    end

    subgraph "Environment Components"
        Objects["Define Objects"]
        Robot["Define Robot"]
        Reward["Define Reward Function"]
        ObsSpace["Define Observation Space"]
        ActionSpace["Define Action Space"]
    end

    Define --> Objects
    Define --> Robot
    Define --> Reward
    Define --> ObsSpace
    Define --> ActionSpace
```

Sources: [tutorials/README.md:5-7]()

## Examples

The examples directory contains more advanced applications that showcase Evolution Gym's capabilities for robot control optimization and co-design. These examples help users understand how to set up and run experiments for evolving robot controllers and morphologies.

### PPO (Control Optimization)

The PPO example demonstrates how to train a robot's policy using Proximal Policy Optimization in a specific environment.

To run the PPO example:
```
python run_ppo.py --n-envs 4 --n-eval-envs 4 --n-evals 4 --eval-interval 10000 --total-timesteps 100000
```

Key parameters:
- `n-envs`: Number of environments to run in parallel
- `n-eval-envs`: Number of evaluation environments
- `n-evals`: Number of evaluations
- `eval-interval`: Frequency of evaluations
- `total-timesteps`: Total number of simulation steps

Results are saved to `saved_data/test_ppo`. For serious training runs, setting `total-timesteps > 1e6` is recommended.

Sources: [examples/README.md:8-16]()

### Co-Design Algorithms

Evolution Gym provides three co-design algorithms for simultaneously optimizing robot morphology and control:

1. **Genetic Algorithm (GA)**
2. **Bayesian Optimization (BO)**
3. **CPPN-NEAT**

All three algorithms share common core parameters:

| Parameter | Description |
|-----------|-------------|
| `exp-name` | Experiment name (files saved to `saved_data/exp_name`) |
| `env-name` | Environment name for co-design |
| `pop-size` | Population size for evolution |
| `structure-shape` | Robot voxel matrix dimensions `(m,n)` |
| `max-evaluations` | Maximum number of unique robots to evaluate |
| `num-cores` | Number of robots to train in parallel |

You can run these algorithms with:

```
python run_ga.py --eval-interval 10000 --total-timesteps 100000
python run_bo.py --eval-interval 10000 --total-timesteps 100000
python run_cppn_neat.py --eval-interval 10000 --total-timesteps 100000
```

Note: The default parameters are set for testing purposes and may not produce task-performant robots. Consider increasing parameters based on your computational resources.

```mermaid
graph TD
    subgraph "Co-Design Process"
        Initialize["Initialize Population"] --> Evaluate["Evaluate Fitness"]
        Evaluate --> Selection["Selection"]
        Selection --> Reproduce["Reproduction/Mutation"]
        Reproduce --> Evaluate
    end

    subgraph "Algorithm Variations"
        GA["Genetic Algorithm"]
        BO["Bayesian Optimization"]
        CPPN["CPPN-NEAT"]
    end

    GA --> Initialize
    BO --> Initialize
    CPPN --> Initialize
```

Sources: [examples/README.md:18-42]()

### Visualization Tools

Evolution Gym provides tools to visualize the results of co-design experiments. You can visualize results using:

```
python visualize.py --env-name "Walker-v0"
```

Replace "Walker-v0" with the appropriate environment name for your experiment. Follow the on-screen instructions to complete the visualization process.

Sources: [examples/README.md:44-52]()

### Making GIFs

The framework also includes a script to generate GIFs from co-design experiments. The script (`make_gifs.py`) allows you to configure various parameters:

| Parameter | Description |
|-----------|-------------|
| `GIF_RESOLUTION` | Resolution of produced GIFs |
| `name` | Output directory (`saved_data/all_media/name`) |
| `experiment_names` | Array of experiments to generate GIFs for |
| `env_names` | Corresponding environments |
| `load_dir` | Directory where experiments are stored |
| `generations` | Generation numbers to use (default: all) |
| `ranks` | Which robots to use based on reward ranking (default: all) |
| `organize_by_experiment` | Whether to organize GIFs by experiment |
| `organize_by_generation` | Whether to organize GIFs by generation |

Example configuration:

```python
my_job = Job(
    name = 'ga_walking_experiment_gifs',
    experiment_names= ['ga_walking_experiment'],
    env_names = ['Walker-v0'],
    load_dir = exp_root,
    ranks = [i for i in range(5)],
    organize_by_generation=True,
)
```

This example generates GIFs for the top 5 robots in each generation of the `ga_walking_experiment` in the `Walker-v0` environment.

Sources: [examples/README.md:54-82]()

## Relation to Evolution Gym Components

The tutorials and examples demonstrate different aspects of the Evolution Gym framework, connecting to its various components and capabilities.

```mermaid
graph LR
    subgraph "Tutorials and Examples"
        BasicAPI["Basic API Tutorial"]
        RenderOptions["Rendering Options Tutorial"]
        CustomEnv["Custom Environment Tutorial"]
        PPO["PPO Example"]
        CoDesign["Co-Design Examples"]
        Visualization["Visualization Tools"]
    end

    subgraph "Evolution Gym Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
        Environments["Environments"]
        OptAlgos["Optimization Algorithms"]
    end

    BasicAPI --> EvoWorld
    BasicAPI --> EvoSim
    RenderOptions --> EvoViewer
    CustomEnv --> Environments
    PPO --> OptAlgos
    PPO --> EvoSim
    CoDesign --> OptAlgos
    CoDesign --> EvoWorld
    CoDesign --> EvoSim
    Visualization --> EvoViewer
```

This diagram shows how the tutorials and examples relate to the core components of Evolution Gym. The Basic API Tutorial introduces the EvoWorld and EvoSim components. The Rendering Options Tutorial focuses on the EvoViewer component. The Custom Environment Tutorial teaches users how to create custom Environments. The PPO Example demonstrates control optimization using the Optimization Algorithms and EvoSim components. The Co-Design Examples showcase design and control co-optimization using various components. Finally, the Visualization Tools help users visualize their results using the EvoViewer component.

Sources: [tutorials/README.md:1-25](), [examples/README.md:1-82]()

## Learning Pathway Recommendation

Depending on your goals and experience level, here's a recommended path through the tutorials and examples:

```mermaid
graph TD
    Start["Start Here"] --> Goal{"What's your goal?"}
    
    Goal -->|"Learn the basics"| BasicAPI["Basic API Tutorial"]
    Goal -->|"Understand visualization"| RenderOptions["Rendering Options"]
    Goal -->|"Create custom task"| CustomEnv["Custom Environment"]
    Goal -->|"Optimize controller"| PPO["PPO Example"]
    Goal -->|"Co-optimize design & control"| CoDesign["Co-Design Examples"]
    
    BasicAPI --> RenderOptions
    RenderOptions --> CustomEnv
    CustomEnv --> PPO
    PPO --> CoDesign
    
    subgraph "Beginner"
        BasicAPI
        RenderOptions
    end
    
    subgraph "Intermediate"
        CustomEnv
        PPO
    end
    
    subgraph "Advanced"
        CoDesign
    end
```

This diagram provides a suggested learning path based on your goals. For beginners, starting with the Basic API and Rendering Options tutorials builds a strong foundation. Intermediate users can move on to creating Custom Environments and experimenting with PPO for controller optimization. Advanced users can explore Co-Design algorithms for simultaneous optimization of robot morphology and control.

Sources: [tutorials/README.md:1-25](), [examples/README.md:1-82]()

---

