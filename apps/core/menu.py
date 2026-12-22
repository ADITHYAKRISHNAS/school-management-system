from typing import NamedTuple

from apps.accounts.models import Role


class MenuItem(NamedTuple):
    label: str
    url_name: str
    roles: tuple


ALL_ROLES = tuple(Role.values)

# The single source of truth for the sidebar. Each feature adds its links here.
MENU_ITEMS = [
    MenuItem("Dashboard", "core:dashboard", ALL_ROLES),
    MenuItem("Users", "accounts:user_list", (Role.MANAGEMENT,)),
]