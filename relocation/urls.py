from rest_framework.routers import DefaultRouter

from .views import CompanyViewSet, EmployeeViewSet, RelocationCaseViewSet, TaskViewSet

router = DefaultRouter()
router.register("companies", CompanyViewSet)
router.register("employees", EmployeeViewSet)
router.register("cases", RelocationCaseViewSet, basename="case")
router.register("tasks", TaskViewSet, basename="task")

urlpatterns = router.urls