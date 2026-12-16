<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page CDN Links & Media Domains · fetched 2026-11-16 -->

# CDN Links & Media Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-d6dfca49327b2b31078517c5926ae51cc2490b17d8c94a97fefd3decdf8e5664.json](.sqlx/query-d6dfca49327b2b31078517c5926ae51cc2490b17d8c94a97fefd3decdf8e5664.json)
- [crates/api_clients/artcraft/artcraft_api_defs/src/jobs/list_session_jobs.rs](crates/api_clients/artcraft/artcraft_api_defs/src/jobs/list_session_jobs.rs)
- [crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs](crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs)
- [crates/lib/actix_cors_configs/src/configs/fakeyou.rs](crates/lib/actix_cors_configs/src/configs/fakeyou.rs)
- [crates/lib/actix_cors_configs/src/configs/mod.rs](crates/lib/actix_cors_configs/src/configs/mod.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller.rs](crates/lib/actix_cors_configs/src/configs/storyteller.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_board.rs](crates/lib/actix_cors_configs/src/configs/storyteller_board.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_render.rs](crates/lib/actix_cors_configs/src/configs/storyteller_render.rs)
- [crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs](crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs)
- [crates/lib/actix_cors_configs/src/configs/tauri.rs](crates/lib/actix_cors_configs/src/configs/tauri.rs)
- [crates/lib/actix_cors_configs/src/cors.rs](crates/lib/actix_cors_configs/src/cors.rs)
- [crates/lib/actix_cors_configs/src/deployed_desktop_client_origin_tests.rs](crates/lib/actix_cors_configs/src/deployed_desktop_client_origin_tests.rs)
- [crates/lib/domains/src/fakeyou.rs](crates/lib/domains/src/fakeyou.rs)
- [crates/lib/domains/src/lib.rs](crates/lib/domains/src/lib.rs)
- [crates/lib/domains/src/storyteller.rs](crates/lib/domains/src/storyteller.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/batch_get_inference_job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/batch_get_inference_job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/get_inference_job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/job_status.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/job_status.rs)
- [crates/schema/database/mysql_queries/src/queries/generic_inference/web/list_session_jobs.rs](crates/schema/database/mysql_queries/src/queries/generic_inference/web/list_session_jobs.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs](crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs)
- [crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_elastic_search_backfill_using_cursor.rs](crates/schema/database/mysql_queries/src/queries/media_files/list/list_media_files_for_elastic_search_backfill_using_cursor.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/get_first_imageref_for_prompt.rs)
- [crates/schema/database/mysql_queries/src/queries/prompt_context_items/mod.rs](crates/schema/database/mysql_queries/src/queries/prompt_context_items/mod.rs)
- [crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs](crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs)
- [crates/schema/public/enums/src/by_table/media_files/media_file_type.rs](crates/schema/public/enums/src/by_table/media_files/media_file_type.rs)
- [crates/service/job/deprecated/inference_job/src/job/job_types/format_conversion/fbx_to_gltf/process_job.rs](crates/service/job/deprecated/inference_job/src/job/job_types/format_conversion/fbx_to_gltf/process_job.rs)
- [crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs](crates/service/job/worldlabs_job/src/process_job/process_successful_job.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/cover_image_links.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/cover_image_links.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/mod.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs](crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs](crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/utils/estimates/estimate_job_progress.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_batch_generated_redux_media_files_handler.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/list/list_batch_generated_redux_media_files_handler.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/attach_prompt_imageref_cover.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/mod.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_glb_payload.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs](crates/service/web/storyteller_web/src/http_server/endpoints/webhooks/fal/process_success/process_model_mesh_payload.rs)
- [crates/service/web/storyteller_web/src/http_server/web_utils/bucket_urls/bucket_url_from_str_path.rs](crates/service/web/storyteller_web/src/http_server/web_utils/bucket_urls/bucket_url_from_str_path.rs)

</details>



### Purpose & Scope
This page details the media domain abstraction, Content Delivery Network (CDN) URL resolution, bucket path translation, and the generation of derived asset links (such as video thumbnails and cover images) across the backend services. It covers how `MediaDomain` selects between product families (FakeYou and Storyteller), how `cdn_link.rs` maps environments to production or development R2/CDN endpoints, and how API responses format these paths for client consumption.

---

## 1. MediaDomain Resolution & Environment Handling

The backend supports multiple product surfaces under a unified media backend. The `MediaDomain` enum distinguishes whether a request originates from or targets the FakeYou or Storyteller product lines [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:5-10](). Regardless of the domain variant, Storyteller media assets are currently served from the underlying FakeYou CDN infrastructure [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:14-16]().

```mermaid
graph TD
    sub:HttpRequest["HttpRequest"] -->|parsed by| fnGetMediaDomain["get_media_domain"]
    fnGetMediaDomain -->|returns| enumMediaDomain["MediaDomain"]
    enumMediaDomain -->|passed to| fnNewCdnUrl["MediaDomain::new_cdn_url"]
    fnNewCdnUrl -->|references| constFakeYouCDN["FAKEYOU_CDN"]
    
    sub:ServerEnvironment["ServerEnvironment"] -->|combined with| enumMediaDomain
    enumMediaDomain --> fnCdnDomain["cdn_domain"]
    fnCdnDomain -->|resolves to| domainTarget["Domain"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Natural Language to Code Entity Space mapping for `MediaDomain` and CDN URL resolution.*

Sources: 
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:5-23`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs`

---

## 2. CDN Link Construction & Domain Routing

CDN hosts and URLs are computed dynamically based on the active `MediaDomain` and the `ServerEnvironment` (Development vs. Production) [crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs]().

*   **Production CDN:** Maps to `FAKEYOU_CDN` (`https://cdn-2.fakeyou.com`) for both `MediaDomain::FakeYou` and `MediaDomain::Storyteller` [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:14-16]().
*   **Development CDN:** For development environments, media is served from a Cloudflare R2 staging bucket, `FAKEYOU_DEV_CDN` (`https://pub-c8a4a5bdbdb048f286b77bdf9f786ff2.r2.dev`) [crates/lib/domains/src/fakeyou.rs]().

```rust
// Core functions defined in crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs
pub fn get_cdn_host(media_domain: MediaDomain, server_environment: ServerEnvironment) -> &'static str {
  cdn_domain(media_domain, server_environment).https_link_without_path()
}

pub fn new_cdn_url(media_domain: MediaDomain, server_environment: ServerEnvironment) -> Url {
  cdn_domain(media_domain, server_environment).https_url().clone()
}
```

CORS policies are explicitly configured to allow cross-origin media fetching and API coordination across all designated frontends, desktop clients (`tauri.rs`), and studio domains (`storyteller.rs`) [crates/lib/actix_cors_configs/src/cors.rs:36-90](). The `actix_cors_configs` crate contains modules for various applications and services, such as `artcraft_desktop` [crates/lib/actix_cors_configs/src/configs/artcraft_desktop.rs](), `storyteller` [crates/lib/actix_cors_configs/src/configs/storyteller.rs](), `storyteller_studio` [crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs](), and `tauri` [crates/lib/actix_cors_configs/src/configs/tauri.rs](). These configurations ensure that requests from these origins are properly handled.

Sources:
- `crates/lib/actix_cors_configs/src/cors.rs:36-90`
- `crates/lib/actix_cors_configs/src/configs/mod.rs:1-15`
- `crates/lib/actix_cors_configs/src/configs/tauri.rs:1-11`
- `crates/lib/actix_cors_configs/src/configs/storyteller.rs:1-65`
- `crates/lib/actix_cors_configs/src/configs/storyteller_studio.rs:1-24`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/cdn_link.rs`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_domain.rs:14-16`
- `crates/lib/domains/src/fakeyou.rs`
- `crates/lib/domains/src/storyteller.rs:1-38`

---

## 3. Bucket URL Construction & Media Files API Integration

When jobs complete successfully, API responses populate `MediaLinks` structures via `MediaLinksBuilder` [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs:120-135](). These builders take raw bucket paths (such as `MediaFileBucketPath`) and prepend the appropriate CDN domain root. The `get_media_domain` helper function determines the correct `MediaDomain` based on the incoming `HttpRequest` [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs]().

```mermaid
graph TD
    dbRecord["GenericInferenceJobStatus"] -->|processed by| fnGetStatus["get_inference_job_status_handler"]
    fnGetStatus -->|extracts domain| fnGetMediaDomain["get_media_domain"]
    fnGetMediaDomain -->|supplies| structMediaDomain["MediaDomain"]
    structMediaDomain -->|builds links| classMediaLinksBuilder["MediaLinksBuilder"]
    classMediaLinksBuilder -->|outputs| responsePayload["ResultDetailsResponse"]
    responsePayload -->|contains| structMediaLinks["MediaLinks"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Data flow for converting database job records into API responses containing CDN `MediaLinks`.*

The `list_session_jobs_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:120-128]() and `batch_get_inference_job_status_handler` [crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs:125-139]() also utilize this pattern to construct media links for job results.

Sources:
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/get_inference_job_status_handler.rs:120-135`
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/list/list_session_jobs_handler.rs:120-128`
- `crates/service/web/storyteller_web/src/http_server/endpoints/inference_job/get/batch_get_inference_job_status_handler.rs:125-139`
- `crates/service/web/storyteller_web/src/http_server/endpoints/media_files/helpers/get_media_domain.rs`

---

## 4. Cover Images and Thumbnail Versions

Media assets managed through the platform often require secondary representations, including scaled preview images, static cover art, and animated video thumbnails.

*   **Video Thumbnails (`VideoThumbnailInfo`):** Generated asynchronously via background worker jobs (`video_thumbnail_job`) and linked via structured metadata to allow clients to render timeline previews without loading full-resolution video streams [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_links_builder.rs]().
*   **Cover Images:** Managed via `weights_cover_image_details.rs` and `media_file_cover_image_details.rs`, providing dedicated database fields and CDN URL resolution routines for model weights, folder icons, and user-uploaded cover art [crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs](), [crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs](). The `MediaFileType` enum defines various media types, including `Jpg`, `Png`, `Mp4`, etc., which are relevant for determining appropriate cover image and thumbnail generation strategies [crates/schema/public/enums/src/by_table/media_files/media_file_type.rs:95-105]().

Sources:
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/weights_cover_image_details.rs`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_file_cover_image_details.rs`
- `crates/service/web/storyteller_web/src/http_server/common_responses/media/media_links_builder.rs`
- `crates/schema/public/enums/src/by_table/media_files/media_file_type.rs:95-105`

---

