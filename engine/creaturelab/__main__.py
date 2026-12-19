"""Run with python -m creaturelab, or package this entry point as a sidecar."""

import argparse
import json

from creaturelab.api.stdio import serve
from creaturelab.physics.world import World, benchmark


def main():
    parser = argparse.ArgumentParser(description="CreatureLab physics service")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--benchmark", action="store_true")
    options.add_argument("--health", action="store_true")
    options.add_argument("--record", action="store_true", help="8 seconds, sampled at 50 Hz")
    args = parser.parse_args()
    if args.benchmark:
        result = benchmark()
    elif args.health:
        result = World().health()
    elif args.record:
        world = World()
        frames = [world.snapshot()]
        for _ in range(400):
            world.advance(10)
            frames.append(world.snapshot())
        result = {"version": 1, "health": world.health(), "frames": frames}
    else:
        serve()
        return
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
