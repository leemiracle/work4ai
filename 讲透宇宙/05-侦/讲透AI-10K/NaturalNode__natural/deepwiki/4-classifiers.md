<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 4 Classifiers · fetched 2026-11-19 -->

# Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classification/try_events.js](examples/classification/try_events.js)
- [lib/natural/classifiers/bayes_classifier.js](lib/natural/classifiers/bayes_classifier.js)
- [lib/natural/classifiers/classifier.js](lib/natural/classifiers/classifier.js)
- [lib/natural/classifiers/logistic_regression_classifier.js](lib/natural/classifiers/logistic_regression_classifier.js)

</details>



## Purpose and Scope

This page documents the text classification capabilities in the Natural.js library. The classifier system allows you to categorize text into predefined classes - a fundamental NLP task used in sentiment analysis, topic categorization, spam detection, and intent recognition. For related string analysis functionality, see [String Distance Metrics](#5) and [TF-IDF](#6).

## Classifier Architecture Overview

The Natural.js library provides a flexible classification system built around a base `Classifier` class with specific algorithm implementations.

```mermaid
classDiagram
    class Classifier {
        +docs: Array
        +features: Object
        +stemmer: Object
        +addDocument(text, classification)
        +removeDocument(text, classification)
        +textToFeatures(observation)
        +train()
        +classify(observation)
        +getClassifications(observation)
        +save(filename, callback)
        +static load(filename, stemmer, callback)
    }
    
    class BayesClassifier {
        +constructor(stemmer, smoothing)
        +static restore(classifier, stemmer)
        +static load(filename, stemmer, callback)
    }
    
    class LogisticRegressionClassifier {
        +constructor(stemmer)
        +static restore(classifier, stemmer)
        +static load(filename, stemmer, callback)
        +train()
    }
    
    Classifier <|-- BayesClassifier
    Classifier <|-- LogisticRegressionClassifier
```

Sources: [lib/natural/classifiers/classifier.js:30-184](), [lib/natural/classifiers/bayes_classifier.js:28-60](), [lib/natural/classifiers/logistic_regression_classifier.js:28-66]()

## Available Classifier Types

### Bayes Classifier

The Bayes Classifier implements a Naive Bayes algorithm for text classification. It's based on applying Bayes' theorem with the "naive" assumption of conditional independence between features (words). Key characteristics:

- Probabilistic classification model
- Optional smoothing parameter to handle unseen features
- Works well even with relatively small training datasets
- Simple and computationally efficient

```javascript
const BayesClassifier = require('natural').BayesClassifier;
const classifier = new BayesClassifier();
// Optional smoothing parameter
// const classifier = new BayesClassifier(null, 1.0);
```

Sources: [lib/natural/classifiers/bayes_classifier.js:28-60]()

### Logistic Regression Classifier

The Logistic Regression Classifier implements a statistical model that uses a logistic function to model the probability of a certain class. Key characteristics:

- Linear model with logistic function for classification
- Often provides better accuracy than Naive Bayes for many complex tasks
- Requires more training data for optimal performance
- Handles training differently from Bayes (resets training state)

```javascript
const LogisticRegressionClassifier = require('natural').LogisticRegressionClassifier;
const classifier = new LogisticRegressionClassifier();
```

Sources: [lib/natural/classifiers/logistic_regression_classifier.js:28-66]()

## Classification Workflow

The diagram below illustrates the end-to-end classification process in Natural.js, from raw text to classification results:

```mermaid
flowchart TD
    A["Raw Text"] --> B["tokenizeAndStem()"]
    B --> C["textToFeatures()"]
    C --> D["classifier.classify()"]
    D --> E["Classification Result"]
    
    subgraph "Preprocessing"
        A
        B["tokenizeAndStem()\n(via stemmer)"]
    end
    
    subgraph "Feature Extraction"
        C["textToFeatures()\n(binary feature vector)"]
    end
    
    subgraph "Model Application"
        D["classifier.classify()\n(algorithm-specific)"]
        E
    end
```

Sources: [lib/natural/classifiers/classifier.js:100-114](), [lib/natural/classifiers/classifier.js:134-140]()

## Training Process

Before classification can occur, the classifier must be trained on example documents. The training process is outlined below:

```mermaid
flowchart TD
    A["addDocument(text, class)"] --> B["Tokenize and Stem Text"]
    B --> C["Store Document"]
    C --> D["Update Feature Dictionary"]
    E["train()"] --> F["Convert Documents to Features"]
    F --> G["Build Classification Model"]
    
    subgraph "Document Addition Phase"
        A
        B
        C
        D
    end
    
    subgraph "Training Phase"
        E
        F
        G
    end
```

Sources: [lib/natural/classifiers/classifier.js:46-71](), [lib/natural/classifiers/classifier.js:116-126]()

## Core Features and Usage

### Document Management

Adding and removing documents for training:

```javascript
// Add document with string text
classifier.addDocument("This movie was excellent!", "positive");

// Add document with pre-tokenized text
classifier.addDocument(["movie", "excellent"], "positive");

// Remove a document
classifier.removeDocument("This movie was excellent!", "positive");
```

Sources: [lib/natural/classifiers/classifier.js:46-71](), [lib/natural/classifiers/classifier.js:73-98]()

### Training

Training the classifier from added documents:

```javascript
// Basic training
classifier.train();

// Listening for training events
classifier.on('trainedWithDocument', (info) => {
  console.log(`Trained document ${info.index+1}/${info.total}: ${info.doc.text}`);
});

classifier.on('doneTraining', () => {
  console.log('Training complete');
});

classifier.train();
```

Sources: [lib/natural/classifiers/classifier.js:116-126](), [examples/classification/try_events.js:9-10]()

### Classification

Classifying new text after training:

```javascript
// Get single best classification
const category = classifier.classify("This movie rocks!");
console.log(category); // "positive"

// Get all possible classifications with confidence scores
const classifications = classifier.getClassifications("This movie rocks!");
console.log(classifications);
// Output: [{ label: 'positive', value: 0.9 }, { label: 'negative', value: 0.1 }]
```

Sources: [lib/natural/classifiers/classifier.js:134-140]()

## Advanced Features

### Feature Extraction

The classifier converts text to features using a binary representation:

```javascript
// Internal representation of text to binary feature vector
const features = classifier.textToFeatures("This is great");
// features might be something like [1, 0, 1, 0, 0, 1]
// where each position represents presence (1) or absence (0) of a feature
```

Sources: [lib/natural/classifiers/classifier.js:100-114]()

### Parallel Training

For large datasets, Natural.js supports parallel training to improve performance:

```javascript
// Basic parallel training
classifier.trainParallel(() => {
  console.log('Training complete');
});

// Parallel training with options
classifier.trainParallel({
  numThreads: 4  // Specify number of threads
}, () => {
  console.log('Training complete');
});
```

Sources: [lib/natural/classifiers/classifier.js:40-43]()

### Persistence

Saving and loading trained classifiers:

```mermaid
flowchart LR
    A["Trained Classifier"] --> B["save()"]
    B --> C["JSON File"]
    C --> D["load()"]
    D --> E["Restored Classifier"]
    
    subgraph "Saving"
        A
        B
        C
    end
    
    subgraph "Loading"
        C
        D
        E
    end
```

```javascript
// Save classifier to file
classifier.save('classifier.json', (err) => {
  if (!err) console.log('Classifier saved');
});

// Load classifier from file
BayesClassifier.load('classifier.json', null, (err, loadedClassifier) => {
  if (!err) console.log(loadedClassifier.classify('Sample text'));
});
```

Sources: [lib/natural/classifiers/classifier.js:147-155](), [lib/natural/classifiers/classifier.js:157-169]()

### Custom Stemmers

By default, classifiers use the Porter Stemmer, but you can specify different stemmers:

```javascript
const natural = require('natural');
const PorterStemmerEs = natural.PorterStemmerEs;

// Create classifier with Spanish Porter Stemmer
const classifier = new natural.BayesClassifier(PorterStemmerEs);

// Now use with Spanish text
classifier.addDocument('me gusta esta película', 'positive');
```

Sources: [lib/natural/classifiers/classifier.js:36](), [examples/classification/try_events.js:3]()

## Complete Usage Example

A complete example showing the core classifier workflow:

```javascript
const natural = require('natural');
const classifier = new natural.BayesClassifier();

// Train with examples
classifier.addDocument('I love this product', 'positive');
classifier.addDocument('This is awesome', 'positive');
classifier.addDocument('I hate this product', 'negative');
classifier.addDocument('This is terrible', 'negative');

// Train the model
classifier.train();

// Use the model
console.log(classifier.classify('This is great')); // 'positive'
console.log(classifier.classify('This is awful')); // 'negative'

// Save for later
classifier.save('product_classifier.json', (err) => {
  if (!err) console.log('Classifier saved successfully');
});
```

Sources: [lib/natural/classifiers/classifier.js](), [lib/natural/classifiers/bayes_classifier.js]()

---

