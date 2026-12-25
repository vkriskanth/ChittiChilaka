// Tap-to-time: play the song and press the button as each line starts.
export default function ({ data, parentElement, setTriggerValue }) {
  const root = parentElement.querySelector(".tap");
  if (root.dataset.key === data.key) return; // keep progress across reruns
  root.dataset.key = data.key;

  const audio = root.querySelector("audio");
  const current = root.querySelector(".now");
  const next = root.querySelector(".next");
  const tap = root.querySelector(".tap-button");
  let times = [];
  audio.src = data.audio;

  function show() {
    const i = times.length;
    current.textContent = i ? data.lines[i - 1] : "Press Start, then tap as each line begins";
    next.textContent = i < data.lines.length
      ? `Next (${i + 1}/${data.lines.length}): ${data.lines[i]}`
      : "All lines timed. Press Save.";
    tap.disabled = i >= data.lines.length;
  }

  root.querySelector(".start").onclick = () => {
    times = [];
    audio.currentTime = 0;
    audio.play();
    show();
    tap.focus(); // so the space bar taps
  };
  tap.onclick = () => {
    if (audio.paused) return;
    times.push(audio.currentTime);
    show();
  };
  root.querySelector(".undo").onclick = () => {
    const last = times.pop();
    if (last !== undefined) audio.currentTime = Math.max(last - 3, 0);
    show();
    tap.focus();
  };
  root.querySelector(".save").onclick = () => {
    if (times.length === data.lines.length) setTriggerValue("done", times);
    else next.textContent = `Time all ${data.lines.length} lines before saving.`;
  };
  show();
}
