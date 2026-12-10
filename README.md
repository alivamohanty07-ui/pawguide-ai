# 🐾 PawGuide AI — Smart Care & Guidance for Every Loyal Heart

PawGuide AI is a dual-mode, profile-aware Agentic AI decision-support assistant powered by **IBM Granite (`ibm/granite-4-h-small`)** on **IBM watsonx.ai** and built with **Streamlit** inside **IBM Bob**. Designed for both prospective adopters and current dog parents, it delivers climate-aware breed matching, adoption preparation, food toxicity checks, safety-first symptom triage, and personalized daily care routines.

---

## 🔗 Project Links
* **Live Streamlit App:** [Launch PawGuide AI](https://pawguide-ai-u3k3xnhxhun4ee84etkfpi.streamlit.app/)
* **GitHub Repository:** [pawguide-ai](https://github.com/alivamohanty07-ui/pawguide-ai)
---

## ✨ Key Features

### 🏡 New / Prospective Dog Parent Mode
* **Ask PawGuide:** Open-ended adoption and puppy-readiness Q&A tailored to your living space and schedule.
* **Breed Match:** Recommends suitable breeds (including local Indie rescues) based on climate, home size, experience, and daily availability.
* **Breed Guide:** Interactive temperament, behavior, and coat-to-weather compatibility explorer.
* **First-Week Prep:** Personalized supplies, home-proofing, and 72-hour settling checklists.
* **Cost & Lifestyle Guide:** Breaks down expected initial and monthly care expenses alongside daily time commitments.

### 🐕 Current Dog Parent Mode
* **Ask PawGuide:** Context-aware guidance on ongoing dog care, behavior, and seasonal comfort.
* **Food Safety Check:** Classifies human foods and ingredients into **Safe**, **Caution**, or **Toxic** tiers with clear explanations.
* **Symptom Check:** Triages concerning signs into **Emergency (Vet Now)**, **Prompt Vet Visit Today**, or **Monitor Closely** with built-in veterinary guardrails.
* **Daily Care & Training:** Generates structured feeding, exercise, enrichment, and training schedules.
* **Downloadable Care Notes (`.txt`):** Exports checklists, triage summaries, and routines to share with family or a veterinarian.

---

## 🛠️ Tech Stack
* **Foundation Model & Cloud Inference:** IBM watsonx.ai (`ibm/granite-4-h-small`)
* **Development Environment:** IBM Bob IDE
* **Frontend & UI:** Python 3, Streamlit
* **Configuration & Security:** `python-dotenv` (`.env` / environment secrets)

---

## 📂 Repository Structure
```text
pawguide-ai/
├── app.py                  # Streamlit UI, dual-mode journeys, and .txt session export
├── agent.py                # Core agent logic, prompt routing, guardrails, and watsonx.ai integration
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore              # Excludes secrets (.env) and local user data
└── README.md               # Project documentation
