"""
MAIN ENTRY POINT - Uses the Happy Path Workflow
Responsible for: User interaction and workflow orchestration
"""

from workflow_engine import WorkflowEngine, print_workflow_report
import json

def main():
    """Main function demonstrating the Happy Path workflow"""
    
    print("\n" + "🤖 HAPPY PATH WORKFLOW SYSTEM".center(70))
    print("="*70)
    print("""
This system implements the Happy Path workflow:
    1. GENERATE: AI writes code based on your task
    2. EXECUTE: Code runs safely in a sandbox
    3. CHECK: System verifies output correctness
    4. LOOP/FINISH: Success → Done, Failure → Loop with error feedback
    """)
    
    # Initialize the workflow engine
    engine = WorkflowEngine(max_retries=3, model="gemini-2.5-flash")
    
    # Example tasks to demonstrate the workflow
    tasks = [
        "Write a Python program that calculates the sum of first 9 numbers and prints it",
        "Create a program that finds the largest number in the list [45, 23, 99, 12, 67]",
        "Write a program that checks if a number is prime: 29",
    ]
    
    # Run workflow for each task
    for i, task in enumerate(tasks, 1):
        print(f"\n\n{'#'*70}")
        print(f"TASK {i}/{len(tasks)}")
        print(f"{'#'*70}")
        print(f"Task: {task}\n")
        
        # Run the workflow
        result = engine.run(task)
        
        # Print the report
        print_workflow_report(result)
        
        # Reset iteration counter for next task
        engine.iteration_count = 0
        engine.history = []
        
        # Ask user if they want to continue
        if i < len(tasks):
            try:
                proceed = input("\nContinue to next task? (y/n): ").strip().lower()
                if proceed != 'y':
                    break
            except (EOFError, KeyboardInterrupt):
                print("\nWorkflow interrupted by user.")
                break
    
    print("\n" + "="*70)
    print("Workflow system demonstration completed!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
