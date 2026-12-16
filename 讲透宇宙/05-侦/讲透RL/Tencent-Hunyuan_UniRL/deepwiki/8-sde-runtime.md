<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 8 SDE Runtime · fetched 2026-11-13 -->

# SDE Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [FlowDPPO/README.md](FlowDPPO/README.md)
- [README.md](README.md)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)

</details>



The **SDE Runtime** is the mathematical core of UniRL's diffusion reinforcement learning subsystem. It provides a unified layer for Stochastic Differential Equation (SDE) integration, noise scheduling, and bit-stable reproducibility. It bridges high-level RL algorithms (like FlowGRPO and FlowDPPO) with low-level model architectures (like SD3, Flux, and HunyuanVideo) by providing a shared interface for both **Sampling** (rollout) and **Replay** (training) modes.

## System Architecture

The SDE Runtime is organized around three primary abstractions:
1.  **Step Kernels (`SDEStrategy`)**: Implementation of specific numerical solvers (e.g., Flow, Dance, DPM-Solver++).
2.  **$\sigma$ Schedule Policy**: Logic for mapping discrete timesteps to noise levels.
3.  **Noise Recipe**: A CPU-side, fp32-seeded generator that ensures the exact same $x_T$ noise and SDE transitions can be reconstructed during training.

### Dual-Mode Design: Sampling vs. Replay

The runtime supports two execution modes to ensure mathematical consistency between the rollout worker and the training engine:

| Mode | Purpose | Key Behavior |
| :--- | :--- | :--- |
| **Sampling** | Rollout | Generates a full trajectory $x_T \to x_0$. Records `sde_logp` and `sde_means` for the policy anchor [FlowDPPO/README.md:91-94](). |
| **Replay** | Training | Re-evaluates a specific transition $(x_t, x_{t+1})$ at the current policy weights $\theta$ to compute `new_logp` and `new_means` [FlowDPPO/README.md:101-103](). |

### Data Flow: Natural Language to Code Entity Space

The following diagram maps SDE concepts to their specific code implementations:

"SDE Runtime Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SDE Step Solver"]
        B["Noise Schedule"]
        C["Transition Prob"]
        D["Initial Noise"]
    end

    subgraph "Code Entity Space"
        A1["unirl.sde.kernels.FlowSDEStrategy"]
        A2["unirl.sde.kernels.DanceSDEStrategy"]
        B1["unirl.models.sd3.pipeline.SD3Pipeline.shift"]
        C1["unirl.algorithms.flowdppo._gaussian_kl_div"]
        D1["unirl.types.sampling.DiffusionSamplingParams.seed"]
    end

    A -- "implements" --> A1
    A -- "implements" --> A2
    B -- "configures" --> B1
    C -- "calculates" --> C1
    D -- "reproducibility" --> D1
```
Sources: [unirl/sde/kernels.py](), [unirl/models/sd3/pipeline.py](), [unirl/algorithms/flowdppo.py](), [unirl/types.sampling.py]()

---

## Step Kernels (SDE Strategies)

The `SDEStrategy` interface defines how the model's velocity or noise prediction is converted into a stochastic step.

### FlowSDEStrategy
Used primarily for Flow-Matching models (SD3, Flux, HunyuanVideo). It implements a stochastic variant of the flow ODE.
*   **Transition Scale**: $\sigma_t = \sqrt{\frac{s_k}{1-s_k}} \cdot \eta \cdot \sqrt{-(s_{k+1}-s_k)}$ [FlowDPPO/README.md:116-119]().
*   **Use Case**: Standard for `FlowGRPO` and `FlowDPPO` recipes [examples/diffusion/sd3_trainside.yaml:51-52]().

### DanceSDEStrategy
A variant optimized for "Dance" style RL, which focuses on specific frequency bands or motion-consistent noise in video generation.

### CPS and DPM2
UniRL includes support for traditional diffusion samplers like Consistency Policy Sampling (CPS) and DPM-Solver++ (DPM2) for models following the $L_{simple}$ (predict noise) objective rather than flow-matching.

Sources: [unirl/sde/kernels.py](), [FlowDPPO/README.md:10-10](), [examples/diffusion/sd3_trainside.yaml:50-52]()

---

## The $x_T$ Noise Recipe

Reproducibility is critical for RL stability. If the training engine cannot reconstruct the exact noise used during rollout, the importance sampling ratio $\rho = \pi_\theta / \pi_{old}$ becomes invalid.

1.  **CPU Seeded Generator**: UniRL uses a CPU-side `torch.Generator` with `fp32` precision to generate the initial latent noise $x_T$ [unirl/types/sampling.py]().
2.  **Bit-Stable Reconstruction**: By using CPU-fp32, the framework avoids GPU-architecture-specific noise variations (e.g., A100 vs. H100), ensuring that the `TrainStack` can perfectly recreate the rollout trajectory for replay [examples/diffusion/sd3_trainside.yaml:166-167]().
3.  **SDE Indices**: The `AllSDEScheduler` or `WindowScheduler` determines which timesteps are treated as "SDE steps" (recording log-probs) vs. "ODE steps" (deterministic) [examples/diffusion/sd3_trainside.yaml:174-180]().

Sources: [unirl/types/sampling.py](), [examples/diffusion/sd3_trainside.yaml:166-180]()

---

## FlowMatch $\sigma$ Schedule Policy

The mapping of discrete steps $i \in [0, N]$ to continuous time $t \in [0, 1]$ is governed by the `Pipeline` configuration.

*   **Shift Parameter**: Flow models like SD3.5 use a `shift` parameter (e.g., `shift: 3.0`) to adjust the noise schedule density toward higher or lower noise levels [examples/diffusion/sd3_trainside.yaml:42-46]().
*   **Trajectory Precision**: The runtime allows decoupled precision for the trajectory ($x_t$) and the log-probability calculations. Typically, `trajectory_precision: bf16` is used for memory efficiency, while `logprob_precision: fp32` is used for numerical stability in the RL loss [examples/diffusion/sd3_trainside.yaml:48-49]().

### Code Mapping: Logic to Implementation

"SDE Execution Logic"
```mermaid
graph LR
    subgraph "unirl.sde"
        S1["kernels.py"]
        S2["scheduler_utils.py"]
    end

    subgraph "unirl.models"
        M1["sd3/pipeline.py"]
        M2["sd3/diffusion.py"]
    end

    M1 -- "defines sigma via" --> S2
    M2 -- "calls step via" --> S1
    S1 -- "returns" --> LogP["sde_logp"]
    S1 -- "returns" --> Means["sde_means"]
```
Sources: [unirl/sde/kernels.py](), [unirl/sde/scheduler_utils.py](), [unirl/models/sd3/pipeline.py](), [unirl/models/sd3/diffusion.py]()

---

## FlowDPPO Math Integration

`FlowDPPO` utilizes the SDE Runtime to calculate exact Gaussian KL divergence. Since the SDE transition policies are Gaussians with the same variance $\sigma_t^2$, the KL is a closed-form squared difference of means:

$$ D_{KL}(\pi_{old} \| \pi_\theta) = \frac{\|\mu_{old} - \mu_\theta\|_2^2}{2\sigma_t^2} $$

The implementation in `_flowdppo_kl_adv_loss` performs the following:
1.  **Mean Reduction**: The KL is reduced over latent dimensions (C, H, W) to produce a `kl_score` [FlowDPPO/README.md:45-48]().
2.  **Masking**: Updates are masked to zero if the `kl_score` exceeds `kl_mask_threshold` AND the update is "over-aggressive" (moving in the direction of the advantage) [FlowDPPO/README.md:53-56]().

```python
# Implementation snippet from FlowDPPO
kl = ((new_means - old_means) ** 2 / (2 * sigma_t ** 2)).mean(dim=latent_dims)
keep = kl < kl_mask_threshold
# ... apply mask to loss
```
Sources: [unirl/algorithms/flowdppo.py](), [FlowDPPO/README.md:34-67]()

---

