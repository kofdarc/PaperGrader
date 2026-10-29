# c1-notes

Text extracted from `c1-notes.pdf`. Figures and images are not included.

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

Notes: 1                                          Topic: Machine Learning Intuition

Data and the Learning Perspective

At the core of machine learning lies a simple but powerful idea: data is not random noise, but
the result of an underlying process.

For any real-world problem, we assume that there exists an unknown, optimal function

                                  f⋆: X →Y

that maps inputs x ∈X to outputs y ∈Y. This function represents the true relationship that
governs how the data was generated.

In practice, however, the function f⋆is never directly observable. Instead, we are given a finite
set of samples:
                                              {(x(i), y(i))}ni=1,

which are noisy observations of this underlying relationship.

The goal of machine learning is therefore not to recover f⋆exactly, but to learn an approximation

                                 h ≈f⋆

that performs well on unseen data.

Modeling the Unknown Function

To approximate the unknown function f⋆, we choose a family of functions (a model class),
such as linear functions, polynomials, or neural networks. The learning algorithm then searches
within this family for a function h that best fits the observed data.

This perspective highlights two key challenges in machine learning:

  • Limited data: we only observe a small subset of all possible inputs.

  • Noise and uncertainty: real-world data is imperfect and often corrupted.

A good model is one that captures the essential structure of f⋆skipping the noise in the data.

                                         1

## Page 2

EECE 490 — Machine Learning                                               Spring 2026

Example Dataset

Example Dataset and Learning Process

  Living Area (ft2)  House Price (1000$)
        2104                 400
        1600                 330
        2400                 369
        1416                 232
        3000                 540
        1985                 299
        1534                 315

                                         2
