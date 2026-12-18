// Página de agradecimiento (D-038). Solo cambia el idioma: no lee parámetros del pago, no guarda nada,
// no usa cookies ni almacenamiento y no hace peticiones de red.
(function () {
  "use strict";
  var CFG = window.LM_CONFIG || {};
  var MAIL = CFG.contactEmail || "playlittlemexico@gmail.com";
  var T = {
    es: {
      title: "Gracias · Little México", badge: "Concepto · en desarrollo",
      h: "¡Gracias por apoyar a Little México!",
      p1: "Gracias por participar desde el inicio en este proyecto para familias con peques de 3 a 5 años.",
      h_pay: "Sobre tu pago",
      pay1: "Esta página no confirma pagos. Si completaste el pago, Stripe te envió un recibo por correo: ese recibo es la confirmación de tu reserva.",
      pay2: "Si no te llegó el recibo, revisa tu carpeta de spam o escríbenos.",
      h_dev: "La app está en desarrollo",
      dev1: "Little México todavía no está disponible y no tiene fecha de lanzamiento. Te escribiremos solo sobre la beta para padres y el avance del proyecto.",
      dev2: "Tu reserva no es la compra de ningún mundo ni una suscripción: fue un solo pago de US$5.",
      h_ref: "Reembolso",
      ref1: "Tu reserva es 100% reembolsable. Para pedir el reembolso, escribe a {e} desde el correo con el que pagaste.",
      ref2: "Lo devolvemos completo a tu tarjeta a través de Stripe; tu banco puede tardar de 5 a 10 días hábiles en reflejarlo.",
      back: "Volver a Little México",
      foot: "© 2026 Little México · Nombre de trabajo · Concepto, no es un producto disponible.",
      qa: "QA · Stripe en modo de prueba (sandbox): no se cobró dinero real."
    },
    en: {
      title: "Thank you · Little México", badge: "Concept · in development",
      h: "Thank you for supporting Little México!",
      p1: "Thank you for joining from the very start of this project for families with kids ages 3 to 5.",
      h_pay: "About your payment",
      pay1: "This page does not confirm payments. If you completed the payment, Stripe emailed you a receipt: that receipt is your reservation confirmation.",
      pay2: "If you didn't get the receipt, check your spam folder or write to us.",
      h_dev: "The app is in development",
      dev1: "Little México is not available yet and has no launch date. We'll only email you about the parent beta and project updates.",
      dev2: "Your reservation is not a purchase of any world or a subscription: it was a single US$5 payment.",
      h_ref: "Refunds",
      ref1: "Your reservation is 100% refundable. To get a refund, email {e} from the address you paid with.",
      ref2: "We refund the full amount to your card through Stripe; your bank may take 5 to 10 business days to show it.",
      back: "Back to Little México",
      foot: "© 2026 Little México · Working name · Concept, not an available product.",
      qa: "QA · Stripe test mode (sandbox): no real money was charged."
    }
  };
  function apply(lang) {
    var t = T[lang];
    document.documentElement.lang = lang === "es" ? "es-MX" : "en-US";
    document.title = t.title;
    document.querySelectorAll("[data-t]").forEach(function (el) {
      var k = el.getAttribute("data-t");
      if (k === "ref1") {  // el correo va como enlace mailto
        var parts = t.ref1.split("{e}");
        el.textContent = parts[0];
        var a = document.createElement("a"); a.className = "mail"; a.href = "mailto:" + MAIL; a.textContent = MAIL;
        el.appendChild(a); el.appendChild(document.createTextNode(parts[1] || ""));
      } else if (t[k]) { el.textContent = t[k]; }
    });
    document.querySelectorAll(".lang button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === lang));
    });
    var back = document.querySelector("[data-t=back]");
    back.href = "./" + (lang === "en" ? "?lang=en" : "");
    var qa = document.getElementById("qa-banner");
    qa.textContent = t.qa;
    qa.hidden = CFG.reservationQa !== true;
  }
  var q = new URLSearchParams(window.location.search).get("lang");
  var nav = (navigator.language || "en").toLowerCase();
  var lang = q === "es" || q === "en" ? q : (nav.indexOf("es") === 0 ? "es" : "en");
  document.querySelectorAll(".lang button").forEach(function (b) {
    b.addEventListener("click", function () { apply(b.getAttribute("data-lang")); });
  });
  apply(lang);
})();
