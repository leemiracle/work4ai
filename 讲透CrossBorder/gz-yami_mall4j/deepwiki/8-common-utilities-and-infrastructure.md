<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 8 Common Utilities and Infrastructure · fetched 2026-11-17 -->

# Common Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java)
- [yami-shop-admin/src/main/resources/logback/logback-dev.xml](yami-shop-admin/src/main/resources/logback/logback-dev.xml)
- [yami-shop-admin/src/main/resources/logback/logback-prod.xml](yami-shop-admin/src/main/resources/logback/logback-prod.xml)
- [yami-shop-api/src/main/resources/logback/logback-dev.xml](yami-shop-api/src/main/resources/logback/logback-dev.xml)
- [yami-shop-api/src/main/resources/logback/logback-prod.xml](yami-shop-api/src/main/resources/logback/logback-prod.xml)
- [yami-shop-common/pom.xml](yami-shop-common/pom.xml)
- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java](yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java](yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java](yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java)
- [yami-shop-common/src/main/resources/shop.properties](yami-shop-common/src/main/resources/shop.properties)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java](yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java)

</details>



This page documents the common utilities and shared infrastructure components of the Mall4j e-commerce system. These components provide essential services and functionality that are used across different modules of the application, ensuring consistency, reliability, and code reusability.

For information about specific administrative features, see [Administrative Features](#7). For details about developer setup, see [Developer Setup](#9).

## Table of Components

| Component | Description | Key Files |
|-----------|-------------|-----------|
| File Upload System | Handles image and file storage using local or cloud storage options | `FileUploadConfig.java`, `shop.properties` |
| Logging System | Configures logging for different environments | Logback configuration files |
| Caching Mechanism | Implements Redis-based caching for improved performance | `IndexImgServiceImpl.java` |
| External Utilities | Third-party libraries and tools used throughout the system | `pom.xml` |
| Captcha System | Sliding puzzle captcha for security | `CaptchaConfig.java` |

## System Architecture Overview

```mermaid
flowchart TD
    subgraph "Common Utilities"
        FileUpload["File Upload System"]
        Logging["Logging System"]
        Caching["Caching Mechanism"]
        Captcha["Captcha System"]
    end

    subgraph "External Utilities"
        Hutool["Hutool Utilities"]
        Guava["Guava Library"]
        Redisson["Redisson Redis Client"]
        MyBatisPlus["MyBatis-Plus"]
        QiniuSDK["Qiniu SDK"]
        AliSms["Aliyun SMS"]
    end

    subgraph "Storage Options"
        Local["Local File Storage"]
        Qiniu["Qiniu Cloud Storage"]
    end
    
    FileUpload --> Local
    FileUpload --> Qiniu
    FileUpload -.-> QiniuSDK
    
    Backend["Backend Services"] --> FileUpload
    Backend --> Logging
    Backend --> Caching
    Backend --> Captcha
    
    Caching -.-> Redisson
```

Sources: [pom.xml:1-203](), [yami-shop-common/pom.xml:1-77](), [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:1-82]()

## File Upload System

The Mall4j system supports two methods for file storage:

1. **Local file storage**: Files are stored on the local filesystem
2. **Qiniu Cloud storage**: Files are uploaded to Qiniu Cloud OSS

The configuration for file storage is defined in `shop.properties` and can be selected using the `shop.imgUpload.uploadType` parameter:

```mermaid
flowchart TD
    subgraph "File Upload Configuration"
        Config["FileUploadConfig"]
        QiniuBean["Qiniu Bean"]
        ImgUploadBean["ImgUpload Bean"]
        QiniuZoneEnum["QiniuZone Enum"]
    end

    subgraph "Storage Implementation"
        UploadManager["UploadManager"]
        Auth["Auth"]
        BucketManager["BucketManager"]
    end

    subgraph "Storage Options"
        Local["Local Storage<br>Type=1"]
        QiniuCloud["Qiniu Cloud<br>Type=2"]
    end

    Config --> QiniuBean
    Config --> QiniuZoneEnum
    Config --> UploadManager
    Config --> Auth
    Config --> BucketManager
    
    ImgUploadBean --> Local
    ImgUploadBean --> QiniuCloud
    
    UploadRequest["Upload Request"] --> Config
    Config --> |"uploadType=1"| Local
    Config --> |"uploadType=2"| QiniuCloud
```

### Configuration Parameters

The file upload configuration is controlled by the following properties:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `shop.imgUpload.uploadType` | Upload type (1: Local, 2: Qiniu Cloud) | 2 |
| `shop.imgUpload.imagePath` | Local storage path | D:/Mall4j/IMG/ |
| `shop.imgUpload.resourceUrl` | Local resource URL | http://localhost:8085/mall4j/img/ |
| `shop.qiniu.accessKey` | Qiniu access key | - |
| `shop.qiniu.secretKey` | Qiniu secret key | - |
| `shop.qiniu.bucket` | Qiniu bucket name | - |
| `shop.qiniu.resourcesUrl` | Qiniu resources URL | https://img.mall4j.com/ |
| `shop.qiniu.zone` | Qiniu server zone | HUA_NAN |

Sources: [yami-shop-common/src/main/resources/shop.properties:1-20](), [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:11-82](), [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java:1-33](), [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java:1-40]()

### Qiniu Zone Configuration

The system supports multiple Qiniu Cloud zones for different geographic regions:

- `HUA_DONG` - East China
- `HUA_BEI` - North China
- `HUA_NAN` - South China
- `BEI_MEI` - North America
- `XIN_JIA_PO` - Singapore

The zone is configured in the `FileUploadConfig` class:

```java
@Bean
public com.qiniu.storage.Configuration qiniuConfig() {
    Zone zone = null;
    if (Objects.equals(qiniu.getZone(), QiniuZone.HUA_BEI)) {
        zone = Zone.huabei();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.HUA_DONG)) {
        zone = Zone.huadong();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.HUA_NAN)) {
        zone = Zone.huanan();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.BEI_MEI)) {
        zone = Zone.beimei();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.XIN_JIA_PO)) {
        zone = Zone.xinjiapo();
    }
    return new com.qiniu.storage.Configuration(zone);
}
```

Sources: [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:38-56](), [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java:1-40]()

## Logging System

The Mall4j system uses Logback for logging with different configurations for development and production environments.

```mermaid
flowchart TD
    subgraph "Logging Configuration"
        DevConfig["logback-dev.xml"]
        ProdConfig["logback-prod.xml"]
    end

    subgraph "Log Levels"
        Info["INFO Level<br>Default"]
        Debug["DEBUG Level<br>com.yami.shop"]
        Off["OFF Level<br>Swagger related"]
    end

    subgraph "Production Appenders"
        Console["Console Appender"]
        FileAppender["File Appender"]
        RollingPolicy["SizeAndTimeBasedRollingPolicy"]
    end

    DevConfig --> Console
    DevConfig --> Info
    DevConfig --> Debug
    DevConfig --> Off
    
    ProdConfig --> Console
    ProdConfig --> FileAppender
    ProdConfig --> Info
    ProdConfig --> Debug
    ProdConfig --> Off
    
    FileAppender --> RollingPolicy
```

### Development Configuration

In development mode, logs are output only to the console with the following log levels:
- `INFO` level for root logger
- `DEBUG` level for `com.yami.shop` packages
- `OFF` level for Swagger-related logs

Sources: [yami-shop-api/src/main/resources/logback/logback-dev.xml:1-16](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml:1-16]()

### Production Configuration

In production mode, logs are output to both console and files with rolling policies:

- Log files are stored in `/opt/projects/yami-shops/log/`
- Files are rolled based on size (50MB) and time (daily)
- Logs are archived with a maximum history of 30 days
- Compressed with gzip

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:1-40](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:1-40]()

## Caching Mechanism

The Mall4j system uses Redis for caching through Spring Cache annotations and Redisson.

```mermaid
flowchart TD
    subgraph "Caching Components"
        SpringCache["Spring Cache"]
        RedisCache["Redis Cache"]
        Redisson["Redisson Client"]
    end

    subgraph "Cache Operations"
        Cacheable["@Cacheable<br>Cache Data"]
        CacheEvict["@CacheEvict<br>Invalidate Cache"]
    end

    subgraph "Example Implementation"
        IndexImgService["IndexImgService"]
        ListIndexImg["listIndexImg()<br>@Cacheable"]
        RemoveCache["removeIndexImgCache()<br>@CacheEvict"]
    end

    SpringCache --> RedisCache
    SpringCache --> Cacheable
    SpringCache --> CacheEvict
    RedisCache --> Redisson
    
    IndexImgService --> ListIndexImg
    IndexImgService --> RemoveCache
    ListIndexImg --> Cacheable
    RemoveCache --> CacheEvict
```

### Caching Example: Index Images

The `IndexImgService` provides a good example of caching implementation:

1. **Cache Data Retrieval**: The `listIndexImg()` method is annotated with `@Cacheable`
2. **Cache Invalidation**: The `removeIndexImgCache()` method is annotated with `@CacheEvict`

When image data changes (create, update, delete), the cache is invalidated to ensure data consistency:

```java
@Override
@Cacheable(cacheNames = "indexImg", key = "'indexImg'")
public List<IndexImg> listIndexImg() {
    return indexImgMapper.listIndexImg();
}

@Override
@CacheEvict(cacheNames = "indexImg", key = "'indexImg'")
public void removeIndexImgCache() {
}
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java:1-41](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:1-51](), [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java:82-110]()

## External Libraries and Utilities

The Mall4j system leverages various third-party libraries to provide additional functionality. These dependencies are defined in the root `pom.xml` file.

### Key Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| Spring Boot | 3.4.2 | Core application framework |
| Hutool | 5.8.35 | Comprehensive utility toolkit |
| Guava | 33.4.0-jre | Google's core libraries |
| Qiniu Java SDK | 7.12.1 | Cloud storage integration |
| MyBatis-Plus | 3.5.10.1 | Enhanced MyBatis framework |
| Redisson | 3.44.0 | Redis client with distributed objects |
| Aliyun SDK | 4.3.9/1.1.0 | Aliyun cloud services and SMS |
| Knife4j | 4.5.0 | API documentation |
| SA-Token | 1.40.0 | Authentication framework |

### Dependency Management

The project uses Maven for dependency management with a parent-child module structure:

```mermaid
flowchart TD
    subgraph "Project Structure"
        Parent["yami-shop<br>Parent POM"]
        
        subgraph "Modules"
            Common["yami-shop-common<br>Shared Utilities"]
            Bean["yami-shop-bean<br>Data Models"]
            Service["yami-shop-service<br>Business Logic"]
            Security["yami-shop-security<br>Authentication"]
            Api["yami-shop-api<br>API Endpoints"]
            Admin["yami-shop-admin<br>Admin Endpoints"]
            Sys["yami-shop-sys<br>System Management"]
        end
    end
    
    Parent --> Common
    Parent --> Bean
    Parent --> Service
    Parent --> Security
    Parent --> Api
    Parent --> Admin
    Parent --> Sys
    
    Common --> |"depends on"| Bean
    Service --> |"depends on"| Common
    Service --> |"depends on"| Bean
    Api --> |"depends on"| Service
    Admin --> |"depends on"| Service
    Security --> |"depends on"| Common
```

Sources: [pom.xml:1-203](), [yami-shop-common/pom.xml:1-77]()

## Captcha System

The Mall4j system implements a sliding puzzle captcha for enhanced security during authentication.

```mermaid
flowchart TD
    subgraph "Captcha Configuration"
        CaptchaConfig["CaptchaConfig"]
        CaptchaService["CaptchaService"]
        CaptchaServiceFactory["CaptchaServiceFactory"]
    end

    subgraph "Captcha Resources"
        OriginalImages["Original Images"]
        SlidingBlockImages["Sliding Block Images"]
        ResourceResolver["PathMatchingResourcePatternResolver"]
    end

    subgraph "Storage"
        RedisStore["Redis Cache Store"]
    end

    CaptchaConfig --> CaptchaServiceFactory
    CaptchaServiceFactory --> CaptchaService
    CaptchaConfig --> ResourceResolver
    ResourceResolver --> OriginalImages
    ResourceResolver --> SlidingBlockImages
    CaptchaService --> RedisStore
```

### Captcha Implementation

The captcha configuration:

1. Uses Redis for cache storage
2. Implements block puzzle sliding verification
3. Loads puzzle images from the classpath
4. Initializes base images at startup

The captcha images are stored in Redis for efficiency and to ensure consistent operation across multiple instances.

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java:1-77]()

## Cross-Cutting Concerns

The common utilities and infrastructure components address several cross-cutting concerns:

1. **Security**: Through captcha verification and file upload validation
2. **Performance**: Through Redis caching and efficient file storage
3. **Scalability**: Through support for cloud storage and distributed caching
4. **Observability**: Through comprehensive logging configuration
5. **Developer Experience**: Through utility libraries and common abstractions

These components form the foundation of the Mall4j system, providing essential services that other modules build upon.

---

