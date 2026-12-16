from apps.accounts.models import User

PASSWORD = "Str0ng-Test-Pass!"


def make_user(role, username=None, **extra):
    """Create a user with the given role for use in tests."""
    username = username or f"test_{role}"
    return User.objects.create_user(
        username=username, password=PASSWORD, role=role, **extra
    )