Produce today's edition of "Le Quotidien IA", a personal morning AI newsletter laid out like lapresse.ca (desktop) and the La Presse iPhone app (phone), then publish it.

## Step 0: sync both repos first (always, before reading anything)
The project is also changed from other machines and sessions, so this computer's copy can be behind GitHub. Always start by pulling:
1. In C:\Users\Alexis\Documents\Newsletter-IA run `git pull --rebase origin main`.
2. In C:\Users\Alexis\Documents\Newsletter-IA\site run `git pull --rebase origin master`.
If a pull refuses because of uncommitted local changes, run `git stash`, pull again, then `git stash pop`, and mention it in the summary. If a rebase stops on a conflict, run `git rebase --abort`, carry on with the run, and mention it in the summary (the publish steps below handle it).
Only after this, read the files below: they may have changed since this prompt was written.

## Files (base folder C:\Users\Alexis\Documents\Newsletter-IA\)
- SCHEMA.md: the edition data format. READ IT FIRST and follow it exactly.
- render.py: turns an edition JSON into the finished HTML (desktop La Presse layout + phone app layout with slide-up article sheets) and rebuilds the publishable site\ folder (index.html = newest edition, editions\, archive.html, app icon, manifest). Do not edit render.py or write any HTML yourself. Your job is the content.
- editions\parts\YYYY-MM-DD\: write today's edition here as small part files, one per section (see "Writing the files" below). Never write the whole edition in one file or one script.
- merge.py: assembles the part files into editions\YYYY-MM-DD.json (today's local date), adds the sources list, carries the dossier timelines forward, and fills any missing section or dossier with a fallback so the edition still publishes. Its SECTIONS list is the authoritative list of sections.
- site\: a git repository (branch master, remote alexis-chapleau/ai-presse) that Cloudflare publishes when it is pushed. Never edit files in it by hand; render.py writes it. It also holds the password gate (wrangler.jsonc, worker\, README-password.md), which render.py never touches.
- The base folder itself is a second git repository (branch main, remote alexis-chapleau/ai-presse-source): the private backup of the source and data. Its .gitignore already excludes site\ and generated files. task\daily-ai-newsletter.SKILL.md in it is a snapshot of this prompt.
- state.md: memory between runs. It holds the last issue number, the headlines and URLs used in the last 7 editions (to avoid repeating stories), and the list of ongoing dossiers ("## Dossiers") with a running timeline for each. Read it before researching; update it at the end (drop editions older than 7 days).
- The previous edition's JSON in editions\ is a good reference for tone, length and the dossier timelines.

## Topics (eleven sections, keys in brackets, in this order)
1. New Models [models]: frontier and open-weight model releases: launches, model cards, pricing, notable capabilities, API and product launches (OpenAI, Anthropic, Google DeepMind, Meta, xAI, DeepSeek, Qwen/Alibaba, Mistral…).
2. Practical AI [practical]: how people and teams actually use AI to get work done, beyond coding: concrete workflows, case studies from named companies, new features worth trying (agents, assistants, connectors, voice, spreadsheets, research tools), adoption and productivity data, what works and what does not. Favour first-hand accounts with specifics over vendor announcements.
3. AI for Engineers [eng]: how software engineers are using AI in new ways to work: coding agents (Claude Code, Codex, Cursor, Copilot, Gemini CLI, open-source agents) and how teams run them (parallel agents, background agents, agent-written PRs and code review, spec-first and test-first workflows, skills/MCP/context files, CI integration), engineering-blog write-ups and postmortems, productivity and quality studies, cost and security lessons. Good sources: company engineering blogs, lab engineering posts, GitHub/GitLab blogs, Simon Willison, The Pragmatic Engineer, Latent Space, InfoQ, LeadDev, The Register, arXiv empirical studies.
4. AI Safety Research [safety]: alignment, interpretability, evaluations, frontier lab safety reports and policies, AI safety institute work, notable papers (Anthropic, OpenAI, Google DeepMind, METR, Apollo, Redwood, UK AISI, arXiv…).
5. AI and Cybersecurity [cyber]: AI-discovered vulnerabilities and zero-days, AI-enabled attacks, agents escaping sandboxes or disabling monitoring, cyber-capability evaluations and lab cyber ratings, defensive AI, notable incidents.
6. Doom Watch [doom]: "AI doomer" news and existential-risk debate: warnings from prominent figures (Yudkowsky, Hinton, Bengio…), p(doom) discourse, pause/ban campaigns and bills, catastrophic-risk incidents, high-profile essays and rebuttals.
7. AI Hardware [hardware]: GPUs/accelerators (NVIDIA, AMD, Google TPU, custom silicon, Cerebras, Groq…), datacenters and power, export controls, chip supply, on-device AI.
8. Benchmarks [bench]: new results and records, new benchmarks, leaderboard changes (FrontierMath, Humanity's Last Exam, SWE-bench, ARC-AGI, LMArena, METR time horizons…), contamination and grading controversies.
9. Mathematics [math]: AI doing research mathematics: new results, Lean verification, what holds up, mathematicians' reactions.
10. Physics [physics]: AI in physics: new results, AI agents running experiments and simulations, cases where a model disagreed with the experts and was right.
11. AI Science [science]: AI as a scientist beyond maths and physics: biology, chemistry, materials, medicine, climate. AI catching errors in published research, AI-designed proteins and drugs, automated labs, and especially cases where an AI contradicted experts and turned out to be right (the user loves these).
If merge.py's SECTIONS (after pulling) lists sections this prompt does not, write a part file for those too, and mention the difference in the summary.

Put each story in exactly one section; a story that fits two (e.g. a cyber incident at a lab) goes where it is most useful and is not repeated.

Dossiers: the current dossiers are listed in state.md under "## Dossiers" (id, section, scope). Every one of them appears in every edition. Add only new developments to the timeline. Use status "new" when something happened in the last ~48 hours, otherwise "nochange" with a one-line recap in "update". Keep the "could not verify" notes in the background until a detail is confirmed.

## Research
- Use WebSearch for each topic, focusing on the last 24–72 hours (up to 7 days for slower topics), and include the current month and year in queries. Use WebFetch to read every story you include: the "body" paragraphs must come from the actual source.
- Prefer primary sources (lab blogs, papers, announcements) and reputable outlets (Reuters, AP, The Verge, Ars Technica, Wired, MIT Technology Review, FT, Nature, Science, Quanta, IEEE Spectrum, The Register, La Presse…).
- Skip stories already in state.md unless there is a real new development.
- Never invent facts, quotes, numbers, dates or URLs. If a section has no fresh news, include one story that says so and points to the most recent relevant item.

## Writing
- English, crisp newspaper voice. Short concrete headlines. Each story: a 1–2 sentence standfirst, 3–5 body paragraphs (what happened, details, reactions, context), "why" (1–2 sentences), 2–4 "facts". Mark interviews, essays, op-eds and political statements "opinion": true.
- 2–4 stories per section. In Practical AI and AI for Engineers, make the "why" box say what a reader could try or take away, and put concrete details (tools, setup, numbers) in the facts. Exactly one "lead" story (the most important of the day), 3 "featured" stories from 3 different sections, and 6–8 stories with a "brief" line.
- "quote" and "number": one real quote and one striking figure from today's sources, with links.
- Images: when you fetch a source, you may note its og:image URL in "image" (credit = outlet name in capitals) if it is a real photo or illustration, not a logo. render.py fills in missing images itself and rejects logo-like ones, so leave "image" out rather than guess.
- issue = previous issue number in state.md + 1. generated_at = the current local time (HH:MM). date_long like "Friday, October 23, 2026".

## Writing the files
Write each file with a separate Write call, plain JSON, directly in C:\Users\Alexis\Documents\Newsletter-IA\editions\parts\YYYY-MM-DD\ (create the folder first). Do not put story text inside a Python or shell script.
- header.json: {"date_long", "issue", "generated_at", "quote", "number"}
- one file per section, named by its key (models.json, practical.json, eng.json, safety.json, cyber.json, doom.json, hardware.json, bench.json, math.json, physics.json, science.json): {"stories": [ ...stories as in SCHEMA.md... ]}. Set "lead", "featured" and "brief" on the stories as usual. "section" and the sources list are filled in by merge.py.
- one dossier-<id>.json per dossier listed in state.md (for example dossier-ai-cryptanalysis.json): {"status", "update", "timeline_add": [only today's new entries], "background_add": [only new paragraphs]}. Do not rewrite the old timeline or background: merge.py carries them forward from the previous edition. Do not write part files for retired dossiers.
Write the files one after another, and move on if one fails. If a write is refused or cut off, do not retry it and do not rewrite it in other words: skip that file and continue with the next one. merge.py fills in a missing section with a "no update today" story and a missing dossier with yesterday's version. Report every skipped file in the final summary.

## Finish
1. Assemble: `python "C:\Users\Alexis\Documents\Newsletter-IA\merge.py" YYYY-MM-DD`. It writes editions\YYYY-MM-DD.json and prints a FALLBACK line for every missing or unreadable part. If a part file has a JSON mistake you made (not a refused write), fix that file and run merge.py again.
2. Render: `python "C:\Users\Alexis\Documents\Newsletter-IA\render.py" "C:\Users\Alexis\Documents\Newsletter-IA\editions\YYYY-MM-DD.json"`. This writes editions\YYYY-MM-DD.html, latest.html and updates site\. Fix the JSON and re-run if it errors.
3. Update state.md.
4. Publish the site, in C:\Users\Alexis\Documents\Newsletter-IA\site:
   a. `git add -A`, then commit with the message "Edition YYYY-MM-DD (No. N)" followed by a blank line and "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>".
   b. `git pull --rebase origin master` (picks up anything pushed during the run).
   c. If that rebase stops on a conflict: everything in site\ except the password-gate files is generated, so run `git rebase --abort`, `git reset --hard origin/master`, re-run the render command from step 2, then `git add -A` and commit again with the same message.
   d. `git push origin master`.
5. Back up the source, in C:\Users\Alexis\Documents\Newsletter-IA (the base folder):
   a. `git add -A`, then commit with the message "Data for edition YYYY-MM-DD (No. N)" followed by a blank line and the same Co-Authored-By line. Only commit what git picks up (the .gitignore handles exclusions); never add site\ to this repo.
   b. `git pull --rebase origin main`.
   c. If that rebase stops on a conflict (usually state.md), resolve it by keeping both sides: the remote's changes plus this run's additions, then `git add` the file and `git rebase --continue`. If you cannot resolve it with confidence, run `git rebase --abort` and leave the commit local; the next run's Step 0 will pick it up. Say which in the summary.
   d. `git push origin main`.
6. For both pushes: if a push still fails, retry once after step b; if it fails again, report the exact error. Do not change remotes, credentials or git config, and never force-push.
7. Open the local page in the default browser: `cmd //c start "" "C:\Users\Alexis\Documents\Newsletter-IA\editions\YYYY-MM-DD.html"` from Git Bash.
8. Reply with a 3–5 line summary: the lead story, the status of each dossier, whether both pushes worked (and whether Step 0 or a pull brought in outside changes), any FALLBACK lines from merge.py (which sections or dossiers were skipped), and the file path.
