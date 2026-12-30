# short-film

This project makes Hindi story videos for the YouTube channel **Kahaniverse**. It runs on free cloud machines, so no
computer has to stay on. You approve each video on Telegram before it goes public.

One video a day, tall 9:16 for YouTube Shorts and Instagram Reels, with a cloned voice and 3D animated pictures. Two minutes long, because a Short may be three at most.

## Kinds of stories

| Name in `plan.json` | Story |
| --- | --- |
| `betrayal` | someone trusted breaks the trust |
| `amiri-garibi` | a rich life and a poor life meet |
| `mehnat` | a poor person rises by honest hard work |
| `zid` | a stubborn habit or secret, explained at the end |
| `pyar` | love and sacrifice |

## How a video is made

```mermaid
flowchart LR
    P[plan.json] --> W[Cloudflare worker]
    W --> S[Story]
    S --> G[Voice and pictures on GPU]
    G --> C[Each chapter rendered]
    C --> J[Join and quality check]
    J --> D[Google Drive]
    D --> T[Telegram: Yes or No]
    T --> Y[YouTube]
```

1. **Story.** `documentary/story.py` writes 4 to 6 chapters. The voice reads Hindi script and the screen shows the same
   words in Roman Hinglish. It looks up which titles of this kind people click on YouTube, thinks of six ideas and takes
   the one whose end is hardest to guess. An editor pass then cuts what is dull.
2. **Voice and pictures.** VoxCPM2 speaks. The narrator has the owner's own voice, and every person of the story has a
   voice made for them. FLUX.2 klein draws each person once, then draws every scene from that portrait, so faces and
   clothes stay the same. Gemini looks at each picture and a wrong one is drawn again.
3. **Render.** Every chapter is rendered on its own machine at the same time. The picture sits in a card, the question
   of the story stays on top, and the spoken word lights up below.
4. **Join.** The chapters are put together. 15 quality checks run on the film, then the title, description, tags and
   thumbnail are made.
5. **Telegram.** Yes gives the video the next publish time, 11:00 AM New York (9:30 PM India in winter). No asks what
   is wrong.

## What you need

- Python 3.11
- A Kaggle account with a verified phone (free GPU)
- A Cloudflare account (free worker)
- A Google Cloud project with the YouTube Data API and the Drive API turned on
- A Telegram bot
- A Gemini API key and a Hugging Face token

## Setup

```bash
git clone https://github.com/saniyawahid786-design/short-film.git
cd short-film
python3.11 -m venv .venv-login
.venv-login/bin/pip install requests python-dotenv kaggle google-auth-oauthlib
cp .env.example .env
```

1. Fill in `LLM_API_KEY`, `HF_TOKEN` and `CONTACT` in `.env`.
2. Put these files in a folder named `secrets/`:

| File | What is in it |
| --- | --- |
| `kaggle.json` | the Kaggle API token |
| `cloudflare.env` | `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` |
| `telegram.env` | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` |
| `google.json` | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN_YOUTUBE`, `GOOGLE_REFRESH_TOKEN_DRIVE`, `GOOGLE_REFRESH_TOKEN`, `DRIVE_FOLDER_ID` |

3. Put 10 to 15 seconds of the narrator's voice, with no music, in `assets/my_voice.wav`, and the words
   said in it, in Hindi script, in `assets/my_voice.txt`. With the words, calm lines keep the pace and pitch of the clip.
4. Put music in `assets/music/<mood>/` and sounds in `assets/sfx/<name>/`. Without them simple sounds are made.
5. Write `plan.json`:

```json
{"days": [{"day": 1, "title": "Amma Ne Apne Kangan Kyun Bech Diye", "subject": "pyar | a mother sells her bangles for her son's exam", "minutes": 2}]}
```

## Start it

```bash
.venv-login/bin/python cloud.py worker    # put the worker on Cloudflare
.venv-login/bin/python cloud.py smoke     # one short test film through every stage
```

When the test film passes, its code becomes the code of the daily videos. Then on Telegram send `/settings`, answer all
the questions, and send `/resume`.

## Telegram commands

| Command | What it does |
| --- | --- |
| `/status` | what is running now |
| `/resume`, `/pause` | start or stop the daily videos |
| `/next`, `/day N` | make the next story, or story N, now |
| `/ready` | show the videos that wait for Yes or No |
| `/settings` | choose the upload settings |
| `/undo` | take back the last Yes |
| `/perday N`, `/starthour H` | videos a day, and the hour the day begins in India |

## Change the code

1. Push the change to `main`.
2. Run `cloud.py deploy`. It brings the code from GitHub, keeps your keys and `plan.json`, runs the tests, and puts the old
   files back if a test fails. The tests need `pip install -r requirements.txt`.
3. Run `cloud.py smoke`. The daily videos keep the old code until the test film passes.

```bash
python -m unittest discover tests
node --test cloud/cloudflare/worker.test.mjs
```

## Main files

| Path | What it is |
| --- | --- |
| `documentary/story.py` | writes the story |
| `voice.py`, `align.py` | the voice and the time of every word |
| `visuals.py`, `kaggle_gpu.py` | picture styles and drawing |
| `make.py`, `render.py`, `sound.py` | the edit, the card layout, the music |
| `qa.py`, `meta.py` | quality checks, title, description and tags |
| `cloud.py`, `cloud/` | Kaggle stages, Drive, YouTube and the worker |

The older history documentary tools (`documentary/research.py`, `documentary/write.py`, `studio.py`) are still here. The stories
do not use them.

## Not in this repository

Keys, `plan.json`, the voice, music, sound effects and finished videos. They stay on your computer.
