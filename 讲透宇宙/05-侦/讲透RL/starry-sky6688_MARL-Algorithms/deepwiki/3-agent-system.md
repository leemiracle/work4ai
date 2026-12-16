<!-- source: DeepWiki mcp.deepwiki.com · repo starry-sky6688/MARL-Algorithms · page 3 Agent System · fetched 2026-11-13 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__pycache__/agent.cpython-37.pyc](agent/__pycache__/agent.cpython-37.pyc)
- [agent/agent.py](agent/agent.py)

</details>



The Agent System acts as the interface between environment interactions and policy decision-making in the MARL-Algorithms codebase. It provides a standardized way for different algorithms to select actions and learn from experience in multi-agent environments.

For information about the specific episode generation process, see [Episode Generation](#4).

## Agent System Overview

The codebase implements two main agent types:

1. **Regular Agents (`Agents` class)** - For non-communicating multi-agent algorithms (VDN, QMIX, IQL, etc.)
2. **Communication Agents (`CommAgents` class)** - For algorithms that enable explicit agent communication

```mermaid
graph TD
    subgraph "Agent System Architecture"
        Runner["Runner"] -->|"Uses"| Agent["Agents"]
        CommRunner["CommRunner"] -->|"Uses"| CommAgent["CommAgents"]
        
        RolloutWorker["RolloutWorker"] -->|"Gets actions from"| Agent
        CommRolloutWorker["CommRolloutWorker"] -->|"Gets actions from"| CommAgent
        
        Agent -->|"Uses"| Policy["Policy (VDN/QMIX/COMA/etc.)"]
        CommAgent -->|"Uses"| CommPolicy["Communication Policy"]
        
        Agent -->|"choose_action()"| ActionSelection["Action Selection"]
        Agent -->|"train()"| PolicyTraining["Policy Training"]
        
        CommAgent -->|"get_action_weights()"| WeightGeneration["Weight Generation"]
        CommAgent -->|"choose_action()"| CommActionSelection["Action Selection"]
    end
```

Sources: [agent/agent.py:7-127](), [agent/agent.py:131-210]()

## Regular Agents Class (`Agents`)

The `Agents` class serves as a wrapper for various MARL algorithm implementations, providing a common interface for action selection and training.

### Initialization

During initialization, the `Agents` class creates the appropriate policy implementation based on the algorithm specified:

```mermaid
graph TD
    subgraph "Agents Initialization"
        AgentsInit["Agents.__init__(args)"] -->|"If args.alg='vdn'"| VDN["VDN Policy"]
        AgentsInit -->|"If args.alg='qmix'"| QMIX["QMIX Policy"]
        AgentsInit -->|"If args.alg='coma'"| COMA["COMA Policy"]
        AgentsInit -->|"If args.alg='maven'"| MAVEN["MAVEN Policy"]
        AgentsInit -->|"If args.alg='qtran_alt'"| QtranAlt["QTRAN-Alt Policy"]
        AgentsInit -->|"If args.alg='qtran_base'"| QtranBase["QTRAN-Base Policy"]
        AgentsInit -->|"If args.alg='iql'"| IQL["IQL Policy"]
        AgentsInit -->|"If args.alg='central_v'"| CentralV["Central-V Policy"]
        AgentsInit -->|"If args.alg='reinforce'"| Reinforce["REINFORCE Policy"]
    end
```

Sources: [agent/agent.py:8-42]()

### Action Selection

The `choose_action` method selects actions based on:
- Current observation
- Last action taken (if using last_action option)
- Agent ID (if using reuse_network option)
- Available actions (defined by environment)
- Exploration rate (epsilon)
- Optional MAVEN latent variable (for MAVEN algorithm)

```mermaid
flowchart TD
    subgraph "Regular Agents Action Selection"
        chooseAction["choose_action()"] --> formatInputs["Format inputs:
        - observation
        - last_action (optional)
        - agent_id (if reuse_network)"]
        formatInputs --> getHiddenState["Get agent's hidden state"]
        getHiddenState --> callRNN["Call policy.eval_rnn()"]
        callRNN --> getQValues["Get Q-values/Action Probs"]
        
        getQValues --> isActorCritic{"Is Actor-Critic?
        (COMA/Central_V/REINFORCE)"}
        isActorCritic -->|"Yes"| softmaxSelection["Choose from softmax distribution"]
        isActorCritic -->|"No"| maskUnavailable["Mask unavailable actions"]
        
        maskUnavailable --> explorationCheck{"Random < epsilon?"}
        explorationCheck -->|"Yes"| randomAction["Choose random available action"]
        explorationCheck -->|"No"| greedyAction["Choose greedy action (argmax)"]
        
        softmaxSelection --> returnAction["Return action"]
        randomAction --> returnAction
        greedyAction --> returnAction
    end
```

Sources: [agent/agent.py:44-83](), [agent/agent.py:85-102]()

### Training Process

The `train` method processes experience batches and delegates training to the policy:

```mermaid
flowchart TD
    subgraph "Regular Agents Training"
        trainMethod["train(batch, train_step, epsilon)"] --> getMaxEpLen["Get max episode length
        from batch['terminated']"]
        getMaxEpLen --> truncateBatch["Truncate batch to max length"]
        truncateBatch --> callPolicyLearn["Call policy.learn()"]
        callPolicyLearn --> checkSaveInterval{"train_step % save_cycle == 0?"}
        checkSaveInterval -->|"Yes"| saveModel["Save policy model"]
        checkSaveInterval -->|"No"| finish["Finish training step"]
        saveModel --> finish
    end
```

Sources: [agent/agent.py:104-127](), [agent/agent.py:118-127]()

## Communication Agents Class (`CommAgents`)

The `CommAgents` class is specialized for algorithms that include explicit communication between agents.

### Initialization

Similar to `Agents`, but focused on communication-based algorithms:

```mermaid
graph TD
    subgraph "CommAgents Initialization"
        CommAgentsInit["CommAgents.__init__(args)"] -->|"If args.alg contains 'reinforce'"| Reinforce["REINFORCE Policy"]
        CommAgentsInit -->|"If args.alg contains 'coma'"| COMA["COMA Policy"]
        CommAgentsInit -->|"If args.alg contains 'central_v'"| CentralV["Central-V Policy"]
    end
```

Sources: [agent/agent.py:132-149]()

### Action Weight Generation

The key difference in `CommAgents` is the separation of weight generation and action selection:

```mermaid
flowchart TD
    subgraph "CommAgents Action Weight Generation"
        getActionWeights["get_action_weights(obs, last_action)"] --> formatInputs["Format inputs:
        - observation
        - last_action (if last_action)
        - agent_id (if reuse_network)"]
        formatInputs --> callRNN["Call policy.eval_rnn()"]
        callRNN --> getWeights["Get action weights"]
        getWeights --> reshapeWeights["Reshape weights to
        (n_agents, n_actions)"]
        reshapeWeights --> returnWeights["Return weights"]
    end
```

Sources: [agent/agent.py:171-187]()

### Action Selection

In `CommAgents`, action selection uses pre-computed weights rather than directly processing observations:

```mermaid
flowchart TD
    subgraph "CommAgents Action Selection"
        chooseAction["choose_action(weights, avail_actions, epsilon)"] --> applySoftmax["Apply softmax to weights"]
        applySoftmax --> applyEpsilon["Add exploration noise
        (epsilon / action_num)"]
        applyEpsilon --> maskUnavailable["Mask unavailable actions
        (set prob to 0)"]
        maskUnavailable --> sampleAction["Sample action from
        categorical distribution"]
        sampleAction --> returnAction["Return action"]
    end
```

Sources: [agent/agent.py:153-169]()

## Key Differences Between Agent Types

The table below summarizes the key differences between the two agent types:

| Feature | `Agents` | `CommAgents` |
|---------|----------|--------------|
| Algorithm Support | VDN, QMIX, IQL, COMA, QTRAN, MAVEN | Communication-based algorithms (variants of REINFORCE, COMA, Central_V) |
| Action Selection | Directly from observations | Two-step: first get weights, then select actions |
| Observation Processing | Processes observations per agent | Processes all agent observations together |
| State Management | Maintains hidden state per agent | Maintains shared hidden state |
| Use Case | Standard MARL algorithms | Algorithms with explicit communication mechanisms |

Sources: [agent/agent.py:7-127](), [agent/agent.py:131-210]()

## Data Flow

The agent system forms a critical part of the overall training pipeline:

```mermaid
sequenceDiagram
    participant Runner as "Runner/CommRunner"
    participant RW as "RolloutWorker/CommRolloutWorker"
    participant Agent as "Agents/CommAgents"
    participant Policy as "Policy Implementation"
    participant Env as "StarCraft II Environment"
    
    Runner->>RW: Generate episode
    loop For each step in episode
        RW->>Env: Get observations, available actions
        
        loop For each agent
            RW->>Agent: Request action(obs, avail_actions, epsilon)
            
            alt If CommAgents
                Agent->>Policy: get_action_weights(obs, last_action)
                Policy-->>Agent: Return action weights
                Agent->>Agent: choose_action(weights, avail_actions, epsilon)
            else If Agents
                Agent->>Policy: eval_rnn(inputs, hidden_state)
                Policy-->>Agent: Return Q-values/probs
                Agent->>Agent: Select action based on Q-values/probs
            end
            
            Agent-->>RW: Return selected action
        end
        
        RW->>Env: Execute joint action
        Env-->>RW: Return rewards, next observations, etc.
    end
    
    RW-->>Runner: Return completed episode
    Runner->>Agent: train(batch, train_step, epsilon)
    Agent->>Policy: learn(batch, max_episode_len, train_step, epsilon)
```

Sources: [agent/agent.py:44-83](), [agent/agent.py:153-169](), [agent/agent.py:171-187](), [agent/agent.py:118-127](), [agent/agent.py:203-210]()

## Implementation Considerations

1. **Hidden State Management**: Both agent types maintain hidden states for RNN-based policies, which persist across timesteps within an episode.

2. **Epsilon Exploration**: Both agent types support epsilon-greedy exploration, but implement it differently:
   - For value-based methods (`Agents`): Random action with probability epsilon
   - For policy gradient methods (both classes): Adding noise to the action probabilities

3. **Action Masking**: Both agent types handle action masking by setting probabilities/values of unavailable actions to zero or negative infinity.

4. **Episode Truncation**: During training, both agent types determine the maximum episode length in a batch to avoid processing padding transitions.

Sources: [agent/agent.py:56-72](), [agent/agent.py:78-82](), [agent/agent.py:104-116](), [agent/agent.py:189-201]()

---

