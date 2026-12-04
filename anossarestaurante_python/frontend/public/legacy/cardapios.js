/* ==========================================================================
   CARDÁPIOS DO DIA  (terça a sábado)  -  A Nossa Restaurante
   Fonte ÚNICA: usada pelo site (frontend) e pela API (validação de preços).
   Para mudar um cardápio, edite só este arquivo.

   m('Nome', 'selo1,selo2', preco)
     - selos: carne-bovina, carne-frango, carne-suina, peixe, vegetariano, vegano,
              gluten, lactose, ovo, picante   (marcados só pelo que o NOME deixa claro;
              confira os alergênicos com a cozinha)
     - preco (opcional): valor do prato quando o item tem preço próprio no cardápio
              (ex.: Pernil assado R$ 60). Sem preço = vale o preço base da marmita.
   ========================================================================== */
(function (raiz, fabrica) {
  const dados = fabrica();
  if (typeof module === 'object' && module.exports) module.exports = dados;
  else raiz.CARDAPIOS = dados;
})(typeof self !== 'undefined' ? self : this, function () {
  const m = (nome, selos, preco) => ({ nome, selos: selos ? selos.split(',') : [], ...(preco ? { preco } : {}) });

  const ARROZ = ['Arroz', 'Arroz integral'];
  const FEIJAO = ['Feijão'];

  return {
    base: 27.9,   // preço base da marmita (como já era no site)

    // Itens extras (iguais todos os dias). "Porções" do cardápio: lasanha de presunto e queijo R$ 40,00
    extras: [
      { ...m('Sem extra') , extra: 0 },
      { ...m('Porção extra de proteína'), extra: 8 },
      { ...m('Ovo frito', 'ovo'), extra: 3 },
      { ...m('Porção de lasanha de presunto e queijo', 'gluten,lactose'), extra: 40 }
    ],

    // Ordem de exibição: terça -> sábado (domingo e segunda não abrem)
    ordem: ['terca', 'quarta', 'quinta', 'sexta', 'sabado'],

    dias: {
      terca: {
        nome: 'Terça-feira', arroz: ARROZ, feijao: FEIJAO,
        mistura: [
          m('Bife acebolado', 'carne-bovina'),
          m('Strogonoff de carne', 'carne-bovina,lactose'),
          m('Frango grelhado', 'carne-frango'),
          m('Espetinho de frango com queijo', 'carne-frango,lactose'),
          m('Tilápia grelhada', 'peixe'),
          m('Proteína de soja refogada', 'vegetariano'),
          m('Yakisoba')
        ],
        acompanhamento: [
          m('Creme de milho', 'lactose'), m('Legumes na manteiga', 'lactose'), m('Farofa'),
          m('Lasanha', 'gluten,lactose'), m('Batata frita'), m('Batata corada'), m('Banana frita'), m('Maionese', 'ovo')
        ]
      },
      quarta: {
        nome: 'Quarta-feira', arroz: ARROZ, feijao: FEIJAO,
        mistura: [
          m('Carne assada', 'carne-bovina'),
          m('Carne mexicana', 'carne-bovina'),
          m('Frango a milanesa', 'carne-frango,gluten'),
          m('Frango assado', 'carne-frango'),
          m('Linguiça', 'carne-suina'),
          m('Tilápia a milanesa', 'peixe,gluten'),
          m('Polpetone de soja', 'vegetariano'),
          m('Yakisoba'),
          m('Feijoada', 'carne-suina,carne-bovina')
        ],
        acompanhamento: [
          m('Couve refogada'), m('Farofa'), m('Lasanha', 'gluten,lactose'),
          m('Batata frita'), m('Batata corada'), m('Maionese', 'ovo')
        ]
      },
      quinta: {
        nome: 'Quinta-feira', arroz: ARROZ, feijao: FEIJAO,
        mistura: [
          m('Frango a parmegiana', 'carne-frango,gluten,lactose'),
          m('Frango grelhado', 'carne-frango'),
          m('Omelete assada com legumes', 'vegetariano,ovo'),
          m('Bife acebolado', 'carne-bovina'),
          m('Tilápia a milanesa', 'peixe,gluten'),
          m('Lombo grelhado', 'carne-suina'),
          m('Proteína de soja com legumes', 'vegetariano'),
          m('Yakisoba')
        ],
        acompanhamento: [
          m('Purê de batata'), m('Legumes na manteiga', 'lactose'), m('Farofa'), m('Polenta'),
          m('Batata corada'), m('Batata frita'), m('Banana frita'), m('Maionese', 'ovo')
        ]
      },
      sexta: {
        nome: 'Sexta-feira', arroz: ARROZ, feijao: FEIJAO,
        mistura: [
          m('Bife parmegiana', 'carne-bovina,gluten,lactose'),
          m('Kibe', 'carne-bovina,gluten'),
          m('Frango grelhado', 'carne-frango'),
          m('Strogonoff de frango', 'carne-frango,lactose'),
          m('Carne assada', 'carne-bovina'),
          m('Tilápia grelhada', 'peixe'),
          m('Almôndega de soja', 'vegetariano'),
          m('Yakisoba')
        ],
        acompanhamento: [
          m('Creme de milho', 'lactose'), m('Lasanha', 'gluten,lactose'), m('Farofa'), m('Escarola refogada'),
          m('Batata frita'), m('Batata corada'), m('Banana frita'), m('Maionese', 'ovo')
        ]
      },
      sabado: {
        nome: 'Sábado', arroz: ARROZ, feijao: FEIJAO,
        mistura: [
          m('Maminha assada na cerveja', 'carne-bovina,gluten'),
          m('Linguiça', 'carne-suina'),
          m('Frango grelhado', 'carne-frango'),
          m('Frango xadrez', 'carne-frango'),
          m('Tilápia a milanesa', 'peixe,gluten'),
          m('Almôndega de soja', 'vegetariano'),
          m('Pernil assado', 'carne-suina', 60),
          m('Salmão assado', 'peixe', 70),
          m('Picanha grelhada', 'carne-bovina', 70),
          m('Feijoada', 'carne-suina,carne-bovina'),
          m('Yakisoba')
        ],
        acompanhamento: [
          m('Purê de batata'), m('Couve refogada'), m('Batata frita'), m('Batata corada'),
          m('Banana frita'), m('Maionese', 'ovo')
        ]
      }
    },

    // Foto 1 do envio (não usada: sobrou uma foto para 5 dias). Guardada aqui para quando precisar.
    reserva: {
      nome: 'Foto 1 (sem dia definido)', arroz: ARROZ, feijao: ['Feijão', 'Virado de feijão'],
      mistura: [
        m('Bife acebolado', 'carne-bovina'), m('Picadinho de carne', 'carne-bovina'),
        m('Frango a milanesa', 'carne-frango,gluten'), m('Frango grelhado', 'carne-frango'),
        m('Linguiça', 'carne-suina'), m('Tilápia à milanesa', 'peixe,gluten'),
        m('Ovo frito', 'ovo'), m('Almôndega de soja', 'vegetariano'), m('Yakisoba')
      ],
      acompanhamento: [
        m('Purê de batata'), m('Couve refogada'), m('Lasanha', 'gluten,lactose'), m('Batata frita'),
        m('Batata corada'), m('Banana frita'), m('Farofa'), m('Maionese', 'ovo')
      ]
    }
  };
});
