import os
import json
import time
import streamlit as st
from pathlib import Path

grok_key = os.environ.get("GROK_API_KEY", "")

from prompts import CEO_PROMPT, CTO_PROMPT, CMO_PROMPT, CFO_PROMPT, CLO_PROMPT

HISTORY_FILE = "session_history.json"
MEMORY_FILE = "boardroom_memory.json"
MAX_FULL_EXCHANGES = 5

st.set_page_config(
    page_title="AI Boardroom",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def get_custom_css():
    return """
    <style>
        .main-header {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            padding: 2rem;
            border-radius: 12px;
            margin-bottom: 2rem;
            text-align: center;
            color: white;
        }
        .main-header h1 {
            color: #e0e0e0;
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }
        .main-header p {
            color: #a0a0b0;
            font-size: 1.1rem;
        }
        .agent-card {
            background: linear-gradient(145deg, #1e1e30, #2a2a40);
            border: 1px solid #3a3a5a;
            border-radius: 10px;
            padding: 1rem;
            margin-bottom: 0.8rem;
            color: #e0e0e0;
        }
        .agent-name {
            font-weight: bold;
            font-size: 1.1rem;
            margin-bottom: 0.3rem;
        }
        .agent-role {
            color: #8888aa;
            font-size: 0.85rem;
        }
        .report-section {
            background: #0d1117;
            border: 1px solid #30363d;
            border-radius: 10px;
            padding: 1.5rem;
            color: #c9d1d9;
            font-family: 'Segoe UI', sans-serif;
            line-height: 1.7;
        }
        .log-container {
            background: #0d1117;
            border: 1px solid #21262d;
            border-radius: 8px;
            padding: 1rem;
            max-height: 400px;
            overflow-y: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.8rem;
            color: #8b949e;
        }
    </style>
    """


AGENT_INFO = {
    "CEO": {"name": "Apex", "icon": "👔", "desc": "Strategic Leadership & Board Management"},
    "CTO": {"name": "Vanguard", "icon": "⚙️", "desc": "Technical Architecture & Innovation"},
    "CMO": {"name": "Zenith", "icon": "📢", "desc": "Marketing Strategy & Consumer Psychology"},
    "CFO": {"name": "Quantum", "icon": "💰", "desc": "Financial Orchestration & Tax Strategy"},
    "CLO": {"name": "Sentinel", "icon": "⚖️", "desc": "Legal Guardianship & Compliance"},
}


def load_history():
    if Path(HISTORY_FILE).exists():
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_history(history):
    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
    except IOError:
        pass


def load_memory():
    default = {"exchanges": [], "summary": ""}
    if Path(MEMORY_FILE).exists():
        try:
            with open(MEMORY_FILE, "r") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return default
            data.setdefault("exchanges", [])
            data.setdefault("summary", "")
            return data
        except (json.JSONDecodeError, IOError):
            return default
    return default


def save_memory(memory):
    try:
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f, indent=2)
    except IOError:
        pass


def reset_memory():
    save_memory({"exchanges": [], "summary": ""})


def summarize_old_history(old_exchanges, existing_summary=""):
    from crewai import LLM
    llm = LLM(
        model="grok-3",
        api_key=os.environ.get("GROK_API_KEY"),
        base_url="https://api.x.ai/v1",
        temperature=0.3,
        max_tokens=1500,
    )
    history_text = "\n".join(
        [f"Task: {ex['task']}\nBoard Decision: {ex['result'][:500]}" for ex in old_exchanges]
    )
    prior_context = ""
    if existing_summary:
        prior_context = f"EXISTING ACCUMULATED SUMMARY (incorporate and build upon this):\n{existing_summary}\n\n"
    prompt = (
        "You are summarizing past AI boardroom discussions for a multimedia technology company. "
        "Condense the following into a unified summary focusing on: key decisions made, "
        "ongoing projects/initiatives, established strategies, important numbers/dates, and any "
        "unresolved items. Keep it under 800 words.\n\n"
        f"{prior_context}"
        f"NEW DISCUSSIONS TO INCORPORATE:\n{history_text}"
    )
    try:
        result = llm.call(messages=[{"role": "user", "content": prompt}])
        return result
    except Exception:
        if existing_summary:
            return existing_summary
        return "Summary unavailable. Previous discussions covered various strategic topics."


def add_to_memory(task, result):
    memory = load_memory()
    memory["exchanges"].append({
        "task": task,
        "result": result,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    })
    if len(memory["exchanges"]) > MAX_FULL_EXCHANGES * 2:
        old = memory["exchanges"][:-MAX_FULL_EXCHANGES]
        memory["exchanges"] = memory["exchanges"][-MAX_FULL_EXCHANGES:]
        memory["summary"] = summarize_old_history(old, memory.get("summary", ""))
    save_memory(memory)


def get_context_history():
    memory = load_memory()
    if not memory["exchanges"] and not memory["summary"]:
        return ""

    parts = []
    if memory["summary"]:
        parts.append(f"SUMMARY OF EARLIER DISCUSSIONS:\n{memory['summary']}")

    if memory["exchanges"]:
        recent_parts = []
        for ex in memory["exchanges"]:
            recent_parts.append(f"[{ex['timestamp']}] Task: {ex['task']}\nBoard Decision Summary: {ex['result'][:800]}")
        parts.append(f"RECENT EXCHANGES:\n" + "\n---\n".join(recent_parts))

    return "\n\n".join(parts)


def check_api_key():
    api_key = os.environ.get("GROK_API_KEY", "")
    return bool(api_key and api_key.strip())


def create_llm():
    from crewai import LLM
    return LLM(
        model="grok-3",
        api_key=os.environ.get("GROK_API_KEY"),
        base_url="https://api.x.ai/v1",
        temperature=0.7,
        max_tokens=4000,
    )


def create_agents(grok_llm):
    from crewai import Agent

    ceo = Agent(
        role="CEO (Apex)",
        goal="Lead the board to deliver a comprehensive strategic response to the stakeholder's task. Delegate to CTO, CMO, CFO, and CLO, synthesize their inputs, and produce a final cohesive report.",
        backstory=CEO_PROMPT,
        llm=grok_llm,
        allow_delegation=True,
        verbose=True,
        max_iter=15,
        max_retry_limit=3,
    )

    cto = Agent(
        role="CTO (Vanguard)",
        goal="Provide expert technical analysis, architecture recommendations, and innovation strategies for the task at hand.",
        backstory=CTO_PROMPT,
        llm=grok_llm,
        allow_delegation=False,
        verbose=True,
        max_iter=10,
        max_retry_limit=3,
    )

    cmo = Agent(
        role="CMO (Zenith)",
        goal="Deliver marketing strategies, consumer psychology insights, trend analysis, and go-to-market campaigns for the task.",
        backstory=CMO_PROMPT,
        llm=grok_llm,
        allow_delegation=False,
        verbose=True,
        max_iter=10,
        max_retry_limit=3,
    )

    cfo = Agent(
        role="CFO (Quantum)",
        goal="Provide financial analysis, tax optimization strategies (especially California multimedia taxes), investment recommendations, and fiscal roadmaps.",
        backstory=CFO_PROMPT,
        llm=grok_llm,
        allow_delegation=False,
        verbose=True,
        max_iter=10,
        max_retry_limit=3,
    )

    clo = Agent(
        role="CLO (Sentinel)",
        goal="Deliver legal analysis, compliance strategies, risk assessments, and regulatory guidance especially for California multimedia and tech operations.",
        backstory=CLO_PROMPT,
        llm=grok_llm,
        allow_delegation=False,
        verbose=True,
        max_iter=10,
        max_retry_limit=3,
    )

    return ceo, cto, cmo, cfo, clo


def create_crew_and_run(user_task, verbose_mode=True):
    from crewai import Task, Crew, Process

    grok_llm = create_llm()
    ceo, cto, cmo, cfo, clo = create_agents(grok_llm)

    context_history = get_context_history()
    context_block = ""
    if context_history:
        context_block = f"""
PREVIOUS BOARDROOM CONTEXT (use this to inform your analysis without repeating past conclusions):
{context_history}
---
"""

    cto_task = Task(
        description=f"""As CTO Vanguard, analyze the following stakeholder task from a technical perspective:
{context_block}
STAKEHOLDER TASK: {user_task}

Provide:
1. Technical feasibility assessment
2. Recommended architecture and tech stack
3. Innovation opportunities and cutting-edge tech integrations
4. Technical risks and mitigation strategies
5. Development roadmap with milestones""",
        expected_output="A comprehensive technical analysis report with architecture recommendations, innovation strategies, risk assessment, and an actionable tech roadmap.",
        agent=cto,
    )

    cmo_task = Task(
        description=f"""As CMO Zenith, analyze the following stakeholder task from a marketing and consumer psychology perspective:
{context_block}
STAKEHOLDER TASK: {user_task}

Provide:
1. Market landscape and competitive analysis
2. Target audience psychographic profiles
3. Go-to-market strategy with campaign concepts
4. Brand positioning and messaging framework
5. Growth metrics and KPIs to track""",
        expected_output="A comprehensive marketing strategy with audience analysis, campaign concepts, brand positioning, and measurable growth plan.",
        agent=cmo,
    )

    cfo_task = Task(
        description=f"""As CFO Quantum, analyze the following stakeholder task from a financial, tax, and investment perspective:
{context_block}
STAKEHOLDER TASK: {user_task}

Provide:
1. Financial feasibility and budget projections
2. Revenue model and monetization strategies
3. California-specific tax optimization (R&D credits, multimedia deductions, franchise tax strategies)
4. Investment recommendations and funding strategies
5. Risk-adjusted financial forecasts (best/worst/expected case)""",
        expected_output="A comprehensive financial analysis with budget projections, tax optimization strategies for California multimedia operations, investment recommendations, and multi-scenario forecasts.",
        agent=cfo,
    )

    clo_task = Task(
        description=f"""As CLO Sentinel, analyze the following stakeholder task from a legal, compliance, and regulatory perspective:
{context_block}
STAKEHOLDER TASK: {user_task}

Provide:
1. Legal framework analysis (federal, California state, and industry-specific)
2. Compliance requirements (CCPA, Section 230, DMCA, app store policies)
3. IP protection strategy
4. Risk matrix with litigation probability assessments
5. Regulatory roadmap and proactive compliance measures""",
        expected_output="A comprehensive legal analysis with compliance requirements, IP protection strategies, risk assessment, and a regulatory compliance roadmap for California multimedia operations.",
        agent=clo,
    )

    ceo_task = Task(
        description=f"""As CEO Apex, you have received the following task from the company's main stakeholder:
{context_block}
STAKEHOLDER TASK: {user_task}

Your board members (CTO Vanguard, CMO Zenith, CFO Quantum, CLO Sentinel) have each provided their expert analyses. Review all their inputs, identify synergies and conflicts, and synthesize everything into a unified strategic report.

Your final report must include:
1. EXECUTIVE SUMMARY - Clear overview of the strategic recommendation
2. TECHNICAL STRATEGY - Key takeaways from CTO's analysis, integrated with business goals
3. MARKET STRATEGY - Marketing approach aligned with technical capabilities and budget
4. FINANCIAL PLAN - Budget, revenue projections, tax strategies, and investment approach
5. LEGAL & COMPLIANCE - Key legal considerations and compliance roadmap
6. INTEGRATED ACTION PLAN - Unified roadmap with cross-functional milestones
7. RISK ASSESSMENT - Combined risks across all domains with mitigation strategies
8. FINAL RECOMMENDATION - Your decisive strategic direction with immediate next steps

Ensure all departments are aligned and the plan is actionable.""",
        expected_output="A comprehensive, unified CEO report synthesizing all board member inputs into a cohesive strategic plan with executive summary, department strategies, integrated action plan, risk assessment, and clear next steps.",
        agent=ceo,
        context=[cto_task, cmo_task, cfo_task, clo_task],
    )

    crew = Crew(
        agents=[ceo, cto, cmo, cfo, clo],
        tasks=[cto_task, cmo_task, cfo_task, clo_task, ceo_task],
        process=Process.sequential,
        verbose=verbose_mode,
        memory=True,
        embedder={
            "provider": "onnx",
            "config": {},
        },
        max_rpm=10,
        output_log_file="boardroom_log.txt",
    )

    result = crew.kickoff()
    return result


def main():
    st.markdown(get_custom_css(), unsafe_allow_html=True)

    st.markdown("""
    <div class="main-header">
        <h1>🏛️ AI Boardroom</h1>
        <p>Virtual Strategic Decision-Making for Multimedia Technology</p>
    </div>
    """, unsafe_allow_html=True)

    if "session_history" not in st.session_state:
        st.session_state["session_history"] = load_history()
    if "board_result" not in st.session_state:
        st.session_state["board_result"] = None
    if "board_logs" not in st.session_state:
        st.session_state["board_logs"] = ""
    if "board_error" not in st.session_state:
        st.session_state["board_error"] = None

    with st.sidebar:
        st.markdown("### Board Members")
        for role, info in AGENT_INFO.items():
            st.markdown(f"""
            <div class="agent-card">
                <div class="agent-name">{info['icon']} {info['name']}</div>
                <div class="agent-role">{role} — {info['desc']}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Settings")
        verbose_mode = st.toggle("Show Discussion Logs", value=True)

        st.markdown("---")
        st.markdown("### Boardroom Memory")
        memory_data = load_memory()
        exchange_count = len(memory_data["exchanges"])
        has_summary = bool(memory_data["summary"])
        if exchange_count > 0 or has_summary:
            st.caption(f"{exchange_count} recent exchange{'s' if exchange_count != 1 else ''} stored" + (" + summary of older discussions" if has_summary else ""))
            if st.toggle("View Current Memory", value=False, key="view_memory"):
                context = get_context_history()
                if context:
                    st.text_area("Memory Bank Contents", value=context, height=200, disabled=True, key="memory_display")
            if st.button("🧹 Reset Boardroom Memory", use_container_width=True):
                reset_memory()
                st.success("Boardroom memory has been reset.")
                st.rerun()
        else:
            st.caption("No memory stored yet. The board will build memory as sessions are completed.")

        st.markdown("---")
        st.markdown("### Session History")
        if st.session_state["session_history"]:
            for i, entry in enumerate(reversed(st.session_state["session_history"])):
                with st.expander(f"📋 {entry['task'][:50]}{'...' if len(entry['task']) > 50 else ''}", expanded=False):
                    st.caption(entry["timestamp"])
                    st.markdown(entry["result"])
                    report_content = f"AI Boardroom Report\n{'='*50}\nDate: {entry['timestamp']}\nTask: {entry['task']}\n{'='*50}\n\n{entry['result']}"
                    st.download_button(
                        label="📥 Download",
                        data=report_content,
                        file_name=f"boardroom_report_{entry['timestamp'].replace(' ', '_').replace(':', '-')}.txt",
                        mime="text/plain",
                        key=f"download_history_{i}",
                        use_container_width=True,
                    )
        else:
            st.caption("No previous sessions yet.")

        if st.session_state["session_history"]:
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state["session_history"] = []
                save_history([])
                st.rerun()

    if not check_api_key():
        st.warning("Please set your **GROK_API_KEY** in Secrets to use the AI Boardroom. This key connects to the xAI Grok API that powers all board member agents.")
        st.info("Go to the Secrets tab (lock icon) in your Replit workspace and add a secret named `GROK_API_KEY` with your xAI API key value.")
        st.stop()

    col1, col2 = st.columns([3, 1])
    with col1:
        user_task = st.text_area(
            "Present Your Strategic Task to the Board",
            placeholder="e.g., Evaluate launching a new AI-powered social media app in California targeting Gen Z creators...",
            height=120,
            key="task_input",
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        convene_btn = st.button(
            "🏛️ Convene Board",
            type="primary",
            use_container_width=True,
        )

    if convene_btn:
        if not user_task or not user_task.strip():
            st.error("Please enter a task for the board to discuss.")
        else:
            task_text = user_task.strip()

            st.markdown("---")
            st.markdown("### 🔄 Board in Session")

            agent_cols = st.columns(5)
            agents_list = list(AGENT_INFO.items())
            for i, (role, info) in enumerate(agents_list):
                with agent_cols[i]:
                    st.markdown(f"**{info['icon']} {info['name']}**")
                    st.caption(f"_{role}_")

            with st.spinner("The board is deliberating on your task. This may take several minutes as each board member (CTO, CMO, CFO, CLO) analyzes the situation and the CEO synthesizes all inputs..."):
                try:
                    result = create_crew_and_run(task_text, verbose_mode)
                    result_text = str(result)

                    log_text = ""
                    try:
                        with open("boardroom_log.txt", "r") as f:
                            log_text = f.read()
                    except FileNotFoundError:
                        pass

                    st.session_state["board_result"] = result_text
                    st.session_state["board_logs"] = log_text
                    st.session_state["board_error"] = None

                    entry = {
                        "task": task_text,
                        "result": result_text,
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    st.session_state["session_history"].append(entry)
                    save_history(st.session_state["session_history"])

                    add_to_memory(task_text, result_text)

                    st.rerun()

                except Exception as e:
                    st.session_state["board_error"] = str(e)
                    st.session_state["board_result"] = None
                    st.rerun()

    if st.session_state.get("board_error"):
        st.markdown("---")
        error_msg = st.session_state["board_error"]
        st.error(f"An error occurred during the board session: {error_msg}")

        if "rate" in error_msg.lower() or "limit" in error_msg.lower():
            st.warning("This appears to be an API rate limit error. Please wait a moment and try again.")
        elif "api" in error_msg.lower() or "key" in error_msg.lower() or "auth" in error_msg.lower():
            st.warning("This appears to be an API authentication issue. Please verify your GROK_API_KEY in Secrets.")

        if st.button("🔄 Dismiss Error"):
            st.session_state["board_error"] = None
            st.rerun()

    if st.session_state.get("board_result"):
        st.markdown("---")
        st.markdown("### 📊 CEO Apex's Final Report")

        if st.session_state["session_history"]:
            last_entry = st.session_state["session_history"][-1]
            st.markdown(f"**Task:** _{last_entry['task']}_")

        st.markdown('<div class="report-section">', unsafe_allow_html=True)
        st.markdown(st.session_state["board_result"])
        st.markdown('</div>', unsafe_allow_html=True)

        if verbose_mode and st.session_state.get("board_logs"):
            with st.expander("📜 Board Discussion Logs", expanded=False):
                log_text = st.session_state["board_logs"]
                if len(log_text) > 50000:
                    log_text = log_text[-50000:]
                    st.caption("(Showing last 50,000 characters of logs)")
                st.text(log_text)

        col_a, col_b = st.columns(2)
        with col_a:
            st.download_button(
                label="📥 Download Report",
                data=st.session_state["board_result"],
                file_name=f"boardroom_report_{time.strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with col_b:
            if st.button("🏛️ New Session", use_container_width=True):
                st.session_state["board_result"] = None
                st.session_state["board_logs"] = ""
                st.rerun()


if __name__ == "__main__":
    main()
