/*
 * Resalta los bloques ```latino con Shiki usando la gramática TextMate del
 * repositorio. No duplica reglas: consume docs/assets/latino.tmLanguage.json,
 * copiado desde extension/syntaxes/ por tools/sync_gramatica.py.
 */
(function () {
  'use strict';

  var MODULO = 'https://cdn.jsdelivr.net/npm/shiki@4.6.0/+esm';
  var propio = document.currentScript && document.currentScript.src;
  var gramaticaUrl = propio
    ? new URL('../assets/latino.tmLanguage.json', propio).href
    : new URL('assets/latino.tmLanguage.json', document.baseURI).href;
  var tarea = null;

  var APERTURAS = { '(': ')', '[': ']', '{': '}' };
  var CIERRES = { ')': '(', ']': '[', '}': '{' };

  // Colorea () [] {} por profundidad de anidamiento (rainbow brackets).
  // El escaneo ignora cadenas ("..." y '...', con escapes) y comentarios
  // (#..., //... y /* ... */) segun la gramatica del repositorio: un
  // parentesis dentro de un texto no es un delimitador. Solo se envuelve
  // el caracter en un <span class="brk-N">; el texto queda intacto, asi
  // el boton de copiar sigue copiando el codigo original. <> no entra:
  // en Latino son operadores de comparacion, no delimitadores.
  function colorearDelimitadores(pre) {
    var code = pre.querySelector(':scope > code');
    if (!code) return;
    var lineas = code.querySelectorAll(':scope > span.line');
    if (!lineas.length) lineas = [code];

    var marcas = new Map(); // desplazamiento -> profundidad (o -1: huerfano)
    var pila = [];
    var enCadena = null;
    var enBloque = false;
    var base = 0;

    function escanear(texto) {
      var enLinea = false;
      for (var i = 0; i < texto.length; i++) {
        var c = texto.charAt(i);
        var sig = texto.charAt(i + 1);
        if (enBloque) {
          if (c === '*' && sig === '/') { enBloque = false; i++; }
          continue;
        }
        if (enCadena) {
          if (c === '\\') { i++; continue; }
          if (c === enCadena) enCadena = null;
          continue;
        }
        if (enLinea) continue;
        if (c === '"' || c === "'") { enCadena = c; continue; }
        if (c === '#') { enLinea = true; continue; }
        if (c === '/' && sig === '/') { enLinea = true; i++; continue; }
        if (c === '/' && sig === '*') { enBloque = true; i++; continue; }
        var desplazamiento = base + i;
        if (APERTURAS[c]) {
          pila.push({ tipo: c, desplazamiento: desplazamiento, profundidad: pila.length });
        } else if (CIERRES[c]) {
          var cima = pila[pila.length - 1];
          if (cima && cima.tipo === CIERRES[c]) {
            pila.pop();
            marcas.set(cima.desplazamiento, cima.profundidad);
            marcas.set(desplazamiento, cima.profundidad);
          } else {
            marcas.set(desplazamiento, -1);
          }
        }
      }
    }

    lineas.forEach(function (linea) {
      var textoLinea = linea.textContent;
      escanear(textoLinea);
      base += textoLinea.length;
    });
    pila.forEach(function (apertura) { marcas.set(apertura.desplazamiento, -1); });
    if (!marcas.size) return;

    var nodos = [];
    var acumulado = 0;
    lineas.forEach(function (linea) {
      var walker = document.createTreeWalker(linea, NodeFilter.SHOW_TEXT);
      var nodo;
      while ((nodo = walker.nextNode())) {
        nodos.push({ nodo: nodo, inicio: acumulado });
        acumulado += nodo.nodeValue.length;
      }
    });

    for (var k = nodos.length - 1; k >= 0; k--) {
      var item = nodos[k];
      var textoNodo = item.nodo.nodeValue;
      var fragmento = null;
      var desde = 0;
      for (var j = 0; j < textoNodo.length; j++) {
        var prof = marcas.get(item.inicio + j);
        if (prof === undefined) continue;
        if (!fragmento) fragmento = document.createDocumentFragment();
        if (j > desde) fragmento.appendChild(document.createTextNode(textoNodo.slice(desde, j)));
        var span = document.createElement('span');
        span.className = prof < 0 ? 'brk-huerfano' : 'brk-' + (prof % 6);
        span.textContent = textoNodo.charAt(j);
        fragmento.appendChild(span);
        desde = j + 1;
      }
      if (fragmento) {
        if (desde < textoNodo.length) fragmento.appendChild(document.createTextNode(textoNodo.slice(desde)));
        item.nodo.parentNode.replaceChild(fragmento, item.nodo);
      }
    }
  }

  function resaltar(highlighter, root) {
    var bloques = root.querySelectorAll(
      'div.language-latino > pre > code, pre > code.language-latino'
    );
    bloques.forEach(function (code) {
      if (code.dataset.latinoShiki) return;
      var anterior = code.closest('pre');
      // Ya resaltado por Shiki: el <code> nuevo no trae la marca, pero su
      // <pre> si. Sin este corte, cada re-suscripcion lo volveria a resaltar
      // y destruiria el boton de copiar ya creado por el tema.
      if (anterior && (anterior.dataset.latinoShiki || anterior.classList.contains('shiki'))) return;
      var texto = code.textContent.replace(/\n$/, '');
      var html = highlighter.codeToHtml(texto, {
        lang: 'latino',
        themes: { light: 'github-light', dark: 'github-dark' },
        defaultColor: false
      });
      var contenedor = document.createElement('div');
      contenedor.innerHTML = html;
      var pre = contenedor.firstElementChild;
      pre.dataset.latinoShiki = 'listo';
      colorearDelimitadores(pre);
      if (anterior && anterior.parentNode) {
        // El tema (content.code.copy) crea nav.md-code__nav dentro del <pre>
        // original y su boton apunta a "#<id del pre> > code". Al reemplazar
        // el <pre> por el de Shiki hay que trasladar ambos, o el boton
        // desaparece (y su destino deja de existir) solo en bloques latino.
        var nav = anterior.querySelector('nav.md-code__nav');
        if (anterior.id) pre.id = anterior.id;
        if (nav) pre.insertBefore(nav, pre.firstElementChild);
        anterior.parentNode.replaceChild(pre, anterior);
      }
      code.dataset.latinoShiki = 'listo';
    });
  }

  function iniciar() {
    if (tarea) return tarea;
    tarea = Promise.all([
      import(MODULO),
      fetch(gramaticaUrl).then(function (respuesta) {
        if (!respuesta.ok) {
          throw new Error('gramatica no disponible: HTTP ' + respuesta.status);
        }
        return respuesta.json();
      })
    ]).then(function (partes) {
      return partes[0].createHighlighter({
        langs: [Object.assign({}, partes[1], { name: 'latino' })],
        themes: ['github-light', 'github-dark']
      });
    }).then(function (highlighter) {
      resaltar(highlighter, document);
      if (window.document$ && typeof window.document$.subscribe === 'function') {
        window.document$.subscribe(function () { resaltar(highlighter, document); });
      } else {
        var observador = new MutationObserver(function () {
          resaltar(highlighter, document);
        });
        observador.observe(document.body, { childList: true, subtree: true });
      }
    }).catch(function (error) {
      console.warn('[latino] resaltado no disponible; se conserva el codigo sin colorear:', error);
    });
    return tarea;
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', iniciar);
  } else {
    iniciar();
  }
})();
