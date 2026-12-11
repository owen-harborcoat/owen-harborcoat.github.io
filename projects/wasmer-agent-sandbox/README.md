# Wasmer Agent Sandbox

Solo open-source library, Sep 2026 - Nov 2026. TypeScript, Wasmer SDK, Vercel AI SDK, LangChain.

Source: [owen-harborcoat/wasmer-agent-sandbox](https://github.com/owen-harborcoat/wasmer-agent-sandbox)

## What it does

Three packages, 67 commits. The library runs local Wasmer WebAssembly sandboxes as the execution backend for the Vercel AI SDK (sandbox session and harness provider) and LangChain Deep Agents. The Deep Agents backend passes LangChain's standard sandbox tests.

Secure defaults:

- Networking is off by default.
- No host-environment inheritance.
- Default limits are a 60 s timeout and a 1 MiB output cap.
- A host-side timeout backstop kills guests the SDK timeout misses.
- Guest output is treated as untrusted.

## Upstream

Found and reported 7 upstream Wasmer SDK, runtime, and Edge.js issues, including one open pull request: [wasmerio/wasmer-sdk#554](https://github.com/wasmerio/wasmer-sdk/pull/554). That pull request is open. Wasmer closed 2 of the reported issues in [wasmerio/wasmer-sdk#578](https://github.com/wasmerio/wasmer-sdk/pull/578).

Also built a conformance lab for the alpha Wasmer SDK, and a standalone repro for an SDK worker-init deadlock.

Checked fixes:

- Kill-close hangs in CI went from 11/35 jobs to 0/35.
- Edge.js memory after 60 sandboxes fell from about 1.9 GB to 580-665 MB.
- A Node 24 V8 crash goes away with an upstream V8 cherry-pick (0 crashes in 191 processes).

## CI

GitHub Actions on Ubuntu and Windows (4 workflows): CI with a nightly latest-SDK job, plus stress and Node-matrix workflows.
