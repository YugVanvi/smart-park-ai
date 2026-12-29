# 🤖 SmartPark AI - Workspace Agent Directory (`.agents/`)

Welcome to the **SmartPark AI Workspace Customization Root**. This directory provides instructions, architectural rules, system mindmaps, and operational skills for AI agents working on the SmartPark AI codebase.

---

## 📂 Directory Structure & Inventory

```
.agents/
├── README.md                  # This directory guide & inventory
├── AGENTS.md                  # Master Ground Truth & Single Source of Truth (SSOT)
├── MINDMAP.md                 # Visual Mermaid mindmap & component architecture map
├── rules/
│   ├── ground_truth.md        # Rule enforcing documentation & state synchronization
│   ├── api_contracts.md       # Flask REST API request/response contracts
│   └── alpr_pipeline.md       # CV, OpenCV motion, PyTorch EDSR & OCR rules
└── skills/
    ├── alpr-testing/
    │   └── SKILL.md           # Step-by-step ALPR test & simulation runbook
    └── db-management/
        └── SKILL.md           # SQLite database inspection & maintenance runbook
```

---

## 🎯 How Agents Use This Directory

1. **Ground Truth Verification**: Whenever making architectural or state changes, agents inspect [`.agents/AGENTS.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/AGENTS.md).
2. **Visual Mapping**: System structure and REST endpoints are mapped in [`.agents/MINDMAP.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/MINDMAP.md).
3. **API Contracts**: API payload signatures are enforced via [`.agents/rules/api_contracts.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/rules/api_contracts.md).
4. **ALPR Parameters**: Computer vision thresholds and OCR regex rules are documented in [`.agents/rules/alpr_pipeline.md`](file:///c:/Users/YUG/OneDrive/Desktop/Smart%20PArk/.agents/rules/alpr_pipeline.md).
5. **Operational Skills**: Tasks like running ALPR tests or inspecting `smartpark.db` leverage specialized skills in `.agents/skills/`.
