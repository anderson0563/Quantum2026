# Etapas de Desenvolvimento e Revisao

## Etapa 1. Definicao conceitual e arquitetura

Entregas:

- definicao do `AES educacional`;
- definicao do uso de um dicionario aberto de portugues empacotado no projeto;
- separacao em camadas: cifra, busca, orquestracao e web.

Pre-requisitos:

- a cifra precisa ser invertivel;
- a palavra precisa mapear para exatamente uma chave;
- Grover precisa operar sobre o dicionario portugues carregado.

Revisao:

- atendido: a chave efetiva passou a ser derivada da posicao da palavra no dicionario portugues empacotado;
- atendido: o dicionario e carregado de um arquivo local distribuido com a aplicacao e embaralhado por execucao;
- atendido: a arquitetura isola claramente o motor classico, o quantico e a interface.

## Etapa 2. Implementacao do backend criptografico

Entregas:

- criptografia e descriptografia em `grovercrypto/toy_aes.py`;
- padding de frases;
- expansao de chave e rodadas tipo S-AES.

Pre-requisitos:

- descriptografia deve recuperar exatamente a frase original;
- o ciphertext precisa ser deterministico para a mesma chave e frase.

Revisao:

- atendido: testes automatizados validam round-trip para multiplas chaves;
- atendido: o ciphertext e reproduzivel e a frase descriptografada confere.

## Etapa 3. Implementacao das buscas

Entregas:

- busca linear com trilha amostrada de comparacoes;
- circuito conceitual de Grover em Qiskit com numero de qubits ajustado ao dicionario;
- evolucao da probabilidade da chave correta por iteracao.

Pre-requisitos:

- ambas as estrategias precisam convergir para a mesma palavra;
- a busca quantica precisa elevar fortemente a probabilidade da chave correta.

Revisao:

- atendido: busca linear e Grover retornam a mesma chave;
- atendido: Grover encerra com probabilidade acima de 0.9 para o tamanho real do dicionario carregado.

## Etapa 4. Implementacao do frontend

Entregas:

- pagina unica com duas colunas;
- formulario de entrada;
- consoles de progresso;
- painel final com conclusao automatica.

Pre-requisitos:

- interface responsiva;
- metricas legiveis;
- rastros sincronizados e claros.

Revisao:

- atendido: o layout adapta para desktop e mobile;
- atendido: as duas colunas exibem progresso independente;
- atendido: a conclusao final destaca a confirmacao do ganho quadratico.

## Etapa 5. Validacao final

Entregas:

- testes unitarios;
- teste HTTP ponta a ponta;
- documentacao de uso.

Pre-requisitos:

- execucao local sem dependencias extras alem de Python e Qiskit;
- API retornando os dados necessarios ao frontend;
- narrativa final consistente com o objetivo da demonstracao.

Revisao:

- atendido: o servidor responde a `/api/reference` e `/api/simulate`;
- atendido: os testes automatizados cobrem cifra, busca e integracao da simulacao;
- atendido: README e documentacao explicam uso, arquitetura e limites do modelo.
