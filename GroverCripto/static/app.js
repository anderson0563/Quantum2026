const form = document.getElementById("demo-form");
const phraseField = document.getElementById("phrase");
const keywordField = document.getElementById("keyword");
const dictionarySource = document.getElementById("dictionary-source");
const dictionarySize = document.getElementById("dictionary-size");
const dictionaryBits = document.getElementById("dictionary-bits");
const dictionaryRandomized = document.getElementById("dictionary-randomized");
const runButton = document.getElementById("run-button");
const formError = document.getElementById("form-error");

const summaryCard = document.getElementById("summary");
const comparisonCard = document.getElementById("comparison-card");

const linearConsole = document.getElementById("linear-console");
const groverConsole = document.getElementById("grover-console");
const linearResult = document.getElementById("linear-result");
const groverResult = document.getElementById("grover-result");

const linearSteps = document.getElementById("linear-steps");
const linearWorst = document.getElementById("linear-worst");
const groverSteps = document.getElementById("grover-steps");
const groverProbability = document.getElementById("grover-probability");

const ciphertextValue = document.getElementById("ciphertext-value");
const secretWordValue = document.getElementById("secret-word-value");
const secretBitsValue = document.getElementById("secret-bits-value");

const comparisonTitle = document.getElementById("comparison-title");
const comparisonSummary = document.getElementById("comparison-summary");
const comparisonMessage = document.getElementById("comparison-message");
const comparisonKeyspace = document.getElementById("comparison-keyspace");
const comparisonSqrt = document.getElementById("comparison-sqrt");
const comparisonObserved = document.getElementById("comparison-observed");
const comparisonFull = document.getElementById("comparison-full");
const circuitDiagram = document.getElementById("circuit-diagram");

function setConsoleMessage(target, message) {
  target.innerHTML = "";
  const line = document.createElement("div");
  line.className = "console-line";
  line.textContent = message;
  target.appendChild(line);
}

function appendConsoleLine(target, message) {
  const line = document.createElement("div");
  line.className = "console-line";
  line.textContent = message;
  target.appendChild(line);
  target.scrollTop = target.scrollHeight;
}

function wait(ms) {
  return new Promise((resolve) => window.setTimeout(resolve, ms));
}

async function loadReference() {
  const response = await fetch("/api/reference", { cache: "no-store" });
  const data = await response.json();
  dictionarySource.textContent = data.dictionary_source;
  dictionarySize.textContent =
    `${data.dictionary_size.toLocaleString("pt-BR")} verbetes indexados, com ordem embaralhada nesta execução.`;
  dictionaryBits.textContent = `${data.key_size_bits} bits para indexar ${data.dictionary_size.toLocaleString("pt-BR")} palavras`;
  dictionaryRandomized.textContent = data.randomized_order
    ? "Ordem do vetor randomizada a cada inicialização do servidor."
    : "Ordem do vetor fixa.";
}

function resetPanels() {
  formError.textContent = "";
  summaryCard.classList.add("hidden");
  comparisonCard.classList.add("hidden");
  linearSteps.textContent = "-";
  linearWorst.textContent = "-";
  groverSteps.textContent = "-";
  groverProbability.textContent = "-";
  ciphertextValue.textContent = "-";
  secretWordValue.textContent = "-";
  secretBitsValue.textContent = "-";
  setConsoleMessage(linearConsole, "Canal clássico em espera por um novo alvo cifrado...");
  setConsoleMessage(groverConsole, "Canal quântico em espera pela próxima configuração...");
  linearResult.innerHTML = "<h3>Resultado linear</h3><p>Aguardando execução.</p>";
  groverResult.innerHTML = "<h3>Resultado Grover</h3><p>Aguardando execução.</p>";
  comparisonTitle.textContent = "Comparação pronta";
  comparisonSummary.textContent = "";
  comparisonMessage.textContent = "";
  comparisonKeyspace.textContent = "-";
  comparisonSqrt.textContent = "-";
  comparisonObserved.textContent = "-";
  comparisonFull.textContent = "-";
  circuitDiagram.textContent = "";
}

async function animateLinear(trace, data) {
  linearConsole.innerHTML = "";
  for (const entry of trace) {
    if (entry.summary) {
      appendConsoleLine(linearConsole, entry.message);
    } else {
      appendConsoleLine(
        linearConsole,
        `${entry.message}\nCipher candidato: ${entry.candidate_ciphertext}${entry.match ? "\nResultado: coincidência encontrada." : "\nResultado: ainda não é a chave correta."}`
      );
    }
    await wait(260);
  }

  linearSteps.textContent = String(data.linear.steps_to_match);
  linearWorst.textContent = String(data.linear.worst_case_steps);
  linearResult.innerHTML =
    `<h3>Resultado linear</h3>` +
    `<p>A palavra encontrada foi <strong>${data.linear.found_word}</strong> com chave <strong>${data.linear.found_key_bits}</strong>. ` +
    `A busca clássica precisou de <strong>${data.linear.steps_to_match}</strong> testes nesta execução.</p>`;
}

function buildTopStatesText(topStates) {
  return topStates
    .map((item) => `${item.state} (${item.word}) = ${(item.probability * 100).toFixed(2)}%`)
    .join(" | ");
}

function resolveGroverLabel(data) {
  if (data.grover?.found_word && data.grover?.found_key_bits) {
    return {
      word: data.grover.found_word,
      bits: data.grover.found_key_bits,
      confirmed: true,
    };
  }

  const dominant = data.grover?.distribution?.[0];
  if (dominant?.word && dominant?.state) {
    return {
      word: dominant.word,
      bits: dominant.state,
      confirmed: false,
    };
  }

  return {
    word: "indisponível",
    bits: "indisponível",
    confirmed: false,
  };
}

async function animateGrover(trace, data) {
  groverConsole.innerHTML = "";
  for (const entry of trace) {
    if (entry.summary) {
      appendConsoleLine(groverConsole, entry.message);
    } else {
      appendConsoleLine(
        groverConsole,
        `${entry.message}\nProbabilidade da chave correta: ${(entry.target_probability * 100).toFixed(2)}%\nEstados dominantes: ${buildTopStatesText(entry.top_states)}`
      );
    }
    await wait(260);
  }

  const groverLabel = resolveGroverLabel(data);
  groverSteps.textContent = String(data.grover.iterations);
  groverProbability.textContent = `${(data.grover.target_probability * 100).toFixed(2)}%`;
  if (groverLabel.confirmed) {
    groverResult.innerHTML =
      `<h3>Resultado Grover</h3>` +
      `<p>Grover concentrou a amplitude na palavra <strong>${groverLabel.word}</strong> ` +
      `e identificou a chave <strong>${groverLabel.bits}</strong> em <strong>${data.grover.iterations}</strong> iterações.</p>`;
  } else {
    groverResult.innerHTML =
      `<h3>Resultado Grover</h3>` +
      `<p>Grover terminou com estado dominante <strong>${groverLabel.word}</strong> ` +
      `na chave <strong>${groverLabel.bits}</strong> em <strong>${data.grover.iterations}</strong> iterações. ` +
      `Se a página ainda exibir dados antigos, recarregue o navegador.</p>`;
  }
}

function renderSummary(data) {
  summaryCard.classList.remove("hidden");
  ciphertextValue.textContent = data.ciphertext;
  secretWordValue.textContent = data.secret.word;
  secretBitsValue.textContent = data.secret.key_bits;
}

function renderComparison(data) {
  comparisonCard.classList.remove("hidden");
  comparisonTitle.textContent = data.comparison.quadratic_gain_confirmed
    ? "Ganho quadrático confirmado"
    : "Resultado inconclusivo";
  comparisonSummary.textContent = data.comparison.summary;
  comparisonMessage.textContent = data.comparison.message;
  comparisonKeyspace.textContent = String(data.comparison.keyspace_size);
  comparisonSqrt.textContent = String(data.comparison.sqrt_keyspace);
  comparisonObserved.textContent = data.comparison.observed_ratio ?? "n/d";
  comparisonFull.textContent = data.comparison.full_space_ratio;
  circuitDiagram.textContent = data.grover.circuit_diagram;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  resetPanels();
  runButton.disabled = true;
  runButton.textContent = "Executando varredura...";
  setConsoleMessage(linearConsole, "Sincronizando o canal clássico com o alvo cifrado...");
  setConsoleMessage(groverConsole, "Montando o circuito conceitual de Grover...");

  try {
    const response = await fetch("/api/simulate", {
      method: "POST",
      cache: "no-store",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        phrase: phraseField.value,
        keyword: keywordField.value,
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Falha desconhecida ao executar a simulacao.");
    }

    renderSummary(data);
    await Promise.all([animateLinear(data.linear.trace, data), animateGrover(data.grover.trace, data)]);
    renderComparison(data);
  } catch (error) {
    formError.textContent = error.message;
    setConsoleMessage(linearConsole, "Execução interrompida por erro de validação.");
    setConsoleMessage(groverConsole, "Execução interrompida por erro de validação.");
  } finally {
    runButton.disabled = false;
    runButton.textContent = "Executar demonstração";
  }
});

resetPanels();
loadReference().catch(() => {
  formError.textContent = "Não foi possível carregar o dicionário inicial da aplicação.";
});
