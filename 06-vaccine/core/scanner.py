from core.requester import Requester
from core.storage import Storage
from core.payloads import (
    ENGINE_SIGNATURES,
    ERROR_PAYLOADS,
    BOOLEAN_PAYLOADS
)
import re

SUPPORTED_ENGINES = list(ENGINE_SIGNATURES.keys())


def detect_engine(body):
    for engine, patterns in ENGINE_SIGNATURES.items():
        for pattern in patterns:
            if re.search(pattern, body, re.IGNORECASE):
                return engine
    return None


class Scanner:
    def __init__(self, config):
        self.config = config
        self.requester = Requester(headers=config.headers)
        self.storage = Storage(config.archive_path)
        self.findings = []

    def run(self):
        print(f"\n[*] Target : {self.config.url} ({self.config.method})")
        print(f"[*] Params : {[p['key'] for p in self.config.params]}\n")

        print(f"[*] Engines to test: {SUPPORTED_ENGINES}\n")

        baseline = {p["key"]: p["value"] for p in self.config.params}
        for param in self.config.params:
            self._test_param(param, baseline)

        if self.findings:
            self.storage.save(self.findings)
            print(f"[+] Results saved to: '{self.config.archive_path}'")
        else:
            print("[-] No SQL injection vulnerabilities detected.")

    def _test_param(self, param, baseline):
        for method, test_fn in [
            ("error",   self._test_error),
            ("boolean", self._test_boolean),
        ]:
            result = test_fn(param, baseline)
            if result:
                if method == "error":
                    engine, payload = result
                else:
                    engine, payload = None, result
                label = f"{engine} ({method}-based)" if engine else f"{method}-based"
                print(f"[+] '{param['key']}' vulnerable -> {label}")
                self.findings.append(
                    {
                        "url": self.config.url,
                        "method": self.config.method,
                        "params": baseline,
                        "vulnerable": param["key"],
                        "type": f"{method}-based",
                        "engine": engine,
                        "payload": payload,
                    }
                )
                return

    def _test_error(self, param, baseline):
        for payload in ERROR_PAYLOADS:
            test_params = baseline.copy()
            test_params[param["key"]] = payload
            response = self.requester.send(self.config, test_params)
            engine = detect_engine(response.text)
            if engine:
                return engine, payload
        return None

    def _test_boolean(self, param, baseline):
        for true_payload, false_payload in BOOLEAN_PAYLOADS:
            true_params = {**baseline, param["key"]: true_payload}
            false_params = {**baseline, param["key"]: false_payload}

            true_response = self.requester.send(self.config, true_params)
            false_response = self.requester.send(self.config, false_params)

            if len(true_response.text) != len(false_response.text):
                return true_payload
        return None
