from django.shortcuts import render

from apps.core.permissions import role_required

from .models import Role


@role_required(Role.MANAGEMENT)
def user_list(request):
    # Placeholder. Real user management arrives in milestone v0.3.
    return render(request, "accounts/user_list.html")