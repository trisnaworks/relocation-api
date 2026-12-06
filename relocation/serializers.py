from rest_framework import serializers

from .models import Company, Employee, RelocationCase, Task


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name", "created_at"]


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["id", "company", "user", "full_name", "email"]


class RelocationCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = RelocationCase
        fields = [
            "id", "employee", "origin_country", "destination_country",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = ["status"]


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["id", "case", "title", "due_date", "is_done"]
        read_only_fields = ["case"]