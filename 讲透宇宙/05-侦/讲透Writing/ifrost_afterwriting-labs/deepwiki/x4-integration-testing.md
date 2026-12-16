<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · extra page Integration Testing · fetched 2026-11-12 -->

# Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/acceptance/helper/server/fake-gapi-auth.js
- test/acceptance/helper/server/fake-gapi-client.js
- test/acceptance/helper/server/fake-gapi.js
- test/acceptance/helper/server/fake-google-drive.js
- test/acceptance/spec/monitor/open.js
- test/integration/open.js
- test/phantomjs-polyfills.js

</details>



## Purpose and Scope

This document describes the integration testing approach used in the afterwriting-labs project. Integration testing in this context focuses on verifying that different components of the application work correctly together. Unlike unit tests which test individual components in isolation (see [Unit Testing](#5.2.1)), or acceptance tests which test the application from an end-user perspective (see [Acceptance Testing](#5.2.3)), integration tests focus on the interactions between related components within a controlled testing environment.

## Testing Architecture

Integration tests in the afterwriting-labs project are built around the Protoplast Context system, which allows for registering both real and mock components in a test environment. This approach enables testing of interactions between components while controlling their dependencies.

```mermaid
graph TD
    subgraph "Integration Test"
        TestFile["Test File"]
        ProtoplastContext["Protoplast.Context"]
        RealComponents["Real Components"]
        MockComponents["Mock Components"]
        TestAssertions["Test Assertions"]
    end

    TestFile --> ProtoplastContext
    ProtoplastContext --> RealComponents
    ProtoplastContext --> MockComponents
    RealComponents --> TestAssertions
    MockComponents --> TestAssertions
```

Sources: [test/integration/open.js:18-74]()

### Context Setup

The core of the integration testing approach is the Protoplast Context system. Tests create a context, register components (both real and mocked), and then build the context to initialize the system.

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant Context as "Protoplast.Context"
    participant RealComponent as "Real Component"
    participant MockComponent as "Mock Component"
    
    Test->>Context: create()
    Test->>Context: register(key, component)
    Note over Test,Context: Register real and mock components
    Test->>Context: build()
    Context->>RealComponent: initialize
    Context->>MockComponent: initialize
    Test->>Context: _objects.pub.instance('app/init')
    Note over Test,Context: Trigger application events
    Test->>RealComponent: assert state/behavior
```

Sources: [test/integration/open.js:25-56]()

## Mock Objects

Integration tests use mock objects to isolate the system under test from external dependencies while focusing on the interaction between specific components. The project uses the `proto-mock` utility to create mock versions of components.

### Mock Creation

Mock objects are created using a mock utility which is imported from `test/proto-mock`. This utility wraps real component implementations and allows controlling their behavior in tests.

```mermaid
graph LR
    subgraph "Mock Creation"
        ProtoMock["proto-mock"] --> |"mock(RealComponent)"|MockComponent["Mock Component"]
        MockComponent --> |"withArgs().returns()"|StubMethod["Stubbed Method"]
    end
```

Sources: [test/integration/open.js:3-16]()

### Common Mocked Components

Integration tests typically mock external interfaces and services while using real implementations of the components under test. Common mocked components include:

| Component | Purpose | Common Mock Behaviors |
|-----------|---------|----------------------|
| IoModel | File I/O model | Mock file metadata and operations |
| Storage | Local storage | Mock stored values with `getItem`/`setItem` |
| EditorController | Editor interactions | Mock editor state and events |
| SaveController | Save operations | Mock save operations |
| ThemeController | UI theme | Mock UI interactions |

Sources: [test/integration/open.js:4-16](), [test/integration/open.js:25-47]()

## Integration Test Structure

Integration tests in afterwriting-labs follow a clear structure with setup and assertions.

### Example Test Structure

```javascript
describe('Feature', function () {
    // Setup variables
    var context, component1, component2;
    
    beforeEach(function() {
        // Create context and register components
        context = Protoplast.Context.create();
        context.register('component1', component1 = RealComponent.create());
        context.register('component2', component2 = MockComponent.create());
        // Setup mock behaviors
        component2.method.withArgs('input').returns('output');
        // Build the context
        context.build();
    });
    
    it('GIVEN condition WHEN action THEN expected result', function() {
        // Arrange (GIVEN)
        component1.setProperty('value');
        
        // Act (WHEN)
        context._objects.pub.instance('event/name');
        
        // Assert (THEN)
        chai.assert.strictEqual(component1.property, 'expected');
    });
});
```

Sources: [test/integration/open.js:18-73]()

### Test Naming Convention

Integration tests follow a GIVEN-WHEN-THEN naming convention that clearly describes the test scenario:

```
GIVEN [precondition] WHEN [action] THEN [expected result]
```

This provides a clear, readable description of what each test is verifying.

Sources: [test/integration/open.js:49-71]()

## Example: Open Feature Integration Testing

The open feature integration tests verify that the application correctly loads previously saved content based on user settings.

```mermaid
graph TD
    subgraph "Open Integration Test"
        OpenController["OpenController"]
        ScriptModel["ScriptModel"]
        Settings["Settings"]
        Storage["MockStorage"]
        
        OpenController -->|"loads content from"|Storage
        OpenController -->|"updates"|ScriptModel
        Settings -->|"controls behavior of"|OpenController
    end
```

The test verifies the interaction between these components by:

1. Setting up the context with real and mock components
2. Configuring the mock storage to return specific values
3. Building the context and triggering the application initialization
4. Verifying that the script model is updated correctly based on settings

Sources: [test/integration/open.js:49-71]()

## Distinction from Acceptance Testing

While integration tests focus on component interactions, acceptance tests take a more user-centric approach. Here's a comparison:

| Aspect | Integration Tests | Acceptance Tests |
|--------|------------------|------------------|
| Focus | Component interactions | User scenarios |
| Dependencies | Mixed real/mock components | Full system with fake services |
| Approach | White-box testing | Black-box testing |
| Abstractions | Direct component usage | User action abstractions |
| Example | `context._objects.pub.instance('app/init')` | `env.user.open.open_sample('brick_and_steel')` |

Sources: [test/integration/open.js:49-71](), [test/acceptance/spec/monitor/open.js:23-29]()

## Fake External Service Integration

For testing integrations with external services, the project uses fake server implementations that simulate the behavior of external APIs without making actual network calls.

```mermaid
graph TD
    subgraph "Testing External Services"
        IntegrationTest["Integration Test"]
        AcceptanceTest["Acceptance Test"]
        FakeServer["FakeServer"]
        FakeGoogleDrive["FakeGoogleDrive"]
        FakeGapi["FakeGapi"]
        
        IntegrationTest -->|"uses"|FakeServer
        AcceptanceTest -->|"uses"|FakeServer
        FakeServer -.->|"extended by"|FakeGoogleDrive
        FakeGoogleDrive -->|"uses"|FakeGapi
    end
```

Sources: [test/acceptance/helper/server/fake-google-drive.js:1-115](), [test/acceptance/helper/server/fake-gapi.js:1-20]()

## Running Integration Tests

Integration tests are typically run as part of the overall testing suite. The testing infrastructure includes:

1. The test runner (likely Mocha based on the test structure)
2. Assertion library (Chai is used for assertions)
3. Polyfills for PhantomJS (for older JavaScript features)

Sources: [test/phantomjs-polyfills.js:1-28]()

## Best Practices for Integration Testing

When writing integration tests for the afterwriting-labs project, consider the following best practices:

1. Focus on component interactions rather than individual component behavior
2. Mock external dependencies and services
3. Use the Protoplast Context for component wiring
4. Follow the GIVEN-WHEN-THEN pattern for test descriptions
5. Test both positive scenarios and error cases
6. Keep integration tests focused on specific feature interactions
7. Use real components for the system under test and mocks for dependencies

By following these practices, integration tests can effectively verify that components work together correctly while maintaining test isolation and reliability.

---

