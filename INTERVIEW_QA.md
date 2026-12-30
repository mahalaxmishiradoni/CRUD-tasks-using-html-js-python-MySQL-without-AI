# Interview Questions and Answers

Use these as practice prompts and adapt the answers to your own experience. Keep project explanations accurate: this app is a learning CRUD project, not a production-ready authentication service.

## Project-specific questions

### 1. What does this project do?

It is a user-directory CRUD app. Users can be created, listed, edited, and deleted through a browser UI. The UI is built with HTML, CSS, and vanilla JavaScript; a FastAPI REST API handles validation and MySQL operations.

### 2. Describe the request flow when adding a user.

The user submits the form in `static/form.html`. `static/app.js` reads the form values and sends JSON with `fetch` to `POST /api/users`. FastAPI validates the body with the `UserCreate` Pydantic model, validates the email, hashes the password, and executes a parameterized `INSERT`. On success, the browser navigates back to the directory and reloads the user list using `GET /api/users`.

### 3. What are the CRUD endpoints?

- `POST /api/users` creates a record.
- `GET /api/users` lists records.
- `GET /api/users/{user_id}` reads one record.
- `PUT /api/users/{user_id}` updates a record.
- `DELETE /api/users/{user_id}` deletes a record.

### 4. Why is there an `id` column if the requested columns were firstname, lastname, emailId, and password?

CRUD operations need a stable way to identify one record. Names and email values can change; an auto-increment primary key provides a compact identifier for edit and delete routes.

### 5. How does the edit page know which user to load?

The URL includes the ID, such as `/users/12/edit`. FastAPI serves the shared form HTML, and JavaScript reads the ID from the pathname and calls `GET /api/users/12`. The response fills in the name and email fields.

### 6. How does editing a password work?

The edit form does not preload the password. Its password field is optional in edit mode. If it is left blank, JavaScript sends `password: null` and the API updates only name and email. If a password is supplied, the API hashes and stores a new value.

### 7. How do you keep password values out of the UI and API response?

The SQL `SELECT` statements only request `id`, `firstname`, `lastname`, and `emailId`; they do not select the password column. The response object also contains only those fields. The browser never receives a stored hash.

### 8. What password storage algorithm does the app use?

It currently uses Python's `hashlib.scrypt` with a fresh random salt for each password. Scrypt is intentionally computationally expensive and the salt means equal passwords do not result in equal stored hashes. For a real authentication product, I would review current guidance and consider a mature password-hashing library, password reset and login protections, rate limiting, and deployment security.

### 9. How does the code protect SQL statements from injection?

It uses MySQL Connector placeholders such as `%s` and passes values separately:

```python
cursor.execute(
    "SELECT id FROM users WHERE id = %s",
    (user_id,),
)
```

The driver handles the value as data rather than SQL syntax. User-provided values are not concatenated into SQL strings.

### 10. How is duplicate email handled?

The database has a `UNIQUE` constraint on `emailId`, which is the final integrity guarantee. The create and update routes catch MySQL's duplicate-key `IntegrityError` (error number `1062`) and return HTTP `409 Conflict`.

### 11. What happens if a user ID does not exist?

The detail route returns `404 Not Found` if its `SELECT` finds no row. Delete checks `cursor.rowcount`; update checks whether the row exists if the update did not change any values, so updating a missing ID also returns `404`.

### 12. Why commit after insert, update, or delete?

MySQL changes are transactional. `commit()` makes a successful write permanent. Without it, a connection close or rollback could discard the changes.

### 13. Why are the database calls synchronous in the FastAPI routes?

This project uses the synchronous `mysql-connector-python` driver. The routes use regular `def` functions so FastAPI can run them in its thread pool. Declaring a route `async def` does not make a blocking database driver non-blocking. If needed, I would choose an async MySQL driver or SQLAlchemy async and use it consistently.

### 14. How does the project manage database configuration?

Settings are read from environment variables, with `python-dotenv` loading local values from `.env`. `.env.example` documents the variables; `.env` is ignored by Git so credentials are not committed.

### 15. What is the difference between the page routes and API routes?

Page routes return HTML files to the browser: `/`, `/users/new`, and `/users/{user_id}/edit`. API routes return JSON or an empty delete response under `/api/users`. `include_in_schema=False` keeps the HTML routes out of FastAPI's generated API docs.

### 16. Why use Pydantic models?

They define the expected request shape and field constraints in one place. FastAPI parses and validates incoming JSON against these models and returns a `422` response for invalid requests before the route performs database work.

### 17. Why use `fetch` from JavaScript?

`fetch` lets the browser call the REST API with JSON without submitting a traditional form navigation. It can handle API errors, show status messages, and update the page after listing or deleting users.

### 18. How would you test this project?

I would test validation and endpoint behavior with FastAPI's `TestClient`, using an isolated test database or mocked repository functions. Useful cases include create/list/read/update/delete, duplicate email, invalid email, missing IDs, and ensuring responses never contain password fields. I would also test the browser form's success and error states.

### 19. What would you improve before production?

I would add automated tests, structured logging, centralized configuration and migrations, pagination/search, and deployment health checks. I would also add authentication and authorization, CSRF protections if cookie-based sessions are used, rate limiting, HTTPS, stronger operational secret management, and a reviewed password-hashing/authentication approach. The current app is a learning example and has no login or access control.

### 20. How would you add pagination?

Add validated `limit` and `offset` query parameters to `GET /api/users`, then use parameterized `LIMIT` and `OFFSET` values in SQL. Return pagination metadata such as total count and current offset, and add previous/next controls in the browser. For very large tables, cursor pagination may perform better than large offsets.

## Common Python questions

### 21. What is the difference between a list and a tuple?

A list is mutable and can be changed after creation. A tuple is immutable, so its elements cannot be reassigned. Lists are useful for collections that change; tuples are useful for fixed records and can be hashable when all their elements are hashable.

### 22. What is the difference between `==` and `is`?

`==` compares values for equality. `is` checks object identity—whether both references point to the exact same object. Use `is None` to check for `None`; do not use `is` for ordinary string or number value comparisons.

### 23. What are mutable and immutable objects?

Mutable objects can be changed in place, such as lists and dictionaries. Immutable objects cannot be changed in place, such as strings, integers, and tuples (though a tuple can contain a mutable object). This affects aliasing and whether a function can modify an object observed by its caller.

### 24. Why can a mutable default argument be a bug?

Default argument expressions are evaluated once when the function is defined, not on every call:

```python
def add_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```

Using `items=[]` would reuse the same list between calls and could unexpectedly retain earlier values.

### 25. What is a Python decorator?

A decorator is a callable that takes a function or class and returns a replacement, often to add behavior without changing the wrapped function's body. FastAPI route declarations such as `@app.get("/")` are decorators that register a function as a route handler.

### 26. What is a generator?

A generator produces values lazily, usually with `yield`, rather than building and returning the entire sequence at once. It can reduce memory use for large or streaming data. A generator is typically consumed once.

### 27. What is a context manager?

A context manager defines setup and cleanup behavior used by a `with` statement. It is useful for resources such as files, locks, and database connections because cleanup runs when the block exits, including when an exception occurs. This project uses `@contextmanager` to close each MySQL connection.

### 28. How does exception handling work in Python?

Put code that may fail in `try`, handle expected exception types in `except`, optionally use `else` for code that should run only when no exception happened, and use `finally` for cleanup. Prefer catching specific exceptions instead of broadly catching `Exception`.

### 29. What is the difference between a module and a package?

A module is generally a single Python file that can be imported. A package groups related modules under a directory and can expose a structured namespace. Modern Python supports namespace packages, though many projects use `__init__.py`.

### 30. What are type hints?

Type hints describe expected parameter, variable, and return types:

```python
def full_name(first: str, last: str) -> str:
    return f"{first} {last}"
```

They improve readability and editor/static-analysis support, but Python does not enforce most annotations at runtime by itself.

### 31. What is a virtual environment?

A virtual environment isolates a project's installed packages from other Python projects and the system Python. It makes dependency installation and project setup more predictable. This project creates one with `python -m venv .venv`.

### 32. What is the GIL?

In standard CPython builds, the Global Interpreter Lock allows only one thread at a time to execute Python bytecode within a process. Threads can still be useful for I/O-bound work because the interpreter can switch while waiting on I/O. CPU-bound parallel work may use multiple processes or other approaches. Python versions and builds can vary, so state assumptions when discussing the GIL.

### 33. What is the difference between `async` and `await`?

`async def` defines a coroutine. `await` pauses that coroutine while an awaitable operation completes, allowing an event loop to run other tasks. It helps with concurrent I/O when the libraries used are also async; adding `async` around blocking work does not make that work non-blocking.

## Web, API, and database questions

### 34. What is REST?

REST is an architectural style for networked resources. A REST-like HTTP API commonly uses resource URLs and HTTP methods such as `GET`, `POST`, `PUT`, and `DELETE`, with standard status codes and representations such as JSON.

### 35. What is the difference between PUT and PATCH?

`PUT` conventionally replaces a resource representation and is idempotent. `PATCH` applies a partial modification. This project uses `PUT` with the required name and email fields, while password is optional to preserve the existing password when omitted or null.

### 36. What does idempotent mean?

An operation is idempotent if repeating the same request has the same intended effect as performing it once. `GET`, `PUT`, and `DELETE` are defined as idempotent in HTTP semantics; `POST` is generally not. A particular endpoint should still be implemented consistently with those semantics.

### 37. Explain common HTTP status codes used by this project.

- `200 OK`: successful read or update.
- `201 Created`: successful create.
- `204 No Content`: successful delete with no response body.
- `404 Not Found`: requested user ID does not exist.
- `409 Conflict`: duplicate email conflicts with the unique constraint.
- `422 Unprocessable Entity`: request data fails validation.

### 38. What is SQL injection and how do you prevent it?

SQL injection occurs when untrusted input changes the meaning of a SQL statement. Use parameterized queries, validate input, and avoid constructing SQL by concatenating user-provided strings. Database accounts should also have only the permissions the app needs.

### 39. What is a database index?

An index is a data structure that helps the database find rows without scanning the entire table. It can speed up reads for indexed columns, but consumes storage and adds work to inserts and updates. Primary keys and unique constraints are commonly backed by indexes.

### 40. What is a database transaction?

A transaction groups database operations into a unit that can be committed or rolled back. ACID describes atomicity, consistency, isolation, and durability. This app commits each successful write operation.

### 41. What is the difference between authentication and authorization?

Authentication establishes who a user is. Authorization determines what that authenticated identity is allowed to do. This project has neither login nor access control; it is only a CRUD demonstration and should not be exposed as a protected user-management system without adding them.

### 42. What is CORS?

Cross-Origin Resource Sharing is a browser security mechanism that controls whether a web page from one origin may make requests to another origin. This app serves its UI and API from the same FastAPI origin, so it does not need CORS middleware for the default setup. If frontend and backend are deployed on different origins, configure allowed origins narrowly.

### 43. What is the difference between client-side and server-side validation?

Client-side validation improves immediate user experience, but users can bypass it. Server-side validation is authoritative because every API caller must pass it. A robust app can use both; FastAPI/Pydantic provides server-side validation here.

## Frontend questions

### 44. What is the DOM?

The Document Object Model represents an HTML document as objects that JavaScript can inspect and modify. This project uses `querySelector`, creates table rows with DOM methods, and sets user-provided display values with `textContent`.

### 45. Why use `textContent` rather than `innerHTML` for user data?

`textContent` inserts data as text. `innerHTML` parses a string as markup, which can create cross-site scripting risk if the string contains untrusted HTML. This project uses `textContent` to display user names and email addresses.

### 46. What does `fetch` return, and how should errors be handled?

`fetch` returns a Promise that resolves to a `Response`, including for HTTP error statuses like `404`. Code should check `response.ok`, parse the expected response body, and show an appropriate user-facing error instead of assuming every resolved fetch is a successful API result.

### 47. What is responsive web design?

Responsive design adapts layout to different screen sizes and input contexts, commonly using flexible widths, CSS Grid/Flexbox, and media queries. This project stacks page content on small screens and keeps wide tables scrollable rather than forcing the whole page wider.

### 48. How can accessibility be improved in a CRUD interface?

Use semantic elements and headings, associate labels with controls, provide keyboard-visible focus, announce status changes with live regions, use accessible button/link names, and ensure color contrast. Confirm destructive actions and avoid making color the only way to distinguish states.

### 49. Why should frontend code not contain database credentials?

Browser code is delivered to users and can be inspected. Database credentials belong on the backend, in environment configuration or a secrets manager. The browser should call the API, and the API should enforce access rules and interact with the database.

## Practice tips

- Explain one end-to-end request flow rather than listing technologies only.
- Be ready to justify trade-offs and clearly state what is not implemented.
- Mention security and testing improvements without claiming the current project already has them.
- For SQL questions, identify the constraint or query that enforces the behavior.
- For async questions, distinguish asynchronous concurrency from making blocking code magically non-blocking.
