<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · extra page Custom Interceptor Development · fetched 2026-11-13 -->

# Custom Interceptor Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java)

</details>



This page provides guidelines for creating custom interceptors to extend `ReactAgent` behavior. Interceptors wrap model and tool calls, enabling cross-cutting concerns like retry logic, logging, dynamic prompt injection, and guardrails. For the interceptor system architecture and built-in implementations, see [ModelInterceptor and ToolInterceptor](#4.4.1) and [Built-in Interceptors](#4.4.2).

## Interceptor Architecture

The Spring AI Alibaba agent framework uses the Chain of Responsibility pattern to compose interceptors. Each interceptor wraps the next in the chain, allowing request modification before invocation and response modification after completion.

### Interceptor Type Hierarchy

```mermaid
graph TB
    Interceptor["Interceptor"]
    ModelInterceptor["ModelInterceptor (abstract)"]
    ToolInterceptor["ToolInterceptor (interface)"]
    
    CustomModel["Custom Model Interceptor"]
    CustomTool["Custom Tool Interceptor"]
    
    Interceptor --> ModelInterceptor
    Interceptor --> ToolInterceptor
    ModelInterceptor --> CustomModel
    ToolInterceptor --> CustomTool
    
    ModelInterceptor -.defines.-> interceptModel["interceptModel(ModelRequest, ModelCallHandler)"]
    ModelInterceptor -.provides.-> getName["getName()"]
    ModelInterceptor -.optional.-> getTools["getTools()"]
    
    ToolInterceptor -.defines.-> interceptToolCall["interceptToolCall(ToolCallRequest, ToolCallHandler)"]
    ToolInterceptor -.defines.-> getName2["getName()"]
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:43-43](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java:27-53]()

### Chain of Responsibility Flow

```mermaid
sequenceDiagram
    participant Agent as "ReactAgent"
    participant Chain as "InterceptorChain"
    participant I1 as "Interceptor1"
    participant I2 as "Interceptor2"
    participant Base as "AgentLlmNode"
    
    Agent->>Chain: "chainModelInterceptors([I1, I2], baseHandler)"
    Chain->>Chain: "Build nested handlers"
    Note over Chain: I1 -> I2 -> AgentLlmNode
    Chain-->>Agent: "Composed handler"
    
    Agent->>I1: "interceptModel(ModelRequest, ModelCallHandler)"
    Note over I1: "Modify ModelRequest"
    I1->>I2: "handler.call(modifiedRequest)"
    Note over I2: "Modify ModelRequest"
    I2->>Base: "handler.call(modifiedRequest)"
    Base-->>I2: "ModelResponse"
    Note over I2: "Modify ModelResponse"
    I2-->>I1: "modifiedResponse"
    Note over I1: "Modify ModelResponse"
    I1-->>Agent: "finalResponse"
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:66-76]()

## Implementing ModelInterceptor

A `ModelInterceptor` wraps calls to the language model. The core method is `interceptModel(request, handler)`, which receives a `ModelRequest` and a `ModelCallHandler` continuation.

### Basic Structure

```mermaid
classDiagram
    class ModelInterceptor {
        <<abstract>>
        +interceptModel(ModelRequest request, ModelCallHandler handler) ModelResponse
        +getName() String
        +getTools() List~ToolCallback~
    }
    
    class ModelRequest {
        -List~Message~ messages
        -SystemMessage systemMessage
        -List~ToolCallback~ toolCallbacks
        -RunnableConfig config
        +builder(ModelRequest request) Builder
    }
    
    class ModelResponse {
        -Object message
        -ChatResponse chatResponse
        +of(Object message) ModelResponse
        +getMessage() Object
    }
    
    class ModelCallHandler {
        <<interface>>
        +call(ModelRequest request) ModelResponse
    }
    
    ModelInterceptor ..> ModelRequest : "receives"
    ModelInterceptor ..> ModelResponse : "returns"
    ModelInterceptor ..> ModelCallHandler : "invokes"
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:66-76](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java:41-44]()

### Example: Retry Interceptor Implementation

The `ModelRetryInterceptor` provides a robust example of handling transient failures using exponential backoff. It implements the logic within `interceptModel` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:66-148]().

```java
public class ModelRetryInterceptor extends ModelInterceptor {
    @Override
    public ModelResponse interceptModel(ModelRequest request, ModelCallHandler handler) {
        for (int attempt = 1; attempt <= maxAttempts; attempt++) {
            try {
                ModelResponse modelResponse = handler.call(request);
                Message message = (Message) modelResponse.getMessage();

                // Handle exceptions returned as messages from AgentLlmNode
                if (message != null && message.getText() != null && message.getText().startsWith("Exception:")) {
                    if (attempt < maxAttempts && isRetryableExceptionMessage(message.getText())) {
                        Thread.sleep(currentDelay);
                        currentDelay = Math.min((long) (currentDelay * backoffMultiplier), maxDelay);
                        continue;
                    }
                }
                return modelResponse;
            } catch (Exception e) {
                if (attempt >= maxAttempts || !retryableExceptionPredicate.test(e)) {
                    throw new RuntimeException("Model call failed", e);
                }
                Thread.sleep(currentDelay);
                currentDelay = Math.min((long) (currentDelay * backoffMultiplier), maxDelay);
            }
        }
        throw new RuntimeException("Max retries reached");
    }
}
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:66-148]()

## Common Interceptor Patterns

### Pattern 1: Request Modification
Modify the request before passing to the handler. This can involve injecting dynamic system prompts, filtering chat history, or adding specific tool callbacks via the `ModelRequest` builder.

### Pattern 2: Response Modification
Modify the response after the handler completion. This is useful for PII masking, response format validation, or logging specific model outputs.

### Pattern 3: Retry and Recovery
The `ModelRetryInterceptor` uses a `Predicate<Exception>` to determine if an error is transient (e.g., timeouts, connection errors) and should be retried [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:51-51]().

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:153-162](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java:103-124]()

## Best Practices

### 1. Identify Retryable Errors
When implementing retry logic, distinguish between client errors (e.g., "Authentication failed") and transient network errors (e.g., "Socket timeout"). `ModelRetryInterceptor` uses `isRetryableExceptionMessage` to scan for keywords like "timeout", "network", or "connection" [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:153-162]().

### 2. Exponential Backoff
Avoid hammering the LLM provider by increasing the delay between retries. Use a `backoffMultiplier` to calculate increasing wait times [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java:152-179]().

### 3. Handle Captured Exceptions
In the Spring AI Alibaba framework, `AgentLlmNode` may capture exceptions and return them as an `AssistantMessage` starting with "Exception:". Custom interceptors should check the message text for this pattern to correctly identify failures that didn't throw a Java exception [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:79-107]().

## Testing Interceptors

Interceptors should be tested for both success and failure paths, simulating various model responses and exceptions.

```java
@Test
void testSuccessOnSecondAttempt() {
    ModelRetryInterceptor interceptor = ModelRetryInterceptor.builder()
            .maxAttempts(3)
            .initialDelay(100)
            .build();
    AtomicInteger attemptCount = new AtomicInteger(0);

    ModelCallHandler handler = request -> {
        int count = attemptCount.incrementAndGet();
        if (count == 1) {
            throw new RuntimeException("I/O error on POST request");
        }
        return ModelResponse.of(new AssistantMessage("Success on retry"));
    };

    ModelRequest request = ModelRequest.builder().build();
    ModelResponse response = interceptor.interceptModel(request, handler);

    assertEquals(2, attemptCount.get(), "Should call twice (fail then success)");
    assertEquals("Success on retry", ((AssistantMessage) response.getMessage()).getText());
}
```

**Sources:** [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java:54-76]()

---

