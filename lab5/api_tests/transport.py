from typing import Any

from requests import Response, Session


class HttpClient:
    def __init__(self, base_url: str, timeout: float = 3.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = Session()
        self.session.trust_env = False

    def request(self, method: str, path: str, **kwargs: Any) -> Response:
        return self.session.request(
            method,
            f"{self.base_url}{path}",
            timeout=self.timeout,
            **kwargs,
        )

    def close(self) -> None:
        self.session.close()
