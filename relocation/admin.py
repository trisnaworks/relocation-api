from django.contrib import admin

from .models import Company, Employee, RelocationCase, Task

admin.site.register([Company, Employee, RelocationCase, Task])
