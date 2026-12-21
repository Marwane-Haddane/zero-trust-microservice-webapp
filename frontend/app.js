const byId = (id) => document.getElementById(id);
const source = byId("transfer").elements.source;
const dollars = new Intl.NumberFormat("en-US", {style: "currency", currency: "USD"});
const money = (cents) => dollars.format(cents / 100);
const message = (text = "") => { byId("message").textContent = text; };

async function api(path, body) {
  const response = await fetch(`/api/${path}`, body === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    const error = new Error(detail.detail || (response.status === 429 ? "Please wait before trying again." : "Request failed."));
    error.status = response.status;
    throw error;
  }
  return response.json();
}

function showSignIn() {
  byId("dashboard").hidden = true;
  byId("logout").hidden = true;
  byId("signin").hidden = false;
  byId("balances").replaceChildren();
  byId("history").replaceChildren();
  byId("admin-count").textContent = "";
  source.replaceChildren();
  byId("transfer").reset();
}

function fillList(id, items, empty) {
  byId(id).replaceChildren();
  for (const [title, detail] of items.length ? items : [[empty, ""]]) {
    const item = document.createElement("li");
    const heading = document.createElement("strong");
    const description = document.createElement("small");
    heading.textContent = title;
    description.textContent = detail;
    item.append(heading, description);
    byId(id).append(item);
  }
}

async function refresh() {
  const {role} = await api("session");
  const [accounts, history, admin] = await Promise.all([
    api("accounts"), api("payments"), role === "admin" ? api("admin") : null
  ]);
  const owned = new Set(accounts.map((account) => account.id));
  fillList("balances", accounts.map((a) => [`${a.label} · ${money(a.balance_cents)}`, a.id]), "No accounts");
  fillList("history", history.map((p) => [
    `${owned.has(p.source) ? "Sent" : "Received"} ${money(p.cents)}`,
    new Date(p.created_at).toLocaleString()
  ]), "No transactions yet");
  source.replaceChildren(...accounts.map((a) => new Option(a.label, a.id)));
  byId("transfer-panel").hidden = !accounts.length;
  byId("admin").hidden = !admin;
  byId("admin-count").textContent = admin ? `${admin.account_count} bank accounts` : "";
  byId("signin").hidden = true;
  byId("dashboard").hidden = false;
  byId("logout").hidden = false;
}

function formAction(id, action) {
  const form = byId(id);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    message();
    try {
      await action(Object.fromEntries(new FormData(form)), form);
    } catch (error) {
      if (error.status === 401 && id !== "login") showSignIn();
      message(error.message);
    } finally {
      button.disabled = false;
    }
  });
}

formAction("login", async (body, form) => {
  try { await api("login", body); }
  finally { form.elements.password.value = ""; }
  await refresh();
});

formAction("transfer", async ({source, destination, amount}, form) => {
  const [whole, fraction = ""] = amount.split(".");
  const cents = Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
  await api("payments", {source, destination: destination.trim(), cents});
  form.reset();
  message("Transfer completed.");
  try { await refresh(); }
  catch { message("Transfer completed. Reload the page to refresh balances."); }
});

byId("logout").addEventListener("click", async () => {
  try { await api("logout", {}); showSignIn(); message(); }
  catch (error) { message(error.message); }
});

refresh().catch((error) => {
  showSignIn();
  if (error.status !== 401) message(error.message);
});
