<div align="center">

# 🌿 EcoSaksham

### *Empowering Communities for a Cleaner India*

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com)
[![Android](https://img.shields.io/badge/Android-APK-3DDC84?style=for-the-badge&logo=android&logoColor=white)](./APK_BUILD_GUIDE.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](./LICENSE)

> A full-featured, role-based **Waste Management Community Platform** built with **Python Flask**, **SQLite** & **Bootstrap 5** — connecting Residents, BMC Workers, and NGOs for cleaner, smarter cities.

</div>

---

<!-- ARCH-OVERVIEW:START -->
## 🏗️ Architecture at a Glance

**Live app:** [ecosaksham.onrender.com](https://ecosaksham.onrender.com) (Render free tier, may take ~30 s to wake) · Android APK in `android-app/`

### Architecture diagram

```mermaid
flowchart LR
    R["Residents"] --> UI
    W["BMC workers"] --> UI
    N["NGOs"] --> UI
    UI["Flask templates · Bootstrap 5<br/>Leaflet map · Chart.js<br/>Android WebView app"] --> APP["Flask app (app.py)<br/>role-based routes · REST APIs"]
    APP --> DB[("SQLite<br/>complaints · responses · forum · scores · badges")]
    APP --> UP[("uploads/<br/>photos · audio · video")]
    APP <--> SIO["Flask-SocketIO<br/>community chat · live updates"]
    APP --> PDF["ReportLab<br/>impact reports"]
    APP --> VA["Voice assistant<br/>keyword FAQ matcher"]
```

### Basic workflow

1. A **resident** files a complaint with a photo or voice note; GPS location is attached automatically.
2. **BMC workers** see complaints for their ward, reply with photos, video or voice, and update the status. Residents rate the result.
3. Workers earn points for quick resolution, attendance and good feedback, which feed a daily **scorecard**, badges and a leaderboard.
4. **NGOs** monitor all wards on a map and charts, schedule meetings and generate PDF **impact reports**.
5. A community forum, live chat (Socket.IO), learning modules and a voice assistant keep residents involved.

### Tech stack

| Layer | Technologies |
|---|---|
| Backend | Python, Flask, Flask-SocketIO, eventlet, Werkzeug, Gunicorn |
| Database | SQLite |
| Frontend | Jinja templates, Bootstrap 5, JavaScript, Leaflet (maps), Chart.js |
| Reports | ReportLab (PDF) |
| Mobile | Android WebView app |
| Hosting | Render (`render.yaml`, `Procfile`) |

### Algorithms

| Technique | Purpose |
|---|---|
| **Weighted performance scoring** | Daily and weekly worker score = quick-resolution + attendance + feedback points |
| **Gamification rules** | Points, daily badges, leaderboards and "top of the week" |
| **Geo heat/spot map** | Plots complaint locations by ward |
| **Keyword-matching assistant** | Answers waste questions (segregation, compost, plastic, e-waste) |

No machine-learning model is used.
<!-- ARCH-OVERVIEW:END -->

## 📋 Table of Contents

- [✨ Features](#-features)
- [🛠️ Tech Stack](#️-tech-stack)
- [🚀 Quick Start](#-quick-start)
- [👥 User Roles](#-user-roles)
- [🔐 Demo Accounts](#-demo-accounts)
- [📱 Android APK](#-android-apk)
- [📁 Project Structure](#-project-structure)
- [👨‍💻 Team](#-team)

---

## ✨ Features

### 🏘️ For Residents
- 📸 **Photo & Voice Complaints** — Report waste issues with images or audio recordings
- 📍 **GPS Location Tagging** — Auto-attach location to every complaint
- 🏆 **Leaderboard & Gamification** — Earn points for active civic participation
- 📚 **Learning Modules** — Interactive eco-awareness content
- 💬 **Community Forum** — Discuss local issues and share solutions
- 🎙️ **Voice Assistant & TTS** — Accessibility-first design with speech support

### 🏗️ For BMC Workers
- 📋 **Complaint Dashboard** — View, filter, and manage all ward complaints
- 📷 **Rich Media Responses** — Reply with photos, videos, or voice notes
- 🔄 **Status Updates** — Real-time complaint resolution tracking
- 📅 **Meeting Scheduler** — Coordinate field and community meetings
- 📊 **Analytics Charts** — Visual stats on ward performance

### 🤝 For NGOs
- 🔭 **City-wide Oversight** — Monitor across multiple wards
- 📈 **Ward Statistics** — Deep-dive into area-specific waste data
- 📝 **Impact Reports** — Generate and export community impact summaries
- 🗣️ **Forum Monitoring** — Moderate and engage in community discussions
- 🗓️ **Meeting Management** — Schedule and track inter-stakeholder meetings

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.8+, Flask 2.x |
| **Database** | SQLite 3 (WAL mode) |
| **Frontend** | Bootstrap 5, Vanilla JS |
| **Auth** | Session-based with role guards |
| **Media** | Supports image, audio & video uploads (up to 50 MB) |
| **PWA** | Service Worker + Web Manifest |
| **Mobile** | Android WebView wrapper (Kotlin) |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/karthikj30/EcoSaksham.git
cd EcoSaksham

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

> 🌐 Open your browser at **http://localhost:5000**

---

## 👥 User Roles

```
EcoSaksham
├── 🏘️  Resident   — Report issues, track status, earn rewards
├── 🏗️  BMC Worker — Resolve complaints, update statuses
└── 🤝  NGO        — Oversight, reports, stakeholder coordination
```

---

## 🔐 Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| 🏘️ Resident | `resident@demo.com` | `demo123` |
| 🏗️ BMC Worker | `bmc@demo.com` | `demo123` |
| 🤝 NGO | `ngo@demo.com` | `demo123` |

---

## 📱 Android APK

EcoSaksham ships with a ready-to-build Android project:

- 📂 Android project: [`android-app/`](./android-app/)
- 📖 Step-by-step guide: [`APK_BUILD_GUIDE.md`](./APK_BUILD_GUIDE.md)

The Android app is a **Kotlin WebView wrapper** — build it with Android Studio and install directly on any Android device.

---

## 📁 Project Structure

```
EcoSaksham/
├── app.py                  # Flask application & routes
├── requirements.txt        # Python dependencies
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── landing.html
│   ├── login.html
│   ├── register.html
│   ├── bmc.html
│   └── ngo.html
├── static/
│   ├── css/style.css       # Custom styles
│   ├── js/script.js        # Frontend logic
│   ├── icons/              # PWA icons
│   ├── manifest.json       # PWA manifest
│   └── sw.js               # Service Worker
├── uploads/                # User-uploaded media
├── android-app/            # Android WebView project (Kotlin)
└── APK_BUILD_GUIDE.md      # Android build instructions
```

---

## 👨‍💻 Team

<div align="center">

**Built with ❤️ for India**

| Name | GitHub | LinkedIn |
|------|--------|----------|
| **Karthik Janardhan** | [![GitHub](https://img.shields.io/badge/GitHub-karthikj30-181717?style=flat&logo=github)](https://github.com/karthikj30) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/karthik-janardhan-73a8b12a8/) |
| **Anushka Kotal** | [![GitHub](https://img.shields.io/badge/GitHub-anu07718-181717?style=flat&logo=github)](https://github.com/anu07718) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/anushka-kotal-ab20a22b7/) |
| **Riya Vishwakarma** | [![GitHub](https://img.shields.io/badge/GitHub-Riya--1106-181717?style=flat&logo=github)](https://github.com/Riya-1106) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/riya-vishwakarma-2540a52b7/) |
| **Stash Lopes** | [![GitHub](https://img.shields.io/badge/GitHub-stashlop-181717?style=flat&logo=github)](https://github.com/stashlop) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/stash-lopes-176068333/) |

</div>

---

<div align="center">

*🌿 EcoSaksham — Because a Cleaner India Starts with Us 🇮🇳*

</div>
