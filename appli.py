from flask import Flask, render_template_string, request, session, jsonify
import random

app = Flask(__name__)
app.secret_key = "change-moi-par-une-cle-secrete"

PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Interface de Jeux</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, sans-serif; background:#12141c; color:#eee; }
  header { padding:20px; text-align:center; background:#1c1f2b; }
  header h1 { margin:0; }
  nav { display:flex; justify-content:center; gap:10px; padding:15px; flex-wrap:wrap; }
  nav button { padding:10px 20px; border:0; border-radius:8px; cursor:pointer;
               background:#2d3248; color:#eee; font-size:16px; }
  nav button.actif, nav button:hover { background:#6c5ce7; }
  main { max-width:520px; margin:20px auto; padding:0 15px; }
  .jeu { display:none; background:#1c1f2b; padding:25px; border-radius:12px; text-align:center; }
  .jeu.visible { display:block; }
  input { padding:10px; font-size:16px; border-radius:8px; border:0; width:120px; text-align:center; }
  .btn { padding:10px 18px; border:0; border-radius:8px; background:#6c5ce7;
         color:white; font-size:16px; cursor:pointer; margin:5px; }
  .btn:hover { background:#8577f0; }
  .msg { margin-top:15px; min-height:28px; font-size:18px; }
  .gros { font-size:42px; margin:10px 0; }
  #cible { width:150px; height:150px; border-radius:50%; border:0; font-size:20px;
           background:#e17055; color:white; cursor:pointer; }
</style>
</head>
<body>
<header><h1>🎮 Interface de Jeux</h1></header>
<nav>
  <button class="actif" onclick="afficher('nombre', this)">🔢 Devine le nombre</button>
  <button onclick="afficher('pfc', this)">✊ Pierre-Feuille-Ciseaux</button>
  <button onclick="afficher('clicker', this)">⚡ Clicker</button>
</nav>
<main>

  <section id="nombre" class="jeu visible">
    <h2>Devine le nombre (1 à 100)</h2>
    <input type="number" id="valeur" min="1" max="100">
    <button class="btn" onclick="essayer()">Valider</button>
    <button class="btn" onclick="nouveauNombre()">Rejouer</button>
    <div class="msg" id="msgNombre">Saisis un nombre.</div>
    <div>Essais : <span id="essais">0</span></div>
  </section>

  <section id="pfc" class="jeu">
    <h2>Pierre – Feuille – Ciseaux</h2>
    <button class="btn" onclick="jouerPfc('pierre')">✊ Pierre</button>
    <button class="btn" onclick="jouerPfc('feuille')">✋ Feuille</button>
    <button class="btn" onclick="jouerPfc('ciseaux')">✌️ Ciseaux</button>
    <div class="gros" id="duel"></div>
    <div class="msg" id="msgPfc">Fais ton choix.</div>
    <div>Toi : <span id="sj">0</span> – Ordi : <span id="so">0</span></div>
  </section>

  <section id="clicker" class="jeu">
    <h2>Clicker (10 secondes)</h2>
    <div class="gros" id="score">0</div>
    <button id="cible" onclick="cliquer()">CLIQUE !</button>
    <div class="msg" id="msgClicker">Clique pour commencer.</div>
    <div>Temps : <span id="temps">10</span> s</div>
  </section>

</main>

<script>
function afficher(id, bouton) {
  document.querySelectorAll('.jeu').forEach(j => j.classList.remove('visible'));
  document.querySelectorAll('nav button').forEach(b => b.classList.remove('actif'));
  document.getElementById(id).classList.add('visible');
  bouton.classList.add('actif');
}

/* ---- Devine le nombre ---- */
async function nouveauNombre() {
  await fetch('/api/nombre/nouveau', {method:'POST'});
  document.getElementById('msgNombre').textContent = 'Nouvelle partie ! Saisis un nombre.';
  document.getElementById('essais').textContent = 0;
  document.getElementById('valeur').value = '';
}
async function essayer() {
  const v = document.getElementById('valeur').value;
  if (!v) return;
  const r = await fetch('/api/nombre/essai', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({valeur: parseInt(v)})
  });
  const d = await r.json();
  document.getElementById('msgNombre').textContent = d.message;
  document.getElementById('essais').textContent = d.essais;
}

/* ---- Pierre Feuille Ciseaux ---- */
let sj = 0, so = 0;
const emoji = {pierre:'✊', feuille:'✋', ciseaux:'✌️'};
async function jouerPfc(choix) {
  const r = await fetch('/api/pfc', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({choix})
  });
  const d = await r.json();
  document.getElementById('duel').textContent = emoji[choix] + '  VS  ' + emoji[d.ordi];
  document.getElementById('msgPfc').textContent = d.resultat;
  if (d.gagnant === 'joueur') sj++;
  if (d.gagnant === 'ordi') so++;
  document.getElementById('sj').textContent = sj;
  document.getElementById('so').textContent = so;
}

/* ---- Clicker ---- */
let score = 0, temps = 10, minuteur = null;
function cliquer() {
  if (temps <= 0) { score = 0; temps = 10; }
  if (!minuteur) {
    score = 0; temps = 10;
    document.getElementById('msgClicker').textContent = 'Go !';
    minuteur = setInterval(() => {
      temps--;
      document.getElementById('temps').textContent = temps;
      if (temps <= 0) {
        clearInterval(minuteur); minuteur = null;
        document.getElementById('msgClicker').textContent =
          'Terminé ! Score final : ' + score + '. Reclique pour rejouer.';
      }
    }, 1000);
  }
  score++;
  document.getElementById('score').textContent = score;
}
</script>
</body>
</html>
"""

@app.route("/")
def accueil():
    return render_template_string(PAGE)

@app.route("/api/nombre/nouveau", methods=["POST"])
def nombre_nouveau():
    session["secret"] = random.randint(1, 100)
    session["essais"] = 0
    return jsonify(ok=True)

@app.route("/api/nombre/essai", methods=["POST"])
def nombre_essai():
    if "secret" not in session:
        session["secret"] = random.randint(1, 100)
        session["essais"] = 0
    valeur = request.get_json().get("valeur")
    session["essais"] += 1
    secret = session["secret"]
    if valeur < secret:
        msg = "📈 Plus grand !"
    elif valeur > secret:
        msg = "📉 Plus petit !"
    else:
        msg = f"🎉 Bravo ! Trouvé en {session['essais']} essais."
        session.pop("secret")
    return jsonify(message=msg, essais=session.get("essais", 0))

@app.route("/api/pfc", methods=["POST"])
def pfc():
    choix = request.get_json().get("choix")
    options = ["pierre", "feuille", "ciseaux"]
    ordi = random.choice(options)
    bat = {"pierre": "ciseaux", "feuille": "pierre", "ciseaux": "feuille"}
    if choix == ordi:
        resultat, gagnant = "Égalité !", "aucun"
    elif bat[choix] == ordi:
        resultat, gagnant = "Tu gagnes ! 🎉", "joueur"
    else:
        resultat, gagnant = "L'ordi gagne 😅", "ordi"
    return jsonify(ordi=ordi, resultat=resultat, gagnant=gagnant)

if __name__ == "__main__":
    app.run(debug=True)
