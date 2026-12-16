<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/sparserefine · page 2 Model Architecture · fetched 2026-11-22 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/model/default.yaml](configs/model/default.yaml)
- [sparserefine/models/__init__.py](sparserefine/models/__init__.py)
- [sparserefine/models/refiner.py](sparserefine/models/refiner.py)

</details>



This page provides a high-level overview of the SparseRefiner model architecture, which is designed to refine dense low-resolution segmentation logits using sparse high-resolution information. The core idea is to selectively refine only the most uncertain or critical pixels, leading to significant computational savings. The architecture is composed of several key modules: a selector, a featurizer, a sparse backbone, a classifier, and an ensembler. This page describes how these components fit together and the conventions for their inputs and outputs. For detailed information on each component, please refer to their respective child pages.

## SparseRefiner Pipeline

The `SparseRefiner` class [sparserefine/models/refiner.py:8-22]() orchestrates the entire refinement process. It takes as input a dictionary of data, typically including low-resolution logits and high-resolution RGB images, and produces refined logits. The pipeline can be summarized as follows:

1.  **Selector**: Identifies a sparse set of pixels that require refinement.
2.  **Featurizer**: Extracts features for the selected sparse pixels.
3.  **Sparse Backbone**: Processes the sparse features using a sparse convolutional neural network.
4.  **Classifier**: Predicts refined logits for the sparse pixels.
5.  **Ensembler**: Combines the original low-resolution logits with the newly refined sparse logits to produce the final output.

The `SparseRefiner` is instantiated via Hydra, as seen in the default model configuration [configs/model/default.yaml:1-25]().

### SparseRefiner Data Flow

The `forward` method of the `SparseRefiner` [sparserefine/models/refiner.py:24-48]() defines the data flow through these components.

```mermaid
graph TD
    A["inputs (Dict[str, Any])"] --> B{{"self.selector(inputs)"}};
    B --> C["mask (BoolTensor)"];
    C --> D{{"self.featurizer(inputs, mask)"}};
    D --> E["x (SparseTensor)"];
    E --> F{{"self.backbone(x).F"}};
    F --> G["x_backbone (Tensor)"];
    G --> H{{"self.classifier(x_backbone)"}};
    H --> I["yo (Tensor)"];
    A --> J["logits (Tensor)"];
    J --> K{{"logits[mask]"}};
    K --> L["yi (Tensor)"];
    L --> M{{"self.ensembler(yi, yo)"}};
    I --> M;
    M --> N["ye (Tensor)"];
    N --> O{"outputs (Dict[str, Any])"};
    L --> O;
    I --> O;
    O --> P["logits/i/mask"];
    O --> Q["logits/o/mask"];
    O --> R["logits/e/mask"];
    O --> S["logits/i/full"];
    O --> T["logits/o/full"];
    O --> U["logits/e/full"];
    A -- "if 'label' in inputs" --> V["label/full"];
    A -- "if 'label' in inputs" --> W["label/mask"];
```
Sources: [sparserefine/models/refiner.py:24-48]()

### Output Key Conventions

The `SparseRefiner` produces a dictionary of outputs with a consistent naming convention [sparserefine/models/refiner.py:34-48]():

*   `logits/i/mask`: Input logits for the selected sparse pixels.
*   `logits/o/mask`: Output (refined) logits for the selected sparse pixels.
*   `logits/e/mask`: Ensembled logits for the selected sparse pixels.
*   `logits/i/full`: Input logits for the full image (dense).
*   `logits/o/full`: Output (refined) logits for the full image, with sparse refined logits filled in.
*   `logits/e/full`: Ensembled logits for the full image (dense).
*   `label/full`: Ground truth labels for the full image (if available in inputs).
*   `label/mask`: Ground truth labels for the selected sparse pixels (if available in inputs).

This convention allows for easy access to different stages of the logits and corresponding labels, both in their sparse (`/mask`) and dense (`/full`) forms.

## Selector

The selector module is responsible for identifying which pixels from the input low-resolution logits should be refined. This selection is typically based on uncertainty or other criteria. The default configuration uses an `EntropySelector` [configs/model/default.yaml:4-5]().

For details on different selector implementations and their thresholding mechanisms, see [Selectors](#2.1).

Sources: [configs/model/default.yaml:4-5]()

## Featurizer

Once the sparse mask is determined by the selector, the featurizer module extracts relevant features for these selected pixels. These features can include RGB values, pixel coordinates, or even probabilities from the input logits. The `TorchSparseFeaturizer` [configs/model/default.yaml:8-10]() is used by default and can be configured to use various features and half-precision floating-point numbers.

For a deeper dive into how `TorchSparseFeaturizer` constructs `SparseTensors` and handles different feature types, see [Featurizers](#2.2).

Sources: [configs/model/default.yaml:8-10]()

## Sparse Backbone

The sparse backbone is the core of the refinement process, taking the sparse features from the featurizer and processing them through a sparse convolutional neural network. The `TorchSparseUNet` [configs/model/default.yaml:13-16]() is employed as the backbone, leveraging sparse operations for efficiency.

For an in-depth explanation of the sparse U-Net architecture and its underlying sparse-op abstraction layer, see [Sparse Backbone](#2.3).

Sources: [configs/model/default.yaml:13-16]()

## Classifier

After the sparse backbone processes the features, a standard `torch.nn.Linear` classifier [configs/model/default.yaml:19-21]() is used to predict the refined logits for the sparse pixels. This module maps the output features from the backbone to the desired number of classes.

Sources: [configs/model/default.yaml:19-21]()

## Ensembler

The final step in the pipeline is the ensembler, which combines the original input logits (`yi`) with the newly refined sparse logits (`yo`) to produce the final ensembled logits (`ye`). The `GatedEnsembler` [configs/model/default.yaml:24-25]() is used by default, providing a mechanism to intelligently merge the two sets of predictions.

For more information on how different ensemblers combine logits and their respective strategies, see [Ensemblers](#2.4).

Sources: [configs/model/default.yaml:24-25]()

---

