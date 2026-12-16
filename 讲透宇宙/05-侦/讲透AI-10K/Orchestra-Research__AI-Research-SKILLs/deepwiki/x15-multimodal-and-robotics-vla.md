<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Multimodal and Robotics (VLA) · fetched 2026-11-19 -->

# Multimodal and Robotics (VLA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [15-rag/sentence-transformers/SKILL.md](15-rag/sentence-transformers/SKILL.md)
- [18-multimodal/cosmos-policy/SKILL.md](18-multimodal/cosmos-policy/SKILL.md)
- [18-multimodal/cosmos-policy/references/libero-commands.md](18-multimodal/cosmos-policy/references/libero-commands.md)
- [18-multimodal/cosmos-policy/references/robocasa-commands.md](18-multimodal/cosmos-policy/references/robocasa-commands.md)
- [18-multimodal/llava/SKILL.md](18-multimodal/llava/SKILL.md)
- [18-multimodal/openpi/SKILL.md](18-multimodal/openpi/SKILL.md)
- [18-multimodal/openpi/references/checkpoints-and-env-map.md](18-multimodal/openpi/references/checkpoints-and-env-map.md)
- [18-multimodal/openpi/references/config-recipes.md](18-multimodal/openpi/references/config-recipes.md)
- [18-multimodal/openpi/references/pytorch-gotchas.md](18-multimodal/openpi/references/pytorch-gotchas.md)
- [18-multimodal/openpi/references/remote-client-pattern.md](18-multimodal/openpi/references/remote-client-pattern.md)
- [18-multimodal/openpi/references/training-debugging.md](18-multimodal/openpi/references/training-debugging.md)
- [18-multimodal/openvla-oft/SKILL.md](18-multimodal/openvla-oft/SKILL.md)
- [18-multimodal/openvla-oft/references/config-troubleshooting.md](18-multimodal/openvla-oft/references/config-troubleshooting.md)
- [18-multimodal/openvla-oft/references/libero-workflow.md](18-multimodal/openvla-oft/references/libero-workflow.md)
- [18-multimodal/stable-diffusion/SKILL.md](18-multimodal/stable-diffusion/SKILL.md)
- [18-multimodal/whisper/SKILL.md](18-multimodal/whisper/SKILL.md)

</details>



This page details skills related to Multimodal and Robotics, specifically focusing on Vision-Language-Action (VLA) models. It covers the evaluation and fine-tuning of prominent VLA models like NVIDIA Cosmos Policy, OpenVLA-OFT, and Physical Intelligence's OpenPI. Additionally, it touches upon other multimodal capabilities such as CLIP, LLaVA, Whisper, Stable Diffusion, SAM, and AudioCraft. The goal is to provide comprehensive technical guidance for researchers and developers working with these advanced AI systems.

## Cosmos Policy Evaluation

The `evaluating-cosmos-policy` skill focuses on evaluating NVIDIA Cosmos Policy, a Vision-Language-Action (VLA) model, on simulation environments like LIBERO and RoboCasa [18-multimodal/cosmos-policy/SKILL.md:2-3](). This skill is crucial for setting up headless GPU evaluations with EGL rendering and profiling inference latency.

### Core Concepts of Cosmos Policy

NVIDIA Cosmos Policy utilizes a Cosmos Tokenizer to convert visual observations into discrete tokens, which are then used to predict robot actions based on language instructions and visual context [18-multimodal/cosmos-policy/SKILL.md:51-53]().

Key architectural choices include:
*   **Visual encoder**: Cosmos Tokenizer (discrete tokens) [18-multimodal/cosmos-policy/SKILL.md:59]()
*   **Language conditioning**: Cross-attention to language embeddings [18-multimodal/cosmos-policy/SKILL.md:60]()
*   **Action prediction**: Autoregressive action token generation [18-multimodal/cosmos-policy/SKILL.md:61]()

The primary evaluation entry points are `cosmos_policy.experiments.robot.libero.run_libero_eval` and `cosmos_policy.experiments.robot.robocasa.run_robocasa_eval` [18-multimodal/cosmos-policy/SKILL.md:63-64]().

### Compute Requirements

| Task | GPU | VRAM | Typical wall time |
| :---------------------- | :---------- | :------- | :---------------- |
| LIBERO smoke eval (1 trial) | 1x A40/A100 | ~16 GB | 5-10 min |
| LIBERO full eval (50 trials) | 1x A40/A100 | ~16 GB | 2-4 hours |
| RoboCasa single-task (2 trials) | 1x A40/A100 | ~18 GB | 10-15 min |
| RoboCasa all-tasks | 1x A40/A100 | ~18 GB | 4-8 hours |

Sources: [18-multimodal/cosmos-policy/SKILL.md:67-73]()

### Workflow: LIBERO Evaluation

This workflow guides through setting up and running LIBERO evaluations for Cosmos Policy.

**1. Install Environment**
Clone the `cosmos-policy` repository and follow the `SETUP.md` instructions to build and enter the Docker container. Inside the container, synchronize dependencies using `uv` [18-multimodal/cosmos-policy/SKILL.md:104-109]().

```bash
git clone https://github.com/NVlabs/cosmos-policy.git
cd cosmos-policy
# Follow SETUP.md to build and enter the supported Docker container.
# Then, inside the container:
uv sync --extra cu128 --group libero --python 3.10
```

**2. Configure Headless Rendering**
Set environment variables for headless EGL rendering [18-multimodal/cosmos-policy/SKILL.md:113-118]().

```bash
export CUDA_VISIBLE_DEVICES=0
export MUJOCO_EGL_DEVICE_ID=0
export MUJOCO_GL=egl
export PYOPENGL_PLATFORM=egl
```

**3. Run Smoke Evaluation**
Execute a minimal LIBERO evaluation using the `run_libero_eval` module [18-multimodal/cosmos-policy/SKILL.md:123-153]().

```bash
uv run --extra cu128 --group libero --python 3.10 \
  python -m cosmos_policy.experiments.robot.libero.run_libero_eval \
    --config cosmos_predict2_2b_480p_libero__inference_only \
    --ckpt_path nvidia/Cosmos-Policy-LIBERO-Predict2-2B \
    --config_file cosmos_policy/config/config.py \
    --use_wrist_image True \
    --use_proprio True \
    --normalize_proprio True \
    --unnormalize_actions True \
    --dataset_stats_path nvidia/Cosmos-Policy-LIBERO-Predict2-2B/libero_dataset_statistics.json \
    --t5_text_embeddings_path nvidia/Cosmos-Policy-LIBERO-Predict2-2B/libero_t5_embeddings.pkl \
    --trained_with_image_aug True \
    --chunk_size 16 \
    --num_open_loop_steps 16 \
    --task_suite_name libero_10 \
    --num_trials_per_task 1 \
    --local_log_dir cosmos_policy/experiments/robot/libero/logs/ \
    --seed 195 \
    --randomize_seed False \
    --deterministic True \
    --run_id_note smoke \
    --ar_future_prediction False \
    --ar_value_prediction False \
    --use_jpeg_compression True \
    --flip_images True \
    --num_denoising_steps_action 5 \
    --num_denoising_steps_future_state 1 \
    --num_denoising_steps_value 1 \
    --data_collection False
```

**4. Validate and Parse Results**
Load and print the evaluation results from the generated JSON log file [18-multimodal/cosmos-policy/SKILL.md:157-167]().

```python
import json
import glob

# Find latest evaluation result from the official log directory
log_files = sorted(glob.glob("cosmos_policy/experiments/robot/libero/logs/**/*.json", recursive=True))
with open(log_files[-1]) as f:
    results = json.load(f)

print(results)
```

**5. Scale Up**
Run evaluations across all four LIBERO task suites with 50 trials each [18-multimodal/cosmos-policy/SKILL.md:171-177]().

```bash
for suite in libero_spatial libero_object libero_goal libero_10; do
  uv run --extra cu128 --group libero --python 3.10 \
    python -m cosmos_policy.experiments.robot.libero.run_libero_eval \
      --config cosmos_predict2_2b_480p_libero__inference_only \
```

### RoboCasa Evaluation

Similar to LIBERO, RoboCasa evaluations use `cosmos_policy.experiments.robot.robocasa.run_robocasa_eval` [18-multimodal/cosmos-policy/references/robocasa-commands.md:3](). The setup involves cloning `cosmos-policy`, following `SETUP.md`, and installing `robocasa-cosmos-policy` [18-multimodal/cosmos-policy/references/robocasa-commands.md:94-98]().

```bash
# Blank-machine setup reminder
# clone https://github.com/NVlabs/cosmos-policy.git
# follow SETUP.md and enter the supported Docker container
# run uv sync --extra cu128 --group robocasa --python 3.10
# clone https://github.com/moojink/robocasa-cosmos-policy.git and install it with uv pip install -e robocasa-cosmos-policy
# run python -m robocasa.scripts.setup_macros and python -m robocasa.scripts.download_kitchen_assets before the first eval
```

**Diagram: Cosmos Policy Evaluation Flow**
```mermaid
graph TD
    A[Start Evaluation] --> B{Environment Setup};
    B --> C[Clone cosmos-policy repo];
    C --> D[Enter Docker Container];
    D --> E[Install Dependencies (uv sync)];
    E --> F[Configure Headless Rendering (EGL)];
    F --> G{Choose Benchmark: LIBERO or RoboCasa};
    G -- LIBERO --> H[Run LIBERO Eval (run_libero_eval.py)];
    G -- RoboCasa --> I[Run RoboCasa Eval (run_robocasa_eval.py)];
    H --> J[Parse LIBERO Results];
    I --> K[Parse RoboCasa Results];
    J --> L[Validate & Scale Up];
    K --> L;
    L --> M[End Evaluation];

    subgraph LIBERO_Details
        H_sub1[--config cosmos_predict2_2b_480p_libero__inference_only]
        H_sub2[--ckpt_path nvidia/Cosmos-Policy-LIBERO-Predict2-2B]
        H_sub3[--task_suite_name libero_10]
        H_sub4[--num_trials_per_task 1]
    end

    subgraph RoboCasa_Details
        I_sub1[--config cosmos_predict2_2b_480p_robocasa_50_demos_per_task__inference]
        I_sub2[--ckpt_path nvidia/Cosmos-Policy-RoboCasa-Predict2-2B]
        I_sub3[--task_name TurnOffMicrowave]
        I_sub4[--num_trials_per_task 2]
    end

    H --- H_sub1;
    H --- H_sub2;
    H --- H_sub3;
    H --- H_sub4;

    I --- I_sub1;
    I --- I_sub2;
    I --- I_sub3;
    I --- I_sub4;
```
Sources: [18-multimodal/cosmos-policy/SKILL.md:104-177](), [18-multimodal/cosmos-policy/references/libero-commands.md:23-51](), [18-multimodal/cosmos-policy/references/robocasa-commands.md:17-52]()

## OpenVLA-OFT Fine-Tuning and Evaluation

The `fine-tuning-openvla-oft` skill covers fine-tuning and evaluating OpenVLA-OFT and OpenVLA-OFT+ policies for robot action generation [18-multimodal/openvla-oft/SKILL.md:2-4](). This involves continuous action heads, LoRA adaptation, and FiLM conditioning on LIBERO simulation and ALOHA real-world setups.

### Core Concepts of OpenVLA-OFT

OpenVLA-OFT addresses the limitation of standard OpenVLA tokenizing continuous actions by replacing it with dedicated continuous action heads (L1 regression or diffusion) while keeping the VLA backbone frozen and adapting via LoRA [18-multimodal/openvla-oft/SKILL.md:31-33]().

**OFT vs OFT+ variants**:
| Variant | FiLM | Images | Typical use |
| :------ | :--- | :----- | :---------- |
| OFT | Off | 2 (front + wrist) | LIBERO simulation |
| OFT+ | On | 3 (high + left + right wrist) | ALOHA real-world |

Sources: [18-multimodal/openvla-oft/SKILL.md:35-39]()

**Key architectural choices**:
*   **LoRA adaptation**: Rank-32 LoRA on VLA backbone [18-multimodal/openvla-oft/SKILL.md:42]()
*   **Continuous actions**: L1 regression head (default) or diffusion head [18-multimodal/openvla-oft/SKILL.md:43]()
*   **FiLM conditioning**: Feature-wise Linear Modulation for stronger language grounding in OFT+ [18-multimodal/openvla-oft/SKILL.md:44]()
*   **Multi-image input**: Configurable 2 or 3 camera streams via `num_images_in_input` [18-multimodal/openvla-oft/SKILL.md:45]()

### Compute Requirements

| Task | GPU | VRAM | Notes |
| :---------------------- | :---------- | :------- | :-------------------------------- |
| LIBERO evaluation | 1x A100/A40 | ~16 GB | Single GPU |
| ALOHA evaluation | 1x A100/A40 | ~18 GB | Single GPU |
| LIBERO fine-tuning | 8x A100 | ~27 GB/GPU | Paper default |
| ALOHA fine-tuning (OFT+) | 8x A100 | ~35 GB/GPU | FiLM + 3 images |
| LoRA merge | 1x any GPU | ~16 GB | One-time step |

Sources: [18-multimodal/openvla-oft/SKILL.md:48-56]()

### Workflow: Setup Environment

**1. Create Conda Environment and Clone Repo**
Create a conda environment, activate it, clone the `openvla-oft` repository, and install PyTorch and `robosuite` [18-multimodal/openvla-oft/SKILL.md:101-107]().

```bash
conda create -n openvla-oft python=3.10 -y
conda activate openvla-oft
git clone https://github.com/moojink/openvla-oft.git
cd openvla-oft
pip3 install torch==2.2.0 torchvision==0.17.0 torchaudio==2.2.0
pip3 install robosuite==1.4.0
```

**2. Install Package**
Install the `openvla-oft` package in editable mode [18-multimodal/openvla-oft/SKILL.md:112]().

```bash
pip install -e .
```

**3. Install FlashAttention2**
Install `packaging`, `ninja`, and `flash-attn` [18-multimodal/openvla-oft/SKILL.md:117-119]().

```bash
pip install packaging ninja
pip install "flash-attn==2.5.5" --no-build-isolation
```

**4. Verify Versions**
Check the versions of `torch`, `transformers`, and `peft` [18-multimodal/openvla-oft/SKILL.md:124-129]().

```python
import torch, transformers, peft
print(f"PyTorch: {torch.__version__}")         # Expected: 2.2.0
print(f"Transformers: {transformers.__version__}")
print(f"PEFT: {peft.__version__}")             # Expected: 0.11.1
```

### Workflow: Evaluate Pretrained Checkpoints on LIBERO

**1. Install LIBERO**
Clone the LIBERO repository and install its dependencies [18-multimodal/openvla-oft/SKILL.md:146-149]().

```bash
git clone https://github.com/Lifelong-Robot-Learning/LIBERO.git
pip install -e LIBERO
pip install -r experiments/robot/libero/libero_requirements.txt
```

**2. Choose Checkpoint**
Select a checkpoint based on the task suite [18-multimodal/openvla-oft/SKILL.md:153-160]().

| Checkpoint | Task suite |
| :---------------------------------------------------- | :----------- |
| `moojink/openvla-7b-oft-finetuned-libero-spatial` | `libero_spatial` |
| `moojink/openvla-7b-oft-finetuned-libero-object` | `libero_object` |
| `moojink/openvla-7b-oft-finetuned-libero-goal` | `libero_goal` |
| `moojink/openvla-7b-oft-finetuned-libero-10` | `libero_10` |
| `moojink/openvla-7b-oft-finetuned-libero-spatial-object-goal-10` | Combined |

**3. Run Evaluation**
Execute the evaluation script with the chosen checkpoint and task suite [18-multimodal/openvla-oft/SKILL.md:164-169]().

```bash
python experiments/robot/libero/run_libero_eval.py \
  --pretrained_checkpoint moojink/openvla-7b-oft-finetuned-libero-spatial \
  --task_suite_name libero_spatial \
  --center_crop True \
  --num_trials_per_task 50 \
  --seed 7
```

**4. Parse Results**
Use a Python script to extract per-task success rates from the evaluation log [18-multimodal/openvla-oft/SKILL.md:175-181]().

```python
import re

def parse_libero_log(log_path):
    """Extract per-task success rates from LIBERO eval log."""
    with open(log_path) as f:
        content = f.read()
    matches = re.findall(r"Task (.+?): (\d+)/(\d+) successes", content)
```

### Configuration and Troubleshooting

Key configuration areas that require consistency across training, evaluation, and deployment include action head mode, FiLM usage, image streams, proprio input, LoRA rank, crop behavior, action chunk size, and un-normalization key [18-multimodal/openvla-oft/references/config-troubleshooting.md:25-34](). Mismatches can lead to unstable action generation or performance degradation.

Constants are auto-selected based on command-line text (e.g., `libero`, `aloha`, `bridge`) from `prismatic/vla/constants.py` [18-multimodal/openvla-oft/references/config-troubleshooting.md:37-38](). It's important to verify the selected platform constants in logs, especially for custom entrypoints.

**Diagram: OpenVLA-OFT Workflow**
```mermaid
graph TD
    A[Start OpenVLA-OFT Workflow] --> B{Setup Environment};
    B --> C[Create Conda Env & Clone Repo];
    C --> D[Install openvla-oft Package];
    D --> E[Install FlashAttention2];
    E --> F[Verify Versions];
    F --> G{Evaluate Pretrained Checkpoints};
    G --> H[Install LIBERO Dependencies];
    H --> I[Choose Checkpoint & Task Suite];
    I --> J[Run LIBERO Evaluation (run_libero_eval.py)];
    J --> K[Parse & Validate Results];
    K --> L[Fine-tune on LIBERO RLDS];
    L --> M[Prepare Fine-tuning Command (finetune.py)];
    M --> N[Launch Distributed Training (torchrun)];
    N --> O[Select & Validate Checkpoints];
    O --> P[LoRA Merge for Deployment];
    P --> Q[End Workflow];

    subgraph Setup_Details
        C_sub[conda create -n openvla-oft python=3.10]
        D_sub[pip install -e .]
        E_sub[pip install "flash-attn==2.5.5"]
        F_sub[python -c "import torch, transformers, peft; ..."]
    end

    subgraph Eval_Details
        H_sub[git clone LIBERO.git]
        J_sub[python experiments/robot/libero/run_libero_eval.py]
        K_sub[python script to parse logs]
    end

    subgraph FineTune_Details
        M_sub[vla-scripts/finetune.py]
        N_sub[torchrun --standalone --nnodes 1 --nproc-per-node 8]
        P_sub[python vla-scripts/merge_lora_weights_and_save.py]
    end

    B --- C_sub;
    C --- D_sub;
    D --- E_sub;
    E --- F_sub;

    G --- H_sub;
    J --- J_sub;
    K --- K_sub;

    L --- M_sub;
    M --- N_sub;
    P --- P_sub;
```
Sources: [18-multimodal/openvla-oft/SKILL.md:97-181](), [18-multimodal/openvla-oft/references/libero-workflow.md:15-75]()

## OpenPI Fine-Tuning and Serving

The `fine-tuning-serving-openpi` skill provides end-to-end workflows for fine-tuning and serving Physical Intelligence's OpenPI models (pi0, pi0-fast, pi0.5) on robot manipulation tasks [18-multimodal/openpi/SKILL.md:2-4](). It supports both JAX and PyTorch backends and covers checkpoint conversion and policy inference serving.

### Core Concepts of OpenPI

OpenPI implements three model variants: pi0 (Flow-matching VLA), pi0-fast (Autoregressive action tokens), and pi0.5 (pi0 + improved vision encoder) [18-multimodal/openpi/SKILL.md:38-43]().

**Key design choices**:
*   **Dual backend**: JAX (primary, official training) and PyTorch (community, deployment-friendly) [18-multimodal/openpi/SKILL.md:46]()
*   **Config-driven**: All training/serving parameters defined in `src/openpi/training/config.py` [18-multimodal/openpi/SKILL.md:47]()
*   **Norm stats**: Every config requires precomputed normalization statistics before training [18-multimodal/openpi/SKILL.md:48]()
*   **WebSocket serving**: Policy servers expose a WebSocket API for low-latency inference [18-multimodal/openpi/SKILL.md:49]()

A critical training loop invariant is to always re-run the cycle: Compute norm stats → Train → Serve checkpoint → Validate inference, after any config or dataset change [18-multimodal/openpi/SKILL.md:51-53]().

### Compute Requirements

| Task | GPU | VRAM | Notes |
| :---------------------- | :---------- | :------- | :-------------------------------- |
| Serve pi0.5 (inference) | 1x A100/H100 | ~24 GB | Single GPU sufficient |
| Fine-tune pi0.5 (JAX) | 1x A100 80GB | ~60 GB | Use `fsdp_devices` for multi-GPU |
| Fine-tune pi0 (JAX) | 1x A100 80GB | ~40 GB | Smaller model footprint |
| Fine-tune (PyTorch DDP) | 1-8x A100 | ~40 GB/GPU | torchrun launcher |
| Compute norm stats | CPU or 1x GPU | ~8 GB | Fast, can run on login node |

Sources: [18-multimodal/openpi/SKILL.md:56-63]()

### Workflow: Blank-Machine Setup

**1. Clone Repo**
Clone the `openpi` repository with submodules [18-multimodal/openpi/SKILL.md:79-80]().

```bash
git clone --recurse-submodules https://github.com/Physical-Intelligence/openpi.git
cd openpi
```

**2. Sync Dependencies**
Synchronize dependencies using `uv` [18-multimodal/openpi/SKILL.md:92]().

```bash
GIT_LFS_SKIP_SMUDGE=1 uv sync
```

**3. Install Editable Package**
Install the `openpi` package in editable mode [18-multimodal/openpi/SKILL.md:97-98]().

```bash
GIT_LFS_SKIP_SMUDGE=1 uv pip install -e .
```

**4. Verify Installation**
Verify core imports and the serving entrypoint [18-multimodal/openpi/SKILL.md:102-104]().

```bash
uv run python -c "from openpi.training import config as _config; print(_config.get_config('pi05_droid').name)"
uv run scripts/serve_policy.py --help
```

### Workflow: JAX Fine-Tuning on LeRobot Data

**1. Select Config**
Copy the closest training config from `src/openpi/training/config.py` [18-multimodal/openpi/SKILL.md:138-149]().

| Config | Use case |
| :---------------------- | :------------------------------------ |
| `pi05_libero` | pi0.5 LIBERO fine-tuning |
| `pi0_libero` | pi0 full fine-tuning on LIBERO |
| `pi0_fast_libero` | pi0-fast on LIBERO |
| `pi0_aloha_pen_uncap` | ALOHA custom data |
| `pi05_droid_finetune` | Small custom DROID dataset (LeRobot format) |
| `pi05_full_droid_finetune` | Full DROID RLDS large-scale training |

**2. Update Dataset and Transforms**
Modify the selected config in `src/openpi/training/config.py` to specify your dataset and adjust transforms [18-multimodal/openpi/SKILL.md:153-163]().

```python
# In src/openpi/training/config.py, modify your config:
TrainConfig(
    name="my_custom_config",
    model_type="pi05",
    data=LeRobotDataConfig(
        repo_id="your-org/your-dataset",
        # Adjust transforms to match your data format
    ),
    weight_loader=Pi05WeightLoader(),  # Match model type
)
```

**3. Compute Normalization Statistics**
Run `scripts/compute_norm_stats.py` before every training launch when config, dataset, or transforms change [18-multimodal/openpi/SKILL.md:169-172]().

```bash
uv run scripts/compute_norm_stats.py --config-name <config_name>
```

**4. Launch JAX Training**
Launch JAX training using `scripts/train.py` [18-multimodal/openpi/SKILL.md:176-181]().

```bash
XLA_PYTHON_CLIENT_MEM_FRACTION=0.9 uv run scripts/train.py <config_name> \
  --exp-name=<run_name> \
  --overwrite
```

For full DROID RLDS training, include the `rlds` dependency group [18-multimodal/openpi/SKILL.md:185-194]().

```bash
uv run --group rlds scripts/compute_norm_stats.py \
  --config-name pi05_full_droid_finetune \
  --max-frames 10000000

XLA_PYTHON_CLIENT_MEM_FRACTION=0.9 uv run --group rlds scripts/train.py \
  pi05_full_droid_finetune \
  --exp-name=<run_name> --overwrite
```

### Policy Serving

OpenPI policy servers expose a WebSocket API for low-latency inference. The `scripts/serve_policy.py` script is used to launch the server [18-multimodal/openpi/SKILL.md:24-25]().

```bash
uv run scripts/serve_policy.py --env DROID
```

Clients can then connect and infer actions [18-multimodal/openpi/SKILL.md:28-32]().

```python
from openpi_client import websocket_client_policy

client = websocket_client_policy.WebsocketClientPolicy(host="localhost", port=8000)
result = client.infer(observation)
actions = result["actions"]  # numpy array of shape (chunk_size, action_dim)
```

### PyTorch Precision and Patching Gotchas

OpenPI PyTorch requires custom patches to be applied to the installed `transformers` package [18-multimodal/openpi/references/pytorch-gotchas.md:5-6](). These patches ensure compatibility and prevent subtle issues.

```bash
cp -r ./src/openpi/models_pytorch/transformers_replace/* \
  .venv/lib/python3.11/site-packages/transformers/
```

If `uv sync` or `pip install` reinstalls `transformers`, the patch will be overwritten and needs to be reapplied [18-multimodal/openpi/references/pytorch-gotchas.md:20-23]().

### Training Debugging

A quick debugging loop involves confirming the config, recomputing norm stats, running a short training smoke test, and serving a recent checkpoint for inference sanity checks [18-multimodal/openpi/references/training-debugging.md:3-8]().

Common issues include `Config '<name>' not found`, missing normalization stats, and Out-Of-Memory (OOM) errors during JAX startup or training [18-multimodal/openpi/references/training-debugging.md:12-26]().

**Diagram: OpenPI Fine-Tuning and Serving Flow**
```mermaid
graph TD
    A[Start OpenPI Workflow] --> B{Blank-Machine Setup};
    B --> C[Clone openpi Repo (with submodules)];
    C --> D[Sync Dependencies (uv sync)];
    D --> E[Install Editable Package (uv pip install -e .)];
    E --> F[Verify Installation];
    F --> G{JAX Fine-Tuning on LeRobot Data};
    G --> H[Select & Copy Training Config];
    H --> I[Update Dataset & Transforms (src/openpi/training/config.py)];
    I --> J[Compute Normalization Statistics (compute_norm_stats.py)];
    J --> K[Launch JAX Training (train.py)];
    K --> L{Policy Serving};
    L --> M[Serve Checkpoint (serve_policy.py)];
    M --> N[Client Inference (websocket_client_policy)];
    N --> O[End Workflow];

    subgraph Setup_Details
        C_sub[git clone --recurse-submodules https://github.com/Physical-Intelligence/openpi.git]
        D_sub[GIT_LFS_SKIP_SMUDGE=1 uv sync]
        E_sub[GIT_LFS_SKIP_SMUDGE=1 uv pip install -e .]
        F_sub[uv run python -c "from openpi.training import config as _config; ..."]
    end

    subgraph FineTune_Details
        I_sub[TrainConfig(name="my_custom_config", ...)]
        J_sub[uv run scripts/compute_norm_stats.py --config-name <config_name>]
        K_sub[XLA_PYTHON_CLIENT_MEM_FRACTION=0.9 uv run scripts/train.py <config_name>]
    end

    subgraph Serving_Details
        M_sub[uv run scripts/serve_policy.py --env DROID]
        N_sub[from openpi_client import websocket_client_policy]
    end

    B --- C_sub;
    C --- D_sub;
    D --- E_sub;
    E --- F_sub;

    G --- H;
    H --- I_sub;
    I --- J_sub;
    J --- K_sub;

    L --- M_sub;
    M --- N_sub;
```
Sources: [18-multimodal/openpi/SKILL.md:64-194](), [18-multimodal/openpi/references/config-recipes.md:20-32](), [18-multimodal/openpi/references/remote-client-pattern.md:7-11](), [18-multimodal/openpi/references/pytorch-gotchas.md:9-12]()

## Other Multimodal Skills

Beyond VLA models, the repository includes skills for various other multimodal tasks:

*   **CLIP**: A neural network trained on a variety of (image, text) pairs. It can be instructed in natural language to predict the most relevant caption for a given image, without directly optimizing for the task.
*   **LLaVA**: Large Language and Vision Assistant, a multimodal chatbot that connects a vision encoder and an LLM for general-purpose visual and language understanding.
*   **Whisper**: OpenAI's robust speech recognition model, trained on a large dataset of diverse audio and able to perform multilingual speech recognition and speech translation.
*   **Stable Diffusion**: A latent text-to-image diffusion model capable of generating photorealistic images given any text input.
*   **SAM (Segment Anything Model)**: A promptable object segmentation model that can generate high-quality object masks from input prompts like points or bounding boxes.
*   **AudioCraft**: A framework for generating high-quality audio and music from text.

Sources: [18-multimodal/stable-diffusion/SKILL.md](), [18-multimodal/llava/SKILL.md](), [18-multimodal/whisper/SKILL.md]()

---

