<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 5 Training and Evaluation Pipeline · fetched 2026-12-07 -->

# Training and Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py)
- [tactile_gym/sb3_helpers/eval_agent_utils.py](tactile_gym/sb3_helpers/eval_agent_utils.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



The **Tactile-Gym 2.0** training system is built upon **Stable-Baselines3 (SB3)** and **SB3-contrib**, providing a standardized pipeline for training, retraining, and evaluating Reinforcement Learning agents across diverse tactile tasks. The system is designed to handle multi-modal observations (tactile images, visual images, and state vectors) through custom neural network architectures and vectorized environments.

### System Overview

The pipeline is orchestrated by `train_agent.py`, which integrates environment creation, hyperparameter loading, and callback management. The diagram below illustrates the relationship between the primary code entities.

#### Training Orchestration Flow
```mermaid
graph TD
    subgraph "CLI / Entry Point"
        TA["train_agent.py"]
    end

    subgraph "Configuration"
        P["params/ (e.g., edge_follow_params.py)"]
        IP["import_parameters()"]
    end

    subgraph "Environment Factory"
        RU["rl_utils.py"]
        MTE["make_training_envs()"]
        MEE["make_eval_env()"]
    end

    subgraph "Stable-Baselines3 Core"
        PPO["PPO / SAC / RAD_PPO"]
        CB["EvalCallback / FullPlottingCallback"]
    end

    TA --> IP
    IP --> P
    TA --> MTE
    TA --> MEE
    MTE --> RU
    MEE --> RU
    TA --> PPO
    PPO --> CB
    PPO -->|"model.learn()"| TA
```
**Sources:** [tactile_gym/sb3_helpers/train_agent.py:7-26](), [tactile_gym/sb3_helpers/train_agent.py:70-137]()

---

### Training Agents with Stable-Baselines3
The primary entry point for training is the `train_agent()` function in `train_agent.py`. It initializes the save directory structure, exports parameters to JSON for reproducibility, and sets up parallelized environments using `SubprocVecEnv`. The system also supports **RAD (Reinforcement Learning with Augmented Data)** via `RAD_PPO` and `RAD_SAC` to improve sim-to-real transfer through image augmentations.

For details on training logic, directory structures, and sim-to-real retraining, see [Training Agents with Stable-Baselines3](#5.1).

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:70-93](), [tactile_gym/sb3_helpers/train_agent.py:121-130]()

---

### Hyperparameter Configuration Files
Each task (e.g., `edge_follow`, `object_push`) has a dedicated parameters file. These files define two critical dictionaries:
1.  **`rl_params`**: High-level training settings like `total_timesteps`, `n_envs`, `eval_freq`, and the `observation_mode`.
2.  **`algo_params`**: Algorithm-specific hyperparameters passed directly to SB3 (e.g., `learning_rate`, `batch_size`, `n_steps`).

For details on per-task configurations and RAD augmentation settings, see [Hyperparameter Configuration Files](#5.2).

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:14](), [tactile_gym/sb3_helpers/train_agent.py:90-91]()

---

### Neural Network Architecture
Tactile-Gym uses a specialized feature extractor, `CustomCombinedExtractor`, to process multi-modal inputs. It branches the observation dictionary:
*   **CNN Branch**: Uses `NatureCNN` or `ImpalaCNN` to process tactile and visual images.
*   **MLP Branch**: Processes "extended features" (state vectors like TCP position or object velocity).

The features are concatenated before being passed to the policy and value networks.

#### Data Flow in CustomCombinedExtractor
```mermaid
graph LR
    subgraph "Observation Dictionary"
        T["'tactile' (Image)"]
        V["'visual' (Image)"]
        EF["'extended_feature' (Vector)"]
    end

    subgraph "CustomCombinedExtractor"
        CNN_T["ImpalaCNN / NatureCNN"]
        CNN_V["ImpalaCNN / NatureCNN"]
        MLP["Flatten / Linear"]
        CONCAT["torch.cat()"]
    end

    T --> CNN_T
    V --> CNN_V
    EF --> MLP
    CNN_T --> CONCAT
    CNN_V --> CONCAT
    MLP --> CONCAT
    CONCAT -->|"Latent Features"| Policy["SB3 Policy Network"]
```
For details on the CNN implementations and wiring via `policy_kwargs`, see [Neural Network Architecture: CustomCombinedExtractor](#5.3).

**Sources:** [tactile_gym/sb3_helpers/custom/custom_torch_layers.py](), [tactile_gym/sb3_helpers/train_agent.py:32]()

---

### Evaluation, Callbacks, and Plotting
The pipeline includes automated evaluation during and after training:
*   **`EvalCallback`**: Periodically runs the agent in a separate `make_eval_env` to track the "best" model based on mean reward.
*   **`FullPlottingCallback`**: Generates real-time training curves (reward, success rate, episode length).
*   **`final_evaluation()`**: Executed post-training to record `.mp4` videos of the agent's performance using OpenCV.

For details on evaluation utilities and plotting tools, see [Evaluation, Callbacks, and Plotting](#5.4).

**Sources:** [tactile_gym/sb3_helpers/eval_agent_utils.py:13-77](), [tactile_gym/sb3_helpers/train_agent.py:106-119]()

---

