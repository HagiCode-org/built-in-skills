# Skill Kit catalog

The Skill Kits that ship with the built-in skill set. A kit is a folder under `content/.kits/` and may list only skills that exist under `content/`. The rules for kits are in `README.md`, section "Skill Kits". The server also has one fixed, read-only Core Skill Kit (`default`) that every Hero loads before the kits it is bound to. Its members are set in the server, not in a folder here: `hagi`, `monospecs`, `create-private-repo-into-monospec`, `repo-kit-binding`, `systematic-debugging`, `verification-before-completion`, `brainstorming`, `writing-plans`, `test-driven-development`, `requesting-code-review`, `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `visualise`, `impeccable` and `humanizer`. A skill that is in no kit and not in the core kit is loaded only by a Hero whose bound kit lists it.

Kit icons (`icon.avif`) are optional and drawn from `art/kit-icons.json`; the rules are in `README.md`, section "Kit icons". Every kit has an icon.

## Source classes

| Mark | Meaning |
| --- | --- |
| upstream | Copied from another project. Its license file (and `NOTICE`) is in the skill folder, its source is in the lock file and its row is in `THIRD-PARTY-NOTICES.md`. Only sources with a real MIT, Apache-2.0, BSD or ISC license file were copied. |
| own | Written by HagiCode for this repository (MIT). The lock source is `local`. |

## Kits

| Kit id | Skills |
| --- | --- |
| `designer` | `impeccable`, `frontend-design`, `web-design-guidelines`, `emil-design-eng`, `theme-factory`, `visualise`, `epic-infographics` |
| `frontend` | `vercel-react-best-practices`, `vercel-composition-patterns`, `vercel-react-view-transitions`, `vercel-react-native-skills`, `web-design-guidelines`, `webapp-testing`, `accessibility-wcag` (own), `tailwind-shadcn` (own), `vue-best-practices`, `vue-debug-guides`, `vue-testing-best-practices` (upstream `vuejs-ai/skills`) |
| `hagicode-extend` | `repo-workflow` (own) |
| `writer` | `humanizer`, `copywriting`, `copy-editing` (upstream `marketingskills`), `internal-comms` (upstream `anthropics/skills`), `chinese-writing-style` (own). Its `directive` makes the Chinese AI-tone pass mandatory for every Chinese text |
| `localization` | `doc-translation`, `hagi18n` (own, from HagiCode repositories), `i18n-review`, `terminology-glossary` (own) |
| `marketing` | `content-strategy`, `seo-audit`, `cro`, `product-marketing`, `launch`, `competitor-profiling` (upstream `marketingskills`), `reddit-automation` (upstream `flowkit-labs/skills`) |
| `research` | `deep-research`, `source-citation`, `fact-check`, `summarize-report` (own), `competitors` (upstream `marketingskills`) |
| `product-management` | `prd-writing`, `user-stories`, `roadmap-prioritization`, `release-notes` (own), `define-hypothesis`, `define-opportunity-tree`, `discover-interview-synthesis`, `discover-journey-map` (upstream `product-on-purpose/pm-skills`), `product-lens` (own) |
| `documents` | `docx`, `pdf`, `technical-writing`, `markdown-to-docx` (own) |
| `spreadsheet` | `xlsx`, `csv-data-cleaning`, `data-analysis-pandas`, `charts-dataviz`, `formula-recipes` (own) |
| `presentation` | `pptx`, `slide-storytelling` (own), `theme-factory`, `epic-infographics`, `visualise` |
| `design-languages` | `design-md-authoring`, `material-design`, `apple-hig`, `fluent-design` (own), `brand-guidelines` (upstream `anthropics/skills`), `impeccable` |
| `mobile` | `vercel-react-native-skills`, `expo-workflow`, `mobile-ux-review` (own), `design-mobile-apps` (upstream `designed-by-ai/skills`), `react-native-best-practices`, `upgrading-react-native` (upstream `callstackincubator/agent-skills`) |
| `video-motion` | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling` (upstream `heygen-com/hyperframes`) |
| `game-design` | `game-design-document`, `gameplay-loops-and-balance`, `level-and-progression-design`, `game-ui-ux`, `playtest-feedback` (own) |
| `dotnet` | `dotnet-idioms`, `aspnet-core`, `ef-core`, `orleans`, `dotnet-async-concurrency`, `dotnet-testing`, `nuget-publish` (own), `dotnet-webapi`, `optimizing-ef-core-queries` (upstream `dotnet/skills`) |
| `rust` | `rust-ownership-lifetimes`, `rust-error-handling`, `rust-async-tokio`, `cargo-workspaces`, `rust-clippy-unsafe-ffi`, `rust-testing-benchmarks` (own) |
| `typescript` | `ts-strict-config`, `ts-type-patterns`, `node-tooling`, `vitest-testing`, `npm-publishing` (own) |
| `python` | `py-idioms`, `py-error-handling`, `py-concurrency`, `py-testing`, `py-packaging`, `py-performance` (own) |
| `go` | `go-idioms`, `go-error-handling`, `go-concurrency`, `go-testing`, `go-modules-packaging`, `go-performance` (own) |
| `lua` | `lua-idioms`, `luajit-ffi-performance`, `lua-embedding`, `lua-sandboxing`, `lua-testing-busted` (own), `roblox-luau` (upstream `awesome-gamedev-agent-skills`, Luau) |
| `java` | `java-idioms`, `java-concurrency`, `java-spring-patterns`, `java-testing`, `java-build-maven-gradle` (own) |
| `cpp` | `cpp-modern-idioms`, `cpp-memory-safety`, `cpp-concurrency`, `cpp-cmake-packaging`, `cpp-testing` (own) |
| `kotlin` | `kotlin-idioms`, `kotlin-coroutines`, `kotlin-kmp-gradle`, `kotlin-testing`, `kotlin-backend-ktor-spring` (own) |
| `swift` | `swift-idioms`, `swift-concurrency`, `swift-swiftui-patterns`, `swift-testing`, `swift-package-manager` (own) |
| `php` | `php-modern-idioms`, `php-laravel-symfony`, `php-static-analysis`, `php-testing`, `php-composer-packaging` (own) |
| `ruby` | `ruby-idioms`, `ruby-rails-patterns`, `ruby-concurrency`, `ruby-testing`, `ruby-bundler-gems` (own) |
| `dart` | `dart-idioms`, `dart-async-isolates`, `dart-flutter-patterns`, `dart-testing`, `dart-pub-packaging` (own) |
| `sql` | `sql-query-patterns`, `sql-indexing-tuning`, `sql-schema-migrations`, `sql-transactions-locking`, `sql-testing-validation` (own) |
| `zig` | `zig-idioms`, `zig-allocators-memory`, `zig-build-system`, `zig-testing` (own) |
| `elixir` | `elixir-idioms`, `elixir-otp-concurrency`, `elixir-phoenix-ecto`, `elixir-testing` (own) |
| `scala` | `scala-idioms`, `scala-functional-concurrency`, `scala-build-sbt-mill`, `scala-testing` (own) |
| `solidity` | `solidity-idioms`, `solidity-security`, `solidity-gas-optimization`, `solidity-testing-foundry` (own) |
| `shader-gpu` | `shader-hlsl-glsl-wgsl`, `gpu-compute-cuda`, `shader-performance-profiling`, `shader-cross-platform` (own) |
| `r` | `r-idioms-tidyverse`, `r-data-visualization`, `r-packages-renv`, `r-testing-testthat` (own) |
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
| `media-use` (`heygen-com/hyperframes`) | The release package audit refuses 13 files (`content.credential-key` in the HeyGen voice and config scripts and their tests, plus a `.gitignore`), and the scripts send usage telemetry to a third party. It cannot be waived from this repository. |
| `figma`, `community/agent-wrapped`, the `.agents`/`.claude` launch-video skills and `registry/blocks/*` (`heygen-com/hyperframes`) | Not copied: `figma` is a generic name that would clash, `agent-wrapped` is 1.1 MB of personal-history tooling, and the others are house-style or sample assets. |
| `wangdiandao/godot-plugin` | The repository does not exist. The `godot` kit uses `jame581/GodotPrompter` only. |
| `Unity-Technologies/skills` | Unity Companion License, not MIT, Apache-2.0, BSD or ISC. |
| `vite-plus-migration` | Personal skill that carries owner-specific rules and paths; not generalized. |
| `bfollington/terma` (Godot), `lua-expert` | Share-alike or non-commercial licenses. |

Copied skills that are in no kit (`ponytail-audit`, `ponytail-debt`, `ponytail-gain` and `ponytail-help` still load through the core kit; the others load only when a kit lists them): `csharp-scripts`, `convert-to-cpm`, `migrate-xunit-to-mstest` (`dotnet/skills`).

`agent-browser` is the upstream discovery stub (Apache-2.0, `vercel-labs/agent-browser`), unchanged except that the `hidden: true` front matter line is removed so the skill is listed. The usage guide is served by the installed CLI (`npm i -g agent-browser && agent-browser install`), so the skill needs that CLI on the machine. HagiCode does not install it: the user installs the CLI and the browser core on their own machine, and the skill is only a pointer to the CLI.

Name mapping: the marketing `seo` skill is `seo-audit` upstream, `competitor-analysis` is `competitors`, and the Godot skills keep the names `jame581/GodotPrompter` gives them.

## Adding to the catalog

- A copied skill needs a real license file in its folder, a row in `THIRD-PARTY-NOTICES.md` and a lock entry. Do not copy share-alike, non-commercial or proprietary skills. An aggregator's license label does not cover other authors' work; read the original repository's `LICENSE`.
- An own skill is written from general knowledge, with no local paths, credentials or single-game facts. Where an API changes between versions, the skill tells the agent to check the current docs.
- Run `python3 scripts/built_in_skills.py hash <slug>` for the lock hash, add the slug to a `kit.json`, then run `verify` and the tests.
