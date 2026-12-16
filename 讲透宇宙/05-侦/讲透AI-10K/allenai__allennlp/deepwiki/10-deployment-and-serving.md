<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/allennlp · page 10 Deployment and Serving · fetched 2026-11-19 -->

# Deployment and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [allennlp/interpret/attackers/__init__.py](allennlp/interpret/attackers/__init__.py)
- [allennlp/interpret/attackers/attacker.py](allennlp/interpret/attackers/attacker.py)
- [allennlp/interpret/attackers/hotflip.py](allennlp/interpret/attackers/hotflip.py)
- [allennlp/interpret/attackers/input_reduction.py](allennlp/interpret/attackers/input_reduction.py)
- [allennlp/interpret/attackers/utils.py](allennlp/interpret/attackers/utils.py)
- [allennlp/interpret/saliency_interpreters/__init__.py](allennlp/interpret/saliency_interpreters/__init__.py)
- [allennlp/interpret/saliency_interpreters/integrated_gradient.py](allennlp/interpret/saliency_interpreters/integrated_gradient.py)
- [allennlp/interpret/saliency_interpreters/saliency_interpreter.py](allennlp/interpret/saliency_interpreters/saliency_interpreter.py)
- [allennlp/interpret/saliency_interpreters/simple_gradient.py](allennlp/interpret/saliency_interpreters/simple_gradient.py)
- [allennlp/interpret/saliency_interpreters/smooth_gradient.py](allennlp/interpret/saliency_interpreters/smooth_gradient.py)
- [allennlp/models/archival.py](allennlp/models/archival.py)
- [allennlp/predictors/predictor.py](allennlp/predictors/predictor.py)
- [tests/models/archival_test.py](tests/models/archival_test.py)

</details>



This document explains how to deploy and serve AllenNLP models for inference. It covers the model archiving system, loading archived models, using predictors for inference, and techniques for model interpretation. For information about training models, see [Training System](#3).

## Model Archiving and Deployment Flow

AllenNLP provides a robust system for archiving trained models and deploying them for inference. The workflow consists of three main steps: archiving a trained model, loading the archived model, and serving predictions through a predictor.

```mermaid
flowchart LR
    A["Trained Model\nin serialization_dir"] --> B["archive_model()"]
    B --> C["model.tar.gz"]
    C --> D["load_archive()"]
    D --> E["Archive Object"]
    E --> F["Predictor.from_archive()"]
    F --> G["Predictor Instance"]
    G --> H["predict_json()\nor predict_batch_json()"]
    H --> I["Predictions"]
    
    subgraph "Archiving"
    A
    B
    C
    end
    
    subgraph "Loading"
    D
    E
    end
    
    subgraph "Serving"
    F
    G
    H
    I
    end
```

Sources: [allennlp/models/archival.py:112-181](), [allennlp/models/archival.py:184-256](), [allennlp/predictors/predictor.py:315-372](), [allennlp/predictors/predictor.py:373-414]()

## Model Archiving

After training a model, you can archive it for deployment using the `archive_model` function. This creates a compressed `.tar.gz` file containing the model weights, configuration, vocabulary, and optionally other files.

### Archive Structure

```mermaid
flowchart TD
    A["model.tar.gz"] --> B["config.json"]
    A --> C["weights.th"]
    A --> D["vocabulary/"]
    A --> E["meta.json"]
    A --> F["additional files\n(optional)"]
    
    B["config.json"] --> G["model configuration"]
    B --> H["dataset_reader configuration"]
    B --> I["trainer configuration"]
    
    D["vocabulary/"] --> J["tokens.txt"]
    D --> K["non_padded_namespaces.txt"]
    D --> L["other vocabulary files"]
```

Sources: [allennlp/models/archival.py:93-181]()

### Creating an Archive

To archive a model, use the `archive_model` function:

```python
from allennlp.models.archival import archive_model

archive_path = archive_model(
    serialization_dir="path/to/serialization_dir",
    weights="best.th",  # Optional, default is "best.th"
    archive_path=None,  # Optional, default is model.tar.gz in serialization_dir
    include_in_archive=["metrics_epoch_*.json"]  # Optional additional files to include
)
```

The `archive_model` function verifies that the necessary files exist, then creates a compressed archive containing:
- Model configuration (`config.json`)
- Model weights (`weights.th`)
- Vocabulary directory
- Metadata file (`meta.json`) if it exists
- Any additional files specified in `include_in_archive`

Sources: [allennlp/models/archival.py:112-181](), [tests/models/archival_test.py:152-175]()

## Loading Archived Models

To load an archived model, use the `load_archive` function:

```python
from allennlp.models.archival import load_archive

archive = load_archive(
    archive_file="path/to/model.tar.gz",
    cuda_device=0,  # Use -1 for CPU
    overrides="",   # Optional JSON overrides
    weights_file=None  # Optional path to alternative weights
)

# Access components
model = archive.model
config = archive.config
dataset_reader = archive.dataset_reader
validation_dataset_reader = archive.validation_dataset_reader
```

The `load_archive` function returns an `Archive` object containing the model, config, dataset readers, and metadata. The function can apply JSON overrides to modify the configuration during loading.

Sources: [allennlp/models/archival.py:184-256](), [tests/models/archival_test.py:73-101]()

### Version Compatibility

AllenNLP checks version compatibility when loading an archived model. It issues warnings if:
- The model was trained on a newer version of AllenNLP
- The major version of AllenNLP differs from the version used to train the model

Sources: [allennlp/models/archival.py:310-337](), [tests/models/archival_test.py:42-49]()

## Serving Models with Predictors

After loading an archive, you typically want to use the model for inference. AllenNLP provides the `Predictor` class for this purpose.

### Prediction Flow

```mermaid
flowchart LR
    A["JSON Input"] --> B["Predictor.predict_json()"]
    B --> C["_json_to_instance()"]
    C --> D["Instance"]
    D --> E["Model.forward_on_instance()"]
    E --> F["Output Dict"]
    F --> G["sanitize()"]
    G --> H["JSON Output"]
    
    I["Multiple JSON\nInputs"] --> J["Predictor.predict_batch_json()"]
    J --> K["_batch_json_to_instances()"]
    K --> L["List of Instances"]
    L --> M["Model.forward_on_instances()"]
    M --> N["List of Output Dicts"]
    N --> O["sanitize()"]
    O --> P["JSON Outputs"]
```

Sources: [allennlp/predictors/predictor.py:53-64](), [allennlp/predictors/predictor.py:290-312]()

### Creating a Predictor

The simplest way to create a predictor is using the `from_path` class method:

```python
from allennlp.predictors import Predictor

predictor = Predictor.from_path(
    archive_path="path/to/model.tar.gz",
    predictor_name=None,  # Optional, determined from model by default
    cuda_device=0,        # Use -1 for CPU
    dataset_reader_to_load="validation",  # or "train"
    frozen=True,  # If True, calls model.eval()
    overrides=""   # Optional JSON overrides
)
```

Alternatively, if you already have an archive, use the `from_archive` method:

```python
predictor = Predictor.from_archive(
    archive=archive,
    predictor_name=None,
    dataset_reader_to_load="validation",
    frozen=True,
    extra_args=None  # Optional additional args for predictor's __init__
)
```

Sources: [allennlp/predictors/predictor.py:315-414]()

### Making Predictions

To make predictions on a single input:

```python
result = predictor.predict_json({"sentence": "The quick brown fox jumps over the lazy dog"})
```

For batch predictions:

```python
results = predictor.predict_batch_json([
    {"sentence": "The quick brown fox jumps over the lazy dog"},
    {"sentence": "AllenNLP is a great library"}
])
```

The `predict_json` and `predict_batch_json` methods:
1. Convert JSON input to instances using `_json_to_instance` or `_batch_json_to_instances`
2. Apply token indexers to the instances
3. Pass the instances to the model
4. Sanitize the model outputs to ensure they're JSON serializable
5. Return the results

Sources: [allennlp/predictors/predictor.py:53-64](), [allennlp/predictors/predictor.py:261-264](), [allennlp/predictors/predictor.py:290-312]()

### Custom Predictors

To create a custom predictor, you need to:
1. Subclass `Predictor`
2. Implement the `_json_to_instance` method

```python
from allennlp.predictors import Predictor
from allennlp.data import Instance
from allennlp.common.util import JsonDict

@Predictor.register("my-predictor")
class MyPredictor(Predictor):
    def _json_to_instance(self, json_dict: JsonDict) -> Instance:
        # Convert JSON input to an Instance
        text = json_dict["text"]
        instance = self._dataset_reader.text_to_instance(text)
        return instance
```

Sources: [allennlp/predictors/predictor.py:25-30](), [allennlp/predictors/predictor.py:282-288]()

## Model Interpretation

AllenNLP provides tools for interpreting model predictions, which can be useful for deployed models. These tools include gradient-based saliency methods and adversarial attack methods.

### Saliency Interpreters

Saliency interpreters help understand which input tokens are most important for a prediction by analyzing gradients.

```mermaid
flowchart TD
    A["SaliencyInterpreter"] --> B["SimpleGradient"]
    A --> C["IntegratedGradient"]
    A --> D["SmoothGradient"]
    
    E["JSON Input"] --> F["saliency_interpret_from_json()"]
    F --> G["predictor.get_gradients()"]
    G --> H["Compute Saliency Scores"]
    H --> I["Normalize Scores"]
    I --> J["JSON Output\nwith Token Scores"]
```

Sources: [allennlp/interpret/saliency_interpreters/saliency_interpreter.py:12-64](), [allennlp/interpret/saliency_interpreters/simple_gradient.py:12-80](), [allennlp/interpret/saliency_interpreters/integrated_gradient.py:13-118](), [allennlp/interpret/saliency_interpreters/smooth_gradient.py:13-90]()

### Attack Methods

Attack methods attempt to modify inputs to change model predictions, useful for robustness testing.

```mermaid
flowchart TD
    A["Attacker"] --> B["Hotflip"]
    A --> C["InputReduction"]
    
    D["JSON Input"] --> E["attack_from_json()"]
    E --> F["Modify Input Tokens"]
    F --> G["Check if Prediction Changed"]
    G --> H["JSON Output\nwith Modified Tokens"]
```

Sources: [allennlp/interpret/attackers/attacker.py:8-59](), [allennlp/interpret/attackers/hotflip.py:24-384](), [allennlp/interpret/attackers/input_reduction.py:16-224]()

### Using Interpreters with Predictors

You can use saliency interpreters with a predictor:

```python
from allennlp.interpret.saliency_interpreters import SimpleGradient

interpreter = SimpleGradient(predictor)
interpretation = interpreter.saliency_interpret_from_json(
    {"sentence": "The quick brown fox jumps over the lazy dog"}
)
```

Similarly, for attackers:

```python
from allennlp.interpret.attackers import Hotflip

attacker = Hotflip(predictor)
attack_result = attacker.attack_from_json(
    inputs={"sentence": "The quick brown fox jumps over the lazy dog"},
    input_field_to_attack="tokens"
)
```

Sources: [allennlp/interpret/saliency_interpreters/simple_gradient.py:18-57](), [allennlp/interpret/attackers/hotflip.py:154-237]()

## Advanced Topics

### Model Introspection

The `capture_model_internals` method allows you to capture intermediate outputs from model layers during prediction:

```python
with predictor.capture_model_internals() as internals:
    outputs = predictor.predict_json(inputs)

# internals now contains intermediate outputs from the model
```

Sources: [allennlp/predictors/predictor.py:225-259]()

### Getting Gradients

For advanced analysis, you can get gradients with respect to model inputs:

```python
gradients, outputs = predictor.get_gradients([instance])
```

Sources: [allennlp/predictors/predictor.py:75-140]()

### Docker Deployment

AllenNLP includes a `.dockerignore` file to optimize Docker builds. To deploy using Docker:

1. Create a Dockerfile:
```
FROM python:3.8

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY model.tar.gz .
COPY serve.py .

EXPOSE 8000

CMD ["python", "serve.py"]
```

2. Create a simple serving script:
```python
# serve.py
from flask import Flask, request, jsonify
from allennlp.predictors import Predictor

app = Flask(__name__)
predictor = Predictor.from_path("model.tar.gz")

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    result = predictor.predict_json(data)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
```

3. Build and run the Docker image:
```
docker build -t allennlp-model .
docker run -p 8000:8000 allennlp-model
```

Sources: [.dockerignore:1-9]()

## Best Practices

1. **Use `frozen=True`** when loading models for inference to ensure the model is in evaluation mode.
   
2. **Consider compute requirements** - Set the `cuda_device` parameter appropriately based on your deployment environment.

3. **Version compatibility** - Be aware of AllenNLP version differences between training and deployment environments.

4. **Batch prediction** - Use `predict_batch_json` for higher throughput when processing multiple inputs.

5. **Sanitize inputs and outputs** - AllenNLP sanitizes outputs automatically, but ensure inputs are properly validated.

6. **Custom token indexers** - If your model uses custom token indexers, ensure they're available in the deployment environment.

Sources: [allennlp/predictors/predictor.py:31-36](), [allennlp/models/archival.py:321-337]()

---

