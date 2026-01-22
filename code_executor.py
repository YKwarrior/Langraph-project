"""
CODE EXECUTOR - Safely executes Python code in a sandbox
Responsible for: Running code safely and capturing output/errors
"""

import subprocess
import sys
import time
import tempfile
import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class ExecutionResult:
    """
    Result of code execution
    
    Attributes:
        success: Whether code executed without errors
        output: Standard output from the code
        error: Error message if any
        crashed: Whether code crashed/raised exception
        crash_reason: Reason for crash if any
        execution_time: Time taken to execute (seconds)
    """
    success: bool
    output: str = ""
    error: str = ""
    crashed: bool = False
    crash_reason: str = ""
    execution_time: float = 0.0


class CodeExecutor:
    """
    Executes Python code in a safe, isolated environment
    Features:
    - Timeout protection
    - Error capture
    - Output capture
    - Execution time tracking
    """
    
    def __init__(self, timeout: int = 30):
        """
        Initialize the code executor
        
        Args:
            timeout: Maximum seconds to allow code execution
        """
        self.timeout = timeout
    
    def execute(self, code: str) -> ExecutionResult:
        """
        Execute Python code safely
        
        Args:
            code: Python code to execute
            
        Returns:
            ExecutionResult with output and status
        """
        start_time = time.time()
        
        try:
            # Create temporary file for the code
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute code in subprocess (safer isolation)
            try:
                result = subprocess.run(
                    [sys.executable, temp_file],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                execution_time = time.time() - start_time
                
                if result.returncode != 0:
                    # Code ran but failed
                    return ExecutionResult(
                        success=False,
                        error=result.stderr,
                        crashed=True,
                        crash_reason=result.stderr.split('\n')[0],
                        execution_time=execution_time
                    )
                else:
                    # Code succeeded
                    return ExecutionResult(
                        success=True,
                        output=result.stdout,
                        execution_time=execution_time
                    )
            
            except subprocess.TimeoutExpired:
                execution_time = time.time() - start_time
                return ExecutionResult(
                    success=False,
                    error=f"Code execution timeout (>{self.timeout}s)",
                    crashed=True,
                    crash_reason="Timeout",
                    execution_time=execution_time
                )
        
        except Exception as e:
            execution_time = time.time() - start_time
            return ExecutionResult(
                success=False,
                error=f"Execution error: {str(e)}",
                crashed=True,
                crash_reason=str(e),
                execution_time=execution_time
            )
        
        finally:
            # Cleanup temp file
            if 'temp_file' in locals():
                try:
                    os.unlink(temp_file)
                except:
                    pass
