const message = document.querySelector("#message");

function showMessage(text, type = "success") {
  message.textContent = text;
  message.className = `message ${type}`;
  message.hidden = false;
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const result = await response.json().catch(() => ({}));
    throw new Error(result.detail || "The request could not be completed.");
  }

  return response.status === 204 ? null : response.json();
}

const userList = document.querySelector("#user-list");

if (userList) {
  const emptyState = document.querySelector("#empty-state");
  const count = document.querySelector("#user-count");

  function makeEditLink(user) {
    const link = document.createElement("a");
    link.href = `/users/${user.id}/edit`;
    link.className = "button secondary edit-button";
    link.textContent = "Edit";
    return link;
  }

  function makeDeleteButton(userId) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "button secondary delete-button";
    button.textContent = "Delete";
    button.addEventListener("click", () => removeUser(userId));
    return button;
  }

  function renderUsers(users) {
    userList.replaceChildren();
    count.textContent = String(users.length);
    emptyState.hidden = users.length > 0;

    for (const user of users) {
      const row = document.createElement("tr");
      const nameCell = document.createElement("td");
      const emailCell = document.createElement("td");
      const actionsCell = document.createElement("td");
      const actions = document.createElement("div");

      nameCell.textContent = `${user.firstname} ${user.lastname}`;
      emailCell.textContent = user.emailId;
      actions.className = "row-actions";
      actions.append(makeEditLink(user), makeDeleteButton(user.id));
      actionsCell.append(actions);
      row.append(nameCell, emailCell, actionsCell);
      userList.append(row);
    }
  }

  async function loadUsers() {
    try {
      renderUsers(await request("/api/users"));
    } catch (error) {
      showMessage(error.message, "error");
    }
  }

  async function removeUser(userId) {
    if (!window.confirm("Delete this user? This cannot be undone.")) {
      return;
    }

    try {
      await request(`/api/users/${userId}`, { method: "DELETE" });
      showMessage("User deleted.");
      await loadUsers();
    } catch (error) {
      showMessage(error.message, "error");
    }
  }

  document.querySelector("#refresh-button").addEventListener("click", loadUsers);

  const saved = new URLSearchParams(window.location.search).get("saved");
  if (saved === "created") {
    showMessage("User added.");
  } else if (saved === "updated") {
    showMessage("User updated.");
  }
  if (saved) {
    window.history.replaceState({}, "", "/");
  }

  loadUsers();
}

const form = document.querySelector("#user-form-element");

if (form) {
  const passwordInput = form.elements.password;
  const passwordHelp = document.querySelector("#password-help");
  const formTitle = document.querySelector("#form-title");
  const formEyebrow = document.querySelector("#form-eyebrow");
  const formIntro = document.querySelector("#form-intro");
  const saveButton = document.querySelector("#save-button");
  const editMatch = window.location.pathname.match(/^\/users\/(\d+)\/edit\/?$/);
  const editingUserId = editMatch ? editMatch[1] : null;

  if (editingUserId) {
    saveButton.disabled = true;
  }

  async function loadUser() {
    if (!editingUserId) {
      return;
    }

    try {
      const user = await request(`/api/users/${editingUserId}`);
      form.elements.firstname.value = user.firstname;
      form.elements.lastname.value = user.lastname;
      form.elements.emailId.value = user.emailId;
      passwordInput.required = false;
      passwordHelp.textContent = "Leave blank to keep the current password.";
      passwordInput.placeholder = "Leave blank to keep current password";
      formTitle.textContent = "Edit user";
      formEyebrow.textContent = "UPDATE RECORD";
      formIntro.textContent = "Update the user's details below.";
      saveButton.innerHTML = 'Save changes <span aria-hidden="true">→</span>';
      document.title = "Edit user | User Studio";
      saveButton.disabled = false;
    } catch (error) {
      showMessage(error.message, "error");
      saveButton.disabled = true;
    }
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    saveButton.disabled = true;

    const data = Object.fromEntries(new FormData(form));
    if (!data.password) {
      data.password = null;
    }
    const isEditing = editingUserId !== null;

    try {
      await request(
        isEditing ? `/api/users/${editingUserId}` : "/api/users",
        {
          method: isEditing ? "PUT" : "POST",
          body: JSON.stringify(data),
        },
      );
      window.location.assign(isEditing ? "/?saved=updated" : "/?saved=created");
    } catch (error) {
      showMessage(error.message, "error");
    } finally {
      saveButton.disabled = false;
    }
  });

  loadUser();
}
