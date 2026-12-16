<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 2 Data Model · fetched 2026-11-19 -->

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/pages/alert/components/Criteria.jsx](client/app/pages/alert/components/Criteria.jsx)
- [client/app/pages/alert/components/Criteria.less](client/app/pages/alert/components/Criteria.less)
- [client/app/pages/alert/components/NotificationTemplate.jsx](client/app/pages/alert/components/NotificationTemplate.jsx)
- [migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py](migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py)
- [migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py](migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py)
- [migrations/versions/d7d747033183_encrypt_alert_destinations.py](migrations/versions/d7d747033183_encrypt_alert_destinations.py)
- [migrations/versions/fd4fc850d7ea_.py](migrations/versions/fd4fc850d7ea_.py)
- [redash/models/__init__.py](redash/models/__init__.py)
- [redash/models/types.py](redash/models/types.py)
- [redash/templates/emails/alert.html](redash/templates/emails/alert.html)
- [tests/__init__.py](tests/__init__.py)
- [tests/factories.py](tests/factories.py)
- [tests/models/test_alerts.py](tests/models/test_alerts.py)
- [tests/models/test_queries.py](tests/models/test_queries.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This document provides a comprehensive overview of the core data models that form the backbone of Redash. It covers the primary entities such as data sources, queries, query results, visualizations, dashboards, widgets, and alerts, along with their relationships and key methods. For information about how these models are used to execute queries against data sources, see the [Query Runner System](#3) page.

## Core Data Model Overview

The Redash data model consists of several interconnected entities that enable the core functionalities of the system: data source management, query execution, visualization, dashboarding, and alerting.

### Entity Relationship Diagram

```mermaid
classDiagram
    class Organization {
        +id: primary_key
        +name: string
        +slug: string
        +settings: jsonb
    }
    
    class User {
        +id: primary_key
        +name: string
        +email: string
        +password_hash: string
        +group_ids: array
        +org_id: foreign_key
    }
    
    class Group {
        +id: primary_key
        +name: string
        +permissions: array
        +org_id: foreign_key
    }
    
    class DataSource {
        +id: primary_key
        +name: string
        +type: string
        +encrypted_options: config
        +queue_name: string
        +scheduled_queue_name: string
        +org_id: foreign_key
        +get_schema()
        +pause()
        +resume()
    }
    
    class DataSourceGroup {
        +id: primary_key
        +data_source_id: foreign_key
        +group_id: foreign_key
        +view_only: boolean
    }
    
    class Query {
        +id: primary_key
        +name: string
        +description: string
        +query_text: text
        +query_hash: string
        +api_key: string
        +user_id: foreign_key
        +is_archived: boolean
        +is_draft: boolean
        +schedule: jsonb
        +options: jsonb
        +data_source_id: foreign_key
        +latest_query_data_id: foreign_key
        +archive()
        +fork()
    }
    
    class QueryResult {
        +id: primary_key
        +org_id: foreign_key
        +data_source_id: foreign_key
        +query_hash: string
        +query_text: text
        +data: jsontext
        +runtime: double
        +retrieved_at: datetime
    }
    
    class Visualization {
        +id: primary_key
        +type: string
        +name: string
        +description: string
        +options: jsonb
        +query_id: foreign_key
    }
    
    class Widget {
        +id: primary_key
        +dashboard_id: foreign_key
        +visualization_id: foreign_key
        +text: text
        +width: integer
        +options: jsonb
        +type: string
    }
    
    class Dashboard {
        +id: primary_key
        +name: string
        +slug: string
        +layout: jsonb
        +user_id: foreign_key
        +is_archived: boolean
        +is_draft: boolean
        +tags: array
    }
    
    class Alert {
        +id: primary_key
        +name: string
        +query_id: foreign_key
        +user_id: foreign_key
        +options: jsonb
        +state: string
        +last_triggered_at: datetime
        +rearm: integer
        +evaluate()
    }
    
    Organization "1" --> "*" User : contains
    Organization "1" --> "*" Group : contains
    Organization "1" --> "*" DataSource : contains
    User "1" --> "*" Query : creates
    User "1" --> "*" Dashboard : creates
    User "1" --> "*" Alert : creates
    Group "*" --> "*" DataSource : through
    DataSourceGroup --> Group : belongs_to
    DataSourceGroup --> DataSource : belongs_to
    DataSource "1" --> "*" Query : used_by
    DataSource "1" --> "*" QueryResult : produces
    Query "1" --> "*" Visualization : has
    Query "1" --> "0..1" QueryResult : latest_result
    Query "1" --> "*" Alert : monitored_by
    Visualization "1" --> "*" Widget : displayed_as
    Dashboard "1" --> "*" Widget : contains
```

Sources: [redash/models/__init__.py:110-1041]()

## Query Execution Flow

When a user executes a query, the system follows a specific flow through the data model to check for cached results or generate new ones:

```mermaid
sequenceDiagram
    participant User
    participant Query
    participant QueryResult
    participant DataSource
    participant QueryRunner
    
    User->>Query: Execute Query
    Query->>QueryResult: Check for cached result by query_hash
    
    alt Cached result exists and is not expired
        QueryResult-->>Query: Return cached result
        Query-->>User: Display result to user
    else No valid cached result
        Query->>DataSource: Get query runner
        DataSource->>QueryRunner: Create appropriate runner
        QueryRunner->>DataSource: Connect and execute query
        DataSource-->>QueryRunner: Return raw data
        QueryRunner->>QueryResult: Process and store result
        QueryResult->>Query: Update latest_query_data_id
        Query-->>User: Display result to user
    end
```

Sources: [redash/models/__init__.py:349-366](), [redash/models/__init__.py:368-382]()

## Detailed Model Information

### Organization

The top-level entity that represents a tenant in the multi-tenant system. Each organization has its own users, groups, data sources, and other resources.

### User and Group Models

Users belong to an organization and can be members of multiple groups which determine their access to data sources. Groups control permissions for accessing data sources and executing queries.

### DataSource

The DataSource model represents a connection to an external data source from which users can query data.

```
class DataSource(BelongsToOrgMixin, db.Model):
    id = primary_key("DataSource")
    org_id = Column(key_type("Organization"), db.ForeignKey("organizations.id"))
    org = db.relationship(Organization, backref="data_sources")
    name = Column(db.String(255))
    type = Column(db.String(255))
    options = Column("encrypted_options", ConfigurationContainer.as_mutable(
                    EncryptedConfiguration(...)))
    queue_name = Column(db.String(255), default="queries")
    scheduled_queue_name = Column(db.String(255), default="scheduled_queries")
```

Key methods:
- `get_schema()`: Retrieves and caches the schema information from the data source
- `pause(reason)`: Temporarily disables the data source
- `resume()`: Re-enables a paused data source
- `query_runner`: Property that returns the appropriate query runner for this data source

Sources: [redash/models/__init__.py:110-287]()

### DataSourceGroup

Links data sources to groups, controlling which groups have access to which data sources.

```
class DataSourceGroup(db.Model):
    id = primary_key("DataSourceGroup")
    data_source_id = Column(key_type("DataSource"), db.ForeignKey("data_sources.id"))
    data_source = db.relationship(DataSource, back_populates="data_source_groups")
    group_id = Column(key_type("Group"), db.ForeignKey("groups.id"))
    group = db.relationship(Group, back_populates="data_sources")
    view_only = Column(db.Boolean, default=False)
```

Sources: [redash/models/__init__.py:296-307]()

### QueryResult

Stores the results of executed queries, including the data, runtime, and retrieval time.

```
class QueryResult(db.Model, BelongsToOrgMixin):
    id = primary_key("QueryResult")
    org_id = Column(key_type("Organization"), db.ForeignKey("organizations.id"))
    org = db.relationship(Organization)
    data_source_id = Column(key_type("DataSource"), db.ForeignKey("data_sources.id"))
    data_source = db.relationship(DataSource, backref=backref("query_results"))
    query_hash = Column(db.String(32), index=True)
    query_text = Column("query", db.Text)
    data = Column(JSONText, nullable=True)
    runtime = Column(DOUBLE_PRECISION)
    retrieved_at = Column(db.DateTime(True))
```

Key methods:
- `get_latest(data_source, query, max_age)`: Retrieves the latest QueryResult for a query and data source
- `store_result(org, data_source, query_hash, query, data, run_time, retrieved_at)`: Stores a new query result

Sources: [redash/models/__init__.py:310-386](), [redash/models/types.py:32-45]()

### Query

Represents a query to be executed against a data source. Queries have a text representation, a hash for caching purposes, and can be scheduled for regular execution.

```
class Query(ChangeTrackingMixin, TimestampMixin, BelongsToOrgMixin, db.Model):
    id = primary_key("Query")
    version = Column(db.Integer, default=1)
    org_id = Column(key_type("Organization"), db.ForeignKey("organizations.id"))
    org = db.relationship(Organization, backref="queries")
    data_source_id = Column(key_type("DataSource"), db.ForeignKey("data_sources.id"), nullable=True)
    data_source = db.relationship(DataSource, backref="queries")
    latest_query_data_id = Column(key_type("QueryResult"), db.ForeignKey("query_results.id"), nullable=True)
    latest_query_data = db.relationship(QueryResult)
    name = Column(db.String(255))
    description = Column(db.String(4096), nullable=True)
    query_text = Column("query", db.Text)
    query_hash = Column(db.String(32))
    api_key = Column(db.String(40), default=lambda: generate_token(40))
    user_id = Column(key_type("User"), db.ForeignKey("users.id"))
    user = db.relationship(User, foreign_keys=[user_id])
    last_modified_by_id = Column(key_type("User"), db.ForeignKey("users.id"), nullable=True)
    last_modified_by = db.relationship(User, backref="modified_queries", foreign_keys=[last_modified_by_id])
    is_archived = Column(db.Boolean, default=False, index=True)
    is_draft = Column(db.Boolean, default=True, index=True)
    schedule = Column(MutableDict.as_mutable(JSONB), nullable=True)
    schedule_failures = Column(db.Integer, default=0)
    visualizations = db.relationship("Visualization", cascade="all, delete-orphan")
    options = Column(MutableDict.as_mutable(JSONB), default={})
    tags = Column("tags", MutableList.as_mutable(ARRAY(db.Unicode)), nullable=True)
```

Key methods:
- `archive(user)`: Archives a query, making it unavailable for normal use
- `fork(user)`: Creates a copy of a query for a user
- `update_latest_result(query_result)`: Updates queries with the latest query result
- `all_queries(group_ids, user_id, include_drafts, include_archived)`: Retrieves queries accessible by specific groups
- `outdated_queries()`: Finds queries that need to be refreshed according to their schedule

Sources: [redash/models/__init__.py:445-810](), [tests/test_models.py:138-327]()

## Query Scheduling System

Redash supports scheduling queries to run at regular intervals. This is implemented through the `schedule` attribute on the Query model and a background worker that executes these scheduled queries.

```mermaid
classDiagram
    class Query {
        +schedule: jsonb
        +interval: int
        +schedule_failures: int
    }
    
    class ScheduledQueriesExecutions {
        +KEY_NAME: string
        +executions: dict
        +refresh()
        +update(query_id)
        +get(query_id)
    }
    
    Query -- ScheduledQueriesExecutions : tracked_by
```

The `schedule` attribute on Query can contain:
- `interval`: Time in seconds between executions
- `time`: Specific time of day to run (HH:MM format)
- `day_of_week`: Specific day of the week to run
- `until`: Date until which to run the schedule
- `disabled`: Flag to disable the schedule

The `should_schedule_next` function determines if a query is due for execution based on its schedule and last execution time.

Sources: [redash/models/__init__.py:87-107](), [redash/models/__init__.py:389-426](), [tests/test_models.py:29-135]()

## Alert System

The alert system monitors query results and triggers notifications when specified conditions are met:

```mermaid
classDiagram
    class Alert {
        +UNKNOWN_STATE: string
        +OK_STATE: string
        +TRIGGERED_STATE: string
        +TEST_STATE: string
        +id: primary_key
        +name: string
        +query_id: foreign_key
        +user_id: foreign_key
        +options: jsonb
        +state: string
        +last_triggered_at: datetime
        +rearm: integer
        +evaluate()
        +render_template(template)
    }
    
    class Query {
        +id: primary_key
        +latest_query_data: QueryResult
    }
    
    class AlertSubscription {
        +id: primary_key
        +user_id: foreign_key
        +alert_id: foreign_key
        +destination_id: foreign_key
    }
    
    Alert "1" --> "1" Query : monitors
    Alert "1" --> "*" AlertSubscription : has
```

The alert evaluation process:
1. The `evaluate` method of Alert retrieves the latest query result from the associated query
2. It extracts the value from the specified column in the query result
3. It applies the comparison operator (defined in `options["op"]`) to check if the value meets the condition
4. If the condition is met, the alert state is set to `TRIGGERED_STATE`
5. Notifications are sent to subscribers based on the alert state

The alert options include:
- `column`: Which column to check from the query result
- `op`: Comparison operator (">", ">=", "<", "<=", "==", "!=")
- `value`: Threshold value for comparison
- `selector`: Which value to use ("first", "min", "max")

Sources: [redash/models/__init__.py:892-1041](), [tests/models/test_alerts.py:8-215](), [client/app/pages/alert/components/Criteria.jsx:1-211]()

## Table Schema Migrations

Redash's data model has evolved over time, with several notable migrations including:
- Converting text fields to JSON/JSONB types for better query capabilities
- Adding encrypted options to data sources for security
- Encrypting alert destinations for sensitive notification configurations

Sources: [migrations/versions/7205816877ec_change_type_of_json_fields_from_varchar_.py:1-135](), [migrations/versions/98af61feea92_add_encrypted_options_to_data_sources.py:1-65](), [migrations/versions/d7d747033183_encrypt_alert_destinations.py:1-65]()

## Dashboard and Visualization System

```mermaid
classDiagram
    class Dashboard {
        +id: primary_key
        +name: string
        +slug: string
        +layout: jsonb
        +user_id: foreign_key
        +is_archived: boolean
        +is_draft: boolean
        +tags: array
    }
    
    class Widget {
        +id: primary_key
        +dashboard_id: foreign_key
        +visualization_id: foreign_key
        +text: text
        +width: integer
        +options: jsonb
        +type: string
    }
    
    class Visualization {
        +id: primary_key
        +type: string
        +name: string
        +description: string
        +options: jsonb
        +query_id: foreign_key
    }
    
    class Query {
        +id: primary_key
        +latest_query_data: QueryResult
    }
    
    Dashboard "1" --> "*" Widget : contains
    Widget "1" --> "0..1" Visualization : displays
    Visualization "1" --> "1" Query : based_on
    Query "1" --> "0..1" QueryResult : uses
```

Dashboards are collections of widgets arranged in a layout. Widgets can either display visualizations of query results or static text. Visualizations transform the raw data from a query result into charts, tables, or other visual representations.

Sources: [tests/test_models.py:581-683](), [tests/models/test_queries.py:362-459]()

## Favorite and Tagging System

Redash also includes a generic favorite system for users to mark queries, dashboards, and other objects as favorites:

```mermaid
classDiagram
    class Favorite {
        +id: primary_key
        +object_type: string
        +object_id: primary_key
        +user_id: foreign_key
        +org_id: foreign_key
        +is_favorite(user, object)
        +are_favorites(user, objects)
    }
    
    Favorite "*" --> "1" User : belongs_to
```

Additionally, Queries and Dashboards support a tagging system through the `tags` attribute, which stores an array of string tags.

Sources: [redash/models/__init__.py:856-888](), [tests/models/test_queries.py:20-33]()

---

