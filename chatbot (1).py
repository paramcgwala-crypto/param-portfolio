"""Side wala chat button. Visitor apni Gemini key daale to Gemini, warna owner ki Groq key (agar secrets mein ho)."""
import re

import requests
import streamlit as st

import storage

MODEL = "openai/gpt-oss-120b"  # badalna ho to secrets mein GROQ_MODEL daalo
GEMINI_MODEL = "gemini-3.5-flash-lite"  # secrets mein GEMINI_MODEL se badal sakte ho
LIMIT = 10  # ek visitor kitne sawaal pooch sakta hai (free quota bachane ke liye)


def _plain(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def knowledge(profile, projects, question):
    """Free plan ki token limit chhoti hai: sabki ek line, aur poochhe gaye project ki poori detail."""
    lines = [f"Naam: {profile.get('name')}. Role: {profile.get('role')}. {profile.get('about')}",
             f"Email: {profile.get('email')}. GitHub: {profile.get('github')}. LinkedIn: {profile.get('linkedin')}",
             "Skills: " + ", ".join(profile.get("skills", [])), "", "SAARE PROJECTS (ye sab Parmeet ne banaye hain; GitHub par kya kiya hai, iska jawab yahi list hai):"]
    lines += [f"- {p['title']} ({p['category']}): {p['tagline']}"
              + (f" [repo: {p['github'].rstrip('/').split('/')[-1]}]" if "github.com" in p["github"] else "")
              for p in projects]

    asked = _plain(question)
    matches = [p for p in projects
               if any(len(k) > 3 and k in asked for k in
                      (_plain(p["id"]), _plain(p["title"]), _plain(p["title"].split()[0])))]
    readmes = storage.read_file("data/github.md")
    readmes = readmes.decode("utf-8", "replace") if readmes else ""
    for p in matches[:2]:
        lines += ["", f"DETAIL: {p['title']}", p["description"][:800],
                  "Kya kiya: " + "; ".join(p["what_i_did"])[:800], "Tech: " + ", ".join(p["tech"]),
                  f"Live: {p['live']}  Code: {p['github']}"]
        repo = p["github"].rstrip("/").split("/")[-1]
        if repo and (found := re.search(rf"^## REPO: {re.escape(repo)}$(.*?)(?=^## REPO: |\Z)",
                                        readmes, re.M | re.S)):
            lines.append("README: " + found.group(1).strip()[:2000])
    return "\n".join(lines)


def ask(history, info, gemini_key=""):
    rules = (
        "Tum Parmeet Singh ke portfolio ke assistant ho. Sirf neeche di gayi jaankari se jawab do. "
        "Jo baat usme nahi hai, saaf bolo ki pata nahi aur email par poochne ko kaho. Kuch mat banao. "
        "User jis bhasha mein pooche (Hindi, Hinglish, English) usi mein chhota jawab do. "
        "Parmeet ke alawa kisi aur topic par sawaal ho to politely mana karo.\n\nJAANKARI:\n" + info
    )
    if gemini_key:
        model = storage.secret("GEMINI_MODEL", GEMINI_MODEL)
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": gemini_key},
            json={"system_instruction": {"parts": [{"text": rules}]},
                  "contents": [{"role": "model" if m["role"] == "assistant" else "user",
                                "parts": [{"text": m["text"][:700]}]} for m in history]},
            timeout=60,
        )
        response.raise_for_status()
        parts = response.json()["candidates"][0]["content"]["parts"]
        answer = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        if not answer:
            raise ValueError("khaali jawab")
        return answer
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {storage.secret('GROQ_API_KEY')}"},
        json={"model": storage.secret("GROQ_MODEL", MODEL), "max_completion_tokens": 900,
              "messages": [{"role": "system", "content": rules}]
              + [{"role": m["role"], "content": m["text"][:700]} for m in history]},
        timeout=60,
    )
    response.raise_for_status()
    answer = (response.json()["choices"][0]["message"].get("content") or "").strip()
    if not answer:
        raise ValueError("khaali jawab")
    return answer


@st.fragment
def _chat(profile, projects):
    st.markdown("**💬 Parmeet ke baare mein poochho**")
    with st.expander("🔑 Apni Gemini key daalo"):
        key = st.text_input("Gemini API key", type="password", key="gemini_key",
                            label_visibility="collapsed", placeholder="Gemini key yahan paste karo").strip()
        st.caption("[Free key yahan se banao](https://aistudio.google.com/apikey). "
                   "Key sirf is session mein rehti hai, save nahi hoti.")
    if key and not key.isascii():
        st.error("Key galat lag rahi hai, dobara paste karo.")
        return
    if not key and not storage.secret("GROQ_API_KEY"):
        st.info("Chat shuru karne ke liye upar apni Gemini key daalo.")
        return
    history = st.session_state.setdefault("chat", [])
    box = st.container(height=320)
    with box:
        st.chat_message("assistant").write("Namaste! Projects, skills ya experience, kuch bhi poochho.")
        for m in history:
            st.chat_message("assistant" if m["role"] == "assistant" else "user").write(m["text"])
    if not key and st.session_state.get("asked", 0) >= LIMIT:
        st.caption("Free sawaal khatam. Aage poochhne ke liye upar apni Gemini key daalo.")
        return
    question = st.chat_input("Sawaal likho...", max_chars=500, key="question")
    if not question:
        return
    st.session_state.asked = st.session_state.get("asked", 0) + 1
    box.chat_message("user").write(question)
    with box, st.spinner("Soch raha hoon..."):
        try:
            recent = " ".join([m["text"] for m in history[-2:] if m["role"] == "user"] + [question])
            answer = ask(history[-4:] + [{"role": "user", "text": question}],
                         knowledge(profile, projects, recent), key)
        except (requests.RequestException, KeyError, IndexError, ValueError) as error:
            code = getattr(getattr(error, "response", None), "status_code", None)
            message = {429: "Limit abhi khatam hai, thodi der baad poochho.",
                       400: "Key ya request sahi nahi hai, key check karo.",
                       401: "Key galat hai.", 403: "Key kaam nahi kar rahi.",
                       404: "Model nahi mila."}
            box.error(message.get(code, "Jawab nahi aa paya, dobara try karo."))
            return
    history += [{"role": "user", "text": question}, {"role": "assistant", "text": answer}]
    box.chat_message("assistant").write(answer)


def render(profile, projects):
    with st.container(key="chatfab"):
        with st.popover("💬 Chat"):
            _chat(profile, projects)
