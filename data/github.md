## REPO: fb-post-agent
# FB Post Agent

Topic do, AI Facebook posts (caption aur photo) banakar aapke pages par schedule karta hai.

**Live App:** https://fb-post-agent.streamlit.app/

## Chalana

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Keys

Gemini key, Cloudflare Account ID aur token, Page ID aur token app ke left side mein daalo. "Keys save karo" dabane par ye password se lock hokar `keys.enc` mein save hote hain.

## Free deploy

GitHub par `app.py`, `agents.py`, `vault.py`, `history.py`, `requirements.txt`, `.gitignore` daalo, phir share.streamlit.io par app banao.


## REPO: gadbadpakdo
# GadbadPakdo

Find stock, cash and data entry mismatches in a local business's records, with row-level proof.

**Live demo:** https://gadbadpakdo.streamlit.app/

## The problem

Small businesses often match stock, supplier bills and daily cash by hand. A shortage can go unnoticed, and finding the exact day and item takes time.

## What it does

- Upload CSV, XLSX, XLS, XLSB or ODS files and confirm the column mapping
- Checks stock balance, short deliveries, cash/UPI gaps, unusual sales and entry errors
- Shows the date, item, calculation and file row for each mismatch
- Chat about the findings (with a Groq API key)
- Download the report as CSV, or share a text summary through WhatsApp or Gmail

## Try it

1. Open the live demo and turn on **Sample kirana data dekho**.
2. To use AI features, paste your own Groq API key in the sidebar.

## How it works

The pipeline has 10 named steps ("agents"):

| Step       | Role                                           | Type                |
| ---------- | ---------------------------------------------- | ------------------- |
| Column     | Maps file columns                              | Rules, LLM fallback |
| Head       | Starts the checks                              | Rules               |
| Maal-aavak | Bill vs received quantity                      | Rules               |
| Sale       | Unusual sales                                  | Rules               |
| Stock      | Expected vs counted stock                      | Rules               |
| Cash       | Sale amount vs cash + UPI                      | Rules               |
| Entry      | Missing, duplicate and broken entries          | Rules               |
| Pattern    | Repeated item, shift or supplier               | Rules               |
| Checker    | Keeps findings that have a valid row and proof | Rules               |
| Report     | Writes the summary                             | Rules               |

The mismatch checks are deterministic code. The LLM is used for column mapping (when needed) and chat.

## Data format

One row per day per item (or per shift).

- Required: `date, item, opening, received, sold, closing`
- Optional: `billed, rate, cash, upi, shift, supplier`

## Testing

On a self-built sample dataset with 6 planted errors, all 6 were detected. This is a small synthetic test, not a measure of accuracy on real business data.

## Run locally

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Privacy

With AI turned on, column names, chat messages, item names and finding details are sent to Groq. Do not upload real business data to the public demo without the owner's permission.

## Limitations

- No photo or PDF upload yet
- No raw material to finished goods ratio for factories
- A mismatch is a lead to check, not proof of wrongdoing

## Tech stack

Python, pandas, NumPy, Streamlit, Plotly, Groq LLM


## REPO: bahi-ai
# 📒 BahiAI

Turn register photos into a checked digital ledger with dashboards.

**🚀 Live app:** https://bahi-ai.streamlit.app

## Features

- Reads register pages from photos, screenshots and PDFs using a vision AI model
- Also accepts Excel and CSV files
- Templates: petrol pump sale, petrol pump shift, udhaar khata, or any register
- You verify and edit every entry before saving
- Cleans messy data and removes duplicate rows
- Dashboard with charts by staff, fuel, pump and hour
- Compares the total written in the register with the actual total
- Download as Excel, CSV or original files, and share a summary on WhatsApp

## How to use

1. Open the live app and pick your register type.
2. To read photos, paste a free Groq API key in the sidebar.
3. Upload, press **Padho**, check the entries and approve.

No key? Click **Demo data se dekho**.

## Run locally

    pip install -r requirements.txt
    python test_core.py
    python -m streamlit run app.py

## Tech stack

Python, Streamlit, Pandas, Plotly, Pillow, Groq

## Limitations

- AI can misread handwriting, so always check the entries.
- Data is kept only for the current session. Download your Excel.
- No login or database yet.
- Photos are sent to Groq for reading.


## REPO: sheetdoctor-ai
# 🩺 SheetDoctor AI

Find problems in messy Excel/CSV files, approve the fixes and download a clean file.

**Live demo:** https://sheetdoctor-ai.streamlit.app

## Features

- Health score with a cell-level problem report
- Fixes for extra spaces, duplicate and empty rows, number and date formats, and capitalisation
- Nothing changes without your approval
- AI spelling suggestions, applied only after approval
- Data rules in Hindi, Hinglish or English
- Save fixes as a recipe and reuse it on next month's file

## How it works

Upload → Diagnose → Approve → Download

The LLM turns rules into JSON and suggests spellings. All data checks and edits are done by pandas.

## Privacy

- Rule check sends only column names and your rule to the LLM.
- Spelling fix is opt-in and sends the unique values of the chosen column.

## Tech stack

Python, Streamlit, pandas, openpyxl, Groq

## Run locally

```bash
git clone https://github.com/paramcgwala-crypto/sheetdoctor-ai.git
cd sheetdoctor-ai
pip install -r requirements.txt
python test_cleaner.py
python -m streamlit run app.py
```

AI features need a Groq API key, entered in the sidebar.

## Limitations

- Reads the first sheet only
- Excel formulas and formatting are not kept
- Dates are read day first


## REPO: redline-ai-code-reviewer
# Redline: AI Code Reviewer

Git diff ya GitHub pull request ka link do, AI bugs ko line number, wajah aur fix ke saath batata hai.

**Live demo:** https://redline-code-reviewer.streamlit.app (password protected)

## Features

- Diff paste karke ya GitHub PR link se review
- Bug wali line ke neeche note, High / Medium / Low count ke saath
- Review ko Markdown report me download
- PR pe comments post karne ka option (button ya `--post`)

## Tech stack

Python 3.10+, Streamlit, Groq API (`openai/gpt-oss-120b`), GitHub REST API

## Local setup

1. `.env.example` ko `.env` naam se copy karo aur `GROQ_API_KEY` daalo.
2. `pip install -r requirements.txt`
3. `python -m streamlit run app.py`

Terminal se: `python reviewer.py changes.diff` ya `python reviewer.py <PR-link> --post`

## Deploy (Streamlit Community Cloud)

Main file `app.py` rakho aur Advanced settings > Secrets me ye daalo:

```toml
GROQ_API_KEY = "your-key"
APP_PASSWORD = "long-password"
```

`GITHUB_TOKEN` tabhi daalo jab PR pe comment chahiye, aur sirf zaroori repo ki permission do.

## Results

`python eval.py` 30 planted bugs aur 10 saaf snippets check karta hai.

| Run | Bugs caught | False alarms                              |
| --- | ----------- | ----------------------------------------- |
| 1   | 30/30       | 4 (verify nahi kiye)                      |
| 2   | 30/30       | 1 (saaf snippets me; buggy snippets pe 0) |

Run 2 ka saaf wala hissa network error ke baad alag se chalaya gaya. AI ke jawab har run me badal sakte hain.

Test set chhota aur khud banaya hua hai (kuch snippets me hint wale comments hain), isliye real PR par accuracy kam ho sakti hai.

## Design

- Sirf added lines ki findings rakhi jaati hain, taaki galat line number na aaye.
- Common secrets AI ko bhejne se pehle mask hote hain (best effort, guarantee nahi).
- PR comment apne aap nahi jata; button ya `--post` se hi jata hai.

## Limitations

- Groq free plan ki wajah se bade diff reject hote hain.
- Ye human review ki jagah nahi leta.

Private code bina permission AI ko mat bhejo.


## REPO: rag-pdf-chat
# PDFPilot AI

Ask questions about any text PDF and get answers with page numbers.

**Live demo:** https://pdfpilot-ai.streamlit.app

## Features

- Upload a PDF and chat with it
- Answers cite page numbers
- Says so when the answer is not found in the document

## How it works

PDF → text chunks → embeddings (bge-small) → FAISS search → Groq LLM

## Tech stack

Python, Streamlit, FAISS, bge-small embeddings, Groq

## Run locally

```bash
git clone https://github.com/paramcgwala-crypto/rag-pdf-chat.git
cd rag-pdf-chat
pip install -r requirements.txt
streamlit run app.py
```

Add your Groq API key in the sidebar or in Streamlit secrets as `GROQ_API_KEY`. Never commit keys.

## Limitations

Text-based PDFs only (no scanned PDFs). Works best with English.


## REPO: job-agent
# Job Agent

AI assistant that reads a resume, finds jobs in India (Google Jobs via SerpApi),
scores each match with a model on Groq, writes cover letters and tracks applications.
It can help fill application forms locally. Submission always stays with the user.

## Tech stack

Python, Streamlit, Groq LLM, SerpApi, pypdf, Playwright

## Run

    pip install -r requirements.txt
    playwright install chromium   # local auto-fill only
    streamlit run app.py

## Deploy (Streamlit Community Cloud)

1. Push this folder to GitHub.
2. share.streamlit.io > Create app > pick the repo, main file app.py.
3. Advanced settings > Secrets:

   GROQ_API_KEY = "your_groq_key"
   SERPAPI_KEY = "your_serpapi_key"
   APP_PASSWORD = "your_password"


## REPO: insightpilot-ai
# 📊 InsightPilot AI

Upload an Excel, CSV, TSV or JSON file and explore it with interactive dashboards.

**🚀 Live app:** https://insightpilot-data.streamlit.app

## Features

- Detects number, date and text columns automatically
- Lets you pick the Excel sheet and the heading row
- Dashboard with KPI cards, trends, donut, treemap and heatmap
- Advanced analysis: Pareto, waterfall, sunburst, funnel, violin and bubble charts
- Click a bar to filter the dashboard
- Cleans mixed capital letters and can remove repeated rows
- Search, filter and download the cleaned data

## How to use

1. Open the live app.
2. Upload your file from the sidebar.
3. Choose a measure and a group in the Dashboard tab.

## Run locally

    pip install -r requirements.txt
    python -m streamlit run app.py

## Tech stack

Python, Streamlit, Pandas, Plotly

## Limitations

- PDF and image files are not supported.
- Very large files may be slow or fail on free hosting.
- Automatic column detection can be wrong, so check totals before relying on them.
