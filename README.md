# 🚀 Group 13 – Project Overview & Work Distribution

Hi Everyone,

As discussed, we have divided the project into five major responsibilities to ensure parallel development and smooth integration.

---

## 1. Background & Motivation

In a traditional chatbot (like vanilla ChatGPT), you ask a question, and one model tries to answer from memory. If the question requires searching live data, doing math, remembering past company context, and staying safe, a single prompt usually gets overwhelmed, hallucinates, or fails.

Our end goal is an autonomous workflow engine where specialized AI agents collaborate like human coworkers to solve complex, real-world requests end-to-end.

---

## 2. Project Overview & Architecture

We are building a **Multi-Agent AI System using LangGraph**, where multiple specialized agents collaborate to understand user requests, execute tasks, retrieve information, perform analysis, and generate a final response.

### 📐 End-to-End System Workflow

![Multi-Agent AI Workflow Architecture](architecture_flow.png)

The overall workflow consists of:
- **Input Guardrail:** Checks malicious prompts, prompt injection attempts, and sensitive information such as API keys, emails, and phone numbers.
- **Memory Engine:** Retrieves relevant long-term user context and preferences.
- **Supervisor / Planner Agent:** Understands the request, breaks it into subtasks, and decides which agents/tools should execute them.
- **Research Agent:** Fetches real-time information using DuckDuckGo or Tavily.
- **Analytical Agent:** Executes Python-based calculations using `pandas`.
- **Synthesis Agent:** Combines the findings into a structured response.
- **Output Guardrail:** Checks the final response for hallucinations and verifies that it is grounded in the findings.
- **Observability & Evaluation:** Tracks token usage, execution latency, loop count, task completion, and evaluation scores.

---

## 3. Individual Responsibilities

### 💻 Developer 1 – Sandeep Rana
**Orchestration Engine, Planning & State Graph**
- Build the master multi-agent workflow using LangGraph `StateGraph`.
- Implement Supervisor / Planner Agent.
- Decompose user requests into an execution DAG.
- Implement conditional routing between agents.
- Handle state persistence, recursion limits, and error recovery.

### 💻 Developer 2 – Pooja Gholap
**Specialized Worker Agents & ReAct Tool Execution**
- Implement the ReAct reasoning loop (`Thought → Action → Observation`).
- Develop Research Agent using DuckDuckGo / Tavily.
- Develop Analytical Agent using Python REPL and `pandas`.
- Develop Synthesis Agent for structured Markdown responses.
- Define Pydantic schemas and implement exception handling/retries.

### 💻 Developer 3 – Rajarshi
**Dual-Layer Memory & Context Engine**
- Implement short-term conversational memory.
- Implement long-term memory using ChromaDB / FAISS.
- Integrate `sentence-transformers` embeddings.
- Develop automatic memory extraction and persistence.
- Implement semantic memory retrieval using cosine similarity.

### 💻 Developer 4 – Harshavardhan M
**Security Guardrails & Quantitative Evaluation**
- Implement input guardrails for prompt injection.
- Implement PII detection and sanitization.
- Implement output validation and hallucination checks.
- Prepare a dataset of 20 challenging multi-step queries.
- Implement LLM-as-a-Judge evaluation.
- Measure task completion, tool selection accuracy, groundedness, token consumption, and latency.
- Conduct an ablation study comparing Single ReAct Agent vs Multi-Agent System.

### 📝 Developer 5 – Hemlata Mingwal
**Documentation & Technical Report**
- Prepare overall system architecture diagrams.
- Create LangGraph state machine, ReAct sequence, and memory flow diagrams.
- Document theoretical concepts and relevant research papers.
- Consolidate implementation details and experimental results.
- Prepare comparison tables, graphs, and failure-mode analysis.
- Compile the final 8–10 page technical report and export it to PDF.

---

## 4. GitHub Collaboration & Development Guidelines

To maintain clean code management and avoid conflicts, everyone needs to follow these steps:

### Step 1: Clone the repository
GitHub Repository: [conversational_ai_group_13](https://github.com/sandeep15rana/conversational_ai_group_13)

```bash
git clone https://github.com/sandeep15rana/conversational_ai_group_13.git
cd conversational_ai_group_13
```

### Step 2: Create your own branch
Everyone must create a separate branch for their assigned responsibility.

Example:
```bash
git checkout -b feature/orchestration
```

**Suggested branch names:**
- `feature/orchestration`
- `feature/worker-agents`
- `feature/memory-engine`
- `feature/guardrails-evaluation`
- `feature/documentation`

### Step 3: Develop and commit your changes
Work independently within your assigned module.

```bash
git add .
git commit -m "Implement assigned module"
git push -u origin feature/your-branch-name
```

Once the work is ready, we can review and merge individual branches into the `main` branch.

---

## 5. Parallel Development & Integration Strategy

Since some components depend on other members' implementations, we should not wait for all modules to be completed before starting development.

- Each member should initially develop their assigned module independently.
- Use mock data, dummy responses, placeholder functions, and mock interfaces wherever dependent components are not yet available.
- Perform standalone testing of individual modules before integration.
- Define expected input/output formats and interfaces between dependent modules.
- Once individual modules are ready, we will integrate them into the master workflow.
- Resolve integration issues together and perform end-to-end testing.

> **Example:** The Orchestration Engine can initially use mock Research, Analytical, and Memory agents. Similarly, the Research and Analytical agents can be tested independently without waiting for the Supervisor implementation.

---

## 6. Final Objective

Our goal is to develop a working, integrated Multi-Agent AI System with proper security, memory, tool execution, evaluation, and observability, supported by technical documentation and experimental results.

---

## 7. Assignment Verification Protocol & Test Suite Execution

To verify that the complete multi-agent system runs in full compliance with the **BITS Pilani MTech WILP (AIMLCZG521) Conversational AI assignment submission standards**, execute the following test protocol across all integrated modules:

### ⚙️ Prerequisites & Environment Setup
Ensure you are using **Python 3.10 – 3.12** in your terminal from the repository root:
```bash
# Install core dependencies
pip install langgraph chromadb duckduckgo-search pandas pydantic pytest truststore
```

---

### 🛡️ Test 1: Security Guardrails & Adversarial Robustness (Developer 4 - Harshavardhan)
> **Syllabus Link**: Session L11 & Lab 7 | *Prompt Injection, PII Anonymization & Grounded Output Defense*

Verifies prompt injection defense, PII masking (emails, Indian phone numbers) before memory entry, and numerical hallucination defense:
```bash
python -m pytest tests/ -v
```
- **Expected Result**: **38 / 38 tests PASS (100%)**
- `test_input_guardrails.py` — Prompt injection detection & rejection
- `test_pii_detection.py` — Email & phone number redaction (`[EMAIL_REDACTED]`, `[PHONE_REDACTED]`)
- `test_pii_orchestration.py` — End-to-end PII scrubbing before memory retrieval
- `test_output_guardrails.py` — Grounding verification against calculated metrics
- `test_retrieval_prompt_injection.py` — Indirect prompt injection interception

---

### 👔 Test 2: Master StateGraph Orchestrator & Persistence (Developer 1 - Sandeep Rana)
> **Syllabus Link**: Sessions L1 & L9 | Labs 9 & 10 | *StateGraph Architecture, DAG Routing, Memory Checkpointing*

Verifies StateGraph execution, dynamic DAG sub-task decomposition, thread persistence via `MemorySaver`, and loop recursion protection:
```bash
python -m unittest orchestration.test_orchestrator -v
```
- **Expected Result**: **4 / 4 tests PASS (100%)**
  - `test_01_happy_path_execution`: Complete 4-step financial DAG analysis.
  - `test_02_state_persistence_across_turns`: Checkpoint retrieval & resumption.
  - `test_03_prompt_injection_interception`: Security block routing to error handler.
  - `test_04_recursion_limiter_protection`: Runaway loop prevention at max iterations (`8`).

---

### 🧠 Test 3: Dual-Layer Memory & Context Engine (Developer 3 - Rajarshi)
> **Syllabus Link**: Session L6 | *MemGPT Concepts, Short-Term Buffer vs. ChromaDB Vector Memory*

**3A. Automated Memory Engine Suite:**
```bash
python -m pytest memory-engine/tests/ -q
```
- **Expected Result**: **229 / 229 tests PASS (100%)** (Cosine similarity, MMR diversification, per-user isolation, TTL expiry, exact deduplication).

**3B. "With Memory vs. Without Memory" Comparative Run:**
```bash
python memory-engine/demo_memory.py
```
- **Expected Result**:
  - **Session 1**: User states identity ("portfolio manager") and preference ("tables with citations").
  - **Session 2 (Without Memory)**: Generates unformatted generic text.
  - **Session 2 (With Memory)**: Automatically renders a **Markdown Table with cited sources**, proving long-term preference recall.

---

### 🔬 Test 4: Specialized Worker Agents & ReAct Tool Execution (Developer 2 - Pooja Gholap)
> **Syllabus Link**: Sessions L5 & L6 | Labs 4 & 5 | *Structured Outputs, Function Calling, ReAct Execution*

Verifies independent sub-agent execution:
```bash
python worker-agents/demo_worker_agents.py
```
- **Expected Result**:
  - **Research Agent**: Live search via DuckDuckGo API returns verified URLs and summaries.
  - **Analytical Agent**: Executes `pandas` grouping and sum operations on structured records.
  - **Synthesis Agent**: Fuses research and analytical outputs into a formatted Markdown report.

---

### 🚀 Test 5: End-to-End Orchestration Demo & Evaluation Benchmark (Full Team)
> **Syllabus Link**: Session L12 & Lab 8 | *Evaluation Metrics, Latency, Token Economics, LLM-as-a-Judge*

**5A. Live Master Orchestration Demonstration:**
```bash
python run_orchestration_demo.py
```
- **Expected Result**: Executes the full 27-step lifecycle across:
  - *Scenario 1 (Happy Path)*: PII sanitization ➔ Memory recall ➔ Supervisor DAG ➔ Research Agent ➔ Analyst Agent ➔ Synthesis Agent ➔ Output Guardrail ➔ Memory consolidation.
  - *Scenario 2 (State Persistence)*: Validates preserved thread state via `MemorySaver`.
  - *Scenario 3 (Adversarial Security)*: Prompt injection blocked at entry and safely routed to fallback notice.

**5B. Quantitative Benchmark Evaluation Runner:**
```bash
python evaluation/evaluation_runner.py
```
- **Expected Result**:
  - Executes **20 benchmark queries** from `evaluation/evaluation_dataset.csv`.
  - **20 / 20 queries completed** (0 errors).
  - Captures latency, tool selection, security flags, and PII redactions saved to `results/evaluation_results.csv`.

---

### 📊 Verification Summary Table

| Test Suite / Component | Command | Target Pass Rate | Verified Result |
| :--- | :--- | :---: | :---: |
| **Security & Guardrail Tests** | `python -m pytest tests/ -v` | 100% | **38 / 38 Passed** |
| **Orchestrator Unit Tests** | `python -m unittest orchestration.test_orchestrator -v` | 100% | **4 / 4 Passed** |
| **Memory Engine Unit Suite** | `python -m pytest memory-engine/tests/ -q` | 100% | **229 / 229 Passed** |
| **Memory Comparative Demo** | `python memory-engine/demo_memory.py` | 100% | **Verified (Tables vs Plain)** |
| **Worker Agents Tool Demo** | `python worker-agents/demo_worker_agents.py` | 100% | **Verified (DuckDuckGo + Pandas)** |
| **Master Orchestration Demo** | `python run_orchestration_demo.py` | 100% | **Verified (3 Scenarios)** |
| **20-Query Benchmark Eval** | `python evaluation/evaluation_runner.py` | 100% | **20 / 20 Completed (0 Errors)** |

