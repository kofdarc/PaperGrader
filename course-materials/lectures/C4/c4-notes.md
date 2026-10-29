# c4-notes

Text extracted from `c4-notes.pdf`. Figures and images are not included.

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

Notes: 3                     Topic: Supervised Learning — Linear & Logistic Regression

1) Supervised Learning Setup (the core template)

Supervised learning means we learn from labeled examples. We are given a dataset of input-
output pairs:
                                              {(x(i), y(i))}mi=1
and we want a model that predicts y from x well on unseen data.

Key idea: learning is an optimization problem. We choose:

  • a hypothesis/model hθ(x) (depends on parameters θ),

  • a loss function ℓ(·, ·) measuring error on one example,

  • a cost/objective J(θ) averaging loss over the dataset,

  • an algorithm to minimize J(θ) and find good θ.

Notation (vectorized, exam-friendly)

We often represent each example as a feature vector:
             x(i) ∈Rd,   y(i) ∈R (regression)  or   y(i) ∈{0, 1} (binary classification).

To include an intercept (bias) term, we augment:

                               " 1 #
                                               ˜x(i) =      ∈Rd+1,  θ ∈Rd+1.
                                               x(i)

Design matrix (stacking all inputs):

                    (˜x(1))T                  y(1) 
                                  (˜x(2))T                             y(2)
           X =          ∈Rm×(d+1),    y =     ∈Rm.
                                                                                                                                                      ...                                                                                                                                             ...                                                                                                                                                                                                                          
                               (˜x(m))T                        y(m)

Training / validation / test:

  • Train: fit parameters θ.

  • Validation: choose hyperparameters (e.g., λ).

  • Test: final unbiased evaluation.

                                         1

## Page 2

EECE 490 — Machine Learning                                               Spring 2026

2) Linear Regression (Regression)

Linear regression models a real-valued target as a linear function of the features.

Hypothesis (model)

                                      hθ(x) = θT˜x

Vector form over all samples:
                                                                  ˆy = Xθ.

Intuition: Linear regression tries to fit a hyperplane so that predictions ˆy are close to true y.

Loss and cost (Mean Squared Error)

For one example:
                                        1              2
                                             ℓ(ˆy(i), y(i)) =      ˆy(i) −y(i)    .
                                        2
Over the dataset:
                          1 m 1                   2    1
                    J(θ) = X    hθ(x(i)) −y(i)  =   ∥Xθ −y∥2 .
               m    2             2m
                                 i=1

Why the 12? It cancels nicely in derivatives.

Optimization 1: Gradient Descent

We minimize J(θ) by iteratively updating parameters in the direction that reduces the cost.

Gradient:
                                        1
                            ∇θJ(θ) = mXT(Xθ −y).

Update rule:
                                               1
                        θ ←θ −α∇θJ(θ) = θ −α · mXT(Xθ −y),
where α > 0 is the learning rate.

Important practical tip: feature scaling Gradient descent converges faster when features
are on similar scales:
                              xj ←xj −µj   (standardization).
                                      σj

Optimization 2: Closed-form Solution (Normal Equation)

If XTX is invertible:
                         θ⋆= (XTX)−1XTy.

Notes:

  • Works well for small to medium feature counts.

  • If XTX is not invertible (redundant features), use a pseudo-inverse or regularization.

                                         2

## Page 3

EECE 490 — Machine Learning                                               Spring 2026

Probabilistic Interpretation (why MSE makes sense)

Assume:
                              y = θT˜x + ε,   ε ∼N(0, σ2).

Then maximizing likelihood of the observed data is equivalent to minimizing MSE. So MSE is
not random: it matches a Gaussian noise assumption.

Regularization (fighting overfitting)

When features are many (or data is limited), the model can overfit. Regularization discourages
large parameters.

Ridge / L2 regularization:

                                  1            λ   d
                           J(θ) =   ∥Xθ −y∥2 +  X θ2j                        2m         2m
                                                         j=1

We typically do not regularize θ0 (bias).

Effect:

  • reduces variance, improves generalization,

  • shrinks weights smoothly toward zero,

  • helps when features are correlated.

Lasso / L1 regularization (conceptually): encourages sparsity (some weights become ex-
actly zero).

Evaluation for Regression

Common metrics:

  • MAE:                1 Pmi=1 |ˆy(i) −y(i)|         m

  • MSE:               1 Pmi=1(ˆy(i) −y(i))2        m
        √
  • RMSE:  MSE (same unit as y)

  • R2 (variance explained): useful but can be misleading in some settings

Residual sanity-check: Plot residuals (ˆy−y) vs.  ˆy. Patterns can indicate missing nonlinearity
or heteroscedasticity.

3) Logistic Regression (Binary Classification)

Despite the name, logistic regression is a classification algorithm.

                                         3

## Page 4

EECE 490 — Machine Learning                                               Spring 2026

Goal and idea

Binary classification:
                                      y ∈{0, 1}.

We want:
                                  hθ(x) ≈P(y = 1 | x).

Logistic regression uses a linear score:
                                         z = θT˜x

then squashes it into a probability using the sigmoid function:
                                            1
                                    σ(z) =             .
                                         1 + e−z

Hypothesis:
                                    hθ(x) = σ(θT˜x).

Decision boundary (geometry intuition)

We predict class 1 when:
                      hθ(x) ≥0.5 ⇐⇒σ(θT˜x) ≥0.5 ⇐⇒θT˜x ≥0.

So the decision boundary is:
                                              θT˜x = 0,

a line/plane/hyperplane in feature space.

Log-odds interpretation (why it’s so popular)

Define odds:
                                 P(y = 1|x)
                                 P(y = 0|x).
Logistic regression makes the log-odds linear:

                                       hθ(x)                                    log        = θT˜x.
                                   1 −hθ(x)
This gives interpretability: each feature weight shifts log-odds by a linear amount.

Loss and cost (Cross-Entropy / Logistic Loss)

If we used MSE here, optimization becomes awkward and can lead to poor learning behavior.
Instead we use cross-entropy:

Per example loss:

                        ℓ(ˆy, y) = −[y log(ˆy) + (1 −y) log(1 −ˆy)]  where ˆy = hθ(x).

Cost over dataset:
                     1 m
              J(θ) = X − h y(i) log(hθ(x(i))) + (1 −y(i)) log(1 −hθ(x(i)))i .
            m
                           i=1

Key property: J(θ) is convex for logistic regression, so gradient descent does not get stuck in
bad local minima.

                                         4

## Page 5

EECE 490 — Machine Learning                                               Spring 2026

Gradient and gradient descent

Let ˆy = σ(Xθ) (applied elementwise). Then:

                                         1
                             ∇θJ(θ) = mXT(ˆy −y).
Update:
                                         1
                                θ ←θ −α · mXT(ˆy −y).

Notice the gradient form looks like linear regression, but ˆy is produced by a sigmoid.

Regularization (critical for classification too)

L2-regularized logistic regression:

                              1 m               λ   d
                        J(θ) = X ℓ(hθ(x(i)), y(i)) +  X θ2j.                 m              2m
                                       i=1                     j=1

Intuition:

  • discourages overconfident boundaries driven by noise,

  • improves generalization,

  • helps when features are high-dimensional.

From Binary to Multiclass

Two common strategies:

  • One-vs-Rest (OvR): train K binary classifiers, pick the largest predicted probability.

  • Softmax Regression: a single model producing a probability distribution over K classes
    (common in neural nets).

Evaluation for Classification (don’t rely only on accuracy)

Confusion matrix terms:

  • True Positive (TP), False Positive (FP), True Negative (TN), False Negative (FN)

Metrics:
                               TP + TN
                          Accuracy =
                           TP + TN + FP + FN
                          TP             TP
                        Precision =                 ,   Recall =
                        TP + FP         TP + FN
                                   2 · Precision · Recall
                             F1 =
                                         Precision + Recall

Threshold matters: Default threshold is 0.5, but in imbalanced problems (rare positive class),
you often adjust the threshold to trade off precision vs recall.

Also useful:

                                         5

## Page 6

EECE 490 — Machine Learning                                               Spring 2026

  • ROC curve and AUC (good general signal)

  • Precision-Recall curve (often better for strong class imbalance)

4) Linear vs Logistic Regression (quick mental model)

   Linear Regression                   Logistic Regression
   Predicts continuous y ∈R                Predicts class probability P(y = 1|x)
   Model: θT˜x                           Model: σ(θT˜x)
   Loss: squared error                       Loss: cross-entropy
   Metric: RMSE/MAE                    Metric: precision/recall/F1/AUC
    Sensitive to outliers in y                  Sensitive to mislabeled points near boundary

5) Common Pitfalls + Practical Tips (what actually saves you in exams and
projects)

1) Data leakage Never standardize using the full dataset. Fit scaling on train only, apply to
val/test.

2) Overfitting Symptoms: training error low, validation error high. Fix: regularization, more
data, simpler features, early stopping.

3) Underfitting Symptoms: both training and validation errors high.  Fix: add features,
nonlinear transformations, reduce regularization, train longer.

4) Feature engineering Linear/logistic models can learn nonlinear relationships if you provide
nonlinear features:
                             ϕ(x) = [x1, x2, x21, x1x2,  . . .]

The model stays linear in parameters, but becomes nonlinear in original inputs.

5) Class imbalance (logistic) Accuracy can lie. Use F1 / PR curve and tune threshold.

6) Formula Cheat Sheet (super fast review)

Linear regression:

                                   1                    1
               hθ(x) = θT˜x,  J(θ) =   ∥Xθ −y∥2 ,  ∇J =        −y)                         2m             mXT(Xθ

Logistic regression:
                                                    1
                            hθ(x) = σ(θT˜x),  σ(z) =
                                                  1 + e−z
               1 m                                             1
        J(θ) = X − h y(i) log(ˆy(i)) + (1 −y(i)) log(1 −ˆy(i))i ,  ∇J =      −y)        m                                          mXT(ˆy
                    i=1

Closing intuition: Linear regression learns a best-fit line for values. Logistic regression learns
a best-fit boundary for probabilities.

                                         6
