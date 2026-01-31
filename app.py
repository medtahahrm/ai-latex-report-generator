from flask import Flask, render_template, request, send_file, jsonify
import os
import shutil
import subprocess
import json
from datetime import datetime

import requests

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "latex_template")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Ollama local API (FREE)
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3:latest"  # matches your installed model

# ---------- ROUTES ----------

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        title = request.form.get("title", "")
        author = request.form.get("author", "")
        school = request.form.get("school", "")
        year = request.form.get("year", "")
        doc_type = request.form.get("doc_type", "")

        structure_json = request.form.get("structure_json", "[]")
        try:
            structure = json.loads(structure_json)
        except json.JSONDecodeError:
            structure = []

        project_name = f"rapport_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        project_path = os.path.join(OUTPUT_DIR, project_name)

        # Copy LaTeX template folder
        shutil.copytree(TEMPLATE_DIR, project_path)

        # Build LaTeX content from structure
        chapters_tex = build_chapters_latex(structure)

        # Fill main.tex
        main_tex_path = os.path.join(project_path, "main.tex")
        with open(main_tex_path, "r", encoding="utf-8") as f:
            main_tex = f.read()

        main_tex = (
            main_tex.replace("{{ title }}", escape_latex(title))
            .replace("{{ author }}", escape_latex(author))
            .replace("{{ school }}", escape_latex(school))
            .replace("{{ year }}", escape_latex(year))
            .replace("{{ doc_type }}", escape_latex(doc_type))
            .replace("{{ dynamic_chapters }}", chapters_tex)
        )

        with open(main_tex_path, "w", encoding="utf-8") as f:
            f.write(main_tex)

        # Compile PDF (pdflatex)
        ok, log = compile_latex(project_path)
        if not ok:
            # If compilation fails, return error text for debugging
            return f"LaTeX compilation failed.\n\n{log}", 500

        pdf_path = os.path.join(project_path, "main.pdf")
        return send_file(pdf_path, as_attachment=True)

    return render_template("index.html")


@app.route("/api/generate-structure", methods=["POST"])
def generate_structure():
    """
    FREE local AI with Ollama.
    Input JSON: { "description": "...", "doc_type": "PFE|PFA|Stage|..." }
    Output JSON: { "structure": [ {title, sections:[{title, content}]} ] }
    """
    data = request.get_json(silent=True) or {}
    description = (data.get("description") or "").strip()
    doc_type = (data.get("doc_type") or "PFE").strip()

    if not description:
        return jsonify({"error": "Description is empty."}), 400

    prompt = build_prompt(description, doc_type)

    try:
        r = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2}
            },
            timeout=180
        )
        r.raise_for_status()

        txt = (r.json().get("response") or "").strip()
        parsed = safe_json_extract(txt)

        if "structure" not in parsed or not isinstance(parsed["structure"], list):
            return jsonify({"error": "AI output is not in the expected format.", "raw": txt}), 500

        # Optional: sanitize very long content slightly
        return jsonify({"structure": parsed["structure"]})

    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Cannot connect to Ollama. Start it with: ollama serve"}), 500
    except requests.exceptions.Timeout:
        return jsonify({"error": "Ollama timed out. Try smaller prompt or model."}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------- PROMPT ENGINEERING ----------

def build_prompt(description: str, doc_type: str) -> str:
    # Strong prompt to force valid JSON only
    return f"""
You are an academic report planner for {doc_type}.
Your job: convert the user's description into a full report plan.

STRICT RULES:
- Output ONLY valid JSON. No markdown. No extra text.
- JSON MUST follow exactly this format:
{{
  "structure": [
    {{
      "title": "Chapter title",
      "sections": [
        {{
          "title": "Section title",
          "content": "Starter content in French (2 to 6 sentences). Generic if info unknown."
        }}
      ]
    }}
  ]
}}
- Include chapters: Introduction, Conclusion (always).
- Provide 5 to 8 chapters unless user requests a different number.
- Each chapter should have 2 to 5 sections.
- Do NOT invent real company names, dates, supervisors, or confidential facts.
- Use an ENSA/PFE academic style: context, problem, objectives, methodology, design, implementation, tests, results, conclusion.

USER DESCRIPTION:
{description}
""".strip()


# ---------- HELPERS ----------

def safe_json_extract(text: str) -> dict:
    text = text.strip()

    # Try direct JSON parse
    try:
        return json.loads(text)
    except Exception:
        pass

    # Extract first {...} JSON object if model added extra text
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start:end+1]
        return json.loads(candidate)

    raise ValueError("Could not parse JSON from AI output.")


def escape_latex(text: str) -> str:
    if not text:
        return ""
    replacements = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "\\": r"\textbackslash{}",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text


def build_chapters_latex(structure) -> str:
    tex = []
    for ch in structure:
        ch_title = escape_latex(ch.get("title", ""))
        tex.append(f"\\chapter{{{ch_title}}}")

        for sec in ch.get("sections", []):
            sec_title = escape_latex(sec.get("title", ""))
            sec_content = escape_latex(sec.get("content", ""))

            tex.append(f"\\section{{{sec_title}}}")
            tex.append(sec_content)
            tex.append("\n")

    return "\n".join(tex)


def compile_latex(folder: str):
    # Run pdflatex twice; capture logs if failure
    log_text = ""
    for _ in range(2):
        p = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "main.tex"],
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        log_text = p.stdout
        if p.returncode != 0:
            return False, log_text
    return True, log_text


if __name__ == "__main__":
    app.run(debug=True)
