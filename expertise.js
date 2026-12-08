(() => {
  const controls = document.querySelector('.tech-controls');
  if (!controls) return;
  const query = controls.querySelector('input');
  const select = controls.querySelector('select');
  const count = controls.querySelector('[role="status"]');
  const empty = document.querySelector('.tech-empty');
  const navigation = document.querySelector('.tech-navigation');
  const normalize = value => value.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^\p{L}\p{N}+#]/gu, ' ').replace(/\s+/g, ' ').trim();
  const groups = Array.from(document.querySelectorAll('.tech-group'), group => ({
    group,
    jump: navigation.querySelector(`a[href="#${group.id}"]`),
    families: Array.from(group.querySelectorAll('.tech-family'), family => {
      const context = group.querySelector('h2').textContent + ' ' + family.querySelector('h3').textContent;
      const proof = family.querySelector('.tech-evidence');
      return {
        family, proof, items: Array.from(family.querySelectorAll('[data-tech]'), node => ({
          node, searchable: normalize(context + ' ' + node.textContent + ' ' + node.dataset.aliases),
          evidence: proof?.querySelector(`[data-evidence-ref="${node.dataset.techRef}"]`),
        })),
      };
    }),
  }));
  function render() {
    const terms = normalize(query.value).split(' ').filter(Boolean);
    let total = 0, familyCount = 0;
    groups.forEach(({group, jump, families}) => {
      let groupMatches = 0;
      families.forEach(({family, proof, items}) => {
        let matches = 0, hasProof = false;
        items.forEach(({node, searchable, evidence}) => {
          const match = (!select.value || node.dataset.tech === select.value) &&
            terms.every(term => searchable.includes(term));
          node.hidden = !match;
          if (evidence) {
            evidence.hidden = !match;
            if (match) hasProof = true;
          }
          if (match) matches++;
        });
        if (proof) proof.hidden = !hasProof;
        family.hidden = !matches;
        if (matches) familyCount++;
        groupMatches += matches;
      });
      group.hidden = !groupMatches;
      if (jump) jump.parentElement.hidden = !groupMatches;
      total += groupMatches;
    });
    empty.hidden = total !== 0;
    navigation.hidden = total === 0;
    const label = `${total} ${total === 1 ? 'skill' : 'skills'} across ${familyCount} ${familyCount === 1 ? 'technology family' : 'technology families'}`;
    if (count.textContent !== label) count.textContent = label;
  }
  query.addEventListener('input',render);
  select.addEventListener('change',render);
  controls.addEventListener('submit', event => event.preventDefault());
  controls.addEventListener('reset', () => requestAnimationFrame(render));
  controls.hidden = false;
  render();
})();
