import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

from creaturelab.api.stdio import envelope, handle
from creaturelab.physics.world import World


class ProtocolTests(unittest.TestCase):
    def test_invalid_inputs_are_rejected_without_mutation(self):
        world = World()
        original = world.snapshot()
        request = envelope("1", "settings.update", {"drive": 0.2})
        for payload in (None, {}, {"drive": True}, {"drive": -0.1}, {"drive": 1.1},
                        {"drive": float("nan")}, {"drive": 0, "x": 1}):
            line = json.dumps({**request, "payload": payload}).encode()
            self.assertEqual(handle(world, line)["payload"]["code"], "INVALID_REQUEST")
        for line in (b"\xff", b"[]", b"{", b"x" * 5000):
            self.assertEqual(handle(world, line)["type"], "error.reported")
        self.assertEqual(world.snapshot(), original)

    def test_version_and_unknown_command(self):
        world = World()
        request = envelope("ref", "untrusted", {})
        for version, reason in [(True, "VERSION"), (2, "VERSION"), (1, "UNKNOWN_COMMAND")]:
            request["protocol_version"] = version
            result = handle(world, json.dumps(request).encode())
            self.assertEqual(result["payload"]["code"], reason)
            self.assertEqual(result["request_id"], "ref")

    def test_subprocess_lifecycle(self):
        binary = os.environ.get("CREATURELAB_TEST_BINARY")
        cmd = [binary] if binary else [sys.executable, "-m", "creaturelab"]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              cwd=Path(__file__).resolve().parents[1]) as proc:
            def ask(kind, payload=None):
                req = envelope("round-trip", kind, payload or {})
                proc.stdin.write(json.dumps(req).encode() + b"\n")
                proc.stdin.flush()
                response = json.loads(proc.stdout.readline())
                self.assertEqual(response["request_id"], req["request_id"])
                self.assertEqual(response["protocol_version"], 1)
                return response["payload"]

            try:
                proc.stdin.write(b"!" * 6000 + b"\n")
                proc.stdin.flush()
                self.assertEqual(json.loads(proc.stdout.readline())["type"], "error.reported")
                self.assertEqual(ask("engine.health")["motors"], 8)
                self.assertEqual(ask("settings.update", {"drive": 0.3})["drive"], 0.3)
                ask("experiment.start")
                time.sleep(0.10)
                self.assertEqual(ask("experiment.step")["code"], "PAUSE_FIRST")
                paused = ask("experiment.pause")
                self.assertGreater(paused["ticks"], 0)
                time.sleep(0.03)
                self.assertEqual(ask("creature.preview"), paused)
                self.assertEqual(ask("experiment.step")["ticks"], paused["ticks"] + 1)
                self.assertTrue(ask("experiment.resume")["running"])
                reset = ask("experiment.stop")
                self.assertEqual(reset["ticks"], 0)
                self.assertFalse(reset["running"])
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=10), 0)
            finally:
                if proc.poll() is None:
                    proc.kill()
