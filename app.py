from flask import Flask, request, jsonify
import requests
import json
import os
import urllib.parse

app = Flask(__name__)

# La clave se leerá de una variable de entorno (segura)
API_KEY = os.getenv("GROQ_API_KEY")
URL = "https://api.groq.com/openai/v1/chat/completions"
ARCHIVO_MEMORIA = "memoria_nueva.json"

NOMBRE_IA = "Nexus IA"
NOMBRE_USUARIO = "Franz"
PERSONALIDAD = "Eres Nexus IA, creada por Franz. El usuario se llama Franz. Eres amigable, directo y experto en IA. Responde siempre en español, de forma clara y resumida (máximo 4 o 5 líneas). No uses tablas ni formato Markdown. Si te preguntan quién te creó, di que fuiste creada por Franz."

MODELO = "openai/gpt-oss-20b"

if os.path.exists(ARCHIVO_MEMORIA):
    with open(ARCHIVO_MEMORIA, "r", encoding="utf-8") as f:
        historial = json.load(f)
else:
    historial = [{"role": "system", "content": PERSONALIDAD}]

HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Nexus IA</title>
<style>
  body { font-family: Arial; background: #000000; color: white; margin: 0; padding: 0; display: flex; flex-direction: column; height: 100vh; width: 100%; overflow-x: hidden; }
  header { background: #000000; padding: 10px; text-align: center; font-size: 16px; font-weight: bold; border-bottom: 1px solid #222; }
  #chat { flex: 1; overflow-y: auto; padding: 10px; display: flex; flex-direction: column; gap: 10px; }
  .msg { max-width: 85%; padding: 10px 14px; border-radius: 18px; line-height: 1.35; word-wrap: break-word; font-size: 14px; }
  .user { align-self: flex-end; background: #2a2a2a; border-bottom-right-radius: 6px; }
  .ia { align-self: flex-start; background: #1c1c1c; border-bottom-left-radius: 6px; }
  .ia img { max-width: 100%; border-radius: 12px; margin-top: 8px; display: block; }
  #caja-input { margin: 6px 10px 10px 10px; background: #121212; border: 1px solid #333; border-radius: 26px; padding: 8px 10px 6px 10px; display: flex; flex-direction: column; gap: 6px; }
  #input { width: 100%; box-sizing: border-box; padding: 6px 4px; border: none; outline: none; font-size: 15px; background: transparent; color: white; }
  #fila-botones { display: flex; align-items: center; justify-content: space-between; }
  .icon-btn { width: 36px; height: 36px; border-radius: 50%; background: #1e1e1e; border: 1px solid #333; display: flex; align-items: center; justify-content: center; cursor: pointer; color: white; font-size: 18px; flex-shrink: 0; }
  #foto { display: none; }
  .plus-icon { position: relative; width: 16px; height: 16px; }
  .plus-icon::before, .plus-icon::after { content: ''; position: absolute; background: white; border-radius: 2px; }
  .plus-icon::before { width: 16px; height: 2px; top: 7px; left: 0; }
  .plus-icon::after { width: 2px; height: 16px; left: 7px; top: 0; }
  .wave-icon { display: flex; align-items: center; gap: 2px; }
  .wave-icon span { display: block; width: 2px; background: white; border-radius: 2px; }
  .wave-icon span:nth-child(1) { height: 7px; }
  .wave-icon span:nth-child(2) { height: 14px; }
  .wave-icon span:nth-child(3) { height: 9px; }
  #btn-enviar { width: 36px; height: 36px; border-radius: 50%; background: #2a2a2a; border: none; display: flex; align-items: center; justify-content: center; cursor: pointer; flex-shrink: 0; }
  .arrow-up { width: 0; height: 0; border-left: 7px solid transparent; border-right: 7px solid transparent; border-bottom: 11px solid white; border-radius: 2px; }
</style>
</head>
<body>
  <header>Nexus IA</header>
  <div id="chat"></div>
  <div id="caja-input">
    <input id="input" placeholder="Escribe un mensaje..." autocomplete="off">
    <div id="fila-botones">
      <input type="file" id="foto" accept="image/*">
      <label for="foto" class="icon-btn"><div class="plus-icon"></div></label>
      <button class="icon-btn" onclick="hablarUltimo()" style="border:none;"><div class="wave-icon"><span></span><span></span><span></span></div></button>
      <button id="btn-enviar" onclick="enviar()"><div class="arrow-up"></div></button>
    </div>
  </div>

<script>
const chat = document.getElementById("chat");
const input = document.getElementById("input");
const fotoInput = document.getElementById("foto");
let imagenBase64 = null;
let ultimoTextoIA = "";

fotoInput.addEventListener("change", function() {
  const file = this.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(e) {
    imagenBase64 = e.target.result;
    agregarMensaje("📷 Imagen enviada", "user");
  };
  reader.readAsDataURL(file);
});

function agregarMensaje(texto, clase) {
  const div = document.createElement("div");
  div.className = "msg " + clase;
  div.innerText = texto;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

function agregarImagen(url) {
  const div = document.createElement("div");
  div.className = "msg ia";
  const img = document.createElement("img");
  img.src = url;
  div.appendChild(img);
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

function hablarUltimo() {
  if (!ultimoTextoIA) return;
  const utterance = new SpeechSynthesisUtterance(ultimoTextoIA);
  utterance.lang = "es-ES";
  speechSynthesis.speak(utterance);
}

async function enviar() {
  const pregunta = input.value.trim();
  if (!pregunta && !imagenBase64) return;
  if (pregunta) agregarMensaje(pregunta, "user");
  input.value = "";
  const imgParaEnviar = imagenBase64;
  imagenBase64 = null;
  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({pregunta: pregunta, imagen: imgParaEnviar})
    });
    const data = await res.json();
    if (data.imagen) {
      agregarMensaje(data.respuesta, "ia");
      agregarImagen(data.imagen);
      ultimoTextoIA = data.respuesta;
    } else {
      agregarMensaje(data.respuesta, "ia");
      ultimoTextoIA = data.respuesta;
    }
  } catch (e) {
    agregarMensaje("Error de conexión", "ia");
  }
}

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter") enviar();
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return HTML

@app.route("/chat", methods=["POST"])
def chat():
    global historial
    datos = request.json
    pregunta = datos.get("pregunta", "")
    imagen = datos.get("imagen", None)

    if pregunta.lower().startswith(("dibuja", "crea una imagen", "genera una imagen", "haz una imagen")):
        prompt = pregunta
        for palabra in ["dibuja", "crea una imagen de", "genera una imagen de", "haz una imagen de", "una imagen de"]:
            prompt = prompt.lower().replace(palabra, "")
        prompt = prompt.strip()
        url_imagen = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
        return jsonify({"respuesta": f"Aquí tienes tu imagen de: {prompt}", "imagen": url_imagen})

    contenido = []
    if pregunta:
        contenido.append({"type": "text", "text": pregunta})
    if imagen:
        contenido.append({"type": "image_url", "image_url": {"url": imagen}})

    historial.append({"role": "user", "content": contenido})

    try:
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "model": MODELO,
            "messages": historial,
            "tools": [{"type": "browser_search"}],
            "reasoning_effort": "low"
        }
        respuesta = requests.post(URL, headers=headers, json=data, timeout=60)
        respuesta.raise_for_status()
        datos_resp = respuesta.json()
        texto = datos_resp["choices"][0]["message"]["content"]
        texto = texto.replace("**", "")
        texto = texto.replace("###", "")
        texto = texto.replace("##", "")
        texto = texto.replace("#", "")
        texto = texto.replace("|", " ")
        texto = texto.replace("---", " ")
        texto = texto.replace("*", "")
        texto = texto.replace("`", "")
        historial.append({"role": "assistant", "content": texto})

        with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
            json.dump(historial, f, ensure_ascii=False, indent=2)

        return jsonify({"respuesta": texto})
    except Exception as e:
        return jsonify({"respuesta": f"Error: {e}"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), threaded=True)
