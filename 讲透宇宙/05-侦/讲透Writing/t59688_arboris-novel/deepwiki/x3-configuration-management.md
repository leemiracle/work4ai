<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Configuration Management · fetched 2026-11-12 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/core/config.py

</details>



## Purpose and Scope

This document explains the configuration management system in the Arboris backend, focusing on the `Settings` class and environment variable handling. It covers how configuration parameters are loaded, validated, normalized, and accessed throughout the application.

For information about deploying with specific configurations, see [Configuration Guide](#2.2). For database-specific configuration details, see [Database Configuration and Migration](#6.3).

**Sources:** [backend/app/core/config.py:1-262](), [backend/.env.example:1-50]()

---

## Configuration System Overview

The Arboris backend uses a centralized configuration management approach through the `Settings` class defined in `backend/app/core/config.py`. This class leverages Pydantic's `BaseSettings` to automatically load and validate environment variables from `.env` files or system environment.

**Configuration Loading Flow Diagram**

```mermaid
graph TD
    EnvFiles[".env files<br/>(new-backend/.env, .env, backend/.env)"]
    SystemEnv["System Environment Variables"]
    Settings["Settings class<br/>(pydantic_settings.BaseSettings)"]
    Validators["Pydantic Validators<br/>(_normalize_database_url,<br/>_normalize_db_provider, etc.)"]
    Properties["Computed Properties<br/>(sqlalchemy_database_uri,<br/>is_sqlite_backend,<br/>vector_store_enabled)"]
    LRUCache["@lru_cache decorator<br/>get_settings()"]
    SettingsInstance["settings singleton"]
    Application["FastAPI Application<br/>and Services"]
    
    EnvFiles --> Settings
    SystemEnv --> Settings
    Settings --> Validators
    Validators --> Properties
    Properties --> LRUCache
    LRUCache --> SettingsInstance
    SettingsInstance --> Application
```

**Sources:** [backend/app/core/config.py:1-11](), [backend/app/core/config.py:176-180](), [backend/app/core/config.py:255-261]()

---

## The Settings Class

The `Settings` class is defined in [backend/app/core/config.py:10-253]() and inherits from `pydantic_settings.BaseSettings`. It serves as the single source of truth for all application configuration.

**Settings Class Structure Diagram**

```mermaid
classDiagram
    class BaseSettings {
        <<pydantic_settings>>
    }
    
    class Settings {
        +str app_name
        +str environment
        +bool debug
        +str secret_key
        +str db_provider
        +Optional[str] database_url
        +Optional[str] openai_api_key
        +Optional[HttpUrl] openai_base_url
        +str openai_model_name
        +Optional[str] smtp_server
        +bool allow_registration
        +bool enable_linuxdo_login
        +model_config: SettingsConfigDict
        +_normalize_database_url()
        +_normalize_db_provider()
        +_normalize_embedding_provider()
        +_normalize_logging_level()
        +sqlalchemy_database_uri: str
        +is_sqlite_backend: bool
        +vector_store_enabled: bool
    }
    
    class SettingsConfigDict {
        +env_file: tuple
        +env_file_encoding: str
        +extra: str
    }
    
    BaseSettings <|-- Settings
    Settings --> SettingsConfigDict
```

**Sources:** [backend/app/core/config.py:10-253]()

---

## Configuration Categories

The `Settings` class organizes configuration parameters into logical categories, each documented inline with `Field` descriptors.

### Basic Application Settings

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `app_name` | N/A | `str` | `"AI Novel Generator API"` | FastAPI documentation title |
| `environment` | `ENVIRONMENT` | `str` | `"development"` | Current environment identifier |
| `debug` | `DEBUG` | `bool` | `True` | Debug mode toggle |
| `allow_registration` | `ALLOW_USER_REGISTRATION` | `bool` | `True` | User self-registration toggle |
| `logging_level` | `LOGGING_LEVEL` | `str` | `"INFO"` | Application log level |
| `enable_linuxdo_login` | `ENABLE_LINUXDO_LOGIN` | `bool` | `False` | Linux.do OAuth toggle |

**Sources:** [backend/app/core/config.py:14-31](), [backend/.env.example:1-6](), [backend/.env.example:39-41]()

### Security Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `secret_key` | `SECRET_KEY` | `str` | *Required* | JWT encryption key |
| `jwt_algorithm` | `JWT_ALGORITHM` | `str` | `"HS256"` | JWT algorithm |
| `access_token_expire_minutes` | `ACCESS_TOKEN_EXPIRE_MINUTES` | `int` | `10080` (7 days) | Token expiration time |

**Sources:** [backend/app/core/config.py:33-40](), [backend/.env.example:2](), [backend/.env.example:6]()

### Database Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `database_url` | `DATABASE_URL` | `Optional[str]` | `None` | Complete database connection string (overrides other DB settings) |
| `db_provider` | `DB_PROVIDER` | `str` | `"mysql"` | Database type: `mysql` or `sqlite` |
| `mysql_host` | `MYSQL_HOST` | `str` | `"localhost"` | MySQL hostname |
| `mysql_port` | `MYSQL_PORT` | `int` | `3306` | MySQL port |
| `mysql_user` | `MYSQL_USER` | `str` | `"root"` | MySQL username |
| `mysql_password` | `MYSQL_PASSWORD` | `str` | `""` | MySQL password |
| `mysql_database` | `MYSQL_DATABASE` | `str` | `"arboris"` | MySQL database name |

**Sources:** [backend/app/core/config.py:42-57](), [backend/.env.example:8-19]()

### Admin Initialization Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `admin_default_username` | `ADMIN_DEFAULT_USERNAME` | `str` | `"admin"` | Default admin username |
| `admin_default_password` | `ADMIN_DEFAULT_PASSWORD` | `str` | `"ChangeMe123!"` | Default admin password |
| `admin_default_email` | `ADMIN_DEFAULT_EMAIL` | `Optional[str]` | `None` | Default admin email |

**Sources:** [backend/app/core/config.py:59-62](), [backend/.env.example:21-24]()

### LLM Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `openai_api_key` | `OPENAI_API_KEY` | `Optional[str]` | `None` | Default LLM API key |
| `openai_base_url` | `OPENAI_API_BASE_URL` | `Optional[HttpUrl]` | `None` | LLM API base URL |
| `openai_model_name` | `OPENAI_MODEL_NAME` | `str` | `"gpt-4o-mini"` | Default LLM model name |
| `writer_chapter_versions` | `WRITER_CHAPTER_VERSION_COUNT` | `int` | `2` | Number of chapter versions to generate |
| `embedding_provider` | `EMBEDDING_PROVIDER` | `str` | `"openai"` | Embedding provider: `openai` or `ollama` |
| `embedding_base_url` | `EMBEDDING_BASE_URL` | `Optional[AnyUrl]` | `None` | Embedding model base URL |
| `embedding_api_key` | `EMBEDDING_API_KEY` | `Optional[str]` | `None` | Embedding API key |
| `embedding_model` | `EMBEDDING_MODEL` | `str` | `"text-embedding-3-large"` | Embedding model name |
| `embedding_model_vector_size` | `EMBEDDING_MODEL_VECTOR_SIZE` | `Optional[int]` | `None` | Embedding vector dimensions |
| `ollama_embedding_base_url` | `OLLAMA_EMBEDDING_BASE_URL` | `Optional[AnyUrl]` | `None` | Ollama service address |
| `ollama_embedding_model` | `OLLAMA_EMBEDDING_MODEL` | `str` | `"nomic-embed-text:latest"` | Ollama model name |
| `vector_db_url` | `VECTOR_DB_URL` | `Optional[str]` | `None` | LibSQL vector database URL |
| `vector_db_auth_token` | `VECTOR_DB_AUTH_TOKEN` | `Optional[str]` | `None` | LibSQL auth token |
| `vector_top_k_chunks` | `VECTOR_TOP_K_CHUNKS` | `int` | `5` | Number of plot chunks to retrieve |
| `vector_top_k_summaries` | `VECTOR_TOP_K_SUMMARIES` | `int` | `3` | Number of chapter summaries to retrieve |
| `vector_chunk_size` | `VECTOR_CHUNK_SIZE` | `int` | `480` | Target character count per chunk |
| `vector_chunk_overlap` | `VECTOR_CHUNK_OVERLAP` | `int` | `120` | Character overlap between chunks |

**Sources:** [backend/app/core/config.py:64-149](), [backend/.env.example:26-30]()

### Email Configuration

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `smtp_server` | `SMTP_SERVER` | `Optional[str]` | `None` | SMTP server address |
| `smtp_port` | `SMTP_PORT` | `int` | `587` | SMTP port |
| `smtp_username` | `SMTP_USERNAME` | `Optional[str]` | `None` | SMTP username |
| `smtp_password` | `SMTP_PASSWORD` | `Optional[str]` | `None` | SMTP password |
| `email_from` | `EMAIL_FROM` | `Optional[str]` | `None` | Email sender display name |

**Sources:** [backend/app/core/config.py:169-174](), [backend/.env.example:32-37]()

### OAuth Configuration (Linux.do)

| Field | Environment Variable | Type | Default | Description |
|-------|---------------------|------|---------|-------------|
| `linuxdo_client_id` | `LINUXDO_CLIENT_ID` | `Optional[str]` | `None` | OAuth client ID |
| `linuxdo_client_secret` | `LINUXDO_CLIENT_SECRET` | `Optional[str]` | `None` | OAuth client secret |
| `linuxdo_redirect_uri` | `LINUXDO_REDIRECT_URI` | `Optional[HttpUrl]` | `None` | OAuth redirect URI |
| `linuxdo_auth_url` | `LINUXDO_AUTH_URL` | `Optional[HttpUrl]` | `None` | OAuth authorization URL |
| `linuxdo_token_url` | `LINUXDO_TOKEN_URL` | `Optional[HttpUrl]` | `None` | OAuth token URL |
| `linuxdo_user_info_url` | `LINUXDO_USER_INFO_URL` | `Optional[HttpUrl]` | `None` | User info endpoint |

**Sources:** [backend/app/core/config.py:151-167](), [backend/.env.example:43-49]()

---

## Environment Variable Loading

The `Settings` class uses `SettingsConfigDict` to define how environment variables are loaded:

```mermaid
graph LR
    File1["new-backend/.env"]
    File2[".env"]
    File3["backend/.env"]
    SystemEnv["System Environment<br/>Variables"]
    SettingsConfigDict["model_config:<br/>SettingsConfigDict"]
    Settings["Settings Instance"]
    
    File1 --> SettingsConfigDict
    File2 --> SettingsConfigDict
    File3 --> SettingsConfigDict
    SystemEnv --> SettingsConfigDict
    SettingsConfigDict --> Settings
```

The configuration defined at [backend/app/core/config.py:176-180]():

```python
model_config = SettingsConfigDict(
    env_file=("new-backend/.env", ".env", "backend/.env"),
    env_file_encoding="utf-8",
    extra="ignore"
)
```

**Loading Priority:**
1. System environment variables (highest priority)
2. `.env` files in order: `new-backend/.env`, `.env`, `backend/.env`
3. Field defaults (lowest priority)

The `extra="ignore"` setting allows environment variables not defined in the `Settings` class to exist without causing validation errors.

**Sources:** [backend/app/core/config.py:176-180]()

---

## Validation and Normalization

The `Settings` class includes several Pydantic validators that normalize and validate configuration values during initialization.

**Validator Flow Diagram**

```mermaid
graph TD
    RawEnv["Raw Environment<br/>Variables"]
    PreValidators["Pre-Validators<br/>(pre=True)"]
    TypeConversion["Pydantic Type<br/>Conversion"]
    PostValidators["Post-Validators<br/>(pre=False)"]
    FinalSettings["Final Settings<br/>Instance"]
    
    RawEnv --> PreValidators
    PreValidators --> TypeConversion
    TypeConversion --> PostValidators
    PostValidators --> FinalSettings
    
    PreValidators -.-> NormalizeDB["_normalize_db_provider"]
    PreValidators -.-> NormalizeEmbed["_normalize_embedding_provider"]
    PreValidators -.-> NormalizeLog["_normalize_logging_level"]
    PostValidators -.-> NormalizeURL["_normalize_database_url"]
```

### Database URL Validator

The `_normalize_database_url` validator at [backend/app/core/config.py:182-185]() strips whitespace from the `DATABASE_URL` environment variable:

```python
@validator("database_url", pre=True, always=True)
def _normalize_database_url(cls, value: Optional[str]) -> Optional[str]:
    """当环境变量中提供 DATABASE_URL 时，原样返回，便于自定义。"""
    return value.strip() if isinstance(value, str) and value.strip() else value
```

### Database Provider Validator

The `_normalize_db_provider` validator at [backend/app/core/config.py:187-193]() ensures `DB_PROVIDER` is lowercase and valid:

```python
@validator("db_provider", pre=True)
def _normalize_db_provider(cls, value: Optional[str]) -> str:
    """统一数据库类型大小写，并限制为受支持的驱动。"""
    candidate = (value or "mysql").strip().lower()
    if candidate not in {"mysql", "sqlite"}:
        raise ValueError("DB_PROVIDER 仅支持 mysql 或 sqlite")
    return candidate
```

**Accepted values:** `"mysql"`, `"sqlite"` (case-insensitive)

### Embedding Provider Validator

The `_normalize_embedding_provider` validator at [backend/app/core/config.py:194-200]() validates the embedding provider:

```python
@validator("embedding_provider", pre=True)
def _normalize_embedding_provider(cls, value: Optional[str]) -> str:
    """限制嵌入模型提供方的取值范围。"""
    candidate = (value or "openai").strip().lower()
    if candidate not in {"openai", "ollama"}:
        raise ValueError("EMBEDDING_PROVIDER 仅支持 openai 或 ollama")
    return candidate
```

**Accepted values:** `"openai"`, `"ollama"` (case-insensitive)

### Logging Level Validator

The `_normalize_logging_level` validator at [backend/app/core/config.py:202-209]() ensures the logging level is uppercase and valid:

```python
@validator("logging_level", pre=True)
def _normalize_logging_level(cls, value: Optional[str]) -> str:
    """规范日志级别配置。"""
    candidate = (value or "INFO").strip().upper()
    valid_levels = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}
    if candidate not in valid_levels:
        raise ValueError("LOGGING_LEVEL 仅支持 CRITICAL/ERROR/WARNING/INFO/DEBUG/NOTSET")
    return candidate
```

**Accepted values:** `"CRITICAL"`, `"ERROR"`, `"WARNING"`, `"INFO"`, `"DEBUG"`, `"NOTSET"` (case-insensitive)

**Sources:** [backend/app/core/config.py:182-209]()

---

## Configuration Access Patterns

The recommended pattern for accessing configuration throughout the application uses the singleton instance created by the `get_settings()` function.

**Configuration Access Flow**

```mermaid
graph TD
    Module["Application Module<br/>(Router, Service, etc.)"]
    GetSettings["get_settings() function"]
    LRUCache["@lru_cache decorator"]
    SettingsInstance["Cached Settings Instance"]
    Property["Access config properties"]
    
    Module --> GetSettings
    GetSettings --> LRUCache
    LRUCache --> SettingsInstance
    SettingsInstance --> Property
```

### Singleton Pattern with LRU Cache

The `get_settings()` function at [backend/app/core/config.py:255-258]() uses `@lru_cache` to ensure the `Settings` instance is created only once:

```python
@lru_cache
def get_settings() -> Settings:
    """使用 LRU 缓存确保配置只初始化一次，减少 IO 与解析开销。"""
    return Settings()
```

A module-level `settings` variable is provided at [backend/app/core/config.py:261]():

```python
settings = get_settings()
```

### Usage Example

```python
from app.core.config import settings

# Access configuration directly
api_key = settings.openai_api_key
database_uri = settings.sqlalchemy_database_uri
is_debug = settings.debug
```

**Sources:** [backend/app/core/config.py:255-261]()

---

## Computed Properties

The `Settings` class provides several computed properties that derive values from the configured settings.

### sqlalchemy_database_uri Property

The `sqlalchemy_database_uri` property at [backend/app/core/config.py:211-242]() generates a SQLAlchemy-compatible connection string:

**Database URI Generation Logic**

```mermaid
graph TD
    Start["sqlalchemy_database_uri<br/>property"]
    CheckDatabaseURL{"database_url<br/>configured?"}
    NormalizeURL["Parse and normalize<br/>DATABASE_URL"]
    CheckProvider{"db_provider == 'sqlite'?"}
    BuildSQLite["Build SQLite URI:<br/>sqlite+aiosqlite:///storage/arboris.db"]
    BuildMySQL["Build MySQL URI:<br/>mysql+asyncmy://user:password@host:port/database"]
    EncodePassword["URL-encode password<br/>(quote_plus)"]
    Return["Return connection string"]
    
    Start --> CheckDatabaseURL
    CheckDatabaseURL -->|Yes| NormalizeURL
    CheckDatabaseURL -->|No| CheckProvider
    NormalizeURL --> Return
    CheckProvider -->|Yes| BuildSQLite
    CheckProvider -->|No| EncodePassword
    EncodePassword --> BuildMySQL
    BuildSQLite --> Return
    BuildMySQL --> Return
```

**Key behaviors:**
- If `database_url` is set, it is normalized and returned directly
- For SQLite: Uses absolute path `{project_root}/storage/arboris.db`
- For MySQL: Uses `asyncmy` driver and URL-encodes the password to handle special characters

**Sources:** [backend/app/core/config.py:211-242]()

### is_sqlite_backend Property

The `is_sqlite_backend` property at [backend/app/core/config.py:244-247]() determines if the current database is SQLite:

```python
@property
def is_sqlite_backend(self) -> bool:
    """辅助属性：判断当前连接串是否指向 SQLite，用于差异化初始化流程。"""
    return make_url(self.sqlalchemy_database_uri).get_backend_name() == "sqlite"
```

This property is used to conditionally execute SQLite-specific initialization logic.

**Sources:** [backend/app/core/config.py:244-247]()

### vector_store_enabled Property

The `vector_store_enabled` property at [backend/app/core/config.py:249-252]() checks if vector database is configured:

```python
@property
def vector_store_enabled(self) -> bool:
    """是否已经配置向量库，用于在业务逻辑中快速判断。"""
    return bool(self.vector_db_url)
```

This enables conditional feature activation based on vector database availability.

**Sources:** [backend/app/core/config.py:249-252]()

---

## Field Validation Aliases

Several configuration fields support multiple environment variable names using Pydantic's `validation_alias` with `AliasChoices`:

| Field | Primary Variable | Aliases |
|-------|-----------------|---------|
| `openai_base_url` | `OPENAI_API_BASE_URL` | `OPENAI_BASE_URL` |
| `writer_chapter_versions` | `WRITER_CHAPTER_VERSION_COUNT` | `WRITER_CHAPTER_VERSIONS` |
| `embedding_model` | `EMBEDDING_MODEL` | `VECTOR_EMBEDDING_MODEL` |

This provides backward compatibility with different naming conventions.

**Example from [backend/app/core/config.py:66-71]():**

```python
openai_base_url: Optional[HttpUrl] = Field(
    default=None,
    env="OPENAI_API_BASE_URL",
    validation_alias=AliasChoices("OPENAI_API_BASE_URL", "OPENAI_BASE_URL"),
    description="LLM API Base URL",
)
```

**Sources:** [backend/app/core/config.py:66-71](), [backend/app/core/config.py:73-78](), [backend/app/core/config.py:95-100]()

---

## Summary

The configuration management system in Arboris provides:

- **Centralized Configuration:** All settings in a single `Settings` class
- **Environment-based Loading:** Automatic loading from `.env` files and system environment
- **Type Safety:** Pydantic validation ensures type correctness
- **Normalization:** Automatic value normalization for consistency
- **Computed Properties:** Derived values like database URIs
- **Singleton Pattern:** LRU-cached settings instance for performance
- **Backward Compatibility:** Alias support for multiple environment variable names

The system supports multiple deployment scenarios including SQLite and MySQL databases, different LLM providers, optional vector search, and OAuth integration, all configurable through environment variables.

**Sources:** [backend/app/core/config.py:1-262](), [backend/.env.example:1-50]()

---

