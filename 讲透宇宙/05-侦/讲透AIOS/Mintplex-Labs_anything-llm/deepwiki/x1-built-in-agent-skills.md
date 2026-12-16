<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · extra page Built-in Agent Skills · fetched 2026-11-16 -->

# Built-in Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [frontend/src/components/ImageGenerationSelection/GeminiOptions/index.jsx](frontend/src/components/ImageGenerationSelection/GeminiOptions/index.jsx)
- [frontend/src/components/ImageGenerationSelection/ImageDimensionSelection/index.jsx](frontend/src/components/ImageGenerationSelection/ImageDimensionSelection/index.jsx)
- [frontend/src/components/ImageGenerationSelection/LlmmanOptions/index.jsx](frontend/src/components/ImageGenerationSelection/LlmmanOptions/index.jsx)
- [frontend/src/components/ImageGenerationSelection/LocalAiOptions/index.jsx](frontend/src/components/ImageGenerationSelection/LocalAiOptions/index.jsx)
- [frontend/src/pages/Admin/Agents/DefaultSkillPanel/index.jsx](frontend/src/pages/Admin/Agents/DefaultSkillPanel/index.jsx)
- [frontend/src/pages/Admin/Agents/GenericSkillPanel/index.jsx](frontend/src/pages/Admin/Agents/GenericSkillPanel/index.jsx)
- [frontend/src/pages/Admin/Agents/SQLConnectorSelection/DBConnection.jsx](frontend/src/pages/Admin/Agents/SQLConnectorSelection/DBConnection.jsx)
- [frontend/src/pages/Admin/Agents/SQLConnectorSelection/index.jsx](frontend/src/pages/Admin/Agents/SQLConnectorSelection/index.jsx)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx](frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/icons/anysearch.png](frontend/src/pages/Admin/Agents/WebSearchSelection/icons/anysearch.png)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/icons/firecrawl.png](frontend/src/pages/Admin/Agents/WebSearchSelection/icons/firecrawl.png)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/icons/keenable.png](frontend/src/pages/Admin/Agents/WebSearchSelection/icons/keenable.png)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx](frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx)
- [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx](frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx)
- [server/__tests__/utils/SQLConnectors/connectionParser.test.js](server/__tests__/utils/SQLConnectors/connectionParser.test.js)
- [server/__tests__/utils/agents/aibitat/providers/helpers/anthropicTooled.test.js](server/__tests__/utils/agents/aibitat/providers/helpers/anthropicTooled.test.js)
- [server/__tests__/utils/agents/aibitat/providers/helpers/tooled.test.js](server/__tests__/utils/agents/aibitat/providers/helpers/tooled.test.js)
- [server/__tests__/utils/agents/aibitat/providers/helpers/untooled.test.js](server/__tests__/utils/agents/aibitat/providers/helpers/untooled.test.js)
- [server/utils/ImageGenerators/base.js](server/utils/ImageGenerators/base.js)
- [server/utils/ImageGenerators/gemini/index.js](server/utils/ImageGenerators/gemini/index.js)
- [server/utils/ImageGenerators/index.js](server/utils/ImageGenerators/index.js)
- [server/utils/ImageGenerators/llmman/index.js](server/utils/ImageGenerators/llmman/index.js)
- [server/utils/ImageGenerators/localAi/index.js](server/utils/ImageGenerators/localAi/index.js)
- [server/utils/ImageGenerators/ollama/index.js](server/utils/ImageGenerators/ollama/index.js)
- [server/utils/ImageGenerators/openRouter/index.js](server/utils/ImageGenerators/openRouter/index.js)
- [server/utils/agents/aibitat/plugins/generate-image.js](server/utils/agents/aibitat/plugins/generate-image.js)
- [server/utils/agents/aibitat/plugins/rechart.js](server/utils/agents/aibitat/plugins/rechart.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MySQL.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MySQL.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/utils.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/utils.js)
- [server/utils/agents/aibitat/plugins/sql-agent/get-table-schema.js](server/utils/agents/aibitat/plugins/sql-agent/get-table-schema.js)
- [server/utils/agents/aibitat/plugins/sql-agent/list-table.js](server/utils/agents/aibitat/plugins/sql-agent/list-table.js)
- [server/utils/agents/aibitat/plugins/sql-agent/query.js](server/utils/agents/aibitat/plugins/sql-agent/query.js)
- [server/utils/agents/aibitat/plugins/summarize.js](server/utils/agents/aibitat/plugins/summarize.js)
- [server/utils/agents/aibitat/plugins/web-browsing.js](server/utils/agents/aibitat/plugins/web-browsing.js)
- [server/utils/agents/aibitat/plugins/web-scraping.js](server/utils/agents/aibitat/plugins/web-scraping.js)
- [server/utils/agents/aibitat/providers/helpers/anthropicTooled.js](server/utils/agents/aibitat/providers/helpers/anthropicTooled.js)
- [server/utils/agents/aibitat/utils/summarize.js](server/utils/agents/aibitat/utils/summarize.js)
- [server/utils/http/index.js](server/utils/http/index.js)

</details>



AnythingLLM agents are equipped with a variety of built-in skills that enable them to interact with the external world, process information, and generate content. These skills cover web browsing, web scraping, SQL database interaction, file system operations, email and calendar management, summarization, and image and chart generation. This page details the implementation and usage of these core agent capabilities.

## Web Browsing and Search Providers

The `web-browsing` skill allows agents to search the internet for real-time information. It integrates with various search providers, enabling agents to find current news, updates, prices, weather, and other live data.

### Implementation Details

The `web-browsing` plugin [server/utils/agents/aibitat/plugins/web-browsing.js:6-148]() is part of the AIbitat framework and registers a function named `web-browsing`.

- **`description`**: "Search the internet for real-time information. Look online for current news, recent updates, latest changes, or any information not available locally. Browse the web to find answers about current events, prices, weather, or live data." [server/utils/agents/aibitat/plugins/web-browsing.js:23-25]()
- **`parameters`**: Expects a `query` string for the search term. [server/utils/agents/aibitat/plugins/web-browsing.js:41-51]()
- **`handler`**: The core logic for executing the search. It calls the `search` method with the provided query. [server/utils/agents/aibitat/plugins/web-browsing.js:52-59]()
- **`search` method**: This method dynamically selects a search engine based on the `agent_search_provider` system setting [server/utils/agents/aibitat/plugins/web-browsing.js:66-69](). If no provider is configured, it defaults to `_youSearch` (You.com's keyless free tier, which falls back to DuckDuckGo) [server/utils/agents/aibitat/plugins/web-browsing.js:124-127]().
- **Supported Search Engines**: The `search` method uses a `switch` statement to route the query to the appropriate internal search engine handler (e.g., `_serpApi`, `_searchApi`, `_bingWebSearch`, `_duckDuckGoEngine`, etc.) [server/utils/agents/aibitat/plugins/web-browsing.js:71-123]().
- **Citations**: The `reportSearchResultsCitations` function [server/utils/agents/aibitat/plugins/web-browsing.js:148-171]() processes search results and generates citations that can be displayed in the chat UI, including the title, link, and snippet of each result.

### Data Flow

1.  An agent receives a prompt requiring web search.
2.  The AIbitat framework invokes the `web-browsing` plugin's `handler` with the search `query`.
3.  The `handler` calls the `search` method.
4.  The `search` method retrieves the configured `agent_search_provider` from `SystemSettings` [server/utils/agents/aibitat/plugins/web-browsing.js:68]().
5.  Based on the provider, the `search` method dispatches the query to the corresponding internal search function (e.g., `_serpApi(query)`).
6.  The selected search engine API is called, and its results are returned.
7.  The `reportSearchResultsCitations` function processes these results to create structured citations.
8.  The search results (or a summary thereof) are returned to the agent.

### Configuration

Users can configure their preferred web search provider in the Admin settings. The frontend component `AgentWebSearchSelection` [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:177-185]() displays a list of available search providers and allows administrators to select one.

-   **`SEARCH_PROVIDERS`**: An array defining various search providers, their names, values, logos, and descriptions. [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:46-174]()
-   **`updateChoice`**: Updates the selected provider state and marks that changes have been made. [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:188-191]()
-   **`useEffect`**: Fetches the currently configured `agent_search_provider` from system preferences on component mount. [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:193-201]()

Each search provider has its own options component (e.g., `SerpApiOptions`, `SearchApiOptions`) [frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx:13-150]() for configuring API keys and specific engine settings.

### Diagram: Web Browsing Data Flow

```mermaid
graph TD
    A[Agent Prompt] --> B{AIbitat AgentHandler};
    B --> C{web-browsing plugin};
    C -- "query" --> D[web-browsing.js:handler];
    D -- "call search(query)" --> E[web-browsing.js:search];
    E -- "get agent_search_provider" --> F[SystemSettings.get];
    F -- "provider name" --> E;
    E -- "dispatch to _[provider]Search(query)" --> G{External Search API};
    G -- "Search Results" --> H[web-browsing.js:reportSearchResultsCitations];
    H -- "Formatted Citations" --> B;
    G -- "Raw Results" --> C;
    C --> I[Agent Response];

    subgraph Frontend Configuration
        J[Admin UI: AgentWebSearchSelection] --> K[Admin.systemPreferencesByFields];
        K -- "agent_search_provider" --> J;
        J -- "User Selection" --> L[System.updateSystem];
        L -- "Update agent_search_provider" --> F;
    end
```
Sources:
- [server/utils/agents/aibitat/plugins/web-browsing.js:6-148]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:23-25]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:41-51]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:52-59]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:66-69]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:71-123]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:124-127]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:148-171]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:177-185]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:46-174]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:188-191]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:193-201]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx:13-150]()

## Web Scraping

The `web-scraping` skill allows agents to read and extract content from specific web page URLs. This is useful when an agent has a direct link and needs to access the content of that page.

### Implementation Details

The `web-scraping` plugin [server/utils/agents/aibitat/plugins/web-scraping.js:5-152]() is also an AIbitat plugin.

-   **`description`**: "Read and extract content from a specific webpage URL. Fetch the text from a website, get the contents of a link, or visit a URL to see what it says. Use when you have a specific web address to read." [server/utils/agents/aibitat/plugins/web-scraping.js:18-20]()
-   **`parameters`**: Expects a `url` string, which is the complete web address to scrape. [server/utils/agents/aibitat/plugins/web-scraping.js:37-44]()
-   **`handler`**: Calls the `scrape` method with the provided URL. [server/utils/agents/aibitat/plugins/web-scraping.js:47-60]()
-   **`scrape` method**:
    -   Uses `CollectorApi().getLinkContent(url)` [server/utils/agents/aibitat/plugins/web-scraping.js:101-102]() to fetch the raw text content of the URL.
    -   Reports a URL citation using `reportUrlCitation` [server/utils/agents/aibitat/plugins/web-scraping.js:117]() for the chat UI.
    -   Checks the token count of the scraped content using `TokenManager` [server/utils/agents/aibitat/plugins/web-scraping.js:118-122]().
    -   If the content exceeds the model's context limit, it calls `summarizeContent` [server/utils/agents/aibitat/plugins/web-scraping.js:137-142]() to condense the content before returning it.
-   **`reportUrlCitation`**: Creates a citation object for the scraped URL, including its ID, title (hostname + pathname), and the scraped text. [server/utils/agents/aibitat/plugins/web-scraping.js:67-86]()

### Data Flow

1.  An agent receives a prompt with a URL to read.
2.  The AIbitat framework invokes the `web-scraping` plugin's `handler` with the `url`.
3.  The `handler` calls the `scrape` method.
4.  The `scrape` method uses `CollectorApi` to retrieve the content of the URL.
5.  The content is checked for length. If too long, it's summarized using the `summarizeContent` utility [server/utils/agents/aibitat/utils/summarize.js]().
6.  A citation for the URL and its content is generated via `reportUrlCitation`.
7.  The (potentially summarized) content is returned to the agent.

Sources:
- [server/utils/agents/aibitat/plugins/web-scraping.js:5-152]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:18-20]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:37-44]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:47-60]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:67-86]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:101-102]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:117]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:118-122]()
- [server/utils/agents/aibitat/plugins/web-scraping.js:137-142]()
- [server/utils/agents/aibitat/utils/summarize.js]()

## SQL Agent Connectors

The SQL agent skills allow agents to interact with various SQL databases. This includes listing available databases, querying table schemas, and executing read-only SQL queries.

### Implementation Details

The SQL agent functionality is composed of several plugins and a set of database connectors.

#### `sql-query` Plugin

The `sql-query` plugin [server/utils/agents/aibitat/plugins/sql-agent/query.js:1-101]() enables agents to run read-only SQL queries.

-   **`description`**: "Run a read-only SQL query on a `database_id` which will return up rows of data related to the query. The query must only be SELECT statements which do not modify the table data. There should be a reasonable LIMIT on the return quantity to prevent long-running or queries which crash the db." [server/utils/agents/aibitat/plugins/sql-agent/query.js:15-19]()
-   **`parameters`**: Requires `database_id` (the identifier for the database connection) and `sql_query` (the raw SQL query to execute). [server/utils/agents/aibitat/plugins/sql-agent/query.js:47-59]()
-   **`handler`**:
    -   Retrieves the database configuration using `listSQLConnections()` [server/utils/agents/aibitat/plugins/sql-agent/query.js:64-65]().
    -   Instantiates the appropriate database client using `getDBClient(engine, databaseConfig)` [server/utils/agents/aibitat/plugins/sql-agent/query.js:78]().
    -   Executes the `sql_query` using `db.runQuery(sql_query)` [server/utils/agents/aibitat/plugins/sql-agent/query.js:81]().
    -   Returns the query results or an error message.

#### `list-table` Plugin

The `list-table` plugin [server/utils/agents/aibitat/plugins/sql-agent/list-table.js]() allows agents to list tables within a specified database.

-   **`description`**: "List all tables in a given database. Use this to discover what tables are available for querying."
-   **`parameters`**: Requires `database_id`.
-   **`handler`**: Connects to the specified database and executes a SQL query to retrieve table names.

#### `get-table-schema` Plugin

The `get-table-schema` plugin [server/utils/agents/aibitat/plugins/sql-agent/get-table-schema.js]() provides the schema for a specific table in a database.

-   **`description`**: "Get the schema for a specific table in a database. This is useful for understanding the structure of a table before querying it."
-   **`parameters`**: Requires `database_id` and `table_name`.
-   **`handler`**: Connects to the database and executes a SQL query to retrieve column names, types, and other schema details for the specified table.

#### SQL Connectors

The `SQLConnectors` directory [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js]() contains implementations for various database types:

-   **`MSSQL.js`**: Implements `MSSQLConnector` [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:4-114]() for Microsoft SQL Server.
    -   Uses the `mssql` package.
    -   `constructor`: Parses connection string using `ConnectionStringParser` [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:38-53]() to configure connection details.
    -   `connect()`: Establishes a connection to the MSSQL database. [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:56-59]()
    -   `runQuery(queryString, params)`: Executes a SQL query and returns results. [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:68-91]()
    -   `validateConnection()`: Tests the connection. [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:93-99]()
    -   `getTablesSql()`: Returns the SQL query to list tables. [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:102-104]()
    -   `getTableSchemaSql(table_name)`: Returns the SQL query and parameters to get table schema. [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:106-111]()
-   **`Postgresql.js`**: Implements `PostgresqlConnector` for PostgreSQL.
-   **`MySQL.js`**: Implements `MySQLConnector` for MySQL.
-   **`utils.js`**: Contains `ConnectionStringParser` [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/utils.js]() for parsing database connection strings.

### Data Flow

1.  An agent receives a prompt requiring database interaction (e.g., "list tables in `sales-db`", "query customer data").
2.  The AIbitat framework identifies the appropriate SQL agent plugin (`list-table`, `get-table-schema`, or `sql-query`).
3.  The plugin's `handler` is invoked with the `database_id` and other relevant parameters.
4.  The `handler` uses `listSQLConnections()` to find the connection details for the `database_id`.
5.  `getDBClient()` [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js]() instantiates the correct connector (e.g., `MSSQLConnector`, `PostgresqlConnector`).
6.  The connector's `runQuery` method executes the generated SQL query.
7.  The query results are returned to the agent.

### Diagram: SQL Agent Interaction

```mermaid
graph TD
    A[Agent Prompt] --> B{AIbitat AgentHandler};
    B -- "SQL-related instruction" --> C{SQL Agent Plugins};
    C -- "database_id, sql_query/table_name" --> D[sql-query.js:handler];
    D -- "listSQLConnections()" --> E[SQLConnectors/index.js:listSQLConnections];
    E -- "databaseConfig" --> D;
    D -- "getDBClient(engine, config)" --> F{Specific SQL Connector};
    F -- "runQuery(sql_query)" --> G[Database (e.g., MSSQL, Postgres, MySQL)];
    G -- "Query Results" --> F;
    F -- "Formatted Results" --> D;
    D --> B;
    B --> H[Agent Response];

    subgraph SQL Connectors
        F1[MSSQLConnector]
        F2[PostgresqlConnector]
        F3[MySQLConnector]
        F --> F1;
        F --> F2;
        F --> F3;
    end
```
Sources:
- [server/utils/agents/aibitat/plugins/sql-agent/query.js:1-101]()
- [server/utils/agents/aibitat/plugins/sql-agent/query.js:15-19]()
- [server/utils/agents/aibitat/plugins/sql-agent/query.js:47-59]()
- [server/utils/agents/aibitat/plugins/sql-agent/query.js:64-65]()
- [server/utils/agents/aibitat/plugins/sql-agent/query.js:78]()
- [server/utils/agents/aibitat/plugins/sql-agent/query.js:81]()
- [server/utils/agents/aibitat/plugins/sql-agent/list-table.js]()
- [server/utils/agents/aibitat/plugins/sql-agent/get-table-schema.js]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:4-114]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:38-53]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:56-59]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:68-91]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:93-99]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:102-104]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:106-111]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/utils.js]()

## Filesystem and File Creation

The `document-summarizer` plugin [server/utils/agents/aibitat/plugins/summarize.js:6-183]() provides capabilities related to listing and summarizing documents within a workspace, which can be seen as a form of filesystem interaction. While direct file creation is not explicitly detailed as a separate plugin, the ability to interact with documents implies management of files.

### Implementation Details

The `document-summarizer` plugin:

-   **`description`**: "List all documents in the workspace or summarize a specific document. See what files are available, get a summary of a document's contents, or read and condense a file into key points." [server/utils/agents/aibitat/plugins/summarize.js:18-20]()
-   **`parameters`**:
    -   `action`: Can be `"list"` (to list available files) or `"summarize"` (to summarize a specific file). [server/utils/agents/aibitat/plugins/summarize.js:45-49]()
    -   `document_filename`: The name of the document to summarize (optional for `"list"` action). [server/utils/agents/aibitat/plugins/summarize.js:50-55]()
-   **`handler`**: Dispatches to `listDocuments()` or `summarizeDoc()` based on the `action`. [server/utils/agents/aibitat/plugins/summarize.js:60-63]()
-   **`listDocuments()`**:
    -   Fetches documents associated with the current workspace using `Document.where({ workspaceId: ... })` [server/utils/agents/aibitat/plugins/summarize.js:75-77]().
    -   Returns a JSON string of found documents, including their `document_id`, `filename`, and `description`. [server/utils/agents/aibitat/plugins/summarize.js:84-91]()
-   **`summarizeDoc(filename)`**:
    -   First calls `listDocuments()` to verify the file exists. [server/utils/agents/aibitat/plugins/summarize.js:104-106]()
    -   Retrieves the full content of the document using `Document.content(docInfo.document_id)` [server/utils/agents/aibitat/plugins/summarize.js:125]().
    -   Reports a citation for the summarized document. [server/utils/agents/aibitat/plugins/summarize.js:139-145]()
    -   If the content is too large, it uses the `summarizeContent` utility [server/utils/agents/aibitat/utils/summarize.js]() to condense it. [server/utils/agents/aibitat/plugins/summarize.js:162-167]()

Sources:
- [server/utils/agents/aibitat/plugins/summarize.js:6-183]()
- [server/utils/agents/aibitat/plugins/summarize.js:18-20]()
- [server/utils/agents/aibitat/plugins/summarize.js:45-49]()
- [server/utils/agents/aibitat/plugins/summarize.js:50-55]()
- [server/utils/agents/aibitat/plugins/summarize.js:60-63]()
- [server/utils/agents/aibitat/plugins/summarize.js:75-77]()
- [server/utils/agents/aibitat/plugins/summarize.js:84-91]()
- [server/utils/agents/aibitat/plugins/summarize.js:104-106]()
- [server/utils/agents/aibitat/plugins/summarize.js:125]()
- [server/utils/agents/aibitat/plugins/summarize.js:139-145]()
- [server/utils/agents/aibitat/plugins/summarize.js:162-167]()
- [server/utils/agents/aibitat/utils/summarize.js]()

## Gmail, Outlook, Google Calendar

While specific plugin files for Gmail, Outlook, and Google Calendar are not provided in the given context, the architecture supports the integration of such services. These would typically be implemented as AIbitat plugins, similar to `web-browsing` or `document-summarizer`, with their own `description`, `parameters`, and `handler` methods that interact with the respective external APIs.

For example, a Gmail plugin might have actions like "list_emails", "read_email", "send_email", each with specific parameters (e.g., `sender`, `subject`, `email_id`, `recipient`, `body`).

## Summarization

Summarization is a core utility used by several agent skills, particularly `web-scraping` and `document-summarizer`, to handle large amounts of text that exceed the LLM's context window.

### Implementation Details

The `summarizeContent` utility [server/utils/agents/aibitat/utils/summarize.js]() is responsible for condensing text.

-   It takes `provider`, `model`, `content`, and the `aibitat` instance as arguments.
-   It uses the configured LLM provider to generate a summary of the `content`.
-   The `TokenManager` is used to estimate token counts and determine if summarization is necessary.

Sources:
- [server/utils/agents/aibitat/utils/summarize.js]()

## Image Generation

The `generate-image` plugin allows agents to create images based on textual prompts.

### Implementation Details

The `generate-image` plugin [server/utils/agents/aibitat/plugins/generate-image.js]() integrates with various image generation providers.

-   **`description`**: "Generate an image from a text prompt. Use this to create visual content based on descriptions."
-   **`parameters`**: Expects a `prompt` string describing the desired image.
-   **`handler`**:
    -   Retrieves the configured image generation provider from `SystemSettings`.
    -   Instantiates the appropriate image generator (e.g., `OpenAIImageGenerator`, `OllamaImageGenerator`, `GeminiImageGenerator`).
    -   Calls the `generateImage` method of the selected generator.

#### `BaseImageGenerator`

The `BaseImageGenerator` class [server/utils/ImageGenerators/base.js:18-173]() provides a common interface for all image generation providers.

-   **`constructor({ client, model, className })`**: Initializes with an API client, model name, and class name. [server/utils/ImageGenerators/base.js:21-25]()
-   **`generateImage({ prompt, size, signal })`**:
    -   Determines the image size, falling back to `IMAGE_GEN_SIZE_PREF` environment variable or `DEFAULT_IMAGE_SIZE` ("1024x1024") [server/utils/ImageGenerators/base.js:45-47]().
    -   Calls `requestImage` to perform the actual API call. [server/utils/ImageGenerators/base.js:48]()
-   **`editImage({ prompt, images, size, signal })`**:
    -   Supports image editing/transformation using OpenAI-compatible `/v1/images/edits` endpoint. [server/utils/ImageGenerators/base.js:59-60]()
    -   Constructs `FormData` with the prompt, size, and reference images. [server/utils/ImageGenerators/base.js:66-77]()
    -   Sends a POST request to the image editing endpoint. [server/utils/ImageGenerators/base.js:79-87]()
-   **`requestImage(prompt, size, signal)`**:
    -   Makes the API call to the image generation service (e.g., `this.client.images.generate`). [server/utils/ImageGenerators/base.js:144-152]()
    -   Parses the response, handling both `b64_json` and `url` formats for the generated image. [server/utils/ImageGenerators/base.js:158-168]()
    -   Uses `safeJsonParse` [server/utils/http/index.js:78-97]() to handle potential non-JSON responses from some providers. [server/utils/ImageGenerators/base.js:158-159]()

#### Supported Image Generation Providers

The system supports various image generation providers, each with its own implementation extending `BaseImageGenerator`:

-   **`OpenAI`**: `server/utils/ImageGenerators/openai/index.js`
-   **`Gemini`**: `server/utils/ImageGenerators/gemini/index.js`
-   **`Ollama`**: `server/utils/ImageGenerators/ollama/index.js`
-   **`Lemonade`**: `server/utils/ImageGenerators/lemonade/index.js`
-   **`LocalAI`**: `server/utils/ImageGenerators/localAi/index.js`
-   **`llmman`**: `server/utils/ImageGenerators/llmman/index.js`
-   **`OpenRouter`**: `server/utils/ImageGenerators/openRouter/index.js`

### Configuration

The `ImageGenerationPreference` page [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:82-122]() in the frontend allows administrators to select and configure their preferred image generation provider.

-   **`PROVIDERS`**: An array listing available image generation providers, their names, values, logos, and options components. [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:29-79]()
-   **`handleSubmit`**: Saves the selected provider and its settings to the system. [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:90-107]()
-   **`useEffect`**: Fetches current image generation settings on load. [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:114-122]()

Sources:
- [server/utils/agents/aibitat/plugins/generate-image.js]()
- [server/utils/ImageGenerators/base.js:18-173]()
- [server/utils/ImageGenerators/base.js:21-25]()
- [server/utils/ImageGenerators/base.js:45-47]()
- [server/utils/ImageGenerators/base.js:48]()
- [server/utils/ImageGenerators/base.js:59-60]()
- [server/utils/ImageGenerators/base.js:66-77]()
- [server/utils/ImageGenerators/base.js:79-87]()
- [server/utils/ImageGenerators/base.js:144-152]()
- [server/utils/ImageGenerators/base.js:158-159]()
- [server/utils/ImageGenerators/base.js:158-168]()
- [server/utils/http/index.js:78-97]()
- [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:82-122]()
- [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:29-79]()
- [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:90-107]()
- [frontend/src/pages/GeneralSettings/ImageGenerationPreference/index.jsx:114-122]()

## Chart Generation

The `rechart` plugin enables agents to generate various types of charts from data.

### Implementation Details

The `rechart` plugin [server/utils/agents/aibitat/plugins/rechart.js:9-11]() is an AIbitat plugin that provides chart generation capabilities.

-   **`description`**: "Generate a chart from data. Use this to visualize data in various chart formats like bar, line, pie, etc."
-   **`parameters`**: Expects `chart_type` (e.g., "bar", "line", "pie"), `data` (the dataset for the chart), and `options` (configuration for the chart).
-   **`handler`**:
    -   Processes the input data and chart type.
    -   Generates a chart image or a JSON representation suitable for rendering.
    -   Returns the chart output to the agent.

Sources:
- [server/utils/agents/aibitat/plugins/rechart.js:9-11]()

---

