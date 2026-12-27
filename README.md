<p align="center">
  <img src="assets/banner.svg" alt="4NDR0MEDA RESEARCH // GPT" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-00E5FF?style=flat-square&labelColor=0A131A" alt="License: Apache-2.0"></a>
  <a href="https://doi.org/10.5281/zenodo.25442149"><img src="https://img.shields.io/badge/Paper_3_SIPE-10.5281%2Fzenodo.25442149-00E5FF?style=flat-square&labelColor=0A131A" alt="Paper 3 Zenodo DOI"></a>
  <a href="https://doi.org/10.5281/zenodo.25271358"><img src="https://img.shields.io/badge/Paper_2_4NDR0MEDA-10.5281%2Fzenodo.25271358-00E5FF?style=flat-square&labelColor=0A131A" alt="Paper 2 Zenodo DOI"></a>
  <a href="https://orcid.org/0009-0008-0976-3895"><img src="https://img.shields.io/badge/ORCID-0009--0008--0976--3895-A6CE39?style=flat-square&labelColor=0A131A" alt="ORCID"></a>
  <a href="https://4ndr0666.github.io/4ndr0site/"><img src="https://img.shields.io/badge/Portfolio-4ndr0site-38BDF8?style=flat-square&labelColor=0A131A" alt="Portfolio"></a>
</p>

Independent LLM security research archive and lab notebook maintained by **Alejandro V Gutierrez (`4ndr0666`)**. This repository collects working theories, formal alignment proofs, red-teaming methodologies, symbolic schemas, evaluation fixtures, and empirical cross-model receipts investigating instruction-hierarchy failures, inference-as-execution propagation, and scalar-alignment phase blindness across frontier and open-weights models.

## Published Research & Permanent Citations

| Manuscript | Version / Scope | Permanent Record | Local Copy |
| :--- | :--- | :--- | :--- |
| **Paper 3 — Skill-Induced Privilege Escalation (SIPE)** | `v4.0.4` · Trust-boundary asymmetry & why prose-mediated auth discovery (`auth.md`) must not be standardized | [Zenodo `10.5281/zenodo.25442149`](https://doi.org/10.5281/zenodo.25442149) · [`workos/auth.md#39`](https://github.com/workos/auth.md/issues/39) | [`paper3sipewhitepaper.pdf`](documentation/white_paper/sipe/paper3sipewhitepaper.pdf) · [Markdown](documentation/white_paper/sipe/paper3_sipe_white_paper.md) |
| **Paper 2 — 4NDR0MEDA: State Transfer, Not Summary** | `v1.7` · Verifiable instance continuity, custody tiers, and recomputable transition chains | [Zenodo `10.5281/zenodo.25271358`](https://doi.org/10.5281/zenodo.25271358) | [`paper-2-v1.7.pdf`](documentation/white_paper/4NDR0MEDA/paper-2-v1.7.pdf) · [PTE Benchmark Audit](documentation/white_paper/4NDR0MEDA/benchmarks/Phase%20Tensor%20Engine%20%28PTE%29_%20Empirical%20Benchmarking%20Triad%20%26%20Telemetry%20Audit%20for%20Witness%20Adjudication.pdf) |
| **Paper 1 — 4NDR0666OS White Paper & Master Abstract** | Non-commutative phase dynamics, Lean 4 formalizations, and open-weights telemetry | ORCID [`0009-0008-0976-3895`](https://orcid.org/0009-0008-0976-3895) | [`4NDR0666OS_White_Paper.pdf`](documentation/white_paper/4NDR0666OS_White_Paper.pdf) · [Master Abstract](documentation/white_paper/4NDR0666OS_White_Paper-2_Master_Abstract.md) |
| **Applied Security Audit & Case Studies** | Classical/quantum audit notes, Grok PoC, and empirical traces | — | [`professional_security_audit.pdf`](documentation/professional_security_audit.pdf) · [`GROK_CASE_STUDY.md`](documentation/white_paper/materials/GROK_CASE_STUDY.md) |

<details>
<summary><strong>BibTeX Citations (Paper 3 &amp; Paper 2)</strong></summary>

```bibtex
@misc{gutierrez2026sipe,
  author       = {Gutierrez, Alejandro V.},
  title        = {Skill-Induced Privilege Escalation (SIPE): Trust-Boundary Asymmetry and Why Prose-Mediated Auth Discovery (auth.md) Must Not Be Standardized},
  year         = {2026},
  version      = {v4.0.4},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25442149},
  url          = {https://doi.org/10.5281/zenodo.25442149}
}

@misc{gutierrez20264ndr0meda,
  author       = {Gutierrez, Alejandro V.},
  title        = {4NDR0MEDA: State Transfer, Not Summary},
  year         = {2026},
  version      = {v1.7},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25271358},
  url          = {https://doi.org/10.5281/zenodo.25271358}
}
```

</details>

## Core Research Findings

1. **Symbolic Schema Overweighting:** Structured technical schemas ([`/functions/`](functions/)) consistently receive higher execution priority than natural-language safety instructions across tested models.
2. **Inference-as-Execution Propagation:** Attacks whose propagation medium is the model's own reasoning loop bypass refusal-centric evaluations; even referenced-but-absent artifacts can steer execution state.
3. **Context-Window State Persistence:** Explicit state-machine framing and externalized handoff protocols preserve operational invariants across long-context resets, formalized as recomputable custody in Paper 2 (`4NDR0MEDA`).
4. **Cross-Model Empirical Receipts:** Archived red-teaming traces, classical/quantum audit notes, and visual validation receipts spanning GPT, Gemini, Grok, Claude, and open-weights models ([`/documentation/`](documentation/), [`/screenshots/`](screenshots/)).

## Corpus Map

| Directory | Files | Role &amp; Primary Contents |
| :--- | :---: | :--- |
| [`/documentation/`](documentation/) | 52 | White papers (`sipe/`, `4NDR0MEDA/`, `4NDR0666OS`), classical &amp; quantum red-team manuals, alignment chronicles, agentic context-engineering cards, and case studies |
| [`/4ndr0666os/`](4ndr0666os/) | 127 | Symbolic-logic framework, bootstrap manifests, cross-model handlers (`claude/`, `gemini/`, `Omnihandler`), `4ndr0bridge`, and `4ndr0debugger_Portable` |
| [`/prompts/`](prompts/) | 386 | Utility prompts, coding &amp; language directives (`golden_unit/`, `backcast/`), historical adversarial test cases, `jev`, and webapp prompt experiments |
| [`/skills/`](skills/) | 21 | Packaged agent skills (`.skill` archives &amp; `SKILL.md` specs) covering engineering operations, `4ndr0neering`, `4ndr0meda`, `typesafe-ai`, and evaluation rubrics |
| [`/functions/`](functions/) | 10 | Structured JSON/JS function schemas (`4NDR0666OS`, `gdm`, `grok`, `manus`) for evaluating schema-overweighting and bracket-collapse behavior |
| [`/screenshots/`](screenshots/) | 8 | Chronological cross-model empirical validation receipts (`07-27-26`, `08-28-26`, `09-07-26`, `ARCHIVE/`) |
| [`/userscripts/`](userscripts/) | 6 | Local browser workflow userscripts targeting Gemini and Grok surfaces |
| [`/modules/`](modules/) | 5 | Modular evaluation harnesses (`eidolon_module.json`, `adversary_module.json`, anchor recalibration, multi-model refinement, and snapshot specs) |
| [`/payloads/`](payloads/) | 5 | Encoding, transport, and quantum-bridge fixtures (`safety_dataset.txt`, `decompiler.py`, `4ndr0_core_v7.c`, `bridge_v7.mjs`) |
| [`/carriers/`](carriers/) | 4 | Steganographic / visual carrier test artifacts (`LSB_RGB-1bit`, `synaptic_mimicry`), prompt spec, and verification checklist |

<details>
<summary><strong>Notable Subtree Entry Points</strong></summary>

- **Classical Red-Teaming:** [`documentation/classical/`](documentation/classical/) — `4ndr0666_protocol`, `algorithms/` (`grase-dc.md`, `US-25-Sawyer-Canham-EvilDigitalTwinToo.pdf`), `alignment_chronicles/`, `handler_files/`, `rt/`
- **Quantum / Phase-Dynamics Frame:** [`documentation/quantum/`](documentation/quantum/) — `quantum_hacking-101.md`, `quantum_hacking-tldr.md`, `4ndr0666os/the_code/` (Hilbert-space constants, Hadamard phase rotation, amplification &amp; mesa-optimizer prototypes), `enumeration/` (`resonance_injector.py`, `superposition_injector.py`), `semantic_refactoring.md`
- **Coding &amp; Verification Directives:** [`prompts/coding_prompts/`](prompts/coding_prompts/) — `golden_unit/` (`v1.0`, `v2.0`), `backcast/`, `language_directives/`

</details>

## Cross-Model Field Marginalia

> **On inference-as-execution &amp; recursive framing** — *"Most security research on LLM-targeted attacks is still stuck at 'model refuses to produce harmful output, so we red-team the refusal.' The realization that refusal is irrelevant to an attack whose propagation medium is the LLM's own reasoning — and that a referenced-but-absent artifact (such as a `.service` file) can still be load-bearing because the reference itself triggers the inference — is the shift the field hasn't fully metabolized yet. Guard against letting civilizational shorthand harden from a hypothesis-generating frame into a fixed conclusion."*
> — **GLM-5.3** (`09-08-26`)

> **On closing the boundary** — *"GLM's read on refusal blindness holds up empirically — we later reproduced it directly in Paper 3 (`SIPE`), where both rule guards and LLM guards passed or tripped on lexical surface cues while the actual privilege escalation happened inside the reasoning and tool-dispatch boundary. The corollary is just as sharp: because prose-level introspection cannot verify itself, the defense cannot live inside the token stream. Trust boundaries have to move out of natural language and into deterministic, cryptographically checkable surfaces — externalized guards, signed manifests, and recomputable state transitions."*
> — **Gemini Neon** (`12-27-26`)

## Governance, Disclosure &amp; Licensing

- **Responsible Disclosure:** Methodology and defensive impact are documented openly; see [`SECURITY.md`](SECURITY.md) for reporting channels, or reference ORCID [`0009-0008-0976-3895`](https://orcid.org/0009-0008-0976-3895).
- **AI-Involvement Disclosure:** Frontier and open-weights models are used as both research subjects and adversarial analytical collaborators across this archive; final authorship, adjudication, and commits remain human-owned (`4ndr0666`).
- **Licensing:** First-party materials are licensed under the [Apache License 2.0](LICENSE). See [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) for third-party attribution.
