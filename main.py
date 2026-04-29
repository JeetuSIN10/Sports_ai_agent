import sys
import os
import json
import time
import logging
import traceback

os.environ.setdefault("PYTHONIOENCODING", "utf-8")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from agent import get_sport_report

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("pipeline.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

OUTPUT_DIR = os.getenv("REPORT_OUTPUT_DIR", "output_reports")
DIVIDER    = "═" * 60

def prompt_input(label: str, example: str) -> str:
    value = input(f"\n  {label} (e.g. {example}): ").strip()
    return value.title()

def validate_inputs(sport: str) -> str | None:
    if not sport or len(sport) < 2:
        return "Sport name is too short or empty."
    if any(char.isdigit() for char in sport):
        return f"Sport name '{sport}' contains numbers — please check."
    return None

def print_report_preview(report_data, sport: str) -> None:
    data = report_data.model_dump()
    print(f"\n{DIVIDER}")
    print(f"  📋 REPORT PREVIEW — {sport.upper()}")
    print(DIVIDER)
    for i, (field, value) in enumerate(data.items(), 1):
        if not value:
            preview = "⚠️  [Empty]"
        else:
            preview = str(value).replace("\n", " ").strip()
            preview = preview[:140] + "..." if len(preview) > 140 else preview
        print(f"\n  {i:02d}. {field.upper()}\n      {preview}")
    print(f"\n{DIVIDER}\n")

def run_pipeline(sport: str) -> bool:
    error = validate_inputs(sport)
    if error:
        logger.error(f"Input validation failed: {error}")
        print(f"\n  ❌ Invalid input: {error}")
        return False

    start = time.time()
    print(f"\n  🚀 Generating report for {sport}...")
    print(f"  ⏳ This may take 30–90 seconds depending on search results.\n")

    try:
        report_data = get_sport_report(sport)
    except ConnectionError as e:
        logger.error(f"Network error during generation: {e}")
        print(f"\n  ❌ Network error: {e}\n  Check your internet or API keys.")
        return False
    except ValueError as e:
        logger.error(f"Schema/validation error: {e}")
        print(f"\n  ❌ Report schema error: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during report generation: {e}")
        traceback.print_exc()
        print(f"\n  ❌ Unexpected error: {e}")
        return False

    elapsed = time.time() - start
    logger.info(f"Report generated in {elapsed:.1f}s")

    print_report_preview(report_data, sport)

    print(f"\n{DIVIDER}")
    print(f"  FULL REPORT DATA:")
    print(f"{DIVIDER}")
    print(report_data.model_dump_json(indent=4))
    print(f"{DIVIDER}")

    print(f"\n  ✅ Mission Accomplished: generated report for {sport}.")
    print(f"  ⏱️  Total time: {elapsed:.1f} seconds\n")
    return True

def run_batch(sports: list[str]) -> None:
    total   = len(sports)
    success = 0
    print(f"\n  📦 Batch mode: {total} sport(s) to process.\n")
    for i, sport in enumerate(sports, 1):
        print(f"{DIVIDER}")
        print(f"  [{i}/{total}] Processing: {sport}")
        print(DIVIDER)
        ok = run_pipeline(sport)
        if ok:
            success += 1
        time.sleep(2)
    print(f"\n{DIVIDER}")
    print(f"  📊 Batch complete: {success}/{total} succeeded.")
    print(DIVIDER)

def main() -> None:
    print(f"\n{DIVIDER}")
    print("  🌐  SPORT REPORT GENERATOR — Sports Intelligence System")
    print(DIVIDER)

    if len(sys.argv) == 3 and sys.argv[1] == "--batch":
        batch_file = sys.argv[2]
        try:
            with open(batch_file, encoding="utf-8") as f:
                sports = [item["sport"] for item in json.load(f)]
            run_batch(sports)
        except (FileNotFoundError, KeyError, json.JSONDecodeError) as e:
            print(f"  ❌ Batch file error: {e}")
        return

    sport = prompt_input("Sport Name", "Basketball")
    run_pipeline(sport)

if __name__ == "__main__":
    main()