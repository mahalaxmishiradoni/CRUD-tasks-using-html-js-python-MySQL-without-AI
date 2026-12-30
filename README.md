# User Studio — FastAPI + MySQL CRUD

User Studio is a small full-stack user-directory project. It uses HTML, CSS, and vanilla JavaScript in the browser, a FastAPI REST API in Python, and MySQL for storage.

The interface has separate pages for the directory, adding a user, and editing a user. The browser sends JSON requests to FastAPI; database credentials stay on the server.

## Features

- List, create, update, and delete user records.
- Direct page URLs for the directory, add form, and edit form.
- FastAPI validation and interactive API docs.
- Parameterized MySQL queries.
- Unique email addresses and friendly duplicate-email errors.
- Passwords are stored as salted scrypt hashes and are never returned by the API.
- Responsive interface for desktop and mobile.

## Project files

```text
.
├── main.py              # FastAPI pages, REST endpoints, validation, and SQL
├── schema.sql           # MySQL database and table creation
├── requirements.txt     # Python dependencies
├── .env.example         # Example local database settings
├── README.md            # Installation and implementation guide
├── INTERVIEW_QA.md      # Project and Python full-stack interview Q&A
└── static/
    ├── index.html       # User directory page
    ├── form.html        # Shared add/edit form page
    ├── app.js           # Fetch requests and page behavior
    └── styles.css       # Layout and responsive styling
```

## Requirements

- Python 3.10 or newer (`str | None` type syntax is used).
- MySQL Server 8.0 or newer.
- Git Bash on Windows, or a terminal with Python and MySQL available.

Check installations:

```bash
python --version
mysql --version
```

On Windows, if `python` is unavailable, try:

```bash
py --version
```

## Installation on Windows with Git Bash

### 1. Open the project folder

Open Git Bash in this repository folder. If you need to change folders:

```bash
cd /c/CRUD-tasks-using-html-js-python-MySQL-without-AI
```

### 2. Create and activate a virtual environment

Use the Python launcher if installed:

```bash
py -m venv .venv
source .venv/Scripts/activate
```

If `py` is not recognized but `python` is:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

After activation, the terminal prompt usually starts with `(.venv)`. Upgrade pip and install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If Git Bash cannot activate the environment, use the Windows Python executable in the virtual environment directly:

```bash
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m uvicorn main:app --reload
```

### 3. Create the database and table

Make sure the MySQL server is running. Run the supplied schema with the MySQL command-line client:

```bash
mysql -u root -p < schema.sql
```

Enter the MySQL password when prompted. If the `mysql` command is not in PATH, open `schema.sql` in MySQL Workbench, connect to your local server, and execute the whole file.

The schema is equivalent to:

```sql
CREATE DATABASE IF NOT EXISTS crud_python;
USE crud_python;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailId VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
```

`id` is the primary key used by the API to find a single user for update or delete. `emailId` is unique so two records cannot use the same email. The database column is named `password`, but the value saved there is a password hash, not the original password.

You can check that setup worked by running:

```bash
mysql -u root -p -e "USE crud_python; SHOW TABLES; DESCRIBE users;"
```

### 4. Configure the database connection

Create your local environment file:

```bash
cp .env.example .env
```

Edit it (Notepad opens from Git Bash on Windows):

```bash
notepad .env
```

Set values that match your local MySQL account:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_actual_mysql_password
MYSQL_DATABASE=crud_python
```

If your MySQL account has no password, leave `MYSQL_PASSWORD` empty. Keep `.env` private: it is ignored by Git and should not be committed or shared.

### 5. Start the server

With the virtual environment active and MySQL running:

```bash
uvicorn main:app --reload
```

If your shell cannot find `uvicorn`, run it through Python:

```bash
python -m uvicorn main:app --reload
```

Open these URLs:

- **http://127.0.0.1:8000/** — user directory.
- **http://127.0.0.1:8000/users/new** — add-user form.
- **http://127.0.0.1:8000/docs** — interactive REST API documentation.

Stop the server with `Ctrl+C`.

## How to use the app

1. On the directory page, select **Add user**.
2. Enter first name, last name, email, and password, then submit.
3. After saving, the app returns to the directory and shows the new record.
4. Choose **Edit** beside a record to update its details. Leave its password blank to keep the current password.
5. Choose **Delete** and confirm to remove a record.

The pages are normal server-served HTML pages; data changes are sent to the REST API with JavaScript `fetch`.

## REST API reference

All API routes use the `/api` prefix and exchange JSON, except successful deletes, which return an empty `204 No Content` response.

| Method | Endpoint | Purpose | Successful response |
| --- | --- | --- | --- |
| `GET` | `/api/users` | List users (password excluded) | `200 OK`, JSON array |
| `GET` | `/api/users/{user_id}` | Get one user's details | `200 OK`, JSON object |
| `POST` | `/api/users` | Create a user | `201 Created`, JSON object |
| `PUT` | `/api/users/{user_id}` | Update a user's details | `200 OK`, JSON object |
| `DELETE` | `/api/users/{user_id}` | Delete a user | `204 No Content` |

### Create a user

Example request body:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailId": "ada@example.com",
  "password": "choose-a-password"
}
```

Try it from Git Bash with `curl`:

```bash
curl -i -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"firstname":"Ada","lastname":"Lovelace","emailId":"ada@example.com","password":"choose-a-password"}'
```

Example response (the password is intentionally absent):

```json
{
  "id": 1,
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailId": "ada@example.com"
}
```

### Read users

```bash
curl -i http://127.0.0.1:8000/api/users
curl -i http://127.0.0.1:8000/api/users/1
```

### Update a user

The update request sends all name/email fields. Use `null` for `password` to keep the existing hash, or send a non-empty password to replace it:

```bash
curl -i -X PUT http://127.0.0.1:8000/api/users/1 \
  -H "Content-Type: application/json" \
  -d '{"firstname":"Ada","lastname":"Byron","emailId":"ada@example.com","password":null}'
```

### Delete a user

```bash
curl -i -X DELETE http://127.0.0.1:8000/api/users/1
```

### Common error responses

- `404 Not Found` — the requested user ID does not exist.
- `409 Conflict` — the email address is already in use.
- `422 Unprocessable Entity` — a required field, length, or email format is invalid.

FastAPI generates the schema and interactive examples at `/docs`.

## Implementation walkthrough

### 1. Browser pages

- `static/index.html` contains the directory table and **Add user** link.
- `static/form.html` is shared by create and edit. The URL determines which mode is active.
- `static/styles.css` provides the shared layout and mobile styles.
- `static/app.js` loads the directory, submits forms, and handles delete confirmation.

The edit URL `/users/1/edit` loads the shared form and then requests `/api/users/1` to fill the fields.

### 2. FastAPI page routes

`main.py` serves HTML files for the user-facing pages:

```python
@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/users/new", include_in_schema=False)
def new_user_page() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "form.html")
```

The `include_in_schema=False` option keeps these HTML page routes out of the REST API documentation.

### 3. Request validation

Pydantic models validate JSON body fields before the route inserts or updates data:

```python
class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)
```

The application also checks email shape and returns a clear `422` error for an invalid address.

### 4. Parameterized SQL

The API uses `%s` placeholders and supplies values separately. This makes the query easy to inspect and prevents user input from being interpreted as SQL:

```python
cursor.execute(
    "SELECT id, firstname, lastname, emailId FROM users WHERE id = %s",
    (user_id,),
)
```

For create, a readable multi-line query is used:

```python
cursor.execute(
    """
    INSERT INTO users (firstname, lastname, emailId, password)
    VALUES (%s, %s, %s, %s)
    """,
    (
        user.firstname.strip(),
        user.lastname.strip(),
        user.emailId.strip(),
        hash_password(user.password),
    ),
)
connection.commit()
```

The one-item tuple `(user_id,)` needs a trailing comma in Python.

### 5. Password hashing

Before insert or password change, the server creates a random salt and uses Python's `hashlib.scrypt`:

```python
salt = secrets.token_bytes(16)
password_hash = hashlib.scrypt(
    password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1
)
stored_value = f"scrypt${salt.hex()}${password_hash.hex()}"
```

The API selects only ID, name, and email columns, so password hashes never appear in list/detail responses. For a production authentication system, review current password-storage guidance and use a mature password-hashing package/configuration, plus rate limiting and account security controls.

## Troubleshooting

### `python` or `py` is not found

Install Python from python.org and enable the option to add Python to PATH. Restart Git Bash after installation. Check with `python --version` or `py --version`.

### `uvicorn` is not found

Confirm the virtual environment is active and dependencies were installed. Run:

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

### MySQL connection error

Check that MySQL Server is running, `.env` contains the correct host/port/user/password, and the database exists. If MySQL is not on port `3306`, update `MYSQL_PORT`.

### `Access denied for user`

The MySQL credentials in `.env` do not match the account. Test them independently with:

```bash
mysql -h localhost -P 3306 -u root -p
```

### `Unknown database 'crud_python'` or `Table 'users' doesn't exist`

Run `schema.sql` against the same MySQL server configured in `.env`.

### Port 8000 is already in use

Run on another port:

```bash
uvicorn main:app --reload --port 8001
```

Then open `http://127.0.0.1:8001/`.

### Duplicate email

Each `emailId` must be unique. Edit the existing record or use a different email address.

## Further reading

See [INTERVIEW_QA.md](./INTERVIEW_QA.md) for project walkthrough prompts and common Python full-stack interview questions with sample answers.
