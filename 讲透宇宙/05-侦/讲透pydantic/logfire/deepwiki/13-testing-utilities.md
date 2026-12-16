<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 13 Testing Utilities · fetched 2026-11-25 -->

# Testing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/integrations/pytest.md](docs/integrations/pytest.md)
- [docs/reference/advanced/testing.md](docs/reference/advanced/testing.md)
- [tests/otel_integrations/django_test_project/django_test_site/wsgi.py](tests/otel_integrations/django_test_project/django_test_site/wsgi.py)
- [tests/otel_integrations/test_pytest_plugin.py](tests/otel_integrations/test_pytest_plugin.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_testing.py](tests/test_testing.py)
- [tests/utils.py](tests/utils.py)

</details>



This document describes the testing infrastructure provided by Logfire for testing instrumented code. These utilities enable deterministic, reproducible tests by capturing telemetry data in memory and providing control over ID generation and timestamps.

For information about the general CI/CD pipeline and development workflow, see [Development Guide](#14).

## Overview

Logfire provides a comprehensive testing framework in the `logfire.testing` module that allows developers to:

1. Capture spans, logs, and metrics in memory instead of sending them to backends
2. Generate deterministic trace/span IDs and timestamps for reproducible tests
3. Assert on the structure and content of captured telemetry data
4. Use pytest fixtures for convenient test setup

The testing utilities integrate with OpenTelemetry's testing infrastructure while adding Logfire-specific enhancements such as span dictionary serialization and deterministic ID generation.

**Sources:** [logfire/testing.py:1-31]()

## Testing Architecture

```mermaid
graph TB
    subgraph "Test Code"
        TEST["Test Function"]
        CAPFIRE["capfire Fixture"]
        ASSERTIONS["Test Assertions"]
    end
    
    subgraph "Logfire Configuration"
        CONFIG["logfire.configure()"]
        INCR_ID["IncrementalIdGenerator"]
        TIME_GEN["TimeGenerator"]
    end
    
    subgraph "Processors"
        SPAN_PROC["SimpleSpanProcessor"]
        LOG_PROC["SimpleLogRecordProcessor"]
    end
    
    subgraph "Test Exporters"
        TEST_EXPORTER["TestExporter"]
        TEST_LOG_EXPORTER["TestLogExporter"]
        MEMORY_READER["InMemoryMetricReader"]
    end
    
    subgraph "Captured Data"
        SPANS["exported_spans: List[ReadableSpan]"]
        LOGS["exported_logs: List[LogRecord]"]
        METRICS["MetricsData"]
    end
    
    subgraph "Utility Methods"
        SPANS_DICT["exported_spans_as_dict()"]
        GET_METRICS["get_collected_metrics()"]
    end
    
    TEST --> CAPFIRE
    CAPFIRE --> CONFIG
    
    CONFIG --> INCR_ID
    CONFIG --> TIME_GEN
    CONFIG --> SPAN_PROC
    CONFIG --> LOG_PROC
    CONFIG --> MEMORY_READER
    
    SPAN_PROC --> TEST_EXPORTER
    LOG_PROC --> TEST_LOG_EXPORTER
    
    TEST_EXPORTER --> SPANS
    TEST_LOG_EXPORTER --> LOGS
    MEMORY_READER --> METRICS
    
    SPANS --> SPANS_DICT
    METRICS --> GET_METRICS
    
    SPANS_DICT --> ASSERTIONS
    GET_METRICS --> ASSERTIONS
    LOGS --> ASSERTIONS
    
    style TEST_EXPORTER fill:#f9f9f9
    style CAPFIRE fill:#f9f9f9
    style SPANS_DICT fill:#f9f9f9
```

**Purpose:** This diagram shows how test utilities integrate with Logfire's configuration and processing pipeline to capture telemetry data for assertions.

**Sources:** [logfire/testing.py:82-121](), [tests/test_testing.py:27-82]()

## Test Fixtures and Exporters

Logfire provides several testing utilities for capturing and asserting on telemetry data. These are primarily exposed through the `logfire.testing` module and integrated into pytest via fixtures.

For details on these components, see [Test Fixtures and Exporters](#13.1).

## Deterministic Testing

To ensure tests are reproducible and reliable, Logfire offers utilities for deterministic ID generation and timestamping. This is crucial for snapshot testing and preventing flakiness.

For details on these deterministic testing utilities, see [Deterministic Testing](#13.2).

---

