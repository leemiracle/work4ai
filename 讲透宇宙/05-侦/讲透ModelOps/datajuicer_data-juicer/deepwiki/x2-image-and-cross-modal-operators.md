<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · extra page Image and Cross-Modal Operators · fetched 2026-11-28 -->

# Image and Cross-Modal Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/ops/filter/image_aesthetics_filter.py](data_juicer/ops/filter/image_aesthetics_filter.py)
- [data_juicer/ops/filter/image_face_count_filter.py](data_juicer/ops/filter/image_face_count_filter.py)
- [data_juicer/ops/filter/image_face_ratio_filter.py](data_juicer/ops/filter/image_face_ratio_filter.py)
- [data_juicer/ops/filter/image_nsfw_filter.py](data_juicer/ops/filter/image_nsfw_filter.py)
- [data_juicer/ops/filter/image_text_matching_filter.py](data_juicer/ops/filter/image_text_matching_filter.py)
- [data_juicer/ops/filter/image_text_similarity_filter.py](data_juicer/ops/filter/image_text_similarity_filter.py)
- [data_juicer/ops/filter/image_watermark_filter.py](data_juicer/ops/filter/image_watermark_filter.py)
- [data_juicer/ops/filter/phrase_grounding_recall_filter.py](data_juicer/ops/filter/phrase_grounding_recall_filter.py)
- [data_juicer/ops/filter/video_aesthetics_filter.py](data_juicer/ops/filter/video_aesthetics_filter.py)
- [data_juicer/ops/filter/video_frames_text_similarity_filter.py](data_juicer/ops/filter/video_frames_text_similarity_filter.py)
- [data_juicer/ops/filter/video_motion_score_filter.py](data_juicer/ops/filter/video_motion_score_filter.py)
- [data_juicer/ops/filter/video_nsfw_filter.py](data_juicer/ops/filter/video_nsfw_filter.py)
- [data_juicer/ops/filter/video_watermark_filter.py](data_juicer/ops/filter/video_watermark_filter.py)
- [data_juicer/ops/mapper/audio_ffmpeg_wrapped_mapper.py](data_juicer/ops/mapper/audio_ffmpeg_wrapped_mapper.py)
- [data_juicer/ops/mapper/image_blur_mapper.py](data_juicer/ops/mapper/image_blur_mapper.py)
- [data_juicer/ops/mapper/image_captioning_mapper.py](data_juicer/ops/mapper/image_captioning_mapper.py)
- [data_juicer/ops/mapper/image_diffusion_mapper.py](data_juicer/ops/mapper/image_diffusion_mapper.py)
- [data_juicer/ops/mapper/image_face_blur_mapper.py](data_juicer/ops/mapper/image_face_blur_mapper.py)
- [data_juicer/ops/mapper/video_captioning_from_frames_mapper.py](data_juicer/ops/mapper/video_captioning_from_frames_mapper.py)
- [data_juicer/ops/mapper/video_captioning_from_video_mapper.py](data_juicer/ops/mapper/video_captioning_from_video_mapper.py)
- [data_juicer/ops/mapper/video_face_blur_mapper.py](data_juicer/ops/mapper/video_face_blur_mapper.py)
- [data_juicer/ops/mapper/video_ffmpeg_wrapped_mapper.py](data_juicer/ops/mapper/video_ffmpeg_wrapped_mapper.py)
- [data_juicer/ops/mapper/video_remove_watermark_mapper.py](data_juicer/ops/mapper/video_remove_watermark_mapper.py)
- [data_juicer/ops/mapper/video_resize_aspect_ratio_mapper.py](data_juicer/ops/mapper/video_resize_aspect_ratio_mapper.py)
- [data_juicer/ops/mapper/video_resize_resolution_mapper.py](data_juicer/ops/mapper/video_resize_resolution_mapper.py)
- [tests/ops/data/img8.jpg](tests/ops/data/img8.jpg)
- [tests/ops/filter/test_image_face_count_filter.py](tests/ops/filter/test_image_face_count_filter.py)
- [tests/ops/mapper/test_image_diffusion_mapper.py](tests/ops/mapper/test_image_diffusion_mapper.py)

</details>



This page details the image and cross-modal operators available in Data-Juicer. These operators are crucial for processing and filtering multimodal datasets, specifically focusing on image and image-text data. The operators covered include various image filters (e.g., NSFW, watermark, aesthetics, face detection, size), image-text similarity and matching operators, and image mappers (e.g., blur, diffusion, segmentation).

## Image Filters

Data-Juicer provides several filters to assess and prune images based on various quality and content metrics. These filters help in curating high-quality image datasets.

### Image NSFW Filter

The `ImageNSFWFilter` identifies and filters out images containing Not Safe For Work (NSFW) content. It uses a pre-trained Hugging Face model to compute an NSFW score for each image.

- **Class**: `ImageNSFWFilter` [data_juicer/ops/filter/image_nsfw_filter.py:18-108]()
- **Purpose**: Keep samples whose images have NSFW scores within a specified range.
- **Parameters**:
    - `hf_nsfw_model`: Hugging Face model name for NSFW detection (default: `Falconsai/nsfw_image_detection`).
    - `trust_remote_code`: Whether to trust remote code from Hugging Face models.
    - `min_score`: Minimum NSFW score threshold (range 0 to 1).
    - `max_score`: Maximum NSFW score threshold (range 0 to 1).
    - `any_or_all`: Strategy to apply when multiple images are present: `'any'` (keep if any image meets the condition) or `'all'` (keep only if all images meet the condition).
- **Implementation Details**:
    - The `compute_stats_single` method loads images, retrieves the NSFW model and processor using `get_model` [data_juicer/ops/filter/image_nsfw_filter.py:82]() and `prepare_model` [data_juicer/ops/filter/image_nsfw_filter.py:62](), and then computes NSFW scores using the model.
    - Scores are stored in `sample[Fields.stats][StatsKeys.image_nsfw_score]` [data_juicer/ops/filter/image_nsfw_filter.py:91]().
    - The `process_single` method applies the `min_score` and `max_score` thresholds based on the `any_or_all` strategy [data_juicer/ops/filter/image_nsfw_filter.py:104-108]().

```mermaid
graph TD
    A[Input Sample] --> B{ImageNSFWFilter.compute_stats_single};
    B --> C{Load Images};
    C --> D{Get NSFW Model & Processor};
    D --> E{Compute NSFW Scores};
    E --> F[Store Scores in Stats];
    F --> G{ImageNSFWFilter.process_single};
    G --> H{Apply min/max score & any/all strategy};
    H --> I[Filtered Sample];
```
**Figure 1: Image NSFW Filter Data Flow**

Sources:
- [data_juicer/ops/filter/image_nsfw_filter.py:18-108]()

### Image Watermark Filter

The `ImageWatermarkFilter` detects and filters images that contain watermarks.

- **Class**: `ImageWatermarkFilter`
- **Purpose**: Keep samples whose images do not contain watermarks.
- **Parameters**:
    - `hf_watermark_model`: Hugging Face model name for watermark detection.
    - `trust_remote_code`: Whether to trust remote code from Hugging Face models.
    - `min_score`: Minimum watermark score threshold.
    - `max_score`: Maximum watermark score threshold.
    - `any_or_all`: Strategy to apply when multiple images are present: `'any'` or `'all'`.
- **Implementation Details**: Similar to `ImageNSFWFilter`, it uses a Hugging Face model to compute watermark scores and filters based on thresholds.

Sources:
- `data_juicer/ops/filter/image_watermark_filter.py`

### Image Aesthetics Filter

The `ImageAestheticsFilter` evaluates the aesthetic quality of images and filters them based on a score range.

- **Class**: `ImageAestheticsFilter` [data_juicer/ops/filter/image_aesthetics_filter.py:17-127]()
- **Purpose**: Keep samples with aesthetics scores within a specified range.
- **Parameters**:
    - `hf_scorer_model`: Hugging Face model name for aesthetics prediction (default: `shunk031/aesthetics-predictor-v2-sac-logos-ava1-l14-linearMSE`).
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum aesthetics score.
    - `max_score`: Maximum aesthetics score.
    - `any_or_all`: Strategy to apply when multiple images are present: `'any'` or `'all'`.
- **Implementation Details**:
    - The `compute_stats_single` method loads images, obtains the aesthetics model and processor, and computes scores [data_juicer/ops/filter/image_aesthetics_filter.py:95-98]().
    - Scores are normalized by 10 if the model name indicates it [data_juicer/ops/filter/image_aesthetics_filter.py:99-102]().
    - Scores are stored in `sample[Fields.stats][StatsKeys.image_aesthetics_scores]` [data_juicer/ops/filter/image_aesthetics_filter.py:108]().
    - The `process_single` method applies the `min_score` and `max_score` thresholds [data_juicer/ops/filter/image_aesthetics_filter.py:116-127]().

Sources:
- [data_juicer/ops/filter/image_aesthetics_filter.py:17-127]()

### Image Face Count Filter

The `ImageFaceCountFilter` counts the number of faces in images and filters samples based on this count.

- **Class**: `ImageFaceCountFilter` [data_juicer/ops/filter/image_face_count_filter.py:18-120]()
- **Purpose**: Keep samples with the number of faces within a specific range.
- **Parameters**:
    - `cv_classifier`: OpenCV classifier path for face detection (default: `haarcascade_frontalface_alt.xml`).
    - `min_face_count`: Minimum number of faces.
    - `max_face_count`: Maximum number of faces.
    - `any_or_all`: Strategy to apply when multiple images are present: `'any'` or `'all'`.
- **Implementation Details**:
    - Uses an OpenCV Haar Cascade classifier for face detection [data_juicer/ops/filter/image_face_count_filter.py:95]().
    - The `compute_stats_single` method loads images, gets the OpenCV model, and calls `detect_faces` [data_juicer/ops/filter/image_face_count_filter.py:100]() to count faces.
    - Face counts are stored in `sample[Fields.stats][StatsKeys.face_counts]` [data_juicer/ops/filter/image_face_count_filter.py:104]().
    - The `process_single` method filters based on `min_face_count` and `max_face_count` [data_juicer/ops/filter/image_face_count_filter.py:112-120]().

Sources:
- [data_juicer/ops/filter/image_face_count_filter.py:18-120]()
- `tests/ops/filter/test_image_face_count_filter.py`

### Image Face Ratio Filter

The `ImageFaceRatioFilter` calculates the ratio of face area to total image area and filters images based on this ratio.

- **Class**: `ImageFaceRatioFilter`
- **Purpose**: Keep samples with the ratio of face area to total image area within a specific range.
- **Parameters**:
    - `cv_classifier`: OpenCV classifier path for face detection.
    - `min_face_ratio`: Minimum face area ratio.
    - `max_face_ratio`: Maximum face area ratio.
    - `any_or_all`: Strategy to apply when multiple images are present: `'any'` or `'all'`.
- **Implementation Details**: Similar to `ImageFaceCountFilter`, it uses OpenCV for face detection but calculates the area ratio instead of just counting.

Sources:
- `data_juicer/ops/filter/image_face_ratio_filter.py`

## Cross-Modal Operators

These operators deal with the interaction between images and text, often involving similarity calculations or generation tasks.

### Image-Text Similarity Filter

The `ImageTextSimilarityFilter` computes the similarity between images and their associated text and filters samples based on this score.

- **Class**: `ImageTextSimilarityFilter` [data_juicer/ops/filter/image_text_similarity_filter.py:18-164]()
- **Purpose**: Keep samples with image-text similarity within a specified range.
- **Parameters**:
    - `hf_clip`: Hugging Face CLIP model name (default: `openai/clip-vit-base-patch32`).
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum similarity score.
    - `max_score`: Maximum similarity score.
    - `horizontal_flip`: Whether to horizontally flip images before computing similarity.
    - `vertical_flip`: Whether to vertically flip images before computing similarity.
    - `any_or_all`: Strategy to apply when multiple image-text pairs are present: `'any'` or `'all'`.
    - `reduce_mode`: How to reduce scores from multiple image-text pairs: `'avg'`, `'max'`, or `'min'`.
- **Implementation Details**:
    - The `compute_stats_single` method loads images and text, retrieves the CLIP model and processor [data_juicer/ops/filter/image_text_similarity_filter.py:107](), and computes similarity scores using `model(**inputs)` [data_juicer/ops/filter/image_text_similarity_filter.py:136]().
    - Images can be flipped using `ImageOps.mirror` or `ImageOps.flip` [data_juicer/ops/filter/image_text_similarity_filter.py:121-124]().
    - Scores are reduced based on `reduce_mode` [data_juicer/ops/filter/image_text_similarity_filter.py:139-144]() and stored in `sample[Fields.stats][StatsKeys.image_text_similarity]` [data_juicer/ops/filter/image_text_similarity_filter.py:147]().
    - The `process_single` method applies the `min_score` and `max_score` thresholds [data_juicer/ops/filter/image_text_similarity_filter.py:156-164]().

```mermaid
graph TD
    A[Input Sample] --> B{ImageTextSimilarityFilter.compute_stats_single};
    B --> C{Load Images & Text};
    C --> D{Get CLIP Model & Processor};
    D --> E{Optional: Flip Images};
    E --> F{Compute Image-Text Similarity};
    F --> G{Reduce Scores (avg/max/min)};
    G --> H[Store Scores in Stats];
    H --> I{ImageTextSimilarityFilter.process_single};
    I --> J{Apply min/max score & any/all strategy};
    J --> K[Filtered Sample];
```
**Figure 2: Image-Text Similarity Filter Data Flow**

Sources:
- [data_juicer/ops/filter/image_text_similarity_filter.py:18-164]()

### Image-Text Matching Filter

The `ImageTextMatchingFilter` is similar to the similarity filter but focuses on matching, often used for more binary decisions.

- **Class**: `ImageTextMatchingFilter`
- **Purpose**: Keep samples with image-text matching scores within a specified range.
- **Parameters**:
    - `hf_itm_model`: Hugging Face ITM model name.
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum matching score.
    - `max_score`: Maximum matching score.
    - `any_or_all`: Strategy to apply when multiple image-text pairs are present: `'any'` or `'all'`.
    - `reduce_mode`: How to reduce scores from multiple image-text pairs: `'avg'`, `'max'`, or `'min'`.
- **Implementation Details**: Uses a Hugging Face ITM model to compute matching scores.

Sources:
- `data_juicer/ops/filter/image_text_matching_filter.py`

### Image Captioning Mapper

The `ImageCaptioningMapper` generates textual captions for images using a pre-trained model.

- **Class**: `ImageCaptioningMapper` [data_juicer/ops/mapper/image_captioning_mapper.py:27-545]()
- **Purpose**: Generates image captions using a Hugging Face model and appends them to samples.
- **Parameters**:
    - `hf_img2seq`: Hugging Face image-to-sequence model name (default: `Salesforce/blip2-opt-2.7b`).
    - `trust_remote_code`: Whether to trust remote code.
    - `caption_num`: Number of candidate captions to generate for each image.
    - `keep_candidate_mode`: Strategy to retain generated captions: `'random_any'`, `'similar_one_simhash'`, or `'all'`.
    - `keep_original_sample`: Whether to keep the original sample alongside generated ones.
    - `prompt`: A global prompt string to guide generation.
    - `prompt_key`: A field name in samples to store individual prompts.
    - `gpu_batch_size`: Batch size for GPU inference.
- **Implementation Details**:
    - The `_process_single_sample` method loads images, retrieves the image-to-sequence model and processor [data_juicer/ops/mapper/image_captioning_mapper.py:115-116](), and generates captions.
    - It supports different `keep_candidate_mode` strategies:
        - `'random_any'`: Selects one random caption.
        - `'similar_one_simhash'`: Selects the caption most similar to the original text using SimHash [data_juicer/ops/mapper/image_captioning_mapper.py:23-24]().
        - `'all'`: Concatenates all generated captions.
    - Generated captions are inserted into the text field of the sample [data_juicer/ops/mapper/image_captioning_mapper.py:390-391]().

Sources:
- [data_juicer/ops/mapper/image_captioning_mapper.py:27-545]()

### Phrase Grounding Recall Filter

The `PhraseGroundingRecallFilter` evaluates the recall of phrase grounding models, ensuring that generated phrases accurately correspond to image regions.

- **Class**: `PhraseGroundingRecallFilter`
- **Purpose**: Filters samples based on the recall score of phrase grounding, ensuring that phrases are well-grounded in images.
- **Parameters**:
    - `hf_grounding_model`: Hugging Face grounding model name.
    - `trust_remote_code`: Whether to trust remote code.
    - `min_recall`: Minimum recall score.
    - `max_recall`: Maximum recall score.
    - `any_or_all`: Strategy to apply when multiple phrases/regions are present: `'any'` or `'all'`.
- **Implementation Details**: Uses a grounding model to compute recall scores.

Sources:
- `data_juicer/ops/filter/phrase_grounding_recall_filter.py`

## Image Mappers

Image mappers transform images in various ways, such as blurring, generating new images, or performing segmentation.

### Image Blur Mapper

The `ImageBlurMapper` applies a blur effect to images.

- **Class**: `ImageBlurMapper` [data_juicer/ops/mapper/image_face_blur_mapper.py:24-147]()
- **Purpose**: Blurs faces detected in images.
- **Parameters**:
    - `cv_classifier`: OpenCV classifier path for face detection (default: `haarcascade_frontalface_alt.xml`).
    - `blur_type`: Type of blur kernel: `'mean'`, `'box'`, or `'gaussian'`.
    - `radius`: Radius of the blur kernel.
    - `save_dir`: Directory to save processed images.
- **Implementation Details**:
    - Uses an OpenCV Haar Cascade classifier to detect faces [data_juicer/ops/mapper/image_face_blur_mapper.py:112]().
    - Applies the specified blur type (`ImageFilter.BLUR`, `ImageFilter.BoxBlur`, `ImageFilter.GaussianBlur`) to detected face regions [data_juicer/ops/mapper/image_face_blur_mapper.py:77-82]().
    - Modified images are saved, and their paths are updated in the sample [data_juicer/ops/mapper/image_face_blur_mapper.py:127-130]().

Sources:
- [data_juicer/ops/mapper/image_face_blur_mapper.py:24-147]()
- `data_juicer/ops/mapper/image_blur_mapper.py`

### Image Diffusion Mapper

The `ImageDiffusionMapper` generates new images based on captions using a diffusion model.

- **Class**: `ImageDiffusionMapper` [data_juicer/ops/mapper/image_diffusion_mapper.py:25-249]()
- **Purpose**: Generates images using a diffusion model based on provided captions.
- **Parameters**:
    - `hf_diffusion`: Hugging Face diffusion model name (default: `CompVis/stable-diffusion-v1-4`).
    - `trust_remote_code`: Whether to trust remote code.
    - `torch_dtype`: Floating point type for the diffusion model (`'fp32'`, `'fp16'`, `'bf16'`).
    - `revision`: Model version.
    - `strength`: Extent to transform the reference image (0 to 1).
    - `guidance_scale`: How closely generated images match the text prompt.
    - `aug_num`: Number of augmented images to produce per sample.
    - `keep_original_sample`: Whether to keep the original sample.
    - `caption_key`: Key name for captions in samples. If `None`, captions are generated using `hf_img2seq`.
    - `hf_img2seq`: Hugging Face image-to-sequence model name for caption generation.
    - `save_dir`: Directory to save generated images.
- **Implementation Details**:
    - Initializes a diffusion model (e.g., Stable Diffusion) and optionally an image-to-sequence model for captioning [data_juicer/ops/mapper/image_diffusion_mapper.py:108-121]().
    - The `_real_guidance` method performs the actual image generation using the diffusion model, handling NSFW content detection [data_juicer/ops/mapper/image_diffusion_mapper.py:123-139]().
    - The `_process_single_sample` method orchestrates the generation, loading images, and potentially generating captions if `caption_key` is not provided [data_juicer/ops/mapper/image_diffusion_mapper.py:141-249]().
    - Generated images are saved to `save_dir` or the input file's directory.

```mermaid
graph TD
    A[Input Sample] --> B{ImageDiffusionMapper.process_single};
    B --> C{Load Images};
    C --> D{Check/Generate Captions};
    D -- If no caption_key --> E[ImageCaptioningMapper];
    E --> F{Get Diffusion Model};
    F --> G{Generate Images (_real_guidance)};
    G --> H{NSFW Check};
    H --> I[Save Generated Images];
    I --> J[Output Samples (original + generated)];
```
**Figure 3: Image Diffusion Mapper Data Flow**

Sources:
- [data_juicer/ops/mapper/image_diffusion_mapper.py:25-249]()
- [tests/ops/mapper/test_image_diffusion_mapper.py:15-176]()

### Video Face Blur Mapper

The `VideoFaceBlurMapper` detects faces in video frames and applies a blur effect to them.

- **Class**: `VideoFaceBlurMapper` [data_juicer/ops/mapper/video_face_blur_mapper.py:25-147]()
- **Purpose**: Blurs faces detected in videos.
- **Parameters**:
    - `cv_classifier`: OpenCV classifier path for face detection (default: `haarcascade_frontalface_alt.xml`).
    - `blur_type`: Type of blur kernel: `'mean'`, `'box'`, or `'gaussian'`.
    - `radius`: Radius of blur kernel.
    - `save_dir`: Directory to save processed videos.
- **Implementation Details**:
    - Uses an OpenCV Haar Cascade classifier for face detection [data_juicer/ops/mapper/video_face_blur_mapper.py:94]().
    - The `process_single` method iterates through video frames using `process_each_frame` [data_juicer/ops/mapper/video_face_blur_mapper.py:134]().
    - For each frame, it detects faces and applies the specified blur using `ImageFilter` [data_juicer/ops/mapper/video_face_blur_mapper.py:115-122]().
    - The modified frames are reassembled into a new video, which is saved [data_juicer/ops/mapper/video_face_blur_mapper.py:133]().

Sources:
- [data_juicer/ops/mapper/video_face_blur_mapper.py:25-147]()

### Video Remove Watermark Mapper

The `VideoRemoveWatermarkMapper` attempts to remove watermarks from videos.

- **Class**: `VideoRemoveWatermarkMapper`
- **Purpose**: Removes watermarks from videos.
- **Parameters**:
    - `hf_watermark_model`: Hugging Face watermark detection model.
    - `trust_remote_code`: Whether to trust remote code.
    - `save_dir`: Directory to save processed videos.
- **Implementation Details**: This mapper would typically involve a more complex process of detecting watermark regions and then inpainting or otherwise removing them.

Sources:
- `data_juicer/ops/mapper/video_remove_watermark_mapper.py`

### Video Captioning from Video Mapper

The `VideoCaptioningFromVideoMapper` generates captions for entire videos.

- **Class**: `VideoCaptioningFromVideoMapper`
- **Purpose**: Generates captions for videos using a Hugging Face video-to-text model.
- **Parameters**:
    - `hf_vid2seq`: Hugging Face video-to-text model name.
    - `trust_remote_code`: Whether to trust remote code.
    - `caption_num`: Number of candidate captions to generate.
    - `keep_candidate_mode`: Strategy to retain captions.
    - `keep_original_sample`: Whether to keep the original sample.
    - `prompt`: Global prompt.
    - `prompt_key`: Field name for individual prompts.
- **Implementation Details**: Uses a video-to-text model to generate captions for the entire video content.

Sources:
- `data_juicer/ops/mapper/video_captioning_from_video_mapper.py`

### Video Captioning from Frames Mapper

The `VideoCaptioningFromFramesMapper` generates captions from selected frames of a video.

- **Class**: `VideoCaptioningFromFramesMapper`
- **Purpose**: Generates captions for videos by processing individual frames.
- **Parameters**:
    - `hf_img2seq`: Hugging Face image-to-sequence model name.
    - `trust_remote_code`: Whether to trust remote code.
    - `frame_sampling_method`: Method to sample frames (`'all_keyframes'`, `'uniform'`).
    - `frame_num`: Number of frames to sample.
    - `caption_num`: Number of candidate captions per frame.
    - `keep_candidate_mode`: Strategy to retain captions.
    - `keep_original_sample`: Whether to keep the original sample.
    - `prompt`: Global prompt.
    - `prompt_key`: Field name for individual prompts.
- **Implementation Details**: Extracts frames from videos, then uses an image-to-sequence model to caption each frame, and finally aggregates these captions.

Sources:
- `data_juicer/ops/mapper/video_captioning_from_frames_mapper.py`

### Video Resize Resolution Mapper

The `VideoResizeResolutionMapper` resizes the resolution of video frames.

- **Class**: `VideoResizeResolutionMapper`
- **Purpose**: Resizes the resolution of video frames to a specified size.
- **Parameters**:
    - `size`: Target size for resizing (e.g., `(width, height)`).
    - `max_size`: Maximum size for the longer edge.
    - `divisible`: Dimensions must be divisible by this number.
    - `save_dir`: Directory to save processed videos.
- **Implementation Details**: Processes each frame of a video, resizing it according to the specified parameters.

Sources:
- `data_juicer/ops/mapper/video_resize_resolution_mapper.py`

### Video Resize Aspect Ratio Mapper

The `VideoResizeAspectRatioMapper` adjusts the aspect ratio of video frames.

- **Class**: `VideoResizeAspectRatioMapper`
- **Purpose**: Resizes video frames while maintaining or adjusting their aspect ratio.
- **Parameters**:
    - `size`: Target size for resizing.
    - `max_size`: Maximum size for the longer edge.
    - `divisible`: Dimensions must be divisible by this number.
    - `save_dir`: Directory to save processed videos.
- **Implementation Details**: Similar to `VideoResizeResolutionMapper`, but with specific logic for aspect ratio handling.

Sources:
- `data_juicer/ops/mapper/video_resize_aspect_ratio_mapper.py`

### Video FFMPEG Wrapped Mapper

The `VideoFFMPEGWrappedMapper` provides a generic wrapper for FFmpeg operations on videos.

- **Class**: `VideoFFMPEGWrappedMapper`
- **Purpose**: Applies FFmpeg commands to videos for various transformations.
- **Parameters**:
    - `ffmpeg_command`: The FFmpeg command to execute.
    - `save_dir`: Directory to save processed videos.
- **Implementation Details**: Executes arbitrary FFmpeg commands on video files.

Sources:
- `data_juicer/ops/mapper/video_ffmpeg_wrapped_mapper.py`

### Audio FFMPEG Wrapped Mapper

The `AudioFFMPEGWrappedMapper` provides a generic wrapper for FFmpeg operations on audio.

- **Class**: `AudioFFMPEGWrappedMapper`
- **Purpose**: Applies FFmpeg commands to audio files for various transformations.
- **Parameters**:
    - `ffmpeg_command`: The FFmpeg command to execute.
    - `save_dir`: Directory to save processed audio.
- **Implementation Details**: Executes arbitrary FFmpeg commands on audio files.

Sources:
- `data_juicer/ops/mapper/audio_ffmpeg_wrapped_mapper.py`

## Video Filters

Similar to image filters, Data-Juicer also offers filters for video content.

### Video NSFW Filter

The `VideoNSFWFilter` detects and filters out videos containing NSFW content by analyzing their frames.

- **Class**: `VideoNSFWFilter` [data_juicer/ops/filter/video_nsfw_filter.py:27-225]()
- **Purpose**: Keep samples whose videos have NSFW scores in a specified range.
- **Parameters**:
    - `hf_nsfw_model`: Hugging Face model name for NSFW detection (default: `Falconsai/nsfw_image_detection`).
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum NSFW score threshold.
    - `max_score`: Maximum NSFW score threshold.
    - `frame_field`: Field name for video frames. If `None`, frames are extracted from the video field.
    - `frame_sampling_method`: Method to sample frames (`'all_keyframes'`, `'uniform'`).
    - `frame_num`: Number of frames to sample for uniform sampling.
    - `reduce_mode`: How to reduce scores from multiple frames: `'avg'`, `'max'`, or `'min'`.
    - `any_or_all`: Strategy to apply when multiple videos are present: `'any'` or `'all'`.
    - `video_backend`: Video backend to use (`'ffmpeg'`, `'av'`).
- **Implementation Details**:
    - The `compute_stats_single` method extracts frames from videos (either all keyframes or uniformly sampled frames) [data_juicer/ops/filter/video_nsfw_filter.py:152-180]().
    - It then uses a Hugging Face NSFW model to compute scores for these frames [data_juicer/ops/filter/video_nsfw_filter.py:131-134]().
    - Scores are reduced based on `reduce_mode` [data_juicer/ops/filter/video_nsfw_filter.py:136-142]() and stored in `sample[Fields.stats][StatsKeys.video_nsfw_score]` [data_juicer/ops/filter/video_nsfw_filter.py:190]().
    - The `process_single` method applies the `min_score` and `max_score` thresholds [data_juicer/ops/filter/video_nsfw_filter.py:198-207]().

Sources:
- [data_juicer/ops/filter/video_nsfw_filter.py:27-225]()

### Video Watermark Filter

The `VideoWatermarkFilter` detects and filters videos that contain watermarks.

- **Class**: `VideoWatermarkFilter`
- **Purpose**: Keep samples whose videos do not contain watermarks.
- **Parameters**:
    - `hf_watermark_model`: Hugging Face model name for watermark detection.
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum watermark score threshold.
    - `max_score`: Maximum watermark score threshold.
    - `frame_sampling_method`: Method to sample frames.
    - `frame_num`: Number of frames to sample.
    - `reduce_mode`: How to reduce scores.
    - `any_or_all`: Strategy to apply.
- **Implementation Details**: Similar to `VideoNSFWFilter`, but uses a watermark detection model.

Sources:
- `data_juicer/ops/filter/video_watermark_filter.py`

### Video Aesthetics Filter

The `VideoAestheticsFilter` evaluates the aesthetic quality of video frames and filters videos based on these scores.

- **Class**: `VideoAestheticsFilter` [data_juicer/ops/filter/video_aesthetics_filter.py:27-237]()
- **Purpose**: Keep data samples with aesthetics scores for specified frames in the videos within a specific range.
- **Parameters**:
    - `hf_scorer_model`: Hugging Face model name for aesthetics prediction (default: `shunk031/aesthetics-predictor-v2-sac-logos-ava1-l14-linearMSE`).
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum aesthetics score.
    - `max_score`: Maximum aesthetics score.
    - `frame_field`: Field name for video frames.
    - `frame_sampling_method`: Method to sample frames (`'all_keyframes'`, `'uniform'`).
    - `frame_num`: Number of frames to sample.
    - `any_or_all`: Strategy to apply when multiple videos are present: `'any'` or `'all'`.
    - `reduce_mode`: How to reduce scores from multiple frames: `'avg'`, `'max'`, or `'min'`.
- **Implementation Details**:
    - The `_calculate_score` method computes aesthetics scores for a list of frame images using the specified model and processor [data_juicer/ops/filter/video_aesthetics_filter.py:134-154]().
    - The `compute_stats_single` method extracts frames, calculates scores, and stores them in `sample[Fields.stats][StatsKeys.video_frames_aesthetics_score]` [data_juicer/ops/filter/video_aesthetics_filter.py:160-210]().
    - The `process_single` method applies the `min_score` and `max_score` thresholds [data_juicer/ops/filter/video_aesthetics_filter.py:218-237]().

Sources:
- [data_juicer/ops/filter/video_aesthetics_filter.py:27-237]()

### Video Motion Score Filter

The `VideoMotionScoreFilter` calculates a motion score for videos using optical flow and filters based on this score.

- **Class**: `VideoMotionScoreFilter` [data_juicer/ops/filter/video_motion_score_filter.py:29-309]()
- **Purpose**: Keep samples with video motion scores from OpenCV within a specific range.
- **Parameters**:
    - `min_score`: Minimum motion score.
    - `max_score`: Maximum motion score.
    - `frame_field`: Field name for video frames.
    - `sampling_fps`: Sampling rate in frames per second for optical flow.
    - `original_fps`: Original FPS of the video.
    - `size`: Resize frames before computing optical flow.
    - `max_size`: Maximum allowed for the longer edge of resized frames.
    - `divisible`: Dimensions must be divisible by this number.
    - `relative`: If `True`, normalize optical flow magnitude to [0, 1].
    - `any_or_all`: Strategy to apply when multiple videos are present: `'any'` or `'all'`.
    - `if_output_optical_flow`: Whether to output computed optical flows.
    - `optical_flow_key`: Field name to store optical flows.
- **Implementation Details**:
    - Uses OpenCV's Farneback's algorithm (`cv2.calcOpticalFlowFarneback`) to compute dense optical flow [data_juicer/ops/filter/video_motion_score_filter.py:139]().
    - The `compute_flow` method calculates optical flow between consecutive frames [data_juicer/ops/filter/video_motion_score_filter.py:141-147]().
    - The `compute_stats_single` method extracts frames, computes motion scores, and stores them in `sample[Fields.stats][StatsKeys.video_motion_score]` [data_juicer/ops/filter/video_motion_score_filter.py:150-299]().
    - The `process_single` method filters based on `min_score` and `max_score` [data_juicer/ops/filter/video_motion_score_filter.py:301-309]().

Sources:
- [data_juicer/ops/filter/video_motion_score_filter.py:29-309]()

### Video Frames Text Similarity Filter

The `VideoFramesTextSimilarityFilter` computes the similarity between video frames and text.

- **Class**: `VideoFramesTextSimilarityFilter`
- **Purpose**: Filters samples based on the similarity between video frames and associated text.
- **Parameters**:
    - `hf_clip`: Hugging Face CLIP model name.
    - `trust_remote_code`: Whether to trust remote code.
    - `min_score`: Minimum similarity score.
    - `max_score`: Maximum similarity score.
    - `frame_sampling_method`: Method to sample frames.
    - `frame_num`: Number of frames to sample.
    - `reduce_mode`: How to reduce scores.
    - `any_or_all`: Strategy to apply.
- **Implementation Details**: Extracts frames, then uses a CLIP model to compute image-text similarity for each frame, and aggregates the scores.

Sources:
- `data_juicer/ops/filter/video_frames_text_similarity_filter.py`

---

