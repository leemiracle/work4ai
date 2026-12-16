<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 4 Policy System · fetched 2026-11-13 -->

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/data/buffer/buffer.py](ding/data/buffer/buffer.py)
- [ding/data/buffer/deque_buffer_wrapper.py](ding/data/buffer/deque_buffer_wrapper.py)
- [ding/framework/middleware/tests/test_advantage_estimator.py](ding/framework/middleware/tests/test_advantage_estimator.py)
- [ding/model/template/collaq.py](ding/model/template/collaq.py)
- [ding/model/template/coma.py](ding/model/template/coma.py)
- [ding/model/template/ppg.py](ding/model/template/ppg.py)
- [ding/model/template/q_learning.py](ding/model/template/q_learning.py)
- [ding/model/template/qac.py](ding/model/template/qac.py)
- [ding/model/template/qac_dist.py](ding/model/template/qac_dist.py)
- [ding/model/template/qmix.py](ding/model/template/qmix.py)
- [ding/model/template/qtran.py](ding/model/template/qtran.py)
- [ding/model/template/tests/test_qac.py](ding/model/template/tests/test_qac.py)
- [ding/model/template/wqmix.py](ding/model/template/wqmix.py)
- [ding/policy/cql.py](ding/policy/cql.py)
- [ding/policy/ngu.py](ding/policy/ngu.py)
- [ding/policy/ppo.py](ding/policy/ppo.py)
- [ding/policy/r2d2.py](ding/policy/r2d2.py)
- [ding/policy/r2d2_collect_traj.py](ding/policy/r2d2_collect_traj.py)
- [ding/policy/r2d3.py](ding/policy/r2d3.py)
- [ding/policy/sac.py](ding/policy/sac.py)
- [ding/rl_utils/a2c.py](ding/rl_utils/a2c.py)
- [ding/rl_utils/acer.py](ding/rl_utils/acer.py)
- [ding/rl_utils/adder.py](ding/rl_utils/adder.py)
- [ding/rl_utils/beta_function.py](ding/rl_utils/beta_function.py)
- [ding/rl_utils/coma.py](ding/rl_utils/coma.py)
- [ding/rl_utils/exploration.py](ding/rl_utils/exploration.py)
- [ding/rl_utils/gae.py](ding/rl_utils/gae.py)
- [ding/rl_utils/isw.py](ding/rl_utils/isw.py)
- [ding/rl_utils/ppg.py](ding/rl_utils/ppg.py)
- [ding/rl_utils/retrace.py](ding/rl_utils/retrace.py)
- [ding/rl_utils/td.py](ding/rl_utils/td.py)
- [ding/rl_utils/tests/test_retrace.py](ding/rl_utils/tests/test_retrace.py)
- [ding/rl_utils/upgo.py](ding/rl_utils/upgo.py)
- [ding/rl_utils/vtrace.py](ding/rl_utils/vtrace.py)
- [dizoo/classic_control/pendulum/entry/pendulum_cql_main.py](dizoo/classic_control/pendulum/entry/pendulum_cql_main.py)
- [dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py](dizoo/dmc2gym/config/dmc2gym_sac_pixel_config.py)
- [dizoo/dmc2gym/config/dmc2gym_sac_state_config.py](dizoo/dmc2gym/config/dmc2gym_sac_state_config.py)
- [dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py](dizoo/dmc2gym/entry/dmc2gym_sac_pixel_main.py)
- [dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py](dizoo/dmc2gym/entry/dmc2gym_sac_state_main.py)

</details>



The Policy System in DI-engine is the core component responsible for implementing reinforcement learning algorithms. It defines how agents decide on actions based on observations and manages the training process. This system includes implementations of various RL algorithms such as DQN, PPO, SAC, and QMIX, supporting both single-agent and multi-agent scenarios across discrete, continuous, and hybrid action spaces.

For information about specific algorithm implementations, see the dedicated pages for [Policy Gradient Methods](#4.1), [Value-Based Methods](#4.2), [Actor-Critic Methods](#4.3), and [Multi-Agent Methods](#4.4).

## Policy Architecture

The Policy System is built around a base `Policy` class which defines the core interfaces and functionalities common to all RL algorithms. Specific algorithm implementations inherit from this base class and implement the required methods.

```mermaid
classDiagram
    class Policy {
        <<Abstract>>
        +default_model()
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
        +_monitor_vars_learn()
    }
    
    Policy <|-- PPOPolicy
    Policy <|-- SACPolicy
    Policy <|-- DiscreteSACPolicy 
    Policy <|-- R2D2Policy
    Policy <|-- QMIXPolicy
    Policy <|-- CQLPolicy
    
    class PPOPolicy {
        +config
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
    }
    
    class SACPolicy {
        +config
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
    }
    
    class R2D2Policy {
        +config
        +_init_learn()
        +_forward_learn()
        +_init_collect()
        +_forward_collect()
        +_process_transition()
        +_get_train_sample()
        +_init_eval()
        +_forward_eval()
    }
```

Sources:
- [ding/policy/ppo.py:14-600](ding/policy/ppo.py:14-600)
- [ding/policy/sac.py:19-346](ding/policy/sac.py:19-346)
- [ding/policy/r2d2.py:16-95](ding/policy/r2d2.py:16-95)

Policies in DI-engine follow a common operational mode structure with three primary modes:

1. **Learn Mode**: For updating policy parameters based on collected data
2. **Collect Mode**: For collecting data by interacting with environments
3. **Eval Mode**: For evaluating policy performance without exploration

Each algorithm implementation must define these three modes through corresponding methods:
- `_init_*`: Initializes the necessary components for a specific mode
- `_forward_*`: Defines the forward computation for that mode

## Policy Registry and Configuration

Policies are registered in a central registry, allowing them to be instantiated by name. Each policy has a default configuration that can be customized for specific use cases.

```python
@POLICY_REGISTRY.register('ppo')
class PPOPolicy(Policy):
    config = dict(
        # Policy configuration
        type='ppo',
        cuda=False,
        on_policy=True,
        # ... other config items
    )
    # ... implementation
```

Sources:
- [ding/policy/ppo.py:18-92](ding/policy/ppo.py:18-92)
- [ding/policy/sac.py:19-108](ding/policy/sac.py:19-108)

## Policy Workflow and Interaction

The Policy System interacts with multiple other components of DI-engine, primarily the Model System, Environment System, and Pipeline System. The following diagram illustrates these interactions:

```mermaid
flowchart TD
    subgraph "Policy System"
        Policy["Policy Class"]
        PolicyRegistry["POLICY_REGISTRY"]
        
        subgraph "Policy Modes"
            LearnMode["Learn Mode"]
            CollectMode["Collect Mode"]
            EvalMode["Eval Mode"]
        end
        
        Policy --> LearnMode
        Policy --> CollectMode
        Policy --> EvalMode
        PolicyRegistry --> Policy
    end
    
    subgraph "Model System"
        Model["Neural Networks"]
        ModelRegistry["MODEL_REGISTRY"]
    end
    
    subgraph "Pipeline System"
        Collector["Collector"]
        Learner["Learner"]
        Buffer["Replay Buffer"]
    end
    
    subgraph "Environment System"
        Environment["Environment"]
    end
    
    LearnMode <--> Model
    CollectMode <--> Model
    EvalMode <--> Model
    
    CollectMode <--> Collector
    Collector <--> Environment
    
    LearnMode <--> Learner
    Learner <--> Buffer
    
    ModelRegistry --> Model
    
    Policy -.-> ModelRegistry
```

Sources:
- [ding/policy/ppo.py:94-167](ding/policy/ppo.py:94-167)
- [ding/policy/sac.py:124-193](ding/policy/sac.py:124-193)
- [ding/policy/r2d2.py:162-211](ding/policy/r2d2.py:162-211)

## Policy Learning and Data Flow

The following diagram illustrates the data flow within policy learning:

```mermaid
sequenceDiagram
    participant Buffer as "Replay Buffer"
    participant Policy as "Policy"
    participant Model as "Model"
    participant Optimizer as "Optimizer"
    
    Buffer->>Policy: Data Batch
    Policy->>Policy: Preprocess Data
    Policy->>Model: Forward Pass
    Model-->>Policy: Q-values/Logits
    Policy->>Policy: Compute Loss
    Policy->>Optimizer: Update Weights
    Policy->>Buffer: Update Priorities (if PER)
```

Sources:
- [ding/policy/ppo.py:203-362](ding/policy/ppo.py:203-362)
- [ding/policy/sac.py:195-346](ding/policy/sac.py:195-346)

## Forward Methods and Mode Transitions

```mermaid
flowchart LR
    subgraph "Policy"
        subgraph "Collect Mode"
            FC["_forward_collect()"]
            PT["_process_transition()"]
            GTS["_get_train_sample()"]
        end
        
        subgraph "Learn Mode"
            FL["_forward_learn()"]
        end
        
        subgraph "Eval Mode"
            FE["_forward_eval()"]
        end
        
        FC --> PT --> GTS
        GTS --> FL
    end
    
    subgraph "Environment"
        Env["Environment"]
    end
    
    subgraph "Replay Buffer"
        Buffer["Replay Buffer"]
    end
    
    Env -->|"observation"| FC
    FC -->|"action"| Env
    Env -->|"next_obs, reward, done"| PT
    GTS -->|"train samples"| Buffer
    Buffer -->|"batch data"| FL
    
    Env -->|"observation"| FE
    FE -->|"action"| Env
```

Sources:
- [ding/policy/ppo.py:395-430](ding/policy/ppo.py:395-430)
- [ding/policy/ppo.py:434-463](ding/policy/ppo.py:434-463)
- [ding/policy/ppo.py:465-518](ding/policy/ppo.py:465-518)
- [ding/policy/ppo.py:542-576](ding/policy/ppo.py:542-576)

## Policy Types and Their Models

The Policy System in DI-engine supports various types of reinforcement learning algorithms, each with its own model architecture. The table below summarizes the main policy types and their corresponding models:

| Policy Type | Description | Main Model | Action Space Support |
|-------------|-------------|------------|----------------------|
| PPO | Proximal Policy Optimization | VAC (Value-Actor-Critic) | Discrete, Continuous, Hybrid |
| SAC | Soft Actor-Critic | QAC (Q-Actor-Critic) | Continuous |
| Discrete SAC | Discrete version of SAC | Discrete QAC | Discrete |
| DQN | Deep Q-Network | DQN (Q-Network) | Discrete |
| QRDQN | Quantile Regression DQN | QRDQN (Distributional Q-Network) | Discrete |
| C51DQN | Categorical 51-atom DQN | C51DQN (Distributional Q-Network) | Discrete |
| R2D2 | Recurrent Replay DQN | DRQN (Recurrent Q-Network) | Discrete |
| QMIX | Q-Mixing for MARL | QMIX (Mixing Network) | Discrete |

Sources:
- [ding/policy/ppo.py:95-115](ding/policy/ppo.py:95-115)
- [ding/policy/sac.py:111-122](ding/policy/sac.py:111-122)
- [ding/model/template/q_learning.py:12-133](ding/model/template/q_learning.py:12-133)
- [ding/model/template/qmix.py:101-279](ding/model/template/qmix.py:101-279)

## Policy Component Integration

```mermaid
flowchart TB
    subgraph "Policy"
        direction TB
        Config["Configuration Dict"]
        LearnModel["Learn Model"]
        CollectModel["Collect Model"]
        EvalModel["Eval Model"]
        Optimizer["Optimizer"]
        
        Config --> LearnModel
        Config --> CollectModel
        Config --> EvalModel
        Config --> Optimizer
    end
    
    subgraph "Model System"
        BaseModel["Base Model"]
        ModelWrappers["Model Wrappers"]
        
        BaseModel --> ModelWrappers
    end
    
    subgraph "RL Utils"
        TDLearning["TD Learning"]
        GAE["Generalized Advantage Estimation"]
        Retrace["Retrace Algorithm"]
        VTrace["V-Trace Algorithm"]
    end
    
    BaseModel --> LearnModel
    BaseModel --> CollectModel
    BaseModel --> EvalModel
    
    ModelWrappers -->|"wrap"| LearnModel
    ModelWrappers -->|"wrap"| CollectModel
    ModelWrappers -->|"wrap"| EvalModel
    
    LearnModel <--> TDLearning
    LearnModel <--> GAE
    LearnModel <--> Retrace
    LearnModel <--> VTrace
```

Sources:
- [ding/policy/ppo.py:136-201](ding/policy/ppo.py:136-201)
- [ding/policy/sac.py:124-193](ding/policy/sac.py:124-193)
- [ding/policy/r2d2.py:162-211](ding/policy/r2d2.py:162-211)
- [ding/rl_utils/td.py:26-72](ding/rl_utils/td.py:26-72)
- [ding/rl_utils/gae.py:1-25](ding/rl_utils/gae.py:1-25)

## Common Algorithm Components

Many reinforcement learning algorithms share common components for data processing and loss computation. The following table outlines key utility functions used across different policies:

| Utility Function | Description | Used in |
|------------------|-------------|---------|
| `q_nstep_td_error` | Computes TD error for n-step Q-learning | DQN, R2D2 |
| `v_1step_td_error` | Computes TD error for value function | PPO, SAC |
| `gae` | Generalized Advantage Estimation | PPO |
| `get_train_sample` | Processes transitions into training samples | All policies |
| `get_nstep_return_data` | Computes n-step returns | DQN, R2D2, SAC |

Sources:
- [ding/rl_utils/td.py:26-152](ding/rl_utils/td.py:26-152)
- [ding/rl_utils/adder.py:157-223](ding/rl_utils/adder.py:157-223)
- [ding/rl_utils/gae.py:22-47](ding/rl_utils/gae.py:22-47)

## Policy Modes in Detail

### Learn Mode

The learn mode is responsible for updating policy parameters based on collected data. It typically involves:

1. Data preprocessing
2. Forward pass through the model
3. Loss computation
4. Parameter updates via optimizer
5. Target network updates (if applicable)

Example implementation from PPO:

```python
def _forward_learn(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    # Preprocess data
    data = default_preprocess_learn(data, ignore_done=self._cfg.learn.ignore_done, use_nstep=False)
    
    # PPO forward
    return_infos = []
    self._learn_model.train()
    
    # Iterate through epochs
    for epoch in range(self._cfg.learn.epoch_per_collect):
        # ... compute advantages, values, etc.
        
        # Split data into batches
        for batch in split_data_generator(data, self._cfg.learn.batch_size, shuffle=True):
            # Forward pass
            output = self._learn_model.forward(batch['obs'], mode='compute_actor_critic')
            
            # Compute loss
            # ... PPO-specific loss computation
            
            # Update parameters
            self._optimizer.zero_grad()
            total_loss.backward()
            self._optimizer.step()
            
            # Record metrics
            return_info = {
                'total_loss': total_loss.item(),
                'policy_loss': ppo_loss.policy_loss.item(),
                # ... other metrics
            }
            return_infos.append(return_info)
    
    return return_infos
```

Sources:
- [ding/policy/ppo.py:203-362](ding/policy/ppo.py:203-362)
- [ding/policy/sac.py:195-346](ding/policy/sac.py:195-346)

### Collect Mode

The collect mode is responsible for interacting with the environment to collect new data for training. It typically involves:

1. Processing observations from the environment
2. Selecting actions based on the current policy (with exploration)
3. Processing the transitions for storage in the replay buffer

Example implementation from SAC:

```python
def _forward_collect(self, data: Dict[int, Any], eps: float) -> Dict[int, Any]:
    data_id = list(data.keys())
    data = default_collate(list(data.values()))
    if self._cuda:
        data = to_device(data, self._device)
    self._collect_model.eval()
    with torch.no_grad():
        output = self._collect_model.forward(data, mode='compute_actor', eps=eps)
    if self._cuda:
        output = to_device(output, 'cpu')
    output = default_decollate(output)
    return {i: d for i, d in zip(data_id, output)}

def _process_transition(self, obs: torch.Tensor, policy_output: Dict[str, torch.Tensor],
                       timestep: namedtuple) -> Dict[str, torch.Tensor]:
    transition = {
        'obs': obs,
        'next_obs': timestep.obs,
        'action': policy_output['action'],
        'logit': policy_output['logit'],
        'reward': timestep.reward,
        'done': timestep.done,
    }
    return transition
```

Sources:
- [ding/policy/sac.py:404-466](ding/policy/sac.py:404-466)
- [ding/policy/ppo.py:395-463](ding/policy/ppo.py:395-463)

### Eval Mode

The eval mode is responsible for evaluating the policy's performance. It's similar to collect mode but typically uses a deterministic action selection strategy without exploration:

```python
def _forward_eval(self, data: Dict[int, Any]) -> Dict[int, Any]:
    data_id = list(data.keys())
    data = default_collate(list(data.values()))
    if self._cuda:
        data = to_device(data, self._device)
    self._eval_model.eval()
    with torch.no_grad():
        output = self._eval_model.forward(data, mode='compute_actor')
    if self._cuda:
        output = to_device(output, 'cpu')
    output = default_decollate(output)
    return {i: d for i, d in zip(data_id, output)}
```

Sources:
- [ding/policy/ppo.py:542-576](ding/policy/ppo.py:542-576)
- [ding/policy/sac.py:496-556](ding/policy/sac.py:496-556)

## Policy Models and Templates

The Policy System in DI-engine uses a variety of model templates based on the requirements of different algorithms. These templates provide the neural network architecture for the policy.

```mermaid
classDiagram
    class ModelRegistry {
        +register()
        +build()
    }
    
    ModelRegistry --> DQN
    ModelRegistry --> VAC
    ModelRegistry --> QAC
    ModelRegistry --> QMIX
    ModelRegistry --> DRQN
    
    class DQN {
        +encoder
        +head
        +forward()
    }
    
    class VAC {
        +encoder
        +actor_head
        +critic_head
        +forward()
    }
    
    class QAC {
        +actor_encoder
        +critic_encoder
        +actor_head
        +critic_head
        +forward()
    }
    
    class QMIX {
        +q_network
        +mixer
        +forward()
    }
    
    class DRQN {
        +encoder
        +head
        +rnn
        +forward()
    }
    
    DQN <|-- C51DQN
    DQN <|-- QRDQN
    DQN <|-- BDQ
    
    class C51DQN {
        +distribution_head
    }
    
    class QRDQN {
        +quantile_head
    }
    
    class BDQ {
        +branching_head
    }
```

Sources:
- [ding/model/template/q_learning.py:12-133](ding/model/template/q_learning.py:12-133)
- [ding/model/template/qac.py:12-193](ding/model/template/qac.py:12-193)
- [ding/model/template/qmix.py:101-279](ding/model/template/qmix.py:101-279)

The policy can request a specific model via the `default_model` method, which returns the model name and import path:

```python
def default_model(self) -> Tuple[str, List[str]]:
    if self._cfg.multi_agent:
        return 'mavac', ['ding.model.template.mavac']
    else:
        return 'vac', ['ding.model.template.vac']
```

Sources:
- [ding/policy/ppo.py:95-115](ding/policy/ppo.py:95-115)
- [ding/policy/sac.py:111-122](ding/policy/sac.py:111-122)
- [ding/policy/r2d2.py:148-161](ding/policy/r2d2.py:148-161)

## Policy Monitoring and Visualization

Policies in DI-engine provide a method to monitor training statistics which are then used for logging and visualization. The `_monitor_vars_learn` method returns a list of variable names that should be logged during training:

```python
def _monitor_vars_learn(self) -> List[str]:
    variables = super()._monitor_vars_learn() + [
        'policy_loss',
        'value_loss',
        'entropy_loss',
        'adv_max',
        'adv_mean',
        'approx_kl',
        'clipfrac',
        'value_max',
        'value_mean',
    ]
    if self._action_space == 'continuous':
        variables += ['mu_mean', 'sigma_mean', 'sigma_grad', 'act']
    return variables
```

Sources:
- [ding/policy/ppo.py:578-599](ding/policy/ppo.py:578-599)

## Policy State Management

Policies in DI-engine manage their internal state using `_state_dict_learn` and `_load_state_dict_learn` methods. These methods are responsible for saving and loading the policy's learning state, including model parameters and optimizer states:

```python
def _state_dict_learn(self) -> Dict[str, Any]:
    ret = {
        'model': self._learn_model.state_dict(),
        'target_model': self._target_model.state_dict(),
        'optimizer_q': self._optimizer_q.state_dict(),
        'optimizer_policy': self._optimizer_policy.state_dict(),
    }
    if self._auto_alpha:
        ret.update({'optimizer_alpha': self._alpha_optim.state_dict()})
    return ret

def _load_state_dict_learn(self, state_dict: Dict[str, Any]) -> None:
    self._learn_model.load_state_dict(state_dict['model'])
    self._target_model.load_state_dict(state_dict['target_model'])
    self._optimizer_q.load_state_dict(state_dict['optimizer_q'])
    self._optimizer_policy.load_state_dict(state_dict['optimizer_policy'])
    if self._auto_alpha:
        self._alpha_optim.load_state_dict(state_dict['optimizer_alpha'])
```

Sources:
- [ding/policy/sac.py:349-383](ding/policy/sac.py:349-383)

## Conclusion

The Policy System in DI-engine provides a flexible and extensible framework for implementing a wide range of reinforcement learning algorithms. By separating the policy into different operational modes (learn, collect, eval) and defining clear interfaces for interaction with other components, DI-engine makes it easy to implement new algorithms and integrate them with the rest of the framework.

The system supports various types of reinforcement learning algorithms, from value-based methods like DQN to policy gradient methods like PPO and actor-critic methods like SAC. It also supports both single-agent and multi-agent settings, making it a versatile tool for reinforcement learning research and applications.

---

