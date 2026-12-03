"""Connect the page to the agent and to MongoDB."""

import logging

from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .agent import run_agent
from .forms import MessageForm, SaveForm, first_error
from .models import Expense

logger = logging.getLogger(__name__)


@require_http_methods(["GET", "POST"])
def index(request):
    """Show the page, and send a submitted message to the agent."""
    if request.method == "GET":
        return render(request, "tracker/index.html", {"form": MessageForm()})

    form = MessageForm(request.POST)
    if not form.is_valid():
        return render(request, "tracker/index.html", {"form": form})

    message = form.cleaned_data["message"]
    try:
        result = run_agent(message)
    except Exception:
        logger.exception("The agent failed")
        error = (
            "The agent couldn't answer. Check that Ollama is running and that "
            "your Atlas connection works. The terminal shows the details."
        )
        return render(
            request, "tracker/index.html", {"form": form, "error": error}
        )
    context = {
        "form": MessageForm(),
        "message": message,
        "reply": result["reply"],
        "proposal": result["proposal"],
    }
    return render(request, "tracker/index.html", context)


@require_POST
def save(request):
    """Check the review card's values again, then store the expense."""
    form = SaveForm(request.POST)
    if not form.is_valid():
        context = {"form": MessageForm(), "error": first_error(form)}
        return render(request, "tracker/index.html", context)

    expense = form.cleaned_data
    try:
        Expense.objects.create(
            amount_cents=int(expense["amount"] * 100),
            category=expense["category"],
            description=expense["description"],
            proposal_id=expense["proposal_id"],
        )
    except IntegrityError:
        pass  # The unique proposal_id means this form was already saved.
    except Exception:
        logger.exception("Saving failed")
        error = "The expense wasn't saved. The terminal shows the details."
        return render(
            request, "tracker/index.html", {"form": MessageForm(), "error": error}
        )
    messages.success(request, "Expense saved.")
    # Redirect, so that reloading the page doesn't send the form again.
    return redirect("tracker:index")
