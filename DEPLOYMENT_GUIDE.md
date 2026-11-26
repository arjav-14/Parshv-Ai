# Parshv AI — 100% Free Public Deployment Guide
## Architecture: Hugging Face Spaces (Model Engine) + Render (Fullstack Web App)

This guide walks you through deploying Parshv AI to the public with **zero monthly costs** and **zero credit cards required**.

```
[ Public Users / Mobile / Telephony ]
                   │
                   ▼  HTTPS
┌────────────────────────────────────────────────────────┐
│  Render.com (Free Web Service)                         │
│  URL: https://parshv-ai-platform.onrender.com          │
│  • React Frontend (Landing Page, Voice Studio)         │
│  • User Authentication & API Key Management            │
│  • Quota Management & Automated Email Dispatcher       │
│  • Admin Console & Approval Workflows                  │
└──────────────────────────┬─────────────────────────────┘
                           │
                           │  Internal Forward (JSON)
                           ▼
┌────────────────────────────────────────────────────────┐
│  Hugging Face Spaces (Free 16 GB RAM Docker Microservice)
│  URL: https://<your-username>-parshv-tts.hf.space      │
│  • 316 MB Proprietary Acoustic Model Checkpoint        │
│  • Devanagari G2P & Vocoder Neural Pipelines           │
│  • 24 kHz Studio Audio & Low-Latency PCM Streaming     │
└────────────────────────────────────────────────────────┘
```

---

## Step 1: Deploy the Neural Model to Hugging Face Spaces (3 Minutes)

The dedicated files are already pre-packaged in [deploy/huggingface/](file:///c:/Users/arjav/Desktop/appa_tts/deploy/huggingface/).

1. Go to [huggingface.co](https://huggingface.co) and create a free account (or log in).
2. In the top right, click your profile picture and select **New Space**.
3. Fill in the details:
   * **Space Name**: `parshv-tts`
   * **License**: `mit` (or choose private/public)
   * **Select the Space SDK**: Choose **Docker** (Blank)
   * **Space Hardware**: Choose **CPU basic · 2 vCPU · 16 GB · Free**
4. Click **Create Space**.
5. Upload the contents of `deploy/huggingface/` to the Space:
   * **Option A (Via Git Clone)**:
     ```bash
     git clone https://huggingface.co/spaces/<YOUR-USERNAME>/parshv-tts
     # Copy all files from c:\Users\arjav\Desktop\appa_tts\deploy\huggingface\* into this cloned folder
     cd parshv-tts
     git add .
     git commit -m "Deploy Parshv Neural Engine"
     git push
     ```
   * **Option B (Direct Browser Upload)**:
     * In your Hugging Face Space, click **Files** -> **Add file** -> **Upload files**.
     * Drag and drop the files from `deploy/huggingface/` and click **Commit changes**.
6. Hugging Face will automatically build the Docker container and show **Running**.
7. In the top right of your Space, click the three dots (`...`) -> **Embed this Space** -> copy the **Direct URL**:
   ```text
   https://<your-username>-parshv-tts.hf.space
   ```

---

## Step 2: Deploy the Fullstack Web App to Render (2 Minutes)

Render connects to your GitHub repository and automatically deploys the frontend and API gateway using [render.yaml](file:///c:/Users/arjav/Desktop/appa_tts/render.yaml).

1. Go to [render.com](https://render.com) and create a free account.
2. Push your current project repository to your GitHub account:
   ```bash
   git add .
   git commit -m "Configure Render and Hugging Face deployment"
   git push origin main
   ```
3. On Render Dashboard:
   * Click **New +** -> **Web Service**.
   * Connect your GitHub repository.
4. Render will automatically detect `render.yaml` or you can verify:
   * **Runtime**: `Python`
   * **Build Command**: `pip install -r requirements.txt && npm --prefix frontend run build`
   * **Start Command**: `uvicorn api_server:app --host 0.0.0.0 --port $PORT --workers 1`
5. Under **Environment Variables**, set:
   * `HF_INFERENCE_URL`: Paste your Hugging Face Space URL (e.g. `https://<your-username>-parshv-tts.hf.space`)
   * `SMTP_USER`: `arjavbadjate1709@gmail.com`
   * `SMTP_PASSWORD`: `ahzqsayjreaohope`
   * `ADMIN_NOTIFICATION_EMAIL`: `arjavbadjate1709@gmail.com`
   * `ADMIN_SECRET_KEY`: `parshv_admin_master_secret_2026`
6. Click **Create Web Service**.
7. Render will build the React frontend and launch your FastAPI backend with a permanent public HTTPS address:
   ```text
   https://parshv-ai-platform.onrender.com
   ```

---

## Step 3: Keep Both Services Awake for Free (Optional, 1 Minute)

Free tiers on Render spin down after 15 minutes of inactivity. To ensure your website opens instantly 24/7 with zero cold starts:

1. Go to [uptimerobot.com](https://uptimerobot.com) (100% Free Forever).
2. Click **Add New Monitor**:
   * **Monitor Type**: `HTTP(s)`
   * **Friendly Name**: `Parshv AI Platform`
   * **URL (or IP)**: `https://parshv-ai-platform.onrender.com/v1/health`
   * **Monitoring Interval**: `Every 10 minutes`
3. Click **Create Monitor**.
4. UptimeRobot will ping your server every 10 minutes, keeping both Render and your Hugging Face Space active 24/7 at **zero cost**.
