from urllib import request as urllib_request


class UrllibHttpDispatcher:
    def __init__(self, timeout_seconds: float = 5.0) -> None:
        self._timeout = timeout_seconds

    def post(self, url: str, body: bytes, headers: dict[str, str]) -> int:
        req = urllib_request.Request(url=url, data=body, headers=headers, method="POST")
        with urllib_request.urlopen(req, timeout=self._timeout) as resp:
            return int(resp.status)
