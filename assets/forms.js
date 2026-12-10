const params = new URLSearchParams(location.search);
const subjects = {
  devis: "Demande de devis travaux",
  contact: "Contact Expertise Travaux",
  artisan: "Candidature artisan"
};
const form = document.querySelector("form[data-mode]");

if (form) {
  form.querySelector('button[type="submit"]').disabled = false;
  for (const name of ["travaux", "dep", "profil"]) {
    const field = form.elements.namedItem(name);
    const value = params.get(name);
    if (field && Array.from(field.options).some(option => option.value === value)) {
      field.value = value;
    }
  }

  const fallback = form.querySelector(".fallback");
  const draft = fallback.querySelector("textarea");
  const copyStatus = form.querySelector("[data-copy-status]");

  form.addEventListener("submit", event => {
    event.preventDefault();
    const lines = [...form.querySelectorAll(".form-grid input, .form-grid select")]
      .filter(field => field.value.trim())
      .map(field => {
        const label = field.labels[0].firstChild.textContent.replace(/ \*| \(facultatif\)/g, "");
        const value = field.tagName === "SELECT" ? field.selectedOptions[0].textContent : field.value.trim();
        return `${label} : ${value}`;
      });
    const body = [
      "Bonjour,",
      "",
      ...lines,
      "",
      form.elements.message.value.trim(),
      "",
      "Cordialement,"
    ].join("\r\n");
    draft.value = body;
    copyStatus.textContent = "";
    fallback.hidden = false;
    const subject = encodeURIComponent(subjects[form.dataset.mode]);
    location.href = `mailto:${form.dataset.email}?subject=${subject}&body=${encodeURIComponent(body)}`;
  });

  form.querySelector("[data-copy]").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      copyStatus.textContent = "Message copié.";
    } catch {
      draft.focus();
      draft.select();
      copyStatus.textContent = "Le texte est sélectionné. Copiez-le avec votre appareil.";
    }
  });
}
