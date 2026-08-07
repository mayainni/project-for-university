const API = "/api";

function showToast(message, isError = false) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.classList.remove("hidden");
  setTimeout(() => toast.classList.add("hidden"), 2500);
}

async function api(path, options = {}) {
  const res = await fetch(API + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || "Ошибка запроса");
  }
  return data;
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.tab).classList.add("active");
  });
});

const authorForm = document.getElementById("author-form");
const authorIdField = document.getElementById("author-id");
const authorNameField = document.getElementById("author-name");
const authorBirthYearField = document.getElementById("author-birth-year");
const authorSubmitBtn = document.getElementById("author-submit-btn");
const authorCancelBtn = document.getElementById("author-cancel-btn");

async function loadAuthors() {
  const authors = await api("/authors");
  const tbody = document.getElementById("authors-table-body");
  tbody.innerHTML = "";
  authors.forEach((a) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${a.id}</td>
      <td>${a.name}</td>
      <td>${a.birth_year ?? "—"}</td>
      <td>${a.books_count}</td>
      <td class="row-actions">
        <button class="edit-btn" onclick="editAuthor(${a.id}, '${a.name.replace(/'/g, "\\'")}', ${a.birth_year ?? "null"})">Изменить</button>
        <button class="delete-btn" onclick="deleteAuthor(${a.id})">Удалить</button>
      </td>`;
    tbody.appendChild(tr);
  });

  const select = document.getElementById("book-author-id");
  const current = select.value;
  select.innerHTML = authors.map((a) => `<option value="${a.id}">${a.name}</option>`).join("");
  if (current) select.value = current;
}

function editAuthor(id, name, birthYear) {
  authorIdField.value = id;
  authorNameField.value = name;
  authorBirthYearField.value = birthYear ?? "";
  authorSubmitBtn.textContent = "Сохранить";
  authorCancelBtn.classList.remove("hidden");
}

function resetAuthorForm() {
  authorForm.reset();
  authorIdField.value = "";
  authorSubmitBtn.textContent = "Добавить";
  authorCancelBtn.classList.add("hidden");
}

authorCancelBtn.addEventListener("click", resetAuthorForm);

authorForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: authorNameField.value.trim(),
    birth_year: authorBirthYearField.value ? Number(authorBirthYearField.value) : null,
  };
  try {
    if (authorIdField.value) {
      await api(`/authors/${authorIdField.value}`, { method: "PUT", body: JSON.stringify(payload) });
      showToast("Автор обновлён");
    } else {
      await api("/authors", { method: "POST", body: JSON.stringify(payload) });
      showToast("Автор добавлен");
    }
    resetAuthorForm();
    await loadAuthors();
    await loadBooks();
  } catch (err) {
    showToast(err.message, true);
  }
});

async function deleteAuthor(id) {
  if (!confirm("Удалить автора? Все его книги тоже будут удалены.")) return;
  try {
    await api(`/authors/${id}`, { method: "DELETE" });
    showToast("Автор удалён");
    await loadAuthors();
    await loadBooks();
  } catch (err) {
    showToast(err.message, true);
  }
}

const bookForm = document.getElementById("book-form");
const bookIdField = document.getElementById("book-id");
const bookTitleField = document.getElementById("book-title");
const bookGenreField = document.getElementById("book-genre");
const bookYearField = document.getElementById("book-year");
const bookAuthorField = document.getElementById("book-author-id");
const bookAvailableField = document.getElementById("book-available");
const bookSubmitBtn = document.getElementById("book-submit-btn");
const bookCancelBtn = document.getElementById("book-cancel-btn");

async function loadBooks() {
  const books = await api("/books");
  const tbody = document.getElementById("books-table-body");
  tbody.innerHTML = "";
  books.forEach((b) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${b.id}</td>
      <td>${b.title}</td>
      <td>${b.author_name ?? "—"}</td>
      <td>${b.genre ?? "—"}</td>
      <td>${b.year ?? "—"}</td>
      <td>${b.is_available ? "да" : "нет"}</td>
      <td class="row-actions">
        <button class="edit-btn" onclick='editBook(${JSON.stringify(b)})'>Изменить</button>
        <button class="delete-btn" onclick="deleteBook(${b.id})">Удалить</button>
      </td>`;
    tbody.appendChild(tr);
  });
}

function editBook(b) {
  bookIdField.value = b.id;
  bookTitleField.value = b.title;
  bookGenreField.value = b.genre ?? "";
  bookYearField.value = b.year ?? "";
  bookAuthorField.value = b.author_id;
  bookAvailableField.checked = b.is_available;
  bookSubmitBtn.textContent = "Сохранить";
  bookCancelBtn.classList.remove("hidden");
}

function resetBookForm() {
  bookForm.reset();
  bookIdField.value = "";
  bookAvailableField.checked = true;
  bookSubmitBtn.textContent = "Добавить";
  bookCancelBtn.classList.add("hidden");
}

bookCancelBtn.addEventListener("click", resetBookForm);

bookForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    title: bookTitleField.value.trim(),
    genre: bookGenreField.value.trim() || null,
    year: bookYearField.value ? Number(bookYearField.value) : null,
    author_id: Number(bookAuthorField.value),
    is_available: bookAvailableField.checked,
  };
  try {
    if (bookIdField.value) {
      await api(`/books/${bookIdField.value}`, { method: "PUT", body: JSON.stringify(payload) });
      showToast("Книга обновлена");
    } else {
      await api("/books", { method: "POST", body: JSON.stringify(payload) });
      showToast("Книга добавлена");
    }
    resetBookForm();
    await loadBooks();
    await loadAuthors();
  } catch (err) {
    showToast(err.message, true);
  }
});

async function deleteBook(id) {
  if (!confirm("Удалить книгу?")) return;
  try {
    await api(`/books/${id}`, { method: "DELETE" });
    showToast("Книга удалена");
    await loadBooks();
    await loadAuthors();
  } catch (err) {
    showToast(err.message, true);
  }
}

(async function init() {
  await loadAuthors();
  await loadBooks();
})();
