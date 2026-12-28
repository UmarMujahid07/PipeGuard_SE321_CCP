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
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root { --ink:#e8f0f7; --muted:#91a4b7; --panel:#101d2b; --panel2:#142638; --line:#263d50; --mint:#6ee7c1; --cyan:#64c8f5; --coral:#ff7f87; }
html, body, [class*="css"] { font-family:'Manrope',sans-serif; }
.stApp { background: radial-gradient(ellipse at 82% 0%, #15374a 0%, #0a1421 44%, #08111c 100%); color:var(--ink); }
.block-container { padding-top:1.7rem; padding-bottom:3rem; max-width:1500px; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#101e2c,#0b1521); border-right:1px solid #24394b; }
[data-testid="stSidebar"] * { color:#dce8f2; }
h1,h2,h3 { letter-spacing:-.035em; color:#f1f7fb; }
.hero { padding:1.45rem 1.7rem; border:1px solid #29485b; border-radius:20px; background:linear-gradient(115deg,rgba(20,47,64,.96),rgba(15,29,44,.92)); box-shadow:0 18px 60px rgba(0,0,0,.18); margin-bottom:1.25rem; }
.eyebrow { color:var(--mint); text-transform:uppercase; letter-spacing:.18em; font-size:.72rem; font-weight:800; }
.hero-title { font-size:2.25rem; line-height:1.1; font-weight:800; margin:.35rem 0 .5rem; color:#f4fbff; }
.hero-copy { color:#a9bdcc; font-size:.96rem; max-width:850px; }
.metric { background:linear-gradient(145deg,#14283a,#102131); border:1px solid #2a4356; border-radius:15px; padding:1rem 1.1rem; min-height:105px; }
.metric-label { color:#91a8ba; font-size:.72rem; text-transform:uppercase; letter-spacing:.11em; font-weight:800; }
.metric-value { color:#eff8ff; font-size:1.75rem; font-weight:800; margin-top:.22rem; }
.metric-note { color:#8ca4b7; font-size:.76rem; margin-top:.12rem; }
.panel { background:rgba(16,29,43,.88); border:1px solid #263f52; border-radius:16px; padding:1.1rem 1.2rem; }
.status-valid { border:1px solid rgba(110,231,193,.45); background:rgba(27,101,82,.18); color:#8cf2ce; padding:1rem 1.15rem; border-radius:13px; font-weight:800; }
.status-invalid { border:1px solid rgba(255,127,135,.5); background:rgba(130,42,55,.18); color:#ff9da3; padding:1rem 1.15rem; border-radius:13px; font-weight:800; }
.small-muted { color:#91a8ba; font-size:.82rem; }
div.stButton > button[kind="primary"] { background:linear-gradient(100deg,#39cba5,#4bbfe8); color:#061923; border:0; border-radius:10px; font-weight:800; min-height:2.8rem; }
div.stButton > button { border-radius:10px; border:1px solid #36546a; }
.stTextArea textarea { background:#091522!important; color:#d9edf7!important; border:1px solid #345166!important; border-radius:12px!important; font-family:'DM Mono',monospace!important; font-size:.88rem!important; line-height:1.55!important; }
[data-testid="stDataFrame"] { border:1px solid #2b4355; border-radius:12px; overflow:hidden; }
.stTabs [data-baseweb="tab-list"] { gap:.45rem; border-bottom:1px solid #294153; }
.stTabs [data-baseweb="tab"] { background:#102131; border:1px solid #263f52; border-radius:9px 9px 0 0; color:#a9bdcc; padding:.65rem 1rem; }
.stTabs [aria-selected="true"] { background:#18374a!important; color:#79e7c5!important; }
code, pre { font-family:'DM Mono',monospace!important; }
hr { border-color:#294153; }
footer { visibility:hidden; }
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
             'node [shape="box", style="rounded,filled", fillcolor="#173247", color="#4b8296", fontcolor="#e8f5fb", fontname="Arial", margin="0.18,0.12"];',
             'edge [color="#65d9bd", penwidth="1.8", arrowsize="0.8"];']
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
    st.markdown("<div class='eyebrow'>SE321 · AREA 1</div>", unsafe_allow_html=True)
    st.markdown("## 🛡️ PipeGuard Studio")
    st.caption("Grammar-driven pipeline policy workbench")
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
  <div class="hero-title">Design with confidence.<br/><span style="color:#6ee7c1">Validate before release.</span></div>
  <div class="hero-copy">A visual workbench for the PipeGuard domain language. Write or load a pipeline, inspect its structure, detect dependency risks, and export a validation report — all locally, without executing commands.</div>
</div>
""", unsafe_allow_html=True)

# Main workspace
editor_tab, overview_tab, grammar_tab, about_tab = st.tabs(["✦  Workbench", "◈  Pipeline map", "⌘  Language guide", "ⓘ  About"])

with editor_tab:
    left, right = st.columns([1.12, .88], gap="large")
    with left:
        st.markdown("### Policy source")
        st.caption("Edit the DSL below, then run the parser and semantic validator.")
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
                st.markdown(f"<div style='padding:.38rem 0;color:#b7c8d5'>◦ &nbsp;{item}</div>", unsafe_allow_html=True)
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
            st.markdown(f"<div class='panel' style='height:150px'><div style='color:#6ee7c1;font-weight:800'>{title}</div><p class='small-muted'>{body}</p></div>", unsafe_allow_html=True)
    st.markdown("#### Project links")
    st.markdown("[GitHub repository](https://github.com/UmarMujahid07/PipeGuard_SE321_CCP) · SE321 CCP · Area 1")

st.markdown("<hr><div class='small-muted' style='text-align:center'>PIPEGUARD STUDIO &nbsp;·&nbsp; LOCAL POLICY ANALYSIS &nbsp;·&nbsp; NO COMMAND EXECUTION</div>", unsafe_allow_html=True)
