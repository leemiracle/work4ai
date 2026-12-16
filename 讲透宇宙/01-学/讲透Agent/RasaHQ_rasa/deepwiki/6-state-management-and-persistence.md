<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 6 State Management and Persistence · fetched 2026-11-13 -->

# State Management and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/test_endpoints/__init__.py](data/test_endpoints/__init__.py)
- [data/test_endpoints/example_endpoints.yml](data/test_endpoints/example_endpoints.yml)
- [data/test_trackers/tracker_moodbot.json](data/test_trackers/tracker_moodbot.json)
- [docs/docs/lock-stores.mdx](docs/docs/lock-stores.mdx)
- [docs/docs/tracker-stores.mdx](docs/docs/tracker-stores.mdx)
- [docs/static/spec/rasa.yml](docs/static/spec/rasa.yml)
- [rasa/core/agent.py](rasa/core/agent.py)
- [rasa/core/lock.py](rasa/core/lock.py)
- [rasa/core/lock_store.py](rasa/core/lock_store.py)
- [rasa/core/processor.py](rasa/core/processor.py)
- [rasa/core/run.py](rasa/core/run.py)
- [rasa/core/test.py](rasa/core/test.py)
- [rasa/core/tracker_store.py](rasa/core/tracker_store.py)
- [rasa/core/training/interactive.py](rasa/core/training/interactive.py)
- [rasa/core/training/story_conflict.py](rasa/core/training/story_conflict.py)
- [rasa/core/training/training.py](rasa/core/training/training.py)
- [rasa/server.py](rasa/server.py)
- [rasa/shared/core/trackers.py](rasa/shared/core/trackers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_agent.py](tests/core/test_agent.py)
- [tests/core/test_evaluation.py](tests/core/test_evaluation.py)
- [tests/core/test_examples.py](tests/core/test_examples.py)
- [tests/core/test_lock_store.py](tests/core/test_lock_store.py)
- [tests/core/test_processor.py](tests/core/test_processor.py)
- [tests/core/test_restore.py](tests/core/test_restore.py)
- [tests/core/test_test.py](tests/core/test_test.py)
- [tests/core/test_tracker_stores.py](tests/core/test_tracker_stores.py)
- [tests/core/training/test_interactive.py](tests/core/training/test_interactive.py)
- [tests/core/training/test_story_conflict.py](tests/core/training/test_story_conflict.py)
- [tests/integration_tests/__init__.py](tests/integration_tests/__init__.py)
- [tests/integration_tests/core/__init__.py](tests/integration_tests/core/__init__.py)
- [tests/integration_tests/core/conftest.py](tests/integration_tests/core/conftest.py)
- [tests/integration_tests/core/test_lock_store.py](tests/integration_tests/core/test_lock_store.py)
- [tests/integration_tests/core/test_tracker_store.py](tests/integration_tests/core/test_tracker_store.py)
- [tests/shared/core/test_trackers.py](tests/shared/core/test_trackers.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This document describes how Rasa manages conversation state, persists tracker data across sessions, and handles concurrent access to conversations. It covers the event-sourced architecture, tracker store implementations, locking mechanisms, and event streaming capabilities.

For information about dialogue policies and action prediction, see [Dialogue Policies](#4). For details on training and model evaluation, see [Training and Evaluation](#5).

## Overview

Rasa uses an **event-sourced architecture** where conversation state is represented as an ordered sequence of events. The `DialogueStateTracker` reconstructs conversation state by replaying events, and `TrackerStore` implementations persist these events to various storage backends. The `LockStore` system ensures safe concurrent access to conversations using ticket-based FIFO locking.

**Core Components:**
- `DialogueStateTracker`: In-memory representation of conversation state
- `TrackerStore`: Abstract interface for persisting trackers (InMemory, Redis, SQL, Mongo, DynamoDB)
- `LockStore`: Concurrency control using ticket locks
- `Event`: Base class for all state-changing operations
- `EventBroker`: Streams events to external systems (Kafka, RabbitMQ)

## DialogueStateTracker and Event-Sourced State

The `DialogueStateTracker` class maintains conversation state by storing a sequence of events. State is never modified directly; instead, events are appended and the current state is derived by replaying them.

### Tracker Structure

```mermaid
graph TB
    subgraph "DialogueStateTracker"
        SenderID["sender_id<br/>(conversation ID)"]
        Events["events: Deque[Event]<br/>(ordered event history)"]
        Slots["slots: Dict[str, Slot]<br/>(current slot values)"]
        ActiveLoop["active_loop: TrackerActiveLoop<br/>(form state)"]
        LatestMessage["latest_message: Dict<br/>(NLU parse data)"]
        ModelID["model_id: str"]
        AssistantID["assistant_id: str"]
    end
    
    subgraph "Event Types"
        UserUttered["UserUttered<br/>text, intent, entities"]
        ActionExecuted["ActionExecuted<br/>action_name, policy"]
        BotUttered["BotUttered<br/>text, data"]
        SlotSet["SlotSet<br/>key, value"]
        ActiveLoopEvent["ActiveLoop<br/>name, trigger_message"]
        SessionStarted["SessionStarted"]
        Restarted["Restarted"]
    end
    
    Events --> UserUttered
    Events --> ActionExecuted
    Events --> BotUttered
    Events --> SlotSet
    Events --> ActiveLoopEvent
    Events --> SessionStarted
    Events --> Restarted
    
    Slots -.->|derived from| SlotSet
    ActiveLoop -.->|derived from| ActiveLoopEvent
    LatestMessage -.->|derived from| UserUttered
```

**Key Methods:**
- `tracker.update(event, domain)` - Apply an event to the tracker [rasa/shared/core/trackers.py:362-380]()
- `tracker.current_state(verbosity)` - Serialize current state to dict [rasa/shared/core/trackers.py:564-669]()
- `tracker.past_states(domain)` - Generate state sequence for training [rasa/shared/core/trackers.py:749-810]()
- `tracker.as_dialogue()` - Convert to `Dialogue` object for persistence [rasa/shared/core/trackers.py:449-462]()

Sources: rasa/shared/core/trackers.py:125-1040, rasa/shared/core/events.py

### Event Types and State Updates

Events are immutable objects that describe state changes. Each event type updates specific aspects of the tracker:

| Event Type | State Impact | Key Attributes |
|------------|--------------|----------------|
| `UserUttered` | Updates latest_message, can set slots | text, intent, entities, parse_data |
| `ActionExecuted` | Records action execution, updates latest_action_name | action_name, policy, confidence |
| `BotUttered` | Records bot response | text, data (buttons, images, etc.) |
| `SlotSet` | Updates slot value | key, value, timestamp |
| `ActiveLoop` | Activates/deactivates form loop | name, trigger_message |
| `SessionStarted` | Marks session boundary | metadata |
| `Restarted` | Clears all state, starts fresh | (no attributes) |
| `ActionReverted` | Undoes last action and its effects | - |
| `UserUtteranceReverted` | Undoes last user utterance | - |

**Event Application Example:**

```python
# From rasa/shared/core/trackers.py:362-380
def update(self, event: Event, domain: Optional[Domain] = None) -> None:
    """Updates tracker state by applying an event"""
    event.apply_to(self)
    self.events.append(event)
```

Each `Event` subclass implements `apply_to()` to modify tracker state. For example, `SlotSet` updates the `slots` dictionary [rasa/shared/core/events.py:683-691]().

Sources: rasa/shared/core/events.py, rasa/shared/core/trackers.py:362-380

### State Reconstruction

Trackers can be reconstructed from stored events by replaying them:

```mermaid
sequenceDiagram
    participant Store as TrackerStore
    participant Tracker as DialogueStateTracker
    participant Events as Event Sequence
    
    Store->>Store: retrieve serialized events
    Store->>Tracker: init_tracker(sender_id)
    Store->>Events: deserialise_events(events_dict)
    
    loop For each event
        Events->>Tracker: event.apply_to(tracker)
        Note over Tracker: Update slots, active_loop,<br/>latest_message, etc.
    end
    
    Tracker-->>Store: Reconstructed tracker
```

The `deserialise_tracker()` method reconstructs a tracker from stored JSON [rasa/core/tracker_store.py:343-360]():

```python
def deserialise_tracker(self, sender_id: Text, serialised_tracker: Union[Text, bytes]) -> Optional[DialogueStateTracker]:
    tracker = self.init_tracker(sender_id)
    dialogue = Dialogue.from_parameters(json.loads(serialised_tracker))
    tracker.recreate_from_dialogue(dialogue)
    return tracker
```

Sources: rasa/core/tracker_store.py:343-360, rasa/shared/core/trackers.py:282-313

## TrackerStore Implementations

The `TrackerStore` abstract class defines the interface for persisting conversation state. Rasa provides multiple implementations for different storage backends.

### TrackerStore Interface

```mermaid
classDiagram
    class TrackerStore {
        <<abstract>>
        +domain: Domain
        +event_broker: EventBroker
        +max_event_history: int
        +save(tracker)* async
        +retrieve(sender_id)* async
        +retrieve_full_tracker(sender_id) async
        +exists(conversation_id) async
        +keys()* async
        +get_or_create_tracker(sender_id) async
        +stream_events(tracker) async
    }
    
    class InMemoryTrackerStore {
        +store: Dict[Text, Text]
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class RedisTrackerStore {
        +red: StrictRedis
        +record_exp: float
        +key_prefix: Text
        +save(tracker, timeout) async
        +retrieve(sender_id) async
    }
    
    class SQLTrackerStore {
        +engine: Engine
        +sessionmaker: sessionmaker
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class MongoTrackerStore {
        +db: Database
        +collection: Collection
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class DynamoTrackerStore {
        +db: DynamoDB.Table
        +table_name: Text
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    class FailSafeTrackerStore {
        +tracker_store: TrackerStore
        +on_tracker_store_error: Callable
        +fallback_tracker_store: TrackerStore
        +save(tracker) async
        +retrieve(sender_id) async
    }
    
    TrackerStore <|-- InMemoryTrackerStore
    TrackerStore <|-- RedisTrackerStore
    TrackerStore <|-- SQLTrackerStore
    TrackerStore <|-- MongoTrackerStore
    TrackerStore <|-- DynamoTrackerStore
    TrackerStore <|-- FailSafeTrackerStore
    
    FailSafeTrackerStore o-- TrackerStore : wraps
```

Sources: rasa/core/tracker_store.py:131-370

### Serialization Strategies

Different stores use different serialization formats via mixin classes:

- **SerializedTrackerAsText**: Serializes to JSON string (Redis, InMemory) [rasa/core/tracker_store.py:109-118]()
- **SerializedTrackerAsDict**: Serializes to dictionary (Dynamo, Mongo) [rasa/core/tracker_store.py:120-129]()

```python
# SerializedTrackerAsText mixin
@staticmethod
def serialise_tracker(tracker: DialogueStateTracker) -> Text:
    dialogue = tracker.as_dialogue()
    return json.dumps(dialogue.as_dict())
```

Sources: rasa/core/tracker_store.py:100-129

### InMemoryTrackerStore

Stores trackers in a Python dictionary. Suitable for development and testing but not production.

**Key characteristics:**
- Storage: `Dict[Text, Text]` mapping sender_id to serialized tracker
- Persistence: None (data lost on restart)
- Concurrency: Safe within single process only

**Implementation:**
```python
# From rasa/core/tracker_store.py:372-442
class InMemoryTrackerStore(TrackerStore, SerializedTrackerAsText):
    def __init__(self, domain: Domain, event_broker: Optional[EventBroker] = None, **kwargs) -> None:
        self.store: Dict[Text, Text] = {}
        super().__init__(domain, event_broker, **kwargs)
    
    async def save(self, tracker: DialogueStateTracker) -> None:
        await self.stream_events(tracker)
        serialised = InMemoryTrackerStore.serialise_tracker(tracker)
        self.store[tracker.sender_id] = serialised
```

Sources: rasa/core/tracker_store.py:372-442

### RedisTrackerStore

Stores trackers in Redis with optional expiration. Suitable for production with distributed deployments.

**Configuration (endpoints.yml):**
```yaml
tracker_store:
  type: redis
  url: localhost
  port: 6379
  db: 0
  password: ${REDIS_PASSWORD}
  key_prefix: "rasa_tracker"
  record_exp: 86400  # 24 hours
  use_ssl: true
```

**Key characteristics:**
- Storage: Redis key-value store with prefix `tracker:{sender_id}` [rasa/core/tracker_store.py:509-519]()
- Expiration: Optional TTL for automatic cleanup
- Concurrency: Safe across multiple servers via Redis
- Session handling: Merges events from concurrent requests [rasa/core/tracker_store.py:582-617]()

**Tracker Merging Logic:**

When saving a tracker, Redis store checks if events have been added by another process and merges them:

```python
# From rasa/core/tracker_store.py:500-519
async def save(self, tracker: DialogueStateTracker, timeout: Optional[float] = None) -> None:
    await self.stream_events(tracker)
    
    stored = self.red.get(self.key_prefix + tracker.sender_id)
    if stored is not None:
        prior_tracker = self.deserialise_tracker(tracker.sender_id, stored)
        tracker = self._merge_trackers(prior_tracker, tracker)
    
    serialised_tracker = self.serialise_tracker(tracker)
    self.red.set(self.key_prefix + tracker.sender_id, serialised_tracker, ex=timeout)
```

Sources: rasa/core/tracker_store.py:444-617, docs/docs/tracker-stores.mdx:42-95

### SQLTrackerStore

Stores events in a relational database (PostgreSQL, SQLite, Oracle). Uses SQLAlchemy ORM.

**Configuration:**
```yaml
tracker_store:
  type: SQL
  dialect: postgresql
  url: localhost
  port: 5432
  db: rasa
  username: ${DB_USER}
  password: ${DB_PASSWORD}
  login_db: postgres  # for initial connection
```

**Schema:**

The `SQLEvent` table stores individual events:

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| sender_id | String(255) | Conversation ID (indexed) |
| type_name | String(255) | Event type |
| timestamp | Float | Event timestamp |
| intent_name | String(255) | For UserUttered events |
| action_name | String(255) | For ActionExecuted events |
| data | Text | JSON-serialized event data |

```python
# Table definition from rasa/core/tracker_store.py:739-781
class SQLEvent(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("idx_events_sender_id", "sender_id"),
        {"schema": POSTGRESQL_SCHEMA}
    )
    
    id = Column(Integer, Sequence("event_id_seq"), primary_key=True)
    sender_id = Column(String(255), nullable=False)
    type_name = Column(String(255), nullable=False)
    timestamp = Column(Float)
    # ... other columns
```

**Retrieval Logic:**

Events are queried by sender_id, ordered by timestamp, then grouped by session:

```python
# From rasa/core/tracker_store.py:944-978
async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
    query = self._event_query_for_sender_id(sender_id)
    serialised_events = await self._all_events_from_query(query)
    
    if not serialised_events:
        return None
    
    events = [Event.from_parameters(event) for event in serialised_events]
    # Return only events from last session
    return self._tracker_from_events(sender_id, events, fetch_last_session_only=True)
```

Sources: rasa/core/tracker_store.py:677-1035, docs/docs/tracker-stores.mdx:96-149

### MongoTrackerStore

Stores conversations as documents in MongoDB. Each conversation is a single document with an array of events.

**Configuration:**
```yaml
tracker_store:
  type: mongod
  url: mongodb://localhost:27017
  db: rasa
  username: ${MONGO_USER}
  password: ${MONGO_PASSWORD}
```

**Document Structure:**
```json
{
  "sender_id": "user123",
  "events": [
    {"event": "session_started", "timestamp": 1234567890.0},
    {"event": "action_executed", "name": "action_listen", "timestamp": 1234567891.0},
    {"event": "user", "text": "hello", "intent": {"name": "greet"}, "timestamp": 1234567892.0}
  ]
}
```

**Implementation:**
```python
# From rasa/core/tracker_store.py:1037-1122
async def save(self, tracker: DialogueStateTracker) -> None:
    await self.stream_events(tracker)
    
    serialised = MongoTrackerStore.serialise_tracker(tracker)
    self.collection.update_one(
        {"sender_id": tracker.sender_id},
        {"$set": serialised},
        upsert=True
    )
```

Sources: rasa/core/tracker_store.py:1037-1125, docs/docs/tracker-stores.mdx:150-187

### DynamoTrackerStore

Stores trackers in AWS DynamoDB. Each conversation is an item with serialized event data.

**Configuration:**
```yaml
tracker_store:
  type: dynamo
  table_name: rasa_conversations
  region: us-east-1
```

**Key characteristics:**
- Partition key: `sender_id`
- Event data: Stored as serialized dictionary
- Auto-scaling: Leverages DynamoDB's scalability

Sources: rasa/core/tracker_store.py:620-675, docs/docs/tracker-stores.mdx:188-213

### FailSafeTrackerStore

Wraps a primary tracker store with a fallback (typically InMemory) to handle failures gracefully.

```mermaid
graph LR
    Agent[Agent] -->|save/retrieve| FailSafe[FailSafeTrackerStore]
    FailSafe -->|try primary| Primary[Primary TrackerStore<br/>e.g. RedisTrackerStore]
    FailSafe -->|on error| Fallback[Fallback TrackerStore<br/>InMemoryTrackerStore]
    
    Primary -.->|success| FailSafe
    Primary -.->|failure| ErrorCallback[on_tracker_store_error<br/>callback]
    ErrorCallback --> Fallback
```

**Usage:**
```python
# From rasa/core/tracker_store.py:1127-1233
primary = RedisTrackerStore(domain, host="redis.example.com")
fallback = InMemoryTrackerStore(domain)

fail_safe = FailSafeTrackerStore(
    tracker_store=primary,
    on_tracker_store_error=lambda ex: logger.error(f"Error: {ex}"),
    fallback_tracker_store=fallback
)
```

Sources: rasa/core/tracker_store.py:1127-1233, tests/core/test_tracker_stores.py:603-674

## LockStore and Concurrency Control

The `LockStore` system prevents race conditions when multiple processes handle messages for the same conversation simultaneously. It uses a **ticket-based FIFO locking** mechanism inspired by Lamport's bakery algorithm.

### Ticket Lock Mechanism

```mermaid
sequenceDiagram
    participant P1 as Process 1
    participant P2 as Process 2
    participant Lock as LockStore
    participant Queue as TicketLock<br/>(now_serving=0)
    
    Note over P1,P2: Both receive messages<br/>for conversation "user123"
    
    P1->>Lock: issue_ticket("user123")
    Lock->>Queue: issue_ticket(lifetime=60s)
    Queue->>Queue: ticket=0, last_issued=0
    Queue-->>Lock: ticket 0
    Lock-->>P1: ticket 0
    
    P2->>Lock: issue_ticket("user123")
    Lock->>Queue: issue_ticket(lifetime=60s)
    Queue->>Queue: ticket=1, last_issued=1
    Queue-->>Lock: ticket 1
    Lock-->>P2: ticket 1
    
    P1->>Lock: acquire_lock("user123", ticket=0)
    Lock->>Queue: is_locked(ticket=0)?
    Queue-->>Lock: False (now_serving=0)
    Lock-->>P1: Lock acquired
    
    P2->>Lock: acquire_lock("user123", ticket=1)
    Lock->>Queue: is_locked(ticket=1)?
    Queue-->>Lock: True (now_serving=0, not 1)
    Note over P2: Wait and retry...
    
    P1->>P1: Process message
    P1->>Lock: finish_serving("user123", ticket=0)
    Lock->>Queue: remove_ticket_for(0)
    Queue->>Queue: now_serving=1
    
    P2->>Lock: acquire_lock("user123", ticket=1)
    Lock->>Queue: is_locked(ticket=1)?
    Queue-->>Lock: False (now_serving=1)
    Lock-->>P2: Lock acquired
```

Sources: rasa/core/lock_store.py:89-142, rasa/core/lock.py

### TicketLock Class

The `TicketLock` represents a lock for a single conversation:

**Key attributes:**
- `conversation_id`: The conversation being locked
- `tickets`: Deque of issued tickets with expiration times
- `last_issued`: Number of the last issued ticket (-1 if none)
- `now_serving`: Ticket number currently being served (0 initially)

**Key methods:**
```python
# From rasa/core/lock.py:50-142
class TicketLock:
    def issue_ticket(self, lock_lifetime: float) -> int:
        """Issue a new ticket with expiration time"""
        self.last_issued += 1
        expires = time.time() + lock_lifetime
        self.tickets.append(Ticket(self.last_issued, expires))
        return self.last_issued
    
    def is_locked(self, ticket: int) -> bool:
        """Check if a specific ticket is waiting"""
        self.remove_expired_tickets()
        return ticket != self.now_serving
    
    def remove_ticket_for(self, ticket_number: int) -> None:
        """Finish serving a ticket, advance to next"""
        if ticket_number == self.now_serving:
            self.now_serving += 1
```

Sources: rasa/core/lock.py:13-142

### LockStore Implementations

**InMemoryLockStore:**
- Storage: `Dict[Text, TicketLock]` mapping conversation_id to lock
- Concurrency: Single process only
- Implementation: [rasa/core/lock_store.py:192-252]()

**RedisLockStore:**
- Storage: Redis keys with prefix `lock:{conversation_id}`
- Concurrency: Distributed across multiple servers
- Serialization: TicketLock serialized to JSON
- Implementation: [rasa/core/lock_store.py:255-380]()

**Configuration (endpoints.yml):**
```yaml
lock_store:
  type: redis
  url: localhost
  port: 6379
  db: 1
  password: ${REDIS_PASSWORD}
  key_prefix: "rasa_lock"
```

Sources: rasa/core/lock_store.py:40-380, docs/docs/lock-stores.mdx

### Lock Usage in MessageProcessor

The `MessageProcessor` uses locks to ensure sequential processing:

```python
# From rasa/server.py:752-768
async def append_events(request: Request, conversation_id: Text) -> HTTPResponse:
    async with app.ctx.agent.lock_store.lock(conversation_id):
        processor = app.ctx.agent.processor
        events = _get_events_from_request_body(request)
        
        tracker = await update_conversation_with_events(
            conversation_id, processor, app.ctx.agent.domain, events
        )
        
        await app.ctx.agent.tracker_store.save(tracker)
    
    return response.json(tracker.current_state(verbosity))
```

The lock is acquired before processing and automatically released via the async context manager [rasa/core/lock_store.py:89-108]().

Sources: rasa/server.py:742-776, rasa/core/processor.py:573-599

## Event Streaming with EventBroker

The `EventBroker` interface allows streaming events to external systems for analytics, auditing, or integration with other services.

### EventBroker Architecture

```mermaid
graph TB
    subgraph "Rasa Server"
        Processor[MessageProcessor]
        TrackerStore[TrackerStore]
    end
    
    subgraph "Event Streaming"
        Broker[EventBroker<br/>interface]
        Kafka[KafkaEventBroker]
        Pika[PikaEventBroker]
        FileProducer[FileEventBroker]
        SQL[SQLEventBroker]
    end
    
    subgraph "External Systems"
        KafkaCluster[Kafka Cluster]
        RabbitMQ[RabbitMQ]
        LogFile[Event Log File]
        Analytics[Analytics DB]
    end
    
    Processor -->|save tracker| TrackerStore
    TrackerStore -->|stream_events| Broker
    
    Broker -.->|implements| Kafka
    Broker -.->|implements| Pika
    Broker -.->|implements| FileProducer
    Broker -.->|implements| SQL
    
    Kafka -->|publish| KafkaCluster
    Pika -->|publish| RabbitMQ
    FileProducer -->|write| LogFile
    SQL -->|insert| Analytics
```

### Event Streaming Flow

When a tracker is saved, new events are automatically streamed:

```python
# From rasa/core/tracker_store.py:316-337
async def stream_events(self, tracker: DialogueStateTracker) -> None:
    """Streams events to a message broker"""
    if self.event_broker is None:
        return None
    
    old_tracker = await self.retrieve(tracker.sender_id)
    new_events = TrackerEventDiffEngine.event_difference(old_tracker, tracker)
    
    await self._stream_new_events(self.event_broker, new_events, tracker.sender_id)

async def _stream_new_events(self, event_broker: EventBroker, new_events: List[Event], sender_id: Text) -> None:
    for event in new_events:
        body = {"sender_id": sender_id}
        body.update(event.as_dict())
        event_broker.publish(body)
```

**Event Format:**
```json
{
  "sender_id": "user123",
  "event": "user",
  "text": "I want to order pizza",
  "parse_data": {
    "intent": {"name": "order", "confidence": 0.95},
    "entities": [{"entity": "food", "value": "pizza"}]
  },
  "timestamp": 1234567890.123
}
```

Sources: rasa/core/tracker_store.py:316-337, rasa/core/brokers/broker.py

### EventBroker Configuration

**Kafka:**
```yaml
event_broker:
  type: kafka
  url: kafka:9092
  topic: rasa_events
  security_protocol: SASL_PLAINTEXT
  sasl_username: ${KAFKA_USER}
  sasl_password: ${KAFKA_PASSWORD}
```

**RabbitMQ (Pika):**
```yaml
event_broker:
  type: pika
  url: rabbitmq
  username: ${RABBIT_USER}
  password: ${RABBIT_PASSWORD}
  queue: rasa_events
```

Sources: rasa/core/brokers/kafka.py, rasa/core/brokers/pika.py

## Session Management

Rasa supports **session-based conversations** where state can be reset after periods of inactivity. Sessions are configured in the domain and managed by the `SessionConfig` class.

### Session Configuration

**domain.yml:**
```yaml
session_config:
  session_expiration_time: 60  # minutes of inactivity
  carry_over_slots_to_new_session: true
```

**SessionConfig class:**
```python
# From rasa/shared/core/domain.py
@dataclass
class SessionConfig:
    session_expiration_time: float  # in minutes
    carry_over_slots_to_new_session: bool
    
    @staticmethod
    def default() -> "SessionConfig":
        return SessionConfig(
            session_expiration_time=60,
            carry_over_slots_to_new_session=True
        )
```

### Session Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Processor as MessageProcessor
    participant Tracker as DialogueStateTracker
    participant Action as action_session_start
    
    User->>Processor: First message after expiry
    Processor->>Tracker: fetch_tracker_and_update_session(sender_id)
    Processor->>Processor: _has_session_expired(tracker)?
    
    alt Session expired or empty
        Processor->>Action: run()
        Note over Action: action_session_start triggered
        
        alt carry_over_slots=true
            Action->>Tracker: SessionStarted()
            Action->>Tracker: ActionExecuted(action_listen)
            Note over Tracker: Slots retained
        else carry_over_slots=false
            Action->>Tracker: SessionStarted()
            Action->>Tracker: AllSlotsReset()
            Action->>Tracker: ActionExecuted(action_listen)
            Note over Tracker: Slots cleared
        end
    else Session active
        Note over Processor: Continue normal processing
    end
    
    Processor->>Tracker: Update with new message
```

**Session Expiration Check:**
```python
# From rasa/core/processor.py:285-302
async def _update_tracker_session(self, tracker: DialogueStateTracker, output_channel: OutputChannel, metadata: Optional[Dict] = None) -> None:
    if not tracker.applied_events() or self._has_session_expired(tracker):
        logger.debug(f"Starting a new session for conversation ID '{tracker.sender_id}'.")
        
        action_session_start = self._get_action(ACTION_SESSION_START_NAME)
        
        if metadata:
            tracker.update(SlotSet(SESSION_START_METADATA_SLOT, metadata), self.domain)
        
        await self._run_action(
            action=action_session_start,
            tracker=tracker,
            output_channel=output_channel,
            nlg=self.nlg,
            prediction=PolicyPrediction.for_action_name(self.domain, ACTION_SESSION_START_NAME)
        )
```

Sources: rasa/core/processor.py:285-323, rasa/shared/core/domain.py

### Handling Multiple Sessions

TrackerStores support retrieving all sessions for a conversation:

```python
# From rasa/core/processor.py:432-451
async def get_trackers_for_all_conversation_sessions(self, conversation_id: Text) -> List[DialogueStateTracker]:
    """Fetches all trackers for a conversation.
    
    Individual trackers are returned for each conversation session found.
    """
    conversation_id = conversation_id or DEFAULT_SENDER_ID
    tracker = await self.tracker_store.retrieve_full_tracker(conversation_id)
    
    return rasa.shared.core.trackers.get_trackers_for_conversation_sessions(tracker)
```

The function `get_trackers_for_conversation_sessions()` splits a full tracker at `SessionStarted` events [rasa/shared/core/trackers.py:1182-1233]().

Sources: rasa/core/processor.py:432-451, rasa/shared/core/trackers.py:1182-1233

## Configuration and Integration

### Endpoint Configuration

TrackerStore and LockStore are configured via `endpoints.yml`:

```yaml
# endpoints.yml
tracker_store:
  type: redis
  url: ${REDIS_HOST}
  port: 6379
  db: 0
  password: ${REDIS_PASSWORD}
  key_prefix: "rasa_prod"
  record_exp: 86400  # 24 hours

lock_store:
  type: redis
  url: ${REDIS_HOST}
  port: 6379
  db: 1
  password: ${REDIS_PASSWORD}
  key_prefix: "lock"

event_broker:
  type: kafka
  url: ${KAFKA_BROKER}
  topic: rasa_events
  partition_by_sender: true
```

**Loading Configuration:**
```python
# From rasa/utils/endpoints.py and rasa/core/agent.py:195-243
async def load_agent(model_path: Optional[Text] = None, endpoints: Optional[AvailableEndpoints] = None) -> Agent:
    tracker_store = None
    lock_store = None
    
    if endpoints:
        broker = await EventBroker.create(endpoints.event_broker)
        tracker_store = TrackerStore.create(endpoints.tracker_store, event_broker=broker)
        lock_store = LockStore.create(endpoints.lock_store)
    
    agent = Agent(
        tracker_store=tracker_store,
        lock_store=lock_store,
        # ... other parameters
    )
    return agent
```

Sources: rasa/utils/endpoints.py, rasa/core/agent.py:195-243

### Factory Pattern

The `create()` static methods use a factory pattern to instantiate the correct store type:

```python
# From rasa/core/tracker_store.py:152-189
@staticmethod
def create(obj: Union[TrackerStore, EndpointConfig, None], domain: Optional[Domain] = None, event_broker: Optional[EventBroker] = None) -> TrackerStore:
    """Factory to create a tracker store"""
    if isinstance(obj, TrackerStore):
        return obj
    
    try:
        tracker_store = plugin_manager().hook.create_tracker_store(
            endpoint_config=obj,
            domain=domain,
            event_broker=event_broker,
        )
        
        if tracker_store:
            return tracker_store
        
        return create_tracker_store(obj, domain, event_broker)
    except (BotoCoreError, pymongo.errors.ConnectionFailure, sqlalchemy.exc.OperationalError) as error:
        raise ConnectionException("Cannot connect to tracker store.") from error
```

The `create_tracker_store()` function maps type strings to classes [rasa/core/tracker_store.py:1236-1334]().

Sources: rasa/core/tracker_store.py:152-189, rasa/core/tracker_store.py:1236-1334

### TrackerStore in Agent

The `Agent` class holds references to the tracker and lock stores:

```python
# From rasa/core/agent.py:286-351
class Agent:
    def __init__(
        self,
        domain: Optional[Union[Domain, Text]] = None,
        generator: Union[EndpointConfig, NaturalLanguageGenerator, None] = None,
        tracker_store: Optional[TrackerStore] = None,
        lock_store: Optional[LockStore] = None,
        action_endpoint: Optional[EndpointConfig] = None,
        fingerprint: Optional[Text] = None,
        model_server: Optional[EndpointConfig] = None,
        remote_storage: Optional[Text] = None,
        http_interpreter: Optional[RasaNLUHttpInterpreter] = None,
    ):
        # Use defaults if not provided
        self.tracker_store = tracker_store or InMemoryTrackerStore(domain)
        self.lock_store = lock_store or InMemoryLockStore()
        # ...
```

When a model is loaded, the `MessageProcessor` uses these stores [rasa/core/agent.py:381-401]().

Sources: rasa/core/agent.py:286-401

## Testing and Debugging

### Tracker Inspection

Retrieve tracker state via HTTP API:

```bash
# Get current tracker state
GET /conversations/{conversation_id}/tracker

# Get tracker up to a specific time
GET /conversations/{conversation_id}/tracker?until=1234567890

# Control event verbosity
GET /conversations/{conversation_id}/tracker?include_events=AFTER_RESTART
```

**Event Verbosity Levels:**
- `NONE`: No events included
- `APPLIED`: Only events that contribute to current state
- `AFTER_RESTART`: Events since last restart
- `ALL`: All events including reverted ones

Sources: rasa/server.py:715-740, rasa/shared/core/trackers.py:91-108

### Testing TrackerStores

**Unit Test Pattern:**
```python
# From tests/core/test_tracker_stores.py:65-77
async def get_or_create_tracker_store(store: TrackerStore) -> None:
    slot_key = "location"
    slot_val = "Easter Island"
    
    tracker = await store.get_or_create_tracker(DEFAULT_SENDER_ID)
    ev = SlotSet(slot_key, slot_val)
    tracker.update(ev)
    assert tracker.get_slot(slot_key) == slot_val
    
    await store.save(tracker)
    
    again = await store.get_or_create_tracker(DEFAULT_SENDER_ID)
    assert again.get_slot(slot_key) == slot_val
```

Sources: tests/core/test_tracker_stores.py:65-77

### Lock Store Testing

**Concurrency Test:**
```python
# From tests/core/test_lock_store.py:198-257
async def test_multiple_conversation_ids(lock_store: LockStore):
    """Test that locks for different conversations don't interfere"""
    conversation_ids = [f"conversation {i}" for i in range(10)]
    
    # Issue tickets for all conversations
    for conversation_id in conversation_ids:
        assert lock_store.issue_ticket(conversation_id) == 0
    
    # All should be unlocked for ticket 0
    for conversation_id in conversation_ids:
        async with lock_store.lock(conversation_id):
            # Do work
            pass
```

Sources: tests/core/test_lock_store.py:198-257

## Performance Considerations

### Event History Limits

Control memory usage by limiting stored events:

```python
# From rasa/core/tracker_store.py:191-213
async def get_or_create_tracker(self, sender_id: Text, max_event_history: Optional[int] = None, append_action_listen: bool = True) -> DialogueStateTracker:
    self.max_event_history = max_event_history
    
    tracker = await self.retrieve(sender_id)
    if tracker is None:
        tracker = await self.create_tracker(sender_id, append_action_listen=append_action_listen)
    
    return tracker
```

The `max_event_history` parameter limits the deque size in `DialogueStateTracker` [rasa/shared/core/trackers.py:131-159]().

### Redis Connection Pooling

RedisTrackerStore uses connection pooling for efficiency:

```python
# From rasa/core/tracker_store.py:447-486
def __init__(self, domain: Domain, host: Text = "localhost", port: int = 6379, db: int = 0, username: Optional[Text] = None, password: Optional[Text] = None, **kwargs):
    import redis
    
    self.red = redis.StrictRedis(
        host=host,
        port=port,
        db=db,
        username=username,
        password=password,
        decode_responses=True
    )
```

### SQL Query Optimization

SQLTrackerStore uses indexed queries:

```python
# Index on sender_id for fast lookups
# From rasa/core/tracker_store.py:739-781
class SQLEvent(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("idx_events_sender_id", "sender_id"),
        {"schema": POSTGRESQL_SCHEMA}
    )
```

Sources: rasa/core/tracker_store.py:447-486, rasa/core/tracker_store.py:739-781

## Common Patterns

### Custom TrackerStore Implementation

To implement a custom tracker store:

1. Inherit from `TrackerStore` and a serialization mixin
2. Implement required async methods: `save()`, `retrieve()`, `keys()`
3. Optionally override `retrieve_full_tracker()` for session support

```python
from rasa.core.tracker_store import TrackerStore, SerializedTrackerAsText

class CustomTrackerStore(TrackerStore, SerializedTrackerAsText):
    def __init__(self, domain: Domain, **kwargs):
        super().__init__(domain, **kwargs)
        # Initialize your storage backend
    
    async def save(self, tracker: DialogueStateTracker) -> None:
        await self.stream_events(tracker)  # Stream to event broker
        serialised = self.serialise_tracker(tracker)
        # Save to your backend
    
    async def retrieve(self, sender_id: Text) -> Optional[DialogueStateTracker]:
        # Fetch from your backend
        # Deserialize using self.deserialise_tracker(sender_id, data)
        pass
    
    async def keys(self) -> Iterable[Text]:
        # Return all conversation IDs
        pass
```

Register via plugin system or pass directly to `Agent`.

Sources: rasa/core/tracker_store.py:131-370

### Tracker Modification

To programmatically modify trackers:

```python
# Via HTTP API
POST /conversations/{conversation_id}/tracker/events
Content-Type: application/json

[
  {"event": "slot", "name": "cuisine", "value": "italian"},
  {"event": "action", "name": "utter_ask_confirm"}
]

# Via code
async with lock_store.lock(conversation_id):
    tracker = await tracker_store.get_or_create_tracker(conversation_id)
    tracker.update(SlotSet("status", "premium"), domain)
    await tracker_store.save(tracker)
```

Sources: rasa/server.py:742-776

## Summary

Rasa's state management system is built on three core abstractions:

1. **DialogueStateTracker**: Event-sourced in-memory representation of conversation state
2. **TrackerStore**: Persistent storage with multiple backend implementations (Redis, SQL, Mongo, etc.)
3. **LockStore**: Ticket-based FIFO locking for concurrent access control

This architecture provides:
- **Reliability**: Event sourcing enables state reconstruction and debugging
- **Scalability**: Distributed locking and pluggable storage backends support multi-server deployments
- **Flexibility**: Abstract interfaces allow custom implementations
- **Observability**: Event streaming enables real-time analytics and auditing

The system handles session management, automatic state synchronization, and fault tolerance through the `FailSafeTrackerStore` wrapper.

Sources: rasa/core/tracker_store.py, rasa/core/lock_store.py, rasa/shared/core/trackers.py, rasa/core/processor.py, rasa/server.py

---

