# CampusKart – AI-Assisted Campus Textbook Lending and Exchange Platform

## 1. Project Overview

CampusKart is a campus-oriented textbook management and peer-to-peer book exchange platform designed to facilitate academic resource sharing among students. The application provides a centralized environment for listing, discovering, borrowing, lending, and managing textbooks within an academic community.

The prototype integrates lightweight information retrieval techniques, relational database management, secure authentication, reputation-based interactions, and cryptographic hash chaining to improve resource accessibility, transaction traceability, and platform accountability.

The system is implemented using Python, Streamlit, and SQLite, with an emphasis on local execution, modular development, and minimal external dependencies.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.10+ |
| Application Framework | Streamlit |
| Database | SQLite |
| Authentication | PBKDF2-HMAC-SHA256 |
| Text Processing | TF-IDF Vectorization |
| Similarity Computation | Cosine Similarity |
| Cryptographic Algorithm | SHA-256 |
| Development Environment | Visual Studio Code |
| Execution Environment | Localhost |

## 3. System Requirements

- Windows 10 or Windows 11
- Python 3.10 or later
- pip package manager
- Visual Studio Code (optional)
- Minimum 4 GB RAM recommended

No Docker installation, cloud database configuration, external API credentials, or third-party application templates are required.

## 4. Installation and Execution

### Step 1: Extract the Project

Extract `CampusKart.zip` into your preferred working directory.

Open the extracted project folder using Visual Studio Code or a terminal.

### Step 2: Create a Virtual Environment

Execute the following commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If script execution is restricted, execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

Upgrade pip and install the required Python packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Launch the Application

Start the Streamlit application:

```powershell
streamlit run app.py
```

The application will be accessible through the local development server:

`http://localhost:8501`

The SQLite database is initialized automatically during the first application launch.

## 5. Application Modules and Functionalities

### 5.1 User Authentication and Authorization

- Student registration and login functionality.
- Password protection using PBKDF2-HMAC-SHA256.
- Role-based access management for student and administrator accounts.
- Basic administrative user management.

### 5.2 Book Inventory Management

- Registration of textbooks with structured metadata.
- Support for book title, author, subject, ISBN, description, and physical condition.
- Centralized storage of book listings using SQLite.
- Search and filtering based on available book attributes.

### 5.3 Intelligent Book Discovery

CampusKart implements a local text-based information retrieval mechanism to improve textbook discovery.

The current implementation uses:

- Term Frequency–Inverse Document Frequency (TF-IDF) for text representation.
- Vectorization of book metadata and search queries.
- Cosine similarity for calculating relevance scores.
- Relevance-based ranking of matching textbook listings.

This approach enables users to discover relevant books through textual queries without depending on external AI services.

### 5.4 Peer-to-Peer Lending Workflow

The lending module supports the following transaction lifecycle:

1. Students browse available textbook listings.
2. Interested students submit borrowing requests.
3. Book owners review incoming requests.
4. Owners approve or decline borrowing requests.
5. Approved transactions proceed through the lending process.
6. Borrowed books can be marked as returned.
7. Successful returns trigger reputation score updates.

The workflow maintains transaction status and ownership information within the relational database.

### 5.5 Reputation Management

A basic reputation mechanism is incorporated to encourage responsible participation.

- Reputation scores are updated following successful book returns.
- Transaction completion contributes to student accountability.
- Reputation information can support trust evaluation within the campus community.

### 5.6 Cryptographic Transaction Ledger

CampusKart implements a SHA-256-based hash-linked transaction ledger to maintain tamper-evident transaction records.

The ledger incorporates:

- Unique transaction record information.
- Previous record hash.
- Current record hash.
- SHA-256 cryptographic hashing.
- Hash-chain integrity verification.

Each record is cryptographically linked to its preceding record. Modification of previously recorded transaction data can therefore be detected through integrity verification.

The implementation demonstrates the fundamental concept of hash-linked audit records and does not represent a decentralized blockchain network.

## 6. Project Architecture

The prototype follows a lightweight application architecture consisting of the following logical layers:

**Presentation Layer**
- Streamlit-based user interface.
- Authentication screens.
- Book discovery and management interfaces.
- Borrowing and administrative dashboards.

**Application Layer**
- Authentication and authorization logic.
- Book management operations.
- Search and relevance-ranking algorithms.
- Borrowing workflow management.
- Reputation calculation.
- Transaction ledger processing.

**Data Layer**
- SQLite relational database.
- Student account information.
- Book inventory records.
- Borrowing transaction records.
- Cryptographic ledger entries.

## 7. Demo Credentials

The following credentials are provided for local testing.

| Account Type | Email | Password |
|---|---|---|
| Administrator | admin@campuskart.local | Campus@123 |
| Student | student@campuskart.local | Student@123 |

**Security Notice:** These are demonstration credentials intended exclusively for local testing. Replace default credentials and remove demonstration accounts before deployment in any real environment.

## 8. Implementation Scope and Technical Limitations

The current version represents a functional local prototype. The following implementation boundaries should be considered when evaluating the system:

- **Search Engine:** Uses TF-IDF and cosine similarity. Sentence-BERT embeddings and semantic vector search are not implemented in this version.
- **Book Metadata:** ISBN information is stored and searchable locally. External ISBN validation and book metadata retrieval services are not integrated.
- **Transaction Integrity:** Uses a locally maintained SHA-256 hash-linked ledger. Distributed consensus, decentralized storage, and smart contract execution are not implemented.
- **Deployment:** Designed for local execution and academic demonstration rather than production deployment.
- **Authentication:** Password hashing is implemented, but institutional email verification and production-grade session management require further development.

## 9. Future Enhancements

The architecture can be extended with the following capabilities:

- Integration of Sentence-BERT for semantic textbook discovery.
- FAISS-based vector indexing for efficient similarity retrieval.
- ISBN-based metadata integration with external book databases.
- Smart contract implementation using the Polygon blockchain network.
- Institutional email authentication and student identity verification.
- Advanced reputation and transaction evaluation mechanisms.
- Automated borrowing reminders and notification services.
- Enhanced administrative analytics and reporting.
- Production-grade access control, database backups, and security monitoring.

## 10. Database Initialization and Reset

The application automatically initializes its SQLite database at:

```text
data/campuskart.db
```

To reset the local demonstration environment:

1. Stop the running Streamlit application.
2. Navigate to the `data` directory.
3. Delete `campuskart.db`.
4. Restart the application.

The database and initial demonstration records will be generated again during the next application launch.

## 11. Academic Project Information

**Project Title:** CampusKart – An AI-Assisted and Blockchain-Supported Campus Textbook Lending Platform

**Project Domain:** Artificial Intelligence, Information Retrieval, Database Management Systems, and Blockchain Technology.

**Implementation Type:** Local Web Application Prototype.

**Development Environment:** Python, Streamlit, and SQLite.

---

*CampusKart aims to improve academic resource accessibility through technology-enabled textbook sharing, intelligent information retrieval, and cryptographically verifiable transaction records.*
