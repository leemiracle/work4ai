# Running Individual Fusion Algorithms

Single-seed runners for each fusion algorithm. These scripts load trained base models from a
seed folder, run one algorithm, and write fused model files back into the same folder.

For sweeping across seeds, datasets, and data settings, use the batch runners in
[`main_scripts/fusion/`](../fusion/).

## Directory Structure

```
main_scripts/run_individual_algorithms/
├── run_gr.py             # Git Rebasin (baseline)
├── run_otf.py            # OT Fusion (baseline)
├── run_hf_linear.py      # HF Linear  (ours, closed-form)
├── run_kf_linear.py      # KF Linear  (ours, closed-form)
├── run_hf_gradient.py    # HF Gradient (ours, learning-based)
├── run_kf_gradient.py    # KF Gradient (ours, learning-based)
└── common_utils.py       # Shared data-loading helpers
```

## Common Arguments

These arguments are accepted by all scripts.

| Argument | Default | Description |
|---|---|---|
| `--model-savedir` | *(required)* | Path to the seed folder containing `model_*.pt` files |
| `--fusion-class` | *(required)* | Specialized model class(es) — see [Fusion Class Reference](#fusion-class-reference) |
| `--data-setting` | *(required*)* | `iid`, `sharded`, or `non-iid` — controls how the fusion dataset is drawn |
| `--num-fusion-samples` | `400` | Number of samples used during fusion |
| `--num-models` | all found | Number of base models to load from `--model-savedir` |
| `--ni-methods` | `uniform,conductance,deeplift` | Comma-separated neuron importance methods |
| `--seed` | `3409` | Random seed |
| `--device` | auto | `cuda` or `cpu` |
| `--save-neuron-importance` | off | Cache computed importance scores to disk |
| `--load-neuron-importance` | off | Load importance scores from a previous run instead of recomputing |
| `--use-fusion-dataset-for-importance` | off | Use the fusion subset (instead of full train split) for importance computation |
| `--save-accuracies` | off | Write a timestamped `accuracies-{algo}-*.json` to `--model-savedir` |
| `--plot-path` | none | If set, save a bar-plot of all model accuracies to this path |

---

## Baselines

### Git Rebasin ([run_gr.py](run_gr.py))

Permutation-based alignment: finds the neuron permutation for model 1 that minimises the
L2 distance between weighted-average activations of the two models (Hungarian algorithm).

**Requires exactly 2 models.**

Outputs one file per `--ni-methods` entry: `gr-{method}.pt`.

Extra arguments:

| Argument | Default | Description |
|---|---|---|
| `--use-activations` | off | Use post-activation values instead of pre-activation |
| `--normalize-activations` | off | L2-normalise activations before computing the cost matrix |

```bash
uv run main_scripts/run_individual_algorithms/run_gr.py \
    --model-savedir base-models/sharded/VGGs/CIFAR-10/split-by-2/seed0 \
    --fusion-class LayerVGG \
    --data-setting sharded \
    --ni-methods uniform,conductance,deeplift
```

---

### OT Fusion ([run_otf.py](run_otf.py))

Optimal-transport alignment: uses the POT library to find a soft assignment between neurons
of the two models. Runs in both `acts` (activation) and `wts` (weight) modes.

Outputs one file per `(mode, ni-method)` pair: `ot-{method}-{mode}.pt`.

Extra arguments:

| Argument | Default | Description |
|---|---|---|
| `--use-activations` | off | Use post-activation values (acts mode only) |
| `--normalize-activations` | off | L2-normalise activations before transport |
| `--use-sinkhorn` | off | Use Sinkhorn regularisation instead of exact OT |

```bash
uv run main_scripts/run_individual_algorithms/run_otf.py \
    --model-savedir base-models/sharded/VGGs/CIFAR-10/split-by-2/seed0 \
    --fusion-class LayerVGG \
    --data-setting sharded \
    --ni-methods uniform,conductance,deeplift
```

---

## Our Algorithms

All four algorithms treat merging as a representation-matching problem: the fused model's
intermediate representations are fitted to a summary of the base models' activations.

- **Linear variants** (HF/KF Linear) solve a closed-form least-squares problem per level —
  fast and deterministic.
- **Gradient variants** (HF/KF Gradient) additionally fine-tune each level with gradient
  descent on the same objective, allowing the model to recover from approximation error.

**HF** uses a Hungarian matching to assign base-model neurons to fused-model neurons.
**KF** uses k-means clustering to form the target centroids.

---

### HF Linear ([run_hf_linear.py](run_hf_linear.py))

Closed-form Hungarian Fusion. Uses `Layer*` specialized model classes.
**Requires exactly 2 models.** Outputs `hf-linear-{method}.pt`.

Extra arguments:

| Argument | Default | Description |
|---|---|---|
| `--chunk-size` | `16` | Tile size when computing the pairwise cost matrix |
| `--lambda-ridge` | `0.0` | Ridge regularisation for the least-squares solve |
| `--align-residuals-by-subtracting-x` | off | For residual blocks, subtract the skip-connection input before aligning |
| `--num-augmentations-per-image` | `1` | Augmented copies per image in the fusion dataset (`1` = val split, no augmentation) |
| `--cutmix-prob` | `0.5` | Probability of applying CutMix when augmentations are enabled |

```bash
uv run main_scripts/run_individual_algorithms/run_hf_linear.py \
    --model-savedir base-models/sharded/VGGs/CIFAR-10/split-by-2/seed0 \
    --fusion-class LayerVGG \
    --data-setting sharded \
    --ni-methods uniform,conductance,deeplift
```

---

### KF Linear ([run_kf_linear.py](run_kf_linear.py))

Closed-form K-means Fusion. Uses `Layer*` specialized model classes.
**Requires exactly 2 models.** Outputs `kf-linear-{method}.pt`.

Extra arguments:

| Argument | Default | Description |
|---|---|---|
| `--chunk-size` | `16` | Tile size when computing the pairwise cost matrix |
| `--lambda-ridge` | `0.0` | Ridge regularisation (non-uniform importance) |
| `--lambda-ridge-uniform` | `1.0` | Ridge regularisation (uniform importance) |
| `--k-means-max-iters` | `1000` | Maximum k-means iterations |
| `--k-means-min-improvement` | `0.001` | Convergence threshold |
| `--k-means-early-stop` | `10` | Stop after this many rounds without improvement |
| `--k-means-probabilistic-init` | off | Probabilistic (k-means++) centroid initialisation |
| `--num-k-means-tries` | `1` | Number of k-means restarts (useful with probabilistic init) |
| `--normalize-activations` | off | L2-normalise activations before k-means |
| `--align-residuals-by-subtracting-x` | off | For residual blocks, subtract the skip-connection input before aligning |
| `--reset-bn-stats` | off | Reset batch-norm running statistics after fusion |

```bash
uv run main_scripts/run_individual_algorithms/run_kf_linear.py \
    --model-savedir base-models/sharded/VGGs/CIFAR-10/split-by-2/seed0 \
    --fusion-class LayerVGG \
    --data-setting sharded \
    --ni-methods uniform,conductance,deeplift
```

---

### HF Gradient ([run_hf_gradient.py](run_hf_gradient.py))

Training-based Hungarian Fusion. Uses `*Level*` specialized model classes.
**Requires exactly 2 models.** Outputs `hf-gradient-{method}.pt`.

In addition to the matching step (same as HF Linear), each level is fine-tuned with gradient
descent to minimise the representation-matching loss.

**Training arguments** (can be a single value applied to all levels, or a comma-separated
list with one entry per level):

| Argument | Default | Description |
|---|---|---|
| `--optimizer-per-level` | `adam` | Optimizer per level |
| `--lr-per-level` | `0.001` | Learning rate per level |
| `--weight-decay-per-level` | `0.0001` | Weight decay per level |
| `--epochs-per-level` | `100` | Training epochs per level |
| `--weight-perturbation-per-level` | `1` | Weight perturbation `ε` — initialises level as `(1-ε)·fused + ε·random` |
| `--train-batch-size` | `32` | Batch size during per-level training |
| `--max-patience-epochs` | `15` | Early-stopping patience |
| `--use-scheduler` | off | Cosine LR scheduler |
| `--use-weighted-loss` | off | Weighted MSE (by neuron importance) instead of plain MSE |
| `--skip-levels` | none | Comma-separated level indices to skip |
| `--reset-level-parameters` | none | Comma-separated level indices to reinitialise before training |

**HF-specific arguments:**

| Argument | Default | Description |
|---|---|---|
| `--chunk-size` | `16` | Tile size for the cost matrix |
| `--align-targets-with-residuals` | off | Align Hungarian targets accounting for residual connections |
| `--align-skip-connections` | off | Align skip connections in the fused model |
| `--num-augmentations-per-image` | `1` | Augmented copies per image (`1` = val split, no augmentation) |
| `--cutmix-prob` | `0.5` | CutMix probability |

```bash
uv run main_scripts/run_individual_algorithms/run_hf_gradient.py \
    --model-savedir base-models/sharded/VGGs/CIFAR-10/split-by-2/seed0 \
    --fusion-class ReLULevelVGG \
    --data-setting sharded \
    --ni-methods uniform,conductance,deeplift \
    --epochs-per-level 100 \
    --optimizer-per-level adamw \
    --lr-per-level 0.001
```

---

### KF Gradient ([run_kf_gradient.py](run_kf_gradient.py))

Training-based K-means Fusion. Uses `*Level*` specialized model classes.
Outputs `kf-gradient-{method}.pt`.

Accepts the same training arguments as HF Gradient, with these additional k-means controls:

| Argument | Default | Description |
|---|---|---|
| `--chunk-size` | `16` | Tile size for the cost matrix |
| `--align-targets-with-residuals` | off | Align k-means targets accounting for residual connections |
| `--normalize-acts-for-kmeans` | off | L2-normalise activations before k-means |
| `--use-pca-for-kmeans` | off | Project activations with PCA before k-means |
| `--num-kmeans-runs` | `1` | Number of k-means restarts |
| `--probabilistic-init` | off | Probabilistic (k-means++) initialisation |
| `--min-improvement` | `0.001` | Convergence threshold |
| `--early-stop` | `10` | Rounds without improvement before stopping |
| `--max-iters` | `1000` | Maximum k-means iterations |
| `--use-kd-loss-on-last-level` | off | Add a KD term to the loss on the final level |
| `--kd-temperature-for-fusion` | `2.0` | Temperature for the in-fusion KD term |
| `--kd-alpha-for-fusion` | `0.0` | Weight on the in-fusion KD term |

The `--run-lp-and-kd`, `--kd-num-epochs`, `--kd-temperature`, `--kd-alpha`,
`--kd-learning-rate`, and `--kd-weight-decay` flags are also available for standalone KD/LP
baselines (same as HF Gradient).

```bash
uv run main_scripts/run_individual_algorithms/run_kf_gradient.py \
    --model-savedir base-models/sharded/VGGs/CIFAR-10/split-by-2/seed0 \
    --fusion-class ReLULevelVGG \
    --data-setting sharded \
    --ni-methods uniform,conductance,deeplift \
    --epochs-per-level 100 \
    --optimizer-per-level adamw \
    --lr-per-level 0.001
```

---

## Fusion Class Reference

The `--fusion-class` argument controls how base models are wrapped for fusion. Linear/baseline
algorithms expect a **layer-wise** wrapper; gradient algorithms expect a **level-wise** wrapper.

| Architecture | Layer-wise (`Layer*`) | Level-wise (`*Level*`) |
|---|---|---|
| MLP | `LayerSimpleNet` | `ReLULevelSimpleNet`, `LinearLevelSimpleNet` |
| VGG | `LayerVGG` | `ReLULevelVGG`, `LinearLevelVGG` |
| ResNet | `LayerResNet` | `BlockLevelResNet`, `StageLevelResNet`, `ReLULevelResNet` |
| ViT | `LayerViT` | `EncoderLevelViT` |

> Use `Layer*` for: GR, OTF, HF Linear, KF Linear.

> Use `*Level*` for: HF Gradient, KF Gradient.

If models were trained with different architectures, pass a comma-separated list:
```
--fusion-class LayerVGG,LayerVGG
```

## Output Files

Each script writes fused models back into `--model-savedir` alongside the original
`model_*.pt` files:

| Algorithm | Output pattern |
|---|---|
| Git Rebasin | `gr-{method}.pt` |
| OT Fusion | `ot-{method}-{mode}.pt` |
| HF Linear | `hf-linear-{method}.pt` |
| KF Linear | `kf-linear-{method}.pt` |
| HF Gradient | `hf-gradient-{method}.pt` |
| KF Gradient | `kf-gradient-{method}.pt` |

Where `{method}` is one of `uniform`, `conductance`, or `deeplift`, and `{mode}` (OTF only)
is `acts` or `wts`.

If `--save-accuracies` is set, a timestamped JSON is also written:
`accuracies-{algo}-{datetime}.json`.
