import os
import re
import json
import html
import random
import unicodedata
import zlib

import requests
import urllib.parse

import streamlit as st
from google import genai
from dotenv import load_dotenv

# ───────────────────────── Configuración ─────────────────────────
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

pixabay_key = os.getenv("PIXABAY_API_KEY")
if not pixabay_key:
    try:
        pixabay_key = st.secrets["PIXABAY_API_KEY"]
    except Exception:
        pixabay_key = None

st.set_page_config(page_title="ChefIA", page_icon="🍳", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');

body, .stApp, p, h1, h2, h3, h4, label, button, input, textarea,
div[data-testid="stMarkdownContainer"] { font-family: 'Nunito', sans-serif; }

.stApp { background: linear-gradient(180deg, #faf7ff 0%, #f1e9ff 100%); }
.block-container { max-width: 1150px; padding-top: 1.2rem; padding-bottom: 4rem; }
header[data-testid="stHeader"] { background: transparent; }

/* Encabezado */
.hero {
  background: linear-gradient(135deg, #7c3aed 0%, #a855f7 55%, #f0abfc 100%);
  border-radius: 28px; padding: 2rem 2rem 1.8rem; color: #fff;
  box-shadow: 0 14px 34px rgba(124,58,237,.28); margin-bottom: 1.2rem;
}
.hero h1 { margin: 0; font-size: 2.6rem; font-weight: 800; color: #fff; }
.hero p { margin: .4rem 0 0; font-size: 1.1rem; opacity: .95; color: #fff; }

.seccion { font-size: 1.5rem; font-weight: 800; color: #4c1d95; margin: .3rem 0 .6rem; }
.cat-title { font-weight: 800; color: #6d28d9; margin: .9rem 0 .2rem; font-size: 1.02rem; }
.contador {
  background: #fff; border: 1.5px solid #ddd0fb; color: #5b21b6; border-radius: 999px;
  padding: .55rem 1rem; text-align: center; font-weight: 700; box-shadow: 0 2px 8px rgba(124,58,237,.10);
}
.vacio {
  background: #fdf2f8; border: 1.5px dashed #f9a8d4; color: #9d174d;
  border-radius: 16px; padding: .8rem 1rem; margin: .6rem 0; font-weight: 600;
}

/* Chips de ingredientes y opciones (pills / segmented) */
button[kind="pills"], button[data-testid="stBaseButton-pills"],
button[kind="segmented_control"], button[data-testid="stBaseButton-segmented_control"] {
  border-radius: 999px !important; border: 1.5px solid #ddd0fb !important; background: #fff !important;
  padding: .35rem .95rem !important; transition: all .15s ease; font-weight: 600;
}
button[kind="pills"]:hover, button[data-testid="stBaseButton-pills"]:hover,
button[kind="segmented_control"]:hover, button[data-testid="stBaseButton-segmented_control"]:hover {
  border-color: #8b5cf6 !important; transform: translateY(-1px); box-shadow: 0 4px 10px rgba(124,58,237,.18);
}
button[kind="pillsActive"], button[data-testid="stBaseButton-pillsActive"],
button[kind="segmented_controlActive"], button[data-testid="stBaseButton-segmented_controlActive"] {
  background: linear-gradient(135deg, #7c3aed, #a855f7) !important; border-color: #7c3aed !important;
  color: #fff !important; border-radius: 999px !important; padding: .35rem .95rem !important;
  box-shadow: 0 4px 12px rgba(124,58,237,.35); font-weight: 700;
}
button[kind="pillsActive"] p, button[data-testid="stBaseButton-pillsActive"] p,
button[kind="segmented_controlActive"] p, button[data-testid="stBaseButton-segmented_controlActive"] p { color: #fff !important; }
button[kind="pillsActive"]::before, button[data-testid="stBaseButton-pillsActive"]::before {
  content: "✓"; font-weight: 800; margin-right: .35rem;
}

/* Botones */
button[kind="secondary"], button[data-testid="stBaseButton-secondary"] {
  border-radius: 999px !important; border: 1.5px solid #ddd0fb !important; background: #fff !important;
  font-weight: 700; transition: all .15s ease;
}
button[kind="secondary"]:hover, button[data-testid="stBaseButton-secondary"]:hover {
  border-color: #7c3aed !important; color: #6d28d9 !important; transform: translateY(-1px);
}
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #7c3aed 0%, #c026d3 100%) !important; border: none !important;
  border-radius: 999px !important; padding: .85rem 1.5rem !important; font-weight: 800 !important;
  font-size: 1.15rem !important; color: #fff !important; box-shadow: 0 10px 24px rgba(124,58,237,.35);
  transition: transform .2s ease, box-shadow .2s ease;
}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
  transform: translateY(-3px) scale(1.015); box-shadow: 0 16px 32px rgba(192,38,211,.40);
}
button[kind="primary"] p, button[data-testid="stBaseButton-primary"] p { color: #fff !important; font-size: 1.15rem; }

/* Tarjetas */
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: 22px !important; border: 1px solid #eadcff !important; background: #ffffff;
  box-shadow: 0 8px 24px rgba(124,58,237,.10);
}
.foto {
  height: 170px; border-radius: 16px; background-size: cover; background-position: center;
  position: relative; margin-bottom: .7rem;
}
.emoji-badge {
  position: absolute; right: 10px; top: 10px; background: #fff; border-radius: 50%;
  width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;
  font-size: 1.5rem; box-shadow: 0 4px 10px rgba(0,0,0,.18);
}
.credito-foto { font-size: .68rem; color: #9a8bb5; margin: -.45rem 0 .4rem .2rem; min-height: .8rem; }
.receta-nombre { font-size: 1.25rem; font-weight: 800; color: #4c1d95; margin: 0 0 .25rem; }
.receta-desc { color: #6b7280; font-size: .93rem; margin-bottom: .5rem; }
.badge {
  display: inline-block; background: #fce7f3; color: #9d174d; border-radius: 999px;
  padding: .15rem .65rem; margin: 0 .3rem .3rem 0; font-size: .82rem; font-weight: 700;
}
.badge.v { background: #ede9fe; color: #5b21b6; }
.ing-titulo { font-weight: 800; color: #6d28d9; margin-top: .4rem; }
.ing-lista { margin: .2rem 0 .4rem 1.1rem; padding: 0; color: #374151; font-size: .93rem; }
.faltan { background: #fdf2f8; color: #9d174d; border-radius: 12px; padding: .35rem .7rem; font-size: .86rem; font-weight: 600; }
.personas-num { text-align: center; font-size: 1.4rem; font-weight: 800; color: #5b21b6; padding-top: .25rem; }
.pie { color: #7c6a9c; font-size: .85rem; text-align: center; margin-top: 2rem; }

/* Chips de ingredientes más compactos */
button[kind="pills"], button[data-testid="stBaseButton-pills"],
button[kind="pillsActive"], button[data-testid="stBaseButton-pillsActive"] {
  padding: .12rem .6rem !important; min-height: 0 !important; font-size: .82rem !important;
}
button[kind="pills"] p, button[data-testid="stBaseButton-pills"] p,
button[kind="pillsActive"] p, button[data-testid="stBaseButton-pillsActive"] p { font-size: .82rem !important; }
.cat-title { margin: .5rem 0 .1rem !important; font-size: .92rem !important; }

@media (max-width: 640px) {
  .hero { padding: 1.3rem 1.2rem; border-radius: 22px; }
  .hero h1 { font-size: 1.9rem; }
  .hero p { font-size: .98rem; }
  .seccion { font-size: 1.25rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    """
<div class="hero">
  <h1>🍳 ChefIA</h1>
  <p>Elige lo que tienes en casa y deja que la inteligencia artificial te proponga qué cocinar. 💜</p>
</div>
""",
    unsafe_allow_html=True,
)

if not api_key:
    st.error("Falta la clave GEMINI_API_KEY en el archivo .env")
    st.stop()

client = genai.Client(api_key=api_key)

# ───────────────────────── Datos ─────────────────────────
CATEGORIAS = {
    "🥕 Verduras": [
        ("🥕", "Zanahoria"), ("🍅", "Tomate"), ("🧅", "Cebolla"), ("🧄", "Ajo"),
        ("🥦", "Brócoli"), ("🥬", "Lechuga"), ("🌽", "Choclo"), ("🫑", "Pimiento"),
        ("🍆", "Berenjena"), ("🥒", "Pepino"), ("🎃", "Zapallo"), ("🫛", "Arvejas"),
        ("🍄", "Champiñones"), ("🌿", "Culantro"),
    ],
    "🍎 Frutas": [
        ("🍎", "Manzana"), ("🍌", "Plátano"), ("🍋", "Limón"), ("🍊", "Naranja"),
        ("🍇", "Uvas"), ("🍓", "Fresas"), ("🥭", "Mango"), ("🍍", "Piña"),
        ("🍉", "Sandía"), ("🥑", "Palta"), ("🍐", "Pera"), ("🫐", "Arándanos"),
    ],
    "🥩 Carnes": [
        ("🍗", "Pollo"), ("🥩", "Carne de res"), ("🐖", "Cerdo"), ("🐟", "Pescado"),
        ("🦐", "Camarones"), ("🥓", "Tocino"), ("🌭", "Salchicha"), ("🐑", "Cordero"),
    ],
    "🥚 Huevos y lácteos": [
        ("🥚", "Huevo"), ("🥛", "Leche"), ("🧀", "Queso"), ("🧈", "Mantequilla"),
        ("🥣", "Yogur"), ("🍶", "Crema de leche"),
    ],
    "🍚 Cereales y granos": [
        ("🍚", "Arroz"), ("🍝", "Fideos"), ("🍞", "Pan"), ("🫘", "Frijoles"),
        ("🌾", "Quinua"), ("🥣", "Avena"), ("🫘", "Lentejas"), ("🫘", "Garbanzos"),
        ("🥖", "Harina"),
    ],
    "🧂 Condimentos": [
        ("🧂", "Sal"), ("🧂", "Pimienta"), ("🌶️", "Ají"), ("🫒", "Aceite de oliva"),
        ("🛢️", "Aceite"), ("🍯", "Miel"), ("🍬", "Azúcar"), ("🥫", "Salsa de soya"),
        ("🫙", "Vinagre"), ("🌿", "Orégano"), ("🍃", "Comino"),
    ],
    "🥔 Tubérculos": [
        ("🥔", "Papa"), ("🍠", "Camote"), ("🥔", "Yuca"), ("🥔", "Olluco"),
        ("🥔", "Oca"), ("🥔", "Chuño"),
    ],
}
LABEL2NAME = {f"{e} {n}": n for items in CATEGORIAS.values() for e, n in items}

TIPOS = ["🌅 Desayuno", "🍲 Almuerzo", "🌙 Cena", "🍰 Postre", "🥪 Merienda"]
DIETAS = ["🥗 Vegetariana", "🌱 Vegana", "🌾 Sin gluten", "💪 Alta en proteínas", "💰 Económica"]
EVITAR_COMUNES = [
    "Huevo", "Leche", "Gluten", "Maní", "Mariscos", "Pescado",
    "Cebolla", "Ajo", "Picante", "Cerdo", "Soya", "Frutos secos",
]


def sin_emoji(texto):
    return re.sub(r"^[^\w¿¡]+", "", texto).strip()


def norm(texto):
    t = unicodedata.normalize("NFD", (texto or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn").strip()


# ───────────────────────── Estado ─────────────────────────
ss = st.session_state
ss.setdefault("sel", [])
ss.setdefault("ver", 0)
ss.setdefault("personas", 2)
ss.setdefault("recetas", None)
ss.setdefault("texto_crudo", None)
ss.setdefault("modelo_ok", None)
ss.setdefault("gen_id", 0)
ss.setdefault("fav", {})
ss.setdefault("compras", [])
ss.setdefault("regen", False)


def cb_todos():
    q = norm(ss.get("buscar", ""))
    visibles = [lbl for lbl, n in LABEL2NAME.items() if not q or q in norm(n)]
    ss.sel = list(dict.fromkeys(ss.sel + visibles))
    ss.ver += 1


def cb_limpiar():
    ss.sel = []
    ss.ver += 1


def cb_personas(delta):
    ss.personas = max(1, min(12, ss.personas + delta))


def cb_regen():
    ss.regen = True


# ───────────────────────── IA (misma lógica de modelos) ─────────────────────────
@st.cache_resource(ttl=3600)
def listar_modelos():
    malos = ("image", "tts", "audio", "live", "embedding", "exp",
             "robotics", "computer", "omni", "preview")
    candidatos = []
    for m in client.models.list():
        acciones = getattr(m, "supported_actions", None) or []
        nombre = m.name.replace("models/", "")
        if "generateContent" in acciones and "gemini" in nombre and not any(x in nombre for x in malos):
            candidatos.append(nombre)
    candidatos.sort(key=lambda n: ("lite" not in n, "flash" not in n, n))
    return candidatos


def generar(prompt):
    errores = []
    try:
        modelos = list(listar_modelos())
    except Exception as e:
        return None, None, [f"No se pudo listar modelos: {str(e)[:100]}"]
    if ss.modelo_ok in modelos:
        modelos.remove(ss.modelo_ok)
        modelos.insert(0, ss.modelo_ok)
    for modelo in modelos[:10]:
        try:
            r = client.models.generate_content(model=modelo, contents=prompt)
            ss.modelo_ok = modelo
            return r.text, modelo, errores
        except Exception as e:
            errores.append(f"{modelo}: {str(e)[:80]}")
    return None, None, errores


FORMATO_JSON = """

FORMATO DE RESPUESTA: responde ÚNICAMENTE con un JSON válido (sin texto adicional ni bloques de código) con esta estructura:
{"recetas": [{"nombre": "", "emoji": "🍲", "descripcion": "una frase corta", "tiempo_min": 30,
"dificultad": "Fácil", "porciones": 2, "ingredientes": [{"nombre": "", "cantidad": ""}],
"faltantes": ["ingredientes adicionales que el usuario NO indicó"], "pasos": ["paso 1", "paso 2"],
"foto_busqueda": "de 2 a 4 palabras en inglés que describan el plato terminado para buscar su foto, por ejemplo: carrot curry stir fry, roasted potatoes with onion, tomato rice soup",
"foto_wikipedia": "título EXACTO de un artículo de Wikipedia en inglés sobre el plato o su ingrediente principal, por ejemplo Carrot, Omelette, Fried rice, Potato",
"foto_palabra": "una sola palabra en inglés del ingrediente principal",
"higiene": "recomendación breve de higiene y cocción segura"}]}
La dificultad solo puede ser Fácil, Media o Difícil. No numeres los pasos dentro del texto."""


def parsear(texto):
    if not texto:
        return None
    t = texto.strip()
    t = re.sub(r"^```(?:json)?", "", t).strip()
    t = re.sub(r"```$", "", t).strip()
    i, j = t.find("{"), t.rfind("}")
    if i == -1 or j == -1:
        return None
    try:
        data = json.loads(t[i:j + 1])
        recetas = data.get("recetas")
        if isinstance(recetas, list) and recetas:
            return recetas
    except Exception:
        return None
    return None


def ejecutar_generacion(ingredientes, tipo, tiempo, personas, evitar, dietas, otras):
    # Prompt original de ChefIA (sin cambios) + preferencias extra + formato de salida
    prompt = f"""Propón 3 recetas de {tipo.lower()} para {personas} personas,
con máximo {tiempo} minutos, usando principalmente: {ingredientes}.
Evita por completo: {evitar or 'nada'}.
Para cada receta indica nombre, ingredientes con cantidades, tiempo,
pasos numerados e ingredientes adicionales. Al final añade
recomendaciones de higiene y cocción segura. Responde en español."""
    if dietas:
        prompt += f"\nPreferencias alimenticias obligatorias: {', '.join(dietas)}."
    if otras and ss.recetas:
        previas = ", ".join(r.get("nombre", "") for r in ss.recetas)
        prompt += f"\nIMPORTANTE: propón recetas DIFERENTES a estas: {previas}."
    prompt += FORMATO_JSON

    with st.spinner("👩‍🍳 Cocinando ideas deliciosas..."):
        texto, modelo, errores = generar(prompt)

    ss.gen_id += 1
    if not texto:
        ss.recetas, ss.texto_crudo = None, None
        st.error("Ningún modelo respondió. Intenta de nuevo en unos minutos.")
        with st.expander("Detalle de errores"):
            for e in errores:
                st.write(e)
        return
    recetas = parsear(texto)
    ss.recetas = recetas
    ss.texto_crudo = None if recetas else texto


@st.cache_data(ttl=86400, show_spinner=False)
def foto_wikipedia(titulo):
    """Busca una foto en Wikipedia (inglés) por título de artículo. Devuelve URL o None."""
    titulo = (titulo or "").strip()
    if not titulo:
        return None
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(titulo.replace(" ", "_"))
        r = requests.get(url, headers={"User-Agent": "ChefIA/1.0 (proyecto universitario)"}, timeout=6)
        if r.status_code == 200:
            d = r.json()
            return (d.get("thumbnail") or {}).get("source") or (d.get("originalimage") or {}).get("source")
    except Exception:
        return None
    return None


@st.cache_data(ttl=21600, show_spinner=False)
def foto_pixabay(consulta, clave):
    """Busca una foto del plato en Pixabay. Devuelve (url, autor) o None."""
    consulta = (consulta or "").strip()
    if not consulta or not clave:
        return None
    if "food" not in consulta.lower():
        consulta += " food"
    try:
        r = requests.get(
            "https://pixabay.com/api/",
            params={"key": clave, "q": consulta, "image_type": "photo", "orientation": "horizontal",
                    "safesearch": "true", "per_page": 3},
            timeout=6,
        )
        if r.status_code == 200:
            hits = r.json().get("hits") or []
            if hits:
                return hits[0].get("webformatURL"), hits[0].get("user", "")
    except Exception:
        return None
    return None


@st.cache_data(ttl=86400, show_spinner=False)
def foto_commons(consulta):
    """Busca una foto en Wikimedia Commons (sin clave). Devuelve URL o None."""
    consulta = (consulta or "").strip()
    if not consulta:
        return None
    try:
        r = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params={"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {consulta}",
                    "gsrnamespace": 6, "gsrlimit": 5, "prop": "imageinfo", "iiprop": "url|mime",
                    "iiurlwidth": 640, "format": "json"},
            headers={"User-Agent": "ChefIA/1.0 (proyecto universitario)"},
            timeout=6,
        )
        if r.status_code == 200:
            paginas = (r.json().get("query") or {}).get("pages") or {}
            for pg in sorted(paginas.values(), key=lambda p: p.get("index", 99)):
                info = (pg.get("imageinfo") or [{}])[0]
                if str(info.get("mime", "")).startswith("image/jp"):
                    return info.get("thumburl") or info.get("url")
    except Exception:
        return None
    return None


def buscar_foto(r):
    """Devuelve (url_foto, crédito). Pixabay si hay clave; luego Commons y Wikipedia."""
    consulta = str(r.get("foto_busqueda", ""))
    p = foto_pixabay(consulta, pixabay_key)
    if p and p[0]:
        return p[0], (f"Foto: {html.escape(p[1])} · Pixabay" if p[1] else "Foto: Pixabay")
    f = foto_commons(consulta)
    if f:
        return f, "Foto: Wikimedia Commons"
    for c in (str(r.get("foto_wikipedia", "")), str(r.get("foto_palabra", "")).capitalize()):
        f = foto_wikipedia(c)
        if f:
            return f, "Foto: Wikipedia"
    return None, ""


# ───────────────────────── Tarjetas de recetas ─────────────────────────
def limpiar_paso(p):
    return re.sub(r"^\s*\d+[\.\)\-]\s*", "", str(p)).strip()


def ing_texto(i):
    if isinstance(i, dict):
        return f"{i.get('cantidad', '')} {i.get('nombre', '')}".strip()
    return str(i)


def texto_ingredientes(r):
    lineas = [f"Ingredientes para {r.get('nombre', 'la receta')} ({r.get('porciones', '')} porciones):"]
    lineas += [f"- {ing_texto(i)}" for i in r.get("ingredientes", [])]
    return "\n".join(lineas)


def texto_compartir(r):
    pasos = [f"{n}. {limpiar_paso(p)}" for n, p in enumerate(r.get("pasos", []), 1)]
    return (
        f"🍳 {r.get('nombre', '')}\n⏱ {r.get('tiempo_min', '')} min · {r.get('porciones', '')} porciones\n\n"
        + texto_ingredientes(r) + "\n\nPreparación:\n" + "\n".join(pasos) + "\n\nHecho con ChefIA 🍳💜"
    )


def agregar_a_compras(items):
    existentes = {norm(x) for x in ss.compras}
    for it in items:
        if norm(it) not in existentes and it.strip():
            ss.compras.append(it.strip())
            existentes.add(norm(it))


def tarjeta(r, pref, idx):
    nombre = str(r.get("nombre", "Receta"))
    emoji = html.escape(str(r.get("emoji", "🍲")))
    foto, credito = buscar_foto(r)
    capa_foto = f"url('{html.escape(foto)}')," if foto else ""
    tiempo = html.escape(str(r.get("tiempo_min", "?")))
    dificultad = html.escape(str(r.get("dificultad", "Media")))
    porciones = html.escape(str(r.get("porciones", ss.personas)))
    ings = "".join(f"<li>{html.escape(ing_texto(i))}</li>" for i in r.get("ingredientes", []))
    faltantes = [str(f) for f in r.get("faltantes", []) if str(f).strip()]
    clave = f"{pref}_{ss.gen_id}_{idx}"

    with st.container(border=True):
        st.markdown(
            f"""
<div class="foto" style="background-image:{capa_foto}linear-gradient(135deg,#c4b5fd,#fbcfe8);">
  <span class="emoji-badge">{emoji}</span>
</div>
<div class="credito-foto">{credito}</div>
<div class="receta-nombre">{html.escape(nombre)}</div>
<div class="receta-desc">{html.escape(str(r.get('descripcion', '')))}</div>
<span class="badge v">⏱ {tiempo} min</span><span class="badge">📊 {dificultad}</span><span class="badge v">🍽 {porciones} porciones</span>
<div class="ing-titulo">Ingredientes</div>
<ul class="ing-lista">{ings}</ul>
""",
            unsafe_allow_html=True,
        )
        if faltantes:
            st.markdown(
                f"<div class='faltan'>🛒 Te falta: {html.escape(', '.join(faltantes))}</div>",
                unsafe_allow_html=True,
            )

        guardada = nombre in ss.fav
        b1, b2 = st.columns(2)
        if b1.button("❤️ Guardada" if guardada else "🤍 Guardar receta", key=f"fav_{clave}", use_container_width=True):
            if guardada:
                ss.fav.pop(nombre, None)
            else:
                ss.fav[nombre] = r
            st.rerun()
        if b2.button("🛒 A la lista", key=f"cmp_{clave}", use_container_width=True, disabled=not faltantes):
            agregar_a_compras(faltantes)
            st.toast("Agregado a tu lista de compras 🛒")

        with st.expander("👩‍🍳 Ver preparación"):
            pasos = r.get("pasos", [])
            st.markdown("\n".join(f"{n}. {limpiar_paso(p)}" for n, p in enumerate(pasos, 1)))
            if r.get("higiene"):
                st.info(f"🧼 {r['higiene']}")

        p1, p2 = st.columns(2)
        with p1.popover("📋 Copiar ingredientes", use_container_width=True):
            st.caption("Usa el ícono de copiar de la esquina del recuadro.")
            st.code(texto_ingredientes(r), language=None)
        with p2.popover("🔗 Compartir", use_container_width=True):
            st.code(texto_compartir(r), language=None)
            st.link_button(
                "Enviar por WhatsApp",
                "https://wa.me/?text=" + urllib.parse.quote(texto_compartir(r)),
                use_container_width=True,
            )

        st.caption("⭐ Califica esta receta")
        estrellas = st.feedback("stars", key=f"star_{clave}")
        if estrellas is not None:
            st.caption(f"Tu calificación: {estrellas + 1}/5")


# ───────────────────────── Pestañas ─────────────────────────
tab1, tab2, tab3 = st.tabs([
    "🍳 Crear recetas",
    f"❤️ Favoritos ({len(ss.fav)})",
    f"🛒 Lista de compras ({len(ss.compras)})",
])

with tab1:
    # ---- 1. Ingredientes ----
    st.markdown("<div class='seccion'>🧺 ¿Qué ingredientes tienes en casa?</div>", unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([3, 1.4, 1.4, 1.8])
        c1.text_input("Buscar", key="buscar", placeholder="🔍 Buscar ingrediente...", label_visibility="collapsed")
        c2.button("✅ Seleccionar todos", on_click=cb_todos, use_container_width=True)
        c3.button("🧹 Limpiar selección", on_click=cb_limpiar, use_container_width=True)
        contador = c4.empty()

        categorias = list(CATEGORIAS.keys())
        q = norm(ss.get("buscar", ""))
        if q:
            mostrar = categorias  # buscando: se muestran las coincidencias de todas las categorías
            st.caption("🔍 Resultados de la búsqueda")
        else:
            cat_sel = st.segmented_control(
                "Categoría", categorias, default=categorias[0], key="cat_sel",
                label_visibility="collapsed",
            )
            mostrar = [cat_sel or categorias[0]]

        hubo_resultados = False
        for cat in mostrar:
            i = categorias.index(cat)
            opciones = [f"{e} {n}" for e, n in CATEGORIAS[cat] if not q or q in norm(n)]
            if not opciones:
                continue
            hubo_resultados = True
            if q:
                st.markdown(f"<div class='cat-title'>{cat}</div>", unsafe_allow_html=True)
            defecto = [o for o in opciones if o in ss.sel]
            elegidos = st.pills(
                cat, opciones, selection_mode="multi", default=defecto,
                key=f"pill_{i}_{ss.ver}_{q}", label_visibility="collapsed",
            )
            ss.sel = [x for x in ss.sel if x not in opciones] + list(elegidos or [])
        if not hubo_resultados:
            st.markdown("<div class='vacio'>No encontré ese ingrediente. Puedes añadirlo abajo en «Otros ingredientes».</div>",
                        unsafe_allow_html=True)

        otros = st.text_input("➕ Otros ingredientes (sepáralos con comas)", key="otros",
                              placeholder="Ej.: espinaca, tofu, aceitunas")
        personalizados = [x.strip() for x in otros.split(",") if x.strip()]

    nombres_sel = [LABEL2NAME[l] for l in ss.sel if l in LABEL2NAME] + personalizados
    total = len(nombres_sel)
    contador.markdown(
        f"<div class='contador'>🧺 <b>{total}</b> ingrediente{'s' if total != 1 else ''} "
        f"seleccionado{'s' if total != 1 else ''}</div>",
        unsafe_allow_html=True,
    )
    if total == 0:
        st.markdown(
            "<div class='vacio'>👆 Aún no elegiste ningún ingrediente. Toca los que tengas en casa para empezar.</div>",
            unsafe_allow_html=True,
        )

    # ---- 2. Preferencias ----
    st.markdown("<div class='seccion'>🎛️ Personaliza tus recetas</div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("<div class='cat-title'>Tipo de comida</div>", unsafe_allow_html=True)
        tipo_sel = st.segmented_control("Tipo de comida", TIPOS, default="🍲 Almuerzo", key="tipo",
                                        label_visibility="collapsed")
        tipo = sin_emoji(tipo_sel or "🍲 Almuerzo")

        k1, k2 = st.columns([3, 2])
        with k1:
            st.markdown("<div class='cat-title'>Tiempo de preparación</div>", unsafe_allow_html=True)
            tiempo = st.segmented_control("Tiempo", [15, 30, 45, 60], default=30, key="tiempo",
                                          format_func=lambda m: f"⏱ {m} min", label_visibility="collapsed") or 30
        with k2:
            st.markdown("<div class='cat-title'>Cantidad de personas</div>", unsafe_allow_html=True)
            m1, m2, m3 = st.columns([1, 1.4, 1])
            m1.button("➖", key="menos", on_click=cb_personas, args=(-1,), use_container_width=True)
            m2.markdown(f"<div class='personas-num'>👥 {ss.personas}</div>", unsafe_allow_html=True)
            m3.button("➕", key="mas", on_click=cb_personas, args=(1,), use_container_width=True)

        st.markdown("<div class='cat-title'>Preferencias alimenticias</div>", unsafe_allow_html=True)
        dietas_sel = st.pills("Preferencias", DIETAS, selection_mode="multi", key="dietas",
                              label_visibility="collapsed")
        dietas = [sin_emoji(d) for d in (dietas_sel or [])]

    # ---- 3. Evitar ----
    with st.expander("🚫 Ingredientes que quiero evitar"):
        cols = st.columns(4)
        marcados = []
        for n, ing in enumerate(EVITAR_COMUNES):
            if cols[n % 4].checkbox(ing, key=f"ev_{ing}"):
                marcados.append(ing)
        extra = st.text_input("Otros ingredientes a evitar (separados por comas)", key="evitar_extra")
        evitar_lista = marcados + [x.strip() for x in extra.split(",") if x.strip()]
        evitar = ", ".join(evitar_lista)
        if evitar_lista:
            st.caption(f"Evitaré: {evitar}")

    # ---- 4. Botón principal ----
    st.write("")
    generar_click = st.button("✨ Generar mis recetas", type="primary", use_container_width=True, key="gen")

    if generar_click or ss.pop("regen", False):
        if total == 0:
            st.warning("🧺 Selecciona al menos un ingrediente para poder generar recetas.")
        else:
            ejecutar_generacion(
                ", ".join(nombres_sel), tipo, tiempo, ss.personas, evitar, dietas,
                otras=not generar_click,
            )

    # ---- 5. Resultados ----
    if ss.recetas:
        st.markdown("<div class='seccion'>🍽️ Tus recetas</div>", unsafe_allow_html=True)
        cols = st.columns(min(3, len(ss.recetas)))
        for idx, r in enumerate(ss.recetas):
            with cols[idx % len(cols)]:
                tarjeta(r, "res", idx)
        st.write("")
        st.button("🔄 Generar otras recetas", on_click=cb_regen, use_container_width=True, key="otras")
        if ss.modelo_ok:
            st.caption(f"Modelo usado: {ss.modelo_ok}")
    elif ss.texto_crudo:
        st.markdown("<div class='seccion'>🍽️ Tus recetas</div>", unsafe_allow_html=True)
        st.markdown(ss.texto_crudo)
        st.button("🔄 Generar otras recetas", on_click=cb_regen, use_container_width=True, key="otras_txt")

with tab2:
    if not ss.fav:
        st.markdown("<div class='vacio'>Aún no guardaste recetas. Toca «🤍 Guardar receta» en una tarjeta.</div>",
                    unsafe_allow_html=True)
    else:
        favs = list(ss.fav.values())
        cols = st.columns(min(3, len(favs)))
        for idx, r in enumerate(favs):
            with cols[idx % len(cols)]:
                tarjeta(r, "fav", idx)

with tab3:
    if not ss.compras:
        st.markdown("<div class='vacio'>Tu lista está vacía. Usa «🛒 A la lista» en una receta para añadir lo que te falta.</div>",
                    unsafe_allow_html=True)
    else:
        st.markdown("<div class='seccion'>🛒 Lo que te falta comprar</div>", unsafe_allow_html=True)
        with st.container(border=True):
            for n, item in enumerate(ss.compras):
                st.checkbox(item, key=f"compra_{n}_{norm(item)}")
        d1, d2 = st.columns(2)
        d1.download_button("⬇️ Descargar lista", "\n".join(f"- {x}" for x in ss.compras),
                           file_name="lista_de_compras.txt", use_container_width=True)
        if d2.button("🗑️ Vaciar lista", use_container_width=True):
            ss.compras = []
            st.rerun()

st.markdown(
    "<div class='pie'>Las recetas las genera una IA y pueden tener errores. Revisa cantidades, "
    "frescura de los alimentos e higiene antes de cocinar. 🧼</div>",
    unsafe_allow_html=True,
)