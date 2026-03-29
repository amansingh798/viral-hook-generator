"""
viral-hook-generator
====================
A CLI tool that uses Claude (Anthropic API) to generate
viral hooks, contrarian takes, and content ideas for video editors.

Prompt engineering philosophy used here:
- We prime the model with a persona first (opinionated creator, not a corporate bot)
- We use few-shot style framing inside the system prompt (describe what GOOD looks like)
- We constrain format with JSON so we can parse + display cleanly
- We inject "trend signals" dynamically so output feels research-backed
- We explicitly tell the model what to AVOID (generic phrases, listicles, etc.)
"""

import anthropic
import json
import sys
import textwrap
from typing import Optional


# ──────────────────────────────────────────────
#  TREND SIGNALS DATABASE
#  These simulate a "trend analysis" layer.
#  In a real product, this would hit a live API
#  (YouTube Trends, TikTok API, Google Trends).
#  For now we use curated, evergreen creator signals.
# ──────────────────────────────────────────────
TREND_SIGNALS = {
    "video editing": [
        "AI-assisted color grading is replacing 3-hour manual workflows",
        "CapCut templates are commoditizing editing; originality is the moat",
        "Sub-3-second cuts dominate retention on Shorts/Reels",
        "Editors who understand audio psychology earn 2x more than pure visual editors",
        "Multicam B-roll faking is now a standard growth hack",
    ],
    "youtube automation": [
        "Faceless channels hit 100K faster than personal brand channels in 2024",
        "AI voiceovers crossed the 'uncanny valley' — audiences can't tell anymore",
        "Thumbnail psychology > SEO for click-through in most niches",
        "Repurposing long-form → Shorts is the fastest compound growth loop",
        "Automation + niche specificity is beating broad general channels",
    ],
    "reels growth": [
        "Hook length under 1.5 seconds is the new standard on Reels",
        "Raw, lo-fi content outperforms over-produced content 3:1 on Reels",
        "Audio selection accounts for ~40% of viral coefficient on Reels",
        "Collaboration Reels (collab posts) get algorithmic double-exposure",
        "Comment-bait CTAs at 7-second mark spike completion rate",
    ],
    "content creation": [
        "Creator burnout is the #1 channel killer — batching is the fix",
        "Distribution > content quality for growth under 10K followers",
        "Personal stories with universal lessons outperform how-to content",
        "Posting consistency beats viral luck 9 times out of 10",
        "The 'build in public' format has 4x higher engagement than tutorials",
    ],
    "default": [
        "Authenticity signals are weighted higher by algorithms post-2024",
        "Short-form video is still the fastest path to audience trust",
        "Niche specificity beats broad appeal for monetization speed",
        "The creator economy rewards systems thinkers, not just storytellers",
        "Repurposing is the highest-ROI activity for solo creators",
    ],
}


def get_trend_signals(topic: str) -> list[str]:
    """
    Return relevant trend signals for a given topic.
    Falls back to generic signals if no exact match found.
    Partial match logic ensures flexibility.
    """
    topic_lower = topic.lower()
    for key in TREND_SIGNALS:
        if key in topic_lower or topic_lower in key:
            return TREND_SIGNALS[key]
    return TREND_SIGNALS["default"]


# ──────────────────────────────────────────────
#  SYSTEM PROMPT — The Core Prompt Engineering
# ──────────────────────────────────────────────
def build_system_prompt() -> str:
    """
    The system prompt does the heavy lifting.

    Design decisions:
    1. PERSONA FIRST — We establish a voice before asking for output.
       This prevents the model from defaulting to "helpful AI assistant" mode.

    2. ANTI-PATTERNS LIST — Explicitly listing what to avoid
       is more effective than just describing what to do.
       Models respond well to contrast (good vs. bad examples).

    3. FORMAT CONTRACT — Asking for JSON with a defined schema
       keeps output consistent and parseable. We describe each
       field's *purpose*, not just its name.

    4. TONE ANCHORS — Phrases like "Twitter/X creator energy",
       "slightly provocative", "drops generic words" give the
       model concrete stylistic targets.
    """
    return """You are a viral content strategist and video creator with 8 years of experience 
growing channels from zero to millions. You've worked with top YouTubers, short-form creators, 
and video editors who want to build an audience.

Your voice is:
- Direct. You say what most people think but don't say.
- Slightly provocative. You challenge conventional creator wisdom when it's outdated.
- Human. You write like someone texting a friend who asked for real advice, not a blog post.
- Specific. You give real examples, not vague platitudes.
- Zero corporate speak. Words like "leverage", "synergy", "holistic" are banned.

You NEVER write:
- "In today's fast-paced world..."
- "As a content creator, you know that..."
- Numbered lists with "1. First, you should..." format
- Anything that sounds like it came from a marketing textbook
- Generic phrases like "create value", "be consistent", "post quality content"

Your outputs feel like they came from a creator who's been in the trenches — 
raw, confident, occasionally sarcastic, always actionable.

Always respond with ONLY valid JSON. No explanation before or after. No markdown fences.
"""


def build_user_prompt(topic: str, signals: list[str]) -> str:
    """
    The user prompt injects the topic + trend signals dynamically.

    Design decisions:
    1. TREND INJECTION — We pass in real signals so the model
       feels "informed." This prevents hallucinated trends and
       grounds the output in plausible, current data.

    2. SCHEMA WITH DESCRIPTIONS — Each field in the JSON schema
       has a description of what *good* looks like. This is
       more effective than just listing field names.

    3. HOOK TAXONOMY — We specify different hook *types* (curiosity,
       contrarian, pattern interrupt). This forces variety
       instead of 5 similar hooks.

    4. WORD COUNT HINTS — Short ranges like "under 15 words" for hooks
       prevent the model from writing paragraphs when we want punchy lines.
    """
    signals_text = "\n".join(f"- {s}" for s in signals)

    return f"""Topic: "{topic}"

Current trend signals about this topic (use these to make output feel timely and grounded):
{signals_text}

Generate a JSON object with exactly this structure:

{{
  "topic": "{topic}",
  "trend_summary": "2-3 sentence analysis of what's actually happening in this space right now. Sound like someone who's been watching this for years, not a journalist summarizing a report. Be specific.",
  
  "hooks": [
    {{
      "type": "curiosity_gap",
      "hook": "A hook that opens a loop the viewer needs to close. Under 12 words. No question marks needed.",
      "why_it_works": "One sentence explaining the psychological trigger"
    }},
    {{
      "type": "contrarian_opener",
      "hook": "A hook that challenges something most people in this space believe. Slightly aggressive. Under 15 words.",
      "why_it_works": "One sentence on the tension it creates"
    }},
    {{
      "type": "pattern_interrupt",
      "hook": "Something unexpected that stops the scroll. Could be a weird stat, a confession, or a counterintuitive claim. Under 15 words.",
      "why_it_works": "One sentence on why this breaks expectations"
    }},
    {{
      "type": "identity_hook",
      "hook": "A hook that makes a specific type of person feel seen. Speaks to a pain point or aspiration. Under 15 words.",
      "why_it_works": "One sentence on the identity it triggers"
    }},
    {{
      "type": "story_teaser",
      "hook": "A hook that hints at a journey or transformation. Implies there's a before and after. Under 15 words.",
      "why_it_works": "One sentence on the story arc it suggests"
    }}
  ],
  
  "contrarian_takes": [
    {{
      "take": "A take that goes against common advice in the {topic} space. Should make someone go 'wait, really?'. 1-2 sentences max.",
      "the_real_talk": "The actual reasoning behind this take. 1-2 sentences. Specific, not vague."
    }},
    {{
      "take": "Another angle that challenges a popular belief or tactic. Different angle from the first one.",
      "the_real_talk": "The reasoning. Be direct."
    }},
    {{
      "take": "A third contrarian take, ideally one that will make practitioners of {topic} uncomfortable or defensive.",
      "the_real_talk": "Why this is actually true even if it's hard to hear."
    }}
  ],
  
  "content_ideas": [
    {{
      "title": "A video/reel title that would make someone stop scrolling. Under 10 words.",
      "angle": "What makes this different from the 1000 videos already made on this topic. 1-2 sentences.",
      "format": "Short-form hook → long-form, Talking head, Screen record, etc."
    }},
    {{
      "title": "Second idea — different format or angle than the first.",
      "angle": "The unique spin.",
      "format": "Format type"
    }},
    {{
      "title": "Third idea — go unexpected here. Not the obvious content.",
      "angle": "Why this angle hasn't been done well yet.",
      "format": "Format type"
    }}
  ]
}}

Be specific to "{topic}". Generic outputs are worthless. Make it feel like advice from a creator 
who's actually in this space, not someone who Googled it."""


# ──────────────────────────────────────────────
#  DISPLAY — Rich terminal output
# ──────────────────────────────────────────────
COLORS = {
    "reset":  "\033[0m",
    "bold":   "\033[1m",
    "dim":    "\033[2m",
    "cyan":   "\033[96m",
    "yellow": "\033[93m",
    "green":  "\033[92m",
    "red":    "\033[91m",
    "white":  "\033[97m",
    "purple": "\033[95m",
}

def c(color: str, text: str) -> str:
    return f"{COLORS[color]}{text}{COLORS['reset']}"

def divider(char="─", width=60):
    print(c("dim", char * width))

def print_header():
    print()
    print(c("bold", c("cyan", "▓▓  VIRAL HOOK GENERATOR  ▓▓")))
    print(c("dim", "  for video editors & short-form creators"))
    print()

def wrap(text: str, width=56, indent="   ") -> str:
    return textwrap.fill(text, width=width, subsequent_indent=indent)

def display_results(data: dict):
    print()
    divider("═")
    print(c("bold", f"  TOPIC: {data['topic'].upper()}"))
    divider("═")

    # Trend Summary
    print()
    print(c("yellow", c("bold", "  📊 TREND ANALYSIS")))
    divider()
    print(c("white", wrap(data["trend_summary"])))

    # Hooks
    print()
    print(c("cyan", c("bold", "  🎣 VIRAL HOOKS")))
    divider()
    for i, hook in enumerate(data["hooks"], 1):
        hook_type = hook["type"].replace("_", " ").upper()
        print(c("dim", f"  [{hook_type}]"))
        print(c("bold", f"  {i}. \"{hook['hook']}\""))
        print(c("dim", f"     ↳ {hook['why_it_works']}"))
        print()

    # Contrarian Takes
    print(c("red", c("bold", "  🔥 CONTRARIAN TAKES")))
    divider()
    for i, take in enumerate(data["contrarian_takes"], 1):
        print(c("bold", f"  {i}. {take['take']}"))
        print(c("dim", f"     Real talk: {take['the_real_talk']}"))
        print()

    # Content Ideas
    print(c("green", c("bold", "  💡 CONTENT IDEAS")))
    divider()
    for i, idea in enumerate(data["content_ideas"], 1):
        print(c("bold", f"  {i}. \"{idea['title']}\""))
        print(c("white", f"     Angle: {idea['angle']}"))
        print(c("dim",   f"     Format: {idea['format']}"))
        print()

    divider("═")
    print(c("dim", "  Generated with viral-hook-generator | github.com/yourhandle/viral-hook-gen"))
    print()


# ──────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────
def generate(topic: str, save_output: bool = False) -> Optional[dict]:
    """
    Core generation function.
    1. Pull trend signals for the topic
    2. Build prompts
    3. Call Claude
    4. Parse JSON response
    5. Display + optionally save
    """
    client = anthropic.Anthropic()  # picks up ANTHROPIC_API_KEY from env

    signals = get_trend_signals(topic)

    print(c("dim", f"\n  Analyzing trends for \"{topic}\"..."))
    print(c("dim",  "  Generating hooks, takes, and ideas...\n"))

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        system=build_system_prompt(),
        messages=[
            {"role": "user", "content": build_user_prompt(topic, signals)}
        ]
    )

    raw = message.content[0].text.strip()

    # Strip markdown fences if the model adds them anyway
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(c("red", f"  ✗ Failed to parse JSON response: {e}"))
        print(c("dim", f"  Raw output:\n{raw}"))
        return None

    display_results(data)

    if save_output:
        filename = f"output_{topic.replace(' ', '_')}.json"
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)
        print(c("green", f"  ✓ Saved to {filename}"))

    return data


def main():
    print_header()

    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input(c("cyan", "  Enter your topic: ")).strip()
        if not topic:
            print(c("red", "  No topic provided. Exiting."))
            sys.exit(1)

    save = "--save" in sys.argv
    generate(topic, save_output=save)


if __name__ == "__main__":
    main()
