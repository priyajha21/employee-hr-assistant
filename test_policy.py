
from tools.policy_tools import get_hr_policy


result = get_hr_policy("sick_leave")

if result["success"]:

    print(result["data"]["title"])
    print(result["data"]["description"])

    print("\nRules:")

    for rule in result["data"]["rules"]:
        print("-", rule)

else:
    print(result["message"])
