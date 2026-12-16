<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 8 API Reference · fetched 2026-12-14 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This document provides a technical reference for the MiniMax-M2 API, focusing on the OpenAI-compatible `/v1/chat/completions` endpoint, inference parameters, and message format requirements. It is intended for developers integrating MiniMax-M2 via API, whether using the hosted MiniMax Open Platform or self-hosted inference engines (SGLang, vLLM).

For deployment instructions, see [SGLang Deployment](#5) or [vLLM Deployment](#6). For tool calling integration, see [Tool Calling System](#7).

---

## Purpose and Scope

This page covers:

- The structure and requirements of the MiniMax-M2 API, including endpoint details and message formats.
- Recommended inference parameters for optimal performance.
- The critical requirement to preserve `` tags in the output. **It is mandatory to preserve these tags in the message history** when making subsequent API calls. Removing or altering `` content in its original form in the message history.

**Table: Message Role Types**

| Role      | Description                                 |
|-----------|---------------------------------------------|
| system    | System prompt or instructions               |
| user      | User input                                  |
| assistant | Model output (may include ` ...\"}"]
    U2["{\"role\": \"user\", \"content\": ...}"]
    A2["{\"role\": \"assistant\", \"content\": \" ...\"}"]
    U1 --> A1
    A1 --> U2
    U2 --> A2
    note right of A1: " must be preserved in next request"
```

Sources:  
- [README.md:162]()
- [docs/sglang_deploy_guide_cn.md:88-90]()
- [docs/vllm_deploy_guide.md:75-77]()

---

## 4. API Endpoints and Compatibility

### 4.1. Endpoint Specification

- **Path:** `/v1/chat/completions`
- **Method:** `POST`
- **Content-Type:** `application/json`
- **Authentication:** Depends on deployment (API key for hosted, none for local by default)

### 4.2. OpenAI SDK Compatibility

The API is designed to be compatible with the OpenAI SDK and most OpenAI-compatible clients. This includes:

- Message format
- Parameter names
- Response schema

**Testing Example (cURL):**
```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M2",
        "messages": [
            {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": [{"type": "text", "text": "Who won the world series in 2020?"}]}
        ]
    }'
```

**Diagram: "API Endpoint to Engine Mapping"**

```mermaid
flowchart LR
    Client["API Client"]
    Endpoint["/v1/chat/completions"]
    SGLang["sglang.launch_server"]
    vLLM["vllm.serve"]
    Client --> Endpoint
    Endpoint --> SGLang
    Endpoint --> vLLM
```

Sources:  
- [docs/sglang_deploy_guide_cn.md:80-92]()
- [docs/vllm_deploy_guide.md:67-79]()

---

## 5. Error Handling and Compatibility Notes

- If you encounter errors related to model support, ensure you are using the latest version of SGLang (`>= v0.5.4.post1`) or vLLM.
- For CUDA or memory errors in vLLM, use the `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` parameter.
- For Hugging Face network issues, set the `HF_ENDPOINT` environment variable to a mirror.

**Table: Common Issues and Solutions**

| Issue                                      | Solution                                                      |
|---------------------------------------------|---------------------------------------------------------------|
| Model not supported                        | Upgrade SGLang/vLLM to latest version                         |
| CUDA error (vLLM)                          | Add `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` |
| Hugging Face download/network problems      | Set `export HF_ENDPOINT=https://hf-mirror.com`                |

Sources:  
- [docs/sglang_deploy_guide_cn.md:96-106]()
- [docs/vllm_deploy_guide.md:83-105]()

---

## 6. Bridging Natural Language and Code Entities

**Diagram: "API Reference: Natural Language to Code Entity Mapping"**

```mermaid
erDiagram
    "API Client" ||--o{ "POST /v1/chat/completions" : uses
    "POST /v1/chat/completions" ||--o{ "sglang.launch_server" : handled_by
    "POST /v1/chat/completions" ||--o{ "vllm.serve" : handled_by
    "sglang.launch_server" ||--o{ "MiniMaxAI/MiniMax-M2" : loads
    "vllm.serve" ||--o{ "MiniMaxAI/MiniMax-M2" : loads
```

Sources:  
- [README.md:139-143,159-162]()
- [docs/sglang_deploy_guide_cn.md:47-61,63-76,80-92]()
- [docs/vllm_deploy_guide.md:43-63,67-79]()

---

## Summary

- Use `/v1/chat/completions` for all chat-based inference.
- Always preserve `` tags in assistant message history.
- Use recommended parameters: `temperature=1.0`, `top_p=0.95`, `top_k=40`.
- The API is OpenAI-compatible and works with standard SDKs.
- For deployment, troubleshooting, or tool calling, refer to the appropriate documentation pages.

---

**Sources:**  
- [README.md:139-162]()  
- [docs/sglang_deploy_guide_cn.md:47-61,63-76,80-92,96-106]()  
- [docs/vllm_deploy_guide.md:43-63,67-79,83-105]()

---

