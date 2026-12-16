<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · extra page Plan Stores · fetched 2026-11-25 -->

# Plan Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_ai_harness/planning/__init__.py](pydantic_ai_harness/planning/__init__.py)
- [pydantic_ai_harness/planning/_events.py](pydantic_ai_harness/planning/_events.py)
- [pydantic_ai_harness/planning/_postgres.py](pydantic_ai_harness/planning/_postgres.py)
- [pydantic_ai_harness/planning/_redis.py](pydantic_ai_harness/planning/_redis.py)
- [pydantic_ai_harness/planning/_store.py](pydantic_ai_harness/planning/_store.py)
- [pydantic_ai_harness/planning/_toolset.py](pydantic_ai_harness/planning/_toolset.py)
- [tests/planning/test_postgres.py](tests/planning/test_postgres.py)
- [tests/planning/test_redis.py](tests/planning/test_redis.py)
- [tests/planning/test_stores.py](tests/planning/test_stores.py)

</details>



This page details the `PlanStore` protocol and its various implementations within the `pydantic-ai-harness` codebase. These stores are responsible for persisting the ordered list of plan steps used by the `Planning` capability. We will cover the `InMemoryPlanStore`, `SqlitePlanStore`, `PostgresPlanStore`, and `RedisPlanStore`, along with the `store_resolver` mechanism for per-session persistence and the associated test suites.

## The `PlanStore` Protocol

The `PlanStore` protocol defines the asynchronous CRUD (Create, Read, Update, Delete) interface for managing `PlanItem` objects, which represent individual steps in a plan. Any backend wishing to integrate with the `Planning` capability must implement this protocol.

```python
@runtime_checkable
class PlanStore(Protocol):
    """Async CRUD interface over an ordered list of plan steps.

    Bring your own backend by implementing these six methods; the toolset and
    capability depend only on this protocol.
    """

    async def get_items(self) -> list[PlanItem]:
        """Return every step in insertion order, as detached copies."""
        ...  # pragma: no cover

    async def set_items(self, items: list[PlanItem]) -> None:
        """Replace the whole list with `items`."""
        ...  # pragma: no cover

    async def get_item(self, item_id: str) -> PlanItem | None:
        """Return the step with `item_id`, or `None`."""
        ...  # pragma: no cover

    async def add_item(self, item: PlanItem) -> PlanItem:
        """Append `item` and return it."""
        ...  # pragma: no cover

    async def update_item(
        self,
        item_id: str,
        *,
        content: str | None = None,
        status: TaskStatus | None = None,
        active_form: str | None = None,
        parent_id: str | None = None,
        depends_on: list[str] | None = None,
    ) -> PlanItem | None:
        """Apply the non-`None` fields to `item_id`; return the updated step or `None`."""
        ...  # pragma: no cover

    async def remove_item(self, item_id: str) -> bool:
        """Delete `item_id`; return whether it existed."""
        ...  # pragma: no cover
```
The protocol emphasizes that `get_items()` should return detached copies of `PlanItem` objects to prevent accidental mutation of the store's internal state [pydantic_ai_harness/planning/_store.py:51-58](). The `set_items()` method is designed for atomic replacement of the entire plan [pydantic_ai_harness/planning/_store.py:61-70](). The `add_item()` method enforces uniqueness of `item_id` within a store to prevent shadowing issues [pydantic_ai_harness/planning/_store.py:77-84]().

Sources:
- [pydantic_ai_harness/planning/_store.py:44-102]()

### Event Emission

The `PlanStore` implementations can optionally emit `PlanEvent`s through a `PlanEventEmitter` for compatibility with older callback-based systems [pydantic_ai_harness/planning/_store.py:29-40](). However, this mechanism is deprecated in favor of subscribing to typed `CapabilityEvent` subclasses emitted directly by the `Planning` capability's tools [pydantic_ai_harness/planning/_events.py:3-6]().

The `_store.py` module contains helper functions for emitting these deprecated events:
- `emit_created(emitter, item)`: Emits a `PlanEventType.created` event [pydantic_ai_harness/planning/_store.py:138-142]().
- `emit_deleted(emitter, item)`: Emits a `PlanEventType.deleted` event [pydantic_ai_harness/planning/_store.py:145-149]().
- `emit_mutation(emitter, updated, previous)`: Emits `PlanEventType.updated`, and potentially `PlanEventType.status_changed` and `PlanEventType.completed` if the status has changed [pydantic_ai_harness/planning/_store.py:152-169]().

Sources:
- [pydantic_ai_harness/planning/_store.py:29-40]()
- [pydantic_ai_harness/planning/_store.py:138-142]()
- [pydantic_ai_harness/planning/_store.py:145-149]()
- [pydantic_ai_harness/planning/_store.py:152-169]()
- [pydantic_ai_harness/planning/_events.py:3-6]()

## `InMemoryPlanStore`

The `InMemoryPlanStore` is the default implementation, storing plan items in process memory. It's suitable for ephemeral plans that do not require persistence across application restarts.

```python
class InMemoryPlanStore:
    """In-memory plan storage.

    The default store, matching planning's original ephemeral behaviour.
    """

    def __init__(self, event_emitter: PlanEventEmitter | None = None) -> None:
        warn_event_emitter(event_emitter)
        self._items: list[PlanItem] = []
        self._emitter = event_emitter

    async def get_items(self) -> list[PlanItem]:
        return [_snapshot(item) for item in self._items]

    async def set_items(self, items: list[PlanItem]) -> None:
        self._items = list(items)

    async def get_item(self, item_id: str) -> PlanItem | None:
        return next((_snapshot(item) for item in self._items if item.id == item_id), None)

    async def add_item(self, item: PlanItem) -> PlanItem:
        if any(existing.id == item.id for existing in self._items):
            raise ValueError(f'A step with id {item.id!r} is already in this plan.')
        self._items.append(item)
        await emit_created(self._emitter, item)
        return item

    async def update_item(
        self,
        item_id: str,
        *,
        content: str | None = None,
        status: TaskStatus | None = None,
        active_form: str | None = None,
        parent_id: str | None = None,
        depends_on: list[str] | None = None,
    ) -> PlanItem | None:
        for item in self._items:
            if item.id == item_id:
                previous = item.model_copy() if self._emitter is not None else None
                apply_updates(
                    item,
                    content=content,
                    status=status,
                    active_form=active_form,
                    parent_id=parent_id,
                    depends_on=depends_on,
                )
                await emit_mutation(self._emitter, item, previous)
                return _snapshot(item)
        return None

    async def remove_item(self, item_id: str) -> bool:
        for index, item in enumerate(self._items):
            if item.id == item_id:
                removed = self._items.pop(index)
                await emit_deleted(self._emitter, removed)
                return True
        return False
```
The `InMemoryPlanStore` maintains a simple list `_items` to hold `PlanItem` objects [pydantic_ai_harness/planning/_store.py:171-176](). All operations directly manipulate this list. The `_snapshot` helper function is used to return detached copies of `PlanItem` objects, adhering to the `PlanStore` protocol's requirement [pydantic_ai_harness/planning/_store.py:133-136]().

Sources:
- [pydantic_ai_harness/planning/_store.py:133-136]()
- [pydantic_ai_harness/planning/_store.py:171-176]()

## `SqlitePlanStore`

The `SqlitePlanStore` persists plan items to a local SQLite database file. This provides basic persistence across application restarts.

```python
class SqlitePlanStore:
    """SQLite plan storage.

    Persists plan steps to a local SQLite file.
    """

    def __init__(
        self,
        database: str | Path,
        *,
        table: str = 'plan_items',
        event_emitter: PlanEventEmitter | None = None,
    ) -> None:
        warn_event_emitter(event_emitter)
        validate_table_name(table)
        self._database = str(database)
        self._table = table
        self._emitter = event_emitter
        self._local = threading.local()  # type: ignore[var-annotated]

    def _connection(self) -> sqlite3.Connection:
        if not hasattr(self._local, 'connection'):
            self._local.connection = sqlite3.connect(self._database)
            self._local.connection.row_factory = sqlite3.Row
            self._local.connection.execute(
                f'CREATE TABLE IF NOT EXISTS {self._table} ('
                'seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE, '
                'content TEXT, status TEXT, active_form TEXT, parent_id TEXT, depends_on TEXT)'
            )
            self._local.connection.commit()
        return self._local.connection

    def _row_to_item(self, row: sqlite3.Row) -> PlanItem:
        return PlanItem(
            id=row['id'],
            content=row['content'],
            status=TaskStatus(row['status']),
            active_form=row['active_form'],
            parent_id=row['parent_id'],
            depends_on=json.loads(row['depends_on']),
        )

    async def get_items(self) -> list[PlanItem]:
        def _get() -> list[PlanItem]:
            cursor = self._connection().execute(f'SELECT * FROM {self._table} ORDER BY seq')
            return [self._row_to_item(row) for row in cursor.fetchall()]

        return await anyio.to_thread.run_sync(_get)

    async def set_items(self, items: list[PlanItem]) -> None:
        def _set() -> None:
            conn = self._connection()
            with conn:
                conn.execute(f'DELETE FROM {self._table}')
                for item in items:
                    conn.execute(
                        f'INSERT INTO {self._table} (id, content, status, active_form, parent_id, depends_on) '
                        'VALUES (?, ?, ?, ?, ?, ?)',
                        (
                            item.id,
                            item.content,
                            item.status.value,
                            item.active_form,
                            item.parent_id,
                            json.dumps(item.depends_on),
                        ),
                    )

        await anyio.to_thread.run_sync(_set)

    async def get_item(self, item_id: str) -> PlanItem | None:
        def _get() -> PlanItem | None:
            cursor = self._connection().execute(f'SELECT * FROM {self._table} WHERE id = ?', (item_id,))
            row = cursor.fetchone()
            return self._row_to_item(row) if row else None

        return await anyio.to_thread.run_sync(_get)

    async def add_item(self, item: PlanItem) -> PlanItem:
        def _add() -> PlanItem:
            conn = self._connection()
            try:
                with conn:
                    conn.execute(
                        f'INSERT INTO {self._table} (id, content, status, active_form, parent_id, depends_on) '
                        'VALUES (?, ?, ?, ?, ?, ?)',
                        (
                            item.id,
                            item.content,
                            item.status.value,
                            item.active_form,
                            item.parent_id,
                            json.dumps(item.depends_on),
                        ),
                    )
            except sqlite3.IntegrityError as e:
                if 'UNIQUE constraint failed: plan_items.id' in str(e):
                    raise ValueError(f'A step with id {item.id!r} is already in this plan.') from e
                raise
            return item

        added_item = await anyio.to_thread.run_sync(_add)
        await emit_created(self._emitter, added_item)
        return added_item

    async def update_item(
        self,
        item_id: str,
        *,
        content: str | None = None,
        status: TaskStatus | None = None,
        active_form: str | None = None,
        parent_id: str | None = None,
        depends_on: list[str] | None = None,
    ) -> PlanItem | None:
        def _update() -> PlanItem | None:
            conn = self._connection()
            cursor = conn.execute(f'SELECT * FROM {self._table} WHERE id = ?', (item_id,))
            row = cursor.fetchone()
            if not row:
                return None
            item = self._row_to_item(row)
            previous = item.model_copy() if self._emitter is not None else None
            apply_updates(
                item,
                content=content,
                status=status,
                active_form=active_form,
                parent_id=parent_id,
                depends_on=depends_on,
            )
            with conn:
                conn.execute(
                    f'UPDATE {self._table} SET content = ?, status = ?, active_form = ?, parent_id = ?, depends_on = ? '
                    'WHERE id = ?',
                    (
                        item.content,
                        item.status.value,
                        item.active_form,
                        item.parent_id,
                        json.dumps(item.depends_on),
                        item_id,
                    ),
                )
            anyio.to_thread.run_sync(lambda: emit_mutation(self._emitter, item, previous))
            return item

        return await anyio.to_thread.run_sync(_update)

    async def remove_item(self, item_id: str) -> bool:
        def _remove() -> bool:
            conn = self._connection()
            cursor = conn.execute(f'SELECT * FROM {self._table} WHERE id = ?', (item_id,))
            row = cursor.fetchone()
            if not row:
                return False
            removed = self._row_to_item(row)
            with conn:
                conn.execute(f'DELETE FROM {self._table} WHERE id = ?', (item_id,))
            anyio.to_thread.run_sync(lambda: emit_deleted(self._emitter, removed))
            return True

        return await anyio.to_thread.run_sync(_remove)
```
The `SqlitePlanStore` uses `sqlite3` for database interactions. Since `sqlite3` is a synchronous library, all database operations are wrapped in `anyio.to_thread.run_sync()` to execute them in a separate thread, preventing blocking of the main event loop [pydantic_ai_harness/planning/_store.py:260-262](). It uses `threading.local()` to ensure each thread gets its own database connection [pydantic_ai_harness/planning/_store.py:200-201](). The `_connection()` method handles schema creation if the table does not exist [pydantic_ai_harness/planning/_store.py:203-213]().

Sources:
- [pydantic_ai_harness/planning/_store.py:200-201]()
- [pydantic_ai_harness/planning/_store.py:203-213]()
- [pydantic_ai_harness/planning/_store.py:260-262]()

## `PostgresPlanStore`

The `PostgresPlanStore` provides persistence using a PostgreSQL database. It is designed to work with an `asyncpg`-compatible pool, but does not directly import `asyncpg` to avoid adding a direct database driver dependency to the harness [pydantic_ai_harness/planning/_postgres.py:3-6](). Instead, it relies on `PostgresPool` and `PostgresConnection` protocols.

```python
@runtime_checkable
class PostgresConnection(Protocol):
    """The acquired asyncpg-compatible connection surface used by the store."""

    def transaction(self) -> AbstractAsyncContextManager[object]:
        """Return an async transaction context manager."""
        ...  # pragma: no cover

    async def execute(self, query: str, *args: object) -> object:
        """Execute a statement and return its status string."""
        ...  # pragma: no cover

    async def fetchval(self, query: str, *args: object) -> object:
        """Return the first column of the first row."""
        ...  # pragma: no cover

    async def fetchrow(self, query: str, *args: object) -> Sequence[object] | None:
        """Return the first row, or `None`."""
        ...  # pragma: no cover

    async def fetch(self, query: str, *args: object) -> Sequence[Sequence[object]]:
        """Return all rows."""
        ...  # pragma: no cover


@runtime_checkable
class PostgresPool(Protocol):
    """The asyncpg-compatible pool surface used by `PostgresPlanStore`."""

    def acquire(self) -> AbstractAsyncContextManager[PostgresConnection]:
        """Acquire one connection for an operation or transaction."""
        ...  # pragma: no cover


class PostgresPlanStore:
    """PostgreSQL plan storage scoped to a `session` for multi-tenancy."""

    def __init__(
        self,
        pool: PostgresPool,
        *,
        session: str = 'default',
        table: str = 'plan_items',
        event_emitter: PlanEventEmitter | None = None,
    ) -> None:
        warn_event_emitter(event_emitter)
        validate_table_name(table)
        self._pool = pool
        self._session = session
        self._table = table
        self._emitter = event_emitter
        self._ready = False
        self._schema_lock = anyio.Lock()

    async def _ensure_schema(self) -> None:
        """Create the table once, serialised in-process and across processes."""
        if self._ready:
            return
        async with self._schema_lock:
            if self._ready:
                return
            async with self._pool.acquire() as connection, connection.transaction():
                await connection.fetchval('SELECT pg_advisory_xact_lock(hashtext($1))', self._table)
                await connection.execute(
                    f'CREATE TABLE IF NOT EXISTS {self._table} ('
                    'session TEXT NOT NULL, seq BIGINT NOT NULL, id TEXT NOT NULL, '
                    'content TEXT NOT NULL, status TEXT NOT NULL, active_form TEXT NOT NULL, '
                    'parent_id TEXT, depends_on TEXT NOT NULL, PRIMARY KEY (session, id))'
                )
            self._ready = True
```
The `PostgresPlanStore` uses a `PostgresPool` to acquire connections [pydantic_ai_harness/planning/_postgres.py:76-77](). It supports multi-tenancy by scoping plans to a `session` [pydantic_ai_harness/planning/_postgres.py:79](). The `_ensure_schema()` method creates the necessary table, using an advisory lock to prevent race conditions during concurrent schema creation [pydantic_ai_harness/planning/_postgres.py:93-113](). The `set_items()` operation is atomic, running within a single transaction [pydantic_ai_harness/planning/_postgres.py:135-142](). Granular operations like `add_item`, `update_item`, and `remove_item` are not wrapped in shared transactions, meaning concurrent writers on the same session can race [pydantic_ai_harness/planning/_postgres.py:67-71]().

Sources:
- [pydantic_ai_harness/planning/_postgres.py:3-6]()
- [pydantic_ai_harness/planning/_postgres.py:30-63]()
- [pydantic_ai_harness/planning/_postgres.py:67-71]()
- [pydantic_ai_harness/planning/_postgres.py:76-77]()
- [pydantic_ai_harness/planning/_postgres.py:79]()
- [pydantic_ai_harness/planning/_postgres.py:93-113]()
- [pydantic_ai_harness/planning/_postgres.py:135-142]()

## `RedisPlanStore`

The `RedisPlanStore` utilizes Redis for plan persistence. Similar to the PostgreSQL store, it avoids a direct Redis driver dependency by relying on a `RedisClient` protocol.

```python
@runtime_checkable
class RedisClient(Protocol):
    """The redis.asyncio-compatible client surface used by `RedisPlanStore`."""

    async def get(self, key: str) -> object:
        """Return the value at `key`, or `None`."""
        ...  # pragma: no cover

    async def set(self, key: str, value: str, *, ex: int | None = None) -> object:
        """Set `key` to `value`, optionally expiring it after `ex` seconds."""
        ...  # pragma: no cover


class RedisPlanStore:
    """Redis plan storage scoped to a `session` for multi-tenancy."""

    def __init__(
        self,
        client: RedisClient,
        *,
        session: str = 'default',
        key_prefix: str = 'plan',
        expire_seconds: int | None = None,
        event_emitter: PlanEventEmitter | None = None,
    ) -> None:
        warn_event_emitter(event_emitter)
        self._client = client
        self._session = session
        self._key_prefix = key_prefix
        self._expire_seconds = expire_seconds
        self._emitter = event_emitter

    @property
    def _key(self) -> str:
        # The `{session}` hash-tag keeps this key on a single Redis Cluster slot.
        return f'{self._key_prefix}:{{{self._session}}}'

    async def _load(self) -> list[PlanItem]:
        raw = await self._client.get(self._key)
        if raw is None:
            return []
        text = raw.decode() if isinstance(raw, (bytes, bytearray)) else str(raw)
        return [PlanItem.model_validate(entry) for entry in json.loads(text)]

    async def _save(self, items: list[PlanItem]) -> None:
        payload = json.dumps([item.model_dump(mode='json') for item in items])
        await self._client.set(self._key, payload, ex=self._expire_seconds)

    async def get_items(self) -> list[PlanItem]:
        """Return every step for this session in insertion order, as detached objects."""
        return await self._load()

    async def set_items(self, items: list[PlanItem]) -> None:
        """Replace the whole list for this session with `items`."""
        await self._save(list(items))

    async def get_item(self, item_id: str) -> PlanItem | None:
        """Return the step with `item_id` for this session, or `None`."""
        return next((item for item in await self._load() if item.id == item_id), None)

    async def add_item(self, item: PlanItem) -> PlanItem:
        """Append `item` for this session and return it."""
        items = await self._load()
        if any(existing.id == item.id for existing in items):
            raise ValueError(f'A step with id {item.id!r} is already in this plan.')
        items.append(item)
        await self._save(items)
        await emit_created(self._emitter, item)
        return item

    async def update_item(
        self,
        item_id: str,
        *,
        content: str | None = None,
        status: TaskStatus | None = None,
        active_form: str | None = None,
        parent_id: str | None = None,
        depends_on: list[str] | None = None,
    ) -> PlanItem | None:
        """Apply the non-`None` fields to `item_id`; return the updated step or `None`."""
        items = await self._load()
        for item in items:
            if item.id == item_id:
                previous = item.model_copy() if self._emitter is not None else None
                apply_updates(
                    item,
                    content=content,
                    status=status,
                    active_form=active_form,
                    parent_id=parent_id,
                    depends_on=depends_on,
                )
                await self._save(items)
                await emit_mutation(self._emitter, item, previous)
                return item
        return None

    async def remove_item(self, item_id: str) -> bool:
        """Delete `item_id` for this session; return whether it existed."""
        items = await self._load()
        for index, item in enumerate(items):
            if item.id == item_id:
                removed = items.pop(index)
                await self._save(items)
                await emit_deleted(self._emitter, removed)
                return True
        return False
```
The `RedisPlanStore` stores the entire plan for a session as a single JSON document under a unique key in Redis [pydantic_ai_harness/planning/_redis.py:9-10](). The `_key` property uses a hash-tag `{session}` to ensure the key resides on a single Redis Cluster slot for multi-tenancy [pydantic_ai_harness/planning/_redis.py:70-72](). `set_items()` is atomic as it performs a single `SET` operation [pydantic_ai_harness/planning/_redis.py:10](). However, granular operations like `add_item`, `update_item`, and `remove_item` are read-modify-write operations, making them susceptible to race conditions if multiple tasks concurrently modify the same session's plan [pydantic_ai_harness/planning/_redis.py:10-13](). The store also supports `expire_seconds` to set a TTL for plan keys [pydantic_ai_harness/planning/_redis.py:50-51]().

Sources:
- [pydantic_ai_harness/planning/_redis.py:9-10]()
- [pydantic_ai_harness/planning/_redis.py:10-13]()
- [pydantic_ai_harness/planning/_redis.py:33-43]()
- [pydantic_ai_harness/planning/_redis.py:50-51]()
- [pydantic_ai_harness/planning/_redis.py:70-72]()

## Plan Store Architecture

The following diagram illustrates the relationships between the `PlanStore` protocol and its various implementations, as well as the interaction with the `Planning` capability and its event system.

```mermaid
graph TD
    subgraph "Planning Capability"
        PlanningCapability[Planning Capability]
        PlanningToolset[PlanningToolset]
        PlanItem[PlanItem]
        TaskStatus[TaskStatus]
    end

    subgraph "Plan Stores"
        PlanStoreProtocol["PlanStore (Protocol)"]
        InMemoryPlanStore[InMemoryPlanStore]
        SqlitePlanStore[SqlitePlanStore]
        PostgresPlanStore[PostgresPlanStore]
        RedisPlanStore[RedisPlanStore]
    end

    subgraph "Event System"
        PlanEventEmitter[PlanEventEmitter (Deprecated)]
        PlanEvent[PlanEvent]
        CapabilityEvent[CapabilityEvent (Typed Events)]
    end

    PlanningCapability --> PlanningToolset
    PlanningToolset --> PlanStoreProtocol
    PlanStoreProtocol <|-- InMemoryPlanStore
    PlanStoreProtocol <|-- SqlitePlanStore
    PlanStoreProtocol <|-- PostgresPlanStore
    PlanStoreProtocol <|-- RedisPlanStore

    InMemoryPlanStore -- "Stores" --> PlanItem
    SqlitePlanStore -- "Stores" --> PlanItem
    PostgresPlanStore -- "Stores" --> PlanItem
    RedisPlanStore -- "Stores" --> PlanItem

    InMemoryPlanStore -- "Emits (Deprecated)" --> PlanEventEmitter
    SqlitePlanStore -- "Emits (Deprecated)" --> PlanEventEmitter
    PostgresPlanStore -- "Emits (Deprecated)" --> PlanEventEmitter
    RedisPlanStore -- "Emits (Deprecated)" --> PlanEventEmitter

    PlanEventEmitter -- "Dispatches" --> PlanEvent
    PlanningToolset -- "Emits (Recommended)" --> CapabilityEvent

    PostgresPlanStore -- "Uses" --> PostgresPool[PostgresPool (Protocol)]
    PostgresPool -- "Acquires" --> PostgresConnection[PostgresConnection (Protocol)]

    RedisPlanStore -- "Uses" --> RedisClient[RedisClient (Protocol)]

    style PlanStoreProtocol fill:#f9f,stroke:#333,stroke-width:2px
    style PlanningCapability fill:#ccf,stroke:#333,stroke-width:2px
    style PlanningToolset fill:#ccf,stroke:#333,stroke-width:2px
    style PlanEventEmitter fill:#fcc,stroke:#333,stroke-width:2px
    style CapabilityEvent fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Plan Store Architecture
Sources:
- [pydantic_ai_harness/planning/_store.py:44-102]()
- [pydantic_ai_harness/planning/_store.py:171-176]()
- [pydantic_ai_harness/planning/_postgres.py:30-63]()
- [pydantic_ai_harness/planning/_redis.py:33-43]()
- [pydantic_ai_harness/planning/_events.py:3-6]()

## Store Resolver for Per-Session Persistence

The `Planning` capability itself is responsible for managing the `PlanStore` instance. While not explicitly shown as a separate class, the capability's constructor typically takes a `PlanStore` instance. This allows for flexible configuration of the persistence backend. For per-session persistence, a common pattern is to instantiate a new `PlanStore` (e.g., `SqlitePlanStore` with a unique database file or `RedisPlanStore` with a session-specific key) for each session or run.

The `Planning` capability's `__init__` method accepts a `store` argument, which is an instance of `PlanStore` [pydantic_ai_harness/planning/_capability.py:100-101](). This allows the user to provide a pre-configured store.

```python
class Planning(Capability[PlanningToolset]):
    """Model-owned task planning with a cache-safe live reminder.

    The model maintains an ordered list of steps, each with a content string and a
    status (pending, in_progress, completed, cancelled, blocked). It uses the
    `write_plan` tool to replace the whole list, or granular tools to add, update,
    and remove steps. The plan is rendered into the prompt as a compact checklist.

    The plan is isolated per-run, so a new `Planning` instance is created for each
    run. The `store` argument allows you to configure the persistence backend.
    """

    def __init__(
        self,
        *,
        store: PlanStore | None = None,
        # ... other parameters ...
    ) -> None:
        # ...
        self._store = store or InMemoryPlanStore()
        # ...
```
This snippet from the `Planning` capability's `__init__` method shows that if no `store` is provided, it defaults to `InMemoryPlanStore()` [pydantic_ai_harness/planning/_capability.py:100-101](). This allows for easy switching between persistence mechanisms by simply passing a different `PlanStore` implementation.

Sources:
- [pydantic_ai_harness/planning/_capability.py:100-101]()

## Store Test Suites

The `pydantic-ai-harness` codebase includes comprehensive test suites for the `PlanStore` implementations to ensure their correctness and adherence to the `PlanStore` protocol.

### `test_stores.py`

This file contains tests for `InMemoryPlanStore` and `SqlitePlanStore`. It uses a `store_factory` fixture to parameterize tests across both implementations [tests/planning/test_stores.py:36-41]().

```python
@pytest.fixture(params=['memory', 'sqlite'])
def store_factory(request: pytest.FixtureRequest, tmp_path: Path) -> StoreFactory:
    if request.param == 'memory':
        return lambda emitter: InMemoryPlanStore(event_emitter=emitter)
    database = str(tmp_path / 'plan.db')
    return lambda emitter: SqlitePlanStore(database, event_emitter=emitter)
```
The `TestCrudAcrossBackends` class verifies basic CRUD operations, ensuring that `set_items` preserves order, `add_item` appends, `update_item` modifies fields correctly, and `remove_item` deletes as expected [tests/planning/test_stores.py:48-134](). A crucial test, `test_public_plan_items_do_not_alias_store_state`, confirms that `PlanItem` objects returned by `get_items` and `get_item` are detached copies, preventing external mutations from affecting the store's internal state [tests/planning/test_stores.py:103-134]().

The `TestEvents` class specifically tests the deprecated `PlanEventEmitter` functionality, verifying that the correct events (`created`, `updated`, `status_changed`, `completed`, `deleted`) are emitted in response to store operations [tests/planning/test_stores.py:137-163]().

Sources:
- [tests/planning/test_stores.py:36-41]()
- [tests/planning/test_stores.py:48-134]()
- [tests/planning/test_stores.py:103-134]()
- [tests/planning/test_stores.py:137-163]()

### `test_postgres.py`

This file tests the `PostgresPlanStore` using an in-memory `FakeConnection` and `FakePool` that mimic the `asyncpg` interface [tests/planning/test_postgres.py:37-144]().

```python
class FakeConnection:
    """A tiny asyncpg-compatible connection backed by an in-memory row list."""
    # ... implementation ...

class FakePool:
    # ... implementation ...
```
The `TestPostgresStore` class includes tests for CRUD operations, schema creation (`test_schema_created_once` and `test_schema_created_once_under_concurrency`), and session isolation [tests/planning/test_postgres.py:158-189](). The schema creation tests are particularly important, verifying that the `CREATE TABLE IF NOT EXISTS` statement is executed only once, even under concurrent access, by leveraging the advisory lock mechanism [tests/planning/test_postgres.py:173-189]().

Sources:
- [tests/planning/test_postgres.py:37-144]()
- [tests/planning/test_postgres.py:158-189]()
- [tests/planning/test_postgres.py:173-189]()

### `test_redis.py`

This file tests the `RedisPlanStore` using an in-memory `FakeRedis` client that implements the `RedisClient` protocol [tests/planning/test_redis.py:28-49]().

```python
class FakeRedis:
    """A tiny redis.asyncio-compatible client backed by an in-memory dict."""
    # ... implementation ...
```
The `TestRedisStore` class verifies CRUD operations, handling of duplicate IDs, atomic `set_items` behavior, and the correct propagation of `expire_seconds` [tests/planning/test_redis.py:62-115](). It also includes tests for session and key prefix isolation, ensuring that different sessions or prefixes do not interfere with each other's plans [tests/planning/test_redis.py:123-129](). Event emission is also tested for the Redis store [tests/planning/test_redis.py:131-143]().

Sources:
- [tests/planning/test_redis.py:28-49]()
- [tests/planning/test_redis.py:62-115]()
- [tests/planning/test_redis.py:123-129]()
- [tests/planning/test_redis.py:131-143]()

## Data Flow and Key Functions

The following diagram illustrates the data flow when a `PlanningToolset` interacts with a `PlanStore` implementation.

```mermaid
sequenceDiagram
    participant Agent as "Agent (LLM)"
    participant PlanningToolset as "PlanningToolset"
    participant PlanStoreProtocol as "PlanStore (Protocol)"
    participant ConcreteStore as "Concrete PlanStore (e.g., SqlitePlanStore)"
    participant Database as "Database (e.g., SQLite, PostgreSQL, Redis)"

    Agent->>PlanningToolset: Calls tool (e.g., write_plan, add_task)
    PlanningToolset->>PlanStoreProtocol: Calls async method (e.g., set_items, add_item)
    PlanStoreProtocol->>ConcreteStore: Method call
    ConcreteStore->>Database: Performs database operation (e.g., INSERT, UPDATE, DELETE, SELECT)
    Database-->>ConcreteStore: Returns result
    ConcreteStore-->>PlanningToolset: Returns PlanItem(s) or status
    PlanningToolset-->>Agent: Returns tool output

    alt Deprecated Event Emission
        ConcreteStore->>PlanEventEmitter: Emits PlanEvent (e.g., created, updated)
        PlanEventEmitter->>Application: Dispatches callbacks
    end

    alt Recommended Event Emission
        PlanningToolset->>Application: Emits CapabilityEvent (e.g., PlanCreatedEvent)
    end
```
Title: Plan Store Data Flow
Sources:
- [pydantic_ai_harness/planning/_toolset.py:8-9]()
- [pydantic_ai_harness/planning/_store.py:44-102]()
- [pydantic_ai_harness/planning/_events.py:3-6]()

---

