# Mapping Networks (reimplementation)

A from-scratch PyTorch implementation of **Mapping Networks** (Sen & Mukherjee,
arXiv:2602.19134v1): instead of training a target network's high-dimensional
weights `θ ∈ ℝ^P` directly, train a compact **latent vector** `z ∈ ℝ^d` (`d ≪ P`)
and map it through a **fixed** network into the target's full weight set. The
target network is frozen and used for feed-forward only; gradients flow only
through the mapping network.

This repo implements the **core framework** and verifies it on MNIST.

## Results (this implementation)

| Target (frozen) | P | Mapping trainable | Reduction | MNIST test acc |
|---|---|---|---|---|
| CNN2 | 105,866 | 2,067 | 51× | 97.2% (full MNIST, 5 epochs, GPU) |

Measured trajectory on the full 60k training set (latent-dim 2048, `lr=1e-2`,
NVIDIA MX250): 90.9% → 94.7% → 96.1% → 97.2% over epochs 0–3, still climbing.

The headline mechanism reproduces: a ~2k-parameter latent+modulation generates a
~106k-parameter CNN that learns to classify. Accuracy keeps climbing with more
data/epochs; a single-batch overfit test confirms the mapping has the capacity
to fit the target perfectly (100% train acc).

## How it maps to the paper

| Paper (section / eq.) | Code |
|---|---|
| Trainable latent `z` (2.2.1) | `MappingNetwork.latent` (`nn.Parameter`) |
| Fixed orthogonal mapping weights (2.2.2) | `MappingNetwork.W` (buffer, `_orthogonal_` init) |
| Affine weight modulation `ω(z)=ω₀+M(z)` (Thm 2, Eq. 20) | per-layer trainable `gain`/`bias` |
| Slice + reshape to layer tensors (2.2.3, Eq. 22/23) | `MappingNetwork._split` |
| Feed-forward with generated params (2.2.4, Eq. 24) | `targets.functional_forward` via `torch.func.functional_call` |
| Mapping Loss (2.3, Eq. 26–30) | `MappingLoss` (task + stability + smoothness + alignment, trainable λ) |
| SLVT (2.4.1) | `SLVTTrainer` |
| Low-rank / pruning add-ons (2.2.5) | not implemented (out of scope for core) |
| Layer-wise training LWT (2.4.2) | not implemented (SLVT only) |

### Two faithful-but-corrected design decisions

Implementing the paper's equations literally produced a model that does not
train. The repo documents and fixes two root causes (see git/commit notes):

1. **Modulation must be a vector map, not a scalar.** Eq. 20 read literally
   (`w_ij ← w_ij + α z_i` for *all* outputs `j`) vectorises to a single shared
   DC offset `α‖z‖²` added to every weight — it drowns the real per-output
   signal `Wz` and the network collapses. **Theorem 2** defines modulation as
   `M(z) = Bz` (a vector in weight space). We realise this as a per-layer affine
   gain/bias on the zero-mean orthogonal projection, plus fan-in (He) scaling so
   each layer's generated weights start at a sensible magnitude.

2. **Regularizers must be O(1) in P.** The raw Jacobian Frobenius norm (Eq. 29)
   and stability term scale with the ~10⁵ outputs, so with any nonzero λ they
   dwarf the task loss and the model collapses to a constant. We compute them as
   per-element means (scale-invariant), and the smoothness Jacobian norm is
   estimated with a memory-cheap Hutchinson JVP probe rather than materialising
   the P×d Jacobian.

### The learning rate is the decisive hyperparameter

The mapping has only ~2k trainable parameters (`z` + per-layer gain/bias) driving
a *fixed* high-dimensional orthogonal projection, and each layer's block is
renormalised to unit std before scaling. Gradients w.r.t. `z` are therefore
small, and at the naïve `lr=2e-3` the optimizer never escapes the ln(10)≈2.30
cross-entropy plateau — test accuracy sits at chance (~11%) regardless of epochs.
Raising to `lr=1e-2` fixes it entirely (89% on a 6k subset, 97% on full MNIST).
Controlled ablation (task-only vs. full loss, both at `lr=1e-2`) shows the
regularizers cost only ~2 points, so they are *not* the bottleneck — the learning
rate is. `run_mnist.py` now defaults to `lr=1e-2`.

## Layout

```
mapnet/
  targets.py    # frozen CNN1/CNN2; param_spec; functional_forward
  mapping.py    # MappingNetwork: z + fixed orthogonal W + per-layer modulation
  losses.py     # MappingLoss (Eq. 26-30), trainable softplus lambdas
  train.py      # SLVTTrainer
  data.py       # torchvision-free MNIST/FMNIST IDX loader
  checkpoint.py # save/load (full + compact) and MappingInference
scripts/run_mnist.py     # train + save checkpoints
scripts/infer_mnist.py   # online inference from a checkpoint
scripts/serve.py         # web service: upload/draw a digit, get a prediction
tests/          # 36 tests (TDD)
```

## Run

```bash
pip install -r requirements.txt
pytest tests/                                   # 33 tests
python scripts/run_mnist.py --latent-dim 2048 --epochs 5     # full MNIST
python scripts/run_mnist.py --latent-dim 2048 --epochs 3 --limit-train 10000  # quick
```

Options: `--target {cnn1,cnn2}`, `--dataset {mnist,fmnist}`, `--latent-dim`,
`--epochs`, `--lr`, `--alpha`, `--limit-train`, `--device`, `--save-dir`,
`--no-save`.

## Checkpoints & inference

Training saves the model in **two formats** (both carry a self-describing `meta`
block: target, latent dim, seed, dataset, accuracy):

| Format | Contains | Size | Use |
|---|---|---|---|
| `*_full.pt` | complete `state_dict` incl. the fixed `W` buffer | ~827 MB (d=2048) | self-contained, instant load |
| `*_compact.pt` | only the ~2k learned params + seed | ~tens of KB | tiny; rebuilds `W` from `seed` on load |

The two are numerically identical — `W` is an orthogonal matrix fully determined
by `seed`, so the compact format regenerates it deterministically on load. What
training actually *produces* is only the compact part (latent `z` + per-layer
gain/bias); the full format just also bundles the reproducible `W`.

```bash
# evaluate a checkpoint (format auto-detected from the file)
python scripts/infer_mnist.py --checkpoint checkpoints/mnist_cnn2_compact.pt

# single-image predictions + per-image latency
python scripts/infer_mnist.py --checkpoint checkpoints/mnist_cnn2_full.pt --demo

# prove full ≡ compact (max weight diff 0, 0 prediction mismatches)
python scripts/infer_mnist.py --checkpoint checkpoints/mnist_cnn2_full.pt \
    --compare checkpoints/mnist_cnn2_compact.pt
```

Programmatic online inference (weights generated **once**, reused per batch):

```python
from mapnet import MappingInference
infer = MappingInference.from_checkpoint("checkpoints/mnist_cnn2_compact.pt", device="cuda")
probs = infer.predict_proba(x)      # x: (N,1,28,28)
preds = infer.predict(x)            # class indices
acc   = infer.evaluate(test_loader) # top-1 over a DataLoader
```

## Web demo

A dependency-free (Python stdlib `http.server` only) web service. Start it, open
the URL, then **draw** a digit on the pad or **upload** an image — the served
model returns its prediction with a per-class probability bar chart. Image
resize/grayscale happens in-browser via canvas; the server receives 784 pixels,
applies the MNIST normalization, and runs the generated CNN.

```bash
python scripts/serve.py                                   # serves the default compact ckpt
python scripts/serve.py --checkpoint checkpoints/mnist_cnn2_full.pt --port 8000
```

Endpoints: `GET /` (page), `GET /health` (model meta), `POST /predict` with
`{"pixels": [784 floats in 0..1]}` → `{"prediction", "confidence", "probabilities"}`.
