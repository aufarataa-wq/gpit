"""Report whether local GPIT checkpoint and tokenizer files are present."""
import argparse
import json
from gpit.artifact_audit import audit_artifacts

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="GPIT repository or runtime root")
    parser.add_argument("--config", default="configs/small.json")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--require-ready", action="store_true",
                        help="Exit nonzero when checkpoint and tokenizer are not both present")
    args = parser.parse_args()
    report = audit_artifacts(args.root, args.config)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Artifact audit: {report['status']}")
        print(f"Estimated parameters: {report.get('estimated_parameters')}")
        print("Checkpoints:", ", ".join(report["checkpoint_files"]) or "none")
        print("Tokenizers:", ", ".join(report["tokenizer_files"]) or "none")
        for issue in report["blocking_issues"]:
            print("BLOCKED:", issue)
        print("This command does not start training or infer model quality.")
    raise SystemExit(1 if args.require_ready and not report["inference_ready"] else 0)

if __name__ == "__main__":
    main()
