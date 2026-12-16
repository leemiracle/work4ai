<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page Azure OpenAI and Embeddings/LLMs · fetched 2026-11-13 -->

# Azure OpenAI and Embeddings/LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/openai/langchain_openai/chat_models/azure.py](libs/partners/openai/langchain_openai/chat_models/azure.py)
- [libs/partners/openai/langchain_openai/embeddings/azure.py](libs/partners/openai/langchain_openai/embeddings/azure.py)
- [libs/partners/openai/langchain_openai/embeddings/base.py](libs/partners/openai/langchain_openai/embeddings/base.py)
- [libs/partners/openai/langchain_openai/llms/azure.py](libs/partners/openai/langchain_openai/llms/azure.py)
- [libs/partners/openai/langchain_openai/llms/base.py](libs/partners/openai/langchain_openai/llms/base.py)
- [libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw.yaml.gz](libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw_async.yaml.gz](libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw_async.yaml.gz)
- [libs/partners/openai/tests/integration_tests/embeddings/test_azure.py](libs/partners/openai/tests/integration_tests/embeddings/test_azure.py)
- [libs/partners/openai/tests/integration_tests/embeddings/test_base.py](libs/partners/openai/tests/integration_tests/embeddings/test_base.py)
- [libs/partners/openai/tests/unit_tests/chat_models/test_azure.py](libs/partners/openai/tests/unit_tests/chat_models/test_azure.py)
- [libs/partners/openai/tests/unit_tests/conftest.py](libs/partners/openai/tests/unit_tests/conftest.py)
- [libs/partners/openai/tests/unit_tests/embeddings/test_azure_embeddings.py](libs/partners/openai/tests/unit_tests/embeddings/test_azure_embeddings.py)
- [libs/partners/openai/tests/unit_tests/embeddings/test_base.py](libs/partners/openai/tests/unit_tests/embeddings/test_base.py)
- [libs/partners/openai/tests/unit_tests/llms/test_base.py](libs/partners/openai/tests/unit_tests/llms/test_base.py)

</details>



This page details the implementation of Azure OpenAI integrations within the `langchain-openai` partner package (`libs/partners/openai/`). It covers the core wrapper classes (`AzureChatOpenAI`, `AzureOpenAIEmbeddings`, `AzureOpenAI`), their parameter mapping to the underlying `openai` SDK client, and comprehensive secrets and credential handling (including API keys, Azure Active Directory tokens, and Workload Identity).

---

## 1. Core Integration Classes

Azure OpenAI services require specific endpoint URLs, deployment names, and API versions that differ from standard OpenAI API usage. The `langchain-openai` package provides dedicated wrappers that extend base OpenAI classes to handle these Azure-specific parameters and client initializations.

### AzureChatOpenAI

`AzureChatOpenAI` extends `BaseChatOpenAI` to interact with Azure OpenAI chat completion deployments [libs/partners/openai/langchain_openai/chat_models/azure.py:65-133]().  
Key features:  
- Requires `azure_deployment` name which specifies the deployment in Azure AI platform.  
- Supports `azure_endpoint` URL, `api_version` for Azure's OpenAI REST API.  
- Supports `openai_api_key` and Azure Active Directory tokens (`azure_ad_token`), including dynamic providers.  
- Passes through additional parameters directly to `openai.AzureOpenAI.chat.completions.create(...)`.  
- Supports streaming, retries, and other standard LLM options.

Example instantiation:

```python
from langchain_openai import AzureChatOpenAI

model = AzureChatOpenAI(
    azure_deployment="your-deployment-name",
    api_version="2024-05-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com/",
)
```

When invoking, `AzureChatOpenAI` converts the message list into format suitable for Azure's OpenAI chat completion API, calling the `openai.AzureOpenAI` client under the hood.

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:65-133`()

---

### AzureOpenAIEmbeddings

`AzureOpenAIEmbeddings` inherits from `OpenAIEmbeddings` and provides embedding vector computation using Azure-hosted models [libs/partners/openai/langchain_openai/embeddings/azure.py:16-160]().  
Key features:  
- Supports `azure_endpoint`, `azure_deployment` for the Azure resource and model deployment.  
- Defaults `chunk_size` to 2048 to optimize batch embedding calls for Azure limits [libs/partners/openai/langchain_openai/embeddings/azure.py:159-160]().  
- Supports Azure API versioning and authentication via environment variables or explicit parameters (`AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION`).  
- Supports both synchronous and asynchronous embedding requests.  
- Transparently manages input text chunking, token length constraints, and response aggregation.

Example instantiation:

```python
from langchain_openai import AzureOpenAIEmbeddings

embeddings = AzureOpenAIEmbeddings(
    model="text-embedding-3-large",
    azure_endpoint="https://your-endpoint.openai.azure.com/",
    azure_deployment="your-deployment-name",
    api_version="2024-02-01",
)
```

Sources:
- `libs/partners/openai/langchain_openai/embeddings/azure.py:16-160`()
- `libs/partners/openai/langchain_openai/embeddings/azure.py:159-160`()

---

### AzureOpenAI

`AzureOpenAI` extends `BaseOpenAI` for legacy large language model completions on Azure [libs/partners/openai/langchain_openai/llms/azure.py:21-162]().  
Key features:  
- Accepts `azure_endpoint`, `deployment_name`, and `openai_api_version` parameters for Azure usage.  
- Validates environment config correctness, e.g. disallowing incompatible streaming + batching options [libs/partners/openai/langchain_openai/llms/azure.py:130-137]().  
- Ensures the Azure endpoint URL path ends with `/openai` (required by the SDK) or raises ValueError otherwise [libs/partners/openai/langchain_openai/llms/azure.py:142-152]().  
- Supports `openai_api_key` or Azure Active Directory tokens for authentication.  
- Handles retries, timeouts, and other LLM invocation params identical to OpenAI models but specialized for Azure.

Example instantiation:

```python
from langchain_openai import AzureOpenAI

llm = AzureOpenAI(
    azure_deployment="mydeployment",
    azure_endpoint="https://myresource.openai.azure.com/",
    api_version="2023-05-15",
    openai_api_key="your-api-key",
)
```

Sources:
- `libs/partners/openai/langchain_openai/llms/azure.py:21-162`()
- `libs/partners/openai/langchain_openai/llms/azure.py:130-137`()
- `libs/partners/openai/langchain_openai/llms/azure.py:142-152`()

---

## 2. Architecture and Entity Mapping

This diagram maps natural language system terminology to precise code entities and SDK clients for Azure OpenAI, bridging Natural Language Space to Code Entity Space.

Title: "Azure OpenAI Component Architecture"
```mermaid
graph TD
  NL_AzureChat[""Natural Language: Azure Chat Model""]
  NL_AzureEmb[""Natural Language: Azure Embeddings""]
  NL_AzureLLM[""Natural Language: Azure Legacy LLM""]

  NL_AzureChat -->|Instantiates| AzureChatOpenAI[""AzureChatOpenAI libs/partners/openai/langchain_openai/chat_models/azure.py""]
  NL_AzureEmb -->|Instantiates| AzureOpenAIEmbeddings[""AzureOpenAIEmbeddings libs/partners/openai/embeddings/azure.py""]
  NL_AzureLLM -->|Instantiates| AzureOpenAI[""AzureOpenAI libs/partners/openai/llms/azure.py""]

  AzureChatOpenAI -->|Extends| BaseChatOpenAI[""BaseChatOpenAI libs/partners/openai/chat_models/base.py""]
  AzureOpenAIEmbeddings -->|Extends| OpenAIEmbeddings[""OpenAIEmbeddings libs/partners/openai/embeddings/base.py""]
  AzureOpenAI -->|Extends| BaseOpenAI[""BaseOpenAI libs/partners/openai/llms/base.py""]

  AzureChatOpenAI -->|Calls| OpenAI_SDK[""openai.AzureOpenAI""]
  AzureOpenAIEmbeddings -->|Calls| OpenAI_SDK
  AzureOpenAI -->|Calls| OpenAI_SDK
```

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:65-133`()
- `libs/partners/openai/langchain_openai/embeddings/azure.py:16-160`()
- `libs/partners/openai/langchain_openai/llms/azure.py:21-162`()

---

## 3. Secrets Handling and Credential Management

Azure OpenAI models support multiple authentication modes including explicit API keys, Azure Active Directory tokens, dynamic token callables, and Workload Identity when running in Kubernetes.

### Secrets Storage and Masking

- Secret-related fields such as `openai_api_key` and `azure_ad_token` are stored as `pydantic.SecretStr` [libs/partners/openai/langchain_openai/chat_models/azure.py:18](). This prevents API keys or tokens from appearing in logs or when printing model instances.  
- Secrets can be provided directly as string, `SecretStr`, or as environment variables [libs/partners/openai/langchain_openai/chat_models/azure.py:16]().

### Azure Workload Identity Integration

Azure Workload Identity allows in-cluster Kubernetes pods to authenticate securely without static secrets.

- On initialization, `AzureChatOpenAI` checks presence of environment variables:  
  `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_FEDERATED_TOKEN_FILE` [libs/partners/openai/langchain_openai/chat_models/azure.py:33-37]().  
- If all present, attempts dynamic import of the `azure.identity` and `azure.identity.aio` packages [libs/partners/openai/langchain_openai/chat_models/azure.py:46-47]().  
- Calls `_get_azure_workload_identity_token_providers()` which uses `WorkloadIdentityCredential()` against Azure OpenAI scope (`https://cognitiveservices.azure.com/.default`) to obtain sync and async token providers [libs/partners/openai/langchain_openai/chat_models/azure.py:40-58]().  
- These token providers are bound to the model instance (`azure_ad_token_provider` and `azure_ad_async_token_provider`) and used for authentication transparently [libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:79-80]().  
- If the necessary packages aren't installed, it falls back to standard API key or static token usage [libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:136-137]().

Title: "Azure Workload Identity Authentication Flow"
```mermaid
graph TD
  Init[""AzureChatOpenAI Initialization""] --> CheckEnv{""Check Env Vars AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_FEDERATED_TOKEN_FILE"0}
  CheckEnv -->|Present| ImportAzureId[""import_module('azure.identity') & 'azure.identity.aio' libs/partners/openai/langchain_openai/chat_models/azure.py:46-47""]
  CheckEnv -->|Missing| StandardAuth[""Use API Key or Azure AD Token""]
  ImportAzureId -->|Success| BindProviders[""_get_azure_workload_identity_token_providers() -> WorkloadIdentityCredential() libs/partners/openai/langchain_openai/chat_models/azure.py:40-58""]
  ImportAzureId -->|ImportError| Fallback[""Return None, None libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:136-137""]
  BindProviders --> AssignProviders[""Assign to azure_ad_token_provider and azure_ad_async_token_provider libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:79-80""]
```

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:18`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:16`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:33-37`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:46-47`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:40-58`()
- `libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:79-80`()
- `libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:136-137`()

---

## 4. Summary Table of Azure Integration Classes

| Class Name            | Module Path                             | Base Class           | Key Env Variables                                  |
|-----------------------|---------------------------------------|----------------------|---------------------------------------------------|
| `AzureChatOpenAI`     | `langchain_openai.chat_models.azure`  | `BaseChatOpenAI`     | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` |
| `AzureOpenAIEmbeddings` | `langchain_openai.embeddings.azure`   | `OpenAIEmbeddings`   | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` |
| `AzureOpenAI`         | `langchain_openai.llms.azure`          | `BaseOpenAI`         | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` |

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:1-191`()
- `libs/partners/openai/langchain_openai/embeddings/azure.py:1-160`()
- `libs/partners/openai/langchain_openai/llms/azure.py:1-162`()

---

# Summary

The Azure OpenAI integration in LangChain provides specialized client wrappers for Azure's OpenAI services that respect its distinct API endpoint, deployment management, versioning, and authentication methods. These wrappers extend LangChain's existing base classes for chat, embeddings, and text LLMs, leveraging the underlying `openai` SDK's Azure support.

Secrets and tokens are securely handled with Pydantic's `SecretStr` to prevent accidental leakage, and Kubernetes Workload Identity integration dynamically injects bearer tokens for seamless authentication in cloud-native environments.

---

