# Papertrail Help Desk

A Python and Streamlit app that searches a fictional shop's FAQ, drafts a support reply with clickable sources, and queues questions that need a person. It includes 15 FAQ articles and three tickets you can try from the interface.

## Run the demo on Windows

Extract the ZIP, open PowerShell inside the `ai-help-desk` folder, and run these commands with Python 3.11 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The app opens in your browser. Click **Track a shipment** and **Analyze ticket** to see an editable draft with a source link. Try **Needs review** to see an unmatched ticket in the **Review queue** tab. The queue is saved in a local SQLite file and persists when you restart the app.

## Enable the OpenAI API

With an OpenAI API key, set the environment variable in PowerShell before starting Streamlit. Use a placeholder in shared screenshots and keep the actual key out of source files and Git. Live mode sends the ticket text and up to three FAQ articles to OpenAI, so use fictional tickets for the demo.

```powershell
$apiKey = Read-Host 'Paste your OpenAI API key' -AsSecureString
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', $apiKey).Password
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Select **OpenAI API** under **Drafting mode** before clicking **Analyze ticket**. The default model is `gpt-6-luna`. You can set `OPENAI_MODEL` to another Responses API model that supports structured outputs. [OpenAI quickstart](https://developers.openai.com/api/docs/quickstart) · [GPT-6 Luna model reference](https://developers.openai.com/api/docs/models/gpt-6-luna)

If live mode shows an HTTP error, look beneath the error box for the provider's diagnostic. HTTP 400 means OpenAI rejected the request. The detail can identify a parameter or project setting to check. [OpenAI API error guide](https://developers.openai.com/api/docs/guides/error-codes)

## How it works

1. `helpdesk.py` ranks FAQ articles using exact phrases and shared words. If there are no matches, the ticket goes straight to review.
2. Demo mode builds a template reply from the highest-ranked article. Live mode makes one HTTP `POST` to the OpenAI Responses API and requests a JSON reply with source IDs. [Structured Outputs guide](https://developers.openai.com/api/docs/guides/structured-outputs)
3. The app checks that cited IDs were among the articles it sent and builds the links itself. A draft with invalid citations, or a question the model flags as unsupported, goes to review. You can edit the draft before using it.

## Run the evaluation

```powershell
python evaluate.py
```

The script checks whether the intended article ranks first or in the top three on 15 answerable tickets. It also measures no-match routing on five out-of-scope tickets. These are small, hand-written examples. The script measures retrieval and routing. To measure reply quality, run the live mode and compare each claim in the draft with its cited article.
