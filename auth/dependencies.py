from fastapi import Request
from auth.google_oauth import is_local_dev_request
from auth.service import get_current_user_optional


def get_current_user(request: Request):
    return get_current_user_optional(request)


def current_user_dep(request: Request):
    return get_current_user_optional(request)


__all__ = [
    "get_current_user_optional",
    "get_current_user",
    "current_user_dep",
    "is_local_dev_request",
]
