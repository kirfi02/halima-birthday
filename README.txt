HALIMA — A LITTLE SOMETHING FOR YOU

A six-scene birthday experience for Halima Musa, made with Python and
Pygame CE. The supplied photograph is shown as provided; it is not retouched.

REQUIREMENTS
- Python 3.10 or newer (tested with Python 3.14)
- pygame-ce 2.5.8 or newer

INSTALL
python -m pip install -r requirements.txt

RUN
python halima_romantic_experience.py

JOURNEY
- Open the invitation and continue through the welcome, letter, message cards,
  portrait, and final birthday wish.
- Choose any scene from the progress markers. Use Back and Next to move through
  the experience, or Replay to start again.
- The letter unfolds and its words appear gradually. Click a card to reveal its
  message.

CONTROLS
- Left/Right arrows, Space, or Enter: previous/next scene
- F: toggle fullscreen
- M: toggle the bundled soft romantic instrumental
- S: toggle interface and letter-typing sounds
- Esc: open or dismiss the gentle goodbye screen
- Click Close on that screen or close the window to exit
- Mouse wheel: scroll through the letter on shorter screens

ASSETS
- Keep halima_photo.webp beside this script. A placeholder is shown if it is
  missing or cannot be read.
- An original soft piano-and-pad instrumental is bundled at
  assets/ambient.wav and starts quietly with the experience. Use the Music
  control or press M to mute or resume it. The file is a locally generated,
  royalty-free composition; audio-device problems do not prevent the experience
  from running.
- Serif and sans-serif system fonts are selected automatically, with Pygame's
  default font as a fallback.

WEB VERSION
The project also includes a responsive clickable web edition:
- index.html
- styles.css
- app.js
- halima_photo.webp
- assets/ambient.wav

PREVIEW LOCALLY
python -m http.server 8080

Then open http://localhost:8080

DEPLOY A PUBLIC LINK
Upload the entire project folder to a static host, or publish this folder with
GitHub Pages, Netlify, Vercel, or Cloudflare Pages. Do not upload the portrait
to an account or service that is not intended to remain private. The web
host will provide the public clickable URL.
