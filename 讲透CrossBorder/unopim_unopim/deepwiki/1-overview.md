<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.yml](docker-compose.yml)
- [dockerfiles/q-entrypoint.sh](dockerfiles/q-entrypoint.sh)
- [dockerfiles/q.Dockerfile](dockerfiles/q.Dockerfile)
- [dockerfiles/web-entrypoint.sh](dockerfiles/web-entrypoint.sh)
- [dockerfiles/web.Dockerfile](dockerfiles/web.Dockerfile)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php)
- [packages/Webkul/Core/src/Config/visitor.php](packages/Webkul/Core/src/Config/visitor.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)

</details>



UnoPim is an open-source Product Information Management (PIM) system built on the Laravel framework. It provides a comprehensive solution for businesses to centralize, organize, and enrich their product information in a single repository. The system enables efficient management of product data across multiple channels, currencies, and locales.

This document provides a high-level overview of the UnoPim system architecture, core components, and key features. For specific details about individual subsystems, please refer to their dedicated documentation pages.

## System Purpose and Scope

UnoPim serves as a centralized platform for managing product information, with the following primary purposes:

- **Centralized Product Data Management** - Store and organize all product information in a single repository
- **Product Data Enrichment** - Enhance product information with detailed attributes and descriptions
- **Multi-Channel Distribution** - Manage product data across multiple sales channels
- **Import/Export Capabilities** - Facilitate bulk data operations with advanced validation
- **AI-Enhanced Content Generation** - Generate product content using LLM technology

For detailed information about specific subsystems, refer to:
- [Architecture](#2) for system design
- [ElasticSearch Integration](#3) for search functionality
- [Product Management](#5) for catalog management
- [API Documentation](#8) for integration options
- [Magic AI](#9) for AI content generation capabilities

## Current Version

UnoPim is currently at version 0.2.0 as defined in [packages/Webkul/Core/src/Core.php:23]().

Sources: `packages/Webkul/Core/src/Core.php`, `Changelog.md`

## System Architecture

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend Interfaces"
        A["Admin UI"]
        B["Admin API"]
    end

    subgraph "Core Components"
        C["Product Management<br>(Webkul\\Product)"]
        D["Category Management<br>(Webkul\\Category)"]
        E["Attribute Management<br>(Webkul\\Attribute)"]
        F["User Management<br>(Webkul\\User)"]
        G["Data Transfer<br>(Webkul\\DataTransfer)"]
        H["Magic AI<br>(Webkul\\MagicAI)"]
        I["ElasticSearch Integration<br>(Webkul\\ElasticSearch)"]
        J["Notification System<br>(Webkul\\Notification)"]
        K["Core Services<br>(Webkul\\Core)"]
    end

    subgraph "Infrastructure"
        L["Database"]
        M["Queue Worker"]
        N["File Storage"]
        O["Cache"]
    end

    A --> C & D & E & F & G & H & J
    B --> C & D & E & F
    
    C & D & E & F & G & H & J --> K
    
    C <--> I
    D <--> I
    I <--> L
    
    C & D & E & F & J <--> L
    G --> M
    G <--> N
    M --> L
    K <--> O
```

Sources: `composer.json`, `README.md`, provided architecture diagrams

### Package Structure

UnoPim follows a modular architecture with separate packages for different functionalities:

| Package | Namespace | Description |
|---------|-----------|-------------|
| Admin | Webkul\Admin | Admin interface and controllers |
| AdminApi | Webkul\AdminApi | API for programmatic access |
| Attribute | Webkul\Attribute | Product attribute management |
| Category | Webkul\Category | Category hierarchy management |
| Core | Webkul\Core | Core services and configuration |
| DataGrid | Webkul\DataGrid | UI components for tabular data |
| DataTransfer | Webkul\DataTransfer | Import/export functionality |
| ElasticSearch | Webkul\ElasticSearch | Search integration |
| HistoryControl | Webkul\HistoryControl | Version tracking |
| Installer | Webkul\Installer | System installation tools |
| Inventory | Webkul\Inventory | Inventory management |
| MagicAI | Webkul\MagicAI | AI-powered content generation |
| Notification | Webkul\Notification | User notifications |
| Product | Webkul\Product | Product management |
| Theme | Webkul\Theme | UI theming |
| User | Webkul\User | User and permission management |

Sources: `composer.json`

## Key Components

### Core Services

The Core module (`Webkul\Core`) serves as the foundation of the system, providing essential services and functionality:

- **Configuration Management** - System-wide settings
- **Locale Management** - Multi-language support
- **Channel Management** - Sales channel configuration
- **Currency Management** - Multi-currency support

The `Core` class [packages/Webkul/Core/src/Core.php]() implements these foundational services and provides version information.

Sources: `packages/Webkul/Core/src/Core.php`

### Product Information Management

```mermaid
graph TD
    subgraph "Product Management"
        A["Products<br>(Webkul\\Product\\Models\\Product)"]
        B["Product Types<br>(Simple, Configurable)"]
        C["Product Attributes<br>(Webkul\\Attribute\\Models\\Attribute)"]
        D["Attribute Families<br>(Webkul\\Attribute\\Models\\AttributeFamily)"]
    end

    subgraph "Category Management"
        E["Categories<br>(Webkul\\Category\\Models\\Category)"]
        F["Category Attributes"]
    end

    subgraph "Search Integration"
        G["ElasticSearch Indexers<br>(Webkul\\ElasticSearch)"]
        H["Product Observers"]
        I["Category Observers"]
    end

    A --> B
    A --> C
    C --> D
    A --> E
    E --> F
    
    A --> H
    E --> I
    H --> G
    I --> G
```

The system provides robust product information management with:

- **Product Types** - Support for simple and configurable products
- **Attribute System** - Flexible attribute creation and grouping through attribute families
- **Category Management** - Hierarchical product categorization
- **ElasticSearch Integration** - Efficient product and category search

Sources: `composer.json`, provided architecture diagrams

### Data Transfer System

The Data Transfer module (`Webkul\DataTransfer`) handles importing and exporting product data:

```mermaid
graph TD
    subgraph "Admin Interface"
        A["Import Form"]
        B["Export Configuration"]
        C["Job Tracker UI"]
    end

    subgraph "Data Transfer Module"
        D["Import Jobs"]
        E["Export Jobs"]
        F["Job Tracking"]
        G["Batch Processing"]
    end

    subgraph "Infrastructure"
        H["Queue System"]
        I["File Storage"]
        J["Database"]
    end

    A --> D
    B --> E
    C --> F
    
    D & E --> H
    H --> G
    G --> J
    G --> I
    F --> D & E
```

Features include:
- Batch processing of data
- Job tracking and status updates
- Support for CSV and XLSX formats
- Validation and error reporting

Sources: provided architecture diagrams, `README.md`

### Magic AI Content Generation

The Magic AI module (`Webkul\MagicAI`) provides AI-powered content generation:

```mermaid
graph TD
    subgraph "Admin UI"
        A["Content Editor"]
        B["AI Generation Button"]
        C["Image Generation"]
    end

    subgraph "Magic AI Module"
        D["AI Controller"]
        E["Prompt Service"]
        F["AI Service Providers"]
    end

    subgraph "External Services"
        G["OpenAI API"]
        H["Groq API"]
        I["Ollama API"]
    end

    A --> B
    B --> D
    C --> D
    
    D --> E
    D --> F
    F --> G & H & I
    G & H & I --> D
    D --> A & C
```

This module leverages multiple AI providers to:
- Generate product descriptions
- Create marketing content
- Generate product images
- Enhance product data

Sources: provided architecture diagrams, `README.md`, `Changelog.md`

## Installation Options

UnoPim can be installed in two ways:

### Standard Installation

```bash
composer create-project unopim/unopim
cd unopim
php artisan unopim:install
php artisan serve
```

### Docker Installation

```bash
git clone https://github.com/unopim/unopim.git
cd unopim
docker-compose up -d
```

Docker setup includes:
- Web server (Apache)
- MySQL database
- Queue worker for background processing
- Mailpit for email testing

Sources: `README.md`, `docker-compose.yml`, `dockerfiles/web-entrypoint.sh`, `dockerfiles/q-entrypoint.sh`

## Security and Maintenance

UnoPim follows a structured security policy:

- Security vulnerabilities should be reported to [support@webkul.com](mailto:support@webkul.com)
- Current supported version: 0.2.x
- Security patches are released as needed

For detailed security information, refer to the security policy documentation.

Sources: `SECURITY.md`

## Technical Requirements

To run UnoPim, your system needs:

| Requirement | Specification |
|-------------|---------------|
| Server | Apache 2 |
| RAM | 8GB minimum |
| Node.js | 18.17.1 LTS or higher |
| PHP | 8.2 or higher |
| Composer | 2.5 or higher |
| MySQL | 8.0.32 or higher |
| PHP Extensions | calendar, curl, intl, mbstring, openssl, pdo, pdo_mysql, tokenizer |

Sources: `README.md`, `composer.json`

## API Integration

UnoPim provides a comprehensive API for programmatic access through the AdminApi package (`Webkul\AdminApi`). This enables external systems to:

- Retrieve product information
- Manage product catalog
- Handle categories and attributes
- Perform import/export operations

For detailed API documentation, refer to the [API Documentation](#8) section.

Sources: `composer.json`, `README.md`, provided architecture diagrams

## Conclusion

UnoPim provides a comprehensive solution for product information management with a modular, extensible architecture. Its combination of robust catalog management, flexible attribute system, AI-powered content generation, and multi-channel support makes it suitable for businesses of all sizes looking to centralize and enhance their product data.

For more detailed information about specific aspects of the system, refer to the corresponding sections in this documentation.

---

