"""Explicit operator-selected loopback Ollama adapter; no web or cloud endpoints."""
import http.client
import json
import re
from provider_router import ProviderReply

MODEL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}\Z")
MAX_RESPONSE_BYTES = 65536


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate response key")
        out[key] = value
    return out


class LocalOllama:
    interface_version = 1

    def __init__(self, model: str, *, port=11434, timeout=45):
        if not isinstance(model, str) or not MODEL_NAME.fullmatch(model) or "cloud" in model.lower() or "://" in model:
            raise ValueError("choose a locally installed non-cloud model name")
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("invalid local port")
        if type(timeout) is not int or not 1 <= timeout <= 120:
            raise ValueError("invalid socket timeout")
        self._model = model
        self._port = port
        self._timeout = timeout
        self.provider_id = "ollama-loopback:" + model

    def propose(self, request: str, max_units: int) -> ProviderReply:
        if type(max_units) is not int or not 1 <= max_units <= 8192:
            raise ValueError("invalid token request")
        if not isinstance(request, str) or len(request.encode("utf-8")) > 48 * 1024:
            raise ValueError("request exceeds bound")
        # Direct HTTPConnection, not environment proxies; no redirects are followed.
        # The daemon itself must be trusted and configured by the operator without
        # cloud access. Loopback alone does not prove the model is local.
        conn = http.client.HTTPConnection("127.0.0.1", self._port, timeout=self._timeout)
        try:
            body = json.dumps({"model": self._model, "prompt": request, "stream": False,
                               "options": {"num_predict": max_units}, "keep_alive": 0})
            conn.request("POST", "/api/generate", body=body.encode(),
                         headers={"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError("local provider returned non-200")
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise ValueError("local response exceeds size bound")
            data = json.loads(raw, object_pairs_hook=_unique)
            if (not isinstance(data, dict) or data.get("done") is not True or data.get("done_reason") != "stop"
                    or data.get("model") != self._model or "error" in data
                    or not isinstance(data.get("response"), str)
                    or type(data.get("eval_count")) is not int
                    or data["eval_count"] > max_units):
                raise ValueError("invalid, incomplete or over-budget response")
            return ProviderReply(data["response"], self.provider_id, data["eval_count"])
        except http.client.HTTPException as exc:
            raise RuntimeError("local HTTP protocol failure") from exc
        finally:
            conn.close()
