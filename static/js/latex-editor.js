(() => {
  const maxSourceLength = 6000;
  const maxDiagramsPerPage = 8;
  const snippets = {
    diagram: String.raw`\begin{tikzpicture}
  \draw[->] (-0.2,0) -- (2.5,0) node[right] {$x$};
  \draw[->] (0,-0.2) -- (0,1.8) node[above] {$y$};
  \draw[thick, blue] (0,0) -- (1.5,1.2) node[above] {$\vec{F}$};
\end{tikzpicture}`,
    circuit: String.raw`\begin{circuitikz}
  \draw (0,0) to[battery1,l=$U$] (0,2)
    to[R,l=$R$] (3,2)
    to[C,l=$C$] (3,0) -- (0,0);
\end{circuitikz}`,
  };

  function appendTextWithTikz(fragment, text) {
    const pattern = /```(?:tikz|tikzjax)[ \t]*\r?\n([\s\S]*?)\r?\n```/gi;
    let cursor = 0;
    let match;

    while ((match = pattern.exec(text)) !== null) {
      fragment.appendChild(document.createTextNode(text.slice(cursor, match.index)));
      const pre = document.createElement('pre');
      const code = document.createElement('code');
      code.textContent = match[1];
      pre.appendChild(code);
      if (match[1].length <= maxSourceLength) {
        pre.className = 'language-tikz';
      } else {
        pre.className = 'tikz-source-only';
        const notice = document.createElement('p');
        notice.className = 'tikz-render-notice';
        notice.textContent = 'Aperçu désactivé : le code de ce schéma dépasse la limite de taille.';
        fragment.appendChild(notice);
      }
      fragment.appendChild(pre);
      cursor = pattern.lastIndex;
    }

    fragment.appendChild(document.createTextNode(text.slice(cursor)));
  }

  function insertSnippet(textarea, snippet) {
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const before = textarea.value.slice(0, start);
    const after = textarea.value.slice(end);
    const prefix = before && !before.endsWith('\n') ? '\n\n' : '';
    const suffix = after && !after.startsWith('\n') ? '\n\n' : '\n';
    const block = `\`\`\`tikz\n${snippet}\n\`\`\``;
    const insertion = `${prefix}${block}${suffix}`;

    textarea.setRangeText(insertion, start, end, 'end');
    textarea.focus();
    textarea.dispatchEvent(new Event('input', { bubbles: true }));
  }

  function addTools(textarea) {
    if (textarea.dataset.latexToolsReady === 'true') return;
    textarea.dataset.latexToolsReady = 'true';

    const toolbar = document.createElement('div');
    toolbar.className = 'latex-editor-toolbar';
    toolbar.setAttribute('role', 'group');
    toolbar.setAttribute('aria-label', 'Outils de schéma LaTeX');

    const diagramButton = document.createElement('button');
    diagramButton.type = 'button';
    diagramButton.className = 'btn btn-sm btn-outline-primary';
    diagramButton.textContent = 'Insérer un schéma';
    diagramButton.addEventListener('click', () => insertSnippet(textarea, snippets.diagram));

    const circuitButton = document.createElement('button');
    circuitButton.type = 'button';
    circuitButton.className = 'btn btn-sm btn-outline-primary';
    circuitButton.textContent = 'Insérer un circuit';
    circuitButton.addEventListener('click', () => insertSnippet(textarea, snippets.circuit));

    const help = document.createElement('details');
    help.className = 'latex-editor-help';
    const summary = document.createElement('summary');
    summary.textContent = 'Syntaxe et aide';
    const explanation = document.createElement('p');
    explanation.textContent = 'Un schéma se place entre des lignes ```tikz et ```. Les commandes TikZ et circuitikz sont disponibles.';
    const example = document.createElement('pre');
    const code = document.createElement('code');
    code.textContent = '```tikz\n\\begin{tikzpicture}\n  \\draw (0,0) -- (2,1);\n\\end{tikzpicture}\n```';
    example.appendChild(code);
    help.append(summary, explanation, example);

    toolbar.append(diagramButton, circuitButton, help);
    textarea.insertAdjacentElement('beforebegin', toolbar);
  }

  function initialize() {
    document
      .querySelectorAll('textarea[data-live-math-preview], textarea[data-admin-statement-preview]')
      .forEach(addTools);
    enforcePageLimit();
  }

  function enforcePageLimit() {
    const sources = [...document.querySelectorAll('pre.language-tikz')];
    let reserved = document.querySelectorAll('.tikzjax-wrapper').length
      + document.querySelectorAll('pre.language-tikz[data-tikz-budget-reserved="true"]').length;

    sources.forEach((pre) => {
      if (pre.dataset.tikzBudgetReserved === 'true') return;
      const source = pre.textContent || '';
      if (source.length > maxSourceLength || reserved >= maxDiagramsPerPage) {
        pre.classList.remove('language-tikz');
        pre.classList.add('tikz-source-only');
        const notice = document.createElement('p');
        notice.className = 'tikz-render-notice';
        notice.textContent = source.length > maxSourceLength
          ? 'Aperçu désactivé : le code de ce schéma dépasse la limite de taille.'
          : 'Aperçu désactivé : la page contient déjà le nombre maximal de schémas.';
        pre.parentNode.insertBefore(notice, pre);
        return;
      }
      pre.dataset.tikzBudgetReserved = 'true';
      reserved += 1;
    });
  }

  window.BraincolliderLatex = { appendTextWithTikz, enforcePageLimit };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize, { once: true });
  } else {
    initialize();
  }
})();
