# GroverCripto

Aplicacao educacional em Python com Qiskit para comparar uma busca linear em espaco nao ordenado com a busca via algoritmo de Grover.

## Visao Geral

O projeto demonstra a recuperacao de uma chave para uma cifra simetrica educacional inspirada em S-AES. A palavra-chave digitada pelo usuario e validada contra um dicionario aberto de portugues empacotado no projeto, e sua posicao embaralhada no vetor de busca e usada como chave efetiva da demonstracao.

A interface web coloca lado a lado:

- uma busca linear classica sobre 16 chaves possiveis;
- uma busca quantica simulada com Grover em 4 qubits.

Como AES real nao suporta diretamente esse modelo didatico, o projeto implementa um `AES educacional`: uma adaptacao com estrutura inspirada em S-AES, adequada para demonstrar o ganho quadratico de Grover em um espaco de busca grande extraido de um dicionario aberto de portugues incluído no projeto.

A ordem do vetor do dicionario e randomizada a cada inicializacao do servidor. Isso altera a posicao de cada palavra no vetor de busca e, portanto, a ordem observada pela busca linear naquela execucao.

## Fonte do Dicionario

O arquivo [portuguese_words_source.txt](/Users/anderson/Documents/Projetos/GroverCripto/data/portuguese_words_source.txt) foi incorporado ao projeto para garantir portabilidade entre sistemas operacionais. A origem e o licenciamento estao documentados em [portuguese_words_README.md](/Users/anderson/Documents/Projetos/GroverCripto/data/portuguese_words_README.md) e [portuguese_words_LICENSE](/Users/anderson/Documents/Projetos/GroverCripto/data/portuguese_words_LICENSE).

## Como Executar

1. No diretorio do projeto, inicie o servidor:

```bash
python3 app.py
```

2. Abra no navegador:

```text
http://127.0.0.1:8000
```

3. Informe:

- uma frase qualquer;
- uma palavra em portugues.

4. Clique em `Executar demonstracao`.

## Testes

```bash
python3 -m unittest discover -s tests -v
```

## Estrutura

- `app.py`: inicializacao do servidor web.
- `grovercrypto/toy_aes.py`: cifra `AES educacional`.
- `grovercrypto/portuguese_dictionary.py`: carga do dicionario portugues local.
- `data/portuguese_words_source.txt`: base lexical em portugues empacotada no projeto.
- `grovercrypto/search.py`: busca linear e simulacao de Grover.
- `grovercrypto/simulation.py`: orquestracao da demonstracao e conclusoes.
- `grovercrypto/web.py`: API HTTP e entrega do frontend.
- `static/`: frontend HTML, CSS e JavaScript.
- `docs/`: arquitetura e revisoes por etapa.
