// Draws the sea: ink water under a wave whose crest is the logo's tile colour. h: the sea's height in px.
function sea(el, w, h) {
  const y = 34, p = `M0 ${y} C ${w * 0.14} ${y - 26}, ${w * 0.26} ${y - 22}, ${w * 0.4} ${y + 4} S ${w * 0.62} ${y + 26}, ${w * 0.76} ${y + 2} S ${w * 0.93} ${y - 22}, ${w} ${y - 6}`;
  el.innerHTML = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true"><path d="${p} V ${h} H 0 Z" fill="#12121d"/><path d="${p}" fill="none" stroke="#3a5a86" stroke-width="18"/></svg>`;
}
