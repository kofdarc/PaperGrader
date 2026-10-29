# C6 - Statistical Model Tuning and Testing

Text extracted from `C6 - Statistical Model Tuning and Testing.pdf`. Figures and images are not included.

## Page 1

Fall 2026

EECE 490: Introduction to
Machine Learning

C6 - Statistical Model Tuning and Testing

## Page 2

Where are we in the life cycle now?

                       We are here

EECE 490: Introduction to ML                                                                                                   22

## Page 3

Why do we need to test our model?

EECE 490: Introduction to ML                                                                                                   3

## Page 4

Training Accuracy Vs Testing Accuracy

  Statistical model tuning and testing are critical components in the development of
  predictive models. They ensure that the models not only fit the training data well but also
  generalize effectively to unseen data.

EECE 490: Introduction to ML                                                                                                   44

## Page 5

Importance of Testing

  Testing allows us to assess how well the model
  performs on unseen data, providing a clear
  indication of its predictive power.

                                                     In most cases, training and testing
                                                     accuracies are not similar.
EECE 490: Introduction to ML                                                                                                   55

## Page 6

Finding the right fit

EECE 490: Introduction to ML                                                                                                   66

## Page 7

Finding the right fit

  -  Model is too complex          -  Model is not too complex,      -  Model is too simple
  -   Fits on the training data         and not too simple                                                                                     -  Does not model the
     perfectly                                                                            training data                                           -  Models the training data
  -  Does not generalize well                                   with some error                                                                                     -  Does not generalize well
                                           -  Generalizes well on
                                  unseen dataEECE 490: Introduction to ML                                                                                                   77

## Page 8

Finding the right fit

  Ideally, we want a model with high precision and high accuracy

EECE 490: Introduction to ML                                                                                                   88

## Page 9

Bias ~ Variance Tradeoff

 When a machine learning model learns from data, it tries to find patterns that help it make
  good predictions.
  But it can make two kinds of mistakes:

   1.  Bias → when the model is too simple and can’t learn the real pattern.
         ○   It makes the same kind of mistake every time.
         ○  Example: using a straight line to fit a curve.

   2.  Variance → when the model is too sensitive to the training data.
         ○   It learns even the noise or random details.
         ○   It performs well on training data but badly on new data.

EECE 490: Introduction to ML                                                                                                   99

## Page 10

Bias ~ Variance Tradeoff

  The tradeoff is this:

    ●   If you make your model simpler → bias goes up, variance goes down.
    ●   If you make your model more complex → bias goes down, variance goes up.

  So you must find the sweet spot where total error (bias² + variance) is lowest.

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  1010

## Page 11

Finding the right fit

EECE 490: Introduction to ML                                                                                                         1111

## Page 12

Finding the right fit

EECE 490: Introduction to ML                                                                                                  1212

## Page 13

Finding the right fit

 How can we achieve a model with high precision and high accuracy?

  Step number 1 is:
 What are my model’s validation metrics?

  After training your model, you need to
  test it and evaluate it using appropriate
  metrics to understand where it falls in
  the accuracy-precision tradeoff.

EECE 490: Introduction to ML                                                                                                  1313

## Page 14

Curating the perfect Testing Set

  Previously, we tackled the problem of bias training sets. Testing sets can be biased as well.
  You need to make sure:

     -  The testing set is big enough for the metrics to be accurate
     -  The testing set includes all the possible classes/ranges/feature possibilities

EECE 490: Introduction to ML                                                                                                  1414

## Page 15

Curating the perfect Testing Set

  Whether your dataset is too large and complex or too small, selecting different random
  sub-samples for the testing dataset will yield different evaluation results.

  So, how do we uncover our model’s average performance?

 We can use the K-fold method!

EECE 490: Introduction to ML                                                                                                  1515

## Page 16

Curating the perfect Testing Set

              We split our data into “K” folds. In our example k=5:

                               Initial Dataset

        Test     Train     Train     Train     Train        Test 1 score

       Train    Test     Train    Train    Train        Test 2 score

       Train    Train    Test     Train    Train        Test 3 score        Average
                                                                    Score

       Train    Train    Train    Test     Train        Test 4 score

       Train    Train    Train    Train    Test        Test 5 score

EECE 490: Introduction to ML                                                                                                  1616

## Page 17

Evaluation of Statistical
     Supervised Learning Models

EECE 490: Introduction to ML                                                                                                  17

## Page 18

Classification Evaluation Metrics

EECE 490: Introduction to ML                                                                                                  18

## Page 19

Evaluation of Binary Classifiers

              Infected

         Not infected

EECE 490: Introduction to ML                                                                                                  1919

## Page 20

Evaluation of Binary Classifiers

 At the heart of many metrics is the accuracy.
 For a binary classifier,
  it looks like this:

EECE 490: Introduction to ML                                                                                                  2020

## Page 21

Evaluation of Binary Classifiers

  While accuracy offers a good overview of the model’s performance, we can infer some
  more detailed analysis on the model’s
  performance.

  True positive rate:
  The proportion of actual positives
  that are correctly identified.

 A high TPR means that most of the
  positive cases are detected by the classifier.

EECE 490: Introduction to ML                                                                                                  2121

## Page 22

Evaluation of Binary Classifiers

  False positive rate:
  The proportion of actual negatives that
  are incorrectly classified as positives.

 A low FPR indicates that the classifier is
  good at not misclassifying negatives as
  positives. It represents the rate of
  "false alarms."

EECE 490: Introduction to ML                                                                                                  2222

## Page 23

Evaluation of Binary Classifiers

  False negative rate:
  The proportion of actual positives that
  are incorrectly classified as negatives.

 FNR = 1 - TPR

 A low FNR is crucial when missing a
  positive case is particularly costly
  (for instance, in medical diagnostics).

EECE 490: Introduction to ML                                                                                                  2323

## Page 24

Evaluation of Binary Classifiers

  True Negative rate:
  The proportion of actual negatives that
  are correctly identified.

 A high TNR means that the classifier is
  effective at correctly recognizing negatives.

EECE 490: Introduction to ML                                                                                                  2424

## Page 25

Evaluation of Binary Classifiers

  Precision:
  It measures the proportion of positive
  identifications that were actually correct.

  High precision indicates that the model has a low rate of false positives.

EECE 490: Introduction to ML                                                                                                  2525

## Page 26

Evaluation of Binary Classifiers

  Recall:
  It measures the proportion of actual
  positives that were correctly identified.

  High recall means that most of the positive instances are captured by the model.

EECE 490: Introduction to ML                                                                                                  2626

## Page 27

Evaluation of Binary Classifiers

 F1 Score:
 When you need a balance between precision and recall, especially under uneven class
  distributions.

 A higher F1 score indicates a better balance between the precision and recall of the model.

EECE 490: Introduction to ML                                                                                                  2727

## Page 28

Evaluation of Binary Classifiers

  The ROC curve is a graphical plot that illustrates the diagnostic ability of a binary
  classifier as its discrimination threshold is varied. It plots the True Positive Rate (TPR)
   (i.e., recall) against the False Positive Rate (FPR)

 AUC measures the overall
  performance across all
  classification thresholds.
 An AUC of 0.5 suggests no
  discriminative power
  (equivalent to random guessing),
  while an AUC of 1.0 indicates
  perfect classification.

EECE 490: Introduction to ML                                                                                                  2828

## Page 29

Evaluation of multi-class classification

  Instead of a 2×2 matrix, a multi-class confusion
  matrix is an N×N matrix (where N is the number
  of classes). Each cell Cij represents the number
  of instances of true class i that were predicted as
  class j.

  The diagonal cells show the correct predictions,
  while the off-diagonals indicate the types of
  misclassifications between classes.

  Example using Iris dataset:

EECE 490: Introduction to ML                                                                                                  2929

## Page 30

Evaluation of multi-class classification

  The same metrics discussed above are calculated per class.

  Precision: Measures how many of the instances predicted as class i were actually class i.

EECE 490: Introduction to ML                                                                                                  3030

## Page 31

Evaluation of multi-class classification

  The same metrics discussed above are calculated per class.

  Recall: Evaluates how many of the actual class iii instances were correctly identified.

EECE 490: Introduction to ML                                                                                                  3131

## Page 32

Evaluation of multi-class classification

  Area Under the ROC Curve (AUC) for Multi-Class:

  Though more common in binary settings,
  you can compute AUC for each class using
  a one-vs-rest approach or use macro/micro
  averaging across classes.

  However, interpretation can be more complex
  in a multi-class context.

EECE 490: Introduction to ML                                                                                                  3232

## Page 33

Regression Evaluation
                Metrics

EECE 490: Introduction to ML                                                                                                  33

## Page 34

Evaluation of Regression Metrics

 When evaluating regression models, the goal is to measure how well the predicted
  continuous outcomes match the actual values.

  In regression, the evaluation metrics used can be the same as the error metrics covered in
  the previous chapters:

EECE 490: Introduction to ML                                                                                                  3434

## Page 35

Evaluation of SML Algorithms in
     Section 1 of lab ‘Evaluation of
         Supervised Learning
             Algorithms’

EECE 490: Introduction to ML                                                                                                  35

## Page 36

Evaluation of Unsupervised
         Machine Learning
             Algorithms

EECE 490: Introduction to ML                                                                                                  36

## Page 37

Evaluation of Unsupervised Algorithms

 When evaluating unsupervised learning, the challenge is that there’s typically no “ground
  truth” to compare against.

  Therefore, we use specialized metrics that measure the quality of the discovered structures
  or relationships.

EECE 490: Introduction to ML                                                                                                  3737

## Page 38

Evaluation of clustering

EECE 490: Introduction to ML                                                                                                  38

## Page 39

Clustering Evaluation Metrics

  Clustering evaluation metrics are generally divided into internal and external measures.

EECE 490: Introduction to ML                                                                                                  3939

## Page 40

Clustering Evaluation Metrics - Internal Metrics

  These metrics evaluate the quality of the clusters based solely on the data that was clustered.

  1. Silhouette Score: Measures the degree of separation between clusters.

 How It’s Computed:
  For each data point, compute
  the difference between the
  average distance to points in
  the same cluster (cohesion)
  and the average distance to
  points in the nearest neighboring
  cluster (separation), then
  normalize this difference.

EECE 490: Introduction to ML                                                                                                  40

## Page 41

Clustering Evaluation Metrics - Internal Metrics

  Scores range from -1 to 1. A score near +1 indicates that the data point is well matched to
   its own cluster and poorly matched to neighboring clusters; a score near 0 indicates
  overlapping clusters; and negative values indicate that the point may have been assigned to
  the wrong cluster.

EECE 490: Introduction to ML                                                                                                  4141

## Page 42

Clustering Evaluation Metrics - Internal Metrics

  2. Davies-Bouldin Index (DBI): It is calculated as the average similarity measure of each
  cluster with the cluster most similar to it. In this context, similarity is defined as the ratio
  between inter-cluster and intra-cluster distances. As such, this index ranks well-separated
  clusters with less dispersion as having a better score.

  Interpretation:
  Lower values indicate better
  clustering because clusters are
  compact and distinct from each
  other.

EECE 490: Introduction to ML                                                                                                  4242

## Page 43

Clustering Evaluation Metrics - Internal Metrics

  3. Dunn Index: The ratio between the smallest distance between observations not in the same
  cluster (inter-cluster distance) and the largest intra-cluster distance.

  Interpretation: A higher Dunn index indicates better clustering with well-separated clusters.

EECE 490: Introduction to ML                                                                                                  4343

## Page 44

Clustering Evaluation Metrics - External Metrics

 When true labels or a reference clustering is available,
  external metrics can quantify how well the clustering
  algorithm recovered the known structure.

  1. Adjusted Rand Index (ARI): Similarity between the
  predicted clusters and the true labels, adjusted for
  chance.

  Interpretation:
  Scores range from -1 to 1, with 1 indicating perfect
  agreement.

EECE 490: Introduction to ML                                                                                                  4444

## Page 45

Clustering Evaluation Metrics - External Metrics

  2. Normalized Mutual Information (NMI): The mutual dependence between the true
  labels and the predicted clusters, normalized to range between 0 and 1.

  Interpretation: Higher values indicate better alignment between the clusters and the true
  classes.

EECE 490: Introduction to ML                                                                                                  4545

## Page 46

Evaluation of Market
           Basket Analysis

EECE 490: Introduction to ML                                                                                                  46

## Page 47

MBA Evaluation Metrics

  Market basket analysis focuses on discovering associations and co-occurrences between
  items in transactional data. The evaluation of association rules relies on metrics that assess
  the strength, reliability, and interestingness of the rules.

  In addition to the support, confidence, and lift that were introduced previously, we can also
  calculate the leverage and conviction.

EECE 490: Introduction to ML                                                                                                  4747

## Page 48

Evaluation of UML
            algorithms lab

EECE 490: Introduction to ML                                                                                                  48

## Page 49

Comparing ML Models

EECE 490: Introduction to ML                                                                                                  49

## Page 50

Why not always choose the most powerful one?

 ●   There’s no most powerful model in general.
 ●   It’s all data related:
     ○  Sometimes the most powerful models perform poorly on your data, where some
           simpler ones will do a better job.
     ○  This is why we have to try different settings and see what works best.

EECE 490: Introduction to ML                                                                                                  50

## Page 51

Comparing Apples to Apples

 When comparing 2 models

  ●  You should be using the same dataset
  ●  Models should be trained on the same training set
  ●  Models should be evaluated on the same test set

 Otherwise, it will be an unfair comparison.

EECE 490: Introduction to ML                                                                                                  51

## Page 52

Statistical Hypothesis Tests

●   Start with an initial hypothesis (assumption)

●  Propose an alternative hypothesis
●  Conduct the test
●  To reject or not to reject the initial hypothesis

EECE 490: Introduction to ML                                                                                                  52

## Page 53

Statistical Hypothesis Tests

EECE 490: Introduction to ML                                                                                                  53

## Page 54

Statistical Hypothesis Tests

 ●   In ML, to compare models, we use statistical tests.
 ●  The null hypothesis is that the models perform the same.
 ●  We should have an alternate hypothesis that complements the null one
      (e.g. model A is better than model B).
 ●   If we reject the null hypothesis, we reject it in favor of the alternative hypothesis.

EECE 490: Introduction to ML                                                                                                  54

## Page 55

What is the Null Hypothesis (H₀)

  In statistics (and by extension in ML), the null hypothesis is the idea that nothing special is
  happening.
   It’s a default assumption that there’s no effect, no difference, or no relationship between variables.

  Example: Let’s say you’re testing if a new model performs better than the old one.

    ●  H₀ (null hypothesis): The new model performs the same as the old one (no improvement).
    ●  H₁ (alternative hypothesis): The new model performs better than the old one.

  You start by assuming the null hypothesis is true until you find enough evidence (data) to reject it.

EECE 490: Introduction to ML                                                                                                  5555

## Page 56

Why it matters in ML

  In ML, you often compare models or evaluate features.

  For example:

  ●   Is Model B’s accuracy truly higher than Model A’s, or is it just random noise?
  ●  Does a specific feature really improve prediction, or not?

  Hypothesis testing helps you avoid overclaiming.

  You don’t want to say “the model improved” when, statistically, it might not have.

EECE 490: Introduction to ML                                                                                                  5656

## Page 57

Z-Score test

EECE 490: Introduction to ML                                                                                                  57

## Page 58

What is a Z-score?

  The Z-score tells you how far a data point is from the average, measured in units of
  standard deviation.

EECE 490: Introduction to ML                                                                                                  5858

## Page 59

What is a Z-score?

  Example:

   If your model accuracy is 0.82, the average accuracy of similar models is 0.75, and the
  standard deviation is 0.05:

  That means your result is 1.4 standard deviations above the mean.

EECE 490: Introduction to ML                                                                                                  5959

## Page 60

How Z-score connects to hypothesis testing

  The Z-score helps you decide how unlikely your result is under the null hypothesis.

   If the Z-score is very large (say, greater than 1.96 or less than -1.96), your result is in the
  rare part of the distribution (only 5% of cases).

  That means it’s unlikely to happen
  by chance → you reject the null hypothesis.

  In ML terms: your model’s improvement is
  statistically significant.

EECE 490: Introduction to ML                                                                                                  6060

## Page 61

Testing Difference in Proportion (Z-Score)

 ●  The Z-Score uses the Gaussian Distribution.

EECE 490: Introduction to ML                                                                                                  61

## Page 62

Testing Difference in Proportion (Z-Score)

 We can calculate the Z-value instead of the p-value to know if we should reject H0 or not.

EECE 490: Introduction to ML                                                                                                  62

## Page 63

Testing Difference in Proportion (Z-Score)

 Let’s say we are comparing two models:

                                  Size of the Test Set

  If z falls in the rejection regions, we reject the null
 hypothesis, otherwise, we do not reject the null hypothesis.

 Recall: Null hypothesis is that model 1 and
 model 2 perform the same.

EECE 490: Introduction to ML                                                                                                  63

## Page 64

Testing Difference in Proportion (Z-Score)

EECE 490: Introduction to ML                                                                                                  64

## Page 65

What the p-value means

  The p-value tells you the probability of seeing a result at least as extreme as yours if the
  null hypothesis were true.

  In simple terms: The smaller the p-value, the less likely your result is due to random
  chance.

  Typical thresholds:

  ●  p < 0.05 → statistically significant (you can reject H₀)
  ●  p < 0.01 → very strong evidence against H₀
  ●  p > 0.05 → not significant (could easily happen by chance)

EECE 490: Introduction to ML                                                                                                  6565

## Page 66

McNemar Test

EECE 490: Introduction to ML                                                                                                  66

## Page 67

McNemar Test

 The McNemar Test is applied on a 2x2 confusion matrix

                                                         9959          11

                                                           1           29

EECE 490: Introduction to ML                                                                                                  67

## Page 68

McNemar Test

 ●  The null hypothesis is that both models perform the same.
 ●  We compute the Chi-squared value:

                                                 Chi Squared
                                                        Probability table

 ●  We then compare this p-value to our threshold alpha to see if we reject the null
     hypothesis or not.

EECE 490: Introduction to ML                                                                                                  68

## Page 69

McNemar Test

  Suppose we have the 2 models represented by this confusion matrix.

                                                         9959          11

                                                           1           29

EECE 490: Introduction to ML                                                                                                  69

## Page 70

McNemar Test

 Suppose we have the 2 models represented by this confusion matrix.

 H0: The 2 models perform the same way

 Signiﬁcance Threshold: alpha = 0.05

EECE 490: Introduction to ML                                                                                                  70

## Page 71

McNemar Test

 How to interpret this result?

 ●  This test relies on the value of chi2, which is
     dependent on B and C.
 ●  Model 1 predicted 11 examples correctly that
    model 2 did not.
 ●  Model 2 predicted 1 example correctly that                  9959          11
    model 1 did not.
 ●  This is why it is intuitive to deduce that model 1  is
      better than 2.

                                                           1           29

EECE 490: Introduction to ML                                                                                                  71

## Page 72

McNemar Test

                                                   Do NOT reject H0    Reject H0

EECE 490: Introduction to ML                                                                                                  72

## Page 73

Comparing ML Models lab in
       ‘Evaluation of Supervised
    Learning Algorithms’ Section 2

EECE 490: Introduction to ML                                                                                                  73

## Page 74

Model Tuning

EECE 490: Introduction to ML                                                                                                  74

## Page 75

When do we tune the ML Model

  After you’ve thoroughly tested your ML models, you might realize that the performance is
  sub-optimal, and you would want to increase the accuracy of your model.

  Your model’s shortcoming might be because of the dataset, model configuration, or choice
  of algorithm.

EECE 490: Introduction to ML                                                                                                  7575

## Page 76

Using Data Methods to
     Improve Model Performance

EECE 490: Introduction to ML                                                                                                  76

## Page 77

Improving ML Performance using Data

 If your problem is complex enough, you might need to gather more cases to expose to
 the model.

 ● ML requires data to be able to give accurate models.
 ●   Getting more data can help you solve overﬁtting or even data imbalance.

EECE 490: Introduction to ML                                                                                                  77

## Page 78

Reshufﬂing in case of Data Imbalance

 If you realize that one of the features (or the output feature) of your dataset is
 imbalance, you might consider:
 ●  Oversampling the Minority Class
 ●  Undersampling the Majority Class

                    Majority Class

                                                                   Minority Class

EECE 490: Introduction to ML                                                                                                  78

## Page 79

Reshufﬂing in case of Data Imbalance

 Oversampling the Minority Class:

 ●  We replicate randomly some examples from the minority class to have the
     same number as the majority class.
 ●  We don’t throw away information, but we have the same information
      several times which may lead to overﬁtting.

                        Majority Class                           Minority Class

EECE 490: Introduction to ML                                                                                                  79

## Page 80

Reshufﬂing in case of Data Imbalance

 Undersampling the Majority Class:

 ●  We randomly take from the majority class the same number of examples
      as the minority class.
 ●  This improves runtime of the model, but throws away useful information.

                         Majority Class                           Minority Class

EECE 490: Introduction to ML                                                                                                  80

## Page 81

Creating More Features

 Use existing features to create new ones when necessary

     Initial Dataset

     X1   Y             X1    X2   Y

   Linear Regression          Multi-Linear Regression

EECE 490: Introduction to ML                                                                                                  81

## Page 82

Using Model Design
        Methods to Improve
            Performance

EECE 490: Introduction to ML                                                                                                  82

## Page 83

Model Design

 After ﬁnishing with data preparation, you need to build models that can make good use of
 the data.

EECE 490: Introduction to ML                                                                                                  83

## Page 84

Model Design

 We ﬁrst see that linear models do not make good predictions on our data.

                     Degree 1 polynomials

EECE 490: Introduction to ML                                                                                                  84

## Page 85

Model Design

 We try to go to nonlinear models to get better results.

                     Degree 2 polynomials

EECE 490: Introduction to ML                                                                                                  85

## Page 86

Model Design

  One might try to more complex models like the below, but this may cause OVERFITTING.

                   High degree polynomials

EECE 490: Introduction to ML                                                                                                  86

## Page 87

Parameter vs Hyperparameter

 ●  A Parameter are the coefﬁcients learned through the training process. It’s a
     property of the model (the coefﬁcients that a model learns.)
 ●  A Hyperparameter is a parameter that controls the training process. It’s a
     property of the learning algorithm (e.g. the learning rate.)

 Thus we can try different hyperparameters to test their effect on model performance

EECE 490: Introduction to ML                                                                                                  87

## Page 88

Hyperparameter Tuning

 Instead of having 2 sets training and testing, we add another set for cross validation.
 We use this set to change and evaluate different hyperparameters of our model.

EECE 490: Introduction to ML                                                                                                  88

## Page 89

Hyperparameter Tuning

EECE 490: Introduction to ML                                                                                                  89

## Page 90

Hyperparameter Tuning

EECE 490: Introduction to ML                                                                                                  90

## Page 91

Hyperparameter Tuning

                               ML model 2              ML model 3

                                         Score 2                     Score 3

EECE 490: Introduction to ML                                                                                                  91

## Page 92

Hyperparameter Tuning

                                                      Initial Dataset

                                   Training                                  Validation    Testing

              ML algorithm            ML algorithm           ML algorithm
                Hyperparameters          Hyperparameters          Hyperparameters
                     1                      2                     3

                ML model 1            ML model 2            ML model 3

                         Score 1                      Score 2                     Score 3

                         Pick Model with the Highest Score                ML model 2
                                                                                                            Testing Score

EECE 490: Introduction to ML                                                                                                  92

## Page 93

Hyperparameter Tuning

                                                              Validation
                Training

                                 Degree = 1                      MSE1

                                                   We use this model for
                                 Degree = 2                      MSE2     testing (because it has
                                                                                     the lowest MSE)

                                 Degree = 4                      MSE3

EECE 490: Introduction to ML                                                                                                  93

## Page 94

Hyperparameter Tuning

                                         Testing

                      ML algorithm
                                                   Score 1
                           Hyperparam 1
                       Dataset

                      ML algorithm
                                                   Score 2                       Initial                  Hyperparam 2

                      ML algorithm
                                                   Score 3
                           Hyperparam 3

EECE 490: Introduction to ML                                                                                                  94

## Page 95

Hyperparameter Tuning

                                                                                                    Testing                                         Testing

                      ML algorithm
                                                   Score 1                           Hyperparam 1                         ML algorithm
                       Dataset                                                         Hyperparam 2

                      ML algorithm
                                                   Score 2        ML model 2                       Initial                  Hyperparam 2

                      ML algorithm                                        Predictions
                                                   Score 3
                           Hyperparam 3                                       Test Scores

EECE 490: Introduction to ML                                                                                                  95

## Page 96

Regularization

 ●   In gradient descent, our goal is not only to minimize the errors while building our
     models. We need to make models simpler (reduce their complexity).

 ●  This is why our cost functions should be modiﬁed to take complexity into
     consideration.

EECE 490: Introduction to ML                                                                                                  96

## Page 97

Regularization

 ●  To reach an optimal model that does not overﬁt, we need to add a term to the
     cost function that ensures our model will have optimum complexity.

EECE 490: Introduction to ML                                                                                                  97

## Page 98

Intuition behind Regularization

 ●  The concept remains the same: We want to minimize the cost function.

                                                             High School
                                                                Again !!

                                      ?

          Minimizing the old cost                                   Minimizing the new cost
         function leads to minimize                                   function leads to minimize
              the error only                                      the error and the complexity

EECE 490: Introduction to ML                                                                                                  98

## Page 99

How to measure complexity?

 ●  One of the common things that reﬂect the complexity of a model is the number of
     features (consequently, parameters) that we have.
 ●  As we increase those features, the chance of overﬁtting becomes more important.

 Thus we can either:
   -  Reduce The Number of Features
   -  Keep all the features and apply regularization

EECE 490: Introduction to ML                                                                                                  99

## Page 100

Regularization

 ●  Think of regularization as a way to keep all the features but prevent their importance
    from being large.
 ●  Feature Importance is reﬂected by the values of their coefﬁcients.
 ●  The complexity term to be minimized should thus reﬂect these values.

EECE 490: Introduction to ML                                                                                                 100

## Page 101

Regularization

 Let’s say we need to minimize the effect of the feature x2 by reducing the corresponding
 parameter a2. One good thing to do to modify the cost function is something along the
 following lines:

                                                           Multiply a2 by a large number

              Minimizing the cost would lead to minimizing the value of a2 since it’s multiplied by a
                      large number, and thus we reduce the importance of x2 without removing it!

EECE 490: Introduction to ML                                                                                                 101

## Page 102

Regularization - Ridge (L2)

 ●  Suppose we have a model with p parameters.
 ●  The complexity term is reﬂected by the squared sum of the p parameters multiplied
    by a regularization factor - Lambda.
 ●  The Lambda (Regularization factor) penalizes large parameter values.

EECE 490: Introduction to ML                                                                                                 102

## Page 103

Regularization - Lasso (L1)

 ●  Suppose we have a model with p parameters
 ●  The complexity term is reﬂected by the sum of the absolute value of the p parameters
     multiplied by a regularization factor - Lambda.
 ●  The Lambda (Regularization factor) factor penalizes large parameter values.

EECE 490: Introduction to ML                                                                                                 103

## Page 104

Regularization - Linear Regression

EECE 490: Introduction to ML                                                                                                 104

## Page 105

Regularization - Logistic Regression

EECE 490: Introduction to ML                                                                                                 105

## Page 106

Effect of Regularization

 ●   Let’s say we want to ﬁt a polynomial to some data points.
 ●  The features are x, x2, x3, …, xp , where p is the order of the polynomial.

                                          When regularizing, we
          y                                                   pay less attention to the
                                                                   variation of the data.

                                                                  Regularized
                                                             Not Regularized (Overfit)
                                                            Data Points

                                                             x

EECE 490: Introduction to ML                                                                                                 106

## Page 107

Regularization Factor Effect

    λ = 0:
   ●  The penalty term has no effect.
   ●  The cost function focuses on reducing the error only.

   As λ→∞:
   ●  The impact of the shrinkage penalty grows.
   ●  The model parameters become close to zero.

    Selecting a good value of λ is critical..

EECE 490: Introduction to ML                                                                                                 107

## Page 108

Improving Model Performance
      though Algorithm Choice

EECE 490: Introduction to ML                                                                                                 108

## Page 109

Ensemble Methods

  The ensemble method is a technique that relies on the aggregate prediction of
  several models instead of just one.

                                               Input Data

                                  Ensemble Prediction

EECE 490: Introduction to ML                                                                                                 109

## Page 110

Ensemble Methods

                                  Ensemble Methods

                    Bagging                                       Boosting

EECE 490: Introduction to ML                                                                                                      110

## Page 111

Bagging

                           Sampling n’ examples from the training set (n’<n)
                                                Testing

                                Training (n’ samples)        Training (n’ samples)        Training (n’ samples)
                                                       samples)                     ML algorithm        ML algorithm        ML algorithm                          Dataset    (n
                          Initial                Training
                        ML model 1          ML model 2          ML model 3

EECE 490: Introduction to ML                                                                                                           111

## Page 112

Bagging

 In Bagging, models work in parallel (Separately)

                                                     Input Data

                    Result 1                    Result 2                       Result 3
                                                        Final Result

EECE 490: Introduction to ML                                                                                                      112

## Page 113

Majority Voting

 ●  This is used in classiﬁcation models.
 ●  We choose the class that is predicted the most.

                                     Patient data to know if he/she
                                           suffers from diabetes

                   Result =1          Result =1         Result =0         Result =1

                                  Ensemble Prediction = 1

EECE 490: Introduction to ML                                                                                                      113

## Page 114

Averaging

 ●  This is used in regression models.
 ●  We average the values that we get from each of the models.

                                 Phone Specifications
                                                to predict its price

                    Result = 300 $      Result = 270 $    Result =330 $    Result = 310 $

                                   Ensemble Prediction = 305 $

EECE 490: Introduction to ML                                                                                                      114

## Page 115

Boosting

 In Boosting, the individual models work sequentially - helping and
 correcting each others’ mistakes.

EECE 490: Introduction to ML                                                                                                      115

## Page 116

Boosting

                                      Weighted Training Data           Weighted Training Data          Training Data

                                ML algorithm               ML algorithm      ML algorithm

                                 ML model 2                ML model 3       ML model 1

         Weakness                       Weakness                    Weakness
      (Wrongly classified                   (Wrongly classified                (Wrongly classified
        training examples)                        training examples)                    training examples)

EECE 490: Introduction to ML                                                                                                      116

## Page 117

Boosting

                                                                  Weak models

                                    Aggregate results

                                                                                     Strong model

EECE 490: Introduction to ML                                                                                                      117

## Page 118

Improving ML Models lab in
       ‘Evaluation of Supervised
    Learning Algorithms’ Section 3

EECE 490: Introduction to ML                                                                                                      118

## Page 119

Thank You

EECE 490: Introduction to ML                                                                                                      119
