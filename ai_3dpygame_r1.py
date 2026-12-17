import os
import re
import subprocess
import sys
import time
from pathlib import Path

import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="PyGame Code Generator", layout="wide")

# ---------------------------------------------------------------------------
# Free-tier setup
#   * Code generation -> Groq (free API key, OpenAI-compatible endpoint)
#   * Visualization   -> runs the generated PyGame script locally on your PC
# Get a key at https://console.groq.com/keys
# ---------------------------------------------------------------------------
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"  # free-tier reasoning model on Groq

# A PyGame window can only open where there is a screen: Windows/macOS desktops,
# or Linux with a display. On Streamlit Community Cloud (headless Linux) it can't.
IS_STREAMLIT_CLOUD = Path(__file__).resolve().as_posix().startswith("/mount/src")
CAN_RUN_LOCALLY = (
    not IS_STREAMLIT_CLOUD
    and (sys.platform in ("win32", "darwin") or bool(os.getenv("DISPLAY")))
)

OUTPUT_DIR = Path(__file__).parent / "generated"
SCRIPT_PATH = OUTPUT_DIR / "generated_pygame.py"
LOG_PATH = OUTPUT_DIR / "run_log.txt"

# Initialize session state (key can also come from an environment variable)
if "groq_key" not in st.session_state:
    st.session_state.groq_key = os.getenv("GROQ_API_KEY", "")

# Streamlit sidebar
with st.sidebar:
    st.title("API Key Configuration")
    st.session_state.groq_key = st.text_input(
        "Groq API Key (free)",
        type="password",
        value=st.session_state.groq_key,
    )

    with st.expander("Model settings"):
        groq_model = st.text_input("Groq model (code generation)", value=DEFAULT_GROQ_MODEL)
        st.caption("Free-tier model names change over time. If a model is retired, "
                   "paste a current one from console.groq.com/docs/models.")

    st.markdown("---")
    st.info("""
    📝 How to use:
    1. Enter your free Groq API key above
    2. Write your PyGame visualization query
    3. Click 'Generate Code' to get the code
    4. Click 'Run Visualization' to open the PyGame
       window on your computer
    """)

# Main UI
st.title("🎮 AI 3D Visualizer with Groq (free API)")
example_query = "Create a particle system simulation where 100 particles emit from the mouse position and respond to keyboard-controlled wind forces"
query = st.text_area(
    "Enter your PyGame query:",
    height=70,
    placeholder=f"e.g.: {example_query}",
)

col1, col2, col3 = st.columns(3)
generate_code_btn = col1.button("Generate Code")
run_vis_btn = col2.button("Run Visualization", disabled=not CAN_RUN_LOCALLY)
stop_btn = col3.button("Stop Visualization", disabled=not CAN_RUN_LOCALLY)

if not CAN_RUN_LOCALLY:
    st.info("This server has no display, so the PyGame window can't open here. "
            "Generate the code, download it, and run it on your own computer with "
            "`python generated_pygame.py` (needs `pip install pygame-ce`).")


def extract_python_code(text: str) -> str:
    """Pull the Python code out of a model reply.

    Prefers ```python fenced blocks (taking the longest one, which is normally
    the complete script). Falls back to any fenced block, then to the raw text.
    """
    blocks = re.findall(r"```(?:python|py)\s*\n(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if not blocks:
        blocks = re.findall(r"```\s*\n(.*?)```", text, flags=re.DOTALL)
    if blocks:
        return max(blocks, key=len).strip()
    return text.strip()


def stop_running_process() -> None:
    proc = st.session_state.get("pygame_proc")
    if proc is not None and proc.poll() is None:
        proc.terminate()
    st.session_state.pygame_proc = None


if generate_code_btn and query:
    if not st.session_state.groq_key:
        st.error("Please provide your Groq API key in the sidebar")
        st.stop()

    # Groq exposes an OpenAI-compatible API, so the openai SDK works as-is
    groq_client = OpenAI(api_key=st.session_state.groq_key, base_url=GROQ_BASE_URL)

    system_prompt = """You are a Pygame and Python expert that specializes in making games and visualisations with pygame.
    Write ONE complete, runnable Python script that satisfies the request, inside a single ```python code block.
    Use only the standard library and pygame (no external assets or files). Open a window with pygame.display.set_mode,
    run a main loop, and exit cleanly when the window is closed.
    After the code block, briefly explain how it works."""

    try:
        with st.spinner("Generating solution..."):
            response = groq_client.chat.completions.create(
                model=groq_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query},
                ],
                max_tokens=6000,
            )

        if not response.choices or response.choices[0].message is None:
            raise ValueError("Groq returned an empty or filtered response")

        message = response.choices[0].message
        full_answer = message.content or ""
        # Some Groq reasoning models also return their thinking separately
        reasoning_content = getattr(message, "reasoning", None) or getattr(message, "reasoning_content", None)

        if reasoning_content:
            with st.expander("Model's Reasoning"):
                st.write(reasoning_content)

        extracted_code = extract_python_code(full_answer)
        if not extracted_code:
            raise ValueError("The model did not return any code. Try rephrasing your query.")

        st.session_state.generated_code = extracted_code

        with st.expander("Model's Full Answer"):
            st.markdown(full_answer)

        with st.expander("Generated PyGame Code", expanded=True):
            st.code(extracted_code, language="python")

        st.download_button(
            "Download generated_pygame.py",
            data=extracted_code,
            file_name="generated_pygame.py",
            mime="text/x-python",
        )

        st.success("Code generated successfully! Click 'Run Visualization' to run it."
                   if CAN_RUN_LOCALLY else
                   "Code generated successfully! Download it and run it on your computer.")

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")

elif run_vis_btn:
    if "generated_code" not in st.session_state:
        st.warning("Please generate code first before visualization")
    else:
        stop_running_process()
        OUTPUT_DIR.mkdir(exist_ok=True)
        SCRIPT_PATH.write_text(st.session_state.generated_code, encoding="utf-8")

        # Run with the same Python interpreter that runs Streamlit, so pygame
        # only needs to be installed once. Output goes to a log file.
        with open(LOG_PATH, "w", encoding="utf-8") as log:
            proc = subprocess.Popen(
                [sys.executable, str(SCRIPT_PATH)],
                cwd=str(OUTPUT_DIR),
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        st.session_state.pygame_proc = proc

        time.sleep(3)  # give the script a moment to crash if it is going to
        if proc.poll() is not None and proc.returncode != 0:
            st.error("The generated script crashed on startup. Error output:")
            st.code(LOG_PATH.read_text(encoding="utf-8", errors="replace"), language="text")
            st.info("Try 'Generate Code' again, or describe the error in your query.")
            st.session_state.pygame_proc = None
        else:
            st.success(f"PyGame window launched on your computer. Script saved at {SCRIPT_PATH}")

elif stop_btn:
    stop_running_process()
    st.info("Visualization stopped.")

elif generate_code_btn and not query:
    st.warning("Please enter a query before generating code")