from django.shortcuts import render

from apps.accounts.models import Role

from .permissions import role_required

# One place that says which dashboard each role sees (FR-1.2).
DASHBOARD_TEMPLATES = {
    Role.MANAGEMENT: "core/dashboards/management.html",
    Role.PRINCIPAL: "core/dashboards/principal.html",
    Role.TEACHER: "core/dashboards/teacher.html",
    Role.STAFF: "core/dashboards/staff.html",
    Role.STUDENT: "core/dashboards/student.html",
    Role.PARENT: "core/dashboards/parent.html",
}


@role_required(*DASHBOARD_TEMPLATES)
def dashboard(request):
    return render(request, DASHBOARD_TEMPLATES[request.user.role])