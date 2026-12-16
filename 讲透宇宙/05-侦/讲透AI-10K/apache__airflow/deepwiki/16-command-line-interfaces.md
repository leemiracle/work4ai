<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 16 Command-Line Interfaces · fetched 2026-11-19 -->

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/docs/howto/usage-cli.rst](airflow-core/docs/howto/usage-cli.rst)
- [airflow-core/newsfragments/66350.bugfix.rst](airflow-core/newsfragments/66350.bugfix.rst)
- [airflow-core/newsfragments/70947.feature.rst](airflow-core/newsfragments/70947.feature.rst)
- [airflow-core/newsfragments/70972.significant.rst](airflow-core/newsfragments/70972.significant.rst)
- [airflow-core/newsfragments/71990.bugfix.rst](airflow-core/newsfragments/71990.bugfix.rst)
- [airflow-core/newsfragments/72036.feature.rst](airflow-core/newsfragments/72036.feature.rst)
- [airflow-core/newsfragments/72494.feature.rst](airflow-core/newsfragments/72494.feature.rst)
- [airflow-core/src/airflow/cli/cli_config.py](airflow-core/src/airflow/cli/cli_config.py)
- [airflow-core/src/airflow/cli/commands/db_command.py](airflow-core/src/airflow/cli/commands/db_command.py)
- [airflow-core/src/airflow/cli/commands/team_command.py](airflow-core/src/airflow/cli/commands/team_command.py)
- [airflow-core/src/airflow/config_templates/default_webserver_config.py](airflow-core/src/airflow/config_templates/default_webserver_config.py)
- [airflow-core/src/airflow/migrations/versions/0128_3_4_0_add_asset_event_id_to_adrq.py](airflow-core/src/airflow/migrations/versions/0128_3_4_0_add_asset_event_id_to_adrq.py)
- [airflow-core/src/airflow/models/team.py](airflow-core/src/airflow/models/team.py)
- [airflow-core/src/airflow/utils/cli_action_loggers.py](airflow-core/src/airflow/utils/cli_action_loggers.py)
- [airflow-core/src/airflow/utils/context.py](airflow-core/src/airflow/utils/context.py)
- [airflow-core/src/airflow/utils/db_cleanup.py](airflow-core/src/airflow/utils/db_cleanup.py)
- [airflow-core/src/airflow/utils/session.py](airflow-core/src/airflow/utils/session.py)
- [airflow-core/tests/unit/cli/commands/test_db_command.py](airflow-core/tests/unit/cli/commands/test_db_command.py)
- [airflow-core/tests/unit/cli/commands/test_team_command.py](airflow-core/tests/unit/cli/commands/test_team_command.py)
- [airflow-core/tests/unit/models/test_team.py](airflow-core/tests/unit/models/test_team.py)
- [airflow-core/tests/unit/utils/test_db_cleanup.py](airflow-core/tests/unit/utils/test_db_cleanup.py)
- [devel-common/src/tests_common/test_utils/db.py](devel-common/src/tests_common/test_utils/db.py)
- [performance/tests/test_performance_dag.py](performance/tests/test_performance_dag.py)
- [providers/fab/src/airflow/providers/fab/auth_manager/cli_commands/db_command.py](providers/fab/src/airflow/providers/fab/auth_manager/cli_commands/db_command.py)
- [providers/fab/src/airflow/providers/fab/auth_manager/cli_commands/user_command.py](providers/fab/src/airflow/providers/fab/auth_manager/cli_commands/user_command.py)
- [providers/fab/src/airflow/providers/fab/cli/definition.py](providers/fab/src/airflow/providers/fab/cli/definition.py)
- [providers/fab/tests/unit/fab/auth_manager/cli_commands/test_user_command.py](providers/fab/tests/unit/fab/auth_manager/cli_commands/test_user_command.py)
- [providers/fab/tests/unit/fab/cli/test_definition.py](providers/fab/tests/unit/fab/cli/test_definition.py)
- [scripts/ci/prek/known_provide_session_positional.txt](scripts/ci/prek/known_provide_session_positional.txt)
- [shared/timezones/src/airflow_shared/timezones/timezone.py](shared/timezones/src/airflow_shared/timezones/timezone.py)
- [shared/timezones/tests/timezones/test_timezone.py](shared/timezones/tests/timezones/test_timezone.py)
- [task-sdk/src/airflow/sdk/timezone.py](task-sdk/src/airflow/sdk/timezone.py)

</details>



## Purpose and Scope
Apache Airflow exposes two distinct command-line interface surfaces for administration, operation, and automation: the in-cluster local `airflow` CLI, which executes directly within the Airflow deployment environment to manage core subsystems, and the remote `airflowctl` client, which communicates with the Airflow REST API to manage deployments externally. 

This page provides a high-level architectural overview of both CLI entrypoints, their underlying configuration systems, and how they interact with Airflow services. For detailed technical specifications, command definitions, and code structures, refer to the child pages:
- [Airflow Core CLI](#16.1)
- [airflowctl Remote CLI](#16.2)

Title: CLI Architecture Overview
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LocalAdmin["In-Cluster Administration"]
        RemoteOps["Remote Operations Client"]
    end
    subgraph "CodeEntitySpace"
        LocalCLI["airflow-core/src/airflow/cli/cli_config.py"]
        RemoteCLI["airflow-ctl/src/airflowctl/ctl/cli_config.py"]
        OpsLayer["airflow-ctl/src/airflowctl/api/operations.py"]
        ApiClient["airflow-ctl/src/airflowctl/api/client.py"]
    end
    LocalAdmin --> LocalCLI
    RemoteOps --> RemoteCLI
    RemoteCLI --> OpsLayer
    OpsLayer --> ApiClient
```
Sources: airflow-core/src/airflow/cli/cli_config.py [airflow-core/src/airflow/cli/cli_config.py:1-53](), airflow-ctl/src/airflowctl/ctl/cli_config.py [airflow-ctl/src/airflowctl/ctl/cli_config.py:1-67](), airflow-ctl/src/airflowctl/api/operations.py [airflow-ctl/src/airflowctl/api/operations.py:1-100](), airflow-ctl/src/airflowctl/api/client.py [airflow-ctl/src/airflowctl/api/client.py:38-65]()

---

## 16.1 Airflow Core CLI
The in-cluster `airflow` CLI is defined and configured explicitly via `airflow-core/src/airflow/cli/cli_config.py` [airflow-core/src/airflow/cli/cli_config.py:1-53](). It provides direct operational control over local workflows, database migrations, task execution, and team management utilities such as `team_create` and `team_delete` defined in `airflow-core/src/airflow/cli/commands/team_command.py` [airflow-core/src/airflow/cli/commands/team_command.py:91-124](). Database maintenance routines, such as metadata cleanup and reset utilities, are managed through `airflow-core/src/airflow/cli/commands/db_command.py` [airflow-core/src/airflow/cli/commands/db_command.py:45-52](). Commands are parsed and lazily loaded using dynamic module resolution mechanisms [airflow-core/src/airflow/cli/cli_config.py:43-53]().

For details, see [Airflow Core CLI](#16.1).

Sources: airflow-core/src/airflow/cli/cli_config.py [airflow-core/src/airflow/cli/cli_config.py:1-53](), airflow-core/src/airflow/cli/commands/team_command.py [airflow-core/src/airflow/cli/commands/team_command.py:91-124](), airflow-core/src/airflow/cli/commands/db_command.py [airflow-core/src/airflow/cli/commands/db_command.py:45-52]()

---

## 16.2 airflowctl Remote CLI
The `airflowctl` package provides a standalone remote client interface for interacting with Airflow REST APIs without requiring direct container or cluster access. It implements modular command groups, YAML-backed help text parsing, and strict error handling wrappers (`airflow-ctl/src/airflowctl/ctl/cli_config.py`).

Requests are routed through operations layers (`airflow-ctl/src/airflowctl/api/operations.py`) and managed via the `Client` class (`airflow-ctl/src/airflowctl/api/client.py`), which handles authentication tokens, keyring integrations, and server connection validation. Coverage and integration tests (`airflow-ctl-tests/tests/airflowctl_tests/test_airflowctl_commands.py`) enforce command alignment against the OpenAPI specification.

For details, see [airflowctl Remote CLI](#16.2).

Title: airflowctl Request Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCommand["airflowctl dags list"]
    end
    subgraph "CodeEntitySpace"
        Parser["airflow-ctl/src/airflowctl/ctl/cli_config.py"]
        Ops["airflow-ctl/src/airflowctl/api/operations.py:BaseOperations"]
        Client["airflow-ctl/src/airflowctl/api/client.py:Client"]
        TestFixture["airflow-ctl-tests/tests/airflowctl_tests/test_airflowctl_commands.py"]
    end
    UserCommand --> Parser
    Parser --> Ops
    Ops --> Client
    TestFixture -->|"Validates"| Parser
```
Sources: airflow-ctl/src/airflowctl/ctl/cli_config.py [airflow-ctl/src/airflowctl/ctl/cli_config.py:37-67](), airflow-ctl/src/airflowctl/api/operations.py [airflow-ctl/src/airflowctl/api/operations.py:38-92](), airflow-ctl/src/airflowctl/api/client.py [airflow-ctl/src/airflowctl/api/client.py:38-65](), airflow-ctl-tests/tests/airflowctl_tests/test_airflowctl_commands.py [airflow-ctl-tests/tests/airflowctl_tests/test_airflowctl_commands.py:46-149]()

---

