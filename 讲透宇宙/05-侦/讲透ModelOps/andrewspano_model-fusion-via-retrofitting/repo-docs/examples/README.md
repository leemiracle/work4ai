# Standalone fusion examples

Self-contained scripts that demonstrate model fusion across the four supported
architectures (MLP, VGG, ResNet, ViT) and the three data settings (IID, sharded,
non-IID). Each script:

1. Loads a small set of pre-trained base models from `example-base-models/`.
2. Builds a fusion dataset, drawn from model 0's private data (so the protocol
   is consistent with the federated/data-private setup in the paper).
3. Computes neuron-importance scores using each model's own private dataset.
4. Runs the supported fusion algorithms back to back.
5. Prints the base-model and fused-model test accuracies.

## Setup

The scripts expect pre-trained base models under `example-base-models/` at the
repo root. They're hosted on the
[Hugging Face Hub](https://huggingface.co/AndrewSpano/model-fusion-via-retrofitting-example-models)
(~1 GB total). Pull them with:

```bash
uv run examples/download_models.py
```

This populates `example-base-models/` with checkpoints and pre-computed
neuron-importance scores. The folder layout mirrors the `base-models/` tree the
training scripts produce.

## Knobs common to every script

Each script exposes the following at the top:

| Constant | Default | What it controls |
|---|---|---|
| `SAVE_MODELS` | `False` | If `True`, write each fused model next to the base models as `<algo>.pt`. |
| `LOAD_NEURON_IMPORTANCE_SCORES` | `True` | If `True`, load cached NI scores from `ni_scores/` (shipped on HF) instead of recomputing. The cached scores cover all NI methods, so the fast path is to leave this on. |
| `NI_METHOD` | varies | One of `uniform`, `conductance`, `deeplift`. |
| `NUM_FUSION_SAMPLES` | varies | Size of the fusion dataset. |

---

## MLPs on MNIST — sharded

[`fuse_mlps_mnist_sharded.py`](fuse_mlps_mnist_sharded.py)

Two small MLPs trained on disjoint 5-class MNIST subsets, fused into a single
classifier covering all 10 digits.

- **Models**: `example-base-models/sharded/MLPs/MNIST/split-by-2/seed0/`
- **Algorithms**: GitRebasin, OTFusion, HF Linear, KF Linear, HF Gradient, KF Gradient (all six)
- **Fusion samples**: 400 (drawn from model 0's class subset)
- **Runtime**: <1 min on a single GeForce RTX 4090 GPU
- **Run with:**
   ```bash
   uv run examples/fuse_mlps_mnist_sharded.py
   ```

## VGGs on BloodMNIST — sharded (6 + 2 class split)

[`fuse_vggs_bloodmnist_sharded.py`](fuse_vggs_bloodmnist_sharded.py)

Reproduces the medical-imaging robustness study from the paper (Table 3). Two
VGG11s are trained on a 6+2 class split of BloodMNIST — one sees the six white
blood cell types, the other sees erythroblasts and platelets. Fusion uses only
samples from the white blood cell classes (model 0's data).

- **Models**: `example-base-models/sharded/VGGs/BloodMNIST/split-by-2/seed1/`
- **Algorithms**: all six
- **Fusion samples**: 400, restricted to model 0's classes
- **NI method**: `uniform` (toggle to `conductance` or `deeplift` for stronger results)
- **Runtime**: <3 min on a single GeForce RTX 4090 GPU
- **Run with:**
   ```bash
   uv run examples/fuse_vggs_bloodmnist_sharded.py
   ```

## VGGs on CIFAR-10 — non-IID

[`fuse_vggs_cifar10_noniid.py`](fuse_vggs_cifar10_noniid.py)

Two VGG11s trained on Dirichlet-skewed CIFAR-10 splits — same classes, very
different class distributions. This is the regime where prior fusion methods
(OTFusion, Git Re-Basin) struggle and our KF/HF variants shine.

- **Models**: `example-base-models/non-iid/VGGs/CIFAR-10/split-by-2/seed2/`
- **Algorithms**: all six
- **Fusion samples**: 400 from model 0's data
- **NI method**: `conductance`
- **Runtime**: <2 min on a single GeForce RTX 4090 GPU
- **Run with:**
   ```bash
   uv run examples/fuse_vggs_cifar10_noniid.py
   ```

## ResNets on CIFAR-10 — sharded, 4-way

[`fuse_resnets_cifar10_sharded.py`](fuse_resnets_cifar10_sharded.py)

Four ResNets, each trained on a disjoint {2, 3}-class subset of CIFAR-10.
Demonstrates fusing **more than two models** at once.

- **Models**: `example-base-models/sharded/ResNets/CIFAR-10/split-by-4/seed3/`
- **Algorithms**: OTFusion, KF Linear, KF Gradient (GR, HF Linear, and HF Gradient are 2-model only and are excluded)
- **Fusion samples**: 1000
- **NI method**: `uniform`
- **Runtime**: <5 min on a single GeForce RTX 4090 GPU
- **Run with:**
   ```bash
   uv run examples/fuse_resnets_cifar10_sharded.py
   ```

## ViTs on Tiny-ImageNet — sharded

[`fuse_vits_tinyimagenet_sharded.py`](fuse_vits_tinyimagenet_sharded.py)

Two ViTs trained on disjoint 100-class subsets of Tiny-ImageNet. Reproduces a
configuration from the paper's main ViT sharded results.

- **Models**: `example-base-models/sharded/ViTs/Tiny-ImageNet/split-by-2/seed1/`
- **Algorithms**: Transformer OTFusion, HF Gradient, KF Gradient (ViT-specific; layer-wise algorithms don't apply)
- **Fusion samples**: 5000 from model 0's classes
- **NI method**: `conductance`
- **Runtime**: ~13 min on a single GeForce RTX 4090 GPU
- **Run with:**
   ```bash
   uv run examples/fuse_vits_tinyimagenet_sharded.py
   ```

## ViTs on CIFAR-100 — IID, multi-seed

[`fuse_vits_cifar100_iid.py`](fuse_vits_cifar100_iid.py)

Three ViTs trained on the **full** CIFAR-100 dataset with different random seeds
are fused into one model. This is the full-dataset regime where the goal is to
approach ensemble accuracy at single-model inference cost.

- **Models**: `example-base-models/iid/ViTs/CIFAR-100/split-by-1/seeds_0_1_2/`
- **Algorithms**: Transformer OTFusion (all 3 models), HF Gradient (first 2 models — HF is pairwise), KF Gradient (all 3 models)
- **Fusion samples**: 5000
- **NI method**: `uniform`
- **Runtime**: ~12 min on a single GeForce RTX 4090 GPU
- **Run with:**
   ```bash
   uv run examples/fuse_vits_cifar100_iid.py
   ```
