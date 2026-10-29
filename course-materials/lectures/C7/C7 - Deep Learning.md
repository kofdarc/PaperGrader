# C7 - Deep Learning

Text extracted from `C7 - Deep Learning.pdf`. Figures and images are not included.

## Page 1

Fall 2026

EECE 490: Introduction to
Machine Learning

C7 - Deep Learning

## Page 2

What is Deep Learning?

ECE 490: Introduction to ML                                                                                                    2

## Page 3

What is Deep Learning?

 Deep Learning is the subset of where is the algorithms used
  are called ‘Neural Networks’

  Artificial Intelligence: A science devoted to making
  machines think and act like humans.

 Machine Learning: Focuses on enabling computers
  to perform tasks without explicit programming.

 Deep Learning:
 A subset of machine learning based on artificial
  neural networks.

EECE 490: Introduction to ML                                                                                                   33

## Page 4

What are Neural Networks?

ECE 490: Introduction to ML                                                                                                    4

## Page 5

Inspired by the brain

  Our brain has lots of neurons connected together and the strength of the connections
  between neurons represents long term knowledge.

EECE 490: Introduction to ML                                                                                                   55

## Page 6

Brain analogy

 -   Dendrite: It receives signals from other neurons.
 -  Soma (cell body): It sums all the incoming signals to generate input.
 -  Axon: When the sum reaches a threshold value, neuron fires and the signal travels down the axon to the
    other neurons.
 -  Synapses (Axone Terminal):The point of interconnection of one neuron with other neurons. The amount of
     signal transmitted depend upon the strength (synaptic weights) of the connections.

EECE 490: Introduction to ML                                                                                                   66

## Page 7

Neural networks

  ●  Origins: Algorithms that try to mimic the brain.
  ●  Used in the 1980’s and early 1990’s.
  ●   Fell out of favor in the late 1990’s.
  ●  Regained popularity from around 2005.

EECE 490: Introduction to ML                                                                                                   77

## Page 8

From Real to Artificial Neuron

              Biological neuron                   Simplified mathematical model
                                                              of a neuron

EECE 490: Introduction to ML                                                                                                   88

## Page 9

Basic Artificial Neuron

                                 Neuron Bias

                                                     Neuron
                                                              Activation
                  x1         θ1                            function
                 x2       θ 2                                 Neuron output y
                                       .             ∑                                       .                                    Pre-     f
                                                      Activation
                  xn       θ                                   n                 Neuron
                                                                    f(x)
                                                      Weighted
                   Input      weight          sum
                   vector x     vector w

EECE 490: Introduction to ML                                                                                                   99

## Page 10

Basic Neuron

  ●  For a given artificial neuron k, let there be m + 1 inputs with signals
      and weights                                 . Usually, the x0 input is assigned the value +1,
      which makes it a bias input with wk0 = bk . This leaves only m actual inputs to the
       neuron: from x1 to xm.

  ●  The output of the kth neuron is:

EECE 490: Introduction to ML                                                                                                  1010

## Page 11

Why Now?

  ●  Simplified Neurons: Despite their simplicity, these models allow us to build
      powerful deep learning algorithms
  ●  Biological vs. Engineering:
       ○   Origins of neural networks
            were biologically inspired
       ○  Modern deep learning research
             has shifted focus from biology
               to engineering principles for
               effectiveness

  ●  The Shift in Research Focus:
       ○   Past: Heavy reliance on biological motivation
       ○   Present: Emphasis on engineering solutions to enhance algorithm performance

EECE 490: Introduction to ML                                                                                                         1111

## Page 12

Why Now?

EECE 490: Introduction to ML                                                                                                  1212

## Page 13

Introduction to Deep Learning

ECE 490: Introduction to ML                                                                                                   1313

## Page 14

Machine Learning

  Machine Learning is a type of Artificial Intelligence that provides computers with the
  ability to learn without being explicitly programmed.

EECE 490: Introduction to ML                                                                                                  1414

## Page 15

Deep Learning

  ●  Part of the machine learning field
  ●  Exceptionally effective at identifying and learning patterns.
  ●   Utilizes learning algorithms that derive meaning out of data by using a hierarchy of
       multiple layers that mimic the neural networks of our brain.

EECE 490: Introduction to ML                                                                                                  1515

## Page 16

Deep Learning vs Machine Learning

EECE 490: Introduction to ML                                                                                                  1616

## Page 17

Applications of Deep Learning

EECE 490: Introduction to ML                                                                                                  1717

## Page 18

Optical Character Recognition

EECE 490: Introduction to ML                                                                                                  1818

## Page 19

Face Recognition

EECE 490: Introduction to ML                                                                                                  1919

## Page 20

Large Language Models

EECE 490: Introduction to ML                                                                                                  2020

## Page 21

The Artificial Neuron

ECE 490: Introduction to ML                                                                                                   2121

## Page 22

Structure of an Artificial Neuron

  The inside of an artificial neuron has 2 fundamental parts:

  ●  The first part computes the weighted sum of the inputs (the net output)
  ●  The second part receives the weighted sum and gives the final output

                                       b

                           x1
                             w1

                                                               Output
                           w2         Weighted      Activation
                           x2
                          Sum        Function f
                            w3

                           x3

EECE 490: Introduction to ML                                                                                                  2222

## Page 23

Intuition

       x1                                       x1

                                   x2                                       x2

EECE 490: Introduction to ML                                                                                                  23

## Page 24

Activation Functions

ECE 490: Introduction to ML                                                                                                   2424

## Page 25

Activation Function

  The activation function converts the weighted sum of inputs into the neuron's output,
  playing a crucial role in both the learning process and the convergence of the neural
  network.

                                       b

                           x1
                             w1

                                                               Output
                           w2         Weighted      Activation
                           x2
                          Sum        Function f
                            w3

                           x3

EECE 490: Introduction to ML                                                                                                  2525

## Page 26

Binary Step

EECE 490: Introduction to ML                                                                                                  2626

## Page 27

Sigmoid Activation Function

EECE 490: Introduction to ML                                                                                                  2727

## Page 28

Tanh Activation Function

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  2828

## Page 29

Rectified Linear Unit (ReLu)

EECE 490: Introduction to ML                                                                                                  2929

## Page 30

Softmax

EECE 490: Introduction to ML                                                                                                  3030

## Page 31

When do we use each activation function?

EECE 490: Introduction to ML                                                                                                  3131

## Page 32

From Perceptron to Neural Network

ECE 490: Introduction to ML                                                                                                   3232

## Page 33

The Perceptron

  ●  Single-output neuron
  ●  Binary step activation function
  ●  Used to classify between linearly separable classes

                                          1

                        x1
                                          Bias: b
                             w1

                        x2                            w2
                                                  Output
                            w3              Inputs
                        x3
                          wn                          ...
                           Weighted      Activation
                      Sum         Function
                        xn
                                                                      Parameters to learn
EECE 490: Introduction to ML                                                                                                  3333

## Page 34

The Single Hidden Layer Network

  ●  We have one layer, called ‘hidden’, between the input and the output layers.

                                                                            -  Computes the weighted sum of the inputs.
                                                                            -  Passes sum to an activation function to obtain
                                                          output to be passed as input to next layer.

               Inputs

                                                                               -  Computes the weighted sum of the outputs
                                                                   of the previous layer.
                                                                               -  Passes sum to an activation function to
                                                              obtain the final output.

EECE 490: Introduction to ML                                                                                                  3434

## Page 35

Deep Neural Networks

                     Input Units              Hidden Units               Output Units

EECE 490: Introduction to ML                                                                                                  3535

## Page 36

Neural Network Hyperparameters

ECE 490: Introduction to ML                                                                                                   3636

## Page 37

Deeper or Wider Networks?

EECE 490: Introduction to ML                                                                                                  3737

## Page 38

Type of activation Function

  ●  There’s no Rule of Thumb.
  ●  People tend to use ReLU in their hidden layers.
  ●  The output layer activation should be consistent with the type of problem.
  ●  The step function is not much used because it contains a discontinuity at 0 that leads
       to problems in derivatives computed during learning phase.

                            ReLU   ReLU   ReLU   Sigmoid
EECE 490: Introduction to ML                                                                                                  3838

## Page 39

Learning Rate

  Choosing the right learning rate is an essential step for reaching convergence.

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  3939

## Page 40

Batch Size

  The amount of data you feed to the network before performing an update in the weights.

                                 Data
                                                                  Training                                Subset
                         All

                                 Batch Size

                      Training Data Size

EECE 490: Introduction to ML                                                                                                  4040

## Page 41

Number of Epochs

  The number of times we feed ALL the training set examples to our network.

                     Data

                                                                        Cost Computation                                          Training
                All

                                                                         Weights Update

EECE 490: Introduction to ML                                                                                                  4141

## Page 42

Neural Network Parameters

ECE 490: Introduction to ML                                                                                                   4242

## Page 43

Network Structure

  In the general case we took, a neural network will consist of:

  ●  Input Layer (of n neurons)
  ●  Hidden Layers
  ●  Output layer (of 1 neuron)
                                                   Hidden Layers

                                       Input Layer

                                                                          Output Layer

                    n = 2
                        features

EECE 490: Introduction to ML                                                                                                  4343

## Page 44

Weights

 A weight          is defined by 3 characteristics:

  ●    l: Layer index (destination layer)
  ●    i: Index of the neuron in layer l (destination neuron)
  ●    j: Index of the neuron in layer l-1 (source neuron)

                                                        Layer 0   Layer 1   Layer 2   Layer 3
     Source Layer                 Destination Layer

                                                               0
                                                     0                 0                     Weight
        Source                                  Destination
                                                Neuron                        1                 0        neuron
                                                     1                 1
                                                               2

EECE 490: Introduction to ML                                                                                                  4444

## Page 45

Weights Initialization

 ●We usually initialize weights with random values.
 ●Each Layer l will be represented by a weight matrix of dimensions (no. neurons in
     layer l, no. neurons in layer l-1)

                                                        Layer 0   Layer 1   Layer 2   Layer 3

                                                               0
                                                     0                 0

                                                               1                 0

                                                     1                 1
                                                               2

EECE 490: Introduction to ML                                                                                                  4545

## Page 46

Bias

  ● A bias is a characteristic of one neuron.
  ●  We represent a bias by    where:
      ○    i is the index of the given neuron
      ○    l is the index of the given layer

                                                     Layer 0   Layer 1   Layer 2   Layer 3

                                                           0
                                                  0                 0

                                                           1                 0

                                                  1                 1
                                                           2

EECE 490: Introduction to ML                                                                                                  4646

## Page 47

Bias Initialization

  ●  Biases are initialized with random values, similar to our weights.
  ●  Each layer l will be represented by a bias vector of size

       (no. neurons in the layer l, 1)

                                                     Layer 0   Layer 1   Layer 2   Layer 3

                                                           0
                                                  0                 0

                                                           1                 0

                                                  1                 1
                                                           2

                                                                    1
                                                           1

EECE 490: Introduction to ML                                                                                                  4747

## Page 48

He Initialization Method

  ●  Weight initialization is crucial for training deep networks with ReLU activations.

  ●  The "He initialization" method sets weights with variance scaled to keep activations
       stable across layers. You could also do random initialization.

  ●  This prevents vanishing or exploding gradients, enabling deeper networks to learn
        effectively.

EECE 490: Introduction to ML                                                                                                  4848

## Page 49

Neural Network Learning Iteration

ECE 490: Introduction to ML                                                                                                   4949

## Page 50

Forward Pass

  Recall the function that a single neuron having several inputs operates on.

EECE 490: Introduction to ML                                                                                                  5050

## Page 51

Forward Pass

 Now this function will be executed for each neuron in each layer of the network.

  ●  Neurons in each layer operate simultaneously.
  ●   Activation functions are the same in each layer.

EECE 490: Introduction to ML                                                                                                  5151

## Page 52

Forward Pass

  Let’s compute the first layer’s net outputs.

EECE 490: Introduction to ML                                                                                                  5252

## Page 53

Forward Pass

  After that we compute the final outputs of the neurons in the first layer by applying the
  activation function.

EECE 490: Introduction to ML                                                                                                  5353

## Page 54

Forward Pass

  Similarly, we compute the outputs for all the next layers of our network.

                                              Matrix notation

EECE 490: Introduction to ML                                                                                                  5454

## Page 55

Forward Pass

                                                     Matrix notation

EECE 490: Introduction to ML                                                                                                  5555

## Page 56

Forward Pass

  So in a deep neural network, at a layer  having an activation function   we can write the                                             l                       G,
  following general formulas for the forward propagation:

                                     layerEECE 490: Introduction to ML                          l                                                                  56

## Page 57

Error Metrics For Networks

ECE 490: Introduction to ML                                                                                                   5757

## Page 58

Loss Function

  After the Forward Propagation is complete, we obtain a predicted value y’ corresponding
  to the inputs we provided.

 We define the loss function as some error metric between the predicted value (y’) and the
  correct value (y) that we have for a specific input.

                                            x0
                                                                                           y’

                                            x1

EECE 490: Introduction to ML                                                                                                  5858

## Page 59

Cost Function

  The cost function tells you how much your model is “making mistakes” by averaging the
  loss functions computed on all individual training samples.

                                   Cost Function

                      Regression                       Classiﬁcation

                  MSE                       Cross Entropy

EECE 490: Introduction to ML                                                                                                  5959

## Page 60

Back Propagation

  This algorithm tries to minimize the cost function J by adjusting the weights

  Let’s Brainstorm!

  Given:

 A function J = f(w)

 The function

 The learning rate

 How can we ﬁnd the minimum?

EECE 490: Introduction to ML                                                                                                  60

## Page 61

Gradient Descent

 We will use the Gradient Descent algorithm to ﬁnd the minimum!

   1.  Pick an initial random point w0

   2.  Calculate

   3.  Update w using this formula:

  4.   Get back to step 2

EECE 490: Introduction to ML                                                                                                  61

## Page 62

Neural Network Weight Update Iteration

ECE 490: Introduction to ML                                                                                                   6262

## Page 63

Backward Pass

 The same GD principle applies to when you’re dealing with a function (J) of
  multiple variables (Weights).

                     Layer 3                                             Layer 2                                              Layer 1

EECE 490: Introduction to ML                                                                                                  63

## Page 64

Back Propagation (Derivatives in Output Layer)

 To compute the derivatives, we use the famous Chain Rule for a multivariate
  function. Here’s the general case:

   neuron j

                                                     Term depending on the Cost Function
                              neuron i                 Term depending on the Activation Function
                                                                     Constant term

EECE 490: Introduction to ML                                                                                                  64

## Page 65

Back Propagation (Derivatives in Output Layer)

 To compute the derivatives, we use the famous Chain Rule for a multivariate
  function. Here’s the general case:

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  65

## Page 66

Back Propagation (Derivatives in Output Layer)

 To compute the derivatives, we use the famous Chain Rule for a multivariate
  function. Here’s the general case:

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  66

## Page 67

Back Propagation (Derivatives in Output Layer)

 To compute the derivatives, we use the famous Chain Rule for a multivariate
  function. Here’s the general case:

                                                            This derivative depends on the cost function.
                                                                    (J is a function of the output of the NN)

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  67

## Page 68

Back Propagation (Derivatives in Output Layer)

 The same principle will apply for the bias terms.

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  68

## Page 69

Back Propagation (Derivatives in Output Layer)

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  69

## Page 70

Back Propagation (Derivatives in Output Layer)

                                                            This derivative depends on the cost function.
                                                                    (J is a function of the output of the NN)

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  70

## Page 71

Back Propagation (Derivatives in Output Layer)

   neuron j
                                                 Term depending on the following outputs
                                                 Term depending on the activation function
                                                                  Constant term
                              neuron i

EECE 490: Introduction to ML                                                                                                  71

## Page 72

Back Propagation (Derivatives in Output Layer)

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  72

## Page 73

Back Propagation (Derivatives in Output Layer)

   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  73

## Page 74

Back Propagation (Derivatives in Output Layer)

                                                       To compute this term, we need to take a
                                                               look at the following layer of the network.
   neuron j

                              neuron i

EECE 490: Introduction to ML                                                                                                  74

## Page 75

Back Propagation (Derivatives in Output Layer)

   neuron j

                       neuron i

                                                        Computed in the layer l+1

EECE 490: Introduction to ML                                                                                                  75

## Page 76

Back Propagation (Derivatives in Output Layer)

   neuron j

                       neuron i

EECE 490: Introduction to ML                                                                                                  76

## Page 77

Back Propagation (Derivatives in Output Layer)

   neuron j

                       neuron i

EECE 490: Introduction to ML                                                                                                  77

## Page 78

Back Propagation (Derivatives in Output Layer)

   neuron j

                       neuron i

EECE 490: Introduction to ML                                                                                                  78

## Page 79

Back Propagation (Derivatives in Output Layer)

 Now we know how to derive the cost function with respect to any weight
 using these formulas.

EECE 490: Introduction to ML                                                                                                  79

## Page 80

Back Propagation (Derivatives in Output Layer)

         Those would be useful when programming your own backpropagation

EECE 490: Introduction to ML                                                                                                  80

## Page 81

Back Propagation (Derivatives in Output Layer)

         Name          Plot                      G(x)                  G’(x)

            Sigmoid

             tanh

          ReLU

EECE 490: Introduction to ML                                                                                                  81

## Page 82

Back Propagation (Derivatives in Output Layer)

       Use Case                     Cost Function J(Ai)

         Regression

         Binary Classification

EECE 490: Introduction to ML                                                                                                  82

## Page 83

Weight Update

  After computing the derivatives, we compute the weights using the Gradient
  Descent update rule (where: alpha is the learning rate).

EECE 490: Introduction to ML                                                                                                  83

## Page 84

Repeating

 Now that we’ve computed the new weights, we repeat the
  forward-backward process for several iterations.

 We stop in 2 cases:

EECE 490: Introduction to ML                                                                                                  84

## Page 85

Neural Network Learning Flowchart (Recap)

EECE 490: Introduction to ML                                                                                                  8585

## Page 86

Data Preparation for Neural Networks

ECE 490: Introduction to ML                                                                                                   8686

## Page 87

Standardization

 Numerical values (age, height, price, etc..) => Set the distribution right!

     ○  StandardScaler

EECE 490: Introduction to ML                                                                                                  8787

## Page 88

Normalization

  It’s about setting a range for the data, usually between 0 and 1

     ○  StandardScaler

  Drug Sample    Molar Mass (g/mol)   Half Life (hrs)                                Molar Mass (g/mol)  Half Life (hrs) -
                                                             Drug Sample
                                                                                                                             - Normalized     Normalized

  Methotrexate         454.44            7
                                                                    Methotrexate         0.9718           0.1591

    Phenytoin          252.268           27
                                                                    Phenytoin          0.5394           0.6136

   Methadone         309.445           43                                                            Methadone          0.6617           0.9773

  Buprenorphine        467.64            44                     Buprenorphine          1               1

EECE 490: Introduction to ML                                                                                                  8888

## Page 89

Encoding Categorical Data

  ●  Categorical data, such as words or labels, does not have a numerical
      representation by default, making it impossible for a model to process it
       directly.
  ●  Encoding methods:
     ○  Label Encoding
     ○  One-hot Encoding

EECE 490: Introduction to ML                                                                                                  8989

## Page 90

Label Encoding

  You can easily encoder categorical labels using the LabelEncoder() class from scikit-learn
  library

           data = pd.DataFrame({

               'Category': ['A', 'B', 'C', 'A', 'B', 'C']

           })

           # Initialize the LabelEncoder

           label_encoder = LabelEncoder()

           # Apply LabelEncoder to the categorical column

           data['Category_Encoded'] =

           label_encoder.fit_transform(data['Category'])

EECE 490: Introduction to ML                                                                                                  9090

## Page 91

One-Hot Encoding

EECE 490: Introduction to ML                                                                                                  9191

## Page 92

Steps for Defining and Training a Neural
               Network

ECE 490: Introduction to ML                                                                                                   9292

## Page 93

A Step-by-Step Approach

  Below is an overview of the 5 steps in the neural network model life-cycle in Keras:

        1.  Define Network.
        2.  Compile Network.                                        1. Define Network
        3.   Fit (Train) Network.
        4.  Evaluate Network.                                       2. Compile Network
        5.  Make Predictions.

                                                                                   3. Fit Network

                                                                                4. Evaluate Network

                                                                                5. Make Predictions

EECE 490: Introduction to ML                                                                                                  9393

## Page 94

Define the Network

  The first layer in the network must define the number of inputs to expect.

  Different activation functions for the output layer:

  ●  Regression: Linear activation function, or linear and the number of neurons matching the
      number of outputs.
  ●  Binary Classification (2 classes): Logistic activation function, or sigmoid, and one neuron
        in the output layer.
  ●  Multiclass Classification (>2 classes): Softmax activation function, or softmax, and one
       output neuron per class value, assuming a one hot encoded output pattern.

EECE 490: Introduction to ML                                                                                                  9494

## Page 95

Sequential vs. Functional

EECE 490: Introduction to ML                                                                                                  9595

## Page 96

Evaluate the Network

     -  Underfitting
     -  Overfitting
     -  Good fitting

EECE 490: Introduction to ML                                                                                                  9696

## Page 97

Make predictions

  predictions = model.predict(X)

  ●   Regression: predictions returned in the format of the problem directly
  ●  Binary classification: prediction is a probability for the first class that can be converted to a 1 or
      0 by rounding.
  ●   Multiclass classification: an array of probabilities that need to be converted to a single class
        output prediction using the argmax() function

EECE 490: Introduction to ML                                                                                                  9797

## Page 98

Final Step: Make modifications

  ●  Try a different model architecture
  ●  Fine tune models
  ●  Perform feature engineering
  ●  Experiment with ensemble methods
       ○   Bagging, boosting, or stacking

EECE 490: Introduction to ML                                                                                                  9898

## Page 99

Lab: Building a Neural Network in PyTorch

ECE 490: Introduction to ML                                                                                                   9999

## Page 100

Evaluation and Tuning of Neural Networks

ECE 490: Introduction to ML                                                                                                  100100

## Page 101

Data Estimation Methods

ECE 490: Introduction to ML                                                                                                  101101

## Page 102

Importance of Data

  Data is the core of any DL model we want to build.

EECE 490: Introduction to ML                                                                                                 102102

## Page 103

Data Augmentation

    If you can’t reasonably get more data, you can create more data.

  ●  Vectors of numbers? Create randomly modified versions of existing vectors.

  ●  Images? Create randomly modified versions of existing images.

                                                     Deep
                                                                 Learning

                                                                   Older                                                                                                                          Performance                                         Learning
                                                              Techniques

                                   Amount of Data

EECE 490: Introduction to ML                                                                                                 103103

## Page 104

Common way of Augmentation

  Have one (or multiple) CPU threads do the augmentation/distortion, and then run the
  network training in parallel in another thread or GPU.

EECE 490: Introduction to ML                                                                                                 104104

## Page 105

Balancing your dataset

  ●  Undersample Majority Class: You can
       balance the class distributions by subsampling
       the majority class.

  ●  Oversample Minority Class: Sampling with
      replacement can be used to increase your
       minority class proportion.

EECE 490: Introduction to ML                                                                                                 105105

## Page 106

Rescaling Data

  ●  Features that are measured at different scales do not contribute equally to the
       analysis and might end up creating a bias.

  ●  Having features on a similar scale can help the gradient descent converge more
       quickly towards the minimum.

EECE 490: Introduction to ML                                                                                                 106106

## Page 107

Feature Selection

  ●  Feature Selection: Selecting features which contribute most to your output.

          Train faster         Reducing Complexity      Improves accuracy

EECE 490: Introduction to ML                                                                                                 107107

## Page 108

Hyperparameter Tuning

ECE 490: Introduction to ML                                                                                                  108108

## Page 109

Hyperparameter Tuning

  ●   It is the process of finding the best parameters for a learning algorithm.
  ●  Examples of hyperparameters in Neural Networks:
      ○  Number of layers
      ○  Number of neurons inside of a layer
      ○  Learning rate
      ○   Regularization Factor

EECE 490: Introduction to ML                                                                                                 109109

## Page 110

Hyperparameter Tuning

                                                                   Initial Dataset

                                       Training                                Validation      Testing

                  Neural Net                     Neural Net                     Neural Net
               Hyperparameters               Hyperparameters              Hyperparameters
                    1                          2                          3

           DL model 1         DL model 2         DL model 3

                      Score 1                       Score 2                      Score 3

                           Pick Model with the Highest Score                    DL model 2

                                                                                                                           Testing Score

EECE 490: Introduction to ML                                                                                                      110110

## Page 111

Varying Learning Rate

ECE 490: Introduction to ML                                                                                                            111111

## Page 112

Learning Rate Selection

EECE 490: Introduction to ML                                                                                                      112112

## Page 113

Learning Rate Schedules

  Adapting the learning rate for your stochastic gradient descent optimization procedure can
  increase performance and reduce training time!

   1.  Time-based Learning Rate Schedule

  2.  Drop-based Learning Rate Schedule

EECE 490: Introduction to ML                                                                                                      113113

## Page 114

Time-based Learning Rate Schedule

 Decay argument
  Example:
 LR = 0.1 / decay = 0.001

      Epoch      Learning Rate

        1               0.1

        2         0.0999000999

        3         0.0997006985

        4        0.09940249103

        5        0.09900646517

EECE 490: Introduction to ML                                                                                                      114114

## Page 115

Drop-based Learning Rate Schedule

  Systematically drop the learning rate at specific times during training.

  LearningRateScheduler Callback

  Example:

 LR = 0.1 & drop it by a factor of 0.5

  (half it) every 10 epochs

EECE 490: Introduction to ML                                                                                                      115115

## Page 116

Batch Normalization

ECE 490: Introduction to ML                                                                                                       116116

## Page 117

Batch Normalization

                                                        What if this Weight increases
                                                                             during training?

                                            data                          examples
   m                    the
       of
             Data

                                              We should                                                                                                                          Standardize
                                                                      normalize the                          Training                                                                    inputs to
                                                              each neuron

EECE 490: Introduction to ML                                                                                                      117117

## Page 118

Batch Normalization

               different
                a           Mean of the Z values computed        a
     for                               by a neuron for a specific batch              batch
   a
      of          neuron
                 inside       same                b                                             b
     the
   in
  Z                       examples
   of                           Std of the Z values computed by
                               a neuron for a specific batch
                  c                                                  c          Values

EECE 490: Introduction to ML                                                                                                      118118

## Page 119

Batch Normalization

  Batch normalization standardizes the net outputs of a neuron when a batch is fed
  to the network.

                            BN           BN

EECE 490: Introduction to ML                                                                                                      119119

## Page 120

Gradient Descent Variants

ECE 490: Introduction to ML                                                                                                  120120

## Page 121

Batch Gradient Descent

  ●  This method computes the gradient of the cost function using the entire training
        dataset.

                                                examples
      m
            of                                                               Cost for m examples
                        Data

                                                                                     Calculate Gradients                                                Training

                                                                           Perform Weights Update
EECE 490: Introduction to ML                                                                                                 121121

## Page 122

Stochastic Gradient Descent

  ●  This method performs a parameter update for each training example 𝑥(𝑖) and label 𝑦(𝑖).

                                        time
          a                  examples              at
  m
     of                                                                     Cost for 1 example                                                                       example         Data
                              One
                                                                                   Calculate Gradients                  Training                                        Take

                                                                         Perform Weights Update

EECE 490: Introduction to ML                                                                                                 122122

## Page 123

Mini-batch Gradient Descent

  ●  This method combines the best of both batch and SGD and performs an update for
      every mini-batches of size 𝑛 samples.

                     n)                     examples
   m                                                    (size
     of                                                                    Cost for n examples
                                         Bath          Data
                                         Mini
                                                                                    Calculate Gradients                     Training

                                                                          Perform Weights Update
EECE 490: Introduction to ML                                                                                                 123123

## Page 124

Comparison of the 3 techniques

EECE 490: Introduction to ML                                                                                                 124124

## Page 125

Gradient descent optimization algorithms

     J
                          We need to reach this minimum

                     This term Becomes 0

                                                                w

EECE 490: Introduction to ML                                                                                                 125125

## Page 126

Gradient descent optimization algorithms

                           Give it
                       some
                          speed

EECE 490: Introduction to ML                                                                                                 126126

## Page 127

Gradient descent with momentum

   It’s an algorithm that adds a fraction of the update vector at the previous time step to the
  current update vector.

      Moving Average for
          the Gradients:

         Update Rule:

                                                                                 If this term becomes large, we might
                                                          overshoot

EECE 490: Introduction to ML                                                                                                 127127

## Page 128

Adam

 Adam may be cited as the best optimizer since it combined the benefits of RMSProp and
  momentum.

                                                                  Those 2 terms will increase
                                                                                   together, so the fraction won’t
                                                                       be 0 or infinite

EECE 490: Introduction to ML                                                                                                 128128

## Page 129

Regularization Techniques

ECE 490: Introduction to ML                                                                                                  129129

## Page 130

Regularization

  ●  Neural Networks are an example of complex models.
  ●  Regularization is used in Neural Networks to reduce their complexity.
  ●   It does so by reducing the values of different weights.

EECE 490: Introduction to ML                                                                                                 130130

## Page 131

Dropout Regularization

  ●  At every iteration, it randomly removes specific neurons from a dropout layer.

                                 Dropout     Dropout      Dropout

                                                                                                                          Initial Network

EECE 490: Introduction to ML                                                                                                 131131

## Page 132

Dropout

  ●  At every iteration, it randomly removes specific neurons from a dropout layer.

                                                                           Network at example t

EECE 490: Introduction to ML                                                                                                 132132

## Page 133

Dropout

  ●  At every iteration, it randomly removes specific neurons from a dropout layer.

                                                                         Network at example t+1

EECE 490: Introduction to ML                                                                                                 133133

## Page 134

Early Stopping

ECE 490: Introduction to ML                                                                                                  134134

## Page 135

Early Stopping

  ●  Early stopping is a technique allows us to stop training once the value being
      monitored (e.g validation loss or val_loss) has stopped improving.

EECE 490: Introduction to ML                                                                                                 135135

## Page 136

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 136136

## Page 137

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 137137

## Page 138

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 138138

## Page 139

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 139139

## Page 140

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 140140

## Page 141

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 141141

## Page 142

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 142142

## Page 143

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 143143

## Page 144

Example: Visual Training Process

EECE 490: Introduction to ML                                                                                                 144144

## Page 145

Lab ‘Neural Network Optimization
         Techniques in PyTorch’

ECE 490: Introduction to ML                                                                                                  145145

## Page 146

Why would we use anything other than a
       feed forward neural network?

ECE 490: Introduction to ML                                                                                                  146146

## Page 147

Cat or Dog?

                                                                            Output should depend on
                                                                                         the features in an image
                                        … Not Pixels positions

EECE 490: Introduction to ML                                                                                                 147

## Page 148

Positive or Negative?

                                    Output depends not                        Positive
                                       only on current input
                     … but on previous
                                           inputs as well

                                               t=0
                                    I                                                                  I
                        Love                    t=1                        love

                                               t=2                     AUB                                      AUB

EECE 490: Introduction to ML                                                                                                 148

## Page 149

Recap: Image Representations

ECE 490: Introduction to ML                                                                                                  149149

## Page 150

Recap: What is an image?

  ●  An image is like a puzzle with a
      huge number  of  pieces  fitted
        together,  each  piece  has  the
      same size but can have different
       colourings or intensity.
  ●  These small pieces are what we
        call pixels.
  ●  So an image  is  a  matrix  of
        pixels.

EECE 490: Introduction to ML                                                                                                 150

## Page 151

Recap: Black and White Images

 ●  We start with the basic type of images which is black and white.
 ●  The value of a pixel in such images is either 0 (black) or 1 (white)

                                  1   1   1   1   1   1       1   1   1   1   1   1

                                  1   0   1   1   0   1       1      1   1      1

                                  1   1   1   1   1   1       1   1   1   1   1   1

                                  1   0   1   1   0   1       1      1   1      1

                                  1   1   0   0   1   1       1   1          1   1

                                  0   1   1   1   1   1       0   1   1   1   1   1

EECE 490: Introduction to ML                                                                                                 151

## Page 152

Recap: Grey Level Image

 ●  The two extreme colors are black (0)… and white (255).
 ●  The numbers in between show different level of Grey color.
 ●  Store the intensity of pixels in a matrix, and there you have it!

EECE 490: Introduction to ML                                                                                                 152

## Page 153

Recap: RGB

  The color of each pixel is determined by the combination of red, green,  and  blue
  intensities stored in each color plane at the pixel's location.

EECE 490: Introduction to ML                                                                                                 153153

## Page 154

Computer Vision VS Image Processing

ECE 490: Introduction to ML                                                                                                  154154

## Page 155

Computer Vision

  ●  Computer Vision (CV) is a ﬁeld that deals with extracting information from images
  ●  Common CV tasks: image classiﬁcation, object detection, semantic segmentation

EECE 490: Introduction to ML                                                                                                 155

## Page 156

Why Computer Vision?

  ●  We are awash in images
  ●  Smartphones can take images & videos
  ●  Social media & online platforms

 The goal of computer vision is to understand the
  content   of   digital  images  (we  aim   to
  reproduce the capability of human vision)

EECE 490: Introduction to ML                                                                                                 156

## Page 157

Computer Vision vs Image Processing

 ●  Image Processing
     Image → Image (process of creating a new image from an existing image)
     Examples:         de-noising,       edge         detections,          etc.

 ●  Computer Vision
     Image → Content (observations)
     Examples: face detection, object tracking, etc.

   A    Computer     Vision     system    may     require    image
      processing to be applied to raw input, e.g. pre-processing images.

EECE 490: Introduction to ML                                                                                                 157

## Page 158

Computer Vision Flow

   1.  Image acquisition
   2.  Image processing
   3.  Image analysis and understanding

                       Acquisition            Processing                     Analysis and Understanding

EECE 490: Introduction to ML                                                                                                 158

## Page 159

Challenges of Computer Vision Flow

  After decades of research, computer vision remains unsolved, at least in terms of meeting
  the capabilities of human vision.

 WHY?
 We don’t have a strong grasp of how human vision works.
 The complexity inherent in the visual world   (different
  orientation,  in many  lighting   conditions, with any type
  of occlusion from other objects, and so on)

EECE 490: Introduction to ML                                                                                                 159

## Page 160

Challenges: Illumination Variability

EECE 490: Introduction to ML                                                                                                 160160160

## Page 161

Challenges: Occlusion

EECE 490: Introduction to ML                                                                                                 161161

## Page 162

Classiﬁcation is not yet understanding!

EECE 490: Introduction to ML                                                                                                 162162162

## Page 163

Applications of Computer Vision

ECE 490: Introduction to ML                                                                                                  163163

## Page 164

Image Classiﬁcation

 What broad category of object is in this photograph?

EECE 490: Introduction to ML                                                                                                 164164

## Page 165

Object Veriﬁcation

 Is the object of interest in the photograph?

EECE 490: Introduction to ML                                                                                                 165165

## Page 166

Object Landmark Detection

  What are the key points for the object in the photograph?

EECE 490: Introduction to ML                                                                                                 166166

## Page 167

Image Segmentation

  What pixels belong to the object in the image?

EECE 490: Introduction to ML                                                                                                 167167

## Page 168

Object Detection

 Where are the objects in the photograph?

EECE 490: Introduction to ML                                                                                                 168168

## Page 169

Convolutional Neural Networks

ECE 490: Introduction to ML                                                                                                  169169

## Page 170

DL For Computer Vision

  Since Computer Vision is about extracting information from images, DL can
  help to perform some Computer Vision tasks:
  ●  Object Detection
  ●  Image Classiﬁcation
  ●  Semantic Segmentation
  ● …

                                                       Computer         Deep
                                                                       Vision          Learning

EECE 490: Introduction to ML                                                                                                 170170

## Page 171

DL For Computer Vision

  ●  The problem in that case would be formulated as a normal DL problem, the only
       difference is that the input is supposed to be an image instead of a tabular data.

  ●  Example for Image Classiﬁcation

                                    Deep Learning Model                                                                            Cat
                                             (Cat vs Dog Classiﬁer)

EECE 490: Introduction to ML                                                                                                 171171

## Page 172

DL For Computer Vision

 ●  We want to dissect the deep learning model and see what it contains and how it
      deals                    with                   an                   image.

 ●  At the very end of it, we should have a normal classiﬁer that predicts Cat or Dog.

                                                                        Classiﬁer            Cat

EECE 490: Introduction to ML                                                                                                 172172

## Page 173

DL For Computer Vision

 ●  The classiﬁer ideally would predict according to several features from the image like
      the     shape     of     the     nose,     shape     of     the      ears,      etc.

 ●  These features should be extracted from the input image.

                                                                                     Shape of the nose

                                         Feature            Shape of the ears
                                                                        Classiﬁer            Cat
                                           Extraction           Shape of the mouth

                                                                                                                                                                      ...

EECE 490: Introduction to ML                                                                                                 173

## Page 174

DL For Computer Vision

 ●  To do the feature extraction in an automatic way, we use what we call
      Convolutional Neural Networks (CNN), and the classiﬁer  is a simple
     Feed-Forward Neural Network (FFNN)

                                                                                     Shape of the nose

                                                                                     Shape of the ears
                                CNN                     FFNN              Cat
                                                                                     Shape of the mouth

                                                                                                                                                                      ...

EECE 490: Introduction to ML                                                                                                 174

## Page 175

Convolutional Neural Networks

 ●  Convolutional Neural Networks (CNNs) are Neural Networks that
      operate on images, and extract features from them.
 ●  To understand CNNs, we have to understand their basic building
      block which is a Convolution

                                           CNN

                                        Multiple                      Feature Map
                                   Convolutions

EECE 490: Introduction to ML                                                                                                 175

## Page 176

Convolution Operation

  The convolution is about applying a filter to an input image to extract speciﬁc information
  from it.

                                                                Filter

EECE 490: Introduction to ML                                                                                                 176

## Page 177

Convolution Operation

  Filters are simply matrices that help us perform transformations on an original image to
  speciﬁc information from it depending on the values of these ﬁlters.

EECE 490: Introduction to ML                                                                                                 177

## Page 178

Convolution in Action

  The convolution “mathematically”  is simply about  sliding a  ﬁlter on an image and
  performing the the sum of the element wise multiplication between the ﬁlter and the region
  of the image that it covers

EECE 490: Introduction to ML                                                                                                 178

## Page 179

Let’s take an example!

                      = 0x0 + 1x0 + 0x1 + 0x0 + 1x0 + 0x1 + 0x0 + 1x0 + 0x1      0   0   1   1   0   0
                      = 0
      0   0   1   1   0   0

      0   0   1   1   0   0
                                                         0000   333   3333   0000
      0   0   1   1   0   0                                                         0     33   3
                                                         0000   333   3   0
      0   0   1   1   0   0
                                                         0                                                         0   3   3   0
      0   0   1   1   0   0
                                                         0   3   3   0
      0   0   1   1   0   0

                                                                                      Result
                     0   1   0

                     0   1   0   Kernel

                     0   1   0
EECE 490: Introduction to ML                                                                                                 179

## Page 180

Convolution Hyperparameters

ECE 490: Introduction to ML                                                                                                  180180

## Page 181

Filter size

   You can vary the size of your ﬁlter
                                     0   0   1   2   1   0   0

              1   4   7   4   1
                                     0   3  13  22  13  3   0

              4   16  26  16   4                                     1  13  59  97  59  13  1   1  2  1

   2  4  2     7   26  41  26   7     2  22  97 159 97  22  2

   1  2  1                                     1  13  59  97  59  13  1              4   16  26  16   4

        3x3                             0   3  13  22  13  3   0
              1   4   7   4   1

                                     0   0   1   2   1   0   0

                                 5x5                                                                       7x7
EECE 490: Introduction to ML                                                                                                 181

## Page 182

The Border Effect Problem

  An image of size 5*5 gets reduced to 3*3 after applying a 3*3 ﬁlter on it.
  Information on the border gets lost.

                      Original Image (5x5)

                                                     Output Image (3x3)

                                                          Filter (3x3)

EECE 490: Introduction to ML                                                                                                 182

## Page 183

Fix the Border Effect Problem With Padding

                                                                     Output Image

  Padded
  Image

  Original
 Image

EECE 490: Introduction to ML                                                                                                 183

## Page 184

Padding example

                                                     Kernel

EECE 490: Introduction to ML                                                                                                 184

## Page 185

Downsample Input With Stride

                                                                      Output
                                                                        Feature Map

                               Stride = 1

EECE 490: Introduction to ML                                                                                                 185

## Page 186

Downsample Input With Stride

                                                                      Output
                                                                        Feature Map

                               Stride = 2

EECE 490: Introduction to ML                                                                                                 186

## Page 187

Examples

 padding = 0, stride = 1
                              padding = 1, stride = 1                                                           padding = 0, stride = 2           padding = 1, stride = 2

                 https://hannibunny.github.io/mlbook/neuralnetworks/convolutionDemos.html

EECE 490: Introduction to ML                                                                                                 187187

## Page 188

Convolution Layer

ECE 490: Introduction to ML                                                                                                  188188

## Page 189

Convolutional Layers

 Depending on the kernel values, the output will differ, this is why to one input, we
 can apply many ﬁlters to obtain multiple information from the input image → This
  is what we refer to as a convolutional layer

                                                                             Input Image                     Convolutional            3D Feature Map
                                                                                                                Layer

EECE 490: Introduction to ML                                                                                                 189

## Page 190

Pooling Layers

 ●   After extracting the feature map, we need to compress this output so that
      the ﬁnal classiﬁer can use it to predict in an easier way.

 ●  To do that we use what we call Pooling layers

                                                                                                                Pooling Layer

                                                                                                                      Compressed
                                                                                                                                     Feature Map

             Input Image                     Convolutional                 Feature Map
                                                 Layer

EECE 490: Introduction to ML                                                                                                 190

## Page 191

Pooling Layers

  ●   There are 2 major forms of pooling: Max Pooling and Average Pooling
  ●  The Max Pooling takes the maximum value of an image region
  ●  The Average Pooling takes the average value of an image region

                                                                                              Filter size
                                                                                   (2,2)

EECE 490: Introduction to ML                                                                                                 191

## Page 192

Convolutional Neural Network

 ●  When we stack all these layers we obtain the convolutional neural
     network (CNN)
 ●  The goal of this network is to learn the optimal set of ﬁlter values along
     with the weights in the fully connected part.

EECE 490: Introduction to ML                                                                                                 192

## Page 193

Lab: ‘Build a CNN in PyTorch’

ECE 490: Introduction to ML                                                                                                  193193

## Page 194

Data Preparation for CNNs

ECE 490: Introduction to ML                                                                                                  194194

## Page 195

Preparing Data for CNNs

  ●   Just like any other DL problem, once we deﬁne the structure of our model,
     we have to prepare the data in a way to be able to train the model on it.

                       Acquisition            Processing                     Analysis and Understanding

EECE 490: Introduction to ML                                                                                                 195

## Page 196

Prepare Image Data for Deep Learning

 ●   Normalize Pixel Values

    As such it is good practice to normalize the pixel values so that each pixel has a
     value between 0 and 1.

     Since pixel values are between 0 and 255, the normalization can happen  by
     dividing the     values by 255.

                                                               on
EECE 490: Introduction to ML                                                                                                 196

## Page 197

Prepare Image Data for Deep Learning

 ●   Center Pixel Values

      Centering requires that a mean pixel value be calculated prior to subtracting it from the
      pixel values.

EECE 490: Introduction to ML                                                                                                 197

## Page 198

ImageDataGenerator Class

 This Keras class provides a suite of techniques for scaling pixel values in your image dataset prior to
 modeling:

  ●  Wrap your image dataset

  ●  Then (when requested) return images in batches to the algorithm during training, validation, or
       evaluation
  ●  Apply the scaling operations just-in-time

EECE 490: Introduction to ML                                                                                                 198

## Page 199

Create Data Generator

  The usage of the ImageDataGenerator class is as follows:

   1.  Load your dataset
   2.  Conﬁgure the ImageDataGenerator class
   3.  Calculate image statistics where applicable (by calling the ﬁt() function)
   4.  Create data iterators for each data split (train, tgst, validation) and point them
       to the datasets
   5.  Use the data iterators to ﬁt the model (pass the instance to the model.ﬁt()
      function)
   6.  Use the data iterators to evaluate the model (pass the instance to the
      model.evaluate() function)

EECE 490: Introduction to ML                                                                                                 199

## Page 200

Create Data Generator

    # create data generator with appropriate arguments
    datagen = ImageDataGenerator(...)

    # calculate scaling statistics on the training dataset
    datagen.fit(trainX)

    # create training data iterator
    train_it = datagen.flow(trainX, trainY, batch_size=64)
    # create test data iterator

    test_it = datagen.flow(testX, testY, batch_size=64)

    # train model
    model.fit(train_it, validation_data=test_it, ...)

EECE 490: Introduction to ML                                                                                                 200

## Page 201

Load Large Datasets From Directory

  Dataset Directory Structure

                                     NOT THE SAME FILES

EECE 490: Introduction to ML                                                                                                 201

## Page 202

How to Progressively Load Images

    # create data generator with appropriate arguments
    datagen = ImageDataGenerator(...)

    # create training data iterator
    train_it = datagen.flow_from_directory("dataset/train",
    class_mode="binary", batch_size=64)

    # create test data iterator
    test_it = datagen.flow_from_directory("dataset/test",
    class_mode="binary", batch_size=64)

    # train model
    model.fit(train_it, validation_data=test_it, ...)

EECE 490: Introduction to ML                                                                                                 202

## Page 203

Image Augmentation

  Image augmentation with ImageDataGenerator!

  ●  Image shifts
  ●  Image ﬂips
  ●  Image rotations
  ●  Image brightness
  ●  Image zoom

EECE 490: Introduction to ML                                                                                                 203

## Page 204

Image Shifts (Horizontal & Vertical)

    Height_shift_range =[min, max]                 Width_shift_range = x

EECE 490: Introduction to ML                                                                                                 204

## Page 205

Image Flips (Horizontal & Vertical)

                                                           vertical_flip=True           horizontal_flip=True

EECE 490: Introduction to ML                                                                                                 205

## Page 206

Image Rotations

                      rotation_range=angle

EECE 490: Introduction to ML                                                                                                 206

## Page 207

Image Brightness

                          brightness_range=[min,max]

EECE 490: Introduction to ML                                                                                                 207

## Page 208

Image Zoom

                          zoom_range=[min,max]

EECE 490: Introduction to ML                                                                                                 208

## Page 209

Lab: ‘Image Data Augmentation’

ECE 490: Introduction to ML                                                                                                  209209

## Page 210

State of The Art CNN Models

ECE 490: Introduction to ML                                                                                                  210210

## Page 211

Advanced CNN Architectures

 CNNs have been a booming topic, which is why, many advanced CNN
 architectures have been proposed with state of the art performance.

EECE 490: Introduction to ML                                                                                                      211

## Page 212

ImageNet dataset

 ●  The  ImageNet  dataset  is  a  very large
       collection     of    human     annotated
      photographs designed by academics   for
      developing computer  vision  algorithms.

 ●  The  ImageNet   Large   Scale   Visual
      Recognition Challenge, or ILSVRC, is an
      annual competition that uses subsets  from
      the  ImageNet dataset and is designed to
       foster the development and benchmarking
      of state-of-the-art algorithms.

EECE 490: Introduction to ML                                                                                                 212

## Page 213

ImageNet Large Scale Visual Recognition Challenge (ILSVRC)

EECE 490: Introduction to ML                                                                                                 213

## Page 214

ILSVRC Results

  ●  2012: AlexNet (SuperVision)
  ●  2013: ZFNet (Clarifai)
  ●  2014 (object detection): Inception
      (GoogLeNet)

  ●  2014 (image classiﬁcation): VGG
  ●  2015: ResNet
  ●  2016: CUImage

EECE 490: Introduction to ML                                                                                                 214

## Page 215

AlexNet

EECE 490: Introduction to ML                                                                                                 215215

## Page 216

VGG19

EECE 490: Introduction to ML                                                                                                 216216

## Page 217

Inception v1 and GoogLeNet

 ●  The network was characterized by the inception module and contained outputs at multiple
      stages to mitigate the effect of vanishing gradients

                     ●   Development and repetition of the Inception module
                     ●   Connecting the output at different points in the model

EECE 490: Introduction to ML                                                                                                 217

## Page 218

Residual Network (ResNet)

 ●  When networks become deep, they will suffer from vanishing/exploding gradient
 ●  ResNet creators proposed the idea of skip connections to help solve this issue
 ●   Skip connections are just about connecting the input with the output 2 steps further.

EECE 490: Introduction to ML                                                                                                 218

## Page 219

Why do we need these advanced models?

 ●   These models have been trained on huge dataset, which means they have acquired a large
     knowledge. We can use this knowledge and build on top of it to build models instead of training
      things from scratch

 ●   This is what we call transfer learning

EECE 490: Introduction to ML                                                                                                 219

## Page 220

Transfer Learning

ECE 490: Introduction to ML                                                                                                  220220

## Page 221

Transfer Learning For Limited Data

 Transfer Learning is a powerful technique to use when dealing with limited amount of data.

EECE 490: Introduction to ML                                                                                                 221

## Page 222

Transfer Learning

EECE 490: Introduction to ML                                                                                                 222

## Page 223

Transfer Learning Usage

 ●   Classifier: The pre-trained model is used directly to classify new images.

              New Images
               New Images
                New Images                                                                  Pre-trained
                  New Images
                                                            Model

EECE 490: Introduction to ML                                                                                                 223

## Page 224

Transfer Learning Usage

 ●  Standalone Feature Extractor: The pre-trained model, or some portion of the model,
      is used to pre-process images and extract relevant features.

                                                          Feature
                     Pre-trained                                                            Feature
                    Model                                  Feature
                                                               Feature

EECE 490: Introduction to ML                                                                                                 224

## Page 225

Transfer Learning Usage

 ●  Integrated Feature Extractor: The pre-trained model, or some portion of the model, is
      integrated into a new model, but layers of the pre-trained model are frozen during
      training.

EECE 490: Introduction to ML                                                                                                 225

## Page 226

Transfer Learning Usage

 ●  Weight Initialization: The pre-trained model, or some portion   of   the  model,   is
      integrated into a new model, and the layers of     the  pre-trained model  are  trained
      alongside the new model.

                                   Pre-trained
                                    New Model
                                Model

EECE 490: Introduction to ML                                                                                                 226

## Page 227

Lab: ‘Advanced CNN Architectures’

ECE 490: Introduction to ML                                                                                                  227227

## Page 228

CNNs Per Use Case

ECE 490: Introduction to ML                                                                                                  228228

## Page 229

CNNs to classify images

EECE 490: Introduction to ML                                                                                                 229

## Page 230

CNNs to localize objects

 We want to predict if it is a cat or not, and we also want to know its location in the picture.

                                           w

                                         h

                                                                              (x,y)

                             Classiﬁcation                      Classiﬁcation with
                                                                     Localization

EECE 490: Introduction to ML                                                                                                 230

## Page 231

CNNs to localize objects

 We achieve this by adding a branch to the CNN to give us the bounding box speciﬁcations.

                                                                               x
                                                                               y
                                                                                  Bounding Box
                                                                       h      Speciﬁcations

                                                       w

EECE 490: Introduction to ML                                                                                                 231

## Page 232

CNNs to localize objects

 How do you compare 2 bounding boxes?

 How do you know whether your bounding box is good or not?

                                      Real Bounding Box

                                      We compute:
                                         ●   Distance from the center points
                                         ●  MSE for width and height                                        Predicted Bounding
                                 Box

EECE 490: Introduction to ML                                                                                                 232

## Page 233

How to deal with multiple objects in the same image?

EECE 490: Introduction to ML                                                                                                 233

## Page 234

YOLO Family of Models

ECE 490: Introduction to ML                                                                                                  234234

## Page 235

You Only Look Once (YOLO)

                                                                                           Cat
                                                                          Dog
                                                                                          Wolf
                                                       CNN             X
                                                                             Y
                                                                  H
                                                 W

                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                                                                 235

## Page 236

You Only Look Once (YOLO)

                                                                             0                                                               Pc
                                                                             0                                                                 Cat
                                                                             0                                                     Dog
                                                                             0                                                                Wolf
                                                                         X                                                       X
                                                                         Y                                                        Y
                                                              H                                               H
                                              W                                   W

                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                                                                 236

## Page 237

You Only Look Once (YOLO)

                                                                             1                                                               Pc
                                                                             1                                                                 Cat
                                                                             0                                                     Dog
                                                                             0                                                                Wolf
                                                                         X                                                       X
                                                                         Y                                                        Y
                                                              H                                               H
                                              W                                   W

                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                                                                 237

## Page 238

You Only Look Once (YOLO)

                                                                      Pc
                                                                         Cat
                                                            Dog
                                                                        Wolf
                                                              X
                                                              Y
                                                     H                                                                              Output of the CNN
                                       W

                                                            8

                                                          5

                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                       9                   238

## Page 239

You Only Look Once (YOLO) - Training

                                                                  Pc         1         1
                                                                    Cat         1         1
                                                        Dog        0         0
                                                                   Wolf        0         0
                                                          X         X         X
                                                          Y         Y         Y
                                                 H       H       H
                                     W     W     W

                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                                                                 239

## Page 240

You Only Look Once (YOLO)

 Testing - Non Max Suppression

          0.7    0.9                                     We choose this
                                                                   bounding box                                                                  Pc
                                                                    Cat
                                                        Dog
                                                                   Wolf
                                                 0.8                 X
                                                          Y
                                                 H
                                     W

                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                                                                 240

## Page 241

You Only Look Once (YOLO) - Testing (IoU)

                                                                       Intersection              Union

                                                   IoU = Intersection / Union
                                                         The higher the IoU, the better
                                                                   the bounding box is.
                    Cat? Dog? Or a Wolf?

EECE 490: Introduction to ML                                                                                                 241

## Page 242

You Only Look Once (YOLO) - Multiple Objects

                                                            Pc           1           1
                                                               Cat           1           0
                                                   Dog           0           1
                                                              Wolf          0           0
                                                     X           X          X
                                                     Y           Y          Y
                                             H         H         H
                                  W       W      W

EECE 490: Introduction to ML                                                                                                 242

## Page 243

You Only Look Once (YOLO)

 Multiple Overlapping Objects
                                                           Pc               1
                                                           Car               1
                                                          Person              0
                                                          Animal              0
                                                    X               X
                                                    Y              Y
                                            H             H
                                 W         W
                                                           Pc               1
                                                           Car               0
                                                          Person              1
                                                          Animal              0
                                                    X               X
                                                    Y              Y
                                            H             H
                                 W         W

EECE 490: Introduction to ML                                                                                                 243

## Page 244

Face recognition

 Validation (1:1 problem): Is he James? much easier problem than:
 Recognition 1:K persons. Who is that person? requires a database with recognized individuals.

 One-shot learning: Learning from 1 example to recognize the person again.
 Solution: Learning a similarity function for face verification instead of training a conv classifier
 on a small dataset:

  d(img1, img2) = degree of difference between images,
  if d(img1, img2) ≤ τ same, otherwise different.

EECE 490: Introduction to ML                                                                                                 244

## Page 245

Siamese network

 Paper: “DeepFace closing the gap to human-level performance”.

  • Idea: run each photo through a convolutional neural network and use the output as an
 “encoding” of the picture x (1), ..., x(m) as f(x (1)), ..., f(x (m) ).

  • Then calculate the distance between two encodings that is the norm between the difference
 of the two encodings: d(x (1), x(2)) = ||f(x (1)) − f(x (1))||

EECE 490: Introduction to ML                                                                                                 245

## Page 246

Siamese network

EECE 490: Introduction to ML                                                                                                 246

## Page 247

Lab: ‘YOLO Models’

ECE 490: Introduction to ML                                                                                                  247247

## Page 248

Thank you

ECE 490: Introduction to ML                                                                                                  248
