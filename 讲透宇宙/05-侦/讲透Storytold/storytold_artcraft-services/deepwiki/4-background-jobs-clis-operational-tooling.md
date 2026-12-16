<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 4 Background Jobs, CLIs & Operational Tooling · fetched 2026-11-16 -->

# Background Jobs, CLIs & Operational Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs](crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs](crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs](crates/lib/ffmpeg_utils/src/ffmpeg/run_thumbnail_ffmpeg.rs)
- [crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs](crates/lib/ffmpeg_utils/src/ffmpeg/webp_ffmpeg_binary.rs)
- [crates/service/job/video_thumbnail_job/Cargo.toml](crates/service/job/video_thumbnail_job/Cargo.toml)
- [crates/service/job/video_thumbnail_job/README.md](crates/service/job/video_thumbnail_job/README.md)
- [crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env](crates/service/job/video_thumbnail_job/config/video-thumbnail-job.development.env)
- [crates/service/job/video_thumbnail_job/src/job/main_loop.rs](crates/service/job/video_thumbnail_job/src/job/main_loop.rs)
- [crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs](crates/service/job/video_thumbnail_job/src/job/memory_monitor.rs)
- [crates/service/job/video_thumbnail_job/src/job/mod.rs](crates/service/job/video_thumbnail_job/src/job/mod.rs)
- [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs](crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs)
- [crates/service/job/video_thumbnail_job/src/job_dependencies.rs](crates/service/job/video_thumbnail_job/src/job_dependencies.rs)
- [crates/service/job/video_thumbnail_job/src/main.rs](crates/service/job/video_thumbnail_job/src/main.rs)
- [crates/service/job/video_thumbnail_job/src/startup/mod.rs](crates/service/job/video_thumbnail_job/src/startup/mod.rs)

</details>





This page provides a high-level overview of asynchronous background workers, production command-line interfaces (CLIs), observability integrations, metrics dashboards, and deployment packaging within the `artcraft-services` monorepo. 

For deep technical dives into specific operational subsystems, refer to the child pages:
- [Job Services](#4.1) — Details on `video_thumbnail_job`, `seedance2_pro_job`, and helper libraries.
- [Production CLIs](#4.2) — Details on `support-tool`, backfill scripts, and maintenance utilities.
- [Observability: Logging, Pager & Metrics](#4.3) — Details on tracing, NewRelic, Rootly alerts, and Datadog dashboards.
- [Deployment & CI](#4.4) — Details on container builds, GitHub Actions, Netlify, and exclusion ban lists.

```mermaid
graph TD
    subgraph "Job Services"
        VTJ["video-thumbnail-job<br><i>crates/service/job/video_thumbnail_job</i>"]
        S2J["seedance2-pro-job<br><i>crates/service/job/seedance2_pro_job</i>"]
    end

    subgraph "Operational Tooling"
        ST["support-tool<br><i>crates/cli/production/support-tool</i>"]
        DB["db-backfill / db-cleanup<br><i>crates/cli/production/</i>"]
    end

    subgraph "Data & Infra"
        DBPool[("(MySqlPool)<br><i>sqlx::MySqlPool</i>")]
        Bucket["LegacyBucketClient<br><i>cloud_storage</i>"]
        PagerClient["Pager<br><i>pager::client::pager</i>"]
    end

    VTJ --> DBPool
    VTJ --> Bucket
    VTJ --> PagerClient
    ST --> DBPool
```
Sources: `crates/service/job/video_thumbnail_job/src/main.rs:47-198`, `crates/cli/production/support-tool/src/commands/run.rs:1-42`

---

## 4.1 Job Services

Asynchronous background jobs run independently of the core `storyteller-web` HTTP monolith to handle heavy tasks such as video thumbnail generation, external API provider synchronization, and user spend analytics aggregation. These services bootstrap database connections via `sqlx` and poll internal tables for pending work items.

The `video-thumbnail-job` worker demonstrates this architecture by consuming video assets from S3-compatible buckets, invoking `ffmpeg` via blocking threads to extract frames and build previews, and updating state back into MySQL [crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154](). Workers incorporate dedicated retry caching, exponential backoff, memory monitoring (`cgroup` v2 inspection), and sharding support (`NUMBER_OF_SHARDS` / `SHARD_INDEX`) to distribute load across multi-pod Kubernetes deployments [crates/service/job/video_thumbnail_job/src/main.rs:106-163](). The `ffmpeg_utils` crate provides helper functions like `ffmpeg_video_first_frame_to_jpg_thumbnail`, `ffmpeg_video_gif_preview`, and `ffmpeg_video_webp_preview` for media processing [crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:1-8]().

```mermaid
graph TD
    Main["main()<br><i>video_thumbnail_job/src/main.rs</i>"] --> ML["main_loop()<br><i>job/main_loop.rs</i>"]
    ML --> Batch["run_batch_cycle()<br><i>job/main_loop.rs</i>"]
    Batch --> ListQ["list_video_media_files_without_thumbnails_for_job()<br><i>mysql_queries</i>"]
    Batch --> Proc["process_single_media_file()<br><i>job/process_single_media_file.rs</i>"]
    Proc --> Down["download_video()"]
    Proc --> FFM_JPG["spawn_blocking(ffmpeg_video_first_frame_to_jpg_thumbnail)<br><i>ffmpeg_utils/ffmpeg_video_first_frame_to_jpg_thumbnail.rs</i>"]
    Proc --> FFM_GIF["spawn_blocking(ffmpeg_video_gif_preview)<br><i>ffmpeg_utils/ffmpeg_video_gif_preview.rs</i>"]
    Proc --> FFM_WEBP["spawn_blocking(ffmpeg_video_webp_preview)<br><i>ffmpeg_utils/ffmpeg_video_webp_preview.rs</i>"]
    Proc --> Up["LegacyBucketClient::upload_filename()<br><i>cloud_storage</i>"]
```
Sources: `crates/service/job/video_thumbnail_job/src/main.rs:47-198`, `crates/service/job/video_thumbnail_job/src/job/main_loop.rs:21-121`, `crates/service/job/video_thumbnail_job/src/job/process_single_media_file.rs:32-154`, `crates/lib/ffmpeg_utils/src/ffmpeg/mod.rs:1-9`, `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_first_frame_to_jpg_thumbnail.rs:1-12`, `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_gif_preview.rs:1-12`, `crates/lib/ffmpeg_utils/src/ffmpeg/ffmpeg_video_webp_preview.rs:1-12`

For details, see [Job Services](#4.1).

---

## 4.2 Production CLIs

Operational tasks, data migrations, safety backfills, and direct vendor inspection utilities are structured as standalone binary crates housed under `crates/cli/production/`. 

The primary administrative binary is `support-tool`, which provides a structured command hierarchy for interacting with external generation platforms (such as the direct Kinovi API or the internal Omni API) and running support audits [crates/cli/production/support-tool/src/commands/run.rs:15-32](). Argument normalization allows underscores to be omitted in subcommand inputs, easing operational friction during incident response [crates/cli/production/support-tool/AGENTS.md:37-38](). Other CLI targets handle Elasticsearch index re-indexing, bulk database cleanups, and development environment data seeding.

For details, see [Production CLIs](#4.2).

Sources: `crates/cli/production/support-tool/src/commands/run.rs:1-42`, `crates/cli/production/support-tool/AGENTS.md:1-75`

---

## 4.3 Observability: Logging, Pager & Metrics

Reliability across background workers and HTTP APIs is maintained via structured logging (`easyenv`, `log`), distributed trace identifiers, and automated alerting integrations. 

Critical infrastructure failures invoke the internal `pager` crate, spawning dedicated OS threads (`std::thread::spawn`) to execute blocking condition-variable loops (`pager_worker.run()`) without starving the `tokio` asynchronous runtime [crates/service/job/video_thumbnail_job/src/main.rs:165-175](). Metrics emission integrates with Datadog dashboards located in `_metrics/`, while APM tracing leverages vendor SDKs like NewRelic. The `JobStats` struct [crates/service/job/video_thumbnail_job/src/job_dependencies.rs:5]() tracks success and failure counts for jobs, which can be used for metrics.

For details, see [Observability: Logging, Pager & Metrics](#4.3).

Sources: `crates/service/job/video_thumbnail_job/src/main.rs:165-175`, `crates/service/job/video_thumbnail_job/src/job/alert_on_error.rs:1-20`, `crates/service/job/video_thumbnail_job/src/job_dependencies.rs:5`

---

## 4.4 Deployment & CI

Containerization and continuous delivery workflows orchestrate the compilation, packaging, and publishing of Rust microservices, job runners, and frontend assets.

Dockerfiles build container images using workspace-level dependency acceleration (`workspace-build-acceleration` via cargo-hakari) [crates/service/job/video_thumbnail_job/Cargo.toml:19-20](). GitHub Actions workflows handle CI testing, semantic tagging, and registry publishing, while Netlify manages frontend SPA deployments. Strict binary inclusion and exclusion lists (`includes/` and `container_includes`) prevent unauthorized code or secrets from leaking into production artifacts.

For details, see [Deployment & CI](#4.4).

Sources: `crates/service/job/video_thumbnail_job/Cargo.toml:1-51`

---

