# C3 - Exploratory Data Analysis

Text extracted from `C3 - Exploratory Data Analysis.pdf`. Figures and images are not included.

## Page 1

Fall 2026

EECE 490: Introduction to
Machine Learning

C3 - Exploratory Data Analysis

## Page 2

The need for Exploratory
            Data Analysis

ECE 490: Introduction to ML                                                                                                    2

## Page 3

Amazon’s Gender Biased HR Tool

  In 2014, a team at amazon developed an HR tool to filter out resumes. The goal was to
  insert 100 resumes into the tool and get the top 5 candidates as a result.

 A year later, they realized that the tool was recommending only male candidates. The
  project was later abandoned, causing Amazon to publicly claim that the tool was the reason
  for the low percentage of female employees.

EECE 490: Introduction to ML                                                                                                   3

## Page 4

Amazon’s Gender Biased HR Tool

  What could be the reason for the bias in the HR tool?

EECE 490: Introduction to ML                                                                                                   4

## Page 5

Exploring and Pruning Data

   If the team at Amazon paid more attention to the information and quality within their
  training dataset, they would have noticed a that the Gender Feature should not have
  been included as an input.

EECE 490: Introduction to ML                                                                                                   5

## Page 6

Exploring and Pruning Data

  Understanding all features and dimensions within your data would allow you to make the
  right feature cleaning and selection decisions. If you fed the model bias data, you would
  get biased predictions.

EECE 490: Introduction to ML                                                                                                   6

## Page 7

Garbage in - Garbage out. The first rule of ML

EECE 490: Introduction to ML                                                                                                   7

## Page 8

Where Exploratory Data Analysis Comes in

  Exploratory Data Analysis (EDA) is the process of investigating, visualizing, and
  summarizing a dataset to uncover its underlying structure, identify patterns, detect
  anomalies, and test assumptions—all with the aim of preparing the data for further
  analysis or modeling.

EECE 490: Introduction to ML                                                                                                   8

## Page 9

Understanding Your Data

  There are many dimensions to explore and understand your data before
  cleaning and transforming it for the machine learning model. These
  dimensions include:

  1.  Statistical Analysis:
          a.   Distribution Analysis
         b.   Outlier Detection
  2.  Visualization Analysis
  3.  Dimensionality Exploration

EECE 490: Introduction to ML                                                                                                   9

## Page 10

Statistical Analysis: Definition

  Statistical analysis for tabular data focuses on understanding the dataset's underlying
  numerical characteristics, identifying inconsistencies, and preparing the data for
  pre-processing.

EECE 490: Introduction to ML                                                                                                  10

## Page 11

Statistical Analysis: Distribution Analysis

  Definition: Analyzing the spread and shape of data values to uncover trends, skewness,
  and variability.

 A dataset is always taken as a sample from a population. We need to understand if this
  population is fairly represented.

EECE 490: Introduction to ML                                                                                                         11

## Page 12

Statistical Analysis: Outlier Detection

 An Outlier is a data point that differs significantly from other observations.

EECE 490: Introduction to ML                                                                                                  12

## Page 13

Visualization Analysis: Definition

  Using graphical representations to uncover patterns, trends, and anomalies, making data
  more interpretable and actionable.

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  13

## Page 14

Dimensionality Exploration: Definition

  Dataset Dimensionality:
  defined by the features/samples ratio.

   If number of features >> number of
  samples, data is high-dimensional. Vice
  versa applies

  Exploring dimensionality of datasets to
  understand structure, clustering, and feature
  importance effectively.

EECE 490: Introduction to ML                                                                                                  14

## Page 15

EDA of Tabular Data

ECE 490: Introduction to ML                                                                                                   15

## Page 16

Dataset to Explore: Titanic Dataset

  The goal is to explore and clean the dataset so it can be used for predicting which
  passengers survived the titanic shipwreck.

 How would you approach understanding this dataset?

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  16

## Page 17

Load Dataset

EECE 490: Introduction to ML                                                                                                  17

## Page 18

Overview of Dataset Contents

EECE 490: Introduction to ML                                                                                                  18

## Page 19

Initial Feature Pruning: What makes sense to stay?

 Now that we took a look at our dataset, at first glance, are all features valuable to the
  prediction of the survival?

    Do not contribute
     information, so we can
    remove them from the
      dataset.

EECE 490: Introduction to ML                                                                                                  19

## Page 20

Dropping Useless Features

  Note that we will keep the passenger ID until the end in case it is useful for indexing or
  grouping.

EECE 490: Introduction to ML                                                                                                  20

## Page 21

Tabular Statistical Analysis: Distribution Analysis

  In distribution analysis for tabular data, we need to explore:

   1.  Data size
            a.  Number of features
           b.  Number of data points
   2.  Feature statistics
            a.  Number of missing values
           b.  Summary statistics like mean, median, mode, variance, standard deviation, and percentiles
   3.  Feature Skewness (bias)
            a.   Degree of skewness (positive or negative)
           b.   Data Bias

EECE 490: Introduction to ML                                                                                                  21

## Page 22

Statistical Analysis: Distribution Analysis

EECE 490: Introduction to ML                                                                                                  22

## Page 23

Distribution Analysis: Data Size

  Columns = Features / Rows = Data Points or Data Samples.

EECE 490: Introduction to ML                                                                                                  23

## Page 24

Distribution Analysis: Feature Statistics

   1.  Missing Values: Missing data can significantly impact the performance of machine
       learning algorithms, leading to skewed predictions and compromised insights.

EECE 490: Introduction to ML                                                                                                  24

## Page 25

Handling Missing Values

  There are many approaches to filling missing values (which would skew and confuse the
  model if left unhandled):

   1.  Based on central tendency: Fill missing values with the mean, median, or mode of
       the column.
   2.  Conditional imputation: Use other features to estimate the missing feature. For
       instance, calculate the median age for each Pclass and Sex combination and use that
       for imputation.
   3.  Prediction: Train a predictive model to predict the value of the missing rows in a
        feature.
   4.  Drop: If the feature has too many missing values, then we don’t have enough
       information on the distribution of that feature, and we might as well drop it.

EECE 490: Introduction to ML                                                                                                  25

## Page 26

Handling Missing Values

   1.  Age Missing Values: From intuition, we know that age could be of high influence on
       the chance of survival. The lifeboats could have been prioritized for wealthy women
      and children first. So, we will choose conditional imputation to fill the missing ages.

  Any ideas on what possibilities we can use for the conditions?

EECE 490: Introduction to ML                                                                                                  26

## Page 27

Handling Missing Values

   1.  Age missing values: We will use the median of each sex in each Pclass to fill the
      missing values.

EECE 490: Introduction to ML                                                                                                  27

## Page 28

Handling Missing Values

  2. Cabin: In the cabin number, the first letter of the cabin number indicates which wing the
  cabin was in. We can infer the cabin letter from the Pclass since more expensive tickets
  would have booked more expensive cabins.

 How could we infer the cabin number?

EECE 490: Introduction to ML                                                                                                  28

## Page 29

Handling Missing Values

  2. Cabin: The unique cabin number does not bring us any value in the prediction of the
  likelihood of survival, especially because it creates too many sparse values.

  So, we will keep the first letter of the cabin ID and remove the unique numbers.

EECE 490: Introduction to ML                                                                                                  29

## Page 30

Handling Missing Values

  3. Embarked: The port of embarkation may also be influenced by Pclass as employees on
  the titanic may have on-boarded using a different port than the VIP guests. So, we will
  replace the missing values using the same plan as cabin.

EECE 490: Introduction to ML                                                                                                  30

## Page 31

Handling Missing Values

  Even though, intuitively, the port may have been influenced by the Pclass, the results
  showed that all classes used S port more frequently. Thus, we will use the most frequent
  (or average) port to fill the missing values.

  This hypothesis-testing-results cycle is a crucial step in EDA. Not all decisions will be
  obvious, straightforward, or require 1 iteration.

EECE 490: Introduction to ML                                                                                                  31

## Page 32

Distribution Analysis: Feature Statistics

   2. Summary Statistics 1: Overview of the statistical properties of the features.

              How many data points is
                        this feature populated?

  What is the average value
   of this feature?

On average, how far is each score
from the mean?

What are the 25th, 50th, and 75th
percentiles?

 What is the range of the feature?

 EECE 490: Introduction to ML                                                                                                  32

## Page 33

Numerical Representation of Features

  In the previous slide, we notice that only the continuous features have summary statistics.
  This is because they are represented in a numerical format. To move forward with
  updating our dataset uniformly, we need all features to have a numerical format. We will
  use label encoding to encode categorical features.

EECE 490: Introduction to ML                                                                                                  33

## Page 34

Feature Range: Normalization

  Since machine learning algorithms rely on mathematical equations, the statistical
  properties of each input feature significantly influence the algorithm's training process
  and the formulation of its predictions.

  One of the most influential properties of a feature is its scale or range.

EECE 490: Introduction to ML                                                                                                  34

## Page 35

Feature Range: Normalization

  Feeding high values for some features (for example price of a ticket) vs low values for
  some features (like number of siblings onboarded) will cause the model to associate more
  importance to the higher value features. Thus, we normalize the values of all features to
  be between 0 and 1.

EECE 490: Introduction to ML                                                                                                  35

## Page 36

Distribution Analysis: Feature Statistics

  3. Mode: The mode is the most common number that appears in your set of data. Checking
  the mode allows you to predict or understand any bias that might happen.

EECE 490: Introduction to ML                                                                                                  36

## Page 37

Distribution Analysis: Feature Skewness

EECE 490: Introduction to ML                                                                                                  37

## Page 38

Distribution Analysis: Feature Skewness

EECE 490: Introduction to ML                                                                                                  38

## Page 39

Distribution Analysis: Feature Skewness

  There are two types of skews: positive and negative.

EECE 490: Introduction to ML                                                                                                  39

## Page 40

Distribution Analysis: Feature Skewness

  Some skewness in features is normal (like positive skew for binary categorical features).
  Nonetheless, we need all features to follow a symmetrical distribution.

EECE 490: Introduction to ML                                                                                                  40

## Page 41

Statistical Analysis: Outlier Detection

  Outliers can introduce noise into the data, making it difficult for a machine learning model
  to learn the true underlying patterns. This can lead to reduced accuracy and
  performance.

  There are many ways to detect outliers in the feature. We will take a look at two statistical
  methods to detect outliers:

   1.  Z-score Test
   2.   Interquartile Range (IQR) Method

EECE 490: Introduction to ML                                                                                                  41

## Page 42

Outlier Detection: Z-Score Test

   1- Calculate the z-score of each data point

   2- Data points with |Z| > threshold (rule of thumb: threshold = 3) are considered outliers.

  Why threshold=3?

         In a normal distribution:

             ●  ~68% of the data lies within 1 standard deviation (∣Z∣≤1).
             ●  ~95% of the data lies within 2 standard deviations (∣Z∣≤2).
             ●  ~99.7% of the data lies within 3 standard deviations (∣Z∣≤3).

EECE 490: Introduction to ML                                                                                                  42

## Page 43

Outlier Detection: Z-Score Test

 We will use Fare feature as an example:

EECE 490: Introduction to ML                                                                                                  43

## Page 44

Outlier Detection: Interquartile Range (IQR) Method

  In the IQR method, we consider everything outside the range of

  as an outlier. Where Q1 and Q3 are the 25th and 75th percentiles we saw in the summary
   statistics. And the IQR = Q3 - Q1.

EECE 490: Introduction to ML                                                                                                  44

## Page 45

Removing Outliers

   If the outliers in a certain feature are undesirable (improbable data points that will confuse
  the model, then we need to remove them)

EECE 490: Introduction to ML                                                                                                  45

## Page 46

Visualization Analysis

  Another technique for understanding your data is through charts. You can visualize:

   1.  Distribution of features (categorical and continuous)
   2.  Outliers
   3.  Feature Interactions
   4.  Relationships between features and target output (if exists)

EECE 490: Introduction to ML                                                                                                  46

## Page 47

Visualization Analysis: Distribution of features

  Let’s plot some continuous features at first:

EECE 490: Introduction to ML                                                                                                  47

## Page 48

Visualization Analysis: Distribution of features

  Distribution of categorical variables:

EECE 490: Introduction to ML                                                                                                  48

## Page 49

Visualization Analysis: Outliers

  Boxplots are an easy way to check for outliers in a feature.

EECE 490: Introduction to ML                                                                                                  49

## Page 50

Visualization Analysis: Feature Interactions

  Examining interactions between features to uncover dependencies, associations, and
  higher-dimensional relationships.

EECE 490: Introduction to ML                                                                                                  50

## Page 51

Visualization Analysis: Feature Interactions

  Interactions between features can be visualized using pair plots.

EECE 490: Introduction to ML                                                                                                  51

## Page 52

EECE 490: Introduction to ML                                                                                                  52

## Page 53

Feature Interactions: Correlation of Features

  Feature correlation is a statistical concept that quantifies the linear relationship between
  two or more variables. It can range from -1 to 1, where -1 means a perfect negative
  correlation, 0 means no correlation, and 1 means a perfect positive correlation.

  The linear relationship between features: f1 = m.f2 + c.

     -   If there is a negative correlation m<0
     -   If there is no correlation m=0
     -   If there is a positive correlation m>0

EECE 490: Introduction to ML                                                                                                  53

## Page 54

Feature Interactions: Correlation of Features

   If f1 and f2 have a high correlation (positive or negative), it is advisable to remove one of
  them or combine them to create a new feature f3 that contains both information.

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  54

## Page 55

Feature Interactions: Correlation of Features

  Having no linear correlation does not mean that the relationships don’t have a connection.
  There can exist non-linear relationships within the data. However, we don’t check for
  these relationships in most cases since they add value to the information instead of causing
  redundancy.

EECE 490: Introduction to ML                                                                                                  55

## Page 56

Feature Interactions: Correlation of Features

  Heat maps show the level of linear
  correlation between two features.

   It is unadvisable to have a high
  correlation between two features
  since we would be feeding the
  model repetitive information.

EECE 490: Introduction to ML                                                                                                  56

## Page 57

Visualization Analysis: Effect of Features on Output

EECE 490: Introduction to ML                                                                                                  57

## Page 58

Visualization Analysis: Effect of Features on Output

  To visualize the effect of a continuous variable on the output, we will use a violin plot.

EECE 490: Introduction to ML                                                                                                  58

## Page 59

Visualization Analysis: Effect of Features on Output

  For categorical features, we can use a count plot, which is the same as a bar plot, but fixing
  the y-axes as count or frequency.

EECE 490: Introduction to ML                                                                                                  59

## Page 60

Dimensionality of Features

  Dimensionality refers to the number of features or variables in a dataset.

EECE 490: Introduction to ML                                                                                                  60

## Page 61

Dimensionality of Features: Reduction

   If the number of features is overly large in comparison to the number of data points, we
  need to consider reducing the dimensionality of our dataset.

EECE 490: Introduction to ML                                                                                                  61

## Page 62

Dimensionality of Features: Reduction

  Principal Component Analysis (PCA) is a dimensionality reduction technique that
  computes the ideal number of features based on the level of variance we wish to retain in
  the data.

EECE 490: Introduction to ML                                                                                                  62

## Page 63

Dimensionality of Features: Reduction

 We will use PCA to reduce the 'Age', 'Fare', 'SibSp', 'Parch' in the titanic dataset to 2
  features instead of 4.

EECE 490: Introduction to ML                                                                                                  63

## Page 64

Dimensionality of Features: Reduction

   If the dataset was labeled (supervised learning),
  and the target output is discrete (classification)
  then we can use Linear Discriminant Analysis
  (LDA) for dimensionality reduction which
  works by creating a collection of linear
  separators (for C number of classes, we
  create C-1 separators) for the target class
  using a combination of the features. These
  separators are the new features.

EECE 490: Introduction to ML                                                                                                  64

## Page 65

Dimensionality of Features: Reduction

  Applying LDA on the titanic dataset to get 1 Linear Discriminant.

EECE 490: Introduction to ML                                                                                                  65

## Page 66

Dimensionality of Features: Expansion

  Feature expansion refers to the process of generating new features from the existing
  dataset to capture more information and relationships within the data. In some cases,
  increasing the complexity and dimensionality of the data could allow the model to
  understand the patterns more clearly.

EECE 490: Introduction to ML                                                                                                  66

## Page 67

Dimensionality of Features: Expansion

  Polynomial Features: Generate a new feature matrix consisting of all polynomial
  combinations of the features with degree less than or equal to the specified degree.

  For example, if an input sample is two dimensional and of the form [a, b], the degree-2
  polynomial features are [1, a, b, a^2, ab, b^2].

EECE 490: Introduction to ML                                                                                                  67

## Page 68

Dimensionality of Features: Expansion

  Techniques like one-hot encoding or target encoding can be used to convert categorical
  variables into numerical formats, allowing models to utilize these features effectively.

  For Embarked, suppose the original values are ['C', 'S', 'Q']. After encoding:

     -  Embarked_C and Embarked_S are created.
     -   If both are 0, the observation belongs to the dropped category (Embarked_Q)

EECE 490: Introduction to ML                                                                                                  68

## Page 69

EDA For Text Data

ECE 490: Introduction to ML                                                                                                   69

## Page 70

Text Dataset: SPAM/HAM

  The Spam/Ham Dataset is a classification dataset where we use an email’s content to
  detect if it is Spam (Junk) or Ham (Not Spam).

EECE 490: Introduction to ML                                                                                                  70

## Page 71

Statistical Analysis for Text Data

  Since text data is composed of strings for each row, what are the statistical properties of
  text that we can explore?

  Some text statistics that we can explore in our corpus:

  ●  Word frequency
  ●  Sentence length
  ●  Average word length
  ●  Average number of words

EECE 490: Introduction to ML                                                                                                  71

## Page 72

Statistical Analysis: Summary Statistics

  To help understand the distribution properties and distribution of the dataset, we will add
  character count, word count, and average word length as features in our dataset.

EECE 490: Introduction to ML                                                                                                  72

## Page 73

Statistical Analysis: Summary Statistics

 Now that we have some statistics, we can take a look at the differences between out two
  classes:

EECE 490: Introduction to ML                                                                                                  73

## Page 74

Statistical Analysis: Word Frequency

   It would be useful to take a look at the most frequent words that occur in each class since
  the model would be frequently exposed to these words.

  What do you think the most frequent words would contain?

 Do all words hold the same contribution to the classification?

EECE 490: Introduction to ML                                                                                                  74

## Page 75

Statistical Analysis: Word Frequency

  Stopwords are common words (e.g., "the," "is," "in," "and") that occur frequently in a
  language but usually add little semantic meaning to text analysis or natural language
  processing (NLP) tasks.

  In our case, classification, we can remove stop words for a better understanding of the
  message in each text. In addition, we will also use a word tokenizer to chunk the text into
  individual words before we count their frequency.

EECE 490: Introduction to ML                                                                                                  75

## Page 76

Stop Words: when to remove/keep

EECE 490: Introduction to ML                                                                                                  76

## Page 77

Statistical Analysis: Word Frequency

  In the tables, we have the
  most frequent 15 words
  for each class.

  What can you infer from
  this step?

EECE 490: Introduction to ML                                                                                                  77

## Page 78

Types of NLP Tasks

  The steps to take for statistical analysis of text data heavily depends on the task.

EECE 490: Introduction to ML                                                                                                  78

## Page 79

Visualization Analysis: Word Clouds

  Word clouds are visualizations that display the most frequently occurring words in a text
  dataset, with their size reflecting their frequency or importance.

EECE 490: Introduction to ML                                                                                                  79

## Page 80

Visualization Analysis: Character Distributions

EECE 490: Introduction to ML                                                                                                  80

## Page 81

Visualization Analysis: Word Distributions

EECE 490: Introduction to ML                                                                                                  81

## Page 82

Visualization Analysis: N-grams

  Ngrams are simply contiguous sequences of n words. If the number of words is two, it is
  called bigram. For 3 words it is called a trigram and so on.

  Looking at most frequent n-grams can
  give you a better understanding of the
  context in which the word was used.

EECE 490: Introduction to ML                                                                                                  82

## Page 83

Visualization Analysis: Sentiment Distribution

  Let's analyze the sentiment (positive, negative, or neutral) of each message and visualize
  how sentiment varies across spam and ham messages.

                                   ●   -1.0 represents the most negative
                                                     sentiment

                                   ●  0.0 represents neutral sentiment

                                   ●  +1.0 represents the most positive
                                                     sentiment

EECE 490: Introduction to ML                                                                                                  83

## Page 84

Part of Speech (PoS)

 Part-of-speech tagging (POS tagging or PoS tagging or POST), also called grammatical
 tagging is the process of
 marking up a word in a
  text (corpus) as corresponding
  to a particular part of speech,
 based on both its definition
 and its context.

EECE 490: Introduction to ML                                                                                                  84

## Page 85

POS Tagging

EECE 490: Introduction to ML                                                                                                  85

## Page 86

Visualization Analysis: POS Tagging

  Key Takeaways:

  ●  Spam messages tend to use more
       structured and promotional language,
       focusing on nouns and proper nouns,
       often avoiding conversational pronouns
       or interjections.

  ●  Ham messages are more personal,
       descriptive, and conversational, with
       greater use of pronouns, adjectives, and
        interjections.

EECE 490: Introduction to ML                                                                                                  86

## Page 87

Visualization Analysis: Correlation Analysis

 Key Takeaways

  1.  Message Length and Word Count:These
       features are redundant due to their strong
       correlation.
  2.  Sentiment Score:Since sentiment does not
       correlate strongly with structural features,
          it may provide independent value as a predictor.
  3.  Capitalized Words and Exclamation
      Marks:These features show some degree of
       correlation with message length but may still
      provide useful information.

EECE 490: Introduction to ML                                                                                                  87

## Page 88

Dimensionality Analysis

  Text data, when vectorized, often has thousands (or even millions) of features (e.g., unique
  words, n-grams).

  To solve this problem, we can apply the same dimensionality reduction techniques seen in
  the previous section in addition to removing stop words, low-frequency words, and
  low-correlation words.

EECE 490: Introduction to ML                                                                                                  88

## Page 89

EDA For Time Series

ECE 490: Introduction to ML                                                                                                   89

## Page 90

Time Series: Air Quality Data

  This dataset contains the responses of a gas multisensor device deployed on the field in an
  Italian city. Hourly responses averages are recorded along with gas concentrations
  references from a certified analyzer.

EECE 490: Introduction to ML                                                                                                  90

## Page 91

Air Quality Dataset Features

EECE 490: Introduction to ML                                                                                                  91

## Page 92

Frequency of Recordings

  In this dataset, we have two columns that represent timestamps:

     -  Date: Records Month/Day/Year: 391 different days
     -  Time: Recoding the hour: 24, 15, and 6 hour recordings

                                                                                                                                                                             .

                                                                                                                                                                             .

                                                                                                                                                                             .

                                                                                                                                                                                            .

                                                                                                                                                                                            .

EECE 490: Introduction to ML                                                                                                  92

## Page 93

Visualization Analysis: Decomposition Analysis

  For time series data, we start exploring the data through visualization analysis because the
  pattern of the data dictates the rest of the analysis and pre-processing.

EECE 490: Introduction to ML                                                                                                  93

## Page 94

Decomposition Analysis: Types of Patterns

  Trend: The trend is the long-term movement or direction in the time series. It reflects
  persistent increases or decreases over a long period, ignoring short-term fluctuations.

EECE 490: Introduction to ML                                                                                                  94

## Page 95

Decomposition Analysis: Types of Patterns

  Seasonality: Refers to regular, repeating patterns in the time series over specific intervals
   (e.g., daily, weekly, yearly). It captures cyclical behaviors that recur predictably over time.

EECE 490: Introduction to ML                                                                                                  95

## Page 96

Decomposition Analysis: Types of Patterns

  Residual: Residuals represent the noise or the unexplained variability in the time series
  after removing the trend and seasonality. They are the random, unpredictable components
  of the data.

EECE 490: Introduction to ML                                                                                                  96

## Page 97

Decomposition Analysis: Identify Patterns

   It is a best practice to explore the trends of all features in the dataset. To avoid redundancy,
 we will take the CO(GT) as the feature of choice for the rest of the analysis.

  To identify patterns, we will use different time periods to analyze:

EECE 490: Introduction to ML                                                                                                  97

## Page 98

Decomposition Analysis: Identify Patterns

 For Daily periods, we can tell that:

   -  Original: There is substantial daily
      variation in CO levels throughout the
     measured period from 2004 to 2005.

   -  Trend: There are periods where the
      baseline CO level suddenly drops
      (those sharp downward spikes) before
      returning to normal levels. This might
      indicate temporary changes in local
      conditions or measurement anomalies.

EECE 490: Introduction to ML                                                                                                  98

## Page 99

Decomposition Analysis: Identify Patterns

   -   Seasonality: The flat, uniform pattern suggests
       that CO follows a very regular daily cycle. The
      negative values indicate that CO levels tend to
      decrease during certain parts of the day. This
     makes sense from an air quality perspective, as
    CO emissions often follow human activity
      patterns - higher during peak traffic hours and
     lower during nighttime.

   -   Resid: The scattered points indicate some
     random variation in CO levels that can't be
      explained by daily patterns or long-term trends.
    We see that these residuals are mostly clustered
     around zero with some outliers, suggesting our
      seasonal decomposition has captured the main
      patterns well.

EECE 490: Introduction to ML                                                                                                  99

## Page 100

Decomposition Analysis: Identify Patterns

  For weekly analysis:

     -   Original: Just like in the daily analysis, we
        see the raw CO measurements showing
        regular fluctuations. The pattern of variation
       remains consistent, helping us confirm that the
        data quality is maintained throughout the
         collection period.

     -   Trend: We can observe smoother, longer-term
         variations compared to the daily analysis.
       These fluctuations might be related to broader
       weather patterns or seasonal changes that
         affect CO levels over weeks rather than days.
      The trend line shows several notable dips,
         particularly around late 2004, which could
         indicate periods of improved air quality or
       changes in local emission sources.

EECE 490: Introduction to ML                                                                                                 100

## Page 101

Decomposition Analysis: Identify Patterns

  -   Seasonal: The regular up-and-down pattern
     suggests that CO levels follow a consistent
    weekly rhythm. The peaks and troughs
      likely correspond to weekday versus
    weekend patterns. The pattern repeats very
      consistently, suggesting these weekly cycles
     are quite stable.

  -   Resid: The residuals appear fairly
     well-distributed around zero, though with
    some notable outliers. This suggests that
     while our weekly decomposition captures
     the main patterns well, there are still some
     unexplained variations in CO levels that
     might be worth investigating.

EECE 490: Introduction to ML                                                                                                 101

## Page 102

Decomposition Analysis: Identify Patterns

  For monthly analysis, we notice:

     -   Original: Consistent with what we
      saw in our daily and weekly analyses,
      showing the base measurements over
        the entire period, which validates the
         reliability of the data collection.

     -  Trend: There's a noticeable dip in CO
        levels during the latter part of 2004,
       reaching its lowest point around
       October-November. The levels seem to
       recover and stabilize somewhat in
        early 2005.

EECE 490: Introduction to ML                                                                                                 102

## Page 103

Decomposition Analysis: Identify Patterns

  For monthly analysis, we notice:

     -  Seasonal: The monthly seasonal
        pattern appears more irregular and
       complex. We see more variable
       amplitudes in the seasonal
        fluctuations. The pattern suggests that
    CO levels change significantly month
        to month.

     -  Resid: The residuals appear fairly
       well distributed around zero. There
        are some notable outliers, suggesting
       occasional unusual events affecting
         air quality.

EECE 490: Introduction to ML                                                                                                 103

## Page 104

Decomposition Analysis: Decomposition Models

EECE 490: Introduction to ML                                                                                                 104

## Page 105

Decomposition Analysis: Decomposition Models

  Time series decomposition models break down a time series into several basic components
  that, when combined, recreate the original data. There are two main types of
  decomposition models:

   1.  Additive Decomposition: This model assumes that the components add together to
     make the original series: Y(t) = Trend(t) + Seasonal(t) + Residual(t)
   2.  Multiplicative Decomposition: This model assumes the components multiply
       together: Y(t) = Trend(t) × Seasonal(t) × Residual(t)

EECE 490: Introduction to ML                                                                                                 105

## Page 106

Decomposition Analysis: Decomposition Models

  To Choose a decomposition model, you need to analyze how the different patterns interact:

   1.  Are the seasonal variations relatively constant throughout the series (suggesting
       additive)?
   2.  Do the variations seem to grow or shrink with the overall level (suggesting
       multiplicative)?
   3.  Are there any negative values? (If yes, multiplicative decomposition might not be
       appropriate)

EECE 490: Introduction to ML                                                                                                 106

## Page 107

Decomposition Analysis: Decomposition Models

  Looking at our previous decomposition plots across different time scales (daily, weekly,
  and monthly), we can identify several key characteristics that help us choose between
  additive and multiplicative decomposition:

   1.  We saw that the seasonal variations maintained relatively consistent amplitudes
       throughout the observation period.The fluctuations didn't grow or shrink significantly
       as the overall CO levels changed. This is a strong indicator that an additive model
      would be more appropriate.
   2.  Our data contained negative values, as we could see in the original time series plots.
      Since multiplying by negative seasonal factors would invert the pattern, this favors an
       additive model.

EECE 490: Introduction to ML                                                                                                 107

## Page 108

Decomposition Analysis: Decomposition Models

  3. In our decomposition plots, the residuals appeared to have fairly consistent spread
  around zero, without showing a fan-shaped pattern (where spread increases with the
  level). This consistent variance is another characteristic that supports using an additive
  model.

  4. The seasonal patterns we observed didn't appear to scale up or down with the trend
  level. For example, when the trend showed dips or rises, the magnitude of daily and
  weekly patterns remained stable. This independence between trend and seasonal variation
   is a classic indicator that additive decomposition is more appropriate.

EECE 490: Introduction to ML                                                                                                 108

## Page 109

Decomposition Analysis: Decomposition Models

 Now that we have chosen the additive
  model, we can implement it and extract
  some statistics from our new data
  model.

EECE 490: Introduction to ML                                                                                                 109

## Page 110

Statistical Analysis: Component Statistics

EECE 490: Introduction to ML                                                                                                      110

## Page 111

Statistical Analysis: Calculate Residuals

  The calculate residuals step in time series decomposition involves isolating the
  unpredictable or unexplained part of the data, which remains after removing the trend and
  seasonality components.

EECE 490: Introduction to ML                                                                                                           111

## Page 112

Statistical Analysis: Component Statistics

EECE 490: Introduction to ML                                                                                                      112

## Page 113

Statistical Analysis: Component Statistics

  Putting it all together, this decomposition reveals that:

   1.  The air quality measurements generally stay below the reference point (negative
       trend)
   2.  Regular patterns (seasonal effects) are present but relatively modest compared to both
       the trend and irregular variations
   3.  There are substantial irregular variations that can cause CO levels to spike up or down
       dramatically

EECE 490: Introduction to ML                                                                                                      113

## Page 114

EDA On Image Data

ECE 490: Introduction to ML                                                                                                       114

## Page 115

Image Dataset: COCO Dataset

  The COCO (Common Objects in Context) dataset is a large-scale object detection,
  segmentation, and recognition dataset.

         Recognition                         Object detection
                                                                               Segmentation

EECE 490: Introduction to ML                                                                                                      115

## Page 116

Load COCO Dataset

  For our image dataset, we will use the instances_train2017 annotations, which are object
  detection annotations. This means that they contain a label that tells where the bounding
  boxes exist in our dataset, as well as class that the box relates to.

                                                                      Class

                                                              Bounding Box

EECE 490: Introduction to ML                                                                                                      116

## Page 117

COCO Dataset Images Annotations

 We will select 50 images with their annotations. This resulted in 404 annotations which
  belong to 58 different categories.

  The number of annotations is much higher than the number of images because each
  annotation (bounding box) in the image has its own annotation. In other words, one image
  has multiple annotations and one annotation refers to one image.

EECE 490: Introduction to ML                                                                                                      117

## Page 118

COCO Dataset: Selected Categories

EECE 490: Introduction to ML                                                                                                      118

## Page 119

Statistical Analysis

   1.  Pixel Intensity Analysis
            a.   Pixel Statistics: Compute pixel statistics across the entire dataset or per channel (e.g., RGB).
           b.   Skewness and Kurtosis: Understand asymmetry and peakedness in pixel intensities.
   2.  Image Dimensions and Aspect Ratios
            a.   Image Size Distribution: Evaluate the range of image dimensions.
           b.   Aspect Ratio Distribution: Detect common and outlier aspect ratios.
   3.  Color Composition
            a.   Color Channel Correlations: Identify relationships between RGB channels.
           b.   Color Diversity: Analyze the variety of colors using metrics like Shannon entropy.
   4.   Quality Metrics:
            a.   Sharpness: Evaluate edge gradients to measure sharpness.
           b.   Noise Levels: Quantify noise using metrics like PSNR or SNR.
            c.   Blurriness Detection: Analyze variance of Laplacian to detect blur.

EECE 490: Introduction to ML                                                                                                      119

## Page 120

Statistical Analysis: Pixel Intensity Analysis

  After running Pixel Intensity Analysis on our dataset, we got the following results:

EECE 490: Introduction to ML                                                                                                 120

## Page 121

Statistical Analysis: Pixel Intensity Analysis

   1.  Mean Pixel Values: 120.93

      The average pixel intensity is around the mid-range (0-255 scale), indicating that the
       dataset has balanced brightness and no extreme overexposure or underexposure.

  2.   Standard Deviation (Std): 64.71

    A relatively high (the maximum possible standard deviation occurs when pixel values
       are evenly split between these extremes (0 and 255), which would yield a standard
       deviation of approximately 73.61) standard deviation suggests that the pixel values
       are well-spread across a wide range of intensities, indicating good contrast within the
       images.

EECE 490: Introduction to ML                                                                                                 121

## Page 122

Statistical Analysis: Pixel Intensity Analysis

  3.   Skewness measures the asymmetry of a probability distribution. It indicates whether
  the data is skewed towards the left (negative skew) or right (positive skew) of the mean.
  4.   Kurtosis shows how sharp or flat a graph is and how many extreme values it has. A
  high kurtosis means more extreme values, while a low kurtosis means fewer extreme
  values.

EECE 490: Introduction to ML                                                                                                 122

## Page 123

Statistical Analysis: Pixel Intensity Analysis

   1.  The images in this dataset may have uniform lighting or low contrast, as pixel values are
       concentrated around a central intensity.
   2.  Such datasets could require normalization or contrast enhancement for better model
       performance.

EECE 490: Introduction to ML                                                                                                 123

## Page 124

Statistical Analysis: Pixel Intensity Analysis

 1.  The dataset likely contains images with strong shadows, highlights, or unbalanced brightness.
 2.  Data augmentation techniques like histogram equalization or adaptive brightness adjustments
    may help balance the dataset.

EECE 490: Introduction to ML                                                                                                 124

## Page 125

Statistical Analysis: Pixel Intensity Analysis

   1.  This indicates uneven intensity distribution, often due to complex lighting or varied
      exposure conditions across the dataset.
   2.  Requires careful preprocessing to ensure uniformity, such as channel-wise
       normalization or exposure correction.
   3.   It might also point to a
       diverse dataset, which
      can be advantageous
       for generalization.

EECE 490: Introduction to ML                                                                                                 125

## Page 126

Statistical Analysis: Pixel Intensity Analysis

   1.  Likely represents images with balanced lighting and a wide range of pixel intensities.
   2.  Such distributions are ideal as they indicate good contrast and no overexposure or
       underexposure.
   3.  Preprocessing may still include standard normalization but requires minimal
       correction.

EECE 490: Introduction to ML                                                                                                 126

## Page 127

Statistical Analysis: Pixel Intensity Analysis

  Skewness: 0.121

  The average pixel intensity is around
  the mid-range (0-255 scale),
  indicating that the dataset has
  balanced brightness and no extreme
  overexposure or underexposure.

EECE 490: Introduction to ML                                                                                                 127127

## Page 128

Statistical Analysis: Pixel Intensity Analysis

  Kurtosis: -0.187

 A slightly negative kurtosis indicates a slightly flatter distribution (platykurtic), meaning
  there are fewer extreme
  outliers in pixel intensities
  compared to a normal
  distribution.

EECE 490: Introduction to ML                                                                                                 128128

## Page 129

Statistical Analysis: Pixel Intensity Analysis

  Our dataset falls within the ‘flat and symmetric’ distribution.

EECE 490: Introduction to ML                                                                                                 129

## Page 130

Statistical Analysis: Image Dimensions

  The aspect ratio is calculated as width/height.

  The range indicates a mix of:

   1.   Portrait-oriented images
       (aspect ratio<1)
   2.  Square-like images
       (aspect ratio≈1)
   3.  Landscape-oriented images
       (aspect ratio>1)

EECE 490: Introduction to ML                                                                                                 130

## Page 131

Statistical Analysis: Image Dimensions

 We need to pre-process our images to be of the same size since a machine learning model
  will expect a fixed size as an input.

EECE 490: Introduction to ML                                                                                                 131

## Page 132

Statistical Analysis: Image Dimensions

EECE 490: Introduction to ML                                                                                                 132

## Page 133

Statistical Analysis: Image Dimensions

 We have run into the problem of having annotations with coordinates that no longer match
  their images, so we need to process the annotations as well.

EECE 490: Introduction to ML                                                                                                 133

## Page 134

Statistical Analysis: Color Composition

 We need to check for color channel correlations
  because high correlation means there is significant
  overlap in the intensity variations between channels
   (e.g., bright areas are bright across all channels).
  This redundancy may:

     -  Reduce the effective dimensionality of the data.
     -  Make some features less informative for
       distinguishing patterns.

EECE 490: Introduction to ML                                                                                                 134

## Page 135

Statistical Analysis: Color Composition

  The values represent the correlations between the intensity levels of the Red (R), Green
  (G), and Blue (B) channels across all images in the dataset.

  1.0 on the diagonal indicates that each channel is perfectly correlated with itself (as
  expected).

  High values (close to 1) off the diagonal (e.g., 0.92 between R and G, 0.84 between R and
  B) indicate that there is a strong linear relationship between the channels.

EECE 490: Introduction to ML                                                                                                 135

## Page 136

Statistical Analysis: Color Composition

  High correlation: Suggests that the images have a lot of similar intensity variations
  across the channels.

 R > G > B correlation: The Red and Green channels have the strongest relationship
  (0.92), while the Blue channel is slightly less correlated with the other two. This is typical
  in natural image datasets, where Red and Green tend to dominate due to how humans
  and cameras perceive light.

EECE 490: Introduction to ML                                                                                                 136

## Page 137

Statistical Analysis: Color Composition

  Shannon entropy measures the amount of uncertainty or information contained in the
  intensity values of a color channel. Higher entropy indicates more diverse and complex
  intensity distributions in the channel, while lower entropy implies simpler, less varied
  distributions.

  Our findings suggest that:

  ●  The Green channel contains the most diverse color information or detail in the
       images.
  ●  The Blue channel is slightly less varied, which is common because many natural
       scenes have less variation in blue tones (e.g., skies, water, etc.).

EECE 490: Introduction to ML                                                                                                 137

## Page 138

Statistical Analysis: Color Composition

EECE 490: Introduction to ML                                                                                                 138

## Page 139

Statistical Analysis: Quality Metrics

EECE 490: Introduction to ML                                                                                                 139

## Page 140

Statistical Analysis: Quality Metrics

  Sharpness is a measure of edge gradients or the contrast between adjacent pixels. Higher
  sharpness typically means clearer, more well-defined edges in the images. The sharpness
  value of 121.263 (typically range between 50 and 150) suggests that the dataset images
  generally have well-defined edges.

EECE 490: Introduction to ML                                                                                                 140

## Page 141

Statistical Analysis: Quality Metrics

  Blurriness is often quantified using the variance of the Laplacian, where lower variance
  indicates less texture and sharper images, and higher values indicate more texture and
  detail.The blurriness score of 2972.625 (1000–2500) is relatively high, which implies that
  the dataset contains detailed images with a fair amount of texture.

EECE 490: Introduction to ML                                                                                                 141

## Page 142

Visualization Analysis

   1.   Visualizing Distributions
        a.  Cumulative Distribution Functions (CDFs): Visualize cumulative pixel
              intensities.
   2.   Spatial Features
        a.  Heatmaps: Display average or variance heatmaps for spatial patterns.
        b.  Edge Detection Visualizations: Use Sobel or Canny filters to highlight edges.
   3.  Sample Images
        a.  Representative Samples: Show examples of typical, edge-case, and outlier
           images.
   4.  Data Augmentation Effects
        a.  Augmentation Comparisons: Visualize how transformations (e.g., rotation,
             flipping, cropping) affect images.

EECE 490: Introduction to ML                                                                                                 142

## Page 143

Visualization Analysis: Distributions

  The CDF curves for the green and blue channels are close to each other, while the red
  channel shows noticeable deviation in lower intensities. This could indicate an imbalance
  in the dataset, with red being more dominant in certain parts of the image.

EECE 490: Introduction to ML                                                                                                 143

## Page 144

Visualization Analysis: Heatmaps

   1.  The heatmap represents the average pixel intensity at each spatial location across all
      images in the dataset. Darker areas indicate lower average intensity, while brighter
       areas indicate higher average intensity.
   2.  The heatmap represents the variance of pixel intensities at each spatial location across
         all images.Higher variance indicates greater variability in pixel intensity (e.g., areas
      with changing features or textures), while lower variance suggests more uniformity.

EECE 490: Introduction to ML                                                                                                 144

## Page 145

Visualization Analysis: Edge Detection

  Edge detection visualizations are performed to highlight the boundaries, shapes, and
  textures in images, enabling us to analyze the clarity and structural details of the dataset.
  This helps identify the quality of edges, assess image sharpness, and ensure sufficient
  feature richness for tasks like object detection or segmentation.

EECE 490: Introduction to ML                                                                                                 145

## Page 146

Visualization Analysis: Sample Images

EECE 490: Introduction to ML                                                                                                 146

## Page 147

Visualization Analysis: Augmentation

  Data augmentation is a technique used to artificially expand a dataset by applying
  transformations such as flipping, rotation, scaling, cropping, or color adjustments to the
  existing images.

EECE 490: Introduction to ML                                                                                                 147

## Page 148

Visualization Analysis: Augmentation

EECE 490: Introduction to ML                                                                                                 148

## Page 149

Dimensionality Analysis

   1.  Compression and Feature Space

           Singular Value Decomposition (SVD): Analyze rank and compression of image
            matrices.

  2.   Complexity Estimation

           Fractal Dimension: Measure the complexity of image structures.

EECE 490: Introduction to ML                                                                                                 149

## Page 150

Dimensionality Analysis: SVD

 SVD identifies the "important" components of an image by ranking the singular values (S), which
  represent the amount of variance explained by each singular vector.

  Singular values represent the amount of
  information or variance captured by each
  component of the image.

     -  The image has a lot of redundancy or
       low-rank structure.
     - A significant portion of the image's
       information can be retained using only
        the first few singular values.
     -  The remaining singular values (those close
        to zero) contribute little to the image's
        structure and likely represent noise or minor
         details.

EECE 490: Introduction to ML                                                                                                 150

## Page 151

Exploring Big Data

ECE 490: Introduction to ML                                                                                                  151

## Page 152

What is Big Data?

  Big data refers to the vast volumes of structured and unstructured data that are generated
  every second from various sources.

EECE 490: Introduction to ML                                                                                                 152

## Page 153

Sources of Big Data

EECE 490: Introduction to ML                                                                                                 153

## Page 154

Big Data Use Cases

EECE 490: Introduction to ML                                                                                                 154

## Page 155

Challenges of Big Data

EECE 490: Introduction to ML                                                                                                 155

## Page 156

EDA On Big Data

 EDA for big data shares many core principles
  with EDA for regular-sized datasets, such as
  identifying data distributions, handling
  missing values, detecting outliers, and
  exploring feature relationships. However, the
  key difference lies in the need for scalability.
  With big data, traditional tools and methods
  may falter due to memory constraints, high
  computational demands, and the sheer
  volume of data.

EECE 490: Introduction to ML                                                                                                 156

## Page 157

Thank you

ECE 490: Introduction to ML                                                                                                  157
