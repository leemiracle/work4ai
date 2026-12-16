<!-- source: DeepWiki mcp.deepwiki.com · repo yeti-platform/yeti · page 6 Extending YETI · fetched 2026-11-19 -->

# Extending YETI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/consumers.py](core/events/consumers.py)
- [core/schemas/__init__.py](core/schemas/__init__.py)
- [plugins/analytics/public/dockerhub.py](plugins/analytics/public/dockerhub.py)
- [plugins/events/private/.gitignore](plugins/events/private/.gitignore)
- [plugins/events/private/README.md](plugins/events/private/README.md)
- [plugins/events/private/__init__.py](plugins/events/private/__init__.py)
- [plugins/events/public/__init__.py](plugins/events/public/__init__.py)
- [plugins/events/public/dockerhub.py](plugins/events/public/dockerhub.py)
- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



This document covers how to extend YETI's functionality through custom plugins. It explains the plugin architecture and provides guidance on creating custom feed tasks, analytics tasks, and event handlers. For an overview of the Task Management System as a whole, see [Task Management System](#4).

## Extension Architecture

YETI employs a modular plugin architecture that allows users to extend functionality by creating custom task classes. These tasks are responsible for data ingestion, enrichment, and event handling.

```mermaid
classDiagram
    class TaskManager {
        +register_task(task_class)
        +tasks() List[Task]
    }
    
    class Task {
        +name: str
        +description: str
        +enabled: bool
        +run()
    }
    
    Task <|-- FeedTask
    Task <|-- OneShotTask
    Task <|-- EventTask
    
    class FeedTask {
        +frequency: timedelta
        +run()
        +analyze(item)
        +_make_request(url)
        +_filter_observables_by_time(df, column)
    }
    
    class OneShotTask {
        +acts_on: List[ObservableType]
        +each(observable)
    }
    
    class EventTask {
        +acts_on: str [regex pattern]
        +compiled_acts_on: Pattern
        +run(message: EventMessage)
    }
    
    TaskManager --> Task : "registers"
```

The key components involved in extending YETI are:

1. **Task Types**: Different types of tasks for different purposes:
   - **FeedTask**: Periodically fetches data from external sources
   - **OneShotTask**: Runs analytics on demand for specific observables
   - **EventTask**: Triggered by specific system events

2. **TaskManager**: Central registry for all tasks that handles scheduling and execution

3. **Plugins Directory**: Structured organization of custom code:
   - `/plugins/feeds/` - For data ingestion tasks
   - `/plugins/analytics/` - For data enrichment tasks
   - `/plugins/events/` - For event handling tasks
   - Each with `public/` and `private/` subdirectories

Sources: [core/schemas/task.py](), [plugins/feeds/public/urlhaus.py:13-92](), [plugins/analytics/public/dockerhub.py:155-202](), [plugins/events/public/dockerhub.py:12-58]()

## Creating Custom Feed Tasks

Feed tasks regularly fetch data from external sources and ingest it into YETI's database. They inherit from `task.FeedTask`.

### Basic Structure

```mermaid
flowchart TD
    subgraph "FeedTask Implementation"
        A["Define class inheriting<br>from task.FeedTask"] --> B["Set _defaults dict<br>(name, frequency, description)"]
        B --> C["Implement run() method<br>to fetch data"]
        C --> D["Implement analyze() method<br>to process each data item"]
        D --> E["Register task with<br>TaskManager.register_task()"]
    end
    
    subgraph "Run Method Execution"
        F["Make HTTP request<br>to external source"] --> G["Parse response<br>(JSON, CSV, etc.)"]
        G --> H["Loop through items<br>and call analyze()"]
    end
    
    subgraph "Analyze Method Execution"
        I["Extract observables<br>from data item"] --> J["Create observable object<br>and save to database"]
        J --> K["Add context to observable"] --> L["Tag observable"]
        L --> M["Create relationships<br>between observables"]
    end
    
    C --> F
    D --> I
```

### Implementation Example

Here's the basic pattern for a feed task:

1. Define a class inheriting from `task.FeedTask`
2. Define default properties in `_defaults` dictionary
3. Implement the `run()` method to fetch and process data
4. Implement the `analyze()` method to handle each item
5. Register the task

Feed tasks typically follow this pattern, as seen in the URLhaus feed implementation:

```python
class YourCustomFeed(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "YourCustomFeed",
        "description": "Description of your custom feed",
    }
    
    _SOURCE = "https://example.com/api/data"
    
    def run(self):
        response = self._make_request(self._SOURCE)
        if response:
            # Process response data
            # Call self.analyze() for each item
            
    def analyze(self, item):
        # Create observables from item
        # Add context
        # Set tags
        # Create relationships

# Register the task
taskmanager.TaskManager.register_task(YourCustomFeed)
```

### Key Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `_defaults` | Dictionary defining task name, description, and update frequency |
| `run()` | Main method that fetches data and processes it |
| `analyze(item)` | Processes a single item from the feed |
| `_make_request(url)` | Helper method to make HTTP requests |
| `_filter_observables_by_time(df, column)` | Helper to filter observables by timestamp |

Sources: [plugins/feeds/public/urlhaus.py:13-92](), [plugins/feeds/public/hybrid_analysis.py:14-191](), [plugins/feeds/public/feodo_tracker_ip_blocklist.py:12-56](), [plugins/feeds/public/phishtank.py:13-66]()

## Creating Custom Analytics Tasks

Analytics tasks enrich existing observables with additional information. They typically inherit from `task.OneShotTask` and are triggered on-demand.

### Basic Structure

```mermaid
flowchart TD
    subgraph "OneShotTask Implementation"
        A["Define class inheriting<br>from task.OneShotTask"] --> B["Set _defaults dict<br>(name, description)"]
        B --> C["Define acts_on list<br>of observable types"]
        C --> D["Implement each() method<br>to process each observable"]
        D --> E["Register task with<br>TaskManager.register_task()"]
    end
    
    subgraph "Each Method Execution"
        F["Check if observable<br>matches criteria"] --> G["Make API calls<br>to enrich data"]
        G --> H["Process results"] --> I["Add context<br>to observable"]
        I --> J["Create new observables<br>from enriched data"]
        J --> K["Create relationships<br>between observables"]
    end
    
    D --> F
```

### Implementation Example

Here's the basic pattern for an analytics task:

1. Define a class inheriting from `task.OneShotTask`
2. Define default properties in `_defaults` dictionary
3. Define `acts_on` list specifying which observable types to process
4. Implement the `each()` method to process each observable
5. Register the task

```python
class YourCustomAnalytics(task.OneShotTask):
    _defaults = {
        "name": "YourCustomAnalytics",
        "description": "Description of your custom analytics",
    }
    
    acts_on = [ObservableType.ipv4, ObservableType.domain]
    
    def each(self, observable_obj):
        # Skip if criteria not met
        if not self._should_process(observable_obj):
            return
            
        # Make API calls for enrichment
        enrichment_data = self._get_enrichment_data(observable_obj)
        
        # Add context to original observable
        observable_obj.add_context("your_source", enrichment_data)
        
        # Create related observables
        # Link observables together

# Register the task
taskmanager.TaskManager.register_task(YourCustomAnalytics)
```

### Key Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `_defaults` | Dictionary defining task name and description |
| `acts_on` | List of ObservableTypes that this task can process |
| `each(observable_obj)` | Method called for each observable of the specified type |

Sources: [plugins/analytics/public/dockerhub.py:155-202](), [plugins/analytics/public/dockerhub.py:203-246]()

## Creating Custom Event Tasks

Event tasks react to specific events in the system, such as new observables being created or links being established. They inherit from `task.EventTask`.

### Basic Structure

```mermaid
flowchart TD
    subgraph "EventTask Implementation"
        A["Define class inheriting<br>from task.EventTask"] --> B["Set _defaults dict<br>(name, description)"]
        B --> C["Define acts_on pattern<br>matching event types"]
        C --> D["Implement run() method<br>to process event message"]
        D --> E["Register task with<br>TaskManager.register_task()"]
    end
    
    subgraph "Event Message Flow"
        F["System generates<br>event"] --> G["Event message<br>published to queue"]
        G --> H["EventConsumer<br>processes message"]
        H --> I["Match against<br>task.acts_on pattern"]
        I --> J["Call task.run()<br>with event message"]
    end
    
    subgraph "Run Method"
        K["Extract YETI object<br>from event message"] --> L["Process object<br>based on event type"]
        L --> M["Create/update objects<br>based on event"]
    end
    
    D --> K
    J --> D
```

### Implementation Example

Here's the basic pattern for an event task:

1. Define a class inheriting from `task.EventTask`
2. Define default properties in `_defaults` dictionary including `acts_on` pattern
3. Implement the `run()` method to process event messages
4. Register the task

```python
class YourCustomEventHandler(task.EventTask):
    _defaults = {
        "name": "YourCustomEventHandler",
        "description": "Description of your custom event handler",
        "acts_on": "new:observable:(ipv4|domain)",  # Regex pattern
    }
    
    def run(self, message: EventMessage) -> None:
        # Get the object from the event
        yeti_object = message.event.yeti_object
        
        # Process based on event type
        if isinstance(message.event, ObjectEvent):
            # Handle new/updated object
            pass
        elif isinstance(message.event, LinkEvent):
            # Handle new link
            pass
            
        # Perform actions based on the event

# Register the task
taskmanager.TaskManager.register_task(YourCustomEventHandler)
```

### Key Methods and Properties

| Method/Property | Description |
|-----------------|-------------|
| `_defaults` | Dictionary defining task name, description, and event pattern |
| `acts_on` | Regular expression pattern matching event types to handle |
| `run(message)` | Method called when a matching event is received |

Sources: [plugins/events/public/dockerhub.py:12-58](), [core/events/consumers.py:73-116]()

## Plugin Organization

YETI organizes plugins into specific directories by type and visibility:

```mermaid
graph TD
    plugins["plugins/"] --> feeds["feeds/"]
    plugins --> analytics["analytics/"]
    plugins --> events["events/"]
    
    feeds --> feeds_public["public/"]
    feeds --> feeds_private["private/"]
    
    analytics --> analytics_public["public/"]
    analytics --> analytics_private["private/"]
    
    events --> events_public["public/"]
    events --> events_private["private/"]
    
    feeds_public --> feeds_public_files["urlhaus.py<br>hybrid_analysis.py<br>phishtank.py<br>etc."]
    feeds_private --> feeds_private_files["Custom private feeds"]
    
    analytics_public --> analytics_public_files["dockerhub.py<br>etc."]
    analytics_private --> analytics_private_files["Custom private analytics"]
    
    events_public --> events_public_files["dockerhub.py<br>etc."]
    events_private --> events_private_files["Custom private events"]
```

- **Public plugins**: Included in the core codebase and available to all users
- **Private plugins**: Directory for your custom, organization-specific extensions
- **File naming**: Each plugin is a Python module with a descriptive name
- **Task registration**: All tasks must be registered with `TaskManager.register_task()`

Private plugins directories have a `.gitignore` file to prevent accidentally committing your custom code to the main repository.

Sources: [plugins/events/private/README.md](), [plugins/events/private/.gitignore]()

## Best Practices

When creating custom plugins for YETI, consider these best practices:

### Error Handling

- Use try/except blocks to handle API failures and parsing errors
- Log exceptions with appropriate context using `self.logger`
- Gracefully continue execution when possible, skipping problematic items
- Validate input data before processing

### Performance Considerations

- Use the `_filter_observables_by_time()` method to avoid re-processing old data
- Process data in batches where appropriate
- Consider pagination for large datasets
- Ensure reasonable frequency settings for feed tasks

### Integration with Core YETI

- Use standard context format for observables
- Apply consistent tagging
- Create meaningful relationships between objects
- Follow the existing plugin patterns for consistency

### Example: Proper Context and Relationships

```python
# Adding context
observable.add_context("your_source_name", {
    "source": "your_source_name",
    "first_seen": timestamp,
    "analysis_result": result,
    "score": score,
    "additional_metadata": metadata
})

# Creating relationships
source_observable.link_to(target_observable, "relationship_type", "your_source_name")
```

Sources: [plugins/feeds/public/urlhaus.py:72-86](), [plugins/analytics/public/dockerhub.py:86-100](), [plugins/feeds/public/hybrid_analysis.py:49-93]()

---

