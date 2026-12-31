"""
Gera os currículos em PDF (PT-BR e EN) com texto 100% vetorial, selecionável e compatível com ATS
usando PyQt6 (QPdfWriter + QTextDocument) com fontes TrueType reais do Windows.
Calibrado para exatamente 2 páginas A4 equilibradas, estilo Executivo Minimalista.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtCore import QMarginsF
from PyQt6.QtGui import QFont, QFontDatabase, QPageLayout, QPageSize, QPdfWriter, QTextDocument
from PyQt6.QtWidgets import QApplication

BASE_DIR = Path(__file__).resolve().parent


def load_system_fonts() -> str:
    fonts_dir = Path("C:/Windows/Fonts")
    candidates = [
        ("Segoe UI", ["segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf"]),
        ("Calibri", ["calibri.ttf", "calibrib.ttf", "calibrii.ttf", "calibriz.ttf"]),
        ("Arial", ["arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"]),
    ]
    for family_name, files in candidates:
        loaded = False
        for fname in files:
            fpath = fonts_dir / fname
            if fpath.exists():
                if QFontDatabase.addApplicationFont(str(fpath)) != -1:
                    loaded = True
        if loaded:
            return family_name
    return "Arial"


def build_css(font_family: str) -> str:
    return f"""
body {{
    font-family: "{font_family}", Arial, sans-serif;
    color: #111827;
    font-size: 8.55pt;
}}
a {{
    color: #1e3a5f;
    text-decoration: none;
}}
p {{
    margin-top: 0;
    margin-bottom: 3pt;
    line-height: 124%;
}}
ul {{
    margin-top: 2pt;
    margin-bottom: 4.5pt;
    margin-left: 0;
    padding-left: 13pt;
}}
li {{
    margin-bottom: 2.2pt;
    line-height: 124%;
}}
code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 8pt;
    color: #1e293b;
}}
.name {{
    font-size: 16.5pt;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 1.5pt;
}}
.headline {{
    font-size: 9.6pt;
    font-weight: 600;
    color: #1e3a5f;
    margin-bottom: 3pt;
}}
.contact {{
    font-size: 8.2pt;
    color: #374151;
    margin-bottom: 0;
}}
.sec-title {{
    font-size: 9.2pt;
    font-weight: 700;
    color: #1e3a5f;
    letter-spacing: 0.5pt;
    padding-top: 6pt;
    padding-bottom: 2pt;
    border-bottom: 1px solid #94a3b8;
}}
.role-title {{
    font-size: 9.4pt;
    font-weight: 700;
    color: #0f172a;
    padding-top: 4pt;
}}
.role-date {{
    font-size: 8.3pt;
    font-weight: 600;
    color: #475569;
    padding-top: 4pt;
}}
.role-org {{
    font-size: 8.5pt;
    font-weight: 600;
    color: #1e3a5f;
    margin-top: 0.5pt;
    margin-bottom: 2.5pt;
}}
.skill-line {{
    margin-bottom: 2.4pt;
    line-height: 126%;
}}
.compact-line {{
    margin-bottom: 2.4pt;
    line-height: 126%;
}}
.muted {{
    color: #475569;
}}
.ref-cell {{
    vertical-align: top;
    font-size: 8.4pt;
    padding-right: 10pt;
    line-height: 128%;
}}
"""


def section_heading(title: str) -> str:
    return (
        '<table width="100%" cellspacing="0" cellpadding="0" style="margin-bottom: 4pt;">'
        f'<tr><td width="100%" class="sec-title">{title}</td></tr>'
        "</table>"
    )


def role_header(title: str, date: str) -> str:
    return (
        '<table width="100%" cellspacing="0" cellpadding="0">'
        "<tr>"
        f'<td width="78%" class="role-title">{title}</td>'
        f'<td width="22%" align="right" class="role-date">{date}</td>'
        "</tr>"
        "</table>"
    )


def build_html_pt(font_family: str) -> str:
    css = build_css(font_family)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="UTF-8" /><style>{css}</style></head>
<body>
  <table width="100%" cellspacing="0" cellpadding="0" style="margin-bottom: 4pt;">
    <tr>
      <td width="100%" style="border-bottom: 2px solid #1e3a5f; padding-bottom: 5pt;">
        <p class="name">VICTOR HUGO PEREIRA SILVA</p>
        <p class="headline">Engenheiro de Software Full Stack Sênior &nbsp;|&nbsp; Web, Mobile, Desktop &amp; Automação com IA</p>
        <p class="contact">
          Vitória, ES — Remoto (Preferencial) ou Híbrido em São Paulo, SP (Disponível para mudança) &nbsp;•&nbsp;
          <a href="mailto:victor.ti.pereira@gmail.com">victor.ti.pereira@gmail.com</a> &nbsp;•&nbsp;
          <a href="https://wa.me/5527996708312">(27) 99670-8312</a><br/>
          Portfólio: <a href="https://torugoti.github.io/Portfolio/">torugoti.github.io/Portfolio</a> &nbsp;•&nbsp;
          <a href="https://www.linkedin.com/in/victor-hugo-pereira-silva-059527235/">LinkedIn</a> &nbsp;•&nbsp;
          <a href="https://github.com/TorugoTI">github.com/TorugoTI</a>
        </p>
      </td>
    </tr>
  </table>

  {section_heading("RESUMO PROFISSIONAL")}
  <p>
    Engenheiro de Software com <b>12 anos de experiência em desenvolvimento web</b> e <b>8 anos de atuação Full Stack</b>, projetando e entregando produtos digitais completos de ponta a ponta — da arquitetura e banco de dados até interfaces Web, Mobile (Android/iOS), Desktop de baixa latência e automações com Inteligência Artificial.
  </p>
  <p>
    Trajetória consolidada em liderança técnica, arquitetura orientada à privacidade (criptografia ponta a ponta / LGPD) e sistemas críticos em produção. <b>Coautor de aplicativo publicado na Google Play Store e na Apple App Store (iOS) com Registro de Programa de Computador no INPI (Processo nº 512023003102-0)</b> em parceria com a UFES/FAPES. Forte domínio em <b>React, React Native (Expo), TypeScript, Node.js, Python, Java/Android, Rust (Tauri v2), SQL, Firebase</b> e <b>Agentes de IA (n8n + Evolution API)</b>.
  </p>

  {section_heading("COMPETÊNCIAS TÉCNICAS")}
  <p class="skill-line"><b>Front-end &amp; Mobile:</b> React 19, React Native (Expo / Expo Router), TypeScript, JavaScript (ES6+), Zod, Formik, Vite, HTML5, CSS3, Angular, Android Nativo (Java, CameraX, Retrofit/OkHttp), iOS / App Store (Sign in with Apple).</p>
  <p class="skill-line"><b>Back-end &amp; Desktop:</b> Node.js, Express, Python (PyQt6, APIs REST, motores de sincronização), Rust (Tauri v2, WebView2), PHP, Java, integração com hardware (leitores USB, impressão térmica RAW ZPL II via Windows Spooler).</p>
  <p class="skill-line"><b>Bancos de Dados &amp; Arquitetura:</b> SQLite, MySQL, SQL Server, Firebase (Firestore, Auth, Analytics), arquitetura <i>offline-first</i>, sincronização bidirecional (Cloud e P2P local), design multi-módulo.</p>
  <p class="skill-line"><b>IA &amp; Automação Empresarial:</b> Agentes de IA generativa (OpenAI / Gemini), orquestração de fluxos com <b>n8n</b>, integração WhatsApp via <b>Evolution API</b>, webhooks, dashboards operacionais e Prompt Engineering.</p>
  <p class="skill-line"><b>Segurança, Qualidade &amp; DevOps:</b> Criptografia <b>AES-256-GCM</b>, anonimização <b>HMAC-SHA256</b>, validação <b>SHA-256</b> em auto-updates, conformidade LGPD, testes automatizados, Git/GitHub, CI/CD (GitHub Actions) e Vercel.</p>

  {section_heading("EXPERIÊNCIA PROFISSIONAL")}

  {role_header("Engenheiro de Software Full Stack Sênior &amp; Consultor Independente", "Jan 2024 – Atual")}
  <p class="role-org">Projetos Próprios e Soluções Sob Demanda para Clientes — Vitória, ES (Remoto)</p>
  <ul>
    <li><b>Plataforma Multi-Módulo de Gestão (AppDeGerenciamento — Pet Shop, Pilates, Consultórios e Financeiro):</b> Arquitetei e desenvolvi ecossistema multiplataforma integrando aplicativo Desktop Windows (<b>Python + PyQt6 + SQLite</b> isolado por conta) e aplicativo Mobile/Web (<b>React Native + Expo + TypeScript</b>). Implementei sincronização bidirecional (Desktop ↔ Mobile/Web + P2P local + Firebase), backups criptografados em <b>AES-256-GCM</b> por conta, anonimização <b>HMAC-SHA256</b> para dados sensíveis, atualizador automático validado por <b>SHA-256</b>, testes automatizados e modo demonstração interativo via CI/CD.</li>
    <li><b>Sistema Desktop de Logística para Agência Shopee (SPX Service Point):</b> Desenvolvi aplicação desktop nativa de baixa latência em <b>Rust (Tauri v2) + React 19 + Vite</b> com validação de sessão via WebView2 no portal Shopee Parceiro. Implementei bipagem contínua com leitor USB (classificação automática de postagens e devoluções com bloqueio de duplicidade), conferência de rotas de entregadores, geração/prévia de etiquetas <b>ZPL II</b> e serviço local em <b>Node.js/Express</b> enviando bytes RAW direto ao <code>winspool.Drv</code>, eliminando gargalos de conversão em PDF.</li>
    <li><b>Agente de IA Conversacional &amp; Dashboard Web Operacional (Cliente sob NDA):</b> Atuei na adaptação, depuração e estabilização em produção de arquitetura multiagente em <b>n8n + Evolution API (WhatsApp)</b> com memória em 3 camadas (<b>Redis</b> para buffer/debounce, <b>Postgres Chat Memory</b> sincronizado com atendente humano e <b>Supabase/PostgreSQL</b> para resumo incremental com <i>Slot Filling</i>) e painel operacional web.</li>
    <li><b>Módulo Dedicado para Estúdio de Pilates:</b> Implementei controle completo de matrículas (data de início, modalidade e aulas solo/aparelho), chamada com presença e faltas justificadas, cálculo automático de reposições pendentes e gestão mensal de pagamentos.</li>
  </ul>

  <div style="page-break-before: always;"></div>
  {role_header("Coordenador de Tecnologia &amp; Desenvolvedor Líder (FAPES / UFES)", "Ago 2022 – Atual")}
  <p class="role-org">Projeto FORDAN — Universidade Federal do Espírito Santo (UFES) — Vitória, ES</p>
  <ul>
    <li>Desde 2024/2025 atuo como <b>Coordenador de Tecnologia e Desenvolvedor Líder</b>, conduzindo a evolução multiplataforma do projeto, diretrizes técnicas, integração com back-end e conformidade à <b>LGPD (Lei 13.709/18)</b> para 5 universidades federais (UFES, UFOP, UFBA, UFF e UFPB).</li>
    <li><b>Lançamento iOS na Apple App Store (Aprovado em 23/12/2026):</b> Arquitetei e entreguei a nova geração multiplataforma em <b>React Native + Expo Router + TypeScript</b> (<code>Sign in with Apple</code>, Google Sign-In, Firebase, <code>Zod</code>/<code>Formik</code>, síntese e reconhecimento de voz e testes unitários), publicada na <a href="https://apps.apple.com/BR/app/Fordan/id6834203499">Apple App Store</a> e submetida como atualização para registro no <b>INPI em nome da UFES</b>.</li>
    <li><b>Aplicativo Android Nativo &amp; Registro INPI (2022–Atual):</b> Liderei o app em <b>Java</b> (<code>com.App.fordan</code>, <a href="https://play.google.com/store/apps/details?id=com.App.fordan">Google Play Store</a>, 59 builds, v2.13.7, SDK 36), coautor oficial do <b>Registro de Programa de Computador (RPC) nº 512023003102-0</b>, com fluxos de medida protetiva, pensão alimentícia, <b>Retrofit/OkHttp</b>, <code>TokenManager</code>, ViaCEP e acessibilidade por voz (<b>FordanTTS</b>).</li>
  </ul>

  {role_header("Diretor de Tecnologia &amp; Desenvolvedor Full Stack", "Ago 2014 – Nov 2023")}
  <p class="role-org">Sociedade Brasileira de Psicanálise LTDA (SBP) — Vitória, ES</p>
  <ul>
    <li>Conduzi a evolução tecnológica da instituição por mais de 9 anos, iniciando no desenvolvimento web e assumindo a liderança técnica de sistemas internos, portais educacionais e infraestrutura.</li>
    <li>Projetei e integrei <b>portal de alunos e servidores</b>, <b>plataforma EAD</b> para gestão de turmas e conteúdos, site institucional, aplicativo Android e modelagem/administração de bancos de dados relacionais (<b>PHP, JavaScript, HTML5, CSS3, MySQL e SQL Server</b>).</li>
    <li>Aumentei em <b>30% a eficiência dos processos operacionais</b> e acadêmicos por meio da digitalização de fluxos, centralização de dados e automação de rotinas administrativas.</li>
    <li>Coordenei entregas técnicas multidisciplinares e equipes com foco em prazo, disponibilidade e suporte ao ensino presencial e remoto.</li>
  </ul>

  {section_heading("PROPRIEDADE INTELECTUAL &amp; PUBLICAÇÕES")}
  <p class="compact-line"><b>Registro de Programa de Computador (INPI) — Processo nº 512023003102-0:</b> <i>APLICATIVO FORDAN/UFES</i> — Coautor (Titular: UFES, out/2023) + atualização multiplataforma iOS/React Native submetida ao INPI pela UFES (dez/2026).</p>
  <p class="compact-line"><b>Lojas Oficiais (Produção):</b> <a href="https://apps.apple.com/BR/app/Fordan/id6834203499">Apple App Store (iOS — aprovado em dez/2026)</a> &nbsp;|&nbsp; <a href="https://play.google.com/store/apps/details?id=com.App.fordan">Google Play Store (Android — 59 builds)</a>.</p>

  {section_heading("FORMAÇÃO ACADÊMICA &amp; IDIOMAS")}
  <p class="compact-line"><b>Bacharelado em Ciências da Computação</b> — Estácio <span class="muted">| Jul 2026 – Jun 2029 (Em andamento)</span></p>
  <p class="compact-line"><b>Formação Profissionalizante em Programação Full Stack (JS/TS)</b> — Udemy <span class="muted">| Nov 2021 – Nov 2022</span></p>
  <p class="compact-line"><b>Inglês:</b> Intermediário (leitura, escrita e escuta) | Conversação em desenvolvimento — Wise Up Online <span class="muted">(Out 2024 – Atual)</span></p>

  {section_heading("REFERÊNCIAS PROFISSIONAIS")}
  <table width="100%" cellspacing="0" cellpadding="0" style="margin-top: 3pt;">
    <tr>
      <td class="ref-cell" width="48%"><b>Dra. Rosely Silva Pires</b><br/><span class="muted">Professora e Pesquisadora — UFES (Coautora, Projeto FORDAN/UFES)</span></td>
      <td width="4%"></td>
      <td class="ref-cell" width="48%"><b>Aloisio Carlos da Silva</b><br/><span class="muted">Psicanalista, Mestre em Educação — SBP | aloisio400@gmail.com</span></td>
    </tr>
  </table>
</body>
</html>
"""


def build_html_en(font_family: str) -> str:
    css = build_css(font_family)
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8" /><style>{css}</style></head>
<body>
  <table width="100%" cellspacing="0" cellpadding="0" style="margin-bottom: 4pt;">
    <tr>
      <td width="100%" style="border-bottom: 2px solid #1e3a5f; padding-bottom: 5pt;">
        <p class="name">VICTOR HUGO PEREIRA SILVA</p>
        <p class="headline">Senior Full Stack Software Engineer &nbsp;|&nbsp; Web, Mobile, Desktop &amp; AI Automation</p>
        <p class="contact">
          Vitória, ES, Brazil — Remote (Preferred) or Hybrid in São Paulo, SP (Open to Relocation) &nbsp;•&nbsp;
          <a href="mailto:victor.ti.pereira@gmail.com">victor.ti.pereira@gmail.com</a> &nbsp;•&nbsp;
          <a href="https://wa.me/5527996708312">+55 27 99670-8312</a><br/>
          Portfolio: <a href="https://torugoti.github.io/Portfolio/">torugoti.github.io/Portfolio</a> &nbsp;•&nbsp;
          <a href="https://www.linkedin.com/in/victor-hugo-pereira-silva-059527235/">LinkedIn</a> &nbsp;•&nbsp;
          <a href="https://github.com/TorugoTI">github.com/TorugoTI</a>
        </p>
      </td>
    </tr>
  </table>

  {section_heading("PROFESSIONAL SUMMARY")}
  <p>
    Senior Software Engineer with <b>12 years of web development experience</b> and <b>8 years as a Full Stack Engineer</b>, architecting and shipping end-to-end production software across Web, Mobile (Android/iOS), low-latency Desktop applications, and AI workflow automation.
  </p>
  <p>
    Proven track record in technical leadership, privacy-first engineering (end-to-end encryption / LGPD compliance), and mission-critical systems. <b>Co-author of a government-sponsored mobile app live on both Google Play Store and Apple App Store (iOS) with Official Software Registration at INPI Brazil (Process #512023003102-0)</b> in partnership with UFES/FAPES. Core stack: <b>React, React Native (Expo), TypeScript, Node.js, Python, Java (Android), Rust (Tauri v2), SQL, Firebase</b>, and <b>AI Agents (n8n + Evolution API)</b>.
  </p>

  {section_heading("CORE TECHNICAL SKILLS")}
  <p class="skill-line"><b>Frontend &amp; Mobile:</b> React 19, React Native (Expo / Expo Router), TypeScript, JavaScript (ES6+), Zod, Formik, Vite, HTML5, CSS3, Angular, Native Android (Java, CameraX, Retrofit/OkHttp), iOS / App Store (Sign in with Apple).</p>
  <p class="skill-line"><b>Backend &amp; Desktop:</b> Node.js, Express, Python (PyQt6, REST APIs, Sync Engines), Rust (Tauri v2, WebView2), PHP, Java, Hardware Integration (USB Barcode Scanners, RAW ZPL II Thermal Printing via Windows Spooler).</p>
  <p class="skill-line"><b>Databases &amp; Architecture:</b> SQLite, MySQL, SQL Server, Firebase (Firestore, Auth, Analytics), Offline-First Architecture, Bidirectional Cloud &amp; Local P2P Sync, Multi-Module System Design.</p>
  <p class="skill-line"><b>AI &amp; Business Automation:</b> Generative AI Agents (OpenAI / Gemini), Workflow Orchestration (<b>n8n</b>), WhatsApp Integration (<b>Evolution API</b>), Webhooks, Operational Dashboards, Prompt Engineering.</p>
  <p class="skill-line"><b>Security, Quality &amp; DevOps:</b> <b>AES-256-GCM</b> Encryption, <b>HMAC-SHA256</b> Data Anonymization, <b>SHA-256</b> Verified Auto-Updates, LGPD Compliance, Automated Testing, Git/GitHub, GitHub Actions CI/CD, Vercel.</p>

  {section_heading("PROFESSIONAL EXPERIENCE")}

  {role_header("Senior Full Stack Software Engineer &amp; Independent Consultant", "Jan 2024 – Present")}
  <p class="role-org">Proprietary Products &amp; Custom Client Solutions — Vitória, ES, Brazil (Remote)</p>
  <ul>
    <li><b>Multi-Module Management Platform (AppDeGerenciamento — Pet Shop, Pilates, Clinics &amp; Personal Finance):</b> Architected and built a cross-platform ecosystem pairing a Windows Desktop client (<b>Python + PyQt6 + isolated SQLite</b>) with a Mobile/Web app (<b>React Native + Expo + TypeScript</b>). Engineered bidirectional sync (Desktop ↔ Mobile/Web + local P2P + Firebase), per-account <b>AES-256-GCM</b> encrypted backups, <b>HMAC-SHA256</b> anonymization for sensitive records, <b>SHA-256</b> verified auto-updates, automated test suites, and CI/CD live web demos.</li>
    <li><b>Logistics Desktop System for Shopee Partner Agency (SPX Service Point):</b> Built a high-performance native desktop app in <b>Rust (Tauri v2) + React 19 + Vite</b> with managed WebView2 session validation against the Shopee Partner portal. Engineered continuous USB barcode scanning (auto-classifying dispatches vs. returns with duplicate prevention), courier route manifests, <b>ZPL II</b> label generation/preview, and a local <b>Node.js/Express</b> print bridge sending RAW bytes directly to <code>winspool.Drv</code>, eliminating PDF conversion bottlenecks.</li>
    <li><b>Conversational AI Agent &amp; Operational Web Dashboard (NDA Client Project):</b> Adapted, debugged, and stabilized a production multi-agent WhatsApp system orchestrated in <b>n8n + Evolution API</b> featuring 3-layer memory (<b>Redis</b> debounce buffer, <b>Postgres Chat Memory</b> synchronized with human handoffs, and <b>Supabase/PostgreSQL</b> incremental <i>Slot-Filling</i> rolling summaries) paired with an operational web dashboard.</li>
    <li><b>Pilates Studio Management Module:</b> Delivered end-to-end enrollment tracking (start date, modality, mat vs. apparatus classes), attendance and excused-absence logging, automated makeup-class tracking, and monthly billing workflows.</li>
  </ul>

  <div style="page-break-before: always;"></div>
  {role_header("Technology Coordinator &amp; Lead Developer (FAPES / UFES)", "Aug 2022 – Present")}
  <p class="role-org">FORDAN Project — Federal University of Espírito Santo (UFES) — Vitória, ES, Brazil</p>
  <ul>
    <li>Promoted in 2024/2025 to <b>Technology Coordinator &amp; Lead Developer</b>, leading cross-platform architecture, technical roadmap, backend integration, and <b>LGPD (Law 13.709/18)</b> compliance across 5 Brazilian Federal Universities (UFES, UFOP, UFBA, UFF, and UFPB).</li>
    <li><b>Apple App Store iOS Launch (Approved Dec 23, 2026):</b> Architected and shipped the next-generation cross-platform release in <b>React Native + Expo Router + TypeScript</b> (<code>Sign in with Apple</code>, Google Sign-In, Firebase, <code>Zod</code>/<code>Formik</code>, speech synthesis/recognition, and unit tests), published on the <a href="https://apps.apple.com/BR/app/Fordan/id6834203499">Apple App Store</a> and submitted as an updated <b>INPI registration under UFES</b>.</li>
    <li><b>Native Android App &amp; INPI Registration (2022–Present):</b> Led the native <b>Java</b> app (<code>com.App.fordan</code>, <a href="https://play.google.com/store/apps/details?id=com.App.fordan">Google Play Store</a>, 59 builds, v2.13.7, SDK 36), official co-author of <b>INPI RPC #512023003102-0</b>, delivering protective measure petitions, alimony flows, <b>Retrofit/OkHttp</b>, <code>TokenManager</code>, ViaCEP, and voice accessibility (<b>FordanTTS</b>).</li>
  </ul>

  {role_header("Technology Director &amp; Full Stack Developer", "Aug 2014 – Nov 2023")}
  <p class="role-org">Sociedade Brasileira de Psicanálise LTDA (SBP) — Vitória, ES, Brazil</p>
  <ul>
    <li>Spearheaded institutional software engineering and digital transformation over 9+ years, progressing from web development to technical leadership across portals, apps, and infrastructure.</li>
    <li>Designed and integrated a <b>student and staff portal</b>, an <b>LMS/EAD platform</b> for class management, institutional websites, an Android companion app, and relational databases (<b>PHP, JavaScript, HTML5, CSS3, MySQL, and SQL Server</b>).</li>
    <li>Increased administrative and academic process efficiency by <b>30%</b> through workflow digitization, centralized data governance, and system automation.</li>
    <li>Managed cross-functional technical deliverables, release schedules, and operational stability for both on-site and remote education.</li>
  </ul>

  {section_heading("INTELLECTUAL PROPERTY &amp; PUBLICATIONS")}
  <p class="compact-line"><b>INPI Brazil Software Registration (RPC) #512023003102-0:</b> <i>APLICATIVO FORDAN/UFES</i> — Co-Author (Holder: UFES, Oct 2023) + iOS/React Native cross-platform update submitted to INPI under UFES (Dec 2026).</p>
  <p class="compact-line"><b>Production App Stores:</b> <a href="https://apps.apple.com/BR/app/Fordan/id6834203499">Apple App Store (iOS — approved Dec 2026)</a> &nbsp;|&nbsp; <a href="https://play.google.com/store/apps/details?id=com.App.fordan">Google Play Store (Android — 59 builds)</a>.</p>

  {section_heading("EDUCATION &amp; LANGUAGES")}
  <p class="compact-line"><b>B.Sc. in Computer Science</b> — Estácio University <span class="muted">| Jul 2026 – Jun 2029 (In Progress)</span></p>
  <p class="compact-line"><b>Full Stack Web Development Certificate (JS/TS)</b> — Udemy <span class="muted">| Nov 2021 – Nov 2022</span></p>
  <p class="compact-line"><b>Languages:</b> Portuguese (Native) &nbsp;|&nbsp; English: Intermediate (Reading, Writing &amp; Listening); Speaking in active development — Wise Up Online <span class="muted">(Oct 2024 – Present)</span></p>

  {section_heading("PROFESSIONAL REFERENCES")}
  <table width="100%" cellspacing="0" cellpadding="0" style="margin-top: 3pt;">
    <tr>
      <td class="ref-cell" width="48%"><b>Dr. Rosely Silva Pires</b><br/><span class="muted">Professor &amp; Researcher — UFES (Co-Author, FORDAN/UFES Project)</span></td>
      <td width="4%"></td>
      <td class="ref-cell" width="48%"><b>Aloisio Carlos da Silva</b><br/><span class="muted">Psychoanalyst, M.Ed. — SBP | aloisio400@gmail.com</span></td>
    </tr>
  </table>
</body>
</html>
"""


def render_pdf(html: str, output_path: Path, title: str, font_family: str) -> None:
    writer = QPdfWriter(str(output_path))
    writer.setTitle(title)
    writer.setCreator("Victor Hugo Pereira Silva")
    writer.setResolution(96)

    layout = QPageLayout(
        QPageSize(QPageSize.PageSizeId.A4),
        QPageLayout.Orientation.Portrait,
        QMarginsF(5.0, 5.0, 5.0, 5.0),
        QPageLayout.Unit.Millimeter,
    )
    writer.setPageLayout(layout)

    doc = QTextDocument()
    doc.setDefaultFont(QFont(font_family, 9))
    doc.setDocumentMargin(0)
    doc.setHtml(html)
    doc.print(writer)


def main() -> int:
    app = QApplication(sys.argv)
    font_family = load_system_fonts()
    print(f"Usando fonte: {font_family}")

    pt_out = BASE_DIR / "Victor_Hugo_Pereira_Silva_Curriculo_PT.pdf"
    en_out = BASE_DIR / "Victor_Hugo_Pereira_Silva_Resume_EN.pdf"

    render_pdf(build_html_pt(font_family), pt_out, "Victor Hugo Pereira Silva - Currículo Full Stack Sênior", font_family)
    render_pdf(build_html_en(font_family), en_out, "Victor Hugo Pereira Silva - Senior Full Stack Engineer Resume", font_family)

    print(f"OK: {pt_out} ({pt_out.stat().st_size} bytes)")
    print(f"OK: {en_out} ({en_out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
