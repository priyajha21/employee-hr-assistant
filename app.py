
import streamlit as st
import asyncio

from mcp_client import call_hr_tool
from agent import run_agent
from conversation_manager import create_conversation_state


# --------------------------------------------------
# Display assistant responses
# --------------------------------------------------

def display_response(response):

    if isinstance(response, dict):

        if not response.get("success"):
            st.error(response.get("message", "Something went wrong."))
            return

        message = response.get("message")
        data = response.get("data")

        if message:
            st.success(message)

        # Leave request history
        if isinstance(data, list):

            if not data:
                st.info("You have no leave requests.")
                return

            for request in data:
                with st.container(border=True):
                    st.write(f"**Request ID:** {request['request_id']}")
                    st.write(
                        f"**Leave Type:** {request['leave_type'].title()}"
                    )
                    st.write(
                        f"**Dates:** {request['start_date']} to "
                        f"{request['end_date']}"
                    )
                    st.write(f"**Total Days:** {request['total_days']}")
                    st.write(f"**Reason:** {request['reason']}")
                    st.write(f"**Status:** {request['status']}")

        # Dictionary response
        elif isinstance(data, dict):

            if "title" in data and "rules" in data:
                st.subheader(data["title"])
                st.write(data["description"])
                st.write("**Policy Rules**")

                for rule in data["rules"]:
                    st.markdown(f"- {rule}")

            else:
                for key, value in data.items():
                    st.write(
                        f"**{key.replace('_', ' ').title()}:** {value}"
                    )

        elif data is not None:
            st.write(data)

    elif isinstance(response, list):

        for item in response:
            st.write(item)

    else:
        st.write(response)


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Employee HR Assistant",
    page_icon="🏢"
)

st.title("🏢 Employee HR Assistant")
st.write("Your personal HR support assistant.")


# --------------------------------------------------
# Initialise session state
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "employee_id" not in st.session_state:
    st.session_state.employee_id = None

if "conversation_state" not in st.session_state:
    st.session_state.conversation_state = create_conversation_state()


# --------------------------------------------------
# Employee login
# --------------------------------------------------

if not st.session_state.employee_id:

    with st.form("employee_login"):

        entered_employee_id = st.text_input(
            "Enter your Employee ID"
        )

        login_button = st.form_submit_button("Login")

        if login_button:

            entered_employee_id = entered_employee_id.strip()

            if not entered_employee_id:
                st.error("Please enter your Employee ID.")

            else:
                result = asyncio.run(
                    call_hr_tool(
                        "employee_information",
                        {"employee_id": entered_employee_id}
                    )
                )

                if result.get("success"):

                    st.session_state.employee_id = entered_employee_id
                    st.session_state.messages = []
                    st.session_state.conversation_state = (
                        create_conversation_state()
                    )

                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error("Invalid Employee ID. Please try again.")


# --------------------------------------------------
# Logged-in employee interface
# --------------------------------------------------

employee_id = st.session_state.employee_id

if employee_id:

    st.sidebar.write(f"Logged in as: **{employee_id}**")

    if st.sidebar.button("Logout"):

        st.session_state.employee_id = None
        st.session_state.messages = []
        st.session_state.conversation_state = create_conversation_state()

        st.rerun()


    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            if message["role"] == "assistant":
                display_response(message["content"])

            else:
                st.write(message["content"])


    # Chat input
    user_message = st.chat_input("How can I help you today?")

    if user_message:

        # Save user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_message
        })

        with st.chat_message("user"):
            st.write(user_message)

        # Generate assistant response
        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:
                    result = asyncio.run(
                        run_agent(
                            user_message,
                            employee_id,
                            st.session_state.conversation_state
                        )
                    )

                except Exception as error:
                    st.error("Something went wrong. Please try again.")
                    st.exception(error)

                    result = {
                        "success": False,
                        "message": "An unexpected error occurred."
                    }

                if result is None:
                    result = {
                        "success": False,
                        "message": "Something went wrong. Please try again."
                    }

                display_response(result)

        # Save assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": result
        })


else:
    st.info("Please enter your Employee ID to start chatting.")
