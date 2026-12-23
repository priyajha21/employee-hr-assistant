
import asyncio
from agent import run_agent


async def main():

    print("================================")
    print("     EMPLOYEE HR ASSISTANT")
    print("================================")

    employee_id = input("Enter Employee ID: ")

    print("\nWelcome! How can I help you today?")

    while True:

        user_message = input("\nYou: ")

        if user_message.lower() in ["exit", "quit"]:
            print("HR Assistant: Goodbye!")
            break

        result = await run_agent(
            user_message,
            employee_id
        )
        if result is None:
            print("\nHR Assistant: Something went wrong. Please try again.")
            continue

        print("\nHR Assistant:")

        if result.get("success"):

            data = result.get("data")

            if isinstance(data, dict):

                for key, value in data.items():
                    print(f"{key}: {value}")

            elif data is not None:
                print(data)

            else:
                print(result.get("message", "Request completed"))

        else:
            print(result.get("message", "Something went wrong"))


if __name__ == "__main__":
    asyncio.run(main())
