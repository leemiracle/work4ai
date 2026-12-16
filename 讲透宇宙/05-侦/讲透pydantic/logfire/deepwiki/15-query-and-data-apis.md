<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 15 Query and Data APIs · fetched 2026-11-25 -->

# Query and Data APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/how-to-guides/detect-service-is-down.md](docs/how-to-guides/detect-service-is-down.md)
- [docs/how-to-guides/query-api.md](docs/how-to-guides/query-api.md)
- [logfire-api/logfire_api/db_api.pyi](logfire-api/logfire_api/db_api.pyi)
- [logfire-api/logfire_api/experimental/query_client.pyi](logfire-api/logfire_api/experimental/query_client.pyi)
- [logfire-api/logfire_api/query_client.pyi](logfire-api/logfire_api/query_client.pyi)
- [tests/test_db_api.py](tests/test_db_api.py)
- [tests/test_query_client.py](tests/test_query_client.py)
- [tests/test_query_client_errors.py](tests/test_query_client_errors.py)

</details>



This page provides a high-level overview of how to programmatically access Logfire data. Logfire offers various APIs for querying telemetry data, managing datasets, and interacting with the platform. These APIs enable users to integrate Logfire data into their workflows, perform advanced analysis, and automate tasks.

The primary methods for programmatic access include:
*   **Query Client and SQL API**: For executing SQL queries against Logfire data.
*   **Datasets, Evals, and Annotations**: For managing experimental data, evaluations, and human annotations.
*   **Platform REST API Client**: For broader programmatic interaction with the Logfire platform, including audit logs and authentication.

For detailed information on each of these areas, please refer to their respective child pages.

## Query Client and SQL API

Logfire provides a web API that allows you to run arbitrary SQL queries against the data stored in your Logfire projects. This is a powerful way to retrieve data for export, analysis, or integration with other tools. To simplify interaction with this API from Python, Logfire offers both synchronous (`LogfireQueryClient`) and asynchronous (`AsyncLogfireQueryClient`) clients. These clients require a **read token** for authentication, which can be generated either through the Logfire web interface or via the Logfire CLI.

The query API supports various output formats, including JSON, Apache Arrow, and CSV, allowing flexibility in how you consume the data. Additionally, Logfire provides a DB API 2.0 (PEP 249) compliant interface, `logfire.db_api`, which wraps the query client, offering a familiar database interaction pattern for Python developers.

For details on generating read tokens, using the query clients, the supported SQL syntax, and handling errors, see [Query Client and SQL API](#15.1).

### Query Client Architecture

The query clients (`LogfireQueryClient` and `AsyncLogfireQueryClient`) are built on top of `httpx` and provide a convenient Python interface to the Logfire query API. They handle authentication, request formatting, and response parsing, including error handling for various HTTP status codes.

```mermaid
graph TD
    A[Python Application] -->|Uses| B(LogfireQueryClient / AsyncLogfireQueryClient)
    B -->|Makes HTTP POST request to| C(Logfire Query API Endpoint)
    C -->|Authenticates with| D(Read Token)
    C -->|Executes| E(SQL Query)
    C -->|Returns data in| F(JSON, Apache Arrow, CSV)
    B -->|Parses and returns| G(Query Results)
    B -->|Raises specific exceptions for| H(QueryExecutionError, QueryRequestError, UnexpectedResponseError)
```
Sources: [docs/how-to-guides/query-api.md:49-70](), [logfire-api/logfire_api/query_client.pyi:12-20](), [logfire-api/logfire_api/experimental/query_client.pyi:15-23]()

### DB API 2.0 (PEP 249) Interface

The `logfire.db_api` module provides a Python DB API 2.0 compliant interface for interacting with Logfire's query capabilities. This allows developers familiar with standard database interfaces to query Logfire data using `Connection` and `Cursor` objects. The `connect()` function initializes a `Connection` object, which in turn uses a `LogfireQueryClient` internally.

```mermaid
graph TD
    A[Python Application] -->|Uses| B(logfire.db_api.connect())
    B -->|Returns| C(logfire.db_api.Connection)
    C -->|Creates| D(logfire.db_api.Cursor)
    D -->|Executes SQL via| E(LogfireQueryClient)
    E -->|Queries| F(Logfire Query API)
    F -->|Returns data to| D
    D -->|Provides methods like| G(fetchone(), fetchmany(), fetchall())
```
Sources: [logfire-api/logfire_api/db_api.pyi:33-106](), [tests/test_db_api.py:103-109]()

## Datasets, Evals and Annotations

Logfire offers experimental features for managing datasets, conducting evaluations (evals), and applying human annotations to telemetry data. These capabilities are crucial for machine learning and AI development workflows, allowing users to track experiments, assess model performance, and refine data through human feedback. The `logfire.experimental` module houses the clients and APIs for these features.

For a comprehensive guide on using these experimental features, including how to define datasets, run evals, and manage annotations, see [Datasets, Evals and Annotations](#15.2).

## Platform REST API Client

Beyond the query and data-specific APIs, Logfire provides a more general-purpose REST API client within `logfire.experimental.api_client`. This client allows for programmatic interaction with various aspects of the Logfire platform, such as accessing audit logs and managing OAuth applications or API key authentication for broader platform access. This client is designed for advanced use cases requiring direct interaction with the Logfire backend services.

For detailed information on the `logfire.experimental.api_client` module, including its capabilities and authentication methods, see [Platform REST API Client](#15.3).
Sources: [CLAUDE.md:50]()

---

