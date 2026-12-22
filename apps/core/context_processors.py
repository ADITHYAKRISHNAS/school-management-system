from django.urls import reverse

from .menu import MENU_ITEMS


def menu(request):
    """Give every template the sidebar links this user may see."""
    user = request.user
    if not user.is_authenticated:
        return {}

    items = []
    for item in MENU_ITEMS:
        if user.role not in item.roles:
            continue
        url = reverse(item.url_name)
        # The dashboard lives at "/", which every address starts with,
        # so it must match exactly. Other links match by prefix.
        active = request.path == url if url == "/" else request.path.startswith(url)
        items.append({"label": item.label, "url": url, "active": active})
    return {"menu_items": items}