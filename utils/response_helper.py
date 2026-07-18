def success_response(data: dict | list | None, message: str, status_code: int = 200) -> dict:
    return {
        "success": True,
        "message": message,
        "data": data,
        "status_code": status_code
    }

def error_response(message: str, status_code: int = 400) -> dict:
    return {
        "success": False,
        "message": message,
        "status_code": status_code
    }
