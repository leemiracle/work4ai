<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · extra page Textures and Image Decoding · fetched 2026-11-22 -->

# Textures and Image Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [teapots/image-decoder/README.md](teapots/image-decoder/README.md)
- [teapots/image-decoder/screenshot.png](teapots/image-decoder/screenshot.png)
- [teapots/image-decoder/src/main/assets/Shaders/2DTexture.fsh](teapots/image-decoder/src/main/assets/Shaders/2DTexture.fsh)
- [teapots/image-decoder/src/main/assets/Shaders/2DTexture.vsh](teapots/image-decoder/src/main/assets/Shaders/2DTexture.vsh)
- [teapots/image-decoder/src/main/assets/Shaders/Cubemap.fsh](teapots/image-decoder/src/main/assets/Shaders/Cubemap.fsh)
- [teapots/image-decoder/src/main/assets/Shaders/Cubemap.vsh](teapots/image-decoder/src/main/assets/Shaders/Cubemap.vsh)
- [teapots/image-decoder/src/main/cpp/CMakeLists.txt](teapots/image-decoder/src/main/cpp/CMakeLists.txt)
- [teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp](teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp)
- [teapots/image-decoder/src/main/cpp/TeapotRenderer.cpp](teapots/image-decoder/src/main/cpp/TeapotRenderer.cpp)
- [teapots/image-decoder/src/main/cpp/TeapotRenderer.h](teapots/image-decoder/src/main/cpp/TeapotRenderer.h)
- [teapots/image-decoder/src/main/cpp/Texture.cpp](teapots/image-decoder/src/main/cpp/Texture.cpp)
- [teapots/textured-teapot/src/main/assets/Shaders/2DTexture.fsh](teapots/textured-teapot/src/main/assets/Shaders/2DTexture.fsh)
- [teapots/textured-teapot/src/main/assets/Shaders/2DTexture.vsh](teapots/textured-teapot/src/main/assets/Shaders/2DTexture.vsh)
- [teapots/textured-teapot/src/main/assets/Shaders/Cubemap.fsh](teapots/textured-teapot/src/main/assets/Shaders/Cubemap.fsh)
- [teapots/textured-teapot/src/main/assets/Shaders/Cubemap.vsh](teapots/textured-teapot/src/main/assets/Shaders/Cubemap.vsh)
- [teapots/textured-teapot/src/main/assets/Textures/back.tga](teapots/textured-teapot/src/main/assets/Textures/back.tga)
- [teapots/textured-teapot/src/main/assets/Textures/bottom.tga](teapots/textured-teapot/src/main/assets/Textures/bottom.tga)
- [teapots/textured-teapot/src/main/assets/Textures/front.tga](teapots/textured-teapot/src/main/assets/Textures/front.tga)
- [teapots/textured-teapot/src/main/cpp/AssetUtil.cpp](teapots/textured-teapot/src/main/cpp/AssetUtil.cpp)
- [teapots/textured-teapot/src/main/cpp/TeapotRenderer.cpp](teapots/textured-teapot/src/main/cpp/TeapotRenderer.cpp)
- [teapots/textured-teapot/src/main/cpp/TeapotRenderer.h](teapots/textured-teapot/src/main/cpp/TeapotRenderer.h)
- [teapots/textured-teapot/src/main/cpp/Texture.cpp](teapots/textured-teapot/src/main/cpp/Texture.cpp)
- [teapots/textured-teapot/src/main/cpp/Texture.h](teapots/textured-teapot/src/main/cpp/Texture.h)
- [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp](teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp)
- [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.h](teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.h)

</details>



## Purpose and Scope
This page details texture loading strategies and image decoding mechanisms implemented across two graphics sample modules in the NDK samples repository: `textured-teapot` and `image-decoder`. The `textured-teapot` sample demonstrates traditional third-party library integration (`stb_image`) for loading TGA cubemap textures from the APK asset bundle. In contrast, the `image-decoder` sample leverages Android's native NDK API (`AImageDecoder`) introduced in API level 30 to decode PNG images for both 2D textures and cubemaps without third-party dependencies.

Sources:
- `teapots/textured-teapot/src/main/cpp/Texture.cpp`
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`
- `teapots/image-decoder/src/main/cpp/Texture.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`

---

## 1. Textured Teapot Implementation (`stb_image` & TGA Cubemaps)

The `textured-teapot` sample renders a 3D teapot mapped with a cubemap texture (`GL_TEXTURE_CUBE_MAP`). Asset loading begins in `AssetReadFile`, which opens files from the APK assets directory using `AAssetManager_open` and reads raw bytes into a byte vector buffer [teapots/textured-teapot/src/main/cpp/AssetUtil.cpp:61-85]().

```mermaid
graph TD
    A["AssetReadFile"] -->|AAssetManager_open| B["AAsset* descriptor"]
    B -->|AAsset_read| C["std::vector<uint8_t> fileBits"]
    C -->|stbi_load_from_memory| D["stbi_set_flip_vertically_on_load"]
    D -->|glTexImage2D| E["GL_TEXTURE_CUBE_MAP"]
```
Sources:
- `teapots/textured-teapot/src/main/cpp/AssetUtil.cpp`

### Texture Class Initialization
The `Texture` constructor iterates over six asset paths representing the cubemap faces (`right`, `left`, `bottom`, `top`, `front`, `back`) [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp:58-65](). For each face, it reads the file bytes, applies vertical flipping using `stbi_set_flip_vertically_on_load(1)`, and decodes the image via `stbi_load_from_memory` forcing 4 channels (`RGBA`) [teapots/textured-teapot/src/main/cpp/Texture.cpp:32-68]().

The decoded raw pixel buffer is uploaded to OpenGL ES using `glTexImage2D` with targets ranging from `GL_TEXTURE_CUBE_MAP_POSITIVE_X` to `GL_TEXTURE_CUBE_MAP_NEGATIVE_Z` [teapots/textured-teapot/src/main/cpp/Texture.cpp:65-66](). Texture wrapping and filtering parameters (`GL_LINEAR`, `GL_REPEAT`) are configured globally for the cubemap target [teapots/textured-teapot/src/main/cpp/Texture.cpp:70-74]().

```cpp
// Example configuration snippet from Texture.cpp
glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_S, GL_REPEAT);
glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_T, GL_REPEAT);
glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_R, GL_REPEAT);
```

Sources:
- `teapots/textured-teapot/src/main/cpp/Texture.cpp`
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`

---

## 2. Image Decoder Sample Implementation (`AImageDecoder`)

The `image-decoder` sample replaces `stb_image` with Android's NDK `AImageDecoder` API (`<android/imagedecoder.h>`). This API handles compressed image formats (PNG, JPEG, WebP) natively and integrates directly with `AAsset` descriptors.

### Decoding Flow via `Load2DTextureFromAsset`
When loading textures, `Load2DTextureFromAsset` executes the following native decoding sequence [teapots/image-decoder/src/main/cpp/Texture.cpp:31-97]():
1. **Asset Opening:** Opens the asset file using `AAssetManager_open` with `AASSET_MODE_BUFFER` [teapots/image-decoder/src/main/cpp/Texture.cpp:37-38]().
2. **Decoder Creation:** Creates an `AImageDecoder` instance via `AImageDecoder_createFromAAsset` [teapots/image-decoder/src/main/cpp/Texture.cpp:43-44]().
3. **Format Selection:** Requests an RGBA 8888 output format using `AImageDecoder_setAndroidBitmapFormat` [teapots/image-decoder/src/main/cpp/Texture.cpp:48-49]().
4. **Alpha Configuration:** Disables premultiplied alpha requirements via `AImageDecoder_setUnpremultipliedRequired` [teapots/image-decoder/src/main/cpp/Texture.cpp:53-55]().
5. **Color Space Handling:** Inspects header info with `AImageDecoder_getHeaderInfo` and data space via `AImageDecoderHeaderInfo_getDataSpace`, defaulting to sRGB if necessary [teapots/image-decoder/src/main/cpp/Texture.cpp:57-70]().
6. **Stride Verification & Decoding:** Checks row stride alignment against width (`stride == width * 4`) and decodes the image buffer into memory using `AImageDecoder_decodeImage` [teapots/image-decoder/src/main/cpp/Texture.cpp:74-88]().
7. **Cleanup:** Deletes the decoder and closes the asset descriptor [teapots/image-decoder/src/main/cpp/Texture.cpp:94-95]().

```mermaid
sequenceDiagram
    participant Renderer as "ImageDecoderRender.cpp"
    participant Factory as "Texture::Create"
    participant ImgDec as "AImageDecoder"
    participant GL as "OpenGL ES"
    Renderer->>Factory: "Texture::Create(type, texFiles, assetManager)"
    Factory->>ImgDec: "AImageDecoder_createFromAAsset"
    ImgDec-->>Factory: "Header Info & Dimensions"
    Factory->>ImgDec: "AImageDecoder_decodeImage"
    ImgDec-->>Factory: "Raw RGBA Pixel Buffer"
    Factory->>GL: "glTexImage2D"
```
Sources:
- `teapots/image-decoder/src/main/cpp/Texture.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`

### Polymorphic Texture Factory Pattern
The image-decoder implementation abstracts texture targets using a polymorphic hierarchy managed by `Texture::Create` [teapots/image-decoder/src/main/cpp/Texture.cpp:152-164]():
- `Texture2d`: Manages standard 2D textures (`GL_TEXTURE_2D`) [teapots/image-decoder/src/main/cpp/Texture.cpp:118-132]().
- `TextureCubemap`: Manages 6-faced cubemaps (`GL_TEXTURE_CUBE_MAP`) [teapots/image-decoder/src/main/cpp/Texture.cpp:102-116]().

Sources:
- `teapots/image-decoder/src/main/cpp/Texture.cpp`

---

## 3. Rendering Integration and Data Flow

Both texture renderers subclass `TeapotRenderer` [teapots/textured-teapot/src/main/cpp/TeapotRenderer.h:71](), overriding initialization routines to bind uniform samplers and upload texture coordinates.

### Code Entity Mapping
The following diagram illustrates how high-level rendering concepts map to specific source files and functions across the samples:

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Cubemap Texture Loading (TGA)"]
      B["Native Image Decoding (PNG)"]
      C["Shader Uniform Binding"]
    end

    subgraph "Code Entity Space"
      D["TexturedTeapotRender.cpp::Init"]
      E["Texture.cpp::Texture (textured-teapot)"]
      F["ImageDecoderRender.cpp::Init"]
      G["Texture.cpp::Load2DTextureFromAsset"]
      H["Texture.cpp::GetActiveSamplerInfo"]
    end

    A --> D
    A --> E
    B --> F
    B --> G
    C --> H
```
Sources:
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`
- `teapots/textured-teapot/src/main/cpp/Texture.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`
- `teapots/image-decoder/src/main/cpp/Texture.cpp`

### Uniform Sampler Configuration
After texture creation, active samplers are queried and bound to shader program uniform locations [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp:70-77](), [teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp:127-134]():
```cpp
// Example from TexturedTeapotRender.cpp
std::vector<std::string> samplers;
std::vector<GLint> units;
texObj_->GetActiveSamplerInfo(samplers, units);
for (size_t idx = 0; idx < samplers.size(); idx++) {
  GLint sampler = glGetUniformLocation(shader_param_.program_, samplers[idx].c_str());
  glUniform1i(sampler, units[idx]);
}
```

Sources:
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`

---

