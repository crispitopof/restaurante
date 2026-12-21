const INTERVALO_MS = 5000;
const MINUTOS_DEMORA = 15;

const FLUJO = {
  pendiente: { siguiente: "preparando", accion: "Empezar a preparar" },
  preparando: { siguiente: "listo", accion: "Marcar como listo" },
  listo: { siguiente: "entregado", accion: "Entregado ✓" },
};

const fmt = (n) => `$${Number(n).toFixed(2)}`;

// Nombre y mesa los escribe el cliente: escapar siempre antes de meterlos en HTML.
const esc = (valor) =>
  String(valor).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]
  );

const els = {
  board: document.getElementById("board"),
  reloj: document.getElementById("reloj"),
  sync: document.getElementById("syncStatus"),
  statPedidos: document.getElementById("statPedidos"),
  statVendido: document.getElementById("statVendido"),
  statPromedio: document.getElementById("statPromedio"),
  statTop: document.getElementById("statTop"),
};

let pedidos = [];
let idsConocidos = null; // null hasta la primera carga, para no resaltar todo al abrir
let nuevos = new Set();

const horaCorta = (fecha = new Date()) =>
  fecha.toLocaleTimeString("es-MX", { hour: "2-digit", minute: "2-digit" });

function minutosDesde(iso) {
  return Math.max(0, Math.floor((Date.now() - new Date(iso).getTime()) / 60000));
}

function textoTiempo(min) {
  if (min < 1) return "ahora mismo";
  if (min < 60) return `hace ${min} min`;
  return `hace ${Math.floor(min / 60)} h ${min % 60} min`;
}

function tarjeta(p) {
  const min = minutosDesde(p.creado);
  const tarde = p.estado !== "listo" && min >= MINUTOS_DEMORA;
  const paso = FLUJO[p.estado];
  const clases = ["order-card", tarde && "is-late", nuevos.has(p.id) && "is-new"]
    .filter(Boolean)
    .join(" ");
  const items = p.items
    .map((i) => `<li><span class="qty">${i.cantidad}×</span>${esc(i.nombre)}</li>`)
    .join("");

  return `
    <article class="${clases}">
      <div class="order-top">
        <div>
          <span class="dish-code">${esc(p.folio)}</span>
          <h3 class="order-mesa">${esc(p.mesa)}</h3>
          <p class="order-cliente">${esc(p.cliente)}</p>
        </div>
        <span class="order-time" title="Recibido a las ${horaCorta(new Date(p.creado))}">
          ${textoTiempo(min)}
        </span>
      </div>
      <ul class="order-items">${items}</ul>
      <button type="button" class="btn-primary btn-advance" data-id="${p.id}" data-next="${paso.siguiente}">
        ${paso.accion}
      </button>
    </article>
  `;
}

function renderTablero() {
  for (const estado of Object.keys(FLUJO)) {
    const lista = pedidos.filter((p) => p.estado === estado);
    document.getElementById(`count-${estado}`).textContent = lista.length;
    document.getElementById(`col-${estado}`).innerHTML = lista.length
      ? lista.map(tarjeta).join("")
      : `<p class="board-empty">Nada por aquí 🌸</p>`;
  }
}

function renderResumen(r) {
  els.statPedidos.textContent = r.pedidos;
  els.statVendido.textContent = fmt(r.vendido);
  els.statPromedio.textContent = fmt(r.ticket_promedio);
  els.statTop.innerHTML = r.top_platillos.length
    ? r.top_platillos
        .map((t) => `<li><span>${esc(t.nombre)}</span><b>${t.cantidad}</b></li>`)
        .join("")
    : `<li class="stat-empty">Sin pedidos todavía</li>`;
}

async function cargar() {
  try {
    const [resPedidos, resResumen] = await Promise.all([
      fetch("/api/pedidos"),
      fetch("/api/resumen"),
    ]);
    if (!resPedidos.ok || !resResumen.ok) throw new Error("respuesta inválida");
    const { pedidos: lista } = await resPedidos.json();
    const resumen = await resResumen.json();

    nuevos = new Set(idsConocidos ? lista.filter((p) => !idsConocidos.has(p.id)).map((p) => p.id) : []);
    idsConocidos = new Set(lista.map((p) => p.id));
    pedidos = lista;

    renderTablero();
    renderResumen(resumen);
    els.sync.textContent = `Actualizado ${new Date().toLocaleTimeString("es-MX")}`;
    els.sync.classList.remove("sync-error");
  } catch {
    els.sync.textContent = "Sin conexión con el servidor";
    els.sync.classList.add("sync-error");
  }
}

els.board.addEventListener("click", async (e) => {
  const btn = e.target.closest(".btn-advance");
  if (!btn) return;
  btn.disabled = true;
  try {
    const res = await fetch(`/api/pedidos/${btn.dataset.id}/estado`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ estado: btn.dataset.next }),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      alert(data.error || "No se pudo actualizar el pedido.");
    }
  } catch {
    alert("Error de conexión con el servidor.");
  }
  await cargar();
});

function tic() {
  els.reloj.textContent = horaCorta();
}

tic();
setInterval(tic, 15000);
cargar();
setInterval(cargar, INTERVALO_MS);
