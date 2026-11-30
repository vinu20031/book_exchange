// Fade out flash messages
setTimeout(() => document.querySelectorAll(".msg").forEach(m => { m.style.opacity = 0; setTimeout(() => m.remove(), 600); }), 5000);

// Live ISBN checker (same checksum rules as the server)
function isbnValid(raw) {
  const s = raw.replace(/[\s-]/g, "").toUpperCase();
  if (/^\d{9}[\dX]$/.test(s)) {
    let t = 0; for (let i = 0; i < 10; i++) t += (10 - i) * (s[i] === "X" ? 10 : +s[i]); return t % 11 === 0;
  }
  if (/^\d{13}$/.test(s)) {
    let t = 0; for (let i = 0; i < 13; i++) t += +s[i] * (i % 2 ? 3 : 1); return t % 10 === 0;
  }
  return false;
}
const isbn = document.getElementById("id_isbn");
if (isbn) {
  const hint = document.createElement("div"); hint.className = "hint"; isbn.after(hint);
  const check = () => {
    if (!isbn.value.trim()) { hint.textContent = ""; isbn.setCustomValidity(""); return; }
    const ok = isbnValid(isbn.value);
    hint.textContent = ok ? "✓ Valid ISBN" : "✗ Not a valid ISBN yet";
    hint.className = "hint " + (ok ? "ok" : "bad");
    isbn.setCustomValidity(ok ? "" : "Enter a valid ISBN-10 or ISBN-13");
  };
  isbn.addEventListener("input", check); check();
}

// Client-side avatar check (extension + 2 MB) before upload
document.querySelectorAll('input[type="file"]').forEach(inp => inp.addEventListener("change", () => {
  const f = inp.files[0]; if (!f) return;
  const okExt = /\.(jpe?g|png|webp)$/i.test(f.name);
  const msg = !okExt ? "Please choose a JPG, PNG or WEBP image." : f.size > 2 * 1024 * 1024 ? "Image must be under 2 MB." : "";
  inp.setCustomValidity(msg); if (msg) { alert(msg); inp.value = ""; }
}));

// Block double-submits
document.querySelectorAll("form.form").forEach(f => f.addEventListener("submit", e => {
  if (!f.checkValidity()) return;
  const b = f.querySelector("button.btn"); if (b) setTimeout(() => b.disabled = true, 0);
}));
