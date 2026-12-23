// Re-sorts the homepage cards to match projects.json (array order = display order).
// The cards stay real HTML in index.html: this only moves them, cards not in projects.json go last.
// index.html has two .portfolio-container grids (work, side projects): each one is sorted on its own.
// A card matches a project by its link: the project's href, or <id>.html for a page on this site.
(async function () {
  const containers = document.querySelectorAll('.portfolio-container');

  containers.forEach((container) => {
    container.style.visibility = 'hidden';
  });

  const projectHref = (p) => p.href || `${p.id}.html`;
  const cardHref = (card) => {
    const link = card.querySelector('a.portfolio-link');
    return link ? link.getAttribute('href') : null;
  };

  try {
    const res = await fetch('projects.json', { cache: 'no-cache' });
    const projects = await res.json();
    const hrefs = projects.map(projectHref);
    const rank = (card) => {
      const i = hrefs.indexOf(cardHref(card));
      return i === -1 ? hrefs.length : i;
    };

    containers.forEach((container) => {
      const cards = Array.from(container.querySelectorAll(':scope > .portfolio-item'));
      cards.sort((a, b) => rank(a) - rank(b)).forEach((card) => container.appendChild(card));
    });
  } catch (err) {
    console.warn('home-order: could not load projects.json', err);
  } finally {
    containers.forEach((container) => {
      container.style.visibility = '';
    });
  }
})();
