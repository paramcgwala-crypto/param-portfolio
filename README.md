# Parmeet Singh: Portfolio

Streamlit portfolio. Projects, photos, PDF, HTML artifacts, video aur kisi bhi file ke saath.

## Apne computer par chalana

    pip install -r requirements.txt
    # .streamlit/secrets.toml.example ko secrets.toml naam se copy karke password daalo
    python -m streamlit run app.py

## Free deploy (Streamlit Community Cloud)

1. GitHub par naya repo banao, jaise `param-portfolio`, aur is folder ki saari files upload karo
   (`.streamlit/config.toml` bhi). `secrets.toml` kabhi upload mat karna.
2. GitHub > Settings > Developer settings > Fine-grained tokens > naya token.
   Repository access: sirf `param-portfolio`. Permission: **Contents: Read and write**.
3. share.streamlit.io > Create app > repo chuno, main file `app.py`.
4. Advanced settings > Secrets mein `secrets.toml.example` wali 4 lines apni values ke saath daalo.

## Naya project add karna

App mein **➕ Add project** > password > form bharo > Save. App khud GitHub par commit karta hai.
Token expire ho jaye to naya banakar Secrets mein badal do.

## Dhyan rakho

- Public repo mein daali har file koi bhi dekh sakta hai, aur delete karne ke baad bhi git history mein rehti hai.
  Aadhaar, marksheet, client data jaisi cheezein upload mat karo.
- Ek file 25 MB tak. Badi video YouTube par daalkar uska link description mein do.

## Chatbot

`console.groq.com/keys` se key banao aur secrets mein `GROQ_API_KEY = "..."` daalo
(local: `.streamlit/secrets.toml`, deploy: Streamlit Cloud Secrets). Key code mein mat likhna.
Bot profile, projects (naye bhi) aur `data/github.md` se jawab deta hai. README badlo to `data/github.md` mein bhi badlo.
