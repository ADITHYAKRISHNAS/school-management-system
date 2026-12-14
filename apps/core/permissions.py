import logging
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

logger = logging.getLogger(__name__)


def role_required(*allowed_roles):
    """Allow a view only for the listed roles. Deny by default.

    Usage:  @role_required(Role.MANAGEMENT, Role.PRINCIPAL)
    """
    # Compare plain strings, so the check never depends on enum details.
    allowed = {str(role) for role in allowed_roles}

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.role not in allowed:
                logger.warning(
                    "Access denied: user=%s role=%s path=%s",
                    request.user.username,
                    request.user.role or "none",
                    request.path,
                )
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator