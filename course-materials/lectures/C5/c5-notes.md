# c5-notes

Text extracted from `c5-notes.pdf`. Figures and images are not included.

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

Notes: 5   Topic: Unsupervised Learning — Clustering & Dimensionality Reduction (PCA)

1) Unsupervised Learning Setup (core template)

In unsupervised learning, we are given unlabeled data points

                                  {x(i)}mi=1,      x(i) ∈Rd,

and our goal is to discover structure in the data rather than predict a known target label.

Two common unsupervised goals:

  • Clustering: assign each point to a group/cluster so that points in the same group are
      “similar”.

  • Dimensionality reduction: map x ∈Rd to a lower-dimensional representation z ∈Rk
     (k ≪d) while preserving important information.

Why do this? (typical applications)

  • Customer segmentation:  group customers by behavior (personalization / targeted
     marketing).

  • Anomaly detection: learn “normal” structure; points far from it are suspicious.

  • Big data analysis: compress/visualize high-dimensional data (d large).

Notation (vectorized, exam-friendly)

We stack data in a matrix:
                              (x(1))T 
                                            (x(2))T
                   X =        ∈Rm×d.
                                                                                                                                                                                                                    ...                                                                                                                                                                           
                                        (x(m))T

Distance / similarity: many algorithms rely on a choice of metric. Common ones (for
x, y ∈Rd):

              v
              u d                                              d
              u
              u      Euclidean: ∥x −y∥2 =           X (xj −yj)2,    Manhattan: ∥x −y∥1 = X |xj −yj|,              t
                               j=1                                       j=1

                                         1

## Page 2

EECE 490 — Machine Learning                                               Spring 2026

                                xTy
               Cosine distance: 1 −             (often for text/embeddings).
                                  ∥x∥2 ∥y∥2

Important: scaling matters. If one feature has a much larger numeric scale, it can dominate
Euclidean distances. For many clustering methods, we often standardize each feature:

                             m      v     m
              −µj               1       u  1            xj ←xj       where  µj =               X x(i)j  ,  σj = ut  X(x(i)j  −µj)2.                    σj         m         m −1                                              i=1                      i=1

2) Clustering (what it means mathematically)

Clustering aims to build a partition of the dataset into groups of similar points.

A clustering of m points into K clusters can be represented by:

  • Assignments: ci ∈{1, . . . , K} is the cluster index of point x(i).

  • Clusters: Ck = {i : ci = k} is the set of indices belonging to cluster k.

A typical “good clustering” is:

  • Cohesive: points in the same cluster are close (small intra-cluster distance).

  • Separated: different clusters are far apart (large inter-cluster distance).

Cohesion vs separation (generic definitions)

Let µk be a representative of cluster k (often the centroid/mean). Two useful quantities:

Intra-cluster cohesion (compactness) for cluster k:

                                                                2
                       Wk = X  x(i) −µk    .
                                                                2
                                           i∈Ck

Total within-cluster sum of squares (WCSS):

                               K
                   W = X Wk.
                                           k=1

Smaller W usually means tighter clusters.

Inter-cluster separation (one simple choice):

                   K                             1 m
             B = X |Ck| ∥µk −µ∥22 ,  where  µ = X x(i)                               m
                         k=1                                    i=1

is the overall mean. Larger B typically means clusters are more separated.

Trade-off intuition:

  • Increasing K usually decreases W (clusters get tighter), but may over-segment the data.

  • A good K balances compactness and interpretability.

                                         2

## Page 3

EECE 490 — Machine Learning                                               Spring 2026

3) K-means Clustering (the classic baseline)

Model and objective

K-means assumes clusters are “approximately spherical” in Euclidean space and tries to mini-
mize the within-cluster squared distances to cluster centroids.

Unknowns:

  • Centroids µ1, . . . , µK ∈Rd

  • Assignments c1, . . . , cm

K-means objective (WCSS minimization):

                            m
                                                                 2
                             min X  x(i) −µci    .
                                          {µk},{ci}                 2                                             i=1

This is not convex jointly in (µ, c), so K-means can converge to local minima.

Algorithm (alternating minimization)

K-means alternates between two steps:

(A) Assignment step (given centroids):

                                                                   2
                                          ci ←arg min   x(i) −µk    .
                                                k∈{1,...,K}             2

(B) Update step (given assignments):

                                        1
                                 µk ←  X x(i).
                                            |Ck|                                                  i∈Ck

Repeat until assignments stop changing (or W stops decreasing).

Why is the centroid the mean? (short derivation)

Fix assignments {Ck}. For one cluster k we minimize

                                                                  2
                           Wk(µ) = X  x(i) −µ    .
                                                                  2
                                             i∈Ck

Expand the square (vector form) and differentiate:

                                      
                ∇µWk(µ) = X 2(µ −x(i)) = 2 |Ck|µ − X x(i) .
                                   i∈Ck                          i∈Ck

Set gradient to zero:
                                                  1
                         |Ck|µ = X x(i) ⇒  µ =  X x(i).
                                                        |Ck|                                    i∈Ck                      i∈Ck

So the mean is the optimal centroid under squared Euclidean distance.

                                         3

## Page 4

EECE 490 — Machine Learning                                               Spring 2026

Prediction / clustering a new point

After training, K-means keeps the centroids {µk}. For a new point xnew:

                                cnew = arg min ∥xnew −µk∥2 .
                                               k

Initialization + sensitivity

K-means is sensitive to initialization (because the objective is non-convex). Common strategies:

  • Random centroids (simple, but can be bad).

  • K-means++ (smarter seeding):  pick the first centroid randomly, then pick the next
      centroid with probability proportional to the squared distance from the nearest existing
      centroid.

K-means++ idea in math: Let D(x) be distance from x to the nearest chosen centroid. Then
choose the next centroid x with

                               Pr(x chosen) ∝D(x)2.

This usually improves stability and convergence quality.

Choosing K (hyperparameter)

Two common heuristics:

Elbow method: Compute W(K) for different K; choose K near the point where improvement
in W starts diminishing.

Silhouette score (more quantitative): For each point i:

  • a(i) = average distance to points in its own cluster.

  • b(i) = minimum (over other clusters) of the average distance to that other cluster.

Silhouette:
                                              b(i) −a(i)
                                  s(i) =             ∈[−1, 1].
                                   max{a(i), b(i)}

Overall score is the mean                              1 Pi s(i). Larger is better.                 m

Pros / cons (exam-friendly)

Pros:

  • Simple, fast, scalable.

  • Works well when clusters are compact and well-separated.

Cons:

  • Must choose K.

                                         4

## Page 5

EECE 490 — Machine Learning                                               Spring 2026

  • Sensitive to initialization.

  • Struggles with non-spherical clusters and with many outliers.

4) DBSCAN (Density-Based Spatial Clustering of Applications with Noise)

DBSCAN is density-based: clusters are high-density regions separated by low-density regions.
It can find arbitrary shapes and can label noise/outliers explicitly.

Key parameters

  • ε (epsilon): neighborhood radius.

  • MinPts: minimum number of points to form a dense region.

Core / border / noise (formal definitions)

Define the ε-neighborhood of a point p:

                             Nε(p) = {q : ∥q −p∥2 ≤ε}.

Core point:
                                      |Nε(p)| ≥MinPts.

Border point: not a core point, but it lies in the neighborhood of some core point.

Noise point: neither core nor border.

Density reachability (why clusters “grow”)

DBSCAN uses the idea that points in a cluster are connected through chains of dense neigh-
borhoods.

Directly density-reachable: q is directly density-reachable from p if:

                             q ∈Nε(p)  and  p is a core point.

Density-reachable: q is density-reachable from p if there exists a chain

                                p = p0, p1, . . . , pT = q

such that each pt+1 is directly density-reachable from pt.

Density-connected: p and q are density-connected if there exists a point o such that both p
and q are density-reachable from o.

A DBSCAN cluster is essentially a maximal set of density-connected points.

                                         5

## Page 6

EECE 490 — Machine Learning                                               Spring 2026

Algorithm (how it actually runs)

High-level steps:

   1. Mark all points as unvisited.

   2. For each point p not visited:

    • Mark p visited and compute Nε(p).
    • If p is not a core point, mark it as noise (it may later become border).

    • If p is a core point, start a new cluster and expand it: add all neighbors in Nε(p),
         and recursively add neighbors of any core point discovered.

Effect of ε (intuition)

  • Too small ε: many points become noise; clusters fragment.

  • Too large ε: clusters merge together; you may get 1 giant cluster.

Parameter selection (practical rule)

A common method: k-distance plot, where k = MinPts. For each point, compute distance to
its k-th nearest neighbor, sort these distances, and look for a “knee”; choose ε near that knee.

Typical MinPts choices:
                             MinPts ≈d + 1  to  2d

(heuristic; higher d usually needs higher MinPts due to sparsity).

Pros / cons

Pros:

  • No need to choose K.

  • Handles arbitrary cluster shapes.

  • Naturally detects outliers.

Cons:

  • Harder parameter tuning (ε, MinPts).

  • Struggles if clusters have very different densities.

  • Distance metrics in high dimensions can become less meaningful (curse of dimensionality).

                                         6

## Page 7

EECE 490 — Machine Learning                                               Spring 2026

5) Hierarchical Clustering (dendrogram view of structure)

Hierarchical clustering builds a tree of clusters (a dendrogram) that represents nested group-
ing relationships.

Two main styles:

  • Agglomerative (bottom-up): start with each point as its own cluster, then repeatedly
     merge.

  • Divisive (top-down): start with all points in one cluster, then repeatedly split.

Two design choices

To run hierarchical clustering you must define:

(1) Distance metric between points (e.g., Euclidean / Manhattan / cosine).

(2) Linkage criterion = how to define the distance between clusters A and B.

Common linkage formulas:

                          Single linkage: d(A, B) =  min  ∥x −y∥2                                                    x∈A, y∈B

                    Complete linkage: d(A, B) =  max  ∥x −y∥2                                                     x∈A, y∈B
                                              1
                   Average linkage: d(A, B) =   X X ∥x −y∥2                                                 |A||B|
                                                x∈A y∈B

A very important one in practice:

Ward linkage (merge that least increases SSE):

                                            |A||B|
                          dWard(A, B) =         ∥µA −µB∥22 ,                                            |A| + |B|

where µA and µB are cluster means.

Agglomerative algorithm (bottom-up)

Initialization:
                             C =  {1}, {2}, . . . , {m}

(each point is its own cluster).

Repeat until one cluster remains (or until you stop early):

   1. Find the closest pair of clusters:

                                   (A, B) = arg min d(A, B).
                                             A̸=B∈C

   2. Merge them into a new cluster A ∪B.

   3. Update distances to the new cluster using the linkage rule.

The dendrogram “height” of a merge equals the distance d(A, B) at which the merge happened.
Cutting the dendrogram at a height threshold yields a chosen number of clusters.

                                         7

## Page 8

EECE 490 — Machine Learning                                               Spring 2026

Divisive idea (top-down)

Divisive clustering starts with one cluster containing all points and recursively splits.

One possible splitting heuristic (matching the idea in the slides):

  • Given a cluster C, compute each point’s average dissimilarity:

                                         1
                                                ¯d(i; C) =   X d(x(i), x(j)).
                                           |C| −1
                                               j∈C
                                                                          j̸=i

  • Choose the most “outlying” point:

                             i⋆= arg max ¯d(i; C),
                                              i∈C

     and split off {i⋆} from C (or use i⋆as a seed to form a new subcluster).

  • Repeat on clusters that remain heterogeneous.

In general, divisive methods can be more expensive but can give a useful hierarchical view.

Pros / cons

Pros:

  • Produces a full hierarchy: you can explore multiple granularities.

  • Does not require choosing K upfront (you choose where to cut).

Cons:

  • Can be computationally heavy for large m (often O(m2) memory/time in naive forms).

  • Choice of linkage strongly affects results.

6) Choosing a clustering algorithm (quick guide)

  Method             When it works best

   K-means                      Clusters are compact / roughly spherical; need speed; K
                                             is meaningful.
  DBSCAN                    Arbitrary shapes; want outlier detection; density is a good
                                concept for your data.
   Hierarchical              Want dendrogram + multi-scale structure; interpretabil-
                                          ity; smaller datasets.

Practical tips:

  • Always standardize features before distance-based clustering.

                                         8

## Page 9

EECE 490 — Machine Learning                                               Spring 2026

  • Visualize clusters (if possible) using PCA to 2D for sanity-checking.

  • If results change a lot across random seeds (K-means), try K-means++ and multiple
      restarts.

7) Dimensionality Reduction (why + what)

When d is large:

  • distance computations become less informative (“curse of dimensionality”),

  • models can overfit more easily,

  • visualization is hard (humans can only see 2D/3D).

Dimensionality reduction finds a mapping:

                                f : Rd →Rk,  k ≪d,

producing a low-dimensional representation z = f(x) that preserves important information.

In this chapter we focus on PCA, a linear method.

8) Principal Component Analysis (PCA)

Step 0: center (and usually standardize)

Let µ ∈Rd be the mean:
                                       1 m
                             µ = X x(i).
                      m
                                                 i=1
Centered data:
                                                   z(i) = x(i) −µ.

Stack Z:
                                 (z(1))T 
                         Z =                         ...                                                                                                           .                                            (z(m))T

If features are on different scales, standardize first (recommended):

                                                        x(i)j −µj
                                                  z(i)j =               .
                                                σj

Covariance matrix

The sample covariance matrix of centered data is:

                                     1
                     Σ =                    m −1ZTZ ∈Rd×d.

                                         9

## Page 10

EECE 490 — Machine Learning                                               Spring 2026

Entry (j, k) is:
                                       1  m
                               Σjk =  X z(i)j  z(i)k  ,                     m −1
                                                   i=1

which measures how features j and k vary together.

PCA viewpoint 1: maximum variance projection (core math)

We want a direction w ∈Rd (unit vector) such that when we project data onto w, the variance
is maximized.

Projection of a centered point:
                                                       t(i) = wTz(i) ∈R.

Variance of projections:

                         1  m           2         1
                Var(t) =  X  wTz(i)  = wT         w = wTΣw.             m −1           m −1ZTZ
                                  i=1

So the first principal component solves:

                             w1 = arg max wTΣw.
                                         ∥w∥=1

Solve using Lagrange multipliers:

                          L(w, λ) = wTΣw −λ(wTw −1).

Set gradient to zero:
                ∇wL = 2Σw −2λw = 0 ⇒  Σw = λw.

So w must be an eigenvector of Σ.

To maximize wTΣw, we pick the eigenvector with the largest eigenvalue. Thus:

                    Σw1 = λ1w1,  λ1 ≥λ2 ≥· · · ≥λd ≥0.

Multiple components

The first k principal components form an orthonormal matrix:

                Wk = [w1, . . . , wk] ∈Rd×k,  WkT Wk = Ik.

Low-dimensional representation (scores):

                                                      t(i) = W kT z(i) ∈Rk.

Matrix form (all samples):
                            T = ZWk ∈Rm×k.

                                        10

## Page 11

EECE 490 — Machine Learning                                               Spring 2026

PCA viewpoint 2: best reconstruction (why PCA is optimal)

Given a k-dimensional subspace spanned by columns of Wk, the reconstruction of z is:

                                                                ˆz = WkW kT z.

(Projection onto that subspace.)

PCA chooses Wk that minimizes total squared reconstruction error:

                                                                  2
                            min                                                                                               ,                            Z −ZWkW kT
                                                    F                                Wk=Ik                    W kT

where ∥·∥F is the Frobenius norm.
Key result (very important): the optimal Wk is given by the top-k eigenvectors of Σ (same
as maximum variance view).

Explained variance (how to choose k)

Each eigenvalue λj equals the variance captured along component wj. Total variance:

                                           d
             X λj = trace(Σ).
                                     j=1

Explained variance ratio of first k components:

                               Pkj=1 λj
                            EVR(k) =              .
                               Pdj=1 λj

Common choice: pick the smallest k such that EVR(k) ≥0.90 or 0.95 (depending on the task).

SVD implementation (more stable numerically)

Instead of eigen-decomposing Σ, we can directly do SVD on centered data:

                          Z = USV T,

where V ∈Rd×d has orthonormal columns (right singular vectors).

Then:
                                1           1
                  Σ =                 m −1ZTZ = m −1V STSV T,
so eigenvectors of Σ are columns of V , and eigenvalues are:

                                                  s2j
                                        λj =                       m −1.

Common pitfalls + practical tips

1) Always center. PCA without centering can give wrong directions.

2) Standardization matters.  If you do not scale features, PCA may focus only on high-
variance units (e.g., meters vs millimeters).

                                        11

## Page 12

EECE 490 — Machine Learning                                               Spring 2026

3) Outliers can dominate. PCA is variance-based; a few extreme points can rotate the
components.

4) Data leakage (same rule as supervised). If PCA is part of a pipeline for a downstream
task, fit PCA on train only and apply the transform to val/test.

5) Interpretability: loadings. Entries of wj tell you which original features contribute most
to component j.

9) Formula Cheat Sheet (fast review)

Distances:
                                                         xTy           sX              ∥x −y∥2 =                                   (xj −yj)2,   cosine distance = 1 − ∥x∥∥y∥.
                                            j

K-means:
                            m
                                                                  2
                             min X  x(i) −µci
                                           {µk},{ci}                 2                                             i=1
                                                    2            1
                            ci = arg min  x(i) −µk    ,    µk =  X x(i).
                                 k                2            |Ck|                                                                 i∈Ck

DBSCAN:
                Nε(p) = {q : ∥q −p∥2 ≤ε},     core if |Nε(p)| ≥MinPts.

PCA:
                        1 m                            1
          X x(i),   z(i) = x(i) −µ,  Σ =                µ =
             m                               m −1ZTZ
                               i=1
                       w1 = arg max wTΣw ⇒Σw1 = λ1w1
                                 ∥w∥=1

                                         Pkj=1 λj                                       T                 T = ZWk,   ˆZ = ZWkW k ,  EVR(k) =              .
                                         Pdj=1 λj

Closing intuition:

  • Clustering finds groups in unlabeled data.

  • PCA finds directions of maximum variance (best linear compression).

                                        12
