<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CHANGES.md](CHANGES.md)
- [MIGRATION.md](MIGRATION.md)
- [copy.bara.sky](copy.bara.sky)
- [docs/docs/deployment/oss/deployment-options/kubernetes/migrating-while-upgrading.md](docs/docs/deployment/oss/deployment-options/kubernetes/migrating-while-upgrading.md)
- [docs/docs/integrations/libraries/snowflake/reference.md](docs/docs/integrations/libraries/snowflake/reference.md)
- [docs/docs/migration/index.md](docs/docs/migration/index.md)
- [helm/dagster/schema/schema/cli.py](helm/dagster/schema/schema/cli.py)
- [helm/dagster/schema/schema/utils/helm_template.py](helm/dagster/schema/schema/utils/helm_template.py)
- [python_modules/automation/automation/docker/dagster_docker.py](python_modules/automation/automation/docker/dagster_docker.py)
- [python_modules/automation/automation/utils.py](python_modules/automation/automation/utils.py)
- [python_modules/dagit/dagit_tests/test_cli.py](python_modules/dagit/dagit_tests/test_cli.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/execution/backfill.py](python_modules/dagster-graphql/dagster_graphql/implementation/execution/backfill.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/fetch_partition_sets.py](python_modules/dagster-graphql/dagster_graphql/implementation/fetch_partition_sets.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/utils.py](python_modules/dagster-graphql/dagster_graphql/implementation/utils.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/backfill.py](python_modules/dagster-graphql/dagster_graphql/schema/backfill.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/partition_sets.py](python_modules/dagster-graphql/dagster_graphql/schema/partition_sets.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_asset_backfill.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_asset_backfill.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_definition_owner_permissions.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_definition_owner_permissions.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_partition_backfill.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_partition_backfill.py)
- [python_modules/dagster-webserver/dagster_webserver_tests/test_app.py](python_modules/dagster-webserver/dagster_webserver_tests/test_app.py)
- [python_modules/dagster/dagster/_cli/debug.py](python_modules/dagster/dagster/_cli/debug.py)
- [python_modules/dagster/dagster/_core/asset_graph_view/bfs.py](python_modules/dagster/dagster/_core/asset_graph_view/bfs.py)
- [python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_evaluation.py](python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_evaluation.py)
- [python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_result.py](python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_result.py)
- [python_modules/dagster/dagster/_core/definitions/asset_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/asset_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py](python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py)
- [python_modules/dagster/dagster/_core/definitions/automation_condition_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/automation_condition_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/automation_tick_evaluation_context.py](python_modules/dagster/dagster/_core/definitions/automation_tick_evaluation_context.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_evaluator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_evaluator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_tester.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_tester.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_context.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_context.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/legacy_context.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/legacy_context.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/rule_condition.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/rule_condition.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/__init__.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/__init__.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/any_downstream_conditions_operator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/any_downstream_conditions_operator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/boolean_operators.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/boolean_operators.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/check_operators.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/check_operators.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/dep_operators.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/dep_operators.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/newly_true_operator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/newly_true_operator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/since_operator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/since_operator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/utils.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/utils.py)
- [python_modules/dagster/dagster/_core/definitions/decorators/asset_check_decorator.py](python_modules/dagster/dagster/_core/definitions/decorators/asset_check_decorator.py)
- [python_modules/dagster/dagster/_core/definitions/decorators/asset_decorator.py](python_modules/dagster/dagster/_core/definitions/decorators/asset_decorator.py)
- [python_modules/dagster/dagster/_core/definitions/decorators/decorator_assets_definition_builder.py](python_modules/dagster/dagster/_core/definitions/decorators/decorator_assets_definition_builder.py)
- [python_modules/dagster/dagster/_core/definitions/decorators/op_decorator.py](python_modules/dagster/dagster/_core/definitions/decorators/op_decorator.py)
- [python_modules/dagster/dagster/_core/definitions/decorators/source_asset_decorator.py](python_modules/dagster/dagster/_core/definitions/decorators/source_asset_decorator.py)
- [python_modules/dagster/dagster/_core/definitions/events.py](python_modules/dagster/dagster/_core/definitions/events.py)
- [python_modules/dagster/dagster/_core/definitions/external_asset.py](python_modules/dagster/dagster/_core/definitions/external_asset.py)
- [python_modules/dagster/dagster/_core/definitions/materialize.py](python_modules/dagster/dagster/_core/definitions/materialize.py)
- [python_modules/dagster/dagster/_core/definitions/multi_asset_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/multi_asset_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/result.py](python_modules/dagster/dagster/_core/definitions/result.py)
- [python_modules/dagster/dagster/_core/definitions/run_config.py](python_modules/dagster/dagster/_core/definitions/run_config.py)
- [python_modules/dagster/dagster/_core/definitions/run_request.py](python_modules/dagster/dagster/_core/definitions/run_request.py)
- [python_modules/dagster/dagster/_core/definitions/run_status_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/run_status_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/selector.py](python_modules/dagster/dagster/_core/definitions/selector.py)
- [python_modules/dagster/dagster/_core/definitions/source_asset.py](python_modules/dagster/dagster/_core/definitions/source_asset.py)
- [python_modules/dagster/dagster/_core/definitions/tags/__init__.py](python_modules/dagster/dagster/_core/definitions/tags/__init__.py)
- [python_modules/dagster/dagster/_core/execution/asset_backfill.py](python_modules/dagster/dagster/_core/execution/asset_backfill.py)
- [python_modules/dagster/dagster/_core/execution/backfill.py](python_modules/dagster/dagster/_core/execution/backfill.py)
- [python_modules/dagster/dagster/_core/execution/job_backfill.py](python_modules/dagster/dagster/_core/execution/job_backfill.py)
- [python_modules/dagster/dagster/_core/execution/plan/execute_step.py](python_modules/dagster/dagster/_core/execution/plan/execute_step.py)
- [python_modules/dagster/dagster/_core/execution/submit_asset_runs.py](python_modules/dagster/dagster/_core/execution/submit_asset_runs.py)
- [python_modules/dagster/dagster/_core/instance/__init__.py](python_modules/dagster/dagster/_core/instance/__init__.py)
- [python_modules/dagster/dagster/_core/instance/instance.py](python_modules/dagster/dagster/_core/instance/instance.py)
- [python_modules/dagster/dagster/_core/instance/methods/scheduling_methods.py](python_modules/dagster/dagster/_core/instance/methods/scheduling_methods.py)
- [python_modules/dagster/dagster/_core/instance/runs/run_domain.py](python_modules/dagster/dagster/_core/instance/runs/run_domain.py)
- [python_modules/dagster/dagster/_core/remote_origin.py](python_modules/dagster/dagster/_core/remote_origin.py)
- [python_modules/dagster/dagster/_core/scheduler/instigation.py](python_modules/dagster/dagster/_core/scheduler/instigation.py)
- [python_modules/dagster/dagster/_core/scheduler/scheduler.py](python_modules/dagster/dagster/_core/scheduler/scheduler.py)
- [python_modules/dagster/dagster/_core/storage/asset_check_execution_record.py](python_modules/dagster/dagster/_core/storage/asset_check_execution_record.py)
- [python_modules/dagster/dagster/_core/storage/event_log/base.py](python_modules/dagster/dagster/_core/storage/event_log/base.py)
- [python_modules/dagster/dagster/_core/storage/event_log/in_memory.py](python_modules/dagster/dagster/_core/storage/event_log/in_memory.py)
- [python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py](python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py)
- [python_modules/dagster/dagster/_core/storage/event_log/sqlite/consolidated_sqlite_event_log.py](python_modules/dagster/dagster/_core/storage/event_log/sqlite/consolidated_sqlite_event_log.py)
- [python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py](python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py)
- [python_modules/dagster/dagster/_core/storage/legacy_storage.py](python_modules/dagster/dagster/_core/storage/legacy_storage.py)
- [python_modules/dagster/dagster/_core/storage/partition_status_cache.py](python_modules/dagster/dagster/_core/storage/partition_status_cache.py)
- [python_modules/dagster/dagster/_core/storage/runs/in_memory.py](python_modules/dagster/dagster/_core/storage/runs/in_memory.py)
- [python_modules/dagster/dagster/_core/storage/schedules/sqlite/sqlite_schedule_storage.py](python_modules/dagster/dagster/_core/storage/schedules/sqlite/sqlite_schedule_storage.py)
- [python_modules/dagster/dagster/_core/storage/sqlite.py](python_modules/dagster/dagster/_core/storage/sqlite.py)
- [python_modules/dagster/dagster/_core/telemetry.py](python_modules/dagster/dagster/_core/telemetry.py)
- [python_modules/dagster/dagster/_core/test_utils.py](python_modules/dagster/dagster/_core/test_utils.py)
- [python_modules/dagster/dagster/_core/workspace/workspace.py](python_modules/dagster/dagster/_core/workspace/workspace.py)
- [python_modules/dagster/dagster/_daemon/asset_daemon.py](python_modules/dagster/dagster/_daemon/asset_daemon.py)
- [python_modules/dagster/dagster/_daemon/backfill.py](python_modules/dagster/dagster/_daemon/backfill.py)
- [python_modules/dagster/dagster/_daemon/daemon.py](python_modules/dagster/dagster/_daemon/daemon.py)
- [python_modules/dagster/dagster/_daemon/sensor.py](python_modules/dagster/dagster/_daemon/sensor.py)
- [python_modules/dagster/dagster/_loggers/__init__.py](python_modules/dagster/dagster/_loggers/__init__.py)
- [python_modules/dagster/dagster/_scheduler/scheduler.py](python_modules/dagster/dagster/_scheduler/scheduler.py)
- [python_modules/dagster/dagster/components/component/component.py](python_modules/dagster/dagster/components/component/component.py)
- [python_modules/dagster/dagster/components/core/component_tree.py](python_modules/dagster/dagster/components/core/component_tree.py)
- [python_modules/dagster/dagster/components/core/component_tree_state.py](python_modules/dagster/dagster/components/core/component_tree_state.py)
- [python_modules/dagster/dagster/components/core/context.py](python_modules/dagster/dagster/components/core/context.py)
- [python_modules/dagster/dagster/components/core/decl.py](python_modules/dagster/dagster/components/core/decl.py)
- [python_modules/dagster/dagster/components/core/defs_module.py](python_modules/dagster/dagster/components/core/defs_module.py)
- [python_modules/dagster/dagster/components/testing/deprecated/utils.py](python_modules/dagster/dagster/components/testing/deprecated/utils.py)
- [python_modules/dagster/dagster/components/testing/utils.py](python_modules/dagster/dagster/components/testing/utils.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_bfs.py](python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_bfs.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_partitioned_asset_check_status.py](python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_partitioned_asset_check_status.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_assets.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_assets.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_decorators.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_decorators.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_external_asset_graph.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_external_asset_graph.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_materialize.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_materialize.py)
- [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_concurrency_command.py](python_modules/dagster/dagster_tests/cli_tests/command_tests/test_concurrency_command.py)
- [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py](python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py)
- [python_modules/dagster/dagster_tests/components_tests/integration_tests/test_definitions_autoload.py](python_modules/dagster/dagster_tests/components_tests/integration_tests/test_definitions_autoload.py)
- [python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_decl.py](python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_decl.py)
- [python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_root_decl.py](python_modules/dagster/dagster_tests/components_tests/unit_tests/test_component_root_decl.py)
- [python_modules/dagster/dagster_tests/components_tests/utils.py](python_modules/dagster/dagster_tests/components_tests/utils.py)
- [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance.py](python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance.py)
- [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance_lazy_load.py](python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance_lazy_load.py)
- [python_modules/dagster/dagster_tests/core_tests/test_data_time.py](python_modules/dagster/dagster_tests/core_tests/test_data_time.py)
- [python_modules/dagster/dagster_tests/core_tests/test_telemetry_upload.py](python_modules/dagster/dagster_tests/core_tests/test_telemetry_upload.py)
- [python_modules/dagster/dagster_tests/core_tests/workspace_tests/test_request_context.py](python_modules/dagster/dagster_tests/core_tests/workspace_tests/test_request_context.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_asset_sensor_run.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_asset_sensor_run.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_pythonic_resources.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_pythonic_resources.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_run_status_sensors.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_run_status_sensors.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_failure_recovery.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_failure_recovery.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_run.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_run.py)
- [python_modules/dagster/dagster_tests/daemon_tests/conftest.py](python_modules/dagster/dagster_tests/daemon_tests/conftest.py)
- [python_modules/dagster/dagster_tests/daemon_tests/test_backfill.py](python_modules/dagster/dagster_tests/daemon_tests/test_backfill.py)
- [python_modules/dagster/dagster_tests/daemon_tests/test_backfill_failure_recovery.py](python_modules/dagster/dagster_tests/daemon_tests/test_backfill_failure_recovery.py)
- [python_modules/dagster/dagster_tests/daemon_tests/test_dagster_daemon.py](python_modules/dagster/dagster_tests/daemon_tests/test_dagster_daemon.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_check_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_check_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_check_passed_failed_conditions.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_check_passed_failed_conditions.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_dep_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_dep_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_eager_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_eager_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_on_cron_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_on_cron_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_since_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_since_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_updated_since_cron_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_updated_since_cron_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/fundamentals/test_result_value_hash.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/fundamentals/test_result_value_hash.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/definitions/always_evaluates.py](python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/definitions/always_evaluates.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/definitions/defs_with_source_assets.py](python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/definitions/defs_with_source_assets.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/test_asset_daemon.py](python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/test_asset_daemon.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/legacy_tests/scenarios/asset_graphs.py](python_modules/dagster/dagster_tests/declarative_automation_tests/legacy_tests/scenarios/asset_graphs.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/legacy_tests/scenarios/auto_observe_scenarios.py](python_modules/dagster/dagster_tests/declarative_automation_tests/legacy_tests/scenarios/auto_observe_scenarios.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/legacy_tests/test_auto_observe.py](python_modules/dagster/dagster_tests/declarative_automation_tests/legacy_tests/test_auto_observe.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/scenario_utils/scenario_specs.py](python_modules/dagster/dagster_tests/declarative_automation_tests/scenario_utils/scenario_specs.py)
- [python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_asset_check_decorator.py](python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_asset_check_decorator.py)
- [python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_asset_decorator_with_check_specs.py](python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_asset_decorator_with_check_specs.py)
- [python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_source_asset_decorator.py](python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_source_asset_decorator.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_asset_spec.py](python_modules/dagster/dagster_tests/definitions_tests/test_asset_spec.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_materialize_result.py](python_modules/dagster/dagster_tests/definitions_tests/test_materialize_result.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_observe_result.py](python_modules/dagster/dagster_tests/definitions_tests/test_observe_result.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_output_events.py](python_modules/dagster/dagster_tests/definitions_tests/test_output_events.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_replace_event_metadata.py](python_modules/dagster/dagster_tests/definitions_tests/test_replace_event_metadata.py)
- [python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_asset_backfill.py](python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_asset_backfill.py)
- [python_modules/dagster/dagster_tests/general_tests/asset_graph_differ_tests/test_asset_graph_differ.py](python_modules/dagster/dagster_tests/general_tests/asset_graph_differ_tests/test_asset_graph_differ.py)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-shm](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-shm)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-wal](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-wal)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db-shm](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db-shm)
- [python_modules/dagster/dagster_tests/logging_tests/test_logging.py](python_modules/dagster/dagster_tests/logging_tests/test_logging.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_pythonic_resources.py](python_modules/dagster/dagster_tests/scheduler_tests/test_pythonic_resources.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_failure_recovery.py](python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_failure_recovery.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_run.py](python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_run.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_timezones.py](python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_timezones.py)
- [python_modules/dagster/dagster_tests/storage_tests/test_event_log.py](python_modules/dagster/dagster_tests/storage_tests/test_event_log.py)
- [python_modules/dagster/dagster_tests/storage_tests/utils/event_log_storage.py](python_modules/dagster/dagster_tests/storage_tests/utils/event_log_storage.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/cli_tests/test_telemetry.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/cli_tests/test_telemetry.py)
- [python_modules/libraries/dagster-k8s/pyproject.toml](python_modules/libraries/dagster-k8s/pyproject.toml)
- [python_modules/libraries/dagster-k8s/tox.ini](python_modules/libraries/dagster-k8s/tox.ini)
- [python_modules/libraries/dagster-k8s/uv.lock](python_modules/libraries/dagster-k8s/uv.lock)
- [python_modules/libraries/dagster-shared/dagster_shared/plus/config.py](python_modules/libraries/dagster-shared/dagster_shared/plus/config.py)
- [python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py](python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py)
- [python_modules/libraries/dagster-shared/dagster_shared/utils/config.py](python_modules/libraries/dagster-shared/dagster_shared/utils/config.py)
- [scripts/check_schemas.py](scripts/check_schemas.py)
- [scripts/create_dagster_package.py](scripts/create_dagster_package.py)
- [scripts/generate_changelog.py](scripts/generate_changelog.py)

</details>



This page provides definitions and technical details for core terms, jargon, and domain concepts used throughout the Dagster codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level concepts and their implementation in code.

## Core Execution Entities

The following terms describe the primary units of definition and execution in the Dagster system.

| Term | Definition | Key Class/File |
| :--- | :--- | :--- |
| **Asset** | A persistent object in storage, defined by a key and the logic to compute it. | `AssetsDefinition` [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py:25-25]() |
| **Op** | The smallest unit of computation; formerly known as a "solid". | `OpDefinition` [python_modules/dagster/dagster/__init__.py:228-228]() |
| **Job** | A target for execution composed of assets or ops. | `JobDefinition` [python_modules/dagster/dagster/__init__.py:192-192]() |
| **Resource** | An external dependency or shared configuration (e.g., a database connection). | `ConfigurableResource` [python_modules/dagster/dagster/_config/pythonic_config.py:77-77]() |
| **Asset Key** | A unique identifier for an asset, often hierarchical (e.g., `["production", "users"]`). | `AssetKey` [python_modules/dagster/dagster/_core/definitions/events.py:32-32]() |

**Sources:** [python_modules/dagster/dagster/__init__.py:1-250](), [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py:1-50]()

## Automation and Scheduling

Dagster uses a "daemon" architecture to handle background processes like scheduling and declarative automation.

### The Tick System
A **Tick** is a single evaluation cycle of an instigator (a sensor or a schedule). The daemon creates a tick record in storage to track the evaluation state, logs, and any resulting run requests.

*   **InstigatorState**: Persisted state for a sensor or schedule, including whether it is "Running" or "Stopped". [python_modules/dagster/dagster/_core/scheduler/instigation.py:43-43]()
*   **Asset Daemon**: The background process responsible for evaluating `AutomationCondition` (Declarative Automation). [python_modules/dagster/dagster/_daemon/asset_daemon.py:85-85]()
*   **Cursor**: A string used by sensors to track progress between ticks (e.g., the last processed timestamp or event ID). [python_modules/dagster/dagster/_core/definitions/asset_daemon_cursor.py:22-22]()

### Natural Language to Code: Automation Evaluation
The diagram below shows how the system moves from a high-level "Automation Condition" to a concrete "Run Request".

```mermaid
graph TD
    subgraph "Natural Language Space"
        Condition["'Materialize if parent is updated'"]
        Tick["'The Daemon checks the condition'"]
    end

    subgraph "Code Entity Space"
        AC["AutomationCondition"]
        AD["AssetDaemon"]
        TC["AutomationTickEvaluationContext"]
        RR["RunRequest"]
        
        AD -- "evaluates" --> AC
        AD -- "creates" --> TC
        TC -- "produces" --> RR
    end

    Condition -.-> AC
    Tick -.-> AD
```
**Sources:** [python_modules/dagster/dagster/_daemon/asset_daemon.py:1-100](), [python_modules/dagster/dagster/_core/definitions/run_request.py:29-29]()

## Asset System Concepts

### Asset Backfills
A **Backfill** is the process of re-running asset logic for a specific set of partitions (usually historical).

*   **AssetBackfillData**: A state machine that tracks which asset-partitions are targeted, requested, materialized, or failed during a backfill. [python_modules/dagster/dagster/_core/execution/asset_backfill.py:135-135]()
*   **PartitionedAssetBackfillStatus**: A summary object used by the UI to show progress across multiple assets. [python_modules/dagster/dagster/_core/execution/asset_backfill.py:89-89]()

### Asset Graph
The **AssetGraph** is an internal data structure representing all assets and their dependencies across a workspace.

*   **BaseAssetGraph**: The abstract interface for querying asset relationships. [python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py:24-24]()
*   **RemoteAssetGraph**: A version of the graph that represents assets living in a separate process/code location. [python_modules/dagster/dagster/_core/definitions/assets/graph/remote_asset_graph.py:25-25]()

**Sources:** [python_modules/dagster/dagster/_core/execution/asset_backfill.py:1-180](), [python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py:1-30]()

## Persistence Layer

### Dagster Instance
The `DagsterInstance` is the central coordination point. It provides access to the various storage backends. [python_modules/dagster/dagster/_core/instance/__init__.py:5-5]()

*   **Run Storage**: Stores metadata about pipeline/job runs. [python_modules/dagster/dagster/_core/storage/runs/sql_run_storage.py:1-50]()
*   **Event Log Storage**: Stores all events produced during execution (Materializations, Logs, Engine Events). [python_modules/dagster/dagster/_core/storage/event_log/base.py:203-203]()
*   **Asset Record**: A specific entry in the event log representing the current state of an asset. [python_modules/dagster/dagster/_core/storage/event_log/base.py:135-135]()

### Natural Language to Code: Storage Mapping
Mapping how user-facing concepts like "Run History" and "Asset Materializations" map to the underlying SQL storage classes.

```mermaid
graph LR
    subgraph "User Concepts"
        History["'Run History'"]
        Logs["'Execution Logs'"]
        State["'Asset Status'"]
    end

    subgraph "Code Entities"
        SRS["SqlRunStorage"]
        SELS["SqlEventLogStorage"]
        AE["AssetEntry"]
        DI["DagsterInstance"]
    end

    History --> SRS
    Logs --> SELS
    State --> AE
    DI -- "manages" --> SRS
    DI -- "manages" --> SELS
```
**Sources:** [python_modules/dagster/dagster/_core/instance/__init__.py:5-5](), [python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py:149-149]()

## Infrastructure & Tooling

*   **Code Location**: A versioned collection of Dagster definitions (Assets, Jobs, etc.) served by a gRPC server. Formerly called "User Code". [python_modules/dagster/dagster/_core/remote_representation/code_location.py:39-39]()
*   **Workspace**: The collection of all code locations available to a Dagster instance. [python_modules/dagster/dagster/_core/workspace/context.py:65-65]()
*   **dg (CLI)**: The command-line tool for managing Dagster Components and scaffolding projects. [python_modules/dagster/dagster/components/__init__.py:1-20]()
*   **Components**: A framework for defining Dagster objects via YAML configuration rather than pure Python code. [python_modules/dagster/dagster/components/component/component.py:26-26]()
*   **Copybara**: A tool used for synchronizing code between different repositories, specifically mentioned for syncing `dagster-io/dagster` to `dagster-io/internal`. [copy.bara.sky:1-3]()

**Sources:** [python_modules/dagster/dagster/components/core/defs_module.py:1-150](), [python_modules/dagster/dagster/_grpc/server.py:1-50](), [copy.bara.sky:1-3]()