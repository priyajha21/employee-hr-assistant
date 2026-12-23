
def create_conversation_state():
    """Create a fresh conversation state for an employee."""

    return {
        "active_flow": None,
        "collected_data": {},
        "messages": []
    }


def start_flow(conversation_state, flow_name):
    """Start a new conversation flow."""

    conversation_state["active_flow"] = flow_name
    conversation_state["collected_data"] = {}


def end_flow(conversation_state):
    """Clear the active conversation flow."""

    conversation_state["active_flow"] = None
    conversation_state["collected_data"] = {}


def add_message(conversation_state, role, content):
    """Store a message in conversation history."""

    conversation_state["messages"].append({
        "role": role,
        "content": content
    })
