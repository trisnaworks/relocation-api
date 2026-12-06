from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Company, Employee, RelocationCase, Task
from .permissions import IsAdminOrReadOnly
from .serializers import (
    CompanySerializer,
    EmployeeSerializer,
    RelocationCaseSerializer,
    TaskSerializer,
)


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAdminUser]
    search_fields = ["name"]


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related("company")
    serializer_class = EmployeeSerializer
    permission_classes = [IsAdminUser]
    filterset_fields = ["company"]
    search_fields = ["full_name", "email"]


class RelocationCaseViewSet(viewsets.ModelViewSet):
    serializer_class = RelocationCaseSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["status", "destination_country"]
    search_fields = ["employee__full_name", "origin_country", "destination_country"]

    def get_queryset(self):
        queryset = RelocationCase.objects.select_related("employee")
        user = self.request.user
        if user.is_staff:
            return queryset
        return queryset.filter(employee__user=user)

    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        case = self.get_object()
        new_status = request.data.get("status")
        try:
            case.transition_to(new_status)
        except ValueError as error:
            return Response({"detail": str(error)}, status=400)
        return Response(self.get_serializer(case).data)

    @action(detail=True, methods=["get", "post"])
    def tasks(self, request, pk=None):
        case = self.get_object()
        if request.method == "POST":
            serializer = TaskSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(case=case)
            return Response(serializer.data, status=201)
        return Response(TaskSerializer(case.tasks.all(), many=True).data)


class TaskViewSet(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = TaskSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = Task.objects.select_related("case")
        user = self.request.user
        if user.is_staff:
            return queryset
        return queryset.filter(case__employee__user=user)