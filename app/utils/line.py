import requests

LINE_PROFILE_URL = "https://api.line.me/v2/profile"

def get_line_profile(access_token: str) -> dict | None:
    headers = {"Authorization": f"Bearer {access_token}"}

    try:
        response = requests.get(LINE_PROFILE_URL, headers=headers, timeout=5)
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
            return None