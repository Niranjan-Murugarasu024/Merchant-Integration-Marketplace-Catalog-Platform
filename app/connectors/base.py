from abc import ABC, abstractmethod
import logging
import time
import httpx
from app.core.config import settings
from app.core.exceptions import PermanentIntegrationError, RetryableIntegrationError

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Common HTTP behavior for merchant-specific API adapters."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def _get_json(self, client: httpx.Client, path: str, params: dict) -> dict:
        url = f"{self.base_url}{path}"
        last_error: Exception | None = None
        for attempt in range(settings.http_max_retries + 1):
            try:
                response = client.get(url, params=params)
                if response.status_code == 401 or response.status_code == 403:
                    raise PermanentIntegrationError(
                        f"Authentication rejected by provider (HTTP {response.status_code})."
                    )
                if response.status_code == 429 or response.status_code >= 500:
                    raise RetryableIntegrationError(
                        f"Temporary provider response: HTTP {response.status_code}."
                    )
                response.raise_for_status()
                payload = response.json()
                if not isinstance(payload, dict):
                    raise PermanentIntegrationError("Provider response must be a JSON object.")
                return payload
            except PermanentIntegrationError:
                raise
            except (httpx.TimeoutException, httpx.TransportError, RetryableIntegrationError) as exc:
                last_error = exc
                if attempt >= settings.http_max_retries:
                    break
                delay = settings.http_backoff_seconds * (2 ** attempt)
                logger.warning("Provider request failed; retrying attempt=%s delay=%.2f error=%s", attempt + 1, delay, exc)
                time.sleep(delay)
            except httpx.HTTPStatusError as exc:
                raise PermanentIntegrationError(
                    f"Provider returned non-retryable HTTP status {exc.response.status_code}."
                ) from exc
            except ValueError as exc:
                raise PermanentIntegrationError("Provider returned invalid JSON.") from exc
        raise RetryableIntegrationError(f"Provider request failed after retries: {last_error}")

    @abstractmethod
    def fetch_page(self, client: httpx.Client, page: int, page_size: int) -> tuple[list[dict], int | None]:
        """Return records for a page and the next page number, or None."""
        raise NotImplementedError
