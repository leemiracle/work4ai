<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 3 Generation Platform (OmniGen / OmniAPI) · fetched 2026-11-16 -->

# Generation Platform (OmniGen / OmniAPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs](crates/api_clients/artcraft/artcraft_router/src/api/router_video_model.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/kinovi_batch_tests.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/mod.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p0_mini/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/build.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_2p5_u/cost.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs)
- [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs](crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/video_generation_request.rs)
- [crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs](crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_model_type.rs](crates/schema/public/enums/src/common/generation/common_model_type.rs)
- [crates/schema/public/enums/src/common/generation/common_video_model.rs](crates/schema/public/enums/src/common/generation/common_video_model.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/happy_horse_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/mod.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/by_type/seedance_2p5_video_models.rs)
- [crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs](crates/service/web/storyteller_web/src/configs/omni_gen/video_models/video_models.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/seedance_2p5/seedance_2p5_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/shared_utils/video/validate_kinovi_batch_count.rs)

</details>



## Purpose and Scope

The Generation Platform serves as the unified backend engine for multimodal AI asset creation within `artcraft-services`, covering video, image, 3D, splat, and audio generation. It coordinates request validation, dynamic credit-based cost estimation, provider routing, secure billing, asynchronous job tracking, and external webhook ingestion.

This platform exposes two primary HTTP endpoint families:
- **`omni_gen`**: Unified endpoints utilized by web sessions (cookies) and internal clients [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87]().
- **`omni_api`**: API-key authenticated endpoints tailored for external developers, featuring URL-based media input ingestion [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111]().

As a parent page, this document outlines the core architecture and high-level request lifecycle. Detailed subsystem implementations are delegated to child pages.

```mermaid
title "Generation Request Lifecycle Architecture"

subgraph "Entrypoints"
  OmniGenRoute["omni_gen_video_generate_handler"]
  OmniApiRoute["omni_api_video_generate_handler"]
end

subgraph "Core Processing"
  Validate["validate_video_request"]
  CostEst["omni_gen_video_cost_handler"]
  Pipeline["run_pipeline_v2"]
end

subgraph "Routing & Providers"
  Builder["GenerateVideoRequestBuilder"]
  Router["RouterProvider"]
end

OmniGenRoute --> Validate
OmniApiRoute --> Validate
Validate --> CostEst
CostEst --> Pipeline
Pipeline --> Builder
Builder --> Router
```

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90()`

---

## 3.1 Video Generation Pipeline

The video generation subsystem processes text-to-video and image-to-video requests across multiple model families, including Seedance (2.0, 2.5), Kling, Veo, Sora, and Grok. Requests undergo strict parameter hydration and validation via `validate_video_request` before being dispatched through `run_pipeline_v2` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90]().

The pipeline manages batch limits, keyframe constraints, and reference media bindings without holding database connections open during long-running external inference calls.

For details, see [Video Generation Pipeline](#3.1).

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:51-51()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90()`

---

## 3.2 Image, 3D & Audio Generation

In addition to video, the platform handles diverse generative modalities defined under `CommonModelType` [crates/schema/public/enums/src/common/generation/common_model_type.rs:19-33](). This includes state-of-the-art image synthesis and editing models (GPT Image, Nano Banana, Seedream, Flux, Recraft), 3D mesh and splat endpoints, and audio generation handlers. Each modality supports specific constraint validation and pricing models.

For details, see [Image, 3D & Audio Generation](#3.2).

Sources:
- `crates/schema/public/enums/src/common/generation/common_model_type.rs:19-33()`

---

## 3.3 artcraft_router & Provider Clients

The `artcraft_router` crate acts as the abstraction layer between unified API requests and underlying vendor execution targets [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76](). Using `GenerateVideoRequestBuilder`, requests are mapped to specific provider modules (`RouterProvider::Artcraft`, `RouterProvider::KinoviWeb`, `RouterProvider::Fal`, `RouterProvider::GrokApi`). Provider clients handle payload serialization, authentication, and response parsing.

For details, see [artcraft_router & Provider Clients](#3.3).

Sources:
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76()`

---

## 3.4 Cost Estimation & Credits

The billing architecture operates on a credit model where 1 credit equals 1 USD cent (`100 credits = $1.00`) [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:1-4](). The platform provides real-time pricing quotes via endpoints like `omni_gen_video_cost_handler` and `estimate_video_cost_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84](). Costs are computed using exact integer or precise floating-point pricing functions that account for resolution, duration, batch size, and reference video input seconds [crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:21-30](). Wallet debits occur synchronously prior to dispatch, with automated refunds issued upon API execution failure.

For details, see [Cost Estimation & Credits](#3.4).

Sources:
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/providers/artcraft/seedance_common.rs:1-30()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/generate/cost_estimate/video/estimate_video_cost_handler.rs:33-78()`

---

## 3.5 Inference Jobs & Webhooks

Asynchronous generation tasks are tracked in the database using the `generic_inference_jobs` schema (`InferenceModelType`) [crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs:14-29](). Status and progress poll endpoints allow clients to monitor active jobs. Furthermore, webhook handlers process asynchronous success and failure callbacks from external vendors (such as Fal and Beeble), recording debug logs and triggering wallet refunds when necessary.

For details, see [Inference Jobs & Webhooks](#3.5).

Sources:
- `crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs:14-29()`

---

```mermaid
title "Generation Platform Component Mapping"

subgraph "API Layer"
  OmniGen["omni_gen_video_generate_handler"]
  OmniApi["omni_api_video_generate_handler"]
  CostHandler["omni_gen_video_cost_handler"]
end

subgraph "Business Logic & Routing"
  Pipeline["run_pipeline_v2"]
  Builder["GenerateVideoRequestBuilder"]
  SeedanceCost["seedance_2p5_usd_cents"]
end

subgraph "Persistence & Schema"
  InferenceJobs["generic_inference_jobs"]
  ModelTypes["InferenceModelType"]
end

OmniGen --> Pipeline
OmniApi --> Pipeline
CostHandler --> SeedanceCost
Pipeline --> Builder
Builder --> InferenceJobs
InferenceJobs --> ModelTypes
```

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/omni_gen_video_generate_handler.rs:41-87()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/generate/video/omni_api_video_generate_handler.rs:44-111()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/cost/video/omni_gen_video_cost_handler.rs:33-84()`
- `crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/pipeline_v2/run_pipeline_v2.rs:55-90()`
- `crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/generate_video_request_builder.rs:1-76()`
- `crates/schema/public/enums/src/by_table/generic_inference_jobs/inference_model_type.rs:14-29()`

---

