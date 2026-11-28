# 📜 Open Source Licenses

Main source: [choosealicense.com](https://choosealicense.com/) · [license list](https://choosealicense.com/licenses/) · [no license](https://choosealicense.com/no-permission/)

## 🌳 Choosing a license

```mermaid
flowchart TD
    START(["📦 I'm publishing my code"]):::start
    START --> Q0{"👥 Does my community already<br/>use a standard license?"}:::question
    Q0 -->|Yes| COMM["🤝 Use the same one"]:::neutral
    Q0 -->|No| Q1{"🔐 Do I want to keep<br/>ALL rights?"}:::question

    Q1 -->|Yes| NONE["🚫 No license<br/><i>all rights reserved</i>"]:::none
    Q1 -->|No| Q2{"🎁 Do I give up<br/>ALL my rights?"}:::question
    Q2 -->|Yes| UNL["🌍 Unlicense<br/><i>public domain</i>"]:::permissive
    Q2 -->|No| Q3{"♻️ Must modified versions<br/>stay open?"}:::question

    subgraph PERM ["🔓 PERMISSIVE: do whatever you want"]
        Q4{"🔬 Do I want explicit<br/>patent protection?"}:::question
        Q4 -->|Yes| APACHE["🛡️ Apache 2.0"]:::permissive
        Q4 -->|No| Q5{"🏷️ Forbid using my name<br/>to promote derived products?"}:::question
        Q5 -->|Yes| BSD["🎓 BSD-3-Clause"]:::permissive
        Q5 -->|No| Q6{"⚙️ Ship binaries<br/>without a license notice?"}:::question
        Q6 -->|Yes| BOOST["🚀 Boost 1.0"]:::permissive
        Q6 -->|"No: keep it simple"| MIT["⭐ MIT"]:::permissive
    end

    subgraph COPY ["🔒 COPYLEFT: modifications stay open"]
        Q7{"📏 How far does<br/>the obligation reach?"}:::question
        Q7 -->|"📁 Whole project"| Q8{"🌐 Is the software hosted<br/>as a web service?"}:::question
        Q8 -->|Yes| AGPL["🌐 AGPLv3"]:::strong
        Q8 -->|No| GPL["⭐ GPLv3"]:::strong
        Q7 -->|"📚 The library"| LGPL["📚 LGPLv3"]:::weak
        Q7 -->|"📄 File by file"| MPL["🦊 MPL 2.0"]:::weak
    end

    Q3 -->|"No"| Q4
    Q3 -->|"Yes"| Q7

    classDef start fill:#4c6ef5,stroke:#364fc7,color:#fff,font-weight:bold
    classDef question fill:#e7f5ff,stroke:#1c7ed6,color:#0b3d6b
    classDef permissive fill:#d3f9d8,stroke:#2f9e44,color:#1b4d24,font-weight:bold
    classDef weak fill:#fff3bf,stroke:#f08c00,color:#5c3d00,font-weight:bold
    classDef strong fill:#ffe3e3,stroke:#e03131,color:#6b1010,font-weight:bold
    classDef none fill:#e9ecef,stroke:#495057,color:#212529,font-weight:bold
    classDef neutral fill:#f3f0ff,stroke:#7048e8,color:#2b1a6b

    style PERM fill:#f4fcf5,stroke:#2f9e44,stroke-width:2px
    style COPY fill:#fff8f8,stroke:#e03131,stroke-width:2px
```

- 🟢 **Permissive** · 🟡 **Weak copyleft** · 🔴 **Strong copyleft** · ⚪ **No license** · ⭐ most used

## 🗂️ The 3 most used

| License | Type | Disclose source | Same license for… | State changes | Patents | Trademark | Network use | Can a closed product include it? | Examples |
|---|---|---|---|---|---|---|---|---|---|
| **MIT** | Permissive | ❌ | — | ❌ | ⚠️ not mentioned (unclear) | — not mentioned | ❌ | ✅ | React, Rails, Node.js, .NET |
| **Apache 2.0** | Permissive | ❌ | — | ✅ | ✅ granted + retaliation | 🚫 **withheld** | ❌ | ✅ | Kubernetes, Android, Swift |
| **GPLv3** | Strong copyleft | ✅ | whole project | ✅ | ✅ granted + retaliation | — not mentioned | ❌ | ❌ | Ansible, Bash, uBlock Origin |

## 🗃️ The others

| License | Type | Disclose source | Same license for… | State changes | Patents | Trademark | Network use | Can a closed product include it? | Examples |
|---|---|---|---|---|---|---|---|---|---|
| **AGPLv3** | Strong copyleft | ✅ | whole project | ✅ | ✅ granted + retaliation | — not mentioned | ✅ **counts as distribution** | ❌ | Mastodon, Nextcloud, Grafana |
| **LGPLv3** | Weak copyleft | ✅ (the library) | the library only | ✅ | ✅ granted + retaliation | — not mentioned | ❌ | ✅ if used through its interface | glibc (LGPL 2.1) |
| **MPL 2.0** | Weak copyleft | ✅ (the MPL files) | file by file | — | ✅ granted + retaliation | 🚫 **withheld** | ❌ | ✅ if the MPL files stay open | Firefox, Thunderbird |
| **BSD-3-Clause** ¹ | Permissive | ❌ | — | ❌ | ⚠️ not mentioned | 🚫 authors' names can't be used for promotion | ❌ | ✅ | Django, NumPy, Flask |
| **Boost 1.0** | Permissive | ❌ | — | ❌ | ⚠️ not mentioned | — not mentioned | ❌ | ✅ (no notice needed for binaries) | Boost libraries (C++) |
| **Unlicense** | Public domain | ❌ | — | ❌ | ⚠️ not mentioned | — | ❌ | ✅ | yt-dlp |
| **No license** | All rights reserved | — | — | — | ❌ | ❌ | — | ❌ **nothing is allowed** | — |

- **Every license** allows commercial use, modification, distribution and private use, and excludes the author's **warranty** and **liability**.
- **Every license** (except Unlicense) requires **keeping the license and copyright notice**.
- ¹ BSD is not on choosealicense.com's list. BSD-2-Clause is nearly identical to MIT.

## 🔑 Vocabulary

- **Copyleft**: modified versions must stay under the same license, so they stay open. The opposite of a **permissive** license.
- **Copyright**: protects the **code as written**. This is what the license shares.
- **Patent**: protects a **technique or algorithm**, even when rewritten from scratch.
- **Trademark**: protects the **name and logo**. You can fork Firefox, but you can't call it Firefox.
- **Distribution**: giving someone a copy of the software. This is what triggers the GPL's obligations. Private use requires publishing nothing.

| Right | Protects | Example |
|---|---|---|
| **Copyright** | The code as written | A `.py` file |
| **Trademark** | The name and logo | "Firefox", the fox logo |
| **Patent** | The idea or technique | A patented compression algorithm |

## 🌐 GPL vs AGPL: the difference is the network

- **GPL**: a website running modified GPL code **distributes nothing**, since users never get a copy. So it has nothing to publish: this is the **SaaS loophole**.
- **AGPL**: a user interacting with the software **remotely, over a network**, counts as if they had received a copy. You must give them access to the modified code (a "Source code" link).
- 👉 **AGPL = GPL + a network rule**. The choice for software meant to be hosted (Mastodon, Nextcloud).

## 🔀 Compatibility: mixing code

The GPL rule: **any distributed work that includes GPL code must be entirely under the GPL**.

- ❌ **An MIT project includes a GPL library**: the distributed whole becomes GPL. The "MIT" label becomes **misleading**, since a company can no longer put the project in a closed product. Only two options: switch to GPL, or don't use the library.
- ✅ **A GPL project includes an MIT library**: MIT only asks to keep its notice, and doesn't forbid putting the whole under a stricter license.
- 👉 **Direction matters**: the GPL is **viral**, it spreads to whatever includes it.
- ❌ **Apache 2.0 + GPLv2**: incompatible because of the patent clauses. With **GPLv3** ✅.
- 🔁 **Dual license** `MIT OR Apache-2.0`: the user picks one. The standard in Rust.
- ⚠️ For a plain `import` in Python, it's **debated**: the FSF considers it a combined work. When in doubt, follow the cautious rule.

## ⚔️ Patent retaliation

A **non-aggression pact**: "I give you my patents, but if you attack, you lose everything."

1. **The gift**: **Alpha** contributes code using a technique it patented. Every user automatically gets the right to use that patent.
2. **The attack**: **Beta** uses the project, then sues someone claiming the project infringes **its** patent.
3. **The retaliation**: Beta **automatically loses** its patent licenses on the project. Alpha can now sue it back.

What you lose depends on the license:
- **Apache 2.0**: only the **patent licenses**. The right to use the code remains.
- **GPLv3 / MPL 2.0**: potentially **all rights** to the software.

## 🚫 No license

- **By default**: all rights reserved. Nobody can copy, modify or redistribute.
- **Public GitHub repo**: others can only **view** and **fork** it (GitHub ToS), nothing more.
- **With several contributors**: each one holds their own rights, and **changing the license later needs everyone's agreement**.
- **To give up all rights**: use a license like Unlicense. "No license" doesn't do it.
- **To use a project with no license**: ask the maintainers for one (issue or PR), find an alternative, or negotiate a private license.

## 🛠️ Applying a license (Python)

- **`LICENSE` file** at the root: full text, year and names (`Copyright (c) 2026 Name1, Name2`).
- **`pyproject.toml`**: `license = "MIT"` (SPDX identifier, PEP 639) and `license-files = ["LICENSE"]`. This syntax needs a recent build backend.
- **GitHub** detects the `LICENSE` file automatically and shows the license on the repo.
- **SPDX identifiers**: `MIT`, `Apache-2.0`, `GPL-3.0-only`, `GPL-3.0-or-later`, `AGPL-3.0-only`, `LGPL-3.0-only`, `MPL-2.0`, `BSD-3-Clause`, `BSL-1.0`, `Unlicense`.
