"""One response per NDJSON request. Only the main thread touches MuJoCo."""

import json
import math
import queue
import re
import sys
import threading
import time

from creaturelab.physics.model import DT
from creaturelab.physics.world import World

LIMIT = 4096
FIELDS = {"protocol_version", "request_id", "type", "timestamp", "payload"}


def envelope(rid, kind, payload):
    return {"protocol_version": 1, "request_id": rid, "type": kind,
            "timestamp": time.time_ns() // 1_000_000, "payload": payload}


def handle(world: World, line: bytes):
    rid = "invalid"
    try:
        if len(line) > LIMIT:
            raise ValueError
        msg = json.loads(line.decode("utf-8"))
        if not isinstance(msg, dict) or set(msg) != FIELDS:
            raise ValueError
        if not isinstance(msg["request_id"], str) or not re.fullmatch(
            r"[A-Za-z0-9_-]{1,64}", msg["request_id"]
        ):
            raise ValueError
        rid = msg["request_id"]
        if type(msg["protocol_version"]) is not int or msg["protocol_version"] != 1:
            return envelope(rid, "error.reported", {"code": "VERSION"})
        if type(msg["timestamp"]) is not int or not 0 <= msg["timestamp"] < 2**53:
            raise ValueError
        kind, payload = msg["type"], msg["payload"]
        if not isinstance(kind, str) or not isinstance(payload, dict):
            raise ValueError
        if kind == "settings.update":
            value = payload.get("drive")
            if set(payload) != {"drive"} or type(value) not in (int, float):
                raise ValueError
            if not 0 <= value <= 1 or not math.isfinite(value):
                raise ValueError
            world.drive = float(value)
        elif payload:
            raise ValueError
        elif kind == "engine.health":
            return envelope(rid, "engine.ready", world.health())
        elif kind in ("experiment.start", "experiment.resume"):
            world.running = True
        elif kind == "experiment.pause":
            world.running = False
        elif kind == "experiment.stop":
            world.reset()
        elif kind == "experiment.step":
            if world.running:
                return envelope(rid, "error.reported", {"code": "PAUSE_FIRST"})
            world.advance(1)
        elif kind != "creature.preview":
            return envelope(rid, "error.reported", {"code": "UNKNOWN_COMMAND"})
        return envelope(rid, "creature.pose", world.snapshot())
    except (ValueError, RecursionError):
        return envelope(rid, "error.reported", {"code": "INVALID_REQUEST"})


def read_requests(inbox):
    stream = sys.stdin.buffer
    while line := stream.readline(LIMIT + 1):
        if len(line) > LIMIT:
            while line and not line.endswith(b"\n"):
                line = stream.readline(LIMIT + 1)
            line = b""
        inbox.put(line)
    inbox.put(None)


def serve():
    world = World()
    inbox = queue.Queue(maxsize=8)
    threading.Thread(target=read_requests, args=(inbox,), daemon=True).start()
    previous = time.monotonic()
    remainder = 0.0
    while True:
        try:
            line = inbox.get(timeout=0.005 if world.running else None)
        except queue.Empty:
            line = b""
            idle = True
        else:
            idle = False
        if line is None:
            break
        now = time.monotonic()
        if world.running:
            # Drop long suspensions instead of simulating hours after laptop wake.
            remainder += min(now - previous, 0.1)
            count = int(remainder / DT)
            world.advance(count)
            remainder -= count * DT
        else:
            remainder = 0.0
        previous = now
        if not idle:
            response = handle(world, line)
            print(json.dumps(response, allow_nan=False, separators=(",", ":")), flush=True)
