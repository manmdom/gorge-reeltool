"""Small JSON HTTP helper with bounded retry for transient failures."""
import time

import requests


class APIError(RuntimeError):
    pass


def get_json(url, *, headers=None, params=None, timeout=25, retries=3, session=None):
    client = session or requests
    last = None
    for attempt in range(retries):
        try:
            response = client.get(url, headers=headers, params=params, timeout=timeout)
        except requests.RequestException as exc:
            last = exc
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
                continue
            break
        status = response.status_code
        if status == 429 or status >= 500:
            last = APIError(f"HTTP {status} from {url}")
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
                continue
            break
        if status >= 400:
            last = APIError(f"HTTP {status} from {url}")
            break
        try:
            return response.json()
        except ValueError as exc:
            last = exc
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
                continue
            break
    raise APIError(str(last))
