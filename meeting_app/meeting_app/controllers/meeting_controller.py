from flask import Blueprint, jsonify, render_template, request, send_file


from models import llm_agent, pdf_report
from prompts import prompt

meeting_bp = Blueprint("meeting", __name__)


from io import BytesIO

@meeting_bp.route("/descargar", methods=["POST"])
def descargar():
    data = request.get_json(silent=True) or {}
    resultado = data.get("resultado")

    if not resultado:
        return jsonify({"error": "Нет данных для отчёта."}), 400

    try:
        pdf_bytes = pdf_report.generar(resultado)
    except Exception:
        return jsonify({"error": "Не удалось сформировать отчёт."}), 500

    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="Резюме_встречи.pdf",
    )


@meeting_bp.route("/")
def index():
    return render_template("index.html")


@meeting_bp.route("/procesar", methods=["POST"])
def procesar():
    data = request.get_json(silent=True) or {}
    texto = data.get("texto", "")

    if not texto.strip():
        return jsonify({"error": "Введите текст встречи."}), 400

    try:
        resultado = llm_agent.agente(prompt.get(3), texto)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500
    except Exception:
        return jsonify(
            {"error": "Не удалось обработать запрос. Попробуйте ещё раз."}
        ), 500

    return jsonify(resultado)
