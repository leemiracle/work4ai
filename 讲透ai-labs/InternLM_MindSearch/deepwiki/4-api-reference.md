<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 4 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/app.py](mindsearch/app.py)
- [mindsearch/terminal.py](mindsearch/terminal.py)

</details>



This document provides a comprehensive reference for the MindSearch API, detailing its endpoints, request/response formats, and operational modes. The API allows programmatic interaction with the MindSearch agent through a RESTful interface.

For information about frontend interfaces that use this API, see [Frontend Interfaces](#5).

## API Architecture Overview

The MindSearch API is built with FastAPI and uses Server-Sent Events (SSE) to stream responses back to clients. It serves as the bridge between frontend applications and the MindSearch agent core.

```mermaid
graph TD
    Client["Client Application"] -->|"POST /solve"| FastAPIApp["FastAPI App (app.py)"]
    FastAPIApp -->|"init_agent()"| MindSearchAgent["MindSearchAgent"]
    MindSearchAgent -->|"Process Query"| LLM["Language Model"]
    MindSearchAgent -->|"Search Web"| SearchEngine["Search Engine"]
    MindSearchAgent -->|"yield message"| FastAPIApp
    FastAPIApp -->|"EventSourceResponse"| Client
```

Sources: [mindsearch/app.py:1-176]()

## FastAPI Backend

The FastAPI backend provides the REST API interface for client applications to interact with the MindSearch agent.

### Server Configuration

The API server accepts the following configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--host` | 0.0.0.0 | Service host address |
| `--port` | 8002 | Service port number |
| `--lang` | cn | Language for the agent (cn/en) |
| `--model_format` | internlm_server | Model format to use |
| `--search_engine` | BingSearch | Search engine to use |
| `--asy` | False | Whether to run in asynchronous mode |

These parameters are parsed in the `parse_arguments` function:

Sources: [mindsearch/app.py:17-27]()

### CORS Configuration

The API enables Cross-Origin Resource Sharing (CORS) to allow requests from any origin:

Sources: [mindsearch/app.py:32-38]()

### Request Model

Requests to the MindSearch API are defined using the `GenerationParams` Pydantic model:

```mermaid
classDiagram
    class GenerationParams {
        +Union[str, List[Dict]] inputs
        +int session_id
        +Dict agent_cfg
    }
```

Sources: [mindsearch/app.py:41-44]()

The model includes:
- `inputs`: The query string or a list of dictionaries for complex queries
- `session_id`: A unique session identifier (randomly generated if not provided)
- `agent_cfg`: Optional configuration parameters for the agent

### Endpoints

#### `/solve` (POST)

The main endpoint for submitting queries to the MindSearch agent. This endpoint accepts POST requests with a JSON body conforming to the `GenerationParams` model and returns a streaming response using Server-Sent Events.

Example request body:
```json
{
  "inputs": "What is the capital of France?",
  "session_id": 123456,
  "agent_cfg": {}
}
```

The endpoint routing is defined at:

Sources: [mindsearch/app.py:171]()

### Response Processing

Responses from the agent are processed by the `_postprocess_agent_message` function, which formats the agent's output for client consumption:

Sources: [mindsearch/app.py:47-78]()

## Synchronous vs Asynchronous Mode

The MindSearch API supports two operational modes: synchronous and asynchronous. The mode is determined by the `--asy` flag when starting the server.

```mermaid
graph TD
    subgraph "Synchronous Mode (Default)"
        SR["Client Request"] -->|"POST /solve"| RunHandler["run() function"]
        RunHandler -->|"Create Queue"| JanusQueue["janus.Queue"]
        RunHandler -->|"Background Processing"| SyncAgent["Synchronous Agent"]
        SyncAgent -->|"queue.sync_q.put()"| JanusQueue
        JanusQueue -->|"await queue.async_q.get()"| SSEStream["SSE Stream"]
        SSEStream -->|"EventSourceResponse"| Client1["Client"]
    end
    
    subgraph "Asynchronous Mode (--asy flag)"
        AR["Client Request"] -->|"POST /solve"| RunAsyncHandler["run_async() function"]
        RunAsyncHandler -->|"async for message"| AsyncAgent["Asynchronous Agent"]
        AsyncAgent -->|"Direct Streaming"| SSEStreamAsync["SSE Stream"]
        SSEStreamAsync -->|"EventSourceResponse"| Client2["Client"]
    end
```

Sources: [mindsearch/app.py:81-168]()

### Synchronous Mode

In synchronous mode (default), the API uses a `janus.Queue` to bridge between the synchronous agent processing and the asynchronous response streaming:

1. Creates a Janus queue to bridge synchronous and asynchronous operations
2. Runs the agent in a background thread using `run_in_executor`
3. Collects results from the queue and streams them to the client

The implementation details can be found in the `run` function:

Sources: [mindsearch/app.py:81-136]()

### Asynchronous Mode

In asynchronous mode (enabled with `--asy` flag), both the agent processing and the response streaming are fully asynchronous:

1. Uses an asynchronous agent that yields results directly
2. Streams the results to the client without needing a queue
3. Is more efficient for complex queries that require extensive processing

The implementation details can be found in the `run_async` function:

Sources: [mindsearch/app.py:139-168]()

## Response Format

Responses from the MindSearch API are streamed as Server-Sent Events (SSE) in JSON format. Each event contains a data field with a JSON object that includes:

```json
{
  "current_node": "node_id",
  "response": {
    "sender": "agent",
    "content": null,
    "formatted": {
      "thought": "Agent's reasoning process",
      "action": "Action taken by the agent",
      "node": {
        "node_id": {
          // Node details
        }
      }
    }
  }
}
```

The `current_node` field indicates which node in the search graph is currently being processed, and the `response` field contains the formatted output from the agent.

## Error Handling

When an error occurs during processing, the API returns an error message in the following format:

```json
{
  "error": {
    "msg": "An error occurred while generating the response.",
    "details": "Detailed error message"
  }
}
```

Error handling is implemented in both the `run` and `run_async` functions:

Sources: [mindsearch/app.py:116-122](), [mindsearch/app.py:151-156]()

## Session Management

The MindSearch API uses session IDs to maintain stateful conversations with the agent. When a session is complete, the API cleans up the session resources:

```mermaid
graph TD
    Request["Client Request"] -->|"session_id"| APIHandler["API Handler"]
    APIHandler -->|"Process Query"| Agent["MindSearchAgent"]
    Agent -->|"Store in memory_map"| MemoryMap["memory_map[session_id]"]
    APIHandler -->|"When Done"| Cleanup["memory_map.pop(session_id)"]
```

Sources: [mindsearch/app.py:127](), [mindsearch/app.py:158]()

## Client Implementation

To interact with the MindSearch API, clients need to handle Server-Sent Events. Here's an example JavaScript implementation:

```javascript
async function queryMindSearch(query) {
  const response = await fetch('/solve', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'text/event-stream'
    },
    body: JSON.stringify({
      inputs: query,
      session_id: Math.floor(Math.random() * 1000000)
    })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value);
    const lines = chunk.split('\n');
    
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const jsonData = JSON.parse(line.slice(6));
        // Process the streaming response
        console.log(jsonData);
      }
    }
  }
}
```

## Starting the API Server

To start the MindSearch API server, use the following command:

```bash
python -m mindsearch.app --host 0.0.0.0 --port 8002 --lang en --model_format internlm_server --search_engine BingSearch
```

For asynchronous mode:

```bash
python -m mindsearch.app --host 0.0.0.0 --port 8002 --lang en --model_format internlm_server --search_engine BingSearch --asy
```

Sources: [mindsearch/app.py:173-176]()

---

