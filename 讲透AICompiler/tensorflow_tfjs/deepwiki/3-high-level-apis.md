<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 3 High-Level APIs · fetched 2026-11-17 -->

# High-Level APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-data/BUILD.bazel](tfjs-data/BUILD.bazel)
- [tfjs-data/src/datasets/csv_dataset_test.ts](tfjs-data/src/datasets/csv_dataset_test.ts)
- [tfjs-data/src/iterators/lazy_iterator_test.ts](tfjs-data/src/iterators/lazy_iterator_test.ts)
- [tfjs-data/src/iterators/microphone_iterator_test.ts](tfjs-data/src/iterators/microphone_iterator_test.ts)
- [tfjs-data/src/iterators/url_chunk_iterator.ts](tfjs-data/src/iterators/url_chunk_iterator.ts)
- [tfjs-data/src/iterators/url_chunk_iterator_test.ts](tfjs-data/src/iterators/url_chunk_iterator_test.ts)
- [tfjs-data/src/iterators/webcam_iterator_test.ts](tfjs-data/src/iterators/webcam_iterator_test.ts)
- [tfjs-data/src/readers.ts](tfjs-data/src/readers.ts)
- [tfjs-data/src/readers_test.ts](tfjs-data/src/readers_test.ts)
- [tfjs-data/src/test_node.ts](tfjs-data/src/test_node.ts)
- [tfjs-data/src/util/deep_map.ts](tfjs-data/src/util/deep_map.ts)
- [tfjs-data/src/util/deep_map_test.ts](tfjs-data/src/util/deep_map_test.ts)
- [tfjs-data/src/util/test_utils.ts](tfjs-data/src/util/test_utils.ts)
- [tfjs-layers/.vscode/tasks.json](tfjs-layers/.vscode/tasks.json)
- [tfjs-layers/src/common.ts](tfjs-layers/src/common.ts)
- [tfjs-layers/src/common_test.ts](tfjs-layers/src/common_test.ts)
- [tfjs-layers/src/constraints_test.ts](tfjs-layers/src/constraints_test.ts)
- [tfjs-layers/src/engine/training_weighted_test.ts](tfjs-layers/src/engine/training_weighted_test.ts)
- [tfjs-layers/src/exports_layers.ts](tfjs-layers/src/exports_layers.ts)
- [tfjs-layers/src/initializers.ts](tfjs-layers/src/initializers.ts)
- [tfjs-layers/src/initializers_test.ts](tfjs-layers/src/initializers_test.ts)
- [tfjs-layers/src/keras_format/common.ts](tfjs-layers/src/keras_format/common.ts)
- [tfjs-layers/src/layers/advanced_activation_test.ts](tfjs-layers/src/layers/advanced_activation_test.ts)
- [tfjs-layers/src/layers/advanced_activations.ts](tfjs-layers/src/layers/advanced_activations.ts)
- [tfjs-layers/src/layers/convolutional.ts](tfjs-layers/src/layers/convolutional.ts)
- [tfjs-layers/src/layers/convolutional_test.ts](tfjs-layers/src/layers/convolutional_test.ts)
- [tfjs-layers/src/layers/core.ts](tfjs-layers/src/layers/core.ts)
- [tfjs-layers/src/layers/core_test.ts](tfjs-layers/src/layers/core_test.ts)
- [tfjs-layers/src/layers/embeddings.ts](tfjs-layers/src/layers/embeddings.ts)
- [tfjs-layers/src/layers/merge.ts](tfjs-layers/src/layers/merge.ts)
- [tfjs-layers/src/layers/merge_test.ts](tfjs-layers/src/layers/merge_test.ts)
- [tfjs-layers/src/layers/noise.ts](tfjs-layers/src/layers/noise.ts)
- [tfjs-layers/src/layers/preprocessing/center_crop.ts](tfjs-layers/src/layers/preprocessing/center_crop.ts)
- [tfjs-layers/src/layers/preprocessing/center_crop_test.ts](tfjs-layers/src/layers/preprocessing/center_crop_test.ts)
- [tfjs-layers/src/layers/preprocessing/image_preprocessing.ts](tfjs-layers/src/layers/preprocessing/image_preprocessing.ts)
- [tfjs-layers/src/layers/preprocessing/image_preprocessing_test.ts](tfjs-layers/src/layers/preprocessing/image_preprocessing_test.ts)
- [tfjs-layers/src/layers/preprocessing/image_resizing.ts](tfjs-layers/src/layers/preprocessing/image_resizing.ts)
- [tfjs-layers/src/layers/wrappers.ts](tfjs-layers/src/layers/wrappers.ts)
- [tfjs-layers/src/layers/wrappers_test.ts](tfjs-layers/src/layers/wrappers_test.ts)
- [tfjs-layers/src/losses_test.ts](tfjs-layers/src/losses_test.ts)
- [tfjs-layers/src/model_save_test.ts](tfjs-layers/src/model_save_test.ts)
- [tfjs-vis/karma.conf.js](tfjs-vis/karma.conf.js)
- [tfjs-vis/src/index.ts](tfjs-vis/src/index.ts)
- [tfjs-vis/src/render/barchart.ts](tfjs-vis/src/render/barchart.ts)
- [tfjs-vis/src/render/confusion_matrix.ts](tfjs-vis/src/render/confusion_matrix.ts)
- [tfjs-vis/src/render/heatmap.ts](tfjs-vis/src/render/heatmap.ts)
- [tfjs-vis/src/render/heatmap_test.ts](tfjs-vis/src/render/heatmap_test.ts)
- [tfjs-vis/src/render/histogram.ts](tfjs-vis/src/render/histogram.ts)
- [tfjs-vis/src/render/linechart.ts](tfjs-vis/src/render/linechart.ts)
- [tfjs-vis/src/render/scatterplot.ts](tfjs-vis/src/render/scatterplot.ts)
- [tfjs-vis/src/show/model.ts](tfjs-vis/src/show/model.ts)
- [tfjs-vis/src/show/model_test.ts](tfjs-vis/src/show/model_test.ts)
- [tfjs-vis/src/show/quality.ts](tfjs-vis/src/show/quality.ts)
- [tfjs-vis/src/show/quality_test.ts](tfjs-vis/src/show/quality_test.ts)
- [tfjs-vis/src/show/tensor.ts](tfjs-vis/src/show/tensor.ts)
- [tfjs-vis/src/show/tensor_test.ts](tfjs-vis/src/show/tensor_test.ts)
- [tfjs-vis/src/util/math.ts](tfjs-vis/src/util/math.ts)
- [tfjs-vis/src/util/math_test.ts](tfjs-vis/src/util/math_test.ts)

</details>



This document provides an overview of the high-level APIs in TensorFlow.js that are built on top of the core library. These APIs offer more convenient abstractions for common machine learning tasks, enabling users to build, train, and visualize models more easily without dealing directly with low-level tensor operations.

For information about the core architecture and tensor operations, see [Core Architecture](#2). For details on backend implementations powering these APIs, see [WebGL Backend](#2.1).

---

## Overview of High-Level APIs

The TensorFlow.js ecosystem includes several user-facing high-level APIs, each designed to serve a specific domain in the machine learning workflow:

| API             | Package               | Main Exports / Usage                                        | Purpose                                                          |
|-----------------|-----------------------|-------------------------------------------------------------|------------------------------------------------------------------|
| Layers API      | `@tensorflow/tfjs-layers` | Provides Keras-compatible layer classes and model classes    | Building, training, and running neural networks                  |
| Data API         | `@tensorflow/tfjs-data`   | Data pipeline and loading utilities                          | Efficient data ingestion and preprocessing                        |
| Visualization Tools | `@tensorflow/tfjs-vis`    | In-browser visualization utilities                           | Visualizing training progress, model outputs, and data           |
| Converter        | `@tensorflow/tfjs-converter` | Model import and loading tools                                | Loading TensorFlow SavedModels and other formats                  |
| AutoML Integration | `@tensorflow/tfjs-automl`| High-level API for AutoML Edge models                         | Running specialized AutoML models like image classification       |

These APIs are modular yet interoperable, letting users compose end-to-end ML workflows while importing only needed functionality.

Sources: [tfjs-layers/src/exports_layers.ts:1-74](), [tfjs-data/src/readers.ts:1-140](), [tfjs-vis/src/index.ts]()

---

## Architecture and Relationships

The high-level APIs rely on the core `tfjs-core` package for fundamental tensor operations and abstract away much of the complexity by providing domain-specific abstractions.

```mermaid
flowchart TD
    subgraph TensorFlow.js Ecosystem
        core["tfjs-core\n(Low-level tensor ops)"]
        subgraph High-Level APIs
            layers["tfjs-layers\n(Layers & Models)"]
            data["tfjs-data\n(Data pipelines)"]
            converter["tfjs-converter\n(Model import)"]
            vis["tfjs-vis\n(Visualization)"]
            automl["tfjs-automl\n(AutoML Integration)"]
        end
        backends["Backends\n(CPU, WebGL, WASM, WebGPU, Node.js)"]
        app["Applications\n(Web, Node.js, React Native)"]
    end
    core --> backends
    backends --> core

    core --> layers
    core --> data
    core --> converter
    core --> vis
    core --> automl

    layers --> app
    data --> layers
    data --> app
    converter --> app
    vis --> app
    automl --> app
```

This structural overview shows how the various high-level APIs depend on the core tensor operations and backend implementations, and how they fit into application contexts.

Sources: [tfjs-layers/src/exports_layers.ts:1-74](), [tfjs-data/src/readers.ts:1-140](), [tfjs-vis/src/index.ts]()

---

## Layers API

The Layers API is a high-level neural network library modeled closely on Keras, enabling easy composition of deep learning models using prebuilt layers and training abstractions.

### Key Concepts

- **Layer**: The fundamental building block representing operations like Dense, Convolution, Dropout, BatchNormalization, etc.
- **Model types**:
  - *Sequential Model*: A linear stack of layers.
  - *Functional Model*: More flexible graph of layers with multiple inputs/outputs.
- **Training**: Use `model.compile()` to configure the optimizer, loss, and metrics; use `model.fit()` or `model.fitDataset()` to train.
- **Preprocessing layers**: Build input data transformations right into the model with layers like `Rescaling`, `CenterCrop`, `CategoryEncoding`, etc.

### Architecture Diagram

```mermaid
flowchart LR
  subgraph Layers API
    inputLayer["InputLayer\n(entry point for models)"]
    layerTypes["Layer Types"]
    training["Training Pipeline"]
    modelLifecycle["Model Lifecycle"]

    layerTypes -->|Includes| dense["Dense Layer"]
    layerTypes --> conv["Convolutional Layers"]
    layerTypes --> rnn["Recurrent Layers (LSTM, GRU)"]
    layerTypes --> pooling["Pooling Layers"]
    layerTypes --> norm["Normalization Layers"]
    layerTypes --> preprocessing["Preprocessing Layers"]
    layerTypes --> noise["Noise Layers (Dropout, GaussianNoise)"]
    layerTypes --> wrappers["Wrapper Layers (Bidirectional, TimeDistributed)"]

    modelLifecycle --> compile["model.compile()"]
    modelLifecycle --> fit["model.fit() or model.fitDataset()"]
    modelLifecycle --> predict["model.predict()"]
    modelLifecycle --> save["model.save()"]
    modelLifecycle --> load["tf.loadLayersModel()"]

    inputLayer --> modelLifecycle
    layerTypes --> modelLifecycle
  end
```

### Usage Example

```javascript
// Create a simple sequential model
const model = tf.sequential();
model.add(tf.layers.dense({units: 3, inputShape: [4], activation: 'relu'}));
model.add(tf.layers.dense({units: 1, activation: 'sigmoid'}));

model.compile({
  optimizer: 'sgd',
  loss: 'binaryCrossentropy',
  metrics: ['accuracy']
});

const xs = tf.tensor2d([[1, 2, 3, 4], [4, 3, 2, 1]]);
const ys = tf.tensor2d([[1], [0]]);

model.fit(xs, ys, {epochs: 10}).then(() => {
  model.predict(tf.tensor2d([[2, 3, 4, 5]])).print();
});
```

More detailed guidance on model construction, layer APIs, training, and serialization is available on the [Layers API](#3.1) child page.

Sources: [tfjs-layers/src/exports_layers.ts:1-74](), [tfjs-layers/src/layers/core.ts:1-187](), [tfjs-layers/src/model_save_test.ts:10-114]()

---

## Data API

The Data API enables building flexible, composable input pipelines compatible with the Layers API training routines. It supports diverse data sources and transformations.

### Features and Workflow

- Multiple data sources:
  - Arrays, single elements, generators
  - CSV files, images, webcam streams, microphone input
- Transformations:
  - `map()`, `filter()`, `batch()`, `shuffle()`, `prefetch()`, `take()`, `skip()`
- Async iteration support for streaming data ingestion
- Integration with `model.fitDataset()` for training models on datasets

### Workflow Diagram

```mermaid
flowchart LR
  subgraph Data API
    sources["Data Sources"]
    dataset["tf.data.Dataset"]
    transforms["Transformations"]
    usage["Use with Layers API"]

    sources --> dataset
    dataset --> transforms
    transforms --> usage
  end

  sources -->|Examples| arrays["Arrays/Tensors"]
  sources --> generator["Generator Functions"]
  sources --> csv["CSV Files"]
  sources --> webcam["Webcam"]
  sources --> mic["Microphone"]

  usage --> model["tf.LayersModel.fitDataset()"]
```

### Example

```javascript
// Create dataset from arrays
const xs = [1, 2, 3, 4];
const ys = [2, 4, 6, 8];
const dataset = tf.data.array(xs.map((x, i) => ({ xs: x, ys: ys[i] })))
  .map(({xs, ys}) => ({ xs: tf.tensor1d([xs]), ys: tf.tensor1d([ys]) }))
  .batch(2);

const model = tf.sequential();
model.add(tf.layers.dense({units: 1, inputShape: [1]}));
model.compile({loss: 'meanSquaredError', optimizer: 'sgd'});

model.fitDataset(dataset, {epochs: 5}).then(() => {
  model.predict(tf.tensor2d([5], [1, 1])).print();
});
```

For in-depth usage of the Data API, see the [Data API](#3.2) child page.

Sources: [tfjs-data/src/readers.ts:1-140]()

---

## Visualization Tools (`tfjs-vis`)

`tfjs-vis` is a high-level library providing in-browser visualization utilities useful for monitoring model metrics, inspecting tensors, and visualizing datasets.

### Capabilities

- Render charts like line charts, histograms, scatterplots, confusion matrices, and heatmaps for training statistics and evaluation results.
- Visualize model architecture summaries and layer activations.
- Built on Vega and Vega-Lite for declarative chart specifications.
- Accessible surfaces (UI areas) in browser optionally with tabs for organizing visuals.

### Architecture Diagram

```mermaid
flowchart LR
  subgraph tfjs-vis Visualization
    surfaces["Surface Management"]
    charts["Chart Types"]
    modelViz["Model Visualization"]

    surfaces --> charts
    surfaces --> modelViz

    charts --> line["Line Chart"]
    charts --> hist["Histogram"]
    charts --> scatter["Scatter Plot"]
    charts --> cmatrix["Confusion Matrix"]
    charts --> heatmap["Heatmap"]

    modelViz --> summary["Model Summary"]
    modelViz --> activations["Layer Activations"]
  end
```

### Example Usage

```javascript
const surface = {name: 'Training Loss', tab: 'Training'};
const metrics = ['loss', 'accuracy'];

const callbacks = tfvis.show.fitCallbacks(surface, metrics);

model.fit(xs, ys, {
  epochs: 10,
  callbacks: callbacks
});
```

This realtime plotting assists in understanding model progression during training.

For detailed usage, see the [Visualization Tools](#3.3) child page.

Sources: [tfjs-vis/src/render/confusion_matrix.ts:1-240](), [tfjs-vis/src/render/heatmap.ts:1-230]()

---

## Integration of High-Level APIs

These high-level APIs collectively support an effective machine learning pipeline in TensorFlow.js:

```mermaid
flowchart TD
  dataPrep["Data Preparation\n(tfjs-data)"] --> modelDef["Model Definition\n(tfjs-layers or tfjs-converter)"]
  modelDef --> training["Model Training\n(tfjs-layers)"]
  training --> viz["Visualization\n(tfjs-vis)"]
  training --> inference["Model Inference"]
  inference --> deployment["Deployment\n(Browser/Node/React Native)"]
```

- Data loaded and preprocessed via the Data API.
- Model defined using Layers API or loaded via Converter.
- Training executed with Layers API, monitored with tfjs-vis.
- Inference done via trained or imported models.
- Deployed across supported environments with backend accelerations.

---

## Summary

TensorFlow.js provides a coherent set of high-level APIs—the Layers API for neural networks, the Data API for data management, and tfjs-vis for visualization. These APIs build upon the core tensor and backend system to simplify machine learning development workflows in JavaScript environments.

For detailed documentation, refer to child pages:
- [Layers API](#3.1) — Keras-compatible layer and model building
- [Data API](#3.2) — Data input pipelines and transformations
- [Visualization Tools](#3.3) — Visualization of training and model data

---

# References and Sources

- `tfjs-layers/src/exports_layers.ts:1-74`  
- `tfjs-data/src/readers.ts:1-140`  
- `tfjs-layers/src/layers/core.ts:1-187`  
- `tfjs-layers/src/model_save_test.ts:10-114`  
- `tfjs-vis/src/render/confusion_matrix.ts:1-240`  
- `tfjs-vis/src/render/heatmap.ts:1-230`

---

