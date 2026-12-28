const byId = (id) => document.getElementById(id);
const source = byId("transfer").elements.source;
const dollars = new Intl.NumberFormat("en-US", {style: "currency", currency: "USD"});
const money = (cents) => dollars.format(cents / 100);

function message(text = "", isError = false) {
  const el = byId("message");
  el.textContent = text;
  el.classList.toggle("error", isError);
}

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

function setAuthTab(mode) {
  const isLogin = mode === "login";
  byId("login").hidden = !isLogin;
  byId("register").hidden = isLogin;
  byId("tab-login").classList.toggle("active", isLogin);
  byId("tab-register").classList.toggle("active", !isLogin);
  byId("tab-login").setAttribute("aria-selected", String(isLogin));
  byId("tab-register").setAttribute("aria-selected", String(!isLogin));
  message();
}

byId("tab-login").addEventListener("click", () => setAuthTab("login"));
byId("tab-register").addEventListener("click", () => setAuthTab("register"));

function showSignIn() {
  byId("dashboard").hidden = true;
  byId("logout").hidden = true;
  byId("topnav").hidden = true;
  byId("status-pill").hidden = true;
  byId("signin").hidden = false;
  byId("balances").replaceChildren();
  byId("history").replaceChildren();
  byId("admin-count").textContent = "";
  source.replaceChildren();
  byId("transfer").reset();
}

function renderAccounts(accounts) {
  const list = byId("balances");
  list.replaceChildren();
  if (!accounts.length) {
    const li = document.createElement("li");
    li.className = "empty-state";
    li.textContent = "No active accounts found.";
    list.append(li);
    return;
  }
  for (const a of accounts) {
    const li = document.createElement("li");
    li.className = "account-item";

    const left = document.createElement("div");
    const title = document.createElement("strong");
    const idCode = document.createElement("code");
    title.textContent = a.label;
    idCode.textContent = a.id;
    left.append(title, idCode);

    const right = document.createElement("div");
    right.className = "account-right";
    const bal = document.createElement("span");
    bal.className = "account-bal";
    bal.textContent = money(a.balance_cents);
    const copy = document.createElement("button");
    copy.type = "button";
    copy.className = "copy-btn";
    copy.textContent = "Copy ID";
    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(a.id);
        copy.textContent = "Copied";
        setTimeout(() => { copy.textContent = "Copy ID"; }, 1400);
      } catch {
        message(`Account ID: ${a.id}`);
      }
    });
    right.append(bal, copy);
    li.append(left, right);
    list.append(li);
  }
}

function renderHistory(history, owned) {
  const list = byId("history");
  list.replaceChildren();
  if (!history.length) {
    const li = document.createElement("li");
    li.className = "empty-state";
    li.textContent = "No transactions yet.";
    list.append(li);
    return;
  }
  for (const p of history) {
    const sent = owned.has(p.source);
    const li = document.createElement("li");
    li.className = "tx-item";

    const left = document.createElement("div");
    const badge = document.createElement("span");
    badge.className = `tx-badge ${sent ? "out" : "in"}`;
    badge.textContent = sent ? "SENT" : "RECEIVED";
    const summary = document.createElement("strong");
    summary.textContent = sent ? "Outgoing Wire Transfer" : "Incoming Wire Transfer";
    const meta = document.createElement("span");
    meta.className = "tx-meta";
    meta.textContent = `${new Date(p.created_at).toLocaleString()} · ${sent ? p.destination : p.source}`;
    left.append(badge, summary, meta);

    const amt = document.createElement("span");
    amt.className = `tx-amount ${sent ? "out" : "in"}`;
    amt.textContent = `${sent ? "−" : "+"}${money(p.cents)}`;

    li.append(left, amt);
    list.append(li);
  }
}

async function refresh() {
  const {role} = await api("session");
  const [accounts, history, admin] = await Promise.all([
    api("accounts"), api("payments"), role === "admin" ? api("admin") : null
  ]);
  const owned = new Set(accounts.map((account) => account.id));
  const totalCents = accounts.reduce((sum, a) => sum + a.balance_cents, 0);
  const sentCents = history.filter((p) => owned.has(p.source)).reduce((s, p) => s + p.cents, 0);
  const recvCents = history.filter((p) => !owned.has(p.source)).reduce((s, p) => s + p.cents, 0);

  byId("total-balance").textContent = money(totalCents);
  byId("kpi-sent").textContent = money(sentCents);
  byId("kpi-received").textContent = money(recvCents);
  byId("kpi-count").textContent = String(history.length);

  const primary = accounts[0];
  byId("vc-label").textContent = primary ? primary.label : "Executive Account";
  byId("vc-balance").textContent = primary ? money(primary.balance_cents) : money(totalCents);

  renderAccounts(accounts);
  renderHistory(history, owned);

  source.replaceChildren(...accounts.map((a) => new Option(`${a.label} (${money(a.balance_cents)})`, a.id)));
  byId("transfer-panel").hidden = !accounts.length;
  byId("admin").hidden = !admin;
  byId("admin-count").textContent = admin ? `${admin.account_count} active bank accounts across the institution` : "";
  byId("signin").hidden = true;
  byId("dashboard").hidden = false;
  byId("logout").hidden = false;
  byId("topnav").hidden = false;
  byId("status-pill").hidden = false;
}

function formAction(id, action) {
  const form = byId(id);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button[type='submit'], button");
    button.disabled = true;
    message();
    try {
      await action(Object.fromEntries(new FormData(form)), form);
    } catch (error) {
      if (error.status === 401 && id !== "login" && id !== "register") showSignIn();
      message(error.message, true);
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

formAction("register", async (body, form) => {
  try { await api("register", body); }
  finally { form.elements.password.value = ""; }
  form.reset();
  await refresh();
  message("Your Meridian Private Bank account is open with a $1,000.00 welcome balance.");
});

formAction("transfer", async ({source, destination, amount}, form) => {
  const [whole, fraction = ""] = amount.split(".");
  const cents = Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
  await api("payments", {source, destination: destination.trim(), cents});
  form.reset();
  message("Wire transfer completed successfully.");
  try { await refresh(); }
  catch { message("Transfer completed. Reload the page to refresh balances."); }
});

byId("logout").addEventListener("click", async () => {
  try { await api("logout", {}); showSignIn(); message(); }
  catch (error) { message(error.message, true); }
});

refresh().catch((error) => {
  showSignIn();
  if (error.status !== 401) message(error.message, true);
});
