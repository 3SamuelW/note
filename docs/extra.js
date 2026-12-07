// Must load before MathJax. Arithmatex has already isolated the TeX expressions.
window.MathJax = {
  tex: {
    packages: { '[+]': ['boldsymbol'] },
    inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']],
    processEscapes: true, processEnvironments: true
  },
  options: { ignoreHtmlClass: '.*|', processHtmlClass: 'arithmatex' },
  startup: { typeset: false }
};
(() => {
  let rendering = Promise.resolve();
  function setupPage() {
    document.querySelectorAll('.md-typeset h3, .md-typeset h4, .md-typeset h5').forEach(heading => {
      if (/(?:习题|练习题|填空题|简答题|编程题|综合设计题|设计题|Section [AB])(?:\s|$)/.test(heading.textContent.trim())) {
        heading.classList.add('exercise-section');
      }
    });
    // Exercise labels are paragraphs, not list markers or TOC headings.
    document.querySelectorAll('.md-typeset p').forEach(paragraph => {
      if (/^Q\d+(?:\s|[：:])/.test(paragraph.textContent.trim())) paragraph.classList.add('question');
      if (/^(?:参考)?(?:答案|答)[：:]/.test(paragraph.textContent.trim())) paragraph.classList.add('answer');
      if (/^(?:解析|解答|解题思路)[：:]/.test(paragraph.textContent.trim())) paragraph.classList.add('explanation');
    });
    document.querySelectorAll('.md-typeset ul').forEach(list => {
      const items = [...list.children].filter(item => item.tagName === 'LI');
      if (items.length && items.every(item => /^[A-H][.．、]\s*/.test(item.textContent.trim()))) {
        list.classList.add('question-options');
      }
    });
    document.querySelectorAll('.md-typeset hr').forEach(rule => {
      if (rule.nextElementSibling?.classList.contains('question')) rule.classList.add('question-divider');
    });
    document.querySelectorAll('.md-typeset blockquote').forEach(quote => {
      const firstParagraph = quote.querySelector('p');
      if (firstParagraph?.classList.contains('answer')) quote.classList.add('solution');
    });
    document.querySelectorAll('.md-content a[href^="http"]').forEach(link => {
      if (link.hostname !== location.hostname) { link.target = '_blank'; link.rel = 'noopener noreferrer'; }
    });
  }
  function renderPage() {
    setupPage();
    rendering = rendering.then(async () => {
      const math = window.MathJax;
      if (!math?.startup?.promise) return;
      await math.startup.promise;
      math.startup.output.clearCache();
      math.typesetClear();
      math.texReset();
      await math.typesetPromise();
    }).catch(error => console.error('MathJax rendering failed:', error));
  }
  // Material owns Mermaid custom fences, theme switching, copy and back-to-top.
  // One subscription covers initial load and instant navigation.
  function start() {
    if (typeof document$ !== 'undefined') document$.subscribe(renderPage);
    else renderPage();
  }
  if (document.readyState === 'complete') start();
  else window.addEventListener('load', start, { once: true });
})();
