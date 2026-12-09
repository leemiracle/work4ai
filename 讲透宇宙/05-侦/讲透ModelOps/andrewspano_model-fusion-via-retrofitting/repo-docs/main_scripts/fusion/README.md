# Batch Fusion Scripts

Batch runners that sweep over multiple seeds, datasets, and data settings in a single
invocation. Each script runs the full fusion pipeline — all algorithms back-to-back — and
writes fused model files directly into each seed folder alongside the base models.

For one-off runs with custom hyperparameters, use the single-algorithm scripts in
[`main_scripts/run_individual_algorithms/`](../run_individual_algorithms/).

## Directory Structure

```
main_scripts/fusion/
├── fuse_all_vggs.py    # Full pipeline for VGG11 (CIFAR-10, CIFAR-100, Tiny-ImageNet)
├── fuse_all_vits.py    # Full pipeline for ViT (CIFAR-10, CIFAR-100, Tiny-ImageNet)
├── fuse_all_utils.py   # Shared fusion helpers (fuse_otf, fuse_gr, fuse_hf_linear, …)
```

## Common Arguments

Both `fuse_all_vggs.py` and `fuse_all_vits.py` share the same CLI:

| Argument | Default | Description |
|---|---|---|
| `--base-dir` | `<repo_root>/base-models` | Root directory of the base model tree |
| `--dataset-names` | `Tiny-ImageNet` | Comma-separated dataset names |
| `--data-settings` | `sharded` | Comma-separated: `iid`, `sharded`, `non-iid` |
| `--split-by` | `2` | Comma-separated split counts |
| `--model-folders` | `seed1,seed2,seed3` | Seed folders to process inside each split folder |
| `--fusion-dataset-size` | `400` (VGG) / `5000` (ViT) | Samples used for fusion |
| `--num-augmentations` | `0` | Augmented copies added to the fusion dataset |
| `--ni-methods` | `uniform,conductance,deeplift` | Neuron importance methods |
| `--num-groups` | `3` | IID only — number of random pairs/groups to fuse |
| `--group-size` | `2` | IID only — models per group |
| `--seed` | `3409` | Random seed |

The scripts resolve model paths as:
```
{base-dir}/{data-setting}/{ModelType}/{dataset}/{split-by-N}/{model-folder}/
```

---

## VGG — [fuse_all_vggs.py](fuse_all_vggs.py)

Supported datasets: `CIFAR-10`, `CIFAR-100`, `Tiny-ImageNet`.

Algorithms run (in order):

| Algorithm | Notes |
|---|---|
| OT Fusion (acts + wts) | Baseline |
| Git Rebasin | Baseline, 2-model only |
| HF Linear | Layer-wise |
| KF Linear | Layer-wise |
| HF Gradient | Level-wise |
| KF Gradient | Level-wise |
| KD (`α=0.5` and `α=0.0`) | Sharded/non-iid only |
| Linear Probe (`α=0.5` and `α=0.0`) | Sharded/non-iid only |
| KD on top of each fused model | Sharded/non-iid only |

```bash
# Sharded CIFAR-10, seeds 0–4
uv run main_scripts/fusion/fuse_all_vggs.py \
    --dataset-names CIFAR-10 \
    --data-settings sharded \
    --split-by 2 \
    --model-folders seed0,seed1,seed2,seed3,seed4 \
    --fusion-dataset-size 400

# Sweep across datasets and data settings
uv run main_scripts/fusion/fuse_all_vggs.py \
    --dataset-names CIFAR-10,CIFAR-100 \
    --data-settings sharded,non-iid \
    --split-by 2 \
    --model-folders seed0,seed1,seed2,seed3,seed4
```

---

## ViT — [fuse_all_vits.py](fuse_all_vits.py)

Supported datasets: `CIFAR-10`, `CIFAR-100`, `Tiny-ImageNet`.

ViTs use level-based fusion (transformer encoder blocks as levels), so layer-wise algorithms
(HF/KF Linear, GR) are not included. The `TransformerOTFusion` variant is used instead of
standard OT Fusion.

Algorithms run (in order):

| Algorithm | Notes |
|---|---|
| Transformer OT Fusion (acts + wts) | Baseline, ViT-specific OT variant |
| HF Gradient | Level-wise |
| KF Gradient | Level-wise |
| KD + Linear Probe | Sharded/non-iid only |

```bash
# Sharded CIFAR-10, seeds 0–4
uv run main_scripts/fusion/fuse_all_vits.py \
    --dataset-names CIFAR-10 \
    --data-settings sharded \
    --split-by 2 \
    --model-folders seed0,seed1,seed2,seed3,seed4 \
    --fusion-dataset-size 5000
```

---

## Output Files

Fused models are written into the same seed folder as the base models. The naming
convention depends on the data setting:

**Sharded / non-iid** (all models fused together):

```
{prefix}-{num_models}-{ni_method}.pt     # e.g. kf-linear-2-uniform.pt
{prefix}-{num_models}.pt                 # KD/LP (no NI suffix)
```

**IID** (random pairs/groups sampled via `--num-groups`):

```
{prefix}-pairwise-{i}-{j}-{ni_method}.pt   # e.g. hf-linear-pairwise-0-3-conductance.pt
{prefix}-group-{i}-{j}-{k}-{ni_method}.pt  # groups of 3+
{prefix}-pairwise-{i}-{j}.pt               # KD/LP (no NI suffix)
```

**KD applied on top of a previously fused model:**

```
kd-on-top-of-{fused_model_stem}-alpha{α}.pt
```

Prefix reference:

| Algorithm | Prefix |
|---|---|
| OT Fusion (acts) | `otf-acts` |
| OT Fusion (wts) | `otf-wts` |
| Transformer OT Fusion (acts) | `otf-transformer-acts` |
| Git Rebasin | `git-rebasin` |
| HF Linear | `hf-linear` |
| KF Linear | `kf-linear` |
| HF Gradient | `hf-gradient` |
| KF Gradient | `kf-gradient` |
| Knowledge Distillation | `kd` / `kd-alpha{α}` |
| Linear Probe | `lp` / `lp-alpha{α}` |
