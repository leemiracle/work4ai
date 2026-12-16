<!-- source: DeepWiki mcp.deepwiki.com · repo PatrickJS/awesome-cursorrules · page 5 Backend Development Rules · fetched 2026-11-19 -->

# Backend Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules-new/node-express.mdc](rules-new/node-express.mdc)
- [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)
- [rules/aspnet-abp-cursorrules-prompt-file/README.md](rules/aspnet-abp-cursorrules-prompt-file/README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules](rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md](rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md)

</details>



This document outlines the best practices, patterns, and guidelines for backend development using various frameworks and technologies supported in the awesome-cursorrules repository. It focuses on architectural principles, code organization, and framework-specific conventions to ensure high-quality, maintainable backend implementations. For specific language-based rules, see [Language-Specific Rules](#7).

Sources: [README.md:96-126]()

## Backend Development Framework Overview

The awesome-cursorrules repository supports various backend development frameworks and technologies, each with its own set of best practices and conventions. The following diagram illustrates the primary backend technologies covered:

```mermaid
graph TD
    A["Backend Development"] --> B["Traditional Frameworks"]
    A --> C["Serverless & BaaS"]
    
    B --> D["Node.js/Express"]
    B --> E["ASP.NET Core/ABP"]
    B --> F["Python Backends"]
    
    F --> G["FastAPI"]
    F --> H["Django & Flask"]
    F --> I["Python LLM/ML"]
    
    C --> J["Convex"]
    C --> K["Netlify Functions"]
    
    D --> L["API Controllers"]
    D --> M["Middleware"]
    D --> N["Database Connectors"]
    
    E --> O["Application Services"]
    E --> P["Domain Services"]
    E --> Q["Repositories"]
    
    G --> R["Pydantic Models"]
    G --> S["Dependency Injection"]
    G --> T["Async Handlers"]
    
    J --> U["Queries & Mutations"]
    J --> V["Actions"]
    J --> W["Scheduled Jobs"]
    
    K --> X["Serverless Functions"]
    K --> Y["Edge Functions"]
    K --> Z["Background Functions"]
```

Sources: [README.md:97-126](), [rules/convex-cursorrules-prompt-file/.cursorrules:6-108](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:15-94](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:1-50](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:10-31]()

## Common Backend Architecture Principles

Regardless of the specific technology stack, backend systems should follow these core architectural principles:

```mermaid
flowchart TD
    A["Client Request"] --> B["API Gateway/Router"]
    B --> C["Request Validation"]
    C --> D["Authentication/Authorization"]
    D --> E["Controller/Handler"]
    E --> F["Business Logic Layer"]
    F --> G["Data Access Layer"]
    G --> H["Database"]
    
    F -->|"External Services"| I["Third-party APIs"]
    F -->|"Cache"| J["Cache Storage"]
    
    E --> K["Response Formatting"]
    K --> L["Error Handling"]
    L --> M["Client Response"]
    
    subgraph "Cross-Cutting Concerns"
        N["Logging"]
        O["Monitoring"]
        P["Configuration"]
        Q["Security"]
    end
    
    N -.-> B & C & D & E & F & G
    O -.-> B & C & D & E & F & G
    P -.-> B & C & D & E & F & G
    Q -.-> B & C & D & E & F & G
```

### Key Backend Development Principles Table

| Principle | Description | Implementation Examples |
|-----------|-------------|-------------------------|
| Separation of Concerns | Divide your application into distinct functional layers | Routes, controllers, services, repositories |
| Single Responsibility | Each module should have one reason to change | Service classes with focused functionality |
| Dependency Injection | Pass dependencies rather than creating them | Constructor injection, IoC containers |
| Error Handling | Implement consistent error management | Global error handlers, typed exceptions |
| Input Validation | Verify and sanitize all external data | Request validators, schema validation |
| Asynchronous Operations | Handle I/O bound operations efficiently | Async/await patterns, non-blocking code |
| Security First | Implement security at all layers | Authentication, authorization, input sanitization |
| Testing | Ensure code quality through comprehensive tests | Unit, integration, and e2e tests |

Sources: [rules/node-express.mdc:8-23](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:5-12](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:40-47]()

## Node.js and Express.js Guidelines

Node.js with Express is one of the most popular frameworks for building RESTful APIs and web applications.

### Project Structure

Proper organization of Node.js/Express projects is crucial for maintainability:

```mermaid
graph TD
    A["project_root/"] --> B["src/"]
    A --> C["tests/"]
    A --> D["config/"]
    A --> E["package.json"]
    A --> F[".env.example"]
    
    B --> G["api/"]
    B --> H["middleware/"]
    B --> I["services/"]
    B --> J["models/"]
    B --> K["utils/"]
    B --> L["app.js"]
    B --> M["server.js"]
    
    G --> N["routes/"]
    G --> O["controllers/"]
    G --> P["validators/"]
    
    N --> Q["userRoutes.js"]
    N --> R["productRoutes.js"]
    
    O --> S["userController.js"]
    O --> T["productController.js"]
    
    I --> U["userService.js"]
    I --> V["productService.js"]
    
    J --> W["userModel.js"]
    J --> X["productModel.js"]
```

### Express API Design Patterns

```javascript
// Route definition
app.use('/api/v1/users', userRoutes);

// Controller method
const getUser = async (req, res, next) => {
  try {
    const user = await userService.findById(req.params.id);
    if (!user) {
      return res.status(404).json({ message: 'User not found' });
    }
    return res.status(200).json(user);
  } catch (error) {
    return next(error);
  }
};

// Service method
const findById = async (id) => {
  return await User.findById(id);
};
```

### Express Middleware Patterns

| Middleware Type | Purpose | Examples |
|-----------------|---------|----------|
| Application-level | Applied to entire app | `app.use(express.json())` |
| Router-level | Applied to specific routes | `router.use(authMiddleware)` |
| Error-handling | Process errors | `(err, req, res, next) => {}` |
| Built-in | Express provided | `express.static()` |
| Third-party | External functionality | `cors()`, `helmet()` |
| Custom | Application-specific | Authentication, logging |

Sources: [rules-new/node-express.mdc:8-86]()

## ASP.NET Core with ABP Framework

The ABP Framework is a comprehensive application framework built on top of ASP.NET Core, providing a modular, domain-driven architecture.

### ABP Application Architecture

```mermaid
graph TD
    A["Client Application"] --> B["HttpApi.Host"]
    
    B --> C["HttpApi Module"]
    C --> D["Application Module"]
    D --> E["Domain Module"]
    E --> F["Domain.Shared Module"]
    D --> G["EntityFrameworkCore Module"]
    G --> H["Database"]
    
    subgraph "Application Layers"
        C["HttpApi"]
        D["Application"]
        E["Domain"]
        G["EntityFrameworkCore"]
    end
```

### ABP Module Structure

| Module | Responsibility | Key Components |
|--------|----------------|----------------|
| *.Domain.Shared | Shared constants, enums | Enums, constants, localization |
| *.Domain | Entities, business rules | Entities, domain services, specifications |
| *.Application.Contracts | DTOs, interfaces | DTOs, application service interfaces |
| *.Application | Business logic | Application services, validations |
| *.EntityFrameworkCore | Data access | DbContext, repositories, migrations |
| *.HttpApi | API endpoints | Controllers, filters |
| *.HttpApi.Host | Host application | Program.cs, appsettings.json |

### ABP Code Conventions

```csharp
// Application service
public class ProductAppService : ApplicationService, IProductAppService
{
    private readonly IRepository<Product, Guid> _productRepository;
    
    public ProductAppService(IRepository<Product, Guid> productRepository)
    {
        _productRepository = productRepository;
    }
    
    public async Task<ProductDto> GetAsync(Guid id)
    {
        var product = await _productRepository.GetAsync(id);
        return ObjectMapper.Map<Product, ProductDto>(product);
    }
}

// Entity
public class Product : AuditedAggregateRoot<Guid>
{
    public string Name { get; private set; }
    public decimal Price { get; private set; }
    
    protected Product() { }
    
    public Product(Guid id, string name, decimal price) : base(id)
    {
        SetName(name);
        SetPrice(price);
    }
    
    public void SetName(string name)
    {
        Name = Check.NotNullOrWhiteSpace(name, nameof(name));
    }
    
    public void SetPrice(decimal price)
    {
        Price = Check.Positive(price, nameof(price));
    }
}
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:1-91]()

## Python Backend Frameworks

Python offers several powerful frameworks for backend development, with FastAPI being particularly popular for modern API development.

### FastAPI Application Structure

```mermaid
graph TD
    A["app/"] --> B["main.py"]
    A --> C["api/"]
    A --> D["core/"]
    A --> E["models/"]
    A --> F["schemas/"]
    A --> G["services/"]
    A --> H["utils/"]
    
    C --> I["endpoints/"]
    I --> J["user.py"]
    I --> K["product.py"]
    I --> L["auth.py"]
    
    D --> M["config.py"]
    D --> N["security.py"]
    D --> O["dependencies.py"]
    
    E --> P["user.py"]
    E --> Q["product.py"]
    
    F --> R["user.py"]
    F --> S["product.py"]
    
    G --> T["user_service.py"]
    G --> U["product_service.py"]
```

### FastAPI Code Patterns

```python
# Router definition
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.user import User, UserCreate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user_service = UserService(db)
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/", response_model=User)
async def create_user(user_create: UserCreate, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.create_user(user_create)
```

### Python Backend Best Practices Table

| Category | Best Practice | Implementation |
|----------|---------------|----------------|
| API Design | Use Pydantic for validation | Define Pydantic models for requests/responses |
| Async | Use async/await for I/O operations | `async def` functions with `await` for DB/HTTP calls |
| Dependency Injection | Use FastAPI's DI system | `Depends()` for services and database access |
| Error Handling | Use proper HTTP exceptions | `raise HTTPException(status_code=404, detail="Not found")` |
| Database | Use async ORM for DB operations | SQLAlchemy 2.0+ with async support |
| Testing | Write comprehensive tests | pytest with async support |
| Typing | Use strict type annotations | Add type hints to all functions and variables |
| Documentation | Auto-generate API docs | Use docstrings and FastAPI's built-in Swagger/ReDoc |

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:12-31](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:73-82]()

## Serverless Backend Development

Serverless architectures allow developers to build and run applications without managing servers, focusing on individual functions that respond to events.

### Convex Development Model

Convex is a Backend-as-a-Service (BaaS) platform that provides a serverless database and backend runtime.

```mermaid
graph TD
    A["Convex Application"] --> B["Queries"]
    A --> C["Mutations"]
    A --> D["Actions"]
    A --> E["Scheduled Functions"]
    
    B --> F["Database Read Operations"]
    C --> G["Database Write Operations"]
    D --> H["External API Calls"]
    E --> I["Background Processing"]
    
    J["Client"] --> B
    J --> C
    J --> D
    
    subgraph "Database"
        K["Tables"]
        L["Indexes"]
        M["Schemas"]
    end
    
    F --> K
    G --> K
    K --> L
```

#### Convex Function Types

| Function Type | Purpose | Key Features |
|---------------|---------|--------------|
| Query | Read data from database | Read-only, optimized for caching |
| Mutation | Write data to database | Transactional, ACID compliant |
| Action | Interact with external services | Can call queries and mutations |
| Internal Functions | Private backend logic | Not exposed to clients |
| Scheduled Functions | Time-based execution | Cron-like scheduling |

#### Convex Code Example

```typescript
// Query
export const listMessages = query({
  args: {
    channelId: v.id("channels"),
  },
  returns: v.array(
    v.object({
      _id: v.id("messages"),
      _creationTime: v.number(),
      channelId: v.id("channels"),
      authorId: v.optional(v.id("users")),
      content: v.string(),
    }),
  ),
  handler: async (ctx, args) => {
    const messages = await ctx.db
      .query("messages")
      .withIndex("by_channel", (q) => q.eq("channelId", args.channelId))
      .order("desc")
      .take(10);
    return messages;
  },
});

// Mutation
export const sendMessage = mutation({
  args: {
    channelId: v.id("channels"),
    authorId: v.id("users"),
    content: v.string(),
  },
  returns: v.null(),
  handler: async (ctx, args) => {
    await ctx.db.insert("messages", {
      channelId: args.channelId,
      authorId: args.authorId,
      content: args.content,
    });
    return null;
  },
});
```

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:6-135](), [rules/convex-cursorrules-prompt-file/.cursorrules:429-646]()

### Netlify Functions Architecture

Netlify provides various types of serverless functions for different use cases.

```mermaid
graph TD
    A["Netlify Site"] --> B["Serverless Functions"]
    A --> C["Edge Functions"]
    A --> D["Background Functions"]
    A --> E["Scheduled Functions"]
    
    B --> F["API Endpoints"]
    C --> G["Request/Response Modification"]
    D --> H["Long-Running Tasks"]
    E --> I["Scheduled Tasks"]
    
    J["Client"] --> B
    J --> C
    
    K["Netlify.toml"] --> B
    K --> C
    K --> D
    K --> E
    
    L["Netlify Blobs"] --> B
    L --> D
    L --> E
```

#### Netlify Function Types Comparison

| Function Type | Purpose | Execution Environment | Timeout | Use Case |
|---------------|---------|------------------------|---------|----------|
| Serverless Functions | API endpoints | Node.js | 10s | Transactional server/API requests |
| Edge Functions | Request/response modification | Deno | 50ms | Modify requests/responses at edge |
| Background Functions | Long-running tasks | Node.js | 15min | Asynchronous processing |
| Scheduled Functions | Time-based execution | Node.js | 30s | Regular maintenance tasks |

#### Netlify Function Code Example

```typescript
// Serverless Function
import type { Context } from "@netlify/functions";

export default async (req: Request, context: Context) => {
  return new Response(JSON.stringify({ message: "Hello, world!" }), {
    headers: { "Content-Type": "application/json" }
  });
};

export const config = {
  path: "/api/hello"
};

// Edge Function
export default async (req: Request, context: Context) => {
  const response = await context.next();
  const text = await response.text();
  const modified = text.replace("Hello", "Hello from the edge!");
  return new Response(modified, response);
};

export const config = {
  path: "/*",
  excludedPath: "/api/*"
};
```

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:15-45](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:109-162](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:304-327]()

## Database and API Integration

Effective backend systems require robust database and API integration strategies.

### Database Access Patterns

```mermaid
graph TD
    A["Backend Service"] --> B["Repository/DAL"]
    B --> C["ORM/ODM"]
    C --> D["Connection Pool"]
    D --> E["Database"]
    
    F["Query Builder"] --> C
    G["Raw Queries"] --> C
    H["Stored Procedures"] --> E
    
    subgraph "Performance Optimization"
        I["Caching"]
        J["Indexing"]
        K["Query Optimization"]
        L["Connection Pooling"]
    end
    
    I --> B
    J --> E
    K --> C
    L --> D
```

### API Integration Patterns

| Pattern | Description | Implementation |
|---------|-------------|----------------|
| API Gateway | Central entry point for all API requests | Express Router, API Management tools |
| Circuit Breaker | Prevent cascading failures | Circuit breaker libraries |
| Retry with Backoff | Retry failed requests with exponential delay | Retry middleware |
| Caching | Cache API responses | Redis, in-memory cache |
| Rate Limiting | Limit request frequency | Rate limiting middleware |
| API Versioning | Support multiple API versions | URL prefixes, headers |
| Content Negotiation | Support multiple response formats | Accept header processing |

Sources: [rules-new/node-express.mdc:32-39](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:68-70]()

## Authentication and Security

Authentication and security are critical aspects of backend development.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Auth as "Authentication Service"
    participant API as "API Service"
    participant DB as "Database"

    Client->>Auth: Login Request
    Auth->>DB: Validate Credentials
    DB-->>Auth: User Data
    Auth-->>Client: Auth Token

    Client->>API: Request with Auth Token
    API->>Auth: Validate Token
    Auth-->>API: Token Valid + User Info
    API->>DB: Fetch Requested Data
    DB-->>API: Data
    API-->>Client: Response with Data
```

### Security Best Practices Table

| Category | Practice | Implementation |
|----------|----------|----------------|
| Authentication | Use JWT with proper expiration | Set short-lived access tokens with refresh tokens |
| Password Storage | Use strong hashing algorithms | bcrypt, Argon2, PBKDF2 |
| Authorization | Implement role-based access control | Define permission-based roles |
| Input Validation | Validate all input data | Use schema validation, whitelist valid inputs |
| HTTPS | Enforce HTTPS for all traffic | Redirect HTTP to HTTPS, HSTS |
| CORS | Configure proper CORS policy | Allow specific origins, methods, headers |
| Security Headers | Set appropriate security headers | CSP, HSTS, X-Content-Type-Options |
| Rate Limiting | Prevent abuse | Implement per-IP, per-user rate limits |
| Secrets Management | Properly store secrets | Use environment variables, secret managers |
| Dependency Security | Keep dependencies updated | Use vulnerability scanning tools |

Sources: [rules-new/node-express.mdc:40-46](), [rules-new/node-express.mdc:48-55](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:80-85]()

## Performance Optimization

Optimizing backend performance is essential for providing a responsive user experience.

### Performance Optimization Strategies

```mermaid
graph TD
    A["Performance Optimization"] --> B["Caching"]
    A --> C["Database Optimization"]
    A --> D["Asynchronous Processing"]
    A --> E["Load Balancing"]
    A --> F["CDN Usage"]
    
    B --> G["Response Caching"]
    B --> H["Data Caching"]
    B --> I["Distributed Caching"]
    
    C --> J["Indexing"]
    C --> K["Query Optimization"]
    C --> L["Connection Pooling"]
    C --> M["Database Sharding"]
    
    D --> N["Async/Await Patterns"]
    D --> O["Message Queues"]
    D --> P["Background Processing"]
    
    E --> Q["Horizontal Scaling"]
    E --> R["Load Distribution"]
```

### Performance Optimization Table

| Technique | Description | Implementation |
|-----------|-------------|----------------|
| Caching | Store and reuse computation results | Redis, in-memory cache, CDN |
| Database Optimization | Improve database performance | Indexing, query optimization, denormalization |
| Connection Pooling | Reuse database connections | Database connection pools |
| Asynchronous Processing | Non-blocking execution | Async/await, background processing |
| Load Balancing | Distribute traffic across servers | Load balancers, horizontal scaling |
| Compression | Reduce response size | gzip, Brotli compression |
| Pagination | Limit result set size | Offset/limit or cursor-based pagination |
| Query Batching | Combine multiple queries | GraphQL batching, data loaders |

Sources: [rules-new/node-express.mdc:56-62](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:43-47](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:64-72]()

## Testing and Deployment

Comprehensive testing and reliable deployment processes are essential for quality backend development.

### Testing Types

```mermaid
graph TD
    A["Testing Strategy"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["End-to-End Tests"]
    A --> E["Performance Tests"]
    A --> F["Security Tests"]
    
    B --> G["Test Individual Components"]
    C --> H["Test Component Interactions"]
    D --> I["Test Complete Workflows"]
    E --> J["Test System Performance"]
    F --> K["Test Security Vulnerabilities"]
    
    subgraph "Testing Tools"
        L["Jest/Mocha"]
        M["Supertest"]
        N["Cypress/Playwright"]
        O["JMeter/k6"]
        P["OWASP ZAP"]
    end
    
    G --> L
    H --> M
    I --> N
    J --> O
    K --> P
```

### CI/CD Pipeline

```mermaid
graph LR
    A["Code Commit"] --> B["Build"]
    B --> C["Unit Tests"]
    C --> D["Integration Tests"]
    D --> E["Security Scan"]
    E --> F["Performance Tests"]
    F --> G["Staging Deployment"]
    G --> H["E2E Tests"]
    H --> I["Production Deployment"]
    I --> J["Monitoring"]
```

### Deployment Best Practices Table

| Practice | Description | Implementation |
|----------|-------------|----------------|
| Infrastructure as Code | Manage infrastructure via code | Terraform, CloudFormation, Pulumi |
| Containerization | Package applications with dependencies | Docker, Kubernetes |
| CI/CD Pipeline | Automate build, test, deployment | GitHub Actions, Jenkins, GitLab CI |
| Environment Parity | Ensure similar environments | Docker Compose, Kubernetes |
| Blue-Green Deployment | Zero-downtime deployments | Swap traffic between environments |
| Canary Releases | Gradual rollout to subset of users | Progressive traffic shifting |
| Rollback Plan | Ability to revert deployments | Version control for deployments |
| Monitoring | Track application health | Prometheus, Grafana, ELK stack |
| Logging | Centralized log management | ELK stack, Fluentd, Loki |
| Alerting | Notify about issues | PagerDuty, OpsGenie, Alertmanager |

Sources: [rules-new/node-express.mdc:64-71](), [rules-new/node-express.mdc:72-79](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:74-79]()

## Summary

This document has provided an overview of backend development rules for various frameworks and technologies, including traditional frameworks like Node.js/Express and ASP.NET ABP, as well as serverless options like Convex and Netlify. By following these guidelines and best practices, developers can build robust, secure, and performant backend systems that meet modern application requirements.

Always refer to framework-specific documentation for the most up-to-date guidance, as best practices may evolve over time.

Sources: [README.md:96-126]()

---

