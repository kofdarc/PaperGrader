# C2 - Preparing Data for Statistical Machine Learning Algorithms

Text recognised by local OCR (RapidOCR) from `C2 - Preparing Data for Statistical Machine Learning Algorithms.pdf`, whose slides are images. Figures are not included; OCR can misread words, symbols and formulas.

## Page 1

Fall2026
AMERICAN
UNIVERSITY
OFBEIRUT
EECE 490: Introduction to
Machine Learning
C2 - Preparing Data for Statistical Machine Learning Algorithms

## Page 2

AMERICAN
UNIVERSITY
OFBEIRUT
Types of Data in Machine Learning
EECE490:IntroductiontoML

## Page 3

Categories of Data In Machine Learning
AMERICAN
UNIVERSITY
OFBEIRUT
Data in machine learning studied from three different dimensions:
1.
Data Source
CategoriesofDatain
2.
Data Structure
Machine Learning
Data Use Case
TUT
source
structure
usecase
EECE490:IntroductiontoML

## Page 4

Data in ML based on sources
AMERICAN
UNIVERSITY
OFBEIRUT
Text Data
Time-SeriesData
ImageData
Raworprocessed
Datacollected
Visualdatafrom
textualcontent
overtimefor
imagingdevices
analysis
Video Data
TabularData
AudioData
Sequential visual
Data organized
data from
Soundorvoice
intables
recordings
EECE490:IntroductiontoML
recordings

## Page 5

Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
Time series data is data collected over time at regular or irregular intervals.
sales
1000
500
2020-02-01
2020-02-02
2020-02-03
2020-02-04
2020-02-05
2020-02-06
2020-02-07
550
500
450
2020-02-02
2020-02-03
2020-02-04
2020-02-05
2020-02-06
2020-02-07
200
2020-02-02
2020-02-04
2020-02-05
2020-02-06
2020-02-07
500
500
2020-02-01
2020-02-02
2020-02-03
2020-02-04
2020-02-05
2020-02-06
2020-02-07
EECE49O:IntroductiontoML

## Page 6

Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
Time series data is data collected over time at regular or irregular intervals.
良Retail
DemandForecasting
Cybersecurity
InventoryManagement
AnomalyDetection
-FraudDetection
E Finance
StockPricePrediction
Healthcare
RiskAnalysis
Time Series
VitalSignsMonitoring
Algorithmic Trading
Data
AnomalyDetection
EarlyDiagnosis
Manufacturing
Weather Forecasting
PredictiveMaintenance
HistoricalDataAnalysis
EquipmentFailurePrevention
FutureConditionPrediction
EECE49O:IntroductiontoML

## Page 7

Time Series Data Popular Real World Use Case
AMERICAN
UNIVERSITY
OFBEIRUT
Netflix uses time series data to analyze:
Total Time
1176h39m
User Viewing Patterns
TimeSpentWatohingTyShows
Content Engagement Over Time
61
544h20m
Personalized Recommendations
104
TVshows
1103
Episodes
Seasonal Trends
TimeSpentWatchingMovies
632h19m
User Retention Strategies
417
Movies watched
Highscoreday
01P20
09h03m
ETFL
Suncoy28.Januany2018
0.5h
EECE490:IntroductiontoML

## Page 8

AMERICAN
Text Data
UNIVERSITY
OFBEIRUT
Text data can be:
- Natural Language: any language that occurs naturally in a human community by a process of
use, repetition, and change.
- Programming Language: Python, C++, Java..
- Markup Language: HTML, XML...
- Symbolic Text: mathematical equations
Log Files: logs reported by software or hardware
EECE490:IntroductiontoML

## Page 9

Text Data - Task Examples
AMERICAN
UNIVERSITY
OFBEIRUT
Text
Summarization
Condensinglargetexts
intoconcisesummaries
NLP
Sentiment
Analysis
Analyzingtexttogauge
publicopinion
andemotions
Text
ConversationalAi
HI
Classification
Engaging inhuman-like
Organizingtextinto
dialogueusingtextdata
HOLA
predefinedcategories
Machine
Translation
EECE490:IntroductiontoML

## Page 10

Text Data Real World Use Case
AMERICAN
UNIVERSITY
OFBEIRUT
AI personal assistants have gained extreme popularity in the last couple of years, helping
automatine or accelerate day-to-day work.
米 Claude
cohere
ChatGPT
ANTHROPIC
wen
deepseek
MMeta
Microsoft
Hugging Face
Gemini
Phi-3
Zephyr
Mistral Al
DeepMind
PaLM2
EECE490:IntroductiontoML

## Page 11

AMERICAN
Image Data
UNIVERSITY
OFBEIRUT
Image data is visual data collected via cameras or other imaging devices.
Ahigh-resolution,studio-litproductphotographofaminimalistceramiccoffeemug...
BLACKCAT
Al-generatedimageofananobananadishinaGemini-themed restaurant Aphotorealisticclose-upportraitof anelderlyJapaneseceramicist...
EECE49o:IntroductiontoML
Asinglecomicbookpanefinagritty,noirartstyle..

## Page 12

Image Data - Task Examples
AMERICAN
UNIVERSITY
OFBEIRUT
 Retail & E-commerce
Face Recognition
SecuritySystems
ProductImagesAnalysis
RecommendationSystems
DigitalDevices
Healthcare
AutonomousVehicles
TumorDetection
ObjectDetection
Fractureldentification
LaneDetection
RetinalDiseaseDiagnosis
ImageData
ObstacleRecognition
inMachine
Learning
Entertainment
Satellite Imagery Analysis
ImageGeneration-
Agriculture
ImageEnhancement
+-UrbanPlanning
DeepfakeCreation
.ClimateMonitoring
Augmented and
Virtual Reality
-UserExperienceEnhancement
EECE490:IntroductiontoML
12

## Page 13

AMERICAN
Image Data Real World Use Case
UNIVERSITY
OFBEIRUT
Google Image uploads use ML to identify similar images available on the internet.
Goog
Images
Similaritems
Searchbyimage
SearchGooglewithan imageinsteadoftext.Trydraggingan
image here.
Paste image URL
Upload an image
Choose File
Photo Library
TakePhotoorVideo
TheConverseChu...
DetailsaboutConv...
TheConverseChu..
ChooseFile
$55.00-Nike
$49.95·eBay
$54.97.Nike
EECE490:IntroductiontoML

## Page 14

AMERICAN
Video Data
UNIVERSITY
OFBEIRUT
Video data refers to a sequence of images (frames) captured and displayed in rapid
succession over time, typically accompanied by audio.
oneframe
one clip
onesequence
one frame
one clip
one sequence
EECE49O:IntroductiontoML
14

## Page 15

Video Data - Task Examples
AMERICAN
UNIVERSITY
OFBEIRUT
Healthcare
SportsAnalytics
EndoscopyAnalysis
PlayerMovements
Surgical Footage
StrategyAnalysis
Surveillance andSecurity
AutonomousVehicles
ObjectDetection
Motion Tracking
Video Data
ActivityRecognition
LaneDetection
Applications
AnomalyDetection
ObstacleAvoidance
GestureRecognition
Entertainment
Gaming
VideoCompression
FitnessTracking
Editing
Human-ComputerInteraction
Generation
EECE490:IntroductiontoML
15

## Page 16

Video Data Real World Use Case
AMERICAN
UNIVERSITY
OFBEIRUT
1864
Tesla autopilot uses real-time footage captured through dashcams to identify surrounding
objects.
EgoSpeed:0.0oMPH
time:706.008302000
CALP-0.65Y0.50R0.00deg
Vialon.FPS-TurboA:18.32TurboB:22.76
NL(0.00),E(1.00),F(0.00),TF(0.00),S(0.00)
48
NRW:FLP(O.C0),FRP(0.00)
152
42
0.00
0.001
CHTINS HIOORS
BLNDED
·10.0
6.8
570
CITY_STREETS-STOPS_BCY,HYDRANET.BACKUP,HYDRANET.SELURE,OBJECTSSD_MAIN,OBJECTSSD_NARROW,OBJECTSSDLFISHEYE
MAIN
EECE49O:IntroductiontoML
16

## Page 17

AMERICAN
Audio Data
UNIVERSITY
OFBEIRUT
Audio data refers to sound signals captured in digital or analog form, typically represented
as waveforms or frequency spectrums, encompassing speech, music, environmental
sounds, or other acoustic information for analysis and processing.
1.0
0.5
Amplitude
0.0
-0.5
-1.0
10
15
Time (s)
EECE49o:IntroductiontoML

## Page 18

Audio Data - Task Examples
AMERICAN
UNIVERSITY
OFBEIRUT
Emotion
Speech
Detection
Processing
Language
Sound
Translation
Recognition
Healthcare
LMP3
Music
Applications
Analysis
Sound Event
Speaker
Detection
Recognition
EECE490:IntroductiontoML
18

## Page 19

Audio Data Real World Use Case
AMERICAN
UNIVERSITY
OFBEIRUT
Music generation is among the most popular use cases for audio data in AI.
Canva
5.0s
Share
Soundraw
FindYourPerfectVoice
QSearchb
120+voices,20+languages
Create
Used songs
Favorites
English-US&Cana..
Choosethe style
Monique
Male
Female
Non-Binary
3:12
Use
Pop
All agegroups
Natalie (F)
Young Adult
3:12
ResotFilters
Use
Latin
Alice (F)
YoungAdult
ersational
3:12
Use
Acoustic
on
more
3:12
Phoebe (F)
Use
Young Adult
Beats
stions
3:12
Use
Magic istheart of invoking
Pop
wonderandawethroughthe
more
manipulationofelements
3:12
Use
Funk
Samantha (F)
3:12
50%
Young Adult
EECE49O:IntroductiontoML
19

## Page 20

AMERICAN
Tabular Data
UNIVERSITY
OFBEIRUT
Tabular data is structured data organized in rows and columns, resembling a table or
spreadsheet, where each row represents an individual data instance (e.g., a customer,
transaction, or observation), and each column represents a specific feature or attribute
associated with the instances.
shoes-sparse-500.csv
Running
Air Max 90
Nike
White
The Air Max 9のis aclassic
Chuck Taylor Al Star
Converse
Casual
Black
The Chuck Taylor All Star i
White
Superstar
Adidas
Athletic
The Superstar is a versatil
Old Skool
Vans
Skateboarding
Black
The Old Skool is a skateboa
AirJordan1
Jordan
Basketball
Red
The Air Jordan 1 is a legen
Stan Smith
Adidas
Tennis
Green
The Stan Smith is a classic
Running
The Uitra Boost is a popula
Ultra Boost
Adidas
Black
Classic slip-On
Vans
Casual
Checkerboard
The Classic Slip-On is a la
Air Force 1
Nike
Athletic
White
The Air Force 1 is a legend
Gasual
White
Thechuck7ols
EECE490:IntroductiontoML

## Page 21

Tabular Data - Task Examples
AMERICAN
UNIVERSITY
OFBEIRUT
FaceRecognition
SecuritySystems
ProductImagesAnalysis
Digital Devices
RecommendationSystems
Healthcare
AutonomousVehicles
TumorDetection
-ObjectDetection
Fractureldentification
LaneDetection
Retinal DiseaseDiagnosis
ImageData
ObstacleRecognition
in Machine
Learning
Entertainment
Satellite Imagery Analysis
ImageGeneration--
-Agriculture
ImageEnhancement
-UrbanPlanning
DeepfakeCreation
-Climate Monitoring
Augmentedand
Virtual Reality
-UserExperienceEnhancement
EECE490:IntroductiontoML
21

## Page 22

Tabular Data Real World Use Case
AMERICAN
UNIVERSITY
OFBEIRUT
SoFi utilizes machine learning algorithms to assess applicants' creditworthiness by
analyzing various data sources, including educational attainment, utility payments,
insurance claims, and mobile phone usage.
SoFi
Products
SoFiPlus
MemberBenefits
Resources
About
LogIn
Get Started
SoFi
Geta0.25%ratediscount*
LIMITED
Hi Jackie!
TIME
RATE
onaprivatestudentloan
OFFER
DROP
Save
Learnmore
$25567.98
paiwettaskanoppoyalOfarena1/oDpieJenmaauceniditiociapady
Spend
$401724
Earn
2.346 points
CheckoutwhatSoihastooffer.
Personal Loans
Banking
CreditScore&
Mortgage Loans
Student Loan
Payoffhigh-rate
Refinancing
Getupto5300
Insights
Purchase,
refinance and
debt
deposit
with eligibiedrect
home equity
flexblo terms
Seerates ard
Borrow
andearnrowards
Yiewmore
Start.now
Yiew.more
Viewmore
$32.98915
EECE490:IntroductiontoML

## Page 23

Data in ML Based on Structure
AMERICAN
UNIVERSITY
OFBEIRUT
Structured Data
Semi-Structured
Data
67N
Data organized into
Datawithsome
tablesorspreadsheets
organizational
suitablefortabular
properties,likeJSON
analysis.
andXML.
UnstructuredData
Data withoutpredefined
format,includingtext
EECE490:IntroductiontoML
23

## Page 24

AMERICAN
Structured Data
UNIVERSITY
OFBEIRUT
Structured Data
HighlyOrganized
EasilyQueryable
Storage Formats
Canbeaccessed
cSv,Excelfiles
Followsadefined
schema
andmanipulated
relationaldatabaseslike
usingtools like
MySQL,PostgreSQL
SQLorpandas
EECE490:IntroductiontoML

## Page 25

Example of structured data
AMERICAN
UNIVERSITY
OFBEIRUT
Data to predict the price of a house.
Housing
price
area
bedrooms
bathrooms
stories
mainroad
guestroom
basement
hotwaterheating
airconditioningparking
prefarea
furnishingstatus
13300000
7420
yes
no
no
yes
yes
furnished
12250000
8960
yes
no
no
no
yes
no
furnished
12250000
9960
semi-furnished
yes
no
yes
no
no
yes
12215000
7500
yes
no
yes
no
yes
yes
furnished
11410000
7420
yes
yes
yes
no
yes
no
furnished
10850000
7500
yes
no
yes
no
yes
yes
semi-furnished
10150000
8580
yes
no
no
no
yes
yes
semi-furnished
10150000
16200
yes
no
no
no
no
no
unfurnished
9870000
8100
yes
yes
yes
yes
yes
furnished
5750
9800000
yes
yes
no
yes
yes
unfurnished
9800000
13200
yes
no
yes
no
yes
yes
furnished
9681000
6000
yes
yes
yes
yes
no
no
semi-furnished
9310000
6550
yes
no
no
no
yes
yes
semi-furnished
9240000
3500
yes
no
no
yes
no
no
furnished
9240000
7800
no
no
no
semi-furnished
yes
no
yes
EECE490:IntroductiontoML

## Page 26

AMERICAN
Unstructured Data
UNIVERSITY
OFBEIRUT
Processing
RequiresNLP,computervision,
Requirements
andspeechrecognition
StoredmediafileslikeMP4,
Storage Formats
JPEG,WAVorTXT,word,orPDFfiles
Variety of
Includestext,images,audio,
Formats
and video
Lack of
PredefinedSchema
Dataisnotorganizedin
traditionalrowsandcolumns
EECE490:IntroductiontoML
26

## Page 27

Example of unstructured data
AMERICAN
UNIVERSITY
OFBEIRUT
Dataset for predicting handwritten digits.
QSearchmodels,datasets,users...
label=5
label =0
label=4
label=1
Hugging Face
Models
Datasets
Datasets:
ylecun/mnist口
like
217
Tasks:
ImageClassification
Modalities:
Image
Formats:
parquet
Sub-tasks:multi-class-image-classification
Libraries.
Datasets
pandas
Croissant
+1
License:
血mit
label = 2
label = 1
label=3
label = 1
Datasetcard
田DataStudio
Filesandversions
Xxet
Community
10
DatasetViewer
αAuto-convertedtoParquet
API
Embed
Duplicate
田Data Studio
Split (2)
label =3
label=5
label=3
label=6
train-60krows
Searchisnotavailableforthisdataset
image
label
imagewidth(px)
class label
28
28
1o classes
label=7
label = 2
label=8
label=6
55
EECE490:IntroductiontoML

## Page 28

AMERICAN
Semi-Structured Data
UNIVERSITY
OFBEIRUT
Key Characteristics
Storage Formats
JSON
FlexibleSchema
Semi-
XML
Metadata-basedOrganization
structured
YAML
Data
NoSQLDatabases
Analysis Tools
CustomParsers
SchemaDiscoveryTools
EECE490:IntroductiontoML
28

## Page 29

Semi-structured data example
AMERICAN
UNIVERSITY
OFBEIRUT
Data to to analyze sale patterns
JSONDataExample
"EMPLOYEES":
ID
"SALES"
Name
"648229"：
"NAME":"olivia Johnson"
DOB
"D0B"："1989-08-08"
"648866"：
ID
"NAME":"Frank Mueller"
10
Name
"D0B"："1985-05-11"
DOB
11
"MISC":"Onpaternalleavefrom
Misc.
2019-01-01 until2020-01-01"
12
13
14
EECE490:IntroductiontoML
29

## Page 30

Data in ML based on purpose
AMERICAN
UNIVERSITY
OFBEIRUT
Training Data
Validation Data
Testing Data
Modellearns
Model
Model
patterns
parameters
performance
fine-tuned
evaluated
EECE490:IntroductiontoML
30

## Page 31

AMERICAN
Training Data
UNIVERSITY
OFBEIRUT
Training data is fed into a machine learning algorithm to teach it how to perform a task or
to analyze the data patterns. Once the algorithm is trained, it is called a machine learning
model.
Prepare
FeedData
Produce
Training Data
intoAlgorithm
MachineLearning
Model
CSV
exell
EECE49o:IntroductiontoML
31

## Page 32

AMERICAN
Validation Data
UNIVERSITY
OFBEIRUT
Validation dataset is used to check the model's performance during the training process. It
allows us to choose which model 'settings' result in the highest accuracy.
Tuning Hyperparameters
.model settings
modelarchitecture
Validation Data
Ensuring ProperLearning
.GeneralizationAvoidingMemorization
EECE49O:IntroductiontoML

## Page 33

Testing Dataset
AMERICAN
UNIVERSITY
OFBEIRUT
Testing dataset is used to check the performance of the model on data it has not seen
during training
Testing
Evaluation Metrics
Unbiased Assessment
Dataset
Accuracy
ModelGeneralization
Precision
-PerformanceAssessment
Testing
Dataset
Real-World Conditions
Real-World
Conditions
-ApplicationAlignment
Deployment
DeploymentConfidence
Confidence
EECE49o:lntroductiontoML
33

## Page 34

The Dataset Split
AMERICAN
UNIVERSITY
OFBEIRUT
Training data
Validation data
Test data
10%
15%
20%
10%
15%
20%
80%
70%
60%
EECE490:IntroductiontoML
34

## Page 35

AMERICAN
UNIVERSITY
OFBEIRUT
t and Implicit
Features:
Explicit
Information in the Dataset
EECE490:IntroductiontoML
35

## Page 36

Stock Price Prediction Example
AMERICAN
UNIVERSITY
OFBEIRUT
Let's say we want to predict the price of a stock, what information would you look at to
make this prediction?
HistoricalPrices
MarketTrends
Economic
Indicators
StockPrice
Company
Prediction
Performance
EECE49o:IntroductiontoML
36

## Page 37

Stock Price Prediction Example
AMERICAN
UNIVERSITY
OFBEIRUT
Historical Prices
MarketTrends
Featuresof
thedataset
Economic
Indicators
StockPrice
Company
Prediction
Performance
EECE490:IntroductiontoML
37

## Page 38

Stock Price Prediction Example
AMERICAN
UNIVERSITY
OFBEIRUT
If we wanted to feed the machine learning algorithm training data to allow it to learn how to
predict the prices of stock, the features would be the input to the algorithm.
Machine Learning
Algorithm
HistoricalPrices
MarketTrends
Features of
thedataset
Economic
Indicators
StockPrice
Company
Prediction
Performance
EECE49o:IntroductiontoML

## Page 39

Features of a Machine Learning Dataset
AMERICAN
UNIVERSITY
OFBEIRUT
Features are the individual measurable properties or characteristics of the data used by a
machine learning model to make predictions or decisions.
Measurable
Properties
AlgorithmInputs
Datafedintomodelsfor
processing
Data
Characteristics
Distinctivefeaturesthat
EECE490:IntroductiontoML
representdataelements

## Page 40

Impact of Feature Properties on ML Model
AMERICAN
UNIVERSITY
OFBEIRUT
Not all features have an equal contribution to the model's prediction, but all features must
be relevant.
HighQuality
Qualitybut
Highly Effective
IrrelevantFeatures
Features
LowRelevance
HighRelevance
Ineffective
Relevant butLow
Features
QualityFeatures
EECE490:IntroductiontoML
40
LowQuality

## Page 41

AMERICAN
Implicit Information within Features
UNIVERSITY
OFBEIRUT
The role of the machine learning model is to understand the underlying patterns and
informations that the features hold. This implicit set of information is learned and stored
within the model's trainable parameters
EECE490:IntroductiontoML
41

## Page 42

Features in non-tabular data types
AMERICAN
UNIVERSITY
OFBEIRUT
Text Data: The features could only be the input text (generation purpose) or could
include useful features like “most frequent words", “document length', (prediction
purpose).
Image Data: The features could include only the color intensities inside the image or
could include shape, depth of pixels, ...
Time Series and Audio Data: The features could include only the timestamp and the
value for each interval, but could include multiple other inferred features like spectral
and pitch features.
EECE490:IntroductiontoML
42

## Page 43

AMERICAN
UNIVERSITY
OFBEIRUT
ML Algorithms
How
 Ingest Data
EECE490:IntroductiontoML
43

## Page 44

Numerical Representations
AMERICAN
UNIVERSITY
OFBEIRUT
Machine learning models can only process data in numerical representations because
mathematical computations underlie their functionality. Algorithms rely on numerical
operations like matrix multiplications, dot products, and gradient calculations, which
require data to be encoded as numbers.
NumericalData
Processing
Data
Algorithm
Representation
Functionality
EECE49O:IntroductiontoML
44

## Page 45

AMERICAN
UNIVERSITY
OFBEIRUT
Tabular
Data
EECE490:IntroductiontoML
45

## Page 46

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
The inputs and outputs of the machine learning model should be in numerical format. Let's
say we want to predict if a person will get approved on a home loan.
HomeLoanApprovalPrediction
Loan_ID
Gender
MarriedDependents
Education
Self_Employed Applicantlncome
CoapplicantlncomeLoanAmountLoan_Amount_Term
Credit_History Property_Area
Loan Status
LP001002
Male
No
Graduate
No
5849
360
Urban
LP001003
Male
Yes
Graduate
No
4583
1508
128
360
Rural
LP001005
Male
Yes
Graduate
Yes
3000
66
360
Urban
Male
Yes
Urban
LP001006
NotGraduate
No
2583
2358
120
360
LP001008
Male
No
Graduate
No
6000
141
360
Urban
LP001011
Male
Yes
Graduate
Yes
5417
4196
267
360
Urban
Male
Yes
No
2333
1516
95
360
Urban
LP001013
NotGraduate
LP001014
Male
Yes
Graduate
3036
2504
158
360
Semiurban
LP001018
Male
Yes
Graduate
No
4006
1526
168
360
Urban
LP001020
Male
Yes
Graduate
No
12841
10968
349
360
Semiurban
LP001024
Male
Yes
Graduate
No
3200
700
70
360
Urban
Yes
109
LP001027
Male
Graduate
2500
1840
360
Urban
LP001028
Male
Yes
Graduate
No
3073
8106
200
360
Urban
EECE49o:IntroductiontoML
46

## Page 47

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
We have two types of features (including output): Numeric and
Categorical
HomeLoanApprovalPrediction
Loan ID
Gender
Marrie
Dependents
Education
Self_Employed
Applicantincome
Coapplicantlncome
LoanAmount
Loan_Amount_Term
Credit_History
Property_Are电
Loan_Status
Male
5849
Urban
LP001002
No
Graduate
No
360
LP001003
Male
Yes
Graduate
No
4583
1508
128
360
Rural
LP001005
Male
Yes
Graduate
Yes
3000
66
360
Urban
LP001006
Male
Yes
NotGraduate
No
2583
2358
120
360
Urban
LP001008
Male
No
Graduate
No
6000
141
360
Urban
LP001011
Male
Yes
Graduate
Yes
5417
4196
267
360
Urban
LP001013
Male
Yes
NotGraduate
No
2333
1516
95
360
Urban
Male
Yes
LP001014
Graduate
No
3036
2504
158
360
Semiurban
LP001018
Male
Yes
Graduate
No
4006
1526
168
360
Urban
LP001020
Male
Yes
No
12841
10968
349
360
Graduate
Semiurban
LP001024
Male
Yes
Graduate
No
3200
700
70
360
Urban
LP001027
Male
Yes
Graduate
2500
1840
109
360
Urban
LP001028
Male
Yes
Graduate
No
3073
8106
200
360
Urban
EECE490:IntroductiontoML
47

## Page 48

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
The goal is to transform all the features to a numeric representation. Obviously, we do not
need to change the features that are already numeric, so let's explore the categorical
features.
First, we need to import our data from kaggle.
import
kagglehub
path = kagglehub.dataset_download("rishikeshkonapure/home-loan-approval")
print("Path to dataset files:", path)
EECE490:IntroductiontoML
48

## Page 49

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
After importing our data we need to load it. From the dataset card on kaggle, we see that
we have two csv files: one for training, and one for testing. We will work on the training
file.
To load the training csv file, we will use the pandas library.
import pandas as pd
home_loan_prediction=pd.read_csv(path +"/Loan sanction train.csv)
home_loan_prediction
Filter
1to25of614entries
Loan ID
Gender
Married
Dependents
Education
SelfEmployedApplicantlncome
Coapplicantlncome
LoanAmount Loan Amount Term
Credit_History Property_Area
Loan
LP001002
Male
No
Graduate
No
5849
0.0
NaN
360.0
1.0
Urban
LP001003
Male
Yes
Graduate
No
4583
1508.0
128.0
360.0
1.0
Rural
Male
Yes
Graduate
Yes
3000
0.0
66.0
360.0
LP001005
1.0
Urban
Yes
Not
LP001006
Male
No
2583
2358.0
120.0
360.0
1.0
Urban
Graduate
LP001008
Male
No
Graduate
No
6000
0.0
141.0
360.0
1.0
Urban
EECE490:IntroductiontoML
49

## Page 50

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Now that we have our dataset, let's select the categorical features. We can know which
features are categorical by using the .infoO function in pandas that would tell us the object
type of the feature.
home_loan_prediction.info()
<class'pandas.core.frame.DataFrame'>
RangeIndex: 614 entries,0 to 613
Data columns （total 13 columns):
Column
Non-Null Count
Dtype
Loan_ID
614 non-nul
object
12345
Gender
601 non-nul
object
Married
61i non-null
object
Dependents
599 non-null
object
Education
614 non-null
object
Self_Employed
582non-null
object
ApplicantIncome
614 non-nult
int64
CoapplicantIncome
614 non-null
float64
LoanAmount
592 non-null
float64
Loan Amount_Term
60o non-null
float64
10
Credit History
564 non-null
float64
11
Property_Area
614 non-null
object
12
Loan_Status
614 non-null
object
dtypes:tloat64(4),1nt64(1),object(8)
EECE490:IntroductiontoML
50
memory usage:62.5+KB

## Page 51

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Alternatively, we can use the .select_dtypesO to select the features that have the 'object
type and print a list of their names.
categorical_features=home_loan_prediction.select_dtypes（include=[object]).columns.tolist()
categoricalfeatures
['LoanID'
'Gender',
"Married',
"Dependents
"Education'
"Self_Employed'
"Property_Area'
Loan_Status']
EECE49O:IntroductiontoML
51

## Page 52

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
The process of transforming a categorical feature into its numeric representation is called
encoding
Encoding
Advantages
Technique
Description
Disadvantages
Label
Assignseachuniquecategory
-Simpleandeasyto
-Introducesarbitrary
Encoding
inafeature a numerical value,
implement
ordinalrelationshipsfor
often incrementally starting
-Suitablefor ordinal
nominaldata
from 0.
data
-Maynotworkwell with
outliers
One-Hot
Convertseachcategoryinto
-Suitablefornominal
-Canleadtoincreased
Encoding
binarycolumns(0or1),with
data
dimensionalityand
eachcolumnrepresentinga
-Avoids introducing
sparsity
uniquecategory.
ordinal relationships
-May causeoverfitting
-Maintainsinformation
withmanycategoriesor
onthevaluesofeach
small samplesizes
variable
Ordinal
Assignsintegerstocategories
-Preservestheorderof
Notsuitablefornominal
Encoding
ina sequentialorder,
categories
data
preservingtheirinherentrank
-Suitablefor ordinal
-Assumesequalspacing
or hierarchy.
data
betweencategories,
whichmaynotbetrue
Target
Replacescategorieswiththe
-Canimprovemodel
-Prone to overfitting,
Encoding
meanofthetarget variablefor
performanceby
especiallywithsmall
eachcategory,basedonthe
incorporatingtarget
datasets
dataset.
information
-Requirescareful
-Suitablefor high-
handling to avoid data
EECE49o:IntroductiontoML
cardinalityfeatures
leakage
52

## Page 53

AMERICAN
Examples of encoding methods
UNIVERSITY
OFBEIRUT
Feature: Color of a rose: Red, White, Yellow, Pink
Label Encoding: 2, 3, 1, 0 (done in alphabetical order unless specified otherwise)
1.
2. 
One-hot encoding: [1, 0, 0, O], [0, 1, 0, 0], [0, O, 1, O], [0, O, 0, 1]
Ordinal Encoding: O, 1, 2, 3 (according to order of occurrence or hierarchy)
3. 
4.
Target Encoding: 0.8, 0.7, 0.9, 0.6 (mean target value, e.g., price or rating, calculated
for each category),
EECE490:IntroductiontoML
53

## Page 54

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Let's explore how we can use each encoding type in python code for the 'property area
feature in our dataset. The first thing we need to do is take a look at the 'categories' of this
feature and their values.
unique_values_of_property_area = home_loan_prediction[Property_Area'l.unique()
unique_values_of_property_area
array(['Urban','Rural','Semiurban'],dtype=object)
EECE49O:IntroductiontoML

## Page 55

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Using label encoding:
from sklearn.preprocessing import LabelEncoder
label_encoder= LabeiEncoder()#initializethelabel encoder class
label_encoded_column=label_encoder.fit_transform(home_loan_prediction['Property_Area"])
print(label_encoded_column)
EECE490:IntroductiontoML

## Page 56

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Using One Hot Encoding:
from sklearn.preprocessing importOneHotEncoder
from sklearn.compose import ColumnTransformer
one_hot_encoder =ColumnTransformer(
[(one_hot'，OneHotEncoder(),［'Property_Area'])],
remainder='drop
one_hot_encoded_column= one_hot_encoder.fit_transform(home_loan_prediction）
print(one_hot_encoded_column)
[[0.0.1.]
[1.0.0.]
[0.0.1.]
[0.0.1.]
[0.0.1.1
[0.1.0.]]
EECE490:IntroductiontoML

## Page 57

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Using ordinal encoding:
ordinal_mapping="Urban":0,"Rural":1,"Semiurban"：2}# assumed hierarchy
ordinalencodedcolumn
=home_loan_prediction[Property_Area].map(ordinal_mapping)
ordinal_encoded_column
Property_Area
609
610
611
EECE49O:IntroductiontoML
57

## Page 58

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Using target encoding with ‘Loan Amount Term' as the target variable.
import numpy as np
target_encoding=home_loan_prediction.groupby"Property_Area)["Loan AmountTerm].mean().to_dict()
target_encoded_column =home_loan_prediction[Property_Area].map(target_encoding)
target_encoded_column
Property_Area
332.800000
345.531429
332.800000
332.800000
332.800000
609
345.531429
EECE49o:IntroductiontoML

## Page 59

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Let's say we're predicting whether students pass an exam (1 = pass, O = fail), and we have
a categorical column for "Subject". Here's the data:
Subject
Passed
Math
Science
Math
Science
History
EECE490:IntroductiontoML

## Page 60

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Step 1: Calculate the mean for each category
For each subject, we calculate the average of the "Passed" column:
Math: (1 + 0) / 2 = 0.5
Science: (0 + 1) / 2 = 0.5
History: (1) = 1.0
EECE49O:IntroductiontoML
60

## Page 61

Numerical Representation of Tabular Data
AMERICAN
UNIVERSITY
OFBEIRUT
Step 2: Replace categories with these averages
Now, we replace the subject names with the calculated mean values:
Subject
Passed
Target Subject Encoded
Math
0.5
Science
0.5
Math
0.5
History
Science
0.5
EECE490:IntroductiontoML
61

## Page 62

AMERICAN
UNIVERSITY
OFBEIRUT
Image
EECE490:IntroductiontoML
62

## Page 63

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
To understand how to represent an image in a numerical format, we need to understand
what makes an image. The smallest building block of an image is called a pixel.
EECE490:IntroductiontoML
63

## Page 64

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
The size of an image is described by the number of pixels in the height and the width.
Example: 1920x1080.
This means that the screen will have
width of 1,920 pixels
height of 1,080 pixels.
This results in a grand total of
2,073,600 pixels on-screen.
Whatthecomputersees
Each pixel has an intensity value that
describes the intensity of color at that
pixel.
EECE490:IntroductiontoML
64

## Page 65

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
The matrix of pixel intensities in an image is used as a numeric representation of that
image.
The range of an image's pixel intensity depends on the image type.
We will go through the main image
types:
Black and white
Grayscale
BlackandWhite
Grayscale
RGB
RGB
3DS
RGBA
Multi-Spectral
Depth Maps
EECE49O:IntroductiontoML
RGBA
Multi-Spectral
DepthMaps

## Page 66

Manipulating Image Data: OpenCV Library
AMERICAN
UNIVERSITY
OFBEIRUT
To visualize the pixel values, we will use the opencv library to load the image and print its
values.
For readability, we will resize the images to a smaller size.
import
Cv2
image
cv2.imread('path')
image
cv2.resize(image,(15, 15))
image
EECE49o:IntroductiontoML
66

## Page 67

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
Black and white images: Pixels are either O (black) or 1 (white), representing a binary
image.
image= cv2.imread(/content/dino.png
CV2.IMREADGRAYSCALE)
image=cv2.resize(image,（15,15))
binary_image=cv2.threshold（image,100,1,cv2.THRESH_BINARY)
binary_image
ndarray(15,15)
hide data
array([[i, 1,
1ll,dtype=uint8)
EECE490:IntroductiontoML
67

## Page 68

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
image=cv2.imread(/content/dino.png',cv2.IMREAD_GRAYSCALE)
Grayscale Images:
image =cv2.resize(image,（1515))
image
Pixel values range from O (black) to
ndarray(15,15)
hidedata
255 (white) for 8-bit images.
array([[255,255,255,255,255,255,255,255,255,255,255,255,255,
255，2551
[255,255,254,254,254,254,254,254,254,254,254,254,254,
Higher bit-depth grayscale images
254，2551,
[255,255,255,255,255,255,255,255,
0.
0,255,
255，255]
(e.g., 16-bit) extend this range.
[255,255,255,255,255,255,255,255,
0,
255,
255，255]
[255,255,255,255,255,255,255,255,
0.
0,255,
255，2551
174
150
12
129
161
161
[255,255,255,255,255，255,255,255,
87，255，255,
62
110
210
180
154
255，255],
10
10%
[255,255,255,255,255，255,255,253,
0,255，255,255,
255，255]，
105
124
2D4
100
[255，255，255，255,
255,
O,
1，255，255，255,
197
251
227
20
255,255，
172
207
253
233
214
220
205
[255,255,254,254,
25，254，254,254,
209
215
211
158
169
254,255]
165
[255,255,255，255,
187.255，255，255
255，2551
114
217
178
[255，255,255，255,255,
0，255,255，255,255,
174
155
145
228
234
255，255],
150
214
241
[255，255,255,255,255，251,
224
0，253,255,255，255,255,255,
150
224
210
137
255，255],
190
214
243
[255，255,255,255,255，255，148,255,255,255,255,255，255,
255,255],
[255，255,255，255,255,255,
0,255,
0,255，255,255,255,
237
12
200
24
255，255]
123
200
[255,255,255，255,255，255，255，255，255,255，255，255,255,
EECE490:IntroductiontoML
255255]l，dtype=uint8)

## Page 69

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
RGB images: each pixel in an RGB image can
be represented as three values: Red, Green, and
Blue.
100
123
147
Thus, RGB images can be represented as three
channels. Each channel represents one red,
122
161
200
148
202
246
green, and blue intensities respectively.
#642b4e
#7b4360
#936073
R:100
R:
123
R:147
G:
43
67
G:96
B:
78
B:
96
B:
115
43
67
96
#7a4360
#a1727a
#c89c8f
R:161
R:3
122
R:200
67
114
156
G:
67
G:114
G:156
B:
96
B:
122
B:143
95
155
208
#945f71
#ca9b91
#f6d0ac
R:148
R:202
R:246
G:
95
G:155
G:208
145
B:172
B:
113
B:
78
96
115
96
122
143
EECE490:IntroductiontoML
69
113
145
172

## Page 70

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
RGBA images: Similar to RGB but with an additional alpha channel for transparency,
where the alpha value typically ranges from 0 (fully transparent) to 255 (fully opaque).
index:0, 1,2,3,4,5,6,7,8,9,10,11...
[r,g,b,a,r,g,b,a,r,g,b,a,...
EECE49O:IntroductiontoML
70

## Page 71

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
Multi-Spectral images: Images captured across multiple wavelengths of the
electromagnetic spectrum, typically beyond the standard visible light range (red, green.
and blue).
RGB
MULTISPECTRAL
HYPERSPECTRAL
3separatedbands
N separatedbands
ContinuousSpectrum
EECE49O:IntroductiontoML
Wavelength (nm)
71
Wavelength (nm)
Wavelength (nm)

## Page 72

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
Multi-Spectral images: Images captured across multiple wavelengths of the
electromagnetic spectrum, typically beyond the standard visible light range (red, green,
and blue).
Commonly include 4-12 spectral bands, compared to the 3 bands (RGB) in standard
images. Examples: Visible (RGB), near-infrared (NIR), short-wave infrared (SWIR), and
ultraviolet (UV)
EECE49O:IntroductiontoML
72

## Page 73

Numerical Representation of Image Data
AMERICAN
UNIVERSITY
OFBEIRUT
Depth Maps: A representation of the distances between the camera (or sensor) and objects
in a scene, where each pixel's value corresponds to the depth (or distance) of that point.
These maps are typically grayscale images where brighter pixels represent objects closer to
the camera, and darker pixels represent objects farther away.
EECE490:IntroductiontoML
73

## Page 74

AMERICAN
HAI
UNIVERSITY
OFBEIRUT
Audio and Time
Series
EECE490:IntroductiontoML
74

## Page 75

Numerical Representation of Audio & Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
Depending on your application, time series and audio data can be transformed to either an
image representation or tabular representation.
13,112.
AnalyzingSensorData
VisualizingStockMarketTrends
MP3
AudioFeatureExtraction
SpectrogramofSoundWaves
EECE490:IntroductiontoML
75

## Page 76

Sliding Window
AMERICAN
UNIVERSITY
OFBEIRUT
An approach used to capture discrete instances of continuous data that can be used for
image or tabular transformation.
After segmenting the data into windows, a ‘window function' is applied to each segment to
reduce the edge effects (discontinuities) that would otherwise be introduced by dividing
the signal into chunks.
Timeseries
Time
points
10
15
EECE490:IntroductiontoML
76

## Page 77

AMERICAN
Window Function
UNIVERSITY
OFBEIRUT
A window function is a mathematical function that is applied to each segment of the
audio signal before performing any analysis (like Fourier Transform). The purpose of the
window function is to smooth the signal at the edges of each segment, reducing the
abrupt discontinuities.
This minimizes the spectral leakage (energy spreading into other frequency bins) that
results from discontinuities at the edges of the windows.
EECE49O:IntroductiontoML
77

## Page 78

AMERICAN
Window Function
UNIVERSITY
OFBEIRUT
DIVIDEDINTO
SEGMENTS
AUDIOSIGNAL
APPLYWINDOWFUNCTION
RAWSEGMENTS
WITHWINDOW FUNCTION
Amplitude
EECE
Discontinuities attheedges
SmoothedSegments
78

## Page 79

AMERICAN
Window Function
UNIVERSITY
OFBEIRUT
Amplitude
Discontinuities at the edges
SmoothedSegments
WITHOUTWINDOW
WITH WINDOW FUNCTION
Macgintude
EECE
79
SpectralLeakage
ReducedLeakage

## Page 80

AMERICAN
Window Function
UNIVERSITY
OFBEIRUT
Macgintude
Spectral Leakage
ReducedLeakage
WINDOWFUNCTIONREDUCESSPECTRALLEAKAGE
Minimizing energy spreading into other frequency bins.
EECE490:lntroductiontoML
80

## Page 81

Tabular Representation of Audio & Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
Tabular representation of Audio and Time series data can be achieved by documenting the
values of each window as a row in a structured representation.
Featuresthatcanbeinferredfromthe
selectedwindow
Is itTime
IsitAudio
Series Data?
Data?
Basic
Temporal
Frequency
Custom
Energy
Pitch
Spectral
Mel-
Statistics
Features
Features
Features
Features
Features
Frequency
Features
Features
EECE490:IntroductiontoML
81

## Page 82

Image Representation of Audio & Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
Spectrograms are created by:
Signal
Applying Short Time Fourier Transform
WindowLength
on the window after the window function
Windows
has been applied.
Hop
Overlap
Length
Length
Segmentation
/ Windowing
FFT
FFTOutput1
FFTOutput2
FFTOutput3
EECE490:IntroductiontoML

## Page 83

AMERICAN
Image Representation of Audio & Time Series Data
UNIVERSITY
OFBEIRUT
Spectrograms are created by:
Signal
Applying Short Time Fourier Transform
WindowLength
on the window after the window function
Windows
has been applied.
Hop
Overlap
Length
Length
2.
Then, STFT is converted to a log scale to
better match human hearing sensitivity (we
Segmentation
/ Windowing
are more sensitive to changes in lower
frequencies than higher ones).
FFT
FFTOutput1
FFTOutput3
FFTOutput2
EECE490:IntroductiontoML
83

## Page 84

Image Representation of Audio & Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
Spectrograms are created by:
Spectrogram1
+0dB
3.
The spectrogram is then created by stacking
-10dB
20
the frequency content of each windowed
-20dB
segment along the time axis.
40
--30dB
Frequency
60
-40dB
80
-50dB
-60dB
100
-70dB
120
-80dB
25
50
Time
EECE490:IntroductiontoML
84

## Page 85

AMERICAN
Reminder of Fourier Transform
UNIVERSITY
OFBEIRUT
The Fourier Transform (FT) converts a signal from the time domain (how a signal
changes over time) to the frequency domain (what frequencies are present in the signal
and their amplitudes).
Applications of Fourier Transform
Solving Differential Equations
Simplifies certain equations in the frequency domain
Compression
Reduces data by focusing on key frequencies
Frequency Analysis
Identifies dominant frequencies in signals
frequency
Signal Filtering
Separates useful signal components from noise
time
EECE490:IntroductiontoML
85

## Page 86

AMERICAN
Reminder of Fourier Transform
UNIVERSITY
OFBEIRUT
Fourier transform variations:
Discrete Fourier Transform
periodic
DFT
discrete
Analyzes digital signals sampled at finite points.
discrete
periodic
essential for computing systems.
Fast Fourier Transform
An efficient algorithm for computing DFT, reducing
per
periodic
discrete
complexity for real-time use.
Short-Time Fourier Transform
Analyzes non-stationary signals with a time-frequency
not discrete
not periodic
representation.
not periodic
notdiscrete
Inverse Fourier Transform
Converts frequency data back to the time domain,
DTFT
completing the analysis cycle.
discrete
periodic
Continuous Fourier Transform
The original transform for continuous, infinite-duration signals, useful in theory
EECE490:IntroductiontoML
86

## Page 87

Image Representation of Audio & Time Series Data
AMERICAN
UNIVERSITY
OFBEIRUT
A more advanced version of the spectrogram is
the Mel-frequency image.
+0 dB
1.
Compute the spectrogram of the signal.
8192
-10dB
2.
Apply the Mel Filter Bank that divides the
4096
-20dB
frequency range (e.g., 0-8000 Hz for a 16 kHz
-30dB
2048
signal) into N Mel bands (e.g., 40 bands).
-40dB
-50dB
For each Mel band, compute the power (square
1024
of the magnitude) of the frequencies within that
F-60dB
512
band.
-70dB
80dB
10
15
20
25
OE
35
40
4.
Plot the log power values of the Mel bands
Time
over time to create a 2D image
EECE490:IntroductiontoML
87

## Page 88

AMERICAN
UNIVERSITY
OFBEIRUT
1866
EECE490:IntroductiontoML
88

## Page 89

AMERICAN
UNIVERSITY
OFBEIRUT
Text
EECE490:IntroductiontoML
89

## Page 90

AMERICAN
Text Preprocessing Components
UNIVERSITY
OFBEIRUT
Vocabulary
60P
barked
loudly
Setof unique
Vocabulary
Vocabulary
texttokens
The
barked
loudly
Tokenization
Tokenization
Tokenization
Splitstextinto
Encoding
smaller units
The
barked
loudly
Decoding
Encoding
Encoding
Convertstextto
5291
810
numericalformat
510
1502
Decoding
Thedog barked loudly
Thedogbarked loudly
.Translatesnumerical
data back to text
EECE490:IntroductiontoML
90

## Page 91

Numerical Representation of Text Data
AMERICAN
UNIVERSITY
OFBEIRUT
Before we transform text into its numeric format, we need to pre-process the text:
Mandatory pre-processing:
1.
Tokenization
2.
Vocabulary Building
Optional pre-processing:
1.
Remove links, tags, emojis, stop words, extra spaces and punctuations.
Transform all text into lower case.
3.
Replace accented characters, numbers, and special characters with a different representation.
EECE49O:IntroductiontoML
91

## Page 92

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
Tokenization: The process of segmenting text into smaller, discrete units called tokens.
such as words, subwords, or characters. These tokens serve as the basic building blocks
for representing text in a machine learning model, where each token is mapped to a
unique index or representation.
tokenization
tokenized output
text input
EECE49O:IntroductiontoML
92

## Page 93

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
5 main types of tokenization are used to process text for natural language models:
Character-Level
Tokenization
Word Level
love
cats
Tokenization
["t',"love','cats',"!"]
Byte-Level
32
108
111
118
101
32
99
97
116
115
115
Tokenization
[73,32,108,111,118,101,32,99,97, 116,115,33]
Sub-Word Level
love
cat
Tokenization
["l',"love','cat','s,"!"]
Sentence-Level
[ lovecats!]
Tokenization
["I lovecats!"]
EECE490:IntroductiontoML
93

## Page 94

AMERICAN
UNIVERSITY
OFBEIRUT
Overview of Tokenization
Methods
EECE490:IntroductiontoML
94

## Page 95

Byte Pair Encoding (BPE)
AMERICAN
UNIVERSITY
OFBEIRUT
Initialize the text sequence
1.
Example: "banana" → b a n a n a
2.
Identify the most frequent adjacent pair
The pair "a n" appears most frequently
3.
Merge the selected pair
Updated sequence: b AN a n a
4.
Repeat the merging process
Final sequence: b AN AN a
Result: The text is tokenized into fewer subword units, reducing vocabulary size while preserving structure.
EECE490:IntroductiontoML
95

## Page 96

AMERICAN
WordPiece Tokenization
UNIVERSITY
OFBEIRUT
Input word
unhappiness
excist in
vocab?
FinalTokens
No
happi
un
##ness
un
happiness
excist in
vocab?
Yes
happi
##ness
Reducing vocabulary size while preserving
meaning
EECE490:IntroductiontoML
96

## Page 97

AMERICAN
BERT Tokenization
UNIVERSITY
OFBEIRUT
Playing outside is fun
EECE490:IntroductiontoML
97

## Page 98

AMERICAN
UNIVERSITY
OFBEIRUT
Code Reference
EECE490:IntroductiontoML
98

## Page 99

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
Python implementation of character level tokenization.
def character_tokenize(text):
return list(text)
text ="Tokenization is essential.
character_tokens=character_tokenize(text)
print(character_tokens)
['T','o'
Python implementation of byte level tokenization.
defbyte_level_tokenize(text)：
return[eforcintext.encode(!utf-8')
text ="Tokenization is essential.
byte_tokens =byte_level_tokenize(text)
print（byte_tokens)
[84,111,107,101,110,105,122,97,116,105,111,110,32,105,115,32,101115,115,101,110,116,105,97,108,46,32,240,159,152,132]
EECE490:IntroductiontoML
99

## Page 100

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
Some characters are represented by multiple bytes, like emojis.
lengthof byte tokenization:31
length ofcharacter tokenization 28
EECE490:IntroductiontoML
100

## Page 101

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
Python implementation of word level
import nltk
nltk.download(punkt_tab')
tokenization.
from nltk.tokenize import word tokenize
text = "Tokenization is essential.
defwordtokenize_nltk(text):
Different methods and libraries might
return word_tokenize(text)
wordtokens_nltk =word tokenize nltk(text)
tokenize the same string differently based
print(fNLTKwordlevel tokenization word tokens_nltk)
from spacy.lang.en import English
on the pre-processing techniques used.
nlp=English()
def word_tokenize_spacy(text):
return[token.text for token in nlp(text)]
word_tokens_spacy=word_tokenize_spacy(text)
print(fSpacy word leveltokenization(word_tokens_spacy)")
import re
defword tokenize regex(text):
return re.findall(r/blw+lb,text)
word_tokens_regex=word_tokenize_regex(text)
print(f"Regex word Level tokenization(word_tokens_regexy")
[nltk data] Downloading package punkt_tab to /root/nltk_data..
[nltkdatal
Unzipping tokenizers/punkt tab.zip
NLTK word level tokenization['Tokenization
essential'
EECE490:IntroductiontoML
Spacy word level tokenization ['Tokenization'
essential'
Regex word level tokenization【'Tokenization'
is
essential

## Page 102

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
A unigram language model is trained on a corpus of data and can be loaded and used for
tokenization.
import
sentencepieceas spm
# Load apre-trained Sentencepiece model
sp= spm.SentencePieceProcessor(model_file=/content/test_model.model')
#Encode a sentenceintosubword strings
encoded_strings =sp.encode('Thisis a test',out_type=str)
print(encoded_strings)
['_This',.
t',est']
EECE490:IntroductiontoML
102

## Page 103

Numerical Representation of Text: Tokenization
AMERICAN
UNIVERSITY
OFBEIRUT
Sentence Tokenizers are straightforward, where they are either rule based like NLK.
Spacy, Regex, and CoreNLP. Otherwise, a machine learning model can be trained to
predict the boundaries of sentences since rule-based approaches might become too
nuanced.
Whichsentencetokenization
approachto use?
808
Rule-BasedApproaches
MachineLearning Models
Suitableforstraightforward
Offersflexibilityand
tasks but maystrugglewith
adaptabilitytocomplex
nuancedlanguage
languagepatterns.
EECE490:IntroductiontoML
103

## Page 104

Vocabulary Building
AMERICAN
UNIVERSITY
OFBEIRUT
Special tokens are added to the vocabulary to account for different cases:
《UNK>
for unknown words (words that did not occur in the training corpus)
<STRT>
fortokensatthebeginningofsentences
《END>
forthe last token in a sentence orparagraph.
</W>
in case of byte, character,orsub-word encoding,thistoken is
used to indicate the end of a word.
There are many more special sequences that we will come across in the upcoming chapters.
EECE490:IntroductiontoML
104

## Page 105

Numerical Representation of Text Data
AMERICAN
UNIVERSITY
OFBEIRUT
A vector, in computer science, is an array of numbers designed to be expressive and
feature-rich, effectively representing real-world objects or concepts in a structured
numerical format, that lives in some space R^d.
King
Queen
Queen
Men
Men
Men
Women
Women
Women
EECE490:IntroductiontoML
105

## Page 106

Numerical Representation of Text Data
AMERICAN
UNIVERSITY
OFBEIRUT
A vector appears far more expressive than a simple ID in a vocabulary, as it provides a
nuanced representation of a word. The key question, which we will briefly state now and
elaborate on later, is: how do we effectively form such a vector?
Object 1
[0.60.30.1.. ]
EmbeddingModel
Object 2
[0.20.7
0.3.J
[0.1 0.40.2...]
Object3
EECE490:IntroductiontoML
106

## Page 107

Numerical Representation of Text Data
AMERICAN
UNIVERSITY
OFBEIRUT
How can we know what is the perfect vector to use for our problem?
StatisticalMethods
Embeddings
Advanced&Data-Driven
Traditional&Interpretable
Well-DefinedProblems
Complex,High-DimensionalData
y= aX+b
RegressionAnalysis
Logistic Model
NeuralNetwork
VectorSpace
FP
TP
FP
FP
TN
Confusion Matrix
Text&ImageEmbeddings
Simple&Interpretable
Powerful&Flexible
Choosing the
PerfectVector?
EECE490:IntroductiontoML
107

## Page 108

AMERICAN
UNIVERSITY
OFBEIRUT
Code Reference
(BOW, TFIdf, a
and
Word2Vec)
EECE490:IntroductiontoML
108

## Page 109

Vectorization - Bag of Words
AMERICAN
UNIVERSITY
OFBEIRUT
from collections import Counter
defbag_of_words(text):
# Tokenizethetext (you can use any tokenization method you prefer)
tokens = word_tokenize_regex(text.lower()) # Convert to lowercasefor consistency
# Remove punctuation andother non-alphanumericcharacters
tokens =ltoken for token intokens if token.isalnum()
#Count thefrequencyofeach word
word_counts =Counter(tokens)
return word_counts
#Exampleusage
text = This isa sample text. This text is used forbagof words demonstration.
word_counts=bag_of_words(text)
word counts
Counter('this':2,
"is':2,
'a': 1,
'sample':1,
'text':2,
'used':1,
'for':1,
"bag': 1,
'of':1,
"words':1,
EECE490:IntroductiontoML
109
"demonstration':1})

## Page 110

AMERICAN
Vectorization - TF-IDF
UNIVERSITY
OFBEIRUT
def word tokenize regex(text):
#Simpleregex-basedtokenizer
return re.findali(rlw+,text)
def calculate_term_frequency(token,tokens_in_document):
# Calculate termfrequencyfora specifictokeninthe document
frequency_of_all_tokens=Counter(tokens_in_document)
frequency_of_token =frequency_of_ail_tokens[token]
return frequencyof token /len(tokensin document)
defcalculate_inverse_document_frequency(token,corpus)
#CalculateIDFfora specifictoken
number_of_documents_that_contain_token =sum(1 for document in corpus if token in word_tokenize_regex(document.lower()))
number_of_documents_in_corpus= len(corpus)
returnmath.log(number_of_documents_in_corpus/(1+number_of_documents_that_contain_token))
deftfidf(document,corpus):
tokens_in_document =word_tokenize_regex(document.lower())
tfidf_scores =
for token in tokens_in_document:
term_frequency=calculate_term_frequency(token,tokens_in_document)
inverse_document_frequency=calculate_inverse_document_frequency(token,corpus)
tfidf_scores[tokenli=term_frequency * inverse_document_frequency
return tfidf_scores
EECE490:IntroductiontoML
110

## Page 111

AMERICAN
Embeddings - Word2Vec Model
UNIVERSITY
OFBEIRUT
from gensim.models import Word2Vec
#Sampletextfordemonstration
sentences=[
[this','is,a','sample',sentence']
[another'，sentence,ifor!，！demonstration']
# Train a Word2Vec model(replace with your own model ordata)
model =Word2Vec(sentences,vector_size=1o0,window=5,min_count=1,workers=4)
#Gettheembedding
for aword
word=sentence
if word inmodel.wv:
embedding = model.wv[word]
print(f"Embedding for (word":{embedding}")
else:
print(f"wordword)not foundinvocabulary.")
EECE49O:IntroductiontoML
111

## Page 112

Embeddings
AMERICAN
UNIVERSITY
OFBEIRUT
An embedding is a dense, multidimensional representation of a token that encodes
semantic, contextual, and statistical information, capturing relationships and patterns
within the data.
images
0.6
0.3
0.1
Embedding Model
0.8
0.5
0.3
Documents
0.4
0.2
0.9
objectsasvectors
Audio
EECE49o:IntroductiontoML
112

## Page 113

Embeddings
AMERICAN
UNIVERSITY
OFBEIRUT
Embeddings are generated through machine learning models that are trained
specifically to output this numeric representation of text, so we can learn meanings and
semantics of the tokens.
15
400
10
computer
350
300
android
250
200
facebooks
jmpulsive
150
hacker
100
0.0
nvestor
50
-600
-500
-400
nsa
-300
800
-200
-10gatalogue
data
600
400
0.5
handinharod
200
100
0.75
0.50
0.25
0.00
0.25
0.50
0.75
1.00
roiled
EECE49O:IntroductiontoML
113

## Page 114

Embeddings
AMERICAN
UNIVERSITY
OFBEIRUT
First Effective way to Learn Embeddings [2007, Bengio]
A Neural Probabilistic Language Model
Yoshua Bengio
BENGIOYOIRO.UMONTREALCA
Rejean Ducharme
DUCHARMEOIRO.UMONIREALCA
Pascal Vincent
VINCENTPOIRO.UMONTREAL.CA
ChristianJauvin
JAUVINCQIRO.UMONTREALCA
Departementd Informatique et Recherche Operationnelle
Centre de Recherche Mathematiques
Universite de Montreal, Montreal, Quebec, Canada
Editors: Jaz Kandola, Thomas Hofmann, Tomaso Poggio and John Shawe-Taylor
EECE490:IntroductiontoML
114

## Page 115

AMERICAN
UNIVERSITY
OFBEIRUT
Video Data
EECE490:IntroductiontoML
115

## Page 116

Numerical Representation of Video Data
AMERICAN
UNIVERSITY
OFBEIRUT
Video data
Motion
Object
Includes
Detection
Detection
Audio
Speach
analysis
audio
analysis
Transcription For
NLP
OpticalFlow
Frames with
Sliding Window
Representation
Temporal Properties
Analysis
NLP Processing
Outcome
Sliding Window
Analysis
EECE490:IntroductiontoML
116

## Page 117

AMERICAN
UNIVERSITY
OFBEIRUT
Thank You
EECE490:IntroductiontoML
117
