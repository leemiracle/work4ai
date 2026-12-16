<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 7 Auto-Labeling · fetched 2026-11-19 -->

# Auto-Labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py)
- [backend/auto_labeling/pipeline/__init__.py](backend/auto_labeling/pipeline/__init__.py)
- [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)
- [backend/auto_labeling/tests/test_views.py](backend/auto_labeling/tests/test_views.py)
- [backend/auto_labeling/urls.py](backend/auto_labeling/urls.py)
- [backend/auto_labeling/views.py](backend/auto_labeling/views.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



Auto-Labeling is a feature in doccano that automates the annotation process by integrating with external APIs. This feature allows users to automatically generate labels for documents, which can then be reviewed and corrected by human annotators, significantly reducing the time required for manual annotation.

## Overview

The Auto-Labeling system enables users to connect doccano to external NLP services or custom APIs to automatically apply labels to text. It features a flexible configuration system that supports different annotation tasks including text classification, sequence labeling, and sequence-to-sequence tasks.

```mermaid
graph TD
    subgraph "User Interface"
        UI["Annotation Interface"]
        Settings["Project Settings"]
    end
    
    subgraph "Auto-Labeling Components"
        Config["AutoLabelingConfig"]
        Templates["Templates"]
        RequestModel["RequestModel"]
        MappingTemplate["MappingTemplate"]
        PostProcessor["PostProcessor"]
    end
    
    subgraph "External Services"
        API["External APIs"]
    end
    
    subgraph "Database"
        DB["Stored Labels"]
    end
    
    UI -- "Trigger auto-labeling" --> Process["AutomatedLabeling"]
    Settings -- "Configure" --> Config
    Process -- "Uses" --> Config
    Config -- "Contains" --> Templates
    Config -- "Contains" --> RequestModel
    Config -- "Contains" --> MappingTemplate
    Config -- "Contains" --> PostProcessor
    Process -- "Executes" --> Pipeline["execute_pipeline()"]
    Pipeline -- "Sends requests" --> API
    API -- "Returns responses" --> Pipeline
    Pipeline -- "Generates" --> Labels["Labels"]
    Labels -- "Saved to" --> DB
```

Sources: [backend/auto_labeling/views.py](backend/auto_labeling/views.py), [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)

## Components

The Auto-Labeling system consists of the following key components:

### 1. Configuration System
The configuration system allows users to set up and manage auto-labeling configurations, which specify the external API to use, mapping templates, and label mapping settings.

### 2. Request Models
Request models handle communication with external APIs. They format the data and send requests to the APIs.

### 3. Mapping Templates
Mapping templates extract labels from API responses using Jinja2 templating.

### 4. Label Mapping
Label mapping converts external API labels to doccano's internal label format.

### 5. Execution Pipeline
The execution pipeline ties all these components together to process documents and generate labels automatically.

```mermaid
graph TD
    subgraph "Auto-Labeling Pipeline"
        execute["execute_pipeline()"]
        execute --> RequestModel["RequestModelFactory.create()"]
        execute --> Template["MappingTemplate"]
        execute --> Processor["PostProcessor"]
        execute --> pipeline["pipeline()"]
        
        RequestModel -- "1. Create request" --> pipeline
        Template -- "2. Extract labels" --> pipeline
        Processor -- "3. Transform labels" --> pipeline
        
        pipeline --> Labels["Label Collection"]
        Labels --> Category["ClassificationLabels"]
        Labels --> Span["SequenceLabels"]
        Labels --> Text["Seq2seqLabels"]
    end
    
    pipeline -- "4. Send request" --> ExternalAPI["External API"]
    ExternalAPI -- "5. Return response" --> pipeline
    
    Labels -- "6. Save to database" --> DB[(Database)]
```

Sources: [backend/auto_labeling/pipeline/execution.py:22-29](backend/auto_labeling/pipeline/execution.py)

## Supported Task Types

The Auto-Labeling system supports three types of annotation tasks:

1. **Category** (Text Classification): Assigns category labels to entire documents
2. **Span** (Sequence Labeling): Identifies and labels specific spans of text (e.g., named entities)
3. **Text** (Sequence to Sequence): Generates text outputs for given inputs (e.g., translation, summarization)

Each task type corresponds to a specific label collection class that handles the appropriate label format:

| Task Type | Label Collection | Output Format |
|-----------|-----------------|---------------|
| Category | ClassificationLabels | `[{ "label": "Category" }, ...]` |
| Span | SequenceLabels | `[{ "label": "Entity", "start_offset": 0, "end_offset": 5 }, ...]` |
| Text | Seq2seqLabels | `[{ "text": "Generated text" }, ...]` |

Sources: [backend/auto_labeling/pipeline/execution.py:18-19](backend/auto_labeling/pipeline/execution.py)

## API Endpoints

The Auto-Labeling system provides several API endpoints for managing configurations and executing auto-labeling:

```mermaid
graph LR
    subgraph "Auto-Labeling API Endpoints"
        Templates["Template Endpoints"]
        Configs["Configuration Endpoints"]
        Testing["Testing Endpoints"]
        Execution["Execution Endpoint"]
    end
    
    Templates --> ListTemplates["/auto-labeling/templates"]
    Templates --> DetailTemplate["/auto-labeling/templates/{option_name}"]
    
    Configs --> ListConfigs["/auto-labeling/configs"]
    Configs --> DetailConfig["/auto-labeling/configs/{config_id}"]
    
    Testing --> RequestTest["/auto-labeling/request-testing"]
    Testing --> ExtractorTest["/auto-labeling/label-extractor-testing"]
    Testing --> MapperTest["/auto-labeling/label-mapper-testing"]
    
    Execution --> ExecuteLabeling["/auto-labeling?example={id}"]
```

Sources: [backend/auto_labeling/urls.py:14-37](backend/auto_labeling/urls.py), [backend/auto_labeling/views.py](backend/auto_labeling/views.py)

## Auto-Labeling Process Flow

The following sequence diagram illustrates the auto-labeling process flow:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend as AutomatedLabeling
    participant Pipeline as execute_pipeline
    participant ExternalAPI
    participant Database
    
    User->>Frontend: Click "Auto Label" button
    Frontend->>Backend: Send request with example ID
    Backend->>Backend: Retrieve configs for project
    
    loop For each config
        Backend->>Pipeline: Execute pipeline with example data
        Pipeline->>ExternalAPI: Send request
        ExternalAPI->>Pipeline: Return response
        Pipeline->>Pipeline: Extract labels using template
        Pipeline->>Pipeline: Map labels to internal format
        Pipeline->>Backend: Return label collection
        Backend->>Database: Save labels to database
    end
    
    Backend->>Frontend: Return success response
    Frontend->>User: Display auto-generated labels
```

Sources: [backend/auto_labeling/views.py:150-162](backend/auto_labeling/views.py)

## Setting Up Auto-Labeling

To set up Auto-Labeling for a project, follow these steps:

1. Go to the project settings and open the "Auto Labeling" tab
2. Click the "Create" button to create a new configuration
3. Select a template (e.g., Amazon Comprehend, Custom REST API)
4. Set the required parameters for the selected template
5. Test the configuration with sample text
6. Define the mapping template to extract labels from the API response
7. Define label mappings to convert API labels to your project's labels
8. Save the configuration

### Pre-defined Services

Doccano provides templates for several pre-defined services:

- Amazon Comprehend Sentiment Analysis
- Google Cloud Natural Language API
- Custom REST API
- And other NLP services

Users can also set up custom REST APIs to integrate with their own machine learning models.

## Examples

### Amazon Comprehend Sentiment Analysis

Here's how to set up Auto-Labeling with Amazon Comprehend Sentiment Analysis:

1. Select "Amazon Comprehend Sentiment Analysis" template
2. Set parameters:
   - `aws_access_key`
   - `aws_secret_access_key`
   - `region_name` (e.g., "us-west-2")
   - `language_code` (e.g., "en")
3. Test the parameters with sample text
4. Specify response mapping:
   ```json
   [
     {
       "label": "{{ input.Sentiment }}"
     }
   ]
   ```
5. Specify label mapping (e.g., "POSITIVE" → "positive")
6. Save the configuration and enable auto-labeling

### Custom REST API

For custom ML models, you can set up Auto-Labeling with a custom REST API:

1. Select "Custom REST Request" template
2. Set parameters:
   - `url`: Your API endpoint
   - `method`: POST
3. Add body parameters:
   - Key: "text", Value: "{{ text }}"
4. Test the parameters with sample text
5. Specify response mapping based on your API's response format
6. Specify label mapping if needed
7. Save the configuration and enable auto-labeling

## Implementation Details

### Configuration Model

The `AutoLabelingConfig` model stores all the information needed for auto-labeling:

- `model_name`: The name of the external API or model
- `model_attrs`: The parameters for the API request
- `template`: The template for extracting labels from the API response
- `label_mapping`: The mapping from external labels to internal labels
- `task_type`: The type of annotation task (Category, Span, or Text)

Sources: [backend/auto_labeling/views.py:50-66](backend/auto_labeling/views.py)

### Execution Pipeline

The `execute_pipeline` function in the backend handles the auto-labeling process:

1. Creates a request model using `RequestModelFactory.create`
2. Creates a mapping template using `MappingTemplate`
3. Creates a post-processor using `PostProcessor`
4. Executes the pipeline to generate labels
5. Formats the labels according to the task type

Sources: [backend/auto_labeling/pipeline/execution.py:22-29](backend/auto_labeling/pipeline/execution.py)

### Error Handling

The Auto-Labeling system includes several exception classes to handle common errors:

- `URLConnectionError`: Failed to connect to the external API
- `AWSTokenError`: Invalid AWS security token
- `SampleDataException`: The API response doesn't contain any labels
- `TemplateMappingError`: The response can't be mapped using the template
- `ResponseJSONDecodeError`: The API response can't be decoded as JSON

Sources: [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py), [backend/auto_labeling/views.py:69-102](backend/auto_labeling/views.py)

## Permission Requirements

Auto-Labeling functionality is restricted based on user roles:

- Configuring Auto-Labeling requires project admin permissions
- Executing Auto-Labeling requires project member permissions

Sources: [backend/auto_labeling/views.py:32-33, 53, 65-66, 151](backend/auto_labeling/views.py)

## Related Documentation

For step-by-step instructions with screenshots on setting up Auto-Labeling, refer to the advanced documentation on Auto-Labeling configuration.

Sources: [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)

---

