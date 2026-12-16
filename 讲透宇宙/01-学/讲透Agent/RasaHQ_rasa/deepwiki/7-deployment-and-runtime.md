<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 7 Deployment and Runtime · fetched 2026-11-13 -->

# Deployment and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/model.py](rasa/model.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This document covers how Rasa models are deployed and executed in production environments. It explains model loading strategies, server architecture, runtime message processing, and deployment configurations.

**Scope**: This page focuses on production deployment and runtime execution. For information about training models, see [Training and Evaluation](#5). For details on state persistence, see [State Management and Persistence](#6). For input channel integrations, see [Input Channels](#7.2).

---

## Model Loading Strategies

Rasa supports three strategies for loading trained models at runtime: local file system, remote storage, and model server polling.

### Local Model Loading

The simplest deployment loads models directly from the local file system. The `get_local_model()` and `get_latest_model()` functions in [rasa/model.py:19-74]() handle model discovery.

```mermaid
graph TD
    CLI["rasa run<br/>CLI Command"] --> LoadAgent["load_agent()<br/>rasa/core/agent.py:195"]
    LoadAgent --> CheckPath{"Model Path<br/>Type?"}
    CheckPath -->|File| DirectLoad["Load model.tar.gz"]
    CheckPath -->|Directory| GetLatest["get_latest_model()<br/>Find newest .tar.gz"]
    GetLatest --> DirectLoad
    DirectLoad --> UnpackModel["MessageProcessor._load_model()<br/>Unpack and initialize"]
    UnpackModel --> GraphRunner["GraphRunner<br/>Execute predictions"]
```

**Model Discovery Logic**:
- If `model_path` is a `.tar.gz` file, load it directly
- If `model_path` is a directory, `get_latest_model()` finds the most recently modified `.tar.gz` file
- Uses `os.path.getmtime()` to determine recency [rasa/model.py:68-73]()

**Sources**: [rasa/model.py:19-74](), [rasa/core/agent.py:195-269](), [rasa/core/processor.py:123-151]()

---

### Remote Storage Loading

Models can be stored in cloud storage (S3, GCS, Azure Blob) and downloaded at startup. The `remote_storage` parameter specifies the storage URL.

| Storage Type | URL Format | Implementation |
|--------------|-----------|----------------|
| S3 | `s3://bucket-name/path/` | Uses boto3 |
| GCS | `gs://bucket-name/path/` | Uses google-cloud-storage |
| Azure | `azure://container/path/` | Uses azure-storage-blob |

The `load_agent()` function handles remote model retrieval [rasa/core/agent.py:245-251]():

```python
if remote_storage is not None:
    agent.load_model_from_remote_storage(model_path)
```

**Sources**: [rasa/core/agent.py:195-269](), [rasa/nlu/persistor.py]()

---

### Model Server Polling

For dynamic model updates, Rasa can poll a model server endpoint periodically. This enables zero-downtime model updates.

```mermaid
sequenceDiagram
    participant Agent
    participant Scheduler as "APScheduler<br/>rasa/core/jobs.py"
    participant ModelServer as "Model Server<br/>HTTP Endpoint"
    participant Processor as "MessageProcessor"

    Agent->>ModelServer: GET /model<br/>Headers: If-None-Match: {fingerprint}
    ModelServer-->>Agent: 200 OK<br/>ETag: new_fingerprint<br/>Body: model.tar.gz
    
    Agent->>Agent: _load_and_set_updated_model()
    Agent->>Processor: Load new model into memory
    
    Note over Scheduler: Schedule recurring pulls
    Scheduler->>Agent: Every N seconds
    Agent->>ModelServer: GET /model<br/>If-None-Match: {current_fingerprint}
    alt No new model
        ModelServer-->>Agent: 304 Not Modified
    else New model available
        ModelServer-->>Agent: 200 OK + new model
        Agent->>Processor: Hot-reload model
    end
```

**Configuration** [rasa/core/agent.py:39-56]():
- `wait_time_between_pulls`: Polling interval in seconds (default: 100)
- Uses HTTP `ETag` header as model fingerprint for efficient caching
- Job scheduled via `_schedule_model_pulling()` using APScheduler

**Model Server Response Headers**:
- `ETag`: Model fingerprint/version identifier
- `filename`: Name of the model file (default: `model.tar.gz`)

**Sources**: [rasa/core/agent.py:39-193](), [rasa/core/jobs.py]()

---

## Server Architecture

Rasa uses the Sanic asynchronous web framework to serve HTTP endpoints. The `create_app()` function [rasa/server.py:640-713]() initializes the application.

### Core Components

```mermaid
graph TB
    subgraph "Sanic Application"
        App["Sanic('rasa_server')<br/>rasa/server.py:651"]
        CORS["CORS Configuration<br/>configure_cors()"]
        JWT["JWT Authentication<br/>sanic-jwt Initialize"]
        Routes["API Routes<br/>@app.get/post/put"]
    end
    
    subgraph "Application Context (app.ctx)"
        Agent["Agent<br/>Model orchestration"]
        TrainingProc["active_training_processes<br/>Multiprocessing.Value"]
    end
    
    subgraph "Endpoints"
        Status["/status<br/>Model info"]
        Parse["/model/parse<br/>NLU parsing"]
        Webhooks["/webhooks/{channel}<br/>Input channels"]
        Tracker["/conversations/{id}/tracker<br/>State retrieval"]
        Messages["/conversations/{id}/messages<br/>Message injection"]
        Execute["/conversations/{id}/execute<br/>Action execution"]
    end
    
    App --> Agent
    App --> CORS
    App --> JWT
    App --> Routes
    Routes --> Status
    Routes --> Parse
    Routes --> Webhooks
    Routes --> Tracker
    Routes --> Messages
    Routes --> Execute
```

**Sources**: [rasa/server.py:640-713](), [rasa/core/run.py:99-184]()

---

### Authentication and Authorization

Rasa supports two authentication methods configured via `create_app()` parameters [rasa/server.py:640-678]():

**Token-based Authentication**:
```python
# Query parameter authentication
GET /status?token=<auth_token>
```

**JWT Authentication**:
- Configured with `jwt_secret` and `jwt_method` parameters
- Supports symmetric (HS256) and asymmetric (RS256) algorithms
- Uses `sanic-jwt` library [rasa/server.py:656-677]()

**Authorization Decorator** [rasa/server.py:193-276]():

The `@requires_auth()` decorator wraps endpoints with authentication logic:
- Checks query parameter `token` first
- Falls back to JWT validation if configured
- Supports role-based access control (admin/user roles)
- Admin role: full access
- User role: limited to own conversation

```python
@app.get("/conversations/<conversation_id>/tracker")
@requires_auth(app, auth_token)
@ensure_loaded_agent(app)
async def retrieve_tracker(request, conversation_id):
    # Endpoint implementation
```

**Sources**: [rasa/server.py:193-276](), [rasa/server.py:640-678]()

---

### Key API Endpoints

| Endpoint | Method | Purpose | Key Function |
|----------|--------|---------|--------------|
| `/` | GET | Health check | `hello()` [rasa/server.py:523-526]() |
| `/version` | GET | Rasa version info | `version()` [rasa/server.py:692-700]() |
| `/status` | GET | Model file and ID | `status()` [rasa/server.py:702-713]() |
| `/model/parse` | POST | Parse user message | Parse message via NLU |
| `/model/train` | POST | Train new model | Async training with callback |
| `/model/test/stories` | POST | Evaluate stories | Story-based testing |
| `/model/test/intents` | POST | Evaluate NLU | NLU cross-validation |
| `/conversations/{id}/tracker` | GET | Get tracker state | `retrieve_tracker()` [rasa/server.py:715-741]() |
| `/conversations/{id}/tracker/events` | POST | Append events | `append_events()` [rasa/server.py:742-777]() |
| `/conversations/{id}/messages` | POST | Add message | `add_message()` [rasa/server.py:994-1044]() |
| `/conversations/{id}/predict` | POST | Predict next action | `predict()` [rasa/server.py:974-993]() |
| `/conversations/{id}/execute` | POST | Execute action | `execute_action()` [rasa/server.py:855-915]() |

**Async Request Processing**:

The `@async_if_callback_url` decorator [rasa/server.py:529-588]() enables asynchronous processing for long-running requests like training:

```python
# Client provides callback_url
POST /model/train?callback_url=https://example.com/webhook

# Server responds immediately
204 No Content

# Result posted to callback URL when complete
POST https://example.com/webhook
Body: {training results or error}
```

**Sources**: [rasa/server.py:523-1044](), [rasa/server.py:529-619]()

---

## Runtime Message Processing

When a user message arrives, it flows through multiple components for processing and response generation.

### Message Processing Flow

```mermaid
sequenceDiagram
    participant Channel as "Input Channel"
    participant Server as "/webhooks/{channel}<br/>rasa/server.py"
    participant LockStore as "LockStore<br/>Concurrency control"
    participant Agent as "Agent<br/>rasa/core/agent.py"
    participant Processor as "MessageProcessor<br/>rasa/core/processor.py"
    participant NLU as "NLU Pipeline"
    participant Policies as "Policy Ensemble"
    participant Action as "Action Execution"
    participant TrackerStore as "TrackerStore"
    
    Channel->>Server: POST /webhooks/rest/webhook<br/>{sender, message}
    Server->>Agent: handle_message()
    
    Agent->>LockStore: lock(sender_id)
    Note over LockStore: Acquire ticket-based lock
    LockStore-->>Agent: Lock acquired
    
    Agent->>Processor: handle_message(UserMessage)
    
    Processor->>TrackerStore: get_or_create_tracker(sender_id)
    TrackerStore-->>Processor: DialogueStateTracker
    
    Processor->>Processor: _update_tracker_session()<br/>Check session expiry
    
    Processor->>NLU: parse_message(text)
    NLU-->>Processor: {intent, entities, confidence}
    
    Processor->>Processor: log_message()<br/>Update tracker with UserUttered
    
    Processor->>Processor: run_action_extract_slots()
    
    loop Prediction Loop
        Processor->>Policies: predict_next_action(tracker)
        Policies-->>Processor: action_name, confidence, policy
        
        Processor->>Action: execute(action_name)
        Action-->>Processor: events (BotUttered, SlotSet, etc.)
        
        Processor->>Processor: Update tracker with events
        
        break if action == "action_listen"
            Note over Processor: Exit loop, wait for next user input
        end
    end
    
    Processor->>TrackerStore: save(tracker)
    
    Agent->>LockStore: Release lock
    
    Processor-->>Channel: Bot responses
    Channel-->>Channel: Send to user
```

**Sources**: [rasa/core/processor.py:152-178](), [rasa/core/agent.py:366-398](), [rasa/server.py]()

---

### MessageProcessor Initialization

The `MessageProcessor` class [rasa/core/processor.py:84-122]() is the core runtime component:

```python
class MessageProcessor:
    def __init__(
        self,
        model_path: Union[Text, Path],
        tracker_store: TrackerStore,
        lock_store: LockStore,
        generator: NaturalLanguageGenerator,
        action_endpoint: Optional[EndpointConfig] = None,
        max_number_of_predictions: int = MAX_NUMBER_OF_PREDICTIONS,
        on_circuit_break: Optional[LambdaType] = None,
        http_interpreter: Optional[RasaNLUHttpInterpreter] = None,
    ) -> None:
        self.nlg = generator
        self.tracker_store = tracker_store
        self.lock_store = lock_store
        self.max_number_of_predictions = max_number_of_predictions
        self.action_endpoint = action_endpoint
        
        # Load model and extract metadata
        self.model_filename, self.model_metadata, self.graph_runner = \
            self._load_model(model_path)
        
        self.domain = self.model_metadata.domain
        self.http_interpreter = http_interpreter
```

**Key Responsibilities**:
- Parse user messages via NLU pipeline
- Manage dialogue state via `DialogueStateTracker`
- Predict next actions using policy ensemble
- Execute actions and process resulting events
- Handle session management and expiry
- Coordinate with external action server

**Sources**: [rasa/core/processor.py:84-122](), [rasa/core/processor.py:123-151]()

---

### Session Management

Sessions automatically expire after a configured timeout. The `_update_tracker_session()` method [rasa/core/processor.py:285-324]() handles session lifecycle:

```mermaid
graph TD
    UpdateSession["_update_tracker_session()"] --> CheckEvents{"tracker.applied_events()<br/>empty?"}
    CheckEvents -->|Yes| StartSession["Start new session"]
    CheckEvents -->|No| CheckExpiry{"Session expired?<br/>_has_session_expired()"}
    
    CheckExpiry -->|Yes| StartSession
    CheckExpiry -->|No| Continue["Continue existing session"]
    
    StartSession --> SetMetadata["Set SESSION_START_METADATA_SLOT<br/>if metadata provided"]
    SetMetadata --> RunAction["Run ActionSessionStart"]
    RunAction --> EmitEvents["Emit:<br/>- ActionExecuted(action_session_start)<br/>- SessionStarted()<br/>- ActionExecuted(action_listen)"]
```

**Session Configuration** (from `domain.yml`):
```yaml
session_config:
  session_expiration_time: 60  # minutes
  carry_over_slots_to_new_session: true
```

**Sources**: [rasa/core/processor.py:285-324](), [rasa/shared/core/domain.py]()

---

### Action Prediction Loop

The `_run_prediction_loop()` method [rasa/core/processor.py]() iteratively predicts and executes actions until `action_listen` is reached:

```python
async def _run_prediction_loop(
    self, output_channel: OutputChannel, tracker: DialogueStateTracker
) -> None:
    should_predict_another_action = True
    num_predicted_actions = 0
    
    while should_predict_another_action and self._should_handle_message(tracker):
        # Predict next action
        action, prediction = self.predict_next_with_tracker_if_should(tracker)
        
        # Execute action
        await self._run_action(
            action, tracker, output_channel, self.nlg, prediction
        )
        
        # Check if we should continue
        should_predict_another_action = self.should_predict_another_action(
            tracker.latest_action_name
        )
        
        num_predicted_actions += 1
        if num_predicted_actions > self.max_number_of_predictions:
            raise ActionLimitReached("Too many actions predicted")
```

**Circuit Breaker**: The `max_number_of_predictions` parameter (default: 10) prevents infinite loops [rasa/core/processor.py:81-82]().

**Sources**: [rasa/core/processor.py](), [rasa/exceptions.py]()

---

## Deployment Configurations

### Single-Server Deployment

The simplest deployment runs a single Rasa server instance with in-memory state.

**Starting the Server** [rasa/cli/run.py]():
```bash
# Using CLI
rasa run --model models/ --enable-api --port 5005

# With authentication
rasa run --model models/ --auth-token mytoken

# With JWT
rasa run --model models/ --jwt-secret mysecret --jwt-method HS256
```

**Programmatic Startup** [rasa/core/run.py:187-256]():
```python
from rasa.core.run import serve_application

serve_application(
    model_path="models/",
    enable_api=True,
    port=5005,
    auth_token="mytoken",
    cors="*"
)
```

**Default Configuration**:
- Host: `0.0.0.0` (all interfaces)
- Port: `5005`
- Tracker Store: `InMemoryTrackerStore`
- Lock Store: `InMemoryLockStore`
- Event Broker: None
- NLG: `TemplatedNaturalLanguageGenerator`

**Sources**: [rasa/cli/run.py](), [rasa/core/run.py:187-256](), [rasa/core/constants.py]()

---

### Multi-Server Deployment with Redis

For production scalability, multiple Rasa servers can share state via Redis.

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx / HAProxy]
    end
    
    subgraph "Rasa Servers"
        Server1["Rasa Server 1<br/>Port 5005"]
        Server2["Rasa Server 2<br/>Port 5006"]
        Server3["Rasa Server 3<br/>Port 5007"]
    end
    
    subgraph "Shared State"
        Redis[("Redis<br/>RedisTrackerStore<br/>RedisLockStore")]
        Postgres[("PostgreSQL<br/>SQLTrackerStore<br/>(Alternative)")]
    end
    
    subgraph "External Services"
        ActionServer["Custom Action Server<br/>Port 5055"]
        Kafka["Kafka Event Broker<br/>(Optional)"]
    end
    
    LB --> Server1
    LB --> Server2
    LB --> Server3
    
    Server1 --> Redis
    Server2 --> Redis
    Server3 --> Redis
    
    Server1 -.-> Postgres
    Server2 -.-> Postgres
    Server3 -.-> Postgres
    
    Server1 --> ActionServer
    Server2 --> ActionServer
    Server3 --> ActionServer
    
    Redis --> Kafka
    Postgres --> Kafka
```

**endpoints.yml Configuration**:
```yaml
tracker_store:
  type: redis
  url: redis.example.com
  port: 6379
  db: 0
  password: ${REDIS_PASSWORD}
  record_exp: 30000  # Expiration in seconds

lock_store:
  type: redis
  url: redis.example.com
  port: 6379
  db: 1
  password: ${REDIS_PASSWORD}

action_endpoint:
  url: http://action-server:5055/webhook

event_broker:
  type: kafka
  url: kafka.example.com
  topic: rasa_events
```

**Starting with Endpoints**:
```bash
rasa run --model models/ --endpoints endpoints.yml --enable-api
```

**Sources**: [rasa/core/tracker_store.py](), [rasa/core/lock_store.py](), [rasa/core/brokers/]()

---

### Tracker Store Options

Rasa supports multiple backend stores for conversation state:

| Store Type | Class | Use Case | Configuration |
|------------|-------|----------|---------------|
| In-Memory | `InMemoryTrackerStore` | Development, testing | Default, no config needed |
| Redis | `RedisTrackerStore` | Production, multi-server | Requires Redis connection |
| SQL | `SQLTrackerStore` | Production, relational DB | PostgreSQL, SQLite, Oracle, MySQL |
| MongoDB | `MongoTrackerStore` | Production, document store | Requires MongoDB connection |
| DynamoDB | `DynamoTrackerStore` | AWS deployments | Requires AWS credentials |
| Custom | Subclass `TrackerStore` | Special requirements | Implement abstract methods |

**Failsafe Pattern** [rasa/core/tracker_store.py]():

The `FailSafeTrackerStore` wraps any tracker store with in-memory fallback:
```python
FailSafeTrackerStore(
    primary_store=SQLTrackerStore(...),
    on_error_callback=lambda error: logger.error(error)
)
```

If the primary store fails, conversation state is maintained in memory temporarily.

**Sources**: [rasa/core/tracker_store.py](), [rasa/core/lock_store.py]()

---

### Environment Configuration

Runtime behavior can be configured via environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MAX_NUMBER_OF_PREDICTIONS` | 10 | Circuit breaker for action loops [rasa/core/processor.py:81]() |
| `ENV_SANIC_BACKLOG` | 100 | Sanic server backlog size [rasa/constants.py]() |
| `SANIC_WORKERS` | 1 | Number of worker processes |

**Example Production Setup**:
```bash
export MAX_NUMBER_OF_PREDICTIONS=20
export SANIC_WORKERS=4

rasa run \
    --model models/ \
    --endpoints endpoints.yml \
    --credentials credentials.yml \
    --enable-api \
    --port 5005 \
    --auth-token ${AUTH_TOKEN} \
    --cors "*"
```

**Sources**: [rasa/core/processor.py:81-82](), [rasa/constants.py](), [rasa/core/run.py]()

---

### Docker Deployment

**Dockerfile Example**:
```dockerfile
FROM rasa/rasa:3.x-full

# Copy model
COPY models /app/models

# Copy configuration
COPY endpoints.yml /app/
COPY credentials.yml /app/

# Expose port
EXPOSE 5005

# Run server
CMD ["run", \
     "--model", "/app/models", \
     "--endpoints", "/app/endpoints.yml", \
     "--credentials", "/app/credentials.yml", \
     "--enable-api", \
     "--port", "5005"]
```

**Docker Compose with Redis**:
```yaml
version: '3.8'

services:
  rasa:
    image: rasa/rasa:3.x-full
    ports:
      - "5005:5005"
    volumes:
      - ./models:/app/models
      - ./endpoints.yml:/app/endpoints.yml
    command: >
      run
      --model /app/models
      --endpoints /app/endpoints.yml
      --enable-api
    depends_on:
      - redis
      - action-server
    environment:
      - MAX_NUMBER_OF_PREDICTIONS=15

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  action-server:
    build: ./actions
    ports:
      - "5055:5055"
```

**Sources**: Dockerfile patterns from Rasa documentation

---

## Server Configuration

### Application Initialization

The `configure_app()` function [rasa/core/run.py:99-184]() creates and configures the Sanic application:

```python
def configure_app(
    input_channels: Optional[List[InputChannel]] = None,
    cors: Optional[Union[Text, List[Text], None]] = None,
    auth_token: Optional[Text] = None,
    enable_api: bool = True,
    response_timeout: int = DEFAULT_RESPONSE_TIMEOUT,
    jwt_secret: Optional[Text] = None,
    jwt_private_key: Optional[Text] = None,
    jwt_method: Optional[Text] = None,
    route: Optional[Text] = "/webhooks/",
    port: int = DEFAULT_SERVER_PORT,
    endpoints: Optional[AvailableEndpoints] = None,
    # ... additional parameters
) -> Sanic:
```

**Key Configuration Options**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input_channels` | List[InputChannel] | External messaging platforms (Slack, Facebook, etc.) |
| `cors` | str/List[str] | CORS origins for web clients |
| `auth_token` | str | Token-based authentication |
| `enable_api` | bool | Enable REST API endpoints |
| `response_timeout` | int | Maximum time for action execution (default: 60s) |
| `jwt_secret` | str | JWT secret for token validation |
| `endpoints` | AvailableEndpoints | Tracker store, action server, etc. |
| `keep_alive_timeout` | int | HTTP keep-alive timeout (default: 5s) |

**Sources**: [rasa/core/run.py:99-184](), [rasa/core/constants.py:1-17]()

---

### CORS Configuration

Cross-Origin Resource Sharing is configured via `configure_cors()` [rasa/server.py:505-517]():

```python
def configure_cors(
    app: Sanic, cors_origins: Union[Text, List[Text], None] = ""
) -> None:
    """Configure CORS origins for the given app."""
    app.config.CORS_AUTOMATIC_OPTIONS = True
    app.config.CORS_SUPPORTS_CREDENTIALS = True
    app.config.CORS_EXPOSE_HEADERS = "filename"
    
    CORS(
        app, 
        resources={r"/*": {"origins": cors_origins or ""}}, 
        automatic_options=True
    )
```

**CORS Settings**:
- Supports credentials (cookies, authorization headers)
- Exposes `filename` header for model downloads
- Automatic OPTIONS request handling

**Usage**:
```bash
# Allow all origins
rasa run --cors "*"

# Allow specific origins
rasa run --cors "https://example.com" --cors "https://app.example.com"
```

**Sources**: [rasa/server.py:505-517](), [rasa/core/run.py:99-184]()

---

### SSL/TLS Configuration

Secure connections use `create_ssl_context()` [rasa/server.py:412-441]():

```python
def create_ssl_context(
    ssl_certificate: Optional[Text],
    ssl_keyfile: Optional[Text],
    ssl_ca_file: Optional[Text] = None,
    ssl_password: Optional[Text] = None,
) -> Optional[SSLContext]:
    """Create an SSL context if a proper certificate is passed."""
    if ssl_certificate:
        import ssl
        
        ssl_context = ssl.create_default_context(
            purpose=ssl.Purpose.CLIENT_AUTH, cafile=ssl_ca_file
        )
        ssl_context.load_cert_chain(
            ssl_certificate, keyfile=ssl_keyfile, password=ssl_password
        )
        return ssl_context
    else:
        return None
```

**Starting with HTTPS**:
```bash
rasa run \
    --model models/ \
    --ssl-certificate cert.pem \
    --ssl-keyfile key.pem \
    --ssl-ca-file ca.pem
```

**Sources**: [rasa/server.py:412-441](), [rasa/core/run.py]()

---

## Performance Considerations

### Asynchronous Processing

Long-running operations like training can be processed asynchronously using the `@async_if_callback_url` decorator [rasa/server.py:529-588]():

```python
@app.post("/model/train")
@async_if_callback_url  # Enable async if callback_url provided
async def train_model(request: Request) -> HTTPResponse:
    # Training logic
    result = await train(...)
    return response.json(result)
```

**Flow**:
1. Client includes `callback_url` query parameter
2. Server returns `204 No Content` immediately
3. Training runs in background
4. Result posted to callback URL when complete

**Sources**: [rasa/server.py:529-588]()

---

### Thread Pool for CPU-Intensive Operations

The `@run_in_thread` decorator [rasa/server.py:591-618]() executes blocking operations in a separate thread:

```python
@wraps(f)
async def decorated_function(
    request: Request, *args: Any, **kwargs: Any
) -> HTTPResponse:
    def run() -> HTTPResponse:
        return asyncio.run(f(request, *args, **kwargs))
    
    with concurrent.futures.ThreadPoolExecutor() as pool:
        return await request.app.loop.run_in_executor(pool, run)
```

Applied to training and evaluation endpoints to prevent blocking the event loop.

**Sources**: [rasa/server.py:591-618]()

---

### Connection Pooling

For database-backed tracker stores, configure connection pooling:

**PostgreSQL Example** (via SQLAlchemy):
```yaml
tracker_store:
  type: sql
  dialect: postgresql
  host: localhost
  port: 5432
  db: rasa
  username: ${DB_USER}
  password: ${DB_PASSWORD}
  query:
    pool_size: 10
    max_overflow: 20
    pool_recycle: 3600
```

**Redis Connection Pooling**:
Redis connections are automatically pooled by the redis-py client [rasa/core/tracker_store.py]().

**Sources**: [rasa/core/tracker_store.py]()

---

## Monitoring and Health Checks

### Health Check Endpoints

| Endpoint | Purpose | Response |
|----------|---------|----------|
| `GET /` | Basic health check | `"Hello from Rasa: {version}"` |
| `GET /version` | Version information | `{"version": "3.x", "minimum_compatible_version": "3.x"}` |
| `GET /status` | Model and training status | `{"model_file": "...", "model_id": "...", "num_active_training_jobs": 0}` |

**Status Endpoint Implementation** [rasa/server.py:702-713]():
```python
@app.get("/status")
@requires_auth(app, auth_token)
@ensure_loaded_agent(app)
async def status(request: Request) -> HTTPResponse:
    return response.json({
        "model_file": app.ctx.agent.processor.model_filename,
        "model_id": app.ctx.agent.model_id,
        "num_active_training_jobs": app.ctx.active_training_processes.value,
    })
```

**Sources**: [rasa/server.py:520-713]()

---

### Logging Configuration

Runtime logging is configured via `configure_file_logging()` [rasa/core/utils.py]():

**Configuration Options**:
- File-based logging: `--log-file logs/rasa.log`
- Syslog integration: `--syslog-address`, `--syslog-port`, `--syslog-protocol`
- Log level control via environment: `LOG_LEVEL=DEBUG`

**Sources**: [rasa/core/utils.py](), [rasa/core/run.py:99-184]()

---

### Telemetry

Rasa collects anonymous usage statistics via the `telemetry` module. This can be disabled:

```bash
# Disable telemetry
export RASA_TELEMETRY_ENABLED=false

# Or via CLI flag
rasa run --disable-telemetry
```

**Sources**: [rasa/telemetry.py](), [rasa/core/run.py]()

---

## Summary

**Deployment Checklist**:

1. **Model Loading**: Choose local, remote storage, or model server based on update requirements
2. **State Management**: Use Redis/PostgreSQL tracker and lock stores for multi-server deployments
3. **Authentication**: Configure token-based or JWT authentication for production
4. **Scaling**: Run multiple Rasa servers behind load balancer with shared state
5. **Monitoring**: Implement health checks and log aggregation
6. **Security**: Enable SSL/TLS, configure CORS appropriately
7. **Performance**: Tune connection pools, worker processes, and circuit breakers

**Key Classes and Functions**:
- `load_agent()` [rasa/core/agent.py:195-269]() - Load model and initialize agent
- `serve_application()` [rasa/core/run.py:187-256]() - Start HTTP server
- `create_app()` [rasa/server.py:640-713]() - Create Sanic application
- `MessageProcessor` [rasa/core/processor.py:84-122]() - Handle runtime message processing
- `configure_app()` [rasa/core/run.py:99-184]() - Configure server with channels and endpoints

**Sources**: [rasa/core/agent.py](), [rasa/core/run.py](), [rasa/server.py](), [rasa/core/processor.py](), [rasa/model.py](), [rasa/cli/run.py]()

---

