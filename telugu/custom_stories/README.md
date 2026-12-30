# Your own Telugu video stories

## Where to paste your title and theme

1. [Open the story inbox for editing](https://github.com/sukanteswararao/youtube_bot/edit/main/telugu/custom_stories/001-your-story.txt).
2. Paste the following format, replacing the example with your title and theme. Telugu or English input is accepted.

```text
Title: The lost village well
Theme: A farmer and a clever child work together to help their drought-stricken village find water.
Parts: 6
```

`Parts` is optional (default 6, allowed 1–6). The bot writes the complete original Telugu story and saves the connected episodes before rendering. Each episode gets its own voiceover, animation, captions, title, description and relevant hashtags. The final episode resolves the story.

3. Click **Commit changes**, commit to `main`. For another story create `002-my-story.txt` (then `003-my-story.txt`, etc.) in this same folder. Alternatively paste a complete story without the Title/Theme fields to adapt it as one Short. Keep each file to 12,000 characters or less. Do not paste passwords, API keys, or private details into GitHub.

## Daily sequence and publishing

Once direct publishing is enabled, editing a text file triggers the workflow. One Short per IST calendar day; an active serial finishes before a new one starts. The bot resumes an in-progress custom story from the saved episode, not a newly generated plot. A queued custom story starts before the next new automatic serial. Submissions are processed in filename order, with content hashes preventing repeat uploads of identical text. If a video was published today, the queued submission waits. Keep previous files until all their episodes finish; editing a submission changes its content hash.

The daily workflow is scheduled for 19:00 IST. Generation and platform processing may delay public visibility. Publishing requires a fresh YouTube authorization and `DIRECT_PUBLISH_ENABLED=true`; see [setup](../README.md). To preview without publishing, run the workflow manually with all publish/verify switches unchecked and the receipt field blank. Keep submissions original or ones you have permission to adapt. The generated short may condense a long story.

To exercise title/theme generation without submitting or publishing anything, run the workflow with only `preview_theme` checked. It generates a bundled three-episode story and renders episode one; the `Telugu-Short` artifact includes the generated script and preview MP4. This does not change `telugu_state.json`.
