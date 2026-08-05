# GYAstro: Agentic Astrologer 🪐✨

GYAstro is an advanced, AI-driven astrological engine designed to function like a real, expert astrologer. Instead of just calculating charts and regurgitating static texts, GYAstro aims to dynamically analyze astrological data using **Knowledge Graphs** and **Multi-Agent Systems** to provide deep, synthesized astrological readings and answer user queries through an intelligent chatbot interface.

## 🎯 Project Vision

The ultimate goal of GYAstro is to build a highly accurate **Astro Chatbot**. Behind the scenes, the system will:
1. Calculate a user's complete astrological profile with extreme precision (using Swiss Ephemeris).
2. Map this data into a structured **Ontology/Knowledge Graph** representing various astrological rules, yogas, and scenarios.
3. Deploy a team of **AI Agents** (acting as specialized astrologers) to review different facets of the chart (Rashis, Vargas, Dashas, etc.).
4. Use a **Summarizer Agent** to synthesize the findings into a final, coherent analysis.
5. Interface with the user, allowing them to ask free-form questions about their life, with the bot computing and interpreting the astrology in real-time.

---

## 🚀 Roadmap & Progress

**Overall Progress: ▓▓▓▓░░░░░░ 40%**

### Phase 1: The Core Astrological Engine (Math & Calculations)
- [x] **Base Planetary Calculations:** Calculation of the 9 planets (Sun to Ketu) and Ascendant.
- [x] **Divisional Charts (Vargas):** Calculation of all major D-charts (D1, D2, D3, D4, D7, D9, D10, D12, D16) based on precise birth time.
- [x] **Ashtakavarga System:** Computation of planetary strengths and house bindus.
- [x] **Nakshatras & Special Points:** Exact Nakshatra calculations including Lords, Charans (Padas), Pushkar Bhaga, Mrityu Bhaga, Visha Ghatis, and Amrit Gati.
- [x] **Upagrahas (Sub-planets):** Time-based (Gulika, Mandi, Kala, etc.) and Sun-based (Dhuma, Vyatipata, etc.) calculations.
- [x] **Dasha Systems:** 120-year Vimshottari Dasha generation up to Pratyantardasha (PD) level.
- [x] **Planetary Dignity (Avasthas):** Relational dignity (Uccha, Neecha, Moolatrikona, Mitra, Shatru, etc.) calculated for every planet across all divisional charts.

### Phase 2: Knowledge Representation & AI Analysis
- [ ] **Astrological Ontology & Knowledge Graph:** Structuring the mathematical output into a graph database (e.g., Neo4j). Mapping nodes (Planets, Houses, Signs) and edges (Aspects, Conjuncts, Dispositors) to represent complex astrological scenarios and Yogas.
- [ ] **Multi-Agent Pipeline:** Building specialized AI agents that query the Knowledge Graph. For example:
  - *Agent A* focuses on career by analyzing the D10 chart and 10th house.
  - *Agent B* analyzes timing using the Vimshottari Dashas and transits.
- [ ] **Summarizer Agent:** An orchestration layer that takes the insights from the specialized agents and weaves them into a final, human-readable astrological analysis.

### Phase 3: The Astro Chatbot
- [ ] **Conversational Interface:** A chat UI where users can input their birth details and ask specific life questions.
- [ ] **Query Resolution Engine:** Translating natural language questions into specific graph queries and agent tasks, executing the engine in the background, and returning expert-level astrological advice.

---

## 🛠️ Tech Stack (Current & Planned)
* **Backend:** Python, FastAPI
* **Astrology Engine:** `pyswisseph` (Swiss Ephemeris)
* **Database:** SQLite / SQLAlchemy (for caching charts & engine state)
* **Graph Database:** Neo4j (Planned for Phase 2)
* **AI/Agents:** LangChain / LlamaIndex / Custom LLM Agents (Planned for Phase 2)
