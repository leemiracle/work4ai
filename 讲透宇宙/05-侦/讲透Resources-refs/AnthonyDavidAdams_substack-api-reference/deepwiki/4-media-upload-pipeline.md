<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 4 Media Upload Pipeline · fetched 2026-11-16 -->

# Media Upload Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



The Substack media upload pipeline is divided into two distinct architectural patterns based on the media type and file size. While images are handled via a simple synchronous JSON exchange, audio and video assets utilize an asynchronous multi-stage S3 multipart upload process to ensure reliability for large files. Both pipelines eventually store assets in Amazon S3 buckets managed by Substack.

### System Architecture Overview

Substack utilizes dedicated S3 buckets for different media types. Images are typically stored on `substack-post-media.s3.amazonaws.com`, while video and audio assets are routed through `substack-video.s3-accelerate.amazonaws.com` to leverage S3 Transfer Acceleration [ENDPOINTS.md:278-285]().

#### Media Pipeline Mapping
The following diagram maps the high-level ingestion patterns to their respective API routes and backend storage entities.

**Diagram: Media Ingestion Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Image Upload"]
        B["Audio/Video Upload"]
    end

    subgraph "Code Entity Space (API & Storage)"
        direction LR
        POST_IMG["POST /api/v1/image"]
        POST_AUD_INIT["POST /api/v1/audio/upload"]
        POST_AUD_TRANS["POST /api/v1/audio/upload/{id}/transcode"]
        S3_IMG["substack-post-media.s3.amazonaws.com"]
        S3_VID["substack-video.s3-accelerate.amazonaws.com"]
    end

    A --> POST_IMG
    POST_IMG --> S3_IMG
    
    B --> POST_AUD_INIT
    POST_AUD_INIT --> S3_VID
    S3_VID --> POST_AUD_TRANS
```
Sources: [ENDPOINTS.md:278-285](), [openapi.yaml:87-88]()

---

### Image Upload (Synchronous)

The image pipeline is designed for immediate feedback. Clients send a base64-encoded Data URI directly to the Substack API. The server processes the image, uploads it to S3, and returns the final URL along with critical metadata (width, height, and byte size) [ENDPOINTS.md:278-293]().

**Key Requirements:**
*   **Format:** The request body must be a JSON object containing a `data_uri` [ENDPOINTS.md:283-285]().
*   **Metadata:** The response includes `imageWidth`, `imageHeight`, and `bytes`. These fields are mandatory for constructing valid `image2` nodes in the [ProseMirror Document Schema](#5) [ENDPOINTS.md:288-293]().

For details on implementation and ProseMirror embedding, see [Image Upload](#4.1).

Sources: [ENDPOINTS.md:278-293]()

---

### Audio & Video Upload (Asynchronous Multipart)

Audio and video files follow a four-stage lifecycle to handle large payloads that would exceed standard timeout limits. This pipeline is used for both Podcast episodes and Video posts [ENDPOINTS.md:295-316]().

**Pipeline Stages:**
1.  **Initialization:** `POST /api/v1/audio/upload` to request a `media_upload_id` and a set of presigned S3 URLs [ENDPOINTS.md:297-299]().
2.  **S3 Transfer:** Direct `PUT` requests from the client to the presigned URLs provided by Substack [ENDPOINTS.md:301-303]().
3.  **Transcode Trigger:** `POST /api/v1/audio/upload/{id}/transcode` to notify Substack that the upload is complete and processing should begin [ENDPOINTS.md:305-307]().
4.  **Polling:** `GET /api/v1/audio/upload/{id}` to monitor the `status` until it reaches `processed` [ENDPOINTS.md:310-312]().

**Diagram: Async Multipart Sequence**
```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "Substack API"
    participant S3 as "S3-Accelerate"

    C->>S: "POST /api/v1/audio/upload"
    S-->>C: "media_upload_id + Presigned URLs"
    C->>S3: "PUT (Multipart Chunks)"
    C->>S: "POST /api/v1/audio/upload/{id}/transcode"
    loop "Polling"
        C->>S: "GET /api/v1/audio/upload/{id}"
        S-->>C: "status: processing | processed"
    end
```
Sources: [ENDPOINTS.md:295-316]()

For details on handling ETags and polling intervals, see [Audio & Video Upload (S3 Multipart)](#4.2).

---

### Media Endpoint Summary

| Endpoint | Method | Host | Description |
| :--- | :--- | :--- | :--- |
| `/api/v1/image` | `POST` | `{subdomain}` | Synchronous image upload via base64. |
| `/api/v1/audio/upload` | `POST` | `{subdomain}` | Initialize multipart upload session. |
| `/api/v1/audio/upload/{id}/transcode` | `POST` | `{subdomain}` | Finalize upload and start backend processing. |
| `/api/v1/audio/upload/{id}` | `GET` | `{subdomain}` | Poll for transcode/upload status. |

Sources: [ENDPOINTS.md:278-316](), [openapi.yaml:46-51]()

---

