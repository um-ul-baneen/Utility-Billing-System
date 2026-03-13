# ⚡ Utility Billing System

A full-stack web application built with **Flask** for managing utility bills (electricity, water, gas). It supports user and admin portals, PDF bill generation, email notifications, and AI-powered personalized alerts.

---

## 🚀 Features

- **User Portal** – Register, log in, view bills, pay bills, and download PDF bills
- **Admin Portal** – Search users, upload bills, and send notifications
- **PDF Bill Generation** – Auto-generates formatted electricity, water, and gas bill PDFs
- **Email Notifications** – Sends bill summaries and payment confirmations via Gmail SMTP
- **AI-Powered Notifications** – Generates personalized alerts based on bill status using OpenAI
- **Notification Scheduler** – Background scheduler to automatically notify users
- **Google Generative AI** – Integrated for additional AI capabilities

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Database | SQLite |
| PDF Generation | pdfkit + wkhtmltopdf |
| Email | smtplib (Gmail SMTP) |
| AI | OpenAI API, Google Generative AI |
| Frontend | HTML, Tailwind CSS |

---

## 📁 Project Structure

```
Utility_system/
├── run.py                        # App entry point
├── requirements.txt              # Python dependencies
├── database/
│   └── utility_bills.db         # SQLite database
└── app/
    ├── __init__.py               # App factory
    ├── notification_scheduler.py # Background notification scheduler
    ├── routes/
    │   ├── auth_routes.py        # Login, register, logout
    │   ├── user_routes.py        # User dashboard, billing, payments
    │   ├── admin_routes.py       # Admin dashboard, bill upload
    │   └── ui_routes.py          # UI pages
    ├── models/
    │   ├── user_model.py         # User DB operations
    │   └── bill_model.py         # Bill DB operations
    ├── services/
    │   ├── billing_service.py    # Bill creation logic
    │   └── notification_service.py # Email sending logic
    ├── utils/
    │   ├── db.py                 # Database connection
    │   └── ai_engine.py          # AI notification generation
    ├── templates/                # HTML templates
    │   ├── dashboard.html
    │   ├── login.html
    │   ├── register.html
    │   ├── paybill.html
    │   ├── notifications.html
    │   ├── electricity_bill.html
    │   ├── water_bill.html
    │   └── gas_bill.html
    └── static/
        └── css/tailwind.css
```

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.8+
- [wkhtmltopdf](https://wkhtmltopdf.org/downloads.html) installed on your system

### 1. Clone the repository

```bash
git clone https://github.com/Muhammad-Ahmed-Rayyan/Utility-Billing-System.git
cd Utility-Billing-System
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example file and fill in your values:

```bash
cp app/.env.example.env app/.env
```

Edit `app/.env`:

```env
GOOGLE_API_KEY=your_google_api_key
OPENAI_API_KEY=your_openai_api_key
FLASK_SECRET_KEY=your_random_secret_key
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_gmail_app_password
```

> **Note:** For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833), not your regular Gmail password.

### 4. Run the application

```bash
python run.py
```

The app will be available at `http://localhost:5000`

---

## 🔑 Default Credentials

| Role | ID | Password |
|------|----|----------|
| Admin | `admin` | `admin123` |
| User | *(assigned user_id)* | `1234` *(default, change after login)* |

---

## 📧 Email Setup

This project uses Gmail SMTP. To enable email:

1. Enable **2-Step Verification** on your Google account
2. Generate an **App Password** at https://myaccount.google.com/apppasswords
3. Set `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` in your `.env` file

---

## 📄 PDF Generation

PDF bills require **wkhtmltopdf** installed:

- **Windows:** Download from https://wkhtmltopdf.org/downloads.html and install to `C:\Program Files\wkhtmltopdf\`
- **macOS:** `brew install wkhtmltopdf`
- **Linux:** `sudo apt-get install wkhtmltopdf`
