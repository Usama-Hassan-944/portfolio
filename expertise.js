(() => {
  const form = document.querySelector('.tech-controls');
  if (!form) return;
  const input = form.querySelector('input');
  const status = document.querySelector('.tech-empty');
  const groups = Array.from(document.querySelectorAll('[data-tech-group]'));
  const normalize = (value) => value.toLowerCase().replace(/[–-]/g, ' ').trim();
  const searchable = groups.map(group => normalize(group.textContent));
  const filter = () => {
    const terms = normalize(input.value).split(/\s+/).filter(Boolean);
    let hasResults = false;
    groups.forEach((group, i) => {
      const match = terms.every(term => searchable[i].includes(term));
      group.hidden = !match;
      if (match) hasResults = true;
    });
    status.textContent = hasResults ? '' : 'No matching skills. Try another search term.';
  };
  form.hidden = false;
  input.addEventListener('input', filter);
  form.addEventListener('submit', event => { event.preventDefault(); filter(); });
  form.addEventListener('reset', () => {
    requestAnimationFrame(() => { filter(); input.focus(); });
  });
})();
