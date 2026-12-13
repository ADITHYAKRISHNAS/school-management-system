from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from apps.accounts.models import Role

# One place that says which dashboard each role sees (FR-1.2).
DASHBOARD_TEMPLATES = {
    Role.MANAGEMENT: "core/dashboards/management.html",
    Role.PRINCIPAL: "core/dashboards/principal.html",
    Role.TEACHER: "core/dashboards/teacher.html",
    Role.STAFF: "core/dashboards/staff.html",
    Role.STUDENT: "core/dashboards/student.html",
    Role.PARENT: "core/dashboards/parent.html",
}


@login_required
def dashboard(request):
    template = DASHBOARD_TEMPLATES.get(request.user.role)
    if template is None:
        # Unknown or empty role: deny by default.
        raise PermissionDenied
    return render(request, template)