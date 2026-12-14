# Deployment Guide

## 1. Overview

This guide explains how to install and run the Steam Reviews Classification application in a local development environment.

The application consists of:

- A React frontend built with Vite.
- A FastAPI backend.
- A trained TF-IDF vectorizer and LinearSVC model.

## 2. Prerequisites

Install the following tools:

- Python 3.10 or later.
- Node.js and npm.
- Git.

## 3. Clone the Repository

```bash
git clone https://github.com/zahrae12/steam-reviews-classification.git
cd steam-reviews-classification
```

## 4. Backend Setup

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Verify that the following model artifacts exist:

- `models/svm_model.pkl`
- `models/tfidf_vectorizer.pkl`
- `models/config.json`

## 5. Start the Backend

From the project root:

```bash
python -m uvicorn app.main:app --reload
```

The API runs at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## 6. Frontend Setup

Open a second terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend runs at:

http://localhost:5173

## 7. API Configuration

The frontend sends prediction requests to:

`http://127.0.0.1:8000/predict`

The backend CORS configuration currently allows:

`http://localhost:5173`

If the frontend or backend addresses change, update the corresponding configuration.

## 8. Application Workflow

1. Start the FastAPI backend.
2. Start the React frontend.
3. Open the frontend in a browser.
4. Enter a Steam review.
5. Submit the review for classification.
6. View the predicted recommendation label and decision score.

## 9. Troubleshooting

| Problem | Possible solution |
|---|---|
| Python dependencies missing | Run `python -m pip install -r requirements.txt` |
| Frontend dependencies missing | Run `npm install` inside `frontend/` |
| API connection failure | Verify that the backend is running |
| CORS error | Check the allowed frontend origin in `app/main.py` |
| Model files not found | Verify that all three artifacts exist in `models/` |
| Port already in use | Stop the process using the port or configure another port and update the frontend API URL and CORS settings |

## 10. Deployment Notes

This guide covers local deployment for development and demonstration purposes.

The application has been tested locally. Public hosting, production server configuration, HTTPS, and production security settings have not yet been configured.