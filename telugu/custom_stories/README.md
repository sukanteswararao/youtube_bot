# Your own Telugu video stories

## Where to paste your title and theme

1. [Open the story inbox for editing](https://github.com/sukanteswararao/youtube_bot/edit/main/telugu/custom_stories/001-your-story.txt).
2. Paste the following format, replacing the example with your title and theme. Telugu or English input is accepted.

```text
Title: The lost village well
Theme: A farmer and a clever child work together to help their drought-stricken village find water.
Parts: 8
```

`Parts` is optional (`auto` chooses a suitable count; explicit counts 1–20, including 6, 7 and 8). The bot writes the complete original Telugu story and saves the connected episodes before rendering. Each episode gets its own voiceover, animation, captions, title, description and relevant hashtags. The final episode resolves the story.

3. Click **Commit changes**, commit to `main`. For another story create `002-my-story.txt` (then `003-my-story.txt`, etc.) in this same folder. Alternatively paste a complete story without the Title/Theme fields to adapt it into as many connected Shorts as the story needs (up to 20 per submission). Keep each file to 12,000 characters or less. Do not paste passwords, API keys, or private details into GitHub.

## Publishing schedule

Once direct publishing is enabled, a committed new text submission triggers immediate cloud generation and publishing of its first episode, even if a regular Short has already been published that day. Only a new content hash can create this extra upload. An existing story pauses safely and resumes from its saved episode. A new first episode can publish even on a rest day. Later episodes use regular slots at least two calendar days apart. A standalone story may fill a regular slot if the next part is too early. All nonfinal episodes include a spoken Telugu CTA for the next part, subscription and following. Final episodes invite comments and subscription/following.

The workflow checks daily at 6:30 PM IST and starts regular uploads every other day from December 31, 2026. Extra stories do not shift this schedule. Generation and platform processing may delay public visibility. Publishing requires a fresh YouTube authorization and `DIRECT_PUBLISH_ENABLED=true`; see [setup](../README.md). To preview without publishing, run the workflow manually with all publish/verify switches unchecked and the receipt field blank. Keep submissions original or ones you have permission to adapt. The generated short may condense a long story.

To exercise title/theme generation without submitting or publishing anything, run the workflow with only `preview_theme` checked. It generates a bundled three-episode story and renders episode one; the `Telugu-Short` artifact includes the generated script and preview MP4. This does not change `telugu_state.json`.
