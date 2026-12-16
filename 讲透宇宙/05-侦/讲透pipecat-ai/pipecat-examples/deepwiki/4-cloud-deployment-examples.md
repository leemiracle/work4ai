<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-examples · page 4 Cloud Deployment Examples · fetched 2026-11-25 -->

# Cloud Deployment Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aws-agentcore/.gitignore](aws-agentcore/.gitignore)
- [aws-agentcore/README.md](aws-agentcore/README.md)
- [aws-agentcore/agents/.dockerignore](aws-agentcore/agents/.dockerignore)
- [aws-agentcore/agents/code_agent.py](aws-agentcore/agents/code_agent.py)
- [aws-agentcore/agents/dummy_agent.py](aws-agentcore/agents/dummy_agent.py)
- [aws-agentcore/agents/requirements.txt](aws-agentcore/agents/requirements.txt)
- [aws-agentcore/bot.py](aws-agentcore/bot.py)
- [aws-agentcore/env.example](aws-agentcore/env.example)
- [aws-agentcore/pyproject.toml](aws-agentcore/pyproject.toml)
- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)

</details>



This section documents production deployment patterns for Pipecat voice AI applications. It covers two primary deployment approaches: **AWS Bedrock AgentCore** for hosting agents with WebSocket connectivity, and **Pipecat Cloud** for managed P2P WebRTC deployments. For telephony-specific cloud deployment patterns, see [Telephony Examples](#3).

The examples demonstrate complete end-to-end deployments including bot packaging, credential management, client connectivity, and runtime configuration. Each approach offers different trade-offs in terms of infrastructure management, scalability, and integration complexity.

Sources: [deployment/aws-agentcore-websocket/README.md:1-173](), [p2p-webrtc/pipecat-cloud/bot.py:1-150](), [aws-agentcore/README.md:1-133]()

## Deployment Architecture Comparison

```mermaid
graph TB
    subgraph AWS_AgentCore["AWS AgentCore Deployment"]
        AC_Client["Web/Mobile Client<br/>(JavaScript/Swift/Kotlin)"]
        AC_Server["FastAPI Server<br/>(server.py)"]
        AC_Runtime["Bedrock AgentCore Runtime"]
        AC_Agent["BedrockAgentCoreApp<br/>(agent.py)"]
        
        AC_Client -->|"POST /start"| AC_Server
        AC_Server -->|"Returns signed WS URL"| AC_Client
        AC_Client -->|"WebSocket<br/>(ProtobufFrameSerializer)"| AC_Runtime
        AC_Runtime -->|"Invokes"| AC_Agent
    end
    
    subgraph Pipecat_Cloud["Pipecat Cloud Deployment"]
        PC_Client["Web Client<br/>(SmallWebRTCTransport)"]
        PC_API["Pipecat Cloud API<br/>(api.pipecat.daily.co)"]
        PC_Infra["Pipecat Cloud Infrastructure"]
        PC_Bot["Dockerized Bot<br/>(bot.py with runner)"]
        
        PC_Client -->|"POST /start<br/>(with API key)"| PC_API
        PC_API -->|"Provisions instance"| PC_Infra
        PC_Infra -->|"Executes"| PC_Bot
        PC_Client <-->|"P2P WebRTC<br/>(SmallWebRTCConnection)"| PC_Bot
    end
    
    subgraph Shared_Services["AI Services"]
        STT["DeepgramSTTService"]
        LLM["OpenAI / AWS Bedrock"]
        TTS["CartesiaTTSService"]
    end
    
    AC_Agent --> STT
    AC_Agent --> LLM
    AC_Agent --> TTS
    
    PC_Bot --> STT
    PC_Bot --> LLM
    PC_Bot --> TTS
```

**Deployment Architecture Comparison**

The repository demonstrates two distinct cloud deployment architectures. AWS AgentCore follows a three-tier pattern where a FastAPI server generates signed WebSocket URLs, clients connect directly to AWS infrastructure, and agents run as `BedrockAgentCoreApp` instances. Pipecat Cloud uses a managed infrastructure approach where clients authenticate via API keys, the platform provisions containerized bot instances, and clients establish P2P WebRTC connections. Both architectures integrate with the same AI service providers for STT/LLM/TTS functionality.

Sources: [deployment/aws-agentcore-websocket/README.md:1-25](), [p2p-webrtc/pipecat-cloud/bot.py:113-144](), [deployment/aws-agentcore-websocket/server/server.py:42-87]()

## AWS AgentCore Deployment Pattern

### Component Architecture

```mermaid
graph TB
    subgraph Agent_Component["Agent Component (agent/)"]
        AgentPy["agent.py<br/>@app.websocket decorator"]
        BedrockApp["BedrockAgentCoreApp"]
        Transport["FastAPIWebsocketTransport"]
        Pipeline["Pipeline with<br/>STT → LLM → TTS"]
        
        AgentPy -->|"Instantiates"| BedrockApp
        AgentPy -->|"async def agentcore_bot"| Transport
        AgentPy -->|"await run_bot"| Pipeline
    end
    
    subgraph Server_Component["Server Component (server/)"]
        ServerPy["server.py<br/>@app.post('/start')"]
        SigV4["SigV4QueryAuth"]
        AWSRequest["AWSRequest"]
        
        ServerPy -->|"Creates signed URL"| SigV4
        SigV4 -->|"Signs"| AWSRequest
    end
    
    subgraph CLI_Tools["CLI Deployment Tools"]
        AgentCore["agentcore CLI"]
        LaunchScript["scripts/launch.sh"]
        
        LaunchScript -->|"uv run agentcore launch"| AgentCore
        LaunchScript -->|"Reads agent/.env"| AgentPy
        LaunchScript -->|"Updates AGENT_RUNTIME_ARN"| ServerPy
    end
    
    subgraph AWS_Infrastructure["AWS Infrastructure"]
        Runtime["Bedrock AgentCore Runtime"]
        Logs["CloudWatch Logs"]
        IAM["IAM Policies<br/>(BedrockAgentCoreFullAccess)"]
        
        AgentCore -->|"Deploys to"| Runtime
        Runtime -->|"Writes to"| Logs
        IAM -->|"Controls access"| Runtime
    end
    
    AgentPy -->|"Deployed as"| Runtime
    ServerPy -.->|"Generates URL for"| Runtime
```

**AWS AgentCore Component Architecture**

The AWS AgentCore deployment consists of three primary components. The agent component (`agent.py`) defines a `@app.websocket` decorated function `agentcore_bot` that instantiates `BedrockAgentCoreApp` and runs a Pipecat pipeline with `FastAPIWebsocketTransport`. The server component (`server.py`) provides a `/start` endpoint that uses `SigV4QueryAuth` to generate signed WebSocket URLs pointing to the AgentCore runtime. Deployment is managed via the `agentcore` CLI tool, invoked by `scripts/launch.sh`, which reads environment variables from `agent/.env` and updates the `AGENT_RUNTIME_ARN` in `server/.env`.

Sources: [deployment/aws-agentcore-websocket/agent/agent.py:157-179](), [deployment/aws-agentcore-websocket/server/server.py:42-87](), [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95]()

### Agent Implementation Details

| Component | Implementation | Purpose |
|-----------|---------------|----------|
| Application Framework | `BedrockAgentCoreApp()` | Wraps agent as AgentCore-compatible service |
| Entry Point | `@app.websocket async def agentcore_bot(websocket, context)` | Accepts WebSocket connections from AgentCore runtime |
| Transport | `FastAPIWebsocketTransport(websocket, params=FastAPIWebsocketParams(...))` | Handles bidirectional audio/data streaming |
| Serialization | `ProtobufFrameSerializer()` | Encodes/decodes frames for WebSocket transmission |
| VAD | `SileroVADAnalyzer(params=VADParams(stop_secs=0.2))` | Detects speech boundaries |
| Turn Detection | `LocalSmartTurnAnalyzerV3()` | Determines conversation turn completion |
| Pipeline | `Pipeline([transport.input(), rtvi, stt, context_aggregator.user(), llm, tts, transport.output(), context_aggregator.assistant()])` | Standard Pipecat processing chain |

Sources: [deployment/aws-agentcore-websocket/agent/agent.py:33-179]()

### Deployment Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "launch.sh"
    participant CLI as "agentcore CLI"
    participant AWS as "AWS AgentCore Runtime"
    participant Server as "server.py"
    
    Dev->>Script: ./scripts/launch.sh
    Script->>Script: Read agent/.env
    Script->>CLI: uv run agentcore launch<br/>--env KEY=VALUE
    CLI->>AWS: Deploy agent.py
    AWS-->>CLI: Return AGENT_RUNTIME_ARN
    CLI-->>Script: Print ARN
    Script->>CLI: uv run agentcore status
    CLI-->>Script: Extract Agent ARN
    Script->>Server: Update server/.env<br/>AGENT_RUNTIME_ARN=...
    Script-->>Dev: Deployment complete
    
    Note over Dev,Server: Server can now generate<br/>signed URLs
```

**AWS AgentCore Deployment Workflow**

The deployment process is automated through `scripts/launch.sh`. The script reads environment variables from `agent/.env`, constructs an `agentcore launch` command with `--env` flags for each variable, and deploys the agent to AWS. After deployment, it extracts the `AGENT_RUNTIME_ARN` from `agentcore status` output and updates `server/.env`, enabling the server to generate signed WebSocket URLs for client connections.

Sources: [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95](), [deployment/aws-agentcore-websocket/README.md:102-113]()

### Server Implementation

The server component generates signed WebSocket URLs for client authentication:

**Key Functions:**
- `@app.post("/start")` → Entry point returning `{"ws_url": "wss://..."}`
- `Credentials(access_key_id, secret_access_key)` → AWS credential object
- `AWSRequest(method="GET", url=ws_url)` → Request object for signing
- `SigV4QueryAuth(credentials, "bedrock-agentcore", region).add_auth(aws_request)` → Adds SigV4 signature to query string
- `LOCAL_AGENT=1` environment variable → Bypass AWS and return `ws://localhost:8080/ws` for local testing

Sources: [deployment/aws-agentcore-websocket/server/server.py:42-87](), [deployment/aws-agentcore-websocket/server/README.md:38-45]()

## AWS AgentCore Pipeline Integration

The `aws-agentcore/` example demonstrates integrating AgentCore-hosted agents directly into Pipecat pipelines using `AWSAgentCoreProcessor`.

### Agent Types

| Agent File | Framework | Capabilities | Model |
|------------|-----------|--------------|-------|
| `dummy_agent.py` | `BedrockAgentCoreApp` | Simulates long-running tasks with progress reporting | N/A |
| `code_agent.py` | Strands Agent | Writes and executes Python code via `AgentCoreCodeInterpreter` | `us.anthropic.claude-3-7-sonnet-20250219-v1:0` |

Sources: [aws-agentcore/agents/dummy_agent.py:1-30](), [aws-agentcore/agents/code_agent.py:1-57]()

### Pipeline Integration Pattern

```mermaid
graph LR
    Input["transport.input()"]
    STT["DeepgramSTTService"]
    Transcript["TranscriptProcessor.user()"]
    ContextUser["context_aggregator.user()"]
    Agent["AWSAgentCoreProcessor<br/>(agentArn=AWS_AGENT_ARN)"]
    TTS["CartesiaTTSService"]
    Output["transport.output()"]
    TranscriptAsst["TranscriptProcessor.assistant()"]
    ContextAsst["context_aggregator.assistant()"]
    
    Input --> STT
    STT --> Transcript
    Transcript --> ContextUser
    ContextUser --> Agent
    Agent --> TTS
    TTS --> Output
    Output --> TranscriptAsst
    TranscriptAsst --> ContextAsst
```

**AgentCore Pipeline Integration**

The `bot.py` implementation uses `AWSAgentCoreProcessor(agentArn=os.getenv("AWS_AGENT_ARN"))` as a drop-in replacement for traditional LLM services. User transcripts flow through `DeepgramSTTService` → `TranscriptProcessor.user()` → `context_aggregator.user()` → `AWSAgentCoreProcessor` → `CartesiaTTSService`. The agent receives only the last user message by default and manages its own memory internally via AgentCore capabilities.

Sources: [aws-agentcore/bot.py:59-126](), [aws-agentcore/README.md:1-11]()

### Code Agent Implementation

The code agent uses the Strands framework with the AgentCore Code Interpreter tool:

**Key Components:**
- `AgentCoreCodeInterpreter(region=REGION, auto_create=True)` → Tool for executing Python code
- `Agent(model=MODEL_ID, system_prompt=..., tools=[code_interpreter.code_interpreter])` → Strands agent configuration
- `async for event in agent.stream_async(payload.get("prompt", ""))` → Streams responses as they arrive
- `yield {"response": chunk}` → Returns text chunks for real-time TTS
- `yield {"done": True}` → Signals completion

The system prompt instructs the agent to use plain language suitable for TTS output, avoiding special formatting like bullet points or numbered lists.

Sources: [aws-agentcore/agents/code_agent.py:1-57](), [aws-agentcore/README.md:54-61]()

## Pipecat Cloud P2P WebRTC Deployment

### Deployment Architecture

```mermaid
graph TB
    subgraph Bot_Package["Bot Package"]
        BotPy["bot.py<br/>async def bot(runner_args)"]
        RunnerArgs["RunnerArguments<br/>(webrtc_connection, body)"]
        SmallWebRTCTransport["SmallWebRTCTransport<br/>(webrtc_connection=...)"]
        Pipeline["Pipeline<br/>(STT → LLM → TTS)"]
        
        BotPy -->|"Receives"| RunnerArgs
        RunnerArgs -->|"Contains"| SmallWebRTCTransport
        BotPy -->|"Creates"| Pipeline
    end
    
    subgraph Config["Deployment Configuration"]
        PyProject["pyproject.toml<br/>dependencies"]
        EnvFile[".env<br/>API keys"]
        PCCDeploy["pcc-deploy.toml<br/>(not in repo)"]
        
        PyProject -.->|"Specifies"| BotPy
        EnvFile -.->|"Loaded by"| BotPy
    end
    
    subgraph Client_App["Client Application"]
        AppTS["app.ts<br/>PipecatClient"]
        SmallWebRTCClientTransport["SmallWebRTCTransport<br/>(client-side)"]
        StartURL["POST baseUrl/start<br/>(Authorization: Bearer)"]
        
        AppTS -->|"Instantiates"| SmallWebRTCClientTransport
        AppTS -->|"startBotAndConnect"| StartURL
    end
    
    subgraph Pipecat_Cloud["Pipecat Cloud"]
        API["api.pipecat.daily.co"]
        Infrastructure["Cloud Infrastructure"]
        Container["Docker Container<br/>(pipecat-base image)"]
        
        StartURL -->|"Authenticates"| API
        API -->|"Provisions"| Infrastructure
        Infrastructure -->|"Spawns"| Container
        Container -->|"Executes"| BotPy
    end
    
    SmallWebRTCClientTransport <-->|"P2P WebRTC"| SmallWebRTCTransport
```

**Pipecat Cloud P2P WebRTC Architecture**

Pipecat Cloud deployment uses a runner-compatible bot entry point (`async def bot(runner_args)`) that receives a `RunnerArguments` object containing a `webrtc_connection`. The bot creates a `SmallWebRTCTransport` from this connection and runs the pipeline. Clients use the `@pipecat-ai/client-js` SDK with `SmallWebRTCTransport` to call `startBotAndConnect`, which posts to the Pipecat Cloud API with an API key. The platform provisions a Docker container running the bot, establishing a P2P WebRTC connection between client and bot.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:113-144](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:158-179]()

### Bot Implementation

The bot entry point follows the Pipecat runner pattern:

**Entry Point Signature:**
```python
async def bot(runner_args: RunnerArguments):
    webrtc_connection: SmallWebRTCConnection = runner_args.webrtc_connection
```

**Transport Creation:**
```python
transport = SmallWebRTCTransport(
    webrtc_connection=webrtc_connection,
    params=TransportParams(
        audio_in_enabled=True,
        audio_in_filter=krisp_filter,  # Optional noise cancellation
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(),
    ),
)
```

**Runner Compatibility:**
The bot is compatible with the Pipecat runner via:
```python
if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
```

This allows both local execution (`uv run python bot.py`) and cloud deployment.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:113-150]()

### Client Implementation

The web client uses the Pipecat JavaScript SDK:

**Client Initialization:**
```typescript
const opts: PipecatClientOptions = {
  transport: new SmallWebRTCTransport(),
  enableMic: true,
  enableCam: true,
  callbacks: {
    onConnected: () => { ... },
    onBotReady: () => { ... },
    onUserTranscript: (transcript: TranscriptData) => { ... },
    onBotTranscript: (data: BotLLMTextData) => { ... },
    onTrackStarted: (track: MediaStreamTrack, participant?: Participant) => { ... }
  }
};
this.pcClient = new PipecatClient(opts);
```

**Connection Flow:**
```typescript
await this.pcClient.startBotAndConnect({
  endpoint: this.startUrl,  // e.g., "https://api.pipecat.daily.co/v1/public/${AGENT_NAME}/start"
  headers: headers,  // Authorization: Bearer ${apiKey}
  requestData: {
    createDailyRoom: false,
    enableDefaultIceServers: true,
    transport: "webrtc"
  }
});
```

Sources: [p2p-webrtc/pipecat-cloud/client/src/app.ts:40-179]()

### Configuration and Dependencies

**Python Dependencies (`pyproject.toml`):**
```toml
dependencies = [
    "pipecat-ai[cartesia,daily,deepgram,openai,runner,silero,webrtc]>=0.0.91",
    "pipecatcloud>=0.2.10",
]
```

**JavaScript Dependencies (`package.json`):**
```json
"dependencies": {
  "@pipecat-ai/client-js": "^1.4.1",
  "@pipecat-ai/small-webrtc-transport": "^1.7.1"
}
```

**Environment Variables:**
- Bot: `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY` (loaded via `python-dotenv`)
- Client: `VITE_PIPECAT_BASE_URL`, `VITE_PIPECAT_PUBLIC_API` (Vite environment variables)

Sources: [p2p-webrtc/pipecat-cloud/pyproject.toml:1-19](), [p2p-webrtc/pipecat-cloud/client/package.json:1-24](), [p2p-webrtc/pipecat-cloud/client/env.example:1-2]()

## Deployment Comparison Matrix

| Aspect | AWS AgentCore WebSocket | AWS AgentCore Pipeline | Pipecat Cloud P2P WebRTC |
|--------|-------------------------|------------------------|--------------------------|
| **Bot Entry Point** | `@app.websocket async def agentcore_bot` | Standard pipeline with `AWSAgentCoreProcessor` | `async def bot(runner_args)` |
| **Transport** | `FastAPIWebsocketTransport` with `ProtobufFrameSerializer` | Daily/WebSocket/WebRTC | `SmallWebRTCTransport` with `SmallWebRTCConnection` |
| **Client Protocol** | WebSocket to AWS endpoint | Varies (Daily/WebSocket/WebRTC) | P2P WebRTC via Daily infrastructure |
| **Deployment Tool** | `agentcore` CLI via `scripts/launch.sh` | `agentcore` CLI | Pipecat runner / cloud platform |
| **Infrastructure** | AWS Bedrock AgentCore Runtime | AWS Bedrock AgentCore Runtime | Pipecat Cloud managed containers |
| **Agent Location** | Replaces entire pipeline | Replaces LLM only | Standard Pipecat pipeline |
| **Memory Management** | Agent-managed (internal) | Agent-managed (internal) | Context aggregator in pipeline |
| **Authentication** | SigV4 signed URLs | Standard AWS credentials | Bearer token API keys |
| **Use Case** | Full agent hosting with custom transport | Agent as reasoning engine in pipeline | Managed hosting with P2P connectivity |

Sources: [deployment/aws-agentcore-websocket/agent/agent.py:157-179](), [aws-agentcore/bot.py:59-126](), [p2p-webrtc/pipecat-cloud/bot.py:113-144]()

## Configuration Management

### AWS AgentCore Configuration

**Agent Environment Variables (`agent/.env`):**
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` → For Bedrock LLM access
- `DEEPGRAM_API_KEY` → Speech-to-text service
- `CARTESIA_API_KEY` → Text-to-speech service

**Server Environment Variables (`server/.env`):**
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` → For generating signed URLs
- `AGENT_RUNTIME_ARN` → Populated by `launch.sh` after deployment
- `LOCAL_AGENT=1` → Optional flag to bypass AWS and use local agent at `ws://localhost:8080/ws`

The `launch.sh` script reads `agent/.env`, passes variables to `agentcore launch --env KEY=VALUE`, then updates `server/.env` with the deployed agent's ARN.

Sources: [deployment/aws-agentcore-websocket/agent/env.example:1-6](), [deployment/aws-agentcore-websocket/server/README.md:1-59](), [deployment/aws-agentcore-websocket/scripts/launch.sh:4-95]()

### Pipecat Cloud Configuration

**Bot Configuration:**
Environment variables loaded via `python-dotenv`:
- `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY` → AI service credentials
- `ENV` → Set to non-"local" for cloud deployment to enable `KrispFilter`

**Client Configuration:**
Vite environment variables in `.env`:
- `VITE_PIPECAT_BASE_URL` → API endpoint (e.g., `https://api.pipecat.daily.co/v1/public/${AGENT_NAME}`)
- `VITE_PIPECAT_PUBLIC_API` → API key for authentication

These are loaded via `import.meta.env` in TypeScript and passed in the `Authorization: Bearer` header.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:27-28](), [p2p-webrtc/pipecat-cloud/client/env.example:1-2](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:34-38]()

## Local Development and Testing

### AWS AgentCore Local Testing

To test agent logic locally before deploying to AgentCore:

1. Run the agent locally:
```bash
cd agent
uv run python agent.py
```
This makes the agent reachable at `ws://localhost:8080/ws`.

2. Run the server with `LOCAL_AGENT=1`:
```bash
LOCAL_AGENT=1 uv run python server.py
```
The `/start` endpoint returns `ws://localhost:8080/ws` instead of a signed AWS URL.

3. Run the client normally to connect to the local agent.

Sources: [deployment/aws-agentcore-websocket/README.md:126-146](), [deployment/aws-agentcore-websocket/server/server.py:50-52]()

### Pipecat Cloud Local Testing

The bot can be run locally using the Pipecat runner:

```bash
uv run python bot.py
```

This launches a local server compatible with the SmallWebRTC transport, allowing client connections without cloud deployment.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:146-150]()

## Detailed Documentation

For comprehensive information on each deployment approach:

- **AWS AgentCore WebSocket Deployment**: See [AWS AgentCore WebSocket Deployment](#4.1) for detailed setup, agent implementation, server configuration, and client integration
- **AWS AgentCore Pipeline Integration**: See [AWS AgentCore Pipeline Integration](#4.2) for integrating AgentCore-hosted agents into Pipecat pipelines using `AWSAgentCoreProcessor`
- **Pipecat Cloud P2P WebRTC**: See [Pipecat Cloud P2P WebRTC](#4.3) for bot packaging, runner integration, and managed deployment

Sources: All files in [deployment/aws-agentcore-websocket/](), [aws-agentcore/](), [p2p-webrtc/pipecat-cloud/]()

---

