"use strict";
const form = document.querySelector("#request");
const backup = document.querySelector("#backup");
const dateField = form.elements.namedItem("date");
const DATE_WIDTH = 10;
const MINUTE_MS = 60000;
const now = new Date();
dateField.min = new Date(now.getTime() - now.getTimezoneOffset() * MINUTE_MS).toISOString().slice(0, DATE_WIDTH);

/** Opens a draft in the visitor's mail app and displays a copyable fallback. */
function prepareRequest(event) {
  event.preventDefault();
  const fields = new FormData(form);
  const subject = "Launch video kit | " + fields.get("program");
  const body = [
    "Founder: " + fields.get("founder"),
    "Email: " + fields.get("email"),
    "Company: " + fields.get("company"),
    "Preferred date: " + fields.get("date"),
    "Demo: " + fields.get("demo")
  ].join("\n");
  backup.hidden = false;
  backup.querySelector("textarea").value = subject + "\n\n" + body;
  window.location.href = "mailto:contact@maritime.sh?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
}
form.addEventListener("submit", prepareRequest);
