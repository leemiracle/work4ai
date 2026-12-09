<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 5 ML Framework Integration · fetched 2026-11-28 -->

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/binding/click_bind.py](clearml/binding/click_bind.py)
- [clearml/binding/fire_bind.py](clearml/binding/fire_bind.py)
- [clearml/binding/frameworks/__init__.py](clearml/binding/frameworks/__init__.py)
- [clearml/binding/frameworks/catboost_bind.py](clearml/binding/frameworks/catboost_bind.py)
- [clearml/binding/frameworks/fastai_bind.py](clearml/binding/frameworks/fastai_bind.py)
- [clearml/binding/frameworks/lightgbm_bind.py](clearml/binding/frameworks/lightgbm_bind.py)
- [clearml/binding/frameworks/pytorch_bind.py](clearml/binding/frameworks/pytorch_bind.py)
- [clearml/binding/frameworks/tensorflow_bind.py](clearml/binding/frameworks/tensorflow_bind.py)
- [clearml/binding/frameworks/xgboost_bind.py](clearml/binding/frameworks/xgboost_bind.py)
- [clearml/binding/gradio_bind.py](clearml/binding/gradio_bind.py)
- [clearml/binding/hydra_bind.py](clearml/binding/hydra_bind.py)
- [clearml/binding/joblib_bind.py](clearml/binding/joblib_bind.py)
- [clearml/binding/matplotlib_bind.py](clearml/binding/matplotlib_bind.py)
- [clearml/utilities/networking.py](clearml/utilities/networking.py)
- [clearml/utilities/plotlympl/mplexporter/exporter.py](clearml/utilities/plotlympl/mplexporter/exporter.py)
- [clearml/utilities/plotlympl/mpltools.py](clearml/utilities/plotlympl/mpltools.py)
- [clearml/utilities/plotlympl/renderer.py](clearml/utilities/plotlympl/renderer.py)

</details>



ClearML integrates with a wide variety of machine learning frameworks to provide automatic experiment tracking, model logging, and parameter capturing. This is achieved through a sophisticated system of **import hooks** and **monkey-patching** that intercepts framework-specific calls without requiring users to modify their original training code.

For information about storage backends used for model artifacts, see [Storage System](#4).

## Core Architecture: The Patching Mechanism

ClearML uses a non-intrusive monkey-patching approach to intercept framework operations. The central utility for this is `_patched_call`, which wraps original framework functions while maintaining a recursion guard to prevent infinite loops during tracking.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserCode["User Code calls framework save/load"]
        AutoTrack["ClearML automatically tracks model"]
    end

    subgraph "Code Entity Space"
        FrameworkFn["Original Framework Function\n(e.g. torch.save)"]
        PatchedCall["_patched_call()\n[clearml/binding/frameworks/__init__.py]"]
        RecursionGuard["_recursion_guard\n[clearml/binding/frameworks/__init__.py]"]
        WeightsHandler["WeightsFileHandler\n[clearml/binding/frameworks/__init__.py]"]
        FrameworkBinding["Framework Binding Implementation\n(e.g. PatchPyTorchModelIO._save)"]
    end

    UserCode --> PatchedCall
    PatchedCall --> RecursionGuard
    RecursionGuard -- "First Entry" --> FrameworkBinding
    RecursionGuard -- "Recursive Call" --> FrameworkFn
    FrameworkBinding --> FrameworkFn
    FrameworkBinding --> WeightsHandler
    WeightsHandler --> AutoTrack
```

Sources: [clearml/binding/frameworks/__init__.py:21-43](), [clearml/binding/frameworks/__init__.py:58-65]()

## WeightsFileHandler

The `WeightsFileHandler` class is the primary interface between framework-specific bindings and ClearML's model management system. It handles the creation of `OutputModel` objects during saves and the restoration of `InputModel` files during loads.

*   **Pre/Post Callbacks**: Allows users to inject custom logic before or after a model is saved or loaded using `add_pre_callback` and `add_post_callback`.
*   **Model Information**: Encapsulates metadata in the `ModelInfo` class, including framework type, local paths, and task associations.

Sources: [clearml/binding/frameworks/__init__.py:76-103](), [clearml/binding/frameworks/__init__.py:125-171]()

## Framework Specific Bindings

ClearML provides specialized bindings for various frameworks, each handling unique aspects of that framework's execution model.

### 1. Deep Learning Frameworks
*   **PyTorch**: Intercepts `torch.save`, `torch.load`, and specialized runners like `mmcv` or `pytorch-lightning`. For details, see [PyTorch Integration](#5.1).
*   **TensorFlow/Keras**: Managed by `TensorflowBinding`. It captures Keras model saves, HParams, and redirects TensorBoard events to ClearML scalars. For details, see [TensorFlow Integration](#5.2).

Sources: [clearml/binding/frameworks/pytorch_bind.py:20-40](), [clearml/binding/frameworks/tensorflow_bind.py:36-58]()

### 2. Gradient Boosting & Scikit-Learn
*   **XGBoost/LightGBM/CatBoost**: Patches the `train` and `Booster.save_model` methods. It also injects a custom `ClearMLCallback` to report evaluation metrics during training iterations.
*   **Scikit-Learn**: Primarily tracked via `PatchedJoblib`, which intercepts `joblib.dump` and `joblib.load` to identify and log Scikit-Learn estimators.

Sources: [clearml/binding/frameworks/xgboost_bind.py:16-56](), [clearml/binding/joblib_bind.py:20-55]()

### 3. Argument & UI Frameworks
*   **Hydra/Click/Fire**: These bindings capture command-line arguments and configuration objects (like `OmegaConf`), mapping them to the Task's hyperparameter sections.
*   **Gradio**: The `PatchGradio` binding automatically handles external endpoint registration and root path configuration when running Gradio apps remotely.
*   **Matplotlib**: `PatchedMatplotlib` intercepts `plt.show()` and `figure.savefig()` to convert plots into interactive Plotly charts or static images in the ClearML UI.

Sources: [clearml/binding/hydra_bind.py:13-50](), [clearml/binding/click_bind.py:17-42](), [clearml/binding/fire_bind.py:37-80](), [clearml/binding/gradio_bind.py:12-62](), [clearml/binding/matplotlib_bind.py:20-113]()

## Framework Initialization Logic

When `Task.init()` is called, ClearML uses `PostImportHookPatching` to delay patching until the specific framework is actually imported by the user script. This ensures that ClearML does not introduce unnecessary overhead or dependencies.

```mermaid
flowchart LR
    subgraph "System Names"
        TaskInit["Task.init()"]
        ImportHook["Import Hook Registry"]
        FrameworkLoad["Framework Imported\n(e.g. import torch)"]
    end

    subgraph "Code Entities"
        PostImportHook["PostImportHookPatching\n[clearml/binding/import_bind.py]"]
        UpdateTask["update_current_task()\n(Framework Specific)"]
    end

    TaskInit --> PostImportHook
    PostImportHook --> ImportHook
    FrameworkLoad --> ImportHook
    ImportHook --> UpdateTask
```

Sources: [clearml/binding/frameworks/pytorch_bind.py:29-40](), [clearml/binding/frameworks/tensorflow_bind.py:38-58](), [clearml/binding/gradio_bind.py:41-49]()

## Child Pages

For deep technical details on specific framework implementations, refer to the following sub-pages:

*   [PyTorch Integration](#5.1) — Explains `pytorch_bind`, model save/load interception, and distributed training support.
*   [TensorFlow Integration](#5.2) — Covers `TensorflowBinding`, Keras callbacks, and TensorBoard-to-ClearML scalar conversion.
*   [Other Frameworks](#5.3) — Documentation for XGBoost, LightGBM, CatBoost, Scikit-learn (via Joblib), Hydra, Click, Fire, and Gradio.

---

