"""All the texts of the app, one dictionary per language, with the same keys in each.

No Streamlit here. To change a sentence, change it here; the code only asks for a key
(see nov_idioma.t). Holes like {n} are filled by the caller. A list is a pool of
phrases, one of which is picked at random.

en-US is the base. en-GB only lists what differs from it, and anything missing falls
back to en-US. es-MX is Mexican Spanish, informal ("tú"), and tries to avoid forms that
assume the person's gender.
"""

EN_US = {
    # --- menu and sidebar
    "nav.chat": "Chat",
    "nav.emotions": "Emotions",
    "nav.reflections": "Reflections",
    "nav.goals": "Goals",
    "nav.moments": "Moments",
    "nav.history": "History",
    "nav.patterns": "Know yourself",
    "side.new_chat": "➕  New chat",
    "side.write": "✏️  Write",
    "side.look": "🔍  Look back",
    "side.all": "Your chats",
    "side.no_chats": "Your chats will show up here.",
    "side.settings": "Settings",

    # --- settings
    "set.name_title": "**Your name**",
    "set.name_label": "What should I call you?",
    "set.save_name": "Save name",
    "set.name_warn": "Write a name so I can save it.",
    "set.usage_note": (
        "To improve the demo, it counts how it is used, anonymously: how many messages, which pages "
        "get opened, and whether something fails. It never records what you write, or who you are."
    ),
    "set.journal_title": "**Your journal**",
    "set.journal_caption": "Everything you wrote and every chat, in a file that is yours.",
    "set.journal_empty": "When you have written something, you can download it here.",
    "set.import_title": "**Bring your journal back**",
    "set.import_caption": (
        "If you downloaded your journal (.json) before, you can load it here. It only adds: "
        "it never deletes or changes what you already have, and what is already here is not added twice."
    ),
    "set.import_label": "Choose your .json file",
    "set.import_found": "Found {n} entries and {chats} chats. Nothing has been added yet.",
    "set.import_button": "Add them to my journal",
    "set.import_done": "Done: {nuevas} added, {repetidas} were already here, {omitidas} skipped.",
    "set.import_err_big": "That file is too big to be a journal from Noviembre (the limit is {mb} MB).",
    "set.import_err_json": "I couldn't read that file. Is it the .json you downloaded from Noviembre?",
    "set.import_err_app": "This file doesn't look like a journal from Noviembre.",
    "set.import_err_empty": "The file has no entries I can add.",
    "set.dl_md": "Download as text (.md)",
    "set.dl_json": "Download everything (.json)",
    "set.api_title": "**How I read and reply**",
    "set.api_toggle": "Use Claude to read and reply",
    "set.api_caption": (
        "When on, the message you send and the last few of this chat "
        "are sent to Anthropic's API to write the reply. Your saved diary is not sent. "
        "If it fails, or the monthly limit is reached, I answer with my local rules."
    ),
    "set.st_on": "Status: using Claude.",
    "set.st_on_local": "Status: on, but the last message was read locally.",
    "set.st_cost": "{estado} This month: about \\${usado} of \\${tope}.",
    "set.st_nokey": "Status: no API key found on this computer, so I use my local rules.",
    "set.st_limit": "Status: monthly limit reached, so I use my local rules until next month.",
    "set.st_off": "Status: off. Replies come from local rules and nothing is sent to Claude.",
    "set.api_demo": (
        "In this demo, Claude is on and you can turn it off here. Each visit gets a limited number of "
        "Claude replies; when they run out, I keep answering with my local rules."
    ),
    "set.st_session": "Status: this visit's Claude replies are used up, so I use my local rules.",
    "demo.banner": (
        "**Demo.** Other visitors can't see what you write, and it is erased when you close "
        "or reload the page, or after a day without use. To reply, your chat messages are sent "
        "to Claude (by Anthropic); you can turn that off in Settings, and download your journal there. "
        "Noviembre is not a therapist."
    ),
    "set.lang_title": "**Language**",
    "set.lang_label": "Language of the app and the replies",
    "set.lang_note": "Your saved entries stay exactly as you wrote them.",
    "nav.settings": "Settings",
    "set.title": "⚙️ Settings",
    "set.back": "Back to settings",
    "set.row_name": "Your name",
    "set.row_lang": "Language",
    "set.row_privacy": "Privacy and data",
    "set.row_about": "About Noviembre",
    "set.api_more": "What exactly is sent?",
    "set.about": (
        "Noviembre is a place to say what you feel without having to tidy it first.\n\n"
        "It is not a therapist, it does not diagnose and it does not tell you what to do. "
        "It listens, remembers and, sometimes, points out something it noticed.\n\n"
        "What you write is saved only so the app can remember it, "
        "and you can download all of it whenever you want."
    ),

    # --- shared
    "common.save": "Save",
    "common.cancel": "Cancel",
    "common.edit": "Edit",
    "last.entry": "Last entry ({categoria}): {texto}",

    # --- names of the sections and the feelings
    "sec.emotions": "Emotions",
    "sec.reflections": "Reflections",
    "sec.goals": "Goals",
    "sec.moments": "Moments",
    "sec.chat": "Chat",
    "feel.joy": "Happy",
    "feel.sadness": "Sad",
    "feel.anger": "Angry",
    "feel.anxious": "Anxious",
    "feel.at peace": "At peace",
    "feel.confused": "Confused",
    "feel.motivated": "Motivated",
    "feel.tired": "Tired",

    # --- chat
    "chat.listening": "Listening...",
    "chat.welcome": "Welcome. Before we begin, what's your name?",
    "chat.name_label": "What's your name?",
    "chat.continue": "Continue",
    "chat.greeting": "{n}, it's good to see you again. How was your day?",
    "chat.kept_already": "That one is already in {seccion}.",
    "chat.kept": "Kept in {seccion}.",
    "chat.offer": "Want me to keep this in {seccion}?",
    "chat.save_it": "Save it",
    "chat.not_now": "Not now",
    "chat.keep_pop": "Keep a message in Write…",
    "chat.msg": "Message",
    "chat.keep_in": "Keep it in",
    "chat.keep_btn": "Keep it",
    "chat.input": "Write here whatever you'd like to share...",
    "intro": [
        "Hi {n}. I'm Noviembre: a place to say what you feel without having to tidy it first.",
        "I'm not a therapist, I don't diagnose, and I won't tell you what to do. "
        "I listen, I remember, and sometimes I'll point out something I noticed.",
        "What you write is saved so I can remember it, and you can download all of it "
        "whenever you want from Settings. Whenever you're ready, tell me how your day was.",
    ],

    # --- Write pages
    "emo.title": "🫣 Emotions",
    "emo.q": "How are you feeling today?",
    "emo.text": "Tell me whatever you want...",
    "emo.warn": "Write at least one sentence so I can save it.",
    "emo.ok": "Got it — thank you for letting me in on this.",
    "opt.happy": "Happy",
    "opt.sad": "Sad",
    "opt.anxious": "Anxious",
    "opt.at peace": "At peace",
    "opt.confused": "Confused",
    "opt.motivated": "Motivated",
    "opt.tired": "Tired",
    "emo.companion": [
        "Take all the time you need with this.",
        "I want to hear it, however it comes out.",
        "I'm right here with you on this one.",
        "Whatever this is, it's welcome here.",
        "It's okay to feel this way — no need to explain it perfectly.",
        "Thank you for trusting me with this.",
        "This doesn't have to be tidy to matter.",
        "You're not carrying this alone.",
        "No rush — write it the way it actually feels.",
        "This is your space, however you want to fill it today.",
    ],
    "refl.title": "💭 Reflections",
    "refl.q": "What have you been thinking about lately?",
    "refl.tag": "If you'd like, add a keyword or topic (optional)",
    "refl.warn": "Write at least one reflection so you can save it.",
    "refl.ok": "Got it — thank you for putting this into words.",
    "refl.companion": [
        "A free mind is easier to carry.",
        "Giving your thoughts a voice is a great first step.",
        "Exploring your ideas is how the mind understands itself.",
        "Sometimes just putting it into words brings clarity.",
        "Your thoughts matter, even the ones that feel confusing.",
        "The mind is a garden; exploring it is caring for it.",
        "There's no right or wrong thought here.",
        "I'd like to hear what's on your mind, in your own words.",
        "Every reflection is part of your path.",
        "Allowing yourself this space is a gift you give yourself.",
    ],
    "goal.title": "🎯 Goals",
    "goal.q": "What goal do you want to achieve?",
    "goal.date": "When would you like to achieve it by?",
    "goal.why": "Why do you want to achieve this goal? (optional)",
    "goal.warn": "Write the goal so you can save it.",
    "goal.ok": "Goal saved. Let's go for it 💪",
    "goal.companion": [
        "The feeling of accomplishing what you set out to do is incredible.",
        "Every great achievement begins with the decision to try.",
        "Celebrating each small step is what builds the path.",
        "Simply naming a goal already says something about you.",
        "The journey there will change you too, not just the outcome.",
        "It doesn't matter if the goal is big or small — it's yours, and that's enough.",
        "I like that you're putting this into words instead of just carrying it around.",
        "Whatever this goal means to you, I'd like to understand it.",
        "I trust you have what it takes to pursue this.",
        "This goal says something about what actually matters to you.",
    ],
    "mom.title": "📌 Important moments",
    "mom.name": "Give the moment a title",
    "mom.what": "Tell me what happened",
    "mom.slider": "How much did this moment affect you? (0 to 10)",
    "mom.warn": "Write at least a title and description to save it.",
    "mom.ok": "Moment saved. Thanks for sharing it ✨",
    "mom.companion": [
        "I'm glad you're bringing this here.",
        "Thank you for sharing something so personal with me.",
        "Your moment and its intensity are completely valid.",
        "Would you like to tell me more about that title or that number?",
        "Naming and measuring our moments is a brave act of self-knowledge.",
        "This is a safe space for everything this moment makes you feel.",
        "Keeping a moment like this matters. Thank you for letting me see it.",
        "You're not alone in how experiences affect you.",
        "If you want, we can just stay here with that feeling for a bit.",
        "Your story and its moments matter. I'm still here for whatever you need.",
    ],

    # --- History
    "hist.title": "🗂️ History",
    "hist.tab_chats": "Chats",
    "hist.tab_entries": "Entries",
    "hist.no_chats": "No chats yet. Once you've talked with Noviembre, your conversations will be listed here.",
    "hist.msg_one": "{n} message",
    "hist.msg_other": "{n} messages",
    "hist.month_one": "{n} chat",
    "hist.month_other": "{n} chats",
    "hist.name_label": "Chat name",
    "hist.name_help": "Leave it empty to use the automatic name.",
    "hist.save_name": "Save name",
    "hist.continue": "Continue this chat",
    "hist.you": "You:",
    "hist.nov": "Noviembre:",
    "hist.intro": "Look back at what you've shared with Noviembre, organized the way you want to read it.",
    "hist.filter": "What would you like to revisit?",
    "hist.f_all": "Everything",
    "hist.empty": "Nothing here yet — once you start writing, it'll show up in this timeline.",
    "hist.edit_area": "Edit this entry",
    "hist.empty_warn": "An entry can't be empty. Cancel to keep the original.",
    "hist.d_feeling": "feeling: {x}",
    "hist.d_tags": "tags: {x}",
    "hist.d_importance": "importance: {x}/10",
    "hist.d_kept": "kept from chat",
    "hist.d_edited": "edited {x}",
    "hist.d_old": "older entry, can't be edited",
    "chats.fallback": "Chat",
    "chat.options": "Options for this chat",
    "chat.rename": "Name",
    "chat.pin": "Pin to the top",
    "chat.unpin": "Unpin",
    "chat.delete": "Delete chat",
    "chat.delete_confirm": (
        "This chat goes to the trash for 30 days, and you can bring it back from Settings, "
        "Privacy and data. After that it is deleted for good. "
        "What you kept from it in Emotions, Reflections, Goals or Moments stays."
    ),
    "chat.to_trash": "Move to trash",
    "chat.delete_now": "Delete it now",
    "chat.delete_yes": "Yes, delete",
    "set.trash_title": "**Trash**",
    "set.trash_caption": "Chats you delete wait here for 30 days. You can bring them back or delete them for good.",
    "set.trash_empty": "The trash is empty.",
    "set.trash_item": "{nombre} · messages: {n} · {dias} d left",
    "set.trash_restore": "Restore",
    "set.trash_delete": "Delete for good",
    "set.trash_confirm": "Delete this chat for good? This can't be undone.",
    "chat.cancel": "Cancel",
    "chat.pinned": "📌 ",

    # --- Know yourself
    "pat.title": "🪞 Know yourself",
    "pat.intro": (
        "Want to get to know yourself a little more? I can show you what I've noticed "
        "in what you've shared with me. A mirror, not a verdict: what it means is up to you."
    ),
    "pat.not_enough": "Not enough here yet. Once you've shared a bit more, what keeps coming back will show up on this page.",
    "pat.show": "Show me what you've noticed",
    "pat.map_title": "Your emotional map",
    "pat.map_caption": (
        "One dot for each feeling I read in your messages, week by week. "
        "I can get it wrong: I only read your words."
    ),
    "pat.more": "+{n} more",
    "pat.most_title": "What shows up most",
    "pat.bar": "{n} times",
    "pat.bar_one": "1 time",
    "pat.month_title": "Month by month",
    "pat.month_caption": "Words that came back inside each month. Just a count, with no interpretation.",
    "pat.around_title": "What you've named",
    "pat.around_caption": (
        "The themes you gave a name, and the feelings you wrote within three days of a goal or a moment. "
        "This is only what sat close together in time: it doesn't say one thing caused the other."
    ),
    "pat.around_none": "No goal or moment has feelings written near it yet.",
    "pat.themes_item": "**{tag}** · {veces} times, in {secciones}",
    "pat.themes_none": "No theme has shown up more than once yet.",
    "pat.notice_title": "Something I've noticed",
    "pat.notice": (
        "In the last {dias_ventana} days, you've mentioned having no one to talk to "
        "on {dias} different days. I'm only pointing it out. "
        "If it feels right, it might mean something to let someone in your life hear it too."
    ),

    # --- Write pages and Emotions: what was saved, by month
    "emo.intro": (
        "Here are the feelings I notice in what you tell me. You don't have to pick anything: "
        "they show up on their own while we talk. I can get it wrong, since I only read your words."
    ),
    "emo.empty": "Nothing here yet. Once we've talked for a while, the feelings I notice will show up here.",
    "emo.month": "{mes} · noticed: {n}",
    "emo.by_you": "you noted it",
    "view.saved_title": "What you've kept",
    "view.month": "{mes} · {n}",
    "view.undated": "No date",
    "view.empty": "Nothing here yet. What you save will show up here, by month.",
    "view.from_chat": "kept from the chat",
    "view.importance": "importance {x}/10",
    "refl.purpose": "A place to put into words what you've been thinking about, calmly. You can read it again below, month by month.",
    "goal.purpose": "Write down what you'd like to achieve and by when. Later, if you want, you can tell me how it's going.",
    "mom.purpose": "Keep the moments you don't want to lose, and how much they affected you. They'll be here whenever you want to look back.",
    "goal.state": "Status",
    "goal.s_active": "In progress",
    "goal.s_paused": "On pause",
    "goal.s_done": "Done",
    "goal.date_was": "date: {fecha}",
    "goal.followup": "You saved this goal: \u201c{meta}\u201d. Its date was {fecha}. If you'd like, tell me how it's going.",
    "goal.f_tell": "Tell you how it's going",
    "goal.f_done": "I did it",
    "goal.f_pause": "Pause it",
    "goal.f_never": "Don't ask again",
    "mom.remember": "A while back you saved a moment: **{momento}** ({fecha}). How does it feel today?",
    "hist.month_chats": "{mes}",

    # --- exported journal
    "exp.title": "# Noviembre: your journal",
    "exp.exported": "Exported on {fecha}. These words are yours.",
    "exp.feeling": "Feeling: {x}",
    "exp.first": "_First written as: {x}_",
    "exp.kept": "_Kept from a chat._",
    "exp.chats": "## Chats",
    "exp.you": "**You** ({cuando}): {texto}",
    "exp.nov": "**Noviembre**: {texto}",
    "exp.nothing": "Nothing saved yet.",
    "exp.undated": "undated",

    # --- local replies
    "r.opening": "Would you like to tell me a bit more about that{n}?",
    "r.opening_hilo": "Thanks for sharing that{n}. {hilo}",
    "r.joy": [
        "Sounds like something good happened today{n}. I'm glad for you.",
        "There's a lot of light in what you're writing. It's nice to sit in this with you for a second.",
        "I can feel the good mood in this{n} — thank you for bringing it here.",
        "This is the kind of thing worth pausing on. It matters that you wanted to share it.",
    ],
    "r.sadness": [
        "What you're telling me feels heavy, like something that still hurts. You're not alone in this, even through a screen.",
        "This seems to touch you deeply. We can sit with it for a while, no rush.",
        "I hear how much this weighs on you{n}. I'm not going anywhere.",
        "Some things don't need fixing right away — just someone to hold them with you for a bit.",
    ],
    "r.anger": [
        "I can tell this is really bothering you. It's valid to feel that.",
        "Sounds like a really frustrating moment. You can let it out here without holding back.",
        "This clearly got to you{n}, and that's fair. Say whatever you need to.",
        "No need to soften it for me. Whatever this brought up, it can land here.",
    ],
    "r.goal": [
        "What you're saying sounds like an important goal for you.",
        "I like how you're putting it{n}, it feels like a clear objective.",
        "There's real intention behind this. It's good to hear you naming it out loud.",
        "This sounds like something you've actually been carrying for a while, not just a passing idea.",
    ],
    "r.reflection": [
        "I like how you're looking at this, you've clearly been thinking about it.",
        "What you're writing sounds like a solid reflection.",
        "You're really turning this over, aren't you{n}? I like following your thinking here.",
        "This sounds like one of those thoughts that keeps circling back until it's said out loud.",
    ],
    "r.moment": [
        "Seems like what happened left a mark on your day.",
        "Sounds like one of those moments that keeps replaying in your mind.",
        "This clearly stuck with you{n} — thank you for bringing it here instead of letting it just pass.",
        "There's something about this moment you're still holding onto. I'm glad you're telling me.",
    ],
    "r.neutral": [
        "I hear you. Whatever this is, I'm listening.",
        "Thanks for sharing this with me.",
        "I'm here{n}, whatever this ends up being about.",
        "Take your time with this — there's no rush to make it make sense right away.",
    ],
    "q.joy": [
        "What was the best part of it for you?",
        "What made today different from a regular day?",
    ],
    "q.sadness": [
        "Is there a piece of this you'd like to stay with a little longer?",
        "What would feel like a little relief right now, even a small one?",
    ],
    "q.goal": [
        "What would the very first step toward it look like?",
        "What's making this goal matter to you right now, specifically?",
    ],
    "q.reflection": [
        "What do you think this is trying to tell you?",
        "Is there a part of this you keep coming back to?",
    ],
    "q.moment": [
        "What do you think you'll remember most about it?",
        "Was there a moment inside the moment that stood out?",
    ],
    "q.neutral": [
        "What's sitting with you the most right now?",
        "Is there something underneath this you haven't said yet?",
    ],
    "r.continuity": [
        "This isn't the first time this has come up today — I'm glad you keep coming back to it with me.",
        "We keep circling back to this, and that's okay. I'm still here for it.",
        "This feels like something asking for more space today. Let's stay with it a little longer.",
    ],
    "welcome.button": "Would you like to know what I can do?",
    "welcome.answer": "I listen, I remember what you tell me and I give you back what I notice. I don't tell you what to do.",
    "welcome.menu_btn": "Show me around",
    "welcome.talk_btn": "I want to tell you something",
    "welcome.menu": "Try this:\n\n1. Tell me about your day and watch the dot next to “Noviembre” change color.\n\n2. Keep talking; sometimes I offer to keep what you said.\n\n3. Open Emotions to see what I read.",
    "welcome.listen": "Sure, I'm listening.",
    "r.crisis": (
        "I'm glad you told me. You don't have to carry this alone, and someone close to you can be "
        "with you in a way I can't. Is there someone you could message or call right now? If you "
        "feel you're in danger, local emergency services can help. findahelpline.com lists free "
        "helplines by country. I'm still here."
    ),
    "r.crisis_help": "findahelpline.com lets you choose your country and see free helplines. If you feel you're in danger, local emergency services can help.",
    "r.crisis_understand": "Maybe I don't. I'm a journal and I can't understand the way a person does. I keep reading what you write.",
    "r.crisis_doubt": "That's a very understandable doubt. If one try doesn't work out, there are still more people and more helplines that can be with you.",
    "r.crisis_other": "I'm still reading. Someone close to you can be with you in a way I can't.",
    "r.bridge": [
        "This also sounds like something worth bringing up with someone close to you, if that feels right.",
        "For what it's worth, this could be something worth talking through with someone you trust too, not just here.",
        "I'm glad you're telling me this — it might also help to say it out loud to someone in your life.",
    ],
    "r.bridge_recurring": [
        "I've noticed this feeling of having no one to talk to has come up a few times over the past couple of weeks. It might be worth letting someone in your life hear it too, if that feels right.",
        "This isn't the first time lately you've mentioned feeling on your own with this. I'm glad you keep telling me, and I wonder if there's someone who could hear it from you as well.",
        "Over the last few days this has kept coming back. I'm here for it, and it could also mean something to say it out loud to someone close to you.",
    ],
    "r.thread": [
        "On {fecha} you also mentioned \u201c{palabra}\u201d: \u201c{cita}\u201d{punto} Is this tied to that, or is it something new?",
        "\u201c{palabra}\u201d has come up before. On {fecha} you wrote: \u201c{cita}\u201d{punto} Does it feel connected?",
        "You brought up \u201c{palabra}\u201d back on {fecha}, too: \u201c{cita}\u201d{punto} Is that still with you?",
    ],
}

# British English only differs in a few spellings
EN_GB = {
    "hist.intro": "Look back at what you've shared with Noviembre, organised the way you want to read it.",
}

ES_MX = {
    # --- menu and sidebar
    "nav.chat": "Chat",
    "nav.emotions": "Emociones",
    "nav.reflections": "Reflexiones",
    "nav.goals": "Metas",
    "nav.moments": "Momentos",
    "nav.history": "Historial",
    "nav.patterns": "Conócete",
    "side.new_chat": "➕  Nuevo chat",
    "side.write": "✏️  Escribir",
    "side.look": "🔍  Mirar atrás",
    "side.all": "Tus chats",
    "side.no_chats": "Tus chats aparecerán aquí.",
    "side.settings": "Ajustes",

    # --- settings
    "set.name_title": "**Tu nombre**",
    "set.name_label": "¿Cómo quieres que te llame?",
    "set.save_name": "Guardar nombre",
    "set.name_warn": "Escribe un nombre para poder guardarlo.",
    "set.usage_note": (
        "Para mejorar la demo, se cuenta de forma anónima cómo se usa: cuántos mensajes, qué páginas "
        "se abren y si algo falla. Nunca se guarda lo que escribes ni quién eres."
    ),
    "set.journal_title": "**Tu diario**",
    "set.journal_caption": "Todo lo que escribiste y cada chat, en un archivo que es tuyo.",
    "set.journal_empty": "Cuando hayas escrito algo, podrás descargarlo aquí.",
    "set.import_title": "**Traer tu diario de vuelta**",
    "set.import_caption": (
        "Si antes descargaste tu diario (.json), puedes cargarlo aquí. Solo agrega: "
        "no borra ni cambia lo que ya tienes, y lo que ya está aquí no se agrega dos veces."
    ),
    "set.import_label": "Elige tu archivo .json",
    "set.import_found": "Encontré {n} entradas y {chats} chats. Todavía no se ha agregado nada.",
    "set.import_button": "Agregarlas a mi diario",
    "set.import_done": "Listo: {nuevas} agregadas, {repetidas} ya estaban aquí, {omitidas} omitidas.",
    "set.import_err_big": "Ese archivo es demasiado grande para ser un diario de Noviembre (el límite es {mb} MB).",
    "set.import_err_json": "No pude leer ese archivo. ¿Es el .json que descargaste de Noviembre?",
    "set.import_err_app": "Este archivo no parece un diario de Noviembre.",
    "set.import_err_empty": "El archivo no tiene entradas que pueda agregar.",
    "set.dl_md": "Descargar como texto (.md)",
    "set.dl_json": "Descargar todo (.json)",
    "set.api_title": "**Cómo leo y respondo**",
    "set.api_toggle": "Usar a Claude para leer y responder",
    "set.api_caption": (
        "Al encenderlo, el mensaje que envías y los últimos de este chat "
        "se mandan a la API de Anthropic para escribir la respuesta. Tu diario guardado no se envía. "
        "Si falla, o se alcanza el límite mensual, respondo con mis reglas locales."
    ),
    "set.st_on": "Estado: usando a Claude.",
    "set.st_on_local": "Estado: encendido, pero el último mensaje se leyó de forma local.",
    "set.st_cost": "{estado} Este mes: unos \\${usado} de \\${tope}.",
    "set.st_nokey": "Estado: no hay llave de API en esta computadora, así que uso mis reglas locales.",
    "set.st_limit": "Estado: se alcanzó el límite mensual, así que uso mis reglas locales hasta el mes que entra.",
    "set.st_off": "Estado: apagado. Las respuestas salen de reglas locales y no se envía nada a Claude.",
    "set.api_demo": (
        "En esta demo, Claude viene encendido y aquí lo puedes apagar. Cada visita tiene un número limitado "
        "de respuestas de Claude; cuando se acaban, sigo respondiendo con mis reglas locales."
    ),
    "set.st_session": "Estado: se acabaron las respuestas de Claude de esta visita, así que uso mis reglas locales.",
    "demo.banner": (
        "**Demo.** Otros visitantes no ven lo que escribes, y se borra al cerrar o recargar "
        "la página, o tras un día sin uso. Para responder, tus mensajes del chat se envían a "
        "Claude (de Anthropic); puedes apagarlo en Ajustes, y ahí mismo descargar tu diario. "
        "Noviembre no es terapeuta."
    ),
    "set.lang_title": "**Idioma**",
    "set.lang_label": "Idioma de la app y de las respuestas",
    "set.lang_note": "Lo que ya guardaste se queda exactamente como lo escribiste.",
    "nav.settings": "Ajustes",
    "set.title": "⚙️ Ajustes",
    "set.back": "Volver a Ajustes",
    "set.row_name": "Tu nombre",
    "set.row_lang": "Idioma",
    "set.row_privacy": "Privacidad y datos",
    "set.row_about": "Acerca de Noviembre",
    "set.api_more": "¿Qué se envía exactamente?",
    "set.about": (
        "Noviembre es un lugar para decir lo que sientes sin tener que ordenarlo primero.\n\n"
        "No es terapeuta, no diagnostica y no te dice qué hacer. "
        "Escucha, recuerda y, a veces, te señala algo que notó.\n\n"
        "Lo que escribes se guarda solo para que la app lo recuerde, "
        "y puedes descargarlo todo cuando quieras."
    ),

    # --- shared
    "common.save": "Guardar",
    "common.cancel": "Cancelar",
    "common.edit": "Editar",
    "last.entry": "Última entrada ({categoria}): {texto}",

    # --- names of the sections and the feelings
    "sec.emotions": "Emociones",
    "sec.reflections": "Reflexiones",
    "sec.goals": "Metas",
    "sec.moments": "Momentos",
    "sec.chat": "Chat",
    "feel.joy": "Feliz",
    "feel.sadness": "Triste",
    "feel.anger": "Enojado/a",
    "feel.anxious": "Ansioso/a",
    "feel.at peace": "En paz",
    "feel.confused": "Confundido/a",
    "feel.motivated": "Motivado/a",
    "feel.tired": "Cansado/a",

    # --- chat
    "chat.listening": "Escuchando...",
    "chat.welcome": "Hola. Antes de empezar, ¿cómo te llamas?",
    "chat.name_label": "¿Cómo te llamas?",
    "chat.continue": "Continuar",
    "chat.greeting": "{n}, qué bueno verte otra vez. ¿Cómo estuvo tu día?",
    "chat.kept_already": "Ese ya está en {seccion}.",
    "chat.kept": "Guardado en {seccion}.",
    "chat.offer": "¿Quieres que guarde esto en {seccion}?",
    "chat.save_it": "Guardarlo",
    "chat.not_now": "Ahora no",
    "chat.keep_pop": "Guardar un mensaje en Escribir…",
    "chat.msg": "Mensaje",
    "chat.keep_in": "Guardarlo en",
    "chat.keep_btn": "Guardar",
    "chat.input": "Escribe aquí lo que quieras compartir...",
    "intro": [
        "Hola {n}. Soy Noviembre: un lugar para decir lo que sientes sin tener que ordenarlo primero.",
        "No soy terapeuta, no diagnostico y no te voy a decir qué hacer. "
        "Escucho, recuerdo y, a veces, te señalaré algo que noté.",
        "Lo que escribes se guarda para que pueda recordarlo, y puedes descargarlo todo "
        "cuando quieras desde Ajustes. Cuando quieras, cuéntame cómo estuvo tu día.",
    ],

    # --- Write pages
    "emo.title": "🫣 Emociones",
    "emo.q": "¿Cómo te sientes hoy?",
    "emo.text": "Cuéntame lo que quieras...",
    "emo.warn": "Escribe al menos una frase para poder guardarla.",
    "emo.ok": "Listo — gracias por dejarme acompañarte en esto.",
    "opt.happy": "Feliz",
    "opt.sad": "Triste",
    "opt.anxious": "Ansioso/a",
    "opt.at peace": "En paz",
    "opt.confused": "Confundido/a",
    "opt.motivated": "Motivado/a",
    "opt.tired": "Cansado/a",
    "emo.companion": [
        "Tómate todo el tiempo que necesites con esto.",
        "Quiero escucharlo, salga como salga.",
        "Aquí estoy contigo en esto.",
        "Sea lo que sea, aquí es bienvenido.",
        "Está bien sentirte así — no hace falta explicarlo perfecto.",
        "Gracias por confiarme esto.",
        "No tiene que estar ordenado para que importe.",
        "No estás cargando esto a solas.",
        "Sin prisa — escríbelo como de verdad se siente.",
        "Este es tu espacio, llénalo como quieras hoy.",
    ],
    "refl.title": "💭 Reflexiones",
    "refl.q": "¿En qué has estado pensando últimamente?",
    "refl.tag": "Si quieres, agrega una palabra clave o un tema (opcional)",
    "refl.warn": "Escribe al menos una reflexión para poder guardarla.",
    "refl.ok": "Listo — gracias por ponerlo en palabras.",
    "refl.companion": [
        "Una mente libre se carga más fácil.",
        "Darle voz a tus pensamientos es un gran primer paso.",
        "Explorar tus ideas es la forma en que la mente se entiende a sí misma.",
        "A veces, ponerlo en palabras trae claridad.",
        "Tus pensamientos importan, incluso los que se sienten confusos.",
        "La mente es un jardín; explorarla es cuidarla.",
        "Aquí no hay pensamientos buenos ni malos.",
        "Me gustaría escuchar lo que traes en la cabeza, con tus propias palabras.",
        "Cada reflexión es parte de tu camino.",
        "Darte este espacio es un regalo que te haces.",
    ],
    "goal.title": "🎯 Metas",
    "goal.q": "¿Qué meta quieres lograr?",
    "goal.date": "¿Para cuándo te gustaría lograrla?",
    "goal.why": "¿Por qué quieres lograr esta meta? (opcional)",
    "goal.warn": "Escribe la meta para poder guardarla.",
    "goal.ok": "Meta guardada. ¡Vamos con todo! 💪",
    "goal.companion": [
        "Lograr lo que te propusiste se siente increíble.",
        "Todo gran logro empieza con la decisión de intentarlo.",
        "Celebrar cada paso pequeño es lo que va armando el camino.",
        "Solo ponerle nombre a una meta ya dice algo de ti.",
        "El camino hasta allá también te va a cambiar, no solo el resultado.",
        "No importa si la meta es grande o pequeña — es tuya, y con eso basta.",
        "Me gusta que la pongas en palabras en vez de solo cargarla por dentro.",
        "Sea lo que sea que esta meta signifique para ti, me gustaría entenderlo.",
        "Confío en que tienes lo necesario para ir por ella.",
        "Esta meta dice algo de lo que de verdad te importa.",
    ],
    "mom.title": "📌 Momentos importantes",
    "mom.name": "Ponle un título al momento",
    "mom.what": "Cuéntame qué pasó",
    "mom.slider": "¿Cuánto te afectó este momento? (de 0 a 10)",
    "mom.warn": "Escribe al menos un título y una descripción para guardarlo.",
    "mom.ok": "Momento guardado. Gracias por compartirlo ✨",
    "mom.companion": [
        "Me da gusto que lo traigas aquí.",
        "Gracias por compartirme algo tan personal.",
        "Tu momento y su intensidad son totalmente válidos.",
        "¿Quieres contarme más sobre ese título o ese número?",
        "Ponerle nombre y medida a nuestros momentos es un acto valiente de autoconocimiento.",
        "Este es un espacio seguro para todo lo que este momento te hace sentir.",
        "Guardar un momento así importa. Gracias por dejarme verlo.",
        "No estás solo/a en cómo te afectan las experiencias.",
        "Si quieres, podemos quedarnos un rato con ese sentimiento.",
        "Tu historia y sus momentos importan. Sigo aquí para lo que necesites.",
    ],

    # --- History
    "hist.title": "🗂️ Historial",
    "hist.tab_chats": "Chats",
    "hist.tab_entries": "Entradas",
    "hist.no_chats": "Todavía no hay chats. Cuando platiques con Noviembre, tus conversaciones aparecerán aquí.",
    "hist.msg_one": "{n} mensaje",
    "hist.msg_other": "{n} mensajes",
    "hist.month_one": "{n} chat",
    "hist.month_other": "{n} chats",
    "hist.name_label": "Nombre del chat",
    "hist.name_help": "Déjalo vacío para usar el nombre automático.",
    "hist.save_name": "Guardar nombre",
    "hist.continue": "Continuar este chat",
    "hist.you": "Tú:",
    "hist.nov": "Noviembre:",
    "hist.intro": "Mira atrás lo que has compartido con Noviembre, organizado como prefieras leerlo.",
    "hist.filter": "¿Qué te gustaría revisar?",
    "hist.f_all": "Todo",
    "hist.empty": "Todavía no hay nada aquí — cuando empieces a escribir, aparecerá en esta línea del tiempo.",
    "hist.edit_area": "Editar esta entrada",
    "hist.empty_warn": "Una entrada no puede quedar vacía. Cancela para conservar la original.",
    "hist.d_feeling": "sentimiento: {x}",
    "hist.d_tags": "etiquetas: {x}",
    "hist.d_importance": "importancia: {x}/10",
    "hist.d_kept": "guardada desde el chat",
    "hist.d_edited": "editada el {x}",
    "hist.d_old": "entrada antigua, no se puede editar",
    "chats.fallback": "Chat",
    "chat.options": "Opciones de este chat",
    "chat.rename": "Nombre",
    "chat.pin": "Fijar arriba",
    "chat.unpin": "Quitar de arriba",
    "chat.delete": "Borrar chat",
    "chat.delete_confirm": (
        "Este chat va a la papelera 30 días, y lo puedes recuperar desde Ajustes, "
        "Privacidad y datos. Pasado ese tiempo se borra para siempre. "
        "Lo que guardaste desde él en Emociones, Reflexiones, Metas o Momentos se queda."
    ),
    "chat.to_trash": "Mandar a la papelera",
    "chat.delete_now": "Borrar ya",
    "chat.delete_yes": "Sí, borrar",
    "set.trash_title": "**Papelera**",
    "set.trash_caption": "Los chats que borras esperan aquí 30 días. Puedes recuperarlos o borrarlos para siempre.",
    "set.trash_empty": "La papelera está vacía.",
    "set.trash_item": "{nombre} · mensajes: {n} · quedan {dias} d",
    "set.trash_restore": "Recuperar",
    "set.trash_delete": "Borrar para siempre",
    "set.trash_confirm": "¿Borrar este chat para siempre? No se puede deshacer.",
    "chat.cancel": "Cancelar",
    "chat.pinned": "📌 ",

    # --- Know yourself
    "pat.title": "🪞 Conócete",
    "pat.intro": (
        "¿Quieres conocerte un poco más? Puedo mostrarte lo que he notado en lo que me has "
        "compartido. Un espejo, no un veredicto: lo que significa depende de ti."
    ),
    "pat.not_enough": "Todavía no hay suficiente aquí. Cuando hayas compartido un poco más, lo que se repite aparecerá en esta página.",
    "pat.show": "Muéstrame lo que has notado",
    "pat.map_title": "Tu mapa emocional",
    "pat.map_caption": (
        "Un punto por cada sentimiento que leí en tus mensajes, semana a semana. "
        "Puedo equivocarme: solo leo tus palabras."
    ),
    "pat.more": "+{n} más",
    "pat.most_title": "Lo que más aparece",
    "pat.bar": "{n} veces",
    "pat.bar_one": "1 vez",
    "pat.month_title": "Mes a mes",
    "pat.month_caption": "Palabras que volvieron dentro de cada mes. Solo un conteo, sin interpretación.",
    "pat.around_title": "Lo que has nombrado",
    "pat.around_caption": (
        "Los temas a los que les pusiste nombre, y los sentimientos que anotaste a menos de tres días "
        "de una meta o un momento. Es solo lo que quedó cerca en el tiempo: no dice que una cosa causó la otra."
    ),
    "pat.around_none": "Ninguna meta o momento tiene sentimientos anotados cerca todavía.",
    "pat.themes_item": "**{tag}** · {veces} veces, en {secciones}",
    "pat.themes_none": "Ningún tema ha aparecido más de una vez todavía.",
    "pat.notice_title": "Algo que he notado",
    "pat.notice": (
        "En los últimos {dias_ventana} días, has mencionado no tener con quién hablar "
        "en {dias} días distintos. Solo lo señalo. "
        "Si te late, quizá signifique algo dejar que alguien de tu vida también lo escuche."
    ),

    # --- Write pages and Emotions: what was saved, by month
    "emo.intro": (
        "Aquí están las emociones que voy notando en lo que me cuentas. No tienes que elegir nada: "
        "aparecen solas mientras conversamos. Puedo equivocarme, porque solo leo tus palabras."
    ),
    "emo.empty": "Todavía no hay nada aquí. Cuando conversemos un rato, las emociones que note aparecerán en esta página.",
    "emo.month": "{mes} · notadas: {n}",
    "emo.by_you": "la anotaste tú",
    "view.saved_title": "Lo que has guardado",
    "view.month": "{mes} · {n}",
    "view.undated": "Sin fecha",
    "view.empty": "Todavía no hay nada aquí. Lo que guardes aparecerá en esta página, por mes.",
    "view.from_chat": "guardado desde el chat",
    "view.importance": "importancia {x}/10",
    "refl.purpose": "Un lugar para poner en palabras, con calma, lo que has estado pensando. Lo puedes releer abajo, mes por mes.",
    "goal.purpose": "Escribe lo que quieres lograr y para cuándo. Más adelante, si quieres, me cuentas cómo va.",
    "mom.purpose": "Guarda los momentos que no quieres perder y cuánto te marcaron. Aquí estarán cuando quieras mirar atrás.",
    "goal.state": "Estado",
    "goal.s_active": "En marcha",
    "goal.s_paused": "En pausa",
    "goal.s_done": "Lograda",
    "goal.date_was": "fecha: {fecha}",
    "goal.followup": "Guardaste esta meta: \u00ab{meta}\u00bb. Su fecha era el {fecha}. Si quieres, cuéntame cómo va.",
    "goal.f_tell": "Contarte cómo va",
    "goal.f_done": "Ya la logré",
    "goal.f_pause": "La pauso",
    "goal.f_never": "No preguntar más",
    "mom.remember": "Hace un tiempo guardaste un momento: **{momento}** ({fecha}). ¿Cómo lo ves hoy?",
    "hist.month_chats": "{mes}",

    # --- exported journal
    "exp.title": "# Noviembre: tu diario",
    "exp.exported": "Exportado el {fecha}. Estas palabras son tuyas.",
    "exp.feeling": "Sentimiento: {x}",
    "exp.first": "_Escrito originalmente como: {x}_",
    "exp.kept": "_Guardado desde un chat._",
    "exp.chats": "## Chats",
    "exp.you": "**Tú** ({cuando}): {texto}",
    "exp.nov": "**Noviembre**: {texto}",
    "exp.nothing": "Todavía no hay nada guardado.",
    "exp.undated": "sin fecha",

    # --- local replies
    "r.opening": "¿Quieres contarme un poco más sobre eso{n}?",
    "r.opening_hilo": "Gracias por compartirlo{n}. {hilo}",
    "r.joy": [
        "Parece que hoy pasó algo bueno{n}. Me da gusto por ti.",
        "Hay mucha luz en lo que escribes. Qué bonito quedarnos un momento aquí contigo.",
        "Se siente el buen ánimo en esto{n}; gracias por traerlo aquí.",
        "De esto vale la pena detenerse un momento. Importa que hayas querido compartirlo.",
    ],
    "r.sadness": [
        "Lo que me cuentas se siente pesado, como algo que todavía duele. Aquí hay alguien contigo en esto, aunque sea a través de una pantalla.",
        "Esto parece tocarte muy hondo. Podemos quedarnos con ello un rato, sin prisa.",
        "Escucho cuánto te pesa esto{n}. No me voy a ningún lado.",
        "Hay cosas que no necesitan arreglo inmediato, solo alguien que las cargue contigo un ratito.",
    ],
    "r.anger": [
        "Se nota que esto te está molestando de verdad. Es válido sentirlo.",
        "Suena a un momento muy frustrante. Aquí puedes soltarlo sin guardarte nada.",
        "Esto claramente te pegó{n}, y es justo. Di lo que necesites.",
        "No hace falta suavizarlo conmigo. Lo que haya despertado esto, puede caer aquí.",
    ],
    "r.goal": [
        "Lo que dices suena a una meta importante para ti.",
        "Me gusta cómo lo planteas{n}; se siente como un objetivo claro.",
        "Hay intención de verdad detrás de esto. Qué bueno escucharte decirlo en voz alta.",
        "Esto suena a algo que llevas cargando desde hace tiempo, no a una idea pasajera.",
    ],
    "r.reflection": [
        "Me gusta cómo estás mirando esto; se nota que lo has pensado.",
        "Lo que escribes suena a una reflexión sólida.",
        "De verdad le estás dando vueltas a esto, ¿no{n}? Me gusta seguir tu forma de pensar.",
        "Esto suena a uno de esos pensamientos que siguen dando vueltas hasta que se dicen en voz alta.",
    ],
    "r.moment": [
        "Parece que lo que pasó dejó huella en tu día.",
        "Suena a uno de esos momentos que se siguen repitiendo en la mente.",
        "Esto claramente se te quedó grabado{n} — gracias por traerlo aquí en vez de dejarlo pasar.",
        "Hay algo en este momento a lo que todavía te aferras. Me da gusto que me lo cuentes.",
    ],
    "r.neutral": [
        "Te escucho. Sea lo que sea esto, aquí estoy.",
        "Gracias por compartir esto conmigo.",
        "Aquí estoy{n}, sea de lo que sea que se trate.",
        "Tómate tu tiempo — no hay prisa por que esto tenga sentido de inmediato.",
    ],
    "q.joy": [
        "¿Cuál fue la mejor parte para ti?",
        "¿Qué hizo que hoy fuera distinto de un día normal?",
    ],
    "q.sadness": [
        "¿Hay alguna parte de esto en la que quieras quedarte un poco más?",
        "¿Qué se sentiría como un pequeño alivio ahora, aunque sea mínimo?",
    ],
    "q.goal": [
        "¿Cómo se vería el primer paso hacia eso?",
        "¿Qué hace que esta meta te importe justo ahora?",
    ],
    "q.reflection": [
        "¿Qué crees que esto te quiere decir?",
        "¿Hay alguna parte a la que sigues volviendo?",
    ],
    "q.moment": [
        "¿Qué crees que vas a recordar más de esto?",
        "¿Hubo un instante dentro del momento que se te quedó más?",
    ],
    "q.neutral": [
        "¿Qué es lo que más te ronda ahora mismo?",
        "¿Hay algo debajo de esto que todavía no has dicho?",
    ],
    "r.continuity": [
        "No es la primera vez que esto sale hoy — me da gusto que sigas volviendo a ello conmigo.",
        "Seguimos regresando a esto, y está bien. Aquí sigo para eso.",
        "Esto se siente como algo que pide más espacio hoy. Quedémonos con ello un poco más.",
    ],
    "welcome.button": "¿Te gustaría saber qué puedo hacer?",
    "welcome.answer": "Te escucho, recuerdo lo que me cuentas y te devuelvo lo que voy notando. No te digo qué hacer.",
    "welcome.menu_btn": "Enséñame a moverle",
    "welcome.talk_btn": "Quiero platicarte algo",
    "welcome.menu": "Prueba esto:\n\n1. Cuéntame algo de tu día y mira cómo cambia de color el puntito junto a «Noviembre».\n\n2. Sigue platicando; a veces te ofrezco guardar lo que dijiste.\n\n3. Abre Emociones y ve lo que leí.",
    "welcome.listen": "Claro, te escucho.",
    "r.crisis": (
        "Gracias por decírmelo. No tienes que cargar con esto a solas, y alguien cercano puede "
        "acompañarte de una forma en que yo no puedo. ¿Hay alguien a quien puedas escribirle o "
        "llamar ahora? Si sientes que estás en peligro, los servicios de emergencia de donde estás "
        "pueden ayudarte. En findahelpline.com hay líneas de apoyo gratuitas por país. Aquí sigo."
    ),
    "r.crisis_help": "En findahelpline.com eliges tu país y ves líneas gratuitas. Si sientes que estás en peligro, los servicios de emergencia de donde estás pueden ayudarte.",
    "r.crisis_understand": "Puede que no. Soy un diario y no alcanzo a entender como una persona. Lo que escribes lo sigo leyendo.",
    "r.crisis_doubt": "Es una duda muy comprensible. Si un intento no resulta, todavía hay más personas y más líneas que pueden acompañarte.",
    "r.crisis_other": "Te sigo leyendo. Alguien cercano puede acompañarte de una forma en que yo no puedo.",
    "r.bridge": [
        "Esto también suena a algo que vale la pena platicar con alguien cercano, si te late.",
        "Por si sirve, esto podría valer la pena hablarlo también con alguien de confianza, no solo aquí.",
        "Me da gusto que me lo cuentes — quizá también ayude decirlo en voz alta a alguien de tu vida.",
    ],
    "r.bridge_recurring": [
        "He notado que esta sensación de no tener con quién hablar ha salido varias veces en las últimas semanas. Quizá valga la pena dejar que alguien de tu vida también lo escuche, si te late.",
        "No es la primera vez últimamente que cuentas que cargas esto por tu cuenta. Me da gusto que me lo sigas diciendo, y me pregunto si habrá alguien que también pueda escucharlo de ti.",
        "En los últimos días esto ha estado regresando. Aquí estoy para eso, y también podría significar algo decirlo en voz alta a alguien cercano.",
    ],
    "r.thread": [
        "El {fecha} también mencionaste \u201c{palabra}\u201d: \u201c{cita}\u201d{punto} ¿Esto tiene que ver con aquello, o es algo nuevo?",
        "\u201c{palabra}\u201d ya había salido antes. El {fecha} escribiste: \u201c{cita}\u201d{punto} ¿Sientes que está conectado?",
        "También sacaste \u201c{palabra}\u201d el {fecha}: \u201c{cita}\u201d{punto} ¿Eso sigue contigo?",
    ],
}

TEXTOS = {"en-US": EN_US, "en-GB": EN_GB, "es-MX": ES_MX}