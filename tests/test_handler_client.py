import json

import httpx

import handler_client


def test_connect_timeout_is_short(monkeypatch):
    """ハンドラーの置き場が止まっていても、返事を5分待たせない."""
    timeouts = []

    class FakeClient(httpx.Client):
        def __init__(self, timeout):
            timeouts.append(timeout)
            super().__init__(
                transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"answer": "ok"}))
            )

    monkeypatch.setattr(handler_client.httpx, "Client", FakeClient)
    assert handler_client.call_handler("https://handler", "q", [], "U1", "C1", "1.0") == "ok"
    timeout = httpx.Timeout(timeouts[0])
    assert timeout.connect == 5.0
    assert timeout.read == 300.0


def test_sends_thread_ts(monkeypatch):
    bodies = []

    def respond(request):
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"answer": "ok"})

    client = httpx.Client(transport=httpx.MockTransport(respond))
    monkeypatch.setattr(handler_client.httpx, "Client", lambda timeout: client)
    handler_client.call_handler("https://handler", "q", [], "U1", "C1", "90.0")
    assert bodies[0]["thread_ts"] == "90.0"
