<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 5 Database Integrations · fetched 2026-11-13 -->

# Database Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



This document covers Memori's database integration capabilities, including supported databases, connection methods, schema management, and configuration patterns. Memori's database-agnostic design allows it to work with your existing database infrastructure without requiring changes to your data layer.

For LLM provider integrations, see [LLM Integrations](#4). For framework integrations like LangChain and Pydantic AI, see [AI Framework Integrations](#6).

**Sources:** [README.md:182-198](), [docs/features/Databases.md:1-139]()

---

## Database Agnostic Architecture

Memori implements a three-layer abstraction system that provides compatibility with virtually any database infrastructure. The architecture separates connection management from storage logic, allowing the same codebase to work across SQL, NoSQL, and distributed databases.

### Storage Layer Architecture

```mermaid
graph TB
    subgraph Application["Application Layer"]
        APP["Your Application Code"]
        MEMORI["Memori(conn=factory)"]
    end
    
    subgraph ConnectionLayer["Connection Abstraction Layer"]
        FACTORY["Connection Factory<br/>Callable returning connection"]
        DBAPI["DB API 2.0<br/>psycopg, pymysql, sqlite3"]
        SQLALCHEMY["SQLAlchemy<br/>sessionmaker"]
        DJANGO["Django ORM<br/>connections"]
        MONGO["MongoDB<br/>get_db callable"]
    end
    
    subgraph StorageManager["Storage Manager"]
        BUILD["config.storage.build()<br/>Schema Creation"]
        PERSIST["Conversation Persistence"]
        RETRIEVE["Memory Retrieval"]
        MIGRATE["Automatic Migrations"]
    end
    
    subgraph Datastores["Database Systems"]
        POSTGRES["PostgreSQL/Neon/Supabase<br/>psycopg driver"]
        COCKROACH["CockroachDB<br/>PostgreSQL protocol"]
        MYSQL["MySQL/MariaDB<br/>pymysql driver"]
        SQLITE["SQLite<br/>sqlite3 driver"]
        MONGODB["MongoDB<br/>pymongo driver"]
        ORACLE["Oracle<br/>cx_Oracle/oracledb"]
    end
    
    APP --> MEMORI
    MEMORI --> FACTORY
    
    FACTORY --> DBAPI
    FACTORY --> SQLALCHEMY
    FACTORY --> DJANGO
    FACTORY --> MONGO
    
    DBAPI --> StorageManager
    SQLALCHEMY --> StorageManager
    DJANGO --> StorageManager
    MONGO --> StorageManager
    
    BUILD --> POSTGRES
    BUILD --> COCKROACH
    BUILD --> MYSQL
    BUILD --> SQLITE
    BUILD --> MONGODB
    BUILD --> ORACLE
    
    PERSIST --> POSTGRES
    PERSIST --> COCKROACH
    PERSIST --> MYSQL
    PERSIST --> SQLITE
    PERSIST --> MONGODB
    PERSIST --> ORACLE
    
    RETRIEVE --> POSTGRES
    RETRIEVE --> COCKROACH
    RETRIEVE --> MYSQL
    RETRIEVE --> SQLITE
    RETRIEVE --> MONGODB
    RETRIEVE --> ORACLE
```

The `conn` parameter passed to `Memori()` accepts a factory callable that returns database connections. This pattern enables connection pooling, lazy initialization, and compatibility with existing database infrastructure. The Storage Manager handles schema creation via `config.storage.build()` and manages all data persistence operations transparently.

**Sources:** [README.md:112-129](), [docs/features/Databases.md:3-10](), [docs/features/Architecture.md:64-73]()

---

## Supported Databases

Memori supports major SQL and NoSQL databases through driver-level and ORM-level integrations:

| Database | Connection Methods | Driver/Library | Notes |
|----------|-------------------|----------------|-------|
| **PostgreSQL** | DB API 2.0, SQLAlchemy, Django | `psycopg`, `psycopg2` | Full support including JSONB |
| **CockroachDB** | DB API 2.0, SQLAlchemy | `psycopg` | Distributed SQL, PostgreSQL-compatible |
| **MySQL** | DB API 2.0, SQLAlchemy, Django | `pymysql`, `MySQLdb` | Full support for MySQL 5.7+ |
| **MariaDB** | DB API 2.0, SQLAlchemy, Django | `pymysql`, `mysqlclient` | MySQL-compatible drivers |
| **SQLite** | DB API 2.0, SQLAlchemy, Django | `sqlite3` (built-in) | Embedded database, zero configuration |
| **MongoDB** | Direct PyMongo | `pymongo` | Document store with native support |
| **Neon** | DB API 2.0, SQLAlchemy | `psycopg` | Serverless PostgreSQL |
| **Supabase** | DB API 2.0, SQLAlchemy | `psycopg` | PostgreSQL with real-time features |
| **Oracle** | DB API 2.0 | `cx_Oracle`, `oracledb` | Enterprise database support |

**Sources:** [README.md:182-198](), [docs/features/Databases.md:11-24]()

---

## Connection Methods

Memori supports three primary connection patterns, each optimized for different use cases:

### Connection Method Comparison

| Method | Description | Use Case | Dependencies |
|--------|-------------|----------|--------------|
| **SQLAlchemy** | ORM with `sessionmaker` | Production apps with connection pooling | `sqlalchemy` |
| **DB API 2.0** | Direct database drivers (PEP 249) | Lightweight, minimal dependencies | Driver only (e.g., `psycopg`) |
| **Django ORM** | Native Django integration | Django applications | `django` |
| **MongoDB Direct** | PyMongo database callable | Document-oriented workflows | `pymongo` |

**Sources:** [README.md:182-186](), [docs/features/Databases.md:3-10]()

### SQLAlchemy Connection Pattern

SQLAlchemy is the recommended method for production applications. The `sessionmaker` pattern provides connection pooling and transaction management:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create engine with connection pool
engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,  # Verify connections before use
    pool_size=10,        # Connection pool size
    max_overflow=20      # Additional connections when pool full
)

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Pass factory to Memori
mem = Memori(conn=SessionLocal)
```

The `SessionLocal` callable creates new sessions on demand. Memori calls this factory internally whenever it needs a database connection, ensuring proper resource management.

**Sources:** [docs/features/Databases.md:27-38](), [docs/getting-started/Installation.md:12-22]()

### DB API 2.0 Connection Pattern

Direct driver connections provide minimal overhead for lightweight applications:

```python
from memori import Memori
import psycopg

def connection_factory():
    """Returns a new DB API 2.0 connection"""
    return psycopg.connect(
        "postgresql://user:password@host:5432/database"
    )

mem = Memori(conn=connection_factory)
```

This pattern works with any PEP 249-compliant driver including `psycopg`, `pymysql`, `MySQLdb`, `cx_Oracle`, `oracledb`, and `sqlite3`.

**Sources:** [README.md:184](), [docs/features/Databases.md:8]()

### Django ORM Connection Pattern

For Django applications, Memori integrates with Django's native connection management:

```python
from memori import Memori
from django.db import connection

def django_connection_factory():
    """Returns Django database connection"""
    return connection

mem = Memori(conn=django_connection_factory)
```

This leverages Django's built-in connection pooling and middleware integration.

**Sources:** [README.md:185](), [docs/features/Databases.md:9]()

### MongoDB Connection Pattern

MongoDB uses a callable that returns the database object directly:

```python
from memori import Memori
from pymongo import MongoClient

# Create MongoDB client
client = MongoClient("mongodb://host:27017/")

def get_db():
    """Returns MongoDB database object"""
    return client["memori"]

mem = Memori(conn=get_db)
```

Memori stores conversations and memories as MongoDB documents, leveraging BSON for flexible schema evolution.

**Sources:** [docs/features/Databases.md:72-84](), [docs/getting-started/Installation.md:56-68]()

---

## Connection Factory Pattern

The connection factory pattern is central to Memori's database abstraction. Understanding this pattern is essential for proper integration.

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "Memori(conn=factory)"
    participant Factory as "Connection Factory"
    participant Pool as "Connection Pool"
    participant DB as "Database"
    
    App->>Memori: Memori(conn=SessionLocal)
    Note over Memori: Store factory reference
    
    App->>Memori: client.chat.completions.create()
    Memori->>Factory: SessionLocal()
    Factory->>Pool: Get connection from pool
    Pool->>Factory: Return connection
    Factory->>Memori: Return session/connection
    
    Memori->>DB: Store conversation
    DB-->>Memori: Success
    
    Memori->>Pool: Return connection to pool
    Note over Pool: Connection available for reuse
    
    Memori-->>App: Return LLM response
```

The factory is invoked only when Memori needs database access. This lazy initialization pattern ensures efficient resource usage and allows connection pools to manage resources effectively.

**Sources:** [docs/features/Databases.md:102-116]()

### Factory Implementation Examples

**SQLAlchemy Factory:**
```python
# The sessionmaker IS the factory
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)  # Pass the sessionmaker directly
```

**DB API 2.0 Factory:**
```python
# Define a callable that returns connections
def get_connection():
    return psycopg.connect("postgresql://...")

mem = Memori(conn=get_connection)
```

**MongoDB Factory:**
```python
# Return the database object
def get_db():
    return mongo_client["database_name"]

mem = Memori(conn=get_db)
```

The factory pattern abstracts connection management from Memori's core logic, enabling it to work with any database system that can provide a connection via a callable.

**Sources:** [docs/features/Databases.md:104-127]()

---

## Schema Management

Memori automatically manages database schemas through the `config.storage.build()` method. This method creates all necessary tables, indexes, and constraints required for memory storage.

### Schema Building Process

```mermaid
graph LR
    subgraph Initialization["Schema Build Process"]
        BUILD["config.storage.build()"]
        DETECT["Detect Database Type"]
        SCHEMA["Create Schema Objects"]
        MIGRATE["Apply Migrations"]
    end
    
    subgraph Tables["Created Tables"]
        CONVERSATION["memori_conversation"]
        MESSAGE["memori_conversation_message"]
        ENTITY["memori_entity_fact"]
        PROCESS["memori_process_skill"]
        KNOWLEDGE["knowledge_graph"]
        EMBEDDINGS["Vector Embeddings"]
    end
    
    BUILD --> DETECT
    DETECT --> SCHEMA
    SCHEMA --> MIGRATE
    
    MIGRATE --> CONVERSATION
    MIGRATE --> MESSAGE
    MIGRATE --> ENTITY
    MIGRATE --> PROCESS
    MIGRATE --> KNOWLEDGE
    MIGRATE --> EMBEDDINGS
```

**Sources:** [README.md:112-118](), [docs/features/Databases.md:129-139]()

### Schema Build Command

The `build()` method should be executed once during application initialization or as part of CI/CD deployment:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql+psycopg://...")
SessionLocal = sessionmaker(bind=engine)

# Build schema (run once)
Memori(conn=SessionLocal).config.storage.build()

# Then use Memori normally
mem = Memori(conn=SessionLocal)
mem.attribution(entity_id="user_123", process_id="my_agent")
```

The `build()` method is idempotent - it can be called multiple times safely. It detects existing schema and only creates missing objects or applies necessary migrations.

**Sources:** [README.md:114-118](), [docs/features/Databases.md:132-136]()

### Automatic Migrations

Memori includes automatic schema migration capabilities. When you upgrade Memori versions, the next call to `build()` detects schema changes and applies necessary migrations:

```python
# After pip install --upgrade memori
Memori(conn=SessionLocal).config.storage.build()
```

This eliminates manual migration management and ensures schema consistency across Memori versions.

**Sources:** [README.md:60]()

---

## Database-Specific Configurations

Each database system has specific considerations for optimal Memori integration. This section provides detailed setup guidance for each supported database.

For detailed setup instructions for specific databases, see:
- [PostgreSQL and CockroachDB](#5.1)
- [MySQL and MariaDB](#5.2)
- [MongoDB](#5.3)
- [SQLite](#5.4)

For in-depth coverage of connection patterns across different ORM systems, see [Connection Methods](#5.5).

### PostgreSQL Configuration

PostgreSQL provides full-featured support including JSONB columns for flexible data storage. Use `psycopg` (version 3) for best performance:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,      # Test connections before use
    pool_size=10,            # Base connection pool size
    max_overflow=20,         # Additional connections when busy
    pool_recycle=3600,       # Recycle connections after 1 hour
    echo=False               # Set True for SQL debugging
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

**Connection String Format:**
- `postgresql+psycopg://user:password@host:5432/database`
- `postgresql+psycopg2://user:password@host:5432/database` (older driver)

**Sources:** [docs/features/Databases.md:40-54](), [docs/getting-started/Installation.md:24-38]()

### CockroachDB Configuration

CockroachDB is PostgreSQL-compatible and supports distributed deployments. Use the PostgreSQL connection string format:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# CockroachDB connection string
engine = create_engine(
    "postgresql+psycopg://user:password@cockroach-host:26257/database?sslmode=verify-full",
    pool_pre_ping=True,
    connect_args={
        "application_name": "memori",
    }
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

CockroachDB clusters can be provisioned through the Memori CLI. For CLI-based cluster management, see [CockroachDB Management](#8.2).

**Sources:** [docs/features/Databases.md:86-100](), [docs/getting-started/Installation.md:70-84](), [docs/Infrastructure.md:12-42]()

### MySQL/MariaDB Configuration

MySQL and MariaDB require the `pymysql` driver. Both databases are fully compatible:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={
        "charset": "utf8mb4",
    }
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

**Connection String Format:**
- `mysql+pymysql://user:password@host:3306/database`
- `mysql+mysqldb://user:password@host:3306/database` (alternative driver)

**Sources:** [docs/features/Databases.md:56-70](), [docs/getting-started/Installation.md:40-54]()

### SQLite Configuration

SQLite requires no external database server and stores data in a single file. Ideal for development, testing, and embedded applications:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# File-based database
engine = create_engine("sqlite:///memori.db")

# Or in-memory database (ephemeral)
# engine = create_engine("sqlite:///:memory:")

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

SQLite is bundled with Python (`sqlite3` module) and requires no additional dependencies when using DB API 2.0 connections.

**Sources:** [docs/features/Databases.md:27-38](), [docs/getting-started/Installation.md:10-22]()

### MongoDB Configuration

MongoDB uses a document-oriented approach. Collections are created automatically when first accessed:

```python
from memori import Memori
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://host:27017/")

# Define database factory
def get_db():
    return client["memori"]

mem = Memori(conn=get_db)
mem.config.storage.build()  # Creates collections and indexes
```

**Connection String Formats:**
- Standard: `mongodb://host:27017/`
- With auth: `mongodb://user:password@host:27017/`
- Replica set: `mongodb://host1:27017,host2:27017/?replicaSet=rs0`
- MongoDB Atlas: `mongodb+srv://user:password@cluster.mongodb.net/`

**Sources:** [docs/features/Databases.md:72-84](), [docs/getting-started/Installation.md:56-68]()

### Oracle Configuration

Oracle databases are supported through DB API 2.0 drivers (`cx_Oracle` or `oracledb`):

```python
from memori import Memori
import oracledb

def oracle_connection_factory():
    return oracledb.connect(
        user="memori_user",
        password="password",
        dsn="host:1521/SERVICE_NAME"
    )

mem = Memori(conn=oracle_connection_factory)
mem.config.storage.build()
```

**Sources:** [README.md:195](), [docs/features/Databases.md:23]()

---

## Connection Examples by Use Case

### Development with SQLite

Fastest setup for local development and testing:

```python
from memori import Memori
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup SQLite
engine = create_engine("sqlite:///dev.db")
Session = sessionmaker(bind=engine)

# Setup Memori
mem = Memori(conn=Session).openai.register(OpenAI())
mem.config.storage.build()
mem.attribution(entity_id="dev_user", process_id="test_agent")

# Use immediately
response = mem.openai.client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources:** [README.md:130-165](), [docs/getting-started/Installation.md:10-22]()

### Production with PostgreSQL

Production setup with connection pooling and error handling:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import os

# Production engine with robust settings
engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_pre_ping=True,        # Verify connections are alive
    pool_size=20,              # Larger pool for production
    max_overflow=40,           # Handle traffic spikes
    pool_recycle=1800,         # Recycle connections every 30 min
    echo=False,                # Disable SQL logging in production
)

SessionLocal = sessionmaker(bind=engine)

# Initialize once at application startup
mem = Memori(conn=SessionLocal)
mem.config.storage.build()

# Use throughout application
mem.attribution(entity_id=user_id, process_id="production_agent")
```

**Sources:** [docs/features/Databases.md:40-54]()

### Serverless with Neon

Serverless PostgreSQL with automatic scaling:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Neon connection string from environment
engine = create_engine(
    os.environ["NEON_DATABASE_URL"],
    pool_pre_ping=True,
    pool_size=5,               # Smaller pool for serverless
    max_overflow=10,
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

Neon provides serverless PostgreSQL with automatic scaling and branching capabilities. Connection strings follow PostgreSQL format.

**Sources:** [README.md:194](), [docs/features/Databases.md:19]()

### Distributed with CockroachDB

Distributed SQL with multi-region support:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# CockroachDB with TLS
engine = create_engine(
    "postgresql+psycopg://user:password@cluster.cockroachdb.cloud:26257/database?sslmode=verify-full",
    pool_pre_ping=True,
    connect_args={
        "application_name": "memori",
        "options": "-c timezone=utc"
    }
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

**Sources:** [docs/Infrastructure.md:12-26](), [docs/features/Databases.md:86-100]()

### Document Store with MongoDB

Document-oriented storage for flexible schemas:

```python
from memori import Memori
from pymongo import MongoClient

# MongoDB Atlas connection
client = MongoClient(
    "mongodb+srv://user:password@cluster.mongodb.net/",
    maxPoolSize=50,
    minPoolSize=10,
    serverSelectionTimeoutMS=5000,
)

def get_db():
    return client["memori_production"]

mem = Memori(conn=get_db)
mem.config.storage.build()
mem.attribution(entity_id="user_123", process_id="mongo_agent")
```

**Sources:** [docs/features/Databases.md:72-84]()

---

## Summary

Memori's database integration layer provides:

1. **Database Agnostic Design**: Works with SQL, NoSQL, and distributed databases through unified interface
2. **Three Abstraction Layers**: DB API 2.0, SQLAlchemy ORM, Django ORM, and MongoDB direct support
3. **Connection Factory Pattern**: Lazy initialization with proper resource management
4. **Automatic Schema Management**: `config.storage.build()` handles all schema creation and migrations
5. **Production Ready**: Connection pooling, retry logic, and error handling built-in

The factory pattern (`conn` parameter) is the key abstraction that enables this flexibility. By accepting any callable that returns a database connection, Memori integrates seamlessly with existing infrastructure.

**Sources:** [README.md:182-198](), [docs/features/Databases.md:1-139](), [docs/features/Architecture.md:64-73]()

---

