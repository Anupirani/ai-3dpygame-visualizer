# 🎮 AI 3D PyGame Visualizer (free Groq API + local PyGame)

This project is a PyGame code generator and visualizer. It needs **no paid accounts**: an open-weight model on Groq's free tier writes the code, and the app runs the result in a PyGame window on your own computer.

Original tutorial this was adapted from: [Build an AI 3D PyGame Visualizer with DeepSeek R1](https://www.theunwindai.com/p/build-an-ai-3d-pygame-visualizer-with-deepseek-r1)

> **Changes from the original:** DeepSeek and OpenAI were replaced with Groq (free). Trinket.io shut down on August 31, 2026, so the browser-agent step was replaced by running the generated script locally. That also removed the `browser-use`, `agno` and Playwright dependencies.

### Features

- Generates PyGame code from natural language descriptions
- Uses an open-weight reasoning model on Groq (default `openai/gpt-oss-120b`) for code logic and explanation
- Extracts clean code from the model's reply locally (no second LLM call needed)
- Runs the generated script in a real PyGame window, with a Stop button and crash output shown in the app
- Streamlit interface

### How to get Started?

1. Clone the GitHub repository
```bash
git clone https://github.com/Shubhamsaboo/awesome-llm-apps.git
cd awesome-llm-apps/advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1
```

2. Install the required dependencies:
```bash
python -m pip install -r requirements.txt
```

3. Get a free API key (no credit card needed) from [Groq](https://console.groq.com/keys). Optionally set it as an environment variable so the sidebar field is pre-filled:
```bash
export GROQ_API_KEY="your-groq-key"
```
(On Windows PowerShell: `$env:GROQ_API_KEY="your-groq-key"`)

4. Run the app
```bash
python -m streamlit run ai_3dpygame_r1.py
```

5. Enter a query, click **Generate Code**, then **Run Visualization**. A PyGame window opens on your computer. Click **Stop Visualization** (or close the window) when done.

### How it works?

1. **Query Processing:** User enters a natural language description of the desired PyGame visualization.
2. **Code Generation:**
   - The Groq-hosted model returns a complete script in a fenced code block plus an explanation
   - The app extracts the Python code with a regex (picking the longest code block)
3. **Visualization:**
   - The code is saved to `generated/generated_pygame.py`
   - It is launched as a separate Python process using the same interpreter as Streamlit
   - If it crashes within the first few seconds, the error output is shown in the app
4. **User Interface:** Streamlit provides the interface for entering queries, viewing code, and running or stopping the visualization.

### Notes

- Free-tier model names and limits change. The model name can be edited under **Model settings** in the sidebar. If Groq says a model doesn't exist, pick another from the [Groq models list](https://console.groq.com/docs/models) (for example `qwen/qwen3-32b` or `llama-3.3-70b-versatile`).
- Generated code is run on your machine with your permissions. Skim it in the "Generated PyGame Code" box before clicking Run.
- If you still want a browser-based editor, a community-hosted Trinket is at trinket.strivemath.org, but this project no longer depends on it.

### Deploying to Streamlit Community Cloud

The deployed app can generate and download code, but it cannot open a PyGame window (the server has no display). The Run/Stop buttons are disabled there automatically; run the downloaded file locally with `python generated_pygame.py`. Each visitor pastes their own free Groq key in the sidebar, so don't put your key in the app's secrets on a public app.