<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 8 Troubleshooting & FAQ · fetched 2026-11-19 -->

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/faq.md](docs/source/notes/faq.md)
- [opendelta/delta_models/parallel_adapter.py](opendelta/delta_models/parallel_adapter.py)
- [opendelta/utils/data_parallel.py](opendelta/utils/data_parallel.py)

</details>



This page provides solutions to common issues encountered when using OpenDelta and answers frequently asked questions. For specific guidance on installation, see [Installation and Setup](#1.2), and for details on integration with other frameworks, see [Integration with Other Frameworks](#5).

## Common Error Messages and Solutions

This section outlines common error messages users may encounter when working with OpenDelta, along with their solutions.

### NotImplementedError in Prefix Tuning

```
NotImplementedError: Prefix tuning for this model is not implemented
```

**Solution**: This error occurs because Prefix Tuning requires specific implementations for different attention mechanisms in various model architectures. 

1. Check if your model is in the supported list for Prefix Tuning
2. If not, you can implement the `PrefixLayerYOURMODEL` class for your specific model
3. Alternatively, consider using a different delta tuning method like LoRA or Adapter

Sources: [docs/source/notes/faq.md:3-5]()

### Missing Model Structure Mapping

```
Available Models with default configurations are ..., Please manually add the delta models by specifying 'modified_modules' based on the visualization of your model structure
```

**Solution**: This error indicates that OpenDelta's CommonStructureMap doesn't have a mapping for your specific model architecture.

1. Use OpenDelta's visualization tools to inspect your model structure
2. Manually specify the modules to modify using name-based addressing
3. Pass the identified modules through the `modified_modules` parameter when initializing your delta model

Sources: [docs/source/notes/faq.md:7-9]()

### Missing Dummy Inputs

```
Requires a dummy_inputs to be passed through the model to understand the dimensionality of each tensor in the computation graph. The {module.__class__.__name__} Class has no dummy_inputs, and automatically created dummy_inputs failed.
```

**Solution**: Some delta methods need to understand the tensor dimensions in your model's computation graph.

1. Create dummy inputs that will work with your model's forward pass
2. Set the dummy inputs using: `setattr(backbone_model, 'dummy_inputs', your_dummy_inputs)`
3. Initialize your delta model after setting the dummy inputs

Sources: [docs/source/notes/faq.md:12-14]()

## Troubleshooting Process

Below is a flowchart showing the recommended troubleshooting process for common OpenDelta issues:

```mermaid
flowchart TD
    A["Error in OpenDelta"] --> B{"Error Type?"}
    
    B -->|"NotImplementedError"| C["Check if model\nsupports delta method"]
    B -->|"Missing Structure Mapping"| D["Visualize model\nstructure"]
    B -->|"Missing dummy_inputs"| E["Create & set\ndummy_inputs"]
    B -->|"Other errors"| F["Check integration\nissues"]
    
    C -->|"Not supported"| C1["Switch to different\ndelta method"]
    C -->|"Should be supported"| C2["Check version\ncompatibility"]
    
    D --> D1["Manually specify\nmodified_modules"]
    
    E --> E1["Set dummy_inputs\nbefore initialization"]
    
    F --> F1["Check framework\ncompatibility"]
    F --> F2["Verify CUDA version\n& GPU memory"]
    
    C1 --> G["Solution implemented"]
    C2 --> G
    D1 --> G
    E1 --> G
    F1 --> G
    F2 --> G
```

Sources: [docs/source/notes/faq.md:1-14]()

## Delta Method Selection Issues

Users may encounter challenges selecting the appropriate delta tuning method for their task or model architecture. The following diagram illustrates the decision process for selecting a delta method:

```mermaid
flowchart TD
    A["Need to select\nDelta method"] --> B{"Model architecture?"}
    
    B -->|"BERT/RoBERTa"| C["All methods\ncompatible"]
    B -->|"GPT-2/GPT-J"| D["LoRA, Adapter,\nBitFit compatible"]
    B -->|"T5/BART"| E["Most methods\ncompatible except\nSoft Prompt"]
    B -->|"Other/Custom"| F["Check with\nvisualization\ntools"]
    
    C --> G{"Memory constraints?"}
    D --> G
    E --> G
    F --> G
    
    G -->|"Severe"| H["BitFit, LoRA"]
    G -->|"Moderate"| I["Adapter, Prefix,\nParallel Adapter"]
    G -->|"None"| J["Any method\naccording to\ntask needs"]
    
    H --> K{"Forward/Backward\nSpeed important?"}
    I --> K
    J --> K
    
    K -->|"Yes"| L["LoRA, BitFit"]
    K -->|"No"| M["Any method based\non accuracy needs"]
```

Sources: [opendelta/delta_models/parallel_adapter.py:127-156]()

## Common Integration Issues

### Data Parallel Training Issues

When using PyTorch's DataParallel with OpenDelta, you may encounter issues with module replication and delta module forwarding. OpenDelta provides utilities to handle these cases.

```mermaid
sequenceDiagram
    participant User
    participant DataParallel
    participant BackboneModel
    participant DeltaModule
    
    User->>BackboneModel: Apply delta model
    User->>DataParallel: Wrap model in DataParallel
    DataParallel->>DataParallel: Replicate model
    Note over DataParallel: Standard replication fails with delta models
    DataParallel->>BackboneModel: Use new_replicate_for_data_parallel
    BackboneModel->>DeltaModule: Replicate with delta info
    Note over BackboneModel, DeltaModule: Special handling for delta methods
    DeltaModule->>BackboneModel: Apply appropriate caller based on method
```

OpenDelta provides specialized caller functions for different integration methods:

| Caller Type | Description | Use Case |
|-------------|-------------|----------|
| sequential_caller | Calls pre_forward, original function, then post_forward | For sequential modifications |
| before_caller | Only calls pre_forward before original function | For preprocessing modifications |
| after_caller | Only calls post_forward after original function | For postprocessing modifications |
| parallel_caller | Calls original and delta functions separately, then combines | For parallel modifications |

Sources: [opendelta/utils/data_parallel.py:1-74]()

## Performance Troubleshooting

### Memory Usage Issues

If you're experiencing memory issues:

1. Consider using delta methods with smaller parameter counts (BitFit or LoRA)
2. Reduce batch size
3. Use gradient accumulation
4. For large models, consider using BMTrain integration for distributed training

### Slow Training Speed

If training is unexpectedly slow:

1. Check if all non-delta parameters are properly frozen
2. Verify that only delta parameters are being updated during optimization
3. Consider using LoRA or BitFit which typically have faster forward/backward passes
4. Check if your hardware acceleration (GPU/TPU) is being utilized properly

## Compatibility Issues

### Framework Version Compatibility

OpenDelta's compatibility with different versions of transformers library and other frameworks:

| Framework | Compatible Versions | Known Issues |
|-----------|---------------------|--------------|
| Transformers | ≥ 4.10.0 | May experience issues with very old or very new versions |
| PyTorch | ≥ 1.8.0 | Earlier versions may have issues with some delta methods |
| BMTrain | Latest | Check documentation for specific version requirements |
| OpenPrompt | Latest | Check documentation for specific version requirements |

### Delta Method Compatibility

Not all delta methods work with all model architectures:

| Delta Method | Compatible Model Types | Incompatible Model Types |
|--------------|------------------------|--------------------------|
| LoRA | Most transformer models | Models without linear layers |
| Adapter | Most transformer models | Models without residual connections |
| Prefix Tuning | Models with specific attention implementations | Models with custom attention mechanisms |
| BitFit | Most transformer models | - |
| Soft Prompt | Encoder-only or decoder-only models | Encoder-decoder models may require special handling |

## Frequently Asked Questions

### General Questions

1. **Which delta method should I choose for my task?**
   - For maximum parameter efficiency: BitFit or LoRA
   - For best performance balance: Adapters or Parallel Adapters
   - For NLG tasks: Prefix Tuning often works well
   - For best accuracy: Task-dependent, experiment with different methods

2. **How do I visualize which modules are being modified?**
   - Use OpenDelta's visualization tools (see [Visualization & Inspection](#7.1))

3. **Can I combine multiple delta methods?**
   - Yes, but this requires custom implementation and careful consideration of interaction effects

4. **How much memory reduction can I expect with OpenDelta?**
   - Depends on the delta method and model size, but typically 90-99% reduction in trainable parameters

5. **Can I use OpenDelta with custom model architectures?**
   - Yes, but you'll need to manually specify the modules to modify using name-based addressing

Sources: [docs/source/notes/faq.md:1-14](), [opendelta/delta_models/parallel_adapter.py:127-156]()