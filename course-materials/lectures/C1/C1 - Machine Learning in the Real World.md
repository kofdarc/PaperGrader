# C1 - Machine Learning in the Real World

Text extracted from `C1 - Machine Learning in the Real World.pdf`. Figures and images are not included.

## Page 1

Fall 2026

EECE 490: Introduction to
Machine Learning

C1 - Machine Learning in the Real World

## Page 2

Course Syllabus

  C1: Machine Learning In the Real World
  C2: Preparing Data for Statistical Machine Learning Algorithms
  C3: Exploratory Data Analysis
  C4: Supervised Machine Learning Algorithms
  C5: Unsupervised Machine Learning Algorithms
  C6: Statistical Model Tuning and Testing
  C7: Deep Learning
  C8: Transformers & LLMs

EECE 490: Introduction to ML                                                                                                   2

## Page 3

Course Grading

 One main project throughout the semester

  Homework        15%

  Hackathon        10%

  Quizzes         20%

  Project          40%

   Final            15%

EECE 490: Introduction to ML                                                                                                   3

## Page 4

Course Grading

 One main project throughout the semester

  Homeworks One15%main project  Hackathon        10%

  Quizzes         20%  throughout the semester
  Project          40%

   Final            15%

EECE 490: Introduction to ML                                                                                                   4

## Page 5

Lecture format

  Starting next session:
     -  At the beginning of each session, I will take 2 minutes to review the key points
      from the previous lecture.
     -  At the end of each session, we will spend 5 minutes creating a mind map.
      This task will be done by a pre-assigned student.

  You are expected to treat the hands-on labs, lecture notes, problem sets and
  assignments as part of the learning material.

EECE 490: Introduction to ML                                                                                                   5

## Page 6

Course Prerequisites

  To get the most out of this course, students should have:
  ●  Basic knowledge of Python programming and familiarity with Google Colab.
  ●  A solid foundation in algebra and statistics, including concepts like matrices,
       functions, and probability.
  ●  A willingness to engage in self-directed learning, especially when exploring
     new tools or concepts.

EECE 490: Introduction to ML                                                                                                   6

## Page 7

Instructor

  ●  Ammar Mohanna

  ●  Office: RGB 405
  ●  Office Hours: MWF 12:00-13:30
  ●  Email: am288@aub.edu.lb

EECE 490: Introduction to ML                                                                                                   7

## Page 8

Teaching Assistant

  ●  Name: Ghada Al Danab
  ●  Email: gma51@mail.aub.edu

EECE 490: Introduction to ML                                                                                                   8

## Page 9

The AI Around Us

EECE 490: Introduction to ML                                                                                                   9

## Page 10

Welcome to the future

                                            Source: https://chat.openai.com
EECE 490: Introduction to ML                                                                                                  10

## Page 11

Welcome to the future

    Source: https://chat.openai.com
                                                                        Source: https://gemini.google.com/app

EECE 490: Introduction to ML                                                                                                         11

## Page 12

How does that work?

               How did we get here?

                 Where are we going?

EECE 490: Introduction to ML                                                                                                  12

## Page 13

Timeline of the AI Bloom

EECE 490: Introduction to ML                                                                                                  13

## Page 14

Early Theoretical work - The Turing Test

EECE 490: Introduction to ML                                                                                                  14

## Page 15

Dartmouth Conference 1956

EECE 490: Introduction to ML                                                                                                  15

## Page 16

Expert Systems

EECE 490: Introduction to ML                                                                                                  16

## Page 17

Neural Networks

EECE 490: Introduction to ML                                                                                                  17

## Page 18

1990s: Shift to Trainable Systems

EECEEECE 490:490: IntroductionIntroduction toto MLML                                                                                                  18

## Page 19

Early 2000s: Surge of data

EECE 490: Introduction to ML                                                                                                  19

## Page 20

2010s: Deep Learning Breakthroughs, AlexNet

EECE 490: Introduction to ML                                                                                                  20

## Page 21

2010s: Deep Learning Breakthroughs

EECE 490: Introduction to ML                                                                                                  21

## Page 22

2010s: Deep Learning Breakthroughs

EECE 490: Introduction to ML                                                                                                  22

## Page 23

2016: AlphaGo Victory

  AlphaGo is a landmark AI program by Google DeepMind that mastered the ancient Chinese board
  game Go, defeating world champions like Lee Sedol in 2016, a feat long thought impossible for AI
  due to the game's immense complexity.

EECE 490: Introduction to ML                                                                                                  23

## Page 24

2017: Transformer Architecture

EECE 490: Introduction to ML                                                                                                  24

## Page 25

Transformer Architecture lead to GPT 3

EECE 490: Introduction to ML                                                                                                  25

## Page 26

2022: Breakthrough of LLMs

EECE 490: Introduction to ML                                                                                                  26

## Page 27

The difference between AI, ML, and DL

EECE 490: Introduction to ML                                                                                                  27

## Page 28

The difference between AI, ML, and DL
 Chess Bot Example

EECE 490: Introduction to ML                                                                                                  28

## Page 29

Machine Learning and Importance of Data

EECE 490: Introduction to ML                                                                                                  29

## Page 30

Role of Data in Machine Learning

  Data is the fuel that powers machine learning algorithms. Without data, these
  algorithms cannot learn patterns, make predictions, or improve over time.

EECE 490: Introduction to ML                                                                                                  30

## Page 31

Role of Data in Machine Learning

  The quality, quantity, and relevance of the data directly influence the performance
  of machine learning models.

EECE 490: Introduction to ML                                                                                                  31

## Page 32

Role of Data in Machine Learning - Data Quality

  Accuracy of Predictions: When the data is clean,
   relevant, and representative of the problem domain,
  the model can learn effectively and make reliable
   predictions.

  Robustness: Models trained on high-quality data
  can generalize better to unseen data, which is crucial
   for real-world applications.

  Bias Reduction: Poor data quality can introduce
  biases that skew the model's predictions.

   Interpretability: Stakeholders can understand how
  and why certain predictions are made, fostering trust
   in the model.

EECE 490: Introduction to ML                                                                                                  32

## Page 33

Role of Data in Machine Learning - Data Quality

  For a machine learning model to learn, it
  has to be exposed to data during the
  “learning” or “training” phase. However, we
  can’t feed a model all existing data about a
  topic, so we take a subset that is called a
  ‘training set’.

  This training set, while a smaller version,
  should encapsulate the diversity and
  patterns present in the general population.

EECE 490: Introduction to ML                                                                                                  33

## Page 34

Role of Data in Machine Learning - Data Quality

  Having a large and diverse dataset can
  enhance learning and generalization.
  Data scarcity causes multiple problems
  which include:

  1.  Lack of generalizability.
  2.  Low accuracy.
  3.  Mismatch between model
      complexity and data size.

EECE 490: Introduction to ML                                                                                                  34

## Page 35

Role of Data in Machine Learning - Data Relevance

  Data relevance refers to the degree to which the data used in training a machine
  learning model is applicable to the problem being solved. Relevant data helps in
  capturing the underlying patterns and relationships that the model needs to learn. When
  data is relevant, it enhances the model's ability to generalize well to unseen data,
  thereby improving its predictive performance.

EECE 490: Introduction to ML                                                                                                  35

## Page 36

Data Relevance Example

  Goal: Predict whether a user will purchase a product based on their browsing
  behavior.

  You have a dataset of available information to use for training an ML model. From
  the list of available information, which is relevant to perform the task?

  Time spent on product pages, Number of items added to the cart, User’s birth
  year, Product’s average rating, Time of day the user is browsing, Device type
  (mobile/desktop), User's internet speed, Number of products in stock, User’s
  location (country/region), Previous purchase history, Total number of reviews for
  the product, Weather conditions during browsing

EECE 490: Introduction to ML                                                                                                  36

## Page 37

Types of Machine Learning

EECE 490: Introduction to ML                                                                                                  37

## Page 38

Types of Machine Learning

EECE 490: Introduction to ML                                                                                                  38

## Page 39

Supervised Learning Example Applications

EECE 490: Introduction to ML                                                                                                  39

## Page 40

Unsupervised Learning Example Applications

EECE 490: Introduction to ML                                                                                                  40

## Page 41

Reinforcement Learning Example Applications

EECE 490: Introduction to ML                                                                                                  41

## Page 42

Machine Learning Project Example

  Consider that we want to train a machine learning model to predict if an email is
 spam or not spam.

EECE 490: Introduction to ML                                                                                                  42

## Page 43

Machine Learning Project Example

  Before we think about what makes an email spam or not, we need to gather data
  to perform this analysis on.

EECE 490: Introduction to ML                                                                                                  43

## Page 44

Machine Learning Project Example

 Now that we have gathered data, we need to understand and explore it:

  Is the data of high quality?

  In this case, the data should be structured and labeled. There should not be any
  URLs, XML tags, and images inside the data. The emails should not all be too
  short and not all be too long.

  Is the dataset large enough?

  For the complex case for natural language processing, we need at least a few
  hundred samples.

  Is the information inside the dataset relevant?

  Are all the data samples emails, or are some of the data samples blog posts?

EECE 490: Introduction to ML                                                                                                  44

## Page 45

Machine Learning Project Example

  After exploring, filtering, and cleaning
  our data, we need to choose a model.

  Checklist:

   1.   Is this an unsupervised,
       supervised, or reinforcement
       learning problem?
   2.  What is the complexity of my
      task?
   3.  How big is my dataset?

EECE 490: Introduction to ML                                                                                                  45

## Page 46

Machine Learning Project Example

  At this point, we chose our machine learning model and trained it using or dataset.
  Now, what is left to do is ensure that the model output is accurate. If not, we would
  need to take a step or two backwards in the process.

EECE 490: Introduction to ML                                                                                                  46

## Page 47

Machine Learning Project Lifecycle

EECE 490: Introduction to ML                                                                                                  47

## Page 48

Ethics of Machine Learning

EECE 490: Introduction to ML                                                                                                  48

## Page 49

ML Ethical Considerations

EECE 490: Introduction to ML                                                                                                  49

## Page 50

ML Ethical Considerations: Bias

 AI-powered predictive policing tools used by some organizations in the criminal justice system
 are supposed to identify areas where crime is likely to occur. However, they often rely on
  historical arrest data, which can reinforce existing patterns of racial profiling and
 disproportionate targeting of minority communities.

EECE 490: Introduction to ML                                                                                                  50

## Page 51

ML Ethical Considerations: Privacy

  The AI service of Slack provides generative tools within the application for tasks like
  summarizing long conversations, finding answers to questions, and summarizing rarely visited
  channels. Researchers demonstrated how Slack’s AI can be tricked into leaking data from
  private channels via prompt injection.

EECE 490: Introduction to ML                                                                                                  51

## Page 52

ML Ethical Considerations: Accountability

 A Chevrolet dealership AI chatbot was tricked into
 offering a $76,000 Tahoe for just $1. A user easily
 manipulated the AI chatbot responses, proving that
 these customer-facing tools frequently present on
 websites can be exploited through simple prompts.

EECE 490: Introduction to ML                                                                                                  52

## Page 53

ML Ethical Considerations: Fairness

A Brookings Institution study highlighted how AI-based financial services can perpetuate
 socioeconomic inequalities in credit scoring. The study found that existing credit scores like
FICO are deeply correlated with race, with white homebuyers having an average credit
 score 57 points higher than Black applicants and 33 points higher than Hispanic applicants.

EECE 490: Introduction to ML                                                                                                  53

## Page 54

ML Ethical Considerations: Transparency

            AI interpretability aims for a core understanding of an AI
             model’s internal logic and why it produces certain outcomes.

            AI explainability focuses on making the decision process
             understandable and justifying results.

            AI transparency emphasizes overall clarity about how
           models are built and how decisions are made.

EECE 490: Introduction to ML                                                                                                  54

## Page 55

Thank you

EECE 490: Introduction to ML                                                                                                  55
