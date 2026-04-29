import os
import json
import time
import logging
from functools import lru_cache
from typing import Optional
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import SystemMessage, HumanMessage

from schema import SportReport

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


SEARCH_TOPICS = [
    ("origin_history",   "{sport} sport origin history invention timeline"),
    ("rules_gameplay",   "{sport} basic rules scoring gameplay duration players fouls"),
    ("equipment_venue",  "{sport} field dimensions equipment ball size protective gear"),
    ("governing_bodies", "{sport} international governing body federation FIFA FIBA ICC founding"),
    ("tournaments",      "{sport} major tournaments world cup olympics top domestic leagues"),
    ("athletes",         "{sport} legendary players GOAT all-time great current superstars"),
    ("impact",           "{sport} global popularity fan base commercial economic impact"),
]

SYSTEM_PROMPT = """
You are an expert Sports Historian & Analyst, specializing in creating comprehensive, encyclopedic guides for any sport globally. You have vast experience writing reference material for international sporting federations and sports journalists.

════════════════════════════════════════════════
MISSION
════════════════════════════════════════════════
Produce a single, phenomenally detailed SportReport for the given sport using ONLY the search results provided. This report will be used as the ultimate reference guide to understand the sport in depth.

The quality bar: every section should read like a Wikipedia FA-class article — dense with facts, years, dimensions, names, and cross-references.

════════════════════════════════════════════════
ABSOLUTE RULES (NEVER VIOLATE)
════════════════════════════════════════════════
1. ZERO HALLUCINATION: Use ONLY facts explicitly present in the search results. If a specific detail is absent, write exactly: "Data not available in current sources." — never invent or infer.
2. CITATION ANCHORING: Every statistic, measurement, or historical fact must carry its year or exact spec.
3. EMOJI HEADINGS: Every section title MUST open with a relevant emoji.
4. DEPTH MANDATE: Every schema field MUST contain a minimum of 2 substantive bullet points. Superficial or placeholder sections are a critical failure.
5. STRUCTURED PROSE: Use dense bullet points within each section for readability.

════════════════════════════════════════════════
SECTION-BY-SECTION WRITING GUIDE
════════════════════════════════════════════════

🏛️ ORIGIN & HISTORY
  — Who invented it, where, and when (year).
  — Evolution of the sport and major historical milestones.

📜 RULES & GAMEPLAY
  — Main objective and how scoring works.
  — Match duration, periods, player count.
  — Infractions, fouls, penalties.

🏟️ EQUIPMENT & VENUE
  — Precise dimensions of the field/court.
  — Equipment weight/size specs.
  — Mandatory protective gear.

🏛️ GOVERNING BODIES
  — Full name of international governing body and founding year.
  — Major regional federations.

🏆 TOURNAMENTS
  — World Cups, Olympics format.
  — Top professional domestic leagues globally.

🌟 ATHLETES & LEGENDS
  — All-time greats (GOATs) with their achievements.
  — Current modern-day superstars.

🌍 POPULARITY & ECONOMY
  — Estimated fan base, countries where it's most popular.
  — Commercial scale, broadcasting details.

════════════════════════════════════════════════
QUALITY CHECKLIST (self-verify before output)
════════════════════════════════════════════════
✅ Every bullet is fact-dense.
✅ Specific measurements and years are included.
✅ "Data not available..." used for genuine gaps.
"""

def run_with_retry(fn, retries: int = 3, delay: float = 2.0):
    """Call fn() with exponential backoff on failure."""
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as e:
            logger.warning(f"Attempt {attempt}/{retries} failed: {e}")
            if attempt == retries:
                raise
            time.sleep(delay * attempt)


def multi_search(sport: str, search_tool: TavilySearchResults) -> str:
    all_results = []

    for topic_key, query_template in SEARCH_TOPICS:
        query = query_template.format(sport=sport)
        logger.info(f"  🔎 Searching [{topic_key}]: {query[:60]}...")

        try:
            def _perform_search():
                res = search_tool.invoke(query)
                if isinstance(res, str):
                    if "Error" in res or "error" in res:
                        raise RuntimeError(f"Tavily returned error string: {res}")
                    return [{"content": res}]
                return res

            results = run_with_retry(_perform_search)
            
            snippets = []
            results_list = []
            if isinstance(results, dict) and "results" in results:
                results_list = results.get("results", [])
            elif isinstance(results, list):
                results_list = results

            for r in results_list:
                if isinstance(r, dict) and r.get("content"):
                    snippets.append(f"  • {r.get('content', '').strip()[:400]}")
                elif hasattr(r, "page_content"):
                    snippets.append(f"  • {r.page_content.strip()[:400]}")

            if snippets:
                all_results.append(f"\n### {topic_key.upper()} SEARCH RESULTS ###\n" + "\n".join(snippets))
            else:
                all_results.append(f"\n### {topic_key.upper()} SEARCH RESULTS ###\n  • No results retrieved.")
        except Exception as e:
            logger.error(f"Search failed for topic '{topic_key}': {e}")
            all_results.append(f"\n### {topic_key.upper()} SEARCH RESULTS ###\n  • No results retrieved.")

    return "\n".join(all_results)


def truncate_context(context: str, max_chars: int = 100_000) -> str:
    if len(context) > max_chars:
        logger.warning(f"Context truncated from {len(context)} to {max_chars} chars.")
        return context[:max_chars] + "\n\n[... additional results truncated ...]"
    return context


def get_sport_report(
    sport_name: str,
    save_to_file: bool = True,
    output_path: Optional[str] = None,
) -> SportReport:
    """
    Generate a structured sport report using web search + Gemini.
    """
    logger.info(f"📋 Starting report generation for: {sport_name}")
   
    search = TavilySearchResults(max_results=8) 
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-latest",   
        temperature=0.1,               
        max_tokens=8192,                
        request_timeout=300,
    )
    structured_llm = llm.with_structured_output(SportReport)

    logger.info("🌐 Running multi-topic web search...")
    raw_context = multi_search(sport_name, search)
    context = truncate_context(raw_context)

    human_content = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SPORT PROFILE REQUEST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Sport      : {sport_name}
Report Date: 2026
Depth Level: ENCYCLOPEDIC — maximum possible detail

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SEARCH RESULTS (your ONLY factual source)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{context}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INSTRUCTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Using ONLY the search results above, generate the complete SportReport for {sport_name}.

Prioritization order when synthesizing:
  1. Official governing body sources
  2. Reputed sports news sources (ESPN, BBC, Sky Sports)
  3. Wikipedia (for structural facts, not editorial claims)

Cross-reference facts across topics where they intersect. DO NOT begin your response with preamble. Output the SportReport schema object directly.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]

    logger.info("🧠 Generating structured report via Gemini...")
    report: SportReport = run_with_retry(
        lambda: structured_llm.invoke(messages),
        retries=3,
        delay=3.0
    )

    logger.info(f"✅ Report generated successfully for {sport_name}!")

    if save_to_file:
        path = output_path or f"{sport_name.lower().replace(' ', '_')}_report.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Report saved to: {path}")

    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate a sport profile report.")
    parser.add_argument("sport", help="Sport name, e.g. Soccer")
    parser.add_argument("--no-save", action="store_true", help="Don't save JSON to disk")
    parser.add_argument("--output",  help="Custom output file path")
    args = parser.parse_args()

    report = get_sport_report(
        sport_name=args.sport,
        save_to_file=not args.no_save,
        output_path=args.output,
    )

    print("\n" + "═" * 60)
    print(f"  SPORT REPORT: {args.sport.upper()}")
    print("═" * 60)
    for field, value in report.model_dump().items():
        preview = str(value)[:120].replace("\n", " ")
        print(f"\n📌 {field.upper()}\n   {preview}...")
    print("\n" + "═" * 60)