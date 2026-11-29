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

  function resaltar(highlighter, root) {
    var bloques = root.querySelectorAll(
      'div.language-latino > pre > code, pre > code.language-latino'
    );
    bloques.forEach(function (code) {
      if (code.dataset.latinoShiki) return;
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
      var anterior = code.closest('pre');
      if (anterior && anterior.parentNode) {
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
