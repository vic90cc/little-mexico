// Little México · landing de validación (Fase 0) — modelo v2: compras únicas por mundo y paquetes.
// Reglas: sin cookies, sin localStorage, sin datos de menores.
// Modo "demo" (repo): el formulario valida y confirma, pero no envía nada.
// Modo "test" (solo con tools/test_server, local): envía al servidor de prueba y muestra la reserva simulada.
// Modo "live" (solo en la carpeta que genera tools/deploy/build_netlify.py): envía a Netlify Forms.
//   En "live" no hay casilla de novedades (no hay doble opt-in todavía) ni reserva, salvo build con A5 (D-036).
// Datos: window.CATALOG y window.EXPERIMENTS (generados desde business/ por tools/landing/build_catalog_js.py).
(function () {
  "use strict";

  var params = new URLSearchParams(window.location.search);
  var CFG = window.LM_CONFIG || { mode: "demo" };
  var TEST = CFG.mode === "test";
  var LIVE = CFG.mode === "live";
  var LIVE_READY = LIVE && !!CFG.contactEmail && !!CFG.controller && CFG.leadEndpoint === "/" && !!CFG.formName;
  var CAT = window.CATALOG;
  var EXP = window.EXPERIMENTS;
  // Reserva: en modo test con URL local; en live SOLO si la build se hizo con --enable-reservation (A5, D-036).
  // Guardas contra enlaces equivocados (D-038): una build QA solo acepta Payment Links de Stripe en modo TEST
  // y una build live solo acepta enlaces live. Cualquier mezcla deja la reserva oculta.
  var RES_URL = CFG.reservationUrl || "";
  var STRIPE_TEST_LINK = /^https:\/\/buy\.stripe\.com\/test_[A-Za-z0-9]{8,64}$/.test(RES_URL);
  var STRIPE_LIVE_LINK = /^https:\/\/buy\.stripe\.com\/[A-Za-z0-9]{8,64}$/.test(RES_URL) && !STRIPE_TEST_LINK;
  var QA = LIVE && CFG.reservationQa === true && STRIPE_TEST_LINK;
  var RES_ON = !!RES_URL && (TEST || QA || (LIVE && CFG.reservationLive === true && STRIPE_LIVE_LINK));
  var MAX_WORLDS = 3;

  var I18N = {
    es: {
      skip: "Saltar al contenido",
      mode_test: "MODO PRUEBA LOCAL · no es un sitio público · no se cobra · usa solo correos de prueba (@example.com)",
      badge: "Concepto · en desarrollo",
      eyebrow: "Para familias con peques de 3 a 5 años",
      cta_worlds: "Ver los mundos",
      sticky_note: "App en desarrollo · nada a la venta",
      swipe_hint: "Desliza para ver los demás mundos →",
      honest: "La app todavía no está disponible y ningún mundo está a la venta. Lo que ves aquí es un concepto: buscamos familias que quieran probar la primera versión.",
      milo_alt: "Milo, un ajolote rosa con poncho turquesa, saluda",
      status_h: "Qué existe hoy y qué no",
      today_h: "Hoy",
      today_1: "Concepto visual de Milo, el mapa y tres juegos.",
      today_2: "Lotería imprimible gratuita de 16 palabras en español e inglés.",
      today_3: "Una lista de espera para la beta de padres.",
      notyet_h: "Todavía no",
      notyet_1: "La app no se puede descargar aún.",
      notyet_2: "Ningún mundo está terminado ni a la venta; no hay fecha de lanzamiento.",
      notyet_3: "No cobramos nada en esta etapa.",
      notyet_3_res: "No vendemos nada. Solo existe una reserva opcional de {p}, 100% reembolsable.",
      price_sub_res: "Precios tentativos de pago único: pueden cambiar. Ningún mundo está a la venta todavía; lo único que se puede pagar es la reserva opcional y reembolsable.",
      demo_h: "Así imaginamos el parque",
      demo_sub: "Conceptos ilustrados del videojuego: no son capturas de un juego funcional. La app está en desarrollo.",
      concept_tag: "Concepto ilustrado",
      alt_map: "Concepto del mapa: plaza con kiosco, casas de colores y Milo",
      alt_g1: "Concepto del juego Las casas de colores",
      alt_g2: "Concepto del juego Construye tu casita",
      alt_g3: "Concepto del juego Cuenta las macetas",
      cap_map: "El pueblito: un mapa para explorar, no un menú.",
      cap_g1: "Las casas de colores: cada color también tiene un símbolo.",
      cap_g2: "Construye tu casita: rompecabezas de 2 a 4 piezas.",
      cap_g3: "Cuenta las macetas: números del 1 al 3 con puntos.",
      friends_h: "Milo y sus amigos",
      friends_p: "Milo, el ajolote, es nuestro guía. En diseño (aún sin arte): Balam el jaguar, Quetzali el quetzal, Moni la mariposa monarca, Xolo el xoloitzcuintle y Tita la tortuga marina. Todos son personajes originales.",
      worlds_h: "Un mundo gratis y aventuras de pago único",
      worlds_sub: "Mundos propuestos. El orden en que los construyamos depende de lo que elijan las familias.",
      free: "Gratis",
      free_world_tag: "Mundo gratuito · sin anuncios",
      planned: "≈ {n} actividades previstas",
      status_prototype: "En prototipo",
      status_concept: "En concepto",
      status_backlog: "Propuesto",
      one_time: "pago único",
      ben_h: "Lo que queremos construir contigo",
      b1_h: "Sin anuncios",
      b1_p: "Sin publicidad ni compras dentro del área infantil. Las compras serán solo para adultos.",
      b2_h: "Pagos únicos",
      b2_p: "Compras cada mundo una sola vez y lo conservas, sin cargos recurrentes. Podrás restaurar tus compras.",
      b3_h: "Cultura y español",
      b3_p: "Tradiciones, comida y juegos mexicanos con audio en español de México y apoyo en inglés para adultos.",
      b4_h: "Sin conexión",
      b4_p: "Pensado para funcionar sin internet, con un panel para adultos e imprimibles para jugar en familia.",
      price_h: "Precio experimental",
      price_sub: "Precios tentativos de pago único: pueden cambiar. Ningún mundo está a la venta todavía y en esta etapa no se cobra nada.",
      price_fine: "Los paquetes solo se venderán cuando todos sus mundos existan. No vendemos acceso a mundos futuros. Los precios finales los mostrará la tienda de tu país.",
      tier_single: "Un mundo",
      tier_explorer_bundle: "Paquete Explorador · 2 mundos",
      tier_family_bundle: "Paquete Familiar · 3 mundos",
      tier_adventures_collection: "Colección Aventuras · 6 mundos",
      tier_grand_collection: "Gran Colección · 12 mundos",
      per_world: "≈ {p} por mundo",
      example: "Ejemplo: {x}",
      featured: "Prueba de oferta",
      subexp_h: "Idea en evaluación: suscripción opcional",
      subexp_p: "¿Te interesaría una suscripción opcional de {p} al mes con todos los mundos publicados? No existe ni se vende: el modelo principal es pago único. Dinos tu preferencia en el formulario.",
      mag_h: "Mientras tanto: Lotería de Milo para imprimir",
      mag_p: "Un extra gratuito para jugar en familia: 16 palabras en español e inglés. Descarga directa, sin registro. No es parte de la app ni de la reserva.",
      mag_btn: "Descargar PDF",
      beta_h: "Únete a la beta para padres",
      beta_sub: "Solo para personas adultas. No pedimos ningún dato de niñas o niños.",
      f_email: "Tu correo electrónico",
      e_email: "Escribe un correo válido.",
      f_interest: "¿Qué te interesa más?",
      i_roots: "Compartir raíces y tradiciones",
      i_spanish: "Que practique español jugando",
      i_both: "Ambas",
      f_worlds: "¿Qué mundos te gustaría primero? (opcional, hasta 3)",
      e_worlds: "Elige como máximo 3 mundos.",
      f_pay: "Si te gusta, ¿cómo preferirías pagar?",
      p_singles: "Comprar solo los mundos que quiera",
      p_bundle: "Un paquete de varios mundos",
      p_sub: "Una suscripción opcional (si existiera)",
      p_unsure: "Aún no lo sé",
      f_adult: "Tengo 18 años o más y soy madre, padre, tutor o familiar.",
      f_privacy: "Leí el aviso de privacidad y acepto que me contacten sobre la beta.",
      f_news: "Opcional: quiero recibir novedades (puedo darme de baja cuando quiera).",
      e_consent: "Para continuar, confirma que eres adulto y acepta el aviso de privacidad.",
      ok_h: "¡Gracias!",
      ok_p: "Modo demostración: este formulario todavía no envía ni guarda ningún dato.",
      ok_p_test: "Registro de PRUEBA guardado en el servidor local. El enlace de confirmación aparece en la consola del servidor.",
      ok_p_live: "Recibimos tu registro. Te escribiremos solo sobre la beta para padres.",
      live_broken: "Configuración incompleta: este sitio no debe publicarse todavía.",
      a3_live: "Solo el correo de una persona adulta y sus respuestas del formulario. No pedimos datos de niñas o niños. Esta página no usa cookies, analítica ni píxeles publicitarios.",
      priv_h_live: "Aviso de privacidad",
      priv_1_live: "Responsable: {c}. Contacto: {e}. Esta página no usa cookies, analítica ni píxeles publicitarios.",
      priv_2_live: "Datos que tratamos: tu correo, tu interés, hasta 3 mundos preferidos, cómo preferirías pagar, el idioma y el anuncio por el que llegaste. Finalidad: invitarte a la beta para padres y entender qué mundos interesan más. No pedimos ni guardamos datos de menores.",
      priv_3_live: "Los datos los almacena nuestro proveedor de alojamiento y formularios (Netlify, Inc., EUA). No los vendemos ni compartimos con fines publicitarios. Los borraremos al terminar la beta o cuando nos lo pidas escribiendo a {e}. Versión {v}.",
      e_send: "No pudimos registrarte. Inténtalo de nuevo en unos minutos.",
      res_h: "Reserva de Familia Fundadora",
      res_sub: "Opcional y 100% reembolsable. La beta para padres sigue siendo gratuita.",
      res_terms_h: "Términos de la reserva",
      res_t1: "Reservas un lugar prioritario en la beta de la app y tu voto para elegir el primer mundo de pago único que construiremos.",
      res_t2: "La app está en desarrollo y todavía no tiene fecha de lanzamiento. La reserva no es la compra de ningún mundo ni un crédito para compras dentro de la app, y no es una suscripción: es un solo pago.",
      res_t3: "Reembolso total cuando lo pidas, sin preguntas, hasta el lanzamiento.",
      res_t4: "Si no entregamos la beta en {d} días desde tu reserva, te devolvemos el dinero automáticamente.",
      res_t5: "Solo personas adultas. El cobro lo procesa Stripe; nunca vemos ni guardamos los datos de tu tarjeta y nunca pedimos datos de menores.",
      res_t6: "Cómo pedir tu reembolso: escribe a {e} desde el correo con el que pagaste. Lo devolvemos completo a tu tarjeta a través de Stripe; tu banco puede tardar de 5 a 10 días hábiles en reflejarlo.",
      res_accept: "Tengo 18 años o más y acepto los términos de la reserva.",
      e_res: "Acepta los términos para continuar.",
      res_btn: "Reserva tu acceso anticipado — {p} USD",
      res_qa: "QA · Stripe en modo de prueba (sandbox): no se cobra dinero real. Usa solo tarjetas de prueba.",
      sticky_note_res: "App en desarrollo · reserva opcional y reembolsable",
      ok_res_link: "¿Quieres asegurar tu lugar? Reserva tu acceso anticipado (opcional y reembolsable) ↓",
      res_btn_test: "Probar reserva · {p} (simulación, sin cobro)",
      res_ok_h: "¡Reserva recibida!",
      res_ok_p: "El procesador de pagos confirmó tu reserva. Recibirás su recibo por correo. Gracias por apoyar a Little México desde el inicio.",
      res_cancel: "No se realizó ningún cargo. Puedes reservar cuando quieras.",
      res_failed: "El pago no se completó (tarjeta rechazada). No se hizo ningún cargo.",
      res_dup: "Ya tenías una reserva con este correo: te reembolsaremos este segundo pago completo.",
      res_pending: "Esta página no confirma pagos. Si completaste el pago, el recibo de Stripe en tu correo es la confirmación. Si pagaste por error o dos veces, escríbenos y te reembolsamos todo.",
      faq_h: "Preguntas frecuentes",
      q1: "¿Cuándo estará lista?",
      a1: "No hay fecha confirmada. Primero queremos saber si a las familias les interesa; con esa respuesta decidiremos si construir la primera versión.",
      q4: "¿Tendré que pagar una mensualidad?",
      a4: "No. El plan es un mundo gratuito sin anuncios y que cada mundo adicional se compre una sola vez, sin cargos recurrentes. Solo evaluamos una suscripción opcional si las familias la piden.",
      q6: "Si compro un mundo y luego un paquete que lo incluye, ¿pago dos veces?",
      a6: "La app te mostrará qué mundos ya tienes y cuáles son nuevos, te pedirá confirmar y te dirá si conviene más comprar los mundos sueltos. Las tiendas fijan el precio de cada paquete, así que no podemos descontar lo que ya compraste; por eso no te sugeriremos paquetes que no te aporten nada.",
      q7: "¿Qué pasa si cambio de teléfono?",
      a7: "Podrás restaurar tus compras con la misma cuenta de la tienda (App Store o Google Play), según sus reglas.",
      q2: "Mi hijo casi no habla español, ¿le sirve?",
      a2: "La idea es que sea muy visual y con audio corto en español, con apoyo en inglés para los adultos. Lo validaremos con familias reales antes de prometer nada.",
      q3: "¿Qué datos recopilan?",
      a3: "En esta página, ninguno: el formulario está en modo demostración. En la app, el plan es guardar el progreso solo en el dispositivo, sin cuentas infantiles, sin anuncios y sin rastreo.",
      q5: "¿Más tiempo de pantalla?",
      a5: "Las actividades durarán de 1 a 3 minutos, con límites de tiempo para adultos y retos para hacer juntos fuera de la pantalla.",
      priv_h: "Aviso de privacidad (versión mínima, borrador)",
      priv_1: "Responsable: el equipo de Little México (nombre de trabajo). Esta página no usa cookies, analítica ni píxeles publicitarios.",
      priv_2: "Cuando el registro se active, solo pediremos el correo de una persona adulta, su interés, los mundos que prefiere y cómo preferiría pagar, para invitarla a la beta y, si lo elige, enviarle novedades. No pedimos datos de menores. Puedes pedir que borremos tus datos en cualquier momento.",
      priv_3: "Este aviso es un borrador y requiere revisión legal antes de publicarse.",
      foot: "© 2026 Little México · Nombre de trabajo, disponibilidad de marca pendiente · Concepto, no es un producto disponible."
    },
    en: {
      skip: "Skip to content",
      mode_test: "LOCAL TEST MODE · not a public site · no charges · use test emails only (@example.com)",
      badge: "Concept · in development",
      eyebrow: "For families with kids ages 3 to 5",
      cta_worlds: "See the worlds",
      sticky_note: "App in development · nothing for sale",
      swipe_hint: "Swipe to see the other worlds →",
      honest: "The app is not available yet and no world is on sale. What you see here is a concept: we are looking for families who want to try the first version.",
      milo_alt: "Milo, a pink axolotl with a turquoise poncho, waving",
      status_h: "What exists today and what doesn't",
      today_h: "Today",
      today_1: "Concept art of Milo, the map and three games.",
      today_2: "A free printable lotería with 16 words in Spanish and English.",
      today_3: "A waitlist for the parent beta.",
      notyet_h: "Not yet",
      notyet_1: "The app cannot be downloaded yet.",
      notyet_2: "No world is finished or on sale; there is no launch date.",
      notyet_3: "We are not charging anything at this stage.",
      notyet_3_res: "Nothing is for sale. There is only an optional, 100% refundable {p} reservation.",
      price_sub_res: "Tentative one-time prices: they may change. No world is for sale yet; the only thing you can pay for is the optional, refundable reservation.",
      demo_h: "How we imagine the park",
      demo_sub: "Illustrated concepts of the game: not screenshots of a working game. The app is in development.",
      concept_tag: "Illustrated concept",
      alt_map: "Map concept: town square with a kiosk, colorful houses and Milo",
      alt_g1: "Concept of the game Colorful Houses",
      alt_g2: "Concept of the game Build Your Little House",
      alt_g3: "Concept of the game Count the Flowerpots",
      cap_map: "The little town: a map to explore, not a menu.",
      cap_g1: "Colorful houses: every color also has a symbol.",
      cap_g2: "Build your little house: 2 to 4 piece puzzles.",
      cap_g3: "Count the flowerpots: numbers 1 to 3 with dots.",
      friends_h: "Milo and friends",
      friends_p: "Milo the axolotl is our guide. In design (no art yet): Balam the jaguar, Quetzali the quetzal, Moni the monarch butterfly, Xolo the xoloitzcuintle and Tita the sea turtle. All original characters.",
      worlds_h: "One free world and one-time-purchase adventures",
      worlds_sub: "Proposed worlds. The order we build them in depends on what families choose.",
      free: "Free",
      free_world_tag: "Free world · no ads",
      planned: "≈ {n} planned activities",
      status_prototype: "In prototype",
      status_concept: "In concept",
      status_backlog: "Proposed",
      one_time: "one-time purchase",
      ben_h: "What we want to build with you",
      b1_h: "No ads",
      b1_p: "No ads and no purchases in the kids' area. Purchases will be for adults only.",
      b2_h: "One-time purchases",
      b2_p: "Buy each world once and keep it, with no recurring charges. You'll be able to restore your purchases.",
      b3_h: "Culture and Spanish",
      b3_p: "Mexican traditions, food and games with Mexican Spanish audio and English support for adults.",
      b4_h: "Works offline",
      b4_p: "Designed to work without internet, with a parent area and printables for family play.",
      price_h: "Experimental pricing",
      price_sub: "Tentative one-time prices: they may change. No world is on sale yet and nothing is charged at this stage.",
      price_fine: "Bundles will only be sold once all their worlds exist. We don't sell access to future worlds. Final prices will be shown by your country's app store.",
      tier_single: "One world",
      tier_explorer_bundle: "Explorer Bundle · 2 worlds",
      tier_family_bundle: "Family Bundle · 3 worlds",
      tier_adventures_collection: "Mexican Adventures Collection · 6 worlds",
      tier_grand_collection: "Grand Mexico Collection · 12 worlds",
      per_world: "≈ {p} per world",
      example: "Example: {x}",
      featured: "Offer test",
      subexp_h: "Idea under evaluation: optional subscription",
      subexp_p: "Would you be interested in an optional {p}/month subscription with all published worlds? It doesn't exist and isn't sold: the main model is one-time purchases. Tell us your preference in the form.",
      mag_h: "In the meantime: Milo's printable lotería",
      mag_p: "A free extra to play as a family: 16 words in Spanish and English. Direct download, no sign-up. It is not part of the app or the reservation.",
      mag_btn: "Download PDF",
      beta_h: "Join the parent beta",
      beta_sub: "Adults only. We never ask for any information about children.",
      f_email: "Your email",
      e_email: "Please enter a valid email.",
      f_interest: "What matters most to you?",
      i_roots: "Sharing roots and traditions",
      i_spanish: "Practicing Spanish through play",
      i_both: "Both",
      f_worlds: "Which worlds would you like first? (optional, up to 3)",
      e_worlds: "Choose 3 worlds at most.",
      f_pay: "If you like it, how would you prefer to pay?",
      p_singles: "Buy only the worlds I want",
      p_bundle: "A bundle of several worlds",
      p_sub: "An optional subscription (if it existed)",
      p_unsure: "Not sure yet",
      f_adult: "I am 18 or older and I am a parent, guardian or family member.",
      f_privacy: "I have read the privacy notice and agree to be contacted about the beta.",
      f_news: "Optional: send me updates (I can unsubscribe at any time).",
      e_consent: "To continue, confirm you are an adult and accept the privacy notice.",
      ok_h: "Thank you!",
      ok_p: "Demo mode: this form does not send or store any data yet.",
      ok_p_test: "TEST sign-up saved on the local server. The confirmation link is printed in the server console.",
      ok_p_live: "We got your sign-up. We'll only email you about the parent beta.",
      live_broken: "Incomplete configuration: this site must not be published yet.",
      a3_live: "Only an adult's email and their form answers. We never ask for children's data. This page uses no cookies, analytics or ad pixels.",
      priv_h_live: "Privacy notice",
      priv_1_live: "Controller: {c}. Contact: {e}. This page uses no cookies, analytics or ad pixels.",
      priv_2_live: "Data we process: your email, your interest, up to 3 preferred worlds, how you'd prefer to pay, language and the ad that brought you here. Purpose: invite you to the parent beta and learn which worlds matter most. We never ask for or keep children's data.",
      priv_3_live: "Data is stored by our hosting and forms provider (Netlify, Inc., USA). We don't sell it or share it for advertising. We'll delete it when the beta ends or when you ask us at {e}. Version {v}.",
      e_send: "We couldn't sign you up. Please try again in a few minutes.",
      res_h: "Founding Family reservation",
      res_sub: "Optional and 100% refundable. The parent beta is still free.",
      res_terms_h: "Reservation terms",
      res_t1: "You reserve priority access to the app beta and a vote on the first one-time-purchase world we build.",
      res_t2: "The app is in development and has no launch date yet. The reservation is not a purchase of any world or a credit for in-app purchases, and it is not a subscription: it is a single payment.",
      res_t3: "Full refund whenever you ask, no questions asked, until launch.",
      res_t4: "If we don't deliver the beta within {d} days of your reservation, we refund you automatically.",
      res_t5: "Adults only. Payment is processed by Stripe; we never see or store your card details and we never ask for children's data.",
      res_t6: "How to get a refund: email {e} from the address you paid with. We refund the full amount to your card through Stripe; your bank may take 5 to 10 business days to show it.",
      res_accept: "I am 18 or older and accept the reservation terms.",
      e_res: "Please accept the terms to continue.",
      res_btn: "Reserve Early Access — {p}",
      res_qa: "QA · Stripe test mode (sandbox): no real money is charged. Use test cards only.",
      sticky_note_res: "App in development · optional refundable reservation",
      ok_res_link: "Want to secure your spot? Reserve early access (optional and refundable) ↓",
      res_btn_test: "Test reservation · {p} (simulation, no charge)",
      res_ok_h: "Reservation received!",
      res_ok_p: "The payment processor confirmed your reservation. You'll get its receipt by email. Thank you for supporting Little México from the start.",
      res_cancel: "No charge was made. You can reserve any time.",
      res_failed: "The payment didn't go through (card declined). No charge was made.",
      res_dup: "You already had a reservation with this email: we'll fully refund this second payment.",
      res_pending: "This page does not confirm payments. If you completed the payment, the Stripe receipt in your email is the confirmation. If you paid by mistake or twice, write to us and we'll refund everything.",
      faq_h: "FAQ",
      q1: "When will it be ready?",
      a1: "There is no confirmed date. First we want to learn whether families are interested; that answer decides whether we build the first version.",
      q4: "Will I have to pay monthly?",
      a4: "No. The plan is one free, ad-free world, and each additional world is bought once, with no recurring charges. We would only consider an optional subscription if families ask for it.",
      q6: "If I buy a world and later a bundle that includes it, do I pay twice?",
      a6: "The app will show which worlds you already own and which are new, ask you to confirm, and tell you if buying the worlds separately costs less. App stores set a fixed price for each bundle, so we can't discount what you already bought; that's why we won't suggest bundles that add nothing for you.",
      q7: "What if I switch phones?",
      a7: "You'll be able to restore your purchases with the same store account (App Store or Google Play), according to their rules.",
      q2: "My child barely speaks Spanish. Will it work?",
      a2: "The idea is to be very visual with short Spanish audio and English support for adults. We will test it with real families before promising anything.",
      q3: "What data do you collect?",
      a3: "On this page, none: the form is in demo mode. In the app, the plan is to keep progress on the device only, with no child accounts, no ads and no tracking.",
      q5: "More screen time?",
      a5: "Activities will last 1 to 3 minutes, with time limits for adults and challenges to do together off-screen.",
      priv_h: "Privacy notice (minimal draft)",
      priv_1: "Controller: the Little México team (working name). This page uses no cookies, analytics or ad pixels.",
      priv_2: "When sign-up is enabled, we will only ask for an adult's email, interest, preferred worlds and preferred way to pay, to invite them to the beta and, if they choose, send updates. We never ask for children's data. You can ask us to delete your data at any time.",
      priv_3: "This notice is a draft and requires legal review before publishing.",
      foot: "© 2026 Little México · Working name, trademark availability pending · Concept, not an available product."
    }
  };

  function pickLang() {
    var q = params.get("lang");
    if (q === "es" || q === "en") return q;
    var nav = (navigator.language || "es").toLowerCase();
    return nav.indexOf("es") === 0 ? "es" : "en";
  }
  function pickMsg() {
    var m = params.get("msg");
    if (m && EXP.messages[m]) return m;
    var alias = EXP.aliases.v[params.get("v")];
    return alias || EXP.default_message;
  }
  function pickOffer() {
    var o = params.get("offer");
    return o && EXP.offers[o] ? o : "none";
  }
  var lang = pickLang();
  var msg = pickMsg();
  var offer = pickOffer();

  function fmt(s, k, v) { return s.replace("{" + k + "}", v); }
  function money(amount, cur) { return (cur === "MXN" ? "$" + Math.round(amount) + " MXN" : "US$" + amount.toFixed(2)); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function worldsBy(tier) { return CAT.worlds.filter(function (w) { return w.tier === tier; }); }

  function worldCard(w, l, t) {
    var card = el("article", "world-card");
    card.setAttribute("data-world", w.world_id);
    var img = el("img");
    img.src = w.art; img.alt = ""; img.width = 64; img.height = 64; img.loading = "lazy";
    card.appendChild(img);
    var body = el("div", "wc-body");
    body.appendChild(el("h3", null, w.title[l]));
    body.appendChild(el("p", "wc-desc", w.description[l]));
    var chips = el("p", "chips");
    w.skills[l].forEach(function (s) { chips.appendChild(el("span", "chip", s)); });
    body.appendChild(chips);
    var meta = el("p", "wc-meta");
    meta.appendChild(el("span", "st st-" + w.status, t["status_" + w.status]));
    meta.appendChild(document.createTextNode(" · " + fmt(t.planned, "n", w.planned_activities)));
    body.appendChild(meta);
    card.appendChild(body);
    return card;
  }

  function renderWorlds(l) {
    var t = I18N[l];
    var free = document.getElementById("free-world");
    free.textContent = "";
    worldsBy("free").forEach(function (w) {
      var c = worldCard(w, l, t);
      c.classList.add("is-free");
      var tag = el("span", "tag-free", t.free_world_tag);
      c.insertBefore(tag, c.firstChild);
      free.appendChild(c);
    });
    var grid = document.getElementById("world-grid");
    grid.textContent = "";
    var single = CAT.price_tiers.single;
    worldsBy("premium").forEach(function (w) {
      var c = worldCard(w, l, t);
      c.querySelector(".wc-meta").appendChild(document.createTextNode(" · " + money(single.USD, "USD") + " " + t.one_time));
      grid.appendChild(c);
    });
  }

  function renderPlans(l) {
    var t = I18N[l];
    var box = document.getElementById("plans");
    box.textContent = "";
    var highlight = EXP.offers[offer].highlight;
    var counts = { single: 1 };
    var examples = {};
    CAT.products.forEach(function (p) {
      if (p.kind === "bundle") {
        counts[p.price_tier] = p.world_ids.length;
        if (!examples[p.price_tier]) examples[p.price_tier] = p.title[l];
      }
    });
    var tiers = ["single", "explorer_bundle", "family_bundle", "adventures_collection", "grand_collection"];
    tiers.forEach(function (tier) {
      var price = CAT.price_tiers[tier];
      var card = el("div", "plan" + (tier === highlight ? " featured" : ""));
      card.setAttribute("data-tier", tier);
      if (tier === highlight) card.appendChild(el("span", "tag", t.featured));
      card.appendChild(el("h3", null, t["tier_" + tier]));
      card.appendChild(el("p", "price", money(price.USD, "USD")));
      card.appendChild(el("p", "per", t.one_time + " · ≈ " + money(price.MXN, "MXN")));
      if (counts[tier] > 1) {
        card.appendChild(el("p", "per", fmt(t.per_world, "p", money(price.USD / counts[tier], "USD"))));
        if (examples[tier] && counts[tier] < 6) card.appendChild(el("p", "per ex", fmt(t.example, "x", examples[tier])));
      }
      box.appendChild(card);
    });
    var sub = document.getElementById("sub-exp");
    sub.hidden = !EXP.offers[offer].show_subscription_experiment;
    document.getElementById("subexp-p").textContent = fmt(t.subexp_p, "p", money(CAT.subscription_experiment.usd_month, "USD"));
  }

  function renderPicks(l) {
    var box = document.getElementById("world-picks");
    var checked = {};
    box.querySelectorAll("input:checked").forEach(function (i) { checked[i.value] = true; });
    box.textContent = "";
    worldsBy("premium").forEach(function (w) {
      var lab = el("label", "opt pick");
      var inp = el("input");
      inp.type = "checkbox"; inp.name = "worlds"; inp.value = w.world_id; inp.checked = !!checked[w.world_id];
      lab.appendChild(inp);
      lab.appendChild(el("span", null, " " + w.title[l]));
      box.appendChild(lab);
    });
  }

  function apply(l) {
    lang = l;
    var t = I18N[l];
    var m = EXP.messages[msg][l];
    document.documentElement.lang = l === "es" ? "es-MX" : "en-US";
    document.title = "Little México — " + m.headline.replace(/\.$/, "");
    document.querySelectorAll("[data-i18n]").forEach(function (e) {
      var k = e.getAttribute("data-i18n");
      if (t[k] !== undefined) e.textContent = t[k];
    });
    document.querySelectorAll("[data-i18n-alt]").forEach(function (e) {
      var k = e.getAttribute("data-i18n-alt");
      if (t[k] !== undefined) e.alt = t[k];
    });
    document.querySelectorAll("[data-msg]").forEach(function (e) { e.textContent = m[e.getAttribute("data-msg")]; });
    document.querySelectorAll(".lang button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === l));
    });
    var cta = l === "es" ? CAT.beta.cta_es : CAT.beta.cta_en;
    document.getElementById("cta-hero").textContent = cta;
    document.getElementById("cta-sticky").textContent = cta;
    document.getElementById("submit").textContent = cta;
    renderWorlds(l);
    renderPlans(l);
    renderPicks(l);
    if (TEST) document.getElementById("ok-p").textContent = t.ok_p_test;
    if (LIVE) {
      document.getElementById("ok-p").textContent = t.ok_p_live;
      document.querySelector("[data-i18n=a3]").textContent = t.a3_live;
      document.getElementById("priv-h").textContent = t.priv_h_live;
      var fill = function (s) { return s.replace(/\{c\}/g, CFG.controller || "—").replace(/\{e\}/g, CFG.contactEmail || "—").replace(/\{v\}/g, CFG.privacyVersion || ""); };
      document.querySelector("[data-i18n=priv_1]").textContent = fill(t.priv_1_live);
      document.querySelector("[data-i18n=priv_2]").textContent = fill(t.priv_2_live);
      document.querySelector("[data-i18n=priv_3]").textContent = fill(t.priv_3_live);
      document.getElementById("mode-banner").textContent = t.live_broken;
    }
    var amount = "US$" + CAT.reservation.amount_usd;
    var ctaAmount = "$" + CAT.reservation.amount_usd;  // CTA aprobado: «— $5 USD» (ES) y «— $5» (EN)
    document.querySelector(".res-amount").textContent = amount;
    document.getElementById("res-t4").textContent = fmt(t.res_t4, "d", CAT.reservation.refund_deadline_days);
    document.getElementById("res-btn").textContent = TEST ? fmt(t.res_btn_test, "p", amount) : fmt(t.res_btn, "p", ctaAmount);
    document.getElementById("res-t6").textContent = t.res_t6.replace("{e}", CFG.contactEmail || "playlittlemexico@gmail.com");
    document.getElementById("res-qa").textContent = t.res_qa;
    document.getElementById("ok-res").textContent = t.ok_res_link;
    if (RES_ON) {  // con reserva activa, la página no puede decir «no cobramos nada» (honestidad)
      document.querySelector("[data-i18n=notyet_3]").textContent = fmt(t.notyet_3_res, "p", amount);
      document.querySelector("[data-i18n=price_sub]").textContent = t.price_sub_res;
      var sn = document.querySelector("[data-i18n=sticky_note]");
      if (sn) sn.textContent = t.sticky_note_res;
    }
  }

  document.querySelectorAll(".lang button").forEach(function (b) {
    b.addEventListener("click", function () { apply(b.getAttribute("data-lang")); });
  });

  // Parámetros del experimento: solo se adjuntarían al envío; en modo demo no salen del navegador.
  function setHidden() {
    document.getElementById("msg").value = msg;
    document.getElementById("offer").value = offer;
    document.getElementById("utm_campaign").value = (params.get("utm_campaign") || "").slice(0, 80);
    // utm_content = id del anuncio (p. ej. LA14-A-reel): atribución por creativo, sin datos de la persona
    document.getElementById("utm_content").value = (params.get("utm_content") || "").slice(0, 80);
  }
  setHidden();

  var form = document.getElementById("beta-form");
  var email = document.getElementById("email");
  var emailErr = document.getElementById("email-err");
  var consentErr = document.getElementById("consent-err");
  var worldsErr = document.getElementById("worlds-err");
  var success = document.getElementById("success");
  var sendErr = document.getElementById("send-err");
  var submitBtn = document.getElementById("submit");
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function selectedWorlds() {
    return Array.prototype.map.call(form.querySelectorAll("input[name=worlds]:checked"), function (i) { return i.value; });
  }
  form.addEventListener("change", function (ev) {
    if (ev.target.name === "worlds") worldsErr.hidden = selectedWorlds().length <= MAX_WORLDS;
  });

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    success.hidden = true;
    var okEmail = EMAIL_RE.test(email.value.trim());
    email.setAttribute("aria-invalid", String(!okEmail));
    emailErr.hidden = okEmail;
    var picks = selectedWorlds();
    var okWorlds = picks.length <= MAX_WORLDS;
    worldsErr.hidden = okWorlds;
    var okConsent = document.getElementById("adult").checked && document.getElementById("privacy").checked;
    consentErr.hidden = okConsent;
    if (!okEmail) { email.focus(); return; }
    if (!okWorlds) { form.querySelector("input[name=worlds]").focus(); return; }
    if (!okConsent) { document.getElementById("adult").focus(); return; }
    var payload = {
      email: email.value.trim(),
      interest: (form.querySelector("input[name=interest]:checked") || {}).value,
      worlds: picks,
      pay_pref: (form.querySelector("input[name=pay_pref]:checked") || {}).value,
      adult: true,
      privacy: true,
      news: document.getElementById("news").checked,
      msg: msg,
      offer: offer,
      utm_campaign: document.getElementById("utm_campaign").value,
      utm_content: document.getElementById("utm_content").value,
      lang: lang
    };
    var hp = form.querySelector("input[name=bot-field]");
    if (LIVE && hp && hp.value) { done(); return; } // trampa anti-spam: no se envía nada
    if ((TEST || LIVE_READY) && CFG.leadEndpoint) {
      sendErr.hidden = true;
      submitBtn.disabled = true;
      // Mismo origen: el navegador debe enviar la cookie de acceso si el sitio está protegido en Netlify
      // (con "omit" el POST llegaba sin ella → 401 → «No pudimos registrarte»). No hay cookies propias.
      var opts = { method: "POST", credentials: "same-origin" };
      if (LIVE) {
        // Netlify Forms: urlencoded con form-name y los mismos nombres que el formulario estático oculto.
        payload.news = false;
        var body = new URLSearchParams();
        body.append("form-name", CFG.formName);
        body.append("bot-field", "");
        body.append("privacy_version", CFG.privacyVersion || "");
        Object.keys(payload).forEach(function (k) { body.append(k, Array.isArray(payload[k]) ? payload[k].join(",") : String(payload[k])); });
        opts.headers = { "Content-Type": "application/x-www-form-urlencoded" };
        opts.body = body.toString();
      } else {
        opts.headers = { "Content-Type": "application/json" };
        opts.body = JSON.stringify(payload);
      }
      // Única llamada de red de la landing: modo test (servidor local) o live (Netlify Forms, mismo dominio).
      fetch(CFG.leadEndpoint, opts)
        .then(function (r) { if (!r.ok) throw new Error(String(r.status)); done(); })
        .catch(function (e) {
          // Código visible (p. ej. «401») para diagnosticar sin herramientas; nunca incluye datos de la persona.
          var code = /^\d{3}$/.test(e && e.message) ? " (" + e.message + ")" : "";
          sendErr.textContent = I18N[lang].e_send + code;
          sendErr.hidden = false;
        })
        .then(function () { submitBtn.disabled = false; });
      return;
    }
    // MODO DEMO: no se envía ni se guarda nada.
    done();
  });

  function done() {
    form.reset();
    setHidden();
    success.hidden = false;
  }

  // Reserva: visible solo si hay URL configurada y (modo test, o reserva habilitada en el catálogo).
  var reserve = document.getElementById("reserva");
  if (RES_ON) {
    reserve.hidden = false;
    document.getElementById("res-qa").hidden = !QA;
    document.getElementById("ok-res").hidden = false;  // tras registrarse: enlace a la reserva opcional
    var resErr = document.getElementById("res-err");
    document.getElementById("res-btn").addEventListener("click", function (ev) {
      ev.preventDefault();
      var ok = document.getElementById("res-accept").checked;
      resErr.hidden = ok;
      if (!ok) { document.getElementById("res-accept").focus(); return; }
      var sep = CFG.reservationUrl.indexOf("?") === -1 ? "?" : "&";
      var local = CFG.reservationUrl.charAt(0) === "/";
      var utmc = (params.get("utm_content") || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 80);
      window.location.href = CFG.reservationUrl + (local
        ? sep + "lang=" + lang + "&msg=" + msg + "&offer=" + offer + "&utm_content=" + utmc
        : sep + "client_reference_id=" + (utmc || "sin_utm") + "__" + lang);  // atribución D-036: <anuncio>__<idioma>
    });
    // Regreso del checkout (D-028): la URL NUNCA confirma un pago. En modo prueba se pregunta el estado
    // al servidor, que lo deriva de eventos firmados del procesador. Sin ese servicio (sitio estático),
    // se muestra un aviso neutral: la confirmación es el recibo de Stripe.
    if (params.get("reserva") === "return") {
      var sid = params.get("session_id") || "";
      var show = function (id) { document.getElementById(id).hidden = false; };
      if (TEST && /^cs_test_[A-Za-z0-9]{6,40}$/.test(sid)) {
        fetch("/api/reservation/status?session_id=" + encodeURIComponent(sid), { headers: { Accept: "application/json" } })
          .then(function (r) { return r.json(); })
          .then(function (j) {
            var map = { paid: "res-ok", duplicate: "res-dup", failed: "res-failed", cancelled: "res-cancel" };
            show(map[j.status] || "res-pending");
          })
          .catch(function () { show("res-pending"); });
      } else {
        show("res-pending");
      }
    }
  }
  if (TEST) document.getElementById("mode-banner").hidden = false;
  if (LIVE) {
    // Sin doble opt-in todavía: no se ofrece la casilla de novedades.
    document.getElementById("news").closest("label").hidden = true;
    if (!LIVE_READY) { document.getElementById("mode-banner").hidden = false; submitBtn.disabled = true; }
  }

  // CTA fijo en móvil (CRO, D-029): aparece cuando el CTA del inicio ya no se ve y se oculta
  // al llegar al formulario. Sin urgencia ni precios; repite el aviso «en desarrollo».
  (function stickyCta() {
    var bar = document.getElementById("sticky-cta");
    if (!bar || !window.matchMedia) return;
    var mq = window.matchMedia("(max-width: 860px)");
    var hero = document.getElementById("cta-hero"), beta = document.getElementById("beta");
    var update = function () {
      var pastHero = hero.getBoundingClientRect().bottom < 0;
      var atForm = beta.getBoundingClientRect().top < window.innerHeight * 0.85;
      bar.hidden = !mq.matches || !pastHero || atForm;
    };
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  })();

  apply(lang);
})();
