# Model Fusion via Retrofitting

[![arXiv](https://img.shields.io/badge/arXiv-2507.00037-b31b1b.svg)](https://arxiv.org/abs/2507.00037)
[![ICML 2026](https://img.shields.io/badge/ICML-2026-blue.svg)](https://openreview.net/forum?id=SXOqLX0T6X)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Official PyTorch implementation of *Model Fusion via Retrofitting*, by Phoomraphee Luenam\*, Andreas Spanopoulos\*, Amit Sant, Thomas Hofmann, Sotiris Anagnostidis, and Sidak Pal Singh (ETH Zürich; \*equal contribution). Accepted at **ICML 2026** (Seoul).

![Method overview](examples/algorithm-figure.png)

> **Overview.** Given a set of independently trained networks, we compute the activations at each level, group neurons into importance-weighted centroids (via Hungarian matching or k-means), and *retrofit* the fused network's weights so its activations match those centroids. The procedure is applied level by level, building up the fused model end-to-end.

## TL;DR

Existing fusion algorithms (OTFusion, Git Re-Basin) align neurons via permutations or optimal transport and then average weights — but they collapse in the **zero-shot**, **non-IID**, and **class-sharded** regimes that matter most in practice (e.g. federated learning). We recast fusion as a two-stage **representation-matching** problem: (i) group base-model neurons into centroids via Hungarian matching (**HF**) or k-means (**KF**), weighted by neuron-importance scores (uniform, Conductance, or DeepLIFT); (ii) fit the fused model's weights so its activations approximate those centroids — either in closed form (**Linear** variant) or via gradient descent (**Gradient** variant). The resulting family of four algorithms works across MLPs, VGGs, ResNets, and ViTs, supports arbitrary numbers of models with different widths and depths, and substantially outperforms prior baselines in zero-shot non-IID and sharded settings.

|                                          | OTFusion | Git Re-Basin | **HF (Ours)** | **KF (Ours)** |
|:---------------------------------        |:--------:|:------------:|:-------------:|:-------------:|
| Transformers                             |    ✓     |      ✗       |       ✓       |       ✓       |
| Any modularizable architecture           |    ✗     |      ✗       |       ✓       |       ✓       |
| More than 2 models                       |    ✓     |      ✗       |       ✗       |       ✓       |
| Different widths                         |    ✓     |      ✗       |       ✗       |       ✓       |
| Different depths                         |    ✗     |      ✗       |       ✓       |       ✓       |
| Benefits from neuron-importance scores   |    ✗     |      ✓       |       ✓       |       ✓       |
| Strong zero-shot accuracy                |    ✗     |      ✗       |       ✓       |       ✓       |

## Installation

Requires Python ≥ 3.12. We use [uv](https://github.com/astral-sh/uv) for dependency management; pinned versions are in `pyproject.toml`.

```bash
git clone https://github.com/AndrewSpano/model-fusion-via-retrofitting
cd model-fusion-via-retrofitting
uv venv
echo "export PYTHONPATH=\"$(pwd):\$PYTHONPATH\"" >> .venv/bin/activate
source .venv/bin/activate
uv sync
```

## Quick start

At its simplest, fusion is three steps: load the base models, wrap them in a fusion-ready representation, and run an algorithm.

```python
from utils.run_utils import load_model, convert_base_model_to_specialized_model
from fusion_algorithms.kf_gradient import KFGradient

# 1) Load pretrained base models
base_models = [load_model(p, device="cuda") for p in model_paths]

# 2) Wrap each in a level-wise specialized representation
specialized = [convert_base_model_to_specialized_model(m, "LinearLevelVGG") for m in base_models]

# 3) Fuse — KFGradient supports any number of models, even with different widths
fused_model = KFGradient(specialized).fuse(
    X=X, y=y, ni_scores=ni_scores,
    algo_config=algo_cfg, train_config=train_cfg,
).base_model
```

See [`examples/`](examples/) for fully runnable scripts that show this end-to-end on MLPs, VGGs, ResNets, and ViTs across MNIST, CIFAR-10/100, BloodMNIST, and Tiny-ImageNet, in IID / sharded / non-IID settings. The example scripts use a small set of pre-trained base models hosted separately so they run in a few minutes without retraining anything — see the [examples README](examples/README.md) for the download instructions.

## Repository overview

| Path | What's there | Docs |
|------|--------------|------|
| [`models/`](models/) | Base architectures (MLP, VGG, ResNet, ViT) and their layer/level specialized fusion wrappers | — |
| [`fusion_algorithms/`](fusion_algorithms/) | Git Re-Basin, OTFusion, HF/KF Linear, HF/KF Gradient, plus KD/LP | — |
| [`utils/`](utils/) | Datasets, neuron-importance scoring, training helpers | — |
| [`main_scripts/training/`](main_scripts/training/) | Train base models for every supported architecture, dataset, and data setting | [README](main_scripts/training/README.md) |
| [`main_scripts/run_individual_algorithms/`](main_scripts/run_individual_algorithms/) | Run a single fusion algorithm on a single seed folder, with full CLI | [README](main_scripts/run_individual_algorithms/README.md) |
| [`main_scripts/fusion/`](main_scripts/fusion/) | Batch sweeps over algorithms, seeds, datasets, and data settings (the paper's main tables) | [README](main_scripts/fusion/README.md) |
| [`main_scripts/robustness_studies/`](main_scripts/robustness_studies/) | Ablations: heterogeneous widths, ResNet depth compression, BloodMNIST | [README](main_scripts/robustness_studies/README.md) |
| [`scalable_redesign/`](scalable_redesign/) | Disk-backed reimplementation of KF Gradient for ImageNet-scale models | [README](scalable_redesign/README.md) |
| [`examples/`](examples/) | Self-contained runnable demos for every architecture × data setting | [README](examples/README.md) |

## Reproducing the paper

Each step links to the README of the relevant subdirectory, which contains the precise commands.

1. **Train the base models** for the architecture, dataset, and data setting you want. See [main_scripts/training/README](main_scripts/training/README.md).
2. **Run fusion.** For a single algorithm on a single seed folder, use the CLIs in [main_scripts/run_individual_algorithms/](main_scripts/run_individual_algorithms/README.md). For batch sweeps over all six algorithms across many seeds (used to produce the paper's main tables), use [main_scripts/fusion/](main_scripts/fusion/README.md).
3. **Evaluate** the resulting fused models with [`main_scripts/evaluate_all_models.py`](main_scripts/evaluate_all_models.py).
4. **Run the robustness / ablation experiments** (heterogeneous widths, ResNet depth compression, BloodMNIST): [main_scripts/robustness_studies/](main_scripts/robustness_studies/README.md).
5. **Reproduce the ImageNet-1k experiment** (class-sharded ResNet50, requires FFCV and the disk-backed pipeline): [scalable_redesign/](scalable_redesign/README.md).

## Fusing your own models

The framework is designed around a two-class abstraction defined in [`models/base_model.py`](models/base_model.py): **`WeightRepresentation`** (a single fusible layer with its weights, biases, activation, and connection metadata) and **`LevelRepresentation`** (a sub-network treated as one trainable block). To fuse a new architecture, you implement one of two abstract classes.

### Step 1. Partition your model into layers or levels

Subclass `LayerSpecializedModel` (for layer-wise algorithms: Git Re-Basin, OTFusion, HF/KF Linear) or `LevelSpecializedModel` (for level-wise algorithms: HF/KF Gradient) and implement `_build_layers()` or `_build_levels()`. Each entry describes the module, its output width, and any connection semantics (residual, attention, layer norm, etc.).

See [`models/vgg.py`](models/vgg.py) for a minimal conv-net example (`LayerVGG`, `LinearLevelVGG`, `ReLULevelVGG`) and [`models/vit.py`](models/vit.py) for a transformer example with attention-specific connection types (`LayerViT`, `EncoderLevelViT`).

A simplified VGG layer representation looks like:

```python
class LayerMyModel(LayerSpecializedModel):
    def _build_layers(self) -> list[WeightRepresentation]:
        layers = []
        for conv in self.base_model.conv_layers:
            layers.append(WeightRepresentation(
                name=f'conv_{len(layers)}',
                layers=[conv],
                weights=[conv.weight],
                biases=[conv.bias],
                activation=nn.ReLU(),
            ))
        layers.append(WeightRepresentation(
            name='classifier',
            layers=[self.base_model.fc],
            weights=[self.base_model.fc.weight],
            biases=[self.base_model.fc.bias],
            activation=None,
        ))
        return layers
```

For residual connections, downsample branches, or attention layers, set the `connection_type` field — see [`ConnectionType`](models/base_model.py) for the full list.

### Step 2. Fuse

Once you have a specialized wrapper, instantiate it on your models and pass them to a fusion algorithm:

```python
import torch
from copy import deepcopy
from fusion_algorithms.kf_linear import KFLinear, KFLinearConfig
from utils.fusion_utils import compute_neuron_importances

device = torch.device("cuda")

# load your base models however you like
model_a = torch.load("model_a.pt", map_location=device)
model_b = torch.load("model_b.pt", map_location=device)

# wrap in your custom specialized representation from Step 1
specialized = [LayerMyModel(deepcopy(m)).to(device) for m in [model_a, model_b]]

# compute neuron importance scores (uniform, conductance, or deeplift)
ni_scores = compute_neuron_importances("conductance", specialized, train_dls, val_dls)

# prepare a fusion dataset
X_fusion = torch.cat([x for x, _ in fusion_dl], dim=0).to(device)

# fuse
config = KFLinearConfig(
    align_residuals_by_subtracting_X=True, chunk_size=64, lambda_ridge=1e-4,
    num_k_means_tries=1, k_means_min_improvement=0.05, k_means_early_stop=5,
    k_means_probabilistic_init=True, k_means_max_iters=100,
    normalize_activations=False, reset_bn_stats=False,
)
fused = KFLinear(specialized).fuse(X=X_fusion, ni_scores=ni_scores, config=config)
fused_model = fused.base_model  # unwrap back to a standard nn.Module
```

For the built-in architectures (VGG, ResNet, ViT), the CLI scripts in [`main_scripts/run_individual_algorithms/`](main_scripts/run_individual_algorithms/) provide a ready-made pipeline — see the [README](main_scripts/run_individual_algorithms/README.md) for the full set of flags.

### Step 3. Add training and model I/O (for full integration)

To use the batch training and fusion pipelines, you also need:

- **A training script** like those in [`main_scripts/training/`](main_scripts/training/). These produce the checkpoint directory layout (`model_0.pt`, `model_1.pt`, `accuracies.json`, `indices.json`) that the fusion scripts expect.
- **Model save/load support** — register your architecture in [`load_model()`](utils/run_utils.py) and [`save_model()`](utils/run_utils.py) so checkpoints include `model_type` and `init_kwargs` for reconstruction.
- **Specialized model conversion** — add your wrapper class to [`convert_base_model_to_specialized_model()`](utils/run_utils.py) so the CLI `--fusion-class` flag works.

### Step 4. Batch sweeps (optional)

For running all six algorithms across multiple seeds and data settings (as in the paper's tables), add a batch fusion script following the pattern in [`main_scripts/fusion/`](main_scripts/fusion/) (e.g., [`fuse_all_vggs.py`](main_scripts/fusion/fuse_all_vggs.py)). These scripts loop over algorithm × seed × NI-method combinations and write results to a structured output directory.

## Example models

The example scripts in [`examples/`](examples/) expect a small set of pre-trained base models. They're hosted on the Hugging Face Hub so the repo itself stays lightweight — pull them with:

```bash
uv run examples/download_models.py
```

This populates `example-base-models/` with checkpoints and pre-computed neuron-importance scores. See the [examples README](examples/README.md) for what each script does. If you'd rather train your own, the [training scripts](main_scripts/training/README.md) produce the same directory layout.

## Citation

> Coming soon!
