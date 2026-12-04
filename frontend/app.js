const API_BASE = "/api/tasks";

const elements = {
  form: document.getElementById("add-form"),
  input: document.getElementById("new-task"),
  list: document.getElementById("task-list"),
  empty: document.getElementById("empty-state"),
  summary: document.getElementById("summary"),
  filters: document.querySelectorAll(".filter"),
  toast: document.getElementById("toast"),
};

let tasks = [];
let activeFilter = "all";
let editingId = null;
let toastTimer;

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: options.body ? { "Content-Type": "application/json" } : {},
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.error || "Request failed");
  }

  return response.status === 204 ? null : response.json();
}

function showToast(message) {
  elements.toast.textContent = message;
  elements.toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => elements.toast.classList.remove("show"), 2200);
}

function formatDate(value) {
  const date = new Date(value.replace(" ", "T"));
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

function makeButton(className, label, title, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.textContent = label;
  button.title = title;
  button.setAttribute("aria-label", title);
  button.addEventListener("click", onClick);
  return button;
}

function renderEditForm(task) {
  const form = document.createElement("form");
  form.className = "edit-form";

  const input = document.createElement("input");
  input.type = "text";
  input.value = task.title;
  input.maxLength = 200;
  input.setAttribute("aria-label", "Edit task title");
  form.appendChild(input);

  const save = document.createElement("button");
  save.type = "submit";
  save.className = "btn btn-primary btn-small";
  save.textContent = "Save";
  form.appendChild(save);

  const cancel = makeButton("btn btn-ghost btn-small", "Cancel", "Cancel editing", () => {
    editingId = null;
    render();
  });
  form.appendChild(cancel);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const title = input.value.trim();
    if (!title) {
      showToast("Title cannot be empty");
      return;
    }
    try {
      await api(`/${task.id}`, {
        method: "PUT",
        body: JSON.stringify({ title, completed: task.completed }),
      });
      editingId = null;
      await loadTasks();
      showToast("Task updated");
    } catch (error) {
      showToast(error.message);
    }
  });

  input.focus();
  input.select();
  return form;
}

function renderTask(task) {
  const item = document.createElement("li");
  item.className = `task-item${task.completed ? " completed" : ""}`;

  if (editingId === task.id) {
    item.appendChild(renderEditForm(task));
    return item;
  }

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.className = "task-check";
  checkbox.checked = task.completed;
  checkbox.title = task.completed ? "Mark as active" : "Mark as complete";
  checkbox.setAttribute("aria-label", checkbox.title);
  checkbox.addEventListener("change", async () => {
    try {
      await api(`/${task.id}/complete`, {
        method: "PATCH",
        body: JSON.stringify({ completed: checkbox.checked }),
      });
      await loadTasks();
      showToast(checkbox.checked ? "Task completed" : "Task marked active");
    } catch (error) {
      checkbox.checked = !checkbox.checked;
      showToast(error.message);
    }
  });
  item.appendChild(checkbox);

  const body = document.createElement("div");
  body.className = "task-body";
  const title = document.createElement("p");
  title.className = "task-title";
  title.textContent = task.title;
  body.appendChild(title);
  const date = document.createElement("span");
  date.className = "task-date";
  date.textContent = formatDate(task.created_at);
  body.appendChild(date);
  item.appendChild(body);

  const actions = document.createElement("div");
  actions.className = "task-actions";
  actions.appendChild(
    makeButton("icon-btn", "✎", "Edit task", () => {
      editingId = task.id;
      render();
    })
  );
  actions.appendChild(
    makeButton("icon-btn delete", "🗑", "Delete task", async () => {
      if (!window.confirm("Delete this task?")) return;
      try {
        await api(`/${task.id}`, { method: "DELETE" });
        if (editingId === task.id) editingId = null;
        await loadTasks();
        showToast("Task deleted");
      } catch (error) {
        showToast(error.message);
      }
    })
  );
  item.appendChild(actions);

  return item;
}

function render() {
  elements.list.replaceChildren();

  const visible = tasks.filter((task) => {
    if (activeFilter === "active") return !task.completed;
    if (activeFilter === "completed") return task.completed;
    return true;
  });

  visible.forEach((task) => elements.list.appendChild(renderTask(task)));
  elements.empty.hidden = visible.length > 0;

  const done = tasks.filter((task) => task.completed).length;
  elements.summary.textContent = `${done} of ${tasks.length} completed`;
}

async function loadTasks() {
  try {
    tasks = await api("");
    render();
  } catch (error) {
    showToast(error.message);
  }
}

elements.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = elements.input.value.trim();
  if (!title) return;
  try {
    await api("", { method: "POST", body: JSON.stringify({ title }) });
    elements.input.value = "";
    await loadTasks();
    showToast("Task added");
  } catch (error) {
    showToast(error.message);
  }
});

elements.filters.forEach((button) => {
  button.addEventListener("click", () => {
    activeFilter = button.dataset.filter;
    elements.filters.forEach((item) => {
      const isActive = item === button;
      item.classList.toggle("active", isActive);
      item.setAttribute("aria-selected", String(isActive));
    });
    render();
  });
});

loadTasks();
