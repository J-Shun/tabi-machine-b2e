import requests

LINE_VERIFY_URL = "https://api.line.me/v2/profile"

def verify_line_access_token(access_token: str) -> dict | None:
    headers = {"Authorization": f"Bearer {access_token}"}

    try:
        response = requests.get("https://api.line.me/v2/profile", headers=headers, timeout=5)
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
            return None