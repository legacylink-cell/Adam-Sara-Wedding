#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section
#====================================================================================================

user_problem_statement: "Digital wedding invitation site (clone of engaged.framer.media). RSVPs must persist in MongoDB with a JWT-protected admin login to view them. Also a public guestbook."

backend:
  - task: "RSVP create and admin list"
    implemented: true
    working: true
    file: "backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        -working: "NA"
        -agent: "main"
        -comment: "POST /api/rsvp is public; GET /api/rsvp requires Bearer JWT. Data stored in Mongo 'rsvps' collection."
        -working: true
        -agent: "testing"
        -comment: "✅ ALL TESTS PASSED. POST /api/rsvp: Created RSVPs with attending='yes' and 'no', both returned 200 with id+created_at. Invalid email correctly rejected with 422. GET /api/rsvp: Correctly rejected with 403 when no auth header provided. With valid Bearer token, returned 200 with list of RSVPs sorted newest first. Both created RSVPs found in list. Data persists in MongoDB."
  - task: "Guestbook create and list"
    implemented: true
    working: true
    file: "backend/server.py"
    stuck_count: 0
    priority: "medium"
    needs_retesting: false
    status_history:
        -working: "NA"
        -agent: "main"
        -comment: "POST /api/guestbook and GET /api/guestbook both public. Stored in 'guestbook' collection."
        -working: true
        -agent: "testing"
        -comment: "✅ ALL TESTS PASSED. POST /api/guestbook: Created entry with name and message, returned 200 with id+created_at. GET /api/guestbook: Returned 200 with list including created entry, sorted newest first. Data persists in MongoDB."
  - task: "Admin JWT login"
    implemented: true
    working: true
    file: "backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        -working: "NA"
        -agent: "main"
        -comment: "POST /api/admin/login validates against env creds (admin/lovewins) and returns a 12h JWT. GET /api/rsvp should reject missing/invalid tokens with 401/403."
        -working: true
        -agent: "testing"
        -comment: "✅ ALL TESTS PASSED. POST /api/admin/login: Correct credentials (admin/lovewins) returned 200 with JWT token. Wrong password correctly rejected with 401. JWT token successfully used to authenticate GET /api/rsvp requests."

frontend:
  - task: "Full wedding invitation UI + RSVP/Guestbook/Admin integration"
    implemented: true
    working: "NA"
    file: "frontend/src/pages/WeddingHome.jsx, frontend/src/lib/api.js, frontend/src/pages/Admin.jsx"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        -working: "NA"
        -agent: "main"
        -comment: "Frontend built and visually verified via screenshots. Not yet auto-tested; awaiting user permission."

metadata:
  created_by: "main_agent"
  version: "1.0"
  test_sequence: 1
  run_ui: false

test_plan:
  current_focus: []
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
    -agent: "main"
    -message: "Please test backend endpoints: POST /api/rsvp (public), POST /api/admin/login (admin/lovewins), GET /api/rsvp (needs Bearer token, 401/403 without), POST+GET /api/guestbook. Verify data persists in Mongo and JWT protection works."
    -agent: "testing"
    -message: "All 10 backend tests passed. RSVP create/list (JWT-protected), admin login, guestbook create/list, validation (422 on bad email), and Mongo persistence all working correctly."
    -agent: "testing"
    -message: "✅ BACKEND TESTING COMPLETE - ALL 10 TESTS PASSED. Tested: (1) RSVP creation with attending yes/no - both work correctly with proper response structure. (2) Invalid email validation - correctly returns 422. (3) Admin login with correct/wrong credentials - returns 200 with JWT token / 401 for wrong password. (4) Protected endpoint auth - GET /api/rsvp correctly rejects requests without token (403) and accepts valid Bearer token (200). (5) Guestbook create/list - both work correctly. (6) MongoDB persistence verified - all data persists across operations. All endpoints working as expected. No issues found."