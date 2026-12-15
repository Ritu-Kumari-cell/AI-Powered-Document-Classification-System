<div align="right">

# Business Requirements Document (BRD)

---

*AI-Powered Document Classification System*  
*December 2026*  
*Version 1.1*

</div>

---

**Organization:** MPOnline Internship Program – Artificial Intelligence & Machine Learning  
**Prepared By:** _Ritu Kumari_

---

## Table of Contents
1. [Document Revisions](#1-document-revisions)
2. [Introduction](#2-introduction)
   - 2.1 [Project Summary](#21-project-summary)
   - 2.2 [Project Scope](#22-project-scope)
   - 2.3 [System Perspective](#23-system-perspective)
3. [Business Process Overview](#3-business-process-overview)
   - 3.1 [Current Business Process (As-Is)](#31-current-business-process-as-is)
   - 3.2 [Proposed Business Process (To-Be)](#32-proposed-business-process-to-be)
4. [Business Requirements](#4-business-requirements)
   - 4.1 [Functional Requirements](#41-functional-requirements)
   - 4.2 [Non-Functional Requirements](#42-non-functional-requirements)
5. [Appendices](#5-appendices)

---

## 1. Document Revisions

| Date | Version Number | Document Changes |
|---|---|---|
| 10/12/2026 | 0.1 | Initial Draft |
| 10/12/2026 | 1.0 | Restructured to standard BRD template |
| | | |
| | | |

---

## 2. Introduction

### 2.1 Project Summary

#### 2.1.1 Objectives

The project will design, develop, train and demonstrate an AI-powered document classification system. The system identifies **Aadhaar Cards**, **PAN Cards** and **Marksheets** from uploaded documents.

| # | Objective | Success Measure |
|---|---|---|
| O1 | Document upload and classification | ≥ 90% accuracy on the test dataset |
| O2 | Confidence score generation | A confidence score is returned with every prediction |
| O3 | FastAPI backend development | Upload, Predict, Health Check and Model Info APIs working in Swagger |
| O4 | Modern user-centric frontend | User gets a result in 3 clicks or fewer |

#### 2.1.2 Background

Citizen-service portals such as MPOnline receive a very large number of uploaded identity and academic documents every day. These documents are currently sorted and checked by hand. Users often upload the wrong document in a field, such as a PAN card where an Aadhaar card is required. This is usually found only later, during manual review. The result is rejected applications, repeat submissions, long queues and wasted operator time.

An AI model that recognises the document type at the moment of upload can catch these mistakes immediately. This reduces manual sorting and lets operators focus on real verification work.

##### 2.1.2.1 Business Drivers

- **Operational:** Manual document sorting is slow and repetitive, and it does not scale with growing application volumes.
- **Quality:** Human review is inconsistent; wrong-document uploads cause errors and rework.
- **Citizen experience:** Citizens expect instant feedback. Finding out days later that the wrong document was uploaded leads to frustration and repeat visits.
- **Financial:** Automating the first level of document checking reduces the operator hours spent on each application.
- **Digital governance:** The system supports the move towards faster, AI-assisted e-governance services.

### 2.2 Project Scope

This section defines what work is included in the current internship timeline (4 weeks development + 1 week assessment). Its purpose is to prevent scope creep.

#### 2.2.1 In Scope Functionality

- Upload of document images (`.jpg`, `.jpeg`, `.png`), maximum 5 MB
- Classification of documents into:
  - Aadhaar Card
  - PAN Card
  - Marksheet
- Confidence score for each prediction, with probabilities for all classes
- "Low Confidence" flag for predictions below a 60% threshold
- FastAPI backend with these APIs:
  - Upload
  - Predict
  - Health Check
  - Model Info
- Swagger (OpenAPI) documentation enabled at `/docs`
- User registration and login using JWT authentication
- Database storage of users, document metadata and classification logs
- Viewing and deleting a user's classification history
- React web frontend for login, upload, results and history
- Comparison of the selected ML model against at least two alternative approaches

#### 2.2.2 Out of Scope Functionality

- Reading text fields from documents (name, date of birth, Aadhaar/PAN number) using OCR
- Checking whether a document is genuine or forged
- Integration with UIDAI, Income Tax Department or education board systems
- Document types other than Aadhaar, PAN and Marksheet
- PDF and multi-page document processing
- Mobile applications (Android / iOS)
- Production cloud deployment and large-scale load handling

### 2.3 System Perspective

#### 2.3.1 Assumptions

- Each uploaded image contains one document, and the document is clearly visible.
- At least 300 sample images per class can be collected from public or synthetic sources.
- Model training can be done on a local machine or on Google Colab's free GPU.
- Users access the system through a modern web browser (Chrome, Edge, Firefox).

#### 2.3.2 Constraints

- **Timeline:** 4 weeks for development and 1 week for final assessment.
- **Technology:** The backend must use Python and FastAPI, with Swagger documentation enabled.
- **Legal / regulatory:** Aadhaar and PAN cards contain sensitive personal data, so the project must respect the Aadhaar Act, 2016 and the Digital Personal Data Protection (DPDP) Act, 2023. Real personal documents cannot be used freely for training or stored in the repository.
- **Resources:** Limited computing power (CPU or a free cloud GPU); single-developer team.

#### 2.3.3 Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Not enough training data, because real documents are hard to get | High | Use transfer learning, data augmentation and synthetic samples |
| Marksheets look very different across boards and universities | Medium | Collect marksheets from many boards; apply augmentation |
| Blurry, rotated or poorly lit uploads reduce accuracy | Medium | Train with augmentation; flag low-confidence results |
| Model overfits the small dataset | Medium | Use a validation split, early stopping and dropout |
| Integration work takes longer than planned | High | Build core features first and follow the weekly plan |

#### 2.3.4 Issues

- Source and licensing of sample document images must be confirmed before training begins.
- The final confidence threshold (currently 60%) will be tuned after model evaluation.

---

## 3. Business Process Overview

### 3.1 Current Business Process (As-Is)

Today, a citizen uploads documents to the portal, and the type of each document is checked by an operator during manual review.

1. The citizen fills in the application form and uploads the required documents.
2. The portal accepts any image file without checking what document it is.
3. The application is placed in a review queue.
4. An operator opens each document and checks by eye whether it is the correct type.
5. If the document is wrong, the application is rejected or sent back.
6. The citizen is informed, often days later, and has to upload the document again.

```mermaid
flowchart LR
    subgraph Citizen
        A([Start]) --> B[Fill form and upload document]
        H[Receive rejection notice] --> I[Re-upload document]
    end
    subgraph Portal
        C[Accept file without type check] --> D[Add to review queue]
    end
    subgraph Operator
        E[Open document manually] --> F{Correct document type?}
        F -- Yes --> G([Continue processing])
        F -- No --> R[Reject application]
    end
    B --> C
    D --> E
    R --> H
    I --> C
```

### 3.2 Proposed Business Process (To-Be)

With the AI classification system, the document type is checked instantly at upload.

1. The user logs in to the system.
2. The user uploads a document image.
3. The system validates the file type and size.
4. The AI model classifies the document and calculates a confidence score.
5. The system shows the predicted type and confidence score to the user.
6. If confidence is low, the system warns the user and asks them to upload a clearer image.
7. The result is saved in the user's classification history.

```mermaid
flowchart LR
    subgraph User
        A([Start]) --> B[Log in]
        B --> C[Upload document]
        H[View result and confidence] --> X([End])
        L[Upload clearer image]
    end
    subgraph System
        D{Valid file type and size?}
        D -- No --> E[Show error]
        D -- Yes --> F[Preprocess image]
        F --> G[AI model predicts class and confidence]
        G --> K{Confidence ≥ 60%?}
        K -- Yes --> S[Save to history]
        K -- No --> W[Show low-confidence warning]
    end
    C --> D
    E --> C
    S --> H
    W --> L
    L --> D
```

---

## 4. Business Requirements

The requirements in this document are prioritized as follows:

| Value | Rating | Description |
|---|---|---|
| 1 | Critical | This requirement is critical to the success of the project. The project will not be possible without this requirement. |
| 2 | High | This requirement is high priority, but the project can be implemented at a bare minimum without this requirement. |
| 3 | Medium | This requirement is somewhat important, as it provides some value but the project can proceed without it. |
| 4 | Low | This is a low priority requirement, or a "nice to have" feature, if time and cost allow it. |
| 5 | Future | This requirement is out of scope for this project, and has been included here for a possible future release. |

### 4.1 Functional Requirements

Use case references are listed in [Appendix 5.1](#51-use-cases).

| Req# | Priority | Description | Rationale | Use Case Reference | Impacted Stakeholders |
|---|---|---|---|---|---|
| **General / Base Functionality** | | | | | |
| FR-G-001 | 1 | The system shall classify an uploaded document as Aadhaar Card, PAN Card or Marksheet. | Core purpose of the project | UC-03 | End users, Operators |
| FR-G-002 | 1 | The system shall return a confidence score (0–100%) with every prediction. | Users and operators need to know how reliable the result is | UC-03 | End users, Operators |
| FR-G-003 | 2 | The system shall return the probability for every class, not only the top class. | Helps explain the prediction during review and the viva | UC-03 | End users, Evaluators |
| FR-G-004 | 2 | The system shall mark results below 60% confidence as "Low Confidence". | Prevents unreliable predictions being treated as correct | UC-03 | End users, Operators |
| **User Authentication** | | | | | |
| FR-AU-001 | 2 | The system shall allow a new user to register with name, email and password. | Needed to keep each user's history separate | UC-01 | End users |
| FR-AU-002 | 2 | The system shall issue a JWT access token on successful login. | Secures the protected APIs | UC-01 | End users, Development team |
| FR-AU-003 | 2 | The system shall store passwords only in hashed form (bcrypt). | Protects user accounts | UC-01 | End users |
| **Document Upload** | | | | | |
| FR-UP-001 | 1 | The system shall allow a logged-in user to upload a `.jpg`, `.jpeg` or `.png` file up to 5 MB. | Entry point for every classification | UC-02 | End users |
| FR-UP-002 | 1 | The system shall reject unsupported file types and oversized files with a clear error message. | Prevents bad input from crashing the model | UC-02 | End users |
| FR-UP-003 | 2 | The system shall show a preview of the uploaded image before classification. | Lets users confirm they chose the right file | UC-02 | End users |
| FR-UP-004 | 5 | The system shall accept PDF and multi-page documents. | Planned for a future release | — | End users |
| **Backend APIs** | | | | | |
| FR-API-001 | 1 | The system shall provide an Upload API (`POST /upload`). | Program requirement | UC-02 | Development team, Evaluators |
| FR-API-002 | 1 | The system shall provide a Predict API (`POST /predict`). | Program requirement | UC-03 | Development team, Evaluators |
| FR-API-003 | 1 | The system shall provide a Health Check API (`GET /health`) reporting API and model status. | Program requirement; supports monitoring | UC-05 | Development team, Evaluators |
| FR-API-004 | 1 | The system shall provide a Model Info API (`GET /model-info`) returning model name, version, classes and accuracy. | Program requirement; supports transparency | UC-05 | Development team, Evaluators |
| FR-API-005 | 1 | The system shall enable Swagger documentation at `/docs`. | Program requirement | UC-05 | Development team, Evaluators |
| **Classification History** | | | | | |
| FR-HI-001 | 3 | The system shall save every prediction with date, class, confidence and model version. | Provides an audit trail | UC-04 | End users, Operators |
| FR-HI-002 | 3 | The system shall let users view their past predictions. | Users can review earlier results | UC-04 | End users |
| FR-HI-003 | 4 | The system shall let users delete records from their history. | Gives users control over their data | UC-04 | End users |
| **Frontend** | | | | | |
| FR-UI-001 | 2 | The frontend shall provide drag-and-drop upload. | Easier, modern user experience | UC-02 | End users |
| FR-UI-002 | 2 | The frontend shall show the predicted class with a confidence bar. | Results are easy to understand at a glance | UC-03 | End users |
| FR-UI-003 | 3 | The frontend shall show a loading indicator while the prediction runs. | Users know the system is working | UC-03 | End users |
| **AI / ML Model** | | | | | |
| FR-ML-001 | 1 | The model shall reach at least 90% accuracy on a held-out test set. | Ensures predictions are reliable | UC-03 | Evaluators, End users |
| FR-ML-002 | 2 | The chosen model shall be compared with at least two alternative approaches, with results reported. | Program requirement to justify model selection | — | Evaluators |

### 4.2 Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-001 | The system shall return a prediction within 2 seconds for an image up to 5 MB on a standard CPU. |
| NFR-002 | The system shall support at least 20 concurrent users in the demo environment without errors. |
| NFR-003 | The ML model shall be loaded once at application startup, not on every request. |
| NFR-004 | All protected APIs shall reject requests without a valid JWT token (HTTP 401). |
| NFR-005 | Secret keys and database credentials shall be stored in environment variables and never committed to GitHub. |
| NFR-006 | No real Aadhaar or PAN card images shall be stored in the GitHub repository. |
| NFR-007 | The frontend shall be responsive and usable on desktop and mobile browsers. |
| NFR-008 | The API shall return clear JSON error messages and shall not crash on invalid input. |
| NFR-009 | Code shall be organized into `model/`, `backend/` and `frontend/` folders, with a README containing setup steps. |
| NFR-010 | The system shall run on both Windows and Linux. |

---

## 5. Appendices

### 5.1 Use Cases

| ID | Use Case | Actor | Description |
|---|---|---|---|
| UC-01 | Register / Log in | End user | User creates an account and logs in to get a JWT token |
| UC-02 | Upload document | End user | User selects and uploads a document image |
| UC-03 | Classify document | End user, System | System predicts the document type and confidence score |
| UC-04 | View history | End user | User views or deletes past classification results |
| UC-05 | Check system status | Developer, Evaluator | Health Check, Model Info and Swagger docs are used to test the system |

### 5.2 AI/ML Model Selection

**Selected approach:** Transfer learning with **MobileNetV2**, pre-trained on ImageNet, with a custom classification head (Global Average Pooling → Dense → Dropout → Softmax with 3 outputs).

| Approach | Strengths | Weaknesses |
|---|---|---|
| **MobileNetV2 (selected)** | High accuracy with small datasets; fast CPU inference; small model size | Needs careful fine-tuning |
| Custom CNN from scratch | Simple and fully controlled | Needs much more data; overfits easily |
| HOG / Colour features + SVM / Random Forest | Lightweight and easy to interpret | Weaker on rotation, lighting and scan-quality changes |

**Dataset plan:** At least 300 images per class from public or synthetic sources. The data is split 70% train, 15% validation and 15% test. Augmentation includes rotation, brightness, blur, crop and perspective.

**Evaluation metrics:** Accuracy, Precision, Recall, F1-Score, Confusion Matrix and average inference time (ms).

### 5.3 Database ER Diagram

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : uploads
    DOCUMENTS ||--|| CLASSIFICATION_LOGS : generates

    USERS {
        int id PK
        string username
        string email
        string hashed_password
        datetime created_at
    }

    DOCUMENTS {
        int id PK
        int user_id FK
        string filename
        string file_path
        string content_type
        int file_size_kb
        datetime uploaded_at
    }

    CLASSIFICATION_LOGS {
        int id PK
        int document_id FK
        string predicted_class
        float confidence_score
        string model_version
        int inference_time_ms
        datetime predicted_at
    }
```

### 5.4 API Summary

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/auth/register` | Create user account | No |
| POST | `/auth/login` | Return JWT access token | No |
| POST | `/upload` | Upload and validate document | JWT |
| POST | `/predict` | Classify document; return label and confidence | JWT |
| GET | `/history` | List user's classification logs | JWT |
| DELETE | `/history/{id}` | Delete a log entry | JWT |
| GET | `/health` | API and model readiness | No |
| GET | `/model-info` | Model details and metrics | No |

### 5.5 Technology Stack

| Layer | Tools |
|---|---|
| ML | Python, TensorFlow/Keras, scikit-learn, OpenCV, NumPy |
| Backend | FastAPI, Uvicorn, Pydantic, SQLAlchemy |
| Authentication | python-jose (JWT), passlib (bcrypt) |
| Database | SQLite (development) / PostgreSQL |
| Frontend | React, Axios, Tailwind CSS |
| Testing | Pytest, Postman, Swagger UI |
| Version Control | Git, GitHub |

### 5.6 Project Timeline

| Week | Focus Area | Deliverables |
|---|---|---|
| 1 | Requirement Analysis & DB Design | BRD, ER Diagram, API Documentation, Backend Boilerplate |
| 2 | Frontend & Backend Development | React components, JWT Auth, CRUD APIs, Database Integration, model training |
| 3 | Frontend–Backend Integration | State management, API consumption, model connected to `/predict` |
| 4 | Testing & Documentation | Bug fixes, UI/UX polishing, model comparison, Final Project Report |
| 5 | Final Assessments | Project evaluation, document submission, code base and database on GitHub |

### 5.7 Glossary

| Term | Meaning |
|---|---|
| BRD | Business Requirements Document |
| CNN | Convolutional Neural Network, a deep learning model for images |
| Transfer Learning | Re-using a model trained on a large dataset for a new task |
| Confidence Score | The model's probability that its prediction is correct |
| FastAPI | A modern Python framework for building APIs |
| Swagger / OpenAPI | Auto-generated, interactive API documentation |
| JWT | JSON Web Token, used to secure logged-in sessions |
| OCR | Optical Character Recognition, reading text from images |
| DPDP Act | Digital Personal Data Protection Act, 2023 (India) |

