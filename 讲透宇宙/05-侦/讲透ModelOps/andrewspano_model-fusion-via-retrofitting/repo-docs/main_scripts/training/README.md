# Training Base Models

Scripts for training the independent base models that are later merged. Models are always trained separately — there is no joint training.

## Directory Structure

```
main_scripts/training/
├── individual_train_scripts/   # Core training loops and hyperparameters per architecture
│   ├── mlp_generic_train.py
│   ├── vgg_generic_train.py
│   ├── resnet_generic_train.py
│   ├── vit_generic_train.py
│   ├── sharded_train_imagenet.py   # ResNet50 on ImageNet-1k class-sharded splits (requires FFCV)
│   ├── {arch}_hyperparams.py       # Default hyperparameters per architecture and dataset
│   └── common_train_utils.py       # Shared utilities (augmentation, schedulers)
└── run_train_scripts/          # High-level experiment runners
    ├── train_all_mlps.py
    ├── train_all_vggs.py
    ├── train_all_resnets.py
    ├── train_all_vits.py
    ├── finetune_all_{arch}.py      # Post-merger fine-tuning
    ├── model_training_utils.py     # Orchestration logic (run_experiment)
    └── common_utils.py             # Shared argument parsing
```

## Data Settings

Three data settings control how training data is distributed across base models:

| Setting   | Description                                                                                              | `--splits` |
|-----------|----------------------------------------------------------------------------------------------------------|------------|
| `iid`     | All models train on the full dataset with the same distribution                                          | `1`        |
| `sharded` | Class-disjoint splits — each model sees entirely different classes | `≥ 2`      |
| `non-iid` | Data-disjoint splits with non-uniform class distributions across models                                  | `≥ 2`      |

Invalid combinations (e.g., `iid` + `--splits 2`) are skipped automatically.

## Saved Model Layout

Models are saved under `base-models/` (configurable via `--base-dir`):

```
base-models/
└── {data_setting}/               # iid/, sharded/, non-iid/
    └── {ModelName}s/             # MLPs/, VGGs/, ResNets/, ViTs/
        └── {dataset}/            # MNIST/, CIFAR-10/, CIFAR-100/, Tiny-ImageNet/
            └── split-by-{N}/     # number of base models per seed
                └── seed{i}/
                    ├── model_0.pt
                    ├── model_1.pt
                    ├── ...
                    ├── accuracies.json   # (sharded/non-iid) per-model accuracy rankings
                    └── indices.json      # (sharded/non-iid) train/val indices per model
```

For `iid`, models from all seeds are collected into `split-by-1/` and named by their test accuracy rank.

## Training Commands

All `train_all_*.py` scripts share the same argument interface:

```
--data-settings                 # Comma-separated list: iid, sharded, non-iid
--datasets                      # Comma-separated list of dataset names
--splits                        # Comma-separated list of split counts (number of base models)
--seeds                         # Comma-separated list of integer seeds
--use-val-for-model-selection   # Use a validation split for checkpoint selection
--base-dir                      # Output directory (default: <repo_root>/base-models/)
```

### MLP (MNIST)

```bash
# Sharded: 2 base models, 5 seeds
uv run main_scripts/training/run_train_scripts/train_all_mlps.py \
    --data-settings sharded \
    --datasets MNIST \
    --splits 2 \
    --seeds 0,1,2,3,4

# IID: single model trained on the full dataset
uv run main_scripts/training/run_train_scripts/train_all_mlps.py \
    --data-settings iid \
    --datasets MNIST \
    --splits 1 \
    --seeds 0,1,2,3,4
```

### VGG11 (CIFAR-10 / CIFAR-100 / BloodMNIST)

```bash
uv run main_scripts/training/run_train_scripts/train_all_vggs.py \
    --data-settings sharded \
    --datasets CIFAR-10 \
    --splits 2 \
    --seeds 0,1,2,3,4
```

Supported datasets: `CIFAR-10`, `CIFAR-100`, `BloodMNIST`.

### ResNet (CIFAR-10 / CIFAR-100 / Tiny-ImageNet)

Default model variant per dataset: ResNet18 (CIFAR-10), ResNet34 (CIFAR-100), ResNet50 (Tiny-ImageNet).

```bash
uv run main_scripts/training/run_train_scripts/train_all_resnets.py \
    --data-settings sharded \
    --datasets CIFAR-100 \
    --splits 2 \
    --seeds 0,1,2,3,4
```

Supported datasets: `CIFAR-10`, `CIFAR-100`, `Tiny-ImageNet`.

### ViT (CIFAR-10 / CIFAR-100 / Tiny-ImageNet)

Architecture: 7-layer transformer, hidden dim 384, 12 attention heads, patch size 4.

```bash
uv run main_scripts/training/run_train_scripts/train_all_vits.py \
    --data-settings sharded \
    --datasets CIFAR-10 \
    --splits 2 \
    --seeds 0,1,2,3,4
```

Supported datasets: `CIFAR-10`, `CIFAR-100`, `Tiny-ImageNet`.

## Sweeping Multiple Settings

All list arguments accept comma-separated values, so you can sweep settings in a single call:

```bash
uv run main_scripts/training/run_train_scripts/train_all_vggs.py \
    --data-settings iid,sharded \
    --datasets CIFAR-10,CIFAR-100 \
    --splits 1,2,4 \
    --seeds 0,1,2
```

### ResNet50 on ImageNet-1k (class-sharded)

> **Note:** This requires [FFCV](https://github.com/libffcv/ffcv-imagenet) for fast data loading, which is **not included** in this project's dependencies. Install it separately following the instructions in its repository.

The paper's ImageNet experiment trains one ResNet50 on 200 classes and another on a disjoint set of 200 classes (5 models total cover all 1000 classes). Training uses [sharded_train_imagenet.py](individual_train_scripts/sharded_train_imagenet.py), which is adapted from the [FFCV ImageNet example](https://github.com/libffcv/ffcv-imagenet).

**Step 1 — create the class partition file.**

The dataset must first be converted to FFCV `.beton` format (see the FFCV repository). Then generate the class splits:

```python
from utils.imagenet_utils import create_sharded_splits

# Creates datasets/ImageNet-1k/splits.json:
# one partition of 5 disjoint 200-class subsets (covering all 1000 classes)
create_sharded_splits(number_of_partitions=1)
```

**Step 2 — train each shard.**

[sharded_train_imagenet.py](individual_train_scripts/sharded_train_imagenet.py) uses `fastargs` instead of `argparse`; parameters are passed as `--section.key value`. `partition_idx` selects which of the `number_of_partitions` shuffles to use, and `split_idx` selects which 200-class subset within that partition to train on.

```bash
# Train on classes in split 0 of partition 0 (e.g. classes 0–199)
uv run main_scripts/training/individual_train_scripts/sharded_train_imagenet.py \
    --data.train_dataset datasets/ImageNet-1k/train_500_0.50_90.ffcv \
    --data.val_dataset   datasets/ImageNet-1k/val_500_0.50_90.ffcv \
    --data.num_workers   8 \
    --data.in_memory     0 \
    --logging.folder     logs/imagenet_sharded \
    --sharding.splits_file   datasets/ImageNet-1k/splits.json \
    --sharding.partition_idx 0 \
    --sharding.split_idx     0

# Train on split 1 of the same partition (e.g. classes 200–399)
uv run main_scripts/training/individual_train_scripts/sharded_train_imagenet.py \
    --data.train_dataset datasets/ImageNet-1k/train_500_0.50_90.ffcv \
    --data.val_dataset   datasets/ImageNet-1k/val_500_0.50_90.ffcv \
    --data.num_workers   8 \
    --data.in_memory     0 \
    --logging.folder     logs/imagenet_sharded \
    --sharding.splits_file   datasets/ImageNet-1k/splits.json \
    --sharding.partition_idx 0 \
    --sharding.split_idx     1
```

The script saves final weights to `<logging.folder>/<run_uid>/final_weights.pt`.

## Fine-tuning Merged Models

For non-zero-shot evaluation, merged models can be fine-tuned on the full training set. The finetune scripts look for merged model files inside the seed folders produced by the training step.

```bash
uv run main_scripts/training/run_train_scripts/finetune_all_vggs.py \
    --data-settings iid \
    --datasets CIFAR-10 \
    --splits 1 \
    --finetune-seed-folders seed0,seed1,seed2
```

Equivalent scripts exist for ResNets ([finetune_all_resnets.py](run_train_scripts/finetune_all_resnets.py)), ViTs ([finetune_all_vits.py](run_train_scripts/finetune_all_vits.py)), and ImageNet models ([finetune_all_imagenet.py](run_train_scripts/finetune_all_imagenet.py)).
