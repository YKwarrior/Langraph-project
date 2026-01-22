# 🏗️ Architecture Diagram - Happy Path Workflow System

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                               │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│  │  Browser/Swagger │  │  Python Client   │  │  cURL/Bash       │ │
│  │  (Interactive    │  │  (api_client.py) │  │  (api_tests.sh)  │ │
│  │   API Docs)      │  │                  │  │                  │ │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘ │
│           │                     │                     │            │
│           └─────────────────────┼─────────────────────┘            │
│                                 │ HTTP/REST                        │
│                                 ↓                                  │
└─────────────────────────────────────────────────────────────────────┘
                                 │
                                 │
┌─────────────────────────────────────────────────────────────────────┐
│                       API LAYER (FastAPI)                           │
├─────────────────────────────────────────────────────────────────────┤
│                     main.py (Port 8000)                             │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│  │   GET /health    │  │ POST /workflow/  │  │ GET /workflows   │ │
│  │                  │  │ execute          │  │                  │ │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘ │
│           │                     │                     │            │
│           └──────────────┬──────┼──────────┬──────────┘            │
│                          ↓      │          ↓                       │
│                       ┌──────────────────────────┐                 │
│                       │ WorkflowEngine Instance  │                 │
│                       │ (orchestration logic)    │                 │
│                       └──────────┬───────────────┘                 │
│                                  │                                 │
│                      ┌───────────┴────────────┐                   │
│                      │ workflow_results dict   │                   │
│                      │ (in-memory storage)     │                   │
│                      └───────────┬────────────┘                    │
│                                  │                                 │
└──────────────────────────────────┼──────────────────────────────────┘
                                   │
                                   ↓
┌─────────────────────────────────────────────────────────────────────┐
│                  WORKFLOW ORCHESTRATION LAYER                        │
├─────────────────────────────────────────────────────────────────────┤
│                 workflow_engine.py                                   │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │                   WorkflowEngine                              │ │
│  │                                                               │ │
│  │  ┌─────────────┐   ┌─────────────┐   ┌──────────────────┐   │ │
│  │  │  GENERATE   │──▶│  EXECUTE    │──▶│  CHECK/REVIEW    │   │ │
│  │  │             │   │             │   │                  │   │ │
│  │  │ LLM (Gemini)│   │ Subprocess  │   │ Validate Output  │   │ │
│  │  └─────────────┘   └──────┬──────┘   └────────┬─────────┘   │ │
│  │         ▲                  │                   │              │ │
│  │         └──────────────────┼───────────────────┘              │ │
│  │                            │                                  │ │
│  │                            ↓                                  │ │
│  │                  ┌──────────────────┐                         │ │
│  │                  │  DECIDE          │                         │ │
│  │                  │                  │                         │ │
│  │                  │ Success? Return  │                         │ │
│  │                  │ Failure? Retry   │                         │ │
│  │                  └──────────────────┘                         │ │
│  │                                                               │ │
│  │  Max Retries: 3 (configurable)                                │ │
│  │  Error Feedback: Context sent back to AI                      │ │
│  │  History: Full execution log                                  │ │
│  │                                                               │ │
│  └───────────────────────────────────────────────────────────────┘ │
│                                                                     │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                    ┌──────────┴──────────┐
                    ↓                     ↓
┌─────────────────────────────┐  ┌─────────────────────────────┐
│   CODE GENERATOR LAYER      │  │   CODE EXECUTOR LAYER       │
├─────────────────────────────┤  ├─────────────────────────────┤
│                             │  │                             │
│  ChatGoogleGenerativeAI     │  │  code_executor.py           │
│  (Gemini Model)             │  │                             │
│                             │  │  ┌─────────────────────┐   │
│  Input:  Task Description   │  │  │  CodeExecutor       │   │
│  Output: Python Code        │  │  │                     │   │
│                             │  │  │ • Subprocess Run    │   │
│  • Produces Production-Ready │  │  │ • Timeout Control   │   │
│    Code                     │  │  │ • Output Capture    │   │
│  • Includes Error Handling  │  │  │ • Error Handling    │   │
│  • Handles Edge Cases       │  │  │ • Cleanup           │   │
│                             │  │  │ • Execution Result  │   │
│                             │  │  │   (Success/Error)   │   │
│                             │  │  └─────────────────────┘   │
│                             │  │                             │
│                             │  │  Timeout: 30 seconds        │
│                             │  │  Isolation: Subprocess      │
│                             │  │  Output Format: Text        │
│                             │  │                             │
└─────────────────────────────┘  └─────────────────────────────┘
        ▲                                   │
        │                                   ↓
        │                        ┌──────────────────────┐
        │                        │  ExecutionResult     │
        │                        │                      │
        │                        │ • success: bool      │
        │                        │ • output: str        │
        │                        │ • error: str         │
        │                        │ • crashed: bool      │
        │                        │ • crash_reason: str  │
        │                        │ • execution_time: f  │
        │                        │                      │
        │                        └──────────┬───────────┘
        │                                   │
        │                                   ↓
        │                        ┌──────────────────────┐
        │                        │   Validation         │
        │                        │   (workflow_engine)  │
        │                        │                      │
        │                        │ Check if:            │
        │                        │ • Executed OK?       │
        │                        │ • Crashed?           │
        │                        │ • Produced output?   │
        │                        │                      │
        │                        └────────┬─────────────┘
        │                                 │
        │                                 ↓
        │                        ┌──────────────────────┐
        │                        │   Decision           │
        │                        │                      │
        │                        │ All checks pass?     │
        │                        │ └─▶ YES: FINISH ✅   │
        │                        │ └─▶ NO: LOOP 🔁      │
        └────────────────────────│    (retry with err)  │
                                 │                      │
                                 └──────────────────────┘
```

## Data Flow Diagram

```
HTTP Request
    │
    ├─ POST /workflow/execute
    │  ├─ task: "Write factorial calculator"
    │  ├─ max_retries: 3
    │  └─ model: "gemini-2.5-flash"
    │
    ↓
main.py (FastAPI)
    │
    ├─ Generate workflow_id (UUID)
    ├─ Create WorkflowEngine instance
    │
    ↓
WorkflowEngine.run(task)
    │
    ├─ Iteration 1/3:
    │  ├─ GENERATE: AI creates code
    │  ├─ EXECUTE: Run in sandbox
    │  ├─ CHECK: Validate output
    │  └─ DECIDE: Success? → Finish : Retry
    │
    ├─ OR Iteration 2/3 (if failed):
    │  ├─ GENERATE: AI tries again with error context
    │  ├─ EXECUTE: Run new code
    │  ├─ CHECK: Validate
    │  └─ DECIDE: Success? → Finish : Retry
    │
    ├─ OR Iteration 3/3 (if failed again):
    │  ├─ GENERATE: Final attempt
    │  ├─ EXECUTE: Run code
    │  ├─ CHECK: Validate
    │  └─ DECIDE: Success? → Finish : Max Retries Reached
    │
    ↓
Return WorkflowResponse
    │
    ├─ workflow_id: "76f70bbb-..."
    ├─ status: "success"
    ├─ iterations: 1
    ├─ code: "import math\n..."
    ├─ output: "120\n"
    ├─ execution_time: 0.038
    ├─ created_at: "2026-01-22T13:15:30..."
    └─ completed_at: "2026-01-22T13:15:32..."
    │
    ↓
main.py stores in workflow_results dict
    │
    ↓
HTTP 200 Response
    │
    ↓
Client receives workflow_id
    │
    ├─ Can query GET /workflow/{id}
    ├─ Can query GET /workflows
    └─ Can view on /docs UI
```

## File Dependency Graph

```
┌─────────────────────┐
│   api_client.py     │ (Testing & Client)
│   api_tests.sh      │
└──────────┬──────────┘
           │
           │ uses
           ↓
┌─────────────────────────────────────────┐
│          main.py (FastAPI)              │ (API Server)
│                                         │
│  • Endpoints: /health, /workflow/*      │
│  • Stores results in dict               │
│  • Handles HTTP requests                │
└──────────┬──────────────────────────────┘
           │
           │ imports & uses
           ↓
┌─────────────────────────────────────────┐
│    workflow_engine.py (Orchestrator)    │ (Workflow Control)
│                                         │
│  • WorkflowEngine class                 │
│  • 4-step workflow logic                │
│  • Retry mechanism                      │
│  • History tracking                     │
└──────────┬──────────────────────────────┘
           │
           │ imports & uses
           ├─────────────────┬─────────────────┐
           ↓                 ↓                 ↓
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│ code_executor.py │ │  langchain libs  │ │  python stdlib   │
│ (Code Sandbox)   │ │  & Google API    │ │  (re, json, etc) │
│                  │ │                  │ │                  │
│  • CodeExecutor  │ │ • ChatGoogle     │ │ • subprocess     │
│  • Execute()     │ │   GenerativeAI   │ │ • tempfile       │
│  • Subprocess    │ │ • HumanMessage   │ │ • time           │
│  • Timeout       │ │ • SystemMessage  │ │ • os             │
│  • Capture out   │ │ • AIMessage      │ │                  │
└──────────────────┘ └──────────────────┘ └──────────────────┘

    Also uses:
    workflow_main.py (CLI for standalone use)
    requirements.txt (Dependencies)
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   PRODUCTION SETUP                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │            Load Balancer (Nginx)                 │  │
│  └────────────────┬─────────────────────────────────┘  │
│                   │                                    │
│        ┌──────────┴──────────┬──────────┐              │
│        ↓                     ↓          ↓              │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────┐   │
│  │ Server #1    │  │ Server #2    │  │ Server N  │   │
│  │ main.py:8001 │  │ main.py:8002 │  │ ...       │   │
│  └──────────────┘  └──────────────┘  └───────────┘   │
│        │                   │                           │
│        └───────────┬───────┘                           │
│                    ↓                                   │
│        ┌──────────────────────┐                       │
│        │  Persistent DB       │                       │
│        │  (PostgreSQL)        │                       │
│        │  Store workflows     │                       │
│        └──────────────────────┘                       │
│                    │                                   │
│                    ↓                                   │
│        ┌──────────────────────┐                       │
│        │  Cache Layer (Redis) │                       │
│        │  Quick result lookup │                       │
│        └──────────────────────┘                       │
│                                                       │
│        ┌──────────────────────┐                       │
│        │  External APIs       │                       │
│        │  • Google Gemini API │                       │
│        │  • Logging Service   │                       │
│        │  • Monitoring        │                       │
│        └──────────────────────┘                       │
│                                                       │
└─────────────────────────────────────────────────────────┘
```

---

**Architecture Overview: Happy Path Workflow System**
