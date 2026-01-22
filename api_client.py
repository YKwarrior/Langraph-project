"""
API CLIENT - Test Happy Path Workflow Server
Demonstrates all available endpoints and usage
"""

import requests
import json
import time
from typing import Dict, Any

# Server configuration
BASE_URL = "http://localhost:8000"

class WorkflowClient:
    """Client for interacting with Happy Path Workflow API"""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check server health"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def execute_workflow(self, task: str, max_retries: int = 3, model: str = "gemini-2.5-flash") -> Dict[str, Any]:
        """Execute a new workflow"""
        payload = {
            "task": task,
            "max_retries": max_retries,
            "model": model
        }
        response = self.session.post(
            f"{self.base_url}/workflow/execute",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def get_workflow(self, workflow_id: str) -> Dict[str, Any]:
        """Get workflow result by ID"""
        response = self.session.get(f"{self.base_url}/workflow/{workflow_id}")
        response.raise_for_status()
        return response.json()
    
    def list_workflows(self) -> list:
        """List all executed workflows"""
        response = self.session.get(f"{self.base_url}/workflows")
        response.raise_for_status()
        return response.json()


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_result(data: Dict[str, Any], indent: int = 2):
    """Pretty print JSON result"""
    print(json.dumps(data, indent=indent))

def demo():
    """Run demonstration of all API endpoints"""
    
    print("\n" + "🤖 HAPPY PATH WORKFLOW API CLIENT".center(70))
    print("="*70)
    
    client = WorkflowClient()
    
    # 1. Health Check
    print_section("1️⃣  HEALTH CHECK")
    try:
        health = client.health_check()
        print(f"✅ Server Status: {health['status']}")
        print(f"   Message: {health['message']}")
        print(f"   Time: {health['timestamp']}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # 2. Execute First Workflow
    print_section("2️⃣  EXECUTE WORKFLOW 1")
    task1 = "Write a Python program that calculates factorial of 5"
    print(f"Task: {task1}")
    print("\n⏳ Executing workflow...")
    
    try:
        result1 = client.execute_workflow(task1)
        workflow_id_1 = result1["workflow_id"]
        
        print(f"✅ Workflow completed!")
        print(f"   ID: {workflow_id_1}")
        print(f"   Status: {result1['status']}")
        print(f"   Iterations: {result1['iterations']}")
        print(f"   Output: {result1['output'][:100]}..." if result1.get('output') else "   Output: None")
        print(f"   Time: {result1['execution_time']}s")
    except Exception as e:
        print(f"❌ Workflow execution failed: {e}")
        return
    
    # 3. Execute Second Workflow
    print_section("3️⃣  EXECUTE WORKFLOW 2")
    task2 = "Generate Fibonacci sequence up to 10 terms"
    print(f"Task: {task2}")
    print("\n⏳ Executing workflow...")
    
    try:
        result2 = client.execute_workflow(task2)
        workflow_id_2 = result2["workflow_id"]
        
        print(f"✅ Workflow completed!")
        print(f"   ID: {workflow_id_2}")
        print(f"   Status: {result2['status']}")
        print(f"   Iterations: {result2['iterations']}")
        print(f"   Output: {result2['output'][:100]}..." if result2.get('output') else "   Output: None")
        print(f"   Time: {result2['execution_time']}s")
    except Exception as e:
        print(f"❌ Workflow execution failed: {e}")
        return
    
    # 4. Get Specific Workflow
    print_section("4️⃣  GET WORKFLOW DETAILS")
    print(f"Fetching workflow: {workflow_id_1}\n")
    
    try:
        workflow = client.get_workflow(workflow_id_1)
        print(f"✅ Workflow Details:")
        print(f"   Status: {workflow['status']}")
        print(f"   Iterations: {workflow['iterations']}")
        print(f"   Created: {workflow['created_at']}")
        print(f"   Completed: {workflow['completed_at']}")
        if workflow.get('code'):
            print(f"   Code Length: {len(workflow['code'])} chars")
        if workflow.get('output'):
            print(f"   Output: {workflow['output'][:100]}...")
    except Exception as e:
        print(f"❌ Failed to get workflow: {e}")
    
    # 5. List All Workflows
    print_section("5️⃣  LIST ALL WORKFLOWS")
    try:
        workflows = client.list_workflows()
        print(f"✅ Total workflows executed: {len(workflows)}\n")
        
        for i, wf in enumerate(workflows, 1):
            status_emoji = "✅" if wf["status"] == "success" else "❌"
            print(f"{i}. {status_emoji} ID: {wf['workflow_id'][:8]}...")
            print(f"   Status: {wf['status']}")
            print(f"   Iterations: {wf['iterations']}")
            print(f"   Time: {wf['execution_time']}s" if wf.get('execution_time') else "   Time: N/A")
    except Exception as e:
        print(f"❌ Failed to list workflows: {e}")
    
    # 6. Full JSON Output
    print_section("6️⃣  FULL RESPONSE (WORKFLOW 1)")
    try:
        workflow = client.get_workflow(workflow_id_1)
        print("Complete JSON Response:")
        print_result(workflow)
    except Exception as e:
        print(f"❌ Failed to get full response: {e}")
    
    print("\n" + "="*70)
    print("✨ API Client Demonstration Completed!")
    print("="*70)
    print("\nNext Steps:")
    print("  1. Visit http://localhost:8000/docs for interactive API docs")
    print("  2. Try different tasks and see the workflow in action")
    print("  3. Check workflow history via /workflows endpoint")
    print("  4. Integrate with your frontend application")
    print("\n")


if __name__ == "__main__":
    try:
        demo()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
