// Karaoke: highlight the current line while the music plays.
export default function ({ data, parentElement, setTriggerValue }) {
  const root = parentElement.querySelector(".karaoke");
  if (root.dataset.key === data.key) return; // don't restart the song on reruns
  root.dataset.key = data.key;

  const audio = root.querySelector("audio");
  const rows = [...root.querySelectorAll(".line")]; // previous, current, next, after
  const english = root.querySelector(".english input");
  const delay = root.querySelector(".delay");
  let offset = 0;
  let timer = 0;
  audio.src = data.audio;

  const words = (i) => {
    const line = data.lines[i];
    if (!line) return "";
    return (english.checked ? line.plain : line.text) || "♪";
  };

  // Touch the page only when the words actually change.
  const put = (row, text) => { if (row.textContent !== text) row.textContent = text; };

  function draw() {
    const time = audio.currentTime - offset;
    let index = -1;
    while (index + 1 < data.lines.length && data.lines[index + 1].t <= time) index++;
    const texts = rows.map((_, k) => words(index - 1 + k));
    const wait = data.lines.length && index < 0 ? data.lines[0].t - time : 0;
    if (wait > 0) texts[1] = wait <= 4 ? "● ".repeat(Math.ceil(wait)) : "♪";
    rows.forEach((row, k) => put(row, texts[k]));
  }
  function tick() {
    if (!root.isConnected) { clearInterval(timer); audio.pause(); return; }
    draw();
  }

  function nudge(by) {
    offset = Math.round((offset + by) * 10) / 10;
    delay.textContent = `${offset > 0 ? "+" : ""}${offset.toFixed(1)} s`;
    draw();
  }
  root.querySelector(".earlier").onclick = () => nudge(-0.5);
  root.querySelector(".later").onclick = () => nudge(0.5);
  root.querySelector(".keep").onclick = () => { if (offset) setTriggerValue("offset", offset); };
  root.querySelector(".full").onclick = () =>
    document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen();
  english.onchange = draw;
  nudge(0);
  timer = setInterval(tick, 100);
  return () => { if (!root.isConnected) { clearInterval(timer); audio.pause(); } };
}
