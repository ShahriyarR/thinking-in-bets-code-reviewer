def require_app_token(request) -> bool:
    return request.headers.get("X-App-Token") is not None
