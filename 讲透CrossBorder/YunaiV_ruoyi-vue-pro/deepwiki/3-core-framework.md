<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 3 Core Framework · fetched 2026-11-17 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.image/common/erp-feature.png](.image/common/erp-feature.png)
- [yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/enums/DocumentEnum.java](yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/enums/DocumentEnum.java)
- [yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/exception/enums/ServiceErrorCodeRange.java](yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/exception/enums/ServiceErrorCodeRange.java)
- [yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/db/DataPermissionRuleHandler.java](yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/db/DataPermissionRuleHandler.java)
- [yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/util/DataPermissionUtils.java](yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/util/DataPermissionUtils.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/TenantProperties.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/TenantProperties.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/context/TenantContextHolder.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/context/TenantContextHolder.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/redis/TenantRedisCacheManager.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/redis/TenantRedisCacheManager.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/security/TenantSecurityWebFilter.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/security/TenantSecurityWebFilter.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/web/TenantVisitContextInterceptor.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/web/TenantVisitContextInterceptor.java)
- [yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java](yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java)
- [yudao-framework/yudao-spring-boot-starter-protection/pom.xml](yudao-framework/yudao-spring-boot-starter-protection/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/lock4j/config/YudaoLock4jConfiguration.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/lock4j/config/YudaoLock4jConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/lock4j/core/Lock4jRedisKeyConstants.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/lock4j/core/Lock4jRedisKeyConstants.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/config/YudaoApiSignatureAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/config/YudaoApiSignatureAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/core/annotation/ApiSignature.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/core/annotation/ApiSignature.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/core/aop/ApiSignatureAspect.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/core/aop/ApiSignatureAspect.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/core/redis/ApiSignatureRedisDAO.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/core/redis/ApiSignatureRedisDAO.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/package-info.java](yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/signature/package-info.java)
- [yudao-framework/yudao-spring-boot-starter-protection/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](yudao-framework/yudao-spring-boot-starter-protection/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [yudao-framework/yudao-spring-boot-starter-protection/src/test/java/cn/iocoder/yudao/framework/signature/core/ApiSignatureTest.java](yudao-framework/yudao-spring-boot-starter-protection/src/test/java/cn/iocoder/yudao/framework/signature/core/ApiSignatureTest.java)
- [yudao-framework/yudao-spring-boot-starter-redis/pom.xml](yudao-framework/yudao-spring-boot-starter-redis/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheProperties.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheProperties.java)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoRedisAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoRedisAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/core/TimeoutRedisCacheManager.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/core/TimeoutRedisCacheManager.java)
- [yudao-framework/yudao-spring-boot-starter-security/src/main/java/cn/iocoder/yudao/framework/operatelog/core/service/LogRecordServiceImpl.java](yudao-framework/yudao-spring-boot-starter-security/src/main/java/cn/iocoder/yudao/framework/operatelog/core/service/LogRecordServiceImpl.java)
- [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbAndRedisUnitTest.java](yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbAndRedisUnitTest.java)
- [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbUnitTest.java](yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbUnitTest.java)
- [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseRedisUnitTest.java](yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseRedisUnitTest.java)
- [yudao-framework/yudao-spring-boot-starter-web/pom.xml](yudao-framework/yudao-spring-boot-starter-web/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/banner/core/BannerApplicationRunner.java](yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/banner/core/BannerApplicationRunner.java)
- [yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/swagger/config/YudaoSwaggerAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/swagger/config/YudaoSwaggerAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/web/core/handler/GlobalExceptionHandler.java](yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/web/core/handler/GlobalExceptionHandler.java)
- [yudao-server/src/main/java/cn/iocoder/yudao/server/controller/DefaultController.java](yudao-server/src/main/java/cn/iocoder/yudao/server/controller/DefaultController.java)
- [yudao-server/src/test/java/cn/iocoder/yudao/ProjectReactor.java](yudao-server/src/test/java/cn/iocoder/yudao/ProjectReactor.java)

</details>



## Purpose and Scope

The Core Framework (`yudao-framework`) provides a collection of reusable Spring Boot starter modules that implement cross-cutting concerns for the entire application. These starters encapsulate common technical capabilities such as data access, security, caching, messaging, and multi-tenancy, allowing business modules to focus on domain logic without reimplementing infrastructure concerns.

This document covers the overall architecture and organization of the framework layer. For detailed information on specific components, see:
- Data access configuration: [Data Access Layer - MyBatis Integration](#3.1)
- Utility classes and object mapping: [Common Utilities and Bean Conversion](#3.2)
- Authentication and authorization: [Security Framework and Authentication](#3.3)
- Error handling patterns: [Exception Handling and API Response Standards](#3.4)
- Cache management: [Caching Strategy and Redis Integration](#3.5)
- SaaS isolation: [Multi-Tenancy Architecture](#3.6)
- Async messaging: [Message Queue Abstraction](#3.7)

## Framework Module Architecture

The framework layer is organized as a Maven multi-module project containing 20+ Spring Boot starter modules. Each starter follows Spring Boot's auto-configuration conventions, automatically activating when its dependencies are present on the classpath.

```mermaid
graph TB
    subgraph "Framework Layer - yudao-framework"
        COMMON["yudao-common<br/>Base utilities, exceptions,<br/>enums, annotations"]
        
        subgraph "Infrastructure Starters"
            WEB["yudao-spring-boot-starter-web<br/>Spring MVC, REST API,<br/>Swagger, validation"]
            MYBATIS["yudao-spring-boot-starter-mybatis<br/>MyBatis-Plus, pagination,<br/>multi-datasource, field handlers"]
            REDIS["yudao-spring-boot-starter-redis<br/>RedisTemplate, cache abstraction,<br/>session management"]
            SECURITY["yudao-spring-boot-starter-security<br/>Spring Security, OAuth2 tokens,<br/>permission checks, operation logs"]
        end
        
        subgraph "Operational Starters"
            MQ["yudao-spring-boot-starter-mq<br/>Message queue abstraction<br/>RocketMQ/Kafka/RabbitMQ"]
            PROTECTION["yudao-spring-boot-starter-protection<br/>Rate limiting, idempotency,<br/>distributed locks"]
            TEST["yudao-spring-boot-starter-test<br/>Test utilities, mocks,<br/>embedded Redis"]
        end
        
        subgraph "Business Capability Starters"
            TENANT["yudao-spring-boot-starter-biz-tenant<br/>Multi-tenancy SQL interceptor,<br/>cache isolation, context propagation"]
            DATAPERM["yudao-spring-boot-starter-biz-data-permission<br/>Row-level data filtering"]
        end
    end
    
    WEB --> COMMON
    MYBATIS --> COMMON
    REDIS --> COMMON
    SECURITY --> COMMON
    SECURITY --> WEB
    MQ --> REDIS
    PROTECTION --> REDIS
    TEST --> MYBATIS
    TEST --> REDIS
    TENANT --> MYBATIS
    TENANT --> REDIS
    DATAPERM --> MYBATIS
```

**Sources:** [yudao-framework/yudao-spring-boot-starter-web/pom.xml:18-22](), [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:1-58]()

## Starter Module Catalog

The framework provides three categories of starters: infrastructure (framework extensions), operational (tooling/monitoring), and business capability (domain-specific cross-cutting concerns).

| Starter Module | Category | Purpose | Key Technologies |
|---------------|----------|---------|------------------|
| `yudao-common` | Core | Base utilities, exceptions, result wrappers | Hutool, Guava, Jackson |
| `yudao-spring-boot-starter-web` | Infrastructure | REST API framework and documentation | Spring MVC, Knife4j [yudao-framework/yudao-spring-boot-starter-web/pom.xml:42-48]() |
| `yudao-spring-boot-starter-mybatis` | Infrastructure | Data access with ORM and Join support | MyBatis-Plus, MyBatis-Plus-Join [yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java:14-18]() |
| `yudao-spring-boot-starter-redis` | Infrastructure | Cache management and TTL support | Redisson, Spring Cache [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheAutoConfiguration.java:27-30]() |
| `yudao-spring-boot-starter-security` | Infrastructure | Authentication and authorization | Spring Security [yudao-framework/yudao-spring-boot-starter-web/pom.xml:51-54]() |
| `yudao-spring-boot-starter-protection` | Operational | Service reliability (Distributed locks) | Lock4j [yudao-framework/yudao-spring-boot-starter-protection/src/main/java/cn/iocoder/yudao/framework/lock4j/config/YudaoLock4jConfiguration.java:1-10]() |
| `yudao-spring-boot-starter-test` | Operational | Unit testing with DB/Redis mocks | JUnit 5, Mockito [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbAndRedisUnitTest.java:27-30]() |
| `yudao-spring-boot-starter-biz-tenant` | Business | SaaS multi-tenancy isolation | MyBatis Interceptor [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:78-85]() |

## Spring Boot Auto-Configuration Pattern

Each starter module follows Spring Boot's auto-configuration conventions. For example, the Tenant starter uses `@AutoConfiguration` to wire up database interceptors and web filters:

```java
@AutoConfiguration
@ConditionalOnProperty(prefix = "yudao.tenant", value = "enable", matchIfMissing = true)
@EnableConfigurationProperties(TenantProperties.class)
public class YudaoTenantAutoConfiguration {
    // Bean definitions for TenantLineInnerInterceptor, TenantContextWebFilter, etc.
}
```
**Sources:** [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:55-58]()

### Auto-Configuration Components

1. **`core` package**: Contains the logic (e.g., `TenantRedisCacheManager` [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/redis/TenantRedisCacheManager.java:23]()).
2. **`config` package**: Contains the `@AutoConfiguration` classes that instantiate the core logic (e.g., `YudaoCacheAutoConfiguration` [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheAutoConfiguration.java:30]()).

## Request Processing Flow with Framework Components

When an HTTP request enters the application, it passes through framework layers that implement cross-cutting concerns.

```mermaid
flowchart TB
    START(["HTTP Request"]) --> TOMCAT["Tomcat ServletContainer"]
    
    TOMCAT --> TENANT_FILTER["TenantContextWebFilter<br/>Extract tenant_id from header"]
    
    TENANT_FILTER --> SECURITY_FILTER["TenantSecurityWebFilter<br/>Validate tenant access rights"]
    
    SECURITY_FILTER --> CONTROLLER["REST Controller<br/>@RestController"]
    
    CONTROLLER --> MYBATIS_INTERCEPTOR["TenantLineInnerInterceptor<br/>Inject WHERE tenant_id = ?"]
    
    MYBATIS_INTERCEPTOR --> DB[("Database")]
    
    DB --> CACHE_MANAGER["TenantRedisCacheManager<br/>Prefix Redis keys with tenant_id"]
    
    CACHE_MANAGER --> EXCEPTION_HANDLER["GlobalExceptionHandler<br/>Translate Exception to CommonResult"]
    
    EXCEPTION_HANDLER --> END(["HTTP Response JSON"])
```

### Framework Component Responsibilities

| Component | Responsibility | Code Entity |
|-----------|----------------|-------------|
| **Tenant Context** | Extracts tenant ID from headers | `TenantContextWebFilter` [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:90-95]() |
| **Tenant Security** | Validates if the user can access the tenant | `TenantSecurityWebFilter` [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/security/TenantSecurityWebFilter.java:65-70]() |
| **DB Isolation** | Appends tenant filtering to SQL | `TenantLineInnerInterceptor` [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:78-85]() |
| **Cache Isolation** | Suffixes Redis keys with tenant ID | `TenantRedisCacheManager` [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/redis/TenantRedisCacheManager.java:37-44]() |
| **Error Handling** | Standardizes API error responses | `GlobalExceptionHandler` [yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/web/core/handler/GlobalExceptionHandler.java:54-57]() |

## Framework Design Principles

1. **Pluggable Architecture**: Features like multi-tenancy can be disabled via properties like `yudao.tenant.enable=false` [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:56]().
2. **Standardized Responses**: All APIs return a `CommonResult` wrapper [yudao-framework/yudao-spring-boot-starter-web/src/main/java/cn/iocoder/yudao/framework/web/core/handler/GlobalExceptionHandler.java:77]().
3. **Enhanced Data Access**: `BaseMapperX` extends MyBatis-Plus to provide better pagination and join support [yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java:32]().
4. **Flexible Caching**: `TimeoutRedisCacheManager` allows defining TTL directly in the `@Cacheable` annotation using a `#` separator [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/core/TimeoutRedisCacheManager.java:21-25]().

## Next Steps

For implementation details of specific capabilities, refer to the subsection pages:

- [Data Access Layer - MyBatis Integration](#3.1) for database configuration and `BaseMapperX`.
- [Common Utilities and Bean Conversion](#3.2) for utility classes and `PageResult`.
- [Security Framework and Authentication](#3.3) for Spring Security integration.
- [Exception Handling and API Response Standards](#3.4) for `GlobalExceptionHandler` logic.
- [Caching Strategy and Redis Integration](#3.5) for `RedisCacheManager` customization.
- [Multi-Tenancy Architecture](#3.6) for deep-dive into `TenantContextHolder` and SQL interceptors.
- [Message Queue Abstraction](#3.7) for async messaging support.

---

