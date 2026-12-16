<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 5 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/README.md](packages/logfire-api/README.md)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-node/README.md](packages/logfire-node/README.md)

</details>



This page provides comprehensive API documentation for the core `logfire` package (formerly `@pydantic/logfire-api`). The `logfire` package is runtime-agnostic and provides the foundational logging and span management APIs that are extended by platform-specific SDKs.

For detailed information about specific API categories:
- Logging convenience functions: see [Logging Methods](#5.1)
- Span creation and lifecycle management: see [Span Creation and Management](#5.2)  
- Error reporting functionality: see [Error Reporting](#5.3)

For configuration and setup instructions, see [Configuration and Setup](#4).

## Overview

The `logfire` package exports a minimal, focused API surface that wraps OpenTelemetry span creation and management. All exports are designed to be runtime-agnostic, with platform-specific behavior handled by the SDK packages (`@pydantic/logfire-node`, `@pydantic/logfire-browser`, `@pydantic/logfire-cf-workers`).

```mermaid
graph TB
    subgraph "User-Facing API"
        ConvenienceLogs["Convenience Log Functions<br/>trace(), debug(), info(),<br/>notice(), warning(),<br/>error(), fatal()"]
        GenericLog["Generic log() Function"]
        SpanManagement["Span Management<br/>span(), startSpan()"]
        ErrorReporting["reportError()"]
    end
    
    subgraph "Core Types"
        Level["Level Constants<br/>Trace=1, Debug=5,<br/>Info=9, Notice=10,<br/>Warning=13, Error=17,<br/>Fatal=21"]
        LogOptions["LogOptions Interface<br/>level, log, parentSpan, tags"]
        LogFireLevel["LogFireLevel Type"]
    end
    
    subgraph "Internal Processing"
        StartSpan["startSpan()<br/>Creates span without context"]
        Formatter["logfireFormatWithExtras()<br/>Template parsing"]
        Scrubber["AttributeScrubber<br/>Sensitive data removal"]
        Serializer["serializeAttributes()<br/>Type conversion"]
    end
    
    subgraph "OpenTelemetry Layer"
        OTelTracer["logfireApiConfig.tracer<br/>@opentelemetry/api Tracer"]
        OTelSpan["Span Object<br/>startSpan(), startActiveSpan()"]
    end
    
    ConvenienceLogs --> GenericLog
    GenericLog --> StartSpan
    SpanManagement --> StartSpan
    ErrorReporting --> StartSpan
    
    StartSpan --> Formatter
    Formatter --> Scrubber
    Scrubber --> Serializer
    Serializer --> OTelTracer
    
    OTelTracer --> OTelSpan
    
    Level -.->|"Used by"| ConvenienceLogs
    LogOptions -.->|"Accepted by"| ConvenienceLogs
    LogOptions -.->|"Accepted by"| SpanManagement
```

**Sources:** [packages/logfire-api/src/index.ts:1-231](), [packages/logfire-api/src/levels.ts:1-27]()

## Level Constants

The `Level` object defines numeric severity levels that map to OpenTelemetry log severity values. These constants are used throughout the API to specify log severity.

| Constant | Value | Description |
|----------|-------|-------------|
| `Level.Trace` | 1 | Finest-grained informational events |
| `Level.Debug` | 5 | Detailed debug information |
| `Level.Info` | 9 | General informational messages |
| `Level.Notice` | 10 | Normal but significant conditions |
| `Level.Warning` | 13 | Warning conditions |
| `Level.Error` | 17 | Error conditions |
| `Level.Fatal` | 21 | Critical conditions causing termination |

```mermaid
graph LR
    Trace["Level.Trace<br/>value: 1"]
    Debug["Level.Debug<br/>value: 5"]
    Info["Level.Info<br/>value: 9"]
    Notice["Level.Notice<br/>value: 10"]
    Warning["Level.Warning<br/>value: 13"]
    Error["Level.Error<br/>value: 17"]
    Fatal["Level.Fatal<br/>value: 21"]
    
    Trace -->|"Increasing Severity"| Debug
    Debug --> Info
    Info --> Notice
    Notice --> Warning
    Warning --> Error
    Error --> Fatal
```

**Sources:** [packages/logfire-api/src/levels.ts:1-27](), [packages/logfire-api/src/index.ts:28-29]()

## Core Functions

### Logging Functions

The following convenience functions create log spans (spans without children) at specific severity levels:

| Function | Level | Description |
|----------|-------|-------------|
| `trace(message, attributes?, options?)` | `Level.Trace` | Trace-level logging |
| `debug(message, attributes?, options?)` | `Level.Debug` | Debug-level logging |
| `info(message, attributes?, options?)` | `Level.Info` | Info-level logging |
| `notice(message, attributes?, options?)` | `Level.Notice` | Notice-level logging |
| `warning(message, attributes?, options?)` | `Level.Warning` | Warning-level logging |
| `error(message, attributes?, options?)` | `Level.Error` | Error-level logging |
| `fatal(message, attributes?, options?)` | `Level.Fatal` | Fatal-level logging |

All convenience functions delegate to the generic `log()` function with the appropriate level set. See [Logging Methods](#5.1) for detailed documentation.

**Sources:** [packages/logfire-api/src/index.ts:326-368](), [README.md:48-56]()

### Generic Log Function

```typescript
function log(
  message: string,
  attributes?: Record<string, unknown>,
  options?: LogOptions
): void
```

Creates a log span (a span marked with `log: true` that cannot have children) and immediately ends it. This is the underlying implementation for all convenience log functions.

**Sources:** [packages/logfire-api/src/index.ts:318-324]()

### Span Management Functions

```typescript
function startSpan(
  msgTemplate: string,
  attributes?: Record<string, unknown>,
  options?: LogOptions
): Span
```

Creates a new OpenTelemetry `Span` without setting it on context. The returned span must be manually ended by calling `span.end()`. See [Span Creation and Management](#5.2) for details.

```typescript
function span<R>(
  msgTemplate: string,
  options: {
    attributes?: Record<string, unknown>;
    callback: (span: Span) => R;
    level?: LogFireLevel;
    parentSpan?: Span;
    tags?: string[];
  }
): R

function span<R>(
  msgTemplate: string,
  attributes: Record<string, unknown>,
  options: LogOptions,
  callback: (span: Span) => R
): R
```

Creates a span, executes a callback within that span's context, and automatically ends the span when the callback completes. Supports both synchronous and asynchronous callbacks. See [Span Creation and Management](#5.2) for details.

**Sources:** [packages/logfire-api/src/index.ts:241-316](), [README.md:173-184]()

### Error Reporting

```typescript
function reportError(
  message: string,
  error: Exception,
  attributes?: Attributes,
  options?: ReportErrorOptions
): void
```

Reports an error to Logfire by creating a span with error-level severity, capturing the error's message and stack trace using OpenTelemetry semantic conventions. See [Error Reporting](#5.3) for details.

**Sources:** [packages/logfire-api/src/index.ts:370-403](), [packages/logfire-api/README.md:124-138]()

## Types and Interfaces

### LogFireLevel

```typescript
type LogFireLevel = 1 | 5 | 9 | 10 | 13 | 17 | 21
```

A union type representing valid log level values. Derived from the `Level` constants.

**Sources:** [packages/logfire-api/src/levels.ts:29]()

### LogOptions

```typescript
export interface LogOptions {
  /**
   * The log level for the span.
   * Defaults to Level.Info.
   */
  level?: LogFireLevel
  /**
   * Set to true to indicate that this span is a log. logs don't have child spans.
   */
  log?: true
  /**
   * Set a span started with `startSpan` as parentSpan to create a child span.
   */
  parentSpan?: Span
  /**
   * Tags to add to the span.
   */
  tags?: string[]
}
```

Options interface accepted by log and span creation functions. The `log` property marks a span as a log entry (preventing child spans), while `parentSpan` enables manual parent-child relationships.

**Sources:** [packages/logfire-api/src/index.ts:58-85]()

## Configuration Exports

The package re-exports configuration functions and utilities from internal modules:

### From logfireApiConfig Module

- `configureLogfireApi(config: LogfireApiConfigOptions)` - Configures the global logfire API state.
- `logfireApiConfig` - Singleton configuration object containing tracer and scrubber.
- `resolveBaseUrl(token?: string)` - Determines API base URL from token (US/EU region detection).
- `resolveSendToLogfire(options)` - Determines whether to send telemetry.

### From AttributeScrubber Module

- `LogfireAttributeScrubber` - Class for removing sensitive data from attributes.
- `NoopAttributeScrubber` - Default scrubber that does nothing.

### From ULIDGenerator Module

- `ULIDGenerator` - Utilities for generating ULIDs used in internal tracking.

```mermaid
graph TB
    subgraph "Exported Configuration API"
        ConfigureAPI["configureLogfireApi()"]
        GlobalConfig["logfireApiConfig<br/>singleton"]
        ResolveURL["resolveBaseUrl()"]
        ResolveSend["resolveSendToLogfire()"]
    end
    
    subgraph "AttributeScrubber Exports"
        Scrubber["LogfireAttributeScrubber<br/>class"]
        NoopScrubber["NoopAttributeScrubber"]
    end
    
    subgraph "ULIDGenerator Exports"
        ULID["ULIDGenerator<br/>class"]
    end
    
    subgraph "Internal State"
        TracerInstance["Tracer instance<br/>from @opentelemetry/api"]
        ScrubberInstance["Scrubber instance<br/>applied to all spans"]
    end
    
    ConfigureAPI --> GlobalConfig
    GlobalConfig --> TracerInstance
    GlobalConfig --> ScrubberInstance
    
    Scrubber -.->|"Creates"| ScrubberInstance
    NoopScrubber -.->|"Default"| ScrubberInstance
```

**Sources:** [packages/logfire-api/src/index.ts:30-56](), [packages/logfire-api/src/logfireApiConfig.ts:1-135]()

## Attribute Processing Pipeline

All attributes passed to logging and span functions flow through a processing pipeline before being sent to OpenTelemetry:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "logfire.info()<br/>or span()"
    participant Formatter as "logfireFormatWithExtras()"
    participant Scrubber as "LogfireAttributeScrubber"
    participant Serializer as "serializeAttributes()"
    participant OTel as "OTel Span"

    User->>API: "User {id} logged in"<br/>{id: 123, password: 'secret'}
    
    API->>Formatter: msgTemplate, attributes
    Note over Formatter: Extract template variables<br/>'{id}' → extra attributes
    Formatter->>Scrubber: attributes + extraAttributes
    
    Note over Scrubber: Pattern matching:<br/>password → '[Scrubbed due to password]'
    Scrubber->>Serializer: scrubbed attributes
    
    Note over Serializer: Type conversion:<br/>BigInt → string<br/>Date → ISO string
    Serializer->>OTel: serialized attributes
    
    Note over OTel: Adds special keys:<br/>logfire.msg_template<br/>logfire.msg<br/>logfire.level<br/>logfire.tags
```

**Key Attributes Added by Pipeline:**

| Attribute Key | Constant Reference | Description |
|---------------|--------------------|-------------|
| `logfire.msg_template` | `ATTRIBUTES_MESSAGE_TEMPLATE_KEY` | Original message template with `{placeholder}` syntax |
| `logfire.msg` | `ATTRIBUTES_MESSAGE_KEY` | Formatted message with placeholders replaced |
| `logfire.level` | `ATTRIBUTES_LEVEL_KEY` | Numeric severity level (1-21) |
| `logfire.tags` | `ATTRIBUTES_TAGS_KEY` | Array of string tags |
| `logfire.span_type` | `ATTRIBUTES_SPAN_TYPE_KEY` | Either `"log"` or `"span"` |

**Sources:** [packages/logfire-api/src/index.ts:241-260](), [packages/logfire-api/src/constants.ts:1-35](), [packages/logfire-api/src/formatter.ts:1-40]()

## Usage Patterns

### Basic Logging with Attributes

```typescript
import * as logfire from 'logfire';

logfire.info('User {userId} logged in', {
  userId: 123,
  sessionId: 'abc-def',
});
```

The message template uses `{userId}` syntax, which extracts `userId` from attributes and formats the message.

**Sources:** [README.md:48-56]()

### Creating Nested Spans

```typescript
import * as logfire from 'logfire';

await logfire.span('parent operation', async (parentSpan) => {
  logfire.info('nested operation 1');
  logfire.info('nested operation 2');
});
```

The `span()` function automatically manages the span lifecycle and context propagation.

**Sources:** [README.md:173-184]()

### Manual Span Management

```typescript
import * as logfire from 'logfire';

const mySpan = logfire.startSpan('manual parent span');

logfire.info('child span', {}, { parentSpan: mySpan });

mySpan.end(); // Must manually end the span
```

Use `startSpan()` when you need explicit control over span lifecycle, such as for spans that cross function boundaries.

**Sources:** [packages/logfire-api/README.md:191-206]()

### Error Reporting

```typescript
import * as logfire from 'logfire';

try {
  throw new Error('Something went wrong');
} catch (error) {
  logfire.reportError('Operation failed', error, {
    operation: 'data-processing',
  });
}
```

The `reportError()` function captures the error's stack trace and sets the span status to ERROR.

**Sources:** [packages/logfire-api/README.md:124-138]()

## Type Definitions Summary

```mermaid
classDiagram
    class Level {
        +Trace: 1
        +Debug: 5
        +Info: 9
        +Notice: 10
        +Warning: 13
        +Error: 17
        +Fatal: 21
    }
    
    class LogOptions {
        +level?: LogFireLevel
        +log?: true
        +parentSpan?: Span
        +tags?: string[]
    }
    
    class LogFireLevel {
        <<type>>
        1 | 5 | 9 | 10 | 13 | 17 | 21
    }
    
    class ReportErrorOptions {
        +parentSpan?: Span
        +tags?: string[]
    }
    
    Level --|> LogFireLevel : "values are"
    LogOptions --> LogFireLevel : "uses"
    LogOptions --> Span : "references"
    ReportErrorOptions --> Span : "references"
```

**Sources:** [packages/logfire-api/src/index.ts:58-103](), [packages/logfire-api/src/levels.ts:1-29]()

---

