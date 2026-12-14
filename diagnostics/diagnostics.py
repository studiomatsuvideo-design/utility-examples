AUTH_ERROR_CODES = {102, 190, 463, 467}
PERMISSION_ERROR_CODES = {3, 10} | set(range(200, 300))


def mask(text, token):
    if not isinstance(text, str):
        text = str(text)
    return text.replace(token, "***") if token else text


def classify_error(status, err):
    if err["kind"] == "network":
        return "FAIL（通信エラー）"
    code = err.get("code")
    if status == 401 or code in AUTH_ERROR_CODES:
        return "FAIL（認証エラー・認証状態を確認）"
    if status == 403 or code in PERMISSION_ERROR_CODES:
        return "FAIL（権限エラー・権限またはアプリ承認状態を確認）"
    return f"FAIL（HTTP {status}）"
