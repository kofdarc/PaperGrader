# C4 - Supervised Machine Learning Algorithms

Text extracted from `C4 - Supervised Machine Learning Algorithms.pdf`. Figures and images are not included.

## Page 1

Fall 2026

EECE 490: Introduction to
Machine Learning

C4 - Supervised Machine Learning Algorithms

## Page 2

Where are we in the life cycle now?

        We are here

EECE 490: Introduction to ML                                                                                                   2

## Page 3

Supervised Learning

EECE 490: Introduction to ML                                                                                                   3

## Page 4

Recap: Supervised Learning

  The idea of supervised learning is that the learning system is given inputs and told which
  specific outputs should be associated with them. We divide up supervised learning based
  on whether the outputs are drawn from a small finite set or a large finite or continuous
  set.

EECE 490: Introduction to ML                                                                                                   4

## Page 5

Algorithm vs Model

 A model is the outcome of training an algorithm on data; it represents the learned
  patterns, relationships, or predictions based on the training process.

EECE 490: Introduction to ML                                                                                                   5

## Page 6

Algorithm vs Model

EECE 490: Introduction to ML                                                                                                   6

## Page 7

Types of Supervised Machine
        Learning Applications

EECE 490: Introduction to ML                                                                                                   7

## Page 8

Classification vs Regression

EECE 490: Introduction to ML                                                                                                   8

## Page 9

Classification

  Classification is a type of supervised learning where the goal is to predict the categorical
  label of new observations based on past observations.

EECE 490: Introduction to ML                                                                                                   9

## Page 10

Regression

  Regression is another key type of supervised learning that focuses on predicting
  continuous numerical values rather than categorical labels.

EECE 490: Introduction to ML                                                                                                  10

## Page 11

More formal setup

  Training data       i in the form of a set of pairs                    where
  represents an object to be classified, most typically a d-dimensional vector of real and/or
  discrete values, and      is an element of a discrete set of values.
  The   values are sometimes called target values.

 A classification problem is binary or two-class if is drawn from a set of two possible
  values;     otherwise, it is called multi-class.

  The goal in a classification problem is ultimately, given a new input value            ,
  to predict the value of

  Regression is like classification, except that

EECE 490: Introduction to ML                                                                                                         11

## Page 12

Examples of Supervised Machine
        Learning Applications

EECE 490: Introduction to ML                                                                                                  12

## Page 13

Optical Character Recognition (OCR)

  The model is able to identify handwritten characters and classify each image as a
  character. In this case, we are classifying the number digits.

EECE 490: Introduction to ML                                                                                                  13

## Page 14

Email Prioritization

  The model is able to successfully detect which of the arriving emails go to spam and which
  to the primary inbox.

EECE 490: Introduction to ML                                                                                                  14

## Page 15

Language Translation

  The model is able to take in a sequence in one language and output a sequence of the same
  information in a different language.

  Would this be classification or regression?

EECE 490: Introduction to ML                                                                                                  15

## Page 16

Language Translation

  The model is able to take in a sequence in one language and output a sequence of the same
  information in a different language.

  Would this be classification or regression?

  Language translation is a classification problem in because it involves predicting the next
  word (or token) from a predefined vocabulary, which can be seen as a list of possible
  "classes." Each word in the vocabulary is effectively a "class" that the model selects based
  on the input context.

EECE 490: Introduction to ML                                                                                                  16

## Page 17

Linear Regression

EECE 490: Introduction to ML                                                                                                  17

## Page 18

Linear Regression

  Linear regression is a statistical method used to model the relationship between a the
  target variable and a feature variable by a line.

  Based on the training data points, we try to create a line that best models the
  relationships between the input feature and the output feature.

EECE 490: Introduction to ML                                                                                                  18

## Page 19

Applications of Linear Regression

EECE 490: Introduction to ML                                                                                                  19

## Page 20

Linear Regression

  Given that our dataset has one input feature and an output feature, let’s plot our data.

EECE 490: Introduction to ML                                                                                                  20

## Page 21

Linear Regression

 We want to create a line that models the training data points in the lowest error possible.
 We call the modeled relationship: “the best fit line”.

     -  Best fit line
     -  Predicted line

EECE 490: Introduction to ML                                                                                                  21

## Page 22

Linear Regression

                    Data point

                Label

              Predicted value

EECE 490: Introduction to ML Input feature value                                                                         22

## Page 23

Linear Regression

 We want to create a line that will not only model the current data points, but will also
  allow us to predict future outputs with high accuracy.

                         Predicted value

              New input (value not

EECE 490: Introduction to ML                                                                                                  23                    seed in the dataset)

## Page 24

Linear regression

  To get to the best fit line, we will go through multiple iterations of updates.

  What is the model updating (or “learning”)?

   In the case of creating a line, we update the
   slope, and y-intercept.

EECE 490: Introduction to ML                                                                                                  24

## Page 25

Linear Regression - Model

EECE 490: Introduction to ML                                                                                                  25

## Page 26

Linear Regression - 1 feature vs D features

EECE 490: Introduction to ML                                                                                                  26

## Page 27

Linear Regression

                                                Notations may differ from a source to another

EECE 490: Introduction to ML                                                                                                  27

## Page 28

“Learning” of machine learning algorithms

 We call the variables being updated during the training process as “trainable parameters”
  or “weights”. In some cases, we also have a “bias” term as a trainable parameter.

     -  Trainable parameters because they are getting “trained” or updated during the
      learning process.
     -  Weights because they also carry the importance and contribution of each input
       value.
     -  Bias because it helps direct the predictions of the model for higher accuracy.

EECE 490: Introduction to ML                                                                                                  28

## Page 29

How Supervised Machine
      Learning algorithms learn

EECE 490: Introduction to ML                                                                                                  29

## Page 30

Learning flow of SML models

EECE 490: Introduction to ML                                                                                                  30

## Page 31

SML training process

  The training process of supervised machine learning algorithms consists of 4 parts:

    1.   Preparing the training dataset                3.   Loop over data points in the training set
    2.   Initializing the algorithm                    4.   Update the algorithm parameters

EECE 490: Introduction to ML                                                                                                  31

## Page 32

Preparing the training dataset

  The data preparation steps, as covered in the previous chapters, need:

   1. EDA and feature tuning
   2.  Transformation to numerical representation
   3.   Split the dataset for training and testing

EECE 490: Introduction to ML                                                                                                  32

## Page 33

Learn Numpy

EECE 490: Introduction to ML                                                                                                  33

## Page 34

Learn Pandas

EECE 490: Introduction to ML                                                                                                  34

## Page 35

Training Linear Regression

 We mentioned that linear regression has one bias term and one
  weight that needs to be updated using the training loop. Let’s see
  how that happens.

  First, we will use a dataset of randomly created points.

EECE 490: Introduction to ML                                                                                                  35

## Page 36

Training Linear Regression

  Since the dataset is random and does not actually hold any
  information, we don’t need to perform EDA.

 We will only pre-process the data by normalizing it.

EECE 490: Introduction to ML                                                                                                  36

## Page 37

Initializing the algorithm

  Every machine learning algorithm holds its learned patterns and connections within its
  parameters, often referred to as “trainable parameters”.

  These trainable parameters, at the beginning of the training process, are randomly
  initialized to be updated and “learned” during the training process.

EECE 490: Introduction to ML                                                                                                  37

## Page 38

Linear Regression Example

  So, we will choose random initializations for our trainable parameters.

  Note that a0 here corresponds to b and a1 corresponds a for a line equation y = ax + b

EECE 490: Introduction to ML                                                                                                  38

## Page 39

Linear Regression Example

  Let’s visualize initialized line

EECE 490: Introduction to ML                                                                                                  39

## Page 40

Looping over data points             Predicted value

  For every data point, we feed the data points to
  the model so it can make a prediction.

  This prediction would not be accurate, so it                                    Error
  contains some error.

                          Real value

                              Input data point
EECE 490: Introduction to ML                                                                                                  40

## Page 41

Looping over data points             Predicted value

  This error that we got, which is the difference
  between real and predicted values, should guide
  our update of the trainable parameters.
                                                                                         Error
  The goal is to update the trainable
  parameters so that their update results in a
  lower error.

                          Real value

                              Input data point
EECE 490: Introduction to ML                                                                                                  41

## Page 42

Multivariate Linear Regression

EECE 490: Introduction to ML                                                                                                  42

## Page 43

Multivariate Linear Regression

  While we can model the relationship between a feature and the output using a line, we can
  model the relationship between two input features and the output using a plane.

EECE 490: Introduction to ML                                                                                                  43

## Page 44

Multivariate Linear Regression

  Using the same logic, the relationship between three or more features and the output can
  be modeled using a hyperplane.

EECE 490: Introduction to ML                                                                                                  44

## Page 45

Multi-Linear Regression

  Thus, multi-linear regression is modeled by a polynomial. The number of variables in the
  polynomial depends on the number of input features.

                 Bias                    Weights

       Output

                                           Input Features

EECE 490: Introduction to ML                                                                                                  45

## Page 46

Example: House Price Prediction

              Model:

EECE 490: Introduction to ML                                                                                                  46

## Page 47

Error calculation

  For regression tasks, we have multiple options for calculating the error between the real
  and predicted values:

   1.  Mean Bias Error (MBE)
   2.  Mean Squared Error (MSE)
   3.  Mean Absolute Error (MAE)
   4.  Root Mean Squared Error (RMSE)
   5.  Huber Loss
   6.  Mean Logarithmic Error (MLE)
   7. …

 What is the difference between them and which one do I choose??

EECE 490: Introduction to ML                                                                                                  47

## Page 48

Error calculation - Loss function

EECE 490: Introduction to ML                                                                                                  48

## Page 49

Error Calculation - Mean Bias Error

  Measures the average difference between predicted and actual values.
   It indicates the direction of the error.

  Error Function:

  Loss Function:

     -  Positive MBE: Overestimation.
     -  Negative MBE: Underestimation.

  Useful for understanding bias in predictions but not ideal as a standalone metric because it
  doesn't capture the magnitude of errors.

EECE 490: Introduction to ML                                                                                                  49

## Page 50

Linear Regression Example - MBE

  In the linear regression model we initialized earlier, let’s try to get a prediction from the
   first data point in the training set and calculate its MBE.

EECE 490: Introduction to ML                                                                                                  50

## Page 51

Error Calculation - Mean Squared Error

  Measures the average squared differences between predicted and actual values. Squaring
  emphasizes larger errors, making it sensitive to outliers.

  Error Function:

 Loss Function:

  Use this error when you want to penalize large errors more heavily or when outliers are
  meaningful.

EECE 490: Introduction to ML                                                                                                  51

## Page 52

Linear Regression Example - MSE

  Using the MSE, we see a significant difference in the error.

   Both MSE and MBE can guide the update of trainable parameters during model training,
   but they serve different purposes. However MSE is more commonly used to minimize
   overall prediction error, and MBE is used to provide insight into whether the model
   consistently overestimates or underestimates.

EECE 490: Introduction to ML                                                                                                  52

## Page 53

Error Calculation - Mean Absolute Error

  Measures the average of absolute differences between predicted and actual values. It
  treats all errors equally, making it robust to outliers.

  Error Function:

 Loss Function:

  Useful for when you want a simple, interpretable metric that is less sensitive to outliers
  than MSE.

EECE 490: Introduction to ML                                                                                                  53

## Page 54

Linear Regression Example - MAE

  The MAE provides a more robust measure of error by treating all deviations equally,
  without disproportionately penalizing large errors, unlike MSE. This characteristic makes
 MAE less sensitive to outliers and provides a more balanced reflection of typical errors in
  the model.

EECE 490: Introduction to ML                                                                                                  54

## Page 55

Error Calculation - Root Mean Squared Error

  The square root of MSE. It provides the error in the same units as the target variable, making it
  more interpretable than MSE.

  Error Function:

  Loss Function:

  Useful for when you want a metric in the same scale as the target variable, while still penalizing
  large errors more heavily.

  Suppose you're predicting house prices in dollars. RMSE provides an error value (e.g., $5,000)
  that is also in dollars. This tells you that, on average, your model's prediction is about $5,000 off
  from the actual value.

EECE 490: Introduction to ML                                                                                                  55

## Page 56

Linear Regression Example - RMSE

  In this case, we got RMSE and MAE as the same value. This makes sense because we
  calculating the errors for one data point.

  Both are expressed in the same units as the target variable, but RMSE can sometimes
  overemphasize large errors, which might distort the perception of the model's performance.

EECE 490: Introduction to ML                                                                                                  56

## Page 57

Error Calculation - Huber Loss

  Combines the properties of MSE and MAE. It behaves like MSE for small errors and
  switches to MAE for large errors, making it robust to outliers while maintaining sensitivity
  to small errors.

  Error Function:

  Loss Function:

                                                                   You set the threshold (δ)
                                                                                    according to the size of
                                                                                     your dataset

EECE 490: Introduction to ML                                                                                                  57

## Page 58

Linear Regression Example - Huber Loss

  In our case, since the error > delta, then we applied the modified version of MAE as the
  result of the huber loss.

EECE 490: Introduction to ML                                                                                                  58

## Page 59

Error Calculation - MLE

  Measures the error logarithmically, which reduces the impact of large errors. This metric is
  useful when the target values vary over several orders of magnitude.

  Error Function:

  Loss Function:

  Useful for when handling data with widely varying scales or when large errors are
  undesirable but should not dominate the metric.

EECE 490: Introduction to ML                                                                                                  59

## Page 60

Linear Regression Example - MLE

  As you can see MLE tends to be much smaller than other error metrics like MSE, MAE, or
 RMSE. This is because it focuses on relative error rather than outlier impact.

EECE 490: Introduction to ML                                                                                                  60

## Page 61

Regression Error Functions Recap

EECE 490: Introduction to ML                                                                                                  61

## Page 62

Updating Algorithm Trainable Parameters

  Now, the algorithm is initialized, and we made a prediction (or a set of predictions) and
  calculated their error using the chosen loss function.

 We want to utilize this error to perform an update in to the trainable parameters.

  Intuitively, we want to update the trainable parameters in a way that will
 minimize the error

  This process is performed using a family of algorithms called
 optimization functions

EECE 490: Introduction to ML                                                                                                  62

## Page 63

Let’s solve the
         minimization problem

EECE 490: Introduction to ML                                                                                                  63

## Page 64

Optimization Algorithms

  Our goal is to ﬁnd the values of a function’s parameters (coefﬁcients) that minimize a
  cost function as much as possible.

  Let’s visualize the cost function with respect to its parameters. Assume for now we have
  only 2 parameters: w and b

                                                       Desired point: lowest
                                                          value of the error
EECE 490: Introduction to ML                                                                                                  64

## Page 65

Optimization Algorithms

   If we were to plot the cost (or loss) function with respect to the change in value of one
  trainable parameter, we would get a 2D curve.

EECE 490: Introduction to ML                                                                                                  65

## Page 66

Optimization Algorithms

  To get the lowest error, we should get the minimum of the loss (or cost) function.

 How do we get the global minimum of a function?

EECE 490: Introduction to ML                                                                                                  66

## Page 67

Optimization Algorithms

  The global minimum of a function is where the derivative of the function is = 0.

  Thus, we want to move the parameter closer to where the the loss is at its minimum
  through incremental steps which consider the derivative of the loss function.

                                                                      Where the derivative
                                                                                         of the function = 0

EECE 490: Introduction to ML                                                                                                  67

## Page 68

Optimization Algorithms

  However, the cost function actually depends on both w and b, so we need to minimize the
  function along both variables

EECE 490: Introduction to ML                                                                                                  68

## Page 69

How Do We Solve This
           Mathematically?

EECE 490: Introduction to ML                                                                                                  69

## Page 70

Let’s vectorize first

EECE 490: Introduction to ML                                                                                                  70

## Page 71

What is minimization in mathematical terms?

EECE 490: Introduction to ML                                                                                                  71

## Page 72

What is minimization in mathematical terms?

EECE 490: Introduction to ML                                                                                                  72

## Page 73

What is minimization in mathematical terms?

  Note: For the sake of this example, we are using MSE as the cost function.

EECE 490: Introduction to ML                                                                                                  73

## Page 74

What is minimization in mathematical terms?

  Note: For the sake of this example, we are using MSE as the cost function.

EECE 490: Introduction to ML                                                                                                  74

## Page 75

Gradient: vector of parietal derivatives

EECE 490: Introduction to ML                                                                                                  75

## Page 76

Gradient in linear regression

 We apply the gradient descent update rule for each weight in the multivariate linear
  regression model in each iteration.

  Remember that we want to learn:

 We define a cost function for the model, and our aim is to minimize this cost

  Derivative of the cost function:

  Update rule:

EECE 490: Introduction to ML                                                                                                  76

## Page 77

Optimization Algorithms - Gradient Descent

  Gradient Descent (GD) is an iterative process where you start at a coefﬁcient’s initial
  point (x0) and you move step by step until you reach the minimum of the loss function.

    The cost function is defined by J

  The update rule of your position is given by this formula:

EECE 490: Introduction to ML                                                                                                  77

## Page 78

Optimization Algorithms - Gradient Descent

  Let’s dissect the update rule of gradient descent:

  New_value = old_value - learning_rate * derivative_of _cost _function_wrt_param

   1.  New_value: The updated value of the parameter.
   2.  old_value: The previous value of the parameter. In the case of the first update, this is
       the random initialization value of the parameter.
   3.  learning_rate: The rate of update (how fast or slow) we will move towards the
       optimal coefﬁcients/parameters.
   4.  derivative_of _cost _function_wrt_param: The derivative of the cost function used to
        direct the update closer to the global minimum.

EECE 490: Introduction to ML                                                                                                  78

## Page 79

Learning Rate

  The choice of the learning rate affects the size of the steps we are taking to get to the
  minimum.

EECE 490: Introduction to ML                                                                                                  79

## Page 80

Gradient Descent using MSE

  Let’s take MSE as the choice for our loss function and compute its derivative with respect
  to the trainable parameters

EECE 490: Introduction to ML                                                                                                  80

## Page 81

Updating Algorithm Trainable Parameters

  Depending on the size and complexity of our data, we might choose to update our
  parameters:

     -  Every data point
     -  Every batch of data points
     -  After the ingestion of all the training data points

EECE 490: Introduction to ML                                                                                                  81

## Page 82

When do we perform this update?

 We can apply gradient descent:

   1.  After every data point: using Stochastic Gradient Descent
   2.  After every batch of data points: using Batch Gradient Descent
   3.  After all the training data points: using Gradient Descent

EECE 490: Introduction to ML                                                                                                  82

## Page 83

Linear Regression Example

  Going back to our linear regression example, we can now train our algorithm by
  performing the parameter update loop using gradient descent.

EECE 490: Introduction to ML                                                                                                  83

## Page 84

Linear Regression Example

 We can now visualize the initial and final model.

EECE 490: Introduction to ML                                                                                                  84

## Page 85

Lab: Linear Regression and
       Regression Error Metrics

EECE 490: Introduction to ML                                                                                                  85

## Page 86

Classification Algorithms

EECE 490: Introduction to ML                                                                                                  86

## Page 87

Classification

  Classification is a machine learning task in which a model assigns an input to one
  of a set of predefined classes.

EECE 490: Introduction to ML                                                                                                  87

## Page 88

Binary vs Multi-Class Classification

EECE 490: Introduction to ML                                                                                                  88

## Page 89

What would the data look like?

EECE 490: Introduction to ML                                                                                                  89

## Page 90

Binary Linear Classification

EECE 490: Introduction to ML                                                                                                  90

## Page 91

Can We Use Linear Regression for Classification?

EECE 490: Introduction to ML                                                                                                  91

## Page 92

Can We Use Linear Regression for Classification?

EECE 490: Introduction to ML                                                                                                  92

## Page 93

Can We Use Linear Regression for Classification?

EECE 490: Introduction to ML                                                                                                  93

## Page 94

Logistic Regression

EECE 490: Introduction to ML                                                                                                  94

## Page 95

Logistic Regression

  Logistic Regression is a statistical method used for binary classification problems, where
  the outcome variable is categorical with two possible outcomes.

EECE 490: Introduction to ML                                                                                                  95

## Page 96

Logistic Regression

EECE 490: Introduction to ML                                                                                                  96

## Page 97

Why Sigmoid?

EECE 490: Introduction to ML                                                                                                  97

## Page 98

Logistic Regression

EECE 490: Introduction to ML                                                                                                  98

## Page 99

Logistic Regression: Model Expression

EECE 490: Introduction to ML                                                                                                  99

## Page 100

Logistic Regression: Model Expression

EECE 490: Introduction to ML                                                                                                 100

## Page 101

Logistic Regression

          Multi-Linear
         Regression

EECE 490: Introduction to ML                                                                                                 101

## Page 102

What would the line in LR block represent?

 We saw that the sigmoid function is preceded by a linear regression block.
  Instead of modeling the data, the line is used as a classifying boundary.

EECE 490: Introduction to ML                                                                                                 102

## Page 103

Trainable parameters in Logistic Regression

 We know what are the trainable parameters in the (multi) linear regression block
  (coefficients + bias).

 Do we have any trainable parameters in the sigmoid block?

EECE 490: Introduction to ML                                                                                                 103

## Page 104

Trainable parameters in Logistic Regression

  What about the threshold that we use to decide if the output of the sigmoid block maps to
  class A or class B?

  The threshold is pre-set and not changed or “learned” during the training process. This
  means that it is a fixed parameter and not a trainable parameter.
  We call these types of parameters “hyper-parameters”.

EECE 490: Introduction to ML                                                                                                 104

## Page 105

Training Classification
             Algorithms

EECE 490: Introduction to ML                                                                                                 105

## Page 106

Classification Training Lifecycle

  To update the parameters of a classification function, we will have to follow the same
  training steps as before:
   1.  Random initialization of training parameters
   2.  Passing the function through one or multiple training samples
   3.  Calculating the error
   4.  Using gradient descent to update the value of the trainable parameters

  Which part do you think differs between classification and regression?

EECE 490: Introduction to ML                                                                                                 106

## Page 107

Classification Training Lifecycle

  To update the parameters of a classification function, we will have to follow the same
  training steps as before:
   1.  Random initialization of training parameters
   2.  Passing the function through one or multiple training samples
   3.  Calculating the error
   4.  Using gradient descent to update the value of the trainable parameters

 We cannot measure the error in using the same metrics between classification and
  regression.

EECE 490: Introduction to ML                                                                                                 107

## Page 108

Classification Error Metrics- Binary

  Let’s say we have this example where we will predict if a person is male (1) or female (0)
  based on their height

EECE 490: Introduction to ML                                                                                                 108

## Page 109

Classification Error Metrics - Binary

  The output of the logistic regression function will be the output of the sigmoid function.
  This means that it will be a float between 0 and 1.

EECE 490: Introduction to ML                                                                                                 109

## Page 110

Why Not Mean Squared Error?

EECE 490: Introduction to ML                                                                                                      110

## Page 111

Binary Cross Entropy Loss

  The goal of training is to maximize the likelihood that the model assigns to the correct
  labels. Instead of maximizing likelihood directly, we minimize the negative log-likelihood,
  leading to:

EECE 490: Introduction to ML                                                                                                           111

## Page 112

Binary Cross Entropy Loss

EECE 490: Introduction to ML                                                                                                      112

## Page 113

Binary Cross Entropy Loss

  This function penalizes wrong predictions exponentially by taking the log of predicted
  probabilities. Logarithmic scaling ensures that confident wrong predictions are penalized
  much more than weakly wrong predictions.

EECE 490: Introduction to ML                                                                                                      113

## Page 114

Binary Cross Entropy

  The loss function we saw is called Binary Cross Entropy.

Means that it is used to calculate the
error and update binary classification
problems.

                    -   Cross-entropy measures the distance
                                                         Entropy measures the uncertainty or
                 between two probability distributions:
                                                                  unpredictability of a probability                           -   True distribution P (actual labels)
                                                                      distribution. If an event is certain,                           -   Predicted Distribution Q (model’s
                                                            entropy is low                           predictions)
EECE 490: Introduction to ML                                                                                                      114

## Page 115

Binary Cross Entropy

  Imagine we have two models predicting the probability of an image being a "cat".

EECE 490: Introduction to ML                                                                                                      115

## Page 116

Binary Cross Entropy: Loss vs Cost

  As we mentioned before, a loss (or error) is for one data sample while cost if for multiple
  data samples.

EECE 490: Introduction to ML                                                                                                      116

## Page 117

Classification Error Metrics

  So far, with logistic regression, we saw a binary classification model that outputs a value
  between 0 and 1 where:
  ●  Anything below the threshold (0.5) belongs to one class and anything above belongs
       to another.

   What if we have multiple classes?

EECE 490: Introduction to ML                                                                                                      117

## Page 118

Multi-Class Classification

  Multi-class classification models output an array of probabilities instead of one
  probability (likelihood of belonging to class A).

EECE 490: Introduction to ML                                                                                                      118

## Page 119

Classification Error Metrics

  For multi-class classification, we use Categorical Cross Entropy instead of Binary Cross
  Entropy.

                                                                  k is the number of
                                                                                        classes.

                                                                                        Predicted value sample
                                                                                                                                     i belongs to class j

          We sum over all classes for each
                                                   True value sample i              sample since one-hot encoding
                                                     belongs to class j                ensures only the true class
                contributes to the loss.

EECE 490: Introduction to ML                                                                                                      119

## Page 120

Categorical Cross Entropy

EECE 490: Introduction to ML                                                                                                 120

## Page 121

Gradient Descent using BCE and CCE

 We perform the same steps in the gradient descent update where we also derive the cost
  function to insert it in the gradient update rule

EECE 490: Introduction to ML                                                                                                 121

## Page 122

Logistic Regression for MultiClass Classification

  Can we use logistic regression for multiclass classification? Yes.

  To do so, we have two options:
   1.  One vs All algorithm. We train multiple binary logistic regression models, each
       distinguishing one class from all others.
   2.   If we switch the sigmoid function with a softmax function, we can output an array of
       probabilities instead of a singular probability value.

EECE 490: Introduction to ML                                                                                                 122

## Page 123

Training logistic regression
         from scratch in lab
           ‘Regression Lab’

EECE 490: Introduction to ML                                                                                                 123

## Page 124

Naive Bayes

EECE 490: Introduction to ML                                                                                                 124

## Page 125

Naive Bayes

  Naive Bayes is a probability-based algorithm. In logistic regression, which was a
  linear-regression based algorithm that is used to output a probability.

  However, in Naive Bayes, we use a probability function to calculate the probability of a
  data point belonging to a class.

EECE 490: Introduction to ML                                                                                                 125

## Page 126

Probability Recap

  Calculating the probability of an event is to ﬁnd how much likely this event is to happen.

  Probabilities of calibrated dice:

EECE 490: Introduction to ML                                                                                                 126

## Page 127

Probability Recap

  Expectation: Summation of all possible values of a random variable, multiplied by the
  probability of each.

EECE 490: Introduction to ML                                                                                                 127

## Page 128

Probability Recap

  In most cases, the probability is not equally distributed.
 ●  What if we don’t know if the dice is calibrated?
 ●  What if we don’t know if the coin is calibrated?
 ●  Then we don’t know the probabilities, we need to approximate them.

EECE 490: Introduction to ML                                                                                                 128

## Page 129

Naive Bayes

  The Naive bayes algorithm is based on the Bayes Theorem for conditional probability.

  Let’s remember conditional probability:

EECE 490: Introduction to ML                                                                                                 129

## Page 130

Naive Bayes

   The Naive bayes algorithm is based on the Bayes Theorem for conditional probability.

   Let’s remember conditional probability:

The probability of A
happening given that B
already happened
= probability that both A and B
happen divided by probability
that B happens.

 EECE 490: Introduction to ML                                                                                                 130

## Page 131

Naive Bayes

  The Naive bayes algorithm is based on the Bayes Theorem for conditional probability.

  Let’s remember conditional probability:

                                                                   The probability that A and B
                                                                     happen together is the same
                                                                                  regardless of order.

EECE 490: Introduction to ML                                                                                                 131

## Page 132

Naive Bayes

  The Naive bayes algorithm is based on the Bayes Theorem for conditional probability.

  Let’s remember conditional probability:

                                                                                                                                  Probability that both happen
                                                                                               = probability of B given A
                                                                                                                    times probability of A.

EECE 490: Introduction to ML                                                                                                 132

## Page 133

Naive Bayes

  The Naive bayes algorithm is based on the Bayes Theorem for conditional probability.

  Let’s remember conditional probability:

                                                                                    Updated belief about A after seeing B
                                                                              = (how likely B is if A is true × prior belief in A)
                                                                                                    divided by how likely B is overall.

EECE 490: Introduction to ML                                                                                                 133

## Page 134

Naive Bayes

 How does conditional probability apply to prediction problems?

  In our case of classification, we want to calculate the probability of a data point belonging
  to class A, class B, class C… Then, we will use the highest probability to select the class.

EECE 490: Introduction to ML                                                                                                 134

## Page 135

Naive Bayes

  What guides our decision to choosing the class? The information in the features.

EECE 490: Introduction to ML                                                                                                 135

## Page 136

Posterior Probability

EECE 490: Introduction to ML                                                                                                 136

## Page 137

Naive Bayes Training

  Naïve Bayes simplifies training by summarizing data into probability values instead of
  storing all examples.

  During training, it calculates:
  ●  Class priors: P(Ck) – the probability of each class.
  ●  Feature likelihoods: P(X∣Ck) – how often a feature appears for a given class.

  For different data types:
  ●  Categorical data: Counts feature occurrences per class and converts them into
        probabilities.
  ●  Continuous data: Estimates the mean and variance of each feature per class.

EECE 490: Introduction to ML                                                                                                 137

## Page 138

Naive Bayes Prediction

  After calculating class priors and feature
  likelihoods, Naïve Bayes applies Bayes'
  Theorem to determine posterior
  probabilities.

  This approach is computationally efficient
  since training only involves counting and
  probability calculations, without complex
  iterative optimization.

EECE 490: Introduction to ML                                                                                                 138

## Page 139

Naive Bayes Training Summary

  Naïve Bayes training involves three simple steps:
   1.  Count feature occurrences for each class.
   2.  Estimate likelihoods using probability distributions (e.g., Gaussian for continuous
       data, Multinomial for text).
   3.  Apply Bayes' Theorem to calculate posterior probabilities.

EECE 490: Introduction to ML                                                                                                 139

## Page 140

Naive Bayes Example

  To solidify how Naïve Bayes functions, we will consider an
  example with one feature.

  The question we want to answer:
  Kids will play if the weather is sunny?

 How do we start with applying Naive Bayes?

EECE 490: Introduction to ML                                                                                                 140

## Page 141

Naive Bayes Example

  Step 1: Count feature occurrences per class.

EECE 490: Introduction to ML                                                                                                 141

## Page 142

Naive Bayes Example

  Step 2: Calculate the class probabilities and feature likelihoods.

  In order to calculate the likelihood of kids playing with respect to the weather condition,
 we begin by computing the probability of each condition and event.

EECE 490: Introduction to ML                                                                                                 142

## Page 143

Naive Bayes Example

  Step 3: Apply Bayes' Theorem to compute posterior probabilities.
  The model assigns the class with the highest probability

EECE 490: Introduction to ML                                                                                                 143

## Page 144

Naive Bayes Assumptions

 We notice that we calculate the feature likelihoods without taking into consideration more
  than one feature at a time.

  This means that we assume there are no feature correlation or dependencies.

  This assumption may be false for a lot of use cases where there are at least minor
  correlation between the features that should be considered for accurate modeling.

EECE 490: Introduction to ML                                                                                                 144

## Page 145

Applications of Naive Bayes

EECE 490: Introduction to ML                                                                                                 145

## Page 146

Training naive bayes in lab
       ‘Classification Algorithms’

EECE 490: Introduction to ML                                                                                                 146

## Page 147

Algorithms that can be used
         for both regression and
              classification

EECE 490: Introduction to ML                                                                                                 147

## Page 148

K-Nearest Neighbors For
              Classification

EECE 490: Introduction to ML                                                                                                 148

## Page 149

KNNs for Classification

   It classiﬁes a new data instances based on the k most similar training examples.

  Similarity, in this case, is measured in distance.

EECE 490: Introduction to ML                                                                                                 149

## Page 150

KNNs for Classification

 How do KNNs choose which class the new data point belongs to?

           K  Nearest Neighbors

                    We obtain the K number of data points
                          by measuring the distance between the
K is the number of nearest     data point and all the other data points.
 data points that surround
 the new input.             The labels of the K closest data points
                               are used to decide which class the new
                               data point belongs to.

EECE 490: Introduction to ML                                                                                                 150

## Page 151

KNNs for Classification

 K is a hyperparameter that we set before the training process.

 We use a majority voting mechanism to decide the class of the new data sample.

EECE 490: Introduction to ML                                                                                                 151

## Page 152

KNNs for Classification

  What do KNNs learn? What are the trainable parameters? Are we just comparing every
  data point to the data points in out data set?

 KNN is an instance-based learning algorithm, meaning that it does not explicitly learn
  a function or a set of parameters during training. Instead, it memorizes the training
  data and makes predictions by comparing new inputs to stored instances.

  Learning in KNN is essentially data storage and indexing, which enables efficient
  nearest-neighbor searches.

EECE 490: Introduction to ML                                                                                                 152

## Page 153

KNNs for Classification

EECE 490: Introduction to ML                                                                                                 153

## Page 154

Training KNNs for
           classification in lab
       ‘Classification Algorithms’

EECE 490: Introduction to ML                                                                                                 154

## Page 155

KNNs for Regression

EECE 490: Introduction to ML                                                                                                 155

## Page 156

KNNs for Regression

  Instead of using a majority vote to classify a new data point, KNNs for regression averages
  the value of the K nearest neighbors to estimate the value of the new data point.

      New input data point

EECE 490: Introduction to ML                                                                                                 156

## Page 157

KNNs for Regression

 How KNN Regression Works:

   1.  Distance Calculation: For a new data point, the algorithm calculates the distance
      between this point and all points in the training dataset. Common distance metrics
       include Euclidean, Manhattan, and Minkowski distances.
   2.  Identifying Neighbors: The algorithm identifies the K data points in the training set
        that are closest to the new point based on the calculated distances.
   3.  Prediction: The target value for the new data point is predicted by averaging the
        target values of its K nearest neighbors.

EECE 490: Introduction to ML                                                                                                 157

## Page 158

Choice of K (Classification and Regression)

 When K is too small (e.g., K=1 or 2)

   1.  The prediction is based on very few points, meaning small fluctuations in the data can
      have a big impact.
   2.   If there’s noise in the dataset, the model might rely too much on those noisy points,
       leading to inconsistent or unstable predictions.

  Think of it like asking just one or two people for advice—if they have extreme opinions,
  your decision might not be well-balanced.

EECE 490: Introduction to ML                                                                                                 158

## Page 159

Choice of K (Classification and Regression)

 When K is too large (e.g., K=50 or 100)

  ●  The prediction is influenced by many points, including ones that are farther away and
      might not be very similar.
  ●  The model smooths out variations, which can make it less sensitive to specific details
       in the data.
  ●  This is like averaging opinions from a very large group—while you get a general
       sense of the trend, you might lose important local nuances.

EECE 490: Introduction to ML                                                                                                 159

## Page 160

Training KNNs for
          Regression in lab
           ‘Regression Lab’

EECE 490: Introduction to ML                                                                                                 160

## Page 161

Support Vector Machine for
              Classification

EECE 490: Introduction to ML                                                                                                 161

## Page 162

SVMs for classification

  Suppose we have data to be used for binary classification.
  What would you say makes the best linear separator of the two classes?

EECE 490: Introduction to ML                                                                                                 162

## Page 163

SVMs for classification

  The goal of SVM is to curate the most accurate linear separator that will correctly classify
  any new input.

                                           ?

EECE 490: Introduction to ML                                                                                                 163

## Page 164

SVMs for classification

  But what determines the best linear separator?
  In support vector machine, the best linear separator is the line that maximizes the distance
  between it and the closest data points from each class.

                                                                            Max distance between
                                                                                                                   separator and class A

                                                                            Max distance between
                                                                                                                   separator and class B

EECE 490: Introduction to ML                                                                                                 164

## Page 165

SVMs for classification

  The closest data points to the separator are called the support vectors

                                                            Support vectors

EECE 490: Introduction to ML                                                                                                 165

## Page 166

SVMs for classification

  This distance, called the margin, should not only be maximized, but also equidistant
  between the support vectors.

                                                         Margin

EECE 490: Introduction to ML                                                                                                 166

## Page 167

SVM inference

 SVM classifies new data points by inserting the
  feature values in the equation of the line. Then,
  decides the class by checking the position of the
  new data point with respect to the line.

   1.   If w1x1 + w2x2 + b > 0. Then, the point falls
      above the line and it belongs to class A.
   2.  Otherwise, the point falls below the line and
      belongs to class B.

EECE 490: Introduction to ML                                                                                                 167

## Page 168

Higher Dimension SVM for Classification

   If we had three features, the classifier becomes a classifier plane.

EECE 490: Introduction to ML                                                                                                 168

## Page 169

Types of Margins in SVMs

  Data is not perfect. Some data points may lie within the margin. Thus, we have two types
  of margins:

EECE 490: Introduction to ML                                                                                                 169

## Page 170

SVM Hard Margin

  Hard Margin conditions:

     ●  The data should be linearly separable
     ●  We select two parallel hyperplanes separating the two classes of data
     ●  The hyperplanes are chosen so that the distance between them is as large as
            possible

EECE 490: Introduction to ML                                                                                                 170

## Page 171

SVM Soft Margin

  Soft Margin conditions:

     ●  The data is not linearly separable
     ●  We allow for errors in classiﬁcation
     ●  Finding the maximal margin means maximizing the margin between the data
            points and the hyperplane

EECE 490: Introduction to ML                                                                                                 171

## Page 172

SVM Error Function

  In the SVM training process, we we need to
  penalize two scenarios:
   1.  Wrongly classified data points
   2.  Data points that are correctly classified but
         fall within the margin

EECE 490: Introduction to ML                                                                                                 172

## Page 173

SVM Error Function

  Thus, we use a new loss function called Hinge Loss which considers the two penalties that
 we want.

EECE 490: Introduction to ML                                                                                                 173

## Page 174

SVM Error Function

EECE 490: Introduction to ML                                                                                                 174

## Page 175

SVM Error Function

EECE 490: Introduction to ML                                                                                                 175

## Page 176

SVM for Classification

  What if our dataset is not linearly separable?

EECE 490: Introduction to ML                                                                                                 176

## Page 177

SVM for Classification

  To solve this issue, we can increase the dimensionality of our dataset by adding a new
  feature. This would allow us to to use a linear separator. This solution is called the “kernel
  trick”.

EECE 490: Introduction to ML                                                                                                 177

## Page 178

SVM for Classification

  The kernel trick works by creating a new feature that is the function of the available
  features.
  Given feature X and feature Y, we add a new feature Z where Z = X2 + Y2

EECE 490: Introduction to ML                                                                                                 178

## Page 179

SVM for Classification

  However, after training, we don’t want to keep calculating a new feature for every input.
  Thus, we need to map the input back to the lower dimensional space.

                                    Best Separating Hyperplane Equation:
                     Z = constant = X2 +Y2 <=> Equation of a circle in 2D space

EECE 490: Introduction to ML                                                                                                 179

## Page 180

SVM for Classification

EECE 490: Introduction to ML                                                                                                 180

## Page 181

SVM for Classification

EECE 490: Introduction to ML                                                                                                 181

## Page 182

Training SVM in lab
           ‘Classification Lab’

EECE 490: Introduction to ML                                                                                                 182

## Page 183

Training SVM Regressor in
          lab ‘Regression Lab’

EECE 490: Introduction to ML                                                                                                 183

## Page 184

Decision Trees

EECE 490: Introduction to ML                                                                                                 184

## Page 185

Decision Trees

 Consider that you have a 2-hour break between classes, and you’re looking for a place to eat.

 What steps would you take to eliminate potential
  restaurants and eventually choose the best option?                      Is it close
                                                                    by?
                                           Yes            No

                                           Does it include a
                                                                                           Eliminated
                                                     student discount?
                               Yes                                          No

                                                    Is it crowded?             Eliminated

                      Yes                                     No

                        Chosen                      Eliminated

EECE 490: Introduction to ML                                                                                                 185

## Page 186

Decision Trees

  Decision trees work in a similar manner where the algorithm tries to find the best set of
  rules that allows us to get to the final result.

   It can be used to solve classification or regression problems

EECE 490: Introduction to ML                                                                                                 186

## Page 187

Decision Trees

  Classification example:

EECE 490: Introduction to ML                                                                                                 187

## Page 188

Decision Trees

  Regression Example:

EECE 490: Introduction to ML                                                                                                 188

## Page 189

Decision Trees

  There are three types of nodes in a decision trees:
 ●  Root Node
 ●  Internal/Split Nodes
 ●  Decision/Leaf Nodes

EECE 490: Introduction to ML                                                                                                 189

## Page 190

Decision Trees

  Each decision node splits based on a feature.

EECE 490: Introduction to ML                                                                                                 190

## Page 191

Decision Trees

 How does the algorithm choose which feature should be used at each position?

  Each decision split should tell us something more about the branches we are heading
  towards.

  For example, if we are trying to classify whether someone will pass or fail an academic
  year. Should we look at the gender or passed_math feature?

EECE 490: Introduction to ML                                                                                                 191

## Page 192

Decision Trees: Discrete Features

  Let’s test this theory.

           Gender                                                                              Passed      Passed
                                                                                         Index       Gender
                                                                                                        Math

      M         F                                                 e1       M           1           1

                                                                               e2          F           1           0

   (e1, e3) → +      (e2, e4) → -                                         e3       M           1           1
    (e5, e7) → -      (e6, e8) → +
                                                                               e4          F           0           0

                             Passed Math
                                                                               e5       M           0           0

                          Yes           No                  e6          F           1           1

                                                                               e7       M           0           0
                      (e1, e3, e6, e8) → +      NONE → +
                                                                               e8          F           1           1
                            (e2) → -             (e4, e5, e7) → -
EECE 490: Introduction to ML                                                                                                 192

## Page 193

Decision Trees: Discrete Features

  Since the ‘passed math’ gives us more information towards reaching our final decision,
  then it is the better choice for the decision split.

                                                                                                      Passed      Passed
                                                                                         Index       Gender
                                                                                                        Math
          Gender
                                                                               e1       M           1           1

                                                                               e2          F           1           0
     M         F

                                                                               e3       M           1           1

  (e1, e3) → +      (e2, e4) → -                                           e4          F           0           0
  (e5, e7) → -      (e6, e8) → +   Passed Math                                                                               e5       M           0           0

                          Yes           No                  e6          F           1           1

                                                                               e7       M           0           0
                      (e1, e3, e6, e8) → +      NONE → +
                                                                               e8          F           1           1
                            (e2) → -             (e4, e5, e7) → -
EECE 490: Introduction to ML                                                                                                 193

## Page 194

Decision Trees: Continuous Features

EECE 490: Introduction to ML                                                                                                 194

## Page 195

Decision Trees: Continuous Features

EECE 490: Introduction to ML                                                                                                 195

## Page 196

Decision Trees: Continuous Features

EECE 490: Introduction to ML                                                                                                 196

## Page 197

Decision Trees: Continuous Features

EECE 490: Introduction to ML                                                                                                 197

## Page 198

Information Gain

 How do we measure the amount of information that is inside a feature?

 We can use probability to help us. If someone told you information that is common
  knowledge, you would not gain any information from it.

  For example: If someone said “It’s very cold” during winter, you would not bat an eye.
   If someone said “It’s very cold” during august, you would be shocked and might tell the
  people around you about what they said.

EECE 490: Introduction to ML                                                                                                 198

## Page 199

Information Gain

  Information gain is one way to measure the amount of information in a feature. The higher the
  information gain, the higher the amount of information we have.

  Thus, we calculate the information gain for every feature, and choose the one with the highest IG
  to use for splitting.

  Information gain is based on entropy, which measure uncertainty.

  Entropy is just a way to measure how uncertain or unpredictable something is.

  Think of it like this:
     -   If something is very predictable → entropy is low.
     -   If something is very random → entropy is high.

EECE 490: Introduction to ML                                                                                                 199

## Page 200

Entropy Example

  Case 1: Fair coin
     -  Heads = 50%
     -   Tails = 50%
  You really do not know what will happen.
  This has high entropy.

  Case 2: Biased coin
     -  Heads = 99%
     -   Tails = 1%
  You can almost guess the outcome every time.
  This has low entropy.

EECE 490: Introduction to ML                                                                                                 200

## Page 201

What is entropy

  The entropy of a discrete random variable is a number that quantifies the uncertainty
  inherent in its possible outcomes.

 Entropy                                                                         Pi is the probability of
                                                                         randomly selecting an
                                                                        example in class i

EECE 490: Introduction to ML                                                                                                 201

## Page 202

Entropy through an example

EECE 490: Introduction to ML                                                                                                 202

## Page 203

Entropy through an example

EECE 490: Introduction to ML                                                                                                 203

## Page 204

Entropy through an example

  For example, if we have three classes, we can calculate their entropy as follows:

EECE 490: Introduction to ML                                                                                                 204

## Page 205

Information Gain

 Now that we have the measure of uncertainty, we can calculate the information gain:

                                                                     Number of instances
                                                                             where the value of feature
                                                    A is v (for example in the
                                                                                   gender feature, the v
                                                                                       value could be male)

      Set of instances       Feature

                                      Gain = uncertainty before − uncertainty after

                                              - If splitting reduces uncertainty a lot → gain is large.
EECE 490: Introduction to ML                                                                                                 205
                                              - If splitting does not help much → gain is small.

## Page 206

Training a Decision Tree

  Let’s take a step back and list out the training process:
   1.  We start at the root node, considering the entire training set.
   2.  Calculate information gain for all features, and choose the one with the highest
       information gain as the root node.
   3.  Recursively construct each subtree using the subset of the training set that remained
     down this path
   4.  Make sure that a feature is not repeated in one path.

EECE 490: Introduction to ML                                                                                                 206

## Page 207

Decision Trees

  Another method of calculating the amount of information in a given feature is by
  measuring its Gini Index.

  Unlike information gain, the gini index measures the amount of certainty in a piece of
  information. Thus, the lower the gini index, the higher the amount of information.

EECE 490: Introduction to ML                                                                                                 207

## Page 208

Decision Trees

EECE 490: Introduction to ML                                                                                                 208

## Page 209

Decision Trees

EECE 490: Introduction to ML                                                                                                 209

## Page 210

Decision Trees

EECE 490: Introduction to ML                                                                                                 210

## Page 211

Decision Forests

EECE 490: Introduction to ML                                                                                                      211

## Page 212

Decision Forests

  Decision trees are biased based on data splits because the splitting criteria (such as
  information gain) often favor features with many unique values or skewed distributions,
  which can lead to an imbalanced representation of feature importance.

  To solve this issue, we create multiple decision trees and use a majority vote.

EECE 490: Introduction to ML                                                                                                 212

## Page 213

Decision Forests

EECE 490: Introduction to ML                                                                                                 213

## Page 214

Training Decision Trees in
           lab ‘Classification
             Algorithms’

EECE 490: Introduction to ML                                                                                                 214

## Page 215

Thank you

EECE 490: Introduction to ML                                                                                                 215
