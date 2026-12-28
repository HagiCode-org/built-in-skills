# Skill Kit catalog

The Skill Kits that ship with the built-in skill set. A kit is a folder under `content/.kits/` and may list only skills that exist under `content/`. The rules for kits are in `README.md`, section "Skill Kits". The server also has one fixed, read-only Core Skill Kit (`default`) that every Hero loads before the kits it is bound to. Its members are set in the server, not in a folder here: `hagi`, `monospecs`, `create-private-repo-into-monospec`, `repo-kit-binding`, `systematic-debugging`, `verification-before-completion`, `brainstorming`, `writing-plans`, `test-driven-development`, `requesting-code-review`, `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `visualise`, `impeccable`, `humanizer` and `quota-dispatch`. A skill that is in no kit and not in the core kit is loaded only by a Hero whose bound kit lists it.

Kit icons (`icon.avif`) are optional and drawn from `art/kit-icons.json`; the rules are in `README.md`, section "Kit icons". Every kit has an icon.

## Source classes

| Mark | Meaning |
| --- | --- |
| upstream | Copied from another project. Its license file (and `NOTICE`) is in the skill folder, its source is in the lock file and its row is in `THIRD-PARTY-NOTICES.md`. Only sources with a real MIT, Apache-2.0, BSD or ISC license file were copied. |
| own | Written by HagiCode for this repository (MIT). The lock source is `local`. |

## How the own skills were written

Checked on 2026-12-22 against the logs of the agent sessions that added them. No `own` skill copies text from a web page or from a third-party skill repository.

- 99 folders added in commit `a270110` (2026-12-13), in a Claude Code session. Web search in that session only looked for upstream skill repositories whose license allows redistribution; what it found is copied as `upstream` (the rows in `THIRD-PARTY-NOTICES.md`). The own skills were written by sub-agents told to write from general knowledge, with no web access. What they read: the code conventions of `hagicode-core` for the .NET skills, and the owner's `steam-mod-development` skill and the steamworks skills in `steamworks.js` for the game-modding skills (`unity-assets-inspection` generalizes its `unity-assets.py`). Office and language skills are own because few redistributable upstream sources were found for them.
- 64 language folders added in commit `2d46e7f` (2026-12-17): the C++, Dart, Elixir, Java, Kotlin, PHP, R, Ruby, Scala, shader, Solidity, SQL, Swift and Zig skills, written by Gemini (Antigravity CLI) from model knowledge after its two web searches and one GitHub repository search found no language skill to copy.
- On 2026-12-22, 35 of these own language skills (all of Go, Python and the first-generation Rust, TypeScript, Swift, R, Dart, C++, Java, Kotlin, PHP, Ruby, Elixir and SQL topics) were deleted and replaced by upstream skills. See "Language skills: upstream first" below.
- `hagi18n` is the same file as `skills/hagi18n/SKILL.md` in `HagiCode-org/hagi18n`, and `doc-translation` started as the monorepo's `.hagicode/skills/doc-translation`. Both are HagiCode's own and are not tracked against those copies.
- The 9 `planning-*` skills were moved on 2026-12-26 from the server's hbs prompt fragments (`hbs/planning-directions/`, removed) into this repository. Their text is the old fragment text byte for byte, with the Mermaid rule block shared through `planning-mermaid-rules`.
- `planning-verification-plan`, `planning-open-decisions`, `planning-rollout`, `planning-compatibility` and `planning-plain-language` were added on 2026-12-28, written from what follow-up messages in recent proposal sessions kept asking for. The first two are on by default, the others off.
- `chinese-writing-style` cites the research it uses; see `THIRD-PARTY-NOTICES.md`.

Upstream candidates the 2026-12-13 search found and did not use: Rust `actionbook/rust-skills` (no license file), `leonardomso/rust-skills` (see "Not included"), `zhanghandong/rust-skills`, `udapy/rust-agentic-skills`, `ytakano/rust_skills`; TypeScript `agents-inc/skills`, `zrosenbauer/skills`, `ethansei/skills`; Unity editor automation `besty0728/unity-skills`, `ArkTarusov/unity-cli-plugin`. Apart from the two Rust repositories whose license was checked, their licenses were not checked, so none of them may be copied before that check.

## Language skills: upstream first

Checked and applied on 2026-12-22. The rule: when a maintained upstream skill with a real MIT, Apache-2.0 or BSD license file covers a language topic, ship it instead of an own skill, so the upstream keeps it current and `check-upstream` shows when it moves. Own skills stay only for topics with no such upstream.

| Language | Upstream now shipped | Own skills removed | Own skills kept |
| --- | --- | --- | --- |
| Go | `samber/cc-skills-golang` (14 skills) | all 6 `go-*` | none |
| R | `posit-dev/skills` (6 `r-lib` skills, Posit's own) | `r-idioms-tidyverse`, `r-testing-testthat` | `r-data-visualization`, `r-packages-renv` |
| Swift | `AvdLee/SwiftUI-Agent-Skill`, `AvdLee/Swift-Concurrency-Agent-Skill`, `twostraws/SwiftUI-Agent-Skill`, `Jeffallan/claude-skills` (`swift-expert`) | `swift-idioms`, `swift-swiftui-patterns`; the own `swift-concurrency` slug now holds AvdLee's skill | `swift-testing`, `swift-package-manager` |
| Dart / Flutter | `dart-lang/skills` (15) and `flutter/agent-plugins` (10), both official | `dart-testing`, `dart-flutter-patterns` | `dart-idioms`, `dart-async-isolates`, `dart-pub-packaging` |
| Shader | `shader-programming` from `gamedev-skills/awesome-gamedev-agent-skills` | none | all 4 |
| Python | `wshobson/agents`, `python-development` plugin (11) | all 6 `py-*` | none |
| TypeScript | `wshobson/agents` (`javascript-typescript` plugin, 4), `Jeffallan/claude-skills` (`typescript-pro`) | `ts-type-patterns` | `ts-strict-config`, `node-tooling`, `vitest-testing`, `npm-publishing` |
| Rust | `Jeffallan/claude-skills` (`rust-engineer`), `wshobson/agents` (`rust-async-patterns`), `mohitmishra786/low-level-dev-skills` (`rust-unsafe`, `rust-ffi`) | `rust-ownership-lifetimes`, `rust-error-handling`, `rust-async-tokio`, `rust-clippy-unsafe-ffi` | `cargo-workspaces`, `rust-testing-benchmarks` |
| C / C++ | `mohitmishra786/low-level-dev-skills` (9), `Jeffallan/claude-skills` (`cpp-pro`) | `cpp-modern-idioms`, `cpp-memory-safety`, `cpp-cmake-packaging` | `cpp-concurrency`, `cpp-testing` |
| Zig | `mohitmishra786/low-level-dev-skills` (7); its `zig-build-system` and `zig-testing` replace the own skills of the same slug | none deleted | `zig-idioms`, `zig-allocators-memory` |
| Java | `Jeffallan/claude-skills` (`java-architect`, `spring-boot-engineer`) | `java-spring-patterns` | `java-idioms`, `java-concurrency`, `java-testing`, `java-build-maven-gradle` |
| Kotlin | `Jeffallan/claude-skills` (`kotlin-specialist`) | `kotlin-idioms` | the other 4 |
| PHP | `Jeffallan/claude-skills` (`php-pro`, `laravel-specialist`) | `php-modern-idioms` | the other 4 |
| Ruby | `Jeffallan/claude-skills` (`rails-expert`) | `ruby-rails-patterns` | the other 4 |
| Elixir | `georgeguimaraes/elixir-agent-tools` (`elixir`, `otp`, `phoenix`, `ecto`, `oban`) | `elixir-idioms`, `elixir-otp-concurrency`, `elixir-phoenix-ecto` | `elixir-testing` |
| SQL | `Jeffallan/claude-skills` (`sql-pro`, `postgres-pro`), `wshobson/agents` (`sql-optimization-patterns`, `postgresql-table-design`) | `sql-query-patterns`, `sql-indexing-tuning` | the other 3 |
| Solidity | `wshobson/agents` (`solidity-security`, replacing the own skill of that slug, and `web3-testing`), `pashov/skills` (`solidity-auditor`) | none deleted | `solidity-idioms`, `solidity-gas-optimization`, `solidity-testing-foundry` |
| Scala, Lua | No upstream with a permissive license file found | none | all |

What this means in practice:

- 105 upstream skills were added and 35 own skills deleted; the catalog has 319 skill folders. All 105 are `github` entries, pinned to a commit, and `check-upstream` reported every one up to date on 2026-12-22.
- None of the upstream skill folders has its own license file, so each one gets the repository's root `LICENSE` (and `NOTICE`) through `patches/<slug>/files/`. `update` replays the patch, so a new upstream revision keeps the license file.
- The release package audit flags code examples in 34 of the new files (fields named `password`, `apiKey` or `token` in sample code, the documented AWS example key in a "don't do this" block, a `.gitignore` template). They are reviewed false positives. Their allowlist entries belong in `repos/hagibuild/deployment/package-audit-allowlist.yml`; until they land there, `verify` fails on those 34 files.
- Removed slugs keep no folder, icon or lock entry. The 101 new slugs have icons drawn from `art/skill-icons.json` in the shared style; the four reused slugs keep theirs.
- The community collections (`wshobson/agents`, `Jeffallan/claude-skills`, `mohitmishra786/low-level-dev-skills`, `samber/cc-skills-golang`, `pashov/skills`, `georgeguimaraes/elixir-agent-tools`) were accepted whole on the owner's decision; each skill was taken as published, with no local edits.

## Kits

| Kit id | Skills |
| --- | --- |
| `designer` | `impeccable`, `frontend-design`, `web-design-guidelines`, `emil-design-eng`, `theme-factory`, `visualise`, `epic-infographics` |
| `frontend` | `vercel-react-best-practices`, `vercel-composition-patterns`, `vercel-react-view-transitions`, `vercel-react-native-skills`, `web-design-guidelines`, `webapp-testing`, `accessibility-wcag` (own), `tailwind-shadcn` (own), `vue-best-practices`, `vue-debug-guides`, `vue-testing-best-practices` (upstream `vuejs-ai/skills`) |
| `hagicode-extend` | `repo-workflow` (own) |
| `planning-directions` | `planning-explore`, `planning-change-map`, `planning-flowchart`, `planning-prototype`, `planning-architecture`, `planning-sequence`, `planning-repository-scope`, `planning-enhanced-visualization`, `planning-verification-plan`, `planning-open-decisions`, `planning-rollout`, `planning-compatibility`, `planning-plain-language` (all own). Shared rules `planning-mermaid-rules` (own) are not a member. The server reads this kit to build the proposal planning directions; see `README.md`, section "Planning directions" |
| `writer` | `humanizer`, `copywriting`, `copy-editing` (upstream `marketingskills`), `internal-comms` (upstream `anthropics/skills`), `chinese-writing-style` (own). Its `directive` makes the AI-tone pass mandatory for every Chinese or English document, not for direct chat output |
| `localization` | `doc-translation`, `hagi18n` (own, from HagiCode repositories), `i18n-review`, `terminology-glossary` (own) |
| `marketing` | `content-strategy`, `seo-audit`, `cro`, `product-marketing`, `launch`, `competitor-profiling` (upstream `marketingskills`), `reddit-automation` (upstream `flowkit-labs/skills`) |
| `research` | `deep-research`, `source-citation`, `fact-check`, `summarize-report` (own), `competitors` (upstream `marketingskills`) |
| `product-management` | `prd-writing`, `user-stories`, `roadmap-prioritization`, `release-notes` (own), `define-hypothesis`, `define-opportunity-tree`, `discover-interview-synthesis`, `discover-journey-map` (upstream `product-on-purpose/pm-skills`), `product-lens` (own) |
| `documents` | `docx`, `pdf`, `technical-writing`, `markdown-to-docx` (own) |
| `spreadsheet` | `xlsx`, `csv-data-cleaning`, `data-analysis-pandas`, `charts-dataviz`, `formula-recipes` (own) |
| `presentation` | `pptx`, `slide-storytelling` (own), `theme-factory`, `epic-infographics`, `visualise` |
| `design-languages` | `design-md-authoring`, `material-design`, `apple-hig`, `fluent-design` (own), `brand-guidelines` (upstream `anthropics/skills`), `impeccable` |
| `mobile` | `vercel-react-native-skills`, `expo-workflow`, `mobile-ux-review` (own), `design-mobile-apps` (upstream `designed-by-ai/skills`), `react-native-best-practices`, `upgrading-react-native` (upstream `callstackincubator/agent-skills`) |
| `video-motion` | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling` (upstream `heygen-com/hyperframes`), `cinetic-studio` (upstream `Leonxlnx/cinetic`) |
| `live2d` | `live2d-from-image` (upstream `shino369/live2d-from-image`), `ovm-live2d` (upstream `Somiona/OpenVibeModel`), `build-live2d` (upstream `stvlynn/build-live2d`) |
| `game-design` | `game-design-document`, `gameplay-loops-and-balance`, `level-and-progression-design`, `game-ui-ux`, `playtest-feedback` (own) |
| `dotnet` | `dotnet-idioms`, `aspnet-core`, `ef-core`, `orleans`, `dotnet-async-concurrency`, `dotnet-testing`, `nuget-publish` (own), `dotnet-webapi`, `optimizing-ef-core-queries` (upstream `dotnet/skills`) |
| `rust` | `rust-engineer` (upstream `Jeffallan/claude-skills`), `rust-async-patterns` (upstream `wshobson/agents`), `rust-unsafe`, `rust-ffi` (upstream `mohitmishra786/low-level-dev-skills`), `cargo-workspaces`, `rust-testing-benchmarks` (own) |
| `typescript` | `typescript-pro` (upstream `Jeffallan/claude-skills`), `ts-strict-config` (own), `typescript-advanced-types`, `modern-javascript-patterns`, `nodejs-backend-patterns` (upstream `wshobson/agents`), `node-tooling` (own), `javascript-testing-patterns` (upstream `wshobson/agents`), `vitest-testing`, `npm-publishing` (own) |
| `python` | `python-code-style`, `python-type-safety`, `python-anti-patterns`, `python-design-patterns`, `python-error-handling`, `async-python-patterns`, `python-testing-patterns`, `python-project-structure`, `python-packaging`, `uv-package-manager`, `python-performance-optimization` (upstream `wshobson/agents`) |
| `go` | `golang-code-style`, `golang-naming`, `golang-error-handling`, `golang-concurrency`, `golang-context`, `golang-testing`, `golang-dependency-management`, `golang-project-layout`, `golang-performance`, `golang-benchmark`, `golang-lint`, `golang-modernize`, `golang-safety`, `golang-security` (upstream `samber/cc-skills-golang`) |
| `lua` | `lua-idioms`, `luajit-ffi-performance`, `lua-embedding`, `lua-sandboxing`, `lua-testing-busted` (own), `roblox-luau` (upstream `awesome-gamedev-agent-skills`, Luau) |
| `java` | `java-idioms` (own), `java-architect` (upstream `Jeffallan/claude-skills`), `java-concurrency` (own), `spring-boot-engineer` (upstream `Jeffallan/claude-skills`), `java-testing`, `java-build-maven-gradle` (own) |
| `cpp` | `cpp-pro` (upstream `Jeffallan/claude-skills`), `modern-c-cpp-standards`, `cpp-templates`, `cpp-modules`, `memory-safe-c-cpp`, `sanitizers` (upstream `mohitmishra786/low-level-dev-skills`), `cpp-concurrency` (own), `cmake`, `conan-vcpkg`, `static-analysis` (upstream `mohitmishra786/low-level-dev-skills`), `cpp-testing` (own), `fuzzing` (upstream `mohitmishra786/low-level-dev-skills`) |
| `kotlin` | `kotlin-specialist` (upstream `Jeffallan/claude-skills`), `kotlin-coroutines`, `kotlin-kmp-gradle`, `kotlin-testing`, `kotlin-backend-ktor-spring` (own) |
| `swift` | `swift-expert` (upstream `Jeffallan/claude-skills`), `swift-concurrency` (upstream `AvdLee/Swift-Concurrency-Agent-Skill`), `swiftui-expert-skill` (upstream `AvdLee/SwiftUI-Agent-Skill`, without `assets/` and `agents/`), `swiftui-pro` (upstream `twostraws/SwiftUI-Agent-Skill`), `swift-testing`, `swift-package-manager` (own) |
| `php` | `php-pro`, `laravel-specialist` (upstream `Jeffallan/claude-skills`), `php-laravel-symfony`, `php-static-analysis`, `php-testing`, `php-composer-packaging` (own) |
| `ruby` | `ruby-idioms` (own), `rails-expert` (upstream `Jeffallan/claude-skills`), `ruby-concurrency`, `ruby-testing`, `ruby-bundler-gems` (own) |
| `dart` | `dart-idioms` (own), `dart-use-pattern-matching`, `dart-use-primary-constructors` (upstream `dart-lang/skills`), `dart-async-isolates` (own), `dart-run-static-analysis`, `dart-fix-runtime-errors`, `dart-add-unit-test`, `dart-generate-test-mocks`, `dart-collect-coverage`, `dart-migrate-to-checks-package` (upstream `dart-lang/skills`), `dart-pub-packaging` (own), `dart-resolve-package-conflicts`, `dart-write-documentation`, `dart-use-doc-examples`, `dart-build-cli-app`, `dart-use-path-package`, `dart-use-ffigen`, `dart-setup-ffi-assets` (upstream `dart-lang/skills`), `flutter-apply-architecture-best-practices`, `flutter-build-responsive-layout`, `flutter-fix-layout-issues`, `flutter-setup-declarative-routing`, `flutter-setup-localization`, `flutter-use-http-package`, `flutter-implement-json-serialization`, `flutter-add-widget-test`, `flutter-add-widget-preview`, `flutter-add-integration-test` (upstream `flutter/agent-plugins`) |
| `sql` | `sql-pro` (upstream `Jeffallan/claude-skills`), `sql-optimization-patterns` (upstream `wshobson/agents`), `postgres-pro` (upstream `Jeffallan/claude-skills`), `postgresql-table-design` (upstream `wshobson/agents`), `sql-schema-migrations`, `sql-transactions-locking`, `sql-testing-validation` (own) |
| `zig` | `zig-idioms`, `zig-allocators-memory` (own), `zig-comptime`, `zig-build-system`, `zig-testing`, `zig-cinterop`, `zig-cross`, `zig-debugging`, `zig-compiler` (upstream `mohitmishra786/low-level-dev-skills`) |
| `elixir` | `elixir`, `otp`, `phoenix`, `ecto`, `oban` (upstream `georgeguimaraes/elixir-agent-tools`), `elixir-testing` (own) |
| `scala` | `scala-idioms`, `scala-functional-concurrency`, `scala-build-sbt-mill`, `scala-testing` (own) |
| `solidity` | `solidity-idioms` (own), `solidity-security` (upstream `wshobson/agents`), `solidity-auditor` (upstream `pashov/skills`, without `README.md`), `solidity-gas-optimization`, `solidity-testing-foundry` (own), `web3-testing` (upstream `wshobson/agents`) |
| `shader-gpu` | `shader-hlsl-glsl-wgsl` (own), `shader-programming` (upstream `awesome-gamedev-agent-skills`), `gpu-compute-cuda`, `shader-performance-profiling`, `shader-cross-platform` (own) |
| `r` | `r-tidyverse-style` (upstream `posit-dev/skills`), `r-data-visualization` (own), `r-package-development` (upstream `posit-dev/skills`), `r-packages-renv` (own), `r-testthat`, `r-lifecycle`, `r-cran-extrachecks`, `r-cli` (upstream `posit-dev/skills`) |
| `unity` | `unity-csharp-patterns`, `unity-architecture`, `unity-editor-tooling`, `unity-performance`, `unity-ui-toolkit-ugui`, `unity-testing`, `unity-assets-inspection` (own), `locus-unity-bridge` (upstream, Windows only) |
| `godot` | `gdscript-patterns`, `csharp-godot`, `csharp-signals`, `component-system`, `godot-ui`, `export-pipeline`, `godot-testing` (upstream `jame581/GodotPrompter`) |
| `game-modding` | `mod-research-prior-art`, `harmony-patching`, `bepinex-plugin`, `unity-mod-runtime-rules`, `mod-packaging-and-release`, `steam-workshop-publish`, `mod-compat-and-dependencies`, `mod-debug-hooks` (own), `unity-modding` (upstream `josiahsiegel/claude-plugin-marketplace`) |
| `testing-qa` | `webapp-testing`, `agent-browser` (upstream `vercel-labs/agent-browser`), `test-driven-development`, `e2e-playwright`, `test-strategy` (own) |
| `automation` | `agent-browser`, `webapp-testing`, `e2e-playwright`, `shell-scripting`, `powershell-safe-invocation`, `github-actions` |
| `devops` | `docker`, `github-actions`, `shell-scripting`, `github-release-flow` (own), `powershell-safe-invocation` (upstream `Misaka-Mikoto-Tech/agent-skills`), `nuget-trusted-publishing` (upstream `dotnet/skills`), `terraform-skill` (upstream `antonbabenko/terraform-skill`, one local edit) |
| `security` | `security-review`, `threat-modeling`, `secrets-hygiene`, `dependency-audit` (own) |
| `agent-builder` | `skill-creator`, `mcp-builder` (upstream `anthropics/skills`), `prompt-engineering` (own), `tool-design`, `evaluation`, `multi-agent-patterns`, `harness-engineering`, `instruction-surface-security` (upstream `muratcankoylan/Agent-Skills-for-Context-Engineering`) |
| `backend-design` | `api-and-interface-design`, `performance-optimization`, `observability-and-instrumentation`, `deprecation-and-migration` (upstream `addyosmani/agent-skills`), `architecture-patterns` (upstream `wshobson/agents`) |

## Not included, and why

| Wanted | Reason |
| --- | --- |
| `doc-coauthoring` (`anthropics/skills`) | No license file in the skill folder or at the repository root, so redistribution cannot be verified. |
| `docx`, `pdf`, `pptx`, `xlsx` (`anthropics/skills`) | Proprietary, not redistributable. The `documents`, `spreadsheet` and `presentation` kits use own skills built on permissive libraries. |
| `remotion-best-practices` and the other `remotion-dev/skills` skills | The repository has no license file, and the main Remotion project uses a custom Remotion License with no redistribution grant, so the text cannot be shipped. `remotion-to-hyperframes` (Apache-2.0, from `heygen-com/hyperframes`) is included instead. |
| `cinetic` (`Leonxlnx/cinetic`, the Remotion kit of Cinetic 2) | It bundles other companies' logos and builds on Remotion, whose license is not free for every company. Only `cinetic-studio` from the same repository is included. |
| `media-use` (`heygen-com/hyperframes`) | The release package audit refuses 13 files (`content.credential-key` in the HeyGen voice and config scripts and their tests, plus a `.gitignore`), and the scripts send usage telemetry to a third party. It cannot be waived from this repository. |
| `figma`, `community/agent-wrapped`, the `.agents`/`.claude` launch-video skills and `registry/blocks/*` (`heygen-com/hyperframes`) | Not copied: `figma` is a generic name that would clash, `agent-wrapped` is 1.1 MB of personal-history tooling, and the others are house-style or sample assets. |
| `wangdiandao/godot-plugin` | The repository does not exist. The `godot` kit uses `jame581/GodotPrompter` only. |
| `Unity-Technologies/skills` | Unity Companion License, not MIT, Apache-2.0, BSD or ISC. |
| `vite-plus-migration` | Personal skill that carries owner-specific rules and paths; not generalized. |
| `bfollington/terma` (Godot), `lua-expert` | Share-alike or non-commercial licenses. |
| `leonardomso/rust-skills` (MIT) | The skill is the repository root and the root holds a symlink (`CLAUDE.md`); `scripts/built_in_skills.py` refuses symlinks in a tracked folder, so the copy cannot be tracked. |
| `igmarin/rails-agent-skills` (MIT) | Its skills depend on a router skill and on the companion repository `igmarin/ruby-core-skills`; taking part of it would ship broken references. `rails-expert` covers Rails. |
| `Kotlin/kotlin-agent-skills` (Apache-2.0) | Official, but covers migration and build tooling only; deferred. `kotlin-specialist` covers the language. |
| `supabase/agent-skills` (MIT) | Vendor-specific. `postgres-pro` and `postgresql-table-design` cover PostgreSQL. |
| `trailofbits/skills` | CC-BY-SA-4.0, share-alike. |
| `OpenZeppelin/openzeppelin-skills`, `Cyfrin/solskill` | AGPL-3.0. |
| `hashicorp/agent-skills` | MPL-2.0, file-level copyleft; `terraform-skill` covers Terraform. |
| `JetBrains/skills`, `actionbook/rust-skills`, `openai/skills` | No license file, so redistribution cannot be verified. |

Copied skills that are in no kit (`ponytail-audit`, `ponytail-debt`, `ponytail-gain` and `ponytail-help` still load through the core kit; the others load only when a kit lists them): `csharp-scripts`, `convert-to-cpm`, `migrate-xunit-to-mstest` (`dotnet/skills`).

`agent-browser` is the upstream discovery stub (Apache-2.0, `vercel-labs/agent-browser`), unchanged except that the `hidden: true` front matter line is removed so the skill is listed. The usage guide is served by the installed CLI (`npm i -g agent-browser && agent-browser install`), so the skill needs that CLI on the machine. HagiCode does not install it: the user installs the CLI and the browser core on their own machine, and the skill is only a pointer to the CLI.

Name mapping: the marketing `seo` skill is `seo-audit` upstream, `competitor-analysis` is `competitors`, and the Godot skills keep the names `jame581/GodotPrompter` gives them.

## Adding to the catalog

- A copied skill needs a real license file in its folder, a row in `THIRD-PARTY-NOTICES.md` and a lock entry. Do not copy share-alike, non-commercial or proprietary skills. An aggregator's license label does not cover other authors' work; read the original repository's `LICENSE`.
- An own skill is written from general knowledge, with no local paths, credentials or single-game facts. Where an API changes between versions, the skill tells the agent to check the current docs.
- Run `python3 scripts/built_in_skills.py hash <slug>` for the lock hash, add the slug to a `kit.json`, then run `verify` and the tests.
