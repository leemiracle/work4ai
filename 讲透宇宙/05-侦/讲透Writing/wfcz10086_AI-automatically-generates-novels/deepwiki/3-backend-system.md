<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 3 Backend System · fetched 2026-11-12 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py

</details>



## Purpose and Scope

The Backend System serves as the critical intermediary between the web-based user interface and the DeepSeek AI API in the AI Novel Writing Assistant. This document covers the Flask-based server implementation, its API endpoints, and how it handles streaming responses from the AI service. The backend's primary responsibility is to proxy requests from the frontend to the AI service and stream generated content back to the user interface.

For information about the User Interface that connects to this backend, see [User Interface](#2). For details about the Prompt Management System that formulates requests to this backend, see [Prompt Management System](#4).

## System Architecture

The backend system is implemented as a lightweight Flask application that creates a bridge between the web frontend and the DeepSeek AI API. It receives prompts from the frontend, forwards them to the AI service, and streams the AI-generated content back to the user interface.

```mermaid
flowchart TD
    subgraph "Backend System Architecture"
        Frontend["Web Interface"]
        Backend["Flask Application (app.py)"]
        DeepSeekAPI["DeepSeek AI API"]
        
        Frontend --"1. POST /gen or /gen2\n(prompt)"-->Backend
        Backend --"2. API Request\n(formatted prompt)"-->DeepSeekAPI
        DeepSeekAPI --"3. Stream Response\n(generated content)"-->Backend
        Backend --"4. Stream Response\n(content chunks)"-->Frontend
    end
```

Sources: [app.py:1-138]()

## API Endpoints

The backend exposes three primary endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serves the main application HTML page |
| `/gen` | POST | Primary endpoint for AI text generation |
| `/gen2` | POST | Secondary endpoint for AI text generation (identical implementation) |

### Root Endpoint

The root endpoint (`/`) simply serves the main HTML page of the application.

```mermaid
flowchart LR
    Client["Client Browser"] --"GET /"-->RootEndpoint["/route handler"]
    RootEndpoint --"render_template\n('index.html')"-->Client
```

Sources: [app.py:19-21]()

### Generation Endpoints

Both `/gen` and `/gen2` endpoints accept POST requests containing a prompt and return a streamed response of generated text. These endpoints have identical implementation but might be used for different purposes in the frontend.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant GenEndpoint as "/gen or /gen2 Endpoint"
    participant DeepSeekAPI as "DeepSeek AI API"
    
    Client->>GenEndpoint: POST {prompt: "..."}
    GenEndpoint->>DeepSeekAPI: POST request with formatted prompt
    activate DeepSeekAPI
    DeepSeekAPI-->>GenEndpoint: Stream chunks of generated text
    deactivate DeepSeekAPI
    loop For each chunk
        GenEndpoint-->>Client: Yield text chunk
    end
```

Sources: [app.py:23-135]()

## Request Processing

### Headers and Authentication

The backend uses API key authentication when communicating with the DeepSeek API:

```mermaid
flowchart TD
    CreateHeaders["create_headers() function"]-->Headers["Headers Object"]
    Headers-->|Used in|APIRequest["API Request"]
    
    CreateHeaders-->|Sets|ContentType["Content-Type: application/json"]
    CreateHeaders-->|Sets|Authorization["Authorization: Bearer {API_KEY}"]
```

Sources: [app.py:13-17]()

### Request Payload Structure

When forwarding requests to the DeepSeek API, the backend constructs a payload with the following structure:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"deepseek-chat"` | Specifies the AI model to use |
| `messages` | `[{"role": "user", "content": prompt}]` | The prompt formatted as a chat message |
| `stream` | `true` | Enables streaming response |
| `temperature` | `0.7` | Controls randomness of generation |

Sources: [app.py:31-36](), [app.py:88-93]()

## Response Streaming Implementation

A key feature of the backend is its streaming response mechanism, which allows the frontend to display generated text progressively as it's produced by the AI service.

```mermaid
flowchart TD
    subgraph "generate_stream() Function"
        MakeRequest["Make POST request\nto DeepSeek API"]
        ProcessStream["Process streaming response"]
        ErrorHandling["Handle errors and exceptions"]
        
        MakeRequest-->CheckStatus["Check response status code"]
        CheckStatus-->|"200 OK"|ProcessStream
        CheckStatus-->|"Error"|YieldError1["Yield error message"]
        
        ProcessStream-->ParseLines["Parse response line by line"]
        ParseLines-->ProcessLine["Process each line"]
        ProcessLine-->ExtractContent["Extract content from JSON"]
        ExtractContent-->YieldContent["Yield content chunk"]
        
        ProcessLine-->|"JSON Error"|HandleJSONError["Log error and continue"]
    end
    
    TryCatch["Try/Except block"]-->MakeRequest
    TryCatch-->|"Exception"|YieldError2["Yield error message"]
```

Sources: [app.py:29-77](), [app.py:86-134]()

### Stream Processing Steps

1. The backend makes a streaming request to the DeepSeek API
2. It receives the response as a stream of lines
3. For each line:
   - Decode from UTF-8
   - Remove `data: ` prefix if present
   - Skip `[DONE]` messages
   - Parse JSON data
   - Extract content from the `delta` field in `choices[0]`
   - Yield content to the client

Sources: [app.py:53-72](), [app.py:110-129]()

## Error Handling

The backend implements robust error handling at multiple levels:

1. **API Response Status Checking**: Verifies HTTP status codes from the AI API
2. **JSON Parsing Error Handling**: Catches and logs JSON decode errors
3. **Overall Exception Handling**: Wraps the entire streaming process in a try/except block

All errors are:
- Logged using Flask's logging system
- Returned to the client as part of the response stream

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        Request["API Request"]
        
        Request-->|"Non-200 Response"|StatusError["Log API error\nYield error message"]
        Request-->|"Success"|ProcessResponse["Process Response"]
        
        ProcessResponse-->|"JSON Parse Error"|JSONError["Log JSON error\nContinue processing"]
        ProcessResponse-->|"Success"|YieldContent["Yield content"]
        
        subgraph "Try/Except Wrapper"
            Request
            StatusError
            ProcessResponse
            JSONError
            YieldContent
        end
        
        TryCatch["Exception in any step"]-->GeneralError["Log error\nYield error message"]
    end
```

Sources: [app.py:45-49](), [app.py:69-71](), [app.py:73-76](), [app.py:102-106](), [app.py:126-128](), [app.py:130-133]()

## Server Configuration

The Flask server is configured to run with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `debug` | `True` | Enables debug mode for development |
| `port` | `60001` | The port the server listens on |
| `host` | `"0.0.0.0"` | Accepts connections from any IP address |

Sources: [app.py:137-138]()

## Integration with Frontend

The backend system is designed to be consumed by the frontend through fetch requests to the `/gen` and `/gen2` endpoints. The frontend needs to:

1. Send POST requests with JSON bodies containing the prompt
2. Process the streamed response as it arrives
3. Display content to the user progressively

```mermaid
flowchart LR
    subgraph "Frontend"
        UserInput["User Input"]
        FetchRequest["Fetch Request"]
        StreamReader["Response Stream Reader"]
        UIUpdate["UI Update"]
    end
    
    subgraph "Backend"
        APIEndpoint["/gen or /gen2 Endpoint"]
        DeepSeekProxy["DeepSeek API Proxy"]
    end
    
    UserInput-->FetchRequest
    FetchRequest-->APIEndpoint
    APIEndpoint-->DeepSeekProxy
    DeepSeekProxy-->StreamReader
    StreamReader-->UIUpdate
```

Sources: [app.py:23-78](), [app.py:80-135]()

## Technical Considerations

### Performance

- The streaming approach allows for faster perceived performance as users see content appear progressively
- Processing each line individually minimizes memory usage
- The duplicate endpoints (`/gen` and `/gen2`) could be consolidated to simplify maintenance

### Security

- The API key is stored directly in the source code, which is not a secure practice for production environments
- No input validation is performed on the prompt content before forwarding to the AI API

### Logging

- The application uses Flask's logging system with DEBUG level enabled
- Logs include:
  - Received prompts
  - Successful stream creation
  - Content chunks (in debug mode)
  - Errors with detailed messages

Sources: [app.py:7](), [app.py:27](), [app.py:51](), [app.py:67](), [app.py:84](), [app.py:108](), [app.py:124]()

---

