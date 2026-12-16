<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 9 Reinforcement Learning · fetched 2026-11-24 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abstract_nas/train/utils.py](abstract_nas/train/utils.py)
- [aquadem/README.md](aquadem/README.md)
- [aquadem/actor.py](aquadem/actor.py)
- [aquadem/builder.py](aquadem/builder.py)
- [aquadem/networks.py](aquadem/networks.py)
- [aquadem/requirements.txt](aquadem/requirements.txt)
- [aquadem/run_aquadqn.py](aquadem/run_aquadqn.py)
- [aquadem/utils.py](aquadem/utils.py)
- [aquadem/wrappers.py](aquadem/wrappers.py)
- [autoregressive_diffusion/experiments/images/architectures/unet_utils.py](autoregressive_diffusion/experiments/images/architectures/unet_utils.py)
- [autoregressive_diffusion/experiments/images/custom_train_state.py](autoregressive_diffusion/experiments/images/custom_train_state.py)
- [autoregressive_diffusion/experiments/language/language_train_state.py](autoregressive_diffusion/experiments/language/language_train_state.py)
- [bnn_hmc/make_posterior_surface_plot.py](bnn_hmc/make_posterior_surface_plot.py)
- [d3pm/README.md](d3pm/README.md)
- [d3pm/images/README.md](d3pm/images/README.md)
- [d3pm/images/config.py](d3pm/images/config.py)
- [d3pm/images/main.py](d3pm/images/main.py)
- [d3pm/images/main_test.py](d3pm/images/main_test.py)
- [d3pm/images/main_test_config.py](d3pm/images/main_test_config.py)
- [d3pm/images/model.py](d3pm/images/model.py)
- [d3pm/insertdelete/Insertion_and_Deletion_Forward_Process_Guide.ipynb](d3pm/insertdelete/Insertion_and_Deletion_Forward_Process_Guide.ipynb)
- [d3pm/insertdelete/README.md](d3pm/insertdelete/README.md)
- [d3pm/insertdelete/distributions.py](d3pm/insertdelete/distributions.py)
- [d3pm/insertdelete/dynamic_programs.py](d3pm/insertdelete/dynamic_programs.py)
- [d3pm/insertdelete/forward_process.py](d3pm/insertdelete/forward_process.py)
- [d3pm/insertdelete/math_util.py](d3pm/insertdelete/math_util.py)
- [d3pm/insertdelete/schedules.py](d3pm/insertdelete/schedules.py)
- [d3pm/insertdelete/training_setup.py](d3pm/insertdelete/training_setup.py)
- [d3pm/insertdelete/util.py](d3pm/insertdelete/util.py)
- [d3pm/text/types.py](d3pm/text/types.py)
- [data_selection/wmt/gradient_utils.py](data_selection/wmt/gradient_utils.py)
- [dedal/vocabulary_test.py](dedal/vocabulary_test.py)
- [dql_grasping/collect_eval.py](dql_grasping/collect_eval.py)
- [dql_grasping/ddpg_graph.py](dql_grasping/ddpg_graph.py)
- [dql_grasping/episode_to_transitions.py](dql_grasping/episode_to_transitions.py)
- [dql_grasping/gin_imports.py](dql_grasping/gin_imports.py)
- [dql_grasping/grasping_env.py](dql_grasping/grasping_env.py)
- [dql_grasping/input_data.py](dql_grasping/input_data.py)
- [dql_grasping/kuka.py](dql_grasping/kuka.py)
- [dql_grasping/policies.py](dql_grasping/policies.py)
- [dql_grasping/policies_test.py](dql_grasping/policies_test.py)
- [dql_grasping/q_graph.py](dql_grasping/q_graph.py)
- [dql_grasping/run_env.py](dql_grasping/run_env.py)
- [dql_grasping/run_train_collect_eval.py](dql_grasping/run_train_collect_eval.py)
- [dql_grasping/schedules.py](dql_grasping/schedules.py)
- [dql_grasping/tf_critics.py](dql_grasping/tf_critics.py)
- [dql_grasping/tf_modules.py](dql_grasping/tf_modules.py)
- [dql_grasping/train_collect_eval.py](dql_grasping/train_collect_eval.py)
- [dql_grasping/train_collect_eval_test.py](dql_grasping/train_collect_eval_test.py)
- [dql_grasping/train_ddpg.py](dql_grasping/train_ddpg.py)
- [dql_grasping/train_q.py](dql_grasping/train_q.py)
- [factors_of_influence/fids/camvid.py](factors_of_influence/fids/camvid.py)
- [gift/tasks/metrics.py](gift/tasks/metrics.py)
- [gradient_based_tuning/models.py](gradient_based_tuning/models.py)
- [hypertransformer/tf/core/layerwise.py](hypertransformer/tf/core/layerwise.py)
- [jaxsel/tests/subgraph_extractors_test.py](jaxsel/tests/subgraph_extractors_test.py)
- [jrl/agents/__init__.py](jrl/agents/__init__.py)
- [jrl/agents/batch_ensemble_msg/__init__.py](jrl/agents/batch_ensemble_msg/__init__.py)
- [jrl/agents/batch_ensemble_msg/builder.py](jrl/agents/batch_ensemble_msg/builder.py)
- [jrl/agents/batch_ensemble_msg/learning.py](jrl/agents/batch_ensemble_msg/learning.py)
- [jrl/agents/batch_ensemble_msg/networks.py](jrl/agents/batch_ensemble_msg/networks.py)
- [jrl/agents/bc/__init__.py](jrl/agents/bc/__init__.py)
- [jrl/agents/bc/builder.py](jrl/agents/bc/builder.py)
- [jrl/agents/bc/learning.py](jrl/agents/bc/learning.py)
- [jrl/agents/bc/networks.py](jrl/agents/bc/networks.py)
- [jrl/agents/cql/__init__.py](jrl/agents/cql/__init__.py)
- [jrl/agents/cql/builder.py](jrl/agents/cql/builder.py)
- [jrl/agents/cql/learning.py](jrl/agents/cql/learning.py)
- [jrl/agents/cql/networks.py](jrl/agents/cql/networks.py)
- [jrl/agents/msg/__init__.py](jrl/agents/msg/__init__.py)
- [jrl/agents/msg/builder.py](jrl/agents/msg/builder.py)
- [jrl/agents/msg/learning.py](jrl/agents/msg/learning.py)
- [jrl/agents/msg/networks.py](jrl/agents/msg/networks.py)
- [jrl/agents/snr/__init__.py](jrl/agents/snr/__init__.py)
- [jrl/agents/snr/builder.py](jrl/agents/snr/builder.py)
- [jrl/agents/snr/learning.py](jrl/agents/snr/learning.py)
- [jrl/agents/snr/snr_utils.py](jrl/agents/snr/snr_utils.py)
- [jrl/localized/runner.py](jrl/localized/runner.py)
- [kws_streaming/models_sub/base_model.py](kws_streaming/models_sub/base_model.py)
- [pvn/configs/dsm.py](pvn/configs/dsm.py)
- [pvn/datasets/atari.py](pvn/datasets/atari.py)
- [pvn/indicator_functions.py](pvn/indicator_functions.py)
- [pvn/networks.py](pvn/networks.py)
- [pvn/offline.py](pvn/offline.py)
- [pvn/online.py](pvn/online.py)
- [pvn/state.py](pvn/state.py)
- [pvn/train.py](pvn/train.py)
- [pvn/utils/acme_utils.py](pvn/utils/acme_utils.py)
- [pvn/utils/config_utils.py](pvn/utils/config_utils.py)
- [pvn/utils/jax_utils.py](pvn/utils/jax_utils.py)
- [pvn/utils/tree_utils.py](pvn/utils/tree_utils.py)
- [social_rl/README.md](social_rl/README.md)
- [social_rl/adversarial_env/README.md](social_rl/adversarial_env/README.md)
- [social_rl/adversarial_env/adversarial_driver.py](social_rl/adversarial_env/adversarial_driver.py)
- [social_rl/adversarial_env/adversarial_env.py](social_rl/adversarial_env/adversarial_env.py)
- [social_rl/adversarial_env/adversarial_env_parallel.py](social_rl/adversarial_env/adversarial_env_parallel.py)
- [social_rl/adversarial_env/adversarial_eval.py](social_rl/adversarial_env/adversarial_eval.py)
- [social_rl/adversarial_env/configs/adversarial_env_regret.gin](social_rl/adversarial_env/configs/adversarial_env_regret.gin)
- [social_rl/adversarial_env/configs/adversarial_env_regret_no_env_rnn.gin](social_rl/adversarial_env/configs/adversarial_env_regret_no_env_rnn.gin)
- [social_rl/adversarial_env/configs/domain_randomization.gin](social_rl/adversarial_env/configs/domain_randomization.gin)
- [social_rl/adversarial_env/train_adversarial_env.py](social_rl/adversarial_env/train_adversarial_env.py)
- [social_rl/multiagent_tfagents/README.md](social_rl/multiagent_tfagents/README.md)
- [social_rl/multiagent_tfagents/football_gym_env.py](social_rl/multiagent_tfagents/football_gym_env.py)
- [social_rl/multiagent_tfagents/joint_attention/README.md](social_rl/multiagent_tfagents/joint_attention/README.md)
- [social_rl/multiagent_tfagents/joint_attention/attention_networks.py](social_rl/multiagent_tfagents/joint_attention/attention_networks.py)
- [social_rl/multiagent_tfagents/joint_attention/attention_ppo_agent.py](social_rl/multiagent_tfagents/joint_attention/attention_ppo_agent.py)
- [social_rl/multiagent_tfagents/joint_attention/attention_ppo_policy.py](social_rl/multiagent_tfagents/joint_attention/attention_ppo_policy.py)
- [social_rl/multiagent_tfagents/joint_attention/drivers.py](social_rl/multiagent_tfagents/joint_attention/drivers.py)
- [social_rl/multiagent_tfagents/joint_attention/joint_attention_train_eval.py](social_rl/multiagent_tfagents/joint_attention/joint_attention_train_eval.py)
- [social_rl/multiagent_tfagents/joint_attention/test_attention.py](social_rl/multiagent_tfagents/joint_attention/test_attention.py)
- [social_rl/multiagent_tfagents/joint_attention/utils.py](social_rl/multiagent_tfagents/joint_attention/utils.py)
- [social_rl/multiagent_tfagents/multiagent_gym_env.py](social_rl/multiagent_tfagents/multiagent_gym_env.py)
- [social_rl/multiagent_tfagents/multiagent_metrics.py](social_rl/multiagent_tfagents/multiagent_metrics.py)
- [social_rl/multiagent_tfagents/multiagent_ppo.py](social_rl/multiagent_tfagents/multiagent_ppo.py)
- [social_rl/multiagent_tfagents/multiagent_ppo_policy.py](social_rl/multiagent_tfagents/multiagent_ppo_policy.py)
- [social_rl/multiagent_tfagents/multiagent_train_eval.py](social_rl/multiagent_tfagents/multiagent_train_eval.py)
- [social_rl/multiagent_tfagents/multigrid_networks.py](social_rl/multiagent_tfagents/multigrid_networks.py)
- [social_rl/multiagent_tfagents/test_multiagent.py](social_rl/multiagent_tfagents/test_multiagent.py)
- [social_rl/multiagent_tfagents/utils.py](social_rl/multiagent_tfagents/utils.py)
- [social_rl/requirements.txt](social_rl/requirements.txt)
- [social_rl/run.sh](social_rl/run.sh)

</details>



The `google-research` repository contains a diverse suite of reinforcement learning (RL) frameworks ranging from multi-agent social simulations to offline RL for robotic control and advanced exploration strategies. These implementations leverage high-performance backends like JAX and TensorFlow, often building upon the `acme` and `tf_agents` libraries to provide scalable training loops and modular agent architectures.

## Sub-Research Areas

### Multi-Agent and Social RL
This area focuses on independent learning in multi-agent environments, particularly within gridworlds and competitive/cooperative settings. The core implementation is the `MultiagentPPO` agent, where each agent learns an independent policy while potentially tracking other agents' states through recurrent architectures. Research here also includes adversarial environment generation, where a "teacher" agent designs levels to challenge "student" agents, and joint attention mechanisms to improve coordination.

*   **Key Components**: `MultiagentPPO` [social_rl/multiagent_tfagents/multiagent_ppo.py:38-82](), `MultiGrid` environment registration [social_rl/multiagent_tfagents/multiagent_train_eval.py:57-59](), and joint attention drivers [social_rl/multiagent_tfagents/multiagent_train_eval.py:62-63]().

For details, see [Multi-Agent and Social RL](#9.1).

### Offline RL and Robotic Control
Research in offline RL addresses the challenge of learning optimal policies from static datasets without environment interaction. The repository implements several state-of-the-art offline agents, including Multi-Step Greedy (MSG), Conservative Q-Learning (CQL), and Spectral Norm Regularization (SNR). These methods are applied to complex tasks like robotic grasping and continuous control. The **AQuaDem** framework further extends this by augmenting reinforcement learning with expert demonstrations.

*   **Key Components**: `MSGLearner` [jrl/agents/msg/learning.py:59-101](), `SNRLearner` [jrl/agents/snr/learning.py:61-106](), and the `AquademBuilder` for demonstration-augmented RL [aquadem/builder.py:65-85]().
*   **Robotics**: DQL-based grasping environments and training loops [dql_grasping/run_env.py:52-84]().

For details, see [Offline RL and Robotic Control](#9.2).

### Exploration and AutoML
This section covers strategies for hard-exploration problems where rewards are sparse. It includes specialized exploration schedules and evolutionary algorithms for neural architecture search (AutoML Zero). These systems often involve complex state management and distributed training to search through vast spaces of potential model architectures or environment interactions.

*   **Key Components**: Exploration schedules in environment loops [dql_grasping/run_env.py:105-110](), and specialized `TrainState` management for fitted value iteration [pvn/state.py:88-113]().

For details, see [Exploration and AutoML](#9.3).

## System Architecture Overview

The following diagram illustrates the relationship between high-level RL concepts and the specific code entities that implement them within the repository.

### RL Training Lifecycle
The system follows a standard loop where a `Builder` creates a `Learner` and an `Actor`, which interact via an `EnvironmentLoop`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Configuration"]
        B["Training Loop"]
        C["Data Collection"]
    end

    subgraph "Code Entity Space"
        A --> D["AquademConfig"]
        A --> E["DQNConfig"]
        B --> F["acme.EnvironmentLoop"]
        B --> G["LocalLayout"]
        C --> H["Reverb Replay"]
        C --> I["SARSTransition"]
    end

    D --> J["AquademBuilder"]
    E --> J
    J --> K["AquademLearner"]
    J --> L["AquademActor"]
    F --> L
    K --> H
    I --> K
```
**Sources**: [aquadem/run_aquadqn.py:46-92](), [aquadem/builder.py:65-135](), [dql_grasping/input_data.py:29-31]()

### Offline RL Learner Architecture
Offline learners like MSG and SNR extend the standard `acme.Learner` to handle regularization and ensemble methods.

```mermaid
graph LR
    subgraph "Offline RL Concepts"
        M["Ensemble Learning"]
        N["Regularization"]
        O["Policy Optimization"]
    end

    subgraph "Code Entities"
        M --> P["MSGLearner"]
        N --> Q["SNRLearner"]
        O --> R["TrainingState"]
    end

    P --> S["deep_ensembles"]
    Q --> T["snr_alpha"]
    R --> U["policy_params"]
    R --> V["q_params"]
```
**Sources**: [jrl/agents/msg/learning.py:59-101](), [jrl/agents/snr/learning.py:48-59](), [jrl/agents/snr/learning.py:173-175]()

## Key Classes and Roles

| Class | Path | Role |
| :--- | :--- | :--- |
| `AquademBuilder` | [aquadem/builder.py:65]() | Orchestrates the creation of learners and actors for demonstration-augmented RL. |
| `MultiagentPPO` | [social_rl/multiagent_tfagents/multiagent_ppo.py:38]() | Implements independent PPO agents for multi-agent environments. |
| `MSGLearner` | [jrl/agents/msg/learning.py:59]() | Handles the learning logic for the Multi-Step Greedy offline RL algorithm. |
| `SNRLearner` | [jrl/agents/snr/learning.py:61]() | Implements Spectral Norm Regularization to stabilize offline training. |
| `TrainState` | [pvn/state.py:47]() | A JAX-compatible container for model parameters, optimizer state, and step counts. |
| `SARSTransition` | [dql_grasping/input_data.py:29]() | A named tuple defining the standard (State, Action, Reward, State+1) data structure. |

**Sources**: [aquadem/builder.py:65-85](), [social_rl/multiagent_tfagents/multiagent_ppo.py:38-82](), [jrl/agents/msg/learning.py:59-101](), [jrl/agents/snr/learning.py:61-106](), [pvn/state.py:47-68](), [dql_grasping/input_data.py:29-31]()

---

