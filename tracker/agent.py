"""Ask the model which tool to use, then run it. Python writes the results."""

from ollama import chat

from .models import CATEGORIES
from .tools import get_spending_total, prepare_expense

MODEL = "qwen3:4b-instruct"

SYSTEM_PROMPT = """You are an expense tracking assistant. Amounts are in US dollars.
- When the user says they spent or paid an amount, call prepare_expense.
- Only record money the user has already paid. "Might spend" and
  "will pay" are plans. Don't record plans or money that someone else
  paid.
- When the user asks how much they spent, call get_spending_total.
- If the user gives no amount, ask for it. Never guess an amount.
- You can't save expenses yourself.
- You can't edit or delete expenses. If asked, say this app can't do that.
- You can't see or list single expenses, so never say that none are saved.
- If a message only names a category, call get_spending_total.
- You can only total all saved expenses or one category. You can't filter by date.
- Answer in one or two short sentences."""

CATEGORY = {"type": "string", "enum": CATEGORIES}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "prepare_expense",
            "description": "Prepare one expense for the user to review. It saves nothing.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number", "description": "The amount the user stated"},
                    "category": CATEGORY,
                    "description": {"type": "string", "description": "A few words"},
                },
                "required": ["amount", "category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_spending_total",
            "description": "Total the saved expenses. Omit category for everything.",
            "parameters": {"type": "object", "properties": {"category": CATEGORY}},
        },
    },
]


def answer(reply, proposal=None):
    return {"reply": reply, "proposal": proposal}


def run_agent(message):
    """Answer one message. The agent doesn't remember earlier messages."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    response = chat(model=MODEL, messages=messages, tools=TOOLS, options={"temperature": 0})
    reply = response.message
    if not reply.tool_calls:
        return answer(reply.content or "I'm not sure how to help with that.")

    proposals = [c for c in reply.tool_calls if c.function.name == "prepare_expense"]
    if len(proposals) > 1:
        return answer("Please send one expense at a time.")
    if proposals:
        try:
            proposal = prepare_expense(**proposals[0].function.arguments)
        except ValueError as error:
            return answer(str(error))
        except TypeError:
            # The model sent an argument that the function doesn't take.
            return answer("I couldn't read that expense. Please send it again.")
        # Fixed text, so the model can't claim that the expense is saved.
        return answer("Check the details, then click Save. Nothing is saved yet.", proposal)

    # Show the database results as they are, so the model can't change a figure or a label.
    totals = [
        get_spending_total(c.function.arguments.get("category"))
        for c in reply.tool_calls
        if c.function.name == "get_spending_total"
    ]
    return answer(" ".join(totals) or "I couldn't finish that. Try a simpler message.")
