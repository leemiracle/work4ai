<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 8 Configuration & Settings · fetched 2026-11-12 -->

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/config/settings/base.py
- backend/config/settings/development.py
- backend/core/services/jianying_draft_service.py

</details>



This page documents the configuration system for the AI Story platform, including Django settings, environment variables, Redis database allocation, and deployment configuration. The platform uses a hierarchical settings structure with base configuration and environment-specific overrides.

For detailed information about Django settings structure and installed apps, see [Django Settings Structure](#8.1). For Redis database allocation strategy, see [Redis Database Allocation](#8.2).

---

## Configuration Hierarchy

The AI Story platform uses Django's standard settings module pattern with a hierarchical configuration structure. Settings are organized into base configuration shared across all environments and environment-specific overrides.

```mermaid
graph TB
    subgraph "Configuration Layers"
        EnvVars["Environment Variables<br/>DJANGO_SECRET_KEY<br/>REDIS_HOST<br/>REDIS_PORT"]
        
        BaseSettings["base.py<br/>backend/config/settings/base.py<br/>Core Django Config<br/>Installed Apps<br/>Middleware<br/>REST Framework<br/>Celery<br/>Redis (5 DBs)"]
        
        DevSettings["development.py<br/>DEBUG=True<br/>CORS_ALLOW_ALL_ORIGINS=True<br/>CELERY_ALWAYS_EAGER=True<br/>JIANYING_DRAFT_FOLDER"]
        
        ProdSettings["production.py<br/>(Not shown in codebase)<br/>DEBUG=False<br/>Strict CORS<br/>Production DB"]
    end
    
    EnvVars -->|"os.getenv()"| BaseSettings
    BaseSettings -->|"from .base import *"| DevSettings
    BaseSettings -->|"from .base import *"| ProdSettings
    
    subgraph "Runtime Access"
        DjangoSettings["django.conf.settings<br/>Runtime Configuration Object"]
        DevSettings --> DjangoSettings
        ProdSettings --> DjangoSettings
    end
    
    subgraph "Code Usage Examples"
        JianyingService["JianyingDraftGenerator<br/>getattr(settings, 'JIANYING_DRAFT_FOLDER')"]
        StorageAccess["File Storage<br/>Path(settings.STORAGE_ROOT) / 'video'"]
        
        DjangoSettings --> JianyingService
        DjangoSettings --> StorageAccess
    end
```

**Sources:** [backend/config/settings/base.py:1-195](), [backend/config/settings/development.py:1-37](), [backend/core/services/jianying_draft_service.py:45-53]()

---

## Environment Variables

The platform reads configuration from environment variables to support containerized deployments and maintain separation between code and configuration.

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `DJANGO_SECRET_KEY` | Django cryptographic signing key | `'django-insecure-dev-key-change-in-production'` | [base.py:14]() |
| `REDIS_HOST` | Redis server hostname | `'localhost'` | [base.py:131]() |
| `REDIS_PORT` | Redis server port | `6379` | [base.py:132]() |
| `REDIS_PUBSUB_URL` | Redis Pub/Sub connection URL | `redis://localhost:6379/2` | [base.py:144]() |

Environment variables are accessed using `os.getenv()` with sensible defaults for development environments. Production deployments should set these via container orchestration, systemd environment files, or secret management systems.

**Sources:** [backend/config/settings/base.py:14](), [backend/config/settings/base.py:131-144]()

---

## Django Base Configuration

The base settings module defines core Django configuration shared across all environments.

### Installed Apps

The platform uses a modular app structure with clear separation between Django core, third-party packages, and local applications:

```python
# From base.py:19-43
INSTALLED_APPS = [
    # Django Core Apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-Party Apps
    'rest_framework',              # REST API framework
    'rest_framework_simplejwt',    # JWT authentication
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',                 # CORS handling
    'django_celery_beat',          # Periodic task scheduling
    'channels',                    # WebSocket support
    
    # Local Apps
    'apps.projects',   # Project management
    'apps.prompts',    # Prompt templates
    'apps.models',     # AI model providers
    'apps.content',    # Content generation
    'apps.users',      # User management
    'apps.mock_api',   # Mock API system
]
```

**Sources:** [backend/config/settings/base.py:18-43]()

### Middleware Stack

The middleware stack includes CORS support and Django defaults:

```mermaid
graph TD
    Request["HTTP Request"]
    
    Request --> M1["SecurityMiddleware"]
    M1 --> M2["CorsMiddleware<br/>corsheaders"]
    M2 --> M3["SessionMiddleware"]
    M3 --> M4["CommonMiddleware"]
    M4 --> M5["CsrfViewMiddleware"]
    M5 --> M6["AuthenticationMiddleware"]
    M6 --> M7["MessagesMiddleware"]
    M7 --> M8["XFrameOptionsMiddleware"]
    
    M8 --> View["Django View"]
```

**Sources:** [backend/config/settings/base.py:45-54]()

---

## Redis Configuration Strategy

The platform uses Redis for multiple purposes, with careful separation into five distinct databases to prevent cross-contamination between subsystems. This separation is critical for system reliability and debuggability.

```mermaid
graph TB
    subgraph "Redis Server"
        RedisServer["Redis Instance<br/>localhost:6379"]
        
        DB0["Database 0<br/>CELERY_BROKER_URL<br/>Task Queue<br/>Broker Messages"]
        DB1["Database 1<br/>CELERY_RESULT_BACKEND<br/>Task Results<br/>Task State"]
        DB2["Database 2<br/>REDIS_PUBSUB_URL<br/>Pub/Sub<br/>Real-time Events"]
        DB3["Database 3<br/>CHANNEL_LAYERS<br/>Django Channels<br/>WebSocket State"]
        DB4["Database 4<br/>CACHES['default']<br/>Django Cache<br/>Session Data"]
        
        RedisServer --> DB0
        RedisServer --> DB1
        RedisServer --> DB2
        RedisServer --> DB3
        RedisServer --> DB4
    end
    
    subgraph "Clients"
        CeleryWorker["Celery Worker<br/>Reads tasks from DB0<br/>Writes results to DB1"]
        DjangoAPI["Django API<br/>Publishes to DB2<br/>Uses cache DB4"]
        ChannelsLayer["Channels Layer<br/>WebSocket state in DB3"]
        
        CeleryWorker -->|"Broker"| DB0
        CeleryWorker -->|"Results"| DB1
        DjangoAPI -->|"Pub/Sub"| DB2
        ChannelsLayer -->|"WebSocket"| DB3
        DjangoAPI -->|"Cache"| DB4
    end
```

### Redis Configuration Details

| Database | Configuration Variable | Purpose | Usage Pattern |
|----------|------------------------|---------|---------------|
| **DB 0** | `CELERY_BROKER_URL` | Celery task queue | Tasks enqueued by Django, consumed by workers |
| **DB 1** | `CELERY_RESULT_BACKEND` | Celery result storage | Task results written by workers, read by Django |
| **DB 2** | `REDIS_PUBSUB_URL` | Pub/Sub messaging | Progress events published by workers, subscribed by consumers |
| **DB 3** | `CHANNEL_LAYERS['hosts']` | Django Channels | WebSocket connection state and message routing |
| **DB 4** | `CACHES['default']['LOCATION']` | Django caching | Session storage, view caching, general cache |

**Configuration mapping:**

```python
# From base.py:131-194
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

# Database 0: Celery Broker
CELERY_BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'

# Database 1: Celery Results
CELERY_RESULT_BACKEND = f'redis://{REDIS_HOST}:{REDIS_PORT}/1'

# Database 2: Pub/Sub
REDIS_PUBSUB_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/2'

# Database 3: Channels
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [f'redis://{REDIS_HOST}:{REDIS_PORT}/3'],
        },
    },
}

# Database 4: Django Cache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/4',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

**Sources:** [backend/config/settings/base.py:130-194]()

---

## Celery Task Queue Configuration

Celery handles asynchronous AI processing tasks. The configuration specifies the broker (task queue), result backend (task results), and serialization settings.

```mermaid
graph LR
    subgraph "Celery Configuration"
        BrokerConfig["CELERY_BROKER_URL<br/>redis://localhost:6379/0"]
        ResultConfig["CELERY_RESULT_BACKEND<br/>redis://localhost:6379/1"]
        SerializerConfig["CELERY_TASK_SERIALIZER<br/>json<br/>CELERY_ACCEPT_CONTENT<br/>['json']"]
        TimezoneConfig["CELERY_TIMEZONE<br/>Asia/Shanghai"]
    end
    
    subgraph "Celery Workers"
        Worker["celery -A config worker<br/>Consumes tasks<br/>Executes stage processors<br/>Stores results"]
    end
    
    BrokerConfig --> Worker
    ResultConfig --> Worker
    SerializerConfig --> Worker
    TimezoneConfig --> Worker
```

### Celery Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `CELERY_BROKER_URL` | `redis://localhost:6379/0` | Task queue broker |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/1` | Task result storage |
| `CELERY_ACCEPT_CONTENT` | `['json']` | Accepted content types |
| `CELERY_TASK_SERIALIZER` | `'json'` | Task serialization format |
| `CELERY_RESULT_SERIALIZER` | `'json'` | Result serialization format |
| `CELERY_TIMEZONE` | `'Asia/Shanghai'` | Task scheduling timezone |

### Development Mode

In development environments, Celery can run in eager mode to simplify debugging:

```python
# From development.py:6-7
CELERY_ALWAYS_EAGER = True
CELERY_TASK_ALWAYS_EAGER = True
```

When eager mode is enabled, tasks execute synchronously in the Django process instead of being queued to Celery workers. This is useful for debugging but should not be used in production.

**Sources:** [backend/config/settings/base.py:134-141](), [backend/config/settings/development.py:6-7]()

---

## REST Framework & Authentication

The platform uses Django REST Framework with JWT authentication for API security.

```mermaid
graph TB
    subgraph "REST Framework Configuration"
        AuthClasses["DEFAULT_AUTHENTICATION_CLASSES<br/>JWTAuthentication<br/>SessionAuthentication"]
        PermClasses["DEFAULT_PERMISSION_CLASSES<br/>IsAuthenticated"]
        Pagination["DEFAULT_PAGINATION_CLASS<br/>PageNumberPagination<br/>PAGE_SIZE: 20"]
        Renderer["DEFAULT_RENDERER_CLASSES<br/>JSONRenderer"]
    end
    
    subgraph "JWT Configuration"
        AccessToken["ACCESS_TOKEN_LIFETIME<br/>8 hours"]
        RefreshToken["REFRESH_TOKEN_LIFETIME<br/>7 days"]
        TokenRotation["ROTATE_REFRESH_TOKENS<br/>True<br/>BLACKLIST_AFTER_ROTATION<br/>True"]
        Algorithm["ALGORITHM: HS256<br/>SIGNING_KEY: SECRET_KEY"]
    end
    
    subgraph "API Request Flow"
        Request["API Request<br/>Authorization: Bearer <token>"]
        Request --> AuthClasses
        AuthClasses --> PermClasses
        PermClasses --> View["ViewSet Execution"]
        View --> Renderer
        Renderer --> Response["JSON Response<br/>Paginated"]
    end
```

### REST Framework Settings

```python
# From base.py:114-128
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}
```

All API endpoints require authentication by default. JWT tokens are obtained via the `/api/token/` endpoint and must be included in the `Authorization: Bearer <token>` header for subsequent requests.

### JWT Settings

```python
# From base.py:161-183
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=8),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    # ... additional JWT settings
}
```

Token rotation is enabled, meaning each refresh operation generates a new refresh token and blacklists the old one. This provides better security by limiting the window for token reuse.

**Sources:** [backend/config/settings/base.py:114-183]()

---

## File Storage Configuration

The platform uses three distinct storage locations for different types of files.

```mermaid
graph TB
    subgraph "Storage Paths"
        BaseDir["BASE_DIR<br/>backend/"]
        
        Static["STATIC_ROOT<br/>BASE_DIR / 'staticfiles'<br/>Collected static assets"]
        Media["MEDIA_ROOT<br/>BASE_DIR / 'media'<br/>User-uploaded files"]
        Storage["STORAGE_ROOT<br/>BASE_DIR.parent / 'storage'<br/>AI-generated content"]
    end
    
    subgraph "Storage Subdirectories"
        Storage --> ImageDir["storage/image/<br/>Generated images<br/>from text2image stage"]
        Storage --> VideoDir["storage/video/<br/>Generated videos<br/>from image2video stage"]
    end
    
    subgraph "URL Access"
        StaticURL["STATIC_URL<br/>'/static/'"]
        MediaURL["MEDIA_URL<br/>'/media/'"]
        StorageURL["STORAGE_URL<br/>'/storage/'"]
        
        Static -.->|"Mapped to"| StaticURL
        Media -.->|"Mapped to"| MediaURL
        Storage -.->|"Mapped to"| StorageURL
    end
    
    subgraph "Code Usage"
        JianyingPath["JianyingDraftGenerator<br/>Path(settings.STORAGE_ROOT) / 'video'<br/>Resolves video paths"]
        
        Storage --> JianyingPath
    end
```

### Storage Paths

| Setting | Path | Purpose | Example Usage |
|---------|------|---------|---------------|
| `STATIC_ROOT` | `backend/staticfiles/` | Collected static assets (CSS, JS, admin assets) | `collectstatic` command output |
| `MEDIA_ROOT` | `backend/media/` | User-uploaded files | Profile images, manual uploads |
| `STORAGE_ROOT` | `storage/` (project root) | AI-generated content | Images from Stable Diffusion, videos from Runway |

```python
# From base.py:99-109
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGE_URL = 'storage/'
STORAGE_ROOT = BASE_DIR.parent / 'storage'
```

The `STORAGE_ROOT` path is resolved relative to the project root (one level above `backend/`), creating a `storage/` directory at the repository root. This separation keeps generated content outside the Django application directory.

**Sources:** [backend/config/settings/base.py:99-109](), [backend/core/services/jianying_draft_service.py:329-334]()

---

## JianyingPro Draft Configuration

The JianyingPro integration requires configuration of the draft output folder path.

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvConfig["Environment<br/>Not typically set"]
        SettingsConfig["JIANYING_DRAFT_FOLDER<br/>development.py<br/>'D:\\JianyingPro Drafts'"]
        DefaultConfig["Default Path<br/>'~/Documents/JianyingPro Drafts'"]
    end
    
    subgraph "Resolution Logic"
        GetAttr["getattr(settings, 'JIANYING_DRAFT_FOLDER', default)"]
        
        EnvConfig -.->|"Priority 1 (if set)"| GetAttr
        SettingsConfig -->|"Priority 2"| GetAttr
        DefaultConfig -.->|"Priority 3"| GetAttr
    end
    
    subgraph "JianyingDraftGenerator"
        Init["__init__(draft_folder_path)<br/>If None, resolve from settings"]
        DraftFolder["DraftFolder(path)<br/>pyJianYingDraft library"]
        
        GetAttr --> Init
        Init --> DraftFolder
    end
    
    subgraph "Output"
        DraftPath["D:\\JianyingPro Drafts\\<project_name>\\<br/>draft_content.json<br/>draft_info.json<br/>draft_mate_info.json"]
        
        DraftFolder --> DraftPath
    end
```

### Configuration Resolution

The `JianyingDraftGenerator` class resolves the draft folder path using this priority order:

1. **Constructor argument**: If `draft_folder_path` is passed to `__init__()`
2. **Django setting**: `settings.JIANYING_DRAFT_FOLDER` if defined
3. **Default path**: `~/Documents/JianyingPro Drafts` (platform-standard location)

```python
# From jianying_draft_service.py:38-56
def __init__(self, draft_folder_path: str = None):
    if draft_folder_path:
        self.draft_folder_path = draft_folder_path
    else:
        # 从Django配置读取，如果没有则使用默认路径
        self.draft_folder_path = getattr(
            settings,
            'JIANYING_DRAFT_FOLDER',
            os.path.expanduser('~/Documents/JianyingPro Drafts')
        )
    
    # 确保目录存在
    os.makedirs(self.draft_folder_path, exist_ok=True)
    
    # 初始化草稿文件夹对象
    self.draft_folder = draft.DraftFolder(self.draft_folder_path)
```

### Development Configuration

The development environment defines a Windows-specific path:

```python
# From development.py:37
JIANYING_DRAFT_FOLDER = "D:\JianyingPro Drafts"
```

This overrides the default path for developers using Windows with JianyingPro installed in the standard location.

**Sources:** [backend/core/services/jianying_draft_service.py:38-61](), [backend/config/settings/development.py:37]()

---

## CORS Configuration

Cross-Origin Resource Sharing (CORS) is configured to allow frontend access from different origins.

### Development CORS

```python
# From development.py:12-13
DEBUG = True
CORS_ALLOW_ALL_ORIGINS = True
```

Development mode allows all origins for convenience during local development.

### Production CORS

```python
# From base.py:156-158
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = ["http://127.0.0.1:3000"]
```

Base configuration (used in production) restricts access to specific origins. Production deployments should update `CORS_ALLOWED_ORIGINS` to include the actual frontend domain.

**Sources:** [backend/config/settings/base.py:156-158](), [backend/config/settings/development.py:12-13]()

---

## Database Configuration

The platform uses SQLite for development simplicity, with support for PostgreSQL or other databases in production.

```mermaid
graph LR
    subgraph "Development Database"
        SQLite["SQLite Database<br/>db.sqlite3<br/>File: backend/db.sqlite3"]
    end
    
    subgraph "Django Models"
        Models["Django ORM<br/>Project<br/>ProjectStage<br/>ModelProvider<br/>PromptTemplate<br/>GlobalVariable"]
        
        Models -->|"Read/Write"| SQLite
    end
    
    subgraph "Database Access Pattern"
        ViewSet["ViewSet API Endpoints<br/>ProjectViewSet.execute_stage"]
        CeleryTask["Celery Tasks<br/>StageProcessor.process"]
        
        ViewSet --> Models
        CeleryTask --> Models
    end
```

```python
# From base.py:77-83
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

Production environments should override this with PostgreSQL or MySQL:

```python
# Production example (not in codebase)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
```

**Sources:** [backend/config/settings/base.py:77-83]()

---

## Internationalization

The platform is configured for Chinese language and timezone.

```python
# From base.py:94-97
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True
```

| Setting | Value | Purpose |
|---------|-------|---------|
| `LANGUAGE_CODE` | `'zh-hans'` | Simplified Chinese interface |
| `TIME_ZONE` | `'Asia/Shanghai'` | China Standard Time (UTC+8) |
| `USE_I18N` | `True` | Enable internationalization |
| `USE_TZ` | `True` | Use timezone-aware datetimes |

**Sources:** [backend/config/settings/base.py:93-97]()

---

## Configuration Access Patterns

Code throughout the application accesses configuration using Django's settings object.

```mermaid
graph TB
    subgraph "Configuration Access"
        Import["from django.conf import settings"]
        
        Access1["settings.STORAGE_ROOT<br/>Direct attribute access"]
        Access2["getattr(settings, 'KEY', default)<br/>With fallback default"]
        Access3["os.getenv('ENV_VAR', default)<br/>Environment variable access"]
        
        Import --> Access1
        Import --> Access2
    end
    
    subgraph "Usage Examples"
        JianyingExample["JianyingDraftGenerator<br/>getattr(settings, 'JIANYING_DRAFT_FOLDER', default_path)"]
        StorageExample["video_path resolution<br/>Path(settings.STORAGE_ROOT) / 'video'"]
        RedisExample["Redis connection<br/>settings.REDIS_HOST + settings.REDIS_PORT"]
        
        Access2 --> JianyingExample
        Access1 --> StorageExample
        Access1 --> RedisExample
    end
```

### Common Access Patterns

**Direct access** (when setting is always defined):
```python
storage_root = settings.STORAGE_ROOT
video_dir = Path(storage_root) / 'video'
```

**With fallback** (when setting may not be defined):
```python
draft_folder = getattr(
    settings,
    'JIANYING_DRAFT_FOLDER',
    os.path.expanduser('~/Documents/JianyingPro Drafts')
)
```

**Environment variables** (at settings definition time):
```python
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
```

**Sources:** [backend/core/services/jianying_draft_service.py:45-53](), [backend/core/services/jianying_draft_service.py:329-334]()

---

## Summary

The AI Story platform uses a hierarchical configuration system built on Django settings with environment-specific overrides. Key architectural decisions include:

1. **Five-database Redis strategy** prevents subsystem interference
2. **Hierarchical settings** (`base.py` → `development.py`/`production.py`) separate shared and environment-specific configuration
3. **Environment variables** enable container deployment and secret management
4. **Three storage roots** (`STATIC_ROOT`, `MEDIA_ROOT`, `STORAGE_ROOT`) separate different types of files
5. **JWT authentication** with token rotation provides secure API access
6. **Eager Celery mode** simplifies development and debugging

Configuration is accessed via `django.conf.settings` throughout the codebase, with `getattr()` providing safe fallback defaults for optional settings.

**Sources:** [backend/config/settings/base.py:1-195](), [backend/config/settings/development.py:1-37]()

---

