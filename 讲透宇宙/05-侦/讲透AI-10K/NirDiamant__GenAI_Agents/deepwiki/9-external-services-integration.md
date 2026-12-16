<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 9 External Services Integration · fetched 2026-11-19 -->

# External Services Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/ClauseAI.ipynb](all_agents_tutorials/ClauseAI.ipynb)
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](all_agents_tutorials/car_buyer_agent_langgraph.ipynb)
- [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb](all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb)
- [all_agents_tutorials/mcp-tutorial.ipynb](all_agents_tutorials/mcp-tutorial.ipynb)
- [all_agents_tutorials/scripts/mcp_server.py](all_agents_tutorials/scripts/mcp_server.py)
- [data/ArticleAnalysis.md](data/ArticleAnalysis.md)
- [data/Sample AI Generated Article.pdf](data/Sample AI Generated Article.pdf)
- [images/Claude_Desktop_with_MCP.png](images/Claude_Desktop_with_MCP.png)
- [images/car_buyer_agent_langgraph.png](images/car_buyer_agent_langgraph.png)
- [images/customized_mcp_host.png](images/customized_mcp_host.png)
- [images/journalism_focused_ai_assistant_langgraph.png](images/journalism_focused_ai_assistant_langgraph.png)
- [images/mcp_architecture.png](images/mcp_architecture.png)
- [images/track_bitcoin_price_with_mcp.png](images/track_bitcoin_price_with_mcp.png)
- [images/track_crypto_market_data_with_mcp.png](images/track_crypto_market_data_with_mcp.png)

</details>



## Purpose and Scope

This document describes how agents in the repository integrate with external services including web search engines, vector databases, web automation tools, and third-party APIs. These integrations enable agents to access real-time data, perform web scraping, retrieve contextual information, and interact with external platforms beyond the capabilities of the LLM alone.

For information about agent frameworks that orchestrate these services, see [Agent Frameworks](#2). For memory systems that may use vector stores, see [Learning and Memory Systems](#8).

## Integration Architecture Overview

External services in this repository fall into four primary categories: search providers for information retrieval, vector stores for semantic search, web automation tools for dynamic content extraction, and domain-specific APIs for specialized data access. The integration patterns vary from direct API calls to protocol-based standardization through MCP.

```mermaid
graph TB
    subgraph "Agent Layer"
        CarBuyer["Car Buyer Agent<br/>(car_buyer_agent_langgraph.ipynb)"]
        Journalism["Journalism Assistant<br/>(journalism_focused_ai_assistant_langgraph.ipynb)"]
        ClauseAI["ClauseAI<br/>(ClauseAI.ipynb)"]
        MCPAgent["MCP-Enabled Agent<br/>(mcp-tutorial.ipynb)"]
    end
    
    subgraph "Search Services"
        DuckDuckGo["DuckDuckGo<br/>DDGS API"]
        Tavily["Tavily Search<br/>(mentioned)"]
    end
    
    subgraph "Vector Stores"
        Pinecone["Pinecone<br/>Vector Database"]
    end
    
    subgraph "Web Automation"
        Playwright["Playwright<br/>Browser Automation"]
        BeautifulSoup["BeautifulSoup<br/>HTML Parser"]
        WebLoader["WebBaseLoader<br/>Content Extraction"]
    end
    
    subgraph "Domain APIs"
        NewsAPI["NewsAPI<br/>(mentioned)"]
        CoinGecko["CoinGecko API<br/>Crypto Prices"]
    end
    
    subgraph "Standardization Layer"
        MCP["Model Context Protocol<br/>FastMCP Server"]
    end
    
    CarBuyer --> Playwright
    CarBuyer --> DuckDuckGo
    CarBuyer --> BeautifulSoup
    
    Journalism --> DuckDuckGo
    Journalism --> WebLoader
    Journalism --> BeautifulSoup
    
    ClauseAI --> Pinecone
    
    MCPAgent --> MCP
    MCP --> CoinGecko
    
    style MCP fill:#e1ffe1
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:80-135](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:92-136](), [all_agents_tutorials/ClauseAI.ipynb:73-143](), [all_agents_tutorials/mcp-tutorial.ipynb](), [all_agents_tutorials/scripts/mcp_server.py:1-65]()

## Web Search Integration

### DuckDuckGo Search

DuckDuckGo is the primary search provider used across multiple agents. The integration uses the `duckduckgo-search` package which provides the `DDGS` class for programmatic search access.

#### Implementation Pattern

```mermaid
graph LR
    Agent["Agent Node"] --> SearchFunc["search_ddg()"]
    SearchFunc --> DDGS["DDGS.text()"]
    DDGS --> Results["Search Results<br/>List[Dict]"]
    Results --> Summarize["summarize_article()"]
    Summarize --> Agent
```

**Key Components**:
- **DDGS Client**: Instantiated as `ddgs = DDGS()` at module level
- **Caching**: Uses `@lru_cache` decorator to avoid redundant searches
- **Error Handling**: Implements retry logic with 5-second delays on timeout
- **Result Format**: Returns list of dictionaries with `title`, `href`, `body` fields

#### Code Implementation

The journalism assistant implements a cached search function with error handling:

[all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:536-563]()

```python
@lru_cache
def search_ddg(keywords: str, max_results: int = 1):
    try:
        text_results = ddgs.text(keywords=keywords, max_results=max_results)
    except Exception as e:
        print("Keywords", keywords)
        print("Error: ", str(e))
        time.sleep(5)
        try:
            text_results = ddgs.text(keywords=keywords, max_results=max_results)
        except Exception as e:
            print("Error: ", str(e))
            return [{}]
    return text_results
```

The car buyer agent uses DuckDuckGo search as an optional tool, importing it as:

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:158]()

```python
from langchain.tools import DuckDuckGoSearchResults
```

**Sources**: [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:536-595](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:80-135]()

### Search and Summarization Pipeline

The journalism assistant combines search with content extraction and summarization:

```mermaid
sequenceDiagram
    participant Agent
    participant search_ddg
    participant WebLoader
    participant BeautifulSoup
    participant LLM
    
    Agent->>search_ddg: keywords, max_results
    search_ddg->>search_ddg: Check @lru_cache
    search_ddg-->>Agent: [{href, title, body}]
    
    loop For each result
        Agent->>WebLoader: result['href']
        WebLoader-->>Agent: HTML content
        Agent->>BeautifulSoup: Extract <p> tags
        BeautifulSoup-->>Agent: Clean text
        Agent->>LLM: Summarize text
        LLM-->>Agent: Summary
    end
```

[all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:566-595]()

**Sources**: [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:566-595]()

### Tavily Search

While Tavily is mentioned in the repository diagrams as an alternative search provider, it is not actively implemented in the current codebase. Tavily would follow a similar integration pattern to DuckDuckGo but typically requires an API key.

**Sources**: Repository diagrams (Diagram 2 and 4 from context)

## Vector Store Integration

### Pinecone Vector Database

Pinecone is used in the ClauseAI contract analysis system for semantic clause retrieval. The integration enables similarity-based search over contract clauses indexed by type, jurisdiction, and other metadata.

#### Architecture

```mermaid
graph TB
    subgraph "ClauseAI System"
        ClauseRetriever["ClauseRetriever<br/>Class"]
        Index["Pinecone Index<br/>'contract-clauses'"]
        VectorStore["Pinecone VectorStore<br/>LangChain Wrapper"]
    end
    
    subgraph "Data Flow"
        JSON["clauses.json<br/>Contract Templates"]
        Embed["OpenAIEmbeddings"]
        Query["Query Vector"]
    end
    
    JSON --> ClauseRetriever
    ClauseRetriever --> Embed
    Embed --> Index
    Query --> VectorStore
    VectorStore --> Index
    Index --> Results["Formatted Results<br/>List[Dict]"]
    
    ClauseRetriever -.contains.-> VectorStore
```

**Sources**: [all_agents_tutorials/ClauseAI.ipynb:159-320]()

#### ClauseRetriever Implementation

The `ClauseRetriever` class manages Pinecone initialization and query operations:

**Key Methods**:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(json_file_path)` | Initialize Pinecone client and index clauses | None |
| `_load_clauses(json_file_path)` | Load contract templates from JSON | None |
| `_index_contract_clauses(contract_data)` | Batch upsert clause embeddings | None |
| `get_clauses_by_contract_type(contract_type, jurisdiction, k)` | Retrieve clauses by filters | `List[Dict]` |
| `search_clauses(query, contract_type, jurisdiction, k)` | Semantic similarity search | `List[Dict]` |

**Initialization Pattern**:

[all_agents_tutorials/ClauseAI.ipynb:174-190]()

```python
def __init__(self, json_file_path: Optional[str] = None):
    self.pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    self.index_name = "contract-clauses"
    self.embeddings = OpenAIEmbeddings()
    self.index = self.pc.Index(self.index_name)
    
    self.vectorstore = Pinecone(
        index=self.index,
        embedding=self.embeddings,
        text_key="text"
    )
```

**Indexing Pattern**:

The indexing process creates embeddings for each clause with rich metadata:

[all_agents_tutorials/ClauseAI.ipynb:205-247]()

```python
def _index_contract_clauses(self, contract_data: Dict):
    contract_type = contract_data["contract_type"]
    vectors_to_upsert = []
    
    for clause in contract_data["clauses"]:
        clause_text = f"""
        Contract Type: {contract_type}
        Clause Title: {clause['clause_title']}
        
        {clause['clause_text']}
        """
        
        metadata = {
            "contract_type": contract_type,
            "clause_title": clause["clause_title"],
            "jurisdiction": clause["metadata"]["jurisdiction"],
            "version": clause["metadata"]["version"],
            "last_updated": clause["metadata"]["last_updated"],
            "text": clause_text
        }
        
        vector = self.embeddings.embed_query(clause_text)
        
        vectors_to_upsert.append({
            "id": f"{contract_type}-{clause['clause_title']}".lower().replace(" ", "-"),
            "values": vector,
            "metadata": metadata
        })
        
        if len(vectors_to_upsert) >= 100:
            self.index.upsert(vectors=vectors_to_upsert)
            vectors_to_upsert = []
```

**Query Pattern**:

[all_agents_tutorials/ClauseAI.ipynb:284-318]()

The search methods support filtered semantic search:

```python
def search_clauses(self, query: str, contract_type: Optional[str] = None,
                  jurisdiction: Optional[str] = None, k: int = 5) -> List[Dict]:
    filter_dict = {}
    if contract_type:
        filter_dict["contract_type"] = contract_type
    if jurisdiction:
        filter_dict["jurisdiction"] = jurisdiction
    
    query_vector = self.embeddings.embed_query(query)
    
    results = self.index.query(
        vector=query_vector,
        top_k=k,
        filter=filter_dict if filter_dict else None,
        include_values=True,
        include_metadata=True
    )
    
    formatted_results = []
    for match in results['matches']:
        formatted_results.append({
            "clause_title": match['metadata']["clause_title"],
            "clause_text": match['metadata']["text"],
            "metadata": match['metadata'],
            "relevance_score": match['score']
        })
    
    return formatted_results
```

**Sources**: [all_agents_tutorials/ClauseAI.ipynb:174-320]()

## Web Automation and Scraping

### Playwright Integration

Playwright provides browser automation capabilities for the Car Buyer Agent, enabling dynamic content loading and JavaScript execution. The implementation uses `patchright`, a patched version of Playwright designed to avoid detection by anti-bot systems.

#### Browser Automation Architecture

```mermaid
graph TB
    subgraph "AutotraderInterface"
        Init["__init__()"]
        Crawl["crawl()"]
        CrawlListing["crawl_listing()"]
    end
    
    subgraph "Playwright Operations"
        Launch["playwright.chromium.launch()"]
        Context["browser.new_context()"]
        Page["context.new_page()"]
        Navigate["page.goto()"]
        Scroll["scroll_to_bottom()"]
        Content["page.content()"]
    end
    
    subgraph "Content Processing"
        LXML["lxml.html.fromstring()"]
        XPath["tree.xpath()"]
        Extract["Extract car data"]
    end
    
    Crawl --> Launch
    Launch --> Context
    Context --> Page
    Page --> Navigate
    Navigate --> Scroll
    Scroll --> Content
    Content --> LXML
    LXML --> XPath
    XPath --> Extract
    Extract --> Results["List[Dict[str, str]]"]
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-432]()

#### Browser Configuration

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:286-306]()

The browser is launched with specific anti-detection configurations:

```python
browser = await playwright.chromium.launch(
    headless=True,
    args=[
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-extensions",
        "--disable-gpu"
    ]
)

context = await browser.new_context(
    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36',
    viewport={"width": 1920, "height": 1080},
    locale="en-US",
    timezone_id="America/New_York",
)
```

#### Resource Blocking

To improve performance, unnecessary resources like images are blocked:

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:242-246]()

```python
async def block_unnecessary_resources(route):
    if route.request.resource_type in ["image"]:
        await route.abort()
    else:
        await route.continue_()
```

#### Dynamic Content Loading

The `scroll_to_bottom` function ensures all dynamic content is loaded:

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-240]()

```python
async def scroll_to_bottom(page, scroll_delay=0.1):
    print("Scrolling through the page...")
    scroll_size = 2160
    next_scroll = scroll_size
    
    for i in range(3):
        await page.evaluate(f"window.scrollTo(0, {next_scroll})")
        next_scroll += scroll_size
        await asyncio.sleep(scroll_delay)
    
    print("Finished scrolling through the page.")
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-432]()

### HTML Parsing with BeautifulSoup

Both the Car Buyer Agent and Journalism Assistant use BeautifulSoup and lxml for HTML parsing and content extraction.

#### Journalism Assistant Pattern

[all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:574-584]()

```python
loader = WebBaseLoader([str(result['href'])])
html_content = str(loader.scrape())
bs_transformer = BeautifulSoupTransformer()

html_transform = bs_transformer.remove_unwanted_tags(
    html_content, ["script", "style", "noscript"]
)
html_transform = bs_transformer.extract_tags(
    html_transform, ["p"], remove_comments=True
)
html_transform = bs_transformer.remove_unnecessary_lines(html_transform)
```

#### Car Buyer Agent XPath Pattern

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:326-356]()

The Car Buyer Agent uses lxml's XPath for structured data extraction:

```python
tree = html.fromstring(page_content)
listings_elements = tree.xpath('//div[@data-cmp="inventoryListing"]')

for listing in listings_elements:
    car_data = {}
    car_data['title'] = listing.xpath('.//h2[@data-cmp="subheading"]/text()')
    car_data['mileage'] = listing.xpath('.//div[@data-cmp="mileageSpecification"]/text()')
    car_data['price'] = listing.xpath('.//div[@data-cmp="firstPrice"]/text()')
    car_data['dealer'] = listing.xpath('.//div[@class="text-subdued"]/text()')
    car_data['phone'] = listing.xpath('.//span[@data-cmp="phoneNumber"]/text()')
    car_data['url'] = listing.xpath('.//a[@data-cmp="link"]/@href')
    car_data['image'] = listing.xpath('.//img[@data-cmp="inventoryImage"]/@src')
    
    # Clean up extracted data
    car_data = {key: (val[0].strip() if val else None) for key, val in car_data.items()}
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:326-368](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:574-584]()

## Domain-Specific API Integration

### CoinGecko API (via MCP)

The MCP tutorial demonstrates integration with the CoinGecko cryptocurrency API as an example of domain-specific API integration through the Model Context Protocol.

#### MCP Server Implementation

```mermaid
graph LR
    subgraph "MCP Server (mcp_server.py)"
        FastMCP["FastMCP<br/>'crypto_price_tracker'"]
        Tool["@mcp.tool()<br/>get_crypto_price()"]
        HTTPClient["httpx.AsyncClient"]
    end
    
    subgraph "External Service"
        CoinGecko["CoinGecko API<br/>api.coingecko.com/api/v3"]
    end
    
    subgraph "Client"
        ClaudeDesktop["Claude Desktop"]
        CustomAgent["Custom MCP Host"]
    end
    
    ClaudeDesktop --> FastMCP
    CustomAgent --> FastMCP
    FastMCP --> Tool
    Tool --> HTTPClient
    HTTPClient --> CoinGecko
    CoinGecko --> HTTPClient
    HTTPClient --> Tool
    Tool --> FastMCP
```

**Sources**: [all_agents_tutorials/scripts/mcp_server.py:1-65]()

#### Tool Registration Pattern

[all_agents_tutorials/scripts/mcp_server.py:18-59]()

The MCP server registers tools using decorators:

```python
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
mcp = FastMCP("crypto_price_tracker")

@mcp.tool()
async def get_crypto_price(crypto_id: str, currency: str = "usd") -> str:
    """
    Get the current price of a cryptocurrency in a specified currency.
    
    Parameters:
    - crypto_id: The ID of the cryptocurrency (e.g., 'bitcoin', 'ethereum')
    - currency: The currency to display the price in (default: 'usd')
    
    Returns:
    - Current price information as a formatted string
    """
    url = f"{COINGECKO_BASE_URL}/simple/price"
    params = {
        "ids": crypto_id,
        "vs_currencies": currency
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if crypto_id not in data:
                return f"Cryptocurrency '{crypto_id}' not found."
            
            price = data[crypto_id][currency]
            return f"The current price of {crypto_id} is {price} {currency.upper()}"
            
    except httpx.HTTPStatusError as e:
        return f"API Error: {e.response.status_code} - {e.response.text}"
    except Exception as e:
        return f"Error fetching price data: {str(e)}"
```

**Sources**: [all_agents_tutorials/scripts/mcp_server.py:1-65]()

### NewsAPI

While NewsAPI is mentioned in the repository diagrams as a service for article retrieval, it is not actively implemented in the current codebase. Integration would follow a similar pattern to the CoinGecko API with API key authentication and request/response handling.

**Sources**: Repository diagrams (Diagram 2 from context)

## Model Context Protocol (MCP)

MCP provides a standardized protocol for connecting AI applications with external services. It eliminates the need for custom integrations by defining a common interface for tool registration, discovery, and execution.

### MCP Architecture Components

```mermaid
graph TB
    subgraph "MCP Client Side"
        ClaudeApp["Claude Desktop<br/>config: claude_desktop_config.json"]
        CustomHost["Custom MCP Host<br/>(mcp-tutorial.ipynb)"]
        MCPClient["MCP Client<br/>ClientSession"]
    end
    
    subgraph "Transport Layer"
        StdIO["stdio Transport"]
    end
    
    subgraph "MCP Server Side"
        FastMCPServer["FastMCP Server<br/>(mcp_server.py)"]
        ToolRegistry["Tool Registry<br/>@mcp.tool()"]
        ToolImpl["Tool Implementation<br/>get_crypto_price()"]
    end
    
    subgraph "External Services"
        API["External APIs<br/>CoinGecko, etc."]
    end
    
    ClaudeApp --> StdIO
    CustomHost --> MCPClient
    MCPClient --> StdIO
    StdIO --> FastMCPServer
    FastMCPServer --> ToolRegistry
    ToolRegistry --> ToolImpl
    ToolImpl --> API
```

**Sources**: [all_agents_tutorials/mcp-tutorial.ipynb](), [all_agents_tutorials/scripts/mcp_server.py:1-65]()

### FastMCP Server Configuration

The FastMCP framework simplifies MCP server creation:

[all_agents_tutorials/scripts/mcp_server.py:1-16]()

```python
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"

# Create MCP server with descriptive name
mcp = FastMCP("crypto_price_tracker")

# Tools are registered using @mcp.tool() decorator
# Server runs with: mcp.run()
```

### Claude Desktop Integration

To use an MCP server with Claude Desktop, configuration is added to `claude_desktop_config.json`:

| Field | Purpose | Example |
|-------|---------|---------|
| `mcpServers` | Object containing server definitions | `{}` |
| Server name key | Identifies the MCP server | `"crypto-tracker"` |
| `command` | Executable to run server | `"python"` |
| `args` | Arguments to pass | `["path/to/mcp_server.py"]` |
| `env` | Environment variables | `{"API_KEY": "..."}` |

**Configuration Example**:

```json
{
  "mcpServers": {
    "crypto-tracker": {
      "command": "python",
      "args": ["/path/to/scripts/mcp_server.py"]
    }
  }
}
```

**Sources**: [all_agents_tutorials/mcp-tutorial.ipynb]()

### Custom MCP Client Implementation

The MCP tutorial demonstrates building a custom client that can interact with MCP servers:

```mermaid
sequenceDiagram
    participant Agent
    participant ClientSession
    participant StdIO
    participant MCPServer
    participant API
    
    Agent->>ClientSession: initialize()
    ClientSession->>StdIO: stdio_client()
    StdIO->>MCPServer: Connect
    Agent->>ClientSession: list_tools()
    MCPServer-->>ClientSession: Available tools
    Agent->>ClientSession: call_tool(name, arguments)
    ClientSession->>StdIO: Tool request
    StdIO->>MCPServer: Execute tool
    MCPServer->>API: HTTP request
    API-->>MCPServer: API response
    MCPServer-->>StdIO: Tool result
    StdIO-->>ClientSession: Result
    ClientSession-->>Agent: Formatted response
```

**Sources**: [all_agents_tutorials/mcp-tutorial.ipynb]()

## Integration Patterns Summary

| Service Type | Examples | Connection Method | Primary Use Cases |
|--------------|----------|-------------------|-------------------|
| Web Search | DuckDuckGo, Tavily | Direct API via Python package | Information retrieval, fact-checking |
| Vector Store | Pinecone | API with LangChain wrapper | Semantic search, clause retrieval |
| Web Automation | Playwright, Patchright | Browser automation library | Dynamic content scraping |
| HTML Parsing | BeautifulSoup, lxml | Python parsing libraries | Content extraction, data cleaning |
| Domain APIs | CoinGecko, NewsAPI | HTTP requests via httpx/requests | Specialized data access |
| Protocol Layer | MCP (FastMCP) | Standardized tool protocol | Unified external service access |

### Common Integration Elements

All external service integrations in the repository share these characteristics:

1. **Environment Configuration**: API keys and credentials loaded via `python-dotenv`
2. **Error Handling**: Try-except blocks with retry logic for transient failures
3. **Async Support**: Many integrations use `async/await` for non-blocking I/O
4. **Result Formatting**: Services return structured data (typically `List[Dict]`) for LLM consumption
5. **Caching**: Strategic use of `@lru_cache` to reduce redundant API calls

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:550-576](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:106-136](), [all_agents_tutorials/ClauseAI.ipynb:122-143](), [all_agents_tutorials/scripts/mcp_server.py:1-65]()

---

