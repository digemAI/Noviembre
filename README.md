# Noviembre

An emotional journaling companion built with Streamlit — it listens, remembers, and helps the user understand what they're going through, one entry at a time.
---

## The problem

Not everyone has someone who's always there — someone to tell everything to, who sticks around through the good moments and the hard ones, and who actually helps you get closer to what you're working toward. Most journaling apps just store text. They don't feel like anyone is listening.

---

## What it does today

- **One conversation, not loose forms.** The chat is the center of the app. Noviembre reads the feeling in each message (joy, sadness, anger, reflection, goal, moment) in English or Spanish, adapts the reply and the color accent, never repeats the previous line, recognizes when the same feeling resurfaces within a conversation, and reads whole words and skips what is negated ("no estoy triste" is not sadness). A short introduction in three bubbles tells a first-time visitor what it is, what it isn't and what it keeps.

- **Two engines, and you choose.** By default the rules run on the machine and nothing leaves it. If you turn it on, **Claude reads and answers through the API**, with explicit consent, a monthly spend limit and a safety net: if a call fails or a reply breaks a rule (advice, diagnosis, too long), the local engine answers instead. The code, not the model, decides when the nudge toward people appears, how long a reply may be and what may never be said. On the 42-phrase held-out set the API reads the emotion right in 27 and isolation in 39, against 16 and 36 for the local rules. With Claude on, a new chat also gets a short title of its own.

- **It remembers, out loud.** When a word you use now also appeared on earlier days, Noviembre can point back to it, quoting up to twelve of your own words and asking, never telling: "On Dec 19 you also mentioned this. Is it tied to that, or is it something new?" It links only through a word you both used, never through a guess about meaning, and it holds back: at most once every few messages, never the same entry twice in a chat, never together with the nudge toward someone in your life.

- **It offers to keep what matters, and never does it on its own.** If a message sounds like a goal, an important moment, a reflection or a feeling, Noviembre asks, "Want me to keep this in Goals?", with **Save it** and **Not now**. A saved message is linked to the chat it came from, so it is never counted twice.

- **The writing pages give back what you keep.** **Reflections, Goals and Moments** keep their form and show what you've saved, month by month, under a line that says what the page is for. **Emotions** has no form: it lists the feelings Noviembre read in your chat, by month, so nobody has to pick a label for themselves. A goal can be in progress, paused or done; when the date of an active goal has passed, Noviembre may ask once per visit, softly, if you'd like to tell it how it's going — you can answer, pause it, or ask it never to bring it up. A saved moment comes back now and then.

- **Chats you can manage.** Every conversation is its own chat. A **⋯** menu on each one lets you rename it, pin it to the top, or delete it: to a **trash** that keeps it 30 days so you can bring it back, or for good right away. History groups your chats by month.

- **A Know yourself page that works as an invitation and a map, not a verdict.** Only if you ask, it draws your last weeks as an **emotional map**, one row of dots per week, every color with its name. Below it: which feelings show up most, the words that came back in each month, and what you've named (the themes you tagged, and the feelings that sat within three days of a goal or a moment). It never says one thing caused the other, and never what you should do about it.

- **Your journal is yours.** Download it as readable text (.md) or as a file with everything (.json), and bring a .json back with **Import**, which only adds and never changes or duplicates what is already there. Every save keeps up to ten backups.

- **Three languages for the interface and the replies:** English (US), English (UK) and Spanish (Mexico). What you saved stays exactly as you wrote it, whatever the language.

- **A demo mode for a public URL.** Started with `NOVIEMBRE_DEMO=1`, every visitor works in a space of their own that nobody else can see and that is erased after a day. Claude is off until the visitor turns it on, and each visit has a small limit of replies on top of the monthly one. The demo counts its use anonymously (messages, pages, failures), and never records what anyone writes.

- **Measured, not assumed.** The detector is scored against phrase sets written in everyday Mexican Spanish and English (`tests/`), including a held-out set kept apart so the numbers stay honest. Embedding models were tried for emotion, topic and grouping, and left out of the app because the results didn't justify their weight. Fourteen test scripts (335 checks) cover everything else.

---

## What it can't do yet

By default Noviembre reads language with rules that run on your own machine, so what you write never leaves it. If you turn on Claude, your message and the last few of that chat are sent to Anthropic's API; your saved diary is not. Neither engine is perfect: Claude reads the emotion right in 27 of 42 held-out phrases, and the local rules in 16. What still fails is the confusion between neighboring categories, isolation said indirectly, and extreme slang or typos; the memory is literal, connecting entries through a shared word and not through meaning. The emotional map is only as good as the reading behind it.

There are no accounts yet: the demo erases what a visitor writes after a day, and the download and import of the journal are the bridge. The interface speaks English and Spanish only, and a few of Streamlit's own labels (the file picker, the date picker) stay in English. Noviembre is not a diagnostic tool and not a crisis service.

---

## Where it's going

**V9 of 9 is closed.** Noviembre now reads with rules or with Claude, gives back what you keep, and has a demo mode. Next: a public URL and the two-minute test with two or three friends, watching without explaining anything. After that, accounts with a database of their own, so what someone writes stays, and a look at how often they come back.

---


## Why I built it

I built Noviembre to be that presence: not a tool you use, but a friend you open up to because you *want* to talk to them.
