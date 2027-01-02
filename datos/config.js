/*
  CONFIGURACIÓN GENERAL — edita aquí tus enlaces.
  Si un "url" está vacío (""), esa opción no se muestra (o sale como "Próximamente" en Créditos).
*/
window.DC_CONFIG = {
  titulo: "Día Cero: Carne y Acero",
  autor: "JoshdaBark",
  lema: "Escrito por Josh. Registrado por BARK.",
  anio: "2026–2027",
  sitio: "https://daycero.vercel.app/",

  // Redes sociales (URL completa del perfil). Las que tienen URL salen en la página.
  redes: [
    { nombre: "TikTok", usuario: "@bitacoradebark", url: "https://www.tiktok.com/@bitacoradebark", icono: "tiktok", nota: "La historia narrada en video" },
    { nombre: "Instagram", usuario: "@joshdabark", url: "https://www.instagram.com/joshdabark/", icono: "instagram", nota: "Adelantos y personajes" },
    { nombre: "YouTube", usuario: "JoshdaBark", url: "https://www.youtube.com/channel/UCQNN6_MEQybzm-Aoo0d6KPA", icono: "youtube", nota: "Las canciones de cada personaje" },
    { nombre: "Discord", usuario: "Comunidad Día Cero", url: "", icono: "discord", nota: "Teorías y votaciones" }
  ],

  /*
    DONACIONES — el servicio cobra y te deposita a ti. Pega aquí tu enlace cuando crees tu cuenta.
    Solo se muestran las que tienen "url". La primera con enlace sale como "Recomendada".
    - Mercado Pago: en la app, "Cobrar" → "Link de pago", con monto abierto para que cada quien
      ponga cuánto quiere dar. El dinero llega a tu cuenta de Mercado Pago y lo pasas a tu banco.
    - Ko-fi: crea tu página en ko-fi.com y conecta Stripe para recibir pagos de otros países.
  */
  donaciones: [
    { nombre: "Mercado Pago", detalle: "Desde México, en pesos", texto: "Con tarjeta de débito o crédito, o con tu saldo de Mercado Pago.", url: "https://link.mercadopago.com.mx/joshd" },
    { nombre: "Ko-fi", detalle: "Desde cualquier país", texto: "Invítale un café a BARK con tarjeta, desde 1 dólar.", url: "" }
  ],

  /*
    TRANSFERENCIA (opcional) — si quieres mostrar tus datos para transferencia SPEI,
    escríbelos tú aquí. Si "clabe" está vacía, esta tarjeta no aparece.
  */
  transferencia: { banco: "", titular: "", clabe: "" },

  // Otros lugares donde vive la historia
  enlaces: {
    playLibros: "",   // ficha del libro en Google Play Libros
    roblox: "",       // experiencia de Roblox
    videos: "https://www.tiktok.com/@bitacoradebark",   // donde están los videos narrados
    canciones: "https://www.youtube.com/channel/UCQNN6_MEQybzm-Aoo0d6KPA"  // donde están los videos de las canciones
  },

  // Personas que apoyaron (aparecen en Créditos). Ej: { nombre: "Ana", nota: "Primera donadora" }
  agradecimientos: []
};
