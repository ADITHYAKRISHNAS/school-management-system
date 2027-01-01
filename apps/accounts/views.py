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

from django.db import transaction
from django.http import Http404

from .forms import PROFILE_FORMS, AccountForm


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


@role_required(Role.MANAGEMENT)
def user_create_choose(request):
    """Step 1: pick the role of the new account."""
    return render(request, "accounts/user_create_choose.html", {"roles": Role.choices})


@role_required(Role.MANAGEMENT)
def user_create(request, role):
    """Step 2: create an account and the profile that matches its role."""
    if role not in Role.values:
        raise Http404
    role_label = Role(role).label
    profile_form_class = PROFILE_FORMS.get(role)  # None for Management/Principal

    if request.method == "POST":
        account_form = AccountForm(request.POST)
        profile_form = profile_form_class(request.POST) if profile_form_class else None

        # Check BOTH forms so every error shows at once.
        valid = account_form.is_valid()
        if profile_form is not None:
            valid = profile_form.is_valid() and valid

        if valid:
            with transaction.atomic():  # all saved, or none
                user = account_form.save(commit=False)
                user.role = role  # from the address, never from the form
                user.set_password(account_form.cleaned_data["password1"])
                user.save()
                if profile_form is not None:
                    profile = profile_form.save(commit=False)
                    profile.user = user
                    profile.save()
                AuditLog.objects.create(
                    actor=request.user,
                    action="user.create",
                    model_name="User",
                    object_id=str(user.pk),
                    details={"username": user.username, "role": role},
                )
            messages.success(request, f"Created {role_label.lower()} account for {user.username}.")
            return redirect("accounts:user_list")
    else:
        account_form = AccountForm()
        profile_form = profile_form_class() if profile_form_class else None

    return render(request, "accounts/user_create.html", {
        "account_form": account_form,
        "profile_form": profile_form,
        "role_label": role_label,
    })