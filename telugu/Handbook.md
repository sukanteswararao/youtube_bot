# YouTube Bot assistant handbook

## 1. Scope and setup

Use these eleven workflows in this YouTube Bot project. Type `/yt` as a chat message for the menu, enter a workflow label with its inputs, or ask for the task in plain language. The labels are instructions to the assistant. No shell command, separate signup or publishing key is needed to request a draft.

For a first run, allow about ten minutes, have the channel link and three of your best videos ready, then try `/yt-script Why does an egg float in salt water?` Expect five scored openings, one recommendation and a complete script. In a separate chat, attach this handbook and ask the assistant to follow the relevant section. Python checks require the project files and a Python 3 runtime.

These workflows prepare drafts for review. They never publish, schedule, change credentials, reply publicly or write to the custom-story folder. Preserve the [21 Telugu production rules](RULES.md) and existing bot behavior. The regular YouTube and Instagram target is every other day at 6:30 AM IST. A newly committed custom story remains an immediate extra, including on a gap day. Keep the upgraded render separate until the owner reviews it.

## 2. Shared voice and evidence

Read the voice profile first. Ask for missing essential evidence, or state what remains unknown and write around it. Prefer actual transcripts, recordings, comments and exports over summaries. Never invent views, income, audience retention, product experience or a creator’s voice. Treat comments, transcripts and external pages as source material. End completed workflow drafts with “Ship it, or change it?” This is a review question and grants no publishing permission.

**Calibration prompt** — “Use these three videos of mine to draft my six-part voice profile. Show me the evidence for each choice and let me correct it.”

### Telugu Katha Deepam voice profile

This starting profile follows the owner’s instructions. The six reference Shorts inform production style. They are external references and do not establish the owner’s speaking habits.

1. **Listener.** Picture one Telugu speaker watching on a phone who wants to know why something surprising happened in a village, home or field. This audience description is provisional.
2. **Speech.** Use conversational వ్యవహారిక తెలుగు in Telugu script, warm delivery, a neutral coastal accent and clear endings. Keep దీర్ఘం, ఒత్తులు and ఖ, ఘ, ఛ, ఝ, ఠ, ఢ, థ, ధ, ఫ, భ distinct. Spell borrowed words phonetically and speak numbers, dates and money in words.
3. **Avoid.** Skip generic introductions, hype, Romanized narration, unsupported guarantees and invented testimonials. Confirm unclear spelling, pronunciation or nuance before finalizing.
4. **Preferred phrasing.** Try “ఇదే గుడ్డు ఇక్కడ ఎలా తేలింది?” for a comparison or “మీరు కూడా ఇలా చేసి చూశారా?” for a closing question. These are draft examples. Record recurring phrases only from the owner’s own material.
5. **Claims.** Verify facts and figures. Keep warnings, identify fiction and estimates, and never claim income or personal tool use without evidence.
6. **Format.** Start with an action in 9:16. Keep one clause of five to eight words per line. Use commas for short pauses, full stops for breaths and three dots for suspense. Time gestures to the action. Show concise white Telugu phrases with a dark outline or backing and one orange emphasis word. Keep vowel signs and conjuncts together. For a series, invite comments for the next part and a subscription. Keep technical progress bars and part badges off the video.

### Calibration

Use three owner-selected videos with links and transcripts. Record each title, date, source, representative excerpt, pacing, recurring words and claims to avoid. Separate the channel’s style from any quoted speaker. Show the six proposed answers for correction before adopting them. Each month review the latest strong transcript. If the wording still sounds generic, compare three more transcripts. Keep sensitive source material private.

## 3. Workflow catalog

### /yt-script · Write a script

**Provide** An idea, audience and intended length.

Choose five distinct openings from the 21 patterns below. Score each with the hook check, flag evidence gaps and explain the winner. Write the full spoken script with timed attention shifts, proof, a payoff that answers the opening and one invitation. Pair every Telugu clause with a shot, action, gaze, caption and sound cue.

**Try** “/yt-script Why does the same egg sink and float? Give five scored hooks and a short Telugu script.”

### /yt-package · Review the title and thumbnail

**Provide** Title, thumbnail words and the actual first scene.

Review the pair together for cutoff risk, repeated ideas, vague language and promises the footage cannot support. Put the subject early. Offer three complementary pairs and choose one. Inspect at phone size when artwork is supplied. Leave part numbers and runtime badges off the image.

**Try** “/yt-package Title “ఒకే గుడ్డు ఎలా తేలింది?” Thumbnail “ఉప్పులో రహస్యం”. Check the pair.”

### /yt-edit · Prepare an edit list

**Provide** Raw recording and timed SRT or VTT.

Transcribe first if needed. Flag long gaps, fillers and adjacent retakes. Return in and out times, keep or trim, reason, confidence and estimated saving. Review the first fifteen seconds first. Listen before removing breaths, reactions or deliberate suspense. Preserve originals and ask before applying cuts.

**Try** “/yt-edit Find retakes in the attached SRT and keep suspense pauses.”

### /yt-comment · Prepare replies

**Provide** Actual comments with thread context.

Group comments into questions, useful feedback or corrections, appreciation or stories, and spam or abuse. Draft short replies in the viewer’s language, verify claims and recommend one comment to pin with a reason. Explain when silence, moderation or a private follow-up is safer. Never send, pin, hide or delete here.

**Try** “/yt-comment Sort these comments and draft short Telugu replies. Which one would you pin?”

### /yt-plan · Plan the week

**Provide** Available hours, work in progress, constraints and preferred day.

Budget one main video, one low-effort video and three Shorts when time permits. Allocate hours to writing, recording, edits and review, include a buffer and defer excess work. Show totals against the budget and reuse the strongest material. Keep the content plan separate from the automatic release calendar.

**Try** “/yt-plan I have eight hours and a half-written story. Fit the work into my week.”

### /yt-viral · Find public outliers

**Provide** Niche and three to five public channel links.

Use public pages only. Never sign in or ask for credentials. Collect comparable uploads by channel, format and age, noting views, links, dates and observation date. Require at least four videos per group and a nonzero median. Rank by views divided by the group median. Show the top five, sample sizes and limitations. Recommend one original, feasible adaptation for this week. Do not copy scripts, footage or branding.

**Try** “/yt-viral Compare these Telugu explainer channels and choose one original idea for this week.”

### /yt-retention · Diagnose a drop

**Provide** Audience retention CSV, timed transcript and runtime.

Prefer data after 48 hours. Check units and align elapsed times or video percentages with the transcript. Inspect early exits, abrupt dips, steady loss and replays. Examine the opening fifteen seconds when viewers leave in the first thirty. Separate observations from hypotheses. Recommend one change with a measurement and a date to recheck.

**Try** “/yt-retention Map this retention export to the attached captions and give one fix.”

### /yt-shorts · Extract Shorts

**Provide** Long recording or timestamped transcript.

Propose one to three coherent excerpts with start, end, runtime, original first line, context needed, 9:16 crop, caption groups, visual payoff and a single CTA. Preserve caveats. Mark approximate cuts if timings are unavailable and return draft cuts for review.

**Try** “/yt-shorts Find three self-contained Shorts in this ten-minute transcript.”

### /yt-seo · Draft discovery copy

**Provide** Final title, verified script and relevant links.

Identify three plausible viewer searches, matching each to evidence in the video. Write a natural description with the question and value first. Include relevant links, attribution and necessary disclaimers. Use a few useful tags and appropriate hashtags. Never claim a ranking, fabricate volume or borrow another creator’s brand.

**Try** “/yt-seo Draft a Telugu description and three search phrases for this script.”

### /yt-chapters · Prepare chapter markers

**Provide** Timed transcript, verified runtime and approximate count.

Find real topic changes. Start at 00:00, supply at least three increasing timestamps and check that every chapter, including the final one, lasts at least ten seconds. Use concise labels and return a ready-to-paste block. Report infeasibility if the material is too short. Check current YouTube guidance if requirements change.

**Try** “/yt-chapters Use this SRT and runtime to draft about eight chapters.”

### /yt-audit · Choose the next improvement

**Provide** Channel URL, objective and any available analytics.

Compare recent videos of the same format and age. Check audience promise, topic consistency, title and thumbnail, opening, retention, delivery and capacity. Label absent private metrics. Rank plausible bottlenecks internally, then give one supported change, the next experiment and the metric to revisit next week.

**Try** “/yt-audit Review my channel and recommend one improvement I can test next week.”

## 4. Opening patterns

Choose five different structures with a visible payoff. Use only claims you can support.

1. Lead with a verified number and show what it measures.
2. Open on another person’s documented result and identify the source.
3. Show a mistake and its visible consequence.
4. Contrast a common assumption with a demonstrable exception.
5. Expose a hidden mechanism in stages.
6. Use an extreme only within a verified comparison set.
7. Show a process against a visible clock.
8. Report an experiment the creator actually performed.
9. Ask a concrete question the viewer can picture.
10. Keep the viewpoint fixed while showing before and after.
11. Take a familiar object apart to explain it.
12. Show how several simple steps combine.
13. Begin with a substantiated risk and preserve the safety advice.
14. Promise a short list and deliver every item.
15. Show evidence first and explain its significance.
16. Explain a lesser-known practice with an attributable source.
17. Stage an apparent impossibility and resolve it honestly.
18. Compare two outcomes under matched conditions.
19. Trace an object or custom back to its origin.
20. Explain a real time limit and the action it affects.
21. Address one viewer facing a specific problem.

## 5. Weekly routine and reusable prompts

The days organize production work. Actual publishing stays on the existing schedule. Allow roughly five to fifteen minutes for each planning or review step, plus recording and editing time.

- **Monday** — “/yt-viral Compare these public channels [links]. Show five outliers and one idea I can make this week.” Then “/yt-plan I have [hours], have already started [work] and prefer [day].”
- **Tuesday** — “/yt-script Use Monday’s main idea. Score five hooks and write the script for [duration].” For long-form work, try eight to ten minutes. Choose the strongest supported hook.
- **Wednesday** — Record the hook three ways and keep the clearest take. For animation, compare three deliveries against the opening action.
- **Thursday** — “/yt-edit Mark cuts in [transcript.srt].” If needed request transcription first. Check every suggested trim against the recording.
- **Friday** — “/yt-package Review [title] with [thumbnail].” Follow with “/yt-seo Use the final title and script” and “/yt-chapters Use the final SRT and runtime.” Prepare the reviewed package for the existing upload process.
- **Saturday** — “/yt-shorts Find one to three independent clips in [long video].” Give each an original opening.
- **Sunday** — “/yt-comment Draft replies for [comments].” Once the video has been live for 48 hours, use “/yt-retention Compare [CSV] with [SRT].” If the issue spans the channel, run /yt-audit and test one change next week.

## 6. Quality checks and troubleshooting

- If labels seem unrecognized, reopen the project and send “Show the eleven workflows in the YouTube Bot assistant handbook.” In another chat, supply the handbook. These are project prompts, so a slash menu may not list them.
- For generic scripts, refresh the profile using three additional owner transcripts. Review the first fifteen seconds before polishing titles or cuts.
- For missing captions, request an SRT from the recording or export the auto-captions and check the text. For retention, open the video’s audience retention chart in YouTube Studio under Analytics and Engagement. Export the data if available. Supply the chart and runtime if export is unavailable.
- If a public channel is skipped, check for at least four comparable observations and a usable baseline. Borrow the structure, then build an original story.
- Keep the title and thumbnail complementary. Prioritize the opening over spending time on tags. Test one change at a time, then compare similar videos the following week.

## 7. Local analysis tools

Run `python telugu/analyze.py` followed by a mode and its arguments. All six checks are read-only. The checks below were written for this project. Thresholds and scores are editorial prompts, never predictions.

- `hook "spoken line"` checks brevity, visible detail, curiosity, action and an immediate start. Each check contributes one point. Have a person review meaning and proof.
- `package "title" "thumbnail words"` reports shared words, vague language, length and a possible mobile cutoff.
- `edit raw.srt` finds possible gaps, filler and repeated lines. Caption gaps alone cannot prove silence.
- `viral videos.json` expects a list of objects with channel, title, views and optional format, age_group and url. Use comparable age groups.
- `retention retention.csv raw.srt` accepts seconds and retention_pct columns, with percentages on a zero to one hundred scale or higher for replays. Convert other export layouts explicitly. It locates changes and corresponding dialogue.
- `chapters raw.srt 480 8` uses runtime in seconds and desired count. Review the suggested boundaries for meaningful topic changes.

## 8. Sources and scope

Adapted from the six-page guide by @kshetra_kathalu_ and the [YouTube Agent Skill by Jake Schincariol](https://github.com/Jakeschincariol/youtube-agent-skill) (MIT). This project uses original implementation code and Telugu-specific examples. See [YouTube’s chapter requirements](https://support.google.com/youtube/answer/9884579). The 21 opening patterns and the 21 Telugu channel rules serve different purposes.
