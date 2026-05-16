# 🌐 Public URL Setup Guide

## Quick Setup with ngrok (Recommended)

### Step 1: Install ngrok
```bash
# Download from https://ngrok.com/download
# Or use package manager:

# Windows (Chocolatey)
choco install ngrok

# macOS (Homebrew)
brew install ngrok/ngrok/ngrok

# Linux (Snap)
snap install ngrok
```

### Step 2: Sign up and authenticate
```bash
# Sign up at https://dashboard.ngrok.com/signup
# Get your auth token from https://dashboard.ngrok.com/get-started/your-authtoken

# Authenticate
ngrok config add-authtoken YOUR_AUTH_TOKEN
```

### Step 3: Start your application
```bash
# Terminal 1: Start the backend API
python main.py
# API will run on http://localhost:8000

# Terminal 2: Start the dashboard
streamlit run dashboard.py
# Dashboard will run on http://localhost:8501
```

### Step 4: Create public URLs
```bash
# Terminal 3: Expose the API
ngrok http 8000
# You'll get a URL like: https://abc123.ngrok.io

# Terminal 4: Expose the dashboard
ngrok http 8501
# You'll get a URL like: https://xyz789.ngrok.io
```

### Step 5: Update dashboard configuration
Edit [`dashboard.py`](dashboard.py:23) and update the API URL:
```python
# Change from:
API_BASE_URL = "http://localhost:8000"

# To your ngrok URL:
API_BASE_URL = "https://abc123.ngrok.io"
```

### Step 6: Access your public URLs
- **API Documentation:** https://abc123.ngrok.io/docs
- **Dashboard:** https://xyz789.ngrok.io
- **Health Check:** https://abc123.ngrok.io/health

---

## Alternative: localtunnel

### Install and run
```bash
# Install
npm install -g localtunnel

# Expose API
lt --port 8000 --subdomain routeoptimizer-api

# Expose Dashboard
lt --port 8501 --subdomain routeoptimizer-dash
```

---

## Alternative: Cloudflare Tunnel (Free)

### Step 1: Install cloudflared
```bash
# Windows
# Download from https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/

# macOS
brew install cloudflare/cloudflare/cloudflared

# Linux
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb
```

### Step 2: Create tunnels
```bash
# Login
cloudflared tunnel login

# Create tunnel for API
cloudflared tunnel --url http://localhost:8000

# Create tunnel for Dashboard
cloudflared tunnel --url http://localhost:8501
```

---

## Production Deployment Options

### Option 1: Railway (Easiest)

1. **Sign up:** https://railway.app
2. **Install Railway CLI:**
   ```bash
   npm install -g @railway/cli
   ```
3. **Deploy:**
   ```bash
   railway login
   railway init
   railway up
   ```
4. **Get public URL:** Railway provides automatic HTTPS URLs

### Option 2: Render (Free Tier)

1. **Sign up:** https://render.com
2. **Create new Web Service**
3. **Connect GitHub repository**
4. **Configure:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python main.py`
5. **Deploy:** Automatic deployment on push

### Option 3: Heroku

1. **Install Heroku CLI:**
   ```bash
   # Windows
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   
   # macOS
   brew tap heroku/brew && brew install heroku
   ```

2. **Create Procfile:**
   ```
   web: python main.py
   ```

3. **Deploy:**
   ```bash
   heroku login
   heroku create routeoptimizer-pro
   git push heroku main
   ```

### Option 4: Docker + Cloud Run (GCP)

1. **Build Docker image:**
   ```bash
   docker build -t routeoptimizer-pro .
   ```

2. **Push to Google Container Registry:**
   ```bash
   gcloud auth configure-docker
   docker tag routeoptimizer-pro gcr.io/YOUR_PROJECT/routeoptimizer-pro
   docker push gcr.io/YOUR_PROJECT/routeoptimizer-pro
   ```

3. **Deploy to Cloud Run:**
   ```bash
   gcloud run deploy routeoptimizer-pro \
     --image gcr.io/YOUR_PROJECT/routeoptimizer-pro \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

---

## For Video Demo: Best Practices

### Recommended Approach
Use **ngrok** for the video demo because:
- ✅ Instant setup (< 2 minutes)
- ✅ Reliable and fast
- ✅ HTTPS by default
- ✅ No code changes needed
- ✅ Works behind firewalls

### Demo Checklist
- [ ] Start backend: `python main.py`
- [ ] Start dashboard: `streamlit run dashboard.py`
- [ ] Create ngrok tunnels for both ports
- [ ] Update dashboard API URL if needed
- [ ] Test public URLs before recording
- [ ] Keep ngrok terminals visible during demo

### URL Sharing
Include these in your video:
- **Live Demo:** https://your-app.ngrok.io
- **GitHub:** https://github.com/yourusername/RouteOptimizerPro
- **Documentation:** In README.md

---

## Troubleshooting

### ngrok connection refused
```bash
# Make sure your app is running first
python main.py

# Then start ngrok
ngrok http 8000
```

### Dashboard can't connect to API
```bash
# Update API_BASE_URL in dashboard.py to your ngrok URL
# Restart the dashboard
streamlit run dashboard.py
```

### CORS errors
The FastAPI app already has CORS enabled for all origins:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Already configured
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### ngrok session expired
```bash
# Free tier has 2-hour session limit
# Just restart ngrok to get a new URL
ngrok http 8000
```

---

## Security Notes

### For Demo/Development
- ngrok free tier is perfect
- URLs are temporary and random
- No sensitive data exposed

### For Production
- Use proper authentication
- Set up environment variables
- Use paid ngrok or proper hosting
- Enable rate limiting
- Add API key authentication

---

## Quick Start Commands

### Complete Setup (Windows PowerShell)
```powershell
# Terminal 1: Backend
python main.py

# Terminal 2: Dashboard  
streamlit run dashboard.py

# Terminal 3: Expose API
ngrok http 8000

# Terminal 4: Expose Dashboard
ngrok http 8501
```

### Complete Setup (macOS/Linux)
```bash
# Terminal 1: Backend
python main.py &

# Terminal 2: Dashboard
streamlit run dashboard.py &

# Terminal 3: Expose both (requires ngrok config)
ngrok start --all
```

---

## Video Demo URLs Template

Use this template in your video:

```
🌐 LIVE DEMO URLS

API Endpoint:
https://[your-ngrok-id].ngrok.io

Interactive Dashboard:
https://[your-ngrok-id].ngrok.io

API Documentation:
https://[your-ngrok-id].ngrok.io/docs

GitHub Repository:
https://github.com/yourusername/RouteOptimizerPro

---

Built for DevDay Bob Hackathon 2026 🏆
```

---

## Need Help?

- **ngrok docs:** https://ngrok.com/docs
- **Railway docs:** https://docs.railway.app
- **Render docs:** https://render.com/docs
- **Heroku docs:** https://devcenter.heroku.com

**Good luck with your demo! 🚀**