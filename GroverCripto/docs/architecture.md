# Arquitetura

## Objetivo

Demonstrar, em uma unica aplicacao web, que a busca via algoritmo de Grover possui vantagem quadratica sobre a busca linear em um espaco nao ordenado formado por um dicionario portugues empacotado no projeto.

## Restricao Central

AES real nao aceita diretamente este modelo didatico. Para preservar o objetivo, a aplicacao usa uma cifra `AES educacional`:

- chave efetiva baseada na posicao da palavra no vetor randomizado do dicionario portugues;
- blocos de 16 bits;
- estrutura inspirada em S-AES;
- expansao de chave que parte do indice inteiro da palavra;
- operacoes `SubNibbles`, `ShiftRows`, `MixColumns` e `AddRoundKey`.

Essa adaptacao viabiliza a comparacao de busca sem fingir compatibilidade inexistente com AES padrao.

## Camadas

### 1. Camada criptografica

Arquivo principal: `grovercrypto/toy_aes.py`

Responsabilidades:

- transformar a palavra-chave em uma chave efetiva de 6 bits;
- expandir a chave para rodadas no estilo S-AES;
- criptografar e descriptografar frases em blocos de 2 bytes;
- garantir padding e reversibilidade.

### 2. Camada de espaco de chaves

Arquivo principal: `grovercrypto/keyspace.py`

Responsabilidades:

- carregar um arquivo local de palavras em portugues distribuido com a aplicacao;
- normalizar os verbetes para validacao portavel em qualquer sistema operacional;
- randomizar a ordem do vetor a cada inicializacao da aplicacao;
- garantir mapeamento biunivoco `palavra -> chave binaria`;
- permitir confirmar exatamente qual palavra foi encontrada.

### 3. Camada de busca classica

Arquivo principal: `grovercrypto/search.py`

Responsabilidades:

- testar sequencialmente cada palavra do dicionario;
- gerar um rastro detalhado de cada tentativa;
- registrar o numero de passos ate o acerto e o pior caso do espaco completo.

### 4. Camada de busca quantica

Arquivo principal: `grovercrypto/search.py`

Responsabilidades:

- modelar em Qiskit um circuito conceitual com quantidade de qubits suficiente para cobrir o tamanho do dicionario;
- aplicar o oraculo e a difusao de Grover de forma analitica para manter a aplicacao responsiva;
- medir a amplificacao da probabilidade da chave correta ao longo das iteracoes.

Observacao:

O oraculo representa a verificacao "esta e a chave correta?" em forma de caixa-preta, que e o modelo natural de Grover. Para manter a demonstracao responsiva com um dicionario grande, a evolucao da probabilidade e calculada analiticamente e o circuito em Qiskit e exibido como representacao conceitual da preparacao, do oraculo e da difusao.

### 5. Camada de orquestracao

Arquivo principal: `grovercrypto/simulation.py`

Responsabilidades:

- receber frase e palavra;
- gerar o ciphertext;
- disparar a busca linear e a simulacao de Grover;
- consolidar as metricas e a conclusao automatica.

### 6. Camada web

Arquivo principal: `grovercrypto/web.py`

Responsabilidades:

- servir frontend e API HTTP;
- expor `/api/reference` e `/api/simulate`;
- evitar dependencias extras fora da biblioteca padrao.

## Fluxo

1. O usuario informa a frase e a palavra-chave.
2. A palavra e validada contra o dicionario portugues carregado localmente.
3. A frase e cifrada com o `AES educacional`.
4. A busca linear percorre o vetor randomizado do dicionario ate encontrar a palavra.
5. Grover prepara uma superposicao uniforme sobre todo o dicionario, aplica o numero otimo de iteracoes e amplifica a palavra correta.
6. A interface apresenta os rastros lado a lado.
7. A aplicacao confirma:
   - a palavra encontrada;
   - a chave binaria encontrada;
   - a frase recuperada pela descriptografia;
   - a vantagem de escala `O(N)` contra `O(sqrt(N))`.

## Decisoes de Projeto

- Sem Flask: o servidor HTTP usa apenas biblioteca padrao para manter a execucao simples.
- Frontend simples e expressivo: pagina unica com HTML/CSS/JS servidos localmente.
- Busca linear com parada no acerto: mais fiel ao comportamento classico.
- Confirmacao do ganho quadratico com base em complexidade e em `N = 16`, nao apenas em uma unica ordem casual de tentativas.
