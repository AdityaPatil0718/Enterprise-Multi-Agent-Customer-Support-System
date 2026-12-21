# Enterprise Multi-Agent Customer Support System

A cloud-backed customer support demo that combines **FastAPI**,
**LangGraph**, **Amazon Bedrock**, **Pinecone**, **PostgreSQL**, and
**NeMo Guardrails** to handle order questions, retrieve company
policies, remember conversation facts, and route refund requests through
human approval.

> **Demo scope:** Orders and refunds are stored in the local demo
> database. The application updates demo order records; it does **not**
> initiate real payment-gateway transfers.

------------------------------------------------------------------------

## ✨ Features

-   **Multi-agent workflow:** LangGraph routes requests through
    supervisor, order, policy, approval, and answer agents.
-   **Order lookup:** Ask for the status of a seeded order, for example
    `ORD-1002`.
-   **Policy Q&A:** Policy documents are embedded with Amazon Bedrock
    and retrieved from Pinecone.
-   **Conversation memory:** Explicit facts are stored in PostgreSQL and
    indexed in a thread-isolated Pinecone namespace.
-   **Human-in-the-loop refunds:** Refund requests pause for an approval
    or rejection decision before the workflow continues.
-   **Input protection:** Deterministic checks and an optional NeMo
    Guardrails input flow screen incoming messages.
-   **Execution trace:** The browser UI displays events recorded during
    agent execution.
-   **Persistent state:** PostgreSQL stores orders, messages, events,
    facts, refund requests, and LangGraph checkpoints.

## 🧱 Architecture

The following diagram illustrates the complete multi-agent
customer support architecture and the interaction between
FastAPI, LangGraph, Amazon Bedrock, Pinecone, and PostgreSQL.

<p align="center">
  <img
    src="image\flow.jpg"
    alt="Enterprise Multi-Agent Customer Support System Architecture"
    width="850"
  />
</p>

### Main components

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  FastAPI                             Web application and JSON API

  LangGraph                           Stateful multi-agent workflow and
                                      approval interrupt

  Amazon Bedrock                      Chat generation and Titan text
                                      embeddings

  Pinecone                            Policy retrieval and thread-scoped
                                      semantic memory

  PostgreSQL                          Orders, policies, events, messages,
                                      facts, refund requests, checkpoints

  NeMo Guardrails                     Optional LLM-based input self-check

  RIUS                                Optional application tracing

  HTML, CSS, JavaScript               Customer support console
  -----------------------------------------------------------------------

## 📁 Project structure

``` text
.
├── app/
│   ├── agents/
│   │   └── workflow.py       # LangGraph agents and routing
│   ├── services/
│   │   ├── aws_client.py     # Bedrock runtime client
│   │   ├── facts.py          # Explicit fact extraction
│   │   ├── guardrails.py     # Deterministic checks + NeMo input rail
│   │   ├── llm.py            # Bedrock chat model
│   │   └── memory.py         # Pinecone indexing and retrieval
│   ├── static/
│   │   ├── app.js            # Browser chat and approval interactions
│   │   └── style.css         # Console styling
│   ├── templates/
│   │   └── index.html        # Main page
│   ├── config.py             # Environment-backed settings
│   ├── db.py                 # PostgreSQL persistence and seed data
│   └── main.py               # FastAPI application and endpoints
├── data/
│   ├── orders.json           # Demo orders
│   └── policies.json         # Demo policy documents
├── rails/
│   ├── config.yml            # NeMo Guardrails configuration
│   └── rails.co              # NeMo input flow
└── README.md
```

## ⚙️ Prerequisites

Have the following ready before starting:

-   Python 3.11+ (the supplied project archive includes Python 3.12
    bytecode)
-   PostgreSQL database
-   AWS account with access to the configured Amazon Bedrock chat and
    embedding models
-   Pinecone account and API key
-   AWS credentials with permission to invoke the selected Bedrock
    models
-   Access to the selected Bedrock models enabled in the chosen AWS
    region

The project archive does not include a dependency lockfile or
`requirements.txt`. Install the packages used by the source code in your
environment. The direct imports include:

``` bash
pip install fastapi uvicorn jinja2 pydantic pydantic-settings \
  boto3 langchain-aws langchain-core nemoguardrails \
  langgraph langgraph-checkpoint-postgres psycopg[binary] \
  pinecone rius
```

For reproducible deployments, pin and test compatible package versions
in a requirements or lock file. In particular, verify compatibility
between `nemoguardrails`, `langchain-aws`, `langchain-core`, and the
selected Bedrock model.

## 🔐 Environment configuration

Create a `.env` file in the project root. Do not commit this file.

``` dotenv
# AWS / Amazon Bedrock
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
# Optional for temporary credentials:
AWS_SESSION_TOKEN=
AWS_REGION=us-east-1

# Bedrock model IDs
BEDROCK_CHAT_MODEL=amazon.nova-lite-v1:0
BEDROCK_EMBED_MODEL=amazon.titan-embed-text-v2:0

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX=enterprise-multi-agent
PINECONE_CLOUD=aws
PINECONE_REGION=us-east-1

# PostgreSQL (required)
DATABASE_URL=postgresql://username:password@localhost:5432/support_db

# Optional RIUS tracing
RIUS_API_KEY=
RIUS_SERVICE_NAME=enterprise-multi-agent
RIUS_CAPTURE_CONTENT=false

# NeMo input guardrail
ENABLE_NEMO=true
```

### Configuration notes

-   `DATABASE_URL` is required. The application fails during startup if
    it is missing.
-   If you provide explicit AWS access-key credentials, provide both
    `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. If both are blank,
    Boto3's normal credential chain is used.
-   The chat model ID must be available to your AWS account in
    `AWS_REGION` and must support the Converse API used by
    `ChatBedrockConverse`.
-   The embedding model must support the request body used by the
    application. The current Pinecone index dimension is **1024**; the
    embedding output must match it.
-   The application creates the Pinecone index if it does not exist,
    using the configured cloud and region.
-   `ENABLE_NEMO=false` disables the NeMo LLM self-check, but the
    deterministic input checks in `guardrails.py` still run.
-   The supplied NeMo configuration declares `amazon.nova-lite-v1:0` as
    its main model. The Python guardrails service also passes a
    `ChatBedrockConverse` instance to `LLMRails`; keep the YAML and
    Python model configuration aligned with the models and API supported
    by your installed package versions.

## 🚀 Run locally

### 1. Create and activate a virtual environment

**Windows PowerShell**

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

Run the `pip install` command from the prerequisites section.

### 3. Create the PostgreSQL database

Create an empty database named `support_db` (or use another name and
update `DATABASE_URL`).

Example using `psql`:

``` sql
CREATE DATABASE support_db;
```

### 4. Configure `.env`

Add your AWS, Bedrock, Pinecone, and PostgreSQL settings as described
above.

### 5. Start the API

Run from the project root:

``` bash
uvicorn app.main:app --reload
```

Open the application at:

``` text
http://127.0.0.1:8000/
```

API documentation is available at:

``` text
http://127.0.0.1:8000/docs
```

On startup, the app initializes PostgreSQL tables, sets up the LangGraph
PostgreSQL checkpointer, builds the workflow, and seeds policy documents
into Pinecone. Startup therefore requires working database, AWS Bedrock
embedding, and Pinecone configuration.

## 💬 Try the demo

Use the customer chat interface with prompts such as:

``` text
Where is ORD-1002?
Refund ORD-1002
What is the return policy?
What is my order number?
```

The seeded order and policy data are in `data/orders.json` and
`data/policies.json`.

### Refund approval flow

1.  Send a refund request containing an order ID.
2.  The workflow checks the order and creates a pending refund request
    when eligible for review.
3.  LangGraph pauses at a human approval interrupt.
4.  The UI displays the order, amount, and reason.
5.  Select **Approve refund** or **Reject**.
6.  The workflow resumes and records the decision.

The database logic prevents a pending request from being decided more
than once. Delivered orders are routed to a separate return-review
outcome; already-refunded orders are not refunded again.

## 🔌 API endpoints

  ------------------------------------------------------------------------------------
  Method                  Endpoint                             Purpose
  ----------------------- ------------------------------------ -----------------------
  `GET`                   `/`                                  Customer support web
                                                               interface

  `POST`                  `/api/chat`                          Submit a customer
                                                               message

  `POST`                  `/api/approve`                       Resume a pending refund
                                                               approval

  `GET`                   `/api/events/{thread_id}`            Retrieve agent
                                                               execution events

  `GET`                   `/api/health`                        Basic application
                                                               status

  `GET`                   `/api/knowledge`                     List seeded knowledge
                                                               documents

  `GET`                   `/api/orders`                        List demo orders

  `GET`                   `/api/history/{thread_id}`           Retrieve conversation
                                                               history

  `GET`                   `/api/memory/{thread_id}`            Inspect stored facts
                                                               for a thread

  `GET`                   `/api/refund-requests/{thread_id}`   Inspect refund requests
                                                               for a thread
  ------------------------------------------------------------------------------------

### Example: send a chat message

``` bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"Where is ORD-1002?","thread_id":null}'
```

The response includes a `thread_id`. Reuse it in subsequent requests to
continue the same conversation.

### Example: inspect application health

``` bash
curl http://127.0.0.1:8000/api/health
```

The health endpoint is `/api/health` (not `/health`).

## 🧠 Memory and retrieval

-   Policy vectors are stored in the Pinecone namespace
    `company-policy`.
-   Customer facts are stored in `customer-memory`.
-   Customer-memory queries include a `thread_id` metadata filter so one
    conversation does not retrieve another conversation's facts.
-   Explicit facts are also persisted in PostgreSQL.
-   The app uses a 1024-dimensional embedding configuration. If you
    change the embedding model or dimensions, update the index
    configuration consistently.

## 🛡️ Security and deployment notes

This repository is a demonstration, not a production-ready customer
support service.

Before exposing it to users:

-   Add authentication and role-based authorization, especially for
    refund approval.
-   Protect `/api/orders`, `/api/memory/{thread_id}`,
    `/api/refund-requests/{thread_id}`, and other diagnostic endpoints.
    The source comments explicitly identify some of these as
    development-only.
-   Ensure only authorized human reviewers can call `/api/approve`. A
    browser button is not an authorization boundary.
-   Add rate limiting, request logging controls, and abuse monitoring.
-   Keep `.env`, AWS credentials, Pinecone keys, and database
    credentials out of source control.
-   Use TLS and restrict database/network access.
-   Review data retention and privacy requirements before storing
    conversation content.
-   Add tests for guardrail behavior, order eligibility, duplicate
    approvals, and concurrent requests.
-   Do not treat the demo refund update as a real payment operation.
    Integrate a payment provider with appropriate authorization,
    idempotency, audit, and reconciliation controls before handling real
    funds.
-   Review the NeMo/LangChain/Bedrock integration against the exact
    versions installed. Model support for Converse options and stop
    sequences can vary.

## 🧪 Suggested validation checklist

-   [✔️] PostgreSQL connection succeeds and tables initialize.
-   [✔️] Bedrock chat model invocation succeeds in the configured region.
-   [✔️] Bedrock embedding invocation returns 1024 values.
-   [✔️] Pinecone index is ready and policy seeding completes.
-   [✔️] `/api/health` reports `ok: true`.
-   [✔️] An order lookup returns the seeded order status.
-   [✔️] A policy question retrieves relevant policy content.
-   [✔️] A refund request pauses for human approval.
-   [✔️] Approving or rejecting resumes the workflow and records the
    decision.
-   [✔️] A new thread cannot retrieve another thread's customer facts.

## 🧰 Troubleshooting

**Application exits during startup**

Check `DATABASE_URL`, PostgreSQL availability, AWS credentials, Bedrock
model access, Pinecone credentials, and index readiness. Policy seeding
runs during startup and intentionally fails loudly if cloud ingestion
cannot complete.

**Bedrock reports an invalid model identifier**

Confirm the model ID is enabled for your AWS account and region. Check
the model ID separately for chat and embeddings.

**Bedrock rejects the request format**

The configured chat integration uses `ChatBedrockConverse`. Confirm that
the selected model supports the Bedrock Converse API and that your
installed `langchain-aws` version is compatible.

**Bedrock reports an unsupported `stopSequences` field**

This indicates a compatibility issue between the model's Converse
capabilities and the options sent by the installed LangChain/NeMo
integration. Check installed package versions and the NeMo LangChain
adapter behavior. Do not remove the input security rails as a
workaround.

**`/health` returns 404**

Use the route implemented by this project: `/api/health`.

**Policy seeding or memory search fails**

Check the Pinecone API key, index name, cloud/region, index readiness,
and 1024-dimensional vector configuration. Also confirm that the Bedrock
embedding model is callable.

------------------------------------------------------------------------

## 📌 Current project boundaries

-   Seed data is intended for local demonstration.
-   Refund decisions update the demo PostgreSQL order records only.
-   No payment gateway is called.
-   Human approval is represented by a LangGraph interrupt and an API
    endpoint; production reviewer identity and authorization must be
    added separately.
-   The archive does not include a dependency lockfile, automated test
    suite, or deployment manifests.

## 📄 License

Add a license before distributing or reusing this project. No license
file was included in the supplied project archive.
