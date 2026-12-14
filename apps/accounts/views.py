from django.conf import settings
from django.contrib import messages
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.views import PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from apps.core.models import AuditLog
from apps.core.permissions import role_required

from .models import Role, User


class SMSPasswordChangeView(SuccessMessageMixin, PasswordChangeView):
    """Any signed-in user changes their own password (FR-1.5)."""

    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("core:dashboard")
    success_message = "Your password was changed."


@role_required(Role.MANAGEMENT)
def user_list(request):
    # Simple list for now. Search and filters arrive in milestone v0.3.
    users = User.objects.order_by("username")
    page = Paginator(users, settings.PAGE_SIZE).get_page(request.GET.get("page"))
    return render(request, "accounts/user_list.html", {"page": page})


@role_required(Role.MANAGEMENT)
def reset_password(request, user_id):
    """Management sets a temporary password for any user (FR-1.6)."""
    target = get_object_or_404(User, pk=user_id)

    if request.method == "POST":
        form = SetPasswordForm(target, request.POST)
        if form.is_valid():
            form.save()
            AuditLog.objects.create(
                actor=request.user,
                action="user.password_reset",
                model_name="User",
                object_id=str(target.pk),
                details={"username": target.username},
            )
            messages.success(request, f"Password reset for {target.username}.")
            return redirect("accounts:user_list")
    else:
        form = SetPasswordForm(target)

    return render(request, "accounts/reset_password.html", {"form": form, "target": target})

