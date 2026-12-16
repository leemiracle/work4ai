<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 8 Testing Infrastructure · fetched 2026-12-02 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.py](docs/examples.py)
- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



## Purpose and Scope

This document details the testing infrastructure for SWE-ReX, focusing on test fixtures, remote server setup, and testing patterns. The testing system enables verification of both local and remote runtime execution, deployment lifecycle management, and server API functionality. For runtime-specific testing details, see page 3.

## Core Testing Components

SWE-ReX uses pytest with session-scoped and function-scoped fixtures to provide test isolation. The test infrastructure consists of:

- `conftest.py` providing shared fixtures: `remote_server`, `remote_runtime`, `runtime_with_default_session`
- `RemoteServer` dataclass for test server state management
- Test marker system for categorizing slow and cloud tests
- Docker-based test container for isolated execution
- GitHub Actions CI workflow for automated testing

The test suite verifies deployment configurations, runtime implementations, server endpoints, and exception handling across different execution environments.

Sources: [tests/conftest.py:1-81]()

## Test Fixtures

### RemoteServer Dataclass

The `RemoteServer` dataclass encapsulates test server state:

```mermaid
classDiagram
    class RemoteServer {
        +int port
        +dict headers
    }
    
    note for RemoteServer "Dataclass defined at tests/conftest.py:22-25\nDefaults headers to X-API-Key: testkey"
```

This dataclass stores the dynamically assigned port and authentication headers used by test clients.

Sources: [tests/conftest.py:22-25]()

### remote_server Fixture

The `remote_server` fixture is session-scoped and creates a FastAPI server for testing:

**Fixture Implementation (Natural Language to Code Bridge)**

```mermaid
flowchart TD
    fixture["@pytest.fixture(scope='session')\nremote_server()"]
    find_port["find_free_port()"]
    set_token["swerex.server.AUTH_TOKEN = TEST_API_KEY"]
    run_uvicorn["uvicorn.run(swerex.server.app, ...)"]
    thread["threading.Thread(target=run_server, daemon=True)"]
    wait_loop["for _ in range(max_retries):\n  socket.create_connection()"]
    return_obj["return RemoteServer(port)"]
    
    fixture --> find_port
    find_port --> set_token
    set_token --> run_uvicorn
    run_uvicorn --> thread
    thread --> wait_loop
    wait_loop --> return_obj
```

The fixture implementation:

1. Calls `find_free_port()` to obtain an available port
2. Sets `swerex.server.AUTH_TOKEN = TEST_API_KEY` for authentication
3. Launches `uvicorn.run()` with `swerex.server.app` in a daemon thread
4. Polls `socket.create_connection(("127.0.0.1", port), timeout=1)` up to 10 times with 0.1s delay
5. Fails test with `pytest.fail()` if server doesn't start within timeout
6. Returns `RemoteServer(port)` instance with headers `{"X-API-Key": TEST_API_KEY}`

Sources: [tests/conftest.py:28-52]()

### remote_runtime Fixture

The `remote_runtime` fixture creates a `RemoteRuntime` instance connected to the test server:

```mermaid
flowchart TD
    fixture["@pytest.fixture async\nremote_runtime(remote_server)"]
    create["RemoteRuntime(port=remote_server.port,\n  auth_token=TEST_API_KEY)"]
    yield["yield r"]
    cleanup["await r.close()"]
    
    fixture --> create
    create --> yield
    yield --> cleanup
```

The fixture creates a `RemoteRuntime` instance with the test server's port and API key, yields it for test usage, then calls `await r.close()` in the finally block to cleanup resources.

Sources: [tests/conftest.py:55-62]()

### runtime_with_default_session Fixture

The `runtime_with_default_session` fixture provides a runtime with an active bash session:

```mermaid
flowchart TD
    fixture["@pytest.fixture async\nruntime_with_default_session(remote_runtime)"]
    create_session["await remote_runtime.create_session(\n  CreateBashSessionRequest())"]
    yield["yield remote_runtime"]
    close_session["await remote_runtime.close_session(\n  CloseBashSessionRequest())"]
    
    fixture --> create_session
    create_session --> yield
    yield --> close_session
```

This fixture calls `create_session()` with a `CreateBashSessionRequest`, yields the runtime, then calls `close_session()` with a `CloseBashSessionRequest` for cleanup.

Sources: [tests/conftest.py:65-72]()

### Helper Classes for Tests

The `conftest.py` module defines helper classes that extend request models with timeout defaults:

| Class | Base Class | Purpose |
|-------|-----------|---------|
| `_Action` | `BashAction` | Sets default timeout of 5 seconds for test actions |
| `_Command` | `Command` | Sets default timeout of 5 seconds for test commands |

These helper classes prevent tests from hanging indefinitely if commands don't complete.

Sources: [tests/conftest.py:75-81]()

## Testing Patterns

### Testing Deployment Configurations

Deployment configuration tests verify that `DeploymentConfig` models properly validate and instantiate deployments. Test pattern:

```mermaid
flowchart LR
    config["DockerDeploymentConfig(...)"]
    validate["Model validation & field processing"]
    get_deployment["config.get_deployment()"]
    deployment["DockerDeployment instance"]
    
    config --> validate
    validate --> get_deployment
    get_deployment --> deployment
```

Example test patterns from [tests/test_docker_deployment.py]():

- **Platform argument extraction**: Tests verify that `--platform` arguments in `docker_args` are extracted to the `platform` field
- **Container runtime configuration**: Tests verify `container_runtime` defaults to "docker" and can be set to "podman"
- **Validation error handling**: Tests verify that specifying platform in both `platform` field and `docker_args` raises `ValueError`

Sources: [tests/test_docker_deployment.py:32-46](), [tests/test_docker_deployment.py:48-75]()

### Testing Deployment Lifecycle

Deployment lifecycle tests verify the start/stop/is_alive methods:

**Deployment Test Pattern**

```mermaid
sequenceDiagram
    participant Test
    participant Deployment as "DockerDeployment"
    participant Container as "Docker Container"
    
    Test->>Deployment: "await d.is_alive()"
    Deployment-->>Test: "raises RuntimeError"
    
    Test->>Deployment: "await d.start()"
    Deployment->>Container: "Start container"
    Container-->>Deployment: "Container running"
    Deployment-->>Test: "None"
    
    Test->>Deployment: "await d.is_alive()"
    Deployment->>Container: "Check status"
    Container-->>Deployment: "Running"
    Deployment-->>Test: "True"
    
    Test->>Deployment: "await d.stop()"
    Deployment->>Container: "Stop container"
    Container-->>Deployment: "Stopped"
    Deployment-->>Test: "None"
```

Test execution pattern:
1. Call `is_alive()` before start - expect `RuntimeError`
2. Call `start()` - deployment provisions infrastructure
3. Call `is_alive()` - expect `True`
4. Call `stop()` - deployment cleans up resources

Sources: [tests/test_docker_deployment.py:8-16]()

### Testing with Python Standalone

The Docker deployment supports Python standalone installations for images without Python. Test pattern:

```mermaid
flowchart TD
    config["DockerDeployment(\n  image='ubuntu:latest',\n  python_standalone_dir='/root')"]
    start["await d.start()"]
    download["Download Python standalone"]
    extract["Extract to /root"]
    server["Start server with standalone Python"]
    verify["assert await d.is_alive()"]
    
    config --> start
    start --> download
    download --> extract
    extract --> server
    server --> verify
```

This test is marked with `@pytest.mark.slow` because it downloads and extracts Python.

Sources: [tests/test_docker_deployment.py:19-28]()

### Testing Remote Server Setup

Remote server tests verify FastAPI endpoint functionality and authentication:

**Test Pattern for Server Endpoints**

```mermaid
flowchart TD
    client["aiohttp.ClientSession"]
    request_auth["GET /is_alive\nheaders={'X-API-Key': TEST_API_KEY}"]
    request_no_auth["GET /is_alive\nno headers"]
    response_200["HTTP 200: {'alive': True}"]
    response_403["HTTP 403: Forbidden"]
    
    client --> request_auth
    client --> request_no_auth
    request_auth --> response_200
    request_no_auth --> response_403
```

Tests verify:
- Authenticated requests with `X-API-Key` header return 200
- Unauthenticated requests return 403
- Response bodies contain expected data

Sources: [tests/conftest.py:19]()

## Test Markers

SWE-ReX uses pytest markers to categorize tests:

| Marker | Purpose | CI Behavior |
|--------|---------|-------------|
| `@pytest.mark.slow` | Tests that take significant time (e.g., downloading Python standalone) | Run in CI |
| `@pytest.mark.cloud` | Tests requiring cloud credentials (Modal, Fargate, Daytona) | Skipped in CI by default |

The `@pytest.mark.slow` marker is used for tests like:
- Docker deployment with Python standalone download
- Full deployment lifecycle tests with image building

The `@pytest.mark.cloud` marker is used for:
- `ModalDeployment` tests requiring Modal credentials
- `FargateDeployment` tests requiring AWS credentials
- `DaytonaDeployment` tests requiring Daytona API keys

Sources: [tests/test_docker_deployment.py:19](), [tests/test_docker_deployment.py:31]()

## Test Constants

The test suite defines constants in `conftest.py`:

| Constant | Value | Purpose |
|----------|-------|---------|
| `TEST_API_KEY` | `"testkey"` | Authentication token for test server |

This constant is used by:
- `remote_server` fixture to set `swerex.server.AUTH_TOKEN`
- `RemoteServer.headers` default value
- `remote_runtime` fixture to authenticate with test server
- Test cases verifying authentication behavior

Sources: [tests/conftest.py:19]()

## Test File Organization

SWE-ReX tests are organized by component:

| Test File | Components Tested | Key Test Functions |
|-----------|-------------------|-------------------|
| `test_docker_deployment.py` | `DockerDeployment`, `DockerDeploymentConfig` | `test_docker_deployment()`, `test_docker_deployment_with_python_standalone()`, `test_docker_deployment_config_platform()` |
| `test_server.py` | FastAPI server, authentication middleware | Server endpoint and auth tests |
| `test_runtime.py` | `LocalRuntime`, `RemoteRuntime` | Runtime method tests |
| `test_session.py` | `BashSession` | Session lifecycle and command execution tests |

Each test file focuses on a specific component or subsystem, using the fixtures from `conftest.py` for shared setup.

Sources: [tests/test_docker_deployment.py:1-104]()

## Fixture Dependency Chain

The fixtures form a dependency chain that builds up test infrastructure:

**Fixture Dependency Graph (Code Entity Bridge)**

```mermaid
graph TD
    find_free_port["find_free_port()"]
    remote_server["@pytest.fixture(scope='session')\nremote_server() -> RemoteServer"]
    remote_runtime["@pytest.fixture\nremote_runtime(remote_server) -> RemoteRuntime"]
    runtime_with_session["@pytest.fixture\nruntime_with_default_session(remote_runtime) -> RemoteRuntime"]
    
    find_free_port --> remote_server
    remote_server --> remote_runtime
    remote_runtime --> runtime_with_session
    
    remote_server -.provides.-> port["port: int"]
    remote_server -.provides.-> headers["headers: dict"]
    remote_runtime -.provides.-> runtime_obj["RemoteRuntime instance"]
    runtime_with_session -.provides.-> runtime_with_bash["RemoteRuntime with 'default' session"]
```

Tests can use any level of this fixture chain depending on their needs:
- Tests needing just a server use `remote_server`
- Tests needing a runtime connection use `remote_runtime`
- Tests needing an active session use `runtime_with_default_session`

Sources: [tests/conftest.py:28-72]()

## Running Tests

### Local Test Execution

To run the tests locally:

```bash
# Install development dependencies
pip install -e '.[dev]'

# Run all tests
pytest

# Run tests with coverage
pytest --cov swerex

# Skip cloud tests
pytest -k "not cloud"
```

### Docker Test Execution

To run tests in the Docker environment:

```bash
# Build the test Docker image
./tests/setup_test_docker.sh

# Run tests in Docker
docker run --rm swe-rex-test:latest pytest
```

Sources: [tests/setup_test_docker.sh:1-10]()

## Test Fixtures in Detail

The `conftest.py` file provides several fixtures that are essential to the testing infrastructure:

| Fixture | Scope | Purpose |
|---------|-------|---------|
| `remote_server` | session | Starts a test server on a free port and ensures it's ready for testing |
| `remote_runtime` | function | Creates a RemoteRuntime instance connected to the test server |
| `runtime_with_default_session` | function | Creates a default bash session for testing session-based operations |

The `remote_server` fixture is particularly important as it:
1. Finds an available port using `find_free_port()`
2. Starts a FastAPI server in a separate thread
3. Configures the server with the test API key
4. Verifies the server is responsive before proceeding with tests

Sources: [tests/conftest.py:30-54]()

## Integration with SWE-ReX Components

The testing infrastructure is designed to test all key components of SWE-ReX:

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        pytest["pytest Framework"]
        fixtures["Test Fixtures"]
        docker["Docker Environment"]
        ci["CI/CD Pipeline"]
    end
    
    subgraph "SWE-ReX Components"
        deployment["Deployment System"]
        runtime["Runtime System"]
        server["Server Component"]
        exceptions["Exception Handling"]
    end
    
    pytest --> deployment
    pytest --> runtime
    pytest --> server
    pytest --> exceptions
    
    fixtures --> deployment
    fixtures --> runtime
    fixtures --> server
```

The test fixtures and environments ensure that each component can be tested in isolation and in integration with other components.

Sources: [tests/conftest.py](), [.github/workflows/pytest.yaml]()

---

