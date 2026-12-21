const state = {
  iva: 0.16,
  categorias: [],
  platillos: [],
  categoriaActiva: "Todos",
  busqueda: "",
  pedido: {}, // { codigo: cantidad }
  propinaPct: 10,
};

const fmt = (n) => `$${Number(n).toFixed(2)}`;

const els = {
  categoryTabs: document.getElementById("categoryTabs"),
  searchInput: document.getElementById("searchInput"),
  menuContainer: document.getElementById("menuContainer"),
  cartItems: document.getElementById("cartItems"),
  cartCountLabel: document.getElementById("cartCountLabel"),
  clearCartBtn: document.getElementById("clearCartBtn"),
  tipButtons: document.getElementById("tipButtons"),
  subtotalVal: document.getElementById("subtotalVal"),
  ivaLabel: document.getElementById("ivaLabel"),
  ivaVal: document.getElementById("ivaVal"),
  tipLabel: document.getElementById("tipLabel"),
  tipVal: document.getElementById("tipVal"),
  totalVal: document.getElementById("totalVal"),
  checkoutBtn: document.getElementById("checkoutBtn"),
  clienteInput: document.getElementById("clienteInput"),
  mesaInput: document.getElementById("mesaInput"),
  ticketModal: document.getElementById("ticketModal"),
  ticketMeta: document.getElementById("ticketMeta"),
  ticketBody: document.getElementById("ticketBody"),
  closeModalBtn: document.getElementById("closeModalBtn"),
  printTicketBtn: document.getElementById("printTicketBtn"),
};

async function cargarMenu() {
  try {
    const res = await fetch("/api/menu");
    if (!res.ok) throw new Error("No se pudo cargar el menú");
    const data = await res.json();
    state.iva = data.iva ?? 0.16;
    state.categorias = data.categorias ?? [];
    state.platillos = data.platillos ?? [];
    els.ivaLabel.textContent = `IVA (${Math.round(state.iva * 100)}%)`;
    renderTabs();
    renderMenu();
    renderCart();
  } catch (err) {
    els.menuContainer.innerHTML = `<p class="no-results">Error al cargar el menú: ${err.message}</p>`;
  }
}

function renderTabs() {
  const todas = ["Todos", ...state.categorias];
  els.categoryTabs.innerHTML = todas
    .map(
      (cat) => `
      <button
        type="button"
        class="tab-btn ${state.categoriaActiva === cat ? "active" : ""}"
        data-cat="${cat}"
      >
        ${cat}
      </button>
    `
    )
    .join("");
}

function renderMenu() {
  const query = state.busqueda.trim().toLowerCase();
  const filtrados = state.platillos.filter((p) => {
    const matchCat = state.categoriaActiva === "Todos" || p.categoria === state.categoriaActiva;
    const matchText =
      !query ||
      p.nombre.toLowerCase().includes(query) ||
      p.descripcion.toLowerCase().includes(query) ||
      p.codigo.toLowerCase().includes(query);
    return matchCat && matchText;
  });

  if (filtrados.length === 0) {
    els.menuContainer.innerHTML = `
      <div class="no-results">
        No encontramos platillos que coincidan con tu búsqueda.
      </div>
    `;
    return;
  }

  const categoriasVisibles =
    state.categoriaActiva === "Todos" ? state.categorias : [state.categoriaActiva];

  const html = categoriasVisibles
    .map((cat) => {
      const items = filtrados.filter((p) => p.categoria === cat);
      if (items.length === 0) return "";
      const cards = items
        .map((p) => {
          const qty = state.pedido[p.codigo] || 0;
          const control =
            qty > 0
              ? `
              <div class="stepper">
                <button type="button" data-action="dec" data-code="${p.codigo}" aria-label="Quitar uno">−</button>
                <span>${qty}</span>
                <button type="button" data-action="inc" data-code="${p.codigo}" aria-label="Agregar uno">+</button>
              </div>`
              : `<button type="button" class="btn-add" data-action="inc" data-code="${p.codigo}">+ Agregar</button>`;

          return `
            <article class="dish-card ${qty > 0 ? "in-cart" : ""}">
              <div>
                <div class="dish-top">
                  <div>
                    <span class="dish-code">${p.codigo}</span>
                    <h3 class="dish-name">${p.nombre}</h3>
                  </div>
                  <div class="dish-price">${fmt(p.precio)}</div>
                </div>
                <p class="dish-desc">${p.descripcion}</p>
              </div>
              <div class="dish-footer">${control}</div>
            </article>
          `;
        })
        .join("");

      return `
        <section class="category-group">
          <h2 class="category-heading">${cat}</h2>
          <div class="dishes-grid">${cards}</div>
        </section>
      `;
    })
    .join("");

  els.menuContainer.innerHTML = html;
}

function renderCart() {
  const entries = Object.entries(state.pedido).filter(([, qty]) => qty > 0);
  const totalUnidades = entries.reduce((acc, [, qty]) => acc + qty, 0);

  els.cartCountLabel.textContent =
    totalUnidades === 1 ? "1 platillo seleccionado" : `${totalUnidades} platillos seleccionados`;
  els.clearCartBtn.hidden = entries.length === 0;
  els.checkoutBtn.disabled = entries.length === 0;

  if (entries.length === 0) {
    els.cartItems.innerHTML = `
      <div class="empty-cart">
        <div class="empty-icon">🍽️</div>
        <p>Tu pedido está vacío.</p>
        <span>Elige platillos del menú para comenzar.</span>
      </div>
    `;
  } else {
    els.cartItems.innerHTML = entries
      .map(([codigo, qty]) => {
        const p = state.platillos.find((item) => item.codigo === codigo);
        if (!p) return "";
        return `
          <div class="cart-row">
            <div class="cart-row-info">
              <div class="cart-row-name">${p.nombre}</div>
              <div class="cart-row-meta">${fmt(p.precio)} c/u</div>
            </div>
            <div class="cart-row-actions">
              <div class="stepper">
                <button type="button" data-action="dec" data-code="${codigo}" aria-label="Quitar uno">−</button>
                <span>${qty}</span>
                <button type="button" data-action="inc" data-code="${codigo}" aria-label="Agregar uno">+</button>
              </div>
              <div class="cart-row-price">${fmt(p.precio * qty)}</div>
            </div>
          </div>
        `;
      })
      .join("");
  }

  const subtotal = entries.reduce((acc, [codigo, qty]) => {
    const p = state.platillos.find((item) => item.codigo === codigo);
    return acc + (p ? p.precio * qty : 0);
  }, 0);

  const iva = subtotal * state.iva;
  const propina = subtotal * (state.propinaPct / 100);
  const total = subtotal + iva + propina;

  els.subtotalVal.textContent = fmt(subtotal);
  els.ivaVal.textContent = fmt(iva);
  els.tipLabel.textContent = `Propina (${state.propinaPct}%)`;
  els.tipVal.textContent = fmt(propina);
  els.totalVal.textContent = fmt(total);
}

function actualizarCantidad(codigo, delta) {
  const actual = state.pedido[codigo] || 0;
  const siguiente = actual + delta;
  if (siguiente <= 0) {
    delete state.pedido[codigo];
  } else {
    state.pedido[codigo] = siguiente;
  }
  renderMenu();
  renderCart();
}

async function enviarPedido() {
  const items = Object.entries(state.pedido).map(([codigo, cantidad]) => ({
    codigo,
    cantidad,
  }));
  if (items.length === 0) return;

  els.checkoutBtn.disabled = true;
  els.checkoutBtn.textContent = "Procesando...";

  try {
    const res = await fetch("/api/pedido", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        items,
        propina_pct: state.propinaPct,
        cliente: els.clienteInput.value,
        mesa: els.mesaInput.value,
      }),
    });

    const ticket = await res.json();
    if (!res.ok) {
      alert(ticket.error || "No se pudo procesar el pedido.");
      return;
    }

    mostrarTicket(ticket);
    state.pedido = {};
    renderMenu();
    renderCart();
  } catch (err) {
    alert("Error de conexión con el servidor.");
  } finally {
    els.checkoutBtn.textContent = "Finalizar Pedido";
    els.checkoutBtn.disabled = Object.keys(state.pedido).length === 0;
  }
}

function mostrarTicket(ticket) {
  els.ticketMeta.textContent = `Folio ${ticket.folio} · ${ticket.fecha} · ${ticket.cliente} (${ticket.mesa})`;
  const lines = ticket.items
    .map(
      (item) => `
      <div class="ticket-line">
        <span>${item.cantidad} × ${item.nombre}</span>
        <span>${fmt(item.importe)}</span>
      </div>
    `
    )
    .join("");

  els.ticketBody.innerHTML = `
    ${lines}
    <hr class="ticket-divider" />
    <div class="ticket-line"><span>Subtotal</span><span>${fmt(ticket.subtotal)}</span></div>
    <div class="ticket-line"><span>IVA (${ticket.iva_pct}%)</span><span>${fmt(ticket.iva)}</span></div>
    <div class="ticket-line"><span>Propina (${ticket.propina_pct}%)</span><span>${fmt(ticket.propina)}</span></div>
    <hr class="ticket-divider" />
    <div class="ticket-line ticket-total"><span>TOTAL PAGADO</span><span>${fmt(ticket.total)}</span></div>
  `;
  els.ticketModal.hidden = false;
}

// Eventos
els.categoryTabs.addEventListener("click", (e) => {
  const btn = e.target.closest(".tab-btn");
  if (!btn) return;
  state.categoriaActiva = btn.dataset.cat;
  renderTabs();
  renderMenu();
});

els.searchInput.addEventListener("input", (e) => {
  state.busqueda = e.target.value;
  renderMenu();
});

const handleQuantityClick = (e) => {
  const btn = e.target.closest("[data-action]");
  if (!btn) return;
  const { action, code } = btn.dataset;
  actualizarCantidad(code, action === "inc" ? 1 : -1);
};

els.menuContainer.addEventListener("click", handleQuantityClick);
els.cartItems.addEventListener("click", handleQuantityClick);

els.clearCartBtn.addEventListener("click", () => {
  state.pedido = {};
  renderMenu();
  renderCart();
});

els.tipButtons.addEventListener("click", (e) => {
  const btn = e.target.closest(".tip-btn");
  if (!btn) return;
  state.propinaPct = Number(btn.dataset.tip);
  els.tipButtons.querySelectorAll(".tip-btn").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");
  renderCart();
});

els.checkoutBtn.addEventListener("click", enviarPedido);

els.closeModalBtn.addEventListener("click", () => {
  els.ticketModal.hidden = true;
});

els.ticketModal.addEventListener("click", (e) => {
  if (e.target === els.ticketModal) {
    els.ticketModal.hidden = true;
  }
});

els.printTicketBtn.addEventListener("click", () => window.print());

cargarMenu();
