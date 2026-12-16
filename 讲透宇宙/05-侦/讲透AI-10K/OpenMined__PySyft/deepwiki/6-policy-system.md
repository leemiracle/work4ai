<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 6 Policy System · fetched 2026-11-19 -->

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



The Policy System is a foundational security component in PySyft that governs code execution and data access. It provides mechanisms to control what data a function can access (via Input Policies) and what results can be returned (via Output Policies). This system is essential for maintaining privacy and security when executing user-submitted code on sensitive data.

For information about specific policy types, see [Input Policies](#6.1) and [Output Policies](#6.2).

## Policy System Architecture

The policy system acts as a security layer between user code and private data. Policies define constraints that are enforced during code execution and must be approved by data owners before code can access private data.

```mermaid
flowchart TD
    subgraph "Data Scientist"
        DS["Data Scientist"]
        Code["Python Code"]
    end

    subgraph "PySyft Policy System"
        InputPolicy["Input Policy"]
        OutputPolicy["Output Policy"]
        ValidationEngine["Policy Validation Engine"]
    end

    subgraph "Execution"
        CodeExec["Code Execution"]
    end

    subgraph "Data Owner"
        DO["Data Owner"]
        Review["Policy Review"]
    end

    subgraph "Private Data"
        Data["Sensitive Data"]
    end

    DS -->|"Submit"| Code
    Code -->|"Attached to"| InputPolicy
    Code -->|"Attached to"| OutputPolicy
    
    InputPolicy -->|"Reviewed by"| DO
    OutputPolicy -->|"Reviewed by"| DO
    DO -->|"Approve/Deny"| Review
    
    InputPolicy -->|"Validates data access"| ValidationEngine
    OutputPolicy -->|"Validates results"| ValidationEngine
    
    ValidationEngine -->|"Controls access"| CodeExec
    CodeExec -->|"Access if approved"| Data
    
    ValidationEngine -->|"Filters results"| DS
```

The diagram illustrates how policies serve as the gatekeepers for both input to and output from user code execution.

Sources: [packages/syft/src/syft/service/policy/policy.py:119-174](). [packages/syft/src/syft/service/code/user_code.py:668-684](), [packages/syft/src/syft/service/code/user_code.py:722-749]()

## Core Policy Types

PySyft implements a hierarchy of policy classes to control different aspects of data access and result disclosure:

```mermaid
classDiagram
    Policy <|-- InputPolicy
    Policy <|-- OutputPolicy
    InputPolicy <|-- ExactMatch
    InputPolicy <|-- EmpyInputPolicy
    OutputPolicy <|-- SingleExecutionExactOutput
    Policy <|-- UserPolicy
    UserPolicy <|-- CustomInputPolicy 
    UserPolicy <|-- CustomOutputPolicy

    class Policy {
        +id: UID
        +init_kwargs: dict
    }
    
    class InputPolicy {
        +is_valid()
        +filter_kwargs()
    }
    
    class OutputPolicy {
        +is_valid()
        +filter_return_values()
    }
    
    class ExactMatch {
        +is_valid()
        +filter_kwargs()
    }

    class SingleExecutionExactOutput {
        +output_readers: list
        +is_valid()
    }
    
    class UserPolicy {
        +code: str
        +validate()
    }

    class CustomInputPolicy {
        +is_valid()
        +filter_kwargs()
    }

    class CustomOutputPolicy {
        +is_valid()
        +filter_return_values()
    }
```

The diagram shows the inheritance relationships between different policy types in the system.

Sources: [packages/syft/src/syft/service/policy/policy.py:120-459]()

### The `Policy` Base Class

The `Policy` class is the foundation of the policy system, providing core functionality for all policy types. It has the following key attributes:

- `id`: A unique identifier for the policy
- `init_kwargs`: A dictionary containing initialization parameters

Sources: [packages/syft/src/syft/service/policy/policy.py:120-172]()

## Policy Implementation in Code Execution

When user code is submitted to a PySyft domain, it must include both input and output policies. These policies are validated during various stages of the code execution process:

```mermaid
sequenceDiagram
    participant DS as Data Scientist
    participant UC as UserCode
    participant IP as InputPolicy
    participant Execution as Code Execution
    participant OP as OutputPolicy
    participant DO as Data Owner
    
    DS->>UC: Submit code with policies
    UC->>DO: Request code review
    DO->>IP: Review input policy
    DO->>OP: Review output policy
    DO->>UC: Approve/deny execution
    
    Note over UC,OP: If approved, execution begins
    
    UC->>IP: Validate input arguments
    IP->>UC: Return filtered inputs
    UC->>Execution: Execute with filtered inputs
    Execution->>OP: Validate output results
    OP->>DS: Return filtered results
```

This sequence diagram shows how policies are enforced during the code execution lifecycle.

Sources: [packages/syft/src/syft/service/code/user_code_service.py:177-196](), [packages/syft/src/syft/service/action/action_service.py:348-414]()

### Input Policy Validation

Input policies control what data a function can access. Before code executes, the input policy checks the requested data against access rules. The `is_valid` method validates inputs, and the `filter_kwargs` method controls what data is passed to the function.

```
def _user_code_execute(self, context, code_item, kwargs, result_id=None):
    # Input policy validation
    input_policy = code_item.get_input_policy(context)
    if not override_execution_permission:
        if input_policy is None:
            if not code_item.is_output_policy_approved(context).unwrap():
                raise SyftException(
                    public_message="Execution denied: Your code is waiting for approval"
                )
            raise SyftException(
                public_message=f"No input policy defined for user code: {code_item.id}"
            )

        # validate input policy, raises if not valid
        input_policy.is_valid(
            context=context,
            usr_input_kwargs=kwargs,
        )

        # Filter input kwargs based on policy
        filtered_kwargs = input_policy.filter_kwargs(
            kwargs=kwargs,
            context=context,
        )
```

Sources: [packages/syft/src/syft/service/action/action_service.py:348-389]()

### Output Policy Validation

Output policies control what results can be returned to the user. After code execution, the output policy validates and potentially filters the results before they are returned to the user.

The execution results are stored through the `store_execution_output` method, which checks if the output policy is approved:

```python
def store_execution_output(self, context, outputs, job_id=None, input_ids=None):
    is_admin = context.role == ServiceRole.ADMIN
    
    output_policy = self.get_output_policy(context)
    
    if output_policy is None and not is_admin:
        raise SyftException(
            public_message="You must wait for the output policy to be approved"
        )
    
    output_ids = filter_only_uids(outputs)
    return context.server.services.output.create(
        context,
        user_code_id=self.id,
        output_ids=output_ids,
        executing_user_verify_key=self.user_verify_key,
        job_id=job_id,
        output_policy_id=self.output_policy_id,
        input_ids=input_ids,
    )
```

Sources: [packages/syft/src/syft/service/code/user_code.py:804-830]()

## Standard Policies

PySyft includes several standard policy implementations:

### Standard Input Policies

1. **ExactMatch**: Ensures that code can only access exactly the data specified in the policy. This is the most common input policy used for data access control.

2. **EmpyInputPolicy**: A minimal input policy used when no specific input validation is needed.

Sources: [packages/syft/src/syft/service/policy/policy.py:459-550]()

### Standard Output Policies

1. **SingleExecutionExactOutput**: Ensures that only the exact outputs from a single execution can be returned to the user.

2. **Constant**: Can be used to define constant values within policies.

Sources: [packages/syft/src/syft/service/policy/policy.py:551-630]()

## Policy Usage in Code Submission

Policies are associated with user code through the `@syft_function` decorator:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(),
    output_policy=sy.SingleExecutionExactOutput()
)
def analyze_health_data(patient_data):
    # Function that analyzes private patient data
    return results
```

When this function is submitted, both the code and its associated policies are sent to the server for review by data owners.

Sources: [notebooks/api/0.8/01-submit-code.ipynb:112-122]()

## Policy Validation Process

The policy validation process involves several steps:

1. **Policy Initialization**: When a policy is created, it is initialized with parameters specifying constraints.

2. **Policy Review**: Data owners review policies to ensure they maintain data privacy.

3. **Pre-execution Validation**: Before code executes, input policies validate access requests.

4. **Post-execution Validation**: After code executes, output policies validate the results.

5. **Result Filtering**: Output policies may filter or transform results before they are returned.

Sources: [packages/syft/src/syft/service/action/action_service.py:348-414](), [packages/syft/src/syft/service/code/user_code.py:804-830]()

## Custom Policies

For advanced use cases, PySyft allows creating custom policies by subclassing `UserPolicy`. These policies can implement custom validation logic through Python code that is reviewed by data owners.

```mermaid
flowchart TD
    subgraph "Custom Policy Creation"
        UF["User-defined Function"]
        CP["Custom Policy Class"]
        PC["Policy Code"]
    end
    
    subgraph "Policy Validation"
        PR["Policy Review"]
        FE["Function Execution"]
        PV["Policy Validation"]
    end
    
    UF -->|"Attached to"| CP
    CP -->|"Contains"| PC
    
    CP -->|"Submitted for"| PR
    PR -->|"If approved"| FE
    FE -->|"Constrained by"| PV
    PV -->|"Uses"| PC
```

Sources: [packages/syft/src/syft/service/policy/policy.py:633-1055](), [notebooks/api/0.8/05-custom-policy.ipynb:102-160]()

### Custom Input Policy Example

Here's an example of a custom input policy from the provided notebook:

```python
@sy.syft_function(
    input_policy=sy.CustomInputPolicy(
"""
def is_valid(context, inputs):
    # Check if 'data' is in inputs and is a numpy array
    if 'data' in inputs and hasattr(inputs['data'], 'shape'):
        # Only allow small arrays (e.g., less than 1000 elements)
        if inputs['data'].size < 1000:
            return sy.InputPolicyValidEnum.VALID
    return sy.InputPolicyValidEnum.INVALID

def filter_kwargs(kwargs, context):
    return kwargs
"""
    ),
    output_policy=sy.SingleExecutionExactOutput()
)
def analyze_small_array(data):
    # Function can only be called with arrays smaller than 1000 elements
    return data.mean()
```

This policy only allows execution if the input numpy array has fewer than 1000 elements.

Sources: [notebooks/api/0.8/05-custom-policy.ipynb:160-184]()

### Custom Output Policy Example

Similarly, custom output policies can control what results are returned:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(),
    output_policy=sy.CustomOutputPolicy(
"""
def is_valid(context, return_value):
    # Only allow returning positive numbers
    if isinstance(return_value, (int, float)) and return_value >= 0:
        return sy.OutputPolicyValidEnum.VALID
    return sy.OutputPolicyValidEnum.INVALID

def filter_return_values(context, return_value):
    # If negative, return 0 instead
    if isinstance(return_value, (int, float)) and return_value < 0:
        return 0
    return return_value
"""
    )
)
def compute_result(data):
    # Even if this returns a negative number, the policy will convert it to 0
    return data.mean()
```

This policy ensures that only non-negative numbers are returned, and converts negative results to 0.

Sources: [notebooks/api/0.8/05-custom-policy.ipynb:186-210]()

## Integration with Request System

Policies are an integral part of the PySyft request system. When code with policies is submitted, a request is created for data owners to review:

```mermaid
flowchart TD
    DS["Data Scientist"] -->|"Submit code"| UC["UserCode"]
    UC --> IP["Input Policy"]
    UC --> OP["Output Policy"]
    
    IP --> Req["Request"]
    OP --> Req
    
    Req -->|"Reviewed by"| DO["Data Owner"]
    DO -->|"Approve/Deny"| Status["Request Status"]
    
    Status -->|"If approved"| Exec["Code Execution"]
    Exec -->|"Returns results to"| DS
```

The Request object contains links to the user code and its associated policies, which data owners review before approving or denying execution.

Sources: [packages/syft/src/syft/service/request/request.py:339-606](), [packages/syft/src/syft/service/code/user_code.py:147-170]()

## Conclusion

The Policy System is a critical component of PySyft's privacy-preserving architecture. It enables fine-grained control over data access and result disclosure, ensuring that sensitive data remains protected even when external users submit code for execution. Through both standard and custom policies, data owners can enforce precise constraints on how their data is used while still enabling valuable analysis.

By requiring explicit approval of policies before code execution, the system maintains the principle of "privacy by design," making it suitable for collaborative data science on sensitive datasets across organizational boundaries.

---

