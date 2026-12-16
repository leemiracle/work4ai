<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 9 Licensing and Legal Considerations · fetched 2026-11-19 -->

# Licensing and Legal Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)

</details>



## Purpose and Scope

This page clarifies the licensing terms for the LivePortrait project and its dependencies. It addresses the legal implications of using LivePortrait for different purposes, particularly regarding commercial use. The information here is essential for understanding which components have licensing restrictions and what steps must be taken to ensure compliance.

For general information about the project, see [LivePortrait Project Overview](#1). For installation instructions, see [Installation and Setup](#1.1).

## LivePortrait Core License

The LivePortrait project itself is released under the **MIT License** [LICENSE:1-21](). This license permits:

- Commercial and private use
- Modification of the source code
- Distribution of the software
- Sublicensing

The MIT License imposes minimal restrictions, requiring only that the original copyright notice and license text be included in any distributed copies.

**Copyright holder:** Kuaishou Visual Generation and Interaction Center (2024)

Sources: [LICENSE]()

## Critical Licensing Restrictions: InsightFace

While the LivePortrait codebase is MIT-licensed, there is a significant licensing constraint related to **InsightFace**, which is used for face detection and landmark extraction in human portrait animation.

### InsightFace Licensing Terms

InsightFace code is released under the MIT License. However, **the pre-trained models of InsightFace are restricted to non-commercial research purposes only** [LICENSE:25-26]().

This means:

| Aspect | Details |
|--------|---------|
| **Code License** | MIT License (permissive) |
| **Model License** | Non-commercial research use only |
| **Commercial Use** | Requires replacement of InsightFace models |
| **Affected Components** | Face detection, landmark extraction in human mode |

### Commercial Use Compliance

If you intend to use LivePortrait for **commercial purposes**, you must [LICENSE:28-30]():

1. **Remove** the InsightFace detection models from your deployment
2. **Replace** them with alternative face detection models that are commercially licensed

This requirement applies specifically to the face detection and landmark extraction functionality used in human portrait animation (see [Cropper Module](#6.2)).

The LivePortrait codebase itself does not prevent this substitution—the `Cropper` class [src/utils/cropper.py]() is designed to work with different detection backends. However, the default pre-trained weights cannot be used commercially without licensing InsightFace separately.

Sources: [LICENSE]()

## X-Pose Licensing Restrictions (Animals Mode)

The animals mode of LivePortrait uses **X-Pose** for animal keypoint detection. X-Pose has explicit non-commercial restrictions.

### X-Pose Licensing Terms

X-Pose is restricted to **Non-commercial Scientific Research Purposes only** [assets/docs/changelog/2024-08-02.md:47]().

This restriction applies to:

- The X-Pose model weights
- The `MultiScaleDeformableAttention` operation used by X-Pose
- The `XPoseRunner` class [src/utils/animal_landmark_runner.py]()

### Commercial Use Compliance for Animals Mode

If you intend to use LivePortrait animals mode for **commercial purposes**, you must [assets/docs/changelog/2024-08-02.md:47]():

1. **Remove** the X-Pose model and detector
2. **Replace** it with an alternative animal keypoint detection system that permits commercial use

The `LivePortraitPipelineAnimal` and `LivePortraitWrapperAnimal` classes are designed to work with the X-Pose detector, but alternative implementations can be substituted if needed.

Sources: [assets/docs/changelog/2024-08-02.md:23-47]()

## Dependency Licensing Summary

The following table summarizes the licensing status of key dependencies:

| Dependency | License | Commercial Use | Notes |
|------------|---------|-----------------|-------|
| **LivePortrait (core)** | MIT | ✓ Permitted | Subject to InsightFace/X-Pose restrictions |
| **InsightFace (code)** | MIT | ✓ Permitted | Models restricted to research only |
| **InsightFace (models)** | Proprietary | ✗ Restricted | Must be replaced for commercial use |
| **X-Pose** | Proprietary | ✗ Restricted | Non-commercial research only |
| **PyTorch** | BSD | ✓ Permitted | Permissive open-source license |
| **ONNX Runtime** | MIT | ✓ Permitted | Permissive open-source license |
| **Gradio** | Apache 2.0 | ✓ Permitted | Permissive open-source license |
| **FFmpeg** | LGPL/GPL | ⚠ Conditional | Depends on build configuration |

Sources: [LICENSE](), [assets/docs/changelog/2024-08-02.md]()

## Licensing Decision Tree

The following diagram illustrates the licensing compliance path based on intended use:

```mermaid
graph TD
    A["Intended Use Case"] --> B{Commercial Use?}
    B -->|No - Research/Personal| C["✓ Use LivePortrait as-is<br/>with default models"]
    B -->|Yes - Commercial| D{Which Mode?}
    D -->|Human Mode| E["Replace InsightFace<br/>detection models"]
    D -->|Animals Mode| F["Replace X-Pose<br/>keypoint detector"]
    D -->|Both Modes| G["Replace both<br/>InsightFace and X-Pose"]
    E --> H["✓ Commercially compliant<br/>LivePortrait deployment"]
    F --> H
    G --> H
    C --> I["Review dependency<br/>licenses as needed"]
    I --> J["✓ Deployment ready"]
    H --> J
```

Sources: [LICENSE](), [assets/docs/changelog/2024-08-02.md]()

## Implementation Considerations for Commercial Deployment

### Replacing InsightFace (Human Mode)

The `Cropper` class [src/utils/cropper.py]() handles face detection and landmark extraction. To use an alternative detector:

1. Modify the `Cropper` initialization to load your alternative face detection model
2. Ensure the alternative detector outputs compatible landmark coordinates
3. Update the `crop_source_image`, `crop_source_video`, and `crop_driving_video` methods to use your detector
4. Verify that the output format matches the expected input for `LivePortraitPipeline` [src/live_portrait_pipeline.py]()

### Replacing X-Pose (Animals Mode)

The `XPoseRunner` class [src/utils/animal_landmark_runner.py]() encapsulates X-Pose functionality. To use an alternative animal keypoint detector:

1. Create a new runner class with the same interface as `XPoseRunner`
2. Implement keypoint detection using your alternative model
3. Update `LivePortraitPipelineAnimal` [src/live_portrait_pipeline_animal.py]() to use your new runner
4. Ensure output format compatibility with `LivePortraitWrapperAnimal` [src/live_portrait_wrapper_animal.py]()

Sources: [src/utils/cropper.py](), [src/utils/animal_landmark_runner.py](), [src/live_portrait_pipeline.py](), [src/live_portrait_pipeline_animal.py](), [src/live_portrait_wrapper_animal.py]()

## Third-Party Integrations and Licensing

Several third-party projects have integrated LivePortrait with alternative licensing approaches:

- **ComfyUI-LivePortraitKJ** includes MediaPipe as an alternative to InsightFace, maintaining MIT and Apache 2.0 licensing [assets/docs/changelog/2024-08-02.md:58]()
- **ComfyUI-AdvancedLivePortrait** provides additional features while maintaining compatibility with the core system [assets/docs/changelog/2024-08-02.md:59]()

These integrations demonstrate that substituting detection backends is feasible and can be done while maintaining overall system functionality.

Sources: [assets/docs/changelog/2024-08-02.md:57-59]()

## Disclaimer

This page provides general information about licensing terms. It is not legal advice. For definitive guidance on licensing compliance, particularly for commercial deployments, consult with a legal professional familiar with software licensing and the specific jurisdictions in which you operate.

The licensing information reflects the state of the project as documented in the repository. Always verify current licensing terms by reviewing:

- [LICENSE]() file in the repository root
- Official documentation for InsightFace and X-Pose projects
- License files included with dependency packages

Sources: [LICENSE]()