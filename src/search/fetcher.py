"""Web fetching: retrieve chord page content from a URL."""

from __future__ import annotations

import requests


class FetchError(Exception):
    """Raised when fetching a URL fails."""


def fetch_page(url: str, timeout: int = 10) -> str:
    """Fetch HTML content from a URL.

    Args:
        url: The URL to fetch (user-provided).
        timeout: Request timeout in seconds.

    Returns:
        Raw HTML string.

    Raises:
        FetchError: On network errors, timeouts, or non-200 responses.
    """
    headers = {
        "User-Agent": "PianoVoicingApp/1.0 (educational music tool)",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except requests.exceptions.Timeout:
        raise FetchError(f"Request timed out after {timeout}s: {url}")
    except requests.exceptions.ConnectionError:
        raise FetchError(f"Could not connect to: {url}")
    except requests.exceptions.HTTPError as e:
        raise FetchError(f"HTTP error {e.response.status_code}: {url}")
    except requests.exceptions.RequestException as e:
        raise FetchError(f"Fetch failed: {e}")
