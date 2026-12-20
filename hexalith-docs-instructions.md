# Hexalith documentation rules

Hexalith.Docs owns the rule catalog in `docs/documentation-standard.md`.
Keep these instructions aligned with it. Cite the same IDs in reviews.
Help readers decide whether a module fits and reach their first result.
Address the reader as “you”. Use active voice, sentence-case headings and
short, numbered steps. Define unfamiliar terms and show results in text.

## Help readers choose a module

- **D-README** Keep one README at the root and none under `.github`. Show the
  purpose and audience in the first five lines. Use GitHub's outline. Give the
  title and description, live badges, “What it does and who it's for”,
  “Quickstart”, “Packages” for publishers, “Documentation”, “Part of Hexalith”,
  “Contributing” and “License” in that order. Never add content after License.
- **D-LENGTH** Limit the README to 150 lines, the audience section to five and
  each quickstart to 30 including its prompt. Record a reviewed exception if
  the time target requires a longer block.
- **D-IDENTITY** Use “business module” and “technical module” in public pages.
  An architecture guide's “domain module” is a “business module”. Copy the
  confirmed registry description verbatim into the README, GitHub About and
  organization profile. Use one sentence of at most 120 characters. Start
  each package description with the corresponding README sentence.
- **D-BADGE** Show at most five live badges from this repository. Include CI
  on the default branch and license, NuGet version for publishers, and Sonar
  quality gate and coverage for .NET builds once analysis and the registry
  key are in place. Check each image and destination.

## Put details where readers need them

- **D-PACKAGE** Give each package one table row with purpose and NuGet link.
  Keep package-specific READMEs and link back to the repository. Compare each
  packed README with its intended source and check the latest NuGet page
  after republishing.
- **D-RENDER** Use absolute HTTPS links and images across files in READMEs.
  Choose NuGet-trusted image hosts, descriptive links and meaningful alt text.
  Check GitHub and NuGet rendering. Keep essential information in text.
- **D-LOCATION** Keep history in GitHub Releases. Put build, test and debug
  steps in `docs/development.md`, operator procedures in `docs/operations.md`
  and cross-module guides in Hexalith.Docs.
- **D-PLANNING** Exclude planning IDs, run evidence, raw hashes in prose and
  links to internal planning folders from reader pages. Allow only reviewed
  references to pinned actions or submodules.
- **D-COMMUNITY** Link to published organization community files and let
  GitHub inherit them. Put local contributor steps in the development guide.
  Confirm rights before adding each module's local MIT license.

## Guide the first action

- **D-QUICKSTART** Follow registry order. For “Use the package”, install and
  run the displayed code against a package built from the same source. Follow
  consecutive `csharp` blocks with one `text` block of expected output. For
  “Use the tool”, install it and show expected output. For “Run it”, use the
  pinned `hexalith-module` tool and make the first call through that run's
  Hexalith.McpCli. Only Platform uses `aspire run`. Qualify “Run it” before
  publication. Use “Start here” when the registry lists no blocks.
- **D-PREREQUISITES** Before the first command, list versions, accounts,
  host changes, Docker privileges and other prerequisites. Match the dev
  container to the repository SDK. Record Aspire CLI, Dapr CLI and runtime,
  and Docker-in-Docker versions. Stay within the documented environment.
- **D-PROMPT** Begin each action prompt with the exact line
  `You are running a Hexalith quickstart.`
  Put the prompt in a separate `text` block after any expected output.
  Include prerequisites, the manual steps' single setup command and result
  check. Simplify the command to fit ten prompt lines. Limit changes to the
  clone or container. Wait for confirmation that readers entered secrets in a
  hidden prompt or Git-ignored file. Never request secret values in chat.

## Verify before publication

- **D-LINK** Resolve self-links at the reviewed revision. Check other Hexalith
  targets and external destinations at migration. Report deduplicated
  external links and badge hosts weekly.
- **D-EVIDENCE** Time clean runs from prerequisite acquisition through the
  verified result. Allow five minutes for package or tool, 15 for a module
  and 20 for the full Platform journey. Record agent tool, version, model,
  prompt, times, result and friction. Require two of three unaided passes
  and an outside tester's confirmation of the Platform journey before launch.
- **D-ENFORCEMENT** Start in warning mode. After review and migration, fail
  checks on root and package READMEs and directly linked docs. Report on
  other pages. Record suppressions and reasons. Never suppress badges.
  Limit planning exceptions to reviewed pinned action or submodule hashes.
- **D-PUBLIC** Publish Platform's “Run it” and “Try it” link after both agent
  trials qualify on the same candidate. Announce after the human trial and
  all launch checks pass. Record exposure reviews privately before making
  repositories public. Separate public access, package publication and live
  badge evidence from local results.
