<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · extra page Materials and Shaders · fetched 2026-11-12 -->

# Materials and Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AtomCore/AtomCore/Instance/InstanceId.h
- Code/Framework/AzCore/AzCore/Interface/Interface.h
- Code/Framework/AzCore/Tests/Interface.cpp
- Code/Tools/ShaderCompiler/README.md
- Code/Tools/ShaderCompiler/Source/AzslcIntermediateRepresentation.cpp
- Code/Tools/ShaderCompiler/Source/AzslcKindInfo.h
- Code/Tools/ShaderCompiler/Tests/Semantic/overload-resolution-impossible-made-possible2.azsl
- Gems/Atom/Asset/ImageProcessingAtom/Assets/Config/ImageBuilder.settings
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageObject.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageProcessingBus.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageProcessingDefines.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageProcessingEditorBus.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/BuilderSettingManager.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/BuilderSettingManager.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/CubemapSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/MipmapSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/PlatformSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/PresetSettings.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/PresetSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/TextureSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Compressors/Compressor.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Compressors/Compressor.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Compressors/ISPCTextureCompressor.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Converters/Cubemap.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Editor/EditorCommon.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageBuilderComponent.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageBuilderComponent.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageLoader/ExrLoader.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageProcessingSystemComponent.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageAssetProducer.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvert.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvert.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvertJob.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvertJob.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageObjectImpl.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageObjectImpl.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImagePreview.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Tests/ImageProcessing_Test.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Tests/TestAssets/512x512_normal.tiff
- Gems/Atom/Asset/ImageProcessingAtom/Code/imageprocessing_files.cmake
- Gems/Atom/Asset/Shader/Code/CMakeLists.txt
- Gems/Atom/Asset/Shader/Code/Source/Editor/AzslCompiler.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/AzslCompiler.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/AzslShaderBuilderSystemComponent.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/HashedVariantListSourceData.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/PrecompiledShaderBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderAssetBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderBuilderUtility.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderBuilderUtility.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantListBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantListBuilder.h
- Gems/Atom/Asset/Shader/Code/Tests/ShaderBuilderUtilityTests.cpp
- Gems/Atom/Feature/Common/Assets/Materials/Pipelines/Common/ShadowmapPass.shader.template
- Gems/Atom/Feature/Common/Assets/Materials/Pipelines/Common/ShadowmapPass_CustomZ.shader.template
- Gems/Atom/Feature/Common/Assets/Materials/ReflectionProbe/ReflectionProbeVisualization.azsli
- Gems/Atom/Feature/Common/Assets/Materials/ReflectionProbe/ReflectionProbeVisualization.material
- Gems/Atom/Feature/Common/Assets/Materials/ReflectionProbe/ReflectionProbeVisualization.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Special/ShadowCatcher.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/BasePBR.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/EnhancedPBR.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/Skin.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/StandardMultilayerPBR.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/StandardMultilayerPBR_Displacement.lua
- Gems/Atom/Feature/Common/Assets/Materials/Types/StandardPBR.materialtype
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Decals/DecalStructures.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/BackLighting.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lighting/LightingData.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/CapsuleLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/DirectionalLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/DiskLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/LightTypesCommon.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/Ltc.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/PointLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/PolygonLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/QuadLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Pipeline/Deferred/DeferredPassEvaluateLighting.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Pipeline/Forward/ForwardPassDecals.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Pipeline/Forward/ForwardPassEvaluateLighting.azsli
- Gems/Atom/Feature/Common/Code/Source/Material/MaterialConverterSystemComponent.cpp
- Gems/Atom/Feature/Common/Code/Source/Material/MaterialConverterSystemComponent.h
- Gems/Atom/Feature/Common/Code/Tests/Mesh/MeshInstanceManagerTests.cpp
- Gems/Atom/RHI/Code/Include/Atom/RHI.Edit/ShaderPlatformInterface.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Edit/Utils.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/BufferDescriptor.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/Handle.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ShaderResourceGroupData.h
- Gems/Atom/RHI/Code/Source/RHI.Edit/Utils.cpp
- Gems/Atom/RHI/Code/Source/RHI/ShaderResourceGroupData.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI.Builders/ShaderPlatformInterface.cpp
- Gems/Atom/RHI/Metal/Code/Include/Atom/RHI.Reflect/Metal/ShaderStageFunction.h
- Gems/Atom/RHI/Metal/Code/Source/RHI.Builders/ShaderPlatformInterface.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI.Builders/ShaderPlatformInterface.h
- Gems/Atom/RHI/Metal/Code/Source/RHI.Reflect/ShaderStageFunction.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI.Builders/ShaderPlatformInterface.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Common/AssetUtils.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialConverterBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialPipelineSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialTypeSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialUtils.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Shader/ShaderVariantListSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/BlockCompression.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Image/StreamingImage.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Material/Material.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPIUtils.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/Shader.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderReloadDebugTracker.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderResourceGroup.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderVariantAsyncLoader.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Asset/AssetHandler.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Buffer/BufferAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/Image.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/ImageMipChainAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/StreamingImageAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/StreamingImageAssetCreator.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialTypeAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialTypeAssetCreator.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialVersionUpdate.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Model/ModelLodAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/IShaderVariantFinder.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/PrecompiledShaderAssetSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderAssetCreator.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderOptionGroup.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderOptionGroupLayout.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderOptionTypes.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderVariantAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderVariantTreeAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/System/AnyAsset.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilderUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilderUtils.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Model/MaterialAssetBuilderComponent.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Common/AssetUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialPipelineSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialTypeSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Shader/ShaderVariantAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Shader/ShaderVariantListSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Image/StreamingImage.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/RPIUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/Shader.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderReloadDebugTracker.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderResourceGroup.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderResourceGroupPool.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderVariantAsyncLoader.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Image/StreamingImageAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Image/StreamingImageAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialTypeAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialTypeAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialVersionUpdate.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderOptionGroup.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderOptionGroupLayout.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderVariantAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderVariantKey.cpp
- Gems/Atom/RPI/Code/Tests/Image/StreamingImageTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/LuaMaterialFunctorTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialAssetTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialFunctorTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialSourceDataTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialTypeAssetTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialTypeSourceDataTests.cpp
- Gems/Atom/RPI/Code/Tests/Shader/ShaderTests.cpp
- Gems/Atom/RPI/Code/Tests/Utils/AssetUtilsTests.cpp
- Gems/Atom/RPI/Code/atom_rpi_reflect_files.cmake
- Gems/Atom/RPI/Registry/asset_browser.setreg
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocument.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentNotificationBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/DynamicProperty/DynamicProperty.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/MaterialPropertyUtil.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocument.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/DynamicProperty/DynamicProperty.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/MaterialPropertyUtil.cpp
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/GraphData/Nodes/MaterialOutputs/BasePBR/HandleDoubleSided.lua
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/GraphData/Nodes/MaterialOutputs/StandardPBR/HandleDoubleSided.lua
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/GraphData/Nodes/MaterialOutputs/StandardPBR/MaterialGraphName.materialtype
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/TestData/test_double_sided.materialgraph
- Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasTestData.cpp
- Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp
- Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.h
- Gems/AtomContent/TestData/Assets/TestData/Materials/Types/MaterialPipelineTest_Animated.azsli
- Gems/AtomContent/TestData/Assets/TestData/Materials/Types/MaterialPipelineTest_Empty.azsli
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/EditorMaterialSystemComponentNotificationBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/EditorMaterialSystemComponentRequestBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/MaterialComponentBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentExporter.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentExporter.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentUtil.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentUtil.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialSystemComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialSystemComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialBrowserInteractions.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.h
- Gems/LyShine/Code/Source/Animation/AnimSequence.h
- cmake/3rdParty.cmake
- cmake/3rdParty/FetchRGA.cmake

</details>



This page documents the O3DE Material System, covering the transition from source authoring data to runtime assets, the shader building pipeline, and the Material Editor tool. The system is built on the Render Pipeline Interface (RPI) and supports a data-driven approach to material types, shader variants, and Physically Based Rendering (PBR).

## System Architecture

The material system distinguishes between **Material Types** (definitions of properties and shaders) and **Materials** (instances with specific property values).

### Core Data Entities

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `MaterialTypeSourceData` | Source definition (`.materialtype`) containing property layouts, shader collections, and functors. | [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialTypeSourceData.h:130-141]() |
| `MaterialSourceData` | Authoring data for a specific material (`.material`) referencing a type and providing overrides. | [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialSourceData.h:42-59]() |
| `MaterialAsset` | The processed runtime asset containing finalized property values and a reference to the type asset. | [Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialAsset.cpp:29-35]() |
| `Material` | The runtime instance class that manages Shader Resource Groups (SRGs) and property updates. | [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:43-52]() |

Sources: [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialTypeSourceData.h:130-141](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialSourceData.h:42-59](), [Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialAsset.cpp:29-35](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:43-52]()

### Material Data Flow: Source to Runtime
The following diagram illustrates the relationship between source data classes and their runtime counterparts.

Title: "Material Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MT_File["StandardPBR.materialtype"]
        M_File["Gold.material"]
    end

    subgraph "CodeEntitySpace"
        MT_Source["AZ::RPI::MaterialTypeSourceData"]
        M_Source["AZ::RPI::MaterialSourceData"]
        MT_Asset["AZ::RPI::MaterialTypeAsset"]
        M_Asset["AZ::RPI::MaterialAsset"]
        M_Instance["AZ::RPI::Material"]
        M_Creator["AZ::RPI::MaterialAssetCreator"]
    end

    MT_File --> MT_Source
    M_File --> M_Source
    MT_Source -- "MaterialTypeBuilder::ProcessJob" --> MT_Asset
    M_Source -- "MaterialBuilder::ProcessJob" --> M_Creator
    M_Creator -- "CreateMaterialAsset" --> M_Asset
    M_Asset -- "Material::Create" --> M_Instance
    M_Instance -- "References" --> MT_Asset
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:87-115](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:31-41](), [Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp:121-162]()

---

## Material Asset Building

The `MaterialBuilder` and `MaterialTypeBuilder` handle the transformation of JSON source files into binary assets.

### MaterialTypeBuilder
The `MaterialTypeBuilder` operates in two stages:
1.  **Pipeline Stage**: Processes `.materialpipeline` files and handles abstract material types via `MaterialPipelineScriptRunner` [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:124-126]().
2.  **Final Stage**: Generates the `MaterialTypeAsset` which includes the `MaterialPropertiesLayout` and the `ShaderCollection` using `MaterialTypeAssetCreator` [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:127-129]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:44-63](), [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:124-129]()

### MaterialBuilder
The `MaterialBuilder` resolves inheritance and property overrides:
-   **Dependency Resolution**: It identifies dependencies on parent materials and the base material type during `CreateJobs` [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:98-115]().
-   **Finalization**: It uses `MaterialAssetCreator` to bake raw property values into a finalized buffer aligned with the type's layout [Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp:160-168]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:29-50](), [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:98-115](), [Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp:121-168]()

---

## Shaders and Variants

Shaders in Atom are managed via `ShaderAsset` and specialized variants.

### Shader Variant Asset Builder
The `ShaderVariantAssetBuilder` manages the compilation of shader permutations:
-   **Hashed Variant Lists**: Processes `.hashedvariantlist` files to create `ShaderVariantTreeAsset` [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:89-92]().
-   **Job Dependencies**: Ensures that `ShaderAsset` (compiled from `.azsl`) is built before its variants [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:134-141]().

Sources: [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:82-102](), [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:134-141]()

### Shader Management in Materials
The `Material` runtime class maintains a `ShaderCollection`. When a material is initialized, it connects to the `ShaderReloadNotificationBus` for every shader it uses to support hot-reloading [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:133-139]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:133-139]()

Title: "Shader Building Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AZSL_Source[".azsl"]
        HVL_Source[".hashedvariantlist"]
    end

    subgraph "CodeEntitySpace"
        AZSL_Builder["AZ::ShaderBuilder::AzslShaderBuilder"]
        S_Asset["AZ::RPI::ShaderAsset"]
        SV_Builder["AZ::ShaderBuilder::ShaderVariantAssetBuilder"]
        SV_Tree["AZ::RPI::ShaderVariantTreeAsset"]
    end

    AZSL_Source --> AZSL_Builder
    AZSL_Builder --> S_Asset
    
    HVL_Source --> SV_Builder
    S_Asset --> SV_Builder
    SV_Builder --> SV_Tree
```
Sources: [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:82-102](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:133-139]()

---

## Material Runtime Implementation

The `AZ::RPI::Material` class is the primary runtime object.

### Initialization and SRGs
During `Init`, the material:
1.  Registers itself with the `MaterialInstanceHandlerInterface` [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:89-94]().
2.  Retrieves the `ShaderResourceGroupLayout` (SRG) from the asset [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:101-105]().
3.  Initializes `m_materialProperties` using the layout and default values [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:109-112]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:54-115]()

### Property Updates
Properties are set via `SetPropertyValue`. This triggers a dirty flag and increments `m_currentChangeId` to signal the renderer that the SRG needs updating [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:142-146]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:142-146](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:153-166]()

---

## Material Editor and Tooling

The Material Editor and Material Canvas are standalone tools built on the `AtomToolsFramework`.

### MaterialDocument
The `MaterialDocument` class manages the state of an open material file:
-   **Property Handling**: `SetPropertyValue` converts UI/Script types to runtime `MaterialPropertyValue` and triggers a recompile of the local material instance [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:81-111]().
-   **Functor Execution**: Runs `MaterialFunctors` (e.g., for UI visibility or complex property logic) whenever properties change [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:108-108]().

Sources: [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:81-129]()

### Component Integration
The `MaterialComponentController` allows entities to override material properties at runtime. It provides a comprehensive EBus interface (`MaterialComponentRequestBus`) for getting/setting overrides [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.cpp:36-81]().

| Feature | Function/Class |
| :--- | :--- |
| Editor Inspector | `MaterialPropertyInspector` [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.cpp:48-48]() |
| UI Conversion | `AtomToolsFramework::ConvertToRuntimeType` [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:96-96]() |
| Slot Management | `EditorMaterialComponentSlot` [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.cpp:81-81]() |

Sources: [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.cpp:36-81](), [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.cpp:48-69](), [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.cpp:82-90]()

---

