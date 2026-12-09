# Scalable Disk-Based KF Gradient

A disk-backed reimplementation of KF Gradient designed for large-scale experiments where
activations do not fit in RAM or VRAM.

## Motivation

The standard [KF Gradient](../fusion_algorithms/kf_gradient.py) keeps all intermediate
activations in RAM during the k-means clustering step and in VRAM during level training.
This breaks at ImageNet scale: with 192×192 input images and 5k–25k fusion samples,
activating all levels of a ResNet50 produces tens of gigabytes of tensors per model.
The redesign writes activations to HDF5 files on disk as they are computed, so memory
usage is bounded by a single batch rather than the full dataset.

---

## Directory Structure

```
scalable_redesign/
├── config.py                       # DiskFusionConfig and DiskKFGradientConfig dataclasses
├── disk_datasets/
│   └── disk_dataset.py             # Dataset wrapper for HDF5-backed activation files
├── fusion/
│   ├── disk_grad_fusion_base.py    # DiskALFusion: base class, sequential per-level loop
│   └── disk_kf_gradient.py         # DiskKFGradient: disk-backed KF Gradient
├── kmeans/
│   ├── hybrid_kmeans.py            # HybridKMeans: mini-batch streaming k-means
│   ├── minibatch_kmeans.py         # Mini-batch k-means refinement
│   └── streaming_init.py           # Streaming k-means++ initialization
├── scripts/
│   ├── run_disk_kf_gradient.py     # Generic CLI (any supported dataset)
│   └── run_disk_kfg_imagenet.py    # ImageNet-specific CLI
├── storage/
│   ├── activation_writer.py        # Streams activations to HDF5 in batches
│   └── hdf5_manager.py             # HDF5 file open/close/path management
├── tests/
│   ├── test_kmeans.py
│   └── test_kmeans_exploration.py
└── utils/
    ├── disk_checks.py
    └── temp_manager.py             # TempFileManager: HDF5 paths per level
```

---

## K-Means Variants

Two k-means strategies are available:

**PCA k-means** (`--use-pca-for-kmeans`, **used in the paper**): streams the activation
Gram matrix from disk chunk by chunk, computes a PCA projection so the activations fit in
VRAM, then runs full-batch Lloyd's k-means on the GPU. This was the approach used for all
experiments in the paper because it produces tighter clusters than mini-batch refinement.

**HybridKMeans** (default when `--use-pca-for-kmeans` is omitted): streaming k-means++
initialization followed by mini-batch refinement. Fully disk-streaming.

---

## Generic Script ([run_disk_kf_gradient.py](scripts/run_disk_kf_gradient.py))

The generic script has the same interface as
[run_kf_gradient.py](../main_scripts/run_individual_algorithms/run_kf_gradient.py), with
additional disk infrastructure arguments.

### Required arguments

| Argument | Description |
|---|---|
| `--model-savedir` | Directory containing base models |
| `--data-setting` | `iid`, `sharded`, or `non-iid` |
| `--fusion-class` | Specialized model class (e.g. `ReLULevelVGG`) |

### Key optional arguments

| Argument | Default | Description |
|---|---|---|
| `--num-fusion-samples` | `400` | Samples used for fusion |
| `--ni-methods` | `uniform,conductance,deeplift` | Neuron importance methods |
| `--use-pca-for-kmeans` | off | Use PCA k-means (recommended; used in paper) |
| `--cache-dir` | `/tmp/disk_fusion_cache` | Directory for temporary HDF5 files |
| `--activation-batch-size` | `256` | Batch size when capturing activations |
| `--save-spatial-average` | off | Average over spatial dims before writing to disk (prevents OOM for large feature maps) |
| `--compression` | `gzip` | HDF5 compression (`gzip`, `lzf`, or `None`) |
| `--run-kd-and-lp` | off | Also run KD and LP baselines |

Output files: `disk-kf-gradient-{ni_method}.pt` in `--model-savedir`.

```bash
uv run scalable_redesign/scripts/run_disk_kf_gradient.py \
    --model-savedir base-models/sharded/ViTs/Tiny-ImageNet/split-by-2/seed1 \
    --data-setting sharded \
    --fusion-class EncoderLevelwithSeparateEmbedderViT \
    --num-fusion-samples 5000 \
    --cache-dir /tmp/fusion_cache \
    --use-pca-for-kmeans
```

---

## ImageNet Experiment ([run_disk_kfg_imagenet.py](scripts/run_disk_kfg_imagenet.py))

This script reproduces the ImageNet-1k (200+200) experiment with ResNet50 models from the paper. It is
self-contained: the fusion class (`StageLevelResNetWithAbsorbedInput`) and data setting
(`sharded`) are hardcoded, and the dataset is loaded from a pre-extracted subset on disk
rather than via the standard dataset loaders.

### Required arguments

| Argument | Description |
|---|---|
| `--model-savedir` | Directory containing the two base ResNet50 models |
| `--extracted-subset-path` | Path to the pre-extracted ImageNet subset (see below) |

### Key optional arguments

Same disk and k-means arguments as the generic script. Additionally:

| Argument | Default | Description |
|---|---|---|
| `--num-fusion-samples` | `400` | Samples to use from the subset (1k/2k/5k/10k/25k in paper) |
| `--save-neuron-importance` | off | Cache NI scores to disk for reuse across runs |
| `--load-neuron-importance` | off | Load cached NI scores instead of recomputing |

Output files: `dkfg-{N}k-{ni_method}.pt` (e.g., `dkfg-5k-uniform.pt`).

### Reproducing the experiment

**Steps 1–3 (FFCV setup, class splits, model training)** are documented in the
[training README](../main_scripts/training/README.md) under *ResNet50 on ImageNet-1k
(class-sharded)*. After training, place the two model checkpoints at:

```
base-models/sharded/ResNet50s/ImageNet-1k/split-by-2/seed0/
    model_0.pt    # trained on split_idx=0 (classes 0–199)
    model_1.pt    # trained on split_idx=1 (classes 200–399)
```

> The `example-base-models` directory, which can be constructed via [download_models.py](../examples/download_models.py), contains two already trained ResNet50s on a 200-class sharded split of ImageNet-1k.

**Step 4 — Extract a fusion subset** from the FFCV beton file using
`extract_sharded_subset_from_ffcv()` from [utils/imagenet_utils.py](../utils/imagenet_utils.py).
This reads the beton file, filters samples by the target 200-class split, and saves a
compact `.pt` file containing images and labels:

```python
from utils.imagenet_utils import extract_sharded_subset_from_ffcv
from pathlib import Path

# Extracts 25k samples from split 0 of partition 0 at 160×160 resolution.
# Saves to datasets/ImageNet-1k/data_partition_0_split_0.pt by default.
extract_sharded_subset_from_ffcv(
    partition_idx=0,
    split_idx=0,
    n_samples=25_000,
    resolution=160,
    num_workers=4,
)
```

**Step 5 — Run fusion**, passing the `.pt` file path via `--extracted-subset-path`:

```bash
# Reproduce the 5k-sample experiment (paper setting, PCA k-means)
uv run scalable_redesign/scripts/run_disk_kfg_imagenet.py \
    --model-savedir base-models/sharded/ResNet50s/ImageNet-1k/split-by-2/seed0 \
    --extracted-subset-path /path/to/imagenet_subset \
    --num-fusion-samples 5000 \
    --cache-dir /tmp/fusion_cache \
    --save-spatial-average \
    --use-pca-for-kmeans \
    --save-neuron-importance

# Sweep sample counts (1k, 2k, 5k, 10k, 25k)
for N in 1000 2000 5000 10000 25000; do
    uv run scalable_redesign/scripts/run_disk_kfg_imagenet.py \
        --model-savedir base-models/sharded/ResNet50s/ImageNet-1k/split-by-2/seed0 \
        --extracted-subset-path /path/to/imagenet_subset \
        --num-fusion-samples $N \
        --cache-dir /tmp/fusion_cache \
        --save-spatial-average \
        --use-pca-for-kmeans \
        --load-neuron-importance
done
```

> **RAM note:** During level training, `DiskKFGradient` caches level inputs and outputs in
> RAM to avoid repeated disk reads, which greatly speeds up training. For 25k fusion
> samples, this cache can reach approximately 150 GB. If RAM is limited, reduce the sample
> count or reduce cache size (results in cache misses and thus more disk reads which is slow).

**Step 6 — Evaluate** using [eval_imagenet1k.py](scripts/eval_imagenet1k.py), which loads
all specified models, runs them on the filtered validation split, and prints a table of
top-1 accuracy broken down by `split_a`, `split_b`, and `combined` (union of both splits).
The `--ensemble_size` controls how many leading models are combined for the ensemble row
(default: 2, i.e. the two base models).

```bash
uv run scalable_redesign/scripts/eval_imagenet1k.py \
    --models \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/model_0.pt \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/model_1.pt \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/dkfg-1k-uniform.pt \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/dkfg-2k-uniform.pt \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/dkfg-5k-uniform.pt \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/dkfg-10k-uniform.pt \
        base-models/sharded/ResNets/ImageNet-1k/split-by-2/seed0/dkfg-25k-uniform.pt \
    --val_dataset datasets/ImageNet-1k/val_500_0.50_90.ffcv \
    --partition_idx 0 \
    --split_idx_a 0 \
    --split_idx_b 1 \
    --splits_file datasets/ImageNet-1k/splits.json \
    --batch_size 128 \
    --num_workers 1 \
    --in_memory 1 \
    --device cuda:0
```
