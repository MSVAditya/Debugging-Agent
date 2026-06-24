**CHAPTER 1**

**INTRODUCTION**

**1.1 PROBLEM DEFINITION**

With the overwhelming amount of textual information presented in
scientific literature, there is a need for effective automated
processing that can help to locate, gather and make use of knowledge
encoded in literature that is available electronically. Finally, data is
everything when it is a need to extract content from the raw data it is
being a problem and taking long duration to solve the thing. Develop a
solution that makes easier in converting of Unstructured to structured
data that should categorize and should store every related thing
together. The problem where terabytes of data that is been converted to
structured, basic overview of the technologies that are acting as the
booming things right now in the data industries.

**1.2 EXISTING SYSTEM**

Day by day the amount of data is rapidly increasing, all the social
media, Government sectors were turning towards paperless system. When
all the sectors starting to change their perspective a huge amount of
Un-Structured data is generating day to day. Finally, data is
everything, when it is a need to extract content from the raw data it is
being a problem and taking long duration to solve the thing. So,
developing a solution that makes easier in converting of Unstructured to
structured data that should categorize and should store every related
thing together. At the document level, one of the most useful ways to
understand text is by analyzing its topics.

The process of learning, recognizing, and extracting these topics across
a collection of documents is called topic modelling. Latent Semantic
Analysis, or LSA is one of the basic techniques in topic modeling. LSA
model are used to make topics for given data. The input which is Bag of
words in matrix format. LSA focus on reducing matrix dimension but not
solves topic modeling problems. Although it solves some reducing matrix
but it is not efficient due to their limitations.

**1.2.1 DISADVANTAGES OF EXISTING SYSTEM**

-   Difficult to determine the number of topics.

-   Difficult to interpret loading values with probability meaning.

-   Difficult to label a topic in some cases using words in the topic.

-   LSA is relatively difficult to apply for large amount of data
    because it needs more computation & also more space is needed to
    save data which may lead to low performance.

-   It is a linear model, so not the best solution to handle non-linear
    dependencies.

**1.3 PROPSED SYSTEM**

To work on unstructured data which is massive at present. we decide to
group the data depending on type and classifying them based on their
respective topics. Every company is now using their own approaches to
make the unstructured to a structure. Government was also facing the
same issues in the society. Through Python it is flexible to achieve the
ML technique of understanding those files, based on the irtypes and
Topics. Through this, it is been able to modify the systems to
understand the files which are in unstructured format. The proposed tool
will help to reduce their time on that, just by running the tool and
extracting content. Through Python it is flexible to achieve the ML
technique of understanding those files, basedontheirtypesandtopics.

To play with un-structured data, using LDA on the Bag of words and
targeting for accurate result. LDA which has more computational power
and have shown more accuracy than traditional models. LDA it is to be
able to extract meaning from text at every level -word, paragraph,
document and learns word, document, and topic vectors. Implementation of
an algorithm that can classify the data and can visualize the data using
some machine learning algorithms and the techniques.

![](media/image1.png){width="4.425in" height="2.1166666666666667in"}

**Fig 01:Proposed system of LDA**

**1.3.1 ADVANTAGES OF PROPOSED SYSTEM**

-   LDA model reduces the work to process data than LSA.

-   LDA can perform work at the same time that other tasks are being
    done. 

-   It is easy to represent data in visual format as required by the
    user.

-   It doesn't take much time to automate the data to give best
    results**.**

**1.4 SOFTWARE AND HARDWARE REQUIREMENTS**

**Software requirements:**

-   Operating System - Windows 7/8/9/10-64bit.

-   Language - Python 3.7

-   Application Software - Jupyter Notebook

-   Packages - NumPy, sklearn, matplotlib, pyLDAvis,

**Hardware requirements:**

-   Processor - Intel dual core or i3 or i5+ processor8 (This can be
    done using

GPU also but here we have done using CPU).

-   RAM - 8GB (min).

-   Hard Disk - 1TB.

**1.5 MODULE DESCRIPTION**

**Step 1: Data preprocessing**

This will try to clean our text data as much as possible. The idea is to
remove the punctuations, numbers, and special characters all in one step
using the regex replace ("\[\^a-z A-Z#\]"," "), which will replace
everything, except alphabets with space. Then this will remove shorter
words because they usually don't contain useful information. Finally, it
will make all the text, Lower case to nullify case sensitivity.

**Step 2: Tokenization**

To remove stop-words from the documents, the task is to tokenize the
text, i.e., split the stringoftextintoindividualtokensorwords. It's good
practice to remove the stop-words from the text data as they are mostly
clutter and hardly carry any
information.Afterthat,stitchthetokensbacktogetheroncethestop- words
areremoved.
Stop-wordsaretermslike'it','they','am','been','about','because',
'while',etc.

**Step 3: LDA Algorithm**

The **LDA** stands for Latent Dirichlet Allocation, and it is a type of
topic modeling algorithm. The purpose of LDA is to learn the
representation of a fixed number of topics, and given this number of
topics learn the topic distribution that each document in a collection
of documents. The LDAalgorithmcanbeimplementedeasilyandefficiently.

**Step 4:Training the model**

The model will be trained in such a way that the words will be detected
and will be sorted according to their topics. Some times there will
arise a situation where a user will be added to list and the details of
the new user should be updated in the already existing model.

**Step 5:Visualization**

Theoutputthatwillbegeneratedcanbedisplayedintheformofaheatmap,ahistogram,acluster
map and in many ways. Histogram is a display of statistical information
that uses rectangles toshow
thefrequencyofdataitemsinsuccessivenumericalintervalsofequalsize.

To find out how distinct our topics are visualization should be done. Of
course, visualization will be not more than 3 dimensions, but there are
techniques which can help us visualize high dimensional data into lower
dimensions.

**1.6 SYSTEM REQUIREMENT SPECIFICATION**

A System Requirements Specification (SRS) - a requirements specification
for a software system - is a complete description of the behavior of a
system to be developed. It includes a set of data flow diagrams that
describe all the interactions the users will have with the software. Use
cases are also known as functional requirements. In addition to use
cases, the SRS also contains non-functional (or supplementary)
requirements.Non-functional requirements are requirements which impose
constraints on the design or implementation (such as performance
engineering requirements, quality standards, or design constraints).

**1.6.1 FUNCTIONAL REQUIREMENTS**

In software engineering, a functional requirement defines a function of
a software system or its component. A function is described as a set of
inputs, the behavior, and outputs (see also software). Functional
requirements may be calculations, technical details, data manipulation
and processing and other specific functionality that define what a
system is supposed to accomplish. Behavioral requirements describing all
the cases where the system uses the functional requirements are captured
in use cases. Generally, functional requirements are expressed in the
form **"system shall do \<requirement\>"**. The plan for implementing
functional requirements is detailed in the system design. In
requirements engineering, functional requirements specify particular
results of a system. Functional requirements drive the application
architecture of a system. A requirements analyst generates use cases
after gathering and validating a set of functional requirements. The
hierarchy of functional requirements is: user/stakeholder request -\>
feature -\> use case -\> business rule. Functional requirements drive
the application architecture of a system. Arequirements analyst
generates use cases after gathering and validating a set of functional
requirements. Functional requirements may be technical details, data
manipulation and other specific functionality of the project is to
provide the information to theuser.

The following are the Functional requirements of our system:

-   First, give the corpus (text, documents).

-   A Bag of words are generated by pre-processing and tokenization.

-   After that the model should be build, trained and gives topics
    accordingly.

-   Use of Machine Learning and Text categorization.

> **Sampling dialog box**
>
> **Input Range**   Enter the references for the range of data that
> contains the population of values that you want to sample. Microsoft
> Office Excel draws samples from the first column, then the second
> column, and so on.
>
> **Labels**   Select if the first row or column of your input range
> contains labels. Clear if your input range has no labels. Excel
> generates the appropriate data labels for the output table.
>
> **Sampling Method**   Click **Periodic** or **Random** to indicate the
> sampling interval that you want.
>
> **Period**   Enter the periodic interval at which you want the
> sampling to take place. The *period*-th value in the input range and
> every *period*-th value thereafter are copied to the output column.
> Sampling stops when the end of the input range is reached.
>
> **Number of Samples**   Enter the number of random values that you
> want in the output column. Each value is drawn from a random position
> in the input range, and any number can be selected more than once.
>
> **Output Range**   Enter the reference for the upper-left cell of the
> output table. Data is written in a single column below the cell. If
> you select **Periodic**, the number of values in the output table is
> equal to the number of values in the input range, divided by the
> sampling rate. If you select **Random**, the number of values in the
> output table is equal to the number of samples.
>
> **New Worksheet Ply**   Click to insert a new worksheet in the current
> workbook and paste the results starting at cell A1 of the new
> worksheet. To name the new worksheet, type a name in the box.
>
> **New Workbook**   Click to create a new workbook in which results are
> added to a new worksheet.

**1.6.2 NON-FUNCTIONAL REQUIREMENTS**

In systems engineering and requirements engineering, a non-functional
requirement is a requirement that specifies criteria that can be used to
judge the operation of a system, rather than specific behaviors. This
should be contrasted with functional requirements that define specific
behavior or functions. The plan for implementing non-functional
requirements is detailed in the system architecture.

-   **Efficiency:** Specifies how well the software system handles
    capacity, throughput, and response time. In the existing system that
    we are implementing now gives the accurate result when compared with
    the existing one.

-   **Flexibility:** We are providing the flexibility to the existing
    system by adding the data to dataset. Number of documents or extra
    data can be added in any point of time without disturbance.

-   **Availability:** A system's availability is the amount of time that
    is operational and available for use. As our system will be used by
    organization at any time and system must be available always.

-   **Accessibility:** Specifies how well the software utilizes scarce
    resources: CPU cycles, disk space, memory, bandwidth, etc. Since
    this is developed as pc client application this will able to access
    only single user at a time.

-   **Portability:**

Portability specifies the ease with which the software can be installed
on all necessary platforms, and the platforms on which it is expected to
run. By using appropriate server versions released for different
platforms our project can be operated on any operating system.

**CHAPTER 2**

**SYSTEM ANALYSIS**

**2.1 FLOW ORIENTED MODELING**

**2.1.1Data Flow Diagram (DFD)**

A Data Flow Diagram (DFD) is also known as a Process Model.  Process
Modeling is an analysis technique used to capture the flow of inputs
through a system (or group of processes) to their resulting output.  The
model is fairly simple in that there are only four types of symbols --
process, dataflow, external entity, data store.

Process Modeling is used to visually represent what a system is
doing.  It is much easier to look at a picture and understand the
essence than to read through verbiage describing the activities.  System
Analyst after talking with various users will create DFD diagrams and
then show them to users to verify that their understanding is
correct.  The process models can be created to represent an existing
system as well as a proposed system.

The following are some of the symbols in Process Modeling represents.

-   Process

-   Data Object

-   Data Store

-   External entity

+---------------------------------------------------------------------+---+
| **Process:** An activity or a function that is performed for some   |   |
| specific reason; can be manual or Computerized; ultimately each     |   |
| process should perform only one activity.                           |   |
|                                                                     |   |
| **Symbol:**                                                         |   |
+=====================================================================+===+
| **Data Flow:**                                                      |   |
|                                                                     |   |
| Single piece of data or logical collection of information like a    |   |
| bill.                                                               |   |
|                                                                     |   |
| **Symbol:**                                                         |   |
+---------------------------------------------------------------------+---+
| **Data Store:**Collection of data that is permanently stored.       |   |
|                                                                     |   |
| **Symbol:**                                                         |   |
|                                                                     |   |
| ![http://members.tripod.com/%7Emyyee/                               |   |
| cs457/datastore.gif](media/image2.png){width="2.0555555555555554in" |   |
| height="0.7291666666666666in"}                                      |   |
|                                                                     |   |
| **External Entity:**A person, organization, or system that is       |   |
| external to the system but intersects with it.                      |   |
|                                                                     |   |
| **Symbol:**                                                         |   |
+---------------------------------------------------------------------+---+

The following are the levels of Data Flow Diagrams:

**Level 0 DFD:**

-   The level 0 DFD (also known as the context level DFD) is the
    simplest DFD.

-   The outermost level (Level 0) is concerned with how the system
    interacts with the outside world.

-   This level basically represents the input and output of the entire
    system.

**Level 1 DFD:**

-   The basic modules of the system are represented in this phase and
    how data moves through different module is shown.

-   The level 1 DFD provides a high-level view of the system that
    identifies the major processes and data stores.

**Level 2 DFD and other level of DFD:**

-   Each process from level 1 is exploded even more into processes. This
    decomposition continues for each level.

-   The number of levels possible depends on the complexity of the
    system.

**DFD Principles**

-   The general principle in Data Flow Diagramming is that a system can
    be decomposed into subsystems, and subsystems can be decomposed into
    lower-level subsystems, and so on.

-   Each subsystem represents a process or activity in which data is
    processed. At the lowest level, processes can no longer be
    decomposed.

-   Each \'process\' (and from now on, by \'process\' we mean subsystem
    and activity) in a DFD has the characteristics of a system.

-   Just as a system must have input and output (if it is not dead), so
    a process must have input and output.

-   Data enters the system from the environment; data flows between
    processes within the system; and data is produced as output from the
    system.

**Salient Features of DFD'S**

-   The DFD shows flow of data, not of control loops and decision are
    controlled considerations do not appear on a DFD.

-   The DFD does not indicate the time factor involved in any process
    whether the dataflow take place daily, weekly, monthly or yearly.

-   The sequence of events is not brought out on the DFD.

> **Constructing a DFD:**Several rules of thumb are used in drawing
> DFD'S:

-   Process should be named and numbered for an easy reference. Each
    name should be representative of the process.

-   The direction of flow is from top to bottom and from left to right.
    Data traditionally flow from source to the destination although they
    may flow back to the source. One way to indicate this is to draw
    long flow line back to a source. An alternative way is to repeat the
    source symbol as a destination. Since it is used more than once in
    the DFD it is marked with a short diagonal.

-   The names of data stores and destinations are written in capital
    letters. Process and dataflow names have the first letter of each
    work capitalized.

-   A DFD typically shows the minimum contents of data store. Each data
    store should contain all the data elements that flow in and out.

**Data Flow Diagrams:**

**Level-0 DFD:**

![](media/image3.png){width="6.3in" height="1.3881944444444445in"}**Fig
02: DFD of Level-0 Topic Modelling.**

**Description:** Input is raw data, like any type of text, documents
uploaded to a processing unit and then we get extraction of words from
that it gives topics to topic modelling.

**Level-1 DFD:**

![](media/image4.png){width="6.267361111111111in"
height="3.3833333333333333in"}**Fig 03: DFD of Level-01Topic
Modelling.**

**Description:**A data-flow diagram is a way of representing a flow of
data through a process or a system. The data flow diagram also provides
information about the outputs and inputs of each entity and the process
itself. The raw data goes to preprocessing and normalize the whole data
or additional data. Through that the keywords are extracted and by LDA
model,Topic models are generated and visualized. 

**Level-2 DFD:**

![](media/image5.png){width="4.005952537182852in"
height="5.945498687664042in"}

**Fig 04: DFD of Level-02 Topic Modelling**

**Description:**Firstly, take corpus data and evaluate the data with
preprocessing like data cleaning, data transformation, data reduction,
tokenization and then bag of words are generated. Understand the
interactive topic modelling (LDA) which is used in this project of
constraints and topic model parameters. Visualize the whole
interpretation and gives the desired topic models.

**2.1.2 Flow Chart:**

A flowchart is a type of diagram that represents an algorithm or
process, showing the steps as boxes of various kinds, and their order by
connecting them with arrows. This diagrammatic representation
illustrates a solution to a given problem. Process operations are
represented in these boxes, and arrows; rather, they are implied by the
sequencing of operations. Flowcharts are used in analyzing, designing,
documenting or managing a process or program in various fields.

A flow chart diagram typically consists of shapes such as ovals,
diamonds and boxes that contain words relating to a certain issue and
lines with arrows connecting boxes to one another. Flowcharts are used
in designing and documenting complex processes or programs. Like other
types of diagrams, they help visualize what is going on and thereby help
the viewer to understand a process, and perhaps also find flaws,
bottlenecks, and other less-obvious features within it. There are many
different types of flowcharts, and each type has its own repertoire of
boxes and notational conventions. The two most common types of boxes in
a flowchart are:

-   a processing step, usually called activity, and denoted as a
    rectangular box

-   a decision, usually denoted as a diamond.

**Flow chart diagram:**

![](media/image6.png){width="3.958885608048994in"
height="5.396586832895888in"}

**Fig 05:Flow Chart Diagram for Topic Modelling.**

**Description:** The documents are passed and it extracts the keywords
in each document. Normalization is done for the keywords in document.
Configure the documents through topic modelling by Dirichlet parameter
of keywords in each topic. Next, whether the keywords are same then it
extracts the weight of occurrence rate.The documents are sorted based on
the cumulative occurrence rate. It extracts the documents of topics
accordingly.

The Sampling analysis tool creates a sample from a population by
treating the input range as a population. When the population is too
large to process or chart, you can use a representative sample. You can
also create a sample that contains only the values from a particular
part of a cycle if you believe that the input data is periodic. For
example, if the input range contains quarterly sales figures, sampling
with a periodic rate of four places the values from the same quarter in
the output range.**CHAPTER 3**

**DATA ANALYSIS**

**3.1 DATASET USED**

This contains data of news headlines published over years. Sourced from
the reputable Australian news source ABC (Australian Broadcasting
Corporation) dataset used in our project. I look at this news dataset as
a summarised historical record of noteworthy events in the globe with a
more granular focus on Australia. Mainly this includes the entire
corpus\
of articles published by the ABC website in the given time range.

With a volume of two hundred articles each day and a good focus on
international news, we can be fairly certain that every event of
significance has been captured here. Digging into the keywords, one can
see all the important episodes shaping the last decade and how they
evolved over time. For example: financial crisis, iraq war, multiple
elections, ecological disasters, terrorism, famous people, local crimes
etc.

In Machine Learning a topic model is specifically defined as a natural
language processing technique used to discover hidden semantic
structures of text in a collection of documents, usually called corpus.
In general, each document refers to a continuous set of words, like a
paragraph or an article, where each article contains a set of words.

Let's takedataset for this example, where each article represents a
single document. The question we're interested in solving is how often
these words come up in a single document. This will allow us to
categorize each document to a particular topic or a theme.

![](media/image7.png){width="6.268055555555556in"
height="5.658333333333333in"}

**Fig 06: abc News Dataset**

**3.2 TRAINING OF DATASET**

**3.2.1 TEXT MINING**

The purpose of Text Mining is to process unstructured (textual)
information, extract meaningful numeric indices from the text, and,
thus, make the information contained in the text accessible to the
various data mining (statistical and machine learning) algorithms.
Information can
beextractedtoderivesummariesforthewordscontainedinthedocumentsortocomputesummaries
for the documents based on the words contained in them. Hence, you can
analyze words, clusters of words used in documents, etc., or you could
analyze documents and determine similarities between them or how they
are related to other variables of interest in the data mining project.
In the most general terms, text mining will \"turn text into numbers\"
(meaningful indices), which can then be
incorporatedinotheranalysessuchaspredictivedataminingprojects,theapplicationofunsupervised
learning methods (clustering), etc. These methods are described and
discussed in great detail in the comprehensive overview work by Manning
and Schütze (2002), and for an in-depth treatment of these andrelated.

Textminingistheprocessofanalyzingcollections
oftextualmaterialsinordertocapturekey concepts and themes and uncover
hidden relationships and trends without requiring that you know the
precise words or terms that authors have used to express those concepts.
Although they are quite different, text mining is sometimes confused
with information retrieval. While the accurate retrieval and storage of
information is enormous challenge, the extraction and management
ofquality, terminology, relationships contained within the information
are crucial criticalprocess.

**3.2.2 DATA MINING**

Data mining is defined as a process used to extract usable data from a
larger set of any raw data. It implies analyzing data patterns in large
batches of data using one or more software. Data mininghas
applicationsinmultiplefields,likescienceandresearch.Asanapplicationofdatamining,businesses
canlearnmoreabouttheircustomersanddevelopmoreeffectivestrategiesrelatedtovariousbusiness
functions and in turn leverage resources in a more optimal and
insightful manner. This helps
businessesbeclosertotheirobjectiveandmakebetterdecisions.Datamininginvolveseffectivedata
collection and warehousing as well as computer processing. For
segmenting the data and evaluating
theprobabilityoffutureevents,dataminingusessophisticatedmathematicalalgorithms.Datamining
is also known as Knowledge Discovery in Data(KDD).

**Steps in KDD process :**

**Data Cleaning** − In this step, the noise and inconsistent data is
removed.

**Data Integration** − In this step, multiple data sources are combined.

**Data Selection** − In this step, data relevant to the analysis task
are retrieved from the database.

**Data Transformation** − In this step, data is transformed or
consolidated into forms appropriate for mining by performing summary or
aggregation operations.

**Data Mining** − In this step, intelligent methods are applied in order
to extract data patterns.

![](media/image8.png){width="5.0680555555555555in" height="3.225in"}

**Fig 07: Steps in KDD process**

**Process of Text Mining**

A process of Text mining involves a series of activities to perform to
mine the information.

> These activities are:

# Text Pre-processing

> It involves a series of steps as shown in below:

##  {#section .unnumbered}

##  {#section-1 .unnumbered}

## Text Cleanup {#text-cleanup .unnumbered}

> Text Cleanup means removing any unnecessary or unwanted information.
> Such as remove ads from web pages, normalize text converted from
> binary formats.

**Tokenization**

Tokenizing is simply achieved by splitting the text into white spaces.

##  {#section-2 .unnumbered}

## Part of Speech Tagging {#part-of-speech-tagging .unnumbered}

> Part-of-Speech (POS) tagging means word class assignment to each
> token. Its input is given by
> thetokenizedtext.Taggershavetocopewithunknownwords(OOVproblem)andambiguousword-
> tag mappings.

# Text Transformation (AttributeGeneration)

> A text document is represented by the words it contains and their
> occurrences. Two main approaches to document representation are:

-   Bag ofwords

-   VectorSpace

# Feature Selection (AttributeSelection)

> Feature selection also is known as variable selection. It is the
> process of selecting a subset of
> importantfeaturesforuseinmodelcreation.Redundantfeaturesaretheonewhichprovidesnoextra
> information. Irrelevant features provide no useful or relevant
> information in anycontext.

# Data Mining

> At this point, the Text mining process merges with the traditional
> process. Classic Data Mining techniques are used in the structured
> database. Also, it resulted from the previous stages.

# Evaluate

> Evaluate the result, after evaluation, the result discard.

# Applications

#  Text Mining applies in a variety of areas. Some of the most common areasare Read more about Data Mining Process indetail. {#text-mining-applies-in-a-variety-of-areas.-some-of-the-most-common-areasare-read-more-about-data-mining-process-indetail. .unnumbered}

#  {#section-3 .unnumbered}

# Web Mining: {#web-mining .unnumbered}

These days web contains a treasure of information about subjects. Such
as persons, companies,
organizations,products,etc.thatmaybeofwideinterest.WebMiningisanapplicationofdatamining
techniques. That need to discover hidden and unknown patterns from the
Web. Web mining is an activity of identifying term implied in a large
document collection. It says C which denotes by a mapping i.e.

C →p

**Medical:**

Usersexchangeinformationwithothersaboutsubjectsofinterest.Everyonewantstounderstand
specific diseases, to inform about new therapies. Also, these expert
forums also represent seismographs for medical. E-mails,
e-consultations, and requests for medical advice. That is via the
internet have been analyzed using quantitative or qualitativemethods.

**Resume Filtering:**

Big enterprises and headhunters receive thousands of resumes from job
applicants every day. Extracting information from resumes with high
precision and recall is not easy. Automatically extracting this
information can the first step in filtering resumes. Hence, automating
the process of resume selection is an important task.

#  {#section-4 .unnumbered}

# CHAPTER 4 {#chapter-4 .unnumbered}

#  SYSTEM IMPLEMENTATION {#system-implementation .unnumbered}

**4.1 MACHINE LEARNING**

![](media/image9.jpeg){width="3.459722222222222in"
height="2.6506944444444445in"}Artificial Intelligence can enable the
computer to think. Computer is made much more intelligent by AI. Machine
learning is the subfield of AI study. Various re- searchers think that
without learning, intelligence cannot be developed. There are many types
of Machine Learning Techniques that are shown in fig. Supervised,
Unsupervised, Semi Supervised, Reinforcement, Evolutionary Learning and
Deep Learning are the types of machine learning techniques. These
techniques are used to classify the data set.

**Fig 08: Types of machine learning**

Machine learning is an application of artificial intelligence (AI) that
provides systems the ability to automatically learn and improve from
experience without being explicitly programmed. Machine learning focuses
on the development of computer programs that can access data and use it
to learn for themselves.

The process of learning begins with observations or data, such as
examples, direct experience, or instruction, in order to look for
patterns in data and make better decisions in the future based on the
examples that we provide. The primary aim is to allow the computers
learn automatically without human intervention or assistance and adjust
actions accordingly.

But, using the classic algorithms of machine learning, text is
considered as a sequence of keywords; instead, an approach based on
semantic analysis mimics the human ability to understand the meaning of
a text.

Machine Learning is a subset of Artificial Intelligence. Machine
Learning is the study of making machines more human-like in their
behaviour and decisions by giving them the ability to learn and develop
their own programs. This is done with minimum human intervention, i.e.,
no explicit programming. The learning process is automated and improved
based on the experiences of the machines throughout the process. Good
quality data is fed to the machines, and different algorithms are used
to build ML models to train the machines on this data. The choice of
algorithm depends on the type of data at hand, and the type of activity
that needs to be automated. 

AI manages more comprehensive issues of automating a system utilizing
fields such as cognitive science, image processing, machine learning, or
neural networks for computerization. On the other hand, ML influences a
machine to gain and learn from the external environment. The external
environment could be anything such as external storage devices, sensors,
electronic segments among others.

Also, artificial intelligence enables machines and frameworks to think
and do the tasks as humans do. While machine learning depends on the
inputs provided or queries requested by users. The framework acts on the
input by screening if it is available in the knowledge base and then
provides output.

**TYPES OF MACHINE LEARNING:**

**SUPERVISED LEARNING:**

Offered a training set of examples with suitable targets and on the
basis of this training set, algorithms respond correctly to all feasible
inputs. Learning from exemplars is another name of Supervised Learning.
Classification and regression are the types of Supervised Learning.

**Classification:** It gives the prediction of Yes or No, for example.
Does this cookie meet our quality standards?

**Regression:** It gives the answer of "How much" and "How many".

**UNSUPERVISEDLEARNING:**

Correctresponsesortargetsarenotprovided.Un-supervisedlearningtechnique
triestofindoutthesimilaritiesbetweentheinputdataandbasedonthesesimilarities,
un-supervisedlearningtechniqueclassifythe data.Thisisalsoknown as
density estimation.Unsupervisedlearningcontainsclustering

**Clustering:** it makes clusters on the basis of similarity.

**SEMI SUPERVISED LEARNING:**

Semi supervised learning technique is a class of supervised learning
techniques. This learning also used unlabeled data for training purpose
(generally a minimum amount of labeled-data with a huge amount of
unlabeled data). Semi-supervised learning lies between
unsupervised-learning (unlabeled-data) and supervised learning (labelled
data).

**REINFORCEMENT LEARNING:**

This learning is encouraged by behaviorist psychology.Algorithm is
informed
whentheansweriswrong,butdoesnotinformthathowtocorrectit.Ithastoexplore
andtestvariouspossibilitiesuntilitfindstherightanswer.Itisalsoknownaslearning
withacritic.Itdoesnotrecommendimprovements.Reinforcementlearningisdifferent
fromsupervisedlearning.inthesensethataccurateinputandoutputsetsarenotoffered,
norsub-optimalactionsclearlyprécised.Moreover,itfocusesonon-lineperformance.

**EVOLUTIONARY LEARNING:**

This biological evolution learning can be considered as a learning
process: biological organisms are adapted to make progress in their
survival rates and chance of having off springs. By using the idea of
fitness, to check how accurate the solution is, we can use this model in
a computer.

**4.2 TOPIC MODELLING:**

**Topic modeling** is an 'unsupervised' machine learning technique, in
other words, one that doesn't require training. If the document
collection is sufficiently large, LDA will discover such sets of terms
(i.e., topics) based upon the co-occurrence of individual terms, though
the task of assigning a meaningful label to an individual topic is up to
the user, and often requires specialized knowledge (e.g., for collection
of technical documents). 

![System-Architecture-of-VAiRoma-Collected-Wikipedia-articles-go-to-the-keyword-filtering.png](media/image10.png){width="6.268055555555556in"
height="2.904861111111111in"}

**Fig 09: Architecture of Topic Modelling**

You've probably been hearing a lot about artificial intelligence, along
with terms Natural Language Processing (NLP). Especially if you work in
a company that processes hundreds, or even thousands of customer
interactions every day. Data analysis of social media posts, emails,
chats, open-ended survey responses, and more, is not an easy task, and
less so when delegated to humans alone.

That's why many are excited about the implications artificial
intelligence could have on their day-to-day tasks, as well as on
businesses as a whole. AI-powered text analysis uses a wide variety of
methods or algorithms to process language naturally, one of which
is topic analysis -- used to automatically detect topics from texts. 

By using topic analysis models, businesses are able to offload simple
tasks onto machines instead of overloading employees with too much data.
Just imagine the time your team could save and spend on more important
tasks, if a machine was able to sort through endless lists of customer
surveys or support tickets every morning.

![](media/image11.jpeg){width="5.960711942257218in"
height="1.7395833333333333in"}

**Fig 10: Process of Topic Modelling**

**Usage of Topic Modelling:**

Suppose there is a task with a few digital text documents. The task
would be able to manually accomplish this, as long as the number of
documents is manageable (aka not too many of them). But what happens
when there's an impossible number of this digital text document?

That's where NLP techniques come to the fore. And for this particular
task, topic modeling is the technique that will turn to.

![](media/image12.png){width="4.926837270341207in"
height="3.822720909886264in"}

**Fig 11: Representation of Topics**

Topic modeling helps in exploring large amounts of text data, finding
clusters of words, similarity between documents, and discovering
abstract topics. As if these reasons weren't
compellingenough,topicmodelingisalsousedinsearchengineswhereinthesearchstringismatched
with theresults.

**Overview of Latent Dirichlet Allocation(LDA):**

Latent Dirichlet Allocation is an unsupervised, statistical approach to
document modeling that discovers latent semantic topics in large
collections of textdocument. LDA posits words carry strong semantic
information and documents discussing similar topics will use a similar
group ofwords. Latent topics are thus discovered by identifying groups
of words in the corpus that frequently occur together within
documents.In this way, LDA models documents as a random mixture over
latent topics, with each topic being characterized by its own particular
distribution overwords.

It is one of the most popular topic modeling methods. Each document is
made up of various words, and each topic also has various words
belonging to it. The aim of LDA is to find topics a document belongs to,
based on the words in it.

## ![](media/image13.png){width="6.325in" height="1.15in"} {#section-5 .unnumbered}

## Fig 12: Collection of words {#fig-12-collection-of-words .unnumbered}

We have 5 documents each containing the words listed in front of them(
ordered by frequency of occurrence).What we want to figure out are the
words in different topics, as shown in the table below. Each row in the
table represents a different topic and each column a different word in
the corpus. Each cell contains the probability that the word(column)
belongs to the topic(row).

![](media/image14.png){width="6.268055555555556in"
height="0.9270833333333334in"}

**Fig 13: Score for the words in coprus**

**Finding Representative Words for a Topic:**

We can sort the words with respect to their probability score. Because
of the score for words the top *x* words are chosen from each topic to
represent the topic. If *x* = 10, we'll sort all the words in topic1
based on their score and take the top 10 words to represent the topic.\
This step may not always be necessary because if the corpus is small we
can store all the words in sorted by their score.

Alternatively, we can set a threshold on the score. All the words in a
topic having a score above the threshold can be stored as its
representative, in order of their scores.

Let's say we have 2 topics that can be classified
as CAT_related and DOG_related*.* A topic has probabilities for each
word, so words such as milk*, *meow, and kitten*,* will have a higher
probability in the CAT_related* *topic than in the DOG_related one.
The DOG_related* *topic, likewise, will have high probabilities for
words such as puppy*, *bark, and bone*.*

If we have a document containing the following sentences:

"Dogs* *liketo chew* *on bones* *andfetchsticks"."Puppies drink milk.""Both
like to bark*.*"

We can easily say it belongs to topic DOG_related because it contains
*words *such as Dogs*, *bones, puppies*,* and* *bark*.* Even though it
contains the word *milk* which belongs to the topic CAT_related*,* the
document belongs to DOG_related as more words match with it.

**Assumptions:**

Each document is just a collection of words or a "bag of words". Thus,
the order of the words and the grammatical role** **of the words
(subject, object, verbs, ...) are not considered in the model.

Words like am/is/are/of/a/the/but/... don't carry any information about
the "topics" and therefore can be eliminated from the documents as a
preprocessing step. In fact, **we** can** **eliminate words that occur
in at least %80 \~ %90 of the documents**, **without losing any
information.For example, if our corpus contains only medical documents,
words like human, body, health, etc might be present in most of the
documents and hence can be removed as they don't add any specific
information which would make the document stand out.

We know beforehand how many topics we want. '***k***' is pre-decided.All
topic assignments except for the current word in question are correct,
and then updating the assignment of the current word using our model of
how documents are generated

**Latent Dirichlet Allocation Algorithm:**

Choose a K-dimensional topic weight vector ɵm from the distribution
p(ɵ\|α)=Dirichlet(α).

For each indexed by n ∈ {1,...,N} in a document:

(a). Choose a topic Zn ∈ {1,...K} from the multi nominal distribution
p(Zn=k\|𝜽𝒎)=𝜽𝒌𝒎.

\(b\) Given the chosen topic Zn, draw a word $W_{n}$from the probability
distribution

p(Wn=1\|Zn=j,β)=𝜷𝒊𝒋.

![](media/image15.png){width="6.208333333333333in" height="3.575in"}

**Fig 14: Latent Dirichlet Allocation**

It is the graphical model representation of LDA. The boxes are "plates"
representing replicates. The outer plate represents documents, while the
inner plate represents the repeated choice of topics and words within a
document. The symbols denotes the following

α is the per-document topic distributions,

β is the per-topic word distribution,

θ is the topic distribution for document m,

φ is the word distribution for topic k,

z is the topic for the n-th word in document m, and

w is the specific word.

**LDA has three hyper parameters:**

1\) document-topic density factor 'α', shown.\
2) topic-word density factor 'β', shown\
3) the number of topics 'K' to be considered. 

The 'α' hyperparameter controls the number of topics expected in the
document. Low value of 'α' is used to imply that fewer number of topics
in the mix is expected and a higher value implies that one would expect
the documents to have higher number topics in the mix. 

The 'β' hyper parameter controls the distribution of words per topic. At
lower values of 'β', the topics will likely have fewer words and at
higher values topics will likely have more words. Ideally, we would like
to see a few topics in each document and few words in each of the
topics. So, α and β are typically set below one.

Latent Dirichlet Allocation (LDA) is an example of topic model where
each document is
consideredasacollectionoftopicsandeachwordinthedocumentcorrespondstooneofthetopics.
So, given a document LDA basically clusters the document into topics
where each topic contains a set of words which best describe thetopic.

Let's get into a few more examples. Here is a visualization on the
possible topics for the Star Wars Wikipedia page. To my surprise, Star
Wars is about politics as much as entertainment.

![](media/image16.jpeg){width="6.268055555555556in"
height="3.1416666666666666in"}

**Fig 15: Example of Topic Modeling**

The second example below models the topics on the NY Times articles. The
following are the 10 topics that it discovered with the top 10 words
associated. If we examine them closely, it will not be hard to discover
what these topics are.

Topic modeling is mainly unsupervised learning that categorizes,
organizes, tags and generates information. So given a corpus, we want to
find the distribution of words for each topic. But we are dealing with a
chicken and egg problem. We don't know the topics a document may cover.
But we expect them to cover a small set of topics and each topic should
have the smallest possible set of words. But these objectives can be
contradictive. When parsing all the documents, we may find a cluster of
words in a set of documents to identify a potential topic.

**4.3 PYTHON:**

Python is a simple yet powerful programming language with excellent
functionality for processing linguistic data. We chose Python because it
has a shallow learning curve, its syntax and semantics are transparent,
and it has good string-handling functionality. As an interpreted
language, Python facilitates interactive exploration. As an
object-oriented language, Python permits data and methods to be
encapsulated and re-used easily. As a dynamic language, Python permits
attributes to be added to objects on the fly, and permits variables to
be typed dynamically, facilitating rapid development. Python comes with
an extensive standard library, including components for graphical
programming, numerical processing, and web connectivity. Python is
heavily used in industry, scientific research, and education around the
world. Python is often praised for the way it facilitates productivity,
quality, and maintainability of software. NLTK defines an infrastructure
that can be used to build NLP programs in Python. It provides basic
classes for representing data relevant to natural language processing;
standard interfaces for performing tasks such as part-of-speech tagging,
syntactic parsing, and text classification; and standard implementations
for each task which can be combined to solve complex problems.

**4.4ANACONDA NAVIGATOR**

**JUPYTER NOTEBOOK**

**Jupyter** is a free, open-source, interactive web tool known as a
computational notebook, which researchers can use to combine software
code, computational output, explanatory text and multimedia resources in
a single document. The* *Jupyter Notebook App is a server-client
application that allows editing and running [notebook
documents](https://jupyter-notebook-beginner-guide.readthedocs.io/en/latest/what_is_jupyter.html#notebook-document) via
a web browser. The Jupyter Notebook App can be executed on a local
desktop requiring no internet access (as described in this document) or
can be installed on a remote server and accessed through the internet.

**NUMPY**

NumPy, which stands for Numerical Python, is a library consisting of
multidimensional array objects and a collection of routines for
processing those arrays. Using NumPy, mathematical and logical
operations on arrays can be performed. NumPy is a general-purpose
array-processing package. It provides a high-performance
multidimensional array object and tools for working with these arrays.

**PANDAS**

Pandas is mainly used for data analysis. Pandas allows importing data
from various file formats such as comma-separated values, JSON, SQL,
Microsoft Excel. Pandas allows various data manipulation operations such
as merging, reshaping, selecting, as well as data cleaning, and data
wrangling features.

**MATPLOTLIB**

Matplotlib is cross-platform, data visualization and graphical
plotting library for Python and its numerical extension NumPy. As such,
it offers a viable open source alternative to MATLAB. Developers can
also use matplotlib\'s APIs (Application Programming Interfaces) to
embed plots in GUI applications.

**SKLEARN**

Scikit-learn is probably the most useful library for machine learning
in Python. The sklearn library contains a lot of efficient tools for
machine learning and statistical modeling including classification,
regression, clustering and dimensionality reduction.

**CHAPTER 5**

**SOURCE CODE**

**IMPORT PACKAGES**:

> import numpy as np
>
> import pandas as pd
>
> from IPython.display import display
>
> from tqdm import tqdm
>
> from collections import Counter
>
> import ast

import matplotlib.pyplot as plt

> import matplotlib.mlab as mlab
>
> import seaborn as sb
>
> from sklearn.feature_extraction.text import CountVectorizer
>
> from textblob import TextBlob
>
> import scipy.stats as stats
>
> from sklearn.decomposition import TruncatedSVD
>
> from sklearn.decomposition import LatentDirichletAllocation
>
> from sklearn.manifold import TSNE
>
> from bokeh.plotting import figure, output_file, show
>
> from bokeh.models import Label
>
> from bokeh.io import output_notebook
>
> output_notebook()
>
> %matplotlib inline

**#Data set**

datafile = \'testdata/abcnews-date-text.csv\'

raw_data = pd.read_csv(datafile, parse_dates=\[0\],
infer_datetime_format=True)

reindexed_data = raw_data\[\'headline_text\'\]

reindexed_data.index = raw_data\[\'publish_date\'\]

raw_data.head()

**#Data preprocessing**

monthly_counts = reindexed_data.resample(\'M\').count()

yearly_counts = reindexed_data.resample(\'A\').count()

daily_counts = reindexed_data.resample(\'D\').count()

fig, ax = plt.subplots(3, figsize=(18,16))

ax\[0\].plot(daily_counts);

ax\[0\].set_title(\'Daily Counts\');

ax\[1\].plot(monthly_counts);

ax\[1\].set_title(\'Monthly Counts\');

ax\[2\].plot(yearly_counts);

ax\[2\].set_title(\'Yearly Counts\');

plt.show()

small_count_vectorizer = CountVectorizer(stop_words=\'english\',
max_features=40000)

small_text_sample = reindexed_data.sample(n=10000,
random_state=0).values

print(\'Headlinebeforevectorization:
{}\'.format(small_text_sample\[123\])) small_document_term_matrix =
small_count_vectorizer.fit_transform(small_text_sample)

print(\'Headline after vectorization:
\\n{}\'.format(small_document_term_matrix\[123\]))

It's good practice to remove the stop-words from the text data as they
are mostly clutter and hardly carry any information. Stop-words are
terms like 'it', 'they', 'am', 'been', 'about', 'because', 'while',etc.

**\# Define helper functions**

def get_keys(topic_matrix):

\'\'\' returns an integer list of predicted topic

categories for a given topic matrix\'\'\'

keys = topic_matrix.argmax(axis=1).tolist()

return keys

def keys_to_counts(keys): \'\'\'

returns a tuple of topic categories and their

accompanying magnitudes for a given list of keys\'\'\'

count_pairs = Counter(keys).items()

categories = \[pair\[0\] for pair in count_pairs\]

counts = \[pair\[1\] for pair in count_pairs\]

return (categories, counts)

\# Define helper functions

def get_top_n_words(n, keys, document_term_matrix, count_vectorizer):

\'\'\'

returns a list of n_topic strings, where each string contains the n most
common

words in a predicted category, in order

\'\'\'

top_word_indices = \[\]

for topic in range(n_topics):

temp_vector_sum = 0

for i in range(len(keys)):

if keys\[i\] == topic:

temp_vector_sum += document_term_matrix\[i\]

temp_vector_sum = temp_vector_sum.toarray()

top_n_word_indices = np.flip(np.argsort(temp_vector_sum)\[0\]\[-n:\],0)

top_word_indices.append(top_n_word_indices)

top_words = \[\]

for topic in top_word_indices:

topic_words = \[\]

for index in topic:

temp_word_vector = np.zeros((1,document_term_matrix.shape\[1\]))

temp_word_vector\[:,index\] = 1

the_word =
count_vectorizer.inverse_transform(temp_word_vector)\[0\]\[0\]

topic_words.append(the_word.encode(\'ascii\').decode(\'utf-8\'))

top_words.append(\" \".join(topic_words))

return top_words

**#Latent Dirichlet Allocation:**

LDAisinsteadagenerativeprobabilisticprocess,designedwiththespecificgoalofuncovering
latent topic structure in textcorpora.

lda_model=LatentDirichletAllocation(n_components=n_topics,
learning_method=\'online\', random_state=0, verbose=0)

lda_topic_matrix = lda_model.fit_transform(small_document_term_matrix)

**Once again, the arg max of each entry in the topic matrix is taken to
obtain the predicted
topiccategoryforeachheadline.Thesetopiccategoriescanthenbecharacterisedbytheirmost
frequentwords.**

lda_keys = get_keys(lda_topic_matrix)

lda_categories, lda_counts = keys_to_counts(lda_keys)

top_n_words_lda = get_top_n_words(10, lda_keys,
small_document_term_matrix, small_count_vectorizer)

for i in range(len(top_n_words_lda)):

print(\"Topic {}: \".format(i+1), top_n_words_lda\[i\])

top_3_words = get_top_n_words(3, lda_keys, small_document_term_matrix,
small_count_vectorizer)

labels = \[\'Topic {}: \\n\'.format(i) + top_3_words\[i\] for i in
lda_categories\]

fig, ax = plt.subplots(figsize=(16,8))

ax.bar(lda_categories, lda_counts);

ax.set_xticks(lda_categories);

ax.set_xticklabels(labels);

ax.set_title(\'LDA topic counts\');

ax.set_ylabel(\'Number of headlines\');

**#Visualization**

tsne_lda_model=TSNE(n_components=2,perplexity=50,learning_rate=100,n_iter=2000,verbose=1,random_state=0,
angle=0.75)

tsne_lda_vectors = tsne_lda_model.fit_transform(lda_topic_matrix)

top_3_words_lda=get_top_n_words(3,lda_keys,small_document_term_matrix,
small_count_vectorizer)

lda_mean_topic_vectors=get_mean_topic_vectors(lda_keys,tsne_lda_vectors)

plot=figure(title=\"t-SNEClusteringof {} LDA Topics\".format(n_topics),
plot_width=700, plot_height=700)

plot.scatter(x=tsne_lda_vectors\[:,0\],
y=tsne_lda_vectors\[:,1\],color=colormap\[lda_keys\])for t in
range(n_topics):

label=Label(x=lda_mean_topic_vectors\[t\]\[0\],
y=lda_mean_topic_vectors\[t\]\[1\],text=top_3_words_lda\[t\],text_color=colormap\[t\])

plot.add_layout(label)show(plot)

**#Yearly Topics**

yearly_data = \[\]

for i in range(2003,2017):

yearly_data.append(reindexed_data\[\'{}\'.format(i)\].values)

yearly_topic_matrices = \[\]

for year in yearly_data:

document_term_matrix = big_count_vectorizer.transform(year)

topic_matrix = big_lda_model.transform(document_term_matrix)

yearly_topic_matrices.append(topic_matrix)

yearly_keys = \[\]

for topic_matrix in yearly_topic_matrices:

yearly_keys.append(get_keys(topic_matrix))

yearly_counts = \[\]

for keys in yearly_keys:

categories, counts = keys_to_counts(keys)

yearly_counts.append(counts)

yearly_topic_counts = pd.DataFrame(np.array(yearly_counts),
index=range(2003,2017))

yearly_topic_counts.columns = \[\'Topic {}\'.format(i+1) for i in
range(n_topics)\]

print(yearly_topic_counts)

**#Heat Map Generation**

fig, ax = plt.subplots(figsize=(14,10))

sb.heatmap(yearly_topic_counts, cmap=\"YlGnBu\", ax=ax);

plt.show()

**CHAPTER6**

**SCREENS**

![](media/image17.png){width="6.586111111111111in" height="2.95in"}

**Description:**Execution of Python code containing Implementation part
of abc news dataset.

![](media/image18.png){width="6.268055555555556in"
height="3.441666666666667in"}

**Description:**Bag of words are generated by preprocessing and mean
number of words per line. Almost 66,34,544 words are formed to craete
topics.

**Topics:**

![](media/image19.png){width="6.268055555555556in"
height="6.108333333333333in"}

**Description:** Top 10 topics are generated by giving Bag of words to
the LDA algorithm.

Histogram:

![](media/image20.png){width="6.453216316710411in"
height="6.408333333333333in"}

**Description:** The relative topic compositions of the sample are then
illustrated with a barchart.

Topic over years:

![](media/image21.png){width="6.216666666666667in" height="5.95in"}

**Description:** We now have a dataframe of the yearly counts of each of
the 10 topic categories.

Heat Map :

![](media/image22.png){width="6.267129265091864in"
height="5.383333333333334in"}

**Description:** We have a dataframe of the yearly counts of each of
the 10 topic categories, and can best visualize their evolution across
time through use of a heatmap.

Comparison of LSA and LDA

LSA:

![](media/image23.png){width="5.9in" height="5.557775590551181in"}

Kl divergence after 250 iterations with early exaggeration: 75.300209

> Kl divergence after 2000 iterations: 1.235335
>
> **Description:LSA,** All that remains is to plot the clustered
> headlines. Also included are the top three words in each cluster,
> which are placed at the centroid for that topic.
>
> LDA: ![](media/image24.png){width="6.348484251968504in"
> height="5.727083333333334in"}
>
> Kl divergence after 250 iterations with early exaggeration: 82.572319
>
> Kl divergence after 2000 iterations: 1.224222
>
> **Description:** This is a much better result! Controlling for t-SNE,
> it would seem that LDA has had much more success than LSA in
> separating out the topic categories. For this reason, LDA appears the
> more appropriate algorithm when we scale up the clustering process.

**CHAPTER 7**

**WORKING FUNCTIONALITY**

1, Firstly, take data set or raw data(corpus).

2, Preprocessing is done by stemming, lemmatization and tokenization.

3, A Bag of keywords are generated by the given data.

## 4, Thesetopiccategoriescanthenbecharacterizedbytheirmost frequentwords. {#thesetopiccategoriescanthenbecharacterizedbytheirmost-frequentwords. .unnumbered}

5, An algorithm LDA, it creates topics and leverage the context around
the words to capture the hidden concepts.

6, Documents sorting and extracted of related documents by topic by
topic-modelling technique.

7, Topics can be visualized by graphs, histograms, heatmaps.

**CHAPTER 8**

**FUTURE SCOPE FOR FURTHER DEVELOPMENT**

Until now 1 lakh dataset has been trained resulting in high time
complexity. In the future with the help of ANN and Deep learning the
reduce of time complexity with higher accuracy with a target of 1
Million Dataset will be observed long with summary of topics. Using LSA,
LDA and at present the work has been implemented further using Neural
nets, which is more adaptable and much accurate outputs and made it more
flexible on larger sets of both linear and non-linear data.

**CONCLUSION**

As previously there are several sets that achieved classification using
LSA, and at present the work has been implemented using LDA, which is
more adaptable and much accurate outputs are generated compared to those
that of LSA and made it more flexible on larger sets of both linear and
non-linear data. But Usage of LSA is not advisable as it needs for
really large set of documents and vocabulary to get accurate results
.Using LDA in this project the dataset used is 'A Million News
Headlines' dataset, which is a corpus of over a Million News article
headlines published by ABC and have worked with random Ten Thousand
documents and classified them among 10 different newsgroups.

**REFERENCES**

1.  Categorizing Research Papers By Topics Using Latent Dirichlet
    Allocation Model International Journal Of Scientific & Technology
    Research Volume 8, Issue 12, December 2019.

2.  Deep LDA -- A New Way of Topic Modeling, Muzafar Rasool Bhat, Majid
    A kundroo, Basant Agarwal, The 6th International Conference of
    Pioneering Computer Scientists, Engineers and Educators2019.

3.  Combining Deep Learning and Topic Modeling for Review Understanding
    in Context-Aware
    Recommendation,MingminJin,Xin-Luo,HuilingZhu,ACMIMSFoundationsofDataScience2018.

4.  Learning from LDA using Deep Neural Networks, Dongxu Zhang, Tianyi
    Luo, Dong Wang, The 5th International Workshop on Parallel and
    Distributed Computing for Large Scale Machine Learning and Big Data
    Analytics2018.

5.  Zhou Tong, Haiyi Zhang "A Text Mining Researcch Based on LDA Topic
    Modelling", International Conference on Data Science Intelligent
    Computing and Cyber Security,2017.

6.  Hammed Jelodar, Yongli Wang, Chi Yuan, Xia Feng, Xia Hui Jiang,
    Yanchao " LDA and Topic Modelling- Models, Applications, A Survey",
    Topic Modelling LDA, Tag Recommendations, Semantic Web, Gibbs Samp
    ling, 2018.

7.  Everingham, M., et al., The pascal visual object classes (voc)
    challenge. International journal of computer vision, 2010. 88(2): p.
    303-338.

8.  Larkey , L.S. and M.E. Connell. Arabic Information Retrieval at
    UMass in TREC

**APPENDIX- A**

**PAPER PUBLICATION DETAILS**
