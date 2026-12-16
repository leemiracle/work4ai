<!-- source: DeepWiki mcp.deepwiki.com · repo albumentations-team/albumentations · page 5 Serialization · fetched 2026-11-19 -->

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/core/composition.py](albumentations/core/composition.py)
- [albumentations/core/transforms_interface.py](albumentations/core/transforms_interface.py)
- [tests/test_augmentations.py](tests/test_augmentations.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_targets.py](tests/test_targets.py)

</details>



## Purpose and Overview

This document details the serialization system in the Albumentations library, which allows users to save and load augmentation pipelines for reproducibility. The serialization system enables persistence of complex augmentation pipelines including their parameters, probability values, and composition structure.

Serialization is essential for:
- Ensuring reproducibility of experiments
- Sharing augmentation pipelines between projects
- Storing and versioning augmentation configurations
- Deploying consistent data preprocessing across development and production environments

## Serialization System Architecture

```mermaid
flowchart TD
    User([User Code]) --> SerializationAPI

    subgraph SerializationAPI["Serialization API"]
        ToDict["to_dict()"] --> Transform2Dict
        FromDict["from_dict()"] --> Dict2Transform
        Save["save()"] --> SerializeToFile
        Load["load()"] --> DeserializeFromFile
    end

    subgraph SerializationCore["Serialization Core"]
        Transform2Dict --> SERIALIZABLE_REGISTRY
        Dict2Transform --> SERIALIZABLE_REGISTRY
        SerializeToFile --> FormatHandlers
        DeserializeFromFile --> FormatHandlers
    end

    subgraph Storage["Storage Formats"]
        FormatHandlers --> JSON
        FormatHandlers --> YAML
    end

    subgraph Registry["Transform Registry"]
        SERIALIZABLE_REGISTRY["SERIALIZABLE_REGISTRY"]
        RegisterTransform["Register Transforms"]
        RegisterTransform --> SERIALIZABLE_REGISTRY
    end

    Transform([Albumentations Transform]) <--> SerializationAPI
    TransformPipeline([Transform Pipeline]) <--> SerializationAPI
```

Sources: [tests/test_serialization.py:11-14]()

## Core API Functions

The serialization system provides four main functions:

| Function | Description | Example Use Case |
|----------|-------------|-----------------|
| `to_dict(transform)` | Converts a transform or pipeline to a dictionary | Preparing for JSON/YAML serialization |
| `from_dict(dict_data)` | Creates a transform or pipeline from a dictionary | Loading from parsed JSON/YAML data |
| `save(transform, filepath, data_format)` | Saves a transform to a file in specified format | Persisting pipelines to disk |
| `load(filepath, data_format)` | Loads a transform from a file | Loading previously saved pipelines |

The `data_format` parameter accepts either "json" or "yaml" to specify the serialization format.

Sources: [tests/test_serialization.py:71-72](), [tests/test_serialization.py:164-170]()

## Transform Serialization Format

Transforms are serialized into a structured dictionary format that preserves their class type and parameters. The serialization uses a special key `__class_fullname__` to identify the transform type.

```mermaid
classDiagram
    class SerializedTransform {
        __class_fullname__: String
        p: Float
        param1: Any
        param2: Any
        ...additional parameters
    }
    
    class SerializedCompose {
        __class_fullname__: "Compose"
        p: Float
        transforms: List~SerializedTransform~
        bbox_params: Dict
        keypoint_params: Dict
        additional_targets: Dict
    }
    
    SerializedCompose "1" --> "*" SerializedTransform: contains
```

Sources: [tests/test_serialization.py:704-716]()

## Serializing Individual Transforms

All transform classes in Albumentations can be serialized, with their parameters preserved. This allows for exact reproduction of the transform behavior when deserialized.

```python
# Serialization of a single transform
transform = A.HorizontalFlip(p=0.5)
serialized = A.to_dict(transform)
deserialized = A.from_dict(serialized)
```

The serialized format preserves all parameters that were used to initialize the transform:

```json
{
  "__version__": "0.5.2",
  "transform": {
    "__class_fullname__": "HorizontalFlip",
    "p": 0.5
  }
}
```

Sources: [tests/test_serialization.py:704-716](), [tests/test_serialization.py:65-79]()

## Serializing Transform Pipelines

Complex pipelines with nested composition structures are fully supported by the serialization system. This includes:

1. Sequential pipelines with `Compose`
2. Random selection with `OneOf`
3. Partial selection with `SomeOf`
4. Alternative selection with `OneOrOther`
5. Randomized order with `RandomOrder`

```mermaid
flowchart TD
    subgraph "Pipeline Serialization"
        Compose["Compose"] --> Transform1["Transform A"]
        Compose --> OneOf["OneOf"]
        Compose --> SomeOf["SomeOf(n=2)"]
        
        OneOf --> Option1["Transform B"]
        OneOf --> Option2["Transform C"]
        
        SomeOf --> SomeOption1["Transform D"]
        SomeOf --> SomeOption2["Transform E"]
        SomeOf --> SomeOption3["Transform F"]
    end
    
    SerializedPipeline["Serialized JSON/YAML"] <--> Compose
```

Sources: [tests/test_serialization.py:342-398]()

## Special Parameters

### Bounding Box Parameters

When a pipeline works with bounding boxes, the bounding box parameters are also serialized, including:
- Format (`coco`, `pascal_voc`, `yolo`, etc.)
- Label fields

```python
# Pipeline with bbox parameters
pipeline = A.Compose(
    [A.HorizontalFlip(p=0.5)],
    bbox_params={"format": "pascal_voc", "label_fields": ["labels"]}
)
serialized = A.to_dict(pipeline)
deserialized = A.from_dict(serialized)
```

Sources: [tests/test_serialization.py:414-453]()

### Keypoint Parameters

Similar to bounding boxes, keypoint parameters are also preserved during serialization:

```python
# Pipeline with keypoint parameters
pipeline = A.Compose(
    [A.HorizontalFlip(p=0.5)],
    keypoint_params={"format": "xy", "label_fields": ["labels"]}
)
serialized = A.to_dict(pipeline)
deserialized = A.from_dict(serialized)
```

Sources: [tests/test_serialization.py:466-512]()

### Additional Targets

The `additional_targets` parameter used to apply the same transform to multiple images or masks is also serialized:

```python
# Pipeline with additional targets
pipeline = A.Compose(
    [A.HorizontalFlip(p=0.5)],
    additional_targets={"image2": "image"}
)
serialized = A.to_dict(pipeline)
deserialized = A.from_dict(serialized)
```

Sources: [tests/test_serialization.py:527-550]()

## File Formats and I/O

Albumentations supports serialization to two file formats:

1. **JSON** - A widely used text-based data interchange format
2. **YAML** - A human-friendly data serialization format

Both in-memory and file-based serialization are supported:

```python
# File-based serialization
A.save(transform, "transform.json", data_format="json")
loaded_transform = A.load("transform.json", data_format="json")

# In-memory serialization
buffer = io.StringIO()
A.save(transform, buffer, data_format="json")
buffer.seek(0)  # Reset buffer position
loaded_transform = A.load(buffer, data_format="json")
```

Sources: [tests/test_serialization.py:617-626](), [tests/test_serialization.py:666-673]()

## Handling Non-Serializable Components

Some transforms like `Lambda` contain non-serializable Python functions. For these cases, Albumentations provides a special `nonserializable` parameter to `from_dict`:

```python
# Handling Lambda transform
def custom_func(image, **kwargs):
    # Custom transformation
    return transformed_image

transform = A.Lambda(
    name="custom_transform",
    image=custom_func,
    p=1.0
)

serialized = A.to_dict(transform)
# When deserializing, provide the non-serializable components
deserialized = A.from_dict(serialized, nonserializable={"custom_transform": transform})
```

Sources: [tests/test_serialization.py:557-594]()

## Random State Handling

To ensure reproducibility, Albumentations also provides mechanisms to handle random states:

```python
# Setting random seed for deterministic behavior
transform = A.Compose([A.HorizontalFlip(p=0.5)])
transform.set_random_seed(42)  # Set seed

# Serialize and deserialize
serialized = A.to_dict(transform)
deserialized = A.from_dict(serialized)
deserialized.set_random_seed(42)  # Set the same seed

# Results will be identical
result1 = transform(image=img)
result2 = deserialized(image=img)
# result1["image"] and result2["image"] are identical
```

Sources: [tests/test_serialization.py:69-74]()

## Transform Registry

Albumentations maintains a registry of serializable transforms called `SERIALIZABLE_REGISTRY`. This registry maps class names to their actual implementations, allowing proper deserialization:

```mermaid
classDiagram
    class SERIALIZABLE_REGISTRY {
        Dict[str, Type]
        Maps class names to transform classes
    }

    SERIALIZABLE_REGISTRY --> "HorizontalFlip" : "HorizontalFlip"
    SERIALIZABLE_REGISTRY --> "Compose" : "Compose"
    SERIALIZABLE_REGISTRY --> "OneOf" : "OneOf"
    SERIALIZABLE_REGISTRY --> "CustomTransform" : "module.CustomTransform"
```

Custom transforms can be registered to ensure they can be properly serialized and deserialized.

Sources: [tests/test_serialization.py:13-13](), [tests/test_serialization.py:693-701]()

## Examples of Serialized Transforms

Albumentations provides comprehensive serialization of all transform parameters. Here are examples of how different transforms look when serialized:

### Simple Transform

```json
{
  "__class_fullname__": "HorizontalFlip",
  "p": 0.5
}
```

### Transform with Parameters

```json
{
  "__class_fullname__": "Blur",
  "p": 0.5,
  "blur_limit": [3, 7]
}
```

### Complex Nested Pipeline

```json
{
  "__class_fullname__": "Compose",
  "p": 1.0,
  "transforms": [
    {
      "__class_fullname__": "Resize",
      "p": 1.0,
      "height": 256,
      "width": 256
    },
    {
      "__class_fullname__": "OneOf",
      "p": 1.0,
      "transforms": [
        {
          "__class_fullname__": "HorizontalFlip",
          "p": 0.5
        },
        {
          "__class_fullname__": "VerticalFlip",
          "p": 0.5
        }
      ]
    }
  ],
  "bbox_params": null,
  "keypoint_params": null,
  "additional_targets": {}
}
```

Sources: [tests/files/transform_serialization_v2_without_totensor.json:1-434](), [tests/files/transform_serialization_v2_with_totensor.json:1-437]()

## Version Compatibility

When serializing transforms, Albumentations includes a version identifier to handle potential backwards compatibility issues:

```json
{
  "__version__": "0.5.2",
  "transform": {
    // transform details
  }
}
```

This allows the library to appropriately handle the loading of transforms serialized with different versions of Albumentations.

Sources: [tests/files/transform_serialization_v2_without_totensor.json:2-2](), [tests/files/transform_serialization_v2_with_totensor.json:2-2]()

## Best Practices

1. **Always set random seeds** when reproducibility is important
2. **Use the same version** of Albumentations for serialization and deserialization when possible
3. **Handle non-serializable components** explicitly
4. **Test deserialized pipelines** to ensure they behave as expected
5. **Store format information** alongside serialized data for proper loading

Sources: [tests/test_serialization.py:46-46](), [tests/test_serialization.py:69-74]()

---

