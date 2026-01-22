"""
WORKFLOW ENGINE - Handles the Happy Path Workflow
Responsible for: Generate → Execute → Check → Loop/Finish cycle
"""

import json
from typing import Optional, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from code_executor import CodeExecutor, ExecutionResult
from dotenv import load_dotenv
import os

load_dotenv()

class WorkflowEngine:
    """
    Implements the Happy Path workflow:
    1. GENERATE: AI writes code based on task
    2. EXECUTE: Code runs in sandbox
    3. CHECK/REVIEW: System analyzes output
    4. LOOP/FINISH: Success → return result, Failure → loop with error
    """
    
    def __init__(self, max_retries: int = 3, model: str = "gemini-2.5-flash"):
        """
        Initialize the workflow engine
        
        Args:
            max_retries: Maximum number of retry attempts
            model: LLM model to use for code generation
        """
        self.llm = ChatGoogleGenerativeAI(model=model, temperature=0.7)
        self.executor = CodeExecutor()
        self.max_retries = max_retries
        self.iteration_count = 0
        self.history = []
        
    def run(self, task: str) -> Dict[str, Any]:
        """
        Main workflow loop: Generate → Execute → Check → Loop/Finish
        
        Args:
            task: The task description for the AI
            
        Returns:
            Dictionary containing final result, code, output, success status
        """
        print("\n" + "="*70)
        print("🚀 STARTING WORKFLOW")
        print("="*70)
        
        system_prompt = """You are an AI code generator. When asked to perform a task:
1. Write Python code that solves the task
2. Return ONLY the complete, executable Python code
3. Include any necessary imports
4. Make sure the code is production-ready and handles edge cases
5. Return the code in a code block with triple backticks

Do not include explanations, just the code."""
        
        error_message = ""
        
        while self.iteration_count < self.max_retries:
            self.iteration_count += 1
            print(f"\n{'─'*70}")
            print(f"ITERATION {self.iteration_count}/{self.max_retries}")
            print(f"{'─'*70}")
            
            # STEP 1: GENERATE - AI writes code
            print("\n📝 STEP 1: GENERATE")
            code = self._generate(task, error_message, system_prompt)
            
            if code is None:
                return self._failure_response("Failed to generate code")
            
            self.history.append({
                "iteration": self.iteration_count,
                "step": "generate",
                "code": code
            })
            
            # STEP 2: EXECUTE - Run code safely
            print("\n⚙️  STEP 2: EXECUTE")
            result = self._execute(code)
            
            self.history.append({
                "iteration": self.iteration_count,
                "step": "execute",
                "result": result.__dict__
            })
            
            # STEP 3: CHECK/REVIEW - Analyze output
            print("\n✅ STEP 3: CHECK/REVIEW")
            is_success, check_message = self._check(result)
            
            self.history.append({
                "iteration": self.iteration_count,
                "step": "check",
                "success": is_success,
                "message": check_message
            })
            
            # STEP 4: LOOP or FINISH
            print("\n🔄 STEP 4: DECIDE")
            if is_success:
                print("\n✨ SUCCESS! Workflow completed.")
                return self._success_response(code, result)
            else:
                error_message = check_message
                print(f"⚠️  Error detected: {error_message}")
                print(f"🔁 Looping back to GENERATE with error context...\n")
        
        return self._failure_response(f"Max retries ({self.max_retries}) reached")
    
    def _generate(self, task: str, error_context: str, system_prompt: str) -> Optional[str]:
        """GENERATE STEP: AI creates code"""
        if error_context:
            user_message = f"""Task: {task}

Previous attempt failed with error:
{error_context}

Please fix the code and try again."""
        else:
            user_message = f"Task: {task}"
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ]
        
        print(f"  → Requesting code generation from {self.llm.model}")
        try:
            response = self.llm.invoke(messages)
            code = self._extract_code_from_response(response.content)
            
            if code:
                print(f"  ✓ Code generated ({len(code)} chars)")
                print(f"  Code preview: {code[:100]}...")
                return code
            else:
                print("  ✗ No code block found in response")
                return None
        except Exception as e:
            print(f"  ✗ Generation failed: {str(e)}")
            return None
    
    def _execute(self, code: str) -> ExecutionResult:
        """EXECUTE STEP: Run code in sandbox"""
        print(f"  → Running code in sandbox...")
        result = self.executor.execute(code)
        
        if result.success:
            print(f"  ✓ Code executed successfully")
            print(f"  Output: {result.output[:200] if result.output else '(no output)'}")
        else:
            print(f"  ✗ Code execution failed")
            print(f"  Error: {result.error[:200]}")
        
        return result
    
    def _check(self, result: ExecutionResult) -> tuple[bool, str]:
        """CHECK STEP: Verify execution results"""
        if not result.success:
            return False, f"Execution error: {result.error}"
        
        if result.crashed:
            return False, f"Code crashed: {result.crash_reason}"
        
        if not result.output:
            return False, "Code produced no output"
        
        print(f"  ✓ All checks passed")
        return True, "Execution successful"
    
    def _extract_code_from_response(self, content: str) -> Optional[str]:
        """Extract Python code from markdown code blocks"""
        import re
        
        # Look for Python code blocks
        pattern = r"```(?:python)?\n(.*?)```"
        matches = re.findall(pattern, content, re.DOTALL)
        
        if matches:
            return matches[0].strip()
        
        # If no code block, try to extract Python-like content
        if "def " in content or "import " in content or "=" in content:
            return content
        
        return None
    
    def _success_response(self, code: str, result: ExecutionResult) -> Dict[str, Any]:
        """Format successful response"""
        return {
            "status": "success",
            "iterations": self.iteration_count,
            "code": code,
            "output": result.output,
            "execution_time": result.execution_time,
            "history": self.history
        }
    
    def _failure_response(self, reason: str) -> Dict[str, Any]:
        """Format failure response"""
        return {
            "status": "failure",
            "reason": reason,
            "iterations": self.iteration_count,
            "history": self.history
        }


def print_workflow_report(result: Dict[str, Any]):
    """Pretty print the workflow execution report"""
    print("\n" + "="*70)
    print("📊 WORKFLOW EXECUTION REPORT")
    print("="*70)
    
    print(f"\nStatus: {result['status'].upper()}")
    print(f"Total Iterations: {result['iterations']}")
    
    if result['status'] == 'success':
        print(f"Execution Time: {result['execution_time']:.3f}s")
        print(f"\n📤 OUTPUT:\n{result['output']}")
    else:
        print(f"Reason: {result.get('reason', 'Unknown')}")
    
    print("\n" + "="*70)
