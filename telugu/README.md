# తెలుగు కథలు

## Scheduled story ideas

Keep global effects under `[*]` in [visual_keywords.txt](visual_keywords.txt).
Each Telugu heading in brackets supplies a story idea. List its effects underneath.
After two ordinary uploads, the next available regular slot uses one randomly
chosen unused heading. Extra posts do not count. Custom stories take priority.
The series resumes at the same episode, and an exhausted list leaves the series running.
The full heading controls the visuals even when the generated screen title is shorter.
Only a completed publication marks the idea used. Editing this file alone never posts.

## Custom story and migration to automatic publishing

- Add your own story in [custom_stories](custom_stories/README.md). One `.txt` file is one submission. Paste `Title:`, `Theme:` and optional `Parts: 1-20` (or `Parts: auto`) to generate an original connected Telugu series, or paste a full story to split it according to its length. New custom submissions publish immediately, even as an extra upload on an already-published day; previously active serials resume safely. Following episodes use regular slots at least two calendar days apart.
- To test the voice and animation on a complete original farmer story, run Actions with `preview_farmer` checked, `publish` unchecked, and `record_youtube_id` blank. An optional cloud preview artifact is retained for one day; downloading it is not required. This example is not added to the publication queue or serial state.
- The animation uses deterministic story-specific casts and episode-specific outfits. Dialogue lip movement follows speech; contextual poses (walking, reacting, sowing, sharing water/seeds, rain, harvesting) and camera framing are driven by each story line. Recurring characters retain their face and hair across episodes.
- The Upload-Post allowance is independent of the native YouTube Data API. Native API publishing needs a fresh OAuth credential with both `youtube.upload` and `youtube.readonly`, and the bot checks that it belongs to [Telugu Katha Deepam | తెలుగు కథా దీపం (@telugukathadeepam)](https://www.youtube.com/@telugukathadeepam) using the permanent channel ID `UCgT5yWxr8vuWoQLSJkF2zEw`.
- Before enabling native publishing, resolve **all** pending/scheduled Upload-Post uploads. For each already-public pilot episode, run the GitHub Actions workflow with `publish` unchecked and paste its YouTube video ID in `record_youtube_id`, in episode order. The bot verifies the existing public video's title and channel, advances the serial, and never uploads during that import. If a future episode is still queued elsewhere, do not enable the native workflow yet.
- Run the workflow manually with only `verify_youtube` checked to test the authorized channel without uploading. Only after this succeeds and old uploads are reconciled, set the repository Actions variable `DIRECT_PUBLISH_ENABLED` to `true`. Keep `POST_TARGETS=youtube` until the Instagram credentials and account are verified. Run the workflow with only `verify_instagram` checked; it confirms @sumath.gsa and reads the publishing quota. Only after successful verification use `POST_TARGETS=youtube,instagram`. Meta Facebook Login for Business requires a professional Instagram account linked to a Page, with an authorized Page access token and publishing permissions. Use GitHub Actions secrets `IG_USER_ID` and `IG_ACCESS_TOKEN`, never paste tokens in chat or source code. Old YouTube-only episodes are not automatically reposted/backfilled.
- The same run uploads the same rendered MP4 to both configured platforms. It prepares the Instagram container before attempting YouTube; publication requests follow in close succession, but processing delays mean exact simultaneous public visibility cannot be guaranteed.
- The state file records a durable reservation and platform-specific receipts. A lost/ambiguous receipt stops the workflow: inspect **both** platforms before deciding whether an operation succeeded. Do not clear `pending` or retry the entire run blindly. The bot recovers a confirmed public YouTube-only receipt without uploading again. Never recreate a video already confirmed public.
- The workflow checks the date at 6:30 PM IST each day. Regular Shorts and Reels run every other day from December 31, 2026. Manual regular publishing respects the same date and earliest start time. New custom submissions trigger an immediate extra first episode without changing the schedule.

ప్రివ్యూ కోసం ప్రాజెక్ట్‌లోని `run_daily.bat` తెరవండి. చిట్టి, తాతల మొదటి కథ ఆరు భాగాలు కనిపిస్తాయి. పరికరంలో తెలుగు గొంతు లేకపోతే అక్షరాలు మాత్రమే కనిపిస్తాయి. ప్రివ్యూ మీ ఛానల్‌కు ఏదీ పంపదు.

## ప్రచురణ

రెండు రోజులకు ఒకసారి భారత కాలమానం ప్రకారం ఉదయం ఆరున్నర గంటలకు GitHub Actions పని మొదలుపెడుతుంది. వీడియో తయారీ, అప్‌లోడ్‌కు అదనంగా సమయం పడుతుంది. ఒక భాగం విజయవంతంగా అప్‌లోడ్ అయితేనే తదుపరి భాగం వస్తుంది. ఆరవ భాగం తర్వాత కొత్త కథ మొదలవుతుంది. పాత ఇంగ్లీష్ వీడియోలను ఇది మార్చదు.

1. బహిర్గతమైన పాత టోకెన్‌ను [Google ఖాతా](https://myaccount.google.com/connections)లో రద్దు చేయండి. పాత API కీలను ఆయా సేవల్లో రద్దు చేసి కొత్తవి తీసుకోండి. కొత్త OAuth Desktop client JSON ఫైల్‌ను ప్రాజెక్ట్ బయట ఉంచండి.
2. ప్రాజెక్ట్ ఫోల్డర్ నుంచి `venv\Scripts\python.exe telugu\authorize.py "C:\path\new-client.json"` నడపండి. సరైన ఛానల్ ఉన్న ఖాతాను ఎంచుకోండి. వాడుకరి హోమ్ ఫోల్డర్‌లో రూపొందిన `youtube-telugu-authorized.json`లోని వివరాలను GitHub Actions రహస్యంగా మాత్రమే ఉంచండి. ఏ కీని చాట్‌లో, కోడ్‌లో లేదా కమిట్‌లో పెట్టకండి.
3. [Actions secrets](https://github.com/sukanteswararao/youtube_bot/settings/secrets/actions)లో కొత్త `YOUTUBE_TOKEN_JSON`, `GEMINI_API_KEY` పెట్టండి. కొత్త `ELEVEN_API_KEY` ఐచ్ఛికం. అది లేకపోతే తెలుగు న్యూరల్ వాయిస్ వాడుతుంది. పాత నమ్మదగిన Actions secret `TOKEN_PICKLE_BASE64`కు మద్దతు ఉంది. కొత్త JSON పెట్టాక పాత రహస్యాన్ని తొలగించండి. తెలుగు గొంతుల కోసం `VOICE_M`, `VOICE_F`, `VOICE_N` వేరియబుల్స్‌లో మీకు అందుబాటులో ఉన్న ElevenLabs గొంతుల గుర్తింపులు ఇవ్వొచ్చు.
4. స్థానిక కాపీలోని `Start-Telugu.bat` నడిపితే ఈ బాట్ రిపోజిటరీకి మాత్రమే కొత్త షెడ్యూల్ పంపుతుంది. GitHubలో workflow మార్చే అనుమతి కావాలి. ఇది తాజా కాపీలో పని చేస్తుంది. మీ స్థానిక మార్పుల్ని పంపదు. పాత రహస్య ఫైళ్లను ప్రస్తుత GitHub సంచిక నుంచి తీసేస్తుంది. పాత చరిత్ర మారదు. కొత్తగా క్లోన్ చేసిన కాపీని తదుపరి మార్పులకు వాడండి.
5. [Actions](https://github.com/sukanteswararao/youtube_bot/actions)లో తెలుగు కథలు ఎంచుకుని ప్రచురణ ఎంపిక ఖాళీగా ఉంచి నడిపితే నమూనా MP4 వస్తుంది. ప్రచురణ ఎంచుకుంటే ఆ రోజు భాగం పబ్లిక్‌గా పంపుతుంది. ఛానల్ సాధారణ ప్రేక్షకుల కోసం అనే సెట్టింగ్ వాడుతున్నాం. మీ కంటెంట్ ప్రత్యేకంగా పిల్లల కోసమైతే ప్రచురణకు ముందు ఆ సెట్టింగ్ మార్చండి.

## Cloud-only rendering

`run_daily.bat` now opens GitHub Actions, and the CLI refuses local media generation. A cloud runner creates temporary MP3/WAV/MP4 files and uploads directly to the platforms. Normal publishing does not store an artifact. Manual preview-only runs retain a cloud artifact for one day; no automatic laptop download. Existing local media is not deleted.

## కథల క్రమం

మొదట మూసిన బడి గంట, ఆ తర్వాత రామాయణం, పల్లె కథ, దశరథ్ మాంఝీ, మహాభారతం, కొత్త జానపద గేయం, పల్లె కథ, జాదవ్ పాయెంగ్. నిజ సంఘటనలకు రెండు ఆధారాలు ఉన్నాయి. అవి అయిపోయాక వాటి స్థానంలో కల్పిత కథలు వస్తాయి. ఆధారాలు, స్క్రిప్టులు వరుసగా stories.py, real.txtలో ఉన్నాయి. గేయాల కోసం కొత్త పద్యాన్ని స్వరాలకు అనుగుణంగా మార్చుతుంది. సహజ గాయకుడి గొంతుతో సమానంగా ఉంటుందని హామీ లేదు.

## సమస్య వస్తే

`telugu_state.json`లో ప్రస్తుత కథ, భాగం, ప్రచురించిన రోజు, చివరి వీడియో వివరాలు ఉంటాయి. పని ఆగి `pending` ఉంటే ముందుగా YouTube Studioలో వీడియో ఉందో చూడండి. లేకపోతే మాత్రమే `pending`ను null చేసి మళ్లీ నడపండి. ఇప్పటికే వీడియో ఉంటే ఆ రోజు, వీడియో గుర్తింపు, తర్వాతి భాగం క్రమం సరిచూసి స్థితి మార్చాలి. `index` సున్నా నుంచి మొదలవుతుంది. ఆరవ భాగానికి కథ పూర్తయ్యే లెక్క కూడా మార్చాలి. ఫైల్ మొత్తాన్ని తొలగిస్తే తొలి భాగం మళ్లీ వస్తుంది.

పరీక్షలు నడపడానికి `py -m unittest discover -s telugu` వాడండి. పూర్తి రెండరింగ్‌కు Python 3.11, requirements.txt, Node 22, @napi-rs/canvas 0.1.100, FFmpeg, FFprobe, Noto Sans Telugu లేదా Nirmala UI అవసరం.
