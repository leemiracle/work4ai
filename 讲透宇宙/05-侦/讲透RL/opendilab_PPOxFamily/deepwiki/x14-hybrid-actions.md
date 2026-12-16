<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Hybrid Actions · fetched 2026-12-07 -->

# Hybrid Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2_action/hybrid_tutorial.py](chapter2_action/hybrid_tutorial.py)
- [chapter2_action/hybrid_tutorial_zh.py](chapter2_action/hybrid_tutorial_zh.py)

</details>



## Purpose and Scope

This document explains how to implement Proximal Policy Optimization (PPO) for environments with hybrid action spaces. Hybrid action spaces combine discrete and continuous actions, typically in a tree-like structure, where an agent first selects an action type (discrete) and then provides corresponding arguments (continuous). This pattern is common in complex decision-making applications like StarCraftII and Honor of Kings.

For information about discrete-only action spaces, see [Discrete Actions](#3.1).

Sources: [chapter2_action/hybrid_tutorial.py:1-20]()

## What are Hybrid Actions?

Hybrid action spaces (often called parameterized action spaces) contain multiple controllable variables organized in a tree structure. In a typical hybrid action space:

1. Middle nodes represent discrete selections (e.g., choosing between "move", "attack", or "use ability")
2. Leaf nodes provide parameters for the selected action, which can be either discrete or continuous (e.g., coordinates for movement, target selection for attack)

This complexity requires specialized algorithm design and code implementation.

### Hybrid Action Structure

```mermaid
graph TD
    subgraph "Tree Structure of Hybrid Actions"
        Root["Action Selection"] --> A["Action Type A"]
        Root --> B["Action Type B"]
        Root --> C["Action Type C"]
        
        A --> A1["Parameter A1"]
        A --> A2["Parameter A2"]
        
        B --> B1["Parameter B1"]
        
        C --> C1["Parameter C1"]
        C --> C2["Parameter C2"]
        C --> C3["Parameter C3"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: [chapter2_action/hybrid_tutorial.py:10-16]()

## Hybrid Policy Network Architecture

The implementation of a policy network for hybrid action spaces requires special design considerations. The `HybridPolicyNetwork` class demonstrates this architecture:

```mermaid
graph LR
    subgraph "HybridPolicyNetwork Architecture"
        Input["State Input"] --> Encoder["Encoder<br>(MLP Layers)"]
        Encoder --> ActionType["Action Type Head<br>(Discrete Logits)"]
        Encoder --> ActionArgs["Action Args Head<br>(Continuous Params)"]
        
        ActionArgs --> Mu["mu"]
        ActionArgs --> Sigma["sigma"]
        
        ActionType --> SampleDiscrete["Discrete Sampling"]
        Mu --> SampleContinuous["Continuous Sampling"]
        Sigma --> SampleContinuous
        
        SampleDiscrete --> Mask["Action-Specific Mask"]
        SampleContinuous --> FilteredArgs["Filtered Action Args"]
        Mask --> FilteredArgs
    end
    
    style Input fill:white,stroke:black
    style Encoder fill:white,stroke:black
    style ActionType fill:white,stroke:black
    style ActionArgs fill:white,stroke:black
```

The network contains three key components:

1. **Encoder**: Transforms raw state observations into embedding vectors
2. **Action Type Head**: Outputs discrete logits for action type selection
3. **Action Args Head**: Produces continuous parameters (mean and standard deviation) for action arguments

Sources: [chapter2_action/hybrid_tutorial.py:28-80]()

### Network Implementation

The policy network implementation follows this pattern:

1. An encoder processes the state input through MLP layers
2. The action type head produces logits for discrete action selection
3. The action args head produces mu (mean) and sigma (standard deviation) for continuous parameter distributions

The forward pass of this network returns a treetensor structure containing both action types and arguments.

Sources: [chapter2_action/hybrid_tutorial.py:58-80]()

## Sampling Hybrid Actions

Sampling hybrid actions involves a two-step process:

1. **Discrete Action Type Sampling**: Convert logits to probabilities using softmax, then sample from a categorical distribution
2. **Continuous Action Parameters Sampling**: Sample parameters from a multivariate Gaussian distribution with the produced means and standard deviations

```mermaid
graph TD
    subgraph "Hybrid Action Sampling Process"
        Logit["Network Output<br>(Treetensor)"] --> DiscreteLogit["action_type logits"]
        Logit --> ContinuousParams["action_args params<br>(mu, sigma)"]
        
        DiscreteLogit --> Softmax["Softmax"]
        Softmax --> CategoricalDist["Categorical Distribution"]
        CategoricalDist --> ActionType["Sampled action_type"]
        
        ContinuousParams --> NormalDist["Normal Distribution"]
        NormalDist --> IndependentDist["Independent Distribution"]
        IndependentDist --> ActionArgs["Sampled action_args"]
        
        ActionType --> Mask["Action-Specific Mask"]
        ActionArgs --> MaskedSelect["Masked Selection"]
        Mask --> MaskedSelect
        
        MaskedSelect --> FinalAction["Final Hybrid Action"]
    end
    
    style Logit fill:white,stroke:black
    style ActionType fill:white,stroke:black
    style ActionArgs fill:white,stroke:black
    style FinalAction fill:white,stroke:black
```

Sources: [chapter2_action/hybrid_tutorial.py:84-114]()

### Action Masking

A critical aspect of hybrid actions is the masking procedure. Since not all continuous parameters are applicable to all discrete action types, we apply a mask to filter out irrelevant parameters:

1. Each discrete action type has an associated mask indicating which parameters are relevant
2. After sampling both action type and arguments, the mask is applied to select only the parameters needed for the chosen action

This is implemented in the test function, where `data_mask` selects relevant parameters for each sampled action.

Sources: [chapter2_action/hybrid_tutorial.py:139-145]()

## Using Treetensor for Hybrid Actions

The implementation relies on the `treetensor` library to structure hierarchical data. Treetensor allows:

1. Organizing related data in a tree-like structure
2. Performing operations on the entire tree structure
3. Accessing specific branches of data with simple syntax

For hybrid actions, this provides a clean way to organize:
- Action type (discrete) 
- Action parameters (continuous)
- Distribution parameters (mu, sigma)

To use treetensor, install it with `pip install DI-treetensor`.

Sources: [chapter2_action/hybrid_tutorial.py:18-24]()

## Example Implementation

Let's walk through a complete example of hybrid action implementation:

1. **Define the policy network** that outputs both discrete and continuous components
2. **Forward pass** through the network to get action distribution parameters
3. **Sample actions** from the distributions
4. **Apply masks** to select only relevant parameters
5. **Use the final action** in the environment

The test function in the tutorial demonstrates this workflow:

```
1. Define action shape and mask
2. Create a policy network
3. Process state through the network
4. Sample hybrid actions
5. Apply action-specific masks to filter parameters
```

The mask structure is critical - it defines the relationship between action types and their parameters. For example, the mask `[[0, 1, 0], [1, 0, 0], [0, 0, 1]]` indicates:
- Action type 0 only uses parameter 1
- Action type 1 only uses parameter 0
- Action type 2 only uses parameter 2

Sources: [chapter2_action/hybrid_tutorial.py:117-149]()

## Integration with PPO

When using hybrid actions with PPO, the policy network outputs both discrete and continuous components, but the core PPO algorithm remains largely unchanged. The main adaptations are:

1. **Policy Network**: Modified to output both discrete and continuous distributions
2. **Action Sampling**: Handles both types of outputs
3. **Loss Calculation**: Combines losses from discrete and continuous components

The clipped objective function for PPO remains the same:

$$J(\theta) = \min(\frac{\pi_{\theta}(a_{t}|s_{t})}{\pi_{\theta_k}(a_{t}|s_{t})}A^{\theta_k}(s_{t},a_{t}),\text{clip}(\frac{\pi_{\theta}(a_{t}|s_{t})}{\pi_{\theta_k}(a_{t}|s_{t})}, 1-\epsilon,1+\epsilon)A^{\theta_k}(s_{t},a_{t}))$$

The policy ratio calculation needs to account for both discrete and continuous components of the action.

Sources: [chapter2_action/hybrid_tutorial.py:4-8]()

## Summary

Hybrid action spaces provide a powerful framework for complex decision-making problems. Key points to remember:

1. Hybrid actions combine discrete action selection with continuous parameters
2. Implementation requires a specialized policy network architecture
3. Action sampling involves both categorical and normal distributions
4. Masking is essential to select relevant parameters for each action type
5. Treetensor simplifies the management of hierarchical action structures

This approach enables reinforcement learning algorithms like PPO to tackle more complex environments with structured decision spaces.

Sources: [chapter2_action/hybrid_tutorial.py:1-154]()

---

