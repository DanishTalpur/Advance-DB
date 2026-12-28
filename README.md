# AI and Human Creativity — WhatsApp Document Assistant

Advanced Database Management Systems Lab | Python 3.12 | Windows CMD

A document question-answering service that uses semantic search over three Markdown documents about AI and human creativity. Ask questions through a REST API or WhatsApp and receive a relevant passage with its source filename.

No LLM API key is required. This is retrieval-based QA, not full generative RAG.

## Architecture

```mermaid
flowchart LR
    W[WhatsApp] --> T[Twilio Sandbox]
    T --> N[ngrok HTTPS tunnel]
    N --> A[FastAPI POST /whatsapp]
    Q[Swagger or REST client] --> B[POST /ask]
    A --> R[Shared retrieval function]
    B --> R
    R --> E[all-MiniLM-L6-v2]
    E --> C[ChromaDB cosine search]
    C --> R
    R --> A
    R --> B
    A --> T
    T --> W
```

## Repository

```text
creativity-whatsapp/
├── app.py                  # FastAPI and signed WhatsApp webhook
├── vector_database.py      # Markdown loading and ChromaDB retrieval
├── docs/                   # Your original three knowledge documents
│   ├── ai_creative_technologies.md
│   ├── human_ai_collaboration.md
│   └── ethics_and_future_of_creativity.md
├── guides/
│   └── WhatsApp_AI_Creativity_Lab_Guide.pdf
├── tests/
│   └── test_retrieval.py
├── requirements.txt
├── setup.cmd
├── run.cmd
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .env.example
└── README.md
```

The PDF is the earlier guide; its combined app.py is now organized into two files in this repository. **Use this README and the included code rather than recopying the code from the PDF.** The old Lab 4 script is not required for this standalone implementation. Your original vector-db folder stays untouched.

## 1. Installation on Windows

Extract the ZIP. Open CMD and enter the extracted folder (adjust the location if needed):

```cmd
cd /d "%USERPROFILE%\Downloads\creativity-whatsapp"
```

If you are still installing packages in your existing `vector-db` virtual environment, let that command finish. You can reuse that environment rather than downloading everything twice:

```cmd
C:\Users\Technezo\Downloads\vector-db\venv\Scripts\activate.bat
python --version
python -m pip install -r requirements.txt
python -m pip check
```

The Python version should be 3.12.x. If you want a new environment inside this repository instead, use:

```cmd
py -0p
setup.cmd
venv\Scripts\activate
```

If Python 3.12 is missing, install it first via `winget install -e --id Python.Python.3.12`, then reopen CMD. The setup script creates a Python 3.12 venv and installs CPU PyTorch and the dependencies. Avoid Python 3.15 because packages may not have compatible wheels.

Manual alternative to setup.cmd:

```cmd
py -3.12 -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

Check the installation:

```cmd
python -c "import chromadb, sentence_transformers, fastapi, twilio; print('OK')"
python -m unittest discover -s tests -v
```

## 2. Start and test the REST API

In terminal A, with your environment active:

```cmd
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Alternatively, run `run.cmd` if you created the environment inside this repository. The first startup downloads the embedding model. The service reads 15 heading-based sections, stores them in the on-disk collection `chroma_creativity`, and rebuilds that collection on restart. Wait for the startup message before proceeding.

Open:

- http://127.0.0.1:8000/ — status and indexed section count.
- http://127.0.0.1:8000/docs — Swagger UI for API testing.

| Method | Route | Purpose |
| --- | --- | --- |
| GET | / | Server health and document count |
| POST | /ask | JSON question and source-grounded retrieval |
| POST | /whatsapp | Twilio signed form webhook; returns TwiML |

In Swagger, expand POST /ask, click Try it out, and enter:

```json
{"question": "Can artificial intelligence experience emotions?"}
```

Click Execute. A successful response contains `answer`, `source`, and `similarity`. For example, the relevant passage may come from human_ai_collaboration.md; the actual score depends on the model.

Or use terminal B:

```cmd
curl.exe http://127.0.0.1:8000/
curl.exe -X POST http://127.0.0.1:8000/ask ^
 -H "Content-Type: application/json" ^
 -d "{\"question\":\"How can AI help writers?\"}"
```

## 3. Set up WhatsApp with Twilio

1. Create or sign into an account at https://www.twilio.com/try-twilio and complete any required account verification.
2. Open the Twilio Console and find Try WhatsApp / WhatsApp Sandbox under Messaging. Activate the sandbox if required.
3. The console supplies its sandbox phone number and a unique join phrase. Send that exact phrase to the number from your personal WhatsApp. Wait for the confirmation. Each participating phone must join.
4. Find your Twilio Auth Token in the account credentials. Do not paste it into code, GitHub or screenshots. The account SID is not needed to return TwiML.
5. Leave terminal A running while you establish the tunnel.

See the [official WhatsApp Sandbox instructions](https://www.twilio.com/docs/whatsapp/sandbox). Sandbox eligibility, account requirements, and pricing depend on your account.

## 4. Expose your local API through ngrok

Follow the Windows setup instructions at https://ngrok.com/download, install ngrok and sign up for an account. Copy your authtoken from the ngrok dashboard.

In terminal B:

```cmd
ngrok config add-authtoken YOUR_NGROK_AUTHTOKEN
ngrok http 8000
```

Leave this terminal running. Copy its actual HTTPS forwarding address. Append `/whatsapp` to it. For example (do not use this placeholder as-is):

```text
https://YOUR-NGROK-HOST/whatsapp
```

Go back to terminal A. Stop Uvicorn with Ctrl+C and set your actual credentials before restarting it:

```cmd
set "TWILIO_AUTH_TOKEN=YOUR_ACTUAL_AUTH_TOKEN"
set "PUBLIC_WEBHOOK_URL=https://YOUR-NGROK-HOST/whatsapp"
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

The example environment file is reference only; it is not automatically loaded. The two `set` commands apply to the current CMD session.

## 5. Configure the webhook and test

1. Return to the Twilio WhatsApp Sandbox settings.
2. Enter the full public address in **When a message comes in**.
3. Select **HTTP POST**, save the settings, and wait until the local server finishes indexing.
4. Send a question from your joined phone, such as "Can AI experience emotions?"
5. Check your WhatsApp conversation for the answer and source. Terminal A should log a successful POST /whatsapp.

The webhook URL must exactly match the public URL in your environment variable. The webhook validates Twilio's request signature before searching documents. If ngrok provides a different address later, change both the Twilio webhook and the environment variable, then restart Uvicorn.

The demo publishes the local REST API through the temporary tunnel, including /ask; it is not authenticated. Use only these non-sensitive educational documents. Stop ngrok after the demo. Do not deploy publicly as-is.

## 6. Optional Docker

Docker is not necessary for this activity. Complete the native Windows setup first; Docker takes extra disk space and needs virtualization / WSL 2. If your instructor specifically asks for containers, follow https://docs.docker.com/desktop/setup/install/windows-install/ to confirm your Windows version is supported.

Install and start Docker Desktop if needed:

```cmd
wsl --status
wsl --update
winget install -e --id Docker.DockerDesktop
docker version
```

If WSL is missing, run `wsl --install` in an administrator terminal and reboot if prompted. Open Docker Desktop and wait for its Linux-container engine.

Stop native Uvicorn to release port 8000. Keep the tunnel running and set the two webhook environment variables shown above in the current terminal. From the repository directory:

```cmd
docker build -t creativity-api .
docker run --name creativity-api -p 127.0.0.1:8000:8000 ^
 -e TWILIO_AUTH_TOKEN -e PUBLIC_WEBHOOK_URL ^
 -v creativity_data:/app/chroma_creativity ^
 -v creativity_models:/root/.cache/huggingface ^
 creativity-api
```

Repeat the REST and WhatsApp tests. The Docker volumes retain the database/cache between container recreations (the demo rebuilds the collection on startup).

Useful commands in a separate terminal:

```cmd
docker ps
docker logs creativity-api
docker stop creativity-api
docker start creativity-api
docker rm creativity-api
```

After changing source code, rebuild the image and recreate the container; after changing webhook settings, recreate it with new environment variables. Do not commit or embed secrets in the image.

## 7. Publish your own repository on GitHub (optional)

Install Git if necessary: `winget install -e --id Git.Git`. Restart CMD, then run these inside the extracted folder:

```cmd
git init
git add .
git status
git commit -m "Initial WhatsApp document assistant"
git branch -M main
```

If Git asks for identity, configure your own name and email with `git config user.name` and `git config user.email` followed by the quoted values.

Create a new empty GitHub repository (prefer private if your course requires it). Do not add a second README there. Copy its HTTPS URL, then:

```cmd
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace placeholders and authenticate with GitHub when prompted. This archive does not publish a repository automatically.

## 8. Questions to demonstrate

- How does AI generate visual art?
- Can machines experience emotions?
- What distinguishes human creativity from AI creativity?
- How can writers use artificial intelligence?
- What are ethical concerns about training data?
- How will AI affect creative employment?
- What is the capital of France? (Negative test: ideally rejected as irrelevant.)

## 9. Troubleshooting

| Symptom | Fix |
| --- | --- |
| ModuleNotFoundError | Activate the correct venv and install requirements inside it. |
| pip tries to compile NumPy | Confirm Python 3.12 and use the CPU PyTorch command. |
| Model download fails | Check internet / Hugging Face connectivity; wait for download. |
| No relevant information | Try another phrasing; inspect the 0.30 heuristic threshold in vector_database.py. |
| HTTP 403 from /whatsapp | Check exact public URL and Twilio Auth Token; do not disable signature validation. |
| HTTP 503 | Set both webhook environment variables and restart the app. |
| HTTP 404 | Make sure Twilio uses /whatsapp, method POST. |
| HTTP 502 from ngrok | Start the local server on port 8000 and wait for indexing. |
| No WhatsApp reply | Check sandbox membership, Twilio logs and ngrok inspector (usually http://127.0.0.1:4040). |
| Address already in use | Stop the other process/container using port 8000. |

## 10. Viva and submission

Capture the docs directory, successful startup, Swagger POST /ask response, webhook settings (hide secrets), actual WhatsApp replies, and server logs. Explain headings and chunks, 384-dimensional sentence embeddings, cosine distance versus similarity, the relevance threshold, GET and POST, JSON, and webhooks.

Model: all-MiniLM-L6-v2. Similarity = 1 - cosine distance. The cutoff of 0.30 is an empirical heuristic; it is neither probability nor guaranteed accuracy. The answer is retrieved text, not an LLM-generated synthesis.

Validation: Python syntax and four lightweight unit tests were checked; real vector embeddings, dependency installation, Docker and live Twilio delivery require testing on your machine.

## References

- https://www.twilio.com/docs/whatsapp/sandbox
- https://www.twilio.com/docs/whatsapp/quickstart
- https://www.twilio.com/docs/usage/webhooks/webhooks-security
- https://fastapi.tiangolo.com/
- https://docs.trychroma.com/
- https://ngrok.com/download
