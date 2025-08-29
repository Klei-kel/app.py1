import csv
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
# Use uma chave secreta mais segura e, de preferência, de uma variável de ambiente
app.secret_key = os.urandom(24)

# --- CONFIGURAÇÃO ---
CSV_FILE = "triagem.csv"
VALID_USERS = ["Cleyton", "Fernanda", "Beatriz", "Caio", "William", "Marcus", "Dhowson"]
VALID_PASSWORD = "12345"
CSV_HEADER = [
    "Tipo", "Nome", "Idade", "Responsavel", "Queixa Principal",
    "Tempo de Sintomas", "Sintomas Graves", "Doencas Cronicas/Diagnosticadas",
    "Medicamentos", "Alergias"
]

# --- FUNÇÕES AUXILIARES ---
def inicializa_csv():
    """Garante que o arquivo CSV exista e tenha o cabeçalho correto."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADER)

def ler_registros():
    """Lê todos os registros do arquivo CSV e retorna como uma lista de dicionários."""
    registros = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                registros.append(row)
    return registros

def salvar_registro(dados):
    """Salva uma nova linha de dados no arquivo CSV."""
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER)
        # Se o arquivo estiver vazio (além do header), escreva o header
        if f.tell() == 0:
            writer.writeheader()
        writer.writerow(dados)

# --- ROTAS DA APLICAÇÃO ---
@app.route("/", methods=["GET", "POST"])
def login():
    """Página inicial de login."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")

        if username in VALID_USERS and password == VALID_PASSWORD:
            session["username"] = username
            flash(f"Login bem-sucedido, {username}!", "ok")
            return redirect(url_for("home"))
        else:
            flash("Usuário ou senha inválidos.", "danger")
    
    return render_template("login.html")

@app.route("/home")
def home():
    """Página principal após o login, exibe os registros."""
    if "username" not in session:
        return redirect(url_for("login"))
    
    registros = ler_registros()
    return render_template("home.html", registros=registros)

@app.route("/novo", methods=["POST"])
def novo_registro():
    """Recebe os dados do formulário e salva um novo registro."""
    if "username" not in session:
        return redirect(url_for("login"))
        
    dados = {header: request.form.get(header.lower().replace(" ", "_"), "") for header in CSV_HEADER}
    
    # Ajusta o nome dos campos do formulário para o header do CSV
    dados["Tipo"] = request.form.get("tipo")
    dados["Nome"] = request.form.get("nome")
    dados["Idade"] = request.form.get("idade")
    dados["Responsavel"] = request.form.get("responsavel", "")
    dados["Queixa Principal"] = request.form.get("queixa")
    dados["Tempo de Sintomas"] = request.form.get("tempo")
    dados["Sintomas Graves"] = request.form.get("sintomas")
    dados["Doencas Cronicas/Diagnosticadas"] = request.form.get("doencas")
    dados["Medicamentos"] = request.form.get("medicamentos")
    dados["Alergias"] = request.form.get("alergias")

    salvar_registro(dados)
    flash(f"✅ Registro de {dados['Tipo']} para '{dados['Nome']}' concluído!", "ok")
    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    """Remove o usuário da sessão e redireciona para o login."""
    session.pop("username", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    inicializa_csv()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)