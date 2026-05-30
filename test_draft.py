# test_draft.py

from logic import draft

facts = [
    {
        "title": "Deploy initial beta version",
        "state_name": "Todo"
    },
    {
        "title": "Optimize GitHub sync",
        "state_name": "In Progress"
    }
]

print(
    draft(
        "Hi, is the launch still on track?",
        facts
    )
)