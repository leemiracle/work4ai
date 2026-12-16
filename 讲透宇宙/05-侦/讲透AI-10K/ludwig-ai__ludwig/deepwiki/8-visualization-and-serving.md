<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 8 Visualization and Serving · fetched 2026-11-19 -->

# Visualization and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/serve.py](ludwig/serve.py)
- [ludwig/utils/visualization_utils.py](ludwig/utils/visualization_utils.py)
- [ludwig/visualize.py](ludwig/visualize.py)
- [tests/integration_tests/test_server.py](tests/integration_tests/test_server.py)
- [tests/integration_tests/test_visualization.py](tests/integration_tests/test_visualization.py)
- [tests/integration_tests/test_visualization_api.py](tests/integration_tests/test_visualization_api.py)

</details>



This page documents Ludwig's visualization and serving capabilities. Visualization tools help analyze model performance and results through various graphical representations, while the serving system enables deploying trained Ludwig models as REST APIs. For information about model deployment strategies beyond serving, see [Deployment Strategies](#10.3).

## 1. Visualization System

Ludwig provides a comprehensive suite of visualization tools to help evaluate, compare, and analyze model performance. These visualizations can be accessed via both programmatic API calls and command-line interfaces.

```mermaid
flowchart TD
    subgraph "Visualization Input Sources"
        TrainStats["Training Statistics"]
        TestStats["Test Statistics"]
        Predictions["Model Predictions"]
        Probabilities["Prediction Probabilities"]
        GroundTruth["Ground Truth Data"]
    end

    subgraph "Visualization Functions"
        Learning["learning_curves()"]
        ComparePerf["compare_performance()"]
        CompareClass["compare_classifiers_*()"]
        Confidence["confidence_thresholding_*()"]
        ROC["roc_curves()"]
        PrecRecall["precision_recall_curves()"]
        Calibration["calibration_plot()"]
    end

    subgraph "Output"
        Plots["Saved Plot Files\n(PNG/PDF)"]
    end

    TrainStats --> Learning
    TestStats --> ComparePerf
    TestStats --> CompareClass
    
    Predictions --> CompareClass
    Probabilities --> Confidence
    Probabilities --> ROC
    Probabilities --> PrecRecall
    Probabilities --> Calibration
    
    GroundTruth --> CompareClass
    GroundTruth --> Confidence
    GroundTruth --> ROC
    GroundTruth --> PrecRecall
    
    Learning --> Plots
    ComparePerf --> Plots
    CompareClass --> Plots
    Confidence --> Plots
    ROC --> Plots
    PrecRecall --> Plots
    Calibration --> Plots
```

Sources: [ludwig/visualize.py:52-53](), [ludwig/visualize.py:371-373](), [ludwig/visualize.py:421-428]()

### 1.1 Visualization Types

Ludwig offers various visualization types, each addressing specific analysis needs:

| Visualization Type | Purpose | Key Function |
|-------------------|---------|--------------|
| Learning Curves | Shows training and validation metrics over time | `learning_curves()` |
| Performance Comparison | Compares models based on evaluation metrics | `compare_performance()` |
| Classifier Comparison | Compares classifier performance | `compare_classifiers_performance_from_prob()` |
| Confidence Thresholding | Shows performance at different confidence thresholds | `confidence_thresholding()` |
| ROC Curves | Receiver Operating Characteristic curves | `roc_curves()` |
| Precision-Recall Curves | Precision vs recall curves | `precision_recall_curves()` |
| Calibration Plots | Visualizes model calibration | `calibration_plot()` |

Sources: [ludwig/visualize.py:371-373](), [ludwig/visualize.py:355-356](), [ludwig/visualize.py:421-428]()

### 1.2 Visualization Workflow

The visualization system follows a consistent workflow pattern:

```mermaid
flowchart LR
    subgraph "Input Data Processing"
        LoadData["load_data_for_viz()"]
        ExtractGT["_extract_ground_truth_values()"]
        PrepareData["_get_cols_from_predictions()"]
    end

    subgraph "Visualization Creation"
        VisualizeFn["visualization_function()"]
        PlottingUtils["visualization_utils"]
    end

    subgraph "Output"
        SaveFig["plt.savefig()"]
        ShowFig["plt.show()"]
    end

    LoadData --> VisualizeFn
    ExtractGT --> VisualizeFn
    PrepareData --> VisualizeFn
    
    VisualizeFn --> PlottingUtils
    PlottingUtils --> SaveFig
    PlottingUtils --> ShowFig
```

Sources: [ludwig/visualize.py:128-139](), [ludwig/visualize.py:244-296](), [ludwig/utils/visualization_utils.py:122-126]()

### 1.3 Using the Visualization API

The visualization system can be accessed through Ludwig's programmatic API:

```python
from ludwig.visualize import learning_curves, compare_performance

# Generate learning curves for a model
learning_curves(
    train_stats_per_model,
    output_feature_name='output_feature',
    output_directory='results',
    file_format='png'
)

# Compare performance of multiple models
compare_performance(
    test_stats_per_model,
    output_feature_name='output_feature',
    model_names=['Model1', 'Model2'],
    output_directory='results'
)
```

All visualization functions follow a similar pattern where they accept data to visualize, options to configure the visualization, and output parameters.

Sources: [ludwig/visualize.py:371-373](), [ludwig/visualize.py:355-356]()

### 1.4 Command-Line Interface

Visualizations can also be generated through the command-line interface:

```bash
ludwig visualize --visualization learning_curves \
    --training_statistics results/training_statistics.json \
    --output_directory results

ludwig visualize --visualization compare_performance \
    --test_statistics results/model1/test_statistics.json results/model2/test_statistics.json \
    --model_names Model1 Model2 \
    --output_directory results
```

Each visualization type has its own CLI function that handles parsing command-line arguments and delegating to the core visualization function.

Sources: [ludwig/visualize.py:358-370](), [ludwig/visualize.py:341-356]()

## 2. Serving System

Ludwig provides a serving system to deploy trained models as REST APIs, enabling real-time inference in production environments.

```mermaid
flowchart TD
    subgraph "Serving Components"
        LoadModel["LudwigModel.load()"]
        FastAPI["FastAPI App"]
        PredictRoute["/predict endpoint"]
        BatchRoute["/batch_predict endpoint"]
        HealthRoute["/ (health check)"]
    end

    subgraph "Request Processing"
        ParseForm["convert_input()"]
        ConvertBatch["convert_batch_input()"]
        FileHandling["_write_file(), _read_image_buffer()"]
    end

    subgraph "Model Inference"
        Predict["model.predict()"]
        FormatResponse["to_dict()"]
    end

    LoadModel --> FastAPI
    FastAPI --> PredictRoute
    FastAPI --> BatchRoute
    FastAPI --> HealthRoute
    
    PredictRoute --> ParseForm
    BatchRoute --> ConvertBatch
    
    ParseForm --> FileHandling
    ConvertBatch --> FileHandling
    
    ParseForm --> Predict
    ConvertBatch --> Predict
    
    Predict --> FormatResponse
    FormatResponse --> PredictRoute
    FormatResponse --> BatchRoute
```

Sources: [ludwig/serve.py:59-127](), [ludwig/serve.py:186-208]()

### 2.1 API Endpoints

The serving system provides three main endpoints:

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/` | GET | Health check | JSON message confirming server is running |
| `/predict` | POST | Single instance prediction | JSON with predictions for one input |
| `/batch_predict` | POST | Batch prediction | JSON with predictions for multiple inputs |

Sources: [ludwig/serve.py:66-68](), [ludwig/serve.py:70-98](), [ludwig/serve.py:100-126]()

### 2.2 Request and Response Formats

#### Single Prediction Request

For `/predict` endpoint, requests should be sent as form data with each input feature as a field:

- Text features: Send as plain text
- Image features: Send as file uploads
- Audio features: Send as file uploads
- Other features: Send as appropriate serialized values

The response is a JSON object containing prediction results for each output feature, including predictions, probabilities, and other relevant values.

#### Batch Prediction Request

For `/batch_predict` endpoint, requests should include:
- A `dataset` field with a JSON structure containing `data`, `columns`, and optionally `index`
- Any file references in the data should be uploaded as part of the form

The response is a JSON object in a split-oriented format with `columns`, `data`, and `index` fields.

Sources: [ludwig/serve.py:70-98](), [ludwig/serve.py:100-126](), [ludwig/serve.py:148-161](), [ludwig/serve.py:165-182]()

### 2.3 Starting the Server

Ludwig provides a command-line interface to start the serving system:

```bash
ludwig serve --model_path /path/to/model --host 0.0.0.0 --port 8000
```

Key parameters:
- `--model_path`: Path to the saved model directory
- `--host`: Host address (default: 0.0.0.0)
- `--port`: Port number (default: 8000)
- `--allowed_origins`: Optional list of origins for CORS

Sources: [ludwig/serve.py:186-208](), [ludwig/serve.py:211-264]()

### 2.4 Handling File Uploads

The serving system can handle file uploads for features like images and audio:

```mermaid
flowchart TD
    Request["Client Request with Files"]
    ParseForm["convert_input()"]
    CheckType{"Is Audio\nFeature?"}
    WriteFile["_write_file()"]
    ReadBuffer["_read_image_buffer()"]
    ModelInput["Prepared Model Input"]
    
    Request --> ParseForm
    ParseForm --> CheckType
    
    CheckType -->|Yes| WriteFile
    CheckType -->|No| ReadBuffer
    
    WriteFile --> ModelInput
    ReadBuffer --> ModelInput
```

For audio features, uploaded files are saved to temporary files and their paths are passed to the model. For image features, files are read directly into memory as tensors.

Sources: [ludwig/serve.py:130-146](), [ludwig/serve.py:148-161](), [ludwig/serve.py:165-182]()

## 3. Integration Examples

### 3.1 Training, Visualizing, and Serving a Model

A typical workflow combining training, visualization, and serving:

```mermaid
flowchart LR
    subgraph "Training"
        Train["Train Model"]
        Evaluate["Evaluate Model"]
    end
    
    subgraph "Analysis"
        Visualize["Generate Visualizations"]
        Refine["Refine Model"]
    end
    
    subgraph "Deployment"
        Serve["Deploy Model with Serving API"]
        Monitor["Monitor & Maintain"]
    end
    
    Train --> Evaluate
    Evaluate --> Visualize
    Visualize --> Refine
    Refine -.-> Train
    Evaluate --> Serve
    Serve --> Monitor
```

1. Train a model using Ludwig's API or CLI
2. Evaluate the model to generate predictions and statistics
3. Use visualization tools to analyze model performance
4. Refine the model based on insights (optional)
5. Deploy the model using the serving system
6. Monitor the deployed model and update as needed

Sources: [ludwig/visualize.py:358-370](), [ludwig/serve.py:186-208]()

### 3.2 Common Use Cases

1. **Model Comparison**: Train multiple models with different configurations, use `compare_performance()` to compare them, and deploy the best model using the serving system.

2. **Confidence Threshold Tuning**: Use confidence thresholding visualizations to determine optimal confidence thresholds, then apply these thresholds in your application that calls the served model.

3. **Model Monitoring**: Periodically collect predictions from the deployed model, compare them with ground truth using visualization tools, and retrain if performance degrades.

4. **Ensemble Deployment**: Deploy multiple models using separate serving instances and implement an ensemble strategy in your application that calls these services.

Sources: [ludwig/visualize.py:421-428](), [ludwig/visualize.py:739-747]()

## 4. Implementation Details

### 4.1 Visualization System Implementation

The visualization system is implemented across two main files:
- `ludwig/visualize.py`: Contains the high-level API and CLI functions
- `ludwig/utils/visualization_utils.py`: Contains the actual plotting functions

The system follows a layered architecture:
1. CLI functions parse arguments and prepare data
2. Core visualization functions process the data and call plotting functions
3. Plotting functions create and save/display visualizations using matplotlib and seaborn

Sources: [ludwig/visualize.py:16-53](), [ludwig/utils/visualization_utils.py:16-52]()

### 4.2 Serving System Implementation

The serving system is implemented in `ludwig/serve.py` using FastAPI. Key components:

1. **Server Creation**: The `server()` function creates a FastAPI application with the necessary endpoints
2. **Request Handling**: Functions to parse and validate requests, handle file uploads, and format responses
3. **Model Integration**: Code to load models and run predictions
4. **CLI Interface**: A command-line interface to start the server

The system ensures proper handling of different input types, including file uploads for images and audio.

Sources: [ludwig/serve.py:59-127](), [ludwig/serve.py:186-208](), [ludwig/serve.py:211-264]()

## 5. Best Practices

### 5.1 Visualization Best Practices

1. **Targeted Analysis**: Choose the most appropriate visualization type for your analysis goals
2. **Consistent Comparison**: When comparing models, ensure they're evaluated on the same test set
3. **Output Management**: Save visualizations to a dedicated directory with descriptive filenames
4. **Resource Considerations**: For large datasets, consider creating visualizations on a subset of the data

### 5.2 Serving Best Practices

1. **Resource Allocation**: Ensure sufficient CPU/GPU resources for your expected load
2. **Security Considerations**: Set up appropriate authentication and CORS policies
3. **Error Handling**: Implement monitoring and error handling in your client applications
4. **Scalability**: Consider using container orchestration for horizontal scaling
5. **Input Validation**: Validate inputs on the client side to reduce unnecessary network traffic

Sources: [ludwig/serve.py:59-127](), [ludwig/serve.py:211-264]()

## 6. Limitations and Considerations

### 6.1 Visualization Limitations

1. **Memory Usage**: Generating visualizations for large datasets can be memory-intensive
2. **Performance**: Some visualizations may be slow to generate for complex models or large datasets
3. **Dependencies**: Visualization requires additional dependencies (`matplotlib`, `seaborn`, etc.)

### 6.2 Serving Limitations

1. **Stateless Operation**: The serving system is stateless and doesn't support session-based interactions
2. **File Handling**: Temporary files are created for certain input types, which can impact performance
3. **Scalability**: The built-in server is suitable for moderate loads but may need additional infrastructure for high-traffic scenarios
4. **Dependencies**: Serving requires additional dependencies (`fastapi`, `uvicorn`, etc.)

Sources: [ludwig/serve.py:37-52](), [ludwig/utils/visualization_utils.py:31-52]()

---

