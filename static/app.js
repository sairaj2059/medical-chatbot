const form = document.getElementById('question-form');
const button = document.getElementById('submit');
const result = document.getElementById('result');
const answer = document.getElementById('answer');
const sourcesSection = document.getElementById('sources-section');
const sources = document.getElementById('sources');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  button.disabled = true;
  button.textContent = 'Searching…';
  result.hidden = false;
  answer.textContent = 'Looking through MedlinePlus summaries…';
  sourcesSection.hidden = true;
  sources.replaceChildren();
  try {
    const response = await fetch('/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: document.getElementById('question').value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Something went wrong.');
    answer.textContent = data.answer;
    for (const source of data.sources) {
      const url = new URL(source.url);
      if (url.protocol !== 'https:' && url.protocol !== 'http:') continue;
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.href = url.href;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = source.title;
      item.appendChild(link);
      sources.appendChild(item);
    }
    sourcesSection.hidden = !sources.children.length;
  } catch (error) {
    answer.textContent = error.message || 'Unable to connect. Please try again.';
  } finally {
    button.disabled = false;
    button.textContent = 'Ask question →';
  }
});
