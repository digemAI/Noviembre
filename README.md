# Noviembre

An emotional journaling companion built with Streamlit — it listens, remembers, and helps the user understand what they're going through, one entry at a time.
---

## The problem

Not everyone has someone who's always there — someone to tell everything to, who sticks around through the good moments and the hard ones, and who actually helps you get closer to what you're working toward. Most journaling apps just store text. They don't feel like anyone is listening.

---

## What it does today

- **Structured journaling** across four entry types — emotions, reflections, goals, and important moments — each with its own guided prompts and a warm, non-generic response.

- **Freeform conversational chat** with lightweight keyword-based emotion detection (joy, sadness, anger, reflection, goal, moment) in English or Spanish, that reads whole words and skips what is negated ("no estoy triste" is not sadness), and adapts the reply and the UI's color accent in real time. Replies vary by emotion, occasionally invite the person to go deeper, and recognize when the same feeling resurfaces within a conversation instead of resetting each turn.

- **Persistent memory on two layers**: every entry is written to SQLite as a flat history log, and to a structured JSON memory file with timestamps and categories — the app remembers across sessions, not just within one.
- A calm, consistent visual identity (color-coded chat bubbles per detected emotion, minimal UI) that reinforces the product's tone: presence over productivity.

- A **browsable History** view that groups everything you've shared by day and lets you filter by type (emotions, reflections, goals, moments, chat) — so loose entries read like a personal timeline instead of something you have to dig through. Any entry can be edited: the original text is kept, edits are marked, and a typo never has to change what Noviembre understood.

- **More intentional reflection**, with varied follow-up questions instead of one fixed line per emotion, plus a soft, occasional nudge toward someone in your life when the conversation signals real isolation — always an invitation, never an alert. When that feeling keeps coming back across different days, the nudge stops reacting to a single moment and says what it has noticed.

- A **Patterns** page that works as a mirror, not a verdict: it shows which feelings and themes keep coming back across the weeks, and only ever says what it noticed — never what you should do about it. It also counts the words that keep coming back across your entries, exactly as you wrote them, with no interpretation.

- **Measured, not assumed.** The detector is scored against phrase sets written in everyday Mexican Spanish and English (`tests/`), including a held-out set kept apart so the numbers stay honest. Embedding models were tried for emotion, topic and grouping, and left out of the app because the results didn't justify their weight.

---

## What it can't do yet

Noviembre reads language with rules that run on your own machine, so what you write never leaves it. The trade-off is real: slang, typos and context can slip past it. It was tested with Mexican and neutral Spanish and with English; other Spanish dialects may fail more often. It doesn't group similar entries by topic yet.

---

## Where it's going

**V6 of 9.** I taught it to read the words you actually use, and to be
honest about where reading language still fails.

---


## Why I built it

I built Noviembre to be that presence: not a tool you use, but a friend you open up to because you *want* to talk to them.