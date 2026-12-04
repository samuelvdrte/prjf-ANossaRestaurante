const API_BASE = '/api';

/** Camada de comunicação do React com a API Python/Flask. */
export async function requisicaoAPI(caminho, {
  metodo = 'GET',
  corpo,
  token = '',
  semSessao = false,
  aoExpirarSessao
} = {}) {
  let resposta;
  try {
    resposta = await fetch(`${API_BASE}${caminho}`, {
      method: metodo,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      body: corpo !== undefined ? JSON.stringify(corpo) : undefined
    });
  } catch {
    throw new Error('Não foi possível conectar ao servidor Python/Flask.');
  }

  const dados = await resposta.json().catch(() => ({}));
  if (!resposta.ok) {
    if (resposta.status === 401 && !semSessao && aoExpirarSessao) {
      aoExpirarSessao();
    }
    throw new Error(dados.error || `Erro na API (${resposta.status}).`);
  }
  return dados;
}

export function verificarAPI() {
  return requisicaoAPI('/saude');
}
