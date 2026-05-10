# ☁️ AWS CLF-C02 Practice Exam Portal

A fully serverless, browser-based practice exam portal for the **AWS Certified Cloud Practitioner (CLF-C02)** exam. Built and deployed entirely on AWS using managed services — no servers to manage, no infrastructure to maintain.

---

## 📌 Project Overview

This project demonstrates how a functional web application can be designed, deployed, and operated on AWS using a **100% serverless architecture**. The focus is on infrastructure design, cloud service integration, and operational simplicity — not application development.

The portal allows students to:
- Log in with their name and batch code
- Attempt a randomized set of questions from a 700+ question pool
- Submit their exam and receive an instant score
- Have their results automatically recorded in a database

---

## 🏗️ Architecture

```
Student Browser
      │
      ▼
Amazon S3 (Static Website Hosting)
      │  (HTML/CSS/JS served to browser)
      │
      ▼
AWS API Gateway (HTTP API)
      │  (POST /exam-results)
      │
      ▼
AWS Lambda (Python 3.12)
      │  (Processes and validates result payload)
      │
      ▼
Amazon DynamoDB (On-Demand)
      │  (Stores student results)
```

**No EC2. No load balancer. No patching. No capacity planning.**

---

## ☁️ AWS Services Used

| Service | Role |
|---|---|
| **Amazon S3** | Hosts the static exam portal as a public website |
| **AWS API Gateway** | Exposes a REST endpoint to receive exam result submissions |
| **AWS Lambda** | Serverless function that processes submissions and writes to DynamoDB |
| **Amazon DynamoDB** | NoSQL database that stores all student exam records |
| **AWS IAM** | Role-based access control — Lambda is granted least-privilege access to DynamoDB only |

---

## 🔧 Infrastructure Setup

### 1. DynamoDB Table
- **Table name:** `clf-c02-exam-results`
- **Partition key:** `sessionId` (String)
- **Sort key:** `examStartTime` (String)
- **Capacity mode:** On-Demand (pay per request, no provisioning needed)
- Additional attributes are schema-less and written automatically on first record

### 2. Lambda Function
- **Runtime:** Python 3.12
- **Function name:** `clf-c02-save-result`
- **Trigger:** API Gateway HTTP POST
- **IAM Role:** Custom role with `AmazonDynamoDBFullAccess` attached
- Handles CORS preflight (`OPTIONS`) requests natively
- Writes the full exam result payload to DynamoDB in a single `put_item` call

### 3. API Gateway
- **Type:** HTTP API (lower cost, lower latency than REST API)
- **Routes:**
  - `POST /exam-results` → Lambda integration
  - `OPTIONS /exam-results` → Lambda integration (CORS)
- **Stage:** `$default` with auto-deploy enabled

### 4. S3 Static Website
- **Bucket policy:** Public read access (`s3:GetObject`)
- **Static website hosting:** Enabled with `index.html` as the index document
- **Endpoint:** `http://<bucket-name>.s3-website.<region>.amazonaws.com`

---

## 📊 Data Recorded in DynamoDB

Every exam submission stores the following attributes:

| Field | Description |
|---|---|
| `sessionId` | Unique identifier for the exam session |
| `studentName` | Student's full name |
| `batch` | Batch/cohort code provided at login |
| `score` | Number of correct answers |
| `totalQuestions` | Total questions in the session |
| `percentage` | Score as a percentage |
| `passed` | Boolean — true if score ≥ 70% |
| `examStartTime` | When the exam began |
| `examEndTime` | When the exam was submitted |
| `date` | Date of the attempt |
| `timeElapsed` | Time taken in seconds |
| `examType` | Identifier for the exam type |

---

## 💡 Key Design Decisions

**Why S3 for hosting?**
S3 static website hosting eliminates the need for a web server entirely. No EC2 instance, no OS patching, no uptime management — S3 handles availability automatically.

**Why Lambda over EC2?**
The result submission happens only when a student finishes an exam — it's an event-driven action. Lambda is ideal here: it runs only when invoked, costs nothing when idle, and scales automatically without any configuration.

**Why DynamoDB over RDS?**
Exam results are simple, flat records with no relational complexity. DynamoDB's on-demand capacity means there's no need to provision throughput in advance, and it scales to handle any number of concurrent submissions.

**Why HTTP API Gateway over REST API?**
HTTP API is simpler, faster to set up, and approximately 70% cheaper than REST API for this use case — sufficient for a lightweight webhook-style integration with Lambda.

**Session persistence without a backend**
Browser `sessionStorage` is used to persist exam state (current question, answers, timer). This means a student can refresh the page without losing progress — no server-side session management required.

---

## 💰 Cost Estimate

This entire stack operates within the **AWS Free Tier** for typical training/classroom usage.

| Service | Free Tier | Expected Usage |
|---|---|---|
| S3 | 5 GB storage, 20K GET requests | Well within limits |
| Lambda | 1M requests/month | Well within limits |
| API Gateway | 1M HTTP API calls/month | Well within limits |
| DynamoDB | 25 GB storage, 25 RCU/WCU | Well within limits |

**Estimated monthly cost for a training batch: ~$0.00**

---

## 🔒 Security Considerations

- Lambda uses an **IAM execution role** — it never uses root credentials or hardcoded keys
- DynamoDB is not publicly accessible — only Lambda can write to it
- API Gateway enforces CORS headers to restrict cross-origin access
- S3 bucket policy allows only `GetObject` — no public write access
- No student passwords or sensitive PII are stored

---

## 📁 Repository Structure

```
clf-c02-exam-portal/
│
├── index.html          # Complete exam portal (HTML + CSS + JS)
├── README.md           # This file
└── lambda/
    └── lambda_function.py   # Lambda function code
```

---

## 🚀 Deployment Steps

1. **DynamoDB** — Create table `clf-c02-exam-results` with keys as described above
2. **Lambda** — Create function, paste `lambda_function.py`, attach IAM role
3. **API Gateway** — Create HTTP API, add POST and OPTIONS routes pointing to Lambda
4. **S3** — Create bucket, enable static hosting, apply public bucket policy, upload `index.html`
5. **Configure** — Update `DYNAMO_API_ENDPOINT` in `index.html` with your API Gateway URL, set `DEMO_MODE: false`
6. **Upload** — Re-upload the updated `index.html` to S3 as `index.html`

---

## 🗺️ Roadmap (Phase 2)

The current version is a working prototype. Planned improvements include:

- Admin panel for uploading question banks and managing exam sessions
- Student authentication with email and password
- Configurable exam settings (question count, time limit, negative marking)
- Detailed scorecard with question-by-question review after submission
- Downloadable result certificate in PDF format
- Migration to EC2 + RDS for relational data management (students, sessions, results)

---

## 👨‍💻 About This Project

This project was built as a **hands-on AWS infrastructure exercise** to demonstrate practical knowledge of serverless architecture, IAM, cloud storage, and managed database services on AWS — core skills relevant to a DevOps/Cloud Engineer role.

The application logic was AI-assisted. The infrastructure design, AWS service selection, deployment, configuration, IAM setup, and end-to-end integration were done manually through the AWS Console.

---

*Built on AWS · Serverless · Pay-per-use · Zero server management*
