<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 7 AI and Research Framework · fetched 2026-11-13 -->

# AI and Research Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)
- [configs.py](configs.py)

</details>



The AI and Research Framework provides the infrastructure for conducting multi-agent artificial intelligence research within Neural MMO. This framework centers around the Trinity API system, which enables distributed AI training and evaluation across multiple agents, environments, and computational resources. The framework supports both direct neural network integration for research workflows and standardized reinforcement learning interfaces for external AI systems.

For information about the underlying simulation components that AI agents interact with, see [Core Architecture](#3). For details about how agents perform actions in the environment, see [Action System](#5).

## Overview

The AI and Research Framework consists of two primary API interfaces and supporting neural network infrastructure:

```mermaid
graph TB
    subgraph "Entry Points"
        Forge["Forge.py<br/>Main Orchestrator"]
    end
    
    subgraph "API Interfaces"
        Native["Native API<br/>smith.Native"]
        VecEnv["VecEnv API<br/>smith.VecEnv"]
    end
    
    subgraph "Trinity System"
        Trinity["Trinity<br/>Research Framework"]
        Pantheon["Pantheon<br/>Cluster Level"]
        God["God<br/>Server Level"]
        Sword["Sword<br/>Agent Level"]
    end
    
    subgraph "Neural Components"
        ANN["ANN<br/>Neural Network"]
        Smith["smith<br/>Environment Factory"]
    end
    
    subgraph "Configuration"
        Experiments["Experiment Configs<br/>Law vs Chaos"]
    end
    
    Forge --> Native
    Forge --> VecEnv
    
    Native --> Trinity
    VecEnv --> ANN
    
    Trinity --> Pantheon
    Trinity --> God
    Trinity --> Sword
    
    Smith --> Native
    Smith --> VecEnv
    
    Experiments --> Trinity
    Experiments --> ANN
```

Sources: [Forge.py:1-75](), [configs.py:1-64]()

## Trinity API Architecture

The Trinity system provides a three-tier hierarchy for distributed AI research:

| Component | Level | Purpose |
|-----------|-------|---------|
| `Pantheon` | Cluster | Gradient aggregation, optimization, model saving |
| `God` | Server | Entity spawning, population management, tagging |
| `Sword` | Agent | Neural networks, action decisions, rollout collection |

The Trinity system is instantiated and used in the Native API approach:

```mermaid
graph LR
    subgraph "Trinity Initialization"
        TrinityClass["Trinity(Pantheon, God, Sword)"]
        PantheonComponent["Pantheon<br/>Cluster Management"]
        GodComponent["God<br/>Server Management"] 
        SwordComponent["Sword<br/>Agent Management"]
    end
    
    subgraph "Native Environment"
        SmithNative["smith.Native(config, args, trinity)"]
        EnvRun["env.run()"]
    end
    
    TrinityClass --> PantheonComponent
    TrinityClass --> GodComponent
    TrinityClass --> SwordComponent
    
    TrinityClass --> SmithNative
    SmithNative --> EnvRun
```

Sources: [Forge.py:6](), [Forge.py:50-57]()

## API Interface Comparison

Neural MMO provides two distinct API interfaces for different research needs:

### Native API

The Native API provides direct integration with the Trinity research framework:

```python
# From Forge.py lines 50-57
class NativeExample:
   def __init__(self, config, args):
      trinity = Trinity(Pantheon, God, Sword)
      self.env = smith.Native(config, args, trinity)

   def run(self):
      while True:
         self.env.run()
```

**Characteristics:**
- Direct Trinity object usage
- Research-focused workflow
- Integrated neural network training
- Optimized for distributed computation

### VecEnv API

The VecEnv API provides a gym-compatible interface for external decision systems:

```python
# From Forge.py lines 23-48
class GymExample:
   def __init__(self, config, args):
      self.env = smith.VecEnv(config, args, self.step)
      self.envsObs = self.env.reset()
      from forge.trinity import ANN 
      self.ann = ANN(config)

   def step(self):
      actions = []
      for obs in self.envsObs: # Environment
         atns = []
         for ob in obs: # Agent
            ent, stim = ob
            action, arguments, atnArgs, val = self.ann(ent, stim)
            atns.append((ent.entID, action, arguments, float(val)))
         actions.append(atns)
      self.envsObs, rews, dones, infos = self.env.step(actions)
```

**Characteristics:**
- External decision-making loop
- Step-based communication
- RL framework compatibility
- Manual action collection and processing

Sources: [Forge.py:20-48](), [Forge.py:50-57]()

## Neural Network Integration

The framework integrates neural networks through the `ANN` (Artificial Neural Network) component:

```mermaid
graph TB
    subgraph "Neural Network Flow"
        EntityStim["Entity + Stimuli<br/>Input"]
        ANNProcess["ANN(ent, stim)<br/>Neural Processing"]
        ActionOutput["action, arguments, atnArgs, val<br/>Output"]
    end
    
    subgraph "ANN Configuration"
        ConfigParams["Config Parameters<br/>HIDDEN, NATTN, ENTROPY"]
        NetworkArch["Network Architecture<br/>Hidden Layers, Attention"]
    end
    
    EntityStim --> ANNProcess
    ANNProcess --> ActionOutput
    ConfigParams --> ANNProcess
    ConfigParams --> NetworkArch
```

The `ANN` component processes entity observations and environmental stimuli to generate:
- `action`: The selected action type
- `arguments`: Action-specific parameters  
- `atnArgs`: Processed action arguments
- `val`: Value estimation for the state

Sources: [Forge.py:29-42]()

## Research Configuration Framework

The framework supports experimental research through configurable parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `HIDDEN` | int | Hidden layer size (default: 32) |
| `NATTN` | int | Number of attention heads (default: 2) |
| `NPOP` | int | Population size (default: 1) |
| `ENTROPY` | float | Entropy regularization (default: 0.01) |
| `SHAREINIT` | bool | Shared initialization |
| `AUTO_TARGET` | bool | Automatic targeting |

### Experiment Types

The framework provides two primary experimental configurations:

**Law Configuration (Foraging Only):**
```python
# From configs.py lines 28-30
def MELEEDAMAGE(self, ent, targ): return 0
def RANGEDAMAGE(self, ent, targ): return 0  
def MAGEDAMAGE(self, ent, targ): return 0
```

**Chaos Configuration (Combat Enabled):**
```python
# From configs.py lines 47-63
def MELEEDAMAGE(self, ent, targ):
   dmg = 10
   targ.applyDamage(dmg)
   self.vamp(ent, targ, self.VAMPYR, dmg)
   return dmg
```

The Chaos configuration includes vampirism mechanics where attacking agents gain resources from their targets.

Sources: [configs.py:6-21](), [configs.py:23-31](), [configs.py:33-63]()

## Environment Factory System

The `smith` factory system creates appropriate environment instances based on the chosen API:

```mermaid
graph LR
    subgraph "Smith Factory"
        SmithModule["smith Module<br/>Environment Factory"]
        NativeFactory["smith.Native<br/>Trinity Integration"]
        VecEnvFactory["smith.VecEnv<br/>Gym Interface"]
    end
    
    subgraph "Configuration Input"
        ConfigObj["config<br/>Experiment Parameters"]
        ArgsObj["args<br/>Runtime Arguments"]
    end
    
    ConfigObj --> SmithModule
    ArgsObj --> SmithModule
    SmithModule --> NativeFactory
    SmithModule --> VecEnvFactory
```

The factory system handles:
- Environment instantiation based on API choice
- Configuration parameter injection
- Runtime argument processing
- Rendering mode setup

Sources: [Forge.py:25](), [Forge.py:53]()

## Usage Patterns

The framework supports different usage patterns depending on research requirements:

### Research Mode (Native API)
- Direct Trinity integration
- Automatic neural network management
- Distributed training capabilities
- Optimized for large-scale experiments

### Development Mode (VecEnv API)  
- External decision control
- Step-by-step debugging capability
- Custom neural network architectures
- Integration with external RL frameworks

The choice between APIs is configured through command-line arguments and determines the execution flow throughout the system.

Sources: [Forge.py:8-18](), [Forge.py:59-74]()

---

