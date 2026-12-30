# Simple Users CRUD

A beginner-friendly user manager built with HTML, CSS, JavaScript, FastAPI, and MySQL. It has a directory page and separate add/edit pages, with REST API requests handled in the background.

## What you need

- Python 3.10 or newer
- MySQL Server 8.0 or newer
- A terminal (Git Bash on Windows, or another shell)

## 1. Create the MySQL database and table

Start MySQL Server, then open MySQL Workbench or a MySQL terminal and run the contents of [`schema.sql`](./schema.sql). It creates the `crud_python` database and the `users` table. The table has the requested `firstname`, `lastname`, `emailId`, and `password` columns, plus an auto-incrementing `id` used to select a user for updates and deletes.

The `password` column stores a secure password hash, not the original password. Passwords are never included in API responses or the user list.

## 2. Set up Python

Open Git Bash in this project folder and run:

```bash
py -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

If `py` is not recognized, try `python -m venv .venv` instead. If activation fails, confirm that the virtual environment was created and that `.venv/Scripts/activate` exists.

> **PowerShell users:** Use `.\.venv\Scripts\Activate.ps1` to activate and `Copy-Item .env.example .env` to create the environment file.

## 3. Configure MySQL

Open `.env` in a text editor and set the MySQL username and password for your local server:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_actual_mysql_password
MYSQL_DATABASE=crud_python
```

Keep `.env` private; it is excluded from Git. If your MySQL root account has no password, leave `MYSQL_PASSWORD` empty. You can open the file from Git Bash with `notepad .env`.

## 4. Run the app

With the virtual environment active and MySQL running, run in Git Bash:

```bash
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000/** in your browser to view the user directory. Use **Add user** to open the create form, or **Edit** beside a user to open that user's edit form. To stop the server, press `Ctrl+C`.

The page URLs are:

- `/` — view, refresh, and delete users
- `/users/new` — add a user
- `/users/{id}/edit` — edit a user's details

## REST API

| Method | URL | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/{id}` | Get one user's details |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{id}` | Update a user's details; send a non-empty `password` only to change it |
| `DELETE` | `/api/users/{id}` | Delete a user |

Create-user JSON example:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailId": "ada@example.com",
  "password": "choose-a-password"
}
```

The API docs are available at **http://127.0.0.1:8000/docs** while the app is running.

## How the code is organized

- `main.py` contains the FastAPI routes, MySQL connection, input checks, and password hashing.
- `static/index.html` is the user directory page.
- `static/form.html` is shared by the add and edit pages.
- `static/styles.css` styles both pages and adapts them for small screens.
- `static/app.js` sends REST requests and updates the pages.
- `schema.sql` contains the database and table setup.
- `.env` contains local database settings and should not be shared.

SQL statements use named columns, `%s` placeholders, and parameter values so they are straightforward to read and user input is not inserted into SQL text.