# A Nossa Restaurante

Aplicação de delivery com frontend em React (Vite) e backend em Python/Flask. O React é compilado para arquivos estáticos e servido pelo próprio Flask; assim, frontend e API ficam no mesmo serviço do Render e usam o mesmo domínio.

## Tecnologias
- React e React DOM
- Vite para desenvolvimento e compilação do frontend
- Python e Flask para a API
- SQLite para persistência
- Gunicorn para executar o Flask no Render

## Executar localmente

### 1. Backend
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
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
Acesse http://localhost:5000. Para desenvolvimento visual com atualização automática, use `npm run dev` dentro de `frontend`; nesse caso, configure um proxy `/api` para `http://localhost:5000` no Vite ou use a versão compilada servida pelo Flask.

## Publicar no Render
O arquivo `render.yaml` contém o comando de compilação do React e o comando de inicialização do Flask. Crie/atualize o serviço a partir do repositório e configure `ADMIN_SENHA` com uma senha forte. O banco SQLite é criado no servidor. Em planos do Render com sistema de arquivos efêmero, os dados locais podem ser perdidos quando a instância reiniciar ou for redeployada. Para persistência, configure um disco persistente no Render (quando disponível no seu plano) e defina `DATABASE_PATH=/var/data/anossa.db`.

Variáveis importantes:
- `ANOSSA_SEGREDO`: segredo usado para assinar os tokens de sessão (gerado pelo Render no Blueprint).
- `ADMIN_SENHA`: senha inicial do administrador.
- `DATABASE_PATH`: caminho do banco SQLite.

O usuário administrador é criado na primeira inicialização. Se já existir um banco persistente, a senha armazenada não é redefinida automaticamente.

## API
- `GET /api/saude` — verificação de saúde.
- `POST /api/auth/registrar` — cadastro.
- `POST /api/auth/login` — autenticação.
- `GET /api/auth/eu` — sessão atual.
- `GET /api/produtos` — listagem do cardápio.
- `POST /api/produtos` — cadastro administrativo.
- `/api/produtos/<id>` — edição e exclusão administrativa.
- `/api/pedidos` — consulta e criação de pedidos.

## Integração React com a API Flask
O frontend React possui uma camada central de comunicação em `frontend/src/api.js`. O componente `App.jsx` utiliza essa camada para verificar a API (`GET /api/saude`) e disponibiliza as requisições para os recursos da interface. Os módulos de interação chamam essa camada, que executa as requisições HTTP para o backend Flask no caminho relativo `/api`, incluindo o token Bearer quando necessário. Assim, a interface React consome a API Python sem depender de outro domínio.

A marcação e alguns comportamentos visuais originais foram preservados para evitar alterações desnecessárias no funcionamento do restaurante. A comunicação com o backend, porém, é centralizada pela camada de API inicializada pelo React.
