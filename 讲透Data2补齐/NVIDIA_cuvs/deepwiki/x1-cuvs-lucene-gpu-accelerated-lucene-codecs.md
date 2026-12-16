<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · extra page cuvs-lucene: GPU-Accelerated Lucene Codecs · fetched 2026-11-22 -->

# cuvs-lucene: GPU-Accelerated Lucene Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/java/cuvs-java/pom.xml](examples/java/cuvs-java/pom.xml)
- [examples/java/cuvs-lucene/pom.xml](examples/java/cuvs-lucene/pom.xml)
- [fern/pages/installation/java.md](fern/pages/installation/java.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-acceleratedhnswutils.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-acceleratedhnswutils.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvscodecs.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvscodecs.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-gpuknnfloatvectorquery.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-gpuknnfloatvectorquery.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene104acceleratedhnswscalarquantizedvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene104acceleratedhnswscalarquantizedvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorswriter.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorswriter.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorswriter.md)
- [fern/pages/user_guide/lucene.md](fern/pages/user_guide/lucene.md)
- [java/cuvs-lucene/MAINTAINING.md](java/cuvs-lucene/MAINTAINING.md)
- [java/cuvs-lucene/README.md](java/cuvs-lucene/README.md)
- [java/cuvs-lucene/build.sh](java/cuvs-lucene/build.sh)
- [java/cuvs-lucene/compat/README.md](java/cuvs-lucene/compat/README.md)
- [java/cuvs-lucene/compat/knn-float-vector-query-102-bits/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java](java/cuvs-lucene/compat/knn-float-vector-query-102-bits/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java)
- [java/cuvs-lucene/compat/knn-float-vector-query-103-acceptdocs/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java](java/cuvs-lucene/compat/knn-float-vector-query-103-acceptdocs/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java)
- [java/cuvs-lucene/compat/knn-vectors-writer-102-void/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java](java/cuvs-lucene/compat/knn-vectors-writer-102-void/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java)
- [java/cuvs-lucene/compat/knn-vectors-writer-105-iorunnable/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java](java/cuvs-lucene/compat/knn-vectors-writer-105-iorunnable/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java)
- [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/lucene-10.3/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.3/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/lucene-10.4/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.4/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/pom.xml](java/cuvs-lucene/pom.xml)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWParams.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWParams.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWUtils.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWUtils.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/BaseAcceleratedHNSWScalarQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/BaseAcceleratedHNSWScalarQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUSearchCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUSearchCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterBitsetCache.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterBitsetCache.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUFieldWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUFieldWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUIndex.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUIndex.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUSearchParams.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUSearchParams.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene101AcceleratedHNSWCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene101AcceleratedHNSWCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Utils.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Utils.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWDeletedDocuments.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWDeletedDocuments.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWParams.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWParams.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWVectorsFormatThrowableHandling.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWVectorsFormatThrowableHandling.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestBackCompat.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestBackCompat.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearchWithFallbackWriter.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearchWithFallbackWriter.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCompatKnnFloatVectorQuery.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCompatKnnFloatVectorQuery.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWDeletedDocuments.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWDeletedDocuments.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWGaps.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWGaps.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSDeletedDocuments.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSDeletedDocuments.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSGaps.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSGaps.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedHNSWVectorSearch.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedHNSWVectorSearch.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedVectorSearch.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedVectorSearch.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSVectorsFormat.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSVectorsFormat.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestFilterBitsetCache.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestFilterBitsetCache.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSearchParams.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSearchParams.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSelectiveFilterFallback.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSelectiveFilterFallback.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestLucene99AcceleratedHNSWVectorsFormat.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestLucene99AcceleratedHNSWVectorsFormat.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMerge.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMerge.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMultiSegmentGPUFilterConcurrency.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMultiSegmentGPUFilterConcurrency.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestQuantizedVectorsFormats.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestQuantizedVectorsFormats.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantization.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantization.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantizedCagraGraph.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantizedCagraGraph.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestSearchSegmentsOpenedForMerge.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestSearchSegmentsOpenedForMerge.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtilsThrowableHandling.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtilsThrowableHandling.java)

</details>



## Purpose and Scope

`cuvs-lucene` provides pluggable Apache Lucene codecs that use cuVS to offload vector-index construction and, for some codecs, search to NVIDIA GPUs. It supports Lucene 10.2 through 10.6. The codecs integrate through Lucene’s vector-format APIs, allowing applications to select GPU-backed behavior through codec configuration rather than replacing Lucene’s indexing and search APIs. [java/cuvs-lucene/README.md:1-16]()

This page covers the GPU-vector format and its reader/writer, accelerated HNSW codecs, GPU query and filtering paths, merge-related behavior, version-specific compatibility modules, and the build and test workflow. [java/cuvs-lucene/README.md:16-32]()[java/cuvs-lucene/pom.xml:57-88]()

Sources: `java/cuvs-lucene/README.md:1-16`, `java/cuvs-lucene/pom.xml:57-88`

---

## Codecs and Formats Architecture

The codecs provide two main operating patterns:

- `CuVSCodecs.acceleratedHNSW()` builds an HNSW graph using the GPU when available, but writes the standard Lucene HNSW on-disk format. Search can therefore use Lucene’s standard reader and does not require a GPU. If no GPU is available, graph construction falls back to the CPU. [java/cuvs-lucene/README.md:18-20]()
- `CuVSCodecs.acceleratedHNSWScalarQuantized()` and `CuVSCodecs.acceleratedHNSWBinaryQuantized()` provide scalar-quantized and binary-quantized variants of the accelerated HNSW path. [java/cuvs-lucene/README.md:20-23]()
- `CuVSCodecs.gpuSearch()` selects GPU-accelerated construction and GPU search; this codec requires a GPU. [java/cuvs-lucene/README.md:22-23]()

The GPU-search format uses `CuVS2510GPUVectorsWriter` and `CuVS2510GPUVectorsReader`. The writer accepts Lucene float32 vector fields, creates per-field GPU indexes according to `GPUSearchParams`, and writes index and metadata files for a segment. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:60-73]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-148]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:150-165]()

### Natural-language concepts mapped to code entities

**GPU codec construction and serialized segment files**

```mermaid
graph TD
    IndexWriter["Lucene IndexWriter"] -->|"selects vector format"| CuVS2510GPUVectorsFormat["CuVS2510GPUVectorsFormat"]
    CuVS2510GPUVectorsFormat -->|"creates"| CuVS2510GPUVectorsWriter["CuVS2510GPUVectorsWriter"]
    CuVS2510GPUVectorsWriter -->|"accepts FLOAT32 field"| addField["addField(FieldInfo)"]
    addField -->|"delegates raw vectors"| FlatVectorsWriter["FlatVectorsWriter"]
    addField -->|"tracks GPU field"| GPUFieldWriter["GPUFieldWriter"]
    CuVS2510GPUVectorsWriter -->|"writes segment outputs"| IndexOutput["IndexOutput"]
    IndexOutput -->|"metadata extension"| CUVS_META_CODEC_EXT["CUVS_META_CODEC_EXT"]
    IndexOutput -->|"index extension"| CUVS_INDEX_EXT["CUVS_INDEX_EXT"]
```

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:7-14`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:60-73`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-165`

Lucene’s codec API changes between minor versions. The Maven parent declares one module per supported Lucene release; each module compiles shared sources from `../src` and selects compatibility implementations from `../compat`. [java/cuvs-lucene/pom.xml:57-88]() The project documents that release-specific codec classes can differ—for example, `Lucene101AcceleratedHNSWCodec` is used for Lucene 10.2, `Lucene103AcceleratedHNSWCodec` for 10.3, and `Lucene104AcceleratedHNSWCodec` for 10.4–10.6. [java/cuvs-lucene/README.md:25-32]()

Sources: `java/cuvs-lucene/pom.xml:57-88`, `java/cuvs-lucene/README.md:25-32`

---

## Index Writers and Readers

### `CuVS2510GPUVectorsWriter` and `CuVS2510GPUVectorsReader`

`CuVS2510GPUVectorsWriter` extends `CompatKnnVectorsWriter`. Its constructor creates the segment’s metadata and GPU-index outputs and writes codec headers containing the current format version, segment ID, and suffix. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:55-60]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-148]()

The writer’s `IndexType` supports three configurations: CAGRA, brute force, or both. When Lucene adds a field, `addField(FieldInfo)` rejects any encoding other than `FLOAT32`, delegates raw-vector writing to the supplied `FlatVectorsWriter`, wraps its field writer in a `GPUFieldWriter`, and tracks that GPU field writer for subsequent work. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:76-103]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:150-165]()

The visible writer implementation also shows the purpose of `writeFieldInternal`: it handles empty fields separately and otherwise proceeds to write one or more configured index types. The method’s detailed build and serialization steps continue beyond the provided excerpt. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:167-182]()

`CuVS2510GPUVectorsReader` extends `CompatKnnVectorsReader`, keeps the raw-vector `FlatVectorsReader`, field metadata, GPU-index maps, and the GPU-index input. It validates the metadata codec header and reads field metadata during construction. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:57-92]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:102-147]()

A reader opened for a merge does not eagerly load GPU indexes. This reduces device-memory use during merges by approximately 50%; if a pooled merge reader is also used for a near-real-time search, it loads the requested field’s index on first use. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:146-154]() The reader API documentation describes `doSearch` as using CAGRA or brute force for float vectors, while byte-vector access and byte-vector search are unsupported. [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:82-102]()

### Accelerated HNSW writers

`Lucene99AcceleratedHNSWVectorsWriter` extends `CompatKnnVectorsWriter` and writes an HNSW-format index. Its constructor creates the HNSW metadata and vector-index files and writes Lucene codec headers. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:50-71]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:81-119]()

For each field, `addField(FieldInfo)` requires float32 vectors and registers the field with the flat writer and a `FieldWriter`. The flush/sorting path in `writeFieldInternal` handles trivial fields separately; otherwise it creates a host matrix, adds each vector, and passes the built matrix to `writeNonTrivialField`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:121-159]()

**Natural-language concepts mapped to code entities: segment writing and reading**

```mermaid
graph TD
    SegmentWriteState["SegmentWriteState"] -->|"initializes"| CuVS2510GPUVectorsWriter["CuVS2510GPUVectorsWriter"]
    CuVS2510GPUVectorsWriter -->|"validates encoding"| FLOAT32["FLOAT32"]
    CuVS2510GPUVectorsWriter -->|"delegates vector storage"| FlatVectorsWriter["FlatVectorsWriter"]
    CuVS2510GPUVectorsWriter -->|"writes metadata and index"| CUVS_META_CODEC_EXT["CUVS_META_CODEC_EXT"]
    CuVS2510GPUVectorsWriter -->|"writes metadata and index"| CUVS_INDEX_EXT["CUVS_INDEX_EXT"]
    SegmentReadState["SegmentReadState"] -->|"initializes"| CuVS2510GPUVectorsReader["CuVS2510GPUVectorsReader"]
    CuVS2510GPUVectorsReader -->|"checks header and reads fields"| readFields["readFields(meta)"]
    SegmentReadState -->|"merge context"| IOContext["IOContext"]
    IOContext -->|"avoids eager GPU loading"| lazyIndices["lazyIndices"]
    lazyIndices -->|"first-use loading"| getCagraIndexForField["getCagraIndexForField(field)"]
```

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-165`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:75-92`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:102-154`, `fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:104-133`

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:55-73`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:76-103`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-182`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:57-154`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:50-159`, `fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:82-102`

---

## GPU Search and Query Execution

`GPUKnnFloatVectorQuery` extends the Lucene float-vector query path for GPU-only search. When all index segments use `CuVS2510GPUVectorsReader`, its optimized rewrite path can submit one cuVS multi-partition search, with one Lucene segment per cuVS partition. cuVS performs per-partition CAGRA searches, distance post-processing, and cross-partition top-k merging; the host maps the results back to Lucene document IDs. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:48-57]()

The optimized path can pass one filter handle per segment. When the query has an explicit filter or a segment has deleted documents, the acceptance mask combines the filter with live documents. Host-side packed arrays are cached by filter, single-segment reader key, and field; the filter handle caches device upload across threads. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:59-63]()

The query falls back to Lucene’s per-segment path when segments use mixed reader types, a segment lacks a CAGRA index for the field, or the graphs have different degrees. It also falls back when Lucene’s exact-search rules for selective filters apply. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:65-82]() In the per-leaf path, a segment with only a CAGRA index has a bounded result count: at most 1024 hits, or 512 with `SINGLE_CTA`. If Lucene expects more, that segment is searched exactly on the CPU; a brute-force index avoids that particular CAGRA result limit. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:84-87]()

**GPU query path and fallback conditions**

```mermaid
graph TD
    GPUKnnFloatVectorQuery["GPUKnnFloatVectorQuery"] -->|"checks segment compatibility"| OptimizedPath["multi-partition search"]
    OptimizedPath -->|"requires CuVS2510GPUVectorsReader"| CuVS2510GPUVectorsReader["CuVS2510GPUVectorsReader"]
    OptimizedPath -->|"submits partitions"| searchCagraMultiPartition["searchCagraMultiPartition"]
    searchCagraMultiPartition -->|"uses GPU resources"| CuVSResources["CuVSResources"]
    searchCagraMultiPartition -->|"applies per-segment filters"| FilterBitsetHandle["FilterBitsetHandle"]
    OptimizedPath -->|"maps results to Lucene IDs"| DocIds["Lucene doc IDs"]
    GPUKnnFloatVectorQuery -->|"mixed readers, missing CAGRA, degree mismatch"| PerLeafFallback["Lucene per-leaf path"]
    GPUKnnFloatVectorQuery -->|"selective filter or insufficient approximate hits"| ExactFallback["Lucene exact-search rules"]
```

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:48-87`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java:69-83`

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:48-87`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java:69-83`

---

## Parameters and Factories

The GPU-vector writer receives `GPUSearchParams`, while the accelerated-HNSW writer receives `AcceleratedHNSWParams`. The shown writer constructors establish these parameter-object boundaries; detailed parameter fields and defaults are not included in the provided source excerpts. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:69-73]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:105-120]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:62-90]()

`GPUKnnFloatVectorQuery` exposes bounds for search configuration: `MIN_ITOPK`, `MAX_ITOPK`, `MAX_SINGLE_CTA_ITOPK`, and `MIN_SEARCH_WIDTH`. Its documentation cautions that the representational `MAX_ITOPK` is not a practical supported maximum, since native CAGRA may reject oversized combinations based on search width, iteration count, graph degree, and dataset size. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:91-120]()

| Configuration surface | Code entity | Role |
| --- | --- | --- |
| GPU index construction/search | `GPUSearchParams` | Passed to `CuVS2510GPUVectorsWriter`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:69-73]() |
| Accelerated HNSW construction | `AcceleratedHNSWParams` | Passed to `Lucene99AcceleratedHNSWVectorsWriter`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:62-90]() |
| CAGRA query intermediate results | `MIN_ITOPK`, `MAX_ITOPK`, `MAX_SINGLE_CTA_ITOPK` | Bounds and documented algorithm constraints. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:91-117]() |
| CAGRA entry-point search width | `MIN_SEARCH_WIDTH` | Minimum supported search width. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:119-120]() |

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:69-73`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:105-120`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:62-90`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:91-120`

---

## Segment Merging and Deleted-Document Handling

A merge-opened `CuVS2510GPUVectorsReader` avoids eager GPU-index loading, and the reader documentation describes `getMergeInstance()` and `finishMerge()` as part of the raw-vector merge lifecycle. This separates merge-time raw-vector access from retaining all participating GPU indexes on the device. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:146-154]()[fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:190-218]()

For GPU query filtering, deleted documents are incorporated into each segment’s acceptance mask when any segment has live-document deletes. The GPU query combines that mask with an explicit filter when present. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:59-63]()

The supplied test utility `assertVectorsKeepTheirDocuments` checks vector/document association by stored document ID rather than assuming that merge output preserves ordinal order. Its comments explain that merge policies can shuffle segments and reorder document IDs. [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-90]()

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:146-154`, `fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:190-218`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:59-63`, `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-90`

---

## Compatibility Modules

The Maven parent defines modules for Lucene 10.2, 10.3, 10.4, 10.5, and 10.6, plus a relocation module. It points modules at shared sources in `../src` and compatibility sources in `../compat`; modules select a compatibility variant for each API that differs between Lucene releases. [java/cuvs-lucene/pom.xml:57-88]()

The README advises applications to depend on the artifact matching their Lucene minor version. Calling `CuVSCodecs.checkLuceneVersion()` at startup can fail early when the wrong artifact is used. [java/cuvs-lucene/README.md:48-66]() The Maven parent also declares Lucene core and backward-codecs dependencies using the module’s `lucene.version` property. [java/cuvs-lucene/pom.xml:145-164]()

Sources: `java/cuvs-lucene/pom.xml:57-88`, `java/cuvs-lucene/pom.xml:145-164`, `java/cuvs-lucene/README.md:48-66`

---

## Tests

`TestCagraToHnswSerializationAndSearch` verifies that an accelerated-HNSW codec can index a generated dataset, reopen the index, retrieve vector values with the expected dimensions and count, and search for approximate nearest neighbors. It also has a single-vector test that verifies indexing, reopening, and finding the indexed vector. [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:42-115]()[java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:117-161]()

`TestUtils.assertSearchFindsNearestNeighbors` compares query results with a brute-force reference and checks result count, distinct document IDs, ordering, and approximate-neighbor recall. `assertVectorsKeepTheirDocuments` checks that vectors remain associated with their original stored IDs. [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-90]()[java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:93-145]()

Sources: `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:42-115`, `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:117-161`, `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-145`

---

## Build System, Maven Configuration, and Test Workflow

The parent POM defines the `com.nvidia.cuvs.lucene` group, the `cuvs-lucene-parent` artifact, Java compiler release 21, and Lucene-version-specific modules. [java/cuvs-lucene/pom.xml:9-24]()[java/cuvs-lucene/pom.xml:61-88]() The build script checks for the locally installed `cuvs-java` artifact, adds the native library directory to `LD_LIBRARY_PATH` when available, and runs `mvn clean install` across the Lucene modules. Tests run when `--run-java-tests` is supplied; otherwise the script adds `-DskipTests`. [java/cuvs-lucene/build.sh:17-40]()[java/cuvs-lucene/build.sh:43-49]()

The README gives the full repository build command as `./build.sh libcuvs java lucene`; when the native libraries and Java bindings are already available, the Lucene-only target can be built with `./build.sh lucene`. [java/cuvs-lucene/README.md:68-82]()

**Build and verification flow**

```mermaid
graph TD
    NativeBuild["./build.sh libcuvs java"] -->|"installs local artifact"| cuvsJava["com.nvidia.cuvs:cuvs-java"]
    cuvsJava -->|"dependency for"| cuvsLucene["java/cuvs-lucene"]
    cuvsLucene -->|"runs Maven reactor"| MavenModules["lucene-10.2 through lucene-10.6"]
    MavenModules -->|"shared implementation"| SharedSources["../src"]
    MavenModules -->|"release-specific APIs"| CompatSources["../compat"]
    MavenModules -->|"optional test run"| runJavaTests["--run-java-tests"]
    MavenModules -->|"installs artifacts"| LocalMavenRepo["~/.m2/repository"]
```

Sources: `java/cuvs-lucene/build.sh:17-49`, `java/cuvs-lucene/pom.xml:57-88`

Sources: `java/cuvs-lucene/pom.xml:9-24`, `java/cuvs-lucene/pom.xml:61-88`, `java/cuvs-lucene/build.sh:17-49`, `java/cuvs-lucene/README.md:68-82`

---

