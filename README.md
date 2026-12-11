# Awesome Claude Code mods [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

Claude Code mods worth keeping. A mod is a Claude Code plugin made of function hooks. It can draw panes, bands above the prompt, status lines and pictures, change how replies look, and react to every tool call.

This repo is also a plugin marketplace, so every mod listed here installs with two commands:

```bash
claude plugin marketplace add testy-cool/awesome-claude-code-mods
claude plugin install glowup@awesome-claude-code-mods
```

Each entry points at the author's own repository, so you always get their latest version.

## Contents

- [Mods](#mods)
- [Finding new mods](#finding-new-mods)
- [Add one](#add-one)

## Mods

<!-- mods:start -->
### Appearance

| Mod | What it does | Stars | Last update |
|-----|--------------|------:|-------------|
| [prismantis](https://github.com/NahumLitvin/prismantis) | Colorful, themeable replies: tables, code, diagrams, charts and tool rows in 15 themes. | ★ 560 | 2026-12-10 |
| [flightdeck](https://github.com/scasella/claude-flightdeck) | Flightdeck: a live agent dashboard for Claude Code. Main model vitals, an on-call architect, every permission check, subagent cards and swimlanes, a turn receipt and a session log, all from real session events | ★ 400 | 2026-11-19 |
| [skins](https://github.com/hellosverre/claude-skins) | Skins for Claude Code's transcript: themed tool rows, reply gutters and spinner words. /skin swaps them live. | ★ 372 | 2026-11-22 |
| [claude-show-your-work](https://github.com/iamumeransari/claude-show-your-work) | Claude Code shows images and plays videos right in your terminal: screenshots, Playwright recordings, and synced before/after QA. Ghostty & kitty. | ★ 346 | 2026-12-07 |
| [cc-intelligent-ui](https://github.com/razorback16/cc-intelligent-ui) | Draws Claude's answers as rendered Markdown pictures in the terminal, with live Typst for diagrams, charts and math | ★ 201 | 2026-11-04 |
| [ccswap](https://github.com/errhythm/ccswap) | Multi-account and usage manager for Claude Code and OpenAI Codex - switch logins, track quota, auto-rotate before rate limits | ★ 110 | 2026-12-10 |
| [assay](https://github.com/awss1i/assay) | An agent-native QA CLI for web pages. Deterministic, no tests to write, no LLM. | ★ 109 | 2026-12-10 |
| [agent-usage-guard](https://github.com/rbartoli/agent-usage-guard) | A Claude Code mod that holds subagent fan-out, heavy-context prompts and retry loops before they spend your usage window. It reads your plan's usage, counts agents across every session, and asks in Claude Code's own dialog. | ★ 102 | 2026-11-19 |
| [worklog](https://github.com/Abdoul-sudo/worklog) | Claude Code mod to automatically track time, tokens and API price for each project, with a yearly activity heatmap and 8 themes to choose from. | ★ 83 | 2026-11-26 |
| [asd-ste100](https://github.com/JAICHANGPARK/ASD-STE100) | ASD-STE100 (Simplified Technical English) and 80% Karpathy Mode plugin, mod, and skill for Claude Code. Enforces clean, unambiguous technical explanations. | ★ 55 | 2026-12-02 |
| [copy-buttons](https://github.com/leonasdev/copy-buttons) | Claude Code copy buttons: copy a reply, a code block or a table with one click | ★ 49 | 2026-12-10 |
| [glowup](https://github.com/NovusEdge/glowup) | A live cockpit pane for changes, subagents and context, an activity band, shareable themes and a pixel pet. | ★ 44 | 2026-10-16 |
| [human-in-the-loop](https://github.com/tzafrir/human-in-the-loop) | Claude assigns you the tasks only you can do. They wait in a My tasks pane, counted under the prompt, until you answer or reject them, so nothing Claude needs from you gets lost in the chat. | ★ 42 | 2026-11-07 |
| [pokemon](https://github.com/dgokcin/claude-pokemon-mod) | A pixel Pokémon that lives at the right edge of the band above the prompt | ★ 39 | 2026-12-09 |
| [claudinho](https://github.com/arturogarrido/claudinho) | ⚽ Live football(soccer) scores, fixtures and standings for the competition you follow (World Cup, Premier League, LALIGA, Champions League and 12 more) in your terminal, your Claude Code and Cursor CLI statusline, and MCP clients. No API key. Independent fan project. Not affiliated with FIFA, any confederation, league or club, or Anthropic. | ★ 38 | 2026-12-11 |
| [deck](https://github.com/nvr0x5/claude-deck) | A cockpit for Claude Code: plan bars and subagent strips, context, usage limits with reset countdowns and burn rates, spend, the model route and a pet. Six bar styles, three collapsed looks. CLI and Desktop. | ★ 32 | 2026-11-12 |
| [clawd-actor](https://github.com/BrianHuang813/clawd-actor) | While Claude works, Clawd acts out the spinner's -ing word above the prompt, and the tool that is running | ★ 31 | 2026-11-20 |
| [agent-tree](https://github.com/MikeGT4/agent-tree) | Terminal side pane that shows a session's agents as a live tree: stop a sub-agent, send it new instructions mid-task, switch its model and effort, change the look. | ★ 31 | 2026-12-04 |
| [claude-grammar](https://github.com/jaklimoff/claude-grammar) | Checks the English of each prompt you send to Claude Code, shows the fixes under it, and keeps them so /grammar stats and /grammar review show the mistakes you make most | ★ 30 | 2026-11-27 |
| [BitFrost](https://github.com/SavaSoftworks/BitFrost) | Use Codex, GLM, and other coding agents as Claude Code subagents. | ★ 28 | 2026-12-10 |
| [claude-mods](https://github.com/ersinkoc/claude-mods) | KOZMOS — live, visual mods for Claude Code (CLI + desktop): bands above the prompt, sidebars, status ticker, companions, guards and sound. | ★ 25 | 2026-10-20 |
| [paste-view](https://github.com/Amorfx/claude-paste-view) | See what you paste into Claude Code: image thumbnails and long-text previews above the prompt instead of bare [Image #1] and [Pasted text #2] tags | ★ 22 | 2026-10-12 |
| [statuspane](https://github.com/xuanji86/claude-statuspane) | A floating status card above the Claude Code prompt — model, effort, context, 5h/week limits, cost, directory and branch, GitHub CI and deploys — with clickable settings and a progress-row API any script or mod can feed. | ★ 20 | 2026-11-17 |
| [desktop-statusline](https://github.com/centminmod/claude-plugins/tree/master/plugins/desktop-statusline) | Status band above the prompt in the Claude Desktop app's Code tab: folder, git branch and state, session age, prompt count and cost, a context meter, 5-hour and weekly plan usage limit meters with reset countdowns, last-turn model, duration and cache hit rate, idle time against the prompt-cache TTL, compactions, and running agents. Toasts at 80% and 95% of a usage limit. Draws only on the desktop surface, so a CLI statusLine is left alone. | ★ 19 | 2026-12-06 |
| [glass](https://github.com/rashedInt32/glass) | A desktop-app look for Claude Code's terminal: colored shell commands in prose, a Bottom line card, content-fit code cards, borderless tables, gutter marks beside paragraphs that need you, painted tool rows and a turn footer. | ★ 19 | 2026-12-09 |
| [AgentBar](https://github.com/michalstrnadel/AgentBar) | Approve Claude Code permission prompts right from your menu bar — no terminal switching — plus live status for every AI coding agent (Claude, Codex, Copilot, Antigravity). | ★ 18 | 2026-12-08 |
| [figures](https://github.com/natsukium/claude-code-figures-plugin) | Draw diagrams, LaTeX math, and tool-result images inline in kitty-graphics terminals | ★ 15 | 2026-12-11 |
| [whats-agent-doing](https://github.com/tzafrir/whats-agent-doing) | A small box above the prompt that always says what the agent is doing right now (reading, thinking, writing, running a tool, waiting for you) and expands to show what it has done. | ★ 15 | 2026-10-04 |
| [pinboard](https://github.com/sirkitree/pinboard) | Keeps open decisions, the task list and links Claude creates in a sidebar pane, updated through its own tool | ★ 15 | 2026-10-07 |
| [desk-asana](https://github.com/KyongSik-Yoon/cc-desktop-mod/tree/main/desk-asana) | Claude Code mod that opens your Asana tasks in a side pane (/desk-asana): the tasks assigned to you, a search across the workspace and your projects' tasks by section, with details, comments, adding a comment, assignee, dropdown fields and status. Reads Asana through the Asana MCP server Claude Code already has connected. Pairs with desk-look | ★ 15 | 2026-12-10 |
| [desk-plan](https://github.com/KyongSik-Yoon/cc-desktop-mod/tree/main/desk-plan) | Claude Code mod that asks for plan approval (ExitPlanMode) in a card above the prompt instead of the full-screen engine dialog, with the plan open in desk-look's preview pane: 1 approves, 2 views the plan, type what to change or comment on plan lines in the pane (c, then 3) to send it back, 9 for the engine dialog. Needs desk-look | ★ 15 | 2026-12-10 |
| [desk-review](https://github.com/KyongSik-Yoon/cc-desktop-mod/tree/main/desk-review) | Claude Code mod with a /desk-review:simplify-review skill (/simplify, then /code-review medium) whose report opens in a side pane: each fixed, skipped, found or dismissed item with its reason, its diff or current source unfolding in place, and the file opened in desk-look's diff pane. Needs desk-look | ★ 15 | 2026-12-10 |
| [desk-slack](https://github.com/KyongSik-Yoon/cc-desktop-mod/tree/main/desk-slack) | Claude Code mod that opens the Slack DMs and group DMs sent to you as conversations in a side pane (/desk-slack): recent messages, replying, closing, and a notification when a new one arrives. Reads Slack through the Slack MCP server Claude Code already has connected. Pairs with desk-look, whose status band shows the unread count | ★ 15 | 2026-12-10 |
| [mod-store](https://github.com/hellosverre/mod-store) | An app store for Claude Code mods, inside Claude Code: /mods to browse, search and install 2,700 mods, or ask Claude to find one | ★ 14 | 2026-10-12 |
| [workflow-conductor](https://github.com/bruw/workflow-conductor) | Visual workflow planner in Claude Code | ★ 13 | 2026-12-08 |
| [agentpane](https://github.com/xuanji86/claude-agentpane) | A side pane for Claude Code that lists the subagents a session runs, what each is doing and what it costs in tokens, with each one's conversation a click away. | ★ 12 | 2026-11-17 |
| [RoadRaven](https://github.com/Shuffzord/RoadRaven) | Your plan, watching itself. Local desktop roadmap tree that Claude Code and any MCP host keep up to date live. Plain JSON, no cloud. | ★ 11 | 2026-10-26 |
| [grounded-engineering](https://github.com/madjagstudios/grounded-engineering/tree/main/plugin) | Source-backed engineering practices and reviewed skill repositories, in a Claude Code pane. | ★ 11 | 2026-11-10 |
| [paneline](https://github.com/markneonin/paneline) | Claude Code mod (plugin) that adds a side pane with Activity, Files, Agents, Context and MCP tabs, a status line above the prompt, a restyled chat, Mermaid diagrams in the terminal, tables, and code and diff panels. Colours follow both /color and the /theme (dark, light and others). | ★ 10 | 2026-11-12 |
| [glanceflow](https://github.com/Antreas-Strb/glanceflow) | GlanceFlow for Claude Code: a calm checklist above the prompt showing the plan, progress and when Claude needs you. Simple view for everyone, Details for engineers. | ★ 10 | 2026-12-01 |
| [pr-watch](https://github.com/ElirazKed/claude-code-pr-watch) | Live pane tracking the GitHub PRs touched in a session: CI, review, conflicts, merge. One shared poller for every session on the machine. | ★ 10 | 2026-12-06 |
| [claude-agent-tree](https://github.com/pedrowillen/claude-agent-tree) | Claude Code mod that shows a live Agents pane with the orchestrator and subagent tree: model, effort, tokens, tools, duration and reply preview. | ★ 10 | 2026-11-12 |
| [agent-journal](https://github.com/zirkelc/agent-journal/tree/main/claude-code) | A journal written by your agent, autonomously. One small markdown file per milestone, written as the work happens, in a format built to be scanned with grep and ls. | ★ 10 | 2026-11-13 |
| [givememod](https://github.com/timoncool/givememod) | Claude Code mods on demand — a skill that reads your conversation and builds the mod that fits: plan progress bar, files pane, context gauge, risky-command guard, test watcher. 11 tested templates, 29 building blocks, a map of 3,057 public mods. Terminal and desktop. | ★ 9 | 2026-12-10 |
| [prompt-polish](https://github.com/jheroorehj/prompt-polish) | This Claude Code mod (prompt-polish) rewrites your prompt with prompt engineering before you send it, following the official prompting guide for your session’s model. A mod is a Claude Code plugin with a hooks module. | ★ 8 | 2026-10-29 |
| [mdview](https://github.com/xuanji86/claude-mdview) | Click a .md path in the Claude Code conversation to read it rendered as markdown beside the session, pictures included, and point at any block to have Claude edit it. | ★ 7 | 2026-11-27 |
| [claude-mods-matthlh](https://github.com/matthlh/claude-mods) | Claude Code mods: a pixel cat with a Terraria-style Adventurer pack, the Token Tycoon idle game, and a purple theme | ★ 7 | 2026-10-14 |
| [workface](https://github.com/scodge-24/workface) | Keeps a long-running agent's working notes through every compaction: briefs the summarizer, re-attaches the notes after the summary, and shows them in a panel you can steer. | ★ 7 | 2026-12-06 |
| [clawd-tales](https://github.com/plaxagoras/clawd-tales) | A pixel Clawd acts out every tool call above the prompt; helpers wander in by model color. Terminal-first, no model calls. | ★ 7 | 2026-10-08 |
| [brickfall](https://github.com/reporails/arcade/tree/main/brickfall) | A brick breaker in a Claude Code pane, after Arkanoid: steer with the mouse, catch capsules, chain volt bricks, over a shimmering iridescent field. A real picture in kitty and Ghostty, block characters elsewhere. | ★ 7 | 2026-10-16 |
| [doom](https://github.com/reporails/arcade/tree/main/doom) | Doom in a Claude Code pane: Freedoom on the doomgeneric engine, a real picture in kitty and Ghostty and block characters elsewhere, played with the keys and the mouse while Claude works. Prebuilt engines for Linux, macOS and Windows. | ★ 7 | 2026-10-16 |
| [minefield](https://github.com/reporails/arcade/tree/main/minefield) | The classic mine-clearing puzzle in a Claude Code pane: click or use the keys to clear the board while Claude works. A timer, a best time, and a face that watches the board and glances over at Claude's work. | ★ 7 | 2026-10-16 |
| [crabby](https://github.com/nidhinvijay/crabby) | A tiny pixel crab for Claude Code (Windows) | ★ 7 | 2026-12-08 |
| [token-monster](https://github.com/ugglr/claude-token-monster) | A pixel-art monster in a side pane that eats tokens and shows context, limits and activity at a glance | ★ 6 | 2026-10-04 |
| [conversation-atlas](https://github.com/NeelAPatel/Claude-Mod-ConversationAtlas) | A live side pane that maps a long Claude Code session: goal, current path, possible detours, decisions, open questions, checkpoints, working files and what to resume next. It observes on its own and asks before changing your intent. | ★ 6 | 2026-10-09 |
| [clawd-pet](https://github.com/Revono/clawd-pet/tree/main/plugins/clawd-pet) | Clawd lives above your prompt and reacts to what Claude Code is doing | ★ 6 | 2026-10-02 |
| [claude-gh-status](https://github.com/oborchers/claude-gh-status) | Claude Code mod: live GitHub pull request status (checks, reviews, threads, merge queue) in a band and pane, with confirmed merge actions. | ★ 6 | 2026-10-25 |
| [arcdr](https://github.com/arcnessai/arcdr) | herdr mobile & web client that shows what your Claude Code mods report — answer your agents from your phone, over your own Tailscale | ★ 6 | 2026-11-28 |
| [remcycle](https://github.com/lianmatsuo/remcycle) | Garbage collection for Claude Code's memory. A mod that rereads your sessions every day, keeps what you decided, and questions the notes that have gone stale. | ★ 5 | 2026-12-08 |
| [dopa-mode](https://github.com/charimsma/dopa-mode/tree/main/plugin) | DOPA MODE (DOPA is short for dopamine) for Claude Code: fireworks for everything you do and every milestone Claude reaches (finished turns, commits, pushes, pull requests, passing tests), context and plan-limit meters with warnings, trophies, a daily command card and a focus timer. | ★ 5 | 2026-10-03 |
| [squad-chat](https://github.com/chrisluo5311/squad-chat/tree/main/plugins/squad-chat) | The all-in-one Claude Code plugin. Talk with your squad, share code, and keep live rooms (usage, git, weather, lo-fi and more) next to your session. Zero tokens, zero leaks to Claude. | ★ 5 | 2026-12-09 |
| [agent-crew](https://github.com/LudovicLaloux/agent-crew) | Claude Code mod: see your parallel agents as costumed pixel-art Clawds, in a band above the prompt and a crew panel | ★ 5 | 2026-11-05 |
| [wavy-usage](https://github.com/BatuhanCakmakk/wavy-usage) | Liquid-filled rings above the Claude Code prompt for the 5-hour and 7-day limit windows, context fill and prompt-cache lifetime, a fighter jet that shows the model's effort, and a pane of recent turns, their cost, their share of the 5-hour window and what filled it. | ★ 5 | 2026-10-23 |
| [sidecar](https://github.com/kaameo-lab/sidecar) | A side pane with buttons for Claude's options and questions, a session summary, a work diagram, and a log of the conversation | ★ 5 | 2026-11-19 |
| [fynn-mods](https://github.com/FynnXland/fynn-mods) | Six mods for Claude Code: animated Clawd mascot, usage-limit and prompt-cache bars, a pre-send message checker, quick replies, a to-do queue and a cost ledger. Terminal and desktop app, English/German. | ★ 4 | 2026-11-17 |
| [archpane](https://github.com/facumarcet/archpane/tree/main/plugins/archpane) | Live architecture diagram in a side pane that Claude draws and edits while you talk | ★ 4 | 2026-10-04 |
| [ricky-pixel-mod](https://github.com/muxia23/ricky-pixel-mod) | Ricky, a pixel-art cat companion for Claude Code: an animated night-sky pane with a task / subagent / activity / files board, a cat in the band above the prompt, and a purple-gold spinner | ★ 4 | 2026-10-05 |
| [sessiondeck](https://github.com/NetipunJi/sessiondeck) | Live session dashboard mod for Claude Code: context, cache, permissions, tool latency, and a chart band for up to a hundred agents. | ★ 4 | 2026-10-05 |
| [meme-factory](https://github.com/CodyAMaughan/meme-factory) | Fresh from the factory. A Claude Code mod: ask for a meme, keep working. Drafts cook in a side panel; pick, remix, approve and post to Slack. | ★ 4 | 2026-12-03 |
| [dashband](https://github.com/EgonLeitner/dashband) | Prompt cache, context and plan limits at a glance for Claude Code, in the prompt footer and above the prompt | ★ 4 | 2026-11-01 |
| [Claude-code-hero-journey](https://github.com/soulrocha/Claude-code-hero-journey) | 🦀 A cozy RPG HUD mod for Claude Code (beta, desktop app first; CLI support planned): multiclass Clawd crab mascots, a quest log, a file guard and a grimoire that remembers what you learned. pt-BR + English. | ★ 4 | 2026-11-04 |
| [ccdrawu](https://github.com/vulcanshen/ccdrawu) | A sidebar and a status line for Claude Code: usage limits, context, model, cost, git and session stats beside the transcript or under the prompt | ★ 4 | 2026-11-30 |
| [conso-bar](https://github.com/PoPs9444/conso-bar) | The usage panel for Claude Code: rate limits, context, costs and live agents, in your language | ★ 4 | 2026-11-22 |
| [statusline-pro](https://github.com/alexcloudstar/statusline-pro) | A configurable status line under the prompt: model, effort, context, rate limits, directory, git, cost and badges from other mods. Settings: /statusline-pro settings. | ★ 4 | 2026-12-03 |
| [claude-code-agent-monitor](https://github.com/NeriakTo/claude-code-agent-monitor) | A Claude Code mod: a band above the prompt and a /monitor pane tracking inbox, running tools, dispatches and custom cards. | ★ 3 | 2026-12-07 |
| [claude-devtools-mod](https://github.com/NMenzel/claude-devtools-mod) | Claude DevTools: a debugger for Claude Code tool calls. Breakpoints, pause/step/reject, timeline, inspector and Error Lens failure diagnosis, as a Claude Code mod. | ★ 3 | 2026-12-07 |
| [installguard](https://github.com/griches/installguard) | Claude Code mod: looks up every new package before Claude installs it, and holds made-up names, typosquats and days-old releases for your answer | ★ 3 | 2026-10-09 |
| [colorwheel](https://github.com/AlexeyHRDesign/colorwheel) | Themed replies, full-width diagrams, and your context and limits at a glance, in Claude Code Desktop. | ★ 3 | 2026-10-15 |
| [cyxj-notch](https://github.com/chenyuxiaojin/cyxj-notch) | macOS notch dashboard for Claude Code: usage limits, open sessions, task progress, prompt-cache countdown and to-dos — fed by five Claude Code mods (included). | ★ 3 | 2026-10-11 |
| [cachebeat](https://github.com/404Mayank/cachebeat) | A Claude Code mod that keeps your prompt cache warm while you're away. | ★ 3 | 2026-12-10 |
| [smartcompact](https://github.com/ambervdberg/smartcompact) |  A Claude Code mod that picks a good moment to compact to keep the context window small. | ★ 3 | 2026-12-09 |
| [rabe](https://github.com/lorenzh/rabe) | Watch Claude Code's background work: subagents, Codex jobs, shells, monitors, cron jobs and workflows. | ★ 3 | 2026-12-06 |
| [claude-pending-changes](https://github.com/comertial/claude-pending-changes) | Review every file Claude touches, like a pull request, without leaving the terminal | ★ 3 | 2026-10-28 |
| [claude-loadout](https://github.com/webdevnerdstuff/claude-loadout) | Every skill and plugin Claude Code has equipped, in one pane: what each does, where it came from, what it costs, and fixes for what's broken. | ★ 3 | 2026-11-10 |
| [workspace](https://github.com/pinkpixel-dev/claude-workspace) | A workspace pane for Claude Code: files, a This Turn view of Claude's edits with diff and revert, usage stats, , file changes, tasks, VS Code style source control, and GitHub pull requests and issues. | ★ 3 | 2026-10-19 |
| [a2a-mod](https://github.com/NovusEdge/a2a-mod) | A2A protocol client for Claude Code: Claude hands tasks to non-Claude worker agents over Agent2Agent and picks up their results. | ★ 2 | 2026-12-05 |
| [claude-code-tint-mod](https://github.com/JimmySadek/claude-code-tint-mod) | Claude Code mod (CC tint mod): color each window by its repository, ring the window you are in, number your threads, and tint the whole Claude desktop app. Light and dark mode. | ★ 2 | 2026-12-01 |
| [catchup](https://github.com/Yanir-R/catchup) | A Claude Code mod that summarizes the agent messages you have not read, in plain English. Run /catchup, type 'brief me', or press a button. | ★ 2 | 2026-10-20 |
| [claude-code-galactic-battle](https://github.com/DarkVelours/claude-code-galactic-battle) | A space battle above Claude Code's prompt while it works. | ★ 2 | 2026-11-28 |
| [agent-portrait](https://github.com/testy-cool/claude-agent-portraits) | Animated pixel-art portrait above the prompt that reacts to thinking, talking, tools, failures and idle time. | ★ 1 | 2026-10-05 |
| [repo-radar](https://github.com/lakmadev/repo-radar) | A live map of your codebase for Claude Code that lights up where Claude is working, with a colour per subagent. | ★ 1 | 2026-10-09 |
| [code-wrapped](https://github.com/lakmadev/code-wrapped) | Your Claude Code Wrapped: activity heatmap, coding personality and unlockable achievements, right in your terminal. | ★ 1 | 2026-10-09 |
| [glimt](https://github.com/mmedum/glimt) | A quiet side pane for Claude Code: what this session is doing, its plan, its agents, and every other session | ★ 1 | 2026-10-14 |
| [codyssey](https://github.com/delexw/codyssey) | Turn every Claude Code session into a little adventure: generative music that follows the agent's mood, a pixel knight who battles a monster for every edit and command, and a transcript retold in game style. | ★ 1 | 2026-10-11 |
| [lgtm-flash](https://github.com/Ashley-Pettit/lgtm-flash) | The LGTM Lines ship sails past after every code change — a Claude Code mod | ★ 1 | 2026-12-02 |
| [clawd-minecraft](https://github.com/amsultan2010/clawd-minecraft) | A Claude mod: your Claude Code usage as a Minecraft-style HUD in the desktop app (5-hour and 7-day limits, context window), with Clawd walking beside it | ★ 1 | 2026-11-01 |
| [claude-code-diagrams](https://github.com/tomasvarga/claude-code-diagrams) | A Claude Code mod that pins the diagrams Claude draws to a chip above the prompt: expand, full screen, Mermaid pictures, browser view, copy | ★ 1 | 2026-10-08 |
| [sprout](https://github.com/Tum4s/sprout) | Claude Code mod: a band and a panel that track your subagents, with the files they use | ★ 0 | 2026-12-10 |
| [omni-cat](https://github.com/aloki-alok/omni-cat) | A pixel cat above your Claude Code prompt that runs an OmniDimension voice agent test call. Claude Code mod. | ★ 0 | 2026-11-06 |
| [oh-my-claude-mods](https://github.com/xinhuagu/oh-my-claude-mods) | Mods for Claude Code. agent-crew: watch your subagents work as a live pixel crew, with role, model, current tool, progress, tokens and time. | ★ 0 | 2026-10-08 |
<!-- mods:end -->

Install any of them with `claude plugin install <mod>@awesome-claude-code-mods`.

## Finding new mods

Every Monday a GitHub Action opens an issue listing new mods and the ones gaining the most stars. It reads the catalogue that [karanb192/awesome-claude-code-mods](https://github.com/karanb192/awesome-claude-code-mods) builds by scanning GitHub every few hours, and skips mods that fail validation or are already listed here. The good ones get added.

## Add one

Open a pull request that adds the mod to `.claude-plugin/marketplace.json`. The tables in this README are built from that file, with stars and dates refreshed every day. The mod should live in its own public repository with a license, and `claude plugin validate .` should pass in this repo.

## Run the review page

The page behind the keep and skip choices is `review/server.py`. [deploy/README.md](deploy/README.md) says how to install it on a new machine.

## License

The list is [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Each mod keeps its own license.
