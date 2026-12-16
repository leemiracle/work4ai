<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page Media Upload Pipeline · fetched 2026-11-16 -->

# Media Upload Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/down.sql](_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/down.sql)
- [_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/up.sql](_database/sql/migrations/2026-08-04-205103-0000_alter_media_files_add_maybe_source_job_token/up.sql)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_audio.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_audio.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_image.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_image.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_video.rs](crates/api_clients/artcraft/artcraft_api_defs/src/omni_api/omni_upload_video.rs)
- [crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs](crates/api_clients/kinovi_web_client/src/requests/poll_orders/poll_orders.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_executor.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_executor.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_from_job.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/insert_media_file_generic_from_job.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/generic_insert/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/insert_media_file_from_studio_scene_render.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/insert_media_file_from_studio_scene_render.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_cover_media_file.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_cover_media_file.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/mod.rs](crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/mod.rs)
- [crates/schema/public/enums/src/common/platform_type.rs](crates/schema/public/enums/src/common/platform_type.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/mod.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/mod.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_one_order.rs)
- [crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs](crates/service/job/seedance2_pro_job/src/jobs/order_processing_job/process_successful_audio_job.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/common_web_error.rs](crates/service/web/storyteller_web/src/http_server/common_responses/common_web_error.rs)
- [crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_face_fusion_workflow_handler.rs](crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_face_fusion_workflow_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_live_portrait_workflow_handler.rs](crates/service/web/storyteller_web/src/http_server/deprecated_endpoints/workflows/enqueue/enqueue_live_portrait_workflow_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/upload/upload_snapshot_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/image_studio/upload/upload_snapshot_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_error.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_error.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/upload_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/upload_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_engine_asset_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_engine_asset_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_scene_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_scene_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/extract_and_upload_pmx_files.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/extract_and_upload_pmx_files.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_saved_scene_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_saved_scene_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_scene_snapshot_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_scene_snapshot_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/extract_frames_from_zip.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/extract_frames_from_zip.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/ffmpeg_frames_to_mp4.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/ffmpeg_frames_to_mp4.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/frame_type.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/frame_type.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_new/upload_new_video_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_new/upload_new_video_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_old/upload_video_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_video_old/upload_video_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/model_download/enqueue_gptsovits_model_download_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/model_download/enqueue_gptsovits_model_download_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_audio_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_audio_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_image_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_image_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_video_media_file_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_api/upload/omni_upload_video_media_file_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/helpers/hydrate_router_request.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/omni_api_parity_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/omni_api_parity_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/quicktime_tests.rs](crates/service/web/storyteller_web/src/http_server/endpoints/omni_gen/generate/video/tests/quicktime_tests.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/change_password_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/change_password_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_email_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_email_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_username_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/users/edit_username_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_cover_image.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_cover_image.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/weights/update/update_weight_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/weights/update/update_weight_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/open_zip_archive.rs](crates/service/web/storyteller_web/src/http_server/web_utils/open_zip_archive.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/scoped_temp_dir_creator.rs](crates/service/web/storyteller_web/src/http_server/web_utils/scoped_temp_dir_creator.rs)

</details>



## Purpose and Scope
The Media Upload Pipeline (`crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs:1-15]()) manages the end-to-end ingestion of user uploads, system-generated intermediate assets, 3D models, scenes, studio renders, audio tracks, and images into the `artcraft-services` platform. It provides specialized Actix-web handlers that enforce rate-limiting, authentication/authorization (`read_upload_session`), duplicate prevention via idempotency tokens (`insert_idempotency_token`), mimetype verification, file hashing (`sha256_hash_bytes`), archive extraction (for PMX and studio shots), media validation (`ffprobe` / audio decoders), and specialized database insert builders (`MediaFileInsertBuilder` and `insert_media_file_from_file_upload`).

Sources: 
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/mod.rs:1-16`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:54-156`()

---

## Handler Taxonomy & Route Structure
The upload subsystem exposes granular HTTP endpoints under `/v1/media_files/upload/`, each tailored to a specific asset category:

| Endpoint Route | Handler Function | Primary Responsibilities |
| -------------- | ---------------- | ------------------------ |
| `POST /v1/media_files/upload/image` | `upload_image_media_file_handler` | Ingests JPEGs, PNGs, GIFs, WebP files with optional prompt/batch mapping. |
| `POST /v1/media_files/upload/audio` | `upload_audio_media_file_handler` | Ingests AAC, MP3, OGG, WAV, and FLAC tracks; decodes basic audio metadata. |
| `POST /v1/media_files/upload/new_scene` | `upload_new_scene_media_file_handler` | Saves a new project scene for the first time, returning a persistent `MediaFileToken`. |
| `POST /v1/media_files/upload/new_engine_asset` | `upload_new_engine_asset_media_file_handler` | Uploads engine assets (characters, animations) categorised by `MediaFileEngineCategory`. |
| `POST /v1/media_files/upload/pmx` | `upload_pmx_media_file_handler` | Unpacks MMD PMX model zip archives, extracts texture maps (`.png`, `.tga`), and uploads assets. |
| `POST /v1/media_files/upload/studio_shot` | `upload_studio_shot_media_file_handler` | Accepts zipped render frames, extracts them, and runs `ffmpeg` to encode an MP4 video. |
| `POST /v1/media_files/upload/scene_snapshot` | `upload_scene_snapshot_media_file_handler` | Captures and persists pre-render scene state snapshots. |

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs:102-124`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs:94-116`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_scene_media_file_handler.rs:71-93`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_new_engine_asset_media_file_handler.rs:92-114`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs:84-106`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs:79-101`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_scene_snapshot_media_file_handler.rs:70-92`()

---

## Generic Upload Processing & Control Flow
Generic processing is driven by `process_upload_media_file` and helper utilities. Incoming multipart streams are drained, validated, hashed, checked against Redis rate limiters, and committed via SQL transaction queries.

```mermaid
graph TD
    Client["Client Multipart Request"] -->|POST /v1/media_files/upload/*| Handler[upload_image_media_file_handler]
    Handler -->|Acquire Pool Connection| Pool["server_state.mysql_pool"]
    Handler -->|Authenticate Session| SessionChk["read_upload_session"]
    SessionChk -->|Check Rate Limit| RateLimiter["redis_rate_limiters.file_upload_logged_in"]
    RateLimiter -->|Validate Token| Idempotency["validate_idempotency_token_format"]
    Idempotency -->|Record Token| InsertIdempotency["insert_idempotency_token"]
    InsertIdempotency -->|Drain Stream| Drain["drain_multipart_request"]
    Drain -->|Compute Hash| Hasher["sha256_hash_bytes"]
    Hasher -->|Validate Mimetype| MimeChk["get_mimetype_for_bytes"]
    MimeChk -->|Persist Metadata| DBInsert["insert_media_file_from_file_upload"]
    DBInsert -->|Return Token| Success["UploadSuccessResponse"]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:54-156`(), `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs:120-167`()*

---

## Specialized Media Handlers

### 1. Image and Audio Uploads
Image (`upload_image_media_file_handler`) and audio (`upload_audio_media_file_handler`) handlers enforce strict MIME whitelist validations (`ALLOWED_MIME_TYPES`). Audio processing extracts basic properties (duration, bitrate, sample rate) using `decode_basic_audio_bytes_info` from the `media` crate.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_image_media_file_handler.rs:92-124`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_audio_media_file_handler.rs:75-116`()

### 2. PMX 3D Archives & Engine Assets
PMX model uploads (`upload_pmx_media_file_handler`) require moderator privileges (`require_moderator`) and process zip archives via `extract_and_upload_pmx_files`. 

```mermaid
graph TD
    UploadReq["upload_pmx_media_file_handler"] -->|Require Moderator| ModCheck["require_moderator"]
    ModCheck -->|Extract Zip Archive| ZipProc["extract_and_upload_pmx_files"]
    ZipProc -->|Check Mime Type| MimeVal["get_mimetype_for_bytes"]
    MimeVal -->|Iterate Entries| ZipArchive["zip::ZipArchive"]
    ZipArchive -->|Filter Relevant Files| FilterEnt["get_relevant_zip_entries"]
    FilterEnt -->|Keep Largest PMX| LargestPmx["keep_only_largest_pmx_file"]
    LargestPmx -->|Upload Assets to Bucket| BucketClient["LegacyBucketClient::upload_file_with_content_type"]
    BucketClient -->|Hash Check| ShaHash["sha256_hash_bytes"]
    ShaHash -->|Insert DB Record| InsertSpec["insert_media_file_from_file_upload"]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/upload_pmx_media_file_handler.rs:102-170`(), `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_pmx/extract_and_upload_pmx_files.rs:41-146`()*

### 3. Studio Shots & Video Rendering
Studio renders (`upload_studio_shot_media_file_handler`) accept zip archives containing rendered frame sequences. The pipeline extracts frames using `extract_frames_from_zip`, compiles them into an MP4 container using `ffmpeg_frames_to_mp4`, hashes the resulting file with `sha256_hash_file`, and persists the record via `insert_media_file_from_studio_scene_render`.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/upload_studio_shot_media_file_handler.rs:97-162`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/extract_frames_from_zip.rs:1-40`()
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_studio_shot/ffmpeg_frames_to_mp4.rs:1-50`()

---

## Validation, Idempotency & Hashing
To prevent duplicate uploads and protect storage infrastructure, the pipeline enforces several mandatory validation stages:
- **Idempotency Token Format**: Checked against strict UUID requirements using `validate_idempotency_token_format`.
- **Database Idempotency Locking**: Recorded immediately via `insert_idempotency_token`.
- **Content Integrity**: Computed via SHA-256 (`sha256_hash_bytes` / `sha256_hash_file`).
- **Rate Limiting**: Differentiated between anonymous and authenticated callers (`redis_rate_limiters.file_upload_logged_in` vs `file_upload_logged_out`).

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:81-115`()
- `crates/service/web/storyteller_web/src/http_server/validations/validate_idempotency_token_format/`()

---

## Insert Builders & Database Persistence
Finalized media assets are written to MySQL using dedicated insert query builders (`mysql_queries` crate). Depending on the origin category, handlers utilize either `MediaFileInsertBuilder` for generic files or `insert_media_file_from_file_upload` / `insert_media_file_from_studio_scene_render` for specialized asset classes.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/upload_generic/process_upload_media_file.rs:20-22`()
- `crates/schema/database/mysql_queries/src/queries/media_files/create/insert_builder/media_file_insert_builder.rs`()
- `crates/schema/database/mysql_queries/src/queries/media_files/create/specialized_insert/insert_media_file_from_file_upload.rs`()

---

