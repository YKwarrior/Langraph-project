import uvicorn
import os
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
from workflow_engine import WorkflowEngine, print_workflow_report
import uuid
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# 3. Define FastAPI Server
app = FastAPI(
    title="Happy Path Workflow Server",
    description="AI Code Generation & Execution with Happy Path Workflow",
    version="1.0.0"
)

# ============================================================================
# DATA MODELS
# ============================================================================

class WorkflowRequest(BaseModel):
    """Request model for workflow execution"""
    task: str
    max_retries: int = 3
    model: str = "gemini-2.5-flash"

class WorkflowResponse(BaseModel):
    """Response model for workflow execution"""
    workflow_id: str
    status: str
    iterations: int
    code: Optional[str] = None
    output: Optional[str] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None
    created_at: str
    completed_at: Optional[str] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str
    timestamp: str

# ============================================================================
# WORKFLOW STORAGE (In-memory for now, can be replaced with DB)
# ============================================================================

workflow_results = {}  # Store completed workflows

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information"""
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

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Happy Path Workflow Server is running",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/workflow/execute", response_model=WorkflowResponse)
async def execute_workflow(request: WorkflowRequest, background_tasks: BackgroundTasks):
    """
    Execute a workflow task
    
    Args:
        request: WorkflowRequest with task description
        background_tasks: For async execution
        
    Returns:
        WorkflowResponse with workflow_id and status
    """
    
    # Generate unique workflow ID
    workflow_id = str(uuid.uuid4())
    created_at = datetime.now().isoformat()
    
    print(f"\n🚀 New workflow request: {workflow_id}")
    print(f"   Task: {request.task[:100]}...")
    
    try:
        # Initialize workflow engine
        engine = WorkflowEngine(
            max_retries=request.max_retries,
            model=request.model
        )
        
        # Run the workflow
        result = engine.run(request.task)
        
        # Store the result
        completed_at = datetime.now().isoformat()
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
        completed_at = datetime.now().isoformat()
        error_msg = f"Workflow execution failed: {str(e)}"
        
        workflow_results[workflow_id] = {
            "workflow_id": workflow_id,
            "status": "failure",
            "iterations": 0,
            "code": None,
            "output": None,
            "error": error_msg,
            "execution_time": None,
            "created_at": created_at,
            "completed_at": completed_at
        }
        
        return WorkflowResponse(
            workflow_id=workflow_id,
            status="failure",
            iterations=0,
            error=error_msg,
            created_at=created_at,
            completed_at=completed_at
        )

@app.get("/workflow/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: str):
    """
    Get workflow execution result by ID
    
    Args:
        workflow_id: UUID of the workflow
        
    Returns:
        WorkflowResponse with complete workflow details
        
    Raises:
        HTTPException: If workflow not found
    """
    
    if workflow_id not in workflow_results:
        raise HTTPException(
            status_code=404,
            detail=f"Workflow '{workflow_id}' not found"
        )
    
    result = workflow_results[workflow_id]
    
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

@app.get("/workflows", response_model=List[WorkflowResponse])
async def list_workflows():
    """
    List all executed workflows
    
    Returns:
        List of WorkflowResponse objects
    """
    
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

    """
    Legacy chat endpoint (for compatibility with old client)
    This endpoint demonstrates the workflow system's code generation capability
    """
    
    task = request.get("message", "")
    
    if not task:
        raise HTTPException(
            status_code=400,
            detail="Message field is required"
        )
    
    try:
        # Use the workflow system to generate and execute code
        engine = WorkflowEngine(max_retries=3, model="gemini-2.5-flash")
        result = engine.run(task)
        
        return {
            "status": result["status"],
            "output": result.get("output", ""),
            "code": result.get("code", ""),
            "iterations": result["iterations"]
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Chat endpoint error: {str(e)}"
        )

# ============================================================================
# RUN THE SERVER
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 HAPPY PATH WORKFLOW SERVER")
    print("="*70)
    print("\nServer starting on http://localhost:8000")
    print("\nAPI Documentation:")
    print("  📚 Swagger UI: http://localhost:8000/docs")
    print("  📚 ReDoc: http://localhost:8000/redoc")
    print("\nKey Endpoints:")
    print("  POST   /workflow/execute  - Execute a new workflow")
    print("  GET    /workflow/{id}     - Get workflow result")
    print("  GET    /workflows         - List all workflows")
    print("  GET    /health            - Health check")
    print("\n" + "="*70 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)