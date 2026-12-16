<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 8 Data Preparation · fetched 2026-11-19 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/ami/s5/cmd.sh](egs/ami/s5/cmd.sh)
- [egs/ami/s5b/README.txt](egs/ami/s5b/README.txt)
- [egs/ami/s5b/cmd.sh](egs/ami/s5b/cmd.sh)
- [egs/ami/s5b/conf/ami_beamformit.cfg](egs/ami/s5b/conf/ami_beamformit.cfg)
- [egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh](egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh)
- [egs/ami/s5b/run.sh](egs/ami/s5b/run.sh)
- [egs/ami/s5c/run.sh](egs/ami/s5c/run.sh)
- [egs/an4/s5/cmd.sh](egs/an4/s5/cmd.sh)
- [egs/librispeech/s5/local/score.sh](egs/librispeech/s5/local/score.sh)
- [egs/rm/s5/cmd.sh](egs/rm/s5/cmd.sh)
- [egs/swbd/s5c/cmd.sh](egs/swbd/s5c/cmd.sh)
- [egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh](egs/swbd/s5c/local/chain/multi_condition/run_tdnn_7k.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1a.sh)
- [egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh](egs/swbd/s5c/local/chain/tuning/run_tdnn_opgru_1b.sh)
- [egs/tedlium/s5_r2/cmd.sh](egs/tedlium/s5_r2/cmd.sh)
- [egs/tedlium/s5_r2_wsj/cmd.sh](egs/tedlium/s5_r2_wsj/cmd.sh)
- [egs/timit/s5/cmd.sh](egs/timit/s5/cmd.sh)
- [egs/wsj/s5/RESULTS](egs/wsj/s5/RESULTS)
- [egs/wsj/s5/cmd.sh](egs/wsj/s5/cmd.sh)
- [egs/wsj/s5/run.sh](egs/wsj/s5/run.sh)
- [egs/wsj/s5/steps/dict/train_g2p.sh](egs/wsj/s5/steps/dict/train_g2p.sh)
- [egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py](egs/wsj/s5/steps/libs/nnet3/xconfig/gru.py)
- [egs/wsj/s5/steps/lmrescore.sh](egs/wsj/s5/steps/lmrescore.sh)
- [egs/wsj/s5/steps/nnet3/get_saturation.pl](egs/wsj/s5/steps/nnet3/get_saturation.pl)
- [egs/wsj/s5/steps/oracle_wer.sh](egs/wsj/s5/steps/oracle_wer.sh)
- [egs/wsj/s5/steps/word_align_lattices.sh](egs/wsj/s5/steps/word_align_lattices.sh)
- [egs/wsj/s5/utils/combine_data.sh](egs/wsj/s5/utils/combine_data.sh)
- [egs/wsj/s5/utils/convert_slf.pl](egs/wsj/s5/utils/convert_slf.pl)
- [egs/wsj/s5/utils/copy_data_dir.sh](egs/wsj/s5/utils/copy_data_dir.sh)
- [egs/wsj/s5/utils/create_data_link.pl](egs/wsj/s5/utils/create_data_link.pl)
- [egs/wsj/s5/utils/create_split_dir.pl](egs/wsj/s5/utils/create_split_dir.pl)
- [egs/wsj/s5/utils/data/get_frame_shift.sh](egs/wsj/s5/utils/data/get_frame_shift.sh)
- [egs/wsj/s5/utils/data/get_segments_for_data.sh](egs/wsj/s5/utils/data/get_segments_for_data.sh)
- [egs/wsj/s5/utils/data/get_utt2dur.sh](egs/wsj/s5/utils/data/get_utt2dur.sh)
- [egs/wsj/s5/utils/data/normalize_data_range.pl](egs/wsj/s5/utils/data/normalize_data_range.pl)
- [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh](egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh)
- [egs/wsj/s5/utils/filter_scp.pl](egs/wsj/s5/utils/filter_scp.pl)
- [egs/wsj/s5/utils/filter_scps.pl](egs/wsj/s5/utils/filter_scps.pl)
- [egs/wsj/s5/utils/fix_data_dir.sh](egs/wsj/s5/utils/fix_data_dir.sh)
- [egs/wsj/s5/utils/lang/add_lex_disambig.pl](egs/wsj/s5/utils/lang/add_lex_disambig.pl)
- [egs/wsj/s5/utils/lang/check_g_properties.pl](egs/wsj/s5/utils/lang/check_g_properties.pl)
- [egs/wsj/s5/utils/lang/prepare_lang.sh](egs/wsj/s5/utils/lang/prepare_lang.sh)
- [egs/wsj/s5/utils/lang/validate_lang.pl](egs/wsj/s5/utils/lang/validate_lang.pl)
- [egs/wsj/s5/utils/mkgraph.sh](egs/wsj/s5/utils/mkgraph.sh)
- [egs/wsj/s5/utils/parallel/run.pl](egs/wsj/s5/utils/parallel/run.pl)
- [egs/wsj/s5/utils/perturb_data_dir_speed.sh](egs/wsj/s5/utils/perturb_data_dir_speed.sh)
- [egs/wsj/s5/utils/prepare_lang.sh](egs/wsj/s5/utils/prepare_lang.sh)
- [egs/wsj/s5/utils/shuffle_list.pl](egs/wsj/s5/utils/shuffle_list.pl)
- [egs/wsj/s5/utils/split_data.sh](egs/wsj/s5/utils/split_data.sh)
- [egs/wsj/s5/utils/split_scp.pl](egs/wsj/s5/utils/split_scp.pl)
- [egs/wsj/s5/utils/subset_data_dir.sh](egs/wsj/s5/utils/subset_data_dir.sh)
- [egs/wsj/s5/utils/validate_data_dir.sh](egs/wsj/s5/utils/validate_data_dir.sh)
- [egs/wsj/s5/utils/validate_dict_dir.pl](egs/wsj/s5/utils/validate_dict_dir.pl)
- [egs/wsj/s5/utils/validate_lang.pl](egs/wsj/s5/utils/validate_lang.pl)
- [egs/wsj/s5/utils/validate_text.pl](egs/wsj/s5/utils/validate_text.pl)
- [src/fstbin/fstaddselfloops.cc](src/fstbin/fstaddselfloops.cc)
- [src/latbin/lattice-depth-per-frame.cc](src/latbin/lattice-depth-per-frame.cc)
- [src/nnet3/nnet-combined-component.h](src/nnet3/nnet-combined-component.h)

</details>



## Introduction

Data preparation is a critical first step in the Kaldi Automatic Speech Recognition (ASR) system. It involves converting raw audio recordings and transcripts into standardized formats that the Kaldi training and decoding components can process. This page explains the data preparation process, directory structures, required files, and utilities provided by Kaldi for managing speech data.

For information about language model preparation, see [Language Model Preparation](#8.1). For information about audio data processing, see [Audio Data Processing](#8.2).

Sources: [egs/wsj/s5/run.sh:30-86]()

## Overview of Data Preparation Process

The data preparation process in Kaldi involves the following key steps:

```mermaid
flowchart TD
    RawData["Raw Data (Audio & Text)"] --> PrepData["Prepare Data\n(corpus specific)"]
    PrepData --> PrepDict["Prepare Dictionary"]
    PrepData --> CreateFiles["Create Standard Files\n(wav.scp, text, utt2spk, etc.)"]
    PrepDict --> PrepLang["Prepare Language\nData/Resources"]
    CreateFiles --> ExtractFeatures["Extract Features\n(MFCC, PLP, etc.)"]
    PrepLang --> FormatLM["Format Language Model"]
    ExtractFeatures --> ValidateData["Validate Data Directory"]
    FormatLM --> ValidateLang["Validate Language Directory"]
    ValidateData --> Ready["Ready for Training/Decoding"]
    ValidateLang --> Ready
```

Sources: [egs/wsj/s5/run.sh:30-86](), [egs/wsj/s5/utils/prepare_lang.sh:19-50]()

## Data Directory Structure

A Kaldi data directory (e.g., `data/train/`) contains standardized files that describe the speech data. These files have specific formats and naming conventions.

```mermaid
graph TD
    subgraph "Data Directory (data/train/)"
        wav_scp["wav.scp\n(Audio file locations)"]
        utt2spk["utt2spk\n(Utterance to speaker mapping)"]
        spk2utt["spk2utt\n(Speaker to utterances mapping)"]
        text["text\n(Transcriptions)"]
        segments["segments\n(Time alignments for utterances)"]
        feats_scp["feats.scp\n(Feature locations)"]
        cmvn_scp["cmvn.scp\n(CMVN statistics)"]
        utt2dur["utt2dur\n(Utterance durations)"]
        optionals["Other optional files\n(reco2file_and_channel, spk2gender, etc.)"]
    end
    
    utt2spk -- "Generated from" --> spk2utt
    segments -- "Optional, for long recordings" --> wav_scp
    wav_scp -- "Used to extract" --> feats_scp
    feats_scp -- "Used to compute" --> cmvn_scp
    wav_scp -- "Used to compute" --> utt2dur
    segments -- "Can be used to compute" --> utt2dur
```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:66-75](), [egs/wsj/s5/utils/validate_data_dir.sh:111-134]()

### Required Files

1. **utt2spk**: Maps utterance IDs to speaker IDs (required)
   ```
   utt_id1 spk_id1
   utt_id2 spk_id2
   ...
   ```

2. **spk2utt**: Maps speaker IDs to lists of utterance IDs (generated from utt2spk)
   ```
   spk_id1 utt_id1 utt_id2 ...
   spk_id2 utt_id3 utt_id4 ...
   ...
   ```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:66-75]()

### Common Data Files

1. **wav.scp**: Maps utterance or recording IDs to audio file locations
   ```
   utt_id1 /path/to/audio1.wav
   utt_id2 /path/to/audio2.wav
   ...
   ```
   or with command format:
   ```
   utt_id1 sox /path/to/audio1.wav -t wav - |
   ```

2. **text**: Contains transcriptions for each utterance
   ```
   utt_id1 word1 word2 word3 ...
   utt_id2 word1 word2 word3 ...
   ...
   ```

3. **segments**: Maps utterance IDs to segments within recordings (optional, for long recordings)
   ```
   utt_id1 recording_id1 start_time1 end_time1
   utt_id2 recording_id1 start_time2 end_time2
   ...
   ```

4. **feats.scp**: Maps utterance IDs to feature files (generated during feature extraction)
   ```
   utt_id1 /path/to/features1.ark:offset
   utt_id2 /path/to/features2.ark:offset
   ...
   ```

5. **cmvn.scp**: Contains locations of CMVN (Cepstral Mean and Variance Normalization) statistics
   ```
   spk_id1 /path/to/cmvn1.ark:offset
   spk_id2 /path/to/cmvn2.ark:offset
   ...
   ```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:110-191]()

### Optional Files

1. **spk2gender**: Maps speaker IDs to gender (m or f)
   ```
   spk_id1 m
   spk_id2 f
   ...
   ```

2. **utt2dur**: Contains utterance durations in seconds
   ```
   utt_id1 duration1
   utt_id2 duration2
   ...
   ```

3. **reco2dur**: Contains recording durations in seconds
   ```
   recording_id1 duration1
   recording_id2 duration2
   ...
   ```

4. **vad.scp**: Voice activity detection information
5. **reco2file_and_channel**: Used for scoring, maps recording IDs to file and channel
6. **utt2lang**: Maps utterances to languages (for multilingual systems)
7. **utt2uniq**: Maps utterances to unique identifiers (used when same audio might appear multiple times)

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:210-400]()

## Validating Data Directories

Kaldi provides utilities to validate data directories and language directories, ensuring that they have the correct format and consistent content.

### Data Directory Validation

```mermaid
flowchart TD
    Start["validate_data_dir.sh"] --> CheckFiles["Check required files\n(utt2spk, spk2utt)"]
    CheckFiles --> CheckFormats["Check file formats"]
    CheckFormats --> CheckConsistency["Check consistency between files"]
    CheckConsistency --> CheckSorted["Check files are sorted"]
    CheckSorted --> FixOrReport{"Issues found?"}
    FixOrReport -- "Yes" --> Report["Report errors"]
    FixOrReport -- "No" --> Valid["Data directory valid"]
    
    subgraph "Specific Checks"
        CheckUttIDs["Check utterance IDs match across files"]
        CheckSpkIDs["Check speaker IDs match across files"]
        CheckText["Check text format is valid"]
        CheckWav["Check wav.scp format"]
        CheckSegments["Check segments format"]
        CheckCMVN["Check CMVN stats match speakers"]
    end
    
    CheckConsistency --> CheckUttIDs
    CheckConsistency --> CheckSpkIDs
    CheckConsistency --> CheckText
    CheckConsistency --> CheckWav
    CheckConsistency --> CheckSegments
    CheckConsistency --> CheckCMVN
```

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:93-165](), [egs/wsj/s5/utils/validate_data_dir.sh:276-303]()

### Language Directory Validation

```mermaid
flowchart TD
    Start["validate_lang.pl"] --> CheckPhones["Check phones.txt"]
    CheckPhones --> CheckWords["Check words.txt"]
    CheckWords --> CheckLexicon["Check lexicon"]
    CheckLexicon --> CheckDisjoint["Check disjoint phone sets"]
    CheckDisjoint --> CheckTopology["Check topology"]
    CheckTopology --> CheckFSTs["Check FSTs (L.fst, G.fst)"]
    CheckFSTs --> FixOrReport{"Issues found?"}
    FixOrReport -- "Yes" --> Report["Report errors"]
    FixOrReport -- "No" --> Valid["Language directory valid"]
    
    subgraph "Specific Checks"
        CheckSilence["Check silence phones"]
        CheckNonsilence["Check nonsilence phones"]
        CheckOptionalSilence["Check optional silence"]
        CheckDisambig["Check disambiguation symbols"]
        CheckBoundary["Check word boundary information"]
    end
    
    CheckDisjoint --> CheckSilence
    CheckDisjoint --> CheckNonsilence
    CheckDisjoint --> CheckOptionalSilence
    CheckDisjoint --> CheckDisambig
    CheckDisjoint --> CheckBoundary
```

Sources: [egs/wsj/s5/utils/validate_lang.pl:171-202](), [egs/wsj/s5/utils/validate_lang.pl:545-650]()

## Utilities for Data Manipulation

Kaldi provides several utility scripts for manipulating data directories. These can be useful for splitting data, combining data, and performing data augmentation.

### Common Data Manipulation Utilities

```mermaid
graph TD
    subgraph "Data Manipulation Utilities"
        subset["subset_data_dir.sh\nCreate subset of data"]
        combine["combine_data.sh\nCombine multiple data dirs"]
        split["split_data.sh\nSplit data for parallel processing"]
        perturb["perturb_data_dir_speed.sh\nCreate speed-perturbed data"]
        perturb3["perturb_data_dir_speed_3way.sh\n0.9, 1.0, 1.1 speed versions"]
        fix["fix_data_dir.sh\nFix inconsistencies in data dir"]
        copy["copy_data_dir.sh\nCopy data with prefix/suffix changes"]
        get_utt2dur["get_utt2dur.sh\nGenerate utterance durations"]
    end
    
    DataDir["Data Directory"] --> subset
    subset --> NewDataDir["New Data Directory"]
    
    DataDir1["Data Directory 1"] --> combine
    DataDir2["Data Directory 2"] --> combine
    combine --> CombinedDir["Combined Data Directory"]
    
    DataDir --> split
    split --> SplitDir1["Split Directory 1"]
    split --> SplitDir2["Split Directory 2"]
    
    DataDir --> perturb
    perturb --> PerturbedDir["Speed-perturbed Data"]
    
    DataDir --> fix
    fix --> FixedDir["Fixed Data Directory"]
```

Sources: [egs/wsj/s5/utils/subset_data_dir.sh:35-67](), [egs/wsj/s5/utils/combine_data.sh:22-47](), [egs/wsj/s5/utils/split_data.sh:18-24](), [egs/wsj/s5/utils/perturb_data_dir_speed.sh:22-29](), [egs/wsj/s5/utils/fix_data_dir.sh:8-26](), [egs/wsj/s5/utils/copy_data_dir.sh:19-26]()

### Creating Data Subsets

The `subset_data_dir.sh` script can create subsets of data in several ways:

1. Random selection
   ```bash
   utils/subset_data_dir.sh data/train 10000 data/train_10k
   ```

2. First N utterances
   ```bash
   utils/subset_data_dir.sh --first data/train 10000 data/train_10k_first
   ```

3. Shortest utterances
   ```bash
   utils/subset_data_dir.sh --shortest data/train 10000 data/train_10k_shortest
   ```

4. By speaker
   ```bash
   utils/subset_data_dir.sh --speakers 100 data/train data/train_100spk
   ```

5. N utterances per speaker
   ```bash
   utils/subset_data_dir.sh --per-spk data/train 10 data/train_10utt_per_spk
   ```

Sources: [egs/wsj/s5/utils/subset_data_dir.sh:35-67](), [egs/wsj/s5/run.sh:78-85]()

### Combining Data

The `combine_data.sh` script combines multiple data directories into one:

```bash
utils/combine_data.sh data/train_combined data/train_a data/train_b data/train_c
```

Sources: [egs/wsj/s5/utils/combine_data.sh:22-47]()

### Data Augmentation through Speed Perturbation

The `perturb_data_dir_speed.sh` script creates a speed-perturbed version of a data directory:

```bash
utils/perturb_data_dir_speed.sh 0.9 data/train data/train_sp0.9
```

For standard 3-way speed perturbation (0.9, 1.0, 1.1 speed factors):

```bash
utils/data/perturb_data_dir_speed_3way.sh data/train data/train_sp
```

Sources: [egs/wsj/s5/utils/perturb_data_dir_speed.sh:22-29](), [egs/wsj/s5/utils/data/perturb_data_dir_speed_3way.sh:23-26]()

### Fixing Data Directories

If there are inconsistencies in a data directory (e.g., missing utterances in some files), you can fix it with:

```bash
utils/fix_data_dir.sh data/train
```

Sources: [egs/wsj/s5/utils/fix_data_dir.sh:16-26]()

## Dictionary and Language Preparation

The language preparation process involves creating the necessary files for representing phonetic and lexical information in Kaldi.

```mermaid
flowchart TD
    Dictionary["Dictionary Files\n(lexicon.txt, silence_phones.txt, etc.)"] --> PrepLang["prepare_lang.sh"]
    PrepLang --> LangDir["Language Directory\n(data/lang/)"]
    LMData["Language Model Data\n(ARPA, text corpus, etc.)"] --> FormatLM["Format Language Model"]
    FormatLM --> TestLangDir["Test Language Directory\n(data/lang_test_*)"]
    LangDir --> MkGraph["mkgraph.sh"]
    TestLangDir --> MkGraph
    AcousticModel["Acoustic Model\n(final.mdl, tree)"] --> MkGraph
    MkGraph --> HCLG["HCLG.fst\n(Decoding Graph)"]
```

Sources: [egs/wsj/s5/utils/prepare_lang.sh:19-50](), [egs/wsj/s5/utils/mkgraph.sh:10-20]()

### Dictionary Files

1. **lexicon.txt** or **lexiconp.txt**: Contains pronunciation dictionaries
   ```
   # lexicon.txt format
   word phone1 phone2 phone3 ...
   
   # lexiconp.txt format (with pronunciation probabilities)
   word prob phone1 phone2 phone3 ...
   ```

2. **silence_phones.txt**: Lists silence phones
   ```
   SIL
   SPN
   NSN
   ...
   ```

3. **nonsilence_phones.txt**: Lists nonsilence phones, with each line containing a "base phone" and its variants
   ```
   AA AA0 AA1 AA2
   AE AE0 AE1 AE2
   ...
   ```

4. **optional_silence.txt**: Contains the phone used for optional silence
   ```
   SIL
   ```

5. **extra_questions.txt** (optional): Additional questions for phonetic decision trees

Sources: [egs/wsj/s5/utils/prepare_lang.sh:19-50](), [egs/wsj/s5/utils/validate_dict_dir.pl:118-189]()

### Language Directory Structure

The language directory (e.g., `data/lang/`) created by `prepare_lang.sh` contains:

1. **phones.txt**: Maps phones to integers
2. **words.txt**: Maps words to integers
3. **phones/**: Directory containing various phone-related files
   - **phones/silence.txt**, **phones/nonsilence.txt**: Lists of phones
   - **phones/context_indep.txt**: Context-independent phones
   - **phones/disambig.txt**: Disambiguation symbols
   - **phones/word_boundary.txt**: Phone position information
4. **L.fst**: Lexicon FST
5. **L_disambig.fst**: Lexicon FST with disambiguation symbols
6. **oov.txt**: Out-of-vocabulary word
7. **topo**: HMM topology

Sources: [egs/wsj/s5/utils/prepare_lang.sh:316-330](), [egs/wsj/s5/utils/validate_lang.pl:138-170]()

## Examples from the WSJ Recipe

The Wall Street Journal (WSJ) recipe in Kaldi demonstrates a complete data preparation pipeline, which can serve as a reference for other datasets.

```bash
# Data preparation
local/wsj_data_prep.sh $wsj0/??-{?,??}.? $wsj1/??-{?,??}.?

# Dictionary preparation
local/wsj_prepare_dict.sh --dict-suffix "_nosp"

# Language preparation
utils/prepare_lang.sh data/local/dict_nosp \
                     "<SPOKEN_NOISE>" data/local/lang_tmp_nosp data/lang_nosp

# Data formatting
local/wsj_format_data.sh --lang-suffix "_nosp"

# Feature extraction
for x in test_eval92 test_eval93 test_dev93 train_si284; do
  steps/make_mfcc.sh --cmd "$train_cmd" --nj 20 data/$x
  steps/compute_cmvn_stats.sh data/$x
done

# Creating data subsets
utils/subset_data_dir.sh --first data/train_si284 7138 data/train_si84
utils/subset_data_dir.sh --shortest data/train_si84 2000 data/train_si84_2kshort
utils/subset_data_dir.sh data/train_si84 3500 data/train_si84_half
```

Sources: [egs/wsj/s5/run.sh:30-86]()

## Common Issues and Solutions

1. **Inconsistent utterance IDs**: Files in the data directory might have different sets of utterance IDs. Use `utils/fix_data_dir.sh` to fix this.

2. **Unsorted files**: Kaldi requires certain files to be sorted by their first field. Using `sort -k1,1` can sort these files properly.

3. **Missing features**: If feature extraction fails for some utterances, there will be inconsistencies between `feats.scp` and other files. Run `utils/fix_data_dir.sh` to remove problematic utterances.

4. **Channel information problems**: For scoring, `reco2file_and_channel` should use "A" or "B" for channel indicators (not "1" or "2").

5. **CMVN statistics missing**: If CMVN statistics are missing for some speakers, those speakers will be removed from the data. Check `steps/compute_cmvn_stats.sh` logs for failures.

6. **Invalid audio formats**: If `wav.scp` points to non-wav files or uses invalid commands, feature extraction might fail. Use `sox` to convert audio if needed.

Sources: [egs/wsj/s5/utils/validate_data_dir.sh:178-204](), [egs/wsj/s5/utils/validate_data_dir.sh:284-318]()

## Conclusion

Data preparation is a crucial first step in the Kaldi workflow. Having correctly formatted data directories ensures smooth operation of the subsequent training and decoding steps. Kaldi provides a rich set of utilities for manipulating, validating, and fixing data directories, making it easier to work with various speech corpora.

The general pattern is:
1. Prepare corpus-specific data
2. Create standard Kaldi data files (utt2spk, wav.scp, text, etc.)
3. Prepare dictionary and language files
4. Extract features
5. Validate and fix any inconsistencies
6. Create subsets if needed for multi-stage training

Following these steps will create well-formed data directories ready for ASR system training and testing.

---

