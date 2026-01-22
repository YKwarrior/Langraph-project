#!/bin/bash
# API Testing Script - Happy Path Workflow System
# Usage: bash api_tests.sh

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

API_URL="http://localhost:8000"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Happy Path Workflow API - Testing Script               ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}\n"

# 1. Health Check
echo -e "${YELLOW}[1] Health Check${NC}"
echo "GET /health"
curl -s -X GET "${API_URL}/health" | jq .
echo -e "\n${GREEN}✅ Server is healthy${NC}\n"

# 2. Execute Workflow - Factorial
echo -e "${YELLOW}[2] Execute Workflow - Factorial Calculation${NC}"
echo "POST /workflow/execute"
RESPONSE=$(curl -s -X POST "${API_URL}/workflow/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Write a Python program that calculates the factorial of 7",
    "max_retries": 3,
    "model": "gemini-2.5-flash"
  }')

echo "$RESPONSE" | jq .
WORKFLOW_ID=$(echo "$RESPONSE" | jq -r '.workflow_id')
echo -e "\n${GREEN}✅ Workflow created with ID: $WORKFLOW_ID${NC}\n"

# 3. Get Workflow Result
echo -e "${YELLOW}[3] Get Workflow Result${NC}"
echo "GET /workflow/{workflow_id}"
curl -s -X GET "${API_URL}/workflow/${WORKFLOW_ID}" | jq .
echo -e "\n${GREEN}✅ Retrieved workflow result${NC}\n"

# 4. Execute Another Workflow - Prime Check
echo -e "${YELLOW}[4] Execute Workflow - Prime Number Check${NC}"
echo "POST /workflow/execute"
RESPONSE2=$(curl -s -X POST "${API_URL}/workflow/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Write a Python program that checks if 29 is a prime number",
    "max_retries": 2
  }')

echo "$RESPONSE2" | jq .
WORKFLOW_ID2=$(echo "$RESPONSE2" | jq -r '.workflow_id')
echo -e "\n${GREEN}✅ Second workflow created with ID: $WORKFLOW_ID2${NC}\n"

# 5. List All Workflows
echo -e "${YELLOW}[5] List All Workflows${NC}"
echo "GET /workflows"
curl -s -X GET "${API_URL}/workflows" | jq .
echo -e "\n${GREEN}✅ Listed all workflows${NC}\n"

# 6. Test with String Operations
echo -e "${YELLOW}[6] Execute Workflow - String Operations${NC}"
echo "POST /workflow/execute"
RESPONSE3=$(curl -s -X POST "${API_URL}/workflow/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Write Python code that reverses a string \"hello world\" and prints it",
    "max_retries": 3
  }')

echo "$RESPONSE3" | jq .
echo -e "\n${GREEN}✅ String operation workflow executed${NC}\n"

# 7. Test with List Operations
echo -e "${YELLOW}[7] Execute Workflow - List Operations${NC}"
echo "POST /workflow/execute"
RESPONSE4=$(curl -s -X POST "${API_URL}/workflow/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Write Python code that sorts a list [5, 2, 8, 1, 9] in ascending order and prints it",
    "max_retries": 3
  }')

echo "$RESPONSE4" | jq .
echo -e "\n${GREEN}✅ List operation workflow executed${NC}\n"

# 8. Final Statistics
echo -e "${YELLOW}[8] Final Statistics${NC}"
WORKFLOWS=$(curl -s -X GET "${API_URL}/workflows")
COUNT=$(echo "$WORKFLOWS" | jq 'length')
SUCCESS=$(echo "$WORKFLOWS" | jq '[.[] | select(.status == "success")] | length')
FAILED=$(echo "$WORKFLOWS" | jq '[.[] | select(.status == "failure")] | length')

echo -e "${GREEN}Total Workflows: $COUNT${NC}"
echo -e "${GREEN}Successful: $SUCCESS${NC}"
echo -e "${GREEN}Failed: $FAILED${NC}\n"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Testing Complete! ✨                                    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}\n"

echo "Next: Visit http://localhost:8000/docs for interactive API documentation"
