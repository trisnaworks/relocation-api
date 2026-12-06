from django.conf import settings
from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=200, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Employee(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="employees")
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    full_name = models.CharField(max_length=200)
    email = models.EmailField()

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class RelocationCase(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_PROGRESS = "in_progress", "In progress"
        VISA_PENDING = "visa_pending", "Visa pending"
        COMPLETED = "completed", "Completed"

    ALLOWED_TRANSITIONS = {
        Status.DRAFT: [Status.IN_PROGRESS],
        Status.IN_PROGRESS: [Status.VISA_PENDING],
        Status.VISA_PENDING: [Status.COMPLETED],
        Status.COMPLETED: [],
    }

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="cases")
    origin_country = models.CharField(max_length=100)
    destination_country = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def transition_to(self, new_status):
        allowed = self.ALLOWED_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValueError(f"Cannot move from '{self.status}' to '{new_status}'.")
        self.status = new_status
        self.save()

    def __str__(self):
        return f"{self.employee} → {self.destination_country}"


class Task(models.Model):
    case = models.ForeignKey(RelocationCase, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=200)
    due_date = models.DateField(null=True, blank=True)
    is_done = models.BooleanField(default=False)

    class Meta:
        ordering = ["due_date", "id"]

    def __str__(self):
        return self.title