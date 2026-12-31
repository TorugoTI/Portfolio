(function () {
  // Catálogo 100% FICTÍCIO apenas para demonstração arquitetural (zero dados de clientes reais)
  const MOCK_CATALOG = [
    { id: "DEMO-101", transacao: "Aluguel", tipo: "Apartamento", quartos: 2, regiao: "Centro", preco: 2600, titulo: "Apto 2Q Compacto — Centro (Exemplo)" },
    { id: "DEMO-102", transacao: "Aluguel", tipo: "Apartamento", quartos: 3, regiao: "Praia", preco: 3400, titulo: "Apto 3Q Vista Mar — Região Praia (Exemplo)" },
    { id: "DEMO-201", transacao: "Venda", tipo: "Casa", quartos: 3, regiao: "Jardim", preco: 520000, titulo: "Casa 3Q com Quintal — Bairro Jardim (Exemplo)" },
    { id: "DEMO-202", transacao: "Venda", tipo: "Apartamento", quartos: 2, regiao: "Centro", preco: 390000, titulo: "Apto 2Q Reformado — Centro (Exemplo)" }
  ];

  const DEBOUNCE_MS = 1600;

  let redisQueue = [];
  let debounceTimer = null;
  let debounceAnim = null;
  let humanPaused = false;
  let tokensSavedCount = 0;
  let summaryVersion = 0;
  let pgHistories = [];
  let contextState = createEmptyContext();

  const chatMessages = document.getElementById("chatMessages");
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const redisQueueBox = document.getElementById("redisQueueBox");
  const redisStateBadge = document.getElementById("redisStateBadge");
  const debounceBar = document.getElementById("debounceBar");
  const tokensSavedEl = document.getElementById("tokensSaved");
  const activeAgentBadge = document.getElementById("activeAgentBadge");
  const pgHistoryBox = document.getElementById("pgHistoryBox");
  const rollingSummaryBox = document.getElementById("rollingSummaryBox");
  const summaryVersionEl = document.getElementById("summaryVersion");
  const aiModeDot = document.getElementById("aiModeDot");
  const aiModeLabel = document.getElementById("aiModeLabel");
  const toggleHumanBtn = document.getElementById("toggleHumanBtn");
  const themeBtn = document.getElementById("themeToggle");

  function createEmptyContext() {
    return {
      nome: "Visitante Demo",
      intencao: "Não definida",
      transacao: "Não informada",
      tipo: "Não informado",
      quartos: "Não informado",
      regiao: "Não informada",
      faixaPreco: "Não informada",
      itemInteresse: "Nenhum",
      dataVisita: "Não solicitada",
      statusVisita: "Não iniciado",
      ultimoAgente: "nenhum",
      proximoPasso: "Acolher e identificar intenção do visitante",
      resumo: "Novo contato iniciado no ambiente sandbox."
    };
  }

  function formatSummary(ctx) {
    return [
      "1. PERFIL DO CONTATO (MOCK)",
      `   • Nome: ${ctx.nome}`,
      `   • Intenção Principal: ${ctx.intencao}`,
      "",
      "2. CRITÉRIOS DE BUSCA (SLOT FILLING ATIVO)",
      `   • Transação: ${ctx.transacao}`,
      `   • Tipo: ${ctx.tipo}`,
      `   • Quartos: ${ctx.quartos}`,
      `   • Região: ${ctx.regiao}`,
      `   • Faixa de Valor: ${ctx.faixaPreco}`,
      "",
      "3. STATUS DE AGENDAMENTO",
      `   • Item de Interesse: ${ctx.itemInteresse}`,
      `   • Data/Hora: ${ctx.dataVisita}`,
      `   • Status: ${ctx.statusVisita}`,
      "",
      "4. ESTADO ATUAL DA CONVERSA",
      `   • Último Agente Ativo: ${ctx.ultimoAgente}`,
      `   • Próximo Passo: ${ctx.proximoPasso}`,
      "",
      "5. HISTÓRICO CONSOLIDADO",
      `   ${ctx.resumo}`
    ].join("\n");
  }

  function renderInspector(pulseSummary = false) {
    redisQueueBox.textContent = JSON.stringify(redisQueue, null, 2);
    tokensSavedEl.textContent = String(tokensSavedCount);
    summaryVersionEl.textContent = `v${summaryVersion}`;
    rollingSummaryBox.textContent = formatSummary(contextState);

    if (pulseSummary) {
      rollingSummaryBox.classList.remove("pulse-highlight");
      void rollingSummaryBox.offsetWidth;
      rollingSummaryBox.classList.add("pulse-highlight");
    }

    if (pgHistories.length === 0) {
      pgHistoryBox.innerHTML = `<div class="history-empty">Nenhum turno persistido ainda em <code>n8n_chat_histories</code>.</div>`;
    } else {
      pgHistoryBox.innerHTML = pgHistories.slice(-6).map((item) => `
        <div class="history-row role-${item.role}">
          <span class="history-tag">${item.label}</span>
          <span class="history-text">${escapeHtml(item.text)}</span>
        </div>
      `).join("");
      pgHistoryBox.scrollTop = pgHistoryBox.scrollHeight;
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function appendChatBubble(sender, text, meta) {
    const div = document.createElement("div");
    div.className = `bubble bubble-${sender}`;
    div.innerHTML = `
      <div class="bubble-meta">${meta}</div>
      <div class="bubble-body">${escapeHtml(text).replace(/\n/g, "<br/>")}</div>
    `;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function setHumanMode(isHuman) {
    humanPaused = isHuman;
    if (humanPaused) {
      aiModeDot.style.background = "#fbbf24";
      aiModeLabel.textContent = "IA Pausada • Atendente Humano no Dashboard";
      toggleHumanBtn.textContent = "Reativar Agente IA";
      activeAgentBadge.textContent = "HUMANO_ATIVO";
      chatInput.placeholder = "Digite como atendente humano (será salvo em n8n_chat_histories)...";
    } else {
      aiModeDot.style.background = "";
      aiModeLabel.textContent = "IA Ativa (Roteador Multiagente)";
      toggleHumanBtn.textContent = "Assumir como Humano";
      activeAgentBadge.textContent = contextState.ultimoAgente || "pronto";
      chatInput.placeholder = "Digite uma mensagem como cliente no WhatsApp...";
    }
  }

  function pushUserMessage(text, kind = "text") {
    const badge = kind === "audio" ? "Cliente • Áudio transcrito (Whisper/OpenAI)" : "Cliente • WhatsApp";
    appendChatBubble("user", text, badge);

    if (humanPaused) {
      pgHistories.push({ role: "user", label: "USER", text });
      renderInspector(false);
      return;
    }

    // Camada 1: RPUSH no Redis + Debounce
    redisQueue.push({ tipo: kind, conteudo: text, ts: new Date().toLocaleTimeString("pt-BR") });
    redisStateBadge.textContent = `BUFFERING (${redisQueue.length})`;
    renderInspector(false);

    if (debounceTimer) clearTimeout(debounceTimer);
    if (debounceAnim) cancelAnimationFrame(debounceAnim);

    const start = performance.now();
    function tick(now) {
      const pct = Math.min(100, ((now - start) / DEBOUNCE_MS) * 100);
      debounceBar.style.width = `${pct}%`;
      if (pct < 100) debounceAnim = requestAnimationFrame(tick);
    }
    debounceAnim = requestAnimationFrame(tick);

    debounceTimer = setTimeout(() => flushRedisAndRunAgents(), DEBOUNCE_MS);
  }

  function flushRedisAndRunAgents() {
    if (redisQueue.length === 0) return;
    const count = redisQueue.length;
    if (count > 1) tokensSavedCount += (count - 1);

    const consolidated = redisQueue.map((m) => m.conteudo).join(" | ");
    redisQueue = [];
    debounceBar.style.width = "0%";
    redisStateBadge.textContent = "FLUSHED → DEL";

    pgHistories.push({ role: "user", label: "USER (CONSOLIDADO)", text: consolidated });

    const { agentName, reply } = runMultiAgentRouter(consolidated);
    activeAgentBadge.textContent = agentName;

    pgHistories.push({ role: "ai", label: `AI (${agentName})`, text: reply });
    appendChatBubble("ai", reply, `Agente IA • roteado para ${agentName}`);

    summaryVersion += 1;
    contextState.ultimoAgente = agentName;
    renderInspector(true);

    setTimeout(() => {
      if (redisQueue.length === 0) redisStateBadge.textContent = "IDLE";
    }, 900);
  }

  function parseSlots(text) {
    const low = text.toLowerCase();
    const updated = [];

    if (/alug/.test(low)) { contextState.transacao = "Aluguel"; contextState.intencao = "Alugar"; updated.push("transação=Aluguel"); }
    if (/compr|venda/.test(low)) { contextState.transacao = "Venda"; contextState.intencao = "Comprar"; updated.push("transação=Venda"); }
    if (/casa/.test(low)) { contextState.tipo = "Casa"; updated.push("tipo=Casa"); }
    if (/ap|apto|apartamento/.test(low)) { contextState.tipo = "Apartamento"; updated.push("tipo=Apartamento"); }

    const qMatch = low.match(/(\d)\s*(quarto|quartos|q\b)/);
    if (qMatch) { contextState.quartos = `${qMatch[1]} quartos`; updated.push(`quartos=${qMatch[1]}`); }

    if (/praia/.test(low)) { contextState.regiao = "Praia"; updated.push("região=Praia"); }
    else if (/centro/.test(low)) { contextState.regiao = "Centro"; updated.push("região=Centro"); }
    else if (/jardim/.test(low)) { contextState.regiao = "Jardim"; updated.push("região=Jardim"); }

    const priceMatch = low.match(/(?:r\$\s*|ate\s+|até\s+)(\d[\d\.,]*)\s*(mil|k)?/);
    if (priceMatch) {
      let val = priceMatch[1].replace(/\./g, "").replace(",", ".");
      let num = parseFloat(val);
      if (priceMatch[2]) num *= 1000;
      if (!Number.isNaN(num) && num > 100) {
        contextState.faixaPreco = `Até R$ ${num.toLocaleString("pt-BR")}`;
        updated.push(`preço=${contextState.faixaPreco}`);
      }
    }

    return updated;
  }

  function runMultiAgentRouter(query) {
    const low = query.toLowerCase();
    const slotUpdates = parseSlots(query);

    // 1. Agendamento
    if (/agend|visita|amanh|hor[aá]rio|quinta|sexta|segunda|ter[cç]a|quarta/.test(low)) {
      const hora = (low.match(/(\d{1,2}h|\d{1,2}:\d{2})/) || ["15h"])[0];
      const dia = /amanh/.test(low) ? "Amanhã" : "Próximo dia útil";
      contextState.dataVisita = `${dia} às ${hora}`;
      contextState.statusVisita = "Pendente de confirmação do consultor";
      contextState.proximoPasso = "Confirmar visita no Dashboard Web e notificar cliente";
      contextState.resumo = `Cliente solicitou visita (${contextState.dataVisita}) para ${contextState.itemInteresse}.`;
      return {
        agentName: "agente_agendador",
        reply: `Perfeito! Registrei sua solicitação de visita para ${contextState.dataVisita} (${contextState.itemInteresse !== "Nenhum" ? contextState.itemInteresse : "opção selecionada"}). Nosso consultor já vê esse agendamento no Dashboard Web para confirmação final.`
      };
    }

    // 2. Busca / Critérios / Slot Filling
    if (slotUpdates.length > 0 || /buscar|op[cç][aã]o|mostrar|pre[cç]o|valor|quarto/.test(low)) {
      const matches = MOCK_CATALOG.filter((item) => {
        if (contextState.transacao !== "Não informada" && item.transacao !== contextState.transacao) return false;
        if (contextState.tipo !== "Não informado" && item.tipo !== contextState.tipo) return false;
        if (contextState.regiao !== "Não informada" && item.regiao !== contextState.regiao) return false;
        return true;
      });

      const chosen = matches[0] || MOCK_CATALOG[0];
      contextState.itemInteresse = `${chosen.id} — ${chosen.titulo}`;
      contextState.proximoPasso = "Aguardar interesse do cliente para agendar visita ou ajustar filtros";
      contextState.resumo = `Slots atualizados (${slotUpdates.join(", ") || "busca geral"}). Sugerida opção fictícia ${chosen.id}.`;

      const listText = (matches.length ? matches : [chosen])
        .map((m) => `• [${m.id}] ${m.titulo} — R$ ${m.preco.toLocaleString("pt-BR")}`)
        .join("\n");

      return {
        agentName: "agente_buscador",
        reply: `Entendi! Atualizei seus critérios (${contextState.transacao}, ${contextState.tipo}, ${contextState.quartos}, ${contextState.regiao}, ${contextState.faixaPreco}).\n\nEncontrei no catálogo sandbox:\n${listText}\n\nGostaria de agendar uma visita para conhecer?`
      };
    }

    // 3. Tira-dúvidas
    if (/document|fiador|contrato|hor[aá]rio|funciona|como/.test(low)) {
      contextState.proximoPasso = "Responder dúvidas e conduzir para busca ou agendamento";
      contextState.resumo = "Cliente tirou dúvidas operacionais gerais sobre atendimento e processo.";
      return {
        agentName: "agente_tira_duvidas",
        reply: "Nosso atendimento funciona 24/7 para triagem e agendamento, e o consultor acompanha tudo pelo Dashboard Web em tempo real. Posso buscar opções no seu perfil ou agendar um horário?"
      };
    }

    // 4. Acolhimento padrão
    contextState.proximoPasso = "Qualificar intenção (Aluguel/Venda), região e faixa de valor";
    contextState.resumo = "Contato inicial acolhido pelo agente de recepção.";
    return {
      agentName: "agente_acolhimento",
      reply: "Olá! Sou o assistente virtual de demonstração. Você procura algo para alugar ou comprar? Pode me enviar a região, quantidade de quartos e faixa de valor — mesmo em várias mensagens separadas!"
    };
  }

  function resetDemo() {
    if (debounceTimer) clearTimeout(debounceTimer);
    if (debounceAnim) cancelAnimationFrame(debounceAnim);
    redisQueue = [];
    tokensSavedCount = 0;
    summaryVersion = 0;
    pgHistories = [];
    contextState = createEmptyContext();
    debounceBar.style.width = "0%";
    redisStateBadge.textContent = "IDLE";
    activeAgentBadge.textContent = "aguardando";
    chatMessages.innerHTML = "";
    setHumanMode(false);
    appendChatBubble(
      "system",
      "Ambiente sandbox reiniciado. Clique em um dos cenários acima ou digite mensagens abaixo para observar Redis, Postgres Chat Memory e Rolling Summary ao vivo.",
      "Sistema • Sandbox Local"
    );
    renderInspector(false);
  }

  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = chatInput.value.trim();
    if (!val) return;
    chatInput.value = "";

    if (humanPaused) {
      appendChatBubble("human", val, "Atendente Humano • Enviado via Dashboard Web");
      pgHistories.push({ role: "human", label: "HUMAN_AGENT (SYNC)", text: val });
      contextState.resumo = `Atendente humano interveio pelo dashboard: "${val}". IA manterá esse contexto ao reativar.`;
      summaryVersion += 1;
      renderInspector(true);
    } else {
      pushUserMessage(val, "text");
    }
  });

  toggleHumanBtn.addEventListener("click", () => {
    setHumanMode(!humanPaused);
    appendChatBubble(
      "system",
      humanPaused
        ? "IA pausada (status_atendimento = 'humano'). Mensagens enviadas agora simulam o atendente no Dashboard Web e são gravadas em n8n_chat_histories."
        : "IA reativada (status_atendimento = 'bot'). O agente retoma a conversa já ciente de tudo que o humano combinou!",
      "Controle de Atendimento • Supabase"
    );
  });

  document.getElementById("scBurst").addEventListener("click", () => {
    if (humanPaused) setHumanMode(false);
    pushUserMessage("Oi, boa tarde!", "text");
    setTimeout(() => pushUserMessage("Quero alugar um apartamento de 2 quartos", "text"), 450);
    setTimeout(() => pushUserMessage("No Centro até R$ 2.800", "text"), 900);
  });

  document.getElementById("scAudio").addEventListener("click", () => {
    if (humanPaused) setHumanMode(false);
    pushUserMessage("[Áudio 0:08 transcrito] Olá, também tenho interesse em saber como funciona a documentação para aluguel.", "audio");
  });

  document.getElementById("scOverride").addEventListener("click", () => {
    if (humanPaused) setHumanMode(false);
    pushUserMessage("Pensando bem, prefiro 3 quartos na região da Praia até R$ 3.500!", "text");
  });

  document.getElementById("scSchedule").addEventListener("click", () => {
    if (humanPaused) setHumanMode(false);
    pushUserMessage("Gostei desse da Praia! Pode agendar uma visita para amanhã às 15h?", "text");
  });

  document.getElementById("scHuman").addEventListener("click", () => {
    setHumanMode(true);
    const msg = "Olá! Aqui é o consultor pelo Dashboard. Confirmo sua visita para amanhã às 15h — vou te enviar a localização!";
    appendChatBubble("human", msg, "Atendente Humano • Dashboard Web");
    pgHistories.push({ role: "human", label: "HUMAN_AGENT (SYNC)", text: msg });
    contextState.statusVisita = "Confirmado pelo consultor humano";
    contextState.ultimoAgente = "humano_dashboard";
    contextState.resumo = "Consultor humano assumiu via dashboard e confirmou visita amanhã às 15h (salvo em n8n_chat_histories).";
    summaryVersion += 1;
    renderInspector(true);
  });

  document.getElementById("resetDemoBtn").addEventListener("click", resetDemo);

  // Theme sync with main portfolio
  const savedTheme = localStorage.getItem("vh_theme") || "dark";
  document.documentElement.setAttribute("data-theme", savedTheme);
  themeBtn.textContent = savedTheme === "dark" ? "☀" : "☾";
  themeBtn.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("vh_theme", next);
    themeBtn.textContent = next === "dark" ? "☀" : "☾";
  });

  resetDemo();
})();
