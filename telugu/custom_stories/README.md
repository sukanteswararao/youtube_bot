# Your own Telugu video stories

1. Open the `001-your-story.txt` file in this folder on GitHub and click the pencil icon.
2. Paste only your story (Telugu or English), then commit to `main`. Do not include passwords, personal details or API keys. Anyone can see the text if the repository is public.
3. For a second story, add a new file here such as `002-my-story.txt`. Keep earlier files until they are confirmed published. Use UTF-8 plain text, at most 12,000 characters. An empty file is ignored.

When direct publishing is enabled, a new or edited text file triggers the workflow. The bot adapts it to one short in Telugu, generates animated video and voiceover, and uses the same MP4 for each configured platform. If a video has already been published that day, the story waits for the next daily run. Custom stories have priority over the normal serial and do not advance its episode number. Stories are queued in filename order; identical text (ignoring whitespace) is published only once. Changing the content of a previously submitted story constitutes a new submission; use a separate file for new stories.

Publishing is disabled until the existing Upload-Post queue has been reconciled and `DIRECT_PUBLISH_ENABLED` is set to `true`. For a test without publishing, run the workflow manually with `publish` unchecked. Keep stories original or ones you have permission to adapt. The generated short may condense a long story.
