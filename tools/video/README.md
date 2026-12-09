# Tutorial videos

Every agent from Series 2 on ships with a short tutorial video: 30 to 60 seconds that show what the
tool does and how to use it, ending with where to get it. Readers told us they could not see how the
tools work or where to find the prompt. The video answers both before they open anything.

## The feeling we are after

Think of how Apple introduces a product: the product does the talking, and everything else gets out of
its way.
- **One idea per scene.** A headline of three to five words ("It finds. You decide."), one sentence of
  narration, one thing happening on screen.
- **The real tool, close up.** No mock-ups. The camera glides in on the part that matters, and the type
  is large enough to read on a phone. The tool is shown at phone width, so its own mobile layout fills
  the frame.
- **Calm.** A steady voice, short sentences, smooth easing, plenty of white space, one accent colour.
  Nothing flashes or bounces.
- **The user is in charge.** The cursor makes the decisions the accountant makes. The narration says
  that the tool decides nothing for you.
- **Works muted.** Most people watch LinkedIn videos without sound, so the narration is also on screen
  as a caption, and an `.srt` file is made for LinkedIn's captions.
- **Ends with the way in.** The last card says how to get the tool in three steps and shows the exact
  folder path in the repository, because "where is the prompt?" was the question readers asked most.

## The shape (about 45 to 55 seconds)

1. Title card: the problem in the tool's own words.
2. Give the files: file chips fly into the drop boxes.
3. What it found: the verdict, close up.
4. You check: what was read.
5. You decide: the cursor makes one or two decisions.
6. One more thing it catches.
7. The result: the proof, close up.
8. Free, private, rebuildable.
9. Get it in three steps, with the folder path.

## Making one

Each episode has `video/storyboard.js`: the scenes, with narration, headline, camera target (a CSS
selector in the tool) and cursor actions. Then:

```bash
pip install kokoro-onnx soundfile
```

```bash
cd tools/video/models && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

```bash
node tools/video/make-video.js record-to-report/02-why-wont-the-bank-rec-tie/video/storyboard.js
```

It writes `tutorial.mp4` (1080 x 1350, the 4:5 shape LinkedIn's feed shows largest on a phone),
`tutorial.srt` and `poster.jpg` next to the storyboard. A run takes about a minute and a half.

- `director.html` is the stage: headline, caption, a browser window with the real tool in it, the
  cursor, and the title and end cards.
- `make-video.js` runs the tool on the sample client, moves the camera and the cursor, and photographs
  every frame (30 a second), so the motion is smooth and the same on every run. It then adds the
  narration and encodes the video.
- `tts.py` makes the narration on this computer with Kokoro, an open-source voice model (Apache 2.0).
  Nothing is sent to a speech service. The default voice is `af_heart`; others (for example
  `am_michael`) are set in the storyboard. To use a recorded human voice instead, replace the
  `vo-NN.wav` files.

The first scene must be the title card with the question the tool answers. LinkedIn uses the
video's first frame as the cover in the feed, so the first card is shown fully from frame 0 (it does
not fade in). Check it: `ffmpeg -i tutorial.mp4 -frames:v 1 first.jpg`.

Check before posting: watch it once with sound and once muted. Each caption should match what is on
screen, the cursor should land on what it clicks, and every number should be readable on a phone.
