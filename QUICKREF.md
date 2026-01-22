# ⚡ Quick Reference Guide - Happy Path Workflow System

## 📋 Quick Start

### Start the Server
```bash
cd /Users/yashkhot/Desktop/Langraph
python3 main.py
```
✅ Server runs on `http://localhost:8000`

### Test the API
In another terminal:
```bash
python3 api_client.py
```

### Interactive API Docs
Visit: **http://localhost:8000/docs** in your browser

---

## 🎯 What Each File Does

| File | Type | Purpose | Key Method |
|------|------|---------|-----------|
| **workflow_engine.py** | 🔵 Core | Orchestrates workflow cycle | `WorkflowEngine.run()` |
| **code_executor.py** | 🔒 Safety | Executes code safely | `CodeExecutor.execute()` |
| **main.py** | 🌐 Server | FastAPI REST API | `uvicorn.run()` |
| **workflow_main.py** | 💻 CLI | Standalone CLI | `main()` |
| **api_client.py** | 📊 Testing | Tests API | `WorkflowClient.*()` |
| **api_tests.sh** | 📋 Script | cURL tests | bash script |

---

## 🔄 The 4-Step Workflow

```
1️⃣ GENERATE  → AI writes Python code
   └─ Uses: ChatGoogleGenerativeAI (Gemini)

2️⃣ EXECUTE   → Code runs in isolated subprocess
   └─ Uses: code_executor.py (30s timeout)

3️⃣ CHECK     → Verify execution succeeded
   └─ Uses: Output validation logic

4️⃣ DECIDE    → Success? Finish : Retry with error
   └─ Max 3 attempts (configurable)
```

---

## 🌐 API Endpoints

### 1. Health Check
```bash
curl http://localhost:8000/health
```
**Response:** `{"status": "healthy", "message": "...", "timestamp": "..."}`

---

### 2. Execute Workflow
```bash
curl -X POST http://localhost:8000/workflow/execute \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Write a Python program that calculates factorial of 5",
    "max_retries": 3,
    "model": "gemini-2.5-flash"
  }'
```
**Response:**
```json
{
  "workflow_id": "76f70bbb-cbc2-440b-ad62-533433c034a7",
  "status": "success",
  "iterations": 1,
  "code": "import math\nprint(math.factorial(5))",
  "output": "120\n",
  "execution_time": 0.038,
  "created_at": "2026-01-22T13:15:30",
  "completed_at": "2026-01-22T13:15:32"
}
```

---

### 3. Get Workflow Result
```bash
curl http://localhost:8000/workflow/{workflow_id}
```
**Returns:** Full workflow details with code and output

---

### 4. List All Workflows
```bash
curl http://localhost:8000/workflows
```
**Returns:** Array of all executed workflows

---

### 5. Root Info
```bash
curl http://localhost:8000/
```
**Returns:** API information and endpoints

---

## 💻 Code Examples

### Python Client
```python
from api_client import WorkflowClient

client = WorkflowClient("http://localhost:8000")

# Execute workflow
result = client.execute_workflow("Write fibonacci calculator")
print(f"Status: {result['status']}")
print(f"Output: {result['output']}")

# Get specific workflow
workflow = client.get_workflow(result['workflow_id'])
print(f"Code:\n{workflow['code']}")

# List all workflows
all_workflows = client.list_workflows()
print(f"Total: {len(all_workflows)}")
```

### Using requests directly
```python
import requests

response = requests.post(
    "http://localhost:8000/workflow/execute",
    json={
        "task": "Calculate 2^10",
        "max_retries": 3
    }
)
print(response.json())
```

### Using fetch in JavaScript
```javascript
const response = await fetch('http://localhost:8000/workflow/execute', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    task: 'Write a Python program that prints "Hello World"',
    max_retries: 3
  })
});

const data = await response.json();
console.log(data.workflow_id);
console.log(data.output);
```

---

## 🔧 Configuration

### Max Retries
**In API Request:**
```json
{"task": "...", "max_retries": 5}
```

**In Code:**
```python
engine = WorkflowEngine(max_retries=5)
```

### LLM Model
**In API Request:**
```json
{"task": "...", "model": "gemini-1.5-pro"}
```

**In Code:**
```python
engine = WorkflowEngine(model="gemini-1.5-pro")
```

### Code Execution Timeout
**In code_executor.py:**
```python
executor = CodeExecutor(timeout=60)  # 60 seconds
```

### Server Port
**In main.py:**
```python
uvicorn.run(app, host="0.0.0.0", port=9000)
```

---

## 📊 Example Workflows

### Factorial Calculator
```
Task: "Write a Python program that calculates factorial of 5"
Result: ✅ Output: "120\n"
Time: 38ms, Iterations: 1
```

### Fibonacci Sequence
```
Task: "Generate Fibonacci sequence up to 10 terms"
Result: ✅ Output: "[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]\n"
Time: 39ms, Iterations: 1
```

### Prime Checker
```
Task: "Check if 17 is a prime number"
Result: ✅ Output: "17 is a prime number.\n"
Time: 32ms, Iterations: 1
```

---

## 🐛 Debugging

### Check if server is running
```bash
curl http://localhost:8000/health
```

### View server logs
The server prints:
```
INFO:     Started server process [PID]
INFO:     Waiting for application startup
INFO:     Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Check workflow status
```bash
curl http://localhost:8000/workflow/{id}
```

### View full response
```python
import json
from api_client import WorkflowClient

client = WorkflowClient()
result = client.get_workflow(workflow_id)
print(json.dumps(result, indent=2))
```

---

## 📁 File Locations

```
/Users/yashkhot/Desktop/Langraph/
├── workflow_engine.py       ← Orchestrator
├── code_executor.py         ← Sandbox
├── main.py                  ← FastAPI Server
├── workflow_main.py         ← CLI
├── api_client.py            ← Python Client
├── api_tests.sh             ← Bash Tests
├── requirements.txt         ← Dependencies
├── README.md                ← Full Guide
├── INTEGRATION_GUIDE.md     ← Integration Details
└── ARCHITECTURE.md          ← Architecture Diagrams
```

---

## ✅ Test Checklist

- [ ] Server running on port 8000
- [ ] Health check returns 200
- [ ] Can execute workflow via API
- [ ] Workflow has unique ID
- [ ] Can retrieve workflow by ID
- [ ] Can list all workflows
- [ ] Code is generated and executed
- [ ] Output is captured
- [ ] Execution time is recorded
- [ ] Swagger docs accessible at /docs

---

## 🚀 Performance Tips

✅ **Fast Execution**
- Typical workflow: 2-3 seconds
- Code execution: 30-50ms
- API response: 40ms

✅ **Optimize for Speed**
- Keep tasks simple and specific
- Use appropriate timeout values
- Batch multiple requests

✅ **Error Handling**
- Max 3 retries (enough for most cases)
- AI learns from previous errors
- Detailed error messages provided

---

## 🔐 Security Reminders

✅ Code runs in **isolated subprocess** (safe)
✅ **Timeout protection** (30 seconds max)
✅ **Error isolation** (won't crash server)
✅ **Input validation** (Pydantic models)
✅ **Automatic cleanup** (temp files)

---

## 📞 Common Issues

### Issue: "Connection refused"
**Solution:** Make sure `python3 main.py` is running

### Issue: "429 Quota exceeded"
**Solution:** You've hit API limits. Wait 30 seconds or upgrade plan.

### Issue: "Code timeout"
**Solution:** Task took too long. Increase timeout or simplify task.

### Issue: "Module not found"
**Solution:** Install dependencies: `pip install -r requirements.txt`

---

## 🎓 Learning Path

1. **Day 1:** Run `python3 workflow_main.py` to see the workflow
2. **Day 2:** Study `workflow_engine.py` to understand orchestration
3. **Day 3:** Study `code_executor.py` to understand execution
4. **Day 4:** Run `python3 main.py` and test API
5. **Day 5:** Integrate into your application

---

## 🌟 Key Features

✅ **4-Step Happy Path Workflow**
✅ **Automatic Retry with Error Context**
✅ **Safe Code Execution (Sandbox)**
✅ **REST API with Interactive Docs**
✅ **Unique Workflow IDs**
✅ **Execution History**
✅ **LLM Integration (Google Gemini)**
✅ **Comprehensive Error Handling**

---

## 📚 Additional Resources

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **README:** README.md (full guide)
- **Integration:** INTEGRATION_GUIDE.md (detailed integration)
- **Architecture:** ARCHITECTURE.md (system design)

---

**Happy Path Workflow System v1.0**  
**Quick Reference Guide**  
**Last Updated: Jan 22, 2026**
