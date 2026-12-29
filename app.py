import base64
import hmac
import html
import io
import mimetypes
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

import chatbot
import storage

st.set_page_config(page_title="Parmeet Singh | Portfolio", page_icon="🚀", layout="wide")

CATEGORIES = ["Gen AI", "Data Analytics", "Machine Learning", "Web / Other"]

st.markdown("""<style>
.block-container{max-width:1180px;padding-top:2.5rem}
.hero{padding:44px 40px;border-radius:24px;border:1px solid #2b3050;margin-bottom:18px;
 background:radial-gradient(circle at 85% 15%,#5b3df555,transparent 45%),
 radial-gradient(circle at 10% 90%,#00c2a844,transparent 45%),#121627}
.hero h1{font-size:clamp(2rem,6vw,3.6rem);margin:0;padding:0;line-height:1.1;
 background:linear-gradient(90deg,#fff,#a99bff,#4fe0c8);-webkit-background-clip:text;color:transparent}
.hero h3{margin:.4rem 0;color:#b9bfe0;font-weight:500}
.hero p{max-width:720px;color:#cfd3ea;margin:0}
.chip{display:inline-block;padding:3px 11px;margin:3px 4px 3px 0;border-radius:99px;
 background:#8b7cff1f;border:1px solid #8b7cff55;font-size:.78rem}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:6px 0}
.stat{border:1px solid #2b3050;border-radius:16px;padding:16px;text-align:center;background:#121627}
.stat b{display:block;font-size:2rem;color:#4fe0c8}
[class*="st-key-card_"]{transition:.2s;background:#111424}
/* buttons hamesha card ke sabse neeche, taaki ek line mein rahein */
[class*="st-key-card_"] > div:has(> [class*="st-key-btns_"]),
[class*="st-key-card_"] > [class*="st-key-btns_"]{margin-top:auto}
[class*="st-key-card_"]:hover{transform:translateY(-4px);border-color:#8b7cff}
/* links aur card buttons: jagah ho to ek line, warna wrap */
.st-key-links>div,[class*="st-key-btns_"]>div{flex:1 1 0;min-width:88px}
/* tablet: 2 cards per row */
@media (min-width:641px) and (max-width:1000px){
 .st-key-grid [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
 .st-key-grid [data-testid="stColumn"]{flex:0 0 calc(50% - 1rem)!important;min-width:calc(50% - 1rem)!important}
}
/* mobile */
@media (max-width:640px){
 [data-testid="stButtonGroup"] div{flex-wrap:wrap;max-width:100%}
 h1{font-size:2rem!important}
 .block-container{padding:3rem .9rem 2rem}
 .hero{padding:26px 20px;border-radius:18px}
 .hero h3{font-size:1.15rem}
 .st-key-links>div{flex:1 1 40%}
 .stats{grid-template-columns:repeat(2,1fr);gap:8px}
 .stat{padding:10px}.stat b{font-size:1.6rem}
}
/* chat button: hamesha neeche right side */
.st-key-chatfab{position:fixed;right:20px;bottom:72px;z-index:1000;width:auto!important}
.st-key-chatfab button{background:#8b7cff;color:#fff;border:0;border-radius:99px;padding:.6rem 1.2rem;box-shadow:0 6px 24px #0009}
[data-testid="stPopoverBody"]{width:min(400px,92vw)!important;min-width:0!important}
</style>""", unsafe_allow_html=True)


# ---------- helpers ----------
def chips(items):
    st.markdown("".join(f'<span class="chip">{html.escape(i)}</span>' for i in items),
                unsafe_allow_html=True)


def is_url(value):
    return value.startswith(("https://", "http://"))


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "project"


def safe_name(name, used):
    stem = re.sub(r"[^\w\- ]+", "_", Path(name).stem).strip()[:60] or "file"
    ext = re.sub(r"[^A-Za-z0-9.]", "", Path(name).suffix.lower())
    result, n = stem + ext, 2
    while result in used:
        result, n = f"{stem}-{n}{ext}", n + 1
    used.add(result)
    return result


def cover_bytes(upload, size=(1280, 720)):
    image = ImageOps.exif_transpose(Image.open(upload)).convert("RGB")
    out = io.BytesIO()
    ImageOps.pad(image, size, color=(17, 20, 36)).save(out, "JPEG", quality=88)
    return out.getvalue()


def go(**params):
    st.query_params.clear()
    st.query_params.update(params)


def is_admin():
    return st.session_state.get("admin", False)


# ---------- files preview ----------
def show_file(path):
    data = storage.read_file(path)
    name = Path(path).name
    if data is None:
        st.warning(f"{name} nahi mili")
        return
    ext = Path(path).suffix.lower()
    mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
    with st.expander(f"📎 {name}  ({len(data) / 1024:,.0f} KB)", expanded=ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}):
        try:
            if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                st.image(data, width="stretch")
            elif ext == ".pdf":
                st.pdf(data, height=600, key=f"pdf_{path}")
            elif ext in {".mp4", ".webm", ".mov"}:
                st.video(data)
            elif ext in {".mp3", ".wav", ".ogg", ".m4a"}:
                st.audio(data, format=mime)
            elif ext in {".csv", ".tsv"}:
                st.dataframe(pd.read_csv(io.BytesIO(data), sep="\t" if ext == ".tsv" else ",", nrows=200))
            elif ext in {".xlsx", ".xlsm"}:
                st.dataframe(pd.read_excel(io.BytesIO(data), nrows=200))
            elif ext in {".html", ".htm"}:
                # sandbox: artifact ka script portfolio app ko chhoo nahi sakta
                doc = html.escape(data.decode("utf-8", "replace"), quote=True)
                frame = (f'<iframe sandbox="allow-scripts" srcdoc="{doc}" '
                         'style="width:100%;height:580px;border:0;background:#fff"></iframe>')
                st.components.v1.html(frame, height=600)
            elif ext in {".md", ".txt", ".py", ".sql", ".json", ".toml", ".yml", ".dax", ".js", ".css"}:
                st.code(data.decode("utf-8", "replace")[:20000])
            else:
                st.caption("Is type ka preview nahi hota, download karke kholo.")
        except Exception as error:  # kharab file se poora page na toote
            st.caption(f"Preview nahi ban paya: {error}")
        st.download_button("⬇️ Download", data, file_name=name, mime=mime, key=f"dl_{path}")


# ---------- pages ----------
def home(profile, projects):
    photo = storage.read_file(profile["photo"]) if profile.get("photo") else None
    photo_tag = ""
    if photo:
        photo_tag = (f'<img src="data:image/jpeg;base64,{base64.b64encode(photo).decode()}" '
                     'style="width:110px;height:110px;border-radius:50%;margin-bottom:14px">')
    e = {k: html.escape(str(profile.get(k, ""))) for k in ("name", "role", "about")}
    st.markdown(f'<div class="hero">{photo_tag}<h1>{e["name"]}</h1><h3>{e["role"]}</h3><p>{e["about"]}</p></div>',
                unsafe_allow_html=True)

    links = [(k, v) for k, v in (("GitHub", profile.get("github")), ("LinkedIn", profile.get("linkedin")),
                                 ("Tableau Public", profile.get("tableau"))) if v and is_url(v)]
    resume = storage.read_file(profile["resume"]) if profile.get("resume") else None
    with st.container(horizontal=True, key="links"):
        for label, url in links:
            st.link_button(label, url, width="stretch")
        if profile.get("email"):
            st.link_button("✉️ Email", f"mailto:{profile['email']}", width="stretch")
        if resume:
            st.download_button("📄 Resume", resume, Path(profile["resume"]).name, width="stretch")

    tech = {t for p in projects for t in p["tech"]}
    stats = [(len(projects), "Projects"),
             (sum(p["category"] == "Gen AI" for p in projects), "Gen AI apps"),
             (sum(is_url(p["live"]) for p in projects), "Live demos"),
             (len(tech), "Tools & tech")]
    st.markdown('<div class="stats">' + "".join(f'<div class="stat"><b>{v}</b>{k}</div>' for v, k in stats)
                + "</div>", unsafe_allow_html=True)

    if profile.get("skills"):
        st.subheader("Skills")
        chips(profile["skills"])

    left, right = st.columns([4, 1], vertical_alignment="bottom")
    left.subheader("Projects")
    right.button("➕ Add project", on_click=go, kwargs={"page": "admin"}, width="stretch", type="primary")
    left, right = st.columns([3, 2])
    present = [c for c in CATEGORIES if any(p["category"] == c for p in projects)]
    category = left.segmented_control("Category", ["All"] + present, default="All",
                                      label_visibility="collapsed") or "All"
    query = right.text_input("Search", placeholder="🔍 naam ya tech se dhoondo",
                             label_visibility="collapsed").strip().lower()
    shown = [p for p in projects
             if category in ("All", p["category"])
             and query in " ".join([p["title"], p["tagline"], *p["tech"]]).lower()]
    shown.sort(key=lambda p: not p.get("featured"))
    if not shown:
        st.info("Koi project nahi mila.")

    with st.container(key="grid"):
      for start in range(0, len(shown), 3):
        for col, p in zip(st.columns(3), shown[start:start + 3]):
            with col.container(border=True, height="stretch", key=f"card_{p['id']}"):
                cover = storage.read_file(p["cover"]) if p.get("cover") else None
                if cover:
                    st.image(cover, width="stretch")
                st.markdown(f"#### {'⭐ ' if p.get('featured') else ''}{p['title']}")
                st.caption(p["tagline"])
                chips(p["tech"][:4])
                with st.container(horizontal=True, key=f"btns_{p['id']}"):
                    st.button("Details", key=f"open_{p['id']}", on_click=go, kwargs={"p": p["id"]}, width="stretch")
                    if is_url(p["live"]):
                        st.link_button("Live ↗", p["live"], width="stretch")
                    if is_url(p["github"]):
                        st.link_button("Code ↗", p["github"], width="stretch")


def detail(project):
    st.button("← Saare projects", on_click=go)
    if project.get("cover") and (cover := storage.read_file(project["cover"])):
        st.image(cover, width="stretch")
    st.title(project["title"])
    st.markdown(f"**{project['category']}** · {project['tagline']}")
    chips(project["tech"])
    cols = st.columns(4)
    if is_url(project["live"]):
        cols[0].link_button("🚀 Live demo", project["live"], type="primary", width="stretch")
    if is_url(project["github"]):
        cols[1].link_button("💻 GitHub code", project["github"], width="stretch")
    if is_admin():
        cols[3].button("✏️ Edit", on_click=go, kwargs={"page": "admin", "edit": project["id"]}, width="stretch")
    if project["description"]:
        st.subheader("Project kya hai")
        st.markdown(project["description"])
    if project["what_i_did"]:
        st.subheader("Maine kya kiya")
        st.markdown("\n".join(f"- {line}" for line in project["what_i_did"]))
    if project["files"]:
        st.subheader("Photos, PDFs aur files")
        for path in project["files"]:
            show_file(path)


def login():
    password = storage.secret("ADMIN_PASSWORD")
    if not password:
        st.info("Add/edit chalu karne ke liye `ADMIN_PASSWORD` secret set karo (README dekho).")
        return
    with st.form("login"):
        typed = st.text_input("Admin password", type="password")
        if st.form_submit_button("Login"):
            if hmac.compare_digest(typed.encode(), str(password).encode()):
                st.session_state.admin = True
                st.rerun()
            st.error("Password galat hai")


def commit(path, change, files=None, deletes=()):
    try:
        with st.spinner("Save ho raha hai..."):
            storage.save(path, change, files, deletes)
    except Exception as error:
        st.error(f"Save nahi hua: {error}")
        st.stop()


def project_form(projects, old):
    key = old["id"] if old else f"new{st.session_state.get('form_no', 0)}"
    old = old or {"title": "", "tagline": "", "category": "Gen AI", "description": "", "what_i_did": [],
                  "tech": [], "live": "", "github": "", "cover": "", "files": [], "featured": False}
    with st.form(f"project_{key}"):
        title = st.text_input("Title / naam *", old["title"], key=f"t{key}")
        tagline = st.text_input("Ek line mein *", old["tagline"], key=f"g{key}")
        category = st.selectbox("Category", CATEGORIES, CATEGORIES.index(old["category"]), key=f"c{key}")
        description = st.text_area("Description", old["description"], height=120, key=f"d{key}")
        did = st.text_area("Maine kya kiya (har line ek point)", "\n".join(old["what_i_did"]),
                           height=140, key=f"w{key}")
        tech = st.text_input("Tech (comma se alag)", ", ".join(old["tech"]), key=f"k{key}")
        live = st.text_input("Live link", old["live"], key=f"l{key}").strip()
        github = st.text_input("GitHub link", old["github"], key=f"h{key}").strip()
        cover = st.file_uploader("Cover photo", type=["png", "jpg", "jpeg", "webp"], key=f"v{key}")
        uploads = st.file_uploader("Photos, PDF, artifact (HTML), video, Excel... koi bhi file",
                                   accept_multiple_files=True, key=f"f{key}")
        remove = st.multiselect("Ye files hatao", old["files"], format_func=lambda p: Path(p).name,
                                key=f"r{key}") if old["files"] else []
        featured = st.checkbox("⭐ Sabse upar dikhao", old.get("featured", False), key=f"s{key}")
        submitted = st.form_submit_button("💾 Save project", type="primary")
    if not submitted:
        return

    title, tagline = title.strip(), tagline.strip()
    if not title or not tagline:
        st.error("Title aur ek line wala description zaroori hai")
        return
    if any(link and not is_url(link) for link in (live, github)):
        st.error("Link https:// se shuru hona chahiye")
        return

    pid = old.get("id")
    if not pid:
        taken, base, n = {p["id"] for p in projects}, slug(title), 2
        pid = base
        while pid in taken:
            pid, n = f"{base}-{n}", n + 1

    files, deletes = {}, list(remove)
    kept = [f for f in old["files"] if f not in remove]
    used = {Path(f).name for f in old["files"]}
    for upload in uploads or []:
        path = f"media/{pid}/{safe_name(upload.name, used)}"
        files[path] = upload.getvalue()
        kept.append(path)
    cover_path = old["cover"]
    if cover:
        try:
            content = cover_bytes(cover)
        except Exception:
            st.error("Cover photo khul nahi rahi, doosri image lagao")
            return
        cover_path = f"media/{pid}/_cover_{len(content)}.jpg"
        files[cover_path] = content
        if old["cover"] and old["cover"] != cover_path:
            deletes.append(old["cover"])

    project = {"id": pid, "title": title, "tagline": tagline, "category": category,
               "description": description.strip(),
               "what_i_did": [x.strip("-• ").strip() for x in did.splitlines() if x.strip()],
               "tech": [x.strip() for x in tech.split(",") if x.strip()],
               "live": live, "github": github, "cover": cover_path, "files": kept, "featured": featured}

    def change(items):
        if any(p["id"] == pid for p in items):
            return [project if p["id"] == pid else p for p in items]
        return [project] + items

    commit(storage.PROJECTS, change, files, deletes)
    st.session_state.form_no = st.session_state.get("form_no", 0) + 1
    go(p=pid)
    st.rerun()


def profile_form(profile):
    with st.form("profile"):
        new = {k: st.text_input(label, profile.get(k, "")) for k, label in [
            ("name", "Naam"), ("role", "Role"), ("email", "Email"), ("github", "GitHub"),
            ("linkedin", "LinkedIn"), ("tableau", "Tableau Public")]}
        new["about"] = st.text_area("About", profile.get("about", ""))
        skills = st.text_area("Skills (comma se alag)", ", ".join(profile.get("skills", [])))
        photo = st.file_uploader("Profile photo", type=["png", "jpg", "jpeg", "webp"])
        resume = st.file_uploader("Resume PDF (public download hoga)", type=["pdf"])
        if not st.form_submit_button("💾 Save profile", type="primary"):
            return
    new["skills"] = [x.strip() for x in skills.split(",") if x.strip()]
    new["photo"], new["resume"], files = profile.get("photo", ""), profile.get("resume", ""), {}
    if photo:
        image = ImageOps.fit(ImageOps.exif_transpose(Image.open(photo)).convert("RGB"), (400, 400))
        out = io.BytesIO()
        image.save(out, "JPEG", quality=88)
        new["photo"] = "media/profile/photo.jpg"
        files[new["photo"]] = out.getvalue()
    if resume:
        new["resume"] = "media/profile/Parmeet Singh Resume.pdf"
        files[new["resume"]] = resume.getvalue()
    commit(storage.PROFILE, lambda _: new, files)
    st.cache_data.clear()
    st.success("Profile save ho gaya")


def admin(profile, projects):
    st.button("← Wapas", on_click=go)
    st.title("Admin")
    if not is_admin():
        login()
        return
    if not storage.github_on():
        st.warning("Abhi files sirf is computer/server par save hoti hain. Streamlit Cloud par restart "
                   "hote hi mit jayengi. Deploy se pehle GitHub secrets set karo (README dekho).")
    if edit := st.query_params.get("edit"):
        old = next((p for p in projects if p["id"] == edit), None)
        if not old:
            st.error("Project nahi mila")
            return
        st.subheader(f"Edit: {old['title']}")
        project_form(projects, old)
        with st.expander("🗑️ Project delete karo"):
            sure = st.checkbox("Haan, pakka delete karna hai")
            if st.button("Delete", disabled=not sure):
                paths = old["files"] + ([old["cover"]] if old["cover"] else [])
                commit(storage.PROJECTS, lambda items: [p for p in items if p["id"] != edit], deletes=paths)
                go()
                st.rerun()
        return
    add, manage, me = st.tabs(["➕ Naya project", "✏️ Edit / delete", "👤 Profile"])
    with add:
        project_form(projects, None)
    with manage:
        for p in projects:
            st.button(f"✏️ {p['title']}", key=f"edit_{p['id']}", on_click=go,
                      kwargs={"page": "admin", "edit": p["id"]}, width="stretch")
    with me:
        profile_form(profile)


profile, projects = storage.load(storage.PROFILE), storage.load(storage.PROJECTS)
if st.query_params.get("page") == "admin":
    admin(profile, projects)
elif pid := st.query_params.get("p"):
    match = next((p for p in projects if p["id"] == pid), None)
    if match:
        detail(match)
    else:
        go()
        st.rerun()
else:
    home(profile, projects)
if st.query_params.get("page") != "admin":
    chatbot.render(profile, projects)
