<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · extra page Skill Reference Library · fetched 2026-11-22 -->

# Skill Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/references/ddm_pytorch2.patch](agentic/ds-sop-skills/deepstream-sop/references/ddm_pytorch2.patch)
- [agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt](agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md](agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md](agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md](agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md](agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md)

</details>



## Purpose and Scope

The Skill Reference Library is the central catalog of reference documents (`skill_01` through `skill_18`) and code templates used by the `deepstream-sop` agentic skill to generate, configure, and validate the real-time DeepStream Standard Operating Procedure (SOP) monitoring microservice. This library provides deterministic guidelines, architecture maps, and critical implementation rules for every module in `nvds_action_detector/`.

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-28]()`, `[agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt:1-44]()`

---

## Catalog of Skill Reference Documents (`skill_01`..`skill_18`)

The `deepstream-sop` skill organizes architectural specifications into modular reference documents. Each reference document governs a specific subsystem of the inference microservice.

| Skill / Reference ID | Target Module / Path | Core Responsibility & Critical Rules |
|----------------------|----------------------|--------------------------------------|
| `skill_01` | `nvds_action_detector/api_server.py` | FastAPI endpoints, OpenAPI schema, content-type validation, and `MANAGER_INIT_IN_MAIN` startup pattern `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-48]()`. |
| `skill_02` | `nvds_action_detector/api_types.py` | Pydantic request/response models for chat completions, file uploads, metrics, and metadata `[agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt:19-19]()`. |
| `skill_03` | `nvds_action_detector/ds_3d_action_pipeline.py` | DeepStream GStreamer pipeline, `nvstreammux`, `nvdspreprocess`, Triton CAPI DDM node, and zero-copy frame retrieval `[agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-36]()`. |
| `skill_04` | `nvds_action_detector/vllm_inference.py` | vLLM client integration, Qwen-VL tensor batching, and video prompt preprocessing `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:5-10]()`. |
| `skill_05` | `nvds_action_detector/triton_model_repo/` | Triton model repository, DDM-Net runtime configuration (`config_template.pbtxt`), and TensorRT export `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:21-37]()`. |
| `skill_06` | `nvds_action_detector/ds_sop_process.py` | `SOPProcessManager` and `SOPVideoProcessor` orchestrating the 4-stage pipeline, thread pools, and lifecycle management `[agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-32]()`. |
| `skill_07` | `nvds_action_detector/sop_step_checker.py` | SOP step compliance checking, state machine validation, unordered/skippable group handling `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:11-13]()`. |
| `skill_08` | `nvds_action_detector/missing_number_detector.py` | Cycle detection algorithm with 3 configurable thresholds for action sequence completeness `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:11-11]()`. |
| `skill_09` | `nvds_action_detector/messager.py` | Kafka message producer integration using `create_producer()` and protobuf serialization `[agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:58-60]()`. |
| `skill_10` | `nvds_action_detector/ds_logger.py` | Logging utility exporting `get_logger = setup_logger` to prevent `AttributeError` on module import `[agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:63-67]()`. |
| `skill_11` | `nvds_action_detector/utils.py` | Helper functions including `TimeMeasure`, `SafeThreadEventLoop`, and `get_media_info_gst` `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:9-11]()`. |
| `skill_12` | `docker/Docker.build` & manifests | Container build files, multi-stage dependency setup, and entrypoint configuration `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:26-31]()`. |
| `skill_13` | `tests/test_api_endpoints.py` | Integration test suite verifying FastAPI endpoints, streaming responses, and health probes `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:31-33]()`. |
| `skill_14` | Implementation Checklist | Master checklist defining verbatim vs adaptable files, required build rules, and verification steps `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:1-93]()`. |
| `skill_15` | Runtime Benchmarking & Evals | Latency measurement (TTFC, C2C) and camera Emulation configurations (`Emulation_0815-0000.pfs`) `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:37-39]()`. |
| `skill_16` | Protobuf Schema (`protos/`) | Protobuf definitions (`nv.proto`, `ext.proto`) compiled to Python modules during container build `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:15-18]()`. |
| `skill_17` | Custom Postprocessing (`custom_postprocess/`) | C++ DeepStream tensor postprocessing plugin (`nvds_custom_postprocess_tensor.cpp`) and Makefile `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:12-15]()`. |
| `skill_18` | RTSP Streaming Output | Optional opt-in GStreamer `tee1` tap, `GstRtspServer` integration, and encoder selection `[agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:92-112]()`. |

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-28](), [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-36](), [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-32](), [agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:1-93]()`

---

## Natural Language Space to Code Entity Space

The following diagram bridges high-level natural language skill requirements to exact Python code entities and microservice components within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["FastAPI Endpoints & Lifecycle"]
        NL2["DeepStream GEBD Pipeline"]
        NL3["SOP Process Orchestrator"]
    end

    subgraph "CodeEntitySpace"
        CE1["nvds_action_detector/api_server.py"]
        CE2["nvds_action_detector/ds_3d_action_pipeline.py"]
        CE3["nvds_action_detector/ds_sop_process.py"]
        CE4["nvds_action_detector/sop_step_checker.py"]
        CE5["nvds_action_detector/vllm_inference.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> CE4
    CE3 --> CE5

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-48](), [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-36](), [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-32]()`

---

## Implementation Checklist and Package Manifest

To ensure reproducible builds, the skill library categorizes files into three distinct implementation classes: files copied verbatim, adaptable reference templates, and generated code components.

### File Classification Matrix

```mermaid
graph TD
    subgraph "PackageManifest"
        M1["Verbatim Files"] --> F1["vllm_inference.py"]
        M1 --> F2["utils.py"]
        M1 --> F3["missing_number_detector.py"]
        M1 --> F4["sop_step_checker.py"]
        
        M2["Adaptable Templates"] --> T1["Dockerfile.build"]
        M2 --> T2["compose.yaml"]
        M2 --> T3["messager.py"]
        
        M3["Generated Components"] --> G1["api_server.py"]
        M3 --> G2["ds_3d_action_pipeline.py"]
        M3 --> G3["ds_sop_process.py"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

The package manifest (`package_file_list.txt`) explicitly defines every file copied into the container work directory (`/opt/nvidia/nvds_sop/`) during the build phase via `copy_sources.sh`.

```
nvds_action_detector/__init__.py
nvds_action_detector/api_server.py
nvds_action_detector/api_types.py
nvds_action_detector/ds_3d_action_pipeline.py
nvds_action_detector/ds_logger.py
nvds_action_detector/ds_sop_process.py
nvds_action_detector/messager.py
nvds_action_detector/missing_number_detector.py
nvds_action_detector/sop_step_checker.py
nvds_action_detector/utils.py
nvds_action_detector/vllm_inference.py
nvds_action_detector/custom_postprocess/nvds_custom_postprocess_tensor.cpp
nvds_action_detector/custom_postprocess/Makefile
nvds_action_detector/protos/__init__.py
nvds_action_detector/protos/nv.proto
nvds_action_detector/protos/ext.proto
nvds_action_detector/triton_model_repo/ddm/1/ddm_net.py
nvds_action_detector/triton_model_repo/ddm/1/model.py
nvds_action_detector/triton_model_repo/ddm/config_template.pbtxt
scripts/tensorrt/export_ddm_to_tensorrt.py
start_server.sh
license.txt
configs/actions.json
configs/vlm_prompts.txt
configs/nvds_inference_template.txt
configs/nvds_preprocess_template.txt
configs/Emulation_0815-0000.pfs
tests/test_api_endpoints.py
```

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt:1-44](), [agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:1-100]()`

---

