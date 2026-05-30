from logic import handle

result = handle(
    "Hi, is the launch still on track for this month?"
)

print(result["label"])
print()
print(result["draft"])