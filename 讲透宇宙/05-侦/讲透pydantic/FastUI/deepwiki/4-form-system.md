<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 4 Form System · fetched 2026-11-25 -->

# Form System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python-fastui/fastui/forms.py](src/python-fastui/fastui/forms.py)
- [src/python-fastui/tests/test_forms.py](src/python-fastui/tests/test_forms.py)

</details>



The Form System in FastUI enables automatic generation, rendering, and validation of web forms directly from Pydantic models. It bridges Python data structures with interactive React form components, handling input unflattening, server-side parsing, validation, and error reporting.

As a parent page, this section provides a high-level architectural overview. For detailed technical mechanics, refer to the child pages:
- [Form Generation](#4.1) — Details on converting Pydantic models to JSON schemas and form fields via `json_schema.py`.
- [Form Validation](#4.2) — Details on server-side parsing (`fastui.forms`), unflattening, and frontend error rendering.

Sources:
- [src/python-fastui/fastui/forms.py:36-49]()
- [src/python-fastui/fastui/components/forms.py:216-229]()

## Form System Architecture

The Form System connects Python data models to web forms through JSON Schema as an intermediary format. Forms are generated from Pydantic models, rendered as React components, processed on submission, and validated against the original model.

```mermaid
flowchart TD
    subgraph "Python Backend"
        PydanticModel["PydanticModel"]
        JsonSchema["JsonSchema"]
        FormFields["FormFields"]
        FastUIForm["FastUIFormComponents"]
    end
    
    subgraph "Frontend Rendering"
        ModelForm["ModelFormComponent"]
        Form["FormComponent"]
        FormFieldComponents["FormFieldComponents"]
        ReactFormElements["ReactFormElements"]
    end
    
    PydanticModel -->|"model_json_schema"| JsonSchema
    JsonSchema -->|"model_json_schema_to_fields"| FormFields
    FormFields --> FastUIForm
    
    FastUIForm -->|"JSON response"| ModelForm
    ModelForm --> Form
    Form --> FormFieldComponents
    FormFieldComponents --> ReactFormElements
    
    subgraph "Form Submission"
        Submit["FormSubmit"]
        FastUIFormDep["fastui_form_dependency"]
        Validation["ModelValidation"]
        Response["ApiResponse"]
    end
    
    ReactFormElements --> Submit
    Submit -->|"POST request"| FastUIFormDep
    FastUIFormDep --> Validation
    Validation --> Response
    Response --> ModelForm
```

Sources:
- [src/python-fastui/fastui/json_schema.py:27-30]()
- [src/python-fastui/fastui/components/forms.py:216-229]()
- [src/python-fastui/fastui/forms.py:36-49]()

## 4.1 Form Generation

FastUI automatically inspects Pydantic models to generate form schemas and fields. By introspecting type annotations, constraints, fields, and nested structures, the backend produces structured field definitions that tell the frontend what controls to render (inputs, textareas, file upload widgets, selects, etc.).

For complete details on schema conversion rules, handling of special annotations like `FormFile` or `Textarea`, and field mappings, see [Form Generation](#4.1).

Sources:
- [src/python-fastui/fastui/json_schema.py:27-30]()
- [src/python-fastui/fastui/forms.py:52-143]()

## 4.2 Form Validation

When a user submits a form, the payload is sent as multipart form data or URL-encoded form data. FastUI's server-side helpers parse and unflatten these inputs into nested dictionaries, matching the original Pydantic model structure. Validation is then executed via Pydantic, raising structured 422 errors if input constraints fail.

For complete details on request unflattening, the `fastui_form()` dependency injection utility, and error payload formatting, see [Form Validation](#4.2).

Sources:
- [src/python-fastui/fastui/forms.py:36-49]()
- [src/python-fastui/fastui/forms.py:176-192]()
- [src/python-fastui/tests/test_forms.py:92-114]()

## Form Containers and Components

FastUI provides container components to host form controls:

- `ModelForm`: Automatically generates fields from a provided Pydantic model and handles submission binding [src/python-fastui/fastui/components/forms.py:166-229]().
- `Form`: Allows manual specification of form fields for custom layouts [src/python-fastui/fastui/components/forms.py:18-162]().

Sources:
- [src/python-fastui/fastui/components/forms.py:18-229]()
- [src/python-fastui/tests/test_forms.py:33-90]()

---

