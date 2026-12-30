(() => {
  const query = document.querySelector('#query');
  const mode = document.querySelector('#mode');
  if (query && mode) {
    const cards = [...document.querySelectorAll('.card')];
    const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
    const update = () => {
      const term = normalize(query.value);
      let count = 0;
      cards.forEach(card => {
        const visible = normalize(card.dataset.name).includes(term)
          && (!mode.value || card.dataset.modes.split(' ').includes(mode.value));
        card.hidden = !visible;
        if (visible) count++;
      });
      document.querySelector('#count').textContent = count;
      document.querySelector('#empty').hidden = count !== 0;
    };
    query.addEventListener('input', update);
    mode.addEventListener('change', update);
    update();
  }
  const french = document.documentElement.lang === 'fr';
  document.querySelectorAll('pre').forEach(pre => {
    const button = document.createElement('button');
    button.type = 'button';
    const label = french ? 'Copier' : 'Copy';
    button.textContent = label;
    button.className = 'copy';
    button.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(pre.querySelector('code').textContent);
        button.textContent = french ? 'Copié' : 'Copied';
      } catch {
        button.textContent = french ? 'Copie indisponible' : 'Copy unavailable';
      }
      setTimeout(() => { button.textContent = label; }, 1800);
    });
    pre.append(button);
  });
})();
