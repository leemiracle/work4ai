<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 9 Development & Testing · fetched 2026-11-12 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/MOCK_API_GUIDE.md
- backend/test_mock_api.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document provides a comprehensive guide for developers working on the AI Story Platform codebase. It covers environment setup, testing strategies, mock API usage, and development workflows. 

For detailed information on specific topics, see:
- Mock API system architecture and design: [Mock API System](#6.3)
- Technical implementation of mock clients: [Mock Client Implementations](#6.4)
- Complete mock API usage examples: [Mock API Usage Guide](#9.1)
- Test suite documentation: [Testing Mock Clients](#9.2)
- Migration details: [Database Migrations](#9.3)
- Configuration settings: [Django Settings Structure](#8.1)

---

## Development Environment Setup

The AI Story Platform supports two development modes: Docker Compose for containerized development and local setup for direct development. Both approaches provide the same functionality, with Docker Compose offering faster initial setup.

### Docker Compose Setup

The platform uses Docker Compose to orchestrate all required services. The configuration is defined in [docker-compose.yml:1-100]().

**Starting Services:**

```bash
# Start all services in detached mode
docker-compose up -d

# Initialize database with migrations
docker-compose exec backend python manage.py migrate

# Create Django admin superuser
docker-compose exec backend python manage.py createsuperuser

# View service logs
docker-compose logs -f backend
docker-compose logs -f celery_worker
```

**Service URLs:**
| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Vue 2 SPA |
| Backend API | http://localhost:8000 | Django REST Framework |
| Django Admin | http://localhost:8000/admin | Admin interface |
| Redis | localhost:6379 | Databases 0-4 |

```mermaid
graph TB
    subgraph DockerComposeServices["docker-compose.yml Services"]
        Frontend["frontend<br/>node:16-alpine<br/>Port 3000"]
        Backend["backend<br/>python:3.9<br/>Port 8000"]
        CeleryWorker["celery_worker<br/>python:3.9<br/>celery -A config worker"]
        CeleryBeat["celery_beat<br/>python:3.9<br/>celery -A config beat"]
        Redis["redis<br/>redis:7-alpine<br/>Port 6379"]
    end
    
    subgraph Volumes["Docker Volumes"]
        DBVolume["./backend/db.sqlite3<br/>SQLite database"]
        StorageVolume["./storage<br/>Generated media"]
        StaticVolume["./backend/staticfiles<br/>Django static files"]
    end
    
    Frontend -->|"HTTP API calls"| Backend
    Backend -->|"Enqueue tasks"| Redis
    CeleryWorker -->|"Fetch tasks"| Redis
    CeleryBeat -->|"Schedule tasks"| Redis
    Backend -->|"Read/Write"| DBVolume
    Backend -->|"Store media"| StorageVolume
    CeleryWorker -->|"Store media"| StorageVolume
    Backend -->|"Collect static"| StaticVolume
```

**Sources:** [README.md:15-24](), [docker-compose.yml:1-100](), [AGENTS.md:8-9]()

### Local Development Setup

For development without Docker, run services individually. This approach provides more control and faster feedback loops.

**Backend Setup:**

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/development.txt

# Run migrations
python manage.py migrate

# Start Django development server
python manage.py runserver
```

**Celery Workers:**

```bash
# In separate terminal 1: Start Celery worker
cd backend
source venv/bin/activate
celery -A config worker -l info

# In separate terminal 2: Start Celery beat scheduler
cd backend
source venv/bin/activate
celery -A config beat -l info
```

**Frontend Setup:**

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run linter
npm run lint
```

**Redis Requirement:**

Both Docker and local setups require a running Redis instance. For local development:

```bash
# Install Redis (macOS)
brew install redis
redis-server

# Install Redis (Ubuntu/Debian)
sudo apt-get install redis-server
sudo systemctl start redis
```

**Sources:** [AGENTS.md:8-9](), [README.md:15-30]()

---

## Testing Infrastructure

The platform implements a comprehensive testing strategy with three categories: unit tests, integration tests, and mock API tests. The mock API system enables development and testing without external AI service dependencies.

### Test Organization

Tests are organized alongside the code they test, following Django and pytest conventions:

**Test File Locations:**
| Test Type | Location | Purpose |
|-----------|----------|---------|
| Unit Tests | `backend/apps/*/tests/` | Django app unit tests |
| Core Tests | `backend/core/tests/` | Pipeline and AI client tests |
| Integration Tests | `backend/test_*.py` | Cross-component integration |
| Mock API Tests | `backend/test_mock_api.py` | Mock client validation |
| Frontend Tests | `frontend/test_*.sh` | SSE and streaming tests |

**Running Tests:**

```bash
# Run all pytest tests with coverage
cd backend
pytest --cov apps --cov core

# Run specific test file
pytest apps/projects/tests/test_models.py

# Run Django's test runner (smoke tests)
python manage.py test

# Test Celery and Redis integration
python test_celery_redis.py

# Test mock API clients
python test_mock_api.py

# Test SSE streaming (frontend)
cd frontend
bash test_sse.sh
```

**Sources:** [AGENTS.md:14-15](), [backend/test_mock_api.py:1-198]()

### Mock API System Overview

The mock API system provides three client implementations that simulate external AI services without making real API calls. This is essential for development, testing, and CI/CD pipelines.

```mermaid
graph TB
    subgraph MockClients["Mock Client Classes"]
        MockLLM["MockLLMClient<br/>core/ai_client/mock_llm_client.py"]
        MockT2I["MockText2ImageClient<br/>core/ai_client/mock_text2image_client.py"]
        MockI2V["MockImage2VideoClient<br/>core/ai_client/mock_image2video_client.py"]
    end
    
    subgraph Stages["Pipeline Stage Usage"]
        Rewrite["LLMStageProcessor<br/>stage_type: rewrite"]
        Storyboard["LLMStageProcessor<br/>stage_type: storyboard"]
        ImageGen["Text2ImageStageProcessor<br/>stage_type: image_generation"]
        CameraMove["LLMStageProcessor<br/>stage_type: camera_movement"]
        VideoGen["Image2VideoStageProcessor<br/>stage_type: video_generation"]
    end
    
    subgraph Database["Database Configuration"]
        Migration1["0004_create_mock_providers.py<br/>Creates 3 ModelProvider records"]
        Migration2["0005_create_mock_prompt_templates.py<br/>Creates PromptTemplateSet"]
    end
    
    subgraph TestScript["test_mock_api.py"]
        TestLLM["test_mock_llm_client()<br/>Tests rewrite/storyboard/camera"]
        TestT2I["test_mock_text2image_client()<br/>Tests image generation"]
        TestI2V["test_mock_image2video_client()<br/>Tests video generation"]
    end
    
    Migration1 -->|"Configures"| MockLLM
    Migration1 -->|"Configures"| MockT2I
    Migration1 -->|"Configures"| MockI2V
    
    MockLLM -->|"Used by"| Rewrite
    MockLLM -->|"Used by"| Storyboard
    MockLLM -->|"Used by"| CameraMove
    MockT2I -->|"Used by"| ImageGen
    MockI2V -->|"Used by"| VideoGen
    
    TestLLM -->|"Validates"| MockLLM
    TestT2I -->|"Validates"| MockT2I
    TestI2V -->|"Validates"| MockI2V
```

**Mock Client Characteristics:**

| Client | Response Time | Output Type | Key Features |
|--------|---------------|-------------|--------------|
| `MockLLMClient` | 500ms base | Text/JSON | Stream support, keyword-based responses |
| `MockText2ImageClient` | 1000ms | Image URLs | Deterministic URLs via hash |
| `MockImage2VideoClient` | 2000ms | Video URLs | Camera movement parameters |

The mock clients are production-ready implementations with:
- Response format compatibility with real AI services
- Configurable delays to simulate network latency
- Token usage estimation for LLM calls
- Streaming support for real-time updates
- Deterministic outputs for reproducible tests

**Sources:** [backend/MOCK_API_GUIDE.md:1-50](), [backend/test_mock_api.py:1-198]()

### Test Execution Flow

The following diagram shows how the test script `test_mock_api.py` validates all three mock clients:

```mermaid
sequenceDiagram
    participant Script as test_mock_api.py
    participant LLM as MockLLMClient
    participant T2I as MockText2ImageClient
    participant I2V as MockImage2VideoClient
    
    Script->>Script: "Setup Django environment<br/>DJANGO_SETTINGS_MODULE"
    
    Note over Script,LLM: Test 1: Mock LLM Client
    Script->>LLM: "generate(prompt='改写')<br/>test_mock_llm_client()"
    LLM-->>Script: "AIResponse(text, success=True)"
    Script->>LLM: "generate(prompt='分镜')"
    LLM-->>Script: "JSON storyboard scenes"
    Script->>LLM: "generate(prompt='运镜')"
    LLM-->>Script: "JSON camera movement"
    Script->>LLM: "generate_stream(prompt='测试')"
    LLM-->>Script: "Yield chunks: type='token'"
    LLM-->>Script: "Final chunk: type='done'"
    
    Note over Script,T2I: Test 2: Mock Text2Image Client
    Script->>T2I: "generate(prompt='sunset')<br/>test_mock_text2image_client()"
    T2I-->>Script: "AIResponse(urls=['picsum.photos/...'])"
    Script->>T2I: "generate(sample_count=3)"
    T2I-->>Script: "AIResponse(urls=[3 image URLs])"
    
    Note over Script,I2V: Test 3: Mock Image2Video Client
    Script->>I2V: "generate(image_url, camera_movement)<br/>test_mock_image2video_client()"
    I2V-->>Script: "AIResponse(url, video metadata)"
    
    Script->>Script: "Print success summary<br/>All tests passed"
```

**Running the Test Script:**

```bash
cd backend

# Run complete test suite
python test_mock_api.py

# Expected output:
# ============================================================
# Mock API 客户端完整测试
# ============================================================
# 
# ============================================================
# 测试 Mock LLM 客户端
# ============================================================
# 
# 1. 测试文案改写:
#   成功: True
#   响应长度: XXX 字符
#   ...
# 
# ✓ 所有测试通过!
```

**Sources:** [backend/test_mock_api.py:22-197](), [backend/MOCK_API_GUIDE.md:48-56]()

---

## Development Workflow

### Using Mock APIs During Development

Mock APIs eliminate the need for external API keys and reduce costs during development. The system is configured via database migrations that run automatically.

**Mock Provider Configuration:**

After running migrations, three `ModelProvider` records exist:

| Provider Name | Model Type | Executor Class | Database Record |
|---------------|------------|----------------|-----------------|
| Mock LLM API | `llm` | `core.ai_client.mock_llm_client.MockLLMClient` | Created by `0004_create_mock_providers.py` |
| Mock Text2Image API | `text2image` | `core.ai_client.mock_text2image_client.MockText2ImageClient` | Created by `0004_create_mock_providers.py` |
| Mock Image2Video API | `image2video` | `core.ai_client.mock_image2video_client.MockImage2VideoClient` | Created by `0004_create_mock_providers.py` |

**Configuring a Project to Use Mocks:**

```python
# Via Django shell
python manage.py shell

from apps.projects.models import Project
from apps.models.models import ModelProvider

# Get mock providers
mock_llm = ModelProvider.objects.get(name="Mock LLM API")
mock_t2i = ModelProvider.objects.get(name="Mock Text2Image API")
mock_i2v = ModelProvider.objects.get(name="Mock Image2Video API")

# Create project with mock configuration
project = Project.objects.create(
    name="Development Test Project",
    original_content="A young person's journey in the city"
)

# Configure model providers for each stage
project.model_config = {
    "rewrite": [str(mock_llm.id)],
    "storyboard": [str(mock_llm.id)],
    "image_generation": [str(mock_t2i.id)],
    "camera_movement": [str(mock_llm.id)],
    "video_generation": [str(mock_i2v.id)]
}
project.save()
```

**Verifying Mock Configuration:**

```bash
# Access Django admin
open http://localhost:8000/admin

# Navigate to: 模型管理 → 模型提供商
# Verify three mock providers exist:
# - Mock LLM API (is_active=True)
# - Mock Text2Image API (is_active=True)
# - Mock Image2Video API (is_active=True)

# Navigate to: 提示词管理 → 提示词集
# Verify "Mock API 测试模板集" exists
```

**Sources:** [backend/MOCK_API_GUIDE.md:60-110](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-100]()

### Mock Response Behavior

The mock clients return intelligent responses based on prompt content:

**MockLLMClient Response Logic:**

```python
# From core/ai_client/mock_llm_client.py
# Keywords trigger specific response types:

# "改写" or "rewrite" → Rewritten story content
# "分镜" or "storyboard" or "scene" → JSON array of scenes
# "运镜" or "camera" or "movement" → JSON camera parameters
# Default → Generic mock text
```

**MockText2ImageClient Response Logic:**

```python
# Returns deterministic image URLs based on prompt hash
# Example: "A beautiful sunset" always returns same picsum.photos URL
# Supports multiple images via sample_count parameter
```

**MockImage2VideoClient Response Logic:**

```python
# Returns video URL based on image URL hash
# Includes metadata: width, height, duration, fps
# Accepts camera_movement parameters (though not used in mock)
```

**Sources:** [backend/MOCK_API_GUIDE.md:201-230](), [backend/core/ai_client/mock_llm_client.py:1-200]()

### Database Migrations for Development

Two key migrations set up the development environment:

**Migration 1: Create Mock Providers**

Location: [backend/apps/models/migrations/0004_create_mock_providers.py]()

```python
# Creates three ModelProvider records:
# 1. Mock LLM API
#    - model_type: 'llm'
#    - executor_class: 'core.ai_client.mock_llm_client.MockLLMClient'
#    - api_url: 'http://localhost:8000/api/mock'
#    - is_active: True
#    - is_default: True (for llm type)

# 2. Mock Text2Image API
#    - model_type: 'text2image'
#    - executor_class: 'core.ai_client.mock_text2image_client.MockText2ImageClient'
#    - is_default: True (for text2image type)

# 3. Mock Image2Video API
#    - model_type: 'image2video'
#    - executor_class: 'core.ai_client.mock_image2video_client.MockImage2VideoClient'
#    - is_default: True (for image2video type)
```

**Migration 2: Create Mock Templates**

Location: [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]()

```python
# Creates PromptTemplateSet: "Mock API 测试模板集"
# Contains 5 PromptTemplate records (one per stage):
# - rewrite: Simple rewrite instruction
# - storyboard: Scene generation instruction
# - image_generation: Image prompt instruction
# - camera_movement: Camera movement instruction
# - video_generation: Video generation instruction

# Each template includes:
# - template_content: Jinja2 template string
# - variables: JSON schema for required variables
# - model_provider: Reference to corresponding mock provider
```

**Running Migrations:**

```bash
cd backend

# Run all pending migrations
python manage.py migrate

# Check migration status
python manage.py showmigrations

# Verify specific migration applied
python manage.py showmigrations models
python manage.py showmigrations prompts

# Rollback if needed (not recommended)
python manage.py migrate models 0003
python manage.py migrate prompts 0004
```

**Sources:** [backend/MOCK_API_GUIDE.md:34-46](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-100](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:1-100]()

### Development Environment Validation

After setup, validate that all components work correctly:

```mermaid
flowchart TD
    Start["Start Development Environment"] --> CheckDocker{"Using Docker?"}
    
    CheckDocker -->|"Yes"| DockerUp["docker-compose up -d"]
    CheckDocker -->|"No"| StartServices["Start services manually<br/>Redis, Django, Celery, Frontend"]
    
    DockerUp --> Migrate["docker-compose exec backend<br/>python manage.py migrate"]
    StartServices --> MigrateLocal["python manage.py migrate"]
    
    Migrate --> CheckMigrations["python manage.py showmigrations"]
    MigrateLocal --> CheckMigrations
    
    CheckMigrations --> TestMock["python test_mock_api.py"]
    
    TestMock --> TestResult{"All tests pass?"}
    TestResult -->|"Yes"| AccessAdmin["Access Django Admin<br/>http://localhost:8000/admin"]
    TestResult -->|"No"| Debug["Check error messages<br/>Verify Redis running<br/>Check migrations"]
    
    AccessAdmin --> VerifyProviders["Verify 3 mock providers<br/>in 模型管理 → 模型提供商"]
    VerifyProviders --> VerifyTemplates["Verify mock template set<br/>in 提示词管理 → 提示词集"]
    VerifyTemplates --> CreateProject["Create test project<br/>with mock providers"]
    CreateProject --> TestPipeline["Execute pipeline stage<br/>Verify mock response"]
    TestPipeline --> Success["✓ Development environment ready"]
    
    Debug --> FixIssues["Fix issues"]
    FixIssues --> TestMock
```

**Validation Checklist:**

| Step | Command | Expected Result |
|------|---------|-----------------|
| 1. Services running | `docker-compose ps` or check processes | All services "Up" or running |
| 2. Migrations applied | `python manage.py showmigrations` | All migrations marked `[X]` |
| 3. Mock providers exist | Django Admin → 模型管理 | 3 mock providers visible |
| 4. Mock templates exist | Django Admin → 提示词管理 | "Mock API 测试模板集" visible |
| 5. Mock tests pass | `python test_mock_api.py` | "✓ 所有测试通过!" |
| 6. Frontend accessible | Open http://localhost:3000 | Vue app loads |
| 7. Backend accessible | Open http://localhost:8000/admin | Django admin loads |

**Sources:** [backend/test_mock_api.py:159-197](), [backend/MOCK_API_GUIDE.md:326-356]()

---

## Debugging and Troubleshooting

### Common Development Issues

**Issue 1: Migrations Not Applied**

```bash
# Symptom: Mock providers not found in database
# Solution:
python manage.py migrate
python manage.py showmigrations

# If migrations conflict:
python manage.py migrate --fake models 0004
python manage.py migrate models 0004
```

**Issue 2: Redis Connection Failed**

```bash
# Symptom: Celery worker or Django cannot connect to Redis
# Check Redis status:
redis-cli ping  # Should return "PONG"

# Docker:
docker-compose ps redis
docker-compose logs redis

# Local:
sudo systemctl status redis
# or
brew services list | grep redis
```

**Issue 3: Test Script Fails**

```bash
# Symptom: test_mock_api.py throws errors
# Verify Django settings module:
export DJANGO_SETTINGS_MODULE=config.settings.development

# Check working directory:
cd backend  # Must be in backend directory
python test_mock_api.py

# Verify imports work:
python -c "from core.ai_client.mock_llm_client import MockLLMClient; print('OK')"
```

**Issue 4: Frontend Cannot Reach Backend**

```bash
# Check backend is running:
curl http://localhost:8000/api/v1/projects/

# Check CORS settings in config/settings/development.py:
# CORS_ALLOWED_ORIGINS should include http://localhost:3000

# Check frontend proxy configuration in frontend/vue.config.js:
# Should proxy /api to http://localhost:8000
```

**Sources:** [backend/MOCK_API_GUIDE.md:326-356](), [AGENTS.md:8-15]()

### Logging and Debugging Tools

**Django Debug Toolbar:**

Available in development mode at http://localhost:8000 when `DEBUG=True` in settings.

**Celery Task Monitoring:**

```bash
# View active tasks
celery -A config inspect active

# View scheduled tasks
celery -A config inspect scheduled

# Purge all tasks
celery -A config purge

# View worker stats
celery -A config inspect stats
```

**Redis Monitoring:**

```bash
# Connect to Redis CLI
redis-cli

# Select database and view keys
SELECT 0  # Celery task queue
KEYS *

SELECT 2  # Pub/Sub channels
PUBSUB CHANNELS

SELECT 3  # Django Channels
KEYS *

# Monitor real-time commands
MONITOR
```

**Database Inspection:**

```bash
# Django shell
python manage.py shell

# Check mock providers
from apps.models.models import ModelProvider
ModelProvider.objects.filter(name__contains="Mock")

# Check projects
from apps.projects.models import Project
Project.objects.all()

# Check project stages
from apps.projects.models import ProjectStage
ProjectStage.objects.filter(project_id=<project_id>)
```

**Sources:** [config/settings/development.py:1-200](), [AGENTS.md:14-15]()

---

## Continuous Integration and Testing

### CI/CD Pipeline

The platform uses pytest for automated testing in CI/CD environments. Mock APIs enable testing without external dependencies.

**GitHub Actions Example:**

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements/development.txt
      
      - name: Run migrations
        run: |
          cd backend
          python manage.py migrate
        env:
          DJANGO_SETTINGS_MODULE: config.settings.development
      
      - name: Run mock API tests
        run: |
          cd backend
          python test_mock_api.py
      
      - name: Run pytest
        run: |
          cd backend
          pytest --cov apps --cov core
```

**Coverage Requirements:**

```bash
# Generate coverage report
pytest --cov apps --cov core --cov-report=html

# View in browser
open htmlcov/index.html

# Enforce minimum coverage
pytest --cov apps --cov core --cov-fail-under=80
```

**Sources:** [AGENTS.md:14-15](), [backend/test_mock_api.py:1-198]()

### Testing Best Practices

**1. Use Mock APIs for Fast Tests**

```python
# Good: Fast, deterministic
from apps.models.models import ModelProvider

def test_pipeline_with_mock():
    mock_llm = ModelProvider.objects.get(name="Mock LLM API")
    project.model_config = {"rewrite": [str(mock_llm.id)]}
    # Run test...

# Avoid: Slow, requires API keys
def test_pipeline_with_real_api():
    real_llm = ModelProvider.objects.get(name="OpenAI GPT-4")
    # Requires OPENAI_API_KEY, costs money, slow
```

**2. Test Each Stage Independently**

```python
# Test individual stage processors
from core.pipeline.llm_stage_processor import LLMStageProcessor

def test_rewrite_stage():
    processor = LLMStageProcessor(stage_type="rewrite")
    result = processor.process(project_stage, input_data)
    assert result.success
```

**3. Use Fixtures for Common Setup**

```python
import pytest
from apps.projects.models import Project

@pytest.fixture
def mock_project():
    """Create project configured with mock providers"""
    project = Project.objects.create(
        name="Test Project",
        original_content="Test content"
    )
    # Configure mock providers
    return project

def test_with_fixture(mock_project):
    # Use pre-configured project
    assert mock_project.model_config is not None
```

**4. Clean Up After Tests**

```python
import pytest

@pytest.fixture(autouse=True)
def cleanup_storage():
    """Clean up generated files after each test"""
    yield
    # Cleanup code runs after test
    import shutil
    shutil.rmtree("storage/test", ignore_errors=True)
```

**Sources:** [AGENTS.md:14-16](), [backend/test_mock_api.py:22-197]()

---

