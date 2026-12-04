<div align="center">

# 🍽️ A Nossa Restaurante

**Delivery e cardápio digital com sabor caseiro, feito para ser simples de pedir e fácil de administrar.**

![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?logo=vite&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Render](https://img.shields.io/badge/Deploy-Render-46E3B7?logo=render&logoColor=white)

Projeto desenvolvido no **Instituto Federal de São Paulo, Campus Bragança Paulista (IFSP)**.

</div>

---

## 📑 Sumário

1. [Sobre o projeto](#-sobre-o-projeto)
2. [Funcionalidades](#-funcionalidades)
3. [Tecnologias](#-tecnologias)
4. [Como funciona](#-como-funciona)
5. [Estrutura de pastas](#-estrutura-de-pastas)
6. [Executar localmente](#-executar-localmente)
7. [Variáveis de ambiente](#-variáveis-de-ambiente)
8. [Publicar no Render](#-publicar-no-render)
9. [Documentação da API](#-documentação-da-api)
10. [Segurança](#-segurança)
11. [Solução de problemas](#-solução-de-problemas)
12. [Equipe](#-equipe)

---

## 📖 Sobre o projeto

**A Nossa Restaurante** é uma aplicação web de delivery. O cliente cria uma conta, escolhe os pratos no cardápio digital (ou monta a própria marmita), fecha o pedido e o envia pelo **WhatsApp** do restaurante. O administrador gerencia o cardápio por um painel próprio.

O frontend em **React (Vite)** é compilado para arquivos estáticos e entregue pelo próprio **Flask**. Assim, site e API ficam no mesmo serviço e no mesmo domínio, sem CORS e com uma única publicação no Render.

---

## ✨ Funcionalidades

### Para o cliente
- 🔐 **Cadastro e login** com sessão segura (token com validade de 12 horas)
- 📋 **Cardápio digital** dividido em *Promoção do dia*, *Cardápio normal*, *Bebidas* e *Sobremesas*
- 🔎 **Filtros** por *Mais vendido*, *Vegetariano*, *Vegano* e *Sem glúten*
- 🏷️ **Selos informativos** em cada prato (carne bovina, frango, suína, peixe, glúten, lactose, ovo, picante etc.)
- ✨ **Monte o seu prato**: escolha arroz, feijão, proteína, guarnição, salada e extras, com o preço calculado na hora
- 🛒 **Carrinho** com ajuste de quantidades e total em tempo real
- 📍 **Checkout** com nome, endereço, forma de pagamento (PIX, cartão na entrega ou dinheiro) e observações
- 💬 **Envio do pedido pelo WhatsApp**
- 🔁 **Pedidos recentes**, para repetir os favoritos com um clique
- 🌙 **Tema claro/escuro** e modo de **alto contraste**
- 📱 Layout responsivo, pensado primeiro para celular

### Para o administrador
- ➕ Cadastrar, ✏️ editar e 🗑️ excluir produtos
- 🖼️ Imagem por **URL** ou **upload de arquivo**
- 🏷️ Definir os selos de cada prato
- 👁️ Ativar ou desativar a disponibilidade de um produto
- 📊 Ver as vendas por produto (usadas para marcar o *Mais vendido*)
- 🧾 Consultar os pedidos de todos os clientes

---

## 🛠️ Tecnologias

| Camada | Tecnologia | Para que serve |
|---|---|---|
| Interface | **React 19** | Estrutura do aplicativo e comunicação com a API |
| Build | **Vite 6** | Desenvolvimento e compilação do frontend |
| Servidor | **Python + Flask 3.1** | API REST e entrega dos arquivos do site |
| Banco de dados | **SQLite** | Usuários, produtos, pedidos e itens |
| Sessão | **itsdangerous** | Tokens assinados com expiração |
| Senhas | **Werkzeug** | Hash seguro das senhas |
| Produção | **Gunicorn** | Servidor WSGI usado no Render |
| Hospedagem | **Render** | Build e publicação |

---

## 🧭 Como funciona

```
 Navegador (React + scripts da interface)
        │
        │  fetch('/api/...')  +  Authorization: Bearer <token>
        ▼
 ┌─────────────────────────────────────────┐
 │  Flask (app.py)                         │
 │   ├─ serve o site compilado (dist/)     │
 │   ├─ valida login, preços e permissões  │
 │   └─ lê e grava no SQLite               │
 └─────────────────────────────────────────┘
        │
        ▼
   anossa.db  (usuarios · produtos · pedidos · itens_pedido)
```

- O `App.jsx` verifica se a API está no ar (`GET /api/saude`) e disponibiliza a camada de comunicação `frontend/src/api.js`.
- A interface chama essa camada para todas as requisições, e o token fica salvo no navegador.
- O servidor **recalcula os valores** de cada pedido. O preço enviado pelo navegador nunca é aceito sem conferência.

---

## 📂 Estrutura de pastas

```
anossarestaurante_python/
├── app.py                  # API Flask + entrega do frontend compilado
├── produtos_seed.json      # Cardápio inicial (carregado na 1ª execução)
├── requirements.txt        # Dependências Python
├── render.yaml             # Configuração de deploy (Blueprint)
├── runtime.txt             # Versão do Python
├── Procfile                # Comando de inicialização
└── frontend/
    ├── index.html          # Página base do Vite
    ├── package.json        # Dependências do frontend
    ├── vite.config.js      # Configuração do Vite (proxy /api em desenvolvimento)
    ├── public/
    │   ├── ifsp-logo.webp  # Logo do rodapé
    │   └── legacy/
    │       ├── cardapios.js  # Cardápio do dia e opções do "Monte o seu prato"
    │       └── script.js     # Lógica da interface (carrinho, filtros, admin)
    └── src/
        ├── main.jsx          # Ponto de entrada do React
        ├── App.jsx           # Componente raiz e carregamento dos scripts
        ├── api.js            # Camada de comunicação com a API Flask
        ├── legacyMarkup.js   # Marcação HTML da interface
        └── estilos.css       # Estilos do site
```

---

## 💻 Executar localmente

**Pré-requisitos:** Python 3.12+ e Node.js 18+.

### 1. Backend

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Frontend

```bash
cd frontend
npm install
npm run build
cd ..
```

### 3. Iniciar

```bash
python app.py
```

Acesse **http://localhost:5000**.

> 💡 **Desenvolvimento com atualização automática:** em um terminal rode `python app.py` e, em outro, `npm run dev` dentro de `frontend`. O Vite já encaminha `/api` para o Flask.

### Primeiro acesso
O administrador é criado automaticamente:

| Usuário | Senha |
|---|---|
| `admin` | valor de `ADMIN_SENHA` (padrão local: `12345`) |

⚠️ Em produção, **sempre** defina uma `ADMIN_SENHA` forte.

---

## 🔧 Variáveis de ambiente

| Variável | Obrigatória | Descrição |
|---|:---:|---|
| `ANOSSA_SEGREDO` | ✅ | Segredo que assina os tokens de login. Use um texto longo e aleatório. |
| `ADMIN_SENHA` | ✅ | Senha inicial do administrador. |
| `DATABASE_PATH` | ➖ | Caminho do arquivo SQLite. Padrão: `anossa.db` na pasta do projeto. |
| `PYTHON_VERSION` | ➖ | Versão do Python no Render (`3.12.8`). |
| `PORT` | ➖ | Porta do servidor. O Render define sozinho. |

> A senha do admin só é gravada quando o banco é criado. Alterar `ADMIN_SENHA` depois **não** muda a senha de um banco que já existe.

---

## 🚀 Publicar no Render

### Antes de começar
Suba o projeto para o GitHub **sem** `node_modules`, `dist` e arquivos `.db` (o `.gitignore` já cuida disso).

### Passo a passo (Web Service)

1. No [Render](https://render.com), clique em **New → Web Service** e conecte o repositório.
2. Preencha:

| Campo | Valor |
|---|---|
| **Root Directory** | Deixe vazio se `app.py` está na raiz do repositório. Se está dentro de uma pasta, informe o nome dela (ex.: `anossarestaurante_python`). |
| **Runtime** | Python 3 |
| **Build Command** | `pip install -r requirements.txt && npm install --prefix frontend && npm run build --prefix frontend` |
| **Start Command** | `gunicorn app:app` |
| **Health Check Path** | `/api/saude` |

3. Em **Environment**, adicione `ANOSSA_SEGREDO`, `ADMIN_SENHA` e `PYTHON_VERSION=3.12.8`.
4. Clique em **Create Web Service** e aguarde o deploy.
5. Teste `https://SEU-SERVICO.onrender.com/api/saude`. A resposta esperada é `{"status":"ok", ...}`.

### Alternativa: Blueprint
Se o `render.yaml` estiver na **raiz** do repositório, use **New → Blueprint**. O Render lê o arquivo, gera o `ANOSSA_SEGREDO` automaticamente e pergunta apenas a `ADMIN_SENHA`.

### ⚠️ Persistência dos dados
No plano gratuito do Render o disco é **efêmero**: a cada deploy ou reinício, o banco é recriado do zero (usuários e pedidos se perdem; o cardápio inicial volta). Para manter os dados:

1. Use um plano com **Disk**.
2. Monte o disco em `/var/data`.
3. Defina `DATABASE_PATH=/var/data/anossa.db`.

Além disso, no plano gratuito o serviço "dorme" após cerca de 15 minutos sem acessos, e o primeiro acesso seguinte pode levar de 30 a 60 segundos.

---

## 📡 Documentação da API

Todas as rotas ficam em `/api`. Rotas protegidas exigem o cabeçalho `Authorization: Bearer <token>`.

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| `GET` | `/api/saude` | Público | Verifica se a API está no ar |
| `POST` | `/api/auth/registrar` | Público | Cria uma conta de cliente |
| `POST` | `/api/auth/login` | Público | Autentica e devolve o token |
| `GET` | `/api/auth/eu` | Logado | Dados da sessão atual |
| `GET` | `/api/produtos` | Logado | Lista o cardápio (clientes veem só os disponíveis) |
| `POST` | `/api/produtos` | Admin | Cadastra um produto |
| `PUT` | `/api/produtos/<id>` | Admin | Edita um produto |
| `DELETE` | `/api/produtos/<id>` | Admin | Remove um produto |
| `GET` | `/api/pedidos` | Logado | Lista os pedidos (cliente: os seus; admin: todos) |
| `POST` | `/api/pedidos` | Logado | Cria um pedido |

### Exemplos

**Login**
```http
POST /api/auth/login
Content-Type: application/json

{ "usuario": "maria.silva", "senha": "minhasenha" }
```
```json
{
  "token": "…",
  "usuario": { "usuario": "maria.silva", "nome": "Maria Silva", "papel": "cliente" }
}
```

**Criar pedido**
```http
POST /api/pedidos
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Maria Silva",
  "address": "Rua das Flores, 123, Centro",
  "payment": "PIX",
  "obs": "Deixar na portaria",
  "items": [ { "id": 3, "quantity": 2 } ]
}
```

---

## 🔒 Segurança

- **Senhas** armazenadas com hash (nunca em texto puro).
- **Tokens assinados** com `ANOSSA_SEGREDO` e validade de 12 horas.
- **Permissões no servidor:** o papel (cliente ou admin) vem do banco de dados, nunca do navegador.
- **Preços conferidos no servidor:** itens do cardápio usam o valor cadastrado, e a marmita personalizada só aceita combinações de preço válidas.
- **Validação de entrada:** limites de tamanho, quantidades de 1 a 99 e no máximo 50 itens por pedido.
- **Imagens validadas:** só URLs `http(s)` ou imagens em base64 (png, jpg, webp, gif), com limite de tamanho.
- **Corpo das requisições** limitado a 6 MB.

---

## 🩺 Solução de problemas

<details>
<summary><b>Build failed: <code>Could not open requirements file: 'requirements.txt'</code></b></summary>

O Render não encontrou o arquivo na pasta onde roda o build. Confira o **Root Directory**: deixe vazio se os arquivos estão na raiz do repositório, ou informe o nome da pasta que contém `requirements.txt` e `app.py`.
</details>

<details>
<summary><b>Build failed no <code>vite build</code> com <code>SyntaxError: Unexpected identifier</code></b></summary>

O HTML da interface fica dentro de uma string JavaScript em `frontend/src/legacyMarkup.js`, entre aspas duplas. Qualquer `"` dentro dela precisa ser escrito como `\"`. Se você colar um bloco de HTML novo (por exemplo, um rodapé) sem escapar as aspas, o build quebra.
</details>

<details>
<summary><b>A página abre, mas aparece "Não foi possível conectar à aplicação"</b></summary>

A interface não conseguiu falar com a API. Teste `/api/saude` no navegador e veja a aba **Logs** do Render para identificar o erro do servidor.
</details>

<details>
<summary><b>Meus usuários e pedidos sumiram depois de um deploy</b></summary>

É o comportamento do disco efêmero do plano gratuito. Veja a seção [Persistência dos dados](#️-persistência-dos-dados).
</details>

<details>
<summary><b>Mudei a <code>ADMIN_SENHA</code> e a senha antiga continua valendo</b></summary>

A senha só é gravada quando o banco é criado. Para aplicar uma nova, apague o banco (ou o disco persistente) e reinicie o serviço.
</details>

---

## 👥 Equipe

Desenvolvido por estudantes do **IFSP, Campus Bragança Paulista**:

| Nome | GitHub |
|---|---|
| Samuel Duarte | [@samuelvdrte](https://github.com/samuelvdrte) |
| Davi Duarte | [@davivduarte](https://github.com/davivduarte) |
| João Vitor Serra | [@jserra-hub](https://github.com/jserra-hub) |

---

<div align="center">

Feito com ❤️ e muito café ☕ em Bragança Paulista

</div>
