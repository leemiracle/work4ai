<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 3 ElasticSearch Integration · fetched 2026-11-17 -->

# ElasticSearch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



This document explains how UnoPim integrates with ElasticSearch to provide high-performance search capabilities for products and categories. It covers the configuration, indexing processes, observers for automatic updates, and how the Admin UI leverages ElasticSearch for efficient data retrieval.

For information about the overall system architecture, see [Architecture](#2). For details about DataGrids that use ElasticSearch, see [DataGrids](#4.2).

## Overview

UnoPim integrates ElasticSearch to enable fast and efficient searching, filtering, and sorting of product and category data in the administrative interface. ElasticSearch serves as a secondary database optimized for search operations, maintaining a synchronized copy of relevant product and category information.

### Key Features

- **High-performance search**: ElasticSearch provides significantly faster search results compared to direct database queries
- **Advanced filtering**: Complex filtering operations on product attributes
- **Automatic synchronization**: Changes to products and categories are automatically reflected in ElasticSearch indexes
- **Command-line tools**: Utilities for indexing, reindexing, and managing ElasticSearch data

### Integration Architecture

```mermaid
graph TD
    subgraph "Admin UI"
        prodGrid["ProductDataGrid"]
        catGrid["CategoryDataGrid"]
    end

    subgraph "ElasticSearch Integration"
        ESClient["ElasticSearch Client"]
        ESConfig["ElasticSearch Config"]
        indexers["Indexers"]
        observers["Observers"]
        commands["CLI Commands"]
    end

    subgraph "UnoPim Database"
        products[(Products)]
        categories[(Categories)]
    end

    subgraph "ElasticSearch Server"
        prodIndex[("unopim_products Index")]
        catIndex[("unopim_categories Index")]
    end

    prodGrid --> ESClient
    catGrid --> ESClient
    ESClient --> ESConfig
    ESClient --> prodIndex
    ESClient --> catIndex
    
    indexers --> ESClient
    observers --> ESClient
    commands --> ESClient
    
    products --> observers
    categories --> observers
    products --> indexers
    categories --> indexers
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:254-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-218](), [packages/Webkul/Core/src/ElasticSearch.php:1-157]()

## Configuration

ElasticSearch integration can be enabled and configured using environment variables. During installation, UnoPim will prompt for ElasticSearch configuration details.

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| ELASTICSEARCH_ENABLED | Enable/disable ElasticSearch | false |
| ELASTICSEARCH_CONNECTION | Connection type (default, api, cloud) | default |
| ELASTICSEARCH_HOST | ElasticSearch server URL | http://localhost:9200 |
| ELASTICSEARCH_USER | Username for authentication | |
| ELASTICSEARCH_PASS | Password for authentication | |
| ELASTICSEARCH_API_KEY | API key for authentication | |
| ELASTICSEARCH_CLOUD_ID | Cloud ID for Elastic Cloud | |
| ELASTICSEARCH_INDEX_PREFIX | Prefix for index names | APP_NAME |

The configuration is defined in the ElasticSearch configuration file:

Sources: [config/elasticsearch.php:1-78](), [packages/Webkul/Installer/src/Console/Commands/Installer.php:326-376]()

### Connection Types

UnoPim supports three connection methods to ElasticSearch:

1. **Default Connection**: Basic username/password authentication
2. **API Key Connection**: Authentication using an API key
3. **Elastic Cloud Connection**: Connection to Elastic Cloud service

```mermaid
flowchart TD
    start["Connection Request"]
    getConfig["Get Connection Config"]
    
    subgraph "Connection Types"
        default["Default Connection\nwith username/password"]
        api["API Key Connection"]
        cloud["Elastic Cloud Connection"]
    end
    
    client["Build ElasticSearch Client"]
    testConn["Test Connection"]
    update["Update Index Settings"]
    return["Return Client Instance"]
    
    start --> getConfig
    getConfig --> default
    getConfig --> api
    getConfig --> cloud
    
    default --> client
    api --> client
    cloud --> client
    
    client --> update
    update --> testConn
    testConn --> return
```

Sources: [packages/Webkul/Core/src/ElasticSearch.php:28-82](), [packages/Webkul/Core/src/ElasticSearch.php:132-145]()

## Indexing Mechanism

### Indexers

UnoPim provides command-line tools to manage ElasticSearch indexes:

1. **ProductIndexer**: Indexes all products into ElasticSearch
2. **CategoryIndexer**: Indexes all categories into ElasticSearch
3. **Reindexer**: Clears and rebuilds ElasticSearch indexes

```mermaid
flowchart TD
    subgraph "CLI Commands"
        prodIndex["unopim:product:index"]
        catIndex["unopim:category:index"]
        clear["unopim:elastic:clear"]
    end
    
    subgraph "Indexer Process"
        check["Check if ES is enabled"]
        getPrefix["Get index prefix"]
        fetch["Fetch data from database"]
        create["Create index if not exists"]
        process["Process in batches"]
        bulk["Bulk index to ElasticSearch"]
        clean["Remove stale entries"]
    end
    
    subgraph "ElasticSearch"
        prodIdx[("unopim_products")]
        catIdx[("unopim_categories")]
    end
    
    prodIndex --> check
    catIndex --> check
    clear --> check
    
    check --> getPrefix
    getPrefix --> fetch
    fetch --> create
    create --> process
    process --> bulk
    bulk --> clean
    
    bulk --> prodIdx
    bulk --> catIdx
    clean --> prodIdx
    clean --> catIdx
```

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:26-193](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:26-183](), [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php:10-86]()

### Automatic Synchronization

UnoPim maintains ElasticSearch indexes in sync with the database using observers. When products or categories are created, updated, or deleted, the corresponding ElasticSearch indexes are automatically updated.

```mermaid
sequenceDiagram
    participant DB as Database
    participant Observer as ElasticSearch Observer
    participant ES as ElasticSearch

    Note over Observer: Attached to Model Events
    
    DB->>Observer: Model Created
    Observer->>ES: Index Document
    
    DB->>Observer: Model Updated
    Observer->>ES: Update Document
    
    DB->>Observer: Model Deleted
    Observer->>ES: Delete Document
```

Sources: [packages/Webkul/ElasticSearch/src/Observers/Product.php:10-77](), [packages/Webkul/ElasticSearch/src/Observers/Category.php:10-73]()

### Index Structure

The ProductIndexer defines the mapping structure for the product index with properties for product attributes, including dynamic templates for handling varied data types.

For products, some key fields include:
- id
- sku (with sku_normalizer)
- attribute_family_id
- status
- type
- values (with nested fields)

The index also includes special analyzers and normalizers for improved search capabilities:
- sku_normalizer
- string_normalizer
- newline_remover

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:260-402]()

## Admin UI Integration

### DataGrid ElasticSearch Integration

The UnoPim DataGrid components leverage ElasticSearch for efficient data retrieval, filtering, and sorting in the admin interface. Both ProductDataGrid and CategoryDataGrid check if ElasticSearch is enabled and use it when available, falling back to database queries otherwise.

```mermaid
flowchart TD
    request["DataGrid Request"]
    check["Check if ES is enabled"]
    
    subgraph "ElasticSearch Flow"
        esParams["Build ES Query"]
        esFilters["Apply Filters"]
        esSort["Apply Sorting"]
        esSearch["Execute ES Search"]
        esIds["Extract Document IDs"]
    end
    
    subgraph "Database Flow"
        dbQuery["Build DB Query"]
        dbFilters["Apply Filters"]
        dbSort["Apply Sorting"]
    end
    
    dbFetch["Fetch from Database\nusing IDs from ES"]
    paginate["Create Paginator"]
    response["Format Response"]
    
    request --> check
    
    check -->|ES Enabled| esParams
    check -->|ES Disabled| dbQuery
    
    esParams --> esFilters
    esFilters --> esSort
    esSort --> esSearch
    esSearch --> esIds
    esIds --> dbFetch
    
    dbQuery --> dbFilters
    dbFilters --> dbSort
    dbSort --> paginate
    
    dbFetch --> paginate
    paginate --> response
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:253-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-219]()

### Search and Filter Process

The DataGrid components process search and filter requests differently when ElasticSearch is enabled:

1. Request parameters are validated
2. ElasticSearch query is built with filters and sort criteria
3. Results are fetched from ElasticSearch, returning document IDs
4. Database records are fetched using the IDs from ElasticSearch
5. Results are paginated and returned to the UI

This approach allows for fast search using ElasticSearch while still returning complete data records from the database.

For example, the ProductDataGrid processes filters like this:

```mermaid
flowchart TD
    filters["Filter Parameters"]
    process["ProcessRequest Method"]
    
    subgraph "ElasticSearch Query Building"
        getFilters["getElasticFilters Method"]
        parseFilter["Parse Each Filter"]
        buildQuery["Build Filter Query"]
        
        subgraph "Filter Types"
            productId["Product ID Filter"]
            attrFamily["Attribute Family Filter"]
            sku["SKU Filter"]
            name["Name Filter"]
            other["Other Filters"]
        end
    end
    
    executeQuery["Execute ElasticSearch Query"]
    getIds["Extract Document IDs"]
    dbQuery["Query Database with IDs"]
    
    filters --> process
    process --> getFilters
    getFilters --> parseFilter
    parseFilter --> buildQuery
    
    buildQuery --> productId
    buildQuery --> attrFamily
    buildQuery --> sku
    buildQuery --> name
    buildQuery --> other
    
    productId & attrFamily & sku & name & other --> executeQuery
    executeQuery --> getIds
    getIds --> dbQuery
```

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:349-419](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:224-309]()

## Installation and Setup

ElasticSearch integration is set up during the UnoPim installation process. The installer:

1. Prompts for ElasticSearch configuration details
2. Tests the ElasticSearch connection
3. Clears any existing indexes
4. Creates indexes for products and categories
5. Performs initial indexing of data

```mermaid
sequenceDiagram
    participant User
    participant Installer as Installer Command
    participant Config as ElasticSearch Config
    participant ES as ElasticSearch
    
    User->>Installer: Run unopim:install
    Installer->>User: Prompt for ES details
    User->>Installer: Provide configuration
    Installer->>Config: Update config
    
    Installer->>ES: Test connection
    ES->>Installer: Connection successful
    
    Installer->>ES: Clear indexes
    Installer->>ES: Create indexes
    Installer->>ES: Index categories
    Installer->>ES: Index products
    
    Installer->>User: Installation complete
```

Sources: [packages/Webkul/Installer/src/Console/Commands/Installer.php:110-144](), [packages/Webkul/Installer/src/Console/Commands/Installer.php:325-376]()

## Technical Details

### ElasticSearch Client

The core `ElasticSearch` class provides a wrapper around the ElasticSearch PHP client, managing connections and providing a convenient interface for the rest of the application to interact with ElasticSearch.

Key features:
- Connection management based on configuration
- Authentication handling
- Index settings management
- Connection testing

Sources: [packages/Webkul/Core/src/ElasticSearch.php:10-156]()

### Index Management Commands

| Command | Description |
|---------|-------------|
| `unopim:elastic:clear` | Clears all ElasticSearch indexes for the project |
| `unopim:product:index` | Indexes all products into ElasticSearch |
| `unopim:category:index` | Indexes all categories into ElasticSearch |

These commands can be used for maintenance, troubleshooting, or initial setup of the ElasticSearch integration.

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php:11-86](), [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:17-403](), [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:17-251]()

### Fallback Mechanism

Both ProductDataGrid and CategoryDataGrid include a fallback mechanism to use standard database queries when:
- ElasticSearch is disabled
- The ElasticSearch index is not found
- There's an ElasticSearch error

This ensures the application remains functional even if the ElasticSearch service is unavailable.

Sources: [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:254-343](), [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:161-218]()

## Performance Considerations

ElasticSearch integration significantly improves the performance of search and filtering operations in the admin interface, especially for large datasets. Some performance optimizations include:

1. **Batch Processing**: Both indexers process data in batches to avoid memory issues with large datasets
2. **Index Settings**: The `max_result_window` is configured to handle large result sets
3. **Field Normalization**: Special normalizers improve search efficiency
4. **Selective Indexing**: Only changed records are updated in the index, reducing processing overhead

Sources: [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php:15-193](), [packages/Webkul/Core/src/ElasticSearch.php:84-103]()

---

