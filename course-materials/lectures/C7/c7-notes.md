# c7-notes

Text extracted from `c7-notes.pdf`. Figures and images are not included.

## Page 1

EECE 490 – Machine Learning                                                Spring 2026

                                            EECE 490 – Machine
                                                                         Learning
Maroun Semaan Faculty of Engineering
                                                                                    Spring 2026
Electrical and Computer Engineering Department
                                                                                Instructor: Dr. Ammar
                                                            Mohanna
                                                                        am288@aub.edu.lb

Notes: 7                                                     Topic: Deep Learning

1) Deep Learning inside AI and Machine Learning

Deep learning is a subfield of machine learning built around artificial neural networks.  It
sits inside a larger hierarchy:

  • Artificial Intelligence (AI): the broad field concerned with making machines perform
      tasks that normally require human intelligence.

  • Machine Learning (ML): a subfield of AI where models learn patterns from data
      instead of being programmed by explicit rules.

  • Deep Learning (DL): a subfield of ML that uses neural networks with multiple layers
      to learn increasingly abstract representations.

A simple mental picture is:

              Deep Learning ⊂Machine Learning ⊂Artificial Intelligence.

The word deep does not mean mysterious. It refers to the fact that the model is composed of
many transformations stacked in depth. Each layer learns a new representation from the
previous one.

Why deep learning matters

Deep learning became dominant because many real-world tasks are naturally hierarchical:

  • in images: edges →textures →parts →objects,

  • in language: characters →words →phrases →meaning,

  • in audio: frequencies →phonemes →words →intent.

This makes neural networks especially powerful for tasks such as:

  • image classification and object detection,

  • speech recognition,

  • machine translation,

                                         1

## Page 2

EECE 490 – Machine Learning                                                Spring 2026

  • recommendation,

  • time-series forecasting,

  • large language models.

2) Why deep learning became dominant now

Neural networks are not new. Variants existed in the 1980s and 1990s, then temporarily lost
popularity, and later returned strongly in the mid-2000s and 2010s. Their comeback was driven
by three forces acting together:

Data

Modern applications generate massive datasets:

  • phones and cameras create images and video,

  • websites create click and recommendation data,

  • sensors create streaming measurements,

  • the internet provides large text corpora.

Deep models typically improve as data grows. This is one of their strongest advantages over
many older techniques.

Computation

Training deep networks involves many matrix multiplications. GPUs, TPUs, and optimized
linear algebra libraries made these operations dramatically faster.

Better algorithms and engineering

The modern success of deep learning is less about biological realism and more about good
engineering. Important improvements include:

  • better activation functions such as ReLU,

  • better initialization methods such as Xavier and He initialization,

  • better optimizers such as momentum, RMSProp, and Adam,

  • normalization methods such as batch normalization,

  • regularization methods such as dropout and data augmentation.

                                         2

## Page 3

EECE 490 – Machine Learning                                                Spring 2026

Important perspective

Neural networks were inspired by the brain, but modern deep learning is mainly an engineering
framework for representation learning. The biological analogy is useful for intuition, but
the mathematics of training is the real foundation.

3) From biological neurons to artificial neurons

A biological neuron is often described using four key parts:

  • dendrites: receive signals,

  • soma / cell body: aggregates incoming information,

  • axon: transmits the resulting signal,

  • synapses: connections whose strengths affect signal transmission.

This inspired the artificial neuron:

  • inputs correspond to incoming signals,

  • weights correspond to connection strengths,

  • a weighted sum models aggregation,

  • an activation function produces the output.

The analogy is useful, but the artificial neuron is far simpler and purely mathematical.

4) The artificial neuron: weighted sum, bias, activation

A basic artificial neuron takes an input vector

                                        h               iT                           x = x1  x2   · · ·  xn

and a weight vector
                                        h               iT                     w = w1  w2   · · ·  wn    .

It first computes the pre-activation or logit

                                              n
                                z = wTx + b = X wixi + b,
                                                   i=1

where b is the bias.

Then it applies an activation function g:

                                   a = g(z).

So the neuron is:
                                 a = g(wTx + b).

                                         3

## Page 4

EECE 490 – Machine Learning                                                Spring 2026

Meaning of the terms

  • Weights wi: tell the neuron how important each input is.

  • Bias b: shifts the activation left or right; it is similar to an intercept.

  • Activation g: introduces nonlinearity so the network can model complex functions.

Why bias matters

Without a bias, the decision surface must pass through the origin. With a bias, the model can
translate the decision boundary freely:

                            wTx + b = 0.

This makes the neuron much more flexible.

5) Activation functions

The activation function converts the weighted sum into the neuron’s final output. Without
nonlinear activations, stacking layers would still behave like one linear transformation, and the
network would lose most of its power.

Binary step

                           (0,  z < 0,
                                     g(z) =
                                                    1,  z ≥0.

This is the classical perceptron activation. It is useful for intuition but rarely used in modern
deep learning because it is not differentiable at 0 and has zero gradient almost everywhere.

Sigmoid

                                            1
                                    σ(z) =             .
                                         1 + e−z

Properties:

  • outputs are in (0, 1),

  • useful for probabilities in binary classification,

  • saturates for large positive or negative inputs,

  • can cause vanishing gradients in deep hidden layers.

Derivative:
                                    σ′(z) = σ(z) 1 −σ(z)  .

                                         4

## Page 5

EECE 490 – Machine Learning                                                Spring 2026

Hyperbolic tangent

                                                   ez −e−z
                                   tanh(z) =               .
                                                   ez + e−z

Properties:

  • outputs are in (−1, 1),

  • zero-centered, which is often easier to optimize than sigmoid,

  •  still saturates for large magnitudes of z.

Derivative:
                             d
                                  tanh(z) = 1 −tanh2(z).
                              dz

ReLU

                             ReLU(z) = max(0, z).

Properties:

  • cheap to compute,

  • does not saturate on the positive side,

  • widely used in hidden layers,

  • can suffer from the dying ReLU problem if neurons stay in the negative region.

A common practical derivative is:

                            (0,  z < 0,
                              ReLU′(z) =
                                                       1,  z > 0.

At z = 0, the derivative is technically undefined, but implementations choose a convenient
value.

Softmax

For a vector of logits
                                        h              iT                                 z =  z1  z2   · · ·  zK     ,

softmax produces class probabilities:

                                                      ezi
                         softmax(z)i =               ,      i = 1, . . . , K.
                      PKj=1 ezj

Properties:

  • outputs are positive,

  • outputs sum to 1,

  • used in the output layer for multi-class classification.

                                         5

## Page 6

EECE 490 – Machine Learning                                                Spring 2026

Useful modern activations beyond the slides

Leaky ReLU
                     (z,    z ≥0,
                            g(z) =                 0 < α ≪1.
                                   αz,  z < 0,

This allows a small negative slope and helps reduce dying ReLU.

ELU / SELU: smoother alternatives that can improve optimization in some settings.

GELU: widely used in Transformers. It behaves like a smooth, probabilistic version of ReLU.

When to use which activation

     Activation           Typical use

     Binary step             perceptron intuition only
     Sigmoid                binary output probability
    Tanh                some hidden layers, especially older RNNs
    ReLU                    default hidden-layer choice in many feed-forward and CNN
                          models
    Leaky ReLU / GELU   modern alternatives to improve optimization
     Softmax               output layer for multi-class classification
     Linear                   regression output

6) The perceptron and linear separability

The perceptron is the simplest neural classifier:

                                                           ˆy = sign(wTx + b)

or equivalently a binary step on the weighted sum.

It works only when the classes are linearly separable. That means a hyperplane

                             wTx + b = 0

can separate one class from the other.

What it can learn

The perceptron can solve problems such as:

  • AND,

  • OR,

  • many linearly separable 2D and 3D classification tasks.

                                         6

## Page 7

EECE 490 – Machine Learning                                                Spring 2026

What it cannot learn

A single perceptron cannot solve XOR. The XOR classes are not linearly separable. This is
historically important: it showed that one neuron is not enough for many interesting problems.

7) From XOR to hidden layers, MLPs, and depth

The XOR problem motivates hidden layers. Once we add intermediate neurons, the network
can combine several simple linear boundaries into a nonlinear decision function.

Single hidden layer network

A network with one hidden layer computes:

                              z1 = W 1x + b1,     a1 = g1(z1),
                            z2 = W 2a1 + b2,        ˆy = a2 = g2(z2).

Deep network

A deeper network repeats this pattern:
                          zl = W lal−1 + bl,      al = gl(zl),       l = 1, . . . , L.

Here:

  • a0 = x is the input,

  • L is the number of trainable layers,

  • W l and bl are the parameters of layer l.

Why depth helps

Depth allows the network to reuse learned features. A shallow network can approximate many
functions, but depth often gives a more compact and efficient representation.

A common intuition:

  • early layers learn simple patterns,

  • middle layers compose them into richer patterns,

  • late layers make task-specific decisions.

Universal approximation viewpoint

A classical result states that a feed-forward network with one hidden layer and enough neurons
can approximate any continuous function on a compact set. However, this does not mean one
hidden layer is always the best choice. Deep architectures can represent many functions much
more efficiently.

                                         7

## Page 8

EECE 490 – Machine Learning                                                Spring 2026

8) Output layer design and matching the problem type

The final activation and loss must match the learning task.

Regression

If the target is continuous,
                                       y ∈R,

the output layer is often linear:
                                                                   ˆy = zL.

Typical losses:

  • MSE,

  • MAE,

  • Huber loss.

Binary classification

If
                                      y ∈{0, 1},

the output layer is usually sigmoid:
                                                                 ˆy = σ(zL).

Typical loss:
                      m
           X h y(i) log ˆy(i) + (1 −y(i)) log(1 −ˆy(i))i .               LBCE = −1
               m
                                   i=1

Multi-class classification

If there are K classes, the output layer usually uses softmax:
                                                            ˆy = softmax(zL).

Typical loss:
                             m K
                        LCE = −1               X X y(i)k  log ˆy(i)k  .                     m
                                              i=1 k=1

Important practical point

In modern libraries, it is common to pass logits directly to a numerically stable loss function
instead of applying sigmoid or softmax manually first. For example:

  • binary cross-entropy with logits,

  • cross-entropy loss that internally includes softmax.

This is done for numerical stability.

                                         8

## Page 9

EECE 490 – Machine Learning                                                Spring 2026

9) Forward propagation

Forward propagation is the process of moving information from the input layer to the output
layer.

For one layer:
                                    zl = W lal−1 + bl,      al = gl(zl).

For a full network:
                                          a0 = x,
                              z1 = W 1a0 + b1,     a1 = g1(z1),
                              z2 = W 2a1 + b2,     a2 = g2(z2),

                                                                        · · ·
                      zL = W LaL−1 + bL,        ˆy = aL = gL(zL).

Matrix dimensions

Suppose layer l −1 has nl−1 neurons and layer l has nl neurons. Then:
            W l ∈Rnl×nl−1,       bl ∈Rnl,      al ∈Rnl.

This shape discipline is essential for implementing networks correctly.

Batch form

If we process m samples at once, we may organize them in columns:

                                  Al−1 ∈Rnl−1×m.

Then:
                          Zl = W lAl−1 + bl,    Al = gl(Zl),

where the bias is broadcast across the batch.

10) Loss functions, cost functions, and objective functions

The slides distinguish between loss and cost. This is a very useful distinction.

Loss

The loss is the error for a single example:

                                            ℓ ˆy(i), y(i)  .

Examples:

  • squared error for regression,

  • binary cross-entropy for binary classification,

  • categorical cross-entropy for multi-class classification.

                                         9

## Page 10

EECE 490 – Machine Learning                                                Spring 2026

Cost

The cost is usually the average loss over the training data:

                                      1 m
                                J(θ) = X ℓ ˆy(i), y(i)  ,
                     m
                                               i=1

where θ denotes all trainable parameters.

Objective

In practice, the full objective may include regularization:

                        J (θ) = J(θ) + λΩ(θ).

So:

  • loss = one example,

  • cost = average over data,

  • objective = cost plus penalties.

Common losses

MSE
                                     1 m
                         LMSE = X  ˆy(i) −y(i) 2.
                     m
                                               i=1

Binary cross-entropy

                      m
           X h y(i) log ˆy(i) + (1 −y(i)) log(1 −ˆy(i))i .               LBCE = −1
               m
                                   i=1

Categorical cross-entropy

                             m K
                        LCE = −1               X X y(i)k  log ˆy(i)k  .                     m
                                              i=1 k=1

Why cross-entropy is preferred for classification

Cross-entropy is aligned with probabilistic prediction. It punishes confident wrong predictions
much more strongly than mild uncertainty.

For softmax plus cross-entropy, the output-layer gradient becomes especially clean:

                            ∂L
                          = ˆy −y.
                                 ∂zL

That is one reason it is so widely used.

                                        10

## Page 11

EECE 490 – Machine Learning                                                Spring 2026

11) Gradient descent intuition

Training a neural network means adjusting parameters to reduce the objective.

Suppose the objective is
                             J (θ).

The gradient
                              ∇θJ

points in the direction of steepest increase, so the negative gradient points downhill.

A basic update is:
                                     θ ←θ −α∇θJ ,

where α is the learning rate.

Learning rate

The learning rate is crucial:

  • too small: training is very slow,

  • too large: updates overshoot and may diverge,

  • well chosen: convergence is fast and stable.

Optimization landscape

Neural network objectives are generally non-convex. This means:

  • there may be many local minima,

  • there may be saddle points,

  • the path taken during optimization depends on initialization and optimizer choice.

Yet in practice, good optimization and enough data often produce excellent solutions.

12) Backpropagation: the engine of learning

Backpropagation is an efficient application of the chain rule to compute all derivatives of the
objective with respect to all parameters in the network.

Main idea

Instead of differentiating the full network from scratch for each weight, we reuse intermediate
derivatives layer by layer from the output backward to the input.

                                        11

## Page 12

EECE 490 – Machine Learning                                                Spring 2026

Output layer error signal

Define the error term
                                 ∂J
                                                    δl =       .
                                               ∂zl

At the output layer:
                               δL = ∇aLJ ⊙gL ′(zL).

If the output uses softmax with cross-entropy, this simplifies to:

                                    δL = ˆy −y.

Hidden layer recursion

For hidden layers:
                                        δl = (W l+1)Tδl+1 ⊙gl ′(zl).

This equation says:

  • take the next layer’s error,

  • pass it backward through the weights,

  • modulate it by the derivative of the current activation.

Gradients of parameters

Once δl is known:
                      ∂J             ∂J
                     = δl(al−1)T,     = δl.
                  ∂W l                   ∂bl

In batch form:
                  ∂J    1           ∂J    1 m
                 =             = X δl,(i).               ∂W l   mδl(Al−1)T,      ∂bl  m
                                                                i=1

Summary of one training iteration

   1. Initialize weights and biases.

   2. Run forward propagation to compute predictions.

   3. Compute the loss / cost.

   4. Run backpropagation to compute gradients.

   5. Update parameters using an optimizer.

   6. Repeat for many iterations / epochs.

                                        12

## Page 13

EECE 490 – Machine Learning                                                Spring 2026

13) Computational graphs and automatic differentiation

Modern frameworks such as PyTorch, TensorFlow, and JAX use automatic differentiation.
This means you usually do not manually code backpropagation formulas.

Computational graph view

A model is viewed as a graph of operations:

  • matrix multiplication,

  • addition,

  • activation,

  • loss computation.

Each operation knows how to compute its local derivative. The framework chains them auto-
matically backward.

Why understanding backprop still matters

Even though frameworks compute gradients automatically, you still need backpropagation in-
tuition to:

  • diagnose exploding or vanishing gradients,

  • choose good activations and initializations,

  • understand why normalization or residual connections help,

  • debug shape and loss mistakes.

14) Weight initialization

A bad initialization can make a deep network fail before learning even starts.

Why random initialization is needed

If all weights in a layer are initialized identically, then all neurons in that layer receive the same
gradient and remain identical forever. This is called a symmetry problem.

Therefore, weights must be initialized with randomness.

Naive random initialization is not enough

If weights are too large:

  • activations may explode,

                                        13

## Page 14

EECE 490 – Machine Learning                                                Spring 2026

  • gradients may explode,

  • training becomes unstable.

If weights are too small:

  • activations may shrink toward zero,

  • gradients may vanish,

  • learning becomes slow or impossible.

Xavier / Glorot initialization

Good for tanh or sigmoid-like layers:

                                              2
                              Wij ∼N   0,
                                                   nin + nout
or the corresponding uniform version.

He initialization

Good for ReLU-family activations:

                                             2
                                 Wij ∼N   0,         .
                                                      nin

This keeps the variance of activations more stable across layers and reduces vanishing/exploding
behavior.

Bias initialization

Biases are often initialized to zero or small constants. The main difficulty is usually in the
weights, not the biases.

15) Hyperparameters of neural networks

Hyperparameters are choices made by the practitioner before or during training. They are not
learned directly from the data.

Architecture hyperparameters

  • number of hidden layers,

  • number of neurons per layer,

  • activation functions,

  • convolution kernel size, stride, padding,

  • number of channels / filters,

  • use of normalization, dropout, residual connections.

                                        14

## Page 15

EECE 490 – Machine Learning                                                Spring 2026

Optimization hyperparameters

  • learning rate,

  • batch size,

  • number of epochs,

  • optimizer type,

  • momentum coefficients,

  • weight decay strength.

Regularization hyperparameters

  • dropout probability,

  • L1 or L2 penalty coefficient,

  • augmentation strength,

  • early stopping patience.

Deeper or wider?

A wider network has more neurons per layer. A deeper network has more layers. There is no
universal rule. The best choice depends on:

  • dataset size,

  • problem structure,

  • computational budget,

  • regularization and optimization quality.

16) Data preparation for neural networks

Neural networks are sensitive to the scale and representation of input features.

Standardization

For a feature x:
                                    x −µ
                                            xstd =          .
                                      σ

This centers the feature at zero mean and unit variance.

Benefits:

  • features contribute on more similar scales,

  • gradient descent usually converges faster,

  • poorly scaled features are less likely to dominate training.

                                        15

## Page 16

EECE 490 – Machine Learning                                                Spring 2026

Normalization

A common min-max normalization is:

                                    x −xmin
                                  xnorm =                     .
                                       xmax −xmin

This usually maps values into [0, 1].

When to use which

  • standardization is common for tabular numerical data,

  • min-max normalization is common when a bounded range is useful,

  • image pixels are often normalized by dividing by 255.

Train-only fitting rule

Always compute preprocessing statistics only on the training set:

                                 µtrain,   σtrain,   xmin,train,   xmax,train.

Then apply the same transformation to validation and test data. Otherwise, you leak informa-
tion.

17) Categorical encoding and embeddings

Neural networks require numerical input, so categorical variables must be encoded.

Label encoding

Each category receives an integer:

                    A 7→0,  B 7→1,  C 7→2.

This is simple, but dangerous for nominal categories because it introduces an artificial order.

One-hot encoding

A category among K possible values is represented by a length-K vector with one 1 and the
rest 0:
                     red 7→[1, 0, 0],  green 7→[0, 1, 0],   blue 7→[0, 0, 1].

This avoids artificial ordering.

                                        16

## Page 17

EECE 490 – Machine Learning                                                Spring 2026

Embeddings (useful external expansion)

For large vocabularies or high-cardinality categorical features, one-hot vectors become huge. A
better strategy is to learn a dense embedding:

                                    category 7→e ∈Rd,

where d is much smaller than the number of categories.

Embeddings are standard in:

  • NLP,

  • recommendation systems,

  • entity-based tabular models.

18) Training workflow in practice

A simple deep learning workflow is:

   1. Define the model architecture.

   2. Choose the loss function.

   3. Choose the optimizer.

   4. Split data into training / validation / test.

   5. Train the model on batches.

   6. Monitor training and validation metrics.

   7. Tune hyperparameters if needed.

   8. Evaluate once on the test set.

   9. Deploy or iterate.

A typical epoch

One epoch means the model has processed the entire training set once.  If batch size is B and
training set size is m, then the number of iterations per epoch is approximately

                       m
                                                                              .
                          B

                                        17

## Page 18

EECE 490 – Machine Learning                                                Spring 2026

Batch size

The batch size determines how many examples are processed before a parameter update.  It
affects:

  • memory use,

  • gradient noise,

  • training stability,

  • speed.

Good practice

Track both training and validation curves:

  • training loss,

  • validation loss,

  • accuracy or task-specific metrics.

These curves often reveal optimization or generalization problems earlier than a final score.

19) Underfitting, overfitting, and early stopping

Underfitting

The model is too weak:

  • high training loss,

  • high validation loss,

  • poor performance everywhere.

Possible fixes:

  • increase model capacity,

  • train longer,

  • improve features,

  • reduce excessive regularization.

                                        18

## Page 19

EECE 490 – Machine Learning                                                Spring 2026

Overfitting

The model fits the training set too closely:

  • training loss keeps decreasing,

  • validation loss starts increasing,

  • train performance is much better than validation / test performance.

Possible fixes:

  • use more data,

  • add regularization,

  • use augmentation,

  • simplify the model,

  • apply early stopping.

Early stopping

Early stopping monitors validation performance and stops training when the model stops im-
proving.

If the monitored metric is validation loss, we stop when:

  • validation loss has not improved for several epochs,

  • defined by a patience hyperparameter.

This prevents unnecessary training and often improves generalization.

20) Gradient descent variants

The difference between common gradient descent variants is how much data is used to estimate
the gradient at each update.

Batch gradient descent

Uses the entire dataset per update:

                                  θ ←θ −α∇θJall data.

Pros:

  • stable gradient direction.

Cons:

  • expensive for large datasets,

  • one update per full pass.

                                        19

## Page 20

EECE 490 – Machine Learning                                                Spring 2026

Stochastic gradient descent (SGD)

Uses one example at a time:
                                 θ ←θ −α∇θJ(x(i),y(i)).

Pros:

  • cheap per update,

  • can escape shallow local structures.

Cons:

  • noisy updates,

  • unstable trajectory.

Mini-batch gradient descent

Uses a small batch of size B:
                                 θ ←θ −α∇θJmini-batch.

This combines the strengths of the previous two methods and is the default in modern deep
learning.

Why mini-batches are standard

  • efficient on GPUs,

  • smoother than pure SGD,

  • more frequent updates than full batch GD.

21) Momentum, RMSProp, Adam, and AdamW

Plain SGD can be slow or oscillatory. Modern optimizers improve the update rule.

Momentum

Momentum accumulates a moving average of past gradients:

                                       vt = βvt−1 + (1 −β)∇θJt,

                                              θt = θt−1 −αvt.

Intuition:

  • accelerates movement in consistent directions,

  • reduces oscillation in steep valleys.

                                        20

## Page 21

EECE 490 – Machine Learning                                                Spring 2026

RMSProp

RMSProp keeps a moving average of squared gradients:

                                      st = βst−1 + (1 −β) ∇θJt 2,

                                  α
                                        θt = θt−1 − √st + ϵ∇θJt.

It scales each parameter’s update adaptively.

Adam

Adam combines momentum and RMSProp:

                        mt = β1mt−1 + (1 −β1)∇θJt,

                                    vt = β2vt−1 + (1 −β2) ∇θJt 2.

Bias-corrected forms:
                              mt                 vt
                                    ˆmt =            ,         ˆvt =            .
                                 1 −βt1          1 −βt2

Update:
                                                           ˆmt
                                          θt = θt−1 −α √ˆvt + ϵ.

Adam is widely used because it is robust and easy to tune.

AdamW

AdamW decouples weight decay from the adaptive gradient step. This is often preferable when
using L2-like regularization in modern deep networks.

Which optimizer is best?

There is no universal winner:

  • Adam often trains quickly and works well out of the box,

  • SGD with momentum can sometimes generalize better after careful tuning,

  • AdamW is popular in Transformers and many modern architectures.

22) Learning rate schedules

A constant learning rate is not always ideal. It is common to change it during training.

                                        21

## Page 22

EECE 490 – Machine Learning                                                Spring 2026

Time-based decay

A simple schedule is:
                                         α0
                                    αt =                                      1 + decay · t.

Step decay

Reduce the learning rate by a factor at fixed times:

                              αt = α0 · γ⌊t/T⌋,    0 < γ < 1.

Cosine annealing (external expansion)

A common modern schedule is:

                                  1                     πt
                        αt = αmin + 2(α0 −αmin)  1 + cos  T       .

Warmup (external expansion)

Some very large models benefit from warmup:  start with a small learning rate, increase it
gradually for a short phase, then decay it.

Why schedules help

Early in training, larger steps can speed up learning. Later, smaller steps help refine the solution
and reduce oscillation.

23) Batch normalization and normalization layers

Batch normalization was introduced to stabilize and accelerate training.

Main idea

For a neuron’s pre-activations z within a batch:

                        mB               mB                          1                   1
                 µB =  X z(i),    σ2B =  X  z(i) −µB 2.
                 mB           mB                                   i=1                     i=1

Normalize:
                                                          z(i) −µB                                                              ˆz(i) =                .
                      q σ2B + ϵ

Then apply a learnable affine transform:

                                                 y(i) = γˆz(i) + β.

                                        22

## Page 23

EECE 490 – Machine Learning                                                Spring 2026

Why not just normalize and stop?

Because the network may want a non-zero mean or different scale. The learnable parameters γ
and β restore flexibility.

Benefits

  • more stable activation distributions,

  • faster training,

  • often allows larger learning rates,

  • mild regularization effect.

Training vs inference

During training, batch statistics are used.  During inference, running averages accumulated
during training are used.

Other normalization methods (external expansion)

  • LayerNorm: common in Transformers,

  • InstanceNorm: used in some vision and style-transfer tasks,

  • GroupNorm: useful when batch sizes are small.

24) Regularization techniques

Deep networks can overfit, especially with limited data. Regularization combats this.

L2 regularization / weight decay

Add a penalty to the objective:

                                                                  2                                   λ
                X W l                                                                                               .                                  Jreg = J +
                             2m        F
                                                                                                l

This discourages large weights and smooths the function represented by the network.

L1 regularization

                                   λ
                                  Jreg = J +                X X |W ij|.l                       m
                                                                                              l    i,j

L1 encourages sparsity and can push some weights exactly to zero.

                                        23

## Page 24

EECE 490 – Machine Learning                                                Spring 2026

Dropout

During training, each activation is independently zeroed with probability p:

                                                                       ˜al = ml ⊙al,

where the mask entries satisfy
                            mlj ∼Bernoulli(1 −p).

Intuition:

  • prevents co-adaptation,

  • behaves like training many subnetworks,

  • improves robustness.

Modern implementations often use inverted dropout, scaling activations during training so
that no scaling is needed at test time.

Label smoothing (external expansion)

Instead of hard one-hot labels, use slightly softened targets, for example:

                                       [0, 1, 0] →   [0.05, 0.90, 0.05].

This can improve calibration and reduce overconfidence.

Gradient clipping (external expansion)

If gradients become too large, clip them:

                                                 c
                                   g ←                                      max(c, ∥g∥)g.

This is especially useful in recurrent networks.

25) Data augmentation

If getting more data is hard, we can often create modified versions of existing data.

For images

Common augmentations:

  • horizontal and vertical flips,

  • crops,

  • rotations,

                                        24

## Page 25

EECE 490 – Machine Learning                                                Spring 2026

  • translations,

  • brightness and contrast changes,

  • zoom,

  • random noise,

  • color jitter.

For tabular data

Data augmentation is harder, but possible in some cases through:

  • noise injection,

  • mixup-like interpolation,

  • synthetic minority generation,

  • domain-specific simulation.

For text

Augmentation may use:

  • synonym replacement,

  • back-translation,

  • masking,

  • paraphrasing.

Why augmentation works

Augmentation tells the model which transformations should not change the label. It effectively
enlarges the training distribution and improves robustness.

Warning

Only apply augmentations that preserve the label semantics. For example, flipping an image of
a digit may or may not preserve its label depending on the dataset.

26) Why feed-forward networks are not enough for every problem

A fully connected network treats the input as a flat vector. This works, but it ignores useful
structure.

                                        25

## Page 26

EECE 490 – Machine Learning                                                Spring 2026

Images

An image has spatial structure. Neighboring pixels are related. Translating an object in the
image should not completely change the meaning. A plain feed-forward network ignores this
spatial locality and usually needs far too many parameters.

Sequences

Language and time series have temporal dependencies. The meaning of the current token or
measurement often depends on previous ones. A plain feed-forward network has no native
memory.

Graphs and sets

Some problems involve relationships between entities or order-invariant collections. These struc-
tures require architectures adapted to them.

Conclusion

Deep learning is not one model; it is a family of architectures chosen to match the structure of
the data:

  • MLPs for generic/tabular settings,

  • CNNs for images,

  • RNNs / LSTMs / GRUs for sequences,

  • Transformers for long-range sequence modeling,

  • GNNs for graph data.

27) Images as tensors and major computer vision tasks

What is an image?

A grayscale image is a matrix:
                      X ∈RH×W .

A color RGB image is a 3D tensor:
                     X ∈RH×W×3.

Each pixel has channel values such as red, green, and blue intensities.

                                        26

## Page 27

EECE 490 – Machine Learning                                                Spring 2026

Why computer vision is hard

Real images vary in:

  • position,

  • scale,

  • orientation,

  • lighting,

  • background,

  • occlusion.

A good model must recognize meaningful content despite these changes.

Typical computer vision tasks

  • Image classification: what object category is present?

  • Object detection: what objects are present and where?

  • Segmentation: which pixels belong to which object?

  • Keypoint detection: where are important landmarks?

  • Face verification / recognition: are two faces the same person?

Computer vision vs image processing

  • Image processing: image →image.

  • Computer vision: image →content or decision.

Image processing can be part of computer vision, but not every image-processing pipeline is
computer vision.

28) Convolution: the building block of CNNs

A convolution applies a small filter (kernel) over an image to detect a local pattern.

2D convolution intuition

Suppose:
                      X ∈RH×W

is the image and
                      K ∈Rk×k

is a filter.

                                        27

## Page 28

EECE 490 – Machine Learning                                                Spring 2026

We slide K over the image. At each location, we compute an element-wise multiplication and
sum:
                                          k   k
                                        Yi,j = X X Ku,vXi+u−1,j+v−1.
                                  u=1 v=1

The output Y  is called a feature map.

What filters detect

Depending on the kernel values, a filter can respond strongly to:

  • vertical edges,

  • horizontal edges,

  • blobs,

  • textures,

  • corners,

  • more abstract patterns in deeper layers.

Why convolution is powerful

  • local connectivity: each neuron looks at a small local region,

  • parameter sharing: the same filter is reused across all image locations,

  • translation equivariance:  if a pattern shifts in the image, the activation shifts corre-
      spondingly.

This is much more efficient than flattening the image and using a huge fully connected layer.

29) Convolution hyperparameters: kernel size, padding, stride

Kernel size

Common choices are:
                                3 × 3,  5 × 5,  7 × 7.

Smaller kernels are often preferred because stacking several 3 × 3 convolutions can achieve a
large effective receptive field with fewer parameters and more nonlinearity.

Padding

Without padding, output feature maps shrink because border locations do not receive full
coverage.

If padding size is P, we add P rows/columns (usually zeros) around the input.

Benefits:

                                        28

## Page 29

EECE 490 – Machine Learning                                                Spring 2026

  • preserves border information,

  • controls output spatial size.

Stride

Stride S is the number of pixels by which the kernel moves each step.

  • S = 1: dense scanning,

  • S = 2: downsampling by skipping positions.

Output size formula

For one spatial dimension:
                         N + 2P −K
                           output size =         + 1.
                                     S

For height and width:
              H + 2P −K         W + 2P −K
               Hout =         + 1,    Wout =          + 1.
                      S                       S

Example

If an image is 32 × 32, kernel size is 3, padding is 1, and stride is 1, then:

                                      32 + 2(1) −3
                        Hout = Wout =          + 1 = 32.
                                           1

So the spatial size is preserved.

30) Convolutional layers, multiple filters, and channels

One filter gives one feature map. A full convolutional layer uses many filters.

Multiple filters

If a layer uses F filters, it produces F output feature maps. These maps are stacked as channels:
                            Y ∈RHout×Wout×F .

Multi-channel input

For an RGB image:
                     X ∈RH×W×3.

Each filter must span the full input depth:
                     K ∈Rk×k×3.

The filter response sums across channels as well.

                                        29

## Page 30

EECE 490 – Machine Learning                                                Spring 2026

Parameter count

For a convolutional layer with:

  • kernel size k × k,

  • Cin input channels,

  • Cout output channels,

the number of weights is:
                                        k2CinCout,

plus usually Cout biases.

This is dramatically smaller than a fully connected layer operating on the flattened image.

Receptive field

The receptive field of a neuron is the portion of the input image that influences it. As layers
stack, receptive fields grow:

  • early layers see small local patterns,

  • deeper layers see larger, more semantic regions.

31) Pooling and downsampling

After convolutions, we often reduce spatial resolution.

Max pooling

A max-pooling layer takes the maximum over a local region, for example a 2 × 2 window:

                                               Yi,j =  max  Xu,v.
                                                     (u,v)∈Ri,j

This keeps the strongest local response.

Average pooling

Average pooling uses:
                                     1
                                           Yi,j =   X   Xu,v.
                                               |Ri,j|
                                                         (u,v)∈Ri,j

                                        30

## Page 31

EECE 490 – Machine Learning                                                Spring 2026

Why pooling helps

  • reduces spatial size and memory,

  • increases effective receptive field,

  • adds some robustness to small translations,

  • reduces computation in later layers.

Modern note

Some modern CNNs use strided convolutions instead of explicit pooling, or use global average
pooling near the end to replace large fully connected heads.

32) Putting it together: a convolutional neural network

A CNN is typically organized as:

   1. input image,

   2. convolution,

   3. activation,

   4. optional normalization,

   5. optional pooling,

   6. repeat several times,

   7. flatten or global pooling,

   8. fully connected classifier,

   9. output layer.

Typical block

A common block is:
                      Conv →BatchNorm →ReLU →Pool.

What CNNs learn

  • shallow layers: edges and color contrasts,

  • intermediate layers: textures and parts,

  • deep layers: class-specific semantic features.

                                        31

## Page 32

EECE 490 – Machine Learning                                                Spring 2026

Why CNNs beat plain FFNNs on images

  • far fewer parameters,

  • exploit spatial locality,

  • natural feature extraction,

  • better inductive bias for vision.

33) Famous CNN architectures and what they taught us

AlexNet

AlexNet was a landmark model in 2012 that demonstrated the power of deep CNNs on ImageNet.
Key ingredients included:

  • ReLU activations,

  • dropout,

  • GPU training,

  • data augmentation.

VGG

VGG showed that a very simple pattern of repeated 3×3 convolutions can work extremely well.
It is deep but conceptually clean.

Inception / GoogLeNet

Inception introduced parallel branches with multiple filter sizes so the network could capture
information at different scales.

ResNet

ResNet introduced skip connections:

                                      al+1 = F(al) + al.

These residual connections make very deep networks easier to optimize and help fight vanishing
gradients.

DenseNet, EfficientNet, ConvNeXt (external expansion)

  • DenseNet: dense connectivity between layers.

  • EfficientNet: principled scaling of depth, width, and resolution.

  • ConvNeXt: a modernized CNN design inspired partly by Transformer-era practices.

                                        32

## Page 33

EECE 490 – Machine Learning                                                Spring 2026

Big lesson from these models

Architecture matters. Small structural ideas such as residual paths, normalization, or better
scaling strategies can produce major performance gains.

34) Transfer learning

Transfer learning reuses knowledge learned on a large source dataset for a new target task.

Why it works

Early and middle layers of large pretrained networks often learn general features:

  • edges,

  • textures,

  • shapes,

  • useful high-level visual patterns.

These can transfer to a new task, especially when the target dataset is small.

Common strategies

1. Use the model directly as a classifier

Feed new data into a pretrained model and use its existing predictions.

2. Use it as a fixed feature extractor

Freeze the pretrained network, compute features, and train a new classifier on top.

3. Fine-tune part of the network

Freeze early layers and train later layers plus a new task head.

4. Full fine-tuning

Initialize from pretrained weights and train the whole network carefully, usually with a small
learning rate.

When transfer learning is especially valuable

  • limited labeled data,

  • expensive training from scratch,

  • target problem similar to the pretraining domain.

                                        33

## Page 34

EECE 490 – Machine Learning                                                Spring 2026

Caution

If the source and target domains are very different, transfer may be less helpful or even harmful.
This is sometimes called negative transfer.

35) Object localization, detection, IoU, and non-max suppression

Localization

Localization predicts:

  • the class,

  • the location of the object.

A bounding box is often parameterized by:

                                            (x, y, w, h),

where (x, y) may be the center and w, h are width and height.

Detection

Object detection generalizes localization to possibly multiple objects. The model must answer:

  • what objects are present?

  • where are they?

Intersection over Union (IoU)

A common box-quality measure is

                                  Area of Intersection
                           IoU =                                 .
                                    Area of Union

Interpretation:

  • IoU close to 1: predicted box matches the target well,

  • IoU close to 0: poor overlap.

Non-max suppression (NMS)

Detectors often produce many overlapping boxes for the same object. NMS keeps the best box
and suppresses nearby lower-confidence boxes.

A typical procedure:

   1. keep the highest-confidence box,

   2. remove boxes with IoU above a threshold with that box,

   3. repeat.

                                        34

## Page 35

EECE 490 – Machine Learning                                                Spring 2026

Evaluation note: mAP (external expansion)

Object detectors are often evaluated using mean Average Precision (mAP) across classes
and IoU thresholds. It balances localization and classification quality.

36) YOLO: You Only Look Once

YOLO is a family of real-time object detectors.  Its key idea is to treat detection as a single
end-to-end prediction problem instead of a slower multi-stage pipeline.

Basic intuition

A CNN processes the full image and predicts:

  • whether an object exists,

  • its class probabilities,

  • its box coordinates.

Grid-cell intuition from introductory explanations

An image can be conceptually divided into cells. For each cell, the model may predict:

                             Pc,   class scores,   x,   y,  w,   h.

Here:

  • Pc is objectness / probability that an object is present,

  • class scores tell which object class is likely,

  • (x, y, w, h) define the bounding box.

Why YOLO became popular

  • fast,

  • end-to-end trainable,

  • strong performance in real-time applications.

Modern note

Later YOLO versions introduced many improvements: anchor boxes, feature pyramids, better
losses, better backbones, and stronger training techniques. The name “YOLO” now refers to a
large family of detection models rather than one fixed architecture.

                                        35

## Page 36

EECE 490 – Machine Learning                                                Spring 2026

37) Face recognition, embeddings, and Siamese networks

Face recognition is often easier to solve as an embedding or similarity problem rather than
a standard many-class classifier.

Verification vs identification

  • Verification: are these two faces the same person?

  • Identification: whose face is this among many candidates?

Verification is a 1:1 comparison. Identification is a 1:K search problem.

Embedding approach

A CNN maps an image x to an embedding:

                                      f(x) ∈Rd.

Then similarity is measured by a distance such as:

                                d(x1, x2) = ∥f(x1) −f(x2)∥2 .

Decision rule:
                                d(x1, x2) ≤τ ⇒same identity,

otherwise different.

Siamese networks

A Siamese network uses two identical branches with shared weights to process two inputs:

  • branch 1 computes f(x1),

  • branch 2 computes f(x2),

  • the distance between embeddings is used for the final decision.

Contrastive and triplet losses (external expansion)

Beyond simple distance thresholding, embeddings are often trained with:

  • contrastive loss,

  • triplet loss.

Triplet learning encourages:

                     d(anchor, positive) + margin < d(anchor, negative).

This helps the network organize the embedding space meaningfully.

                                        36

## Page 37

EECE 490 – Machine Learning                                                Spring 2026

38) Sequence modeling: RNNs, LSTMs, and GRUs

The slides hint that some outputs depend not only on the current input but also on previous
ones. This is the central challenge of sequence modeling.

Vanilla RNN

A simple recurrent neural network updates a hidden state:

                                 ht = ϕ(Wxxt + Whht−1 + bh),

                                           yt = g(Wyht + by).

Here:

  • xt is the input at time t,

  • ht is the memory state,

  • yt is the output.

Why RNNs matter

RNNs were designed for:

  • text,

  • speech,

  • time series,

  • any sequential signal where order matters.

Main difficulty

When backpropagating through many time steps, gradients can vanish or explode. This makes
long-range dependencies hard to learn.

LSTM and GRU

LSTMs and GRUs introduce gates that control what to:

  • remember,

  • forget,

  • expose.

This improves the ability to model long-term dependencies.

                                        37

## Page 38

EECE 490 – Machine Learning                                                Spring 2026

Historical note

RNNs and LSTMs were extremely important before Transformers became dominant. They are
still useful in lightweight or specialized sequence tasks.

39) Attention, Transformers, and large language models

Large language models are a major deep learning application today. Their core architecture is
the Transformer.

Self-attention idea

Instead of processing tokens strictly one after another like a classical RNN, attention lets each
token look at other tokens directly.

The core operation is:

                                  QKT !
                        Attention(Q, K, V ) = softmax  √dk   V.

Here:

  • Q = queries,

  • K = keys,

  • V = values.

Why Transformers are powerful

  • parallelizable over tokens,

  • good at capturing long-range dependencies,

  • scale very well with data and computation.

Transformer block

A typical block includes:

  • multi-head self-attention,

  • residual connection,

  • normalization,

  • feed-forward network.

What is a large language model?

A large language model (LLM) is generally a very large neural network, often Transformer-based,
trained on huge text corpora with a self-supervised objective such as next-token prediction.

                                        38

## Page 39

EECE 490 – Machine Learning                                                Spring 2026

Why LLMs fit inside deep learning

They are simply deep neural networks trained at massive scale. The principles are the same:

  • forward pass,

  • loss,

  • backpropagation,

  • optimization,

  • regularization,

  • transfer learning / finetuning.

Important limitations

LLMs are powerful but can still:

  • inherit bias from data,

  • hallucinate facts,

  • be computationally expensive,

  • require careful evaluation and safety controls.

40) Common training and debugging problems

Many deep learning failures are not due to a bad idea, but due to implementation or data issues.

Loss does not decrease

Possible causes:

  • learning rate too high or too low,

  • wrong loss for the task,

  • wrong output activation,

  • bad initialization,

  • data not normalized,

  • gradients not flowing.

                                        39

## Page 40

EECE 490 – Machine Learning                                                Spring 2026

Training accuracy high, validation accuracy poor

Likely overfitting. Try:

  • more data or augmentation,

  • stronger regularization,

  • smaller model,

  • early stopping.

Validation and training are both poor

Likely underfitting or optimization failure. Try:

  • larger model,

  • train longer,

  • better optimizer,

  • improved features or preprocessing,

  • check labels.

Exploding gradients

Typical remedies:

  • lower learning rate,

  • gradient clipping,

  • better initialization,

  • normalization,

  • residual connections.

Dying ReLU

Try:

  • lower learning rate,

  • Leaky ReLU or GELU,

  • better initialization.

                                        40

## Page 41

EECE 490 – Machine Learning                                                Spring 2026

Data leakage

Common leakage mistakes:

  • fitting scalers on all data,

  • using test images during augmentation pipeline setup,

  • tuning hyperparameters on the test set.

41) Practical checklist before training a deep model

  • Is the task clearly defined: regression, binary classification, multi-class classification, seg-
     mentation, detection, sequence modeling?

  • Is the output layer consistent with the task?

  • Is the loss function consistent with the output?

  • Is the dataset split into train / validation / test?

  • Are preprocessing statistics fit on the training set only?

  • Are labels clean and correctly encoded?

  • Is the batch size compatible with hardware memory?

  • Is the learning rate reasonable?

  • Is initialization appropriate for the activation?

  • Are you monitoring both training and validation curves?

  • Is the metric suitable for the real application?

  • Have you checked a few predictions manually?

This checklist prevents many beginner and intermediate mistakes.

42) Formula cheat sheet

Artificial neuron
                                z = wTx + b,    a = g(z).

Layer forward pass
                                    zl = W lal−1 + bl,      al = gl(zl).

Sigmoid
                                1
                       σ(z) =             ,     σ′(z) = σ(z) 1 −σ(z)  .
                             1 + e−z

                                        41

## Page 42

EECE 490 – Machine Learning                                                Spring 2026

Tanh
                                   tanh′(z) = 1 −tanh2(z).

ReLU
                             ReLU(z) = max(0, z).

Softmax
                                                                 ezi
                                  softmax(z)i =               .
                           PKj=1 ezj

MSE
                                      1 m
                         LMSE = X(ˆy(i) −y(i))2.
                     m
                                               i=1

Binary cross-entropy

                      m
           X h y(i) log ˆy(i) + (1 −y(i)) log(1 −ˆy(i))i .               LBCE = −1
               m
                                   i=1

Categorical cross-entropy

                             m K
                        LCE = −1               X X y(i)k  log ˆy(i)k  .                     m
                                              i=1 k=1

Gradient descent
                                     θ ←θ −α∇θJ .

Backpropagation
                               δL = ∇aLJ ⊙gL ′(zL),
                                        δl = (W l+1)Tδl+1 ⊙gl ′(zl),

                      ∂J             ∂J
                     = δl(al−1)T,     = δl.
                  ∂W l                   ∂bl

He initialization
                                             2
                                 Wij ∼N   0,         .
                                                      nin

Batch normalization
                                   z −µB
                                                  ˆz =               ,    y = γˆz + β.
                 q σ2B + ϵ

Convolution output size

              H + 2P −K         W + 2P −K
               Hout =         + 1,    Wout =          + 1.
                      S                       S

IoU
                                           Intersection Area
                            IoU =                             .
                                     Union Area

Self-attention
                                  QKT !
                        Attention(Q, K, V ) = softmax  √dk   V.

                                        42

## Page 43

EECE 490 – Machine Learning                                                Spring 2026

43) Big-picture recap

A good way to summarize chapter 7 is:

   1. A neuron computes a weighted sum plus bias and passes it through a nonlinear activation.

   2. Multiple layers form a neural network capable of learning hierarchical representations.

   3. Training uses forward propagation, a loss function, backpropagation, and an optimizer.

   4. Practical success depends heavily on preprocessing, initialization, optimization, normal-
      ization, and regularization.

   5. Feed-forward networks work for many tasks, but specialized architectures are better for
      structured data:

    • CNNs for images,

    • RNNs and Transformers for sequences,

    • Siamese models for similarity learning.

   6. Transfer learning allows us to reuse large pretrained models and is one of the most effective
      practical tools in deep learning.

In one sentence: deep learning is representation learning with layered differentiable
models trained end-to-end by gradient-based optimization.

44) Further reading

For deeper study beyond introductory slides, these are excellent references:

  • Ian Goodfellow, Yoshua Bengio, and Aaron Courville, Deep Learning.

  • Christopher Bishop, Pattern Recognition and Machine Learning.

  • Simon Haykin, Neural Networks and Learning Machines.

  • Kaiming He et al., “Deep Residual Learning for Image Recognition”.

  • Alex Krizhevsky et al., “ImageNet Classification with Deep Convolutional Neural Net-
      works”.

  • Ashish Vaswani et al., “Attention Is All You Need”.

Closing intuition:

  • The mathematics of deep learning is built from simple parts:  linear algebra, nonlinear
      activations, calculus, and optimization.

  • The power comes from composition: many simple layers can produce very rich functions.

  • Good deep learning is not just about bigger models.  It is about the right architecture,
     the right data, the right training setup, and the right evaluation.

                                        43
