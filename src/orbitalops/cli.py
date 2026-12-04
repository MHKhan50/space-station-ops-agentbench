import argparse
import json
from pathlib import Path
from .models import RunRequest
from .engine import run_mission
from .scenarios import SCENARIOS

def main():
    parser = argparse.ArgumentParser(prog="orbitalops")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list-scenarios")
    run = sub.add_parser("run")
    run.add_argument("--station", choices=["iss", "tiangong"], default="tiangong")
    run.add_argument("--scenario", choices=sorted(SCENARIOS), default="power_shortfall")
    run.add_argument("--policy", choices=["rule_based", "single_agent", "coordinated_safety_gated"], default="coordinated_safety_gated")
    run.add_argument("--seed", type=int, default=17)
    run.add_argument("--approve", action="store_true")
    run.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "list-scenarios":
        for key, item in SCENARIOS.items():
            print(f"{key}: {item['title']} — {item['description']}")
        return
    result = run_mission(RunRequest(station=args.station, scenario=args.scenario,
                                    policy=args.policy, seed=args.seed,
                                    human_approved=args.approve))
    rendered = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Report saved: {args.output}")
    print(rendered)

if __name__ == "__main__":
    main()
