const worksEl = document.getElementById('works');
const searchEl = document.getElementById('works-search');
let worksData = null;
let bibtexKeys = {};

function renderWorks(filter = '') {
  const needle = filter.trim().toLowerCase();
  worksEl.innerHTML = '';

  worksData.sections.forEach(section => {
    const entries = section.entries.filter(entry => {
      return !needle || entry.text.toLowerCase().includes(needle);
    });
    if (!entries.length) return;

    const sectionEl = document.createElement('section');
    sectionEl.className = 'section';

    const heading = document.createElement('h2');
    heading.textContent = section.title;
    sectionEl.appendChild(heading);

    entries.forEach(entry => {
      const item = document.createElement('article');
      item.className = 'work-entry';
      item.innerHTML = entry.citation;

      if (!section.title.toLowerCase().includes('presentation')) {
        const bibtex = document.createElement('a');
        bibtex.className = 'bibtex-link';
        bibtex.href = '../bibtex/' + (bibtexKeys[entry.id] || entry.id) + '.bib';
        bibtex.textContent = '[BibTeX]';
        item.appendChild(document.createTextNode(' '));
        item.appendChild(bibtex);
      }

      sectionEl.appendChild(item);
    });

    worksEl.appendChild(sectionEl);
  });
}

fetch('../bibtex/keys.json')
  .then(response => response.json())
  .then(keys => {
    bibtexKeys = keys;
    return fetch('../data/works.json');
  })
  .then(response => response.json())
  .then(data => {
    worksData = data;
    renderWorks();
  });

searchEl.addEventListener('input', () => renderWorks(searchEl.value));
