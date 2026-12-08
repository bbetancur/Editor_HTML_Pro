#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Editor HTML Pro (Windows & macOS)
Arquitectura: Python + pywebview + UI HTML/JS (Modo Oscuro Completo)
Autor: Benjamín Betancur (benjamin.betancur@gmail.com)
"""

import base64
import json
import mimetypes
import os
import platform
import re
import shutil
import sys
import urllib.parse
import webview


def resource_path(relative_path: str) -> str:
    """Obtiene la ruta absoluta de recursos tanto en desarrollo como empaquetado (.exe / .app)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)


DEFAULT_SAMPLE_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Proyecto Web - Editor HTML Pro</title>
  <style>
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      margin: 0;
      padding: 28px;
      background: #ffffff;
      color: #1e293b;
      line-height: 1.6;
    }
    .hero {
      padding: 28px;
      border-radius: 14px;
      background: linear-gradient(135deg, #eff6ff, #e0e7ff);
      margin-bottom: 24px;
    }
    .btn-demo {
      display: inline-block;
      padding: 10px 20px;
      background: #2563eb;
      color: #ffffff;
      border-radius: 8px;
      text-decoration: none;
      font-weight: 600;
    }
  </style>
</head>
<body>
  <header class="hero">
    <h1>Bienvenido a Editor HTML Pro</h1>
    <p>Activa el <strong>Modo Editor</strong> en la barra superior para ver las líneas estructurales, arrastrar bloques con guía visual, insertar componentes UI, aplicar efectos o pegar CSS personalizado.</p>
    <a href="https://example.com" class="btn-demo">Botón de Ejemplo</a>
  </header>
  <section>
    <h2>Sección Editable</h2>
    <p>Haz clic para seleccionar o <strong>doble clic</strong> para abrir el inspector rápido o eliminar elementos.</p>
  </section>
</body>
</html>
"""


STUDIO_UI_HTML = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Editor HTML Pro</title>
<style>
  :root {
    --bg-app: #090d16;
    --bg-titlebar: #060911;
    --bg-panel: #0f1624;
    --bg-panel-2: #151f32;
    --bg-hover: #1e293b;
    --border: #24324d;
    --accent: #38bdf8;
    --accent-2: #818cf8;
    --danger: #f43f5e;
    --success: #10b981;
    --warning: #f59e0b;
    --text-main: #f1f5f9;
    --text-muted: #94a3b8;
  }

  * { box-sizing: border-box; }

  /* Barra de desplazamiento oscura completa */
  ::-webkit-scrollbar { width: 9px; height: 9px; }
  ::-webkit-scrollbar-track { background: #070b13; }
  ::-webkit-scrollbar-thumb { background: #263552; border-radius: 5px; border: 2px solid #070b13; }
  ::-webkit-scrollbar-thumb:hover { background: #38bdf8; }

  html, body {
    margin: 0; padding: 0; height: 100%; width: 100%;
    background: var(--bg-app);
    color: var(--text-main);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    font-size: 13px;
    overflow: hidden;
    user-select: none;
  }

  /* Barra de título oscura personalizada con icono a la izquierda */
  .titlebar {
    height: 38px;
    background: var(--bg-titlebar);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 10px;
    -webkit-app-region: drag;
  }
  .titlebar-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .app-icon {
    width: 22px;
    height: 22px;
    border-radius: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #0f172a;
    border: 1px solid var(--accent);
    flex-shrink: 0;
  }
  .app-title {
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 0.3px;
    color: #f8fafc;
  }
  .app-badge {
    font-size: 10px;
    padding: 2px 6px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.14);
    color: var(--accent);
    border: 1px solid rgba(56, 189, 248, 0.35);
  }
  .titlebar-center {
    font-size: 11px;
    color: var(--text-muted);
    max-width: 45vw;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .window-controls {
    display: flex;
    gap: 4px;
    -webkit-app-region: no-drag;
  }
  .win-btn {
    width: 30px;
    height: 26px;
    border: none;
    border-radius: 5px;
    background: transparent;
    color: var(--text-muted);
    cursor: pointer;
    font-size: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .win-btn:hover { background: var(--bg-hover); color: #fff; }
  .win-btn.close:hover { background: var(--danger); color: #fff; }

  /* Barra de herramientas superior */
  .toolbar {
    min-height: 44px;
    background: var(--bg-panel);
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    padding: 6px 10px;
  }
  .sep {
    width: 1px;
    height: 22px;
    background: var(--border);
    margin: 0 2px;
  }
  button.tb, select.tb {
    background: var(--bg-panel-2);
    color: var(--text-main);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 12px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: all 0.15s ease;
  }
  button.tb:hover, select.tb:hover {
    border-color: var(--accent);
    background: #1b2840;
  }
  button.tb.active {
    background: rgba(56, 189, 248, 0.18);
    border-color: var(--accent);
    color: #fff;
    font-weight: 600;
  }
  button.tb.active-warn {
    background: rgba(245, 158, 11, 0.2);
    border-color: var(--warning);
    color: #fde68a;
    font-weight: 600;
  }
  button.tb.active-green {
    background: rgba(16, 185, 129, 0.2);
    border-color: var(--success);
    color: #a7f3d0;
    font-weight: 600;
  }
  button.tb.danger:hover {
    border-color: var(--danger);
    background: rgba(244, 63, 94, 0.2);
    color: #fecdd3;
  }

  /* Contenedor principal de 3 columnas */
  .workspace {
    display: grid;
    grid-template-columns: 260px 1fr 330px;
    height: calc(100vh - 82px);
    width: 100%;
  }

  /* Panel Izquierdo: Cajas / Componentes UI */
  .sidebar-left {
    background: var(--bg-panel);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .panel-header {
    padding: 10px 12px;
    font-weight: 700;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: var(--accent);
    border-bottom: 1px solid var(--border);
    background: rgba(6, 9, 17, 0.4);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .panel-body {
    padding: 10px;
    overflow-y: auto;
    flex: 1;
  }
  .comp-group-title {
    font-size: 11px;
    color: var(--text-muted);
    margin: 10px 0 6px;
    font-weight: 600;
    text-transform: uppercase;
  }
  .comp-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 6px;
  }
  .comp-card {
    background: var(--bg-panel-2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 10px;
    cursor: pointer;
    text-align: left;
    color: var(--text-main);
    transition: all 0.15s ease;
  }
  .comp-card:hover {
    border-color: var(--accent);
    transform: translateY(-1px);
    background: #1b2840;
  }
  .comp-card strong { display: block; font-size: 12px; color: #f8fafc; }
  .comp-card span { display: block; font-size: 11px; color: var(--text-muted); margin-top: 2px; }

  /* Área Central: Lienzo / Viewport */
  .canvas-area {
    background: #05080f;
    background-image: radial-gradient(#1e293b 1px, transparent 1px);
    background-size: 18px 18px;
    display: flex;
    flex-direction: column;
    align-items: center;
    overflow: auto;
    padding: 16px;
    position: relative;
  }
  .canvas-status-bar {
    width: 100%;
    max-width: 1280px;
    background: var(--bg-panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 6px 12px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    color: var(--text-muted);
  }
  .viewport-frame-wrap {
    width: 100%;
    flex: 1;
    display: flex;
    justify-content: center;
    align-items: stretch;
  }
  iframe#previewFrame {
    width: 100%;
    min-height: 680px;
    height: 100%;
    border: 2px solid var(--border);
    border-radius: 10px;
    background: #ffffff;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.65);
    transition: width 0.25s ease;
  }

  /* Panel Derecho: Pestañas (Propiedades, Efectos, CSS, Cambios, Código) */
  .sidebar-right {
    background: var(--bg-panel);
    border-left: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .tabs-nav {
    display: flex;
    flex-wrap: wrap;
    background: var(--bg-titlebar);
    border-bottom: 1px solid var(--border);
  }
  .tab-btn {
    flex: 1;
    min-width: 60px;
    padding: 8px 4px;
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    color: var(--text-muted);
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }
  .tab-btn:hover { color: #fff; background: var(--bg-panel); }
  .tab-btn.active {
    color: var(--accent);
    border-bottom-color: var(--accent);
    background: var(--bg-panel);
  }
  .tab-pane {
    display: none;
    flex: 1;
    overflow-y: auto;
    padding: 12px;
  }
  .tab-pane.active { display: block; }

  /* Formularios dentro del inspector */
  .field { margin-bottom: 10px; }
  .field label {
    display: block;
    font-size: 11px;
    color: var(--text-muted);
    margin-bottom: 4px;
    font-weight: 600;
  }
  .field input[type="text"],
  .field input[type="number"],
  .field select,
  .field textarea {
    width: 100%;
    background: var(--bg-titlebar);
    color: var(--text-main);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 12px;
    font-family: inherit;
  }
  .field textarea { resize: vertical; min-height: 70px; }
  .field input[type="color"] {
    width: 100%;
    height: 30px;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: var(--bg-titlebar);
    cursor: pointer;
  }
  .row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .row-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; }

  .btn-full {
    width: 100%;
    justify-content: center;
    padding: 7px 10px;
    margin-top: 4px;
  }

  /* Log de cambios */
  .log-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .log-item {
    background: var(--bg-titlebar);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 11px;
  }
  .log-item .time { color: var(--accent); font-weight: 700; margin-right: 5px; }


  /* Pie inferior derecho con autoría */
  .bottom-right-credit {
    position: fixed;
    right: 12px;
    bottom: 8px;
    z-index: 9500;
    background: rgba(6, 9, 17, 0.88);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    color: var(--text-muted);
    pointer-events: none;
    backdrop-filter: blur(6px);
  }
  .bottom-right-credit strong {
    color: var(--accent);
    font-weight: 600;
  }

  /* Modal emergente oscuro (Copiar ubicación / Doble clic rápido / Ayuda) */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(2, 6, 23, 0.78);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 9999;
  }
  .modal-backdrop.open { display: flex; }
  .modal-box {
    width: 420px;
    max-width: 92vw;
    background: var(--bg-panel);
    border: 1px solid var(--accent);
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8);
  }
  .modal-title {
    font-size: 14px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
  }
  .copy-pos-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin: 12px 0;
  }
</style>
</head>
<body>

  <!-- BARRA DE TÍTULO OSCURA CON ICONO PERSONALIZADO A LA IZQUIERDA -->
  <div class="titlebar">
    <div class="titlebar-left">
      <div class="app-icon" title="Editor HTML Pro">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <path d="M8 7L3 12L8 17" stroke="#38bdf8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M16 7L21 12L16 17" stroke="#818cf8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M13.5 5L10.5 19" stroke="#f472b6" stroke-width="2.2" stroke-linecap="round"/>
        </svg>
      </div>
      <span class="app-title">Editor HTML Pro</span>
      <span class="app-badge">Windows &amp; macOS</span>
    </div>
    <div class="titlebar-center" id="lblCurrentFile">Sin archivo guardado (Modo proyecto local)</div>
    <div class="window-controls">
      <button class="win-btn" onclick="pyWindowAction('minimize')" title="Minimizar">—</button>
      <button class="win-btn" onclick="pyWindowAction('maximize')" title="Maximizar / Restaurar">▢</button>
      <button class="win-btn close" onclick="pyWindowAction('close')" title="Cerrar">✕</button>
    </div>
  </div>

  <!-- BARRA DE HERRAMIENTAS PRINCIPAL -->
  <div class="toolbar">
    <button class="tb" onclick="openHtmlFile()">📂 Abrir .html</button>
    <button class="tb" onclick="saveHtmlFile()">💾 Guardar</button>
    <div class="sep"></div>

    <button class="tb" id="btnEditMode" onclick="toggleEditMode()">✏️ Modo: Vista</button>
    <button class="tb" id="btnStructureLines" onclick="toggleStructureLines()">📐 Líneas Estructura: OFF</button>
    <button class="tb" id="btnDarkWeb" onclick="toggleWebDarkMode()">🌙 Web: Normal</button>

    <select class="tb" id="selViewport" onchange="changeViewport(this.value)">
      <option value="100%">🖥️ Escritorio (100%)</option>
      <option value="768px">📱 Tablet (768px)</option>
      <option value="390px">📲 Móvil (390px)</option>
    </select>

    <button class="tb" id="btnInternet" onclick="toggleInternetAccess()">🌐 Internet: Local</button>
    <div class="sep"></div>

    <button class="tb" id="btnLockMove" onclick="toggleLockKeyboardMove()">🔒 Bloquear &amp; Mover (Flechas)</button>
    <button class="tb" onclick="openCopyModal()">📋 Copiar Elemento</button>
    <button class="tb danger" onclick="deleteSelectedElement()">🗑️ Eliminar</button>
  </div>

  <!-- WORKSPACE DE 3 COLUMNAS -->
  <div class="workspace">

    <!-- PANEL IZQUIERDO: CAJAS / BLOQUES DE CONSTRUCCIÓN UI -->
    <aside class="sidebar-left">
      <div class="panel-header">
        <span>Cajas &amp; Bloques UI</span>
      </div>
      <div class="panel-body">
        <div class="comp-group-title">Cajas Combinadas (Imagen + Texto)</div>
        <div class="comp-grid">
          <button class="comp-card" onclick="insertComponent('img_left_text_right')">
            <strong>🖼️⬅️ Imagen Izq + Texto Der</strong>
            <span>Con botón integrado para intercambiar lados</span>
          </button>
          <button class="comp-card" onclick="insertComponent('text_left_img_right')">
            <strong>📝⬅️ Texto Izq + Imagen Der</strong>
            <span>Con botón integrado para intercambiar lados</span>
          </button>
        </div>

        <div class="comp-group-title">Cajas de Texto y Encabezados</div>
        <div class="comp-grid">
          <button class="comp-card" onclick="insertComponent('text_box')">
            <strong>📄 Caja de Texto Destacada</strong>
            <span>Título, párrafo editable y botón de acción</span>
          </button>
          <button class="comp-card" onclick="insertComponent('heading_block')">
            <strong>🔤 Título + Subtítulo</strong>
            <span>Encabezado limpio H2 + descripción</span>
          </button>
        </div>

        <div class="comp-group-title">Cajas de Imágenes (1, 2, 3, 4 y Carrusel)</div>
        <div class="comp-grid">
          <button class="comp-card" onclick="insertComponent('img_grid_1')">
            <strong>🖼️ Caja de 1 Imagen</strong>
            <span>Imagen ancha con pie de foto editable</span>
          </button>
          <button class="comp-card" onclick="insertComponent('img_grid_2')">
            <strong>🖼️🖼️ Caja de 2 Imágenes</strong>
            <span>Cuadrícula horizontal de 2 columnas</span>
          </button>
          <button class="comp-card" onclick="insertComponent('img_grid_3')">
            <strong>🖼️×3 Caja de 3 Imágenes</strong>
            <span>Cuadrícula horizontal de 3 tarjetas</span>
          </button>
          <button class="comp-card" onclick="insertComponent('img_grid_4')">
            <strong>🖼️×4 Caja de 4 Imágenes</strong>
            <span>Galería horizontal de 4 columnas</span>
          </button>
          <button class="comp-card" onclick="insertComponent('img_carousel')">
            <strong>🎠 Carrusel de Imágenes</strong>
            <span>Deslizador horizontal con controles Prev/Next</span>
          </button>
        </div>

        <div class="comp-group-title">Otros Elementos</div>
        <div class="comp-grid">
          <button class="comp-card" onclick="insertComponent('table_block')">
            <strong>📊 Tabla Editable</strong>
            <span>Tabla con encabezado y celdas editables</span>
          </button>
          <button class="comp-card" onclick="insertComponent('button_link')">
            <strong>🔗 Botón / Hipervínculo</strong>
            <span>Enlace estilizado personalizable</span>
          </button>
        </div>
      </div>
    </aside>

    <!-- ÁREA CENTRAL: LIENZO DE VISUALIZACIÓN Y EDICIÓN -->
    <main class="canvas-area">
      <div class="canvas-status-bar">
        <span id="lblSelectedInfo">Ningún elemento seleccionado (activa Modo Editor y haz clic)</span>
        <span id="lblRootDir">Raíz: ./</span>
      </div>
      <div class="viewport-frame-wrap">
        <iframe id="previewFrame" sandbox="allow-same-origin allow-scripts allow-forms allow-popups"></iframe>
      </div>
    </main>

    <!-- PANEL DERECHO: INSPECTOR, EFECTOS, CSS, HISTORIAL Y CÓDIGO -->
    <aside class="sidebar-right">
      <div class="tabs-nav">
        <button class="tab-btn active" onclick="switchTab('tabProps', this)">Estilo/Link</button>
        <button class="tab-btn" onclick="switchTab('tabEffects', this)">Efectos</button>
        <button class="tab-btn" onclick="switchTab('tabCss', this)">CSS</button>
        <button class="tab-btn" onclick="switchTab('tabLogs', this)">Cambios</button>
        <button class="tab-btn" onclick="switchTab('tabCode', this)">HTML</button>
      </div>

      <!-- TAB 1: PROPIEDADES, IMÁGENES E HIPERVÍNCULOS -->
      <div id="tabProps" class="tab-pane active">
        <div class="field">
          <label>Texto / Contenido del elemento</label>
          <textarea id="propText" placeholder="Selecciona un texto, título o botón..."></textarea>
        </div>

        <div class="row-2">
          <div class="field">
            <label>Tipografía</label>
            <select id="propFont">
              <option value="inherit">Por defecto</option>
              <option value="Arial, sans-serif">Arial</option>
              <option value="'Segoe UI', sans-serif">Segoe UI</option>
              <option value="'Helvetica Neue', sans-serif">Helvetica</option>
              <option value="Georgia, serif">Georgia</option>
              <option value="'Courier New', monospace">Courier New</option>
              <option value="Verdana, sans-serif">Verdana</option>
            </select>
          </div>
          <div class="field">
            <label>Tamaño (px)</label>
            <input type="number" id="propSize" value="16" min="8" max="120" />
          </div>
        </div>

        <div class="row-2">
          <div class="field">
            <label>Grosor</label>
            <select id="propWeight">
              <option value="400">Normal (400)</option>
              <option value="300">Ligera (300)</option>
              <option value="600">Semi-negrita (600)</option>
              <option value="700">Negrita (700)</option>
              <option value="900">Extra Negra (900)</option>
            </select>
          </div>
          <div class="field">
            <label>Alineación</label>
            <select id="propAlign">
              <option value="left">Izquierda</option>
              <option value="center">Centro</option>
              <option value="right">Derecha</option>
              <option value="justify">Justificado</option>
            </select>
          </div>
        </div>

        <div class="row-2">
          <div class="field">
            <label>Color de texto</label>
            <input type="color" id="propColor" value="#1e293b" />
          </div>
          <div class="field">
            <label>Color de fondo</label>
            <input type="color" id="propBg" value="#ffffff" />
          </div>
        </div>

        <div class="field">
          <label><input type="checkbox" id="propApplyBg" /> Aplicar color de fondo seleccionado</label>
        </div>

        <div class="field">
          <label>Hipervínculo (URL o archivo .html)</label>
          <input type="text" id="propHref" placeholder="https://... o contacto.html" />
        </div>

        <button class="tb active btn-full" onclick="applyElementProperties()">✅ Aplicar Estilo / Texto / Link</button>

        <hr style="border-color: var(--border); margin: 14px 0;" />

        <div class="field">
          <label>Imagen seleccionada (ruta relativa o URL)</label>
          <div style="display:flex; gap:6px;">
            <input type="text" id="propImgSrc" placeholder="img/foto.jpg" />
            <button class="tb" onclick="pickImageForSelected()" title="Buscar imagen en carpeta">📁</button>
          </div>
        </div>
        <div class="row-2">
          <div class="field">
            <label>Ancho imagen</label>
            <input type="text" id="propImgW" placeholder="100% o 300px" />
          </div>
          <div class="field">
            <label>Texto Alt</label>
            <input type="text" id="propImgAlt" placeholder="Descripción" />
          </div>
        </div>
        <button class="tb btn-full" onclick="applyImageProperties()">🖼️ Actualizar / Reemplazar Imagen</button>
        <button class="tb btn-full" onclick="swapSelectedSplitBox()">⇄ Intercambiar Lados (Caja Img/Texto)</button>
      </div>

      <!-- TAB 2: EFECTOS VISUALES Y COPIADO DE EFECTOS -->
      <div id="tabEffects" class="tab-pane">
        <div class="field">
          <label>Seleccionar Efecto (Texto, Imágenes, Botones, Cajas)</label>
          <select id="selEffectPreset">
            <option value="fx-shadow-soft">Sombra Suave Elevada</option>
            <option value="fx-shadow-neon">Resplandor Neón Azul</option>
            <option value="fx-hover-zoom">Zoom Suave al pasar el mouse</option>
            <option value="fx-hover-lift">Elevación Flotante (Hover Lift)</option>
            <option value="fx-glass">Cristal Translúcido (Glassmorphism)</option>
            <option value="fx-gradient-text">Texto con Degradado Moderno</option>
            <option value="fx-pulse">Animación Pulso Continuo</option>
            <option value="fx-rounded-border">Borde Redondeado con Marco</option>
          </select>
        </div>

        <button class="tb active btn-full" onclick="applySelectedEffect()">✨ Aplicar Efecto al Elemento</button>
        <hr style="border-color: var(--border); margin: 12px 0;" />

        <button class="tb btn-full" onclick="copyEffectsFromSelected()">📋 Copiar Efectos de este Objeto</button>
        <button class="tb active-green btn-full" onclick="pasteEffectsToSelected()">🪄 Pegar Efectos en Objeto Actual</button>
        <button class="tb danger btn-full" onclick="clearEffectsFromSelected()">🧹 Quitar Todos los Efectos</button>

        <p style="font-size:11px; color:var(--text-muted); margin-top:12px;">
          Portapapeles de efectos: <strong id="lblEffectClipboard">Vacío</strong>
        </p>
      </div>

      <!-- TAB 3: PEGAR CÓDIGO .CSS -->
      <div id="tabCss" class="tab-pane">
        <div class="field">
          <label>Código CSS Personalizado (se incrusta en la página)</label>
          <textarea id="customCssEditor" style="min-height: 280px; font-family: monospace;" placeholder="/* Pega aquí tus reglas CSS */&#10;.mi-clase {&#10;  border-radius: 12px;&#10;  box-shadow: 0 10px 25px rgba(0,0,0,0.15);&#10;}"></textarea>
        </div>
        <button class="tb active btn-full" onclick="applyCustomCss()">🎨 Implementar CSS en la Página</button>
      </div>

      <!-- TAB 4: DETALLE DE TODOS LOS CAMBIOS -->
      <div id="tabLogs" class="tab-pane">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:11px; color:var(--text-muted);">Registro cronológico</span>
          <button class="tb" onclick="document.getElementById('logList').innerHTML=''">Limpiar</button>
        </div>
        <ul class="log-list" id="logList"></ul>
      </div>

      <!-- TAB 5: CÓDIGO HTML RESULTANTE -->
      <div id="tabCode" class="tab-pane">
        <div class="field">
          <label>Código HTML generado (limpio)</label>
          <textarea id="htmlSourceBox" style="min-height: 360px; font-family: monospace;" readonly></textarea>
        </div>
      </div>
    </aside>
  </div>

  <!-- MODAL PARA COPIAR ELEMENTO (ARRIBA, ABAJO, IZQUIERDA, DERECHA) -->
  <div class="modal-backdrop" id="copyModal">
    <div class="modal-box">
      <div class="modal-title">
        <span>📋 Copiar Elemento Seleccionado</span>
        <button class="win-btn" onclick="closeCopyModal()">✕</button>
      </div>
      <p style="font-size:12px; color:var(--text-muted); margin:0;">
        Elige dónde deseas ubicar la copia del elemento seleccionado:
      </p>
      <div class="copy-pos-grid">
        <button class="tb active" onclick="duplicateSelected('above')">⬆️ Dejar Arriba</button>
        <button class="tb active" onclick="duplicateSelected('below')">⬇️ Dejar Abajo</button>
        <button class="tb active" onclick="duplicateSelected('left')">⬅️ A la Izquierda</button>
        <button class="tb active" onclick="duplicateSelected('right')">➡️ A la Derecha</button>
      </div>
    </div>
  </div>


  <div class="bottom-right-credit">Creado por: <strong>Benjamín Betancur</strong> benjamin.betancur@gmail.com</div>

  <!-- MODAL DOBLE CLIC RÁPIDO (ELIMINAR O EDITAR) -->
  <div class="modal-backdrop" id="dblClickModal">
    <div class="modal-box">
      <div class="modal-title">
        <span id="dblClickTitle">Acción rápida sobre elemento</span>
        <button class="win-btn" onclick="closeDblClickModal()">✕</button>
      </div>
      <p style="font-size:12px; color:var(--text-muted); margin-bottom:12px;">
        ¿Qué deseas hacer con el elemento seleccionado?
      </p>
      <div style="display:flex; gap:8px; justify-content:flex-end;">
        <button class="tb" onclick="closeDblClickModal()">✏️ Editar en Panel</button>
        <button class="tb danger" onclick="closeDblClickModal(); deleteSelectedElement();">🗑️ Eliminar Elemento</button>
      </div>
    </div>
  </div>

<script>
  let state = {
    editMode: false,
    structureLines: false,
    webDarkMode: false,
    internetAccess: false,
    lockKeyboardMove: false,
    selectedEl: null,
    draggedEl: null,
    dropIndicator: null,
    dropPosition: "after",
    copiedEffects: null,
    baseUrl: "",
    currentPath: ""
  };

  const EFFECTS_CSS = `
    .fx-shadow-soft { box-shadow: 0 12px 30px rgba(15, 23, 42, 0.16) !important; transition: all 0.25s ease !important; }
    .fx-shadow-neon { box-shadow: 0 0 18px rgba(56, 189, 248, 0.75) !important; border: 1px solid #38bdf8 !important; }
    .fx-hover-zoom { transition: transform 0.25s ease !important; }
    .fx-hover-zoom:hover { transform: scale(1.04) !important; }
    .fx-hover-lift { transition: transform 0.25s ease, box-shadow 0.25s ease !important; }
    .fx-hover-lift:hover { transform: translateY(-6px) !important; box-shadow: 0 16px 32px rgba(0,0,0,0.2) !important; }
    .fx-glass { background: rgba(255, 255, 255, 0.22) !important; backdrop-filter: blur(10px) !important; -webkit-backdrop-filter: blur(10px) !important; border: 1px solid rgba(255,255,255,0.35) !important; }
    .fx-gradient-text { background: linear-gradient(90deg, #2563eb, #9333ea, #ec4899) !important; -webkit-background-clip: text !important; -webkit-text-fill-color: transparent !important; }
    @keyframes fxPulseAnim { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.03); } }
    .fx-pulse { animation: fxPulseAnim 2.2s infinite ease-in-out !important; }
    .fx-rounded-border { border-radius: 16px !important; border: 2px solid #38bdf8 !important; padding: 12px !important; }
  `;

  function logChange(action, detail) {
    const ul = document.getElementById("logList");
    const li = document.createElement("li");
    li.className = "log-item";
    const now = new Date().toLocaleTimeString();
    li.innerHTML = `<span class="time">[${now}]</span><strong>${action}:</strong> ${detail}`;
    ul.appendChild(li);
    ul.scrollTop = ul.scrollHeight;
  }

  function switchTab(tabId, btn) {
    document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.getElementById(tabId).classList.add("active");
    btn.classList.add("active");
  }

  function getDoc() {
    const iframe = document.getElementById("previewFrame");
    return iframe.contentDocument || iframe.contentWindow.document;
  }

  function injectBaseTag(html, baseUrl) {
    if (!baseUrl) return html;
    if (/<base\s/i.test(html)) {
      return html.replace(/<base[^>]*>/i, `<base href="${baseUrl}">`);
    }
    if (/<head[^>]*>/i.test(html)) {
      return html.replace(/<head([^>]*)>/i, `<head$1><base href="${baseUrl}">`);
    }
    return `<head><base href="${baseUrl}"></head>` + html;
  }

  function loadHtmlIntoFrame(rawHtml, baseUrl = "", filePath = "") {
    if (typeof rawHtml !== "string" || !rawHtml.trim()) {
      logChange("Aviso", "El contenido HTML recibido estaba vacío.");
      return;
    }

    state.baseUrl = baseUrl || state.baseUrl;
    if (filePath) {
      state.currentPath = filePath;
      document.getElementById("lblCurrentFile").textContent = filePath;
      if (baseUrl) {
        document.getElementById("lblRootDir").textContent = "Raíz: " + baseUrl;
      }
    }

    const iframe = document.getElementById("previewFrame");
    let processed = injectBaseTag(rawHtml, state.baseUrl);
    if (!state.internetAccess) {
      const cspMeta = `<meta http-equiv="Content-Security-Policy" content="default-src 'self' file: data: blob: 'unsafe-inline' 'unsafe-eval'; img-src 'self' file: data: blob:; style-src 'self' file: data: 'unsafe-inline'; script-src 'self' file: data: 'unsafe-inline' 'unsafe-eval';">`;
      if (/<head[^>]*>/i.test(processed)) {
        processed = processed.replace(/<head([^>]*)>/i, `<head$1>${cspMeta}`);
      } else {
        processed = cspMeta + processed;
      }
    }

    let hooksApplied = false;
    const finalizeFrame = () => {
      if (hooksApplied) return;
      hooksApplied = true;
      installFrameHooks();
      syncCleanHtmlSource();
    };

    iframe.onload = () => {
      finalizeFrame();
    };

    // Asignar srcdoc para renderizado inmediato y compatible con WebView2 / WebKit
    iframe.srcdoc = processed;

    // Respaldo por si onload ya ocurrió o no disparó en algún entorno embebido
    setTimeout(() => {
      try {
        const d = getDoc();
        if (d && d.body && !d.body.innerHTML.trim() && processed.trim()) {
          d.open();
          d.write(processed);
          d.close();
        }
      } catch (_) {}
      finalizeFrame();
    }, 150);
  }

  function installFrameHooks() {
    const doc = getDoc();
    if (!doc || !doc.body) return;

    // Asegurar estilos de efectos globales
    let fxStyle = doc.getElementById("__editor_effects_style__");
    if (!fxStyle) {
      fxStyle = doc.createElement("style");
      fxStyle.id = "__editor_effects_style__";
      fxStyle.textContent = EFFECTS_CSS;
      doc.head.appendChild(fxStyle);
    }

    // Cargar CSS personalizado previo en el textarea si existe
    const customCssEl = doc.getElementById("__user_custom_css__");
    if (customCssEl) {
      document.getElementById("customCssEditor").value = customCssEl.textContent;
    }

    const EDITABLE_SEL = "header, nav, main, section, article, aside, footer, div, p, h1, h2, h3, h4, h5, h6, a, button, img, figure, table, ul, ol, li, blockquote";

    doc.addEventListener("click", async function(e) {
      const anchor = e.target.closest("a");
      if (anchor && !state.editMode) {
        const href = (anchor.getAttribute("href") || "").trim();
        if (href && !href.startsWith("http://") && !href.startsWith("https://") && !href.startsWith("#") && !href.startsWith("mailto:") && !href.startsWith("tel:")) {
          if (window.pywebview && window.pywebview.api && window.pywebview.api.open_linked_html) {
            e.preventDefault();
            e.stopPropagation();
            const res = await window.pywebview.api.open_linked_html(href);
            if (res && res.ok) {
              loadHtmlIntoFrame(res.html, res.base_url, res.path);
              logChange("Abrir enlace local", `${href} -> ${res.path}`);
            }
            return;
          }
        }
      }

      if (!state.editMode) return;
      if (e.target.hasAttribute("data-editor-control") || e.target.closest("[data-editor-gap-bar='true']")) return;

      const target = e.target.closest(EDITABLE_SEL);
      if (!target || target === doc.body || target === doc.documentElement) {
        e.preventDefault();
        e.stopPropagation();
        promptInsertAtGap(doc, e.clientX, e.clientY, null);
        return;
      }

      const rect = target.getBoundingClientRect();
      const nearTopGap = (e.clientY - rect.top) <= 10 && target.parentNode;
      const nearBottomGap = (rect.bottom - e.clientY) <= 10 && target.parentNode;
      if ((nearTopGap || nearBottomGap) && !["IMG", "A", "BUTTON", "P", "H1", "H2", "H3", "H4", "H5", "H6"].includes(target.tagName)) {
        const isTextOrImg = ["IMG", "A", "BUTTON", "SPAN", "STRONG", "EM"].includes(e.target.tagName);
        if (!isTextOrImg) {
          e.preventDefault();
          e.stopPropagation();
          promptInsertAtGap(doc, e.clientX, e.clientY, target, nearTopGap ? "before" : "after");
          return;
        }
      }

      e.preventDefault();
      e.stopPropagation();
      selectElement(target);
    }, true);

    doc.addEventListener("dblclick", function(e) {
      if (!state.editMode) return;
      const target = e.target.closest(EDITABLE_SEL);
      if (!target || target === doc.body) return;
      e.preventDefault();
      e.stopPropagation();
      selectElement(target);
      document.getElementById("dblClickTitle").textContent = `Elemento <${target.tagName.toLowerCase()}>`;
      document.getElementById("dblClickModal").classList.add("open");
    }, true);

    doc.addEventListener("input", function() {
      if (!state.editMode) return;
      syncCleanHtmlSource();
    }, true);

    // Drag & Drop con previsualización visual de dónde quedará el bloque
    doc.addEventListener("dragstart", function(e) {
      if (!state.editMode || state.lockKeyboardMove) return;
      const target = e.target.closest(EDITABLE_SEL);
      if (!target || target === doc.body) return;
      state.draggedEl = target;
      e.dataTransfer.effectAllowed = "move";
      e.dataTransfer.setData("text/plain", target.tagName);
      target.style.opacity = "0.45";
    }, true);

    doc.addEventListener("dragover", function(e) {
      if (!state.editMode || !state.draggedEl) return;
      e.preventDefault();
      const target = e.target.closest(EDITABLE_SEL);
      if (!target || target === state.draggedEl || state.draggedEl.contains(target) || target === doc.body) return;

      const rect = target.getBoundingClientRect();
      const isBefore = (e.clientY - rect.top) < (rect.height / 2);
      state.dropPosition = isBefore ? "before" : "after";
      showDropPreviewLine(doc, target, isBefore);
    }, true);

    doc.addEventListener("drop", function(e) {
      if (!state.editMode || !state.draggedEl) return;
      e.preventDefault();
      e.stopPropagation();
      const target = e.target.closest(EDITABLE_SEL);
      removeDropPreviewLine(doc);
      state.draggedEl.style.opacity = "";

      if (target && target !== state.draggedEl && !state.draggedEl.contains(target) && target !== doc.body) {
        if (state.dropPosition === "before") {
          target.parentNode.insertBefore(state.draggedEl, target);
        } else {
          target.parentNode.insertBefore(state.draggedEl, target.nextSibling);
        }
        logChange("Mover (Arrastrar)", `<${state.draggedEl.tagName.toLowerCase()}> reubicado ${state.dropPosition === "before" ? "antes" : "después"} de <${target.tagName.toLowerCase()}>`);
        selectElement(state.draggedEl);
        syncCleanHtmlSource();
      }
      state.draggedEl = null;
    }, true);

    doc.addEventListener("dragend", function() {
      removeDropPreviewLine(doc);
      if (state.draggedEl) state.draggedEl.style.opacity = "";
      state.draggedEl = null;
    }, true);

    // Movimiento con teclas de dirección cuando el objeto está bloqueado para mover
    doc.addEventListener("keydown", function(e) {
      if (!state.editMode || !state.lockKeyboardMove || !state.selectedEl) return;
      if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) {
        e.preventDefault();
        moveSelectedWithArrows(e.key);
      }
    }, true);

    // Resolver automáticamente rutas relativas de imágenes en el directorio del archivo .html
    if (window.pywebview && window.pywebview.api && window.pywebview.api.resolve_local_file) {
      doc.querySelectorAll("img").forEach(img => {
        const currentSrc = (img.getAttribute("src") || "").trim();
        if (!currentSrc || currentSrc.startsWith("http://") || currentSrc.startsWith("https://") || currentSrc.startsWith("data:") || currentSrc.startsWith("blob:")) {
          return;
        }
        const origRel = img.getAttribute("data-orig-src") || currentSrc;
        img.setAttribute("data-orig-src", origRel);
        window.pywebview.api.resolve_local_file(origRel).then(res => {
          if (res && res.ok && res.data_uri) {
            img.setAttribute("src", res.data_uri);
            syncCleanHtmlSource();
          }
        }).catch(() => {});
      });
    }

    applyEditorVisualStyles();
  }

  function showDropPreviewLine(doc, targetEl, isBefore) {
    let line = doc.getElementById("__drop_preview_indicator__");
    if (!line) {
      line = doc.createElement("div");
      line.id = "__drop_preview_indicator__";
      line.style.cssText = "height: 4px; background: #38bdf8; border-radius: 4px; margin: 4px 0; box-shadow: 0 0 10px #38bdf8; pointer-events: none; transition: all 0.1s;";
    }
    if (isBefore) {
      targetEl.parentNode.insertBefore(line, targetEl);
    } else {
      targetEl.parentNode.insertBefore(line, targetEl.nextSibling);
    }
  }

  function removeDropPreviewLine(doc) {
    const line = doc.getElementById("__drop_preview_indicator__");
    if (line) line.remove();
  }

  function applyEditorVisualStyles() {
    const doc = getDoc();
    if (!doc || !doc.head) return;

    let style = doc.getElementById("__editor_mode_overlay__");
    if (!style) {
      style = doc.createElement("style");
      style.id = "__editor_mode_overlay__";
      doc.head.appendChild(style);
    }

    let css = "";
    if (state.editMode) {
      css += `
        body * { cursor: pointer; }
        [data-selected-el="true"] {
          outline: 2px solid #f59e0b !important;
          outline-offset: 2px !important;
          background-color: rgba(245, 158, 11, 0.06) !important;
        }
      `;
    }
    if (state.editMode && state.structureLines) {
      css += `
        header, nav, main, section, article, aside, footer, div, figure, table, ul, ol, p, h1, h2, h3, h4 {
          outline: 1px dashed rgba(56, 189, 248, 0.65) !important;
          outline-offset: -1px !important;
        }
      `;
    }
    if (state.webDarkMode) {
      css += `
        html { color-scheme: dark !important; filter: invert(0.92) hue-rotate(180deg) !important; background: #0f172a !important; }
        img, video, canvas, picture, svg { filter: invert(1) hue-rotate(180deg) !important; }
      `;
    }
    style.textContent = css;

    // Habilitar draggable / contenteditable
    doc.querySelectorAll("header, nav, main, section, article, aside, footer, div, p, h1, h2, h3, h4, h5, h6, a, button, img, figure, table").forEach(el => {
      if (state.editMode && !state.lockKeyboardMove) {
        el.setAttribute("draggable", "true");
      } else {
        el.removeAttribute("draggable");
      }
    });
  }

  function selectElement(el) {
    const doc = getDoc();
    if (state.selectedEl) {
      state.selectedEl.removeAttribute("data-selected-el");
      state.selectedEl.removeAttribute("contenteditable");
    }
    state.selectedEl = el;
    el.setAttribute("data-selected-el", "true");

    if (!["IMG", "TABLE", "FIGURE"].includes(el.tagName) && !state.lockKeyboardMove) {
      el.setAttribute("contenteditable", "true");
    }

    const cs = doc.defaultView.getComputedStyle(el);
    document.getElementById("lblSelectedInfo").textContent = `Seleccionado: <${el.tagName.toLowerCase()}> ${el.className ? "." + el.className.split(" ")[0] : ""}`;
    document.getElementById("propText").value = el.tagName === "IMG" ? "" : el.innerText;
    document.getElementById("propSize").value = parseInt(cs.fontSize, 10) || 16;
    document.getElementById("propAlign").value = ["left", "center", "right", "justify"].includes(cs.textAlign) ? cs.textAlign : "left";
    document.getElementById("propHref").value = el.tagName === "A" ? (el.getAttribute("href") || "") : "";

    const img = el.tagName === "IMG" ? el : el.querySelector("img");
    document.getElementById("propImgSrc").value = img ? (img.getAttribute("data-orig-src") || img.getAttribute("src") || "") : "";
    document.getElementById("propImgW").value = img ? (img.style.width || img.getAttribute("width") || "") : "";
    document.getElementById("propImgAlt").value = img ? (img.getAttribute("alt") || "") : "";
  }

  function toggleEditMode() {
    state.editMode = !state.editMode;
    const btn = document.getElementById("btnEditMode");
    btn.textContent = state.editMode ? "✏️ Modo: EDITOR" : "✏️ Modo: Vista";
    btn.classList.toggle("active", state.editMode);

    // Activar líneas de estructura automáticamente al entrar a Modo Editor
    if (state.editMode && !state.structureLines) {
      state.structureLines = true;
      const btnLines = document.getElementById("btnStructureLines");
      btnLines.textContent = "📐 Líneas Estructura: ON";
      btnLines.classList.add("active");
    }
    if (!state.editMode && state.selectedEl) {
      state.selectedEl.removeAttribute("data-selected-el");
      state.selectedEl.removeAttribute("contenteditable");
      state.selectedEl = null;
      document.getElementById("lblSelectedInfo").textContent = "Modo Vista activo";
    }
    applyEditorVisualStyles();
    logChange("Modo", state.editMode ? "Editor activado (líneas estructurales visibles)" : "Vista previa activada");
  }

  function toggleStructureLines() {
    state.structureLines = !state.structureLines;
    const btn = document.getElementById("btnStructureLines");
    btn.textContent = state.structureLines ? "📐 Líneas Estructura: ON" : "📐 Líneas Estructura: OFF";
    btn.classList.toggle("active", state.structureLines);
    applyEditorVisualStyles();
    logChange("Estructura", state.structureLines ? "Líneas de paneles activadas" : "Líneas ocultas");
  }

  function toggleWebDarkMode() {
    state.webDarkMode = !state.webDarkMode;
    const btn = document.getElementById("btnDarkWeb");
    btn.textContent = state.webDarkMode ? "🌑 Web: Oscuro" : "🌙 Web: Normal";
    btn.classList.toggle("active", state.webDarkMode);
    applyEditorVisualStyles();
    logChange("Tema Web", state.webDarkMode ? "Modo Oscuro simulado" : "Modo Normal");
  }

  function changeViewport(widthVal) {
    const iframe = document.getElementById("previewFrame");
    iframe.style.width = widthVal;
    logChange("Pantalla", `Vista cambiada a ${widthVal}`);
  }

  function toggleInternetAccess() {
    state.internetAccess = !state.internetAccess;
    const btn = document.getElementById("btnInternet");
    btn.textContent = state.internetAccess ? "🌐 Internet: CONECTADO" : "🌐 Internet: Local";
    btn.classList.toggle("active-green", state.internetAccess);
    logChange("Red", state.internetAccess ? "Conexión a Internet habilitada para recursos externos" : "Modo local offline");
    loadHtmlIntoFrame(getCleanHtml());
  }

  function toggleLockKeyboardMove() {
    if (!state.editMode) {
      alert("Activa el Modo Editor primero.");
      return;
    }
    state.lockKeyboardMove = !state.lockKeyboardMove;
    const btn = document.getElementById("btnLockMove");
    btn.textContent = state.lockKeyboardMove ? "🔓 Bloqueado (Usa Flechas ↑↓←→)" : "🔒 Bloquear & Mover (Flechas)";
    btn.classList.toggle("active-warn", state.lockKeyboardMove);
    if (state.selectedEl) {
      state.selectedEl.removeAttribute("contenteditable");
    }
    applyEditorVisualStyles();
    logChange("Bloqueo de movimiento", state.lockKeyboardMove ? "Objeto bloqueado: usa flechas ↑ ↓ ← → para moverlo" : "Desbloqueado");
  }

  function moveSelectedWithArrows(key) {
    const el = state.selectedEl;
    if (!el || !el.parentNode) return;
    const parent = el.parentNode;

    if (key === "ArrowUp" && el.previousElementSibling) {
      parent.insertBefore(el, el.previousElementSibling);
      logChange("Mover (Teclado)", `<${el.tagName.toLowerCase()}> movido hacia arriba`);
    } else if (key === "ArrowDown" && el.nextElementSibling) {
      parent.insertBefore(el.nextElementSibling, el);
      logChange("Mover (Teclado)", `<${el.tagName.toLowerCase()}> movido hacia abajo`);
    } else if (key === "ArrowLeft" || key === "ArrowRight") {
      // Si está dentro de una fila flex/grid, reordena lateralmente; si no, ajusta margen/posición relativa
      if (key === "ArrowLeft" && el.previousElementSibling) {
        parent.insertBefore(el, el.previousElementSibling);
        logChange("Mover (Teclado)", `<${el.tagName.toLowerCase()}> movido a la izquierda`);
      } else if (key === "ArrowRight" && el.nextElementSibling) {
        parent.insertBefore(el.nextElementSibling, el);
        logChange("Mover (Teclado)", `<${el.tagName.toLowerCase()}> movido a la derecha`);
      }
    }
    syncCleanHtmlSource();
  }

  /* ================= COMPONENTES UI / CAJAS ================= */
  function buildSplitCardHtml(imgFirst) {
    const imgCol = `<div style="flex:1; min-width:240px;"><img src="https://placehold.co/600x400/1e293b/38bdf8?text=Imagen+Editable" alt="Imagen" style="width:100%; border-radius:10px; display:block;" /></div>`;
    const txtCol = `<div style="flex:1; min-width:240px; padding:12px;"><h3 style="margin-top:0;">Título de la Caja</h3><p>Haz clic para editar este texto, cambiar su tipografía, color o reemplazar la imagen lateral.</p><a href="#" style="display:inline-block; padding:8px 16px; background:#2563eb; color:#fff; border-radius:6px; text-decoration:none;">Ver más</a></div>`;
    return `
      <section class="ui-split-box" style="display:flex; flex-wrap:wrap; gap:20px; align-items:center; padding:20px; margin:18px 0; border:1px solid #cbd5e1; border-radius:12px; background:#f8fafc;">
        ${imgFirst ? imgCol + txtCol : txtCol + imgCol}
      </section>
    `;
  }


  let pendingGapAnchor = { refEl: null, pos: "after" };

  function promptInsertAtGap(doc, clientX, clientY, refEl, pos = "after") {
    pendingGapAnchor = { refEl, pos };
    let bar = doc.getElementById("__gap_insert_bar__");
    if (!bar) {
      bar = doc.createElement("div");
      bar.id = "__gap_insert_bar__";
      bar.setAttribute("data-editor-gap-bar", "true");
      bar.style.cssText = "position:fixed; left:50%; transform:translateX(-50%); bottom:14px; z-index:99999; background:#0f1624; color:#f1f5f9; border:1px solid #38bdf8; border-radius:10px; padding:8px 12px; box-shadow:0 12px 30px rgba(0,0,0,0.65); display:flex; align-items:center; gap:8px; font-family:sans-serif; font-size:12px;";
      doc.body.appendChild(bar);
    }
    bar.innerHTML = `
      <span style="color:#38bdf8; font-weight:700;">➕ Espacio entre cajas:</span>
      <button type="button" data-editor-gap-bar="true" id="__btn_gap_custom__" style="background:#2563eb; color:#fff; border:none; border-radius:6px; padding:5px 10px; cursor:pointer; font-weight:600;">Caja Personalizada</button>
      <button type="button" data-editor-gap-bar="true" id="__btn_gap_box__" style="background:#151f32; color:#f1f5f9; border:1px solid #38bdf8; border-radius:6px; padding:5px 10px; cursor:pointer;">Caja de Texto</button>
      <button type="button" data-editor-gap-bar="true" id="__btn_gap_split__" style="background:#151f32; color:#f1f5f9; border:1px solid #818cf8; border-radius:6px; padding:5px 10px; cursor:pointer;">Img + Texto</button>
      <button type="button" data-editor-gap-bar="true" id="__btn_gap_close__" style="background:transparent; color:#94a3b8; border:none; padding:4px 8px; cursor:pointer;">✕</button>
    `;

    const placeElement = (elToInsert) => {
      if (pendingGapAnchor.refEl && pendingGapAnchor.refEl.parentNode) {
        if (pendingGapAnchor.pos === "before") {
          pendingGapAnchor.refEl.parentNode.insertBefore(elToInsert, pendingGapAnchor.refEl);
        } else {
          pendingGapAnchor.refEl.parentNode.insertBefore(elToInsert, pendingGapAnchor.refEl.nextSibling);
        }
      } else {
        const children = Array.from(doc.body.children).filter(c => c.id !== "__gap_insert_bar__" && c.id !== "__drop_preview_indicator__");
        let inserted = false;
        for (const ch of children) {
          const r = ch.getBoundingClientRect();
          if (clientY < r.top + (r.height / 2)) {
            doc.body.insertBefore(elToInsert, ch);
            inserted = true;
            break;
          }
        }
        if (!inserted) {
          doc.body.appendChild(elToInsert);
        }
      }
      applyEditorVisualStyles();
      selectElement(elToInsert);
      syncCleanHtmlSource();
      bar.remove();
    };

    doc.getElementById("__btn_gap_custom__").onclick = (ev) => {
      ev.stopPropagation();
      const title = prompt("Título de tu caja personalizada:", "Nueva Caja Personalizada") || "Nueva Caja Personalizada";
      const bodyTxt = prompt("Texto o contenido de tu caja:", "Escribe aquí tu contenido personalizado...") || "Escribe aquí tu contenido personalizado...";
      const box = doc.createElement("div");
      box.className = "custom-user-box";
      box.style.cssText = "padding:18px; margin:14px 0; border:1px solid #cbd5e1; border-radius:10px; background:#ffffff;";
      box.innerHTML = `<h3 style="margin-top:0;">${title}</h3><p style="margin-bottom:0;">${bodyTxt}</p>`;
      placeElement(box);
      logChange("Insertar en espacio", `Caja personalizada "${title}"`);
    };

    doc.getElementById("__btn_gap_box__").onclick = (ev) => {
      ev.stopPropagation();
      const box = doc.createElement("div");
      box.style.cssText = "padding:18px; margin:14px 0; border-left:4px solid #2563eb; background:#f1f5f9; border-radius:8px;";
      box.innerHTML = `<h3>Caja de Texto</h3><p>Escribe aquí tu contenido destacado.</p>`;
      placeElement(box);
      logChange("Insertar en espacio", "Caja de Texto");
    };

    doc.getElementById("__btn_gap_split__").onclick = (ev) => {
      ev.stopPropagation();
      const wrap = doc.createElement("div");
      wrap.innerHTML = buildSplitCardHtml(true).trim();
      placeElement(wrap.firstElementChild);
      logChange("Insertar en espacio", "Caja Imagen + Texto");
    };

    doc.getElementById("__btn_gap_close__").onclick = (ev) => {
      ev.stopPropagation();
      bar.remove();
    };
  }

  function insertComponent(type) {
    const doc = getDoc();
    let htmlSnippet = "";
    let label = type;

    if (type === "img_left_text_right") {
      htmlSnippet = buildSplitCardHtml(true);
      label = "Caja Imagen Izquierda + Texto Derecha";
    } else if (type === "text_left_img_right") {
      htmlSnippet = buildSplitCardHtml(false);
      label = "Caja Texto Izquierda + Imagen Derecha";
    } else if (type === "text_box") {
      htmlSnippet = `<div style="padding:20px; margin:16px 0; border-left:4px solid #2563eb; background:#f1f5f9; border-radius:8px;"><h3>Caja de Texto</h3><p>Escribe aquí tu contenido destacado.</p></div>`;
      label = "Caja de Texto";
    } else if (type === "heading_block") {
      htmlSnippet = `<div style="margin:18px 0;"><h2>Nuevo Título de Sección</h2><p style="color:#64748b;">Subtítulo descriptivo editable.</p></div>`;
      label = "Bloque Título + Subtítulo";
    } else if (type === "img_grid_1") {
      htmlSnippet = `<figure style="margin:18px 0; text-align:center;"><img src="https://placehold.co/900x420/0f172a/38bdf8?text=Imagen+Principal" alt="Imagen 1" style="width:100%; border-radius:10px;" /><figcaption style="font-size:13px; color:#64748b; margin-top:6px;">Descripción de la imagen</figcaption></figure>`;
      label = "Caja de 1 Imagen";
    } else if (type === "img_grid_2" || type === "img_grid_3" || type === "img_grid_4") {
      const count = parseInt(type.split("_")[2], 10);
      let items = "";
      for (let i = 1; i <= count; i++) {
        items += `<div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:10px; text-align:center;"><img src="https://placehold.co/400x300/1e293b/38bdf8?text=Img+${i}" alt="Img ${i}" style="width:100%; border-radius:6px;" /><p style="margin:8px 0 0; font-size:13px;">Pie imagen ${i}</p></div>`;
      }
      htmlSnippet = `<div style="display:grid; grid-template-columns:repeat(${count}, 1fr); gap:14px; margin:18px 0;">${items}</div>`;
      label = `Caja de ${count} Imágenes`;
    } else if (type === "img_carousel") {
      const cid = "car_" + Date.now();
      htmlSnippet = `
        <div id="${cid}" style="position:relative; margin:20px 0; overflow:hidden; border-radius:12px; border:1px solid #cbd5e1; background:#0f172a; padding:14px;">
          <div class="car-track" style="display:flex; gap:12px; overflow-x:auto; scroll-behavior:smooth;">
            <img src="https://placehold.co/600x340/1e293b/38bdf8?text=Slide+1" style="width:80%; flex-shrink:0; border-radius:8px;" />
            <img src="https://placehold.co/600x340/1e293b/818cf8?text=Slide+2" style="width:80%; flex-shrink:0; border-radius:8px;" />
            <img src="https://placehold.co/600x340/1e293b/f472b6?text=Slide+3" style="width:80%; flex-shrink:0; border-radius:8px;" />
          </div>
          <div style="display:flex; justify-content:space-between; margin-top:8px;">
            <button type="button" onclick="this.closest('#${cid}').querySelector('.car-track').scrollBy({left:-320,behavior:'smooth'})" style="padding:6px 12px; border-radius:6px; border:none; background:#38bdf8; color:#090d16; font-weight:bold; cursor:pointer;">◀ Anterior</button>
            <button type="button" onclick="this.closest('#${cid}').querySelector('.car-track').scrollBy({left:320,behavior:'smooth'})" style="padding:6px 12px; border-radius:6px; border:none; background:#38bdf8; color:#090d16; font-weight:bold; cursor:pointer;">Siguiente ▶</button>
          </div>
        </div>
      `;
      label = "Carrusel de Imágenes";
    } else if (type === "table_block") {
      htmlSnippet = `<table border="1" style="width:100%; border-collapse:collapse; margin:18px 0;"><thead><tr style="background:#e2e8f0;"><th style="padding:8px;">Columna 1</th><th style="padding:8px;">Columna 2</th><th style="padding:8px;">Columna 3</th></tr></thead><tbody><tr><td style="padding:8px;">Dato 1</td><td style="padding:8px;">Dato 2</td><td style="padding:8px;">Dato 3</td></tr></tbody></table>`;
      label = "Tabla Editable";
    } else if (type === "button_link") {
      htmlSnippet = `<p style="margin:14px 0;"><a href="https://example.com" target="_blank" style="display:inline-block; padding:10px 20px; background:#2563eb; color:#ffffff; border-radius:8px; text-decoration:none; font-weight:600;">Nuevo Enlace / Botón</a></p>`;
      label = "Botón / Hipervínculo";
    }

    const wrapper = doc.createElement("div");
    wrapper.innerHTML = htmlSnippet.trim();
    const newEl = wrapper.firstElementChild;

    if (state.selectedEl && state.selectedEl.parentNode && state.selectedEl !== doc.body) {
      state.selectedEl.parentNode.insertBefore(newEl, state.selectedEl.nextSibling);
    } else {
      doc.body.appendChild(newEl);
    }

    applyEditorVisualStyles();
    selectElement(newEl);
    syncCleanHtmlSource();
    logChange("Agregar Caja UI", label);
  }

  function swapSelectedSplitBox() {
    if (!state.selectedEl) return;
    const box = state.selectedEl.closest(".ui-split-box") || (state.selectedEl.children.length === 2 ? state.selectedEl : null);
    if (!box || box.children.length < 2) {
      alert("Selecciona una caja de 2 columnas (Imagen + Texto) para intercambiar sus lados.");
      return;
    }
    box.appendChild(box.firstElementChild);
    syncCleanHtmlSource();
    logChange("Intercambiar lados", "Se invirtió el orden izquierda/derecha de la caja");
  }

  /* ================= COPIAR ELEMENTO (ARRIBA / ABAJO / LADOS) ================= */
  function openCopyModal() {
    if (!state.selectedEl) {
      alert("Selecciona un elemento primero.");
      return;
    }
    document.getElementById("copyModal").classList.add("open");
  }
  function closeCopyModal() {
    document.getElementById("copyModal").classList.remove("open");
  }

  function duplicateSelected(position) {
    closeCopyModal();
    const el = state.selectedEl;
    if (!el || !el.parentNode) return;
    const doc = getDoc();
    const clone = el.cloneNode(true);
    clone.removeAttribute("data-selected-el");

    if (position === "above") {
      el.parentNode.insertBefore(clone, el);
    } else if (position === "below") {
      el.parentNode.insertBefore(clone, el.nextSibling);
    } else if (position === "left" || position === "right") {
      // Envuelve ambos elementos en un contenedor flex horizontal para ubicarlos lado a lado
      const row = doc.createElement("div");
      row.style.cssText = "display:flex; gap:16px; align-items:stretch; flex-wrap:wrap; margin:12px 0;";
      el.style.flex = "1";
      clone.style.flex = "1";
      el.parentNode.insertBefore(row, el);
      if (position === "left") {
        row.appendChild(clone);
        row.appendChild(el);
      } else {
        row.appendChild(el);
        row.appendChild(clone);
      }
    }

    applyEditorVisualStyles();
    selectElement(clone);
    syncCleanHtmlSource();
    logChange("Copiar Elemento", `Copia ubicada (${position})`);
  }

  function deleteSelectedElement() {
    if (!state.selectedEl) {
      alert("Selecciona un elemento primero.");
      return;
    }
    const tag = state.selectedEl.tagName.toLowerCase();
    state.selectedEl.remove();
    state.selectedEl = null;
    document.getElementById("lblSelectedInfo").textContent = "Elemento eliminado";
    syncCleanHtmlSource();
    logChange("Eliminar", `Se eliminó <${tag}>`);
  }

  /* ================= ESTILO, LINKS, IMÁGENES, EFECTOS Y CSS ================= */
  function applyElementProperties() {
    const el = state.selectedEl;
    if (!el) return;
    const doc = getDoc();

    const text = document.getElementById("propText").value;
    const font = document.getElementById("propFont").value;
    const size = document.getElementById("propSize").value;
    const weight = document.getElementById("propWeight").value;
    const align = document.getElementById("propAlign").value;
    const color = document.getElementById("propColor").value;
    const bg = document.getElementById("propBg").value;
    const applyBg = document.getElementById("propApplyBg").checked;
    const href = document.getElementById("propHref").value.trim();

    if (el.tagName !== "IMG") {
      el.innerText = text;
    }
    if (font !== "inherit") el.style.fontFamily = font;
    el.style.fontSize = size + "px";
    el.style.fontWeight = weight;
    el.style.textAlign = align;
    el.style.color = color;
    if (applyBg) el.style.backgroundColor = bg;

    if (el.tagName === "A") {
      if (href) {
        el.setAttribute("href", href);
      } else {
        const span = doc.createElement("span");
        span.textContent = el.innerText;
        el.replaceWith(span);
        selectElement(span);
      }
    } else if (href) {
      const a = doc.createElement("a");
      a.href = href;
      a.textContent = text || el.innerText;
      a.style.color = color;
      el.innerHTML = "";
      el.appendChild(a);
    }

    syncCleanHtmlSource();
    logChange("Propiedades", `Actualizado <${el.tagName.toLowerCase()}>`);
  }

  function applyImageProperties() {
    if (!state.selectedEl) return;
    const img = state.selectedEl.tagName === "IMG" ? state.selectedEl : state.selectedEl.querySelector("img");
    if (!img) {
      alert("Selecciona una imagen o una caja que contenga una imagen.");
      return;
    }
    const src = document.getElementById("propImgSrc").value.trim();
    const w = document.getElementById("propImgW").value.trim();
    const alt = document.getElementById("propImgAlt").value.trim();

    if (src) {
      img.setAttribute("data-orig-src", src);
      if (window.pywebview && window.pywebview.api && window.pywebview.api.resolve_local_file) {
        window.pywebview.api.resolve_local_file(src).then(res => {
          if (res && res.ok && res.data_uri) {
            img.setAttribute("src", res.data_uri);
          } else {
            img.setAttribute("src", src);
          }
          syncCleanHtmlSource();
        });
      } else {
        img.setAttribute("src", src);
      }
    }
    if (w) img.style.width = w;
    img.setAttribute("alt", alt);

    syncCleanHtmlSource();
    logChange("Imagen actualizada", `src="${src}"`);
  }

  function applySelectedEffect() {
    if (!state.selectedEl) return;
    const fx = document.getElementById("selEffectPreset").value;
    state.selectedEl.classList.add(fx);
    syncCleanHtmlSource();
    logChange("Efecto aplicado", `${fx} en <${state.selectedEl.tagName.toLowerCase()}>`);
  }

  function copyEffectsFromSelected() {
    if (!state.selectedEl) return;
    const fxClasses = Array.from(state.selectedEl.classList).filter(c => c.startsWith("fx-"));
    if (fxClasses.length === 0) {
      alert("Este elemento no tiene efectos aplicados.");
      return;
    }
    state.copiedEffects = fxClasses;
    document.getElementById("lblEffectClipboard").textContent = fxClasses.join(", ");
    logChange("Copiar efectos", fxClasses.join(", "));
  }

  function pasteEffectsToSelected() {
    if (!state.selectedEl || !state.copiedEffects) {
      alert("Selecciona un elemento destino y asegúrate de haber copiado efectos antes.");
      return;
    }
    state.copiedEffects.forEach(c => state.selectedEl.classList.add(c));
    syncCleanHtmlSource();
    logChange("Pegar efectos", `${state.copiedEffects.join(", ")} en <${state.selectedEl.tagName.toLowerCase()}>`);
  }

  function clearEffectsFromSelected() {
    if (!state.selectedEl) return;
    const toRemove = Array.from(state.selectedEl.classList).filter(c => c.startsWith("fx-"));
    toRemove.forEach(c => state.selectedEl.classList.remove(c));
    syncCleanHtmlSource();
    logChange("Quitar efectos", `Efectos removidos de <${state.selectedEl.tagName.toLowerCase()}>`);
  }

  function applyCustomCss() {
    const doc = getDoc();
    const cssText = document.getElementById("customCssEditor").value;
    let styleTag = doc.getElementById("__user_custom_css__");
    if (!styleTag) {
      styleTag = doc.createElement("style");
      styleTag.id = "__user_custom_css__";
      doc.head.appendChild(styleTag);
    }
    styleTag.textContent = cssText;
    syncCleanHtmlSource();
    logChange("CSS Personalizado", "Código CSS aplicado a la página");
  }

  function closeDblClickModal() {
    document.getElementById("dblClickModal").classList.remove("open");
  }

  function getCleanHtml() {
    const doc = getDoc();
    if (!doc || !doc.documentElement) return "";
    const clone = doc.documentElement.cloneNode(true);
    clone.querySelectorAll("#__editor_mode_overlay__, #__drop_preview_indicator__, #__gap_insert_bar__, [data-editor-gap-bar='true'], style[data-local-src], base, meta[http-equiv='Content-Security-Policy']").forEach(el => el.remove());
    clone.querySelectorAll("[data-orig-src]").forEach(el => {
      const orig = el.getAttribute("data-orig-src");
      if (orig) el.setAttribute("src", orig);
      el.removeAttribute("data-orig-src");
    });
    clone.querySelectorAll("[data-selected-el]").forEach(el => el.removeAttribute("data-selected-el"));
    clone.querySelectorAll("[draggable]").forEach(el => el.removeAttribute("draggable"));
    clone.querySelectorAll("[contenteditable]").forEach(el => el.removeAttribute("contenteditable"));
    return "<!DOCTYPE html>\n" + clone.outerHTML;
  }

  function syncCleanHtmlSource() {
    document.getElementById("htmlSourceBox").value = getCleanHtml();
  }

  /* ================= PUENTE CON PYTHON (pywebview) ================= */
  async function openHtmlFile() {
    if (!window.pywebview || !window.pywebview.api) {
      logChange("Error", "Puente pywebview no disponible.");
      return;
    }
    try {
      const res = await window.pywebview.api.open_html_dialog();
      if (res && res.ok && res.html) {
        loadHtmlIntoFrame(res.html, res.base_url, res.path);
        logChange("Abrir archivo", res.path);
      } else if (res && res.error) {
        logChange("Error al abrir", res.error);
      }
    } catch (err) {
      logChange("Error al abrir", String(err));
    }
  }

  async function saveHtmlFile() {
    if (!window.pywebview) return;
    const html = getCleanHtml();
    const res = await window.pywebview.api.save_html_dialog(html);
    if (res && res.ok) {
      state.currentPath = res.path;
      document.getElementById("lblCurrentFile").textContent = res.path;
      logChange("Guardar archivo", res.path);
    }
  }

  async function pickImageForSelected() {
    if (!window.pywebview) return;
    const res = await window.pywebview.api.pick_image_dialog();
    if (res && res.ok) {
      document.getElementById("propImgSrc").value = res.src;
      applyImageProperties();
    }
  }

  function pyWindowAction(act) {
    if (window.pywebview && window.pywebview.api) {
      window.pywebview.api.window_control(act);
    }
  }

  window.addEventListener("pywebviewready", async () => {
    const init = await window.pywebview.api.get_initial_state();
    loadHtmlIntoFrame(init.html, init.base_url, "");
    logChange("Inicio", "Editor HTML Pro listo");
  });
</script>
</body>
</html>
"""


class StudioApi:
    """API expuesta desde Python hacia la interfaz HTML/JS."""

    def __init__(self):
        self.window = None
        self.current_file_path = None
        self.base_dir = os.getcwd()

    def set_window(self, win):
        self.window = win

    def _to_file_url(self, folder_path: str) -> str:
        norm = os.path.abspath(folder_path).replace("\\", "/")
        if not norm.endswith("/"):
            norm += "/"
        if platform.system() == "Windows":
            return f"file:///{norm}"
        return f"file://{norm}"

    def get_initial_state(self):
        return {
            "html": self.materialize_local_assets(DEFAULT_SAMPLE_HTML),
            "base_url": self._to_file_url(self.base_dir),
            "os": platform.system(),
        }

    def _extract_dialog_path(self, result):
        if not result:
            return None
        if isinstance(result, (list, tuple)):
            return result[0] if len(result) > 0 else None
        if isinstance(result, str):
            return result
        return None

    def open_html_dialog(self):
        try:
            if not self.window:
                return {"ok": False, "error": "Ventana no inicializada"}
            dialog_type = getattr(webview, "OPEN_DIALOG", 10)
            if hasattr(webview, "FileDialog"):
                dialog_type = webview.FileDialog.OPEN
            res = self.window.create_file_dialog(
                dialog_type,
                directory=self.base_dir if os.path.isdir(self.base_dir) else os.path.expanduser("~"),
                allow_multiple=False,
                file_types=("Archivos HTML (*.html;*.htm)", "Todos los archivos (*.*)"),
            )
            path = self._extract_dialog_path(res)
            if not path:
                return {"ok": False}

            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()

            self.current_file_path = os.path.abspath(path)
            self.base_dir = os.path.dirname(self.current_file_path)
            return {
                "ok": True,
                "path": self.current_file_path,
                "base_url": self._to_file_url(self.base_dir),
                "html": self.materialize_local_assets(content),
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def save_html_dialog(self, html_content: str):
        try:
            if not self.window:
                return {"ok": False, "error": "Ventana no inicializada"}
            initial_file = os.path.basename(self.current_file_path) if self.current_file_path else "index.html"
            dialog_type = getattr(webview, "SAVE_DIALOG", 20)
            if hasattr(webview, "FileDialog"):
                dialog_type = webview.FileDialog.SAVE
            res = self.window.create_file_dialog(
                dialog_type,
                directory=self.base_dir if os.path.isdir(self.base_dir) else os.path.expanduser("~"),
                save_filename=initial_file,
                file_types=("Archivos HTML (*.html;*.htm)", "Todos los archivos (*.*)"),
            )
            path = self._extract_dialog_path(res)
            if not path:
                return {"ok": False}

            if not os.path.splitext(path)[1]:
                path += ".html"

            with open(path, "w", encoding="utf-8") as f:
                f.write(html_content)

            self.current_file_path = os.path.abspath(path)
            self.base_dir = os.path.dirname(self.current_file_path)
            return {"ok": True, "path": self.current_file_path}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def pick_image_dialog(self):
        try:
            if not self.window:
                return {"ok": False, "error": "Ventana no inicializada"}
            dialog_type = getattr(webview, "OPEN_DIALOG", 10)
            if hasattr(webview, "FileDialog"):
                dialog_type = webview.FileDialog.OPEN
            res = self.window.create_file_dialog(
                dialog_type,
                directory=self.base_dir if os.path.isdir(self.base_dir) else os.path.expanduser("~"),
                allow_multiple=False,
                file_types=("Imágenes (*.png;*.jpg;*.jpeg;*.webp;*.gif;*.svg)", "Todos los archivos (*.*)"),
            )
            path = self._extract_dialog_path(res)
            if not path:
                return {"ok": False}
        except Exception as e:
            return {"ok": False, "error": str(e)}

        abs_base = os.path.abspath(self.base_dir)
        abs_img = os.path.abspath(path)

        try:
            common = os.path.commonpath([abs_base, abs_img])
        except ValueError:
            common = ""

        if common == abs_base:
            rel_src = os.path.relpath(abs_img, abs_base).replace("\\", "/")
            return {"ok": True, "src": rel_src}

        # Si la imagen está fuera del directorio raíz, copiarla para mantener portabilidad
        dest = os.path.join(abs_base, os.path.basename(abs_img))
        if not os.path.exists(dest):
            shutil.copy2(abs_img, dest)
        return {"ok": True, "src": os.path.basename(abs_img)}

    def resolve_local_file(self, rel_path: str):
        """Busca un archivo relativo dentro de base_dir (priorizando el mismo directorio del .html) y devuelve su ruta y data URI."""
        if not rel_path:
            return None
        clean = rel_path.split("?")[0].split("#")[0].strip()
        if not clean or clean.startswith(("http://", "https://", "data:", "blob:", "mailto:", "tel:", "javascript:")):
            return None

        decoded = urllib.parse.unquote(clean)
        variants = []
        for raw_v in (decoded, clean):
            v_norm = raw_v.lstrip("/\\")
            if v_norm.startswith("./"):
                v_norm_no_dot = v_norm[2:]
            else:
                v_norm_no_dot = v_norm
            variants.extend([
                os.path.join(self.base_dir, v_norm_no_dot),
                os.path.join(self.base_dir, v_norm),
                os.path.join(self.base_dir, os.path.basename(v_norm_no_dot)),
                os.path.join(self.base_dir, raw_v),
            ])

        candidates = []
        seen = set()
        for cand in variants:
            abs_c = os.path.abspath(cand)
            if abs_c not in seen:
                seen.add(abs_c)
                candidates.append(abs_c)
            if os.path.isdir(abs_c):
                idx_c = os.path.join(abs_c, "index.html")
                if idx_c not in seen:
                    seen.add(idx_c)
                    candidates.append(idx_c)

        for abs_cand in candidates:
            if os.path.isfile(abs_cand):
                mime, _ = mimetypes.guess_type(abs_cand)
                ext = os.path.splitext(abs_cand)[1].lower()
                mime_map = {
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".webp": "image/webp",
                    ".gif": "image/gif",
                    ".svg": "image/svg+xml",
                    ".ico": "image/x-icon",
                    ".avif": "image/avif",
                    ".bmp": "image/bmp",
                    ".css": "text/css",
                    ".js": "application/javascript",
                    ".html": "text/html",
                }
                if ext in mime_map:
                    mime = mime_map[ext]
                elif not mime:
                    mime = "application/octet-stream"
                with open(abs_cand, "rb") as fp:
                    b64 = base64.b64encode(fp.read()).decode("ascii")
                return {
                    "ok": True,
                    "abs_path": abs_cand,
                    "mime": mime,
                    "data_uri": f"data:{mime};base64,{b64}",
                }
        return None

    def open_linked_html(self, href: str):
        """Abre un archivo .html local enlazado (en la misma carpeta o subcarpetas como agenda/ o cobertura/)."""
        if not href:
            return {"ok": False}
        clean = href.split("?")[0].split("#")[0].strip()
        if not clean or clean.startswith(("http://", "https://", "mailto:", "tel:", "javascript:")):
            return {"ok": False}

        stripped = clean.lstrip("/\\")
        candidates = [
            os.path.join(self.base_dir, stripped),
            os.path.join(self.base_dir, clean),
        ]
        for cand in list(candidates):
            if os.path.isdir(cand):
                candidates.append(os.path.join(cand, "index.html"))
            elif not os.path.splitext(cand)[1]:
                candidates.append(cand + ".html")

        for cand in candidates:
            abs_cand = os.path.abspath(cand)
            if os.path.isfile(abs_cand):
                with open(abs_cand, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                self.current_file_path = abs_cand
                self.base_dir = os.path.dirname(abs_cand)
                return {
                    "ok": True,
                    "path": self.current_file_path,
                    "base_url": self._to_file_url(self.base_dir),
                    "html": self.materialize_local_assets(content),
                }
        return {"ok": False}

    def materialize_local_assets(self, html_content: str):
        """Resuelve imágenes y recursos locales en base64 para que carguen siempre sin bloqueos file:// en iframe."""
        def _replace_attr(match):
            prefix = match.group(1)
            attr = match.group(2)
            quote = match.group(3)
            val = match.group(4)
            res = self.resolve_local_file(val)
            if res and res["mime"].startswith(("image/", "text/css")):
                if res["mime"] == "text/css":
                    try:
                        with open(res["abs_path"], "r", encoding="utf-8", errors="replace") as cf:
                            return f'<style data-local-src="{val}">{cf.read()}</style>'
                    except Exception:
                        pass
                return f'{prefix}{attr}={quote}{res["data_uri"]}{quote} data-orig-src="{val}"'
            return match.group(0)

        pattern = re.compile(
            r'(<(?:img|source|input|link)\b[^>]*?\b)(src|href)(\s*=\s*)(["\'])([^"\']+)\4',
            re.IGNORECASE | re.DOTALL,
        )
        return pattern.sub(_replace_attr, html_content)

    def window_control(self, action: str):
        if not self.window:
            return
        try:
            if action == "minimize":
                self.window.minimize()
            elif action == "maximize":
                if platform.system() == "Darwin":
                    self.window.toggle_fullscreen()
                else:
                    self.window.toggle_fullscreen()
            elif action == "close":
                self.window.destroy()
        except Exception:
            pass


def apply_windows_dark_titlebar(window_title: str):
    """Fuerza el modo oscuro nativo en Windows 10/11 (DWMWA_USE_IMMERSIVE_DARK_MODE) y asigna icono."""
    if platform.system() != "Windows":
        return
    try:
        import ctypes
        hwnd = ctypes.windll.user32.FindWindowW(None, window_title)
        if hwnd:
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            value = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(value), ctypes.sizeof(value)
            )
            ico_file = resource_path("editor_html_pro.ico")
            if os.path.exists(ico_file):
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                hicon = ctypes.windll.user32.LoadImageW(0, ico_file, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
                if hicon:
                    ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 1, hicon)
                    ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 0, hicon)
    except Exception:
        pass


def main():
    is_mac = platform.system() == "Darwin"
    api = StudioApi()
    win = webview.create_window(
        title="Editor HTML Pro",
        html=STUDIO_UI_HTML,
        js_api=api,
        width=1440,
        height=900,
        min_size=(1024, 680),
        frameless=not is_mac,
        easy_drag=False,
        background_color="#090d16",
    )
    api.set_window(win)

    def on_shown():
        apply_windows_dark_titlebar("Editor HTML Pro")

    win.events.shown += on_shown
    webview.start(debug=False)


if __name__ == "__main__":
    main()
