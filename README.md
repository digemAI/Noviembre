# Noviembre

An emotional journaling companion built with Streamlit — it listens, remembers, and helps the user understand what they're going through, one entry at a time.
---

## The problem

Not everyone has someone who's always there — someone to tell everything to, who sticks around through the good moments and the hard ones, and who actually helps you get closer to what you're working toward. Most journaling apps just store text. They don't feel like anyone is listening.

---

## What it does today

- **Structured journaling** across four entry types — emotions, reflections, goals, and important moments — each with its own guided prompts and a warm, non-generic response.

- **Freeform conversational chat** with lightweight keyword-based emotion detection (joy, sadness, anger, reflection, goal, moment) in English or Spanish, that reads whole words and skips what is negated ("no estoy triste" is not sadness), and adapts the reply and the UI's color accent in real time. Replies vary by emotion, occasionally invite the person to go deeper, never repeat the previous line, and recognize when the same feeling resurfaces within a conversation instead of resetting each turn.

- **Persistent memory on two layers**: every entry is written to SQLite as a flat history log, and to a structured JSON memory file with timestamps and categories — the app remembers across sessions, not just within one.
- **It remembers, out loud.** When a word you use now also appeared on earlier days, Noviembre can point back to it, quoting up to twelve of your own words and asking, never telling: "On Dec 19 you also mentioned this. Is it tied to that, or is it something new?" It links only through a word you both used, never through a guess about meaning, and it holds back: at most once every few messages, never the same entry twice in a chat, never together with the nudge toward someone in your life.

- **It offers to keep what matters, and never does it on its own.** If a message sounds like a goal, an important moment, a reflection or a feeling, Noviembre asks, "Want me to keep this in Goals?", with **Save it** and **Not now**. It stays quiet on short messages, waits a few turns between offers, and never offers next to the nudge toward someone in your life. A saved message is linked to the chat it came from, so it is never counted twice. You can also pick any message yourself from **Keep a message in Write…**.

- **A chat you can come back to.** Every conversation is saved as its own chat with a name Noviembre picks and you can change. A sidebar keeps **New chat** on top, your past chats in an **All** list, and the writing and looking-back sections folded away, so the app reads as one conversation instead of loose pages. Open an old chat and keep writing where you left off.

- A calm, consistent visual identity (color-coded chat bubbles per detected emotion, minimal UI) that reinforces the product's tone: presence over productivity.

- A **browsable History** view with two tabs: your chats (rename them, reopen them) and every entry, grouped by day and filtered by type, with what you kept from a chat marked — so loose entries read like a personal timeline instead of something you have to dig through. Any entry can be edited: the original text is kept, edits are marked, and a typo never has to change what Noviembre understood.

- **More intentional reflection**, with varied follow-up questions instead of one fixed line per emotion, plus a soft, occasional nudge toward someone in your life when the conversation signals real isolation — always an invitation, never an alert. When that feeling keeps coming back across different days, the nudge stops reacting to a single moment and says what it has noticed.

- A **Know yourself** page that works as an invitation and a map, not a verdict: only if you ask, it draws your last weeks as an **emotional map**, one row of dots per week. A filled dot is a feeling you chose yourself; a hollow ring is one Noviembre read in your chat, shown fainter because reading is the weaker part. Every color comes with its name. Below it: which feelings show up most, the words that keep coming back (exactly as you wrote them), the themes of each month, and what was around your goals and important moments, meaning the feelings that sat within three days of them. It never says one thing caused the other, and never what you should do about it.

- **Measured, not assumed.** The detector is scored against phrase sets written in everyday Mexican Spanish and English (`tests/`), including a held-out set kept apart so the numbers stay honest. Embedding models were tried for emotion, topic and grouping, and left out of the app because the results didn't justify their weight.

---

## What it can't do yet

Noviembre reads language with rules that run on your own machine, so what you write never leaves it. The trade-off is real: slang, typos and context can slip past it. It was tested with Mexican and neutral Spanish and with English; other Spanish dialects may fail more often. The memory is literal: it connects entries through a shared word, not through meaning, and it doesn't group similar entries by topic yet. The emotional map inherits those limits: the feelings read from chat are only as good as the detector, which is why they are drawn fainter than the ones you chose.

---

## Where it's going

**V8 of 9.** I made the memory visible: the chat can offer to keep what
matters, and Know yourself draws an emotional map of your weeks that
shows what you chose and what it only read, and says what it noticed
without saying what to do.

---


## Why I built it

I built Noviembre to be that presence: not a tool you use, but a friend you open up to because you *want* to talk to them.