<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 5 Database Integration · fetched 2026-11-12 -->

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/config.mongodb
- examples/main_mongodb.lua
- lualib/loader.lua
- lualib/skynet/db/mongo.lua
- lualib/skynet/db/mysql.lua
- lualib/skynet/db/redis.lua
- lualib/skynet/multicast.lua
- lualib/skynet/require.lua
- lualib/skynet/socketchannel.lua
- test/testmongodb.lua
- test/testpipeline.lua

</details>



This document covers the database integration capabilities in the Skynet framework, focusing on the client libraries for connecting to and interacting with different database systems. Skynet provides built-in support for MySQL, MongoDB, and Redis through dedicated client modules built on a common socket channel architecture.

## Overview

Skynet's database integration is built around a common pattern of network communication using the `socketchannel` module as the foundation. Each database client implements its specific protocol on top of this common layer, providing idiomatic Lua interfaces to the respective database systems.

### Supported Database Systems

```mermaid
graph TD
    A["Skynet Service"] --> B["Database Clients"]
    B --> C["skynet.db.mysql"]
    B --> D["skynet.db.mongo"]
    B --> E["skynet.db.redis"]
    
    C --> F["socketchannel"]
    D --> F
    E --> F
    
    F --> G["Network I/O"]
    
    C -.-> H1["MySQL Server"]
    D -.-> H2["MongoDB Server"]
    E -.-> H3["Redis Server"]
```

Sources: [lualib/skynet/db/mysql.lua](), [lualib/skynet/db/mongo.lua](), [lualib/skynet/db/redis.lua](), [lualib/skynet/socketchannel.lua]()

## Common Connection Layer

All database clients are built on top of the `socketchannel` module, which provides the following key features:

1. **Connection management** - including automatic reconnection
2. **Request/response handling** - correlation of requests with their responses
3. **Error handling** - clean error propagation from network level to application
4. **Channel pooling** - ability to manage multiple connections

### Connection Flow

```mermaid
sequenceDiagram
    participant Service as "Skynet Service"
    participant Client as "Database Client"
    participant Channel as "socketchannel"
    participant DB as "Database Server"
    
    Service->>Client: connect(config)
    Client->>Channel: channel.channel(config)
    Channel->>DB: Connect
    DB-->>Channel: Authentication Challenge
    Channel->>Client: Call auth function
    Client->>DB: Authentication Response
    DB-->>Client: Connection Established
    
    Service->>Client: query/execute/etc.
    Client->>Channel: request(data, callback)
    Channel->>DB: Send request
    DB-->>Channel: Send response
    Channel->>Client: Process with callback
    Client->>Service: Return result
```

Sources: [lualib/skynet/socketchannel.lua:26-57](), [lualib/skynet/socketchannel.lua:474-538]()

## MySQL Client

The MySQL client provides a comprehensive implementation of the MySQL client-server protocol, supporting features such as:

- Regular queries
- Prepared statements
- Transaction handling
- Field type conversion
- Multiple result sets

### Implementation Structure

```mermaid
graph TD
    A["mysql.connect()"] --> B["socketchannel.channel"]
    B --> C["mysql_login()"]

    D["query()"] --> E["_compose_query()"]
    E --> F["socketchannel:request()"]
    F --> G["_query_resp()"]
    
    H["prepare()"] --> I["_compose_stmt_prepare()"]
    I --> J["socketchannel:request()"]
    
    K["execute()"] --> L["_compose_stmt_execute()"]
    L --> M["socketchannel:request()"]
    
    N["read_result()"] --> O["_parse_result_set_header_packet()"]
    O --> P["_recv_field_packet()"]
    P --> Q["_parse_row_data_packet()"]
```

Sources: [lualib/skynet/db/mysql.lua:730-756](), [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:827-835](), [lualib/skynet/db/mysql.lua:1054-1068]()

### Usage Example

```lua
local mysql = require "skynet.db.mysql"
local db = mysql.connect({
    host = "127.0.0.1",
    port = 3306,
    database = "testdb",
    user = "username",
    password = "password"
})

-- Simple query
local res = db:query("SELECT * FROM users WHERE age > 18")
for _, row in ipairs(res) do
    print(row.id, row.name, row.age)
end

-- Prepared statement
local stmt = db:prepare("INSERT INTO users(name, age) VALUES(?, ?)")
db:execute(stmt, "Alice", 25)

-- Close statement and connection
db:stmt_close(stmt)
db:disconnect()
```

Sources: [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:827-835](), [lualib/skynet/db/mysql.lua:1054-1068]()

## MongoDB Client

The MongoDB client provides a document-oriented interface to MongoDB databases, with support for:

- CRUD operations (Create, Read, Update, Delete)
- Query filters and cursors
- Index management
- Aggregation pipeline
- Authentication

### Object Model

```mermaid
graph TD
    A["mongo.client()"] --> B["mongo_client"]
    B --> C["getDB()"]
    C --> D["mongo_db"]
    D --> E["getCollection()"]
    E --> F["mongo_collection"]
    
    F --> G1["insert()"]
    F --> G2["find()"]
    F --> G3["update()"]
    F --> G4["delete()"]
    F --> G5["aggregate()"]
    F --> G6["createIndex()"]
    
    G2 --> H["mongo_cursor"]
    H --> I1["sort()"]
    H --> I2["skip()"]
    H --> I3["limit()"]
    H --> I4["hasNext()"]
    H --> I5["next()"]
    
    G5 --> J["aggregate_cursor"]
```

Sources: [lualib/skynet/db/mongo.lua:135-164](), [lualib/skynet/db/mongo.lua:166-177](), [lualib/skynet/db/mongo.lua:339-347](), [lualib/skynet/db/mongo.lua:496-516]()

### Usage Example

```lua
local mongo = require "skynet.db.mongo"
local client = mongo.client({
    host = "127.0.0.1",
    port = 27017,
    username = "admin",
    password = "password",
    authdb = "admin"
})

local db = client:getDB("testdb")
local users = db.users

-- Insert document
users:insert({name = "Bob", age = 30, email = "bob@example.com"})

-- Find documents
local cursor = users:find({age = {["$gt"] = 20}})
while cursor:hasNext() do
    local doc = cursor:next()
    print(doc.name, doc.age, doc.email)
end

-- Update document
users:update({name = "Bob"}, {["$set"] = {age = 31}})

-- Create index
users:createIndex({name = 1}, {unique = true})

-- Aggregation
local pipeline = {
    {["$match"] = {age = {["$gt"] = 25}}},
    {["$group"] = {_id = "$name", count = {["$sum"] = 1}}}
}
local agg_cursor = users:aggregate(pipeline)
while agg_cursor:hasNext() do
    local result = agg_cursor:next()
    print(result._id, result.count)
end

client:disconnect()
```

Sources: [lualib/skynet/db/mongo.lua:351-378](), [lualib/skynet/db/mongo.lua:410-428](), [lualib/skynet/db/mongo.lua:468-477](), [lualib/skynet/db/mongo.lua:496-516](), [lualib/skynet/db/mongo.lua:698-726]()

## Redis Client

The Redis client provides a lightweight interface to Redis, supporting:

- All Redis commands via dynamic method generation
- Pipelining for batch operations
- Pub/Sub functionality
- Authentication and database selection

### Architecture

```mermaid
graph TD
    A["redis.connect()"] --> B["socketchannel.channel"]
    B --> C["redis_login()"]
    
    D["command table"] --> E["__index metatable"]
    E --> F["Dynamic command generation"]
    
    G["pipeline()"] --> H["compose_table()"]
    H --> I["socketchannel:request()"]
    
    J["redis.watch()"] --> K["Watch object"]
    K --> L1["subscribe()"]
    K --> L2["psubscribe()"]
    K --> L3["message()"]
```

Sources: [lualib/skynet/db/redis.lua:170-181](), [lualib/skynet/db/redis.lua:183-196](), [lualib/skynet/db/redis.lua:225-253](), [lualib/skynet/db/redis.lua:281-297]()

### Usage Example

```lua
local redis = require "skynet.db.redis"
local db = redis.connect({
    host = "127.0.0.1",
    port = 6379,
    auth = "password",
    db = 0
})

-- Basic operations
db:set("key", "value")
local value = db:get("key")
print(value)

-- Hash operations
db:hmset("user:1", "name", "Charlie", "age", "35")
local user = db:hgetall("user:1")
for i = 1, #user, 2 do
    print(user[i], user[i+1])
end

-- Pipeline for batch operations
local results = db:pipeline({
    {"set", "batch:1", "value1"},
    {"set", "batch:2", "value2"},
    {"get", "batch:1"},
    {"get", "batch:2"}
})

-- Pub/Sub
local watch = redis.watch({
    host = "127.0.0.1",
    port = 6379
})
watch:subscribe("channel")
-- In another coroutine:
local message, channel = watch:message()
print(channel, message)

db:disconnect()
```

Sources: [lualib/skynet/db/redis.lua:170-181](), [lualib/skynet/db/redis.lua:183-196](), [lualib/skynet/db/redis.lua:225-253](), [lualib/skynet/db/redis.lua:281-297](), [test/testpipeline.lua:16-68]()

## Database Request/Response Flow

The following diagram illustrates the common pattern of how database requests and responses are processed in Skynet:

```mermaid
flowchart TD
    A["Service Code"] --> B["Database Client\n(mysql/mongo/redis)"]
    B --> C["Create Request\n(Serialize Data)"]
    C --> D["socketchannel:request()"]
    D --> E["Send to Database Server"]
    E --> F["Receive Response"]
    F --> G["Parse Response\n(Deserialize Data)"]
    G --> H["Convert to Lua Data"]
    H --> I["Return to Service"]
```

Sources: [lualib/skynet/socketchannel.lua:510-538](), [lualib/skynet/db/mysql.lua:614-695](), [lualib/skynet/db/mongo.lua:76-84](), [lualib/skynet/db/redis.lua:47-69]()

## Best Practices

### Connection Management

1. **Connection Pooling**: For high-throughput services, maintain a pool of database connections.
2. **Lazy Connection**: Connections are established when needed; use the `connect()` method when ready.
3. **Connection Cleanup**: Always disconnect when connections are no longer needed:
   ```lua
   db:disconnect()  -- for all clients
   ```

### Error Handling

All database clients provide error information in different ways:

**MySQL**:
```lua
local res, err, errno, sqlstate = db:query("SELECT * FROM invalid_table")
if not res then
    -- Handle error
    print("Error:", err, "errno:", errno, "sqlstate:", sqlstate)
end
```

**MongoDB**:
```lua
local ok, err, ret = collection:safe_insert({duplicate_key = value})
if not ok then
    -- Handle error
    print("Error:", err)
end
```

**Redis**:
```lua
local ok, err = db:get("key")
if not ok then
    -- Handle error
    print("Error:", err)
end
```

### Performance Optimization

1. **Use Prepared Statements** for MySQL to reduce parsing overhead.
2. **Batch Operations** improve performance significantly:
   - MongoDB: `batch_insert()`, `batch_update()`
   - Redis: `pipeline()`
3. **Index Optimization** for database queries.

### Security Considerations

1. **Authentication** for all database connections.
2. **SQL Injection Prevention** using MySQL prepared statements or the `quote_sql_str()` function:
   ```lua
   local safe_value = mysql.quote_sql_str(user_input)
   ```
3. **Validate Input** before using it in queries.

## Implementation Details

### Socket Channel Core

The socket channel module provides a reliable way to communicate with database servers. It manages:

1. Socket connections with auto-reconnect
2. Request serialization and response deserialization
3. Error handling and propagation
4. Request/response correlation

All database clients use this module as their foundation, simplifying their implementation and providing consistent behavior.

Sources: [lualib/skynet/socketchannel.lua]()

### Request Pipeline Management

The socket channel module handles concurrent requests efficiently by:

1. Maintaining a request queue
2. Dispatching responses to appropriate handlers
3. Managing timeouts and errors
4. Supporting both session-based and order-based responses

This makes it particularly suitable for high-throughput database operations.

Sources: [lualib/skynet/socketchannel.lua:139-173](), [lualib/skynet/socketchannel.lua:194-236]()

### Database-Specific Protocol Implementations

Each database client implements its specific wire protocol:

- **MySQL**: Binary protocol with packet sequencing
- **MongoDB**: BSON document format for data exchange
- **Redis**: Simple string-based protocol

These protocol implementations handle the complexities of communicating with their respective database systems while presenting a clean, Lua-friendly API to Skynet services.

Sources: [lualib/skynet/db/mysql.lua:78-86](), [lualib/skynet/db/mongo.lua:76-84](), [lualib/skynet/db/redis.lua:22-69]()

---

