from django.db import models

CATEGORIES = ["food", "transport", "bills", "other"]


class Expense(models.Model):
    """One confirmed expense, stored as a document in the expenses collection."""

    # Whole cents add up exactly, unlike floating-point dollars.
    amount_cents = models.PositiveIntegerField()
    category = models.CharField(max_length=20, choices=[(c, c) for c in CATEGORIES])
    description = models.CharField(max_length=100, blank=True)
    # One proposal can be saved only once, even if the user clicks Save twice.
    proposal_id = models.CharField(max_length=32, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "expenses"

    def __str__(self):
        return f"${self.amount_cents / 100:.2f} on {self.category}"
