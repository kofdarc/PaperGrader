# c2-notes

Text extracted from `c2-notes.pdf`. Figures and images are not included.

## Page 1

EECE 490 — Machine Learning                                               Spring 2026

                                           EECE 490 — Machine
                                                                         Learning
Maroun Semaan Faculty of Engineering
                                                                                    Spring 2026
Electrical and Computer Engineering Department
                                                                                Instructor: Dr. Ammar
                                                            Mohanna
                                                                        am288@aub.edu.lb

Chapter: 2            Topic: Preparing Data for Statistical Machine Learning Algorithms

1  The Role of Data Preparation in Machine Learning

Machine learning models do not operate on reality directly; they operate on representations of
reality. A model’s performance is upper-bounded by the quality of its input features, a concept
often summarized as ”Garbage In, Garbage Out.”

Data preparation is a core modeling decision rather than a mere technicality. It determines:

  • Information Bottlenecks: Which signals are preserved and which are discarded as
      noise.

  • Inductive Bias: Preprocessing choices (like scaling or encoding) implicitly tell the model
     which dimensions are more important or how distance should be measured.

  • Computational Efficiency:  Proper representation reduces the search space for the
     optimization algorithm, leading to faster convergence.

2  The Three Dimensions of Data Analysis

To design a robust pipeline, we must categorize data along three axes:

2.1  Data Source (The Modality)

Determines the physical nature of the signal (e.g., text, pixels, waveforms).

2.2  Data Structure (The Organization)

  • Structured: Data residing in fixed fields (SQL databases, CSVs). High ”signal-to-noise”
      ratio.

  • Unstructured: Raw formats like PDF, video, or audio. The structure must be extracted
      via feature engineering or deep learning.

  • Semi-Structured: Data with tags or markers (JSON, XML). It contains a schema but
      lacks the rigid tabular format.

                                         1

## Page 2

EECE 490 — Machine Learning                                               Spring 2026

2.3  Data Purpose (The Role in the Pipeline)

  • Training Set (Dtrain): Used to minimize the empirical risk by adjusting weights.

  • Validation Set (Dval): Used for hyperparameter tuning and early stopping to prevent
      overfitting.

  • Test Set (Dtest): A ”hold-out” set used only once to estimate the generalization error.

3  Modality-Specific Challenges

3.1  Time Series Data

Time series observations are chronologically ordered, violating the Independent and Identically
Distributed (i.i.d.) assumption.

                                    xt = f(xt−1, xt−2, . . . , ϵt)

The primary challenge is Non-stationarity, where the statistical properties (mean, variance)
change over time, making future predictions based on past data difficult.

3.2  Text and Natural Language

Text is discrete and high-dimensional. Unlike numbers, the distance between ”cat” and ”dog”
is not mathematically inherent but must be learned via Distributional Semantics (the idea
that words appearing in similar contexts share similar meanings).

3.3  Computer Vision (Images and Video)

Images are 3D tensors X ∈RH×W×C. The challenge is Invariance: a model must recognize an
object regardless of translation, rotation, or lighting changes. Video adds a temporal dimension,
requiring the model to capture Optical Flow or motion dynamics.

4  Numerical Representation and Encoding

Mathematical optimization requires numerical input. Mapping non-numeric data into Rn is the
primary goal of encoding.

4.1  Categorical Encoding Strategies

  • Label Encoding:  Assigns a unique integer {1, 2, . . . , K} to each category.  Danger:
      Implies a false ranking (3 > 1).

  • One-Hot Encoding: Creates K binary columns.

                               Category i →[0, . . . , 1, . . . , 0]T

     This avoids false ordering but suffers from the Curse of Dimensionality if K is large.

  • Target Encoding: Replaces a category with the mean of the target variable for that
      category. This is powerful but highly susceptible to Data Leakage.

                                         2

## Page 3

EECE 490 — Machine Learning                                               Spring 2026

5  Digital Signal Processing for Audio

Raw audio is a high-frequency pressure wave. To make it learnable, we often move to the
frequency domain.

5.1  The Sliding Window and STFT

Since audio is non-stationary, we use the Short-Time Fourier Transform (STFT). We
divide the signal into small, overlapping windows to assume ”local stationarity.”

                           ∞
                    STFT{x[n]}(m, ω) = X  x[n]w[n −m]e−jωn
                                 n=−∞

where w[n] is a window function (e.g., Hann or Hamming) used to reduce spectral leakage at
the edges of the clip.

5.2  Mel Spectrograms

Human hearing is non-linear; we are better at distinguishing low frequencies than high ones.
The Mel Scale warps the frequency axis to match human perception, creating a ”Spectrogram”
that models can process as a 2D image.

6  The Evolution of Text Representation

6.1  Tokenization Strategies

  • Word-level: High vocabulary size, struggles with ”Out-of-Vocabulary” (OOV) words.

  • Character-level: Small vocabulary, but sequences become too long and lose semantic
     meaning.

  • Subword (BPE/WordPiece): The modern standard. It breaks rare words into frequent
     chunks (e.g., ”unhappiness” →”un”, ”happi”, ”ness”).

6.2  Vectorization

  • TF-IDF: Measures how important a word is to a document in a collection.

                                   N
                           TF-IDF(t, d) = TF(t, d) × log
                                                     DF(t)

  • Embeddings: Learning a low-dimensional, dense vector v ∈Rd where the geometry of
     the space reflects semantic similarity (e.g., vking −vman + vwoman ≈vqueen).

7  Summary

Effective data preparation is about choosing the right Mathematical Projection. Whether it
is unfolding a time series into windows or embedding text into a vector space, the goal remains
the same: transforming raw, chaotic observations into a structured format where statistical
patterns become visible to the learning algorithm.

                                         3
