<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Training Callbacks and Interpretation · fetched 2026-11-19 -->

# Training Callbacks and Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/data.py](fastai/callback/data.py)
- [fastai/callback/hook.py](fastai/callback/hook.py)
- [fastai/callback/mixup.py](fastai/callback/mixup.py)
- [fastai/callback/tracker.py](fastai/callback/tracker.py)
- [fastai/collab.py](fastai/collab.py)
- [fastai/interpret.py](fastai/interpret.py)
- [nbs/14a_callback.data.ipynb](nbs/14a_callback.data.ipynb)
- [nbs/15_callback.hook.ipynb](nbs/15_callback.hook.ipynb)
- [nbs/17_callback.tracker.ipynb](nbs/17_callback.tracker.ipynb)
- [nbs/19_callback.mixup.ipynb](nbs/19_callback.mixup.ipynb)
- [nbs/20_interpret.ipynb](nbs/20_interpret.ipynb)

</details>



This page covers fastai's specialized callback systems—including tracker callbacks, model hooks, mixup data augmentation handlers, and data utility callbacks—along with the Interpretation API used for analyzing model predictions, inspecting top losses, and generating evaluation metrics like confusion matrices.

---

## 1. Tracker Callbacks

Tracker callbacks monitor specific losses or evaluation metrics during training and trigger adaptive actions such as early stopping, learning rate reduction, model checkpointing, or emergency training termination.

### TerminateOnNaNCallback
`TerminateOnNaNCallback` monitors the loss value after each training batch [fastai/callback/tracker.py:16-22](). If the loss evaluates to `NaN` or `Inf`, it immediately raises `CancelFitException` to safely halt training before gradient updates corrupt model weights.
- **Order**: `-9` (runs early in the batch lifecycle) [fastai/callback/tracker.py:18]()
- **Key Method**: `after_batch(self)` [fastai/callback/tracker.py:19]()

### TrackerCallback Base Class
`TrackerCallback` serves as the abstract base class for stateful tracking callbacks [fastai/callback/tracker.py:24-51](). It monitors a specified metric or loss (defaulting to `'valid_loss'`) [fastai/callback/tracker.py:28](), determines whether a new value is optimal using NumPy comparison operators (`np.less` for losses, `np.greater` for metrics) [fastai/callback/tracker.py:29](), and maintains `self.best` and `self.new_best` attributes across epochs [fastai/callback/tracker.py:35-48]().

### Derived Tracker Callbacks
- **`EarlyStoppingCallback`**: Inherits from `TrackerCallback` and tracks a patience counter [fastai/callback/tracker.py:53-76](). If the monitored quantity fails to improve by at least `min_delta` over `patience` consecutive epochs, it triggers early termination [fastai/callback/tracker.py:67-75]().
- **`SaveModelCallback`**: Automatically saves model weights when a new best value is achieved [fastai/callback/tracker.py:78-113](). Supports periodic saving (`every_epoch`), final saving (`at_end`), and optimizer state persistence (`with_opt`) [fastai/callback/tracker.py:86-88]().
- **`ReduceLROnPlateau`**: Reduces the learning rate by a specified `factor` when a monitored metric plateaus for a given `patience` duration [fastai/callback/tracker.py:115-126]().

Sources:
- `fastai/callback/tracker.py` [fastai/callback/tracker.py:1-126]()
- `nbs/17_callback.tracker.ipynb` [nbs/17_callback.tracker.ipynb:1-1299]()

---

## 2. Model Hooks and Hook Callbacks

Hooks allow inspection and modification of intermediate layer activations and gradients during forward and backward passes.

### Hook and Hooks Classes
The `Hook` class registers a forward or backward PyTorch hook on a specific `nn.Module` [fastai/callback/hook.py:16-41](). It automatically detaches, optionally moves tensors to CPU, and applies a custom `hook_func` [fastai/callback/hook.py:18-28](). It also supports context manager protocols (`__enter__`, `__exit__`) [fastai/callback/hook.py:36-37]().

The `Hooks` container manages a list of `Hook` instances across multiple modules simultaneously, aggregating their `.stored` states [fastai/callback/hook.py:50-72]().

### HookCallback
`HookCallback` is an abstract `Callback` subclass that manages registering and removing hooks around training loops or specific batches [fastai/callback/hook.py:110-141](). Utility functions like `model_sizes`, `num_features_model`, and `layer_info` leverage these hook primitives to perform automated shape inference, dimension tracking, and architectural summaries [fastai/callback/hook.py:79-166]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Layer Activation Inspection"] --> B["Forward Hook Registration"]
        B --> C["Automatic Tensor Detaching & CPU Transfer"]
    end

    subgraph "Code Entity Space"
        D["fastai/callback/hook.py::Hook"] --> E["torch.nn.Module.register_forward_hook"]
        E --> F["fastai/callback/hook.py::Hook.hook_fn"]
        F --> G["fastai/callback/hook.py::Hooks"]
    end

    A ==> D
    B ==> E
    C ==> F
```

Sources:
- `fastai/callback/hook.py` [fastai/callback/hook.py:1-167]()
- `nbs/15_callback.hook.ipynb` [nbs/15_callback.hook.ipynb:1-285]()

---

## 3. Data Augmentation Callbacks (MixUp and CutMix)

Mixup and its variants regularize neural networks by training on convex combinations of pairs of examples and their targets.

### MixHandler Base Class
`MixHandler` provides shared logic for training loops using mix-style data augmentation [fastai/callback/mixup.py:23-54](). It intercepts training events to dynamically adapt loss functions (`self.lf`) when target tensors require label smoothing or linear interpolation (`stack_y`) [fastai/callback/mixup.py:31-54]().

### MixUp
`MixUp` samples blending weights ($\lambda$) from a symmetric Beta distribution (`Beta(alpha, alpha)`) [fastai/callback/mixup.py:56-76](). It shuffles a training batch, computes linear interpolations (`torch.lerp`) between inputs (`xb`, `xb1`) and targets (`yb`, `yb1`), and ensures at least 50% representation of the primary image by taking $\max(\lambda, 1-\lambda)$ [fastai/callback/mixup.py:65-75]().

### CutMix
`CutMix` replaces a randomly selected bounding box region of an input image with a patch cropped from another training example in the shuffled batch [fastai/callback/mixup.py:78-114](). The target interpolation weight ($\lambda$) is dynamically adjusted based on the exact area ratio of the cut bounding box [fastai/callback/mixup.py:93]().

Sources:
- `fastai/callback/mixup.py` [fastai/callback/mixup.py:1-114]()
- `nbs/19_callback.mixup.ipynb` [nbs/19_callback.mixup.ipynb:1-620]()

---

## 4. Data Utility Callbacks

Data callbacks assist in introspection and customized dataloading behaviors during training.

### CollectDataCallback
`CollectDataCallback` is a lightweight testing callback that accumulates every training batch, prediction, and computed loss tensor into an `L` list (`self.data`) after each batch execution [fastai/callback/data.py:14-19]().

### WeightedDL and PartialDL
- **`WeightedDL`**: A custom `TfmdDL` dataloader subclass that samples training indices according to provided weights (`wgts`) using multinomial probability sampling (`np.random.choice`) [fastai/callback/data.py:21-33]().
- **`PartialDL`**: Subsamples a random subset (`partial_n`) of the dataset at each epoch to accelerate exploratory training iterations [fastai/callback/data.py:53-67]().

Sources:
- `fastai/callback/data.py` [fastai/callback/data.py:1-74]()
- `nbs/14a_callback.data.ipynb` [nbs/14a_callback.data.ipynb:1-329]()

---

## 5. The Interpretation API

The Interpretation API provides structured tools for evaluating trained models, identifying failure modes, and visualizing classification results.

### Interpretation Base Class
The `Interpretation` base class binds a trained `Learner`, a target `DataLoader`, precomputed evaluation losses (`losses`), and an optional activation function (`act`) [fastai/interpret.py:26-34]().
- **`__getitem__(self, idxs)`**: Re-runs inference on specific item indices using temporary test dataloaders to fetch inputs, predictions, targets, and decoded outputs [fastai/interpret.py:36-44]().
- **`top_losses(self, k, largest)`**: Identifies the $k$ highest (or lowest) loss indices to highlight model errors [fastai/interpret.py:54-62]().
- **`plot_top_losses(self, k)`**: Visually renders the top prediction errors using fastai's type-dispatched plotting architecture [fastai/interpret.py:69-84]().

### ClassificationInterpretation
`ClassificationInterpretation` extends `Interpretation` with computer vision and tabular classification diagnostic tools [fastai/interpret.py:101-156]().
- **`confusion_matrix(self)`**: Computes and returns a multi-class confusion matrix as a NumPy array [fastai/interpret.py:114-121]().
- **`plot_confusion_matrix(self, normalize, cmap)`**: Plots a formatted matplotlib confusion matrix with optional percentage normalization and text annotations [fastai/interpret.py:123-156]().

```mermaid
graph TD
    subgraph "Interpretation Workflow Space"
        H["Learner Object"] --> I["Interpretation.from_learner"]
        I --> J["Compute Model Predictions & Losses"]
        J --> K["Interpretation.top_losses"]
        K --> L["ClassificationInterpretation.confusion_matrix"]
    end

    subgraph "Code Entity Space"
        M["fastai.learner.Learner"] --> N["fastai.interpret.Interpretation.from_learner"]
        N --> O["fastai.learner.Learner.get_preds"]
        O --> P["fastai.interpret.Interpretation.top_losses"]
        P --> Q["fastai.interpret.ClassificationInterpretation.confusion_matrix"]
    end

    H ==> M
    I ==> N
    J ==> O
    K ==> P
    L ==> Q
```

Sources:
- `fastai/interpret.py` [fastai/interpret.py:1-175]()
- `nbs/20_interpret.ipynb` [nbs/20_interpret.ipynb:1-1007]()

---

