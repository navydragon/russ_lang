"use strict";

const TASK_CODE = "AI_8_1";
const form = document.getElementById("exercise");
const inputs = Array.from(form.elements.answer);
const check = document.getElementById("check");
const error = document.getElementById("error");
const result = document.getElementById("result");
const summary = document.getElementById("summary");
const saveStatus = document.getElementById("save-status");
const feedback = document.getElementById("feedback");

function studentCode() {
  const match = document.cookie.match(/(?:^|;\s*)student_code=([^;]*)/);
  try {
    return match ? decodeURIComponent(match[1]) : "";
  } catch {
    return "";
  }
}

function showResult(data) {
  summary.textContent = `${data.ok ? "Зачёт" : "Незачёт"} · ${data.score} из 100. Верно ${data.correct} из ${data.total}.`;
  saveStatus.textContent = data.saved
    ? "Результат сохранён."
    : "Результат не сохранён. Проверьте, что задание открыто со страницы ученика.";
  feedback.replaceChildren();
  for (const field of data.fields) {
    const input = inputs[field.number - 1];
    if (field.status === "correct") {
      input.classList.add("is-correct");
      continue;
    }
    input.setAttribute("aria-invalid", "true");
    const item = document.createElement("li");
    item.value = field.number;
    item.id = `feedback-${field.number}`;
    const status = field.status === "missing" ? "Пропуск" : "Неверная форма";
    item.textContent = `${status}. Правильный ответ — ${field.expected}. ${field.explanation}`;
    feedback.append(item);
    input.setAttribute("aria-describedby", item.id);
  }
  result.hidden = false;
  summary.focus();
}

function clearResult() {
  result.hidden = true;
  error.textContent = "";
  for (const input of inputs) {
    input.classList.remove("is-correct");
    input.removeAttribute("aria-invalid");
    input.removeAttribute("aria-describedby");
  }
}

form.addEventListener("input", () => {
  clearResult();
  check.disabled = false;
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (check.disabled) return;

  clearResult();
  check.disabled = true;
  check.textContent = "Проверяем…";
  for (const input of inputs) input.readOnly = true;

  let saved = false;
  try {
    const response = await fetch(window.ANALYZER_CONFIG.apiBaseUrl + "/api/winter-holidays/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        task_code: TASK_CODE,
        student_code: studentCode(),
        answers: inputs.map(input => input.value),
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      error.textContent = data.error || "Сервер не смог проверить ответы.";
      return;
    }
    showResult(data);
    saved = data.saved;
  } catch {
    error.textContent = "Не удалось проверить ответы. Попробуйте ещё раз.";
  } finally {
    for (const input of inputs) input.readOnly = false;
    check.textContent = "Проверить";
    check.disabled = saved;
  }
});

check.disabled = false;
