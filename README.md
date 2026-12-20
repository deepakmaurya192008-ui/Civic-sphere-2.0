# CivicSphere 2.0

**Project theme:** Technology-Enabled Citizen Awareness and Empowerment  
**Real-life example:** A simple guidance portal for selected Maharashtra government certificates.

CivicSphere helps visitors understand the purpose of selected certificates, review sample document-preparation lists, and find the official Maharashtra Government service portal. A registered user can keep a basic profile and save checklist progress.

> **Important:** CivicSphere is an independent student project, not a Government of Maharashtra website. It does not decide eligibility, issue certificates, collect application fees, submit applications, or track the status of a government application. The document lists are examples for preparation only. Always confirm the latest requirements with the official service page or an authorised service centre.

Official portal: <https://aaplesarkar.mahaonline.gov.in/>

## Features

- Responsive homepage and certificate directory.
- Search certificates by name or description.
- Guidance pages for Income, Caste, Domicile and Non-Creamy Layer certificates.
- User registration and sign-in.
- Basic user profile (name and email).
- Personal document checklist saved in SQLite.
- Dashboard showing saved checklist progress.
- Password hashing and basic form-token checking.

## Technology used

- HTML5 for page structure.
- CSS3 for layout, colours and responsive design.
- Vanilla JavaScript for search, mobile navigation and small interactions.
- Python with Flask for the backend.
- SQLite for user accounts and checklist progress.

## Run the project on Windows

1. Extract the ZIP file.
2. Open the `CivicSphere-2.0` folder in VS Code.
3. Open the VS Code terminal in that folder.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run:

   ```bat
   .venv\Scripts\activate.bat
   ```

6. Install Flask:

   ```powershell
   python -m pip install -r requirements.txt
   ```

7. Start the website:

   ```powershell
   python app.py
   ```

8. Open this address in your browser:

   <http://127.0.0.1:5000>

The SQLite database is created automatically at `instance/civicsphere.db` the first time the app starts. Create your own account from the website; no demo password is included.

## Main project structure

```text
CivicSphere-2.0/
│
├── app.py                      # Flask routes, login and database logic
├── requirements.txt            # Python dependency
├── README.md                   # Setup and project notes
├── instance/
│   └── .gitkeep                # SQLite database is created here
│
├── templates/                  # HTML pages
│   ├── base.html
│   ├── index.html
│   ├── certificates.html
│   ├── certificate_detail.html
│   ├── auth.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── about.html
│   └── 404.html
│
└── static/
    ├── css/style.css           # Website design and responsive layout
    └── js/main.js              # Search, menu and password visibility
```

## How to explain it in a project demonstration

- **Frontend:** HTML templates create each page, CSS styles the pages, and JavaScript powers the certificate search and small interface interactions.
- **Backend:** Flask receives page requests, handles registration and sign-in, and loads the correct certificate guide.
- **Database:** SQLite stores each account and the checklist items that user has marked as ready.
- **User flow:** A visitor selects a certificate, reads its guidance, signs in, checks documents and saves the checklist. The dashboard displays the saved preparation progress.

## Important development notes

- This is a learning/demo project. It does not include email verification, account recovery or a production deployment setup.
- Before any public deployment, set a strong secret key using the `CIVICSPHERE_SECRET_KEY` environment variable, use HTTPS, and review security and privacy requirements.
- Do not enter Aadhaar numbers, bank details, passwords used on other sites, or upload personal documents. This project does not need such information.
- Verify all certificate rules, eligibility, fees, validity periods and document requirements directly on the official government portal because requirements can vary and change.
