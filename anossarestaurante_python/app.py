import os, json, re, sqlite3, time
from datetime import datetime
from zoneinfo import ZoneInfo
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, g
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

ROOT = os.path.dirname(os.path.abspath(__file__))
FRONTEND = os.path.join(ROOT, "frontend", "dist")
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(ROOT, "anossa.db"))
app = Flask(__name__, static_folder=FRONTEND, static_url_path="")

app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024
app.config["SECRET_KEY"] = os.environ.get("ANOSSA_SEGREDO", "troque-este-segredo-em-producao")

CATEGORIAS = ["Promoção do dia", "Cardápio normal", "Bebidas", "Sobremesas"]
SELOS = ["carne-bovina","carne-frango","carne-suina","peixe","vegetariano","vegano","gluten","sem-gluten","lactose","ovo","picante"]

def conectar():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def fechar_db(exc):
    db = g.pop("db", None)
    if db is not None: db.close()

def inicializar():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS usuarios (
      usuario TEXT PRIMARY KEY, nome TEXT NOT NULL, papel TEXT NOT NULL,
      senha TEXT NOT NULL, criado_em TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS produtos (
      id INTEGER PRIMARY KEY, dados TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS pedidos (
      id INTEGER PRIMARY KEY, usuario TEXT NOT NULL, dados TEXT NOT NULL,
      FOREIGN KEY(usuario) REFERENCES usuarios(usuario)
    );
    CREATE TABLE IF NOT EXISTS itens_pedido (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      pedido_id INTEGER NOT NULL,
      produto_id INTEGER,
      nome TEXT NOT NULL,
      detalhes TEXT DEFAULT '',
      quantidade INTEGER NOT NULL CHECK (quantidade > 0),
      preco_unitario REAL NOT NULL CHECK (preco_unitario >= 0),
      personalizado INTEGER NOT NULL DEFAULT 0,
      FOREIGN KEY(pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
      FOREIGN KEY(produto_id) REFERENCES produtos(id) ON DELETE SET NULL
    );
    """)
    # Migração: pedidos antigos já armazenavam os itens em JSON.
    # Copia esses itens para a tabela relacional sem duplicá-los.
    antigos = db.execute("SELECT id, dados FROM pedidos").fetchall()
    for pedido_id, dados_json in antigos:
        if db.execute("SELECT 1 FROM itens_pedido WHERE pedido_id=? LIMIT 1", (pedido_id,)).fetchone():
            continue
        try:
            pedido_antigo = json.loads(dados_json)
            for item in pedido_antigo.get("items", []):
                pid = item.get("id")
                personalizado = bool(item.get("isCustom"))
                try:
                    pid = int(pid) if not personalizado else None
                except (TypeError, ValueError):
                    pid = None
                db.execute(
                    """INSERT INTO itens_pedido
                       (pedido_id, produto_id, nome, detalhes, quantidade, preco_unitario, personalizado)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (pedido_id, pid, str(item.get("name", "Produto"))[:120],
                     str(item.get("details", ""))[:500], int(item.get("quantity", 1)),
                     float(item.get("price", 0)), 1 if personalizado else 0)
                )
        except (ValueError, TypeError, AttributeError):
            continue
    if not db.execute("SELECT 1 FROM usuarios WHERE usuario='admin'").fetchone():
        db.execute("INSERT INTO usuarios VALUES (?,?,?,?,?)",
          ("admin","Administrador","admin",
           generate_password_hash(os.environ.get("ADMIN_SENHA","12345")),datetime.now().isoformat()))
    if db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
        with open(os.path.join(ROOT,"produtos_seed.json"),encoding="utf-8") as f: seed=json.load(f)
        db.executemany("INSERT INTO produtos(id,dados) VALUES (?,?)",
                       [(p["id"],json.dumps(p,ensure_ascii=False)) for p in seed])
    db.commit(); db.close()

def token_para(usuario):
    return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="anossa-login").dumps(usuario)

def usuario_atual():
    h=request.headers.get("Authorization","")
    if not h.startswith("Bearer "): return None
    try: nome=URLSafeTimedSerializer(app.config["SECRET_KEY"],salt="anossa-login").loads(h[7:],max_age=43200)
    except (BadSignature,SignatureExpired): return None
    row=conectar().execute("SELECT usuario,nome,papel FROM usuarios WHERE usuario=?",(nome,)).fetchone()
    return dict(row) if row else None

def exigir_login():
    u=usuario_atual()
    if not u: return None, (jsonify(error="Faça login para continuar."),401)
    return u,None

def resposta_erro(msg,status=400): return jsonify(error=msg),status
def corpo(): return request.get_json(silent=True) or {}
def produtos():
    return [json.loads(r["dados"]) for r in conectar().execute("SELECT dados FROM produtos ORDER BY id")]
def salvar_produtos(lista):
    db=conectar()
    db.execute("DELETE FROM produtos")
    db.executemany("INSERT INTO produtos(id,dados) VALUES (?,?)",[(p["id"],json.dumps(p,ensure_ascii=False)) for p in lista])
    db.commit()
def limpar_selos(lista):
    s=set(x for x in (lista if isinstance(lista,list) else []) if x in SELOS)
    carne=any(x in s for x in ["carne-bovina","carne-frango","carne-suina","peixe"])
    if carne: s.discard("vegetariano"); s.discard("vegano")
    if "vegano" in s: s.add("vegetariano")
    if "gluten" in s: s.discard("sem-gluten")
    return [x for x in SELOS if x in s]
def validar_produto(c, atual=None, parcial=False):
    p=dict(atual or {})
    campos={"name":(2,80),"description":(3,400)}
    for k,(mn,mx) in campos.items():
        if not parcial or k in c:
            v=c.get(k,"")
            if not isinstance(v,str) or not mn <= len(v.strip()) <= mx: raise ValueError(f"{k}: informe de {mn} a {mx} caracteres.")
            p[k]=v.strip()
    if not parcial or "price" in c:
        try: v=round(float(c.get("price")),2)
        except (TypeError,ValueError): raise ValueError("Preço inválido.")
        if not 0 < v <= 999.99: raise ValueError("Preço inválido.")
        p["price"]=v
    if not parcial or "category" in c:
        if c.get("category") not in CATEGORIAS: raise ValueError("Categoria inválida.")
        p["category"]=c["category"]
    if not parcial or "image" in c:
        img=c.get("image","")
        if not isinstance(img,str) or len(img)>4*1024*1024 or (img and not (re.match(r"^https?://\S+$",img,re.I) or re.match(r"^data:image/(png|jpe?g|webp|gif);base64,[A-Za-z0-9+/=]+$",img))):
            raise ValueError("Imagem inválida.")
        p["image"]=img
    if not parcial or "available" in c: p["available"]=c.get("available") is not False
    if not parcial or "selos" in c: p["selos"]=limpar_selos(c.get("selos"))
    return p

@app.get("/")
def index():
    return send_from_directory(FRONTEND, "index.html")

@app.get("/<path:caminho>")
def arquivos_frontend(caminho):
    # Arquivos gerados pelo Vite e scripts legados públicos.
    caminho_seguro = os.path.normpath(caminho).lstrip(os.sep)
    arquivo = os.path.join(FRONTEND, caminho_seguro)
    if os.path.isfile(arquivo):
        return send_from_directory(FRONTEND, caminho_seguro)
    # Rotas do React (SPA): qualquer caminho não-API abre o app.
    if not caminho.startswith("api/"):
        return send_from_directory(FRONTEND, "index.html")
    return resposta_erro("Rota não encontrada.", 404)
@app.get("/api/saude")
def saude(): return jsonify(status="ok",versao="2.0.0-python-flask")

@app.post("/api/auth/registrar")
def registrar():
    c=corpo(); nome=str(c.get("nome","")).strip(); user=str(c.get("usuario","")).strip().lower(); senha=c.get("senha","")
    if not 2<=len(nome)<=60: return resposta_erro("Informe seu nome (2 a 60 caracteres).")
    if not re.fullmatch(r"[a-z0-9_.-]{3,20}",user) or user=="admin": return resposta_erro("Nome de usuário inválido ou indisponível.")
    if not isinstance(senha,str) or not 6<=len(senha)<=72: return resposta_erro("A senha precisa ter de 6 a 72 caracteres.")
    db=conectar()
    if db.execute("SELECT 1 FROM usuarios WHERE usuario=?",(user,)).fetchone(): return resposta_erro("Este nome de usuário já está em uso.",409)
    db.execute("INSERT INTO usuarios VALUES (?,?,?,?,?)",(user,nome,"cliente",generate_password_hash(senha),datetime.now().isoformat())); db.commit()
    return jsonify(token=token_para(user),usuario={"usuario":user,"nome":nome,"papel":"cliente"}),201

@app.post("/api/auth/login")
def login():
    c=corpo(); user=str(c.get("usuario","")).strip().lower(); senha=c.get("senha","")
    row=conectar().execute("SELECT * FROM usuarios WHERE usuario=?",(user,)).fetchone()
    if not row or not check_password_hash(row["senha"],str(senha)): return resposta_erro("Usuário ou senha incorretos.",401)
    return jsonify(token=token_para(user),usuario={"usuario":row["usuario"],"nome":row["nome"],"papel":row["papel"]})

@app.get("/api/auth/eu")
def eu():
    u=usuario_atual()
    return (jsonify(usuario=u),200) if u else resposta_erro("Sessão expirada. Entre novamente.",401)

@app.get("/api/produtos")
def listar_produtos():
    u,err=exigir_login()
    if err:return err
    lista=produtos(); top={}
    for p in lista:
        if p.get("vendas",0)>0 and (p.get("category") not in top or p["vendas"]>top[p["category"]]["vendas"]): top[p["category"]]=p
    for p in lista: p["maisVendido"]=top.get(p.get("category")) is p
    if u["papel"]!="admin": lista=[{k:v for k,v in p.items() if k!="vendas"} for p in lista if p.get("available")]
    return jsonify(lista)

@app.post("/api/produtos")
def criar_produto():
    u,err=exigir_login()
    if err:return err
    if u["papel"]!="admin": return resposta_erro("Acesso restrito a administradores.",403)
    try: p=validar_produto(corpo())
    except ValueError as e:return resposta_erro(str(e))
    lista=produtos(); p.update(id=max([x["id"] for x in lista],default=0)+1,vendas=0); lista.append(p); salvar_produtos(lista)
    return jsonify(p),201

@app.route("/api/produtos/<int:pid>",methods=["PUT","DELETE"])
def alterar_produto(pid):
    u,err=exigir_login()
    if err:return err
    if u["papel"]!="admin": return resposta_erro("Acesso restrito a administradores.",403)
    lista=produtos(); p=next((x for x in lista if x["id"]==pid),None)
    if not p:return resposta_erro("Produto não encontrado.",404)
    if request.method=="DELETE":
        salvar_produtos([x for x in lista if x["id"]!=pid])
        return jsonify(success=True,message="Produto removido com sucesso.")
    try: novo=validar_produto(corpo(),p,True)
    except ValueError as e:return resposta_erro(str(e))
    novo["id"]=pid; lista=[novo if x["id"]==pid else x for x in lista]; salvar_produtos(lista)
    return jsonify(novo)

@app.route("/api/pedidos",methods=["GET","POST"])
def pedidos():
    u,err=exigir_login()
    if err:return err
    db=conectar()
    if request.method=="GET":
        rows=db.execute("SELECT id, dados FROM pedidos ORDER BY id DESC LIMIT 50").fetchall()
        lista=[]
        for r in rows:
            pedido=json.loads(r["dados"])
            itens_db=db.execute(
                """SELECT produto_id, nome, detalhes, quantidade, preco_unitario, personalizado
                   FROM itens_pedido WHERE pedido_id=? ORDER BY id""", (r["id"],)
            ).fetchall()
            if itens_db:
                pedido["items"]=[{
                    "id": item["produto_id"] if item["produto_id"] is not None else "",
                    "name": item["nome"], "details": item["detalhes"],
                    "price": item["preco_unitario"], "quantity": item["quantidade"],
                    "isCustom": bool(item["personalizado"])
                } for item in itens_db]
            lista.append(pedido)
        if u["papel"]!="admin":lista=[p for p in lista if p["usuario"]==u["usuario"]]
        return jsonify(lista)
    c=corpo(); itens=c.get("items")
    if not isinstance(itens,list) or not 1<=len(itens)<=50:return resposta_erro("Pedido sem itens.")
    nome=str(c.get("name","")).strip()[:80]; endereco=str(c.get("address","")).strip()[:200]; pagamento=str(c.get("payment","")).strip()[:80]
    if not nome or not endereco or not pagamento:return resposta_erro("Preencha nome, endereço e forma de pagamento.")
    catalogo=produtos(); total=0; finais=[]
    precos_custom={round(base+extra,2) for base in (27.90,60.00,70.00) for extra in (0,8,3,40)}
    for it in itens:
        try:q=int(it.get("quantity"))
        except (TypeError,ValueError):return resposta_erro("Quantidade inválida.")
        if q<1 or q>99:return resposta_erro("Quantidade inválida.")
        if it.get("isCustom"):
            try: price=round(float(it.get("price")),2)
            except (TypeError,ValueError):return resposta_erro("Preço personalizado inválido.")
            if price not in precos_custom:return resposta_erro("Preço do prato personalizado inválido.")
            total+=price*q
            finais.append({"id":str(it.get("id",""))[:40],"name":"Marmita Personalizada","details":str(it.get("details",""))[:500],"price":price,"quantity":q,"isCustom":True})
        else:
            p=next((x for x in catalogo if x["id"]==int(it.get("id",-1)) and x.get("available")),None)
            if not p:return resposta_erro("Item indisponível.")
            total+=p["price"]*q
            finais.append({"id":p["id"],"name":p["name"],"details":p["description"],"price":p["price"],"quantity":q,"isCustom":False})
            p["vendas"]=p.get("vendas",0)+q
    salvar_produtos(catalogo)
    pedido={"id":int(time.time()*1000),"date":datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y, %H:%M:%S"),
      "usuario":u["usuario"],"name":nome,"address":endereco,"payment":pagamento,"obs":str(c.get("obs",""))[:300],
      "total":round(total,2),"items":finais}
    db.execute("INSERT INTO pedidos(id,usuario,dados) VALUES (?,?,?)",
               (pedido["id"],u["usuario"],json.dumps(pedido,ensure_ascii=False)))
    for item in finais:
        produto_id = None if item.get("isCustom") else int(item["id"])
        db.execute(
            """INSERT INTO itens_pedido
               (pedido_id, produto_id, nome, detalhes, quantidade, preco_unitario, personalizado)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (pedido["id"], produto_id, item["name"], item.get("details", ""),
             item["quantity"], item["price"], 1 if item.get("isCustom") else 0)
        )
    db.commit()
    return jsonify(pedido),201

@app.errorhandler(413)
def grande(e): return resposta_erro("Requisição grande demais.",413)
@app.errorhandler(404)
def nao_encontrado(e):
    if request.path.startswith("/api/"): return resposta_erro("Rota não encontrada.",404)
    return e

inicializar()
if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)),debug=True)
