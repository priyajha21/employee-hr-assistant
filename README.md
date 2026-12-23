
# Employee HR Assistant

An AI-inspired Employee HR Assistant built with Python, Streamlit, SQLite and the Model Context Protocol (MCP). The application helps employees interact with common HR operations through a conversational interface.

## Features

- **Employee Information:** Retrieve employee profile details.
- **Leave Balance:** Check casual and sick leave balances.
- **HR Policies:** Retrieve casual, sick and maternity leave policy information.
- **Leave Application:** Apply for leave through a conversational workflow that collects and validates required information.
- **Leave Request History:** View previously submitted leave requests.
- **Leave Cancellation:** Cancel pending leave requests.
- **Conversation Management:** Maintain active conversational flows, handle missing information, and restart or cancel unfinished operations.

## Architecture

```text
                Streamlit UI
                    |
                    v
                 Agent
          (Intent Recognition
          and Flow Management)
                    |
                    v
                MCP Client
                    |
              MCP Protocol
                    |
                    v
                MCP Server
                    |
          ---------------------
          |         |         |
       Employee   Leave     Policy
        Tools     Tools      Tools
          |         |         |
          ---------------------
                    |
                    v
                 Database
                  SQLite
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Conversational user interface |
| MCP | Communication between agent and HR tools |
| SQLite | Persistent data storage |
| Pytest | Automated testing |
| JSON | HR policy seed data |

## Project Structure

```text
employee-hr-assistant/
├── app.py
├── agent.py
├── conversation_manager.py
├── database.py
├── main.py
├── mcp_client.py
├── mcp_server.py
├── schema.sql
├── init_db.py
├── seed_data.py
├── hr_policies.json
├── requirements.txt
├── tools/
│   ├── employee_tools.py
│   ├── leave_tools.py
│   └── policy_tools.py
└── tests/
    ├── test_agent.py
    ├── test_agent_routing.py
    ├── test_leave_tools.py
    ├── test_mcp_client.py
    └── test_mcp_server.py
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd employee-hr-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**macOS/Linux**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize the database

```bash
python init_db.py
python seed_data.py
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## Sample Employee Accounts

The project includes sample employee records for demonstration.

| Employee ID | Name | Department |
|---|---|---|
| EMP101 | Alex | Engineering |
| EMP102 | Sarah | HR |
| EMP103 | John | Finance |

Use one of these employee IDs to explore the application.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The project currently has 42 passing automated tests.

## Current Limitations

This is a learning and portfolio project, not a production HR system.

- Employee ID login is simulated and is not secure authentication.
- HR policies and employee records are demonstration data.
- Leave requests do not implement a complete manager approval workflow.
- Leave balances are not automatically deducted when requests are submitted.
- Conversation state is maintained in memory and does not survive application restarts.
- SQLite is used for local demonstration rather than a production multi-user deployment.

## Learning Objectives

This project demonstrates practical implementation of:

- Modular Python application design.
- Intent recognition and conversational state management.
- MCP client-server communication.
- Tool-based agent workflows.
- Database integration using SQLite.
- Input validation and error handling.
- Automated testing with Pytest.

---

**Built as a hands-on project to explore conversational agents, MCP and practical Python application development.**
