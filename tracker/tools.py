"""The agent's tools. The model can ask the app to run either one."""

import uuid

from django.db.models import Sum

from .forms import ExpenseForm, first_error
from .models import CATEGORIES, Expense


def prepare_expense(amount=None, category=None, description=""):
    """Build a proposal for the user to review. This saves nothing."""
    form = ExpenseForm(
        {"amount": amount, "category": category, "description": description}
    )
    if not form.is_valid():
        raise ValueError(first_error(form))
    expense = form.cleaned_data
    return {
        "amount": f"{expense['amount']:.2f}",
        "category": expense["category"],
        "description": expense["description"],
        "proposal_id": uuid.uuid4().hex,
    }


def get_spending_total(category=None):
    """Return the total of the saved expenses as a sentence for the page."""
    category = str(category or "").strip().lower()
    expenses = Expense.objects.all()
    if category in ("", "all", "null", "none", "total"):
        label = "in all categories"
    elif category in CATEGORIES:
        expenses = expenses.filter(category=category)
        label = f"on {category}"
    else:
        return f"Unknown category. The categories are: {', '.join(CATEGORIES)}."
    # MongoDB adds up the amounts. An empty result has no total, so use 0.
    cents = expenses.aggregate(total=Sum("amount_cents"))["total"] or 0
    return f"Total saved spending {label}: ${cents / 100:,.2f}."
