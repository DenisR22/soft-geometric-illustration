// Copy buttons
document.querySelectorAll("[data-copy]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const text = document
      .getElementById(btn.dataset.copy)
      .textContent.replace(/^\$\s*/, "")
      .trim();
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
    }
    btn.textContent = "Copied";
    btn.classList.add("done");
    setTimeout(() => {
      btn.textContent = "Copy";
      btn.classList.remove("done");
    }, 1600);
  });
});

// Colour family picker: recolours the whole Colours section
const families = {
  blue: ["#8FAEE0", "#EAF1FA", "#D5E2F6"],
  green: ["#7FBF97", "#E9F4EC", "#D2EAD9"],
  pink: ["#E79CB0", "#FAECF0", "#F6DAE1"],
  yellow: ["#DDBF4F", "#FAF4DD", "#F5EABB"],
  lilac: ["#B3A0E2", "#F1EDFA", "#E4D9F6"],
};

const panel = document.getElementById("colours");
const swatches = panel.querySelectorAll(".swatch");

swatches.forEach((btn) => {
  btn.addEventListener("click", () => {
    const fam = btn.dataset.fam;
    panel.className = `panel fam-${fam}`;
    swatches.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    ["accent", "light", "pastel"].forEach((tone, i) => {
      panel.querySelector(`[data-tone="${tone}"]`).textContent = families[fam][i];
    });
  });
});
