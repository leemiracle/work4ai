<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · extra page Dataset Preparation Scripts · fetched 2026-11-13 -->

# Dataset Preparation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/api/__init__.py](evaluation_kit/dataset/api/__init__.py)
- [evaluation_kit/dataset/fscd.py](evaluation_kit/dataset/fscd.py)
- [evaluation_kit/dataset/lvis.py](evaluation_kit/dataset/lvis.py)
- [evaluation_kit/dataset/scripts/build_hf_release.py](evaluation_kit/dataset/scripts/build_hf_release.py)
- [evaluation_kit/dataset/scripts/prepare_fsc147.py](evaluation_kit/dataset/scripts/prepare_fsc147.py)
- [evaluation_kit/dataset/scripts/prepare_fscd147_box.py](evaluation_kit/dataset/scripts/prepare_fscd147_box.py)
- [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py](evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py)
- [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py](evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py)
- [evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py](evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py)
- [evaluation_kit/dataset/scripts/prepare_odinw.py](evaluation_kit/dataset/scripts/prepare_odinw.py)
- [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py](evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py)

</details>



This section details the dataset preparation scripts located under `evaluation_kit/dataset/scripts/` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:1-32](). These Python modules transform raw upstream datasets (FSC-147, FSCD-LVIS, ODinW-13, LVIS v1) into standardized TSV files consumed by the OpenVLHarness evaluation engine (`$LMUData`) [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:4-29](). They also include release-building scripts to package data for HuggingFace distribution [evaluation_kit/dataset/scripts/build_hf_release.py:1-21]().

---

## 1. Overview of Preparation Architecture

The preparation subsystem standardizes disparate benchmark schemas (COCO JSON, custom counting JSONs, and GLIP config YAMLs) into flat tabular structures. Each output row contains a unique `index`, relative `image_path`, formatted `question`, and serialized JSON or numeric `answer` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:138-151]().

```mermaid
graph TD
    sub5["RawDatasets"] -->|evaluation_kit/dataset/scripts/prepare_fsc147.py:25-100| sub6["FSC147TSVs"]
    sub7["FSCDLVISRaw"] -->|evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:161-196| sub8["FSCDLVISBoxTSVs"]
    sub7 -->|evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:159-198| sub9["FSCDLVISCountTSVs"]
    sub10["FSCD147Data"] -->|evaluation_kit/dataset/scripts/prepare_fscd147_box.py:169-195| sub11["FSCD147BoxTSVs"]
```

Sources: `evaluation_kit/dataset/scripts/prepare_fsc147.py:25-100` [evaluation_kit/dataset/scripts/prepare_fsc147.py:25-100](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:161-196` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:161-196](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:159-198` [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:159-198](), `evaluation_kit/dataset/scripts/prepare_fscd147_box.py:169-195` [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:169-195]().

---

## 2. Counting and Grounding Datasets (FSC147 and FSCD-LVIS/147)

### FSC-147 Counting Scripts
`prepare_fsc147.py` parses `FSC-147-D.json` and `annotation_FSC147_384.json` to generate train, val, and test TSVs for counting evaluation [evaluation_kit/dataset/scripts/prepare_fsc147.py:25-96](). 
- Copies source images into `${LMUData}/images/FSC147/` [evaluation_kit/dataset/scripts/prepare_fsc147.py:47-54]().
- Derives ground-truth counts from point annotation lists [evaluation_kit/dataset/scripts/prepare_fsc147.py:68-70]().
- Constructs singular-form questions via `text_description_singular` [evaluation_kit/dataset/scripts/prepare_fsc147.py:72-78]().

### FSCD-147 and FSCD-LVIS Bounding Box Scripts
- **`prepare_fscd147_box.py`**: Emits val and test detection TSVs for FSCD-147 (`FSCD_147_bbox_val.tsv`, `FSCD_147_bbox_test.tsv`) [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:16-18](). Train split is skipped due to lack of detection bounding boxes (only point annotations exist) [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:20-22](). It normalizes bounding boxes to a `0-1000` scale using `bbox_xywh_to_normalised_xyxy` [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:54-57]() and preserves exemplar boxes as metadata [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:40-42]().
- **`prepare_fscdlvis_box.py` & `prepare_fscdlvis_count.py`**: Process the canonical seen and unseen splits for FSCD-LVIS [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:6-14](). They handle duplicate image entries in `instances_test.json` by deduplicating on `image_id` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:19-21]() and output TSVs with columns for `category_id`, `category_name`, and normalized grounding targets or integer counts [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:138-151](), [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:138-149]().

Sources: `evaluation_kit/dataset/scripts/prepare_fsc147.py:25-96` [evaluation_kit/dataset/scripts/prepare_fsc147.py:25-96](), `evaluation_kit/dataset/scripts/prepare_fscd147_box.py:16-57` [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:16-57](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:6-21` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:6-21](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:10-44` [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:10-44]().

---

## 3. Object Detection and Grounding Protocols (ODinW & LVIS)

The harness supports multiple ingestion paradigms for object detection benchmarks like ODinW-13 and LVIS v1.

```mermaid
graph TD
    sub12["GLIPConfigYAMLs"] -->|evaluation_kit/dataset/scripts/prepare_odinw.py:66-94| sub13["parse_glip_config"]
    sub13 -->|evaluation_kit/dataset/scripts/prepare_odinw.py:143-194| sub14["process_domain_split_full"]
    sub15["Qwen3ProtocolPrompt"] -->|evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:142-165| sub16["process_domain_split_qwen3"]
    sub17["HuggingFaceRelease"] -->|evaluation_kit/dataset/scripts/build_hf_release.py:59-75| sub18["build_images"]
    sub17 -->|evaluation_kit/dataset/scripts/build_hf_release.py:78-100| sub19["build_glip"]
```

Sources: `evaluation_kit/dataset/scripts/prepare_odinw.py:66-194` [evaluation_kit/dataset/scripts/prepare_odinw.py:66-194](), `evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:142-165` [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:142-165](), `evaluation_kit/dataset/scripts/build_hf_release.py:59-100` [evaluation_kit/dataset/scripts/build_hf_release.py:59-100]().

### Full-Detection and Qwen Protocols
- **`prepare_odinw.py`**: Iterates through ODinW-13 and ODinW-35 domain configurations defined in GLIP YAML files via `parse_glip_config` [evaluation_kit/dataset/scripts/prepare_odinw.py:66-94](). It generates full-detection rows matching every image against every category within a domain (`process_domain_split_full`) [evaluation_kit/dataset/scripts/prepare_odinw.py:143-148]().
- **`prepare_odinw_qwen3.py`**: Implements the Qwen3-VL protocol where all dataset classes are merged into a single prompt per image, expecting a JSON response containing `{"bbox_2d", "label"}` objects [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:11-21]().
- **`prepare_lvis_positive_only.py`**: Converts LVIS v1 annotations into positive-only evaluation TSVs while migrating images from COCO split directories into a flat `${LMUData}/images/LVIS/` directory [evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py:2-25]().

Sources: `evaluation_kit/dataset/scripts/prepare_odinw.py:66-148` [evaluation_kit/dataset/scripts/prepare_odinw.py:66-148](), `evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:11-21` [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:11-21](), `evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py:2-25` [evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py:2-25]().

---

## 4. HuggingFace Release Builder

The `build_hf_release.py` script packages processed evaluation assets into a staging directory for deployment to HuggingFace Hub repositories [evaluation_kit/dataset/scripts/build_hf_release.py:1-21]().

- **Image Archiving**: `build_images` scans split TSVs, collects referenced image paths per dataset folder, and compresses them into uncompressed zip archives (`ZIP_STORED`) to optimize sequential read performance during evaluation [evaluation_kit/dataset/scripts/build_hf_release.py:59-75]().
- **GLIP Embedding**: `build_glip` extracts validation and test registries from ODinW configuration YAMLs and packs them alongside COCO annotation files into `GLIP.zip` [evaluation_kit/dataset/scripts/build_glip.py:78-100]().
- **Dataset Card Generation**: `write_card` automatically constructs a `README.md` dataset card containing configuration definitions, row counts, and licensing metadata [evaluation_kit/dataset/scripts/build_hf_release.py:102-156]().

Sources: `evaluation_kit/dataset/scripts/build_hf_release.py:1-156` [evaluation_kit/dataset/scripts/build_hf_release.py:1-156]().

---

