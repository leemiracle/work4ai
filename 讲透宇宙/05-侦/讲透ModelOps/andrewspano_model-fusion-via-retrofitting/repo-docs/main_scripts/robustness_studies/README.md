# Robustness Studies

Scripts for the robustness and ablation experiments in the paper. Each subdirectory is a
self-contained study; most scripts have hardcoded dataset and path settings matching the
paper's experimental setup.

## Directory Structure

```
main_scripts/robustness_studies/
├── importance_scores/          # Visualization of neuron importance methods
│   └── importance_scores_viz.py
├── blood_mnist/                # Fusion on a medical imaging dataset (BloodMNIST)
│   └── fuse_all_vggs.py
├── landscapes/                 # Visualize loss/accuracy landscapes of a merged VGG on non-iid CIFAR-10 splits
│   └── plot_landscapes.py
├── vgg_different_width/        # Heterogeneous model width + fusion sample size studies
│   ├── train_all_vggs.py               # Train width-variant VGG11 models
│   ├── fuse_diff_model_sizes.py        # Fuse models of mismatched widths
│   ├── fuse_vary_fusion_sample_size.py # Sweep over fusion dataset sizes
│   ├── evaluate_diff_model_size_fusion.py
│   ├── evaluate_vary_fusion_sample_size.py
│   ├── gather_diff_model_size_fusion_results.py
│   └── gather_vary_fusion_sample_size_results.py
└── resnet_different_depth/     # Cross-depth model compression
    ├── train_all_resnet18s.py
    ├── train_all_resnet34s.py
    ├── train_all_resnet50s.py
    ├── fuse_different_depth_resnets.py
    ├── evaluate_all_models.py
    └── evaluate_all_models_50.py
```

---

## BloodMNIST Fusion ([blood_mnist/](blood_mnist/))

**Research question:** Can two models trained on disjoint but semantically related cell-type
subsets be merged into a single model that classifies all 8 classes?

BloodMNIST contains 17,092 blood cell images across 8 classes: 6 white blood cell types,
plus erythroblasts and platelets. The dataset is sharded along this boundary — one model
is trained to distinguish white blood cell types and the other to distinguish erythroblasts
from platelets. Fusion is performed using 400 samples from the white blood cell classes only,
reflecting a scenario where each party's data cannot be freely shared.

[fuse_all_vggs.py](blood_mnist/fuse_all_vggs.py) runs the complete fusion pipeline (GR,
OTF, HF/KF Linear, HF/KF Gradient, KD, LP) on VGG11 models trained on BloodMNIST under
the sharded setting.

**Step 1. Train base models** using the main VGG training script:

```bash
# Models are saved under base-models/sharded/VGGs/BloodMNIST/split-by-2/seed{i}/
uv run main_scripts/training/run_train_scripts/train_all_vggs.py \
    --data-settings sharded \
    --datasets BloodMNIST \
    --splits 2 \
    --seeds 1,2,3,4,5
```

**Step 2. Fuse.** The script iterates over `seed0`-`seed4`; dataset and fusion sample
size (400) are hardcoded.

```bash
uv run main_scripts/robustness_studies/blood_mnist/fuse_all_vggs.py
```

---

## Neuron Importance Visualization ([importance_scores/](importance_scores/))

**Research question:** How do different neuron importance methods affect the k-means
clustering that drives our algorithms?

[importance_scores_viz.py](importance_scores/importance_scores_viz.py) uses two pre-trained non-IID VGG11 models on CIFAR-10
(`example-base-models/non-iid/VGGs/CIFAR-10/split-by-2/seed2/`). It fuses the first two
layers with uniform scores using `KFLinear`, then at the third conv layer (conv2, 256
channels) runs weight-projection k-means (`k_means_with_weight_projection_gpu`) under each
importance method. Neuron preactivations are projected to 2D via PCA, and dot sizes encode
the normalized importance score anchored to the uniform reference (1/n). Pre-computed NI
scores for `LayerVGG` are loaded from the model directory.

```bash
uv run main_scripts/robustness_studies/importance_scores/importance_scores_viz.py
```

---

## Loss / Accuracy Landscape Visualization ([landscapes/](landscapes/))

**Research question:** Does the fused model sit in a flat basin of the loss
surface, or on the edge of a narrow one? Reproduces Figure 2 in the paper.

[plot_landscapes.py](landscapes/plot_landscapes.py) takes the two non-IID
VGG11 base models from [`example-base-models/non-iid/VGGs/CIFAR-10/split-by-2/seed2/`](../../example-base-models/non-iid/VGGs/CIFAR-10/split-by-2/seed2/),
fuses them with KF-Gradient inline, and sweeps a 2D grid of linear
interpolations between the three weight vectors:

$$
w(x, y) = \left[1 - \sqrt{x^2 + y^2}\right] \cdot \mathrm{model}_0
         \;+\; x \cdot \mathrm{model}_1
         \;+\; y \cdot \mathrm{fused}
$$

so the three trained models live at the vertices `(0, 0)`, `(1, 0)`, and
`(0, 1)`. At each grid point the interpolated network is evaluated on a fixed
random subset of the CIFAR-10 test set and the resulting test
loss + accuracy are stored to produce two contour plots.


```bash
uv run main_scripts/robustness_studies/landscapes/plot_landscapes.py
```

The output (`landscape.png`) shows two stacked contour plots: a) loss on top, and b) accuracy below, with the three model vertices marked.

---

## Model Width Robustness ([vgg_different_width/](vgg_different_width/))

This directory contains two separate studies on VGG11 models trained on CIFAR-10.

### Study 1 — Heterogeneous model sizes

**Research question:** Can our method fuse models whose hidden layers have different widths?

Four VGG11 width variants are defined: `VGG11_half` (0.5×), `VGG11` (1×), `VGG11_doub`
(2×), `VGG11_quad` (4×). [train_all_vggs.py](vgg_different_width/train_all_vggs.py) trains
the non-standard variants (the standard VGG11 is trained via the main training pipeline).

[fuse_diff_model_sizes.py](vgg_different_width/fuse_diff_model_sizes.py) then fuses all
combinations of widths — same-width pairs (e.g., `VGG11_halfs`) and mixed-width pairs
(e.g., `normal_with_half`). The script expects model folders under:

```
base-models/non-iid/VGGs/CIFAR-10/split-by-2/
    normal_with_half/    # one VGG11 + one VGG11_half
    normal_with_normal/
    normal_with_doub/
    normal_with_quad/
    VGG11_halfs/
    VGG11s/
    VGG11_doubs/
    VGG11_quads/
```

**Step 1 — Train width-variant models:**

```bash
uv run main_scripts/robustness_studies/vgg_different_width/train_all_vggs.py \
    --data-settings non-iid \
    --datasets CIFAR-10 \
    --splits 2 \
    --seeds 0,1,2,3,4
```

**Step 2 — Fuse:**

```bash
uv run main_scripts/robustness_studies/vgg_different_width/fuse_diff_model_sizes.py
```

**Step 3 — Evaluate and gather results:**

```bash
uv run main_scripts/robustness_studies/vgg_different_width/evaluate_diff_model_size_fusion.py
uv run main_scripts/robustness_studies/vgg_different_width/gather_diff_model_size_fusion_results.py
```

### Study 2 — Fusion dataset size sensitivity

**Research question:** How many fusion samples are needed for reliable results?

[fuse_vary_fusion_sample_size.py](vgg_different_width/fuse_vary_fusion_sample_size.py)
runs the full fusion pipeline for each size in `[20, 50, 100, 200, 500, 1000, 2000, 5000]`,
reading models from folders named `sample_<N>` (e.g., `sample_200/`).

```bash
uv run main_scripts/robustness_studies/vgg_different_width/fuse_vary_fusion_sample_size.py
uv run main_scripts/robustness_studies/vgg_different_width/evaluate_vary_fusion_sample_size.py
uv run main_scripts/robustness_studies/vgg_different_width/gather_vary_fusion_sample_size_results.py
```

---

## Cross-Depth Model Compression ([resnet_different_depth/](resnet_different_depth/))

**Research question:** Can the algorithm compress a large pretrained model into a smaller
architecture by fitting the smaller model's activations to match those of the larger one?

The experiment pairs a ResNet18 (student) with a ResNet34 or ResNet50 (teacher), both
trained on CIFAR-100. KF-Gradient is used to train the student
so that its level-wise activations match those of the teacher, effectively distilling the
deeper model into the shallower one without requiring all the original training data.

**Step 1 — Train the three ResNet variants:**

```bash
uv run main_scripts/robustness_studies/resnet_different_depth/train_all_resnet34s.py \
    --data-settings iid --datasets CIFAR-100 --splits 1 --seeds 0,1,2

uv run main_scripts/robustness_studies/resnet_different_depth/train_all_resnet50s.py \
    --data-settings iid --datasets CIFAR-100 --splits 1 --seeds 0,1,2
```

**Step 2 — Run the compression experiment:**

[fuse_different_depth_resnets.py](resnet_different_depth/fuse_different_depth_resnets.py)
expects model pairs at:

```
base-models/robustness_studies/resnet_different_depth/experiment/
    {depth}-to-18/        # e.g. 34-to-18/
        0/                # pairing index
            model_0.pt    # ResNet18 (student)
            model_34.pt   # ResNet34 (teacher)  — or model_50.pt
        1/
        2/
```

```bash
# Compress ResNet34 → ResNet18
uv run main_scripts/robustness_studies/resnet_different_depth/fuse_different_depth_resnets.py \
    --resnet-depth 34

# Compress ResNet50 → ResNet18
uv run main_scripts/robustness_studies/resnet_different_depth/fuse_different_depth_resnets.py \
    --resnet-depth 50
```

**Step 3 — Evaluate:**

```bash
# Evaluate 34-to-18 results
uv run main_scripts/robustness_studies/resnet_different_depth/evaluate_all_models.py

# Evaluate 50-to-18 results
uv run main_scripts/robustness_studies/resnet_different_depth/evaluate_all_models_50.py
```
