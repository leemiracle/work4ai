<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 10 Tutorial Walkthrough · fetched 2026-11-24 -->

# Tutorial Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/tutorial.rst](docs/source/tutorial/tutorial.rst)
- [tutorial/OpenHydroNet_Tutorial.ipynb](tutorial/OpenHydroNet_Tutorial.ipynb)
- [tutorial/backend.py](tutorial/backend.py)
- [tutorial/configs/finetune-config.yml](tutorial/configs/finetune-config.yml)
- [tutorial/configs/train-config.yml](tutorial/configs/train-config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml](tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0](tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/model_epoch025.pt](tutorial/model-runs/5-basin-example/finetune-camels_13235000/model_epoch025.pt)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_metrics.csv](tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_metrics.csv)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_results.zarr/basin/zarr.json](tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_results.zarr/basin/zarr.json)

</details>



The **Tutorial Walkthrough** provides a comprehensive guide to the interactive learning materials located in the `tutorial/` directory. The primary focus is the `OpenHydroNet_Tutorial.ipynb` notebook, which demonstrates the full lifecycle of training a base hydrological model and performing targeted fine-tuning for specific basins using the **5-basin CAMELS example**.

## Tutorial Overview and Core Concepts

The tutorial is designed to bridge the gap between large-scale pre-trained models and local performance by adapting specific model layers [docs/source/tutorial/tutorial.rst:4-7](). It utilizes a "toy" dataset of 5 training basins to ensure rapid execution in standard environments like Google Colab [docs/source/tutorial/tutorial.rst:42-43]().

### Key Technical Workflows
1.  **Base Model Training**: Training a `mean_embedding_forecast_lstm` on a small subset of basins [docs/source/tutorial/tutorial.rst:24-25]().
2.  **Targeted Fine-Tuning**: Adapting the base model to a specific "ungauged" or out-of-distribution basin by updating only specific modules like `static_attributes_fc` and the `head` [tutorial/configs/finetune-config.yml:52-68]().
3.  **Performance Analysis**: Quantitative evaluation using hydrological metrics (NSE, KGE) and qualitative assessment via hydrographs [docs/source/tutorial/tutorial.rst:33-38]().

## Data Layout and Sample Artifacts

The tutorial relies on a specific data structure and pre-computed artifacts to facilitate the walkthrough.

| Component | Path | Description |
| :--- | :--- | :--- |
| **Sample Data** | `tutorial/Caravan-nc/` | Contains NetCDF files for streamflow and static attributes [tutorial/configs/train-config.yml:57-59](). |
| **Basin Lists** | `tutorial/basin-lists/` | Text files defining training (`5-basin-train.txt`) and test (`8-basin-test.txt`) sets [tutorial/configs/train-config.yml:52-54](). |
| **Model Weights** | `tutorial/model-runs/.../*.pt` | Serialized PyTorch model states (e.g., `model_epoch025.pt`) [tutorial/model-runs/5-basin-example/finetune-camels_13235000/model_epoch025.pt:1-10](). |
| **Inference Results** | `.../test_results.zarr` | Zarr-formatted model predictions and observations [tutorial/backend.py:76-77](). |
| **Metrics** | `.../test_metrics.csv` | Pre-calculated scores for each basin in the test set [tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_metrics.csv:1-10](). |

### Model Run Structure
Each experiment (training or fine-tuning) generates a directory containing:
*   `config.yml`: A snapshot of the configuration used for that run [tutorial/backend.py:108-110]().
*   `test/`: Subdirectory containing results for the latest epoch [tutorial/backend.py:69-71]().
*   `img_log/`: Directory for hydrograph plots and visualizations [tutorial/configs/finetune-config.yml:62]().

## Tutorial Backend Utilities

The `tutorial/backend.py` module provides the logic for navigating model artifacts and visualizing results without exposing the user to the complexities of the core library internals.

### Key Functions
*   `find_model_run_dirs(base_dir)`: Scans the filesystem for directories containing valid `test_results.zarr` files [tutorial/backend.py:46-80]().
*   `load_test_results(run_dir)`: Locates the latest epoch and loads the corresponding Zarr dataset into an `xarray.Dataset` [tutorial/backend.py:218-228]().
*   `plot_train_test_shapefile(...)`: Uses `geopandas` to visualize the spatial distribution of basins used in different stages of the experiment [tutorial/backend.py:176-214]().

### Tutorial System Architecture
The following diagram illustrates how the tutorial backend bridges the notebook environment to the filesystem and the core `googlehydrology` library.

**Tutorial Logic Flow**
```mermaid
graph TD
    subgraph "Notebook Environment"
        NB["OpenHydroNet_Tutorial.ipynb"]
    end

    subgraph "Tutorial Backend (backend.py)"
        FMRD["find_model_run_dirs()"]
        LTR["load_test_results()"]
        PTS["plot_train_test_shapefile()"]
    end

    subgraph "Filesystem (model-runs/)"
        CONF["config.yml"]
        ZARR["test_results.zarr"]
        WEIGHTS["model_epochXXX.pt"]
    end

    subgraph "Core Library Space"
        MET["googlehydrology.evaluation.metrics"]
    end

    NB --> FMRD
    NB --> LTR
    NB --> PTS
    FMRD --> CONF
    LTR --> ZARR
    PTS --> CONF
    LTR -.-> MET
```
**Sources:** [tutorial/backend.py:41-43](), [tutorial/backend.py:46-59](), [tutorial/backend.py:176-181](), [tutorial/backend.py:218-228]().

## Training vs. Fine-Tuning Configuration

The tutorial highlights the difference between a standard training configuration and a fine-tuning configuration.

### Base Training (`train-config.yml`)
*   **Dataset**: `multimet` [tutorial/configs/train-config.yml:48]().
*   **Inputs**: Defines `hindcast_inputs` (HRES, IMERG, CPC) and `forecast_inputs` (HRES, GraphCast) [tutorial/configs/train-config.yml:92-109]().
*   **Model**: `mean_embedding_forecast_lstm` [tutorial/configs/train-config.yml:146]().

### Fine-Tuning (`finetune-config.yml`)
The fine-tuning strategy is defined by the `finetune_modules` list, which determines which layers are unfrozen.
*   **Base Weights**: Specified via `base_run_dir` [tutorial/configs/finetune-config.yml:26]().
*   **Unfrozen Modules**: Typically `static_attributes_fc` (to adapt to local geography) and `head` (to adapt to local streamflow magnitude) [tutorial/configs/finetune-config.yml:60-68]().
*   **Frozen Modules**: LSTMs and input embeddings are kept frozen to retain general hydrological knowledge [tutorial/configs/finetune-config.yml:69-82]().

### Data Flow: Training to Fine-Tuning
This diagram shows the transition from a broad base model to a specialized local model.

**Model Specialization Pipeline**
```mermaid
graph LR
    subgraph "Base Training Stage"
        BC["train-config.yml"] --> BT["BaseTrainer"]
        DB["5-basin-train.txt"] --> BT
        BT --> BW["Base Weights (.pt)"]
    end

    subgraph "Fine-Tuning Stage"
        BW --> FT["Finetune Run"]
        FC["finetune-config.yml"] --> FT
        TB["FINETUNE_BASIN.txt"] --> FT
        FT --> FW["Finetuned Weights (.pt)"]
    end

    subgraph "Freezing Logic"
        FT -- "Update" --> SAFC["static_attributes_fc"]
        FT -- "Update" --> HEAD["head"]
        FT -- "Freeze" --> LSTM["hindcast_lstm / forecast_lstm"]
    end
```
**Sources:** [tutorial/configs/train-config.yml:52-54](), [tutorial/configs/finetune-config.yml:26-33](), [tutorial/configs/finetune-config.yml:41-42](), [tutorial/configs/finetune-config.yml:60-68]().

## Evaluation and Metrics

The tutorial concludes with a comparison of the base model vs. the fine-tuned model on the target basin.

1.  **Metric Calculation**: The backend uses `googlehydrology.evaluation.metrics` to calculate scores like NSE and KGE from the `test_results.zarr` [tutorial/backend.py:41-43]().
2.  **Lead-Time Analysis**: Visualizes how performance degrades as the forecast lead time increases from 0 to 7 days [tutorial/configs/train-config.yml:161]().
3.  **Static Attribute Context**: The notebook compares the target basin's area against the training distribution to explain why the `static_attributes_fc` layer was targeted for fine-tuning [tutorial/OpenHydroNet_Tutorial.ipynb:34]().

**Sources:** [tutorial/backend.py:41-43](), [tutorial/configs/train-config.yml:161](), [tutorial/OpenHydroNet_Tutorial.ipynb:34]().

---

