from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin


class UsersPermissionMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Require the relevant Django Users permission for CRM screens."""

    raise_exception = True
