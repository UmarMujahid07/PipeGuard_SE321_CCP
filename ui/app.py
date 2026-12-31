"""PipeGuard Studio — local Streamlit UI for the PipeGuard DSL validator."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeguard.ast_nodes import Pipeline
from pipeguard.errors import PipeGuardError
from pipeguard.service import analyze

APP_NAME = "PipeGuard Studio"
SAMPLES = {
    "Release pipeline · valid": ROOT / "examples" / "release.pipeguard",
    "Broken release · dependency cycle": ROOT / "examples" / "invalid-cycle.pipeguard",
}

st.set_page_config(
    page_title="PipeGuard Studio | Pipeline Policy Workbench",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root {
  --canvas: #F8FAFC;
  --surface: #FFFFFF;
  --border: #E2E8F0;
  --navy: #1E3A8A;
  --navy-hover: #1E40AF;
  --emerald: #10B981;
  --ink: #0F172A;
  --muted: #475569;
  --soft: #F1F5F9;
  --danger: #B91C1C;
}

html, body, [class*="css"] {
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: var(--ink);
}
.stApp { background: var(--canvas); color: var(--ink); }
.block-container { padding-top: 1.25rem; padding-bottom: 3rem; max-width: 1540px; }
[data-testid="stHeader"] { background: rgba(248,250,252,.96); }
[data-testid="stSidebar"] {
  background: #FFFFFF;
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--ink); }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] .small-muted { color: var(--muted) !important; }

h1, h2, h3, h4, p, label, li { color: var(--ink); }
h1, h2, h3, h4 { letter-spacing: -.025em; }
[data-testid="stCaptionContainer"] p,
.stCaption, .small-muted { color: var(--muted) !important; }

.hero {
  padding: 1.35rem 1.6rem;
  border: 1px solid var(--border);
  border-left: 5px solid var(--navy);
  border-radius: 14px;
  background: var(--surface);
  box-shadow: 0 2px 8px rgba(15,23,42,.045);
  margin-bottom: 1.25rem;
}
.eyebrow {
  color: var(--navy);
  text-transform: uppercase;
  letter-spacing: .12em;
  font-size: .7rem;
  font-weight: 800;
}
.hero-title {
  font-size: clamp(1.7rem, 3vw, 2.25rem);
  line-height: 1.15;
  font-weight: 800;
  margin: .35rem 0 .5rem;
  color: var(--ink);
}
.hero-copy { color: var(--muted); font-size: .96rem; max-width: 900px; line-height: 1.6; }

.metric {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1rem 1.1rem;
  min-height: 104px;
  box-shadow: 0 1px 3px rgba(15,23,42,.035);
}
.metric-label {
  color: var(--muted);
  font-size: .7rem;
  text-transform: uppercase;
  letter-spacing: .08em;
  font-weight: 800;
}
.metric-value {
  color: var(--ink);
  font-size: 1.7rem;
  font-weight: 800;
  margin-top: .22rem;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}
.metric-note { color: var(--muted); font-size: .76rem; margin-top: .12rem; }
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.1rem 1.2rem;
  box-shadow: 0 1px 3px rgba(15,23,42,.035);
}
.status-valid, .status-invalid {
  padding: .95rem 1.1rem;
  border-radius: 10px;
  font-weight: 800;
}
.status-valid { border: 1px solid #6EE7B7; background: #ECFDF5; color: #065F46; }
.status-invalid { border: 1px solid #FCA5A5; background: #FEF2F2; color: #991B1B; }

.stButton > button, .stDownloadButton > button {
  min-height: 2.65rem;
  border-radius: 8px;
  border: 1px solid #CBD5E1;
  background: #FFFFFF;
  color: var(--ink);
  font-weight: 650;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: var(--navy);
  color: var(--navy);
  background: #EFF6FF;
}
div.stButton > button[kind="primary"],
div.stDownloadButton > button[kind="primary"] {
  background: var(--navy);
  color: #FFFFFF;
  border: 1px solid var(--navy);
}
div.stButton > button[kind="primary"]:hover,
div.stDownloadButton > button[kind="primary"]:hover {
  background: var(--navy-hover);
  border-color: var(--navy-hover);
  color: #FFFFFF;
}

.stTextArea textarea, .stTextInput input, .stSelectbox div[data-baseweb="select"] {
  background: #FFFFFF !important;
  color: var(--ink) !important;
  border-color: #CBD5E1 !important;
  border-radius: 8px !important;
}
.stTextArea textarea {
  font-family: "JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", monospace !important;
  font-size: .86rem !important;
  line-height: 1.6 !important;
  tab-size: 4;
}
.stTextArea textarea:focus, .stTextInput input:focus {
  border-color: var(--navy) !important;
  box-shadow: 0 0 0 1px var(--navy) !important;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--border);
  border-radius: 10px;
  overflow: auto;
  max-width: 100%;
}
[data-testid="stDataFrame"] *, [data-testid="stTable"] * {
  font-variant-numeric: tabular-nums;
}
.stTabs [data-baseweb="tab-list"] {
  gap: .35rem;
  border-bottom: 1px solid var(--border);
  background: transparent;
}
.stTabs [data-baseweb="tab"] {
  background: #F1F5F9;
  border: 1px solid var(--border);
  border-bottom: 0;
  border-radius: 8px 8px 0 0;
  color: var(--muted);
  padding: .65rem 1rem;
}
.stTabs [aria-selected="true"] {
  background: #FFFFFF !important;
  color: var(--navy) !important;
  border-top: 2px solid var(--navy) !important;
  font-weight: 750;
}
[data-testid="stAlert"] { border-radius: 9px; }
[data-testid="stMetricValue"] { color: var(--ink); font-variant-numeric: tabular-nums; }
code, pre, [data-testid="stCode"] {
  font-family: "JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", monospace !important;
}
[data-testid="stJson"] { max-width: 100%; overflow-x: auto; }
hr { border-color: var(--border); }
footer { visibility: hidden; }

@media (max-width: 900px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; }
  .hero { padding: 1.1rem; }
  .stTabs [data-baseweb="tab"] { padding: .55rem .65rem; }
}

/* Accessibility: WCAG AA text contrast */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stCaptionContainer"] p,
.stCaption {
    color: #475569 !important;
    opacity: 1 !important;
}

/* Fix sidebar caption contrast */
section[data-testid="stSidebar"] p {
    color: #334155 !important;
    opacity: 1 !important;
}

section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #334155 !important;
    opacity: 1 !important;
}

/* Hide inaccessible Streamlit Cloud viewer badge */
a[class*="_viewerBadge"] {
    display: none !important;
}

/* Fix Workbench description contrast */
[data-testid="stMarkdownContainer"] p {
    color: #334155 !important;
    opacity: 1 !important;
}


/* Hide Streamlit Cloud viewer badge */
a[class*="_viewerBadge"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


def ast_payload(pipeline: Pipeline) -> dict:
    return {
        "pipeline": pipeline.name,
        "stages": [
            {"name": stage.name, "commands": list(stage.commands),
             "dependencies": list(stage.dependencies), "target": stage.target}
            for stage in pipeline.stages
        ],
    }


def graphviz_source(pipeline: Pipeline) -> str:
    lines = ["digraph PipeGuard {", 'rankdir="LR";',
             'graph [bgcolor="transparent", pad="0.25", nodesep="0.55", ranksep="0.75"];',
             'node [shape="box", style="rounded,filled", fillcolor="#EFF6FF", color="#1E3A8A", fontcolor="#0F172A", fontname="Arial", margin="0.18,0.12"];',
             'edge [color="#10B981", penwidth="1.8", arrowsize="0.8"];']
    for stage in pipeline.stages:
        label = stage.name + (f"\\n→ {stage.target}" if stage.target else "")
        lines.append(f'{json.dumps(stage.name)} [label={json.dumps(label)}];')
    for stage in pipeline.stages:
        for dep in stage.dependencies:
            if dep in {s.name for s in pipeline.stages}:
                lines.append(f'{json.dumps(dep)} -> {json.dumps(stage.name)};')
    lines.append("}")
    return "\n".join(lines)


def load_sample(label: str) -> str:
    return SAMPLES[label].read_text(encoding="utf-8")


def reset_editor() -> None:
    """Reset editor state through a Streamlit callback."""
    st.session_state.source_code = load_sample("Release pipeline · valid")
    st.session_state.analysis = None
    st.session_state.parse_error = None

if "source_code" not in st.session_state:
    st.session_state.source_code = load_sample("Release pipeline · valid")
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "parse_error" not in st.session_state:
    st.session_state.parse_error = None

with st.sidebar:
    st.markdown("<div class='eyebrow'></div>", unsafe_allow_html=True)
    st.markdown("## PipeGuard Studio")
    st.markdown(
        "<p style='color: #334155 !important; opacity: 1; "
        "font-size: 14px; margin-top: 0;'>"
        "Grammar-driven pipeline policy workbench"
        "</p>",
        unsafe_allow_html=True
    )
    st.divider()
    st.markdown("**QUICK LOAD**")
    sample_choice = st.selectbox("Choose a demonstration", list(SAMPLES), label_visibility="collapsed")
    if st.button("Load selected example", use_container_width=True):
        st.session_state.source_code = load_sample(sample_choice)
        st.session_state.analysis = None
        st.session_state.parse_error = None
        st.rerun()
    uploaded = st.file_uploader("Open a .pipeguard file", type=["pipeguard", "txt"])
    if uploaded is not None:
        try:
            text = uploaded.getvalue().decode("utf-8")
            if len(text) > 50_000:
                st.error("File exceeds the 50,000-character input limit.")
            else:
                st.session_state.source_code = text
                st.session_state.analysis = None
                st.session_state.parse_error = None
                st.success(f"Loaded {uploaded.name}")
        except UnicodeDecodeError:
            st.error("The file must be UTF-8 text.")
    st.divider()
    st.markdown("**POLICY ENGINE**")
    st.markdown("<span class='small-muted'>Local parser · semantic checks · no command execution</span>", unsafe_allow_html=True)
    st.divider()
    st.markdown("<span class='small-muted'>v1.1 · Built for SE321 CCP<br/>Runs locally on your machine</span>", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="eyebrow">PIPELINE POLICY INTELLIGENCE</div>
  <div class="hero-title">Design with confidence.<br/><span style="color:#1E3A8A">Validate before release.</span></div>
  <div class="hero-copy">A visual workbench for the PipeGuard domain language. Write or load a pipeline, inspect its structure, detect dependency risks, and export a validation report — all locally, without executing commands.</div>
</div>
""", unsafe_allow_html=True)

# Main workspace
editor_tab, overview_tab, grammar_tab, about_tab = st.tabs(["✦  Workbench", "◈  Pipeline map", "⌘  Language guide", "ⓘ  About"])

with editor_tab:
    left, right = st.columns([1.12, .88], gap="large")
    with left:
        st.markdown("### Policy source")
        st.markdown(
            """
            <p style="
                color: #334155 !important;
                opacity: 1 !important;
                font-size: 14px;
                font-weight: 400;
                margin: 0 0 1rem 0;
            ">
                Edit the DSL below, then run the parser and semantic validator.
            </p>
            """,
            unsafe_allow_html=True
        )
        source = st.text_area("Pipeline DSL", key="source_code", height=440, label_visibility="collapsed", placeholder='pipeline "my-pipeline" {\n    stage "test" {\n        run "python -m pytest"\n    }\n}')
        controls = st.columns([1.35, 1, 1])
        with controls[0]:
            run_clicked = st.button("▶  Analyze pipeline", type="primary", use_container_width=True)
        with controls[1]:
            st.button("↺  Reset editor", on_click=reset_editor, use_container_width=True)
        with controls[2]:
            st.download_button("↓  Save source", data=source, file_name="pipeline.pipeguard", mime="text/plain", use_container_width=True)
        if run_clicked:
            st.session_state.analysis = None
            st.session_state.parse_error = None
            try:
                st.session_state.analysis = analyze(source)
            except PipeGuardError as exc:
                st.session_state.parse_error = str(exc)
            except Exception as exc:  # Defensive UI boundary; details stay local.
                st.session_state.parse_error = f"Unexpected analysis error: {type(exc).__name__}: {exc}"

    with right:
        st.markdown("### Analysis result")
        result = st.session_state.analysis
        parse_error = st.session_state.parse_error
        if result is None and not parse_error:
            st.markdown("<div class='panel' style='padding:2rem 1.4rem;text-align:center'><div style='font-size:2.2rem'>⌁</div><h3 style='margin:.5rem 0'>Ready for analysis</h3><p class='small-muted'>Your source is waiting. Select <b>Analyze pipeline</b> to parse the grammar, generate the AST and run semantic policy checks.</p></div>", unsafe_allow_html=True)
            st.markdown("#### Checks performed")
            for item in ["Grammar and syntax validation", "Unique stage identifiers", "Dependency reference integrity", "Cycle detection (DAG rule)", "Stage operation and deployment rules"]:
                st.markdown(f"<div style='padding:.38rem 0;color:#475569'>◦ &nbsp;{item}</div>", unsafe_allow_html=True)
        elif parse_error:
            st.markdown(f"<div class='status-invalid'>✕ &nbsp; INPUT / SYNTAX ERROR</div>", unsafe_allow_html=True)
            st.error(parse_error)
            st.caption("The parser could not build an AST. Review the message, correct the source, and analyze again.")
        else:
            status_class = "status-valid" if result.valid else "status-invalid"
            status_label = "✓  POLICY VALIDATION PASSED" if result.valid else "✕  POLICY VIOLATIONS FOUND"
            st.markdown(f"<div class='{status_class}'>{status_label}</div>", unsafe_allow_html=True)
            st.markdown("")
            a, b = st.columns(2)
            with a:
                st.markdown(f"<div class='metric'><div class='metric-label'>Pipeline</div><div class='metric-value' style='font-size:1.3rem'>{result.pipeline.name}</div><div class='metric-note'>Parsed successfully</div></div>", unsafe_allow_html=True)
            with b:
                st.markdown(f"<div class='metric'><div class='metric-label'>Stages</div><div class='metric-value'>{len(result.pipeline.stages)}</div><div class='metric-note'>AST nodes generated</div></div>", unsafe_allow_html=True)
            c, d = st.columns(2)
            with c:
                st.markdown(f"<div class='metric'><div class='metric-label'>Policy issues</div><div class='metric-value'>{len(result.issues)}</div><div class='metric-note'>Semantic diagnostics</div></div>", unsafe_allow_html=True)
            with d:
                command_count = sum(len(s.commands) for s in result.pipeline.stages)
                st.markdown(f"<div class='metric'><div class='metric-label'>Run directives</div><div class='metric-value'>{command_count}</div><div class='metric-note'>Recorded, never executed</div></div>", unsafe_allow_html=True)
            st.markdown("#### Diagnostics")
            if result.issues:
                for issue in result.issues:
                    st.warning(issue, icon="⚠️")
            else:
                st.success("No semantic policy violations found.")
            report = {**ast_payload(result.pipeline), "valid": result.valid, "issues": list(result.issues)}
            st.download_button("↓  Export JSON report", data=json.dumps(report, indent=2), file_name=f"{result.pipeline.name.replace(' ', '_')}_report.json", mime="application/json", use_container_width=True)

with overview_tab:
    result = st.session_state.analysis
    if result is None:
        st.info("Analyze a pipeline in the Workbench to populate the pipeline map and stage details.")
    else:
        stages = result.pipeline.stages
        st.markdown(f"### {result.pipeline.name} · execution topology")
        st.caption("Arrows point from prerequisite stages to the stages that depend on them. This is a policy graph only; PipeGuard does not execute the pipeline.")
        st.graphviz_chart(graphviz_source(result.pipeline), use_container_width=True)
        rows = []
        for index, stage in enumerate(stages, start=1):
            rows.append({"#": index, "Stage": stage.name, "Commands": len(stage.commands), "Requires": ", ".join(stage.dependencies) or "—", "Target": stage.target or "—", "State": "Configured" if (stage.commands or stage.target) else "Needs action"})
        st.markdown("#### Stage inventory")
        st.dataframe(rows, use_container_width=True, hide_index=True)
        st.markdown("#### Abstract syntax tree · JSON view")
        st.json(ast_payload(result.pipeline), expanded=True)

with grammar_tab:
    st.markdown("### PipeGuard language reference")
    st.markdown("The language is intentionally small and auditable. It describes pipeline stages and dependencies; it does not run shell commands.")
    st.code('''pipeline "release" {
    stage "test" {
        run "python -m pytest"
    }
    stage "deploy" {
        requires "test"
        target "production"
    }
}''', language="text")
    st.markdown("#### Supported statements")
    st.dataframe([
        {"Statement": 'run "command"', "Purpose": "Record a command string (not executed).", "Allowed": "Multiple per stage"},
        {"Statement": 'requires "stage-name"', "Purpose": "Declare a prerequisite stage.", "Allowed": "Multiple per stage"},
        {"Statement": 'target "environment"', "Purpose": "Declare a deployment target.", "Allowed": "At most one per stage"},
        {"Statement": "# comment", "Purpose": "Ignore the rest of the line.", "Allowed": "Anywhere between tokens"},
    ], use_container_width=True, hide_index=True)
    st.markdown("#### Semantic policy rules")
    for rule in ["At least one stage is required.", "Stage names must be unique.", "Every stage needs a run command or a target.", "Dependencies must refer to existing stages.", "A stage cannot depend on itself.", "The dependency graph must be acyclic (DAG).", "Deployment stages must require at least one prior stage.", "A stage may declare only one target."]:
        st.markdown(f"- {rule}")

with about_tab:
    st.markdown("### Built for transparent software construction")
    st.markdown("PipeGuard demonstrates a complete grammar-driven processing pipeline:")
    st.code("Source text  →  Lexer  →  Recursive-descent parser  →  Immutable AST  →  Semantic validator", language="text")
    cols = st.columns(3)
    for col, title, body in zip(cols, ["Local-first", "Safe by design", "Modular core"], ["No API keys, cloud services or paid inference.", "Command strings are stored as declarations and are never executed.", "The UI calls the existing service layer; parser and validator stay independent."]):
        with col:
            st.markdown(f"<div class='panel' style='height:150px'><div style='color:#1E3A8A;font-weight:800'>{title}</div><p class='small-muted'>{body}</p></div>", unsafe_allow_html=True)
    st.markdown("#### Project links")
    st.markdown("[GitHub repository](https://github.com/UmarMujahid07/PipeGuard_SE321_CCP) · SE321 CCP · Area 1")

st.markdown("<hr><div class='small-muted' style='text-align:center'>PIPEGUARD STUDIO &nbsp;·&nbsp; LOCAL POLICY ANALYSIS &nbsp;·&nbsp; NO COMMAND EXECUTION</div>", unsafe_allow_html=True)
