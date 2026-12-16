<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [conda/meta.yaml](conda/meta.yaml)
- [ding/__init__.py](ding/__init__.py)
- [ding/entry/serial_entry_offline.py](ding/entry/serial_entry_offline.py)
- [ding/model/template/vac.py](ding/model/template/vac.py)
- [ding/policy/base_policy.py](ding/policy/base_policy.py)
- [ding/utils/__init__.py](ding/utils/__init__.py)
- [ding/utils/memory_helper.py](ding/utils/memory_helper.py)
- [ding/utils/pytorch_ddp_dist_helper.py](ding/utils/pytorch_ddp_dist_helper.py)
- [ding/utils/tests/test_k8s_launcher.py](ding/utils/tests/test_k8s_launcher.py)
- [ding/utils/tests/test_memory_helper.py](ding/utils/tests/test_memory_helper.py)
- [ding/worker/learner/base_learner.py](ding/worker/learner/base_learner.py)
- [ding/worker/learner/learner_hook.py](ding/worker/learner/learner_hook.py)
- [setup.py](setup.py)

</details>



DI-engine is a generalized decision intelligence engine built for PyTorch and JAX. It provides a comprehensive framework for developing, training, and deploying reinforcement learning algorithms and models. This page introduces the high-level architecture, key components, and systems that make up DI-engine.

DI-engine is designed with **python-first** and **asynchronous-native** principles, integrating the core decision-making concepts of Environment, Policy, and Model in a modular architecture. It supports numerous deep reinforcement learning algorithms including DQN, PPO, SAC, QMIX, GAIL, and many others with a focus on performance, efficiency, and reproducibility.

For installation instructions, see [Installation and Setup](#1.1). For getting started with simple examples, see [Getting Started](#1.2).

## Key Features

- Support for a wide range of reinforcement learning algorithms
- Modular architecture for customization and extension
- Distributed training capability for multi-GPU setups
- Middleware and task abstractions for flexible pipelines
- Comprehensive testing and deployment tools
- Support for various environment types and configurations
- Tree-structured data containers for efficient data handling

## High-Level Architecture

DI-engine is organized into six main subsystems that work together to provide a complete reinforcement learning development platform:

```mermaid
graph TD
    subgraph "Core Framework"
        Entry["Entry Points"] --> Config["Configuration System"]
        Entry --> SerialPipeline["Serial Pipeline"]
        Config --> Task["Task & Context"]
        Config --> Middleware["Middleware System"]
    end
    
    subgraph "Policy System"
        BasePolicy["Base Policy Interface"]
        RLAlgorithms["RL Algorithms<br>DQN, PPO, SAC, etc."]
        CommandMode["Command Mode"]
        
        BasePolicy --> CommandMode
        CommandMode --> RLAlgorithms
    end
    
    subgraph "Model System"
        ModelRegistry["MODEL_REGISTRY"]
        ModelTemplates["Model Templates"]
        ModelComponents["Model Components<br>Encoders, Heads, Wrappers"]
        
        ModelRegistry --> ModelTemplates
        ModelTemplates --> ModelComponents
    end
    
    subgraph "Environment System"
        BaseEnv["Base Environment Interface"]
        EnvWrapper["Environment Wrappers"]
        EnvManager["Environment Managers"]
        
        EnvWrapper --> BaseEnv
        EnvManager --> EnvWrapper
    end
    
    subgraph "Pipeline System"
        Pipeline["Training Pipeline"]
        Collectors["Collectors"]
        Evaluators["Evaluators"]
        Learners["Learners"]
        Buffer["Replay Buffer"]
        
        Pipeline --> Collectors
        Pipeline --> Evaluators
        Pipeline --> Learners
        Pipeline --> Buffer
    end
    
    Config --> Policy["Policy System"]
    Config --> Environments["Environment System"]
    Config --> Models["Model System"]
    Config --> Pipeline
    
    Policy --> Models
    Pipeline --> Environments
    Pipeline --> Middleware
    Policy <--> Pipeline
```

Sources: [README.md:47-69](), [setup.py:40-50]()

## Training Pipeline Data Flow

The training process in DI-engine follows a structured pipeline that orchestrates the interaction between different components. The following diagram illustrates how data flows through the system during training:

```mermaid
flowchart TD
    CLI["CLI Entry Point"] --> Config["Configuration System"]
    Config --> SerialPipeline["Serial Pipeline"]
    
    subgraph "Training Pipeline"
        SerialPipeline --> Components["Initialize Components"]
        Components --> MainLoop["Main Training Loop"]
        
        subgraph Components
            CreateEnv["Create Environment"]
            CreatePolicy["Create Policy"]
            CreateCollector["Create Collector"]
            CreateEvaluator["Create Evaluator"]
            CreateBuffer["Create Buffer"]
            CreateLearner["Create Learner"]
        end
        
        subgraph MainLoop
            Collect["Collect Experience"] --> StoreData["Store in Buffer"]
            StoreData --> Train["Train Policy"]
            Train --> UpdatePolicy["Update Policy"]
            UpdatePolicy --> Evaluate["Evaluate Policy"]
            Evaluate --> CheckStop["Check Stop Condition"]
            CheckStop -->|Continue| Collect
            CheckStop -->|Stop| End["End Training"]
        end
    end
    
    Policy["Policy"] <--> Collect
    Policy <--> Train
    Policy <--> Evaluate
    
    Environment["Environment"] <--> Collect
    Environment <--> Evaluate
```

Sources: [ding/worker/learner/base_learner.py:215-279](), [ding/entry/serial_entry_offline.py:18-117]()

## Policy and Model Architecture

The Policy and Model systems in DI-engine are designed with a hierarchical structure that enables flexibility and extensibility. The Policy system implements various reinforcement learning algorithms, while the Model system provides neural network architectures to support these algorithms.

```mermaid
graph TD
    subgraph "Policy Layer"
        BasePolicy["BasePolicy"]
        CommandModePolicy["CommandModePolicy"]
        
        DQNPolicy["DQNPolicy"]
        PPOPolicy["PPOPolicy"] 
        SACPolicy["SACPolicy"]
        MAQMIXPolicy["MAQMIXPolicy"]
        
        BasePolicy --> CommandModePolicy
        CommandModePolicy --> DQNPolicy
        CommandModePolicy --> PPOPolicy
        CommandModePolicy --> SACPolicy
        CommandModePolicy --> MAQMIXPolicy
    end
    
    subgraph "Model Layer"
        ModelRegistry["MODEL_REGISTRY"]
        
        subgraph "Model Templates"
            DQN["DQN Template"]
            VAC["VAC Template"] 
            QAC["QAC Template"]
            QMIX["QMIX Template"]
        end
        
        subgraph "Model Components"
            Encoder["Encoders<br>FCEncoder, ConvEncoder"]
            Head["Heads<br>DiscreteHead, RegressionHead"]
            Wrapper["Model Wrappers<br>TargetNetwork, HiddenState"]
        end
        
        ModelRegistry --> ModelTemplates
        ModelTemplates --> ModelComponents
    end
    
    DQNPolicy --> DQN
    PPOPolicy --> VAC
    SACPolicy --> QAC
    MAQMIXPolicy --> QMIX
    
    DQN --> Encoder
    DQN --> Head
    VAC --> Encoder
    VAC --> Head
    QAC --> Encoder
    QAC --> Head
    QMIX --> Encoder
    QMIX --> Head
    
    ModelTemplates --> Wrapper
    
    subgraph "Operating Modes"
        LearnMode["Learn Mode"]
        CollectMode["Collect Mode"]
        EvalMode["Eval Mode"]
    end
    
    BasePolicy --> LearnMode
    BasePolicy --> CollectMode
    BasePolicy --> EvalMode
```

Sources: [ding/policy/base_policy.py:14-453](), [ding/model/template/vac.py:12-456]()

## Core Components

### Configuration System

The Configuration System is a central component that manages all settings for experiments. It provides a structured way to configure various aspects of the training process, including policies, environments, models, and pipeline components.

Key features:
- Support for both YAML and Python-based configuration
- Default configuration templates for common algorithms
- Configuration validation and compilation
- Automatic derivation of dependent configuration parameters

### Policy System

The Policy System implements various reinforcement learning algorithms. It is built around the `BasePolicy` class, which defines the common interface and functionality for all policies.

Notable characteristics:
- Three distinct operating modes: `learn_mode`, `collect_mode`, and `eval_mode`
- Support for both on-policy and off-policy algorithms
- Command mode pattern for consistency across different algorithms
- Integrated state management for checkpointing and resuming training

```python
# Interface for different modes
Policy.learn_function = namedtuple('learn_function', [
    'forward', 'reset', 'info', 'monitor_vars', 
    'get_attribute', 'set_attribute', 'state_dict', 'load_state_dict'
])

Policy.collect_function = namedtuple('collect_function', [
    'forward', 'process_transition', 'get_train_sample', 
    'reset', 'get_attribute', 'set_attribute', 'state_dict', 'load_state_dict'
])

Policy.eval_function = namedtuple('eval_function', [
    'forward', 'reset', 'get_attribute', 
    'set_attribute', 'state_dict', 'load_state_dict'
])
```

Sources: [ding/policy/base_policy.py:14-45](), [ding/policy/base_policy.py:48-81]()

### Model System

The Model System defines neural network architectures used by policies. It is based on PyTorch's `nn.Module` and provides various templates for different algorithm types.

Key components:
- Model Registry for registering and retrieving model templates
- Encoder components for processing environment observations
- Head components for generating actions or value estimates
- Wrapper components for extending model functionality

Example of a model template registration:
```python
@MODEL_REGISTRY.register('vac')
class VAC(nn.Module):
    """
    The neural network and computation graph of algorithms related to 
    (state) Value Actor-Critic (VAC), such as A2C/PPO/IMPALA.
    """
```

Sources: [ding/model/template/vac.py:12-25](), [ding/utils/registry_factory.py:20-24]()

### Environment System

The Environment System manages interactions with reinforcement learning environments. It provides wrappers and managers to standardize environment interfaces and enable parallel execution.

Key components:
- Base Environment Interface defining common methods for all environments
- Environment Wrappers for transforming observations, rewards, and actions
- Environment Managers for running multiple environments in parallel

### Learning System

The Learning System handles the training process for reinforcement learning algorithms. The `BaseLearner` class orchestrates policy updates, checkpointing, and monitoring.

Key features:
- Hook system for customizing behavior at different points in the training process
- Monitoring and logging of training metrics
- Support for distributed training across multiple GPUs
- Checkpoint management for saving and loading model weights

Sources: [ding/worker/learner/base_learner.py:16-49](), [ding/worker/learner/learner_hook.py:12-70]()

## Distributed Training

DI-engine supports distributed training across multiple GPUs using PyTorch's Distributed Data Parallel (DDP). This enables training on larger batch sizes and faster convergence.

Key features:
- Gradient synchronization across multiple GPUs
- Automatic batch size adjustment for distributed settings
- Support for both synchronous and asynchronous parameter updates
- Utilities for process coordination and communication

```python
# Example of gradient synchronization in distributed training
def sync_gradients(self, model: torch.nn.Module) -> None:
    """Synchronize (allreduce) gradients of model parameters in data-parallel multi-GPU training."""
    if self._bp_update_sync:
        for name, param in model.named_parameters():
            if param.requires_grad:
                # Create indicator tensor
                if param.grad is not None:
                    grad_tensor = param.grad.data
                    indicator = torch.tensor(1.0, device=grad_tensor.device)
                else:
                    grad_tensor = torch.zeros_like(param.data)
                    indicator = torch.tensor(0.0, device=grad_tensor.device)
                    param.grad = grad_tensor

                # Reduce gradient using the indicator
                allreduce_with_indicator(param.grad, indicator)
    else:
        synchronize()
```

Sources: [ding/policy/base_policy.py:415-451](), [ding/utils/pytorch_ddp_dist_helper.py:1-291]()

## Deployment and Tools

DI-engine provides various tools for deployment and optimization:

### Kubernetes Integration

Support for deploying training workloads on Kubernetes clusters:
- Custom Kubernetes launcher for creating and managing clusters
- Integration with the DI-orchestrator for distributed training
- Tools for scaling and monitoring training jobs

Sources: [ding/utils/tests/test_k8s_launcher.py:1-76]()

### Memory Profiling

Tools for monitoring and optimizing memory usage:
- Memory profiling for PyTorch models
- Visualization of memory consumption by layer
- Tools for identifying memory bottlenecks

Sources: [ding/utils/memory_helper.py:1-505](), [ding/utils/tests/test_memory_helper.py:1-40]()

## Conclusion

DI-engine provides a comprehensive framework for reinforcement learning research and application. Its modular architecture, extensive algorithm support, and powerful training tools make it suitable for a wide range of decision intelligence tasks. The combination of flexibility, performance, and reproducibility makes it a valuable tool for researchers and practitioners in the field.

Sources: [README.md:47-126]()

---

