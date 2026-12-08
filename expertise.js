(() => {
  const controls = document.querySelector('.tech-controls');
  if (!controls) return;
  const query = controls.querySelector('input');
  const select = controls.querySelector('select');
  const count = controls.querySelector('[role="status"]');
  const empty = document.querySelector('.tech-empty');
  const normalize = value => value.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '');
  const groups = Array.from(document.querySelectorAll('.tech-group'), group => ({
    group,
    jump: document.querySelector(`.tech-navigation a[href="#${group.id}"]`),
    items: Array.from(group.querySelectorAll('[data-tech]'), node => ({
      node, searchable: normalize(group.querySelector('h2').textContent + ' ' + node.innerText),
    })),
  }));
  function render() {
    const terms = normalize(query.value).trim().split(/\s+/).filter(Boolean);
    let total = 0;
    groups.forEach(({ group, jump, items }) => {
      let matches = 0;
      items.forEach(({node, searchable}) => {
        const match = (!select.value || node.dataset.tech === select.value) &&
          terms.every(term => searchable.includes(term));
        node.hidden = !match;
        if (match) matches++;
      });
      group.hidden = !matches;
      if (jump) jump.parentElement.hidden = !matches;
      total += matches;
    });
    empty.hidden = total !== 0;
    document.querySelector('.tech-navigation').hidden = total === 0;
    const label = `${total} ${total === 1 ? 'entry' : 'entries'}`;
    if (count.textContent !== label) count.textContent = label;
  }
  query.addEventListener('input', render);
  select.addEventListener('change', render);
  controls.addEventListener('submit', event => event.preventDefault());
  controls.addEventListener('reset', () => requestAnimationFrame(render));
  controls.hidden = false;
  render();
})();
