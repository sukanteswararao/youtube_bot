# Telugu Story Bot

Original Telugu animated stories with voiceover, captions, descriptions and relevant hashtags. Supports a serial every other day at 6:30 PM IST, personal story submissions, and coordinated YouTube Shorts / Instagram Reels publishing.

## Start here

- [Submit a title and theme or your own story](telugu/custom_stories/README.md): edit [the story inbox](https://github.com/sukanteswararao/youtube_bot/edit/main/telugu/custom_stories/001-your-story.txt) or create another `.txt` file. Choose 1–20 connected episodes or `Parts: auto`. New submissions trigger immediate publishing, including on rest days. The first episode is an extra Short and does not move the regular schedule.
- [Set up publishing and credentials](telugu/README.md): reconcile previous scheduled uploads and enable direct publishing only when ready.
- Run code-only local tests: `python -m unittest discover -s telugu -p 'test_*.py'`.

The workflow stores publication receipts and halts on ambiguous results to prevent duplicate uploads. No API keys or rendered media belong in this repository.
