<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 9 Developer Setup · fetched 2026-11-17 -->

# Developer Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Dockerfile](db/Dockerfile)
- [doc/README.md](doc/README.md)
- [pom.xml](pom.xml)
- [yami-shop-admin/Dockerfile](yami-shop-admin/Dockerfile)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java)
- [yami-shop-admin/src/main/resources/application-docker.yml](yami-shop-admin/src/main/resources/application-docker.yml)
- [yami-shop-admin/src/main/resources/application-prod.yml](yami-shop-admin/src/main/resources/application-prod.yml)
- [yami-shop-api/Dockerfile](yami-shop-api/Dockerfile)
- [yami-shop-api/src/main/resources/application-docker.yml](yami-shop-api/src/main/resources/application-docker.yml)
- [yami-shop-common/pom.xml](yami-shop-common/pom.xml)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java](yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java)

</details>



## Purpose and Scope

This document provides a comprehensive guide for setting up the Mall4j e-commerce system for local development. It covers environment requirements, database configuration, backend services, and frontend applications to get the complete system running on your local machine.

## System Components and Setup Flow

```mermaid
flowchart TD
    subgraph "Setup Process"
        direction TB
        A["1. Prerequisites Installation"] --> B["2. Database Setup"]
        B --> C["3. Backend Configuration"]
        C --> D["4. Frontend Configuration"]
        D --> E["5. Service Startup"]
    end

    subgraph "System Components"
        direction TB
        backend["Backend Services"]
        frontend["Frontend Applications"]
        data["Data Layer"]
        
        backend --> |"Depends on"| data
        frontend --> |"Connects to"| backend
    end

    A -.-> backend
    A -.-> frontend
    A -.-> data
    B -.-> data
    C -.-> backend
    D -.-> frontend
    E -.-> backend
    E -.-> frontend
```

Sources: [pom.xml:10-18](), [doc/README.md:17-23]()

## 1. Prerequisites

### 1.1 Required Software

The Mall4j system requires the following minimum software versions:

| Software | Minimum Version | Purpose |
|----------|-----------------|---------|
| JDK      | 17              | Java runtime environment |
| MySQL    | 5.7+            | Database |
| Redis    | 4.0+            | Caching and session storage |
| Node.js  | 14-16           | Frontend development |
| Maven    | 3.6+            | Java dependency management |
| XXL-Job  | 2.4.0           | Task scheduling (optional) |

Sources: [doc/README.md:29-39](), [pom.xml:20-45]()

### 1.2 Project Structure

Mall4j is composed of several key modules:

```mermaid
graph TD
    subgraph "mall4j"
        yami-shop["Root Project (yami-shop)"]
        admin["yami-shop-admin<br>Admin API (port 8085)"]
        api["yami-shop-api<br>Customer API (port 8086)"]
        sys["yami-shop-sys"]
        common["yami-shop-common<br>Utilities"]
        bean["yami-shop-bean<br>Data Models"]
        service["yami-shop-service<br>Business Logic"]
        security["yami-shop-security<br>Authentication"]
    end

    subgraph "Frontend Projects"
        mall4v["mall4v<br>Vue Admin Panel"]
        mall4m["mall4m<br>Mini Program"]
        mall4uni["mall4uni<br>Uni-App H5"]
    end

    yami-shop --> admin
    yami-shop --> api
    yami-shop --> sys
    yami-shop --> common
    yami-shop --> bean
    yami-shop --> service
    yami-shop --> security

    admin --> service
    api --> service
    service --> bean
    service --> common
    admin --> security
    api --> security

    mall4v --> |"API Calls"| admin
    mall4m --> |"API Calls"| api
    mall4uni --> |"API Calls"| api
```

Sources: [pom.xml:10-18](), [doc/README.md:17-23]()

## 2. Environment Setup

### 2.1 Installing Java Development Kit (JDK 17)

1. Download and install OpenJDK 17 
2. Verify installation:
   ```bash
   java -version
   ```

### 2.2 Setting up MySQL

1. Install MySQL 5.7 or higher
2. Start MySQL service
3. Create a new database:
   ```sql
   CREATE DATABASE yami_shops CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
   ```
4. Import the database schema:
   ```bash
   mysql -u root -p yami_shops < yami_shop.sql
   ```

The SQL file is located in the `db` directory of the project.

Sources: [doc/README.md:46-47](), [db/Dockerfile:6]()

### 2.3 Setting up Redis

1. Install Redis 4.0 or higher
2. Start Redis service (default port: 6379)
3. Verify Redis is running:
   ```bash
   redis-cli ping
   ```

Sources: [doc/README.md:51-53]()

### 2.4 Installing Node.js

1. Install Node.js (versions 14 to 16 are recommended)
2. Install pnpm package manager:
   ```bash
   npm install -g pnpm
   ```
   
Sources: [doc/README.md:70-72](), [doc/README.md:80-81]()

## 3. Backend Configuration

### 3.1 Clone and Build Backend

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4j.git
   cd mall4j
   ```

2. Configure the database connection in both services:

   For Admin service (`yami-shop-admin/src/main/resources/application-dev.yml`):
   ```yaml
   spring:
     datasource:
       url: jdbc:mysql://127.0.0.1:3306/yami_shops?allowMultiQueries=true&useSSL=false&useUnicode=true&characterEncoding=UTF-8&autoReconnect=true&zeroDateTimeBehavior=convertToNull&useJDBCCompliantTimezoneShift=true&useLegacyDatetimeCode=false&serverTimezone=GMT%2B8&nullCatalogMeansCurrent=true
       username: root
       password: root
     data:
       redis:
         host: 127.0.0.1
         port: 6379
         database: 0
   ```

   For API service (`yami-shop-api/src/main/resources/application-dev.yml`), use similar configuration.

3. Configure file storage and API callback:
   
   In `shop.properties`:
   ```properties
   # File storage configuration (local or Qiniu cloud)
   shop.imgUpload.type=local
   shop.imgUpload.imagePath=/path/to/images
   ```
   
   In `api.properties`:
   ```properties
   api.domainName=http://localhost:8086
   ```

4. Build the project:
   ```bash
   mvn clean install -DskipTests
   ```

Sources: [yami-shop-admin/src/main/resources/application-prod.yml:1-27](), [yami-shop-api/src/main/resources/application-docker.yml:1-21](), [doc/README.md:58-63]()

## 4. Frontend Configuration

### 4.1 Admin Panel (mall4v)

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4v.git
   cd mall4v
   ```

2. Install dependencies:
   ```bash
   pnpm i
   ```

3. Configure API endpoint in `.env.development`:
   ```
   VITE_APP_BASE_API = 'http://127.0.0.1:8085'
   VITE_APP_RESOURCES_URL = 'https://img.mall4j.com/'
   ```

4. Start development server:
   ```bash
   npm run dev
   ```

Sources: [doc/README.md:97-108](), [doc/README.md:124-125]()

### 4.2 Mini Program (mall4m)

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4m.git
   ```

2. Configure API endpoint in `utils/config.js`:
   ```javascript
   const domain = "http://127.0.0.1:8086";
   ```

3. Open with WeChat Developer Tools and load the project

Sources: [doc/README.md:111-112]()

### 4.3 H5 Application (mall4uni)

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4uni.git
   cd mall4uni
   ```

2. Install dependencies:
   ```bash
   pnpm i
   ```

3. Configure API endpoint in `.env.development`:
   ```
   VITE_APP_BASE_API = 'http://127.0.0.1:8086'
   VITE_APP_RESOURCES_URL = 'https://img.mall4j.com/'
   ```

4. Start development server:
   ```bash
   npm run dev:h5
   ```

Sources: [doc/README.md:97-108](), [doc/README.md:129-131]()

## 5. Starting the System

### 5.1 Backend Services

Start the backend services in the following order:

1. Start Redis server
2. Start MySQL server
3. Start the Admin API:
   ```bash
   cd mall4j
   java -jar yami-shop-admin/target/yami-shop-admin-0.0.1-SNAPSHOT.jar
   ```
   Or run `WebApplication.java` from your IDE

4. Start the Customer API:
   ```bash
   cd mall4j
   java -jar yami-shop-api/target/yami-shop-api-0.0.1-SNAPSHOT.jar
   ```
   Or run `ApiApplication.java` from your IDE

Sources: [doc/README.md:55-63](), [yami-shop-admin/Dockerfile:14](), [yami-shop-api/Dockerfile:14]()

### 5.2 Accessing the System

Once all services are running, you can access:

1. Admin Panel: http://localhost:5173 (or the port shown when starting mall4v)
2. H5 Application: http://localhost:8080 (or the port shown when starting mall4uni)
3. API Documentation:
   - Admin API: http://localhost:8085/doc.html
   - Customer API: http://localhost:8086/doc.html

Sources: [doc/README.md:134-136](), [doc/README.md:11]()

## 6. Setting up XXL-Job (Optional)

If you need task scheduling functionality:

1. Download XXL-Job 2.4.0 from GitHub
2. Configure XXL-Job in `application-dev.yml`:
   ```yaml
   xxl-job:
     accessToken: default_token
     logPath: /data/applogs/xxl-job/jobhandler
     admin:
       addresses: http://localhost:8080/xxl-job-admin
   ```
3. Uncomment `XxlJobConfig.class` to enable integration

Sources: [yami-shop-admin/src/main/resources/application-prod.yml:23-27](), [doc/README.md:63]()

## 7. Development Workflow

```mermaid
flowchart LR
    subgraph "Frontend Development"
        F1["Edit Vue Components<br>(mall4v/mall4uni)"]
        F2["Update API Endpoints<br>(config.js/.env files)"]
        F3["Test UI<br>(Browser/Simulator)"]
    end

    subgraph "Backend Development"
        B1["Modify Controllers<br>(Request Handling)"]
        B2["Update Service Layer<br>(Business Logic)"]
        B3["Modify Entity Models<br>(Data Structure)"]
        B4["Configure Caching<br>(Redis)"]
    end

    subgraph "Data Storage"
        D1["Update Database Schema<br>(MySQL)"]
        D2["Configure File Storage<br>(Local/Qiniu)"]
    end

    F1 --> F2 --> F3
    B1 --> B2 --> B3
    B2 --> B4
    B3 --> D1
    B2 --> D2
    F3 -.-> B1
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java:11-127](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:11-51]()

### 7.1 Key Components and Their Purposes

| Component | Purpose | Example Class |
|-----------|---------|--------------|
| Controllers | Handle API requests | `IndexImgController` |
| Services | Implement business logic | `IndexImgService` |
| Mappers | Database access | `IndexImgMapper` |
| Entity Models | Data structure | `IndexImg` |
| Cache | Performance optimization | `@Cacheable`, `@CacheEvict` annotations |

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java:11-41](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:40-49]()

## 8. Common Issues and Troubleshooting

### 8.1 Database Connection Issues

- Verify MySQL is running
- Check database credentials in application-dev.yml files
- Ensure the database schema is properly imported

### 8.2 Redis Connection Issues

- Verify Redis is running on port 6379
- Check Redis configuration in application-dev.yml files
- Make sure Redis has enough memory allocated

### 8.3 Frontend API Connection Issues

- Ensure backend services are running
- Verify API endpoint configurations in frontend projects
- Confirm the correct ports are being used (8085 for admin, 8086 for customer API)

### 8.4 Captcha Issues

If you encounter issues with the verification captcha displaying "接口验证失败数过多，请稍后再试" (too many failed verification attempts):

1. Check that Redis is running and accessible
2. Verify network connectivity between your browser and the admin service
3. Confirm your API endpoint configuration is correct
4. Check browser console for network errors

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java:11-76](), [doc/README.md:114-117]()

## 9. Docker Setup (Alternative)

For containerized development, Mall4j provides Docker configurations:

```mermaid
graph TD
    subgraph "Docker Containers"
        mall4j-api["mall4j-api<br>(yami-shop-api)<br>Port: 8086"]
        mall4j-admin["mall4j-admin<br>(yami-shop-admin)<br>Port: 8085"]
        mall4j-mysql["mall4j-mysql<br>MySQL 5.7<br>Port: 3306"]
        mall4j-redis["mall4j-redis<br>Redis<br>Port: 6379"]
        mall4j-job["mall4j-job<br>(XXL-Job)<br>Port: 8080"]
    end

    mall4j-api --> mall4j-mysql
    mall4j-api --> mall4j-redis
    mall4j-admin --> mall4j-mysql
    mall4j-admin --> mall4j-redis
    mall4j-admin --> mall4j-job
```

1. Build Docker images:
   ```bash
   mvn clean package -DskipTests
   docker-compose build
   ```

2. Start containers:
   ```bash
   docker-compose up -d
   ```

3. Access services:
   - Admin API: http://localhost:8085
   - Customer API: http://localhost:8086

Sources: [yami-shop-admin/Dockerfile:1-15](), [yami-shop-api/Dockerfile:1-15](), [db/Dockerfile:1-7](), [yami-shop-admin/src/main/resources/application-docker.yml:1-28](), [yami-shop-api/src/main/resources/application-docker.yml:1-21]()

By following this setup guide, you should have a complete development environment for Mall4j running on your local machine. This allows you to develop and test changes to both the backend services and frontend applications.