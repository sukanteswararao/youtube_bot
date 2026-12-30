# Telugu Story Bot

Original Telugu animated stories with voiceover, captions, descriptions and relevant hashtags. Supports a daily serial, personal story submissions, and coordinated YouTube Shorts / Instagram Reels publishing.

## Start here

- [Submit a title and theme or your own story](telugu/custom_stories/README.md): edit [the story inbox](https://github.com/sukanteswararao/youtube_bot/edit/main/telugu/custom_stories/001-your-story.txt) or create another `.txt` file. Choose 1–6 connected episodes, one Short per day; an already-started story finishes first.
- [Set up publishing and credentials](telugu/README.md): reconcile previous scheduled uploads and enable direct publishing only when ready.
- Run local tests: `python -m unittest discover -s telugu -p 'test_*.py'`.

The workflow stores publication receipts and halts on ambiguous results to prevent duplicate uploads. No API keys or rendered media belong in this repository.
