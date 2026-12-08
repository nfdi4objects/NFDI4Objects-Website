// Ticket form submission logic (helpdesk + comment forms)
// Shared by pages with `#helpdeskform` and/or `#commentform`.
//
// The form data is sent to the ticket proxy on our own server
// (window.TICKET_ENDPOINT, default /api/ticket). The proxy holds the
// Zammad API token and creates the ticket – no secret is shipped to the
// browser. See server/ticket-proxy/README.md.

const ENDPOINT = window.TICKET_ENDPOINT || "/api/ticket";

const texts = {
  de: {
    confirm: ["Support Ticket mit Nummer #", " wurde erfolgreich angelegt!"],
    confirmNoNumber: "Ihre Nachricht wurde erfolgreich übermittelt!",
    error: "Support Ticket konnte nicht angelegt werden!",
    missing: "Bitte füllen Sie alle Pflichtfelder aus.",
    tooMany: "Zu viele Anfragen. Bitte versuchen Sie es später noch einmal."
  },
  en: {
    confirm: ["Support Ticket with number #", " has been created successfully!"],
    confirmNoNumber: "Your message has been sent successfully!",
    error: "Support Ticket could not be created!",
    missing: "Please fill in all required fields.",
    tooMany: "Too many requests. Please try again later."
  }
};

// Get the current language from the HTML lang attribute
const hlang = document.documentElement.lang === "en" ? "en" : "de";

function fieldValue(id) {
  const el = document.getElementById(id);
  return el ? el.value.trim() : "";
}

// Per-form configuration: which fields are sent to the proxy
const FORMS = {
  helpdeskform: function() {
    return {
      form: "helpdesk",
      category: fieldValue("qcat")
    };
  },
  commentform: function() {
    const anon = document.getElementById("anonymous");
    return {
      form: "comment",
      anonymous: !!(anon && anon.checked)
    };
  }
};

document.addEventListener("DOMContentLoaded", function() {
  Object.keys(FORMS).forEach(function(formId) {
    const form = document.getElementById(formId);
    if (form) {
      form.addEventListener("submit", function(event) {
        event.preventDefault();
        sendFormContents(formId);
      });
    }
  });

  // Close modal when clicking the backdrop
  const dialog = document.getElementById("sentdialog");
  if (dialog) {
    dialog.addEventListener("click", function(e) {
      if (e.target === this) {
        this.close();
      }
    });
  }
});

function showMessage(text) {
  const dialog = document.getElementById("sentdialog");
  document.getElementById("dialogmessage").textContent = text;
  dialog.showModal();
}

async function sendFormContents(formId) {
  const form = document.getElementById(formId);
  const submit = form.querySelector('[type="submit"]');

  const payload = FORMS[formId]();
  // Anonymous comments: personal fields are not sent at all
  payload.name = payload.anonymous ? "" : fieldValue("name");
  payload.gname = payload.anonymous ? "" : fieldValue("gname");
  payload.email = payload.anonymous ? "" : fieldValue("email");
  payload.subject = fieldValue("subject");
  payload.message = fieldValue("message");
  payload.website = fieldValue("website"); // honeypot, must stay empty

  // Simple client-side validation (the proxy validates again)
  if (!payload.subject || !payload.message || (!payload.anonymous && !payload.email)) {
    showMessage(texts[hlang].missing);
    return;
  }

  if (submit) submit.disabled = true;
  try {
    const response = await fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json; charset=utf-8" },
      body: JSON.stringify(payload)
    });

    if (response.ok) {
      const result = await response.json();
      form.reset();
      showMessage(result.number
        ? texts[hlang].confirm[0] + result.number + texts[hlang].confirm[1]
        : texts[hlang].confirmNoNumber);
    } else if (response.status === 429) {
      showMessage(texts[hlang].tooMany);
    } else {
      showMessage(texts[hlang].error + " (" + response.status + ")");
    }
  } catch (err) {
    showMessage(texts[hlang].error);
  } finally {
    if (submit) submit.disabled = false;
  }
}
