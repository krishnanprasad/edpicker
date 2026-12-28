const navLinks = document.querySelectorAll(".site-nav a[data-page]");
const revealItems = document.querySelectorAll(".reveal");
const page = document.body.getAttribute("data-page");
const menuToggle = document.querySelector("[data-menu-toggle]");
const siteNav = document.querySelector("[data-site-nav]");
const forms = document.querySelectorAll(".js-contact-form");
const PHONE_NUMBER = document.body.dataset.phoneNumber || "+91-9790794621";
const PHONE_LINK = document.body.dataset.phoneLink || "tel:+919790794621";
const WHATSAPP_LINK = document.body.dataset.whatsappLink || "https://wa.me/919790794621";
navLinks.forEach((link) => {
  if (link.dataset.page === page) link.classList.add("active");
});

if (menuToggle && siteNav) {
  menuToggle.addEventListener("click", () => {
    const expanded = menuToggle.getAttribute("aria-expanded") === "true";
    menuToggle.setAttribute("aria-expanded", String(!expanded));
    siteNav.classList.toggle("is-open");
    document.body.classList.toggle("menu-open", !expanded);
  });

  siteNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      siteNav.classList.remove("is-open");
      menuToggle.setAttribute("aria-expanded", "false");
      document.body.classList.remove("menu-open");
    });
  });
}

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      });
    },
    { threshold: 0.12 }
  );

  revealItems.forEach((item) => observer.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add("visible"));
}

// Paste your Google Apps Script Web App URL here to save enquiries to a Google Sheet.
// Setup steps are in the project notes. Leave blank to fall back to Formspree or email.
const GOOGLE_SHEETS_ENDPOINT = "https://script.google.com/macros/s/AKfycbwVyuo6aDQgfTKOehTh6jYsK_ZvPniatK9V7CQ7MEWceceB9e8BwB0SkwiIiSEHZo3G/exec";
const FORMSPREE_ENDPOINT = "";

forms.forEach((form) => {
  const message = form.querySelector(".form-message");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (message) message.textContent = "Preparing your message...";

    const formData = new FormData(form);
    const payload = Object.fromEntries(formData.entries());

    try {
      if (GOOGLE_SHEETS_ENDPOINT) {
        await fetch(GOOGLE_SHEETS_ENDPOINT, {
          method: "POST",
          mode: "no-cors",
          body: formData
        });
        if (message) message.textContent = "Thanks. Your enquiry has been received — we'll be in touch shortly.";
        form.reset();
        return;
      }

      if (FORMSPREE_ENDPOINT) {
        await fetch(FORMSPREE_ENDPOINT, {
          method: "POST",
          body: formData,
          headers: { Accept: "application/json" }
        });
        if (message) message.textContent = "Thanks. Your enquiry was sent.";
        form.reset();
        return;
      }

      const subject = payload.interest ? `EdPicker enquiry: ${payload.interest}` : "EdPicker website enquiry";
      const body = [
        `Name: ${payload.name || ""}`,
        `School: ${payload.organisation || ""}`,
        `Email: ${payload.email || ""}`,
        `Phone: ${payload.phone || ""}`,
        "",
        "Message:",
        payload.message || ""
      ].join("\r\n");

      window.location.href = `mailto:hi@edpicker.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      if (message) message.textContent = "Your email app has been opened with the enquiry details.";
      form.reset();
    } catch (error) {
      if (message) message.textContent = "There was a problem sending the enquiry. Please email hi@edpicker.com.";
      console.error(error);
    }
  });
});

const createCtaLink = (href, className, label) => {
  const link = document.createElement("a");
  link.href = href;
  link.className = className;
  link.textContent = label;
  if (href.startsWith("http")) {
    link.target = "_blank";
    link.rel = "noopener";
  }
  return link;
};

const floatingCta = document.createElement("div");
floatingCta.className = "floating-cta";
floatingCta.append(
  createCtaLink(PHONE_LINK, "cta-call", `Call ${PHONE_NUMBER}`),
  createCtaLink(WHATSAPP_LINK, "cta-whatsapp", "WhatsApp Us")
);

// The bar at the bottom of a phone screen: the free check first, WhatsApp
// second. (It used to say "Call Now"; the number is still one tap away in the
// strip under the header.) The check opens in the same tab, like every other
// "Check my school website" button on the site.
const CHECK_LINK = document.body.dataset.checkLink || "https://schoollens.edpicker.com";
const checkCta = createCtaLink(CHECK_LINK, "cta-call", "Free check");
checkCta.removeAttribute("target");
checkCta.removeAttribute("rel");

const mobileCtaBar = document.createElement("div");
mobileCtaBar.className = "mobile-cta-bar";
mobileCtaBar.append(
  checkCta,
  createCtaLink(WHATSAPP_LINK, "cta-whatsapp", "WhatsApp")
);

document.body.append(floatingCta, mobileCtaBar);
document.body.classList.add("has-mobile-cta");

// "Watch a check": the recording is fetched only when someone asks for it.
// Without this script the link simply opens the video file.
document.querySelectorAll("[data-watch-video]").forEach((link) => {
  link.addEventListener("click", (event) => {
    const frame = document.querySelector(link.dataset.watchVideo);
    if (!frame) return;
    event.preventDefault();
    const picture = frame.querySelector("img");
    const video = document.createElement("video");
    video.src = link.getAttribute("href");
    video.controls = true;
    video.muted = true;
    video.autoplay = true;
    video.playsInline = true;
    video.setAttribute("playsinline", "");
    video.setAttribute("aria-label", "A one-minute screen recording of a free school website check, with captions and no sound");
    if (picture) video.poster = picture.currentSrc || picture.src;
    frame.replaceChildren(video);
    frame.classList.add("is-playing");
    link.hidden = true;
  });
});
