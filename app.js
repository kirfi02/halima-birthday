"use strict";

const sceneNames = [
  "The invitation", "A personal welcome", "A letter from the heart",
  "Little things that matter", "The memory of today", "A final wish"
];

const letterText =
  "I hope you know how much your presence is appreciated. There is a quiet kindness in the way you carry yourself, and it deserves to be celebrated—not just today, but every day.\n\n" +
  "I am grateful for you, Halima. I hope the year ahead brings you the happiness you deserve, the strength for every challenge, and many peaceful moments that feel entirely your own.\n\n" +
  "May Allah bless your life with goodness, protect you wherever you go, grant your heart peace, accept your prayers, and guide you toward what is best. May you always be surrounded by care, dignity, and people who value you.";

const scenes = [...document.querySelectorAll(".scene")];
const progressDots = document.getElementById("progress-dots");
const progressLine = document.getElementById("progress-line");
const sceneCount = document.getElementById("scene-count");
const previousButton = document.getElementById("previous-button");
const nextButton = document.getElementById("next-button");
const replayButton = document.getElementById("replay-button");
const musicButton = document.getElementById("music-button");
const soundButton = document.getElementById("sound-button");
const shareButton = document.getElementById("share-button");
const fullscreenButton = document.getElementById("fullscreen-button");
const letterCopy = document.getElementById("letter-copy");
const exitModal = document.getElementById("exit-modal");
const openButton = document.getElementById("open-button");

let currentScene = 0;
let letterIndex = 0;
let letterTimer = null;
let musicEnabled = false;
let soundEnabled = true;
let audioContext = null;
let musicAudio = null;
let typingIndex = 0;
let lastTypingTime = 0;

function createAudioContext() {
  if (!audioContext) {
    const Context = window.AudioContext || window.webkitAudioContext;
    if (Context) audioContext = new Context();
  }
  if (audioContext && audioContext.state === "suspended") audioContext.resume();
  return audioContext;
}

function playClick() {
  if (!soundEnabled) return;
  const context = createAudioContext();
  if (!context) return;
  const oscillator = context.createOscillator();
  const gain = context.createGain();
  oscillator.type = "sine";
  oscillator.frequency.setValueAtTime(660, context.currentTime);
  oscillator.frequency.exponentialRampToValueAtTime(520, context.currentTime + .045);
  gain.gain.setValueAtTime(.055, context.currentTime);
  gain.gain.exponentialRampToValueAtTime(.001, context.currentTime + .07);
  oscillator.connect(gain).connect(context.destination);
  oscillator.start();
  oscillator.stop(context.currentTime + .08);
}

function playTyping() {
  if (!soundEnabled) return;
  const now = performance.now();
  if (now - lastTypingTime < 48) return;
  lastTypingTime = now;
  const context = createAudioContext();
  if (!context) return;

  const duration = .065;
  const buffer = context.createBuffer(1, Math.ceil(context.sampleRate * duration), context.sampleRate);
  const samples = buffer.getChannelData(0);
  for (let i = 0; i < samples.length; i++) {
    const time = i / context.sampleRate;
    const attack = Math.min(1, time / .002);
    const decay = Math.exp(-time * 55);
    const noise = (Math.random() * 2 - 1) * .75;
    const impact = Math.sin(2 * Math.PI * (260 + Math.random() * 80) * time) * .18;
    samples[i] = (noise + impact) * attack * decay;
  }

  const noise = context.createBufferSource();
  const filter = context.createBiquadFilter();
  const noiseGain = context.createGain();
  noise.buffer = buffer;
  filter.type = "bandpass";
  filter.frequency.setValueAtTime(1350 + Math.random() * 600, context.currentTime);
  filter.Q.setValueAtTime(.9, context.currentTime);
  noiseGain.gain.setValueAtTime(.24, context.currentTime);
  noiseGain.gain.exponentialRampToValueAtTime(.001, context.currentTime + duration);
  noise.connect(filter).connect(noiseGain).connect(context.destination);
  noise.start();

  const oscillator = context.createOscillator();
  const gain = context.createGain();
  oscillator.type = "square";
  oscillator.frequency.setValueAtTime(155 + Math.random() * 35, context.currentTime);
  gain.gain.setValueAtTime(.055, context.currentTime);
  gain.gain.exponentialRampToValueAtTime(.001, context.currentTime + .038);
  oscillator.connect(gain).connect(context.destination);
  oscillator.start();
  oscillator.stop(context.currentTime + .04);
}

function startMusic() {
  if (!musicAudio) {
    musicAudio = new Audio("assets/ambient.wav");
    musicAudio.loop = true;
    musicAudio.volume = .38;
  }
  musicAudio.play().then(() => {
    musicEnabled = true;
    musicButton.textContent = "Music: On";
  }).catch(() => {
    musicEnabled = false;
    musicButton.textContent = "Music: Off";
  });
}

function toggleMusic() {
  if (musicEnabled) {
    musicAudio?.pause();
    musicEnabled = false;
    musicButton.textContent = "Music: Off";
  } else {
    startMusic();
  }
}

function makeProgressDots() {
  sceneNames.forEach((name, index) => {
    const dot = document.createElement("button");
    dot.type = "button";
    dot.setAttribute("aria-label", `Go to ${name}`);
    dot.title = name;
    dot.addEventListener("click", () => goToScene(index));
    progressDots.appendChild(dot);
  });
}

function updateProgress() {
  sceneCount.textContent = `${String(currentScene + 1).padStart(2, "0")} / 06`;
  [...progressDots.children].forEach((dot, index) => dot.classList.toggle("is-passed", index <= currentScene));
  progressLine.style.transform = `scaleX(${currentScene / (sceneNames.length - 1)})`;
  previousButton.disabled = currentScene === 0;
  nextButton.textContent = currentScene === sceneNames.length - 1 ? "Finish" : "Next >";
}

function stopLetter() {
  if (letterTimer) clearInterval(letterTimer);
  letterTimer = null;
}

function startLetter() {
  stopLetter();
  letterIndex = 0;
  typingIndex = 0;
  letterCopy.textContent = "";
  letterTimer = setInterval(() => {
    if (letterIndex >= letterText.length) {
      stopLetter();
      return;
    }
    const character = letterText[letterIndex];
    letterCopy.textContent += character;
    if (!character.match(/\s/)) {
      playTyping();
      if ([",", ".", "—", "!"].includes(character)) {
        setTimeout(playTyping, 82);
      }
    }
    letterIndex++;
  }, 44);
}

function goToScene(index) {
  if (index < 0 || index >= scenes.length) return;
  playClick();
  currentScene = index;
  scenes.forEach((scene, sceneIndex) => scene.classList.toggle("is-active", sceneIndex === index));
  document.title = `${sceneNames[index]} — Halima`;
  updateProgress();
  if (index === 2) startLetter();
  else stopLetter();
}

function replay() {
  playClick();
  exitModal.hidden = true;
  document.querySelectorAll(".memory-card").forEach(card => card.classList.remove("is-open"));
  goToScene(0);
}

makeProgressDots();
updateProgress();

openButton.addEventListener("click", () => {
  createAudioContext();
  startMusic();
  goToScene(1);
});

previousButton.addEventListener("click", () => goToScene(currentScene - 1));
nextButton.addEventListener("click", () => {
  if (currentScene < scenes.length - 1) goToScene(currentScene + 1);
  else exitModal.hidden = false;
});
replayButton.addEventListener("click", replay);
musicButton.addEventListener("click", toggleMusic);
soundButton.addEventListener("click", () => {
  soundEnabled = !soundEnabled;
  soundButton.textContent = `Sound: ${soundEnabled ? "On" : "Off"}`;
  if (soundEnabled) playClick();
});

fullscreenButton.addEventListener("click", async () => {
  try {
    if (!document.fullscreenElement) await document.documentElement.requestFullscreen();
    else await document.exitFullscreen();
  } catch (_) {}
});

shareButton.addEventListener("click", async () => {
  playClick();
  const shareData = {
    title: "A Little Something for Halima",
    text: "A birthday moment made for Halima Musa.",
    url: window.location.href
  };
  try {
    if (navigator.share) await navigator.share(shareData);
    else if (navigator.clipboard) {
      await navigator.clipboard.writeText(window.location.href);
      shareButton.textContent = "Link copied";
      setTimeout(() => { shareButton.textContent = "Share"; }, 1800);
    }
  } catch (_) {}
});

document.querySelectorAll(".memory-card").forEach(card => {
  card.addEventListener("click", () => {
    const alreadyOpen = card.classList.contains("is-open");
    document.querySelectorAll(".memory-card").forEach(item => item.classList.remove("is-open"));
    if (!alreadyOpen) card.classList.add("is-open");
    playClick();
  });
});

document.getElementById("keep-going").addEventListener("click", () => {
  exitModal.hidden = true;
  playClick();
});
document.getElementById("exit-replay").addEventListener("click", replay);

document.addEventListener("keydown", event => {
  if (event.key === "Escape") {
    exitModal.hidden = exitModal.hidden ? false : true;
  } else if (event.key === "ArrowRight" || event.key === " ") {
    event.preventDefault();
    if (currentScene < scenes.length - 1) goToScene(currentScene + 1);
  } else if (event.key === "ArrowLeft") {
    if (currentScene > 0) goToScene(currentScene - 1);
  } else if (event.key.toLowerCase() === "m") {
    toggleMusic();
  } else if (event.key.toLowerCase() === "s") {
    soundEnabled = !soundEnabled;
    soundButton.textContent = `Sound: ${soundEnabled ? "On" : "Off"}`;
  } else if (event.key.toLowerCase() === "f") {
    fullscreenButton.click();
  }
});

const canvas = document.getElementById("petals");
const context = canvas.getContext("2d");
let petals = [];

function resizePetals() {
  const scale = window.devicePixelRatio || 1;
  canvas.width = Math.floor(window.innerWidth * scale);
  canvas.height = Math.floor(window.innerHeight * scale);
  canvas.style.width = `${window.innerWidth}px`;
  canvas.style.height = `${window.innerHeight}px`;
  context.setTransform(scale, 0, 0, scale, 0, 0);
  petals = Array.from({ length: window.innerWidth < 600 ? 10 : 18 }, () => ({
    x: Math.random() * window.innerWidth,
    y: Math.random() * window.innerHeight,
    speed: .08 + Math.random() * .18,
    size: 1 + Math.random() * 2.2,
    phase: Math.random() * Math.PI * 2
  }));
}

function animatePetals(time) {
  context.clearRect(0, 0, window.innerWidth, window.innerHeight);
  for (const petal of petals) {
    petal.y -= petal.speed;
    petal.x += Math.sin(time * .00035 + petal.phase) * .12;
    if (petal.y < -8) {
      petal.y = window.innerHeight + 8;
      petal.x = Math.random() * window.innerWidth;
    }
    context.globalAlpha = .42;
    context.fillStyle = "#ddbe8b";
    context.beginPath();
    context.arc(petal.x, petal.y, petal.size, 0, Math.PI * 2);
    context.fill();
  }
  context.globalAlpha = 1;
  requestAnimationFrame(animatePetals);
}

window.addEventListener("resize", resizePetals);
resizePetals();
requestAnimationFrame(animatePetals);
