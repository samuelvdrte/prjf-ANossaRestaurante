import React, { useEffect, useRef, useState } from 'react';
import markup from './legacyMarkup.js';
import { requisicaoAPI, verificarAPI } from './api.js';
import './estilos.css';

function carregarScript(src) {
  return new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = src;
    script.onload = resolve;
    script.onerror = () => reject(new Error(`Não foi possível carregar ${src}`));
    document.body.appendChild(script);
  });
}

export default function App() {
  const conteudoRef = useRef(null);
  const [apiDisponivel, setApiDisponivel] = useState(null);

  useEffect(() => {
    let ativo = true;

    // O React disponibiliza a camada oficial de acesso à API para os módulos da interface.
    window.anossaApi = {
      requisitar: (caminho, opcoes = {}) => requisicaoAPI(caminho, {
        ...opcoes,
        token: localStorage.getItem('anossa_token') || '',
        aoExpirarSessao: () => window.encerrarSessao?.()
      })
    };

    async function iniciar() {
      try {
        // Verificação real de comunicação React -> API Flask.
        await verificarAPI();
        if (ativo) setApiDisponivel(true);

        await carregarScript('/legacy/cardapios.js');
        await carregarScript('/legacy/script.js');
        if (ativo && typeof window.inicializarAnossa === 'function') {
          await window.inicializarAnossa();
        }
      } catch (erro) {
        console.error(erro);
        if (ativo) setApiDisponivel(false);
        const aviso = document.createElement('p');
        aviso.className = 'erro-carregamento';
        aviso.textContent = 'Não foi possível conectar à aplicação. Verifique o servidor e atualize a página.';
        conteudoRef.current?.prepend(aviso);
      }
    }

    iniciar();
    return () => {
      ativo = false;
      delete window.anossaApi;
    };
  }, []);

  return (
    <main className="react-app" ref={conteudoRef} data-api-status={apiDisponivel === null ? 'conectando' : apiDisponivel ? 'online' : 'offline'}>
      <div dangerouslySetInnerHTML={{ __html: markup }} />
    </main>
  );
}
