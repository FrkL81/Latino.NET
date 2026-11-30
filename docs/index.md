# Latino.NET

![Latino.NET Banner](assets/social_preview.png)

<div align="center" markdown="1">

### *Sintaxis en español, ingeniería de grado industrial*

[![Licencia MIT](https://img.shields.io/badge/Licencia-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![.NET 10](https://img.shields.io/badge/.NET-10-purple.svg)](https://dotnet.microsoft.com/download/dotnet/10.0)

<div class="botones-portada" markdown="1">

[🚀 Comenzar el Manual](00_Intro.md){ .md-button .md-button--primary }
[🧩 Extensión para VS Code](extension.md){ .md-button }
[⚡ Probar en la Nube (Codespaces)](https://codespaces.new/FrkL81/Latino.NET){ .md-button }
[📦 Descargar Binarios](https://github.com/FrkL81/Latino.NET/releases){ .md-button }

</div>

<small>*(La ejecución en la nube requiere una cuenta personal de GitHub; el plan gratuito GitHub Free incluye una cuota mensual de Codespaces)* · [Reportar un error](https://github.com/FrkL81/Latino.NET/issues)</small>

</div>

---

## 🌟 ¿Qué es Latino.NET?

**Latino.NET** es una reimplementación moderna, robusta e industrial del lenguaje **Latino**, construida desde cero sobre el ecosistema **.NET 10**.

Combina la belleza y naturalidad de la sintaxis en español con la potencia, seguridad de memoria y velocidad de ejecución de la máquina virtual de Microsoft.

---

## ⚡ Pilares de Ingeniería

* 🛡️ **Seguridad Defensiva (Fail-Safe):** Intérprete *Tree-Walker* protegido contra desbordamiento de pila (*Stack Overflow* configurable), timeouts anti-ReDoS en expresiones regulares y gestión de errores recuperable (`intentar ... atrapar`).
* 🎭 **Multiparadigma Real:** Programación imperativa clásica, Orientada a Objetos con herencia canónica (`clase Perro es Animal`) y Programación Funcional con lambdas y el operador Pipeline (`|>`).
* 🔬 **Baterías Incluidas:** Módulos integrados para persistencia ACID (`sqlite`), cálculo científico de alta precisión con más de 20 áreas de física y matemáticas (`formulas`), manipulación temporal (`lapsos`) y concurrencia con actores y canales (`hilos`).
* 🧩 **Tooling de Grado Profesional:** Extensión oficial para Visual Studio Code con un **Language Server Protocol (LSP)** en C# ("Un Solo Cerebro") que ofrece autocompletado en vivo, documentación flotante (*Hover*) y diagnósticos en tiempo real.

---

## 💻 Código Idiomático en Acción

```latino
# Procesamiento funcional de datos y compositor de cadenas
datos = [15, 42, 8, 99, 23, 74]

aprobados = datos 
    |> lista.filtrar(fun(x) ret x >= 20 fin)
    |> lista.ordenar()

para nota en aprobados
    escribir(ç("Calificación aprobatoria: |nota|"))
fin
```
