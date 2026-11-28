<<<<<<< HEAD
# CampusKart – Local Prototype

A lightweight, from-scratch CampusKart prototype aligned with the project concept:
AI-assisted textbook discovery, campus book listings, peer-to-peer lending workflow,
student reputation, and a SHA-256 tamper-evident transaction ledger.

## No Docker required

This project runs locally using Python, Streamlit and SQLite. It does not require
Docker, a cloud database, an external website template, or an API key.

## Requirements

- Windows 10/11
- Python 3.10 or newer
- VS Code (optional)

## Run on Windows

1. Extract `CampusKart.zip`.
2. Open the extracted `CampusKart` folder in VS Code.
3. Open Terminal in that folder.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the current terminal:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

5. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Start CampusKart:

   ```powershell
   streamlit run app.py
   ```

7. Streamlit will open the app in your browser, usually at `http://localhost:8501`.

## Demo accounts

| Role    | Email                    | Password    |
| ------- | ------------------------ | ----------- |
| Admin   | admin@campuskart.local   | Campus@123  |
| Student | student@campuskart.local | Student@123 |

Change demo passwords and remove demo accounts before any real deployment.
The app creates `data/campuskart.db` automatically on first run.

## Features included

- Student registration and sign-in
- Password hashing with PBKDF2-HMAC-SHA256
- Book listing with title, author, subject, ISBN, description and condition
- Search and subject filtering
- Offline relevance ranking using local TF-IDF vectors and cosine similarity
- Borrow request, owner approval/decline and return workflow
- Basic reputation score update after a successful return
- SHA-256 hash-linked transaction ledger with integrity verification
- Simple admin role management

## Important implementation notes for the IEEE paper

- The current search implementation is a lightweight, fully local TF-IDF/cosine-similarity baseline. It is not Sentence-BERT. A Sentence-BERT model can be integrated later and evaluated against this baseline; no remote model/API is called by this version.
- ISBN is captured and searchable as book metadata, but this prototype does not call an external ISBN service.
- The transaction ledger is a local hash-linked audit log. It demonstrates tamper-evident chaining, not a decentralized blockchain network or Polygon smart contract.
- This is a classroom prototype, not production-ready. Before real use, add institutional email verification, stronger authorization checks, audit logging, backups, privacy controls, and deployment hardening.

## Reset demo data

Stop Streamlit, then delete `data/campuskart.db`. The database and demo records will be recreated on the next launch.

## Developed by:

Gayathri T
Tharun D
=======
# CampusKart
**CampusKart** is an AI-based, blockchain-supported campus-exclusive textbook lending platform that enables students to lend, borrow, rent, exchange, and purchase textbooks within their college community. It integrates AI-powered semantic search for smarter book discovery and blockchain-based transaction tracking for transparency and trust.
>>>>>>> 42f4fc3b2671dff9ec18cc947afeb57f34baf1ad
