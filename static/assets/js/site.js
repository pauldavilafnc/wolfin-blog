/* Wolfin Insights — interações leves (sem bibliotecas) */
(function () {
  "use strict";
  var base = document.body.getAttribute("data-base") || "";

  /* ---------- menu do celular ---------- */
  var botaoMenu = document.querySelector("[data-menu]");
  var gaveta = document.getElementById("gaveta");
  if (botaoMenu && gaveta) {
    botaoMenu.addEventListener("click", function () {
      var abrir = gaveta.hidden;
      gaveta.hidden = !abrir;
      botaoMenu.setAttribute("aria-expanded", String(abrir));
      botaoMenu.setAttribute("aria-label", abrir ? "Fechar menu" : "Abrir menu");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !gaveta.hidden) { gaveta.hidden = true; botaoMenu.setAttribute("aria-expanded", "false"); botaoMenu.focus(); }
    });
    gaveta.addEventListener("click", function (e) { if (e.target.closest("a")) gaveta.hidden = true; });
  }

  /* ---------- busca e filtros (página inicial) ---------- */
  var campo = document.getElementById("q");
  var lista = document.getElementById("lista");
  if (campo && lista) {
    var cartoes = Array.prototype.slice.call(lista.querySelectorAll(".cartao"));
    var chips = Array.prototype.slice.call(document.querySelectorAll(".chip-f[data-f]"));
    var resultado = document.getElementById("resultado");
    var semRes = document.getElementById("sem-res");
    var textoCompleto = {};
    var catAtual = "";
    var carregou = false;

    var normalizar = function (s) {
      return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
    };
    var carregarIndice = function () {
      if (carregou) return;
      carregou = true;
      fetch(base + "/busca.json").then(function (r) { return r.ok ? r.json() : []; }).then(function (dados) {
        dados.forEach(function (d) { textoCompleto[d.s] = normalizar(d.x); });
        aplicar();
      }).catch(function () {});
    };
    var aplicar = function () {
      var termos = normalizar(campo.value).split(/\s+/).filter(Boolean);
      var n = 0;
      cartoes.forEach(function (c) {
        var alvo = normalizar(c.getAttribute("data-busca")) + " " + (textoCompleto[c.getAttribute("data-slug")] || "");
        var ok = (!catAtual || c.getAttribute("data-cat") === catAtual) &&
          termos.every(function (t) { return alvo.indexOf(t) !== -1; });
        c.hidden = !ok;
        if (ok) n++;
      });
      var filtrando = termos.length || catAtual;
      resultado.textContent = filtrando ? (n === 1 ? "1 artigo encontrado" : n + " artigos encontrados") : "";
      semRes.hidden = n !== 0 || !cartoes.length;
      if (!cartoes.length) semRes.hidden = false;
    };
    var escolherCat = function (slug) {
      catAtual = slug;
      chips.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-f") === slug)); });
      aplicar();
    };
    var atualizarEndereco = function () {
      var p = new URLSearchParams();
      if (campo.value.trim()) p.set("q", campo.value.trim());
      if (catAtual) p.set("cat", catAtual);
      var qs = p.toString();
      history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + (qs ? "#busca" : location.hash));
    };
    var espera;
    campo.addEventListener("input", function () {
      carregarIndice();
      clearTimeout(espera);
      espera = setTimeout(function () { aplicar(); atualizarEndereco(); }, 120);
    });
    campo.addEventListener("focus", carregarIndice, { once: true });
    chips.forEach(function (b) {
      b.addEventListener("click", function () { escolherCat(b.getAttribute("data-f")); atualizarEndereco(); });
    });
    var params = new URLSearchParams(location.search);
    if (params.get("q")) { campo.value = params.get("q"); carregarIndice(); }
    escolherCat(params.get("cat") || "");
  }

  /* botão de lupa: na inicial foca o campo; nas outras vai para a busca */
  var lupa = document.querySelector("[data-abrir-busca]");
  if (lupa && campo) {
    lupa.addEventListener("click", function (e) {
      e.preventDefault();
      document.getElementById("busca").scrollIntoView({ behavior: "smooth", block: "start" });
      setTimeout(function () { campo.focus({ preventScroll: true }); }, 350);
    });
  }
  if (campo && location.hash === "#busca" && !location.search) setTimeout(function () { campo.focus({ preventScroll: true }); }, 300);

  /* categoria atual visível na faixa de categorias */
  var atual = document.querySelector(".chips [aria-current]");
  if (atual) {
    var faixa = atual.parentElement;
    faixa.scrollLeft = atual.offsetLeft - (faixa.clientWidth - atual.offsetWidth) / 2;
  }

  /* ---------- página de artigo ---------- */
  var barra = document.getElementById("barra");
  var corpo = document.querySelector(".artigo-corpo");
  if (barra && corpo) {
    var tique = false;
    var medir = function () {
      var r = corpo.getBoundingClientRect();
      var total = r.height - window.innerHeight * 0.6;
      var p = Math.min(1, Math.max(0, -r.top / (total > 0 ? total : 1)));
      barra.style.transform = "scaleX(" + p.toFixed(3) + ")";
      tique = false;
    };
    window.addEventListener("scroll", function () { if (!tique) { tique = true; requestAnimationFrame(medir); } }, { passive: true });
    medir();
  }

  /* índice: fecha no celular e marca a seção atual */
  var indice = document.querySelector(".indice details");
  if (indice) {
    if (window.matchMedia("(max-width: 899px)").matches) indice.removeAttribute("open");
    var links = Array.prototype.slice.call(indice.querySelectorAll("a"));
    if ("IntersectionObserver" in window) {
      var mapa = {};
      links.forEach(function (l) { mapa[decodeURIComponent(l.hash.slice(1))] = l; });
      var obs = new IntersectionObserver(function (ents) {
        ents.forEach(function (en) {
          if (en.isIntersecting && mapa[en.target.id]) {
            links.forEach(function (l) { l.classList.remove("ativo"); });
            mapa[en.target.id].classList.add("ativo");
          }
        });
      }, { rootMargin: "-20% 0px -70% 0px" });
      Object.keys(mapa).forEach(function (id) { var el = document.getElementById(id); if (el) obs.observe(el); });
    }
    indice.addEventListener("click", function (e) {
      if (e.target.closest("a") && window.matchMedia("(max-width: 899px)").matches) indice.removeAttribute("open");
    });
  }

  /* compartilhar */
  var aviso = document.getElementById("aviso");
  var mostrarAviso = function (t) {
    if (!aviso) return;
    aviso.textContent = t; aviso.hidden = false;
    clearTimeout(mostrarAviso.t);
    mostrarAviso.t = setTimeout(function () { aviso.hidden = true; }, 1800);
  };
  document.querySelectorAll("[data-copiar]").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = b.getAttribute("data-copiar");
      if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () { mostrarAviso("Link copiado"); }, function () { mostrarAviso(url); });
      } else { mostrarAviso(url); }
    });
  });
  if (navigator.share) {
    document.querySelectorAll("[data-partilhar]").forEach(function (b) {
      b.hidden = false;
      b.addEventListener("click", function () {
        navigator.share({ title: b.getAttribute("data-titulo"), url: b.getAttribute("data-url") }).catch(function () {});
      });
    });
  }
})();
