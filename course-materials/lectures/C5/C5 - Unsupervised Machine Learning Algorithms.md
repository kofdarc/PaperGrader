# C5 - Unsupervised Machine Learning Algorithms

Text extracted from `C5 - Unsupervised Machine Learning Algorithms.pdf`. Figures and images are not included.

## Page 1

Fall 2026

EECE 490: Introduction to
Machine Learning

C5 - Unsupervised Machine Learning Algorithms

## Page 2

What is Unsupervised Machine Learning (UML)?

  Previously, in supervised machine learning, we were dealing with labeled data. This
  means that we were training the model to predict a specified output feature.

  Alternatively, unsupervised machine learning uses unlabeled data. The purpose is not to
  perform a prediction, but to understand, analyze, and cluster the data.

EECE 490: Introduction to ML                                                                                                   2

## Page 3

What is Unsupervised Machine Learning (UML)?

  Unsupervised learning works with data that has no predefined labels or categories. The
  primary goal is to explore the underlying structure of the data, allowing the model to
  learn from the data itself.

EECE 490: Introduction to ML                                                                                                   3

## Page 4

Applications of
       Unsupervised Machine
              Learning

EECE 490: Introduction to ML                                                                                                   4

## Page 5

Customer Segmentation in Marketing

  Identify customer groups based on purchasing behavior, demographics, and online activity.

  Example:

     -  Amazon
     -  Ali Express

EECE 490: Introduction to ML                                                                                                   5

## Page 6

Customer Segmentation in Marketing

  The benefits of using UML to segment customers:

     -  Tailored marketing campaigns
     -  Improved customer service and targeted promotions
     -  Enhanced customer experience and retention

EECE 490: Introduction to ML                                                                                                   6

## Page 7

Anomaly Detection in Cybersecurity

EECE 490: Introduction to ML                                                                                                   7

## Page 8

Anomaly Detection in Cybersecurity

  The benefits of using UML in cybersecurity:

     -  Early detection of cyber-attacks and fraud
     -  Real-time monitoring of network activity
     -  Reduced false-positive rates by learning normal behavior patterns

EECE 490: Introduction to ML                                                                                                   8

## Page 9

Big Data Analysis

  Reduce high-dimensional data to lower dimensions for visualization and analysis.

EECE 490: Introduction to ML                                                                                                   9

## Page 10

Types of Unsupervised
         Machine Learning
             Algorithms

EECE 490: Introduction to ML                                                                                                  10

## Page 11

Clustering Algorithms

EECE 490: Introduction to ML                                                                                                         11

## Page 12

Clustering

  Clustering is a method of finding similarity groups that are called clusters.

   It groups data instances that are similar to (near) each other in one cluster and data
  instances that are very different (far away) from each other into different clusters.

EECE 490: Introduction to ML                                                                                                  12

## Page 13

Clustering

EECE 490: Introduction to ML                                                                                                  13

## Page 14

Applications of clustering algorithms

EECE 490: Introduction to ML                                                                                                  14

## Page 15

Applications of clustering algorithms

EECE 490: Introduction to ML                                                                                                  15

## Page 16

Applications of clustering algorithms

EECE 490: Introduction to ML                                                                                                  16

## Page 17

Companies that use clustering

     -  Usage: Clusters customers based on
       purchasing behavior and browsing history.

     -  Benefits: Enables personalized product
      recommendations, tailored marketing
      campaigns, and improved inventory
      management.

EECE 490: Introduction to ML                                                                                                  17

## Page 18

Companies that use clustering

     -  Usage: Uses clustering to group songs into
       similar genres or moods and to segment
        listeners based on their musical preferences.

     -  Benefits: Drives personalized playlist creation
      and music recommendation, improving user
      engagement.

EECE 490: Introduction to ML                                                                                                  18

## Page 19

Companies that use clustering

     -  Usage: Clusters geographical regions
      based on ride demand and travel patterns.

     -  Benefits: Optimizes driver deployment,
       reduces wait times for customers, and
       increases operational efficiency.

EECE 490: Introduction to ML                                                                                                  19

## Page 20

Clustering algorithms

  In this section, we will go through 4 clustering algorithms:

EECE 490: Introduction to ML                                                                                                  20

## Page 21

K-means clustering

  K-means clustering create k clusters from the given data. K is a hyperparameter that we
  set and tune until we get the most informative results.

EECE 490: Introduction to ML                                                                                                  21

## Page 22

K-means clustering

  K-means clustering uses centroids to tune and create the final clusters. The idea is that the
  centroids of each cluster should be equal to the average of all the data points inside the
  cluster.

  Recap: The centroid is the centre point of the object.

EECE 490: Introduction to ML                                                                                                  22

## Page 23

K-means clustering

  So, how does the k-means clustering algorithm
  choose the clusters?

  First, we initialize k centroids of random
  positions in the data.

  In this example, we will set k=2

EECE 490: Introduction to ML                                                                                                  23

## Page 24

K-means clustering

  After initializing the centroids, we need to identify which centroid each data point
  belongs to.

 We do this through euclidean distance.

EECE 490: Introduction to ML                                                                                                  24

## Page 25

K-means clustering

  Thus, we create the initial clusters by computing the euclidean distance between each data
  point and the randomly initialized centroids.

EECE 490: Introduction to ML                                                                                                  25

## Page 26

K-means clustering

  After we have the two initial clusters, we compute the average of each of those clusters.

  This average will be the new centroid.

  Using euclidean distance,
 we will then generate the two new clusters.

EECE 490: Introduction to ML                                                                                                  26

## Page 27

K-means clustering

 We keep on repeating this process until the average of the clusters does not change.

EECE 490: Introduction to ML                                                                                                  27

## Page 28

K-means clustering

  To recap, these are the training steps for k-means clustering:

EECE 490: Introduction to ML                                                                                                  28

## Page 29

K-means clustering

  What happens if we get a new data point in the K-means algorithm after training?

  The k-means algorithm would have saved the coordinates of the centroid. It clusters new
  data points by computing the euclidean distance between the new data points and all the
  centroids. Then, it chooses the cluster whose centroid is closest to the new data point.

EECE 490: Introduction to ML                                                                                                  29

## Page 30

K-means clustering

EECE 490: Introduction to ML                                                                                                  30

## Page 31

K-means clustering

  The dataset we saw in the example was simple. As data distributions get more complex, we
  might not converge to the best clusters. K-means clustering is sensitive to the random
  initialization of the centroids.

EECE 490: Introduction to ML                                                                                                  31

## Page 32

K-means clustering

 We would then have two issues:

   1.  What is the appropriate k for my dataset?
   2.  How do I ensure that my clusters are the most informative/optimal clusters?

EECE 490: Introduction to ML                                                                                                  32

## Page 33

Clustering Evaluation Metrics

  To validate the quality of our clusters,
 we can use different metrics such as:

   1.  Intra-cluster cohesion
       (compactness):
      Measures how near the data
       points in a cluster are to the
        cluster centroid.

   2.  Inter-cluster separation
        (isolation):
      Measures how much clusters are
        far from each other.

EECE 490: Introduction to ML                                                                                                  33

## Page 34

K-means Lab ‘k-means clustering’

EECE 490: Introduction to ML                                                                                                  34

## Page 35

DBSCAN algorithm

  What is DBSCAN?

     - A density-based clustering algorithm that finds clusters of arbitrary shapes.
     -  Capable of identifying noise (outliers) in the dataset.

  What do we mean by density-based?

     -  Clusters are regions of high density separated by regions of low density.

EECE 490: Introduction to ML                                                                                                  35

## Page 36

DBSCAN algorithm

EECE 490: Introduction to ML                                                                                                  36

## Page 37

DBSCAN algorithm

 DBSCAN algorithm can overcome some of the shortcomings of k-means clustering.

EECE 490: Introduction to ML                                                                                                  37

## Page 38

DBSCAN algorithm

 DBSCAN has two main parameters that need to be defined:

   1.  Epsilon (ε): The neighborhood radius used to search for nearby points.
   2.  MinPts: The minimum number of points required to form a dense region.

  From these metrics, we can conclude three types of points:

   3.  Core Points: A point is considered a core point if it has at least a minimum number of points
       (MinPts) within a specified radius (epsilon, ε).
   4.  Border Points: A point that is not a core point but falls within the neighborhood of a core
        point.
   5.  Noise Points: Points that are neither core points nor border points are classified as noise.

EECE 490: Introduction to ML                                                                                                  38

## Page 39

DBSCAN algorithm

EECE 490: Introduction to ML                                                                                                  39

## Page 40

DBSCAN algorithm

  The choice of epsilon affects the outcome of the model:

EECE 490: Introduction to ML                                                                                                  40

## Page 41

DBSCAN algorithm

  So, how does the algorithm work?

   1.  For each point in the dataset, determine if it is a core point by checking if it has at
       least MinPts within the ε radius.

  Let’s assume ε=1 and MinPts = 3:

     -  You draw a circle of radius 1 around the selected point.
     -  Any point that lies within (or on) that circle is part of the neighborhood.
     -  The selected point itself is always included, so the neighborhood size is at least 1 (just
         itself).
     -   If there are 2 or more other points also within distance 1, then the neighborhood size
      becomes 3 or more, which meets the core point criterion MinPts=3.

EECE 490: Introduction to ML                                                                                                  41

## Page 42

DBSCAN algorithm

  2. If a point is a core point, create a new cluster and include all points within its ε
  neighborhood.

EECE 490: Introduction to ML                                                                                                  42

## Page 43

DBSCAN algorithm

  3. Expand the cluster by recursively checking the neighbors of each core point in the
  cluster.

EECE 490: Introduction to ML                                                                                                  43

## Page 44

DBSCAN algorithm

  4. If a point is a border point, assign it to the cluster of its nearest core point.

  5. Repeat the process until all points have been processed.

EECE 490: Introduction to ML                                                                                                  44

## Page 45

DBSCAN algorithm

  To summarize, the DBSCAN algorithm trains through the following steps:

EECE 490: Introduction to ML                                                                                                  45

## Page 46

DBSCAN algorithm

EECE 490: Introduction to ML                                                                                                  46

## Page 47

DBSCAN Lab ‘DBSCAN’

EECE 490: Introduction to ML                                                                                                  47

## Page 48

Hierarchical Clustering

 A hierarchical clustering approach is

  based on the determination of

  successive clusters based on

  previously defined clusters. It's a

  technique aimed more toward grouping

  data into a tree of clusters called

  dendrograms, which graphically

  represents the hierarchical relationship

  between the underlying clusters.

EECE 490: Introduction to ML                                                                                                  48

## Page 49

Applications of Hierarchical Clustering

EECE 490: Introduction to ML                                                                                                  49

## Page 50

Applications of Hierarchical Clustering

EECE 490: Introduction to ML                                                                                                  50

## Page 51

Hierarchical Clustering

EECE 490: Introduction to ML                                                                                                  51

## Page 52

Hierarchical Clustering - Divisive

  Divisive (Top-Down):

     -  Start: All data points begin in one cluster.

     -  Process: At each step, the algorithm splits the
        cluster into two (or more) sub-clusters.

     -  Output: A dendrogram that shows how the
       single cluster is split into finer groups.

EECE 490: Introduction to ML                                                                                                  52

## Page 53

Hierarchical Clustering - Divisive

  To perform divisive clustering, we need to define two metrics:

    1.  Distance Metric: Determines how the distance between two points (or clusters) is measured.
     Common metrics include Euclidean, Manhattan, or cosine distance.
    2.  Linkage Criteria: Determines how the distance between clusters is defined. Popular choices
         are:

EECE 490: Introduction to ML                                                                                                  53

## Page 54

Hierarchical Clustering - Divisive

  The steps in executive divisive clustering:

   1.   Initialization: Begin with all data points in one
       single cluster.

  Suppose we have the following pair-wise distances
  in our dataset. Initial Cluster: {A, B, C, D}

EECE 490: Introduction to ML                                                                                                  54

## Page 55

Hierarchical Clustering - Divisive

  2. Compute Average Dissimilarity for Each Point in the Cluster:

  Point D has the highest average dissimilarity (4). Thus, D is the most “outlying” object in
  the cluster.

EECE 490: Introduction to ML                                                                                                  55

## Page 56

Hierarchical Clustering - Divisive

  3. Split the Cluster Using the Most Dissimilar Point:

 New Clusters:

     -  Cluster 1: {D} (the splitting object)
     -  Cluster 2: {A, B, C} (the remaining points)

EECE 490: Introduction to ML                                                                                                  56

## Page 57

Hierarchical Clustering - Divisive

  4. Consider Further Splitting of the Larger Cluster {A, B, C}:

   Point C has the highest average dissimilarity (2.5) within {A, B, C}.

   Split Cluster {A, B, C}:

      -  Cluster 2a: {C} (splitting object)
      -  Cluster 2b: {A, B} (remaining points)

EECE 490: Introduction to ML                                                                                                  57

## Page 58

Hierarchical Clustering - Divisive

  5. Repeat: Apply the same splitting

  process recursively to the clusters that

   still exhibit significant heterogeneity.

  Stop when a stopping criterion is

  reached (e.g., each cluster has only one

  element, or the within‐cluster

  dissimilarity falls below a threshold).

EECE 490: Introduction to ML                                                                                                  58

## Page 59

Hierarchical Clustering

  Agglomerative (Bottom-Up):

     -  Start: Each data point begins as its own cluster.
     -  Process: At each step, the two most similar (or closest) clusters are merged into one.
      This process is repeated until all points are merged into a single cluster (or until a
       stopping criterion is met).
     -  Output: A dendrogram (tree-like diagram) that shows how clusters are merged over
       the iterations.

EECE 490: Introduction to ML                                                                                                  59

## Page 60

Choosing your clustering algorithm

EECE 490: Introduction to ML                                                                                                  60

## Page 61

Dimensionality Reduction

EECE 490: Introduction to ML                                                                                                  61

## Page 62

Dimensionality Reduction

  As we mentioned before, datasets can get quite huge and complex. This characteristic
  makes it hard to process, model, and visualize this type of data.

EECE 490: Introduction to ML                                                                                                  62

## Page 63

Dimensionality Reduction

  Dimensionality reduction is the process of reducing the number of features
  (or dimensions) in a dataset while retaining as much information as possible.

 How do we reduce the number of features while retaining the information? This is where
  unsupervised dimensionality reduction algorithms come in.

EECE 490: Introduction to ML                                                                                                  63

## Page 64

Principal Component Analysis

  Principal Component Analysis (PCA) is a

  powerful statistical technique used for

  dimensionality reduction while

  preserving as much variance as possible

  in the data. It transforms a large set of

  variables into a smaller one that still

  contains most of the information in the

  original dataset.

EECE 490: Introduction to ML                                                                                                  64

## Page 65

Principal Component Analysis

  The core idea of PCA is to find the directions (principal components) along which the
  variance of the data is maximized. Variance is the spread between numbers in a data set. It
  determines how far each number is from the mean and from every other number in the set.

EECE 490: Introduction to ML                                                                                                  65

## Page 66

Principal Component Analysis

  The steps involved in PCA include:

   1.  Standardization: Center the data by subtracting the mean and scaling to unit
       variance.

EECE 490: Introduction to ML                                                                                                  66

## Page 67

Principal Component Analysis

  2. Covariance Matrix Computation: Calculate the covariance matrix to understand how
  the variables vary together.                                                                                                                                                    Direct correlation

  The covariance matrix, also known as
  the correlation matrix, shows the
  correlation between the features of the
  dataset. This helps us identify
  redundant information immediately.

                                                                                                                                                       inverse correlation

EECE 490: Introduction to ML                                                                                                  67

## Page 68

Principal Component Analysis

 New Directions (Eigenvectors)

  ●  What it means: Think of your data as a
      cloud of points. PCA finds new axes
       (directions) where this cloud is stretched
       out the most.

  ●  In simple terms: Eigenvectors are these
     new axes or directions that capture the
       trends in the data.

EECE 490: Introduction to ML                                                                                                  68

## Page 69

Principal Component Analysis

 How Much is Important (Eigenvalues)

  ●  What it means: Each eigenvalue
         tells you how “long” or “spread out”
       the data is along its corresponding
       eigenvector.

  ●  In simple terms: A larger eigenvalue
      means that the direction
       (eigenvector) captures more variation
       in the data, making it more important
       for summarizing the data structure.

EECE 490: Introduction to ML                                                                                                  69

## Page 70

Principal Component Analysis

  3. Eigenvalue and Eigenvector Calculation: Determine the eigenvalues and eigenvectors
  of the covariance matrix. The eigenvectors represent the directions of the principal
  components, while the eigenvalues indicate the amount of variance captured by each
  component.

EECE 490: Introduction to ML                                                                                                  70

## Page 71

Principal Component Analysis

  4. Create Feature Vector: Computing the eigenvectors and ordering them by their
  eigenvalues in descending order, allow us to find the principal components in order of
  significance. In this step, what we do is, to choose whether to keep all these components or
  discard those of lesser significance (of low eigenvalues), and form with the remaining ones
  a matrix of vectors that we call Feature vector.

EECE 490: Introduction to ML                                                                                                  71

## Page 72

Principal Component Analysis

  5. Transform the data to a lower dimension: Project the original data onto the new
  feature space using the selected principal components.

EECE 490: Introduction to ML                                                                                                  72

## Page 73

Principal Component Analysis Summary

EECE 490: Introduction to ML                                                                                                  73

## Page 74

PCA Lab ‘PCA’

EECE 490: Introduction to ML                                                                                                  74

## Page 75

Thank you

EECE 490: Introduction to ML                                                                                                  75
