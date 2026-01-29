# CSE3063 Term Project – Local RAG Chatbot (Fall 2025)

**Group:** CSE3063F25Grp14

**Contributors:** [Berat Metehan Çakmak] - [150123547]

[Saruhan Çelik] - [151223001]

[Huzeyfe Çağılcı] - [150123080]

[Muhammed Berat Kılıç] - [150123068]

[Faruk Emre Yüksek] - [150123019]

**Course:** Object-Oriented Software Design (CSE3063)  
**Instructor:** Murat Can Ganiz  
**Semester:** Fall 2025  

## 📌 Project Overview

This project is a modular, **CLI-based Retrieval-Augmented Generation (RAG) Chatbot** built from scratch in **Java**. It is designed to answer questions related to the Computer Engineering Department, Faculty of Engineering, and Marmara University policies using a local document corpus.

**Key Features (Iteration 1):**
* **Zero External Dependencies:** Operates without external LLM APIs (e.g., OpenAI) or Vector Databases.
* **Deterministic Pipeline:** Uses configurable heuristics for intent detection, retrieval, and reranking.
* **Object-Oriented Design:** Strictly follows **GRASP** and **SOLID** principles.
* **Config-Driven:** All pipeline strategies and parameters are controlled via a `config.yaml` file without changing source code.
* **Traceability:** Every execution logs detailed steps to a `.jsonl` trace file for analysis.

---

## 📂 Directory Layout

The project follows a standard Maven directory structure with a modular package design under `com.cse3063.grp14`:

```text
├───src
│   ├───main
│   │   └───java
│   │       └───com
│   │           └───cse3063
│   │               └───grp14
│   │                   │   config.yaml
│   │                   │   Main.java
│   │                   │   sample.txt
│   │                   │
│   │                   ├───app
│   │                   │       RagApp.java
│   │                   │
│   │                   ├───factory
│   │                   │       ComponentFactory.java
│   │                   │
│   │                   ├───interfaces
│   │                   │       AnswerAgent.java
│   │                   │       IndexBuilder.java
│   │                   │       IntentDetector.java
│   │                   │       QueryWriter.java
│   │                   │       Reranker.java
│   │                   │       Retriever.java
│   │                   │       TraceObserver.java
│   │                   │
│   │                   ├───model
│   │                   │       Answer.java
│   │                   │       AppConfig.java
│   │                   │       Chunk.java
│   │                   │       Chunker.java
│   │                   │       ConfigLoader.java
│   │                   │       Context.java
│   │                   │       Hit.java
│   │                   │       Intent.java
│   │                   │       KeywordIndex.java
│   │                   │       KeywordIndexEntry.java
│   │                   │       KeywordIndexer.java
│   │                   │       KeywordRetriever.java
│   │                   │
│   │                   ├───pipeline
│   │                   │       RagOrchestrator.java
│   │                   │       RagPipeline.java
│   │                   │
│   │                   ├───strategy
│   │                   │       HeuristicQueryWriter.java
│   │                   │       NoOpReranker.java
│   │                   │       RuleIntentDetector.java
│   │                   │       SimpleReranker.java
│   │                   │       TemplateAnswerAgent.java
│   │                   │
│   │                   └───tracing
│   │                           JsonlTraceSink.java
│   │                           TraceBus.java
│   │                           TraceEvent.java
│   │
│   └───test
│       └───java
│           └───com
│               └───cse3063
│                   └───grp14
│                           HeuristicQueryWriterTest.java
│                           RuleIntentDetectorTest.java 


