<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 7 Development and Testing Infrastructure · fetched 2026-11-19 -->

# Development and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/config/config.d/distributed_query.xml](tests/config/config.d/distributed_query.xml)
- [tests/integration/test_accept_invalid_certificate/test.py](tests/integration/test_accept_invalid_certificate/test.py)
- [tests/integration/test_access_control_with_custom_setup/test.py](tests/integration/test_access_control_with_custom_setup/test.py)
- [tests/integration/test_alter_on_mixed_type_cluster/test.py](tests/integration/test_alter_on_mixed_type_cluster/test.py)
- [tests/integration/test_alter_settings_on_cluster/test.py](tests/integration/test_alter_settings_on_cluster/test.py)
- [tests/integration/test_alter_settings_or_comment_on_cluster/test.py](tests/integration/test_alter_settings_or_comment_on_cluster/test.py)
- [tests/integration/test_alternative_keeper_config/test.py](tests/integration/test_alternative_keeper_config/test.py)
- [tests/integration/test_always_fetch_merged/test.py](tests/integration/test_always_fetch_merged/test.py)
- [tests/integration/test_atomic_drop_table/test.py](tests/integration/test_atomic_drop_table/test.py)
- [tests/integration/test_attach_partition_using_copy/test.py](tests/integration/test_attach_partition_using_copy/test.py)
- [tests/integration/test_attach_partition_with_large_destination/test.py](tests/integration/test_attach_partition_with_large_destination/test.py)
- [tests/integration/test_attach_tampered_detached_parts/test.py](tests/integration/test_attach_tampered_detached_parts/test.py)
- [tests/integration/test_attach_without_checksums/test.py](tests/integration/test_attach_without_checksums/test.py)
- [tests/integration/test_attach_without_fetching/test.py](tests/integration/test_attach_without_fetching/test.py)
- [tests/integration/test_backup_restore/test.py](tests/integration/test_backup_restore/test.py)
- [tests/integration/test_backup_restore_new/test_cancel_backup.py](tests/integration/test_backup_restore_new/test_cancel_backup.py)
- [tests/integration/test_backup_restore_on_cluster/test_concurrency.py](tests/integration/test_backup_restore_on_cluster/test_concurrency.py)
- [tests/integration/test_backup_restore_on_cluster/test_different_versions.py](tests/integration/test_backup_restore_on_cluster/test_different_versions.py)
- [tests/integration/test_backup_restore_workload_entities/test.py](tests/integration/test_backup_restore_workload_entities/test.py)
- [tests/integration/test_block_structure_mismatch/test.py](tests/integration/test_block_structure_mismatch/test.py)
- [tests/integration/test_cleanup_after_start/test.py](tests/integration/test_cleanup_after_start/test.py)
- [tests/integration/test_cluster_all_replicas/test.py](tests/integration/test_cluster_all_replicas/test.py)
- [tests/integration/test_codec_encrypted/test.py](tests/integration/test_codec_encrypted/test.py)
- [tests/integration/test_composable_protocols/test.py](tests/integration/test_composable_protocols/test.py)
- [tests/integration/test_config_decryption/test.py](tests/integration/test_config_decryption/test.py)
- [tests/integration/test_config_decryption/test_wrong_settings.py](tests/integration/test_config_decryption/test_wrong_settings.py)
- [tests/integration/test_config_decryption/test_wrong_settings_zk.py](tests/integration/test_config_decryption/test_wrong_settings_zk.py)
- [tests/integration/test_config_decryption/test_zk.py](tests/integration/test_config_decryption/test_zk.py)
- [tests/integration/test_config_decryption/test_zk_secure.py](tests/integration/test_config_decryption/test_zk_secure.py)
- [tests/integration/test_consistant_parts_after_move_partition/test.py](tests/integration/test_consistant_parts_after_move_partition/test.py)
- [tests/integration/test_consistent_parts_after_clone_replica/test.py](tests/integration/test_consistent_parts_after_clone_replica/test.py)
- [tests/integration/test_cross_replication/test.py](tests/integration/test_cross_replication/test.py)
- [tests/integration/test_custom_settings/test.py](tests/integration/test_custom_settings/test.py)
- [tests/integration/test_database_backup/test.py](tests/integration/test_database_backup/test.py)
- [tests/integration/test_ddl_alter_query/test.py](tests/integration/test_ddl_alter_query/test.py)
- [tests/integration/test_ddl_config_hostname/test.py](tests/integration/test_ddl_config_hostname/test.py)
- [tests/integration/test_ddl_worker_replicas/test.py](tests/integration/test_ddl_worker_replicas/test.py)
- [tests/integration/test_ddl_worker_retry_when_dropping_db_failed/test.py](tests/integration/test_ddl_worker_retry_when_dropping_db_failed/test.py)
- [tests/integration/test_default_database_on_cluster/test.py](tests/integration/test_default_database_on_cluster/test.py)
- [tests/integration/test_delayed_replica_failover/test.py](tests/integration/test_delayed_replica_failover/test.py)
- [tests/integration/test_disabled_access_control_improvements/test_row_policy.py](tests/integration/test_disabled_access_control_improvements/test_row_policy.py)
- [tests/integration/test_disabled_access_control_improvements/test_select_from_system_tables.py](tests/integration/test_disabled_access_control_improvements/test_select_from_system_tables.py)
- [tests/integration/test_disabled_access_control_improvements/test_users_without_row_policies_can_read_rows.py](tests/integration/test_disabled_access_control_improvements/test_users_without_row_policies_can_read_rows.py)
- [tests/integration/test_disk_access_storage/test.py](tests/integration/test_disk_access_storage/test.py)
- [tests/integration/test_distributed_config/test.py](tests/integration/test_distributed_config/test.py)
- [tests/integration/test_distributed_ddl_on_cross_replication/test.py](tests/integration/test_distributed_ddl_on_cross_replication/test.py)
- [tests/integration/test_distributed_ddl_on_database_cluster/test.py](tests/integration/test_distributed_ddl_on_database_cluster/test.py)
- [tests/integration/test_distributed_directory_monitor_split_batch_on_failure/test.py](tests/integration/test_distributed_directory_monitor_split_batch_on_failure/test.py)
- [tests/integration/test_distributed_format/test.py](tests/integration/test_distributed_format/test.py)
- [tests/integration/test_distributed_insert_backward_compatibility/test.py](tests/integration/test_distributed_insert_backward_compatibility/test.py)
- [tests/integration/test_distributed_over_distributed/test.py](tests/integration/test_distributed_over_distributed/test.py)
- [tests/integration/test_distributed_plan_cancel/configs/config.d/stateless_worker.xml](tests/integration/test_distributed_plan_cancel/configs/config.d/stateless_worker.xml)
- [tests/integration/test_distributed_plan_replicated_merge_tree/configs/config.d/stateless_worker.xml](tests/integration/test_distributed_plan_replicated_merge_tree/configs/config.d/stateless_worker.xml)
- [tests/integration/test_distributed_plan_worker_exchange_port/configs/cluster.xml](tests/integration/test_distributed_plan_worker_exchange_port/configs/cluster.xml)
- [tests/integration/test_distributed_plan_worker_exchange_port/test.py](tests/integration/test_distributed_plan_worker_exchange_port/test.py)
- [tests/integration/test_distributed_respect_user_timeouts/test.py](tests/integration/test_distributed_respect_user_timeouts/test.py)
- [tests/integration/test_distributed_system_query/test.py](tests/integration/test_distributed_system_query/test.py)
- [tests/integration/test_dns_cache/test.py](tests/integration/test_dns_cache/test.py)
- [tests/integration/test_drop_data/test.py](tests/integration/test_drop_data/test.py)
- [tests/integration/test_drop_if_empty/test.py](tests/integration/test_drop_if_empty/test.py)
- [tests/integration/test_drop_no_local_path/test.py](tests/integration/test_drop_no_local_path/test.py)
- [tests/integration/test_drop_replica/test.py](tests/integration/test_drop_replica/test.py)
- [tests/integration/test_fetch_partition_from_auxiliary_zookeeper/test.py](tests/integration/test_fetch_partition_from_auxiliary_zookeeper/test.py)
- [tests/integration/test_fetch_partition_should_reset_mutation/test.py](tests/integration/test_fetch_partition_should_reset_mutation/test.py)
- [tests/integration/test_fetch_partition_with_outdated_parts/test.py](tests/integration/test_fetch_partition_with_outdated_parts/test.py)
- [tests/integration/test_file_cluster/test.py](tests/integration/test_file_cluster/test.py)
- [tests/integration/test_filesystem_layout/test.py](tests/integration/test_filesystem_layout/test.py)
- [tests/integration/test_fix_metadata_version/test.py](tests/integration/test_fix_metadata_version/test.py)
- [tests/integration/test_force_drop_table/test.py](tests/integration/test_force_drop_table/test.py)
- [tests/integration/test_format_schema_on_server/test.py](tests/integration/test_format_schema_on_server/test.py)
- [tests/integration/test_format_schema_source/test.py](tests/integration/test_format_schema_source/test.py)
- [tests/integration/test_globs_in_filepath/test.py](tests/integration/test_globs_in_filepath/test.py)
- [tests/integration/test_grant_and_revoke/test_with_table_engine_grant.py](tests/integration/test_grant_and_revoke/test_with_table_engine_grant.py)
- [tests/integration/test_grant_and_revoke/test_without_table_engine_grant.py](tests/integration/test_grant_and_revoke/test_without_table_engine_grant.py)
- [tests/integration/test_graphite_merge_tree/test.py](tests/integration/test_graphite_merge_tree/test.py)
- [tests/integration/test_graphite_merge_tree_typed/test.py](tests/integration/test_graphite_merge_tree_typed/test.py)
- [tests/integration/test_grpc_protocol/test.py](tests/integration/test_grpc_protocol/test.py)
- [tests/integration/test_hedged_requests/test.py](tests/integration/test_hedged_requests/test.py)
- [tests/integration/test_hedged_requests_parallel/test.py](tests/integration/test_hedged_requests_parallel/test.py)
- [tests/integration/test_http_connection_socket_buffer_settings/test.py](tests/integration/test_http_connection_socket_buffer_settings/test.py)
- [tests/integration/test_https_replication/test.py](tests/integration/test_https_replication/test.py)
- [tests/integration/test_insert_distributed_async_extra_dirs/test.py](tests/integration/test_insert_distributed_async_extra_dirs/test.py)
- [tests/integration/test_insert_distributed_load_balancing/test.py](tests/integration/test_insert_distributed_load_balancing/test.py)
- [tests/integration/test_insert_into_distributed/test.py](tests/integration/test_insert_into_distributed/test.py)
- [tests/integration/test_insert_into_distributed_sync_async/test.py](tests/integration/test_insert_into_distributed_sync_async/test.py)
- [tests/integration/test_insert_into_distributed_through_materialized_view/test.py](tests/integration/test_insert_into_distributed_through_materialized_view/test.py)
- [tests/integration/test_intersecting_parts/test.py](tests/integration/test_intersecting_parts/test.py)
- [tests/integration/test_keeper_and_access_storage/test.py](tests/integration/test_keeper_and_access_storage/test.py)
- [tests/integration/test_keeper_compression/test_with_compression.py](tests/integration/test_keeper_compression/test_with_compression.py)
- [tests/integration/test_keeper_compression/test_without_compression.py](tests/integration/test_keeper_compression/test_without_compression.py)
- [tests/integration/test_keeper_force_recovery/test.py](tests/integration/test_keeper_force_recovery/test.py)
- [tests/integration/test_keeper_force_recovery_single_node/test.py](tests/integration/test_keeper_force_recovery_single_node/test.py)
- [tests/integration/test_keeper_http_control_cli/test.py](tests/integration/test_keeper_http_control_cli/test.py)
- [tests/integration/test_keeper_https_control_cli/test.py](tests/integration/test_keeper_https_control_cli/test.py)
- [tests/integration/test_keeper_internal_secure/test.py](tests/integration/test_keeper_internal_secure/test.py)
- [tests/integration/test_keeper_memory_soft_limit/test.py](tests/integration/test_keeper_memory_soft_limit/test.py)
- [tests/integration/test_keeper_password/test.py](tests/integration/test_keeper_password/test.py)
- [tests/integration/test_keeper_read_during_close/test.py](tests/integration/test_keeper_read_during_close/test.py)
- [tests/integration/test_keeper_secure_client/test.py](tests/integration/test_keeper_secure_client/test.py)
- [tests/integration/test_keeper_session_refuse_stale_server/test.py](tests/integration/test_keeper_session_refuse_stale_server/test.py)
- [tests/integration/test_max_rows_to_read_leaf_with_view/test.py](tests/integration/test_max_rows_to_read_leaf_with_view/test.py)
- [tests/integration/test_memory_limit/test.py](tests/integration/test_memory_limit/test.py)
- [tests/integration/test_merge_table_over_distributed/test.py](tests/integration/test_merge_table_over_distributed/test.py)
- [tests/integration/test_modify_engine_on_restart/test_args.py](tests/integration/test_modify_engine_on_restart/test_args.py)
- [tests/integration/test_modify_engine_on_restart/test_ordinary.py](tests/integration/test_modify_engine_on_restart/test_ordinary.py)
- [tests/integration/test_modify_engine_on_restart/test_unusual_path.py](tests/integration/test_modify_engine_on_restart/test_unusual_path.py)
- [tests/integration/test_modify_engine_on_restart/test_zk_path_exists.py](tests/integration/test_modify_engine_on_restart/test_zk_path_exists.py)
- [tests/integration/test_move_partition_to_disk_on_cluster/test.py](tests/integration/test_move_partition_to_disk_on_cluster/test.py)
- [tests/integration/test_multi_access_storage_role_management/test.py](tests/integration/test_multi_access_storage_role_management/test.py)
- [tests/integration/test_on_cluster_timeouts/test.py](tests/integration/test_on_cluster_timeouts/test.py)
- [tests/integration/test_optimize_on_insert/test.py](tests/integration/test_optimize_on_insert/test.py)
- [tests/integration/test_parallel_replicas_all_marks_read/test.py](tests/integration/test_parallel_replicas_all_marks_read/test.py)
- [tests/integration/test_parallel_replicas_cluster_shadows_replicated_db/test.py](tests/integration/test_parallel_replicas_cluster_shadows_replicated_db/test.py)
- [tests/integration/test_parallel_replicas_custom_key_failover/test.py](tests/integration/test_parallel_replicas_custom_key_failover/test.py)
- [tests/integration/test_parallel_replicas_custom_key_load_balancing/test.py](tests/integration/test_parallel_replicas_custom_key_load_balancing/test.py)
- [tests/integration/test_parallel_replicas_distributed_skip_shards/test.py](tests/integration/test_parallel_replicas_distributed_skip_shards/test.py)
- [tests/integration/test_parallel_replicas_failover/test.py](tests/integration/test_parallel_replicas_failover/test.py)
- [tests/integration/test_parallel_replicas_increase_error_count/test.py](tests/integration/test_parallel_replicas_increase_error_count/test.py)
- [tests/integration/test_parallel_replicas_local_replica_forced_inactive/test.py](tests/integration/test_parallel_replicas_local_replica_forced_inactive/test.py)
- [tests/integration/test_parallel_replicas_no_replicas/test.py](tests/integration/test_parallel_replicas_no_replicas/test.py)
- [tests/integration/test_parallel_replicas_protocol/test.py](tests/integration/test_parallel_replicas_protocol/test.py)
- [tests/integration/test_parallel_replicas_skip_inactive_replicas/test.py](tests/integration/test_parallel_replicas_skip_inactive_replicas/test.py)
- [tests/integration/test_parallel_replicas_skip_inactive_replicas_all_groups/test.py](tests/integration/test_parallel_replicas_skip_inactive_replicas_all_groups/test.py)
- [tests/integration/test_parallel_replicas_skip_shards/test.py](tests/integration/test_parallel_replicas_skip_shards/test.py)
- [tests/integration/test_parallel_replicas_snapshot_from_initiator/test.py](tests/integration/test_parallel_replicas_snapshot_from_initiator/test.py)
- [tests/integration/test_partition/test.py](tests/integration/test_partition/test.py)
- [tests/integration/test_passing_max_partitions_to_read_remotely/test.py](tests/integration/test_passing_max_partitions_to_read_remotely/test.py)
- [tests/integration/test_permissions_drop_replica/test.py](tests/integration/test_permissions_drop_replica/test.py)
- [tests/integration/test_plain_rewritable_backward_compatibility/configs/remove_masking_rules.xml](tests/integration/test_plain_rewritable_backward_compatibility/configs/remove_masking_rules.xml)
- [tests/integration/test_prefer_global_in_and_join/test.py](tests/integration/test_prefer_global_in_and_join/test.py)
- [tests/integration/test_read_only_table/test.py](tests/integration/test_read_only_table/test.py)
- [tests/integration/test_recovery_replica/test.py](tests/integration/test_recovery_replica/test.py)
- [tests/integration/test_relative_filepath/test.py](tests/integration/test_relative_filepath/test.py)
- [tests/integration/test_reload_auxiliary_zookeepers/test.py](tests/integration/test_reload_auxiliary_zookeepers/test.py)
- [tests/integration/test_reload_certificate/test.py](tests/integration/test_reload_certificate/test.py)
- [tests/integration/test_reload_client_certificate/test.py](tests/integration/test_reload_client_certificate/test.py)
- [tests/integration/test_reload_query_masking_rules/test.py](tests/integration/test_reload_query_masking_rules/test.py)
- [tests/integration/test_reloading_settings_from_users_xml/test.py](tests/integration/test_reloading_settings_from_users_xml/test.py)
- [tests/integration/test_remote_function_view/test.py](tests/integration/test_remote_function_view/test.py)
- [tests/integration/test_remote_prewhere/test.py](tests/integration/test_remote_prewhere/test.py)
- [tests/integration/test_replace_partition/test.py](tests/integration/test_replace_partition/test.py)
- [tests/integration/test_replica_is_active/test.py](tests/integration/test_replica_is_active/test.py)
- [tests/integration/test_replicated_database_system_clusters_log_level/test.py](tests/integration/test_replicated_database_system_clusters_log_level/test.py)
- [tests/integration/test_replicated_database_with_auxiliary_zookeepers/test.py](tests/integration/test_replicated_database_with_auxiliary_zookeepers/test.py)
- [tests/integration/test_replicated_detach_table/test.py](tests/integration/test_replicated_detach_table/test.py)
- [tests/integration/test_replicated_engine_arguments/test.py](tests/integration/test_replicated_engine_arguments/test.py)
- [tests/integration/test_replicated_merge_tree_compatibility/test.py](tests/integration/test_replicated_merge_tree_compatibility/test.py)
- [tests/integration/test_replicated_merge_tree_config/test.py](tests/integration/test_replicated_merge_tree_config/test.py)
- [tests/integration/test_replicated_parse_zk_metadata/test.py](tests/integration/test_replicated_parse_zk_metadata/test.py)
- [tests/integration/test_replicated_s3_zero_copy_drop_partition/test.py](tests/integration/test_replicated_s3_zero_copy_drop_partition/test.py)
- [tests/integration/test_replicated_table_attach/test.py](tests/integration/test_replicated_table_attach/test.py)
- [tests/integration/test_replicating_constants/test.py](tests/integration/test_replicating_constants/test.py)
- [tests/integration/test_replication_credentials/test.py](tests/integration/test_replication_credentials/test.py)
- [tests/integration/test_replication_without_zookeeper/test.py](tests/integration/test_replication_without_zookeeper/test.py)
- [tests/integration/test_restart_server/test.py](tests/integration/test_restart_server/test.py)
- [tests/integration/test_restore_external_engines/test.py](tests/integration/test_restore_external_engines/test.py)
- [tests/integration/test_restore_replica/test.py](tests/integration/test_restore_replica/test.py)
- [tests/integration/test_restore_replica_metadata_version/test.py](tests/integration/test_restore_replica_metadata_version/test.py)
- [tests/integration/test_row_policy/test.py](tests/integration/test_row_policy/test.py)
- [tests/integration/test_select_access_rights/test_from_system_tables.py](tests/integration/test_select_access_rights/test_from_system_tables.py)
- [tests/integration/test_send_request_to_leader_replica/test.py](tests/integration/test_send_request_to_leader_replica/test.py)
- [tests/integration/test_server_reload/test.py](tests/integration/test_server_reload/test.py)
- [tests/integration/test_shard_level_const_function/test.py](tests/integration/test_shard_level_const_function/test.py)
- [tests/integration/test_skip_local_missing_table/test.py](tests/integration/test_skip_local_missing_table/test.py)
- [tests/integration/test_ssh/test.py](tests/integration/test_ssh/test.py)
- [tests/integration/test_ssl_cert_authentication/test.py](tests/integration/test_ssl_cert_authentication/test.py)
- [tests/integration/test_storage_delta/configs/config.d/remove_masking_rules.xml](tests/integration/test_storage_delta/configs/config.d/remove_masking_rules.xml)
- [tests/integration/test_storage_delta_shuffles/configs/config.d/stateless_worker.xml](tests/integration/test_storage_delta_shuffles/configs/config.d/stateless_worker.xml)
- [tests/integration/test_system_logs_hostname/test_replicated.py](tests/integration/test_system_logs_hostname/test_replicated.py)
- [tests/integration/test_system_metrics/test.py](tests/integration/test_system_metrics/test.py)
- [tests/integration/test_system_queries/test.py](tests/integration/test_system_queries/test.py)
- [tests/integration/test_system_reconnect_zookeeper/test.py](tests/integration/test_system_reconnect_zookeeper/test.py)
- [tests/integration/test_system_zookeeper_watches/test.py](tests/integration/test_system_zookeeper_watches/test.py)
- [tests/integration/test_tlsv1_3/test.py](tests/integration/test_tlsv1_3/test.py)
- [tests/integration/test_union_header/test.py](tests/integration/test_union_header/test.py)
- [tests/integration/test_user_directories/test.py](tests/integration/test_user_directories/test.py)
- [tests/integration/test_version_update/test.py](tests/integration/test_version_update/test.py)
- [tests/integration/test_zero_copy_drop_table_with_leftover/test.py](tests/integration/test_zero_copy_drop_table_with_leftover/test.py)
- [tests/integration/test_zero_copy_expand_macros/test.py](tests/integration/test_zero_copy_expand_macros/test.py)
- [tests/integration/test_zookeeper_config/test.py](tests/integration/test_zookeeper_config/test.py)
- [tests/integration/test_zookeeper_config/test_password.py](tests/integration/test_zookeeper_config/test_password.py)
- [tests/integration/test_zookeeper_config/test_secure.py](tests/integration/test_zookeeper_config/test_secure.py)
- [tests/integration/test_zookeeper_fallback_session/test.py](tests/integration/test_zookeeper_fallback_session/test.py)
- [tests/integration/test_zookeeper_info/test.py](tests/integration/test_zookeeper_info/test.py)
- [tests/integration/test_zookeeper_session_on_config_reload/test.py](tests/integration/test_zookeeper_session_on_config_reload/test.py)
- [tests/queries/0_stateless/00038_totals_limit.reference](tests/queries/0_stateless/00038_totals_limit.reference)
- [tests/queries/0_stateless/00063_check_query.reference](tests/queries/0_stateless/00063_check_query.reference)
- [tests/queries/0_stateless/00069_date_arithmetic.reference](tests/queries/0_stateless/00069_date_arithmetic.reference)
- [tests/queries/0_stateless/00078_string_concat.reference](tests/queries/0_stateless/00078_string_concat.reference)
- [tests/queries/0_stateless/00087_math_functions.reference](tests/queries/0_stateless/00087_math_functions.reference)
- [tests/queries/0_stateless/00143_number_classification_functions.reference](tests/queries/0_stateless/00143_number_classification_functions.reference)
- [tests/queries/0_stateless/00149_function_url_hash.reference](tests/queries/0_stateless/00149_function_url_hash.reference)
- [tests/queries/0_stateless/00199_ternary_operator_type_check.reference](tests/queries/0_stateless/00199_ternary_operator_type_check.reference)
- [tests/queries/0_stateless/00220_shard_with_totals_in_subquery_remote_and_limit.reference](tests/queries/0_stateless/00220_shard_with_totals_in_subquery_remote_and_limit.reference)
- [tests/queries/0_stateless/00233_position_function_family.reference](tests/queries/0_stateless/00233_position_function_family.reference)
- [tests/queries/0_stateless/00233_position_function_sql_comparibilty.reference](tests/queries/0_stateless/00233_position_function_sql_comparibilty.reference)
- [tests/queries/0_stateless/00266_shard_global_subquery_and_aliases.reference](tests/queries/0_stateless/00266_shard_global_subquery_and_aliases.reference)
- [tests/queries/0_stateless/00619_union_highlite.reference](tests/queries/0_stateless/00619_union_highlite.reference)
- [tests/queries/0_stateless/00726_modulo_for_date.reference](tests/queries/0_stateless/00726_modulo_for_date.reference)
- [tests/queries/0_stateless/00744_join_not_found_column.reference](tests/queries/0_stateless/00744_join_not_found_column.reference)
- [tests/queries/0_stateless/00803_xxhash.reference](tests/queries/0_stateless/00803_xxhash.reference)
- [tests/queries/0_stateless/00926_multimatch.reference](tests/queries/0_stateless/00926_multimatch.reference)
- [tests/queries/0_stateless/00949_format.reference](tests/queries/0_stateless/00949_format.reference)
- [tests/queries/0_stateless/01015_database_bad_tables.reference](tests/queries/0_stateless/01015_database_bad_tables.reference)
- [tests/queries/0_stateless/01087_index_set_ubsan.reference](tests/queries/0_stateless/01087_index_set_ubsan.reference)
- [tests/queries/0_stateless/01105_string_like.reference](tests/queries/0_stateless/01105_string_like.reference)
- [tests/queries/0_stateless/01312_case_insensitive_regexp.reference](tests/queries/0_stateless/01312_case_insensitive_regexp.reference)
- [tests/queries/0_stateless/01418_query_scope_constants_and_remote.reference](tests/queries/0_stateless/01418_query_scope_constants_and_remote.reference)
- [tests/queries/0_stateless/01518_select_in_null.reference](tests/queries/0_stateless/01518_select_in_null.reference)
- [tests/queries/0_stateless/01707_join_use_nulls.reference](tests/queries/0_stateless/01707_join_use_nulls.reference)
- [tests/queries/0_stateless/01735_join_get_low_card_fix.reference](tests/queries/0_stateless/01735_join_get_low_card_fix.reference)
- [tests/queries/0_stateless/01847_bad_like.reference](tests/queries/0_stateless/01847_bad_like.reference)
- [tests/queries/0_stateless/01908_with_unknown_column.reference](tests/queries/0_stateless/01908_with_unknown_column.reference)
- [tests/queries/0_stateless/01960_lambda_precedence.reference](tests/queries/0_stateless/01960_lambda_precedence.reference)
- [tests/queries/0_stateless/02001_join_on_const.reference](tests/queries/0_stateless/02001_join_on_const.reference)
- [tests/queries/0_stateless/02024_join_on_or_long.reference](tests/queries/0_stateless/02024_join_on_or_long.reference)
- [tests/queries/0_stateless/02098_date32_comparison.reference](tests/queries/0_stateless/02098_date32_comparison.reference)
- [tests/queries/0_stateless/02100_replaceRegexpAll_bug.reference](tests/queries/0_stateless/02100_replaceRegexpAll_bug.reference)
- [tests/queries/0_stateless/02151_replace_regexp_all_empty_match_alternative.reference](tests/queries/0_stateless/02151_replace_regexp_all_empty_match_alternative.reference)
- [tests/queries/0_stateless/02177_issue_31009_pt2.reference](tests/queries/0_stateless/02177_issue_31009_pt2.reference)
- [tests/queries/0_stateless/02241_join_rocksdb_bs.reference](tests/queries/0_stateless/02241_join_rocksdb_bs.reference)
- [tests/queries/0_stateless/02346_text_index_on_expressions.reference](tests/queries/0_stateless/02346_text_index_on_expressions.reference)
- [tests/queries/0_stateless/02346_to_hour_monotonicity_fix.reference](tests/queries/0_stateless/02346_to_hour_monotonicity_fix.reference)
- [tests/queries/0_stateless/02346_to_hour_monotonicity_fix_2.reference](tests/queries/0_stateless/02346_to_hour_monotonicity_fix_2.reference)
- [tests/queries/0_stateless/02364_multiSearch_function_family.reference](tests/queries/0_stateless/02364_multiSearch_function_family.reference)
- [tests/queries/0_stateless/02364_setting_cross_to_inner_rewrite.reference](tests/queries/0_stateless/02364_setting_cross_to_inner_rewrite.reference)
- [tests/queries/0_stateless/02365_multisearch_random_tests.reference](tests/queries/0_stateless/02365_multisearch_random_tests.reference)
- [tests/queries/0_stateless/02367_join_pushdown_column_not_found.reference](tests/queries/0_stateless/02367_join_pushdown_column_not_found.reference)
- [tests/queries/0_stateless/02421_explain_subquery.reference](tests/queries/0_stateless/02421_explain_subquery.reference)
- [tests/queries/0_stateless/02471_wrong_date_monotonicity.reference](tests/queries/0_stateless/02471_wrong_date_monotonicity.reference)
- [tests/queries/0_stateless/02489_analyzer_indexes.reference](tests/queries/0_stateless/02489_analyzer_indexes.reference)
- [tests/queries/0_stateless/02534_keyed_siphash.reference](tests/queries/0_stateless/02534_keyed_siphash.reference)
- [tests/queries/0_stateless/02552_siphash128_reference.reference](tests/queries/0_stateless/02552_siphash128_reference.reference)
- [tests/queries/0_stateless/02797_join_nested_lowcardinality_convert.reference](tests/queries/0_stateless/02797_join_nested_lowcardinality_convert.reference)
- [tests/queries/0_stateless/02813_func_now_and_alias.reference](tests/queries/0_stateless/02813_func_now_and_alias.reference)
- [tests/queries/0_stateless/02813_func_today_and_alias.reference](tests/queries/0_stateless/02813_func_today_and_alias.reference)
- [tests/queries/0_stateless/02887_tuple_element_distributed.reference](tests/queries/0_stateless/02887_tuple_element_distributed.reference)
- [tests/queries/0_stateless/02888_replicated_merge_tree_creation.reference](tests/queries/0_stateless/02888_replicated_merge_tree_creation.reference)
- [tests/queries/0_stateless/02920_alter_column_of_projections.reference](tests/queries/0_stateless/02920_alter_column_of_projections.reference)
- [tests/queries/0_stateless/02952_clickhouse_local_query_parameters_cli.reference](tests/queries/0_stateless/02952_clickhouse_local_query_parameters_cli.reference)
- [tests/queries/0_stateless/02968_analyzer_join_column_not_found.reference](tests/queries/0_stateless/02968_analyzer_join_column_not_found.reference)
- [tests/queries/0_stateless/02989_replicated_merge_tree_invalid_metadata_version.sql](tests/queries/0_stateless/02989_replicated_merge_tree_invalid_metadata_version.sql)
- [tests/queries/0_stateless/03065_analyzer_cross_join_and_array_join.reference](tests/queries/0_stateless/03065_analyzer_cross_join_and_array_join.reference)
- [tests/queries/0_stateless/03152_analyzer_columns_list.reference](tests/queries/0_stateless/03152_analyzer_columns_list.reference)
- [tests/queries/0_stateless/03305_parallel_with_query_log.reference](tests/queries/0_stateless/03305_parallel_with_query_log.reference)
- [tests/queries/0_stateless/03321_create_table_as_replicated_engine_args.sql](tests/queries/0_stateless/03321_create_table_as_replicated_engine_args.sql)
- [tests/queries/0_stateless/03325_sqlite_join_wrong_answer.reference](tests/queries/0_stateless/03325_sqlite_join_wrong_answer.reference)
- [tests/queries/0_stateless/03352_distinct_sorted_bug.reference](tests/queries/0_stateless/03352_distinct_sorted_bug.reference)
- [tests/queries/0_stateless/03408_clickhouse_local_subquery_file.reference](tests/queries/0_stateless/03408_clickhouse_local_subquery_file.reference)
- [tests/queries/0_stateless/03515_array_join_different_sizes.reference](tests/queries/0_stateless/03515_array_join_different_sizes.reference)
- [tests/queries/0_stateless/03548_analyzer_indentifier_resolution_invariant.reference](tests/queries/0_stateless/03548_analyzer_indentifier_resolution_invariant.reference)
- [tests/queries/0_stateless/03625_prewhere-and-default-bug.reference](tests/queries/0_stateless/03625_prewhere-and-default-bug.reference)
- [tests/queries/0_stateless/03716_join_right_side_sorting.reference](tests/queries/0_stateless/03716_join_right_side_sorting.reference)
- [tests/queries/0_stateless/03760_join_reorder_outer_inner_nulls.reference](tests/queries/0_stateless/03760_join_reorder_outer_inner_nulls.reference)
- [tests/queries/0_stateless/03791_rmt_watches.sh](tests/queries/0_stateless/03791_rmt_watches.sh)
- [tests/queries/0_stateless/03835_todate_monotonicity_boundary.reference](tests/queries/0_stateless/03835_todate_monotonicity_boundary.reference)
- [tests/queries/0_stateless/04000_join_merge_over_distributed_75699.reference](tests/queries/0_stateless/04000_join_merge_over_distributed_75699.reference)
- [tests/queries/0_stateless/04035_system_zookeeper_watches.sql](tests/queries/0_stateless/04035_system_zookeeper_watches.sql)
- [tests/queries/0_stateless/04109_todate32_monotonicity_boundary.reference](tests/queries/0_stateless/04109_todate32_monotonicity_boundary.reference)
- [tests/queries/0_stateless/04146_to_hour_monotonicity_dt64_timezone.reference](tests/queries/0_stateless/04146_to_hour_monotonicity_dt64_timezone.reference)
- [tests/queries/0_stateless/04210_skip_index_on_data_read_leaf_limit.reference](tests/queries/0_stateless/04210_skip_index_on_data_read_leaf_limit.reference)
- [tests/queries/0_stateless/04241_get_server_setting_live_values.reference](tests/queries/0_stateless/04241_get_server_setting_live_values.reference)
- [tests/queries/0_stateless/04252_storage_alias_query_log_views.reference](tests/queries/0_stateless/04252_storage_alias_query_log_views.reference)
- [tests/queries/0_stateless/04267_array_distance_mixed_types.reference](tests/queries/0_stateless/04267_array_distance_mixed_types.reference)
- [tests/queries/0_stateless/04305_date32_pre_epoch_monotonicity.reference](tests/queries/0_stateless/04305_date32_pre_epoch_monotonicity.reference)
- [tests/queries/0_stateless/04401_skip_index_on_tuple_subcolumn_with_tuple_element.reference](tests/queries/0_stateless/04401_skip_index_on_tuple_subcolumn_with_tuple_element.reference)
- [tests/queries/0_stateless/04403_skip_index_on_qbit_subcolumn_with_tuple_element.reference](tests/queries/0_stateless/04403_skip_index_on_qbit_subcolumn_with_tuple_element.reference)
- [tests/queries/0_stateless/04490_join_any_take_last_row_spilling_hash_join.reference](tests/queries/0_stateless/04490_join_any_take_last_row_spilling_hash_join.reference)

</details>



## Purpose and Scope

This page provides a high-level overview of the comprehensive development and testing infrastructure supporting ClickHouse quality assurance. It covers the major systems responsible for orchestrating automated testing, continuous integration, instrumentation, fuzzing, fault injection, and performance assessment. These systems work in concert to validate code correctness, detect regressions and bugs, and ensure performance benchmarks across different platforms and configurations.

This page serves as a parent overview and links to detailed child pages covering the following subsystems:

- Test orchestration with the `clickhouse-test` framework
- CI/CD pipeline management via the `praktika` orchestrator
- BuzzHouse SQL fuzzer and oracle-based correctness testing
- Libfuzzer-based format and query fuzzers
- Performance testing and benchmark harnesses

---

## Testing Infrastructure Overview

Testing is tightly integrated with the CI/CD driving systems to provide seamless validation from code changes through build, test execution, and result reporting. The overall workflow includes:

- **Triggering**: Code changes submitted as Pull Requests or merged to master activate GitHub Actions workflows defined in `.github/workflows/pull_request.yml` and `.github/workflows/master.yml`.
- **Orchestration**: The `praktika` Python framework orchestrates environment setup, dependency downloading, and job dispatch, managing the entire CI pipeline.
- **Building**: Build jobs create Docker images (e.g., `clickhouse/binary-builder`) and compile native binaries for different CPU architectures (AMD64, ARM64).
- **Test Execution**: The `clickhouse-test` framework performs automated functional tests, running SQL query tests alongside shell and Python integration tests.
- **Fuzzing**: Dedicated fuzzers (BuzzHouse and Libfuzzer) target semantic correctness and memory/format robustness respectively.
- **Reporting**: Test results and metrics feed into the CIDB centralized database and are reported back via GitHub status checks and HTML reports.

### CI/CD System Architecture

The following diagram maps the high-level practical CI/CD concepts to the corresponding Python code entities inside `praktika`.

Title: Praktika CI/CD System Architecture Mapping
```mermaid
graph TB
    subgraph "PraktikaCoreLogic"
        Runner["Runner"] --> Environment["_Environment"]
        Runner --> Result["Result"]
        Runner --> Digest["Digest"]
    end

    subgraph "CodeEntities"
        Runner ---|orchestrates| "ci/praktika/runner.py"
        Environment ---|state management| "ci/praktika/_environment.py"
        Result ---|report generation| "ci/praktika/result.py"
        Digest ---|caching and hashing| "ci/praktika/digest.py"
    end

    subgraph "InfrastructureInterfaces"
        GitHub["GitHub API"] ---|integration| "ci/praktika/gh.py"
        S3["Artifact Storage (S3)"] ---|upload/download| "ci/praktika/s3.py"
        CIDB["CIDB Metrics DB"] ---|metrics storage| "ci/praktika/cidb.py"
    end

    Runner --> GitHub
    Runner --> S3
    Runner --> CIDB
```
Sources: [ci/praktika/runner.py:47-164](), [ci/praktika/result.py:38-119](), [ci/praktika/_environment.py:16-113]()

---

## Test Orchestration with clickhouse-test (7.1)

`clickhouse-test` is the primary framework for managing and running ClickHouse functional tests, combining SQL query-based tests with shell and Python integration tests.

- **Test Discovery**: The framework scans directories such as `tests/queries/` for SQL test cases and expects matching `.reference` output files for result validation.
- **Environment Adaptation**: Supports running tests under different configurations, including varying engines such as S3 storage or Parallel Replicas by dynamically substituting settings via `SharedEngineReplacer`.
- **Robust Execution**: Implements retries on flaky tests addressing transient failures like intermittent "Table is being dropped" errors or connection drops.
- **Resource Management**: Limits resource usage per test using mechanisms such as cgroups for memory constraints and global timeouts for total test duration, ensuring CI stability.
- **Coverage**: Integrates coverage collection pipelines to measure code exercised by tests.
- **Environment Preparation**: Configured via supporting scripts like `install.sh` to properly setup test environments with necessary server configurations.

For details, see [Test Orchestration with clickhouse-test](#7.1).

Sources: [tests/clickhouse-test:110-129](), [ci/jobs/functional_tests.py:123-141]()

---

## CI/CD Pipeline with Praktika (7.2)

Praktika is the modern Python-based CI/CD orchestration framework managing ClickHouse workflows and job execution, supplanting legacy bash scripts.

- **Workflow Generation**: Defines workflows programmatically in Python - for example, pull request workflows are generated in `ci/workflows/pull_request.py` which outputs GitHub Action YAML definitions.
- **Job Definitions**: Jobs have metadata specifying target Docker images, timeouts, concurrency parameters, and are centralized in `ci/defs/job_configs.py`.
- **Caching Mechanism**: Uses a digest hashing system to recognize unchanged inputs (source code paths) and skip redundant jobs, improving CI efficiency.
- **Docker Environment Management**: Handles building and running Docker images for testing environments such as `clickhouse/stateless-test` or `clickhouse/integration-tests-runner`, ensuring test consistency.
- **Result Handling**: Collects logs, error outputs, and junit XML results from jobs and passes them back to GitHub for status reporting and artifact storage.

For details, see [CI/CD Pipeline with Praktika](#7.2).

Sources: [ci/praktika/runner.py:47-113](), [ci/defs/job_configs.py:86-160](), [ci/workflows/pull_request.py:74-180]()

---

## Fuzzing and Performance Infrastructure

ClickHouse maintains multiple fuzzing and performance validation subsystems to ensure robustness and efficiency.

- **BuzzHouse SQL Fuzzer and Oracle Testing**: This subsystem generates randomized SQL queries via AST mutation encoded in protobufs. It manages metadata catalogs and uses query oracles to cross-check correctness across different configurations or external databases. The external `dolor.py` framework performs stress testing and configuration fuzzing, including data lake consistency verification. (See [BuzzHouse SQL Fuzzer and Oracle Testing](#7.3))
- **Libfuzzer and Query Fuzzer**: These fuzzers target lower-level components, including format parsers (Parquet, ORC), data type deserializers, and AST-based query fuzzing, to uncover memory corruption bugs and parser vulnerabilities. They are integrated into CI jobs to regularly fuzz core libraries. (See [Libfuzzer and Query Fuzzer](#7.4))
- **Performance Testing**: Employs the `compare.sh` benchmark script and integrates with the `performance-comparison` Docker image and the ClickBench benchmark suite. Performance tests utilize standardized XML formats for defining test cases, reporting results to track regressions. Additionally, there is a vector search stress test framework. (See [Performance Testing](#7.5))

### Test Execution Flow Diagram

The following diagram shows how different test execution scripts relate to Docker environments and code symbols within the CI setup.

Title: Test Execution Flow in CI Infrastructure
```mermaid
graph LR
    subgraph "TestScripts"
        FT_PY["functional_tests.py"] --executes--> CH_TEST["clickhouse-test"]
        IT_PY["integration_test_job.py"] --executes--> PYTEST["pytest (integration tests)"]
    end

    subgraph "DockerImages"
        FT_PY --runs in--> STATELESS_DOCKER["clickhouse/stateless-test"]
        IT_PY --runs in--> INTEGRATION_DOCKER["clickhouse/integration-tests-runner"]
    end

    subgraph "CodeSymbolsInRepos"
        FT_PY:::code --> "ci/jobs/functional_tests.py"
        IT_PY:::code --> "ci/jobs/integration_test_job.py"
        CH_TEST:::code --> "tests/clickhouse-test"
        STATELESS_DOCKER:::code --> "clickhouse/stateless-test"
        INTEGRATION_DOCKER:::code --> "clickhouse/integration-tests-runner"
    end

    classDef code font-family:monospace;
```
Sources: [ci/defs/job_configs.py:97-125](), [ci/defs/job_configs.py:161-176](), [ci/jobs/functional_tests.py:137-141]()

---

This completes the overview of the Development and Testing Infrastructure. For detailed technical documentation on specific subsystems and components, please refer to the corresponding child pages.

---

