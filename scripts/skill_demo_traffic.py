"""Synthetic experiment traffic for the Flagsmith Agent Skill demo (SA-23), no model.

The skill drives the Flagsmith CLI; something still has to play the product and send
exposures and conversions while the experiment runs. This script does that for a throwaway
flag in a non-production environment:

    uv run python scripts/skill_demo_traffic.py --environment-key <client-side key>
        --flag <flag> --event <event> --sessions 60 --rate control=0.3 --rate <arm>=0.6

Each identity resolves the flag with `get_experiment_flag` (which records the exposure) and
then sends the event with the probability given for its arm, under the same identifier. The
key is the environment's client-side key, which is public by design; never pass a server key.
"""

import argparse
import random
import uuid
from collections import Counter

from flagsmith import Flagsmith
from flagsmith.exceptions import FlagsmithFeatureDoesNotExistError
from flagsmith.models import Flag


def _rates(pairs: list[str]) -> dict[str, float]:
    """Parse `arm=probability` pairs."""
    rates = {}
    for pair in pairs:
        arm, _, rate = pair.partition("=")
        rates[arm] = float(rate)
    return rates


def main() -> None:
    """Send the sessions and print exposures and conversions per arm."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--environment-key", required=True, help="client-side key (public)")
    parser.add_argument("--flag", required=True)
    parser.add_argument("--event", required=True, help="event name to send as the conversion")
    parser.add_argument("--sessions", type=int, default=60)
    parser.add_argument("--rate", action="append", default=[], help="arm=probability")
    parser.add_argument("--prefix", default="skill-demo", help="identifier prefix")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    if args.environment_key.startswith("ser."):
        parser.error("pass the client-side key, not a server key")

    rates = _rates(args.rate)
    rng = random.Random(args.seed)
    sdk = Flagsmith(environment_key=args.environment_key, enable_events=True)
    exposed: Counter[str] = Counter()
    converted: Counter[str] = Counter()
    not_enrolled = 0
    for _ in range(args.sessions):
        identifier = f"{args.prefix}-{uuid.uuid4().hex[:12]}"
        try:
            flag = sdk.get_experiment_flag(args.flag, identifier=identifier)
        except FlagsmithFeatureDoesNotExistError:
            not_enrolled += 1  # the edge node has not seen the new flag yet
            continue
        if not isinstance(flag, Flag) or flag.experiment is None or flag.variant is None:
            not_enrolled += 1
            continue
        exposed[flag.variant] += 1
        if rng.random() < rates.get(flag.variant, 0.0):
            sdk.track_event(args.event, identifier=identifier)
            converted[flag.variant] += 1
    sdk.flush_events()

    print(f"exposed: {dict(exposed)}")
    print(f"converted ({args.event}): {dict(converted)}")
    print(f"not enrolled: {not_enrolled}")


if __name__ == "__main__":
    main()
