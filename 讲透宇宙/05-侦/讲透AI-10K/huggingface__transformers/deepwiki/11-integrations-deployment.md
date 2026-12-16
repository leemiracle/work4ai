<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 11 Integrations & Deployment · fetched 2026-11-19 -->

# Integrations & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page maps the main integration and deployment paths in Transformers: connecting model definitions to the wider ecosystem, using PEFT adapters, exporting models, and serving them through the CLI. It is an overview; follow the child pages for implementation details. Transformers describes itself as a model-definition framework used across training frameworks, inference engines, and adjacent modeling libraries. [README.md:71-80]()

## Integration and deployment paths

These paths address different stages of using a model: PEFT supports adapter-based workflows, exporters target deployment formats and runtimes, and the CLI provides commands including serving. The child pages cover each area, plus downstream ecosystem CI. [src/transformers/integrations/peft.py:57-93]() [src/transformers/cli/serve.py:120-152]() [README.md:71-77]()

**Diagram: Deployment topics mapped to code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PEFT_TASK["Adapter fine-tuning"]
        EXPORT_TASK["Model export"]
        SERVING_TASK["CLI serving"]
        ECOSYSTEM_TASK["Downstream ecosystem compatibility"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        PEFT_MIXIN["PeftAdapterMixin"]
        EXPORTERS["exporters/"]
        SERVE["transformers serve"]
        MODEL_MANAGER["ModelManager"]
        ECOSYSTEM["Training frameworks and inference engines"]
    end
    PEFT_TASK --> PEFT_MIXIN
    EXPORT_TASK --> EXPORTERS
    SERVING_TASK --> SERVE
    SERVE --> MODEL_MANAGER
    ECOSYSTEM_TASK --> ECOSYSTEM
```

Sources: [src/transformers/integrations/peft.py:57-93]() [src/transformers/cli/serve.py:120-152]() [src/transformers/cli/serving/model_manager.py:96-123]() [README.md:71-77]()

## 11.1. PEFT & Parameter-Efficient Fine-Tuning

`PeftAdapterMixin` is the model-facing integration point for adapter operations. The PEFT integration tests exercise adapter workflows, including loading and managing adapter state. For details, see [PEFT & Parameter-Efficient Fine-Tuning](#11.1). [src/transformers/integrations/peft.py:46-93]() [tests/peft_integration/test_peft_integration.py:63-81]()

Sources: [src/transformers/integrations/peft.py:46-93]() [tests/peft_integration/test_peft_integration.py:63-81]()

## 11.2. Model Export

Export is a deployment path for targeting formats and runtimes such as ONNX, ExecuTorch, and OpenVINO. The child page covers the `exporters/` subpackage, `ExportConfigMixin`, `TorchExportableModuleForDecoderOnlyLM`, and `exporter_openvino.py`. For details, see [Model Export](#11.2).

Sources: `exporters/` and `exporter_openvino.py` are identified in the child-page scope; line-specific file contents were not provided.

## 11.3. CLI & Serving

The CLI’s `transformers serve` command connects model loading with serving infrastructure, including `ModelManager` and the `cli/serving/` subpackage. For details on serving and other CLI commands, see [CLI & Serving](#11.3). [src/transformers/cli/serve.py:120-152]() [src/transformers/cli/serving/model_manager.py:46-123]()

**Diagram: Serving tasks mapped to serving code**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        START["Start serving"]
        LOAD["Load and manage model"]
        REQUEST["Handle client request"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        SERVE["transformers serve"]
        MODEL_MANAGER["ModelManager"]
        SERVING_PACKAGE["cli/serving/"]
    end
    START --> SERVE
    SERVE --> MODEL_MANAGER
    LOAD --> MODEL_MANAGER
    REQUEST --> SERVING_PACKAGE
```

Sources: [src/transformers/cli/serve.py:120-152]() [src/transformers/cli/serving/model_manager.py:46-123]()

## 11.4. Downstream Ecosystem CI (vLLM, SGLang, TRL)

Downstream ecosystem CI covers caller workflows that run vLLM, SGLang, and TRL test suites against Transformers main to detect compatibility regressions. For details, see [Downstream Ecosystem CI (vLLM, SGLang, TRL)](#11.4). Transformers positions its model definitions as a compatibility point for inference engines and training frameworks. [README.md:71-77]()

Sources: [README.md:71-77]()

## Summary

PEFT, export, and CLI serving are distinct deployment paths; downstream ecosystem CI checks compatibility with external projects. See the child pages for the relevant implementations and workflows. [src/transformers/integrations/peft.py:57-93]() [src/transformers/cli/serve.py:120-152]() [README.md:71-77]()

- [PEFT & Parameter-Efficient Fine-Tuning](#11.1)
- [Model Export](#11.2)
- [CLI & Serving](#11.3)
- [Downstream Ecosystem CI (vLLM, SGLang, TRL)](#11.4)

Sources: [src/transformers/integrations/peft.py:57-93]() [src/transformers/cli/serve.py:120-152]() [README.md:71-77]()

---

