# 🚨 BMKG Disaster & Extreme Weather Early Warning System

[![BMKG Early Warning Docker Pipeline](https://github.com)](https://github.com)
[![DevOps Runbook Docs](https://shields.io)](https://github.io)
![Docker](https://shields.io)


> 📖 **[Buka Dokumentasi & DevOps Recovery Runbook (Bilingual ID / EN) ↗](https://github.io)**


An automated, containerized DevOps & Cloud monitoring pipeline that tracks real-time earthquake data and extreme weather alerts from **BMKG (Indonesian Agency for Meteorology, Climatology, and Geophysics)** and delivers instant notifications via **Telegram**.

## 🏗️ Architecture & Tech Stack
* **Language:** Python 3.11 (`requests`, `xml.etree.ElementTree`, `json`)
* **Containerization:** Docker (`python:3.11-slim`)
* **CI/CD & Scheduling:** GitHub Actions (Cron every 15 minutes + Manual Trigger)
* **Data Sources:** 
  * BMKG Open Data Earthquake API (`autogempa.json`)
  * BMKG Nowcast Extreme Weather RSS/CAP Feed
* **Notification Channel:** Telegram Bot API

## 🛡️ DevOps & Engineering Highlights

| Practice | Implementation |
| :--- | :--- |
| **Containerization** | Encapsulated runtime dependencies inside a lightweight `python:3.11-slim` Docker image for environment parity. |
| **DevSecOps** | Zero hardcoded credentials; sensitive tokens (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) are injected securely via GitHub Secrets. |
| **Idempotency** | Stateful JSON tracking (`state.json`) prevents duplicate alert spam across scheduled runs. |
| **GitOps Pattern** | Automated state persistence using `github-actions[bot]` commits back to the repository. |
| **Zero-Cost Serverless** | Runs 24/7 on GitHub Actions free tier with minimal compute footprint. |

## 🚀 Running Locally with Docker

1. **Build the Docker image:**
   ```bash
   docker build -t bmkg-alert-bot:latest .
   ```

2. **Run the container:**
   ```bash
   touch state.json
   docker run --rm \
     -e TELEGRAM_BOT_TOKEN="your_bot_token" \
     -e TELEGRAM_CHAT_ID="your_chat_id" \
     -e TARGET_PROVINCE="Jawa Barat" \
     -v "\$(pwd)/state.json:/app/state.json" \
     bmkg-alert-bot:latest
   ```
