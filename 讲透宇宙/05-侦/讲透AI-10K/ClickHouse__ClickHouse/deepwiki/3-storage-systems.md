<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 3 Storage Systems · fetched 2026-11-19 -->

# Storage Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ar/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/ar/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/es/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/es/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/fr/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/fr/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/ja/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/ja/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/ko/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/ko/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/pt-BR/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/pt-BR/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/ru/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/ru/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [docs/zh/reference/engines/table-engines/mergetree-family/mergetree.mdx](docs/zh/reference/engines/table-engines/mergetree-family/mergetree.mdx)
- [src/Storages/MergeTree/registerStorageMergeTree.cpp](src/Storages/MergeTree/registerStorageMergeTree.cpp)
- [tests/performance/aggregate_functions_deserialization.xml](tests/performance/aggregate_functions_deserialization.xml)
- [tests/performance/avg_serialization.xml](tests/performance/avg_serialization.xml)
- [tests/performance/avg_weighted.xml](tests/performance/avg_weighted.xml)
- [tests/performance/minmax_count_projection_plan_time.xml](tests/performance/minmax_count_projection_plan_time.xml)
- [tests/performance/set_disable_skip_index.xml](tests/performance/set_disable_skip_index.xml)
- [tests/performance/vector_binary_serialization.xml](tests/performance/vector_binary_serialization.xml)
- [tests/queries/0_stateless/00063_check_query.sql](tests/queries/0_stateless/00063_check_query.sql)
- [tests/queries/0_stateless/00083_create_merge_tree_zookeeper_long.sql](tests/queries/0_stateless/00083_create_merge_tree_zookeeper_long.sql)
- [tests/queries/0_stateless/00509_extended_storage_definition_syntax_zookeeper.sql](tests/queries/0_stateless/00509_extended_storage_definition_syntax_zookeeper.sql)
- [tests/queries/0_stateless/00577_replacing_merge_tree_vertical_merge.sql](tests/queries/0_stateless/00577_replacing_merge_tree_vertical_merge.sql)
- [tests/queries/0_stateless/00578_merge_trees_without_primary_key.reference](tests/queries/0_stateless/00578_merge_trees_without_primary_key.reference)
- [tests/queries/0_stateless/00578_merge_trees_without_primary_key.sql](tests/queries/0_stateless/00578_merge_trees_without_primary_key.sql)
- [tests/queries/0_stateless/00607_index_in_in.sql](tests/queries/0_stateless/00607_index_in_in.sql)
- [tests/queries/0_stateless/00616_final_single_part.sql](tests/queries/0_stateless/00616_final_single_part.sql)
- [tests/queries/0_stateless/00660_optimize_final_without_partition.sql](tests/queries/0_stateless/00660_optimize_final_without_partition.sql)
- [tests/queries/0_stateless/00713_collapsing_merge_tree.sql](tests/queries/0_stateless/00713_collapsing_merge_tree.sql)
- [tests/queries/0_stateless/00936_function_result_with_operator_in.sql](tests/queries/0_stateless/00936_function_result_with_operator_in.sql)
- [tests/queries/0_stateless/00961_check_table.sql](tests/queries/0_stateless/00961_check_table.sql)
- [tests/queries/0_stateless/00988_parallel_parts_removal.sql](tests/queries/0_stateless/00988_parallel_parts_removal.sql)
- [tests/queries/0_stateless/00989_parallel_parts_loading.sql](tests/queries/0_stateless/00989_parallel_parts_loading.sql)
- [tests/queries/0_stateless/00999_test_skip_indices_with_alter_and_merge.sql](tests/queries/0_stateless/00999_test_skip_indices_with_alter_and_merge.sql)
- [tests/queries/0_stateless/01000_bad_size_of_marks_skip_idx.sql](tests/queries/0_stateless/01000_bad_size_of_marks_skip_idx.sql)
- [tests/queries/0_stateless/01018_optimize_read_in_order_with_in_subquery.sql](tests/queries/0_stateless/01018_optimize_read_in_order_with_in_subquery.sql)
- [tests/queries/0_stateless/01078_merge_tree_read_one_thread.sql](tests/queries/0_stateless/01078_merge_tree_read_one_thread.sql)
- [tests/queries/0_stateless/01112_check_table_with_index.sql](tests/queries/0_stateless/01112_check_table_with_index.sql)
- [tests/queries/0_stateless/01162_strange_mutations.reference](tests/queries/0_stateless/01162_strange_mutations.reference)
- [tests/queries/0_stateless/01373_summing_merge_tree_exclude_partition_key.sql](tests/queries/0_stateless/01373_summing_merge_tree_exclude_partition_key.sql)
- [tests/queries/0_stateless/01390_check_table_codec.sql](tests/queries/0_stateless/01390_check_table_codec.sql)
- [tests/queries/0_stateless/01419_skip_index_compact_parts.sql](tests/queries/0_stateless/01419_skip_index_compact_parts.sql)
- [tests/queries/0_stateless/01457_min_index_granularity_bytes_setting.sql](tests/queries/0_stateless/01457_min_index_granularity_bytes_setting.sql)
- [tests/queries/0_stateless/01483_merge_table_join_and_group_by.sql](tests/queries/0_stateless/01483_merge_table_join_and_group_by.sql)
- [tests/queries/0_stateless/01516_create_table_primary_key.sql](tests/queries/0_stateless/01516_create_table_primary_key.sql)
- [tests/queries/0_stateless/01533_optimize_skip_merged_partitions.sql](tests/queries/0_stateless/01533_optimize_skip_merged_partitions.sql)
- [tests/queries/0_stateless/01560_optimize_on_insert_long.reference](tests/queries/0_stateless/01560_optimize_on_insert_long.reference)
- [tests/queries/0_stateless/01560_optimize_on_insert_long.sql](tests/queries/0_stateless/01560_optimize_on_insert_long.sql)
- [tests/queries/0_stateless/01605_skip_idx_compact_parts.sql](tests/queries/0_stateless/01605_skip_idx_compact_parts.sql)
- [tests/queries/0_stateless/01606_merge_from_wide_to_compact.sql](tests/queries/0_stateless/01606_merge_from_wide_to_compact.sql)
- [tests/queries/0_stateless/01654_test_writer_block_sequence.python](tests/queries/0_stateless/01654_test_writer_block_sequence.python)
- [tests/queries/0_stateless/01665_merge_tree_min_for_concurrent_read.sql](tests/queries/0_stateless/01665_merge_tree_min_for_concurrent_read.sql)
- [tests/queries/0_stateless/01710_projection_part_check.sql](tests/queries/0_stateless/01710_projection_part_check.sql)
- [tests/queries/0_stateless/01712_no_adaptive_granularity_vertical_merge.sql](tests/queries/0_stateless/01712_no_adaptive_granularity_vertical_merge.sql)
- [tests/queries/0_stateless/01764_collapsing_merge_adaptive_granularity.sql](tests/queries/0_stateless/01764_collapsing_merge_adaptive_granularity.sql)
- [tests/queries/0_stateless/01825_replacing_vertical_merge.sql](tests/queries/0_stateless/01825_replacing_vertical_merge.sql)
- [tests/queries/0_stateless/01861_explain_pipeline.sql](tests/queries/0_stateless/01861_explain_pipeline.sql)
- [tests/queries/0_stateless/01867_support_datetime64_version_column.sql](tests/queries/0_stateless/01867_support_datetime64_version_column.sql)
- [tests/queries/0_stateless/01882_check_max_parts_to_merge_at_once.sql](tests/queries/0_stateless/01882_check_max_parts_to_merge_at_once.sql)
- [tests/queries/0_stateless/01913_join_push_down_bug.sql](tests/queries/0_stateless/01913_join_push_down_bug.sql)
- [tests/queries/0_stateless/02000_default_from_default_empty_column.sql](tests/queries/0_stateless/02000_default_from_default_empty_column.sql)
- [tests/queries/0_stateless/02169_fix_view_offset_limit_setting.sql](tests/queries/0_stateless/02169_fix_view_offset_limit_setting.sql)
- [tests/queries/0_stateless/02286_vertical_merges_missed_column.sql](tests/queries/0_stateless/02286_vertical_merges_missed_column.sql)
- [tests/queries/0_stateless/02461_alter_update_respect_part_column_type_bug.sql](tests/queries/0_stateless/02461_alter_update_respect_part_column_type_bug.sql)
- [tests/queries/0_stateless/02514_bad_index_granularity.sql](tests/queries/0_stateless/02514_bad_index_granularity.sql)
- [tests/queries/0_stateless/02538_alter_rename_sequence.sql](tests/queries/0_stateless/02538_alter_rename_sequence.sql)
- [tests/queries/0_stateless/02555_davengers_rename_chain.reference](tests/queries/0_stateless/02555_davengers_rename_chain.reference)
- [tests/queries/0_stateless/02559_add_parts.sql](tests/queries/0_stateless/02559_add_parts.sql)
- [tests/queries/0_stateless/02559_multiple_read_steps_in_prewhere_missing_columns_2.sql](tests/queries/0_stateless/02559_multiple_read_steps_in_prewhere_missing_columns_2.sql)
- [tests/queries/0_stateless/02676_optimize_old_parts_replicated.sh](tests/queries/0_stateless/02676_optimize_old_parts_replicated.sh)
- [tests/queries/0_stateless/02763_mutate_compact_part_with_skip_indices_and_projections.sql](tests/queries/0_stateless/02763_mutate_compact_part_with_skip_indices_and_projections.sql)
- [tests/queries/0_stateless/02788_fix_logical_error_in_sorting.sql](tests/queries/0_stateless/02788_fix_logical_error_in_sorting.sql)
- [tests/queries/0_stateless/02861_replacing_merge_tree_with_cleanup.sql](tests/queries/0_stateless/02861_replacing_merge_tree_with_cleanup.sql)
- [tests/queries/0_stateless/02968_projection_merge.reference](tests/queries/0_stateless/02968_projection_merge.reference)
- [tests/queries/0_stateless/02968_projection_merge.sql](tests/queries/0_stateless/02968_projection_merge.sql)
- [tests/queries/0_stateless/02990_parts_splitter_invalid_ranges.sql](tests/queries/0_stateless/02990_parts_splitter_invalid_ranges.sql)
- [tests/queries/0_stateless/02993_lazy_index_loading.sql](tests/queries/0_stateless/02993_lazy_index_loading.sql)
- [tests/queries/0_stateless/03008_index_small.sql](tests/queries/0_stateless/03008_index_small.sql)
- [tests/queries/0_stateless/03039_dynamic_aggregating_merge_tree.reference](tests/queries/0_stateless/03039_dynamic_aggregating_merge_tree.reference)
- [tests/queries/0_stateless/03039_dynamic_collapsing_merge_tree.reference](tests/queries/0_stateless/03039_dynamic_collapsing_merge_tree.reference)
- [tests/queries/0_stateless/03039_dynamic_replacing_merge_tree.reference](tests/queries/0_stateless/03039_dynamic_replacing_merge_tree.reference)
- [tests/queries/0_stateless/03039_dynamic_summing_merge_tree.reference](tests/queries/0_stateless/03039_dynamic_summing_merge_tree.reference)
- [tests/queries/0_stateless/03039_dynamic_versioned_collapsing_merge_tree.reference](tests/queries/0_stateless/03039_dynamic_versioned_collapsing_merge_tree.reference)
- [tests/queries/0_stateless/03127_system_unload_primary_key_table.reference](tests/queries/0_stateless/03127_system_unload_primary_key_table.reference)
- [tests/queries/0_stateless/03127_system_unload_primary_key_table.sql](tests/queries/0_stateless/03127_system_unload_primary_key_table.sql)
- [tests/queries/0_stateless/03128_merge_tree_index_lazy_load.sql](tests/queries/0_stateless/03128_merge_tree_index_lazy_load.sql)
- [tests/queries/0_stateless/03128_system_unload_primary_key.sql](tests/queries/0_stateless/03128_system_unload_primary_key.sql)
- [tests/queries/0_stateless/03148_setting_max_streams_to_max_threads_ratio_overflow.sql](tests/queries/0_stateless/03148_setting_max_streams_to_max_threads_ratio_overflow.sql)
- [tests/queries/0_stateless/03202_system_load_primary_key.reference](tests/queries/0_stateless/03202_system_load_primary_key.reference)
- [tests/queries/0_stateless/03202_system_load_primary_key.sql](tests/queries/0_stateless/03202_system_load_primary_key.sql)
- [tests/queries/0_stateless/03225_const_prewhere_non_ataptive.sql](tests/queries/0_stateless/03225_const_prewhere_non_ataptive.sql)
- [tests/queries/0_stateless/03274_squashing_transform_sparse_bug.sql](tests/queries/0_stateless/03274_squashing_transform_sparse_bug.sql)
- [tests/queries/0_stateless/03276_index_empty_part.sql](tests/queries/0_stateless/03276_index_empty_part.sql)
- [tests/queries/0_stateless/03276_merge_tree_index_lazy_load.sql](tests/queries/0_stateless/03276_merge_tree_index_lazy_load.sql)
- [tests/queries/0_stateless/03290_final_collapsing.sql](tests/queries/0_stateless/03290_final_collapsing.sql)
- [tests/queries/0_stateless/03306_optimize_table_force_keyword.sql](tests/queries/0_stateless/03306_optimize_table_force_keyword.sql)
- [tests/queries/0_stateless/03357_replacing_min_age_cleanup.sh](tests/queries/0_stateless/03357_replacing_min_age_cleanup.sh)
- [tests/queries/0_stateless/03372_qbit_mergetree_1.reference](tests/queries/0_stateless/03372_qbit_mergetree_1.reference)
- [tests/queries/0_stateless/03372_qbit_mergetree_1.sql](tests/queries/0_stateless/03372_qbit_mergetree_1.sql)
- [tests/queries/0_stateless/03372_qbit_mergetree_2.reference](tests/queries/0_stateless/03372_qbit_mergetree_2.reference)
- [tests/queries/0_stateless/03372_qbit_mergetree_2.sql](tests/queries/0_stateless/03372_qbit_mergetree_2.sql)
- [tests/queries/0_stateless/03402_zero_streams_after_max_streams_to_max_threads_ratio.sql](tests/queries/0_stateless/03402_zero_streams_after_max_streams_to_max_threads_ratio.sql)
- [tests/queries/0_stateless/03512_settings_max_block_size.sql](tests/queries/0_stateless/03512_settings_max_block_size.sql)
- [tests/queries/0_stateless/03566_one_row_summing_merge_tree.reference](tests/queries/0_stateless/03566_one_row_summing_merge_tree.reference)
- [tests/queries/0_stateless/03579_mergeTreeIndex_params.sql](tests/queries/0_stateless/03579_mergeTreeIndex_params.sql)
- [tests/queries/0_stateless/03662_async_insert_dedup_token_partition_bleed.reference](tests/queries/0_stateless/03662_async_insert_dedup_token_partition_bleed.reference)
- [tests/queries/0_stateless/03707_empty_parts_with_non_empty_projections_merge.reference](tests/queries/0_stateless/03707_empty_parts_with_non_empty_projections_merge.reference)
- [tests/queries/0_stateless/03707_empty_parts_with_non_empty_projections_merge.sql](tests/queries/0_stateless/03707_empty_parts_with_non_empty_projections_merge.sql)
- [tests/queries/0_stateless/03753_merge_selector_amm.sql](tests/queries/0_stateless/03753_merge_selector_amm.sql)
- [tests/queries/0_stateless/03774_join_pushdown_sharding_bug.sql](tests/queries/0_stateless/03774_join_pushdown_sharding_bug.sql)
- [tests/queries/0_stateless/03780_setting_use_primary_key.reference](tests/queries/0_stateless/03780_setting_use_primary_key.reference)
- [tests/queries/0_stateless/03800_use_const_adaptive_granularity_vertical_merge.sql](tests/queries/0_stateless/03800_use_const_adaptive_granularity_vertical_merge.sql)
- [tests/queries/0_stateless/03822_attach_with_unknown_projection.reference](tests/queries/0_stateless/03822_attach_with_unknown_projection.reference)
- [tests/queries/0_stateless/03910_skip_index_empty_expression.sql](tests/queries/0_stateless/03910_skip_index_empty_expression.sql)
- [tests/queries/0_stateless/04005_share_nested_offsets.sql](tests/queries/0_stateless/04005_share_nested_offsets.sql)
- [tests/queries/0_stateless/04093_projection_virtuals_in_normal_projection.sql](tests/queries/0_stateless/04093_projection_virtuals_in_normal_projection.sql)
- [tests/queries/0_stateless/04242_projection_implicit_minmax_via_settings.sql](tests/queries/0_stateless/04242_projection_implicit_minmax_via_settings.sql)
- [tests/queries/0_stateless/04299_table_engines_documentation.reference](tests/queries/0_stateless/04299_table_engines_documentation.reference)
- [tests/queries/0_stateless/04326_reject_create_index_granularity_zero.sql](tests/queries/0_stateless/04326_reject_create_index_granularity_zero.sql)
- [tests/queries/0_stateless/04339_text_index_block_size_zero_rejected.sql](tests/queries/0_stateless/04339_text_index_block_size_zero_rejected.sql)
- [tests/queries/0_stateless/04492_qbit_stride_mergetree.sql](tests/queries/0_stateless/04492_qbit_stride_mergetree.sql)

</details>



This page provides an overview of the ClickHouse storage layer, focusing on core storage engines, object storage integration, data lakes, streaming/queue-based ingestion engines, and specialized storage engines. It introduces key architecture concepts and components at a high level and links to detailed child pages for each topic.

---

## Overview of Storage Architecture

ClickHouse's storage system is modular and extensible, supporting various engines and storage backends optimized for different workloads. The central storage engine family is `MergeTree`, which underpins most analytical use cases with efficient columnar storage and background data optimization. To support cloud-native scenarios, ClickHouse offers transparent integration with object storage (S3, Azure, HDFS) and data lake formats (Iceberg, Delta Lake, Hudi, Paimon).

Other important storage systems handle streaming ingestion, caching, replication, and specialized data formats. This layered architecture allows ClickHouse to scale efficiently and integrate seamlessly with modern data infrastructures.

| Storage Focus | Purpose | Key Classes | Child Page |
|---------------|---------|-------------|------------|
| MergeTree Family | High-performance columnar storage with background merges, mutations, and replication support | `MergeTreeData`, `StorageMergeTree`, `StorageReplicatedMergeTree` | [MergeTree Engine Architecture](#3.1) |
| Object Storage & Data Lakes | Integration with cloud object stores and data lake formats; supports Iceberg, DeltaLake, Hudi, Paimon, and distributed query processing | `StorageObjectStorage`, `IDataLakeMetadata`, `IcebergMetadata` | [Object Storage and Data Lakes](#3.2) |
| Disk and Cache Infrastructure | Abstract disk layer and caching for local and remote object storages to improve performance | `IDisk`, `DiskObjectStorage`, `FileCache` | [Disk and File Cache Infrastructure](#3.3) |
| Streaming & Queue Engines | Storage engines for streaming and queue-based ingestion: Kafka, RabbitMQ, NATS, S3Queue, AzureQueue | `StorageKafka`, `StorageRabbitMQ`, `StorageS3Queue` | [Streaming and Queue-Based Engines](#3.4) |
| Dictionaries | In-memory high-performance dictionaries for key-value lookups from multiple sources | `IDictionary`, `DictionaryFactory` | [Dictionaries](#3.5) |
| Backup & Restore | BACKUP/RESTORE orchestration with distributed coordination and multiple backend storage options | `BackupsWorker`, `BackupCoordination` | [Backup and Restore](#3.6) |
| Specialized Engines | Special-purpose engines such as `StorageMerge` (union views), materialized views, buffer engines, and various external integrations | `StorageMerge`, `MaterializedView`, `StorageBuffer` | [Specialized Storage Engines](#3.7) |

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:1-50](), [src/Storages/StorageMergeTree.cpp:1-50]().

---

## MergeTree Engine Family

The `MergeTree` family comprises the foundational storage engines in ClickHouse, powering most analytical workloads. They organize data into sorted parts, support background merges and mutations, and provide replication for high availability.

### Architecture Overview

```mermaid
graph TB
    subgraph "Table Engines"
        SMT["StorageMergeTree"]
        RMT["StorageReplicatedMergeTree"]
    end

    subgraph "Core Data Management"
        MTD["MergeTreeData"]
        PARTS["ActiveDataPartSet"]
        PART["IMergeTreeDataPart<br/>(Wide/Compact formats)"]
    end

    subgraph "Write Path"
        SINK["MergeTreeSink::consume()"]
        WRITER["MergeTreeDataWriter::writeTempPart()"]
        COMMIT["MergeTreeData::renameTempPartAndAdd()"]
    end

    subgraph "Background Jobs"
        MERGER_MUTATOR["MergeTreeDataMergerMutator"]
        MERGE_EXEC["MergeTask::execute()"]
        MUTATE_EXEC["MutateTask::execute()"]
    end

    SMT --> MTD
    RMT --> MTD
    MTD --> PARTS
    PARTS --> PART

    SINK --> WRITER
    WRITER --> COMMIT
    COMMIT --> PARTS

    MERGER_MUTATOR --> MERGE_EXEC
    MERGER_MUTATOR --> MUTATE_EXEC
    MERGE_EXEC --> PART
    MUTATE_EXEC --> PART
```

- **StorageMergeTree** and **StorageReplicatedMergeTree** are primary table engines implementing `MergeTree` family logic, registered in [src/Storages/MergeTree/registerStorageMergeTree.cpp:7-9]().
- `MergeTreeData` manages table metadata and the lifecycle of data parts — immutable data segments stored on disk that the engine reads from and writes to.
- Individual data parts are represented by implementations of `IMergeTreeDataPart`, stored in either **Wide** format (each column stored in separate files) or **Compact** format (all columns packed, optimized for small parts).
- Data ingestion flow is handled by `MergeTreeSink` consuming data, which is written as temporary parts by `MergeTreeDataWriter` and finalized into the active parts set by `MergeTreeData`.
- Background merge and mutation jobs run asynchronously via `MergeTask` and `MutateTask`, invoked by `MergeTreeDataMergerMutator`.
- Replicated `MergeTree` tables coordinate part placement and replication using ZooKeeper or ClickHouse Keeper as a distributed consensus mechanism.

For exhaustive details on `MergeTree` internals, lifecycle, background operations, replication, and streaming reads, see [MergeTree Engine Architecture](#3.1).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:1-50](), [docs/reference/engines/table-engines/mergetree-family/mergetree.mdx:1-30]().

---

## Object Storage and Data Lakes

ClickHouse seamlessly integrates with various cloud object storage backends and supports popular data lake table formats, enabling scalable, cloud-native data management.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Storage Layer"
        SOS["StorageObjectStorage"]
        CONF["DataLakeConfiguration"]
        OBJ["IObjectStorage (S3/Azure/HDFS)"]
    end

    subgraph "Data Lake Metadata"
        IDLMETA["IDataLakeMetadata"]
        ICE["IcebergMetadata"]
        DELTA["DeltaLakeMetadata"]
        HUDI["HudiMetadata"]
        PAIMON["PaimonMetadata"]
    end

    subgraph "Reading & Iteration"
        ITER["ReadBufferIterator"]
        SOURCE["StorageObjectStorageSource"]
    end

    SOS --> CONF
    SOS --> OBJ
    CONF --> IDLMETA
    IDLMETA --> ICE
    IDLMETA --> DELTA
    IDLMETA --> HUDI
    IDLMETA --> PAIMON
    SOS --> SOURCE
    SOURCE --> ITER
```

- `StorageObjectStorage` provides a unified abstraction over different cloud object storage backends such as Amazon S3, Azure Blob Storage, and HDFS, enabling efficient data access and manipulation.
- `DataLakeConfiguration` allows configuring supported data lakes and metadata sources.
- Iceberg integration includes metadata handling for table snapshots and schema, support for position deletes, and write/compaction operations supporting cloud object stores.
- DeltaLake, Hudi, and Paimon formats are also fully supported for reading and writing. Distributed query execution on these data lakes can be coordinated via cluster table functions.

For complete documentation on storage object integration, data lakes, metadata management, and cluster queries, see [Object Storage and Data Lakes](#3.2).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:35-42]().

---

## Disk and File Cache Infrastructure

ClickHouse abstracts disk access via a flexible disk interface, enabling unified management of local filesystems and remote object storages with caching.

- `IDisk` serves as the interface for disk abstraction, allowing various storage backends to be plugged in transparently [src/Storages/MergeTree/registerStorageMergeTree.cpp:38-38]().
- `DiskObjectStorage` adapts remote object storage (S3, Azure, etc.) as disks with local metadata caching.
- Local filesystem caches (`FileCache`) store remote object data in a layered cache with eviction policies (LRU/SLRU) to reduce latency on read operations.
- The disk layer supports storage policies defined via `StoragePolicy` that govern data placement across multiple storage devices and tiers [src/Storages/MergeTree/registerStorageMergeTree.cpp:39-39]().

For a detailed explanation of disk abstraction, metadata handling, file caching, and remote object storage backends, see [Disk and File Cache Infrastructure](#3.3).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:37-40]().

---

## Streaming and Queue-Based Engines

ClickHouse supports specialized storage engines designed for streaming, message queues, and bucket-based ingestion:

- Engines such as `StorageKafka`, `StorageRabbitMQ`, and `StorageNATS` consume messages from external queues for real-time ingestion.
- `StorageS3Queue` and `StorageAzureQueue` monitor object storage buckets and ingest objects as data sources.
- These engines manage consumer groups, offset tracking, and fault tolerance, often coordinating state via ZooKeeper or Keeper.

For comprehensive documentation on all streaming and queue-based storage engines and their integration patterns, see [Streaming and Queue-Based Engines](#3.4).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:20-22]().

---

## Dictionaries

The dictionary subsystem enables fast key-value lookups optimized for analytical query acceleration.

- Dictionaries implement the `IDictionary` interface.
- They support a variety of layouts such as Flat, Hashed, Cache, Range, and Polygon.
- Sources include ClickHouse tables, MySQL, PostgreSQL, HTTP endpoints, local files, and executable programs.
- The `DictionaryFactory` handles dynamic registration and construction of dictionaries based on configuration.

For a deep dive into dictionary internals, layout types, sources, and registration, see [Dictionaries](#3.5).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:1-10]().

---

## Backup and Restore

ClickHouse includes a distributed backup and restore framework for data protection and migration.

- `BackupsWorker` orchestrates backup and restore operations.
- `BackupCoordination` manages distributed coordination among cluster nodes.
- Supported storage backends for backups include S3, Azure Blob, local disk, and generic filesystems.
- Backup pipelines support compression, archiving, and restore consistency.

For complete details on backup orchestration and supported backends, see [Backup and Restore](#3.6).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:20-25]().

---

## Specialized Storage Engines

ClickHouse provides a catalog of special-purpose storage engines catering to varied use cases:

- `StorageMerge` provides a virtual table abstraction over multiple source tables.
- Materialized views and refreshable materialized views automate pre-aggregation and acceleration.
- `StorageBuffer` stores data temporarily in memory before flushing to a persistent engine.
- Other engines handle aliases, window views, embedded RocksDB, `KeeperMap`, and external integrations.

For a comprehensive overview and detailed explanations of all specialized storage engines, see [Specialized Storage Engines](#3.7).

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:1-11]().

---

# Summary Diagram: Core Storage System Components

```mermaid
graph LR
    subgraph "MergeTree Engines"
        SMT["StorageMergeTree (src/Storages/StorageMergeTree.h)"]
        RMT["StorageReplicatedMergeTree (src/Storages/StorageReplicatedMergeTree.h)"]
        MTD["MergeTreeData (src/Storages/MergeTree/MergeTreeData.h)"]
        PART["IMergeTreeDataPart (src/Storages/MergeTree/IMergeTreeDataPart.h)"]
    end

    subgraph "Object Storage Layers"
        SOS["StorageObjectStorage (src/Storages/ObjectStorage/StorageObjectStorage.h)"]
        OBJ["IObjectStorage (Disks/IDisk.h)"]
        ICE["IcebergMetadata (src/Storages/ObjectStorage/DataLakes/Iceberg/IcebergMetadata.h)"]
    end

    subgraph "Background & Replication"
        MERGE_MUT["MergeTreeDataMergerMutator (src/Storages/MergeTree/MergeTreeDataMergerMutator.h)"]
        REPL_QUEUE["ReplicatedMergeTreeQueue (src/Storages/MergeTree/ReplicatedMergeTreeQueue.h)"]
    end

    SMT --> MTD
    RMT --> MTD
    MTD --> PART
    SOS --> ICE
    ICE --> OBJ
    MERGE_MUT -.-> MTD
    REPL_QUEUE -.-> RMT
```

Sources: [src/Storages/MergeTree/registerStorageMergeTree.cpp:1-50](), [src/Storages/StorageMergeTree.cpp:1-20]().

---

This overview page acts as a high-level entry point into ClickHouse's sophisticated storage architecture. Please follow the links to each child page for in-depth technical documentation on each storage subsystem.

---

