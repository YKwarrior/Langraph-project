# 🔬 DETAILED BREAKDOWN: File-by-File & Function-by-Function

## 📋 Table of Contents
1. [workflow_engine.py](#1-workflow_enginepy) - Core orchestrator
2. [code_executor.py](#2-code_executorpy) - Sandbox executor
3. [main.py](#3-mainpy) - FastAPI REST server
4. [workflow_main.py](#4-workflow_mainpy) - CLI interface
5. [Complete Execution Flow](#complete-execution-flow)

---

## 1. workflow_engine.py
### File Purpose: **ORCHESTRATOR** - Controls the entire 4-step workflow

### Imports & Setup
```python
from langchain_google_genai import ChatGoogleGenerativeAI  # LLM for code generation
from code_executor import CodeExecutor, ExecutionResult     # Sandbox executor
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
```

### Class: `WorkflowEngine`

#### 1.1 `__init__(max_retries=3, model="gemini-2.5-flash")`
**What it does:** Initializes the workflow engine with configuration

```python
def __init__(self, max_retries: int = 3, model: str = "gemini-2.5-flash"):
    self.llm = ChatGoogleGenerativeAI(model=model, temperature=0.7)
    # ↑ Creates LLM instance for code generation
    
    self.executor = CodeExecutor()
    # ↑ Creates sandbox executor for running code
    
    self.max_retries = max_retries
    # ↑ Maximum retry attempts (default 3)
    
    self.iteration_count = 0
    # ↑ Tracks current iteration number
    
    self.history = []
    # ↑ Stores all steps for each iteration
```

**Instance Variables:**
- `llm`: Google Gemini LLM for code generation
- `executor`: CodeExecutor instance
- `max_retries`: Max attempts before giving up (default: 3)
- `iteration_count`: Current attempt number
- `history`: List of all actions taken

---

#### 1.2 `run(task: str) -> Dict[str, Any]`
**What it does:** Main workflow loop - the heart of everything

**Flow:**
```
START
  ↓
Initialize system prompt (tells AI how to write code)
Initialize error_message = ""
  ↓
Loop (while iteration_count < max_retries):
  ↓
  [STEP 1] GENERATE
    Call _generate(task, error_message, system_prompt)
    ↑ AI creates code
    
  [STEP 2] EXECUTE
    Call _execute(code)
    ↑ Run code in sandbox
    
  [STEP 3] CHECK/REVIEW
    Call _check(result)
    ↑ Validate execution
    
  [STEP 4] DECIDE
    if is_success:
      → RETURN success response ✅
    else:
      → Set error_message = check_message
      → Continue loop 🔁
      
Max retries exceeded?
  → RETURN failure response ❌
```

**Example Execution:**
```
Task: "Write factorial calculator"

ITERATION 1:
  GENERATE: AI creates code
  EXECUTE: Run code → Output: "120"
  CHECK: Validation passes ✓
  DECIDE: Success! Return result

Total: 1 iteration, 3 seconds
```

```
Task: "Write broken code"

ITERATION 1:
  GENERATE: AI creates code (might be wrong)
  EXECUTE: Code crashes → Error: "NameError: x not defined"
  CHECK: Validation fails ✗
  DECIDE: Error detected, retry

ITERATION 2:
  GENERATE: AI gets error from iteration 1, fixes it
  EXECUTE: Fixed code runs → Output: "123"
  CHECK: Validation passes ✓
  DECIDE: Success! Return result

Total: 2 iterations
```

---

#### 1.3 `_generate(task: str, error_context: str, system_prompt: str) -> Optional[str]`
**What it does:** STEP 1 - AI writes Python code

**How it works:**

```python
def _generate(self, task, error_context, system_prompt):
    
    # Build the message for AI
    if error_context:
        # If previous attempt failed, include error
        user_message = f"""Task: {task}
        
Previous attempt failed with error:
{error_context}

Please fix the code and try again."""
    else:
        # First attempt
        user_message = f"Task: {task}"
    
    # Create messages list
    messages = [
        SystemMessage(content=system_prompt),  # Instructions
        HumanMessage(content=user_message)     # Task
    ]
    
    # Call Gemini API
    response = self.llm.invoke(messages)
    
    # Extract code from response
    code = self._extract_code_from_response(response.content)
    
    # Return generated code
    return code
```

**Example:**

First iteration:
```
System: "You are a code generator. Write Python code that..."
User: "Task: Write factorial calculator"

AI Response:
```python
import math
def factorial(n):
    return math.factorial(n)
print(factorial(5))
```

Second iteration (if failed):
```
System: "You are a code generator. Write Python code that..."
User: "Task: Write factorial calculator
Previous attempt failed with error:
NameError: name 'math' not defined

Please fix the code and try again."

AI Response:
```python
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n-1)
print(factorial(5))
```
```

---

#### 1.4 `_extract_code_from_response(content: str) -> Optional[str]`
**What it does:** Extracts Python code from AI's markdown response

```python
def _extract_code_from_response(self, content):
    import re
    
    # Look for Python code blocks: ```python ... ```
    pattern = r"```(?:python)?\n(.*?)```"
    matches = re.findall(pattern, content, re.DOTALL)
    
    if matches:
        return matches[0].strip()  # Return first code block
    
    # If no code block found
    if "def " in content or "import " in content:
        return content  # Try to use content as-is
    
    return None  # No code found
```

**Example:**
```
Input: """Here's the code:
```python
print("Hello")
```
"""

Output: """print("Hello")"""
```

---

#### 1.5 `_execute(code: str) -> ExecutionResult`
**What it does:** STEP 2 - Run code safely in sandbox

```python
def _execute(self, code: str) -> ExecutionResult:
    print(f"  → Running code in sandbox...")
    
    # Call CodeExecutor to run code
    result = self.executor.execute(code)
    # Returns ExecutionResult object with:
    # - success: bool
    # - output: str (stdout)
    # - error: str (stderr)
    # - crashed: bool
    # - execution_time: float
    
    if result.success:
        print(f"  ✓ Code executed successfully")
        print(f"  Output: {result.output[:200]}")
    else:
        print(f"  ✗ Code execution failed")
        print(f"  Error: {result.error[:200]}")
    
    return result
```

---

#### 1.6 `_check(result: ExecutionResult) -> tuple[bool, str]`
**What it does:** STEP 3 - Validate execution results

```python
def _check(self, result: ExecutionResult) -> tuple[bool, str]:
    
    # Check 1: Did code fail to execute?
    if not result.success:
        return False, f"Execution error: {result.error}"
    
    # Check 2: Did code crash?
    if result.crashed:
        return False, f"Code crashed: {result.crash_reason}"
    
    # Check 3: Did code produce output?
    if not result.output:
        return False, "Code produced no output"
    
    # All checks passed
    print(f"  ✓ All checks passed")
    return True, "Execution successful"
```

**Validation Logic:**
```
success=True, crashed=False, output="120"
  → ✅ PASS

success=False, crashed=True, output=""
  → ❌ FAIL (will retry)

success=True, crashed=False, output=""
  → ❌ FAIL (no output means task not completed)
```

---

#### 1.7 `_success_response(code: str, result: ExecutionResult) -> Dict`
**What it does:** Format successful response

```python
def _success_response(self, code, result):
    return {
        "status": "success",
        "iterations": self.iteration_count,
        "code": code,
        "output": result.output,
        "execution_time": result.execution_time,
        "history": self.history
    }
```

---

#### 1.8 `_failure_response(reason: str) -> Dict`
**What it does:** Format failure response

```python
def _failure_response(self, reason):
    return {
        "status": "failure",
        "reason": reason,
        "iterations": self.iteration_count,
        "history": self.history
    }
```

---

## 2. code_executor.py
### File Purpose: **SANDBOX** - Safely executes code

### Dataclass: `ExecutionResult`
```python
@dataclass
class ExecutionResult:
    success: bool              # Did code execute without error?
    output: str = ""          # Stdout from code
    error: str = ""           # Stderr from code
    crashed: bool = False      # Did code raise exception?
    crash_reason: str = ""    # Why it crashed
    execution_time: float = 0.0  # How long it took
```

### Class: `CodeExecutor`

#### 2.1 `__init__(timeout: int = 30)`
```python
def __init__(self, timeout: int = 30):
    self.timeout = timeout  # 30 seconds max
```

---

#### 2.2 `execute(code: str) -> ExecutionResult`
**What it does:** Run Python code safely in subprocess

**Step-by-step:**

```python
def execute(self, code: str) -> ExecutionResult:
    start_time = time.time()  # Start timer
    
    try:
        # STEP 1: Create temporary file with code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        # temp_file = "/tmp/tmp123xyz.py"
        # File now contains the code to execute
        
        # STEP 2: Run code in subprocess (isolated)
        try:
            result = subprocess.run(
                [sys.executable, temp_file],  # Run: python /tmp/tmp123xyz.py
                capture_output=True,          # Capture stdout & stderr
                text=True,                    # Return as strings
                timeout=self.timeout          # Max 30 seconds
            )
            
            execution_time = time.time() - start_time
            
            # STEP 3: Check return code
            if result.returncode != 0:
                # Code failed (non-zero exit code)
                return ExecutionResult(
                    success=False,
                    error=result.stderr,         # stderr output
                    crashed=True,
                    crash_reason=result.stderr.split('\n')[0],  # First error line
                    execution_time=execution_time
                )
            else:
                # Code succeeded
                return ExecutionResult(
                    success=True,
                    output=result.stdout,        # stdout output
                    execution_time=execution_time
                )
        
        # STEP 4: Handle timeout
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            return ExecutionResult(
                success=False,
                error=f"Code execution timeout (>{self.timeout}s)",
                crashed=True,
                crash_reason="Timeout",
                execution_time=execution_time
            )
    
    # STEP 5: Handle unexpected errors
    except Exception as e:
        execution_time = time.time() - start_time
        return ExecutionResult(
            success=False,
            error=f"Execution error: {str(e)}",
            crashed=True,
            crash_reason=str(e),
            execution_time=execution_time
        )
    
    # STEP 6: Cleanup
    finally:
        try:
            os.unlink(temp_file)  # Delete temp file
        except:
            pass
```

**Example Execution:**

Successful:
```
Code: print("Hello")
  → subprocess.run() → returncode=0
  → output="Hello\n"
  → Returns: ExecutionResult(success=True, output="Hello\n", ...)

Failed:
Code: print(undefined_var)
  → subprocess.run() → returncode=1
  → stderr="NameError: name 'undefined_var' not defined"
  → Returns: ExecutionResult(success=False, error="NameError...", crashed=True, ...)

Timeout:
Code: while True: pass
  → subprocess.run() exceeds 30 seconds
  → subprocess.TimeoutExpired raised
  → Returns: ExecutionResult(success=False, crashed=True, crash_reason="Timeout", ...)
```

---

## 3. main.py
### File Purpose: **FastAPI REST Server** - HTTP API

### Data Models (Pydantic)

#### 3.1 `WorkflowRequest`
```python
class WorkflowRequest(BaseModel):
    task: str                    # Required: Task description
    max_retries: int = 3        # Optional: Default 3
    model: str = "gemini-2.5-flash"  # Optional: Default model
```

Used when client sends:
```json
{
    "task": "Write factorial calculator",
    "max_retries": 3,
    "model": "gemini-2.5-flash"
}
```

#### 3.2 `WorkflowResponse`
```python
class WorkflowResponse(BaseModel):
    workflow_id: str             # UUID to track workflow
    status: str                  # "success" or "failure"
    iterations: int              # How many attempts
    code: Optional[str] = None   # Generated code
    output: Optional[str] = None # Code output
    error: Optional[str] = None  # Error if failed
    execution_time: Optional[float] = None
    created_at: str              # Timestamp when started
    completed_at: Optional[str] = None  # Timestamp when finished
```

---

### Global Storage
```python
workflow_results = {}  # In-memory dict: {workflow_id: result}
```

When workflow completes:
```python
workflow_results["76f70bbb-..."] = {
    "workflow_id": "76f70bbb-...",
    "status": "success",
    "code": "import math\n...",
    "output": "120\n",
    ...
}
```

---

### Endpoints

#### 3.3 `GET /`
```python
@app.get("/")
async def root():
    return {
        "message": "Happy Path Workflow API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "execute_workflow": "/workflow/execute",
            "get_workflow": "/workflow/{workflow_id}",
            "list_workflows": "/workflows"
        }
    }
```

**What happens:**
1. Client makes GET request to `/`
2. FastAPI calls `root()` function
3. Returns JSON with API info

---

#### 3.4 `GET /health`
```python
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "message": "Happy Path Workflow Server is running",
        "timestamp": datetime.now().isoformat()
    }
```

**What happens:**
1. Client sends GET `/health`
2. Returns current server status
3. Client knows server is alive

---

#### 3.5 `POST /workflow/execute`
**What it does:** Start a new workflow

```python
@app.post("/workflow/execute", response_model=WorkflowResponse)
async def execute_workflow(request: WorkflowRequest):
    # STEP 1: Generate unique ID
    workflow_id = str(uuid.uuid4())
    # Example: "76f70bbb-cbc2-440b-ad62-533433c034a7"
    
    created_at = datetime.now().isoformat()
    # Example: "2026-01-22T13:15:30.895946"
    
    print(f"\n🚀 New workflow request: {workflow_id}")
    print(f"   Task: {request.task[:100]}...")
    
    try:
        # STEP 2: Create WorkflowEngine
        engine = WorkflowEngine(
            max_retries=request.max_retries,
            model=request.model
        )
        
        # STEP 3: Run workflow
        result = engine.run(request.task)
        # Returns: {
        #   "status": "success/failure",
        #   "iterations": 1,
        #   "code": "...",
        #   "output": "120\n",
        #   ...
        # }
        
        # STEP 4: Record completion time
        completed_at = datetime.now().isoformat()
        
        # STEP 5: Store result
        workflow_results[workflow_id] = {
            "workflow_id": workflow_id,
            "status": result["status"],
            "iterations": result["iterations"],
            "code": result.get("code"),
            "output": result.get("output"),
            "error": result.get("reason"),
            "execution_time": result.get("execution_time"),
            "created_at": created_at,
            "completed_at": completed_at,
            "full_result": result
        }
        
        # STEP 6: Return response
        return WorkflowResponse(
            workflow_id=workflow_id,
            status=result["status"],
            iterations=result["iterations"],
            code=result.get("code"),
            output=result.get("output"),
            error=result.get("reason"),
            execution_time=result.get("execution_time"),
            created_at=created_at,
            completed_at=completed_at
        )
    
    except Exception as e:
        # Handle errors
        completed_at = datetime.now().isoformat()
        
        workflow_results[workflow_id] = {
            "workflow_id": workflow_id,
            "status": "failure",
            "iterations": 0,
            "error": f"Workflow execution failed: {str(e)}",
            "created_at": created_at,
            "completed_at": completed_at
        }
        
        return WorkflowResponse(
            workflow_id=workflow_id,
            status="failure",
            iterations=0,
            error=f"Workflow execution failed: {str(e)}",
            created_at=created_at,
            completed_at=completed_at
        )
```

**Timeline:**
```
Time 0:00   Client sends request
            POST /workflow/execute
            {
              "task": "Calculate 5!"
              "max_retries": 3
            }

Time 0:01   Server receives request
            Generates workflow_id = "76f70bbb-..."
            Creates WorkflowEngine instance

Time 0:02   Calls engine.run(task)
            
            [GENERATE] → AI creates code
            [EXECUTE] → Code runs → output: "120"
            [CHECK] → Validation passes ✓
            [DECIDE] → Return success

Time 0:03   Stores result in workflow_results dict
            Returns WorkflowResponse to client
            
            {
              "workflow_id": "76f70bbb-...",
              "status": "success",
              "code": "import math\nprint(...)",
              "output": "120\n",
              "iterations": 1,
              "execution_time": 2.5,
              "created_at": "2026-01-22T13:15:30...",
              "completed_at": "2026-01-22T13:15:32..."
            }

Time 0:04   Client receives response
            Gets workflow_id to fetch details later
```

---

#### 3.6 `GET /workflow/{workflow_id}`
```python
@app.get("/workflow/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: str):
    # Check if workflow exists
    if workflow_id not in workflow_results:
        raise HTTPException(
            status_code=404,
            detail=f"Workflow '{workflow_id}' not found"
        )
    
    # Get stored result
    result = workflow_results[workflow_id]
    
    # Return response
    return WorkflowResponse(
        workflow_id=result["workflow_id"],
        status=result["status"],
        iterations=result["iterations"],
        code=result.get("code"),
        output=result.get("output"),
        error=result.get("error"),
        execution_time=result.get("execution_time"),
        created_at=result["created_at"],
        completed_at=result.get("completed_at")
    )
```

**What happens:**
```
Client: GET /workflow/76f70bbb-cbc2-440b-ad62-533433c034a7

Server:
  1. Lookup workflow_id in workflow_results dict
  2. Found! Return stored result
  
  {
    "workflow_id": "76f70bbb-...",
    "status": "success",
    "code": "...",
    "output": "120\n",
    ...
  }
```

---

#### 3.7 `GET /workflows`
```python
@app.get("/workflows", response_model=List[WorkflowResponse])
async def list_workflows():
    return [
        WorkflowResponse(
            workflow_id=result["workflow_id"],
            status=result["status"],
            iterations=result["iterations"],
            code=result.get("code"),
            output=result.get("output"),
            error=result.get("error"),
            execution_time=result.get("execution_time"),
            created_at=result["created_at"],
            completed_at=result.get("completed_at")
        )
        for result in workflow_results.values()
    ]
```

**What happens:**
```
Client: GET /workflows

Server returns ALL workflows:
  [
    {
      "workflow_id": "76f70bbb-...",
      "status": "success",
      ...
    },
    {
      "workflow_id": "dee0b577-...",
      "status": "success",
      ...
    }
  ]
```

---

## 4. workflow_main.py
### File Purpose: **CLI Interface** - Command-line usage

```python
def main():
    """Main function demonstrating the Happy Path workflow"""
    
    # Print header
    print("🤖 HAPPY PATH WORKFLOW SYSTEM")
    
    # Create workflow engine
    engine = WorkflowEngine(max_retries=3, model="gemini-2.5-flash")
    
    # Example tasks
    tasks = [
        "Write a Python program that calculates the sum of first 10 numbers",
        "Create a program that finds the largest number in [45, 23, 89]",
        "Write a program that checks if 17 is prime"
    ]
    
    # Run each task
    for i, task in enumerate(tasks, 1):
        print(f"\n\nTASK {i}/{len(tasks)}")
        print(f"Task: {task}")
        
        # Run workflow
        result = engine.run(task)
        
        # Display report
        print_workflow_report(result)
        
        # Reset for next task
        engine.iteration_count = 0
        engine.history = []
        
        # Ask to continue
        if i < len(tasks):
            proceed = input("Continue? (y/n): ").strip().lower()
            if proceed != 'y':
                break
```

**Usage:**
```bash
$ python3 workflow_main.py

🤖 HAPPY PATH WORKFLOW SYSTEM

######################################################################
TASK 1/3
######################################################################
Task: Write a Python program that calculates the sum of first 10...

======================================================================
🚀 STARTING WORKFLOW
======================================================================
...
```

---

## Complete Execution Flow

### Scenario: User calls API with task

```
┌─────────────────────────────────────────────────────────────────┐
│ CLIENT                                                           │
│                                                                 │
│ curl -X POST http://localhost:8000/workflow/execute             │
│      -d '{"task": "Calculate 5!"}'                             │
└────────────────────┬────────────────────────────────────────────┘
                     │ HTTP Request
                     ↓
┌─────────────────────────────────────────────────────────────────┐
│ FastAPI SERVER (main.py)                                        │
│                                                                 │
│ @app.post("/workflow/execute")                                  │
│ async def execute_workflow(request):                            │
│     workflow_id = uuid.uuid4()                                 │
│     ├─ workflow_id = "76f70bbb-..."                           │
│                                                                 │
│     engine = WorkflowEngine(3, "gemini-2.5-flash")            │
│     ├─ Creates WorkflowEngine instance                        │
│                                                                 │
│     result = engine.run(task)                                  │
└──────────────────┬──────────────────────────────────────────────┘
                   │ Calls run()
                   ↓
┌─────────────────────────────────────────────────────────────────┐
│ WorkflowEngine (workflow_engine.py)                             │
│                                                                 │
│ def run(task):                                                  │
│     iteration_count = 1                                         │
│     error_message = ""                                          │
│                                                                 │
│     ┌──────────────────────────────────────────────────────┐   │
│     │ ITERATION 1                                          │   │
│     ├──────────────────────────────────────────────────────┤   │
│     │                                                      │   │
│     │ STEP 1: GENERATE                                    │   │
│     │ code = _generate(task, "", system_prompt)           │   │
│     │                                                      │   │
│     │ Creates messages:                                   │   │
│     │   SystemMessage: "You are a code generator..."      │   │
│     │   HumanMessage: "Task: Calculate 5!"               │   │
│     │                                                      │   │
│     │ Calls: self.llm.invoke(messages)                   │   │
│     │                                                      │   │
│     │ Gemini responds:                                    │   │
│     │   "```python                                        │   │
│     │    import math                                      │   │
│     │    print(math.factorial(5))                        │   │
│     │    ```"                                             │   │
│     │                                                      │   │
│     │ Extracts code:                                      │   │
│     │   code = "import math\nprint(...)"                 │   │
│     │                                                      │   │
│     └──────────────────────────────────────────────────────┘   │
│                                                                 │
│     ┌──────────────────────────────────────────────────────┐   │
│     │ STEP 2: EXECUTE                                     │   │
│     │ result = _execute(code)                             │   │
└─────┼──────────────────────────────────────────────────────┼───┘
      │ Calls execute()                                       │
      ↓                                                        │
┌─────────────────────────────────────────────────────────────┐──┐
│ CodeExecutor (code_executor.py)                             │  │
│                                                             │  │
│ def execute(code):                                          │  │
│     start_time = time.time()                               │  │
│                                                             │  │
│     1. Create temp file: /tmp/tmp123xyz.py                 │  │
│        Write code to file                                   │  │
│                                                             │  │
│     2. Run: subprocess.run([python, /tmp/tmp123xyz.py])    │  │
│        This runs in ISOLATED PROCESS                       │  │
│                                                             │  │
│     3. Code executes:                                       │  │
│        import math                                          │  │
│        print(math.factorial(5))                            │  │
│        → Output to stdout: "120\n"                         │  │
│                                                             │  │
│     4. Capture result:                                      │  │
│        returncode = 0 (success)                             │  │
│        stdout = "120\n"                                     │  │
│        stderr = ""                                          │  │
│        execution_time = 0.045                               │  │
│                                                             │  │
│     5. Return ExecutionResult:                             │  │
│        {                                                    │  │
│          success: True,                                     │  │
│          output: "120\n",                                   │  │
│          error: "",                                         │  │
│          crashed: False,                                    │  │
│          execution_time: 0.045                             │  │
│        }                                                    │  │
│                                                             │  │
│     6. Cleanup: Delete /tmp/tmp123xyz.py                   │  │
└─────────────────────────────────────────────────────────────┼──┘
      │ Returns ExecutionResult                               │
      ↓                                                        │
┌─────────────────────────────────────────────────────────────┐  │
│ WorkflowEngine (continued)                                  │  │
│                                                             │  │
│     ┌──────────────────────────────────────────────────┐   │  │
│     │ STEP 3: CHECK/REVIEW                            │   │  │
│     │ is_success, check_msg = _check(result)          │   │  │
│     │                                                  │   │  │
│     │ Validation checks:                              │   │  │
│     │   ✓ result.success == True                      │   │  │
│     │   ✓ result.crashed == False                     │   │  │
│     │   ✓ result.output == "120\n" (not empty)       │   │  │
│     │                                                  │   │  │
│     │ Returns: (True, "Execution successful")         │   │  │
│     │                                                  │   │  │
│     └──────────────────────────────────────────────────┘   │  │
│                                                             │  │
│     ┌──────────────────────────────────────────────────┐   │  │
│     │ STEP 4: DECIDE                                  │   │  │
│     │ if is_success:                                  │   │  │
│     │     → Return _success_response()  ✅             │   │  │
│     │                                                  │   │  │
│     │ Returns:                                         │   │  │
│     │ {                                                │   │  │
│     │   "status": "success",                           │   │  │
│     │   "iterations": 1,                               │   │  │
│     │   "code": "import math\n...",                   │   │  │
│     │   "output": "120\n",                             │   │  │
│     │   "execution_time": 2.5,                         │   │  │
│     │   "history": [...]                               │   │  │
│     │ }                                                │   │  │
│     │                                                  │   │  │
│     └──────────────────────────────────────────────────┘   │  │
└─────────────────────────────────────────────────────────────┼──┘
      │ Returns to main.py
      ↓
┌─────────────────────────────────────────────────────────────┐
│ FastAPI Server (continued)                                  │
│                                                             │
│ result = {                                                  │
│   "status": "success",                                      │
│   "iterations": 1,                                          │
│   "code": "...",                                            │
│   "output": "120\n",                                         │
│   ...                                                        │
│ }                                                            │
│                                                             │
│ # Store result                                              │
│ workflow_results["76f70bbb-..."] = result                  │
│                                                             │
│ # Return to client                                          │
│ return WorkflowResponse(...)                                │
└──────────────────┬───────────────────────────────────────────┘
                   │ HTTP Response (JSON)
                   ↓
┌─────────────────────────────────────────────────────────────┐
│ CLIENT                                                      │
│                                                             │
│ Receives:                                                   │
│ {                                                           │
│   "workflow_id": "76f70bbb-cbc2-440b-ad62-533433c034a7",  │
│   "status": "success",                                      │
│   "iterations": 1,                                          │
│   "code": "import math\nprint(math.factorial(5))",         │
│   "output": "120\n",                                         │
│   "execution_time": 2.5,                                    │
│   "created_at": "2026-01-22T13:15:30...",                 │
│   "completed_at": "2026-01-22T13:15:32..."                │
│ }                                                           │
│                                                             │
│ SUCCESS! ✅                                                 │
└─────────────────────────────────────────────────────────────┘
```

---

### Scenario: Code fails, auto-retry

```
ITERATION 1:
  GENERATE: AI creates code (might have bug)
    → "print(undefined_variable)"
  
  EXECUTE: Code crashes
    → NameError: name 'undefined_variable' not defined
  
  CHECK: Validation fails
    → error_message = "NameError: name 'undefined_variable' not defined"
  
  DECIDE: Not success, retry
    → Loop again

ITERATION 2:
  GENERATE: AI gets error context from Iteration 1
    → "Task: Calculate 5!
       Previous attempt failed with error:
       NameError: name 'undefined_variable' not defined
       
       Please fix the code and try again."
    
    → AI creates NEW code:
    → "import math\nprint(math.factorial(5))"
  
  EXECUTE: Code succeeds
    → Output: "120\n"
  
  CHECK: Validation passes ✓
  
  DECIDE: Success!
    → Return success_response

Total: 2 iterations, auto-healed error
```

---

## Key Insights

### 1. **Isolation**
Code runs in subprocess, not main process
- Crash won't crash server
- Timeout protection (30 seconds)
- Auto cleanup

### 2. **Error Context**
When code fails, error is sent BACK to AI
- AI learns what went wrong
- AI fixes the code
- Automatic self-healing

### 3. **Storage**
Workflow results stored in memory dict
```python
workflow_results = {
    "workflow_id_1": {...},
    "workflow_id_2": {...},
    "workflow_id_3": {...}
}
```

### 4. **Timing**
- GENERATE: 2-3 seconds (LLM API call)
- EXECUTE: 30-50ms (code execution)
- TOTAL: ~2.5-3.5 seconds per iteration

### 5. **Validation**
3-point validation:
1. Did code execute? (no exceptions)
2. Did code crash? (check crashed flag)
3. Did code produce output? (non-empty stdout)

---

This is the complete breakdown of how everything works internally! 🎯
