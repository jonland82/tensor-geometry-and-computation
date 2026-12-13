const cycle = document.querySelector('#cycle');
const number = document.querySelector('#number');
const points = document.querySelector('#points');
const front = document.querySelector('#front');
const description = document.querySelector('#diagram-desc');

function drawSlice() {
  const n = Number(cycle.value);
  const data = slices[n];
  // The common denominator 4^n cancels when scaling within a single slice.
  const max = Math.max(...data.map(row => row[2]));
  const dots = data.map(([x, y, weight]) => {
    const level = Math.log1p(weight) / Math.log1p(max);
    const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    dot.setAttribute('cx', x * 24);
    dot.setAttribute('cy', -y * 24);
    dot.setAttribute('r', 2 + level * 3.1);
    dot.setAttribute('fill', '#acd7ff');
    dot.setAttribute('opacity', 0.35 + level * 0.65);
    return dot;
  });
  points.replaceChildren(...dots);
  front.setAttribute('r', n * 12);
  number.value = String(n).padStart(2, '0');
  const summary = n + ' cycles, ' + dots.length + ' responding sites in the central plane. Wave radius ' + n / 2 + ' lattice spacings.';
  description.textContent = summary;
  cycle.setAttribute('aria-valuetext', summary);
}

cycle.addEventListener('input', drawSlice);
drawSlice();
