// Decoración de flor de sakura: ramas en el encabezado y pétalos que caen.
// Se comparte entre el menú (index.html) y la pantalla de cocina (cocina.html).
(() => {
  const SPRITE = `
  <svg class="sakura-sprite" aria-hidden="true" focusable="false">
    <defs>
      <symbol id="sakura-flor" viewBox="-24 -24 48 48">
        <g fill="#ffd3e0" stroke="#f29bb7" stroke-width="0.9">
          <path id="sakura-petalo" d="M0 -3C-9 -8 -11 -18 -4.5 -22L0 -18.5L4.5 -22C11 -18 9 -8 0 -3Z" />
          <use href="#sakura-petalo" transform="rotate(72)" />
          <use href="#sakura-petalo" transform="rotate(144)" />
          <use href="#sakura-petalo" transform="rotate(216)" />
          <use href="#sakura-petalo" transform="rotate(288)" />
        </g>
        <circle r="4.4" fill="#e6608a" />
        <g fill="#a92d58">
          <circle cx="0" cy="-7.5" r="1.2" />
          <circle cx="7.1" cy="-2.3" r="1.2" />
          <circle cx="4.4" cy="6.1" r="1.2" />
          <circle cx="-4.4" cy="6.1" r="1.2" />
          <circle cx="-7.1" cy="-2.3" r="1.2" />
        </g>
      </symbol>

      <symbol id="sakura-rama" viewBox="0 0 460 240">
        <g fill="none" stroke="#3b2230" stroke-linecap="round">
          <path d="M-20 30C70 46 140 40 215 78S350 128 455 118" stroke-width="8" />
          <path d="M118 46C138 80 148 112 138 150" stroke-width="4" />
          <path d="M250 90C280 62 310 42 346 34" stroke-width="4" />
          <path d="M330 120C340 150 360 170 394 182" stroke-width="3" />
        </g>
        <g fill="#ff9fbd">
          <circle cx="60" cy="40" r="3.6" />
          <circle cx="182" cy="62" r="3.4" />
          <circle cx="240" cy="84" r="3.6" />
          <circle cx="328" cy="40" r="3.2" />
          <circle cx="366" cy="168" r="3.4" />
          <circle cx="450" cy="116" r="3.6" />
        </g>
        <use href="#sakura-flor" x="76" y="19" width="38" height="38" transform="rotate(12 95 38)" />
        <use href="#sakura-flor" x="135" y="43" width="30" height="30" transform="rotate(-20 150 58)" />
        <use href="#sakura-flor" x="116" y="92" width="24" height="24" />
        <use href="#sakura-flor" x="121" y="133" width="34" height="34" transform="rotate(30 138 150)" />
        <use href="#sakura-flor" x="194" y="51" width="42" height="42" transform="rotate(-8 215 72)" />
        <use href="#sakura-flor" x="248" y="82" width="28" height="28" transform="rotate(40 262 96)" />
        <use href="#sakura-flor" x="284" y="36" width="32" height="32" />
        <use href="#sakura-flor" x="329" y="13" width="38" height="38" transform="rotate(18 348 32)" />
        <use href="#sakura-flor" x="305" y="105" width="26" height="26" transform="rotate(-30 318 118)" />
        <use href="#sakura-flor" x="351" y="139" width="22" height="22" />
        <use href="#sakura-flor" x="378" y="165" width="34" height="34" transform="rotate(22 395 182)" />
        <use href="#sakura-flor" x="402" y="94" width="36" height="36" transform="rotate(-14 420 112)" />
      </symbol>
    </defs>
  </svg>`;

  const rama = (lado) =>
    `<svg class="hero-branch hero-branch-${lado}" viewBox="0 0 460 240" aria-hidden="true" focusable="false">
       <use href="#sakura-rama" width="460" height="240" />
     </svg>`;

  document.body.insertAdjacentHTML("afterbegin", SPRITE);
  document.querySelectorAll(".hero").forEach((hero) => {
    hero.insertAdjacentHTML("afterbegin", rama("left") + rama("right"));
  });

  // Pétalos cayendo (se omiten si el usuario prefiere menos movimiento).
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const capa = document.createElement("div");
  capa.className = "petal-layer";
  capa.setAttribute("aria-hidden", "true");

  const cantidad = window.innerWidth < 700 ? 10 : 18;
  for (let i = 0; i < cantidad; i++) {
    const petalo = document.createElement("span");
    petalo.className = "petal";
    const caida = 10 + Math.random() * 10;
    petalo.style.setProperty("--x", `${Math.random() * 100}vw`);
    petalo.style.setProperty("--size", `${9 + Math.random() * 9}px`);
    petalo.style.setProperty("--fall", `${caida}s`);
    petalo.style.setProperty("--sway", `${2.5 + Math.random() * 3}s`);
    petalo.style.setProperty("--delay", `${-Math.random() * caida}s`);
    petalo.style.setProperty("--drift", `${(Math.random() * 2 - 1) * 120}px`);
    capa.appendChild(petalo);
  }
  document.body.appendChild(capa);
})();
