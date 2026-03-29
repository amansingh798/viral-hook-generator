# 🎣 Viral Hook Generator + Trend Analyzer
### for video editors & short-form creators

A CLI tool that generates **viral hooks, contrarian takes, and content ideas** for any video/creator topic — powered by Claude (Anthropic) with careful prompt engineering to produce human, creator-style output (not corporate AI slop).

---

## What it does

You give it a topic. It gives you:

- **5 viral hooks** — each a different psychological type (curiosity gap, contrarian opener, pattern interrupt, identity hook, story teaser)
- **3 contrarian takes** — challenges common advice in your space, with the real reasoning behind each
- **3 content ideas** — with unique angles and format suggestions, not just titles
- **Trend summary** — a grounded analysis of what's actually happening in that space

---

## Why the output doesn't sound like ChatGPT

Most AI content tools produce outputs that sound like a marketing intern wrote them. This one doesn't — by design.

The prompt engineering here:

1. **Persona priming first** — the system prompt establishes a specific opinionated voice *before* asking for output
2. **Explicit anti-patterns** — the model is told exactly what phrases and patterns to avoid
3. **Trend injection** — relevant signals are passed into each prompt so output feels research-backed, not generic
4. **Hook taxonomy** — asking for 5 *different types* of hooks forces variety
5. **Field-level guidance** — each JSON field includes a mini-brief on what "good" looks like for that field

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/yourhandle/viral-hook-generator
cd viral-hook-generator

# 2. Install dependencies (just one)
pip install -r requirements.txt

# 3. Set your API key
export ANTHROPIC_API_KEY=sk-ant-...

# 4. Run it
python generator.py "video editing"
python generator.py "youtube automation"
python generator.py "reels growth"

# Optional: save output to JSON
python generator.py "video editing" --save
```

---

## Example output

**Topic: "video editing"**

```
📊 TREND ANALYSIS
─────────────────────────────────────────────────────────
The editing game has split into two camps: AI-assisted workflows
that cut production time by 80%, and raw, unpolished content that's
winning on Reels precisely because it looks human...

🎣 VIRAL HOOKS
─────────────────────────────────────────────────────────
[CURIOSITY GAP]
1. "The edit that went viral had one thing your tutorials never mention"
   ↳ Creates an information gap the viewer needs to close

[CONTRARIAN OPENER]
2. "Stop obsessing over color grading. Nobody cares."
   ↳ Challenges the sacred cow of editing culture

...

🔥 CONTRARIAN TAKES
─────────────────────────────────────────────────────────
1. Your editing software doesn't matter. Your taste does.
   Real talk: DaVinci vs Premiere is a distraction. Every major editor
   has used multiple tools. The bottleneck is always judgment, not software.

...
```

Full example output: [`example_output.json`](./example_output.json)

---

## Project structure

```
viral-hook-generator/
├── generator.py          # Main CLI tool + all prompt engineering
├── requirements.txt      # anthropic SDK only
├── example_output.json   # Sample run output
└── README.md
```

---

## Supported topics (works best with these, but handles anything)

- `video editing`
- `youtube automation`
- `reels growth`
- `content creation`
- Any niche — fitness, finance, gaming, etc.

---

## Tech stack

- **Python 3.10+**
- **Anthropic SDK** (Claude claude-opus-4-5)
- Zero other dependencies

---

## The prompt engineering (quick breakdown)

The interesting part is in `generator.py`:

| Decision | Why |
|---|---|
| Separate system + user prompts | System handles persona/voice, user handles data injection |
| JSON schema with field descriptions | Consistent parsing + guides each field individually |
| Trend signals database | Grounds output in real patterns, prevents hallucination |
| Anti-pattern list in system prompt | More effective than just describing what you want |
| Hook taxonomy | Forces 5 *different* hooks, not 5 similar ones |

---

## License

MIT — use it, fork it, ship it.

---

*Built to showcase prompt engineering for real content workflows. Not a toy.*
