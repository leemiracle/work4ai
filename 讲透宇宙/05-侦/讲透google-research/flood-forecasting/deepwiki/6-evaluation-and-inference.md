<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 6 Evaluation and Inference · fetched 2026-11-24 -->

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.evaluation.rst](docs/source/api/googlehydrology.evaluation.rst)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)

</details>



The evaluation subsystem in OpenHydroNet is responsible for running trained models in inference mode, calculating hydrological performance metrics, and generating visualizations. It is designed to handle large-scale multi-basin datasets, ensuring that predictions are temporally aligned and stored in efficient formats for post-processing.

### System Overview and Code Entities

The evaluation process is orchestrated by "Tester" classes which manage the transition from PyTorch tensors to scientifically relevant `xarray` datasets.

**Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Inference Logic"
        A["run.py (eval_run)"] --> B["get_tester()"]
        B --> C["BaseTester.evaluate()"]
    end

    subgraph "Core Components"
        C --> D["MultimetDataLoader"]
        C --> E["BaseModel (eval mode)"]
        C --> F["Metrics Dispatcher"]
    end

    subgraph "Output Space"
        F --> G["test_metrics.csv"]
        E --> H["test_results.zarr"]
        G --> I["Plots/Visualizations"]
    end

    style A stroke-dasharray: 5 5
```
**Sources:** [googlehydrology/evaluation/tester.py:60-76](), [googlehydrology/run.py:195-215]()

### Tester Classes and Inference Loop

Evaluation is centered around the `BaseTester` class and its specialized derivatives. The `evaluate()` method executes the inference loop, which iterates through basins, collects model outputs, and performs temporal alignment [googlehydrology/evaluation/tester.py:180-202]().

*   **`RegressionTester`**: Used for standard point-prediction models. It organizes outputs into `xarray` variables for observations and simulations [googlehydrology/evaluation/tester.py:448-450]().
*   **`UncertaintyTester`**: Handles probabilistic models (e.g., CMAL or MC-Dropout). It manages sample reduction strategies like `MEAN` or `MEDIAN` and stores uncertainty bounds [googlehydrology/evaluation/tester.py:530-550]().

For a deep dive into the inference loop, basin-wise iteration using `itertools.groupby`, and Zarr storage, see **[BaseTester, RegressionTester, and UncertaintyTester](#6.1)**.

**Sources:** [googlehydrology/evaluation/tester.py:60-65](), [googlehydrology/evaluation/tester.py:448-450](), [googlehydrology/evaluation/tester.py:530-550]()

### Hydrological Metrics

The system includes a comprehensive suite of metrics implemented in `evaluation/metrics.py`. These metrics are calculated via the `calculate_metrics` dispatcher, which masks `NaN` values to ensure valid comparisons across different lead times and basins [googlehydrology/evaluation/metrics.py:40-43]().

| Metric Category | Key Metrics |
|:---|:---|
| **Overall Agreement** | NSE, KGE, RMSE, Pearson-r |
| **Bias Components** | Alpha-NSE, Beta-NSE, Beta-KGE |
| **Flow Dynamics** | FHV (High Vol), FMS (Slope), FLV (Low Vol) |
| **Peak Analysis** | Peak-Timing, Missed-Peaks, Peak-MAPE |

For mathematical definitions and the behavior of the metrics dispatcher, see **[Hydrological Metrics](#6.2)**.

**Sources:** [googlehydrology/evaluation/metrics.py:30-60](), [googlehydrology/evaluation/tester.py:40-43]()

### Result Visualization and Analysis

Once inference is complete, the results are visualized using utilities in `evaluation/plots.py` and tutorial-specific backends. These tools allow developers to inspect model performance qualitatively through hydrographs and quantitatively through lead-time analysis.

**Entity Association: Evaluation to Visualization**
```mermaid
graph LR
    subgraph "Code Entity Space"
        T["tester.py"] -- "saves" --> Z["test_results.zarr"]
        T -- "saves" --> CSV["test_metrics.csv"]
        P["plots.py"] -- "reads" --> Z
        B["backend.py (tutorial)"] -- "aggregates" --> CSV
    end

    subgraph "Visual Output"
        P --> H["Hydrographs"]
        B --> LT["Lead-time Performance"]
        B --> MAP["Spatial Performance Map"]
    end
```
**Sources:** [googlehydrology/evaluation/plots.py:10-30](), [googlehydrology/evaluation/tester.py:315-330]()

The visualization suite supports:
*   **Hydrograph Plotting**: Plotting observed vs. simulated discharge with optional uncertainty bands [googlehydrology/evaluation/plots.py:50-80]().
*   **Performance Decay**: Plotting metrics (like NSE) as a function of forecast lead time to identify model horizon limits.
*   **Spatial Analysis**: Mapping metrics across basins using shapefiles.

For details on generating these figures and using the tutorial backend utilities, see **[Result Visualization and Plots](#6.3)**.

**Sources:** [googlehydrology/evaluation/tester.py:39-43](), [googlehydrology/evaluation/plots.py:1-100]()

---

