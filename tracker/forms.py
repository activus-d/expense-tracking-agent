"""Forms that check every value before it reaches the review card or MongoDB."""

from decimal import Decimal

from django import forms

from .models import CATEGORIES

AMOUNT_ERRORS = {
    "required": "I need an amount as a number, such as 12.50.",
    "invalid": "I need an amount as a number, such as 12.50.",
    "min_value": "The amount must be more than zero.",
    "max_value": "The amount is too large.",
    "max_digits": "The amount is too large.",
    "max_whole_digits": "The amount is too large.",
    "max_decimal_places": "Use no more than two decimal places.",
}
CATEGORY_ERRORS = {
    "required": f"Choose a category: {', '.join(CATEGORIES)}.",
    "invalid_choice": f"Choose a category: {', '.join(CATEGORIES)}.",
}


class MessageForm(forms.Form):
    """The message box on the page."""

    message = forms.CharField(
        max_length=300,
        widget=forms.TextInput(attrs={"aria-describedby": "message-help"}),
        error_messages={
            "required": "Type a message first.",
            "max_length": "Keep your message under 300 characters.",
        },
    )


class ExpenseForm(forms.Form):
    """Checks an expense, whether the model or the browser supplied it."""

    amount = forms.DecimalField(
        min_value=Decimal("0.01"),
        max_value=Decimal("100000"),
        max_digits=8,
        decimal_places=2,
        error_messages=AMOUNT_ERRORS,
    )
    category = forms.ChoiceField(
        choices=[(c, c) for c in CATEGORIES], error_messages=CATEGORY_ERRORS
    )
    description = forms.CharField(required=False)

    def clean_description(self):
        # Keep a long description instead of rejecting the expense.
        return self.cleaned_data["description"][:100]


class SaveForm(ExpenseForm):
    """The review card's hidden fields, sent back when the user clicks Save."""

    proposal_id = forms.RegexField(
        regex=r"^[0-9a-f]{32}$",
        error_messages={
            "required": "This form is out of date. Send your message again.",
            "invalid": "This form is out of date. Send your message again.",
        },
    )


def first_error(form):
    """Return the first error message of an invalid form."""
    return next(iter(form.errors.values()))[0]
