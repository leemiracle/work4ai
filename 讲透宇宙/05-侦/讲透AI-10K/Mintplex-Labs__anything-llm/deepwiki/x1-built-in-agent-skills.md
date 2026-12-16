<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · extra page Built-in Agent Skills · fetched 2026-11-19 -->

# Built-in Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [frontend/src/pages/Admin/Agents/DefaultSkillPanel/index.jsx](frontend/src/pages/Admin/Agents/DefaultSkillPanel/index.jsx)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx](frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/icons/firecrawl.png](frontend/src/pages/Admin/Agents/WebSearchSelection/icons/firecrawl.png)
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx](frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx)
- [server/__tests__/utils/SQLConnectors/connectionParser.test.js](server/__tests__/utils/SQLConnectors/connectionParser.test.js)
- [server/__tests__/utils/agents/aibitat/plugins/create-files/images.test.js](server/__tests__/utils/agents/aibitat/plugins/create-files/images.test.js)
- [server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/images.test.js](server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/images.test.js)
- [server/utils/agents/aibitat/plugins/create-files/docx/utils.js](server/utils/agents/aibitat/plugins/create-files/docx/utils.js)
- [server/utils/agents/aibitat/plugins/create-files/images.js](server/utils/agents/aibitat/plugins/create-files/images.js)
- [server/utils/agents/aibitat/plugins/create-files/pdf/create-pdf-file.js](server/utils/agents/aibitat/plugins/create-files/pdf/create-pdf-file.js)
- [server/utils/agents/aibitat/plugins/create-files/pptx/images.js](server/utils/agents/aibitat/plugins/create-files/pptx/images.js)
- [server/utils/agents/aibitat/plugins/filesystem/lib.js](server/utils/agents/aibitat/plugins/filesystem/lib.js)
- [server/utils/agents/aibitat/plugins/gmail/lib.js](server/utils/agents/aibitat/plugins/gmail/lib.js)
- [server/utils/agents/aibitat/plugins/gmail/search/gmail-read-thread.js](server/utils/agents/aibitat/plugins/gmail/search/gmail-read-thread.js)
- [server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-event.js](server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-event.js)
- [server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-events-for-day.js](server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-events-for-day.js)
- [server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-events.js](server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-events.js)
- [server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-upcoming-events.js](server/utils/agents/aibitat/plugins/google-calendar/events/gcal-get-upcoming-events.js)
- [server/utils/agents/aibitat/plugins/google-calendar/lib.js](server/utils/agents/aibitat/plugins/google-calendar/lib.js)
- [server/utils/agents/aibitat/plugins/outlook/lib.js](server/utils/agents/aibitat/plugins/outlook/lib.js)
- [server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js](server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MySQL.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MySQL.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/utils.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/utils.js)
- [server/utils/agents/aibitat/plugins/web-browsing.js](server/utils/agents/aibitat/plugins/web-browsing.js)

</details>



AnythingLLM agents are equipped with a variety of built-in skills that enable them to interact with the external world, process information, and generate content. These skills cover web browsing, web scraping, SQL database interaction, filesystem operations, file creation (PDF, DOCX, etc.), email and calendar management (Gmail, Outlook, Google Calendar), summarization, image generation, and chart generation. This page details the implementation and usage of these core agent capabilities.

## Web Browsing and Search Providers

The `web-browsing` skill allows agents to search the internet for real-time information [server/utils/agents/aibitat/plugins/web-browsing.js:6-24](). It integrates with various search providers, enabling agents to find current news, updates, prices, weather, and other live data.

### Implementation Details

The `web-browsing` plugin [server/utils/agents/aibitat/plugins/web-browsing.js:6-148]() is part of the AIbitat framework and registers a function named `web-browsing`.

- **`description`**: "Search the internet for real-time information. Look online for current news, recent updates, latest changes, or any information not available locally. Browse the web to find answers about current events, prices, weather, or live data." [server/utils/agents/aibitat/plugins/web-browsing.js:23-24]()
- **`parameters`**: Expects a `query` string for the search term [server/utils/agents/aibitat/plugins/web-browsing.js:41-51]().
- **`handler`**: The core logic for executing the search. It calls the `search` method with the provided query [server/utils/agents/aibitat/plugins/web-browsing.js:52-59]().
- **`search` method**: This method dynamically selects a search engine based on the `agent_search_provider` system setting [server/utils/agents/aibitat/plugins/web-browsing.js:66-69](). If no provider is configured, it defaults to `_youSearch` (You.com's keyless free tier, which falls back to DuckDuckGo) [server/utils/agents/aibitat/plugins/web-browsing.js:127-129]().
- **Supported Search Engines**: The `search` method uses a `switch` statement to route the query to the appropriate internal search engine handler (e.g., `_serpApi`, `_searchApi`, `_bingWebSearch`, `_duckDuckGoEngine`, etc.) [server/utils/agents/aibitat/plugins/web-browsing.js:71-123]().
- **Citations**: The `reportSearchResultsCitations` function [server/utils/agents/aibitat/plugins/web-browsing.js:139-162]() processes search results and generates citations that can be displayed in the chat UI, including the title, link, and snippet of each result.

### Data Flow

1. An agent receives a prompt requiring web search.
2. The AIbitat framework invokes the `web-browsing` plugin's `handler` with the search `query`.
3. The `handler` calls the `search` method.
4. The `search` method retrieves the configured `agent_search_provider` from `SystemSettings` [server/utils/agents/aibitat/plugins/web-browsing.js:67-69]().
5. Based on the provider, the `search` method dispatches the query to the corresponding internal search function (e.g., `_serpApi(query)`).
6. The selected search engine API is called, and its results are returned.
7. The `reportSearchResultsCitations` function processes these results to create structured citations.
8. The search results (or a summary thereof) are returned to the agent.

### Configuration

Users can configure their preferred web search provider in the Admin settings. The frontend component `AgentWebSearchSelection` [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:186-198]() displays a list of available search providers and allows administrators to select one.

- **`SEARCH_PROVIDERS`**: An array defining various search providers, their names, values, logos, and descriptions [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:48-184]().
- **`updateChoice`**: Updates the selected provider state and marks that changes have been made [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:197-198]().

Each search provider has its own options component (e.g., `SerpApiOptions`, `SearchApiOptions`, `SerperDotDevOptions`) [frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx:13-173]() for configuring API keys and specific engine settings.

### Diagram: Web Browsing Code Entity Integration

```mermaid
graph TD
    UserPrompt["Natural Language Prompt"] --> AgentHandler["AIbitat AgentHandler"]
    AgentHandler --> WebBrowsingPlugin["webBrowsing plugin\nserver/utils/agents/aibitat/plugins/web-browsing.js"]
    WebBrowsingPlugin --> HandlerFunc["handler()\nserver/utils/agents/aibitat/plugins/web-browsing.js:52"]
    HandlerFunc --> SearchMethod["search(query)\nserver/utils/agents/aibitat/plugins/web-browsing.js:66"]
    SearchMethod --> SysSettings["SystemSettings.get\nserver/models/systemSettings.js"]
    SysSettings --> SwitchEngine["Switch Provider\n(_serpApi, _youSearch, etc.)"]
    SwitchEngine --> ExternalAPI["External Search Provider API"]
    ExternalAPI --> CitationFn["reportSearchResultsCitations()\nserver/utils/agents/aibitat/plugins/web-browsing.js:139"]
    CitationFn --> ReturnAgent["Return Results to Agent"]
```
Sources:
- [server/utils/agents/aibitat/plugins/web-browsing.js:6-148]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:23-25]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:41-51]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:52-59]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:66-69]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:71-123]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:127-129]()
- [server/utils/agents/aibitat/plugins/web-browsing.js:139-162]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:48-184]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/index.jsx:186-198]()
- [frontend/src/pages/Admin/Agents/WebSearchSelection/SearchProviderOptions/index.jsx:13-173]()

## Web Scraping

The `web-scraping` skill allows agents to read and extract content from specific web page URLs. This is useful when an agent has a direct link and needs to access the content of that page.

### Implementation Details

The `web-scraping` plugin is an AIbitat plugin that reads URL contents using the collector backend.

- **`description`**: "Read and extract content from a specific webpage URL. Fetch the text from a website, get the contents of a link, or visit a URL to see what it says. Use when you have a specific web address to read."
- **`parameters`**: Expects a `url` string, which is the complete web address to scrape.
- **`handler`**: Calls the `scrape` method with the provided URL.
- **`scrape` method**:
  - Uses `CollectorApi().getLinkContent(url)` to fetch the raw text content of the URL.
  - Reports a URL citation using `reportUrlCitation` for the chat UI.
  - Checks the token count of the scraped content using `TokenManager`.
  - If the content exceeds the model's context limit, it calls `summarizeContent` to condense the content before returning it.

### Data Flow

1. An agent receives a prompt with a URL to read.
2. The AIbitat framework invokes the `web-scraping` plugin's `handler` with the `url`.
3. The `handler` calls the `scrape` method.
4. The `scrape` method uses `CollectorApi` to retrieve the content of the URL.
5. The content is checked for length. If too long, it's summarized using the `summarizeContent` utility.
6. A citation for the URL and its content is generated via `reportUrlCitation`.
7. The (potentially summarized) content is returned to the agent.

Sources:
- [server/utils/agents/aibitat/plugins/web-scraping.js]()

## SQL Agent Connectors

The SQL agent skills allow agents to interact with various SQL databases. This includes listing available databases, querying table schemas, and executing read-only SQL queries.

### Implementation Details

The SQL agent functionality is composed of several plugins and a set of database connectors supporting engines like Microsoft SQL Server (`MSSQL.js`), PostgreSQL (`Postgresql.js`), and MySQL (`MySQL.js`).

- **`MSSQLConnector`**: Defined in `server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:4-114`.
  - Uses the `mssql` package.
  - `#parseDatabase()`: Parses RFC-3986 connection strings via `ConnectionStringParser` [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:37-54]().
  - `runQuery(queryString, params)`: Connects, executes query with parameterized inputs, and closes the connection pool safely [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:68-91]().
- **`PostgresSQLConnector`**: Defined in `server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js:3-73`.
  - Uses the `pg` package.
  - `runQuery(queryString, params)`: Executes SQL statements against PostgreSQL instances with explicit schema support.

### Data Flow

1. An agent receives a prompt requiring database interaction (e.g., query customer data).
2. The AIbitat framework identifies the appropriate SQL agent plugin (`sql-query`, `list-table`, `get-table-schema`).
3. The plugin's `handler` retrieves the connection configuration and instantiates the correct connector (e.g., `MSSQLConnector`, `PostgresSQLConnector`).
4. The connector's `runQuery` method executes the generated SQL query and returns the recordset rows.
5. Results are formatted and returned to the agent.

Sources:
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:4-114]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:37-54]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:68-91]()
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js:3-73]()

## Filesystem and File Creation

AnythingLLM agents support secure local filesystem operations and rich document file creation (`create-pdf-file`, `create-docx-file`, `create-xlsx-file`, `create-pptx-file`).

### Implementation Details

- **`FilesystemManager`**: Located in `server/utils/agents/aibitat/plugins/filesystem/lib.js:13-209`.
  - Enforces security constraints ensuring all file operations stay within allowed directories (`#allowedDirectories`, default under `storage/anythingllm-fs`) [server/utils/agents/aibitat/plugins/filesystem/lib.js:46-58]().
  - Validates path traversal attempts using `#normalizeAndValidatePath` and `#isPathWithinAllowedDirectories` [server/utils/agents/aibitat/plugins/filesystem/lib.js:118-153]().
  - Supports atomic writes (`#atomicWrite`), line ending normalization, and chunked reading.
- **`CreatePdfFile` Plugin**: Located in `server/utils/agents/aibitat/plugins/create-pdf-file.js` [server/utils/agents/aibitat/plugins/create-pdf-file.js:8-149]().
  - Converts markdown or plain text into a professional PDF using `@mintplex-labs/mdpdf` and `pdf-lib` [server/utils/agents/aibitat/plugins/create-pdf-file.js:93-96]().
  - Applies branding, embeds images via `embedMarkdownImages`, saves the file, and triggers a `fileDownloadCard` WebSocket event [server/utils/agents/aibitat/plugins/create-pdf-file.js:100-124]().

### Diagram: Filesystem & File Creation Data Flow

```mermaid
graph TD
    AgentCall["Agent Calls create-pdf-file"] --> ToolHandler["CreatePdfFile handler()\nserver/utils/agents/aibitat/plugins/create-pdf-file.js:65"]
    ToolHandler --> ApprovalCheck["Request Tool Approval (Optional)"]
    ApprovalCheck --> MdPdf["Markdown to PDF conversion\n@mintplex-labs/mdpdf"]
    MdPdf --> PdfLib["Apply Branding & Layout\npdf-lib"]
    PdfLib --> SaveFile["saveGeneratedFile()\nserver/utils/agents/aibitat/plugins/create-files/lib.js"]
    SaveFile --> WSSend["Send fileDownloadCard via WebSocket"]
    WSSend --> AgentResponse["Return Success & File Size"]
```
Sources:
- [server/utils/agents/aibitat/plugins/filesystem/lib.js:13-209]()
- [server/utils/agents/aibitat/plugins/filesystem/lib.js:46-58]()
- [server/utils/agents/aibitat/plugins/filesystem/lib.js:118-153]()
- [server/utils/agents/aibitat/plugins/create-pdf-file.js:8-149]()
- [server/utils/agents/aibitat/plugins/create-pdf-file.js:93-96]()
- [server/utils/agents/aibitat/plugins/create-pdf-file.js:100-124]()

## Gmail, Outlook, and Google Calendar

Agents can interact with email and calendar suites through specialized plugins for Gmail, Outlook, and Google Calendar.

### Implementation Details

- **Outlook Plugin (`outlook-read-thread.js`)**: Located in `server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js:1-150`.
  - `fitThreadToContext()`: Manages token budgets for long email threads by summarizing older messages while keeping the latest message verbatim [server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js:111-150]().
  - Uses `summarizeContent()` and `TokenManager` to prevent context overflow [server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js:121-135]().
- **Gmail / Outlook Shared Helpers (`lib.js`)**: Located in `server/utils/agents/aibitat/plugins/gmail/lib.js:1-207` and `server/utils/agents/aibitat/plugins/outlook/lib.js:1-187`.
  - `prepareAttachment()`: Validates absolute paths, file existence, and non-zero size [server/utils/agents/aibitat/plugins/gmail/lib.js:18-42]().
  - `parseAttachment()`: Writes attachments to a temporary directory and utilizes `CollectorApi` for secure text extraction [server/utils/agents/aibitat/plugins/gmail/lib.js:75-103]().

Sources:
- [server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js:1-150]()
- [server/utils/agents/aibitat/plugins/outlook/search/outlook-read-thread.js:111-150]()
- [server/utils/agents/aibitat/plugins/gmail/lib.js:1-207]()
- [server/utils/agents/aibitat/plugins/gmail/lib.js:18-42]()
- [server/utils/agents/aibitat/plugins/gmail/lib.js:75-103]()

## Summarization

Summarization is a core utility used by several agent skills (such as `web-scraping`, `document-summarizer`, and email threads) to handle large amounts of text that exceed the LLM's context window.

### Implementation Details

The `summarizeContent` utility is responsible for condensing text.
- It takes `provider`, `model`, `content`, and the `aibitat` instance as arguments.
- It uses the configured LLM provider to generate a summary of the `content`.
- The `TokenManager` is used to estimate token counts and determine if summarization is necessary.

Sources:
- [server/utils/agents/aibitat/utils/summarize.js]()

## Image Generation

The `generate-image` plugin allows agents to create images based on textual prompts using providers like OpenAI, Gemini, Ollama, and LocalAI.

### Implementation Details

- **`BaseImageGenerator`**: Located in `server/utils/ImageGenerators/base.js:18-173`.
  - `generateImage({ prompt, size, signal })`: Resolves image size (defaulting to `IMAGE_GEN_SIZE_PREF` or `"1024x1024"`) and delegates to `requestImage` [server/utils/ImageGenerators/base.js:45-48]().
  - `editImage({ prompt, images, size, signal })`: Constructs multipart form data for image editing endpoints [server/utils/ImageGenerators/base.js:59-87]().
  - `requestImage()`: Executes the API call and parses `b64_json` or URL results [server/utils/ImageGenerators/base.js:144-168]().

Sources:
- [server/utils/ImageGenerators/base.js:18-173]()
- [server/utils/ImageGenerators/base.js:45-48]()
- [server/utils/ImageGenerators/base.js:59-87]()
- [server/utils/ImageGenerators/base.js:144-168]()

## Chart Generation

The `rechart` plugin enables agents to generate various types of charts from data.

### Implementation Details

- **`rechart` Plugin**: Located in `server/utils/agents/aibitat/plugins/rechart.js:9-11`.
  - **`description`**: "Generate a chart from data. Use this to visualize data in various chart formats like bar, line, pie, etc."
  - **`parameters`**: Expects `chart_type`, `data`, and configuration options.
  - **`handler`**: Processes dataset inputs and renders chart outputs or JSON payload structures for frontend visualization.

Sources:
- [server/utils/agents/aibitat/plugins/rechart.js:9-11]()

---

