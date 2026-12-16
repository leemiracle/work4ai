<!-- source: DeepWiki mcp.deepwiki.com · repo black-forest-labs/flux · page 5 Commercial Usage and Licensing · fetched 2026-11-19 -->

# Commercial Usage and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/sampling.py](src/flux/sampling.py)

</details>



This document provides an overview of the licensing models, commercial usage requirements, and compliance mechanisms for FLUX models. FLUX models are distributed under two primary licensing schemes: Apache 2.0 (permissive, commercial-friendly) and FLUX.1-dev Non-Commercial License (requires paid licensing for commercial use).

For detailed license terms and restrictions, see [Model Licenses and Restrictions](#5.1). For usage tracking implementation, see [Usage Tracking and API Integration](#5.2).

## License Overview

FLUX models are distributed under two primary licensing schemes:

| Model Variant | License | Commercial Use | Usage Tracking | License File |
|---------------|---------|----------------|----------------|--------------|
| FLUX.1 [schnell] | Apache 2.0 | ✅ Permitted | Not required | model_licenses/LICENSE-FLUX1-schnell |
| FLUX.1 [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Fill [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Canny [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Depth [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Canny [dev] LoRA | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Depth [dev] LoRA | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Redux [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Kontext [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Krea [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| AutoEncoder | Apache 2.0 | ✅ Permitted | Not required | apache-2.0 |

### Apache 2.0 Licensed Components

**FLUX.1 [schnell]** and the **AutoEncoder** are released under the permissive Apache 2.0 license, allowing:
- Commercial use without licensing fees
- Modification and redistribution
- Use in proprietary software
- No usage tracking requirements

### FLUX.1-dev Non-Commercial Licensed Models

All models with the `[dev]` designation require commercial licensing for business use. The license is formally titled **"FLUX.1 [dev] Non-Commercial License v1.1.1"** and is maintained by Black Forest Labs Inc.

The license defines "Non-Commercial Purpose" as uses where you do not receive direct or indirect payment, including:
- Personal research, experimentation, and testing
- Testing and evaluation by commercial entities in non-production environments
- Charitable organization use for charitable purposes

Commercial use includes:
- Revenue-generating activities
- Direct interactions with or impact on end users
- Training, fine-tuning, or distilling models for commercial use

Sources: [README.md:37-49](), [model_licenses/LICENSE-FLUX1-dev:1-3](), [model_licenses/LICENSE-FLUX1-dev:10]()

## Commercial Licensing Architecture

### License and Usage Tracking Architecture

```mermaid
graph TB
    subgraph LicenseTypes["License Types"]
        ApacheModels["Apache 2.0 Models<br/>FLUX.1 schnell<br/>AutoEncoder"]
        DevModels["FLUX.1-dev Models<br/>All [dev] variants<br/>Non-Commercial License"]
    end
    
    subgraph CommercialPath["Commercial Usage Path"]
        DirectCommercial["Direct Commercial Use<br/>Apache 2.0 models"]
        LicenseRequired["Commercial License Required<br/>Contact bfl.ai/pricing/licensing"]
    end
    
    subgraph TrackingImpl["Usage Tracking Implementation"]
        BFLAPIKey["BFL_API_KEY<br/>Environment variable"]
        TrackUsageFlag["--track_usage<br/>CLI flag"]
        GradioCheckbox["track_usage checkbox<br/>demo_gr.py"]
        StreamlitCheckbox["track_usage checkbox<br/>demo_st.py"]
    end
    
    subgraph ReportingSystem["Usage Reporting System"]
        TrackUsageAPI["track_usage_via_api()<br/>src/flux/util.py"]
        BFLEndpoint["BFL API Endpoint<br/>docs.bfl.ai"]
        MonthlyBilling["Monthly Usage-Based Billing"]
    end
    
    ApacheModels --> DirectCommercial
    DevModels --> LicenseRequired
    
    LicenseRequired --> BFLAPIKey
    BFLAPIKey --> TrackUsageFlag
    BFLAPIKey --> GradioCheckbox
    BFLAPIKey --> StreamlitCheckbox
    
    TrackUsageFlag --> TrackUsageAPI
    GradioCheckbox --> TrackUsageAPI
    StreamlitCheckbox --> TrackUsageAPI
    
    TrackUsageAPI --> BFLEndpoint
    BFLEndpoint --> MonthlyBilling
```

### Obtaining Commercial License

To use FLUX.1 [dev] models commercially:

1. **Request License**: Visit `https://bfl.ai/pricing/licensing` to request a commercial license
2. **Receive API Key**: Upon approval, you receive a `BFL_API_KEY` for usage tracking
3. **Configure Environment**: Set `BFL_API_KEY` as an environment variable
4. **Enable Tracking**: Use `--track_usage` flag or enable tracking in demo interfaces
5. **Monthly Billing**: Usage fees are calculated based on tracked generations

The licensing is usage-based with monthly billing. All commercial generations must be accurately reported through the BFL API.

Sources: [README.md:56-58](), [README.md:66-69](), [README.md:83-85]()

## Usage Tracking for Commercial Licensing

Commercial use of FLUX.1 [dev] models requires accurate usage tracking through the BFL API. The repository provides reference implementations for tracking in CLI and demo interfaces.

### Usage Tracking Flow Diagram

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Entry Points"]
        CLIMain["python -m flux<br/>src/flux/cli.py"]
        GradioUI["demo_gr.py<br/>Gradio interface"]
        StreamlitT2I["demo_st.py<br/>Streamlit T2I"]
        StreamlitFill["demo_st_fill.py<br/>Streamlit Fill"]
    end
    
    subgraph TrackingConfig["Tracking Configuration"]
        TrackUsageArg["--track_usage<br/>SamplingOptions.track_usage"]
        TrackCheckbox["track_usage checkbox<br/>UI component"]
        BFLAPIKeyEnv["os.environ['BFL_API_KEY']"]
    end
    
    subgraph CoreLogic["Core Generation Logic"]
        SamplingPrepare["prepare() / prepare_*()<br/>src/flux/sampling.py"]
        DenoiseLoop["denoise()<br/>src/flux/sampling.py:308-353"]
        UnpackResult["unpack()<br/>src/flux/sampling.py:356-364"]
    end
    
    subgraph TrackingAPI["Usage Tracking API"]
        TrackFunction["track_usage_via_api()<br/>src/flux/util.py"]
        BFLAPICall["HTTP POST to BFL API<br/>Authorization: Bearer {BFL_API_KEY}"]
        UsageDatabase["BFL Usage Database<br/>Monthly billing calculation"]
    end
    
    CLIMain --> TrackUsageArg
    GradioUI --> TrackCheckbox
    StreamlitT2I --> TrackCheckbox
    StreamlitFill --> TrackCheckbox
    
    TrackUsageArg --> BFLAPIKeyEnv
    TrackCheckbox --> BFLAPIKeyEnv
    
    BFLAPIKeyEnv --> SamplingPrepare
    SamplingPrepare --> DenoiseLoop
    DenoiseLoop --> UnpackResult
    
    UnpackResult --> TrackFunction
    TrackFunction --> BFLAPICall
    BFLAPICall --> UsageDatabase
```

### Enabling Usage Tracking

#### Environment Configuration

Set the `BFL_API_KEY` environment variable before running any commercial generation:

```bash
export BFL_API_KEY="your_api_key_here"
```

This API key is required for the `track_usage_via_api()` function in `src/flux/util.py` to authenticate with the BFL API.

#### CLI Usage Examples

Enable tracking using the `--track_usage` flag:

```bash
# Interactive loop with tracking (Kontext example)
python -m flux kontext --track_usage --loop

# Single generation with tracking
python -m flux kontext --track_usage --prompt "replace the logo with the text 'Black Forest Labs'"

# Text-to-image with tracking
python -m flux t2i --track_usage --prompt "a cat" --width 1024 --height 1024

# Fill (inpainting) with tracking
python -m flux fill --track_usage --prompt "fill the masked area"
```

The `--track_usage` flag is part of the `SamplingOptions` class defined in `src/flux/cli.py`.

#### Demo Interface Usage

Both Gradio and Streamlit demos include a checkbox for enabling usage tracking:
- **demo_gr.py**: Checkbox in the Gradio interface
- **demo_st.py**: Checkbox in the Streamlit text-to-image interface
- **demo_st_fill.py**: Checkbox in the Streamlit fill interface

Select the tracking checkbox for all commercial generations to ensure compliance.

### Implementation Notes

The usage tracking is implemented as a reference implementation that can be customized as needed, provided that:
- All commercial usage is accurately reported
- The reporting mechanism maintains integrity
- The BFL API key is kept secure

Sources: [README.md:59-61](), [README.md:64-81](), [README.md:83-85]()

## Alternative Access Methods

### BFL API and Third-Party Services

For users who prefer not to run models locally or need access to FLUX.1 [pro] models, several API services are available:

| Service | Endpoint | Models Available | Notes |
|---------|----------|------------------|-------|
| BFL Direct API | docs.bfl.ai | FLUX.1 [pro], [dev] | Official API, includes pro tier |
| Replicate | replicate.com/collections/flux | Multiple variants | Third-party hosting |
| Fal.ai | fal.ai/models/fal-ai/flux/dev | FLUX.1 [dev] variants | Production-optimized API |

#### BFL API (docs.bfl.ai)

The official BFL API provides access to all FLUX models including the proprietary FLUX.1 [pro] model, which is not available for local inference. The API includes:
- Highest quality FLUX.1 [pro] model
- All public [dev] and [schnell] variants
- Integrated billing and usage tracking
- Enterprise support options

#### Third-Party API Providers

**Replicate** (`replicate.com/collections/flux`):
- Hosted inference for multiple FLUX variants
- Pay-per-generation pricing
- Easy integration with existing workflows

**Fal.ai** (`fal.ai/models/fal-ai/flux/dev`):
- Production-grade API infrastructure
- Optimized for low latency
- RESTful API interface

### Local vs API Comparison

| Aspect | Local Inference (This Repo) | BFL API | Third-Party APIs |
|--------|---------------------------|---------|------------------|
| Setup | Requires model downloads (~50-100GB) | No setup | No setup |
| Cost | Free (non-commercial) or licensed | Per-generation fee | Per-generation fee |
| Models | schnell, dev variants | schnell, dev, pro | Varies by provider |
| Latency | Depends on hardware | Network dependent | Network dependent |
| Privacy | Complete data privacy | API provider SLA | API provider SLA |
| Customization | Full control | Limited | Limited |

### ComfyUI Integration

FLUX models are also available in ComfyUI for node-based workflow design:
- Local inference with GUI workflow editor
- Support for all open-weight models
- Custom node ecosystem
- Visual programming interface

Sources: [README.md:52-54](), [model_cards/FLUX.1-dev.md:18-24]()

## Compliance Requirements

### Mandatory Content Filtering

The FLUX.1-dev Non-Commercial License requires implementation of content filtering measures for all usage. From [model_licenses/LICENSE-FLUX1-dev:19]():

**Content Filter Requirements**: You must either:
1. Implement and maintain content filtering measures ("Content Filters") to prevent creation, display, transmission, generation, or dissemination of unlawful or infringing content, OR
2. Ensure outputs undergo review for unlawful or infringing content before distribution

The license provides FLUX Content Filters that may be used with the FLUX.1 [dev] models. The NSFW classifier in `src/flux/util.py` serves this purpose for the reference implementation.

### Commercial Usage Compliance

For commercial use of FLUX.1 [dev] models, you must:

| Requirement | Implementation | Reference |
|-------------|----------------|-----------|
| Valid commercial license | Obtain from bfl.ai/pricing/licensing | [README.md:56-58]() |
| BFL_API_KEY configuration | Set as environment variable | [README.md:67-69]() |
| Usage tracking enabled | Use `--track_usage` flag or checkbox | [README.md:74-81]() |
| Content filtering | Implement NSFW/content filters | [model_licenses/LICENSE-FLUX1-dev:19]() |
| AI disclosure | Disclose AI-generated content per applicable law | [model_licenses/LICENSE-FLUX1-dev:19]() |

### Prohibited Uses

According to [model_licenses/LICENSE-FLUX1-dev:30-36](), you may not use FLUX.1 [dev] models for:

#### Explicitly Prohibited Activities

1. **Commercial/production purposes** without a paid license
2. **Military purposes**
3. **Surveillance** or surveillance research/development
4. **Biometric processing**
5. **Violations of third-party rights** including:
   - Rights of publicity
   - Digital replica rights
   - Intellectual property infringement
6. **Unlawful activities**:
   - Fraudulent activities
   - Defamatory content
   - Abusive activities
7. **Harmful content generation**:
   - Child sexual abuse material (CSAM)
   - Non-consensual intimate images
8. **Privacy violations**:
   - Violations of GDPR (Regulation EU 2016/679)
   - California Consumer Privacy Act violations
   - Biometric information laws
   - EU AI Act (Regulation EU 2024/1689) violations
9. **Export control violations**:
   - Distribution to sanctioned countries
   - Distribution to restricted parties lists
   - Nuclear, chemical, biological weapons applications

### Use Case Compliance Matrix

| Use Case | FLUX.1 [schnell] | FLUX.1 [dev] Models | Requirements |
|----------|------------------|---------------------|--------------|
| Personal research | ✅ Permitted | ✅ Permitted | Content filtering recommended |
| Academic research | ✅ Permitted | ✅ Permitted | Content filtering recommended |
| Non-profit/charity | ✅ Permitted | ✅ Permitted | Content filtering required |
| Commercial testing (non-production) | ✅ Permitted | ✅ Permitted | Content filtering required |
| Commercial production | ✅ Permitted | ❌ License required | License + tracking + filtering |
| SaaS/API service | ✅ Permitted | ❌ License required | License + tracking + filtering |
| Training other models | ✅ Check license | ❌ Prohibited | Cannot use outputs for competitive models |
| Open source projects | ✅ Permitted | ✅ Permitted | Maintain license notices |

### Output Usage Rights

Per [model_licenses/LICENSE-FLUX1-dev:18]():

- **No ownership claimed**: Black Forest Labs claims no ownership rights in outputs
- **User responsibility**: You are solely responsible for outputs and their uses
- **Commercial use of outputs**: Outputs may be used commercially (except for training competitive models)
- **Prohibition on competitive training**: Outputs cannot be used to train, fine-tune, or distill models competitive with FLUX.1 [dev] or FLUX.1 Kontext [dev]

### High-Risk Use Warning

Per [model_licenses/LICENSE-FLUX1-dev:40](), the license explicitly warns against "High-Risk Use" defined as applications where failure could lead to:
- Serious injury
- Discrimination or privacy rights violations
- Severe physical, property, or environmental damage

If you use FLUX models for high-risk applications, you must implement appropriate decision-making and risk-mitigation procedures.

Sources: [model_licenses/LICENSE-FLUX1-dev:19](), [model_licenses/LICENSE-FLUX1-dev:30-36](), [model_licenses/LICENSE-FLUX1-dev:18](), [model_licenses/LICENSE-FLUX1-dev:40]()

## License Support and Resources

### Support Channels

- **BFL Helpdesk**: `https://help.bfl.ai/collections/6939000511-licensing`
- **API Documentation**: `https://docs.bfl.ai/`
- **Licensing Portal**: `https://bfl.ai/pricing/licensing`

### Model Cards and Documentation

Each model includes comprehensive documentation:
- Usage guidelines and examples
- License terms and restrictions
- Technical specifications
- API endpoint information

Sources: [README.md:85](), [model_cards/FLUX.1-dev.md:14-15]()

---

