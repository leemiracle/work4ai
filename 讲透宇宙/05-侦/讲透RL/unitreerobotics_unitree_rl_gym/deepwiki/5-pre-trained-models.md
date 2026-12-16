<!-- source: DeepWiki mcp.deepwiki.com · repo unitreerobotics/unitree_rl_gym · page 5 Pre-trained Models · fetched 2026-11-13 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/pre_train/g1/motion.pt](deploy/pre_train/g1/motion.pt)
- [deploy/pre_train/h1/motion.pt](deploy/pre_train/h1/motion.pt)
- [deploy/pre_train/h1_2/motion.pt](deploy/pre_train/h1_2/motion.pt)

</details>



This page documents the pre-trained reinforcement learning policy models included in the Unitree RL Gym repository. These models enable immediate deployment of learned locomotion behaviors to both MuJoCo simulation and physical Unitree robots without requiring further training.

For detailed information about configuring model deployment in MuJoCo, see [MuJoCo Deployment Configuration](#5.1). For information about the software architecture used in physical robot deployment, see [Real Robot Deployment Helpers](#5.2).

## Available Pre-trained Models

The repository provides verified pre-trained policies for the Go2, G1, H1, and H1_2 robot platforms. These are located in the `deploy/pre_train/` directory [README.md:112-112]().

| Robot Model | Pre-trained Policy Path | Architecture Type |
|-------------|-------------------------|-------------------|
| **Go2** | `deploy/pre_train/go2/motion.pt` | LSTM |
| **G1** | `deploy/pre_train/g1/motion.pt` | LSTM |
| **H1** | `deploy/pre_train/h1/motion.pt` | LSTM |
| **H1_2** | `deploy/pre_train/h1_2/motion.pt` | LSTM |

Sources: [README.md:87-89](), [README.md:112-112](), [deploy/pre_train/g1/motion.pt:1-2](), [deploy/pre_train/h1/motion.pt:1-2](), [deploy/pre_train/h1_2/motion.pt:1-2]()

## Model Formats and Exporting

Policies are typically trained in Isaac Gym and exported using the `play.py` script [README.md:79-84]().

1.  **Standard MLP Policies**: Exported as `policy_1.pt`. These are feed-forward Multi-Layer Perceptrons [README.md:82-82]().
2.  **RNN/LSTM Policies**: Exported as `policy_lstm_1.pt`. These recurrent networks are better suited for handling partially observable states by maintaining temporal information [README.md:83-83]().

### Policy Structure and Data Flow

The following diagram bridges the high-level policy concepts to the specific files and logic used during the `Play` and `Sim2Sim` stages.

```mermaid
flowchart TD
    subgraph "Training & Export (Code Entity Space)"
        A["legged_gym/scripts/train.py"] --> B["logs/<experiment_name>/model_<N>.pt"]
        B --> C["legged_gym/scripts/play.py"]
        C -- "Export Actor" --> D["logs/<experiment_name>/exported/policies/"]
        D -- "MLP" --> E["policy_1.pt"]
        D -- "LSTM" --> F["policy_lstm_1.pt"]
    end

    subgraph "Deployment (Natural Language Space)"
        F --> G["deploy/pre_train/{robot}/motion.pt"]
        G --> H["Sim2Sim (MuJoCo)"]
        G --> I["Sim2Real (Physical)"]
    end
```
Sources: [README.md:61-61](), [README.md:79-84](), [README.md:112-112]()

## Model Deployment Workflow

The workflow transitions from simulation-heavy training to lightweight deployment scripts that load the `.pt` files.

```mermaid
flowchart LR
    subgraph "Isaac Gym Environment"
        P["Policy Inference"]
    end

    subgraph "Deployment Environment"
        M["deploy/deploy_mujoco/deploy_mujoco.py"]
        R["deploy/deploy_real/deploy_real.py"]
    end

    P -- "Export" --> PT["motion.pt (TorchScript)"]
    PT -- "Load policy_path" --> M
    PT -- "Load via LibTorch" --> R
```
Sources: [README.md:98-99](), [README.md:112-112](), [README.md:128-129](), [README.md:144-149]()

### Using Pre-trained Models

#### 1. Sim2Sim (MuJoCo)
To use the pre-trained models in MuJoCo, run the deployment script with the corresponding configuration file [README.md:97-108]().
```bash
python deploy/deploy_mujoco/deploy_mujoco.py g1.yaml
```
To use a custom model instead of the pre-trained default, update the `policy_path` in the YAML configuration file located in `deploy/deploy_mujoco/configs/` [README.md:110-113]().

#### 2. Sim2Real (Physical Robot)
Physical deployment requires passing the network interface and the robot configuration [README.md:127-134]().
```bash
python deploy/deploy_real/deploy_real.py enp3s0 g1.yaml
```
For high-performance requirements, a C++ implementation is available for the G1 robot, utilizing **LibTorch** to load the pre-trained models [README.md:144-162]().

## Performance and Robustness
The pre-trained models are designed to be robust enough to bridge the "Sim-to-Real" gap. They incorporate:
*   **Domain Randomization**: Varied physical properties during training to ensure the policy is not overfit to specific simulator characteristics [README.md:34-34]().
*   **LSTM States**: Recurrent layers that help the robot adapt to external disturbances or varying terrain by remembering recent state history [README.md:83-83]().

For details on the MuJoCo configuration parameters, see [MuJoCo Deployment Configuration](#5.1).
For details on real robot helper modules, see [Real Robot Deployment Helpers](#5.2).

Sources: [README.md:28-35](), [README.md:83-83](), [README.md:112-113]()

---

