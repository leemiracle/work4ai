<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/api.py](modules/api/api.py)
- [modules/api/models.py](modules/api/models.py)

</details>



This document provides a comprehensive reference for the REST API of Stable Diffusion Web UI. The API allows programmatic access to all major functions of the web interface, enabling integration with external applications, automation of workflows, and headless operation. For information about launching the API, see [Installation and Setup](#2).

## 1. API Overview

The Stable Diffusion Web UI provides a FastAPI-based REST API that mirrors the functionality available in the graphical interface. When enabled, the API allows external applications to perform operations such as:

- Generating images with text-to-image and image-to-image
- Monitoring generation progress
- Managing models, VAEs, and embeddings
- Accessing and modifying configuration settings
- Running scripts (XYZ grid, prompt matrix, etc.)
- Training embeddings and hypernetworks

The API can be used in both authenticated and unauthenticated modes, with comprehensive error handling and progress tracking.

### API Architecture

```mermaid
graph TD
    Client[Client Application] -->|HTTP Requests| APIRouter[API Router]
    
    subgraph "API Layer"
        APIRouter -->|Authentication| Auth[Authentication Middleware]
        APIRouter -->|Handling| Endpoints[API Endpoints]
        APIRouter -->|Responses| Serialization[Response Serialization]
        APIRouter -->|Errors| ErrorHandling[Error Handling]
    end
    
    subgraph "Core Services"
        Endpoints -->|Image Generation| ImageGen[Processing Pipeline]
        Endpoints -->|Configuration| Config[Configuration System]
        Endpoints -->|Models| ModelMgmt[Model Management]
        Endpoints -->|Scripts| ScriptRunner[Script System]
    end
    
    subgraph "Data Models"
        RequestModels[Request Models]
        ResponseModels[Response Models]
    end
    
    Endpoints --> RequestModels
    Endpoints --> ResponseModels
```

Sources: [modules/api/api.py:199-279](). [modules/api/api.py:135-196]().

### Endpoints Overview

```mermaid
graph TD
    subgraph "API Endpoints /sdapi/v1"
        Txt2Img[/txt2img]
        Img2Img[/img2img]
        Progress[/progress]
        ExtraSingle[/extra-single-image]
        ExtraBatch[/extra-batch-images]
        Config[/options]
        Samplers[/samplers]
        Schedulers[/schedulers]
        Models[/sd-models]
        VAEs[/sd-vae]
        Interrupt[/interrupt]
        Interrogate[/interrogate]
        Scripts[/scripts]
        PNGInfo[/png-info]
        Memory[/memory]
        Embeddings[/embeddings]
        CreateEmbed[/create/embedding]
        TrainEmbed[/train/embedding]
        Hypernetworks[/hypernetworks]
        Extensions[/extensions]
    end
    
    Image[Image Generation] --- Txt2Img & Img2Img
    Processing[Image Processing] --- ExtraSingle & ExtraBatch & PNGInfo
    ModelManagement[Model Management] --- Models & VAEs & Hypernetworks & Embeddings
    Control[Control] --- Progress & Interrupt
    Analysis[Analysis] --- Interrogate & Memory
    Training[Training] --- CreateEmbed & TrainEmbed
    Config[Configuration] --- Samplers & Schedulers & Options
    Extension[Extensions] --- Scripts & Extensions
```

Sources: [modules/api/api.py:211-250]().

## 2. Authentication and Security

The API supports HTTP Basic Authentication, which can be enabled by launching the application with the `--api-auth` parameter.

```mermaid
sequenceDiagram
    participant Client
    participant APIRouter
    participant Auth
    participant Endpoints
    
    Client->>APIRouter: HTTP Request
    
    alt Authentication Enabled
        APIRouter->>Auth: Verify Credentials
        Auth->>Auth: Compare username/password
        
        alt Valid Credentials
            Auth->>Endpoints: Allow Request
            Endpoints->>Client: Response
        else Invalid Credentials
            Auth->>Client: 401 Unauthorized
        end
        
    else Authentication Disabled
        APIRouter->>Endpoints: Pass Request
        Endpoints->>Client: Response
    end
```

To enable authentication, use:
```
--api-auth username:password
```

Multiple credentials can be provided by comma separation:
```
--api-auth user1:pass1,user2:pass2
```

Sources: [modules/api/api.py:201-207](). [modules/api/api.py:274-284]().

## 3. Image Generation Endpoints

### 3.1 Text-to-Image (`/sdapi/v1/txt2img`)

Generates images from text prompts, equivalent to the txt2img tab in the Web UI.

**Method**: POST

**Request Body**: StableDiffusionTxt2ImgProcessingAPI object with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | string | The text prompt for generation |
| negative_prompt | string | Text prompt for concepts to avoid |
| width | integer | Output image width |
| height | integer | Output image height |
| steps | integer | Number of sampling steps |
| cfg_scale | float | Guidance scale (how closely to follow prompt) |
| sampler_name | string | Name of the sampler to use |
| seed | integer | Random seed for generation |
| batch_size | integer | Number of images to generate |
| n_iter | integer | Number of iterations |
| script_name | string | (Optional) Script to run |
| script_args | array | (Optional) Arguments for the script |
| save_images | boolean | Whether to save images to disk |

**Response**: JSON object containing:
- `images`: Array of base64-encoded images
- `parameters`: Parameters used for generation
- `info`: Additional information about the generation process

**Example Request**:
```json
{
  "prompt": "a photograph of an astronaut riding a horse",
  "negative_prompt": "blurry, bad quality",
  "steps": 20,
  "sampler_name": "Euler a",
  "cfg_scale": 7,
  "width": 512,
  "height": 512,
  "seed": -1
}
```

Sources: [modules/api/api.py:432-490](). [modules/api/models.py:100-113]().

### 3.2 Image-to-Image (`/sdapi/v1/img2img`)

Generates images based on input images, equivalent to the img2img tab in the Web UI.

**Method**: POST

**Request Body**: StableDiffusionImg2ImgProcessingAPI object with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | string | The text prompt for generation |
| negative_prompt | string | Text prompt for concepts to avoid |
| init_images | array | Base64-encoded input images |
| width | integer | Output image width |
| height | integer | Output image height |
| denoising_strength | float | Strength of denoising (0-1) |
| mask | string | (Optional) Base64-encoded mask image |
| steps | integer | Number of sampling steps |
| cfg_scale | float | Guidance scale |
| sampler_name | string | Name of the sampler to use |
| seed | integer | Random seed for generation |
| script_name | string | (Optional) Script to run |
| script_args | array | (Optional) Arguments for the script |
| save_images | boolean | Whether to save images to disk |

**Response**: JSON object containing:
- `images`: Array of base64-encoded images
- `parameters`: Parameters used for generation
- `info`: Additional information about the generation process

Sources: [modules/api/api.py:492-565](). [modules/api/models.py:115-132]().

### 3.3 Progress Tracking (`/sdapi/v1/progress`)

Provides information about the current generation progress.

**Method**: GET

**Parameters**:
- `skip_current_image` (optional): Boolean, if true doesn't return the current in-progress image

**Response**: ProgressResponse object containing:
- `progress`: Float value between 0-1 showing completion status
- `eta_relative`: Estimated time remaining in seconds
- `state`: Current state information
- `current_image`: Base64 encoded current in-progress image
- `textinfo`: Text information about the current process

Sources: [modules/api/api.py:602-628](). [modules/api/models.py:186-195]().

## 4. Image Processing Endpoints

### 4.1 Single Image Extras (`/sdapi/v1/extra-single-image`)

Performs post-processing operations on a single image (upscaling, face restoration, etc.).

**Method**: POST

**Request Body**: ExtrasSingleImageRequest object with:
- `image`: Base64-encoded image
- Various upscaling/restoration parameters

**Response**: ExtrasSingleImageResponse object containing:
- `image`: Base64-encoded processed image
- `html_info`: HTML string with information about processing

Sources: [modules/api/api.py:567-575](). [modules/api/models.py:144-166]().

### 4.2 Batch Image Extras (`/sdapi/v1/extra-batch-images`)

Performs post-processing operations on multiple images.

**Method**: POST

**Request Body**: ExtrasBatchImagesRequest object with:
- `imageList`: Array of FileData objects (each with base64 image data)
- Various upscaling/restoration parameters

**Response**: ExtrasBatchImagesResponse object containing:
- `images`: Array of base64-encoded processed images
- `html_info`: HTML string with information about processing

Sources: [modules/api/api.py:577-586](). [modules/api/models.py:172-176]().

### 4.3 PNG Info (`/sdapi/v1/png-info`)

Extracts generation parameters and metadata from a PNG image.

**Method**: POST

**Request Body**: PNGInfoRequest object with:
- `image`: Base64-encoded PNG image

**Response**: PNGInfoResponse object containing:
- `info`: Raw generation parameters as string
- `items`: Dictionary of extracted metadata
- `parameters`: Parsed generation parameters as dictionary

Sources: [modules/api/api.py:588-600](). [modules/api/models.py:178-184]().

## 5. Model Management Endpoints

### 5.1 Available Models and Resources

The API provides endpoints to query available models and resources:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/sd-models` | GET | List available Stable Diffusion checkpoints |
| `/sdapi/v1/sd-vae` | GET | List available VAE models |
| `/sdapi/v1/hypernetworks` | GET | List available hypernetworks |
| `/sdapi/v1/face-restorers` | GET | List available face restoration models |
| `/sdapi/v1/realesrgan-models` | GET | List available Real-ESRGAN models |
| `/sdapi/v1/prompt-styles` | GET | List available prompt styles |
| `/sdapi/v1/embeddings` | GET | List loaded and skipped embeddings |
| `/sdapi/v1/samplers` | GET | List available samplers |
| `/sdapi/v1/schedulers` | GET | List available schedulers |
| `/sdapi/v1/upscalers` | GET | List available upscalers |
| `/sdapi/v1/latent-upscale-modes` | GET | List available latent upscale modes |

Sources: [modules/api/api.py:211-247](). [modules/api/api.py:693-769]().

### 5.2 Model Refresh and Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/refresh-checkpoints` | POST | Refresh the list of available checkpoints |
| `/sdapi/v1/refresh-vae` | POST | Refresh the list of available VAEs |
| `/sdapi/v1/refresh-embeddings` | POST | Reload textual inversion embeddings |
| `/sdapi/v1/unload-checkpoint` | POST | Unload model from GPU memory |
| `/sdapi/v1/reload-checkpoint` | POST | Reload model into GPU memory |

Sources: [modules/api/api.py:235-243](). [modules/api/api.py:654-664](). [modules/api/api.py:771-781]().

## 6. Configuration Management

### 6.1 Options Management (`/sdapi/v1/options`)

The API allows retrieving and setting configuration options.

**GET Method**: Retrieves all current options

**Response**: OptionsModel object containing all configuration options

**POST Method**: Updates configuration options

**Request Body**: Dictionary of option keys and values to update

**Example Request to Change Model**:
```json
{
  "sd_model_checkpoint": "v1-5-pruned-emaonly.safetensors"
}
```

Sources: [modules/api/api.py:667-687](). [modules/api/models.py:209-219]().

### 6.2 Command Flags (`/sdapi/v1/cmd-flags`)

Retrieves the command-line flags the application was started with.

**Method**: GET

**Response**: FlagsModel object containing all command-line parameters

Sources: [modules/api/api.py:689-690](). [modules/api/models.py:221-231]().

## 7. Advanced Features

### 7.1 Interrogate API (`/sdapi/v1/interrogate`)

Analyzes an image to generate a caption or tags.

**Method**: POST

**Request Body**: InterrogateRequest object with:
- `image`: Base64-encoded image
- `model`: Model to use ("clip" or "deepdanbooru")

**Response**: InterrogateResponse object containing:
- `caption`: Generated caption or tags

Sources: [modules/api/api.py:630-647](). [modules/api/models.py:196-201]().

### 7.2 Creating and Training Embeddings/Hypernetworks

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/create/embedding` | POST | Create a new textual inversion embedding |
| `/sdapi/v1/train/embedding` | POST | Train a textual inversion embedding |
| `/sdapi/v1/create/hypernetwork` | POST | Create a new hypernetwork |
| `/sdapi/v1/train/hypernetwork` | POST | Train a hypernetwork |

These endpoints accept complex parameter sets for creating and training custom embeddings and hypernetworks.

Sources: [modules/api/api.py:783-849](). [modules/api/models.py:203-207]().

### 7.3 Memory Stats (`/sdapi/v1/memory`)

Provides information about system and CUDA memory usage.

**Method**: GET

**Response**: MemoryResponse object containing:
- `ram`: System memory information (used, free, total)
- `cuda`: CUDA memory information (if available)

Sources: [modules/api/api.py:851-884](). [modules/api/models.py:297-299]().

## 8. Script and Extension System

### 8.1 Available Scripts (`/sdapi/v1/scripts`)

Lists available scripts for txt2img and img2img processing.

**Method**: GET

**Response**: ScriptsList object containing:
- `txt2img`: List of script names for txt2img
- `img2img`: List of script names for img2img

Sources: [modules/api/api.py:294-298](). [modules/api/models.py:302-304]().

### 8.2 Script Information (`/sdapi/v1/script-info`)

Provides detailed information about available scripts.

**Method**: GET

**Response**: List of ScriptInfo objects containing:
- `name`: Script name
- `is_alwayson`: Whether the script is always active
- `is_img2img`: Whether the script is for img2img
- `args`: List of script arguments with metadata

Sources: [modules/api/api.py:300-306](). [modules/api/models.py:307-320]().

### 8.3 Using Scripts in API Requests

To use scripts via the API, include the following in your txt2img or img2img request:

1. **Selectable scripts**: Set `script_name` to the script name and provide `script_args` as an array

2. **Always-on scripts**: Include an `alwayson_scripts` object with script configurations:
   ```json
   {
     "alwayson_scripts": {
       "script_name": {
         "args": [arg1, arg2, ...]
       }
     }
   }
   ```

Sources: [modules/api/api.py:335-361](). [modules/api/api.py:460-461](). [modules/api/api.py:530-531]().

### 8.4 Extensions List (`/sdapi/v1/extensions`)

Lists installed extensions with their information.

**Method**: GET

**Response**: List of ExtensionItem objects containing extension details

Sources: [modules/api/api.py:886-903](). [modules/api/models.py:322-329]().

## 9. Control Endpoints

### 9.1 Interrupting and Skipping (`/sdapi/v1/interrupt`, `/sdapi/v1/skip`)

These endpoints allow controlling ongoing generation processes.

**Method**: POST

**Interrupt**: Stops the current generation process
**Skip**: Skips to the next image in a batch/iteration

Sources: [modules/api/api.py:649-652](). [modules/api/api.py:664-665]().

### 9.2 Server Management

If enabled with `--api-server-stop`, these endpoints allow controlling the server:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/server-kill` | POST | Completely stops the program |
| `/sdapi/v1/server-restart` | POST | Restarts the program if possible |
| `/sdapi/v1/server-stop` | POST | Gracefully stops the server |

Sources: [modules/api/api.py:248-251](). [modules/api/api.py:917-927]().

## 10. Error Handling

The API provides structured error responses using the standard HTTP status codes:

- `400`: Bad Request - Invalid parameters
- `401`: Unauthorized - Authentication required
- `404`: Not Found - Resource not found
- `422`: Unprocessable Entity - Validation error
- `500`: Internal Server Error - Unexpected error

Error responses are returned as JSON objects with:
- `error`: Error type
- `detail`: Error detail
- `body`: Request body (if applicable)
- `errors`: Full error message

```mermaid
flowchart TD
    Request[API Request] --> Validation[Request Validation]
    Validation -->|Valid| Processing[Request Processing]
    Validation -->|Invalid| Error422[422 Unprocessable Entity]
    
    Processing -->|Success| Response[Success Response]
    Processing -->|Resources Not Found| Error404[404 Not Found]
    Processing -->|Server Error| Error500[500 Internal Server Error]
    Processing -->|Authentication Failure| Error401[401 Unauthorized]
    
    Error401 & Error404 & Error422 & Error500 --> ErrorResponse[JSON Error Response]
```

Sources: [modules/api/api.py:167-196]().

## 11. API Security Considerations

### Image URL Requests

By default, the API can download images from URLs in requests. This can be controlled with:

- `--api-enable-requests`: Set to allow URL image loading (default: true)
- `--api-forbid-local-requests`: Set to prevent requests to local resources (default: false)
- `--api-useragent`: Set to specify a User-Agent for outgoing requests

Sources: [modules/api/api.py:58-84]().

---

