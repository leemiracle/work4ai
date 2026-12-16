<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs](crates/build/re_types_builder/src/codegen/docs/snippets_ref.rs)
- [crates/store/re_chunk_store/src/events.rs](crates/store/re_chunk_store/src/events.rs)
- [crates/store/re_chunk_store/src/gc.rs](crates/store/re_chunk_store/src/gc.rs)
- [crates/store/re_chunk_store/src/lib.rs](crates/store/re_chunk_store/src/lib.rs)
- [crates/store/re_chunk_store/src/lineage.rs](crates/store/re_chunk_store/src/lineage.rs)
- [crates/store/re_chunk_store/src/query.rs](crates/store/re_chunk_store/src/query.rs)
- [crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap](crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap)
- [crates/store/re_chunk_store/src/stats.rs](crates/store/re_chunk_store/src/stats.rs)
- [crates/store/re_chunk_store/src/store.rs](crates/store/re_chunk_store/src/store.rs)
- [crates/store/re_chunk_store/src/store_schema.rs](crates/store/re_chunk_store/src/store_schema.rs)
- [crates/store/re_chunk_store/src/writes.rs](crates/store/re_chunk_store/src/writes.rs)
- [crates/store/re_datafusion/Cargo.toml](crates/store/re_datafusion/Cargo.toml)
- [crates/store/re_datafusion/src/analytics.rs](crates/store/re_datafusion/src/analytics.rs)
- [crates/store/re_datafusion/src/catalog_provider.rs](crates/store/re_datafusion/src/catalog_provider.rs)
- [crates/store/re_datafusion/src/chunk_fetcher.rs](crates/store/re_datafusion/src/chunk_fetcher.rs)
- [crates/store/re_datafusion/src/dataframe_query_common.rs](crates/store/re_datafusion/src/dataframe_query_common.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider.rs](crates/store/re_datafusion/src/dataframe_query_provider.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs](crates/store/re_datafusion/src/dataframe_query_provider_wasm.rs)
- [crates/store/re_datafusion/src/grpc_streaming_provider.rs](crates/store/re_datafusion/src/grpc_streaming_provider.rs)
- [crates/store/re_datafusion/src/lib.rs](crates/store/re_datafusion/src/lib.rs)
- [crates/store/re_datafusion/src/metrics_capture.rs](crates/store/re_datafusion/src/metrics_capture.rs)
- [crates/store/re_datafusion/src/pushdown_expressions.rs](crates/store/re_datafusion/src/pushdown_expressions.rs)
- [crates/store/re_datafusion/src/table_entry_provider.rs](crates/store/re_datafusion/src/table_entry_provider.rs)
- [crates/store/re_entity_db/src/data_meta_per_timeline.rs](crates/store/re_entity_db/src/data_meta_per_timeline.rs)
- [crates/store/re_entity_db/src/entity_db.rs](crates/store/re_entity_db/src/entity_db.rs)
- [crates/store/re_importer/src/importer_mcap/importer.rs](crates/store/re_importer/src/importer_mcap/importer.rs)
- [crates/store/re_importer/src/importer_mcap/robot_description.rs](crates/store/re_importer/src/importer_mcap/robot_description.rs)
- [crates/store/re_lenses/src/lib.rs](crates/store/re_lenses/src/lib.rs)
- [crates/store/re_lenses_core/src/ast.rs](crates/store/re_lenses_core/src/ast.rs)
- [crates/store/re_lenses_core/src/builder.rs](crates/store/re_lenses_core/src/builder.rs)
- [crates/store/re_lenses_core/src/chunk.rs](crates/store/re_lenses_core/src/chunk.rs)
- [crates/store/re_lenses_core/src/lib.rs](crates/store/re_lenses_core/src/lib.rs)
- [crates/store/re_lenses_core/tests/test_chunk_splitting.rs](crates/store/re_lenses_core/tests/test_chunk_splitting.rs)
- [crates/store/re_log_types/src/index/absolute_time_range.rs](crates/store/re_log_types/src/index/absolute_time_range.rs)
- [crates/store/re_log_types/src/index/duration.rs](crates/store/re_log_types/src/index/duration.rs)
- [crates/store/re_log_types/src/index/mod.rs](crates/store/re_log_types/src/index/mod.rs)
- [crates/store/re_log_types/src/index/non_min_i64.rs](crates/store/re_log_types/src/index/non_min_i64.rs)
- [crates/store/re_log_types/src/index/time_cell.rs](crates/store/re_log_types/src/index/time_cell.rs)
- [crates/store/re_log_types/src/index/time_int.rs](crates/store/re_log_types/src/index/time_int.rs)
- [crates/store/re_log_types/src/index/time_point.rs](crates/store/re_log_types/src/index/time_point.rs)
- [crates/store/re_log_types/src/index/time_real.rs](crates/store/re_log_types/src/index/time_real.rs)
- [crates/store/re_log_types/src/index/time_type.rs](crates/store/re_log_types/src/index/time_type.rs)
- [crates/store/re_log_types/src/index/timeline.rs](crates/store/re_log_types/src/index/timeline.rs)
- [crates/store/re_log_types/src/index/timestamp.rs](crates/store/re_log_types/src/index/timestamp.rs)
- [crates/store/re_log_types/src/index/timestamp_format.rs](crates/store/re_log_types/src/index/timestamp_format.rs)
- [crates/store/re_log_types/src/instance.rs](crates/store/re_log_types/src/instance.rs)
- [crates/store/re_log_types/src/lib.rs](crates/store/re_log_types/src/lib.rs)
- [crates/store/re_log_types/src/path/entity_path.rs](crates/store/re_log_types/src/path/entity_path.rs)
- [crates/store/re_log_types/src/path/entity_path_part.rs](crates/store/re_log_types/src/path/entity_path_part.rs)
- [crates/store/re_mcap/Cargo.toml](crates/store/re_mcap/Cargo.toml)
- [crates/store/re_mcap/src/decoders/metadata.rs](crates/store/re_mcap/src/decoders/metadata.rs)
- [crates/store/re_mcap/src/decoders/mod.rs](crates/store/re_mcap/src/decoders/mod.rs)
- [crates/store/re_mcap/src/decoders/protobuf.rs](crates/store/re_mcap/src/decoders/protobuf.rs)
- [crates/store/re_mcap/src/decoders/recording_info.rs](crates/store/re_mcap/src/decoders/recording_info.rs)
- [crates/store/re_mcap/src/decoders/ros2_reflection.rs](crates/store/re_mcap/src/decoders/ros2_reflection.rs)
- [crates/store/re_mcap/src/decoders/schema.rs](crates/store/re_mcap/src/decoders/schema.rs)
- [crates/store/re_mcap/src/decoders/stats.rs](crates/store/re_mcap/src/decoders/stats.rs)
- [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto](crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto)
- [crates/store/re_protos/src/headers.rs](crates/store/re_protos/src/headers.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs](crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs)
- [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs](crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.rs)
- [crates/store/re_query/src/cache.rs](crates/store/re_query/src/cache.rs)
- [crates/store/re_query/src/latest_at.rs](crates/store/re_query/src/latest_at.rs)
- [crates/store/re_query/src/lib.rs](crates/store/re_query/src/lib.rs)
- [crates/store/re_query/src/range.rs](crates/store/re_query/src/range.rs)
- [crates/store/re_redap_client/Cargo.toml](crates/store/re_redap_client/Cargo.toml)
- [crates/store/re_redap_client/src/connection_client.rs](crates/store/re_redap_client/src/connection_client.rs)
- [crates/store/re_redap_client/src/connection_registry.rs](crates/store/re_redap_client/src/connection_registry.rs)
- [crates/store/re_redap_client/src/grpc.rs](crates/store/re_redap_client/src/grpc.rs)
- [crates/store/re_redap_client/src/lib.rs](crates/store/re_redap_client/src/lib.rs)
- [crates/store/re_redap_tests/src/tests/common.rs](crates/store/re_redap_tests/src/tests/common.rs)
- [crates/store/re_redap_tests/src/tests/mod.rs](crates/store/re_redap_tests/src/tests/mod.rs)
- [crates/store/re_redap_tests/src/tests/query_dataset.rs](crates/store/re_redap_tests/src/tests/query_dataset.rs)
- [crates/store/re_redap_tests/src/tests/query_index_values.rs](crates/store/re_redap_tests/src/tests/query_index_values.rs)
- [crates/store/re_redap_tests/src/tests/register_segment.rs](crates/store/re_redap_tests/src/tests/register_segment.rs)
- [crates/store/re_server/src/store/dataset.rs](crates/store/re_server/src/store/dataset.rs)
- [crates/store/re_server/src/store/error.rs](crates/store/re_server/src/store/error.rs)
- [crates/store/re_server/src/store/in_memory_store.rs](crates/store/re_server/src/store/in_memory_store.rs)
- [crates/store/re_server/src/store/mod.rs](crates/store/re_server/src/store/mod.rs)
- [crates/store/re_server/src/store/segment.rs](crates/store/re_server/src/store/segment.rs)
- [crates/store/re_server/tests/memory_url.rs](crates/store/re_server/tests/memory_url.rs)
- [crates/store/re_types_core/src/archetype.rs](crates/store/re_types_core/src/archetype.rs)
- [crates/store/re_types_core/src/loggable.rs](crates/store/re_types_core/src/loggable.rs)
- [crates/store/re_types_core/src/view.rs](crates/store/re_types_core/src/view.rs)
- [crates/top/re_sdk/Cargo.toml](crates/top/re_sdk/Cargo.toml)
- [crates/top/re_sdk/src/binary_stream_sink.rs](crates/top/re_sdk/src/binary_stream_sink.rs)
- [crates/top/re_sdk/src/lenses/mod.rs](crates/top/re_sdk/src/lenses/mod.rs)
- [crates/top/re_sdk/src/lenses/sink.rs](crates/top/re_sdk/src/lenses/sink.rs)
- [crates/top/re_sdk/src/lib.rs](crates/top/re_sdk/src/lib.rs)
- [crates/top/re_sdk/src/log_sink.rs](crates/top/re_sdk/src/log_sink.rs)
- [crates/top/re_sdk/src/recording_stream.rs](crates/top/re_sdk/src/recording_stream.rs)
- [crates/top/re_sdk/src/spawn.rs](crates/top/re_sdk/src/spawn.rs)
- [crates/top/re_sdk/tests/lenses/operations.rs](crates/top/re_sdk/tests/lenses/operations.rs)
- [crates/top/re_sdk/tests/lenses/output_mode.rs](crates/top/re_sdk/tests/lenses/output_mode.rs)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_cast.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_cast.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_only.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__destructure_only.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns.snap)
- [crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns_static.snap](crates/top/re_sdk/tests/lenses/snapshots/lenses__lenses__operations__scatter_columns_static.snap)
- [crates/top/rerun/src/commands/auth.rs](crates/top/rerun/src/commands/auth.rs)
- [crates/top/rerun/src/commands/entrypoint.rs](crates/top/rerun/src/commands/entrypoint.rs)
- [crates/utils/re_auth/Cargo.toml](crates/utils/re_auth/Cargo.toml)
- [crates/utils/re_auth/src/callback_server.rs](crates/utils/re_auth/src/callback_server.rs)
- [crates/utils/re_auth/src/cli.rs](crates/utils/re_auth/src/cli.rs)
- [crates/utils/re_auth/src/error.rs](crates/utils/re_auth/src/error.rs)
- [crates/utils/re_auth/src/lib.rs](crates/utils/re_auth/src/lib.rs)
- [crates/utils/re_auth/src/oauth.rs](crates/utils/re_auth/src/oauth.rs)
- [crates/utils/re_auth/src/oauth/api.rs](crates/utils/re_auth/src/oauth/api.rs)
- [crates/utils/re_auth/src/oauth/storage.rs](crates/utils/re_auth/src/oauth/storage.rs)
- [crates/utils/re_auth/src/provider.rs](crates/utils/re_auth/src/provider.rs)
- [crates/utils/re_auth/src/service/client.rs](crates/utils/re_auth/src/service/client.rs)
- [crates/utils/re_auth/src/service/server.rs](crates/utils/re_auth/src/service/server.rs)
- [crates/utils/re_auth/src/token.rs](crates/utils/re_auth/src/token.rs)
- [crates/utils/re_auth/tests/tokens.rs](crates/utils/re_auth/tests/tokens.rs)
- [crates/utils/re_byte_size/src/std_sizes.rs](crates/utils/re_byte_size/src/std_sizes.rs)
- [crates/utils/re_format/Cargo.toml](crates/utils/re_format/Cargo.toml)
- [crates/utils/re_format/src/duration.rs](crates/utils/re_format/src/duration.rs)
- [crates/utils/re_format/src/lib.rs](crates/utils/re_format/src/lib.rs)
- [crates/utils/re_format/src/time.rs](crates/utils/re_format/src/time.rs)
- [crates/utils/re_memory/src/accounting_allocator.rs](crates/utils/re_memory/src/accounting_allocator.rs)
- [crates/utils/re_memory/src/allocation_tracker.rs](crates/utils/re_memory/src/allocation_tracker.rs)
- [crates/utils/re_memory/src/backtrace_native.rs](crates/utils/re_memory/src/backtrace_native.rs)
- [crates/utils/re_memory/src/memory_use.rs](crates/utils/re_memory/src/memory_use.rs)
- [crates/utils/re_memory/src/peak_memory_stats.rs](crates/utils/re_memory/src/peak_memory_stats.rs)
- [crates/utils/re_memory/src/ram_warner.rs](crates/utils/re_memory/src/ram_warner.rs)
- [crates/utils/re_perf_telemetry/Cargo.toml](crates/utils/re_perf_telemetry/Cargo.toml)
- [crates/utils/re_perf_telemetry/README.md](crates/utils/re_perf_telemetry/README.md)
- [crates/utils/re_perf_telemetry/src/args.rs](crates/utils/re_perf_telemetry/src/args.rs)
- [crates/utils/re_perf_telemetry/src/grpc.rs](crates/utils/re_perf_telemetry/src/grpc.rs)
- [crates/utils/re_perf_telemetry/src/lib.rs](crates/utils/re_perf_telemetry/src/lib.rs)
- [crates/utils/re_perf_telemetry/src/memory_telemetry.rs](crates/utils/re_perf_telemetry/src/memory_telemetry.rs)
- [crates/utils/re_perf_telemetry/src/metrics_server.rs](crates/utils/re_perf_telemetry/src/metrics_server.rs)
- [crates/utils/re_perf_telemetry/src/prometheus.rs](crates/utils/re_perf_telemetry/src/prometheus.rs)
- [crates/utils/re_perf_telemetry/src/shared_reader.rs](crates/utils/re_perf_telemetry/src/shared_reader.rs)
- [crates/utils/re_perf_telemetry/src/telemetry.rs](crates/utils/re_perf_telemetry/src/telemetry.rs)
- [crates/utils/re_perf_telemetry/src/trace_id_format.rs](crates/utils/re_perf_telemetry/src/trace_id_format.rs)
- [crates/utils/re_perf_telemetry/src/tracestate.rs](crates/utils/re_perf_telemetry/src/tracestate.rs)
- [crates/utils/re_perf_telemetry/src/tracing_session.rs](crates/utils/re_perf_telemetry/src/tracing_session.rs)
- [crates/utils/re_ros_msg/Cargo.toml](crates/utils/re_ros_msg/Cargo.toml)
- [crates/utils/re_ros_msg/src/deserialize/mod.rs](crates/utils/re_ros_msg/src/deserialize/mod.rs)
- [crates/utils/re_ros_msg/src/message_spec.rs](crates/utils/re_ros_msg/src/message_spec.rs)
- [crates/utils/re_string_interner/src/lib.rs](crates/utils/re_string_interner/src/lib.rs)
- [crates/viewer/re_component_ui/src/video_timestamp.rs](crates/viewer/re_component_ui/src/video_timestamp.rs)
- [crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs](crates/viewer/re_dataframe_ui/src/filters/parse_timestamp.rs)
- [crates/viewer/re_redap_browser/src/server_modal.rs](crates/viewer/re_redap_browser/src/server_modal.rs)
- [crates/viewer/re_ui/src/list_item/navigation.rs](crates/viewer/re_ui/src/list_item/navigation.rs)
- [crates/viewer/re_ui/src/time.rs](crates/viewer/re_ui/src/time.rs)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [deny.toml](deny.toml)
- [docs/content/reference/cli.md](docs/content/reference/cli.md)
- [docs/snippets/INDEX.md](docs/snippets/INDEX.md)
- [docs/snippets/compare_snippet_output.py](docs/snippets/compare_snippet_output.py)
- [docs/snippets/snippets.toml](docs/snippets/snippets.toml)
- [examples/rust/clock/Cargo.toml](examples/rust/clock/Cargo.toml)
- [examples/rust/dna/Cargo.toml](examples/rust/dna/Cargo.toml)
- [examples/rust/extend_viewer_ui/Cargo.toml](examples/rust/extend_viewer_ui/Cargo.toml)
- [examples/rust/lenses/src/main.rs](examples/rust/lenses/src/main.rs)
- [examples/rust/minimal/Cargo.toml](examples/rust/minimal/Cargo.toml)
- [examples/rust/minimal_options/Cargo.toml](examples/rust/minimal_options/Cargo.toml)
- [examples/rust/minimal_serve/Cargo.toml](examples/rust/minimal_serve/Cargo.toml)
- [examples/rust/objectron/Cargo.toml](examples/rust/objectron/Cargo.toml)
- [examples/rust/raw_mesh/Cargo.toml](examples/rust/raw_mesh/Cargo.toml)
- [examples/rust/template/Cargo.toml](examples/rust/template/Cargo.toml)
- [rerun_cpp/src/rerun/spawn_options.cpp](rerun_cpp/src/rerun/spawn_options.cpp)
- [rerun_cpp/src/rerun/spawn_options.hpp](rerun_cpp/src/rerun/spawn_options.hpp)
- [rerun_py/Cargo.toml](rerun_py/Cargo.toml)
- [rerun_py/docs/css/mkdocstrings.css](rerun_py/docs/css/mkdocstrings.css)
- [rerun_py/docs/gen_common_index.py](rerun_py/docs/gen_common_index.py)
- [rerun_py/mkdocs.yml](rerun_py/mkdocs.yml)
- [rerun_py/rerun_bindings/rerun_bindings.pyi](rerun_py/rerun_bindings/rerun_bindings.pyi)
- [rerun_py/rerun_sdk/rerun/__init__.py](rerun_py/rerun_sdk/rerun/__init__.py)
- [rerun_py/rerun_sdk/rerun/_spawn.py](rerun_py/rerun_sdk/rerun/_spawn.py)
- [rerun_py/rerun_sdk/rerun/_tracing.py](rerun_py/rerun_sdk/rerun/_tracing.py)
- [rerun_py/rerun_sdk/rerun/recording_stream.py](rerun_py/rerun_sdk/rerun/recording_stream.py)
- [rerun_py/rerun_sdk/rerun/sinks.py](rerun_py/rerun_sdk/rerun/sinks.py)
- [rerun_py/src/catalog/connection_handle.rs](rerun_py/src/catalog/connection_handle.rs)
- [rerun_py/src/catalog/datafusion_catalog.rs](rerun_py/src/catalog/datafusion_catalog.rs)
- [rerun_py/src/catalog/dataset_entry.rs](rerun_py/src/catalog/dataset_entry.rs)
- [rerun_py/src/catalog/dataset_view.rs](rerun_py/src/catalog/dataset_view.rs)
- [rerun_py/src/catalog/errors.rs](rerun_py/src/catalog/errors.rs)
- [rerun_py/src/chunk_stream/mcap_reader.rs](rerun_py/src/chunk_stream/mcap_reader.rs)
- [rerun_py/src/python_bridge.rs](rerun_py/src/python_bridge.rs)
- [rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py](rerun_py/tests/e2e_redap_tests/test_catalog_navigation.py)
- [tests/rust/re_integration_test/tests/redap_catalog_select.rs](tests/rust/re_integration_test/tests/redap_catalog_select.rs)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Rerun project. It is intended for onboarding engineers to bridge the gap between high-level concepts and their technical implementation in Rust, Python, and C++.

## 1. Core Data Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Entity** | A named node in the data hierarchy (e.g., `world/camera/points`). | `re_log_types::EntityPath` [crates/store/re_log_types/src/lib.rs:22]() |
| **Component** | A specific type of data associated with an entity (e.g., `Position3D`, `Color`). | `re_types_core::Component` [crates/store/re_types_core/src/lib.rs:91]() |
| **Archetype** | A logical collection of components that together describe a visual object (e.g., `Points3D`). | `re_types_core::Archetype` [crates/store/re_types_core/src/lib.rs:91]() |
| **Timeline** | A sequence of time points (e.g., "log_time", "frame_nr") used for indexing data. | `re_chunk::TimelineName` [crates/store/re_chunk/src/chunk.rs:16]() |
| **Chunk** | A self-contained batch of data for a specific entity across one or more timelines, stored as Arrow columns. | `re_chunk::Chunk` [crates/store/re_chunk/src/chunk.rs:209]() |
| **EntityDb** | An in-memory database built from a stream of log messages, containing a `ChunkStore`. | `re_entity_db::EntityDb` [crates/store/re_entity_db/src/entity_db.rs:112]() |
| **ChunkStore** | The underlying storage engine that indexes and holds `Chunk` data. | `re_chunk_store::ChunkStore` [crates/store/re_chunk_store/src/store.rs:15]() |
| **StoreId** | Unique identifier for a recording or blueprint. | `re_log_types::StoreId` [crates/store/re_log_types/src/lib.rs:23]() |

### Data Hierarchy Mapping
The following diagram maps the natural language hierarchy to the specific Rust structs used in the storage engine and SDK.

**Data Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["The Scene"]
        B["A Camera"]
        C["Points in Space"]
    end

    subgraph "Code Entity Space"
        A1["re_log_types::StoreId (Recording)"]
        B1["re_log_types::EntityPath ('/world/cam')"]
        C1["re_types_core::Archetype (Points3D)"]
        D1["re_types_core::ComponentDescriptor"]
        E1["re_chunk::Chunk"]
        F1["re_chunk_store::ChunkStore"]
    end

    A --- A1
    B --- B1
    C --- C1
    C1 --> D1
    B1 --> E1
    F1 -->|Contains| E1
    E1 -->|Serialized| D1
```
Sources: `[crates/store/re_chunk/src/chunk.rs:209-220]()`, `[crates/store/re_entity_db/src/entity_db.rs:112-168]()`, `[crates/store/re_log_types/src/lib.rs:21-24]()`.

---

## 2. SDK & Ingestion

### RecordingStream
The primary entry point for logging data. It handles the batching of log messages and their dispatch to various sinks.
* **Implementation:** `re_sdk::RecordingStream` [crates/top/re_sdk/src/recording_stream.rs:1]()
* **Python Binding:** `PyRecordingStream` [rerun_py/rerun_bindings/rerun_bindings.pyi:228]()

### LogSink
An abstraction for the destination of logged data.
* **GrpcSink:** Sends data to a remote viewer or server over gRPC. [rerun_py/rerun_sdk/rerun/sinks.py:209]()
* **FileSink:** Writes data to an `.rrd` file. [rerun_py/rerun_sdk/rerun/sinks.py:209]()
* **MemorySink:** Buffers data in RAM for the local viewer. [rerun_py/src/python_bridge.rs:25]()

### ChunkBatcher
Responsible for aggregating individual log calls into larger `Chunk`s to optimize Arrow encoding and transport efficiency.
* **Implementation:** `re_chunk::ChunkBatcher` [crates/store/re_chunk/src/chunk.rs:28]()
* **Configuration:** `ChunkBatcherConfig` [rerun_py/rerun_bindings/rerun_bindings.pyi:240]()

---

## 3. Viewer Architecture

### StoreHub
The central manager for all data stores (Recordings and Blueprints) within the viewer. It handles the lifecycle of `EntityDb` instances.
* **Code Pointer:** `re_viewer::App::store_hub` [crates/viewer/re_viewer/src/lib.rs:100]()

### ViewerContext
A global context object passed through the viewer UI to provide access to stores, time control, and selection state.
* **Implementation:** `re_viewer::App::viewer_ctx` [crates/viewer/re_viewer/src/lib.rs:101]()

### Blueprint
A specialized recording that stores the viewer's configuration (layout, visibility, view arrangements) using the same entity-component system as data.
* **Implementation:** `re_viewer::ui::blueprint::Blueprint` [crates/viewer/re_viewer/src/ui/top_panel.rs:100]()
* **Registry:** `re_viewer::blueprint::BlueprintIdRegistry` [crates/viewer/re_viewer/src/lib.rs:100]()

**Viewer Component Interaction**
```mermaid
graph LR
    subgraph "Viewer Application"
        App["re_viewer::App"]
        SH["re_viewer::App::store_hub"]
        VC["re_viewer::App::viewer_ctx"]
        BP["re_viewer::ui::blueprint::Blueprint"]
    end

    App --> SH
    App --> VC
    App --> BP

    SH -->|Manages| EDB["re_entity_db::EntityDb (Recording)"]
    SH -->|Manages| BDB["re_entity_db::EntityDb (Blueprint)"]
    EDB -->|Data Source| VC
    BDB -->|Config Source| BP
    BP -->|Configures| VC
    VC -->|Renders| UI["egui::Ui"]
```
Sources: `[crates/viewer/re_viewer/src/lib.rs:100-101]()`, `[crates/viewer/re_viewer/src/ui/top_panel.rs:100]()`, `[crates/store/re_entity_db/src/entity_db.rs:112-162]()`.

---

## 4. Catalog & REDAP

### REDAP (Rerun Data Access Protocol)
A gRPC-based protocol for querying remote datasets, catalogs, and streaming chunk data.
* **Connection Handle:** `re_redap_client::ConnectionRegistryHandle` [rerun_py/src/catalog/connection_handle.rs:34]()
* **Client:** `re_redap_client::ConnectionClient` [rerun_py/src/catalog/connection_handle.rs:45]()
* **gRPC Service:** `rerun.cloud.v1alpha1.RerunCloudService` [crates/store/re_protos/proto/rerun/v1alpha1/cloud.proto:10]()

### Catalog
A system for managing remote entries (Datasets or Tables).
* **Entry:** A specific item in the catalog, such as a `DatasetEntry` or `TableEntry`. [crates/store/re_protos/src/v1alpha1/rerun.cloud.v1alpha1.ext.rs:14-17]()
* **Search:** `find_entries` filter for discovering remote recordings. [rerun_py/src/catalog/connection_handle.rs:93]()

### RRD Manifest
An index of the contents of an RRD file or stream, used to enable random access and virtual chunking without loading all data.
* **Index:** `re_entity_db::RrdManifestIndex` [crates/store/re_entity_db/src/entity_db.rs:128]()
* **Temporal Map:** `re_chunk_store::RrdManifestTemporalMapEntry` [crates/store/re_chunk_store/src/writes.rs:11]()

---

## 5. Development & Infrastructure

| Term | Definition |
| :--- | :--- |
| **Pixi** | The package manager used to manage the development environment (Rust, Python, and C++ dependencies). [Cargo.toml:1]() |
| **PyO3** | Rust-to-Python bindings used to implement the core SDK and catalog logic in Rust while exposing it to Python. [rerun_py/Cargo.toml:105]() |
| **Wasm** | WebAssembly; the Rerun viewer is compiled to Wasm to run in browsers. [rerun_py/Cargo.toml:125]() |
| **Datafusion** | The query engine used for the Dataframe API and remote catalog queries. [crates/store/re_datafusion/src/dataframe_query_provider.rs:25]() |

### Code Generation Flow
**Archetype Generation Logic**
```mermaid
graph TD
    IDL["FlatBuffers IDL (.fbs)"]
    GEN["re_types_builder"]
    RS["Rust Archetypes"]
    PY["Python Archetypes"]
    CPP["C++ Archetypes"]

    IDL --> GEN
    GEN --> RS
    GEN --> PY
    GEN --> CPP
```
Sources: `[Cargo.toml:61-66]()`, `[rerun_py/Cargo.toml:82-84]()`.

---

## 6. Storage Engine Internals

### Latest-At Query
A query that finds the most recent value for a component at or before a specific time point on a timeline.
* **Function:** `re_query::latest_at` [crates/store/re_query/src/latest_at.rs:1]()

### Garbage Collection (GC)
The process of removing old data from the `ChunkStore` to stay within memory limits.
* **Options:** `re_chunk_store::GarbageCollectionOptions` [crates/store/re_chunk_store/src/gc.rs:16]()
* **Target:** `re_chunk_store::GarbageCollectionTarget` (e.g., Drop everything older than X). [crates/store/re_chunk_store/src/gc.rs:16]()

### Sorbet
The schema validation and serialization layer for Rerun Chunks, ensuring Arrow compatibility.
* **Implementation:** `re_sorbet` [crates/store/re_sorbet/src/lib.rs:1]()

Sources: `[crates/store/re_chunk_store/src/gc.rs:1-50]()`, `[crates/store/re_chunk/src/chunk.rs:209-250]()`.