"""Capa de modelo: consulta al LLM según el proveedor configurado.

El proveedor se elige con la variable LLM_PROVIDER en el archivo .env:
  - mock      -> simulación local, sin API ni clave (para pruebas y demos)
  - ollama    -> modelo local gratis (requiere Ollama corriendo)
  - deepseek  -> API de DeepSeek (de pago)
  - openai    -> API de OpenAI (de pago)
  - anthropic -> API de Anthropic (de pago)
"""

import json
import os

import requests

PROVEEDOR = os.environ.get("LLM_PROVIDER", "mock").lower()

# El mock se activa aparte, para poder combinarlo con cualquier proveedor:
# DEV_MOCK=true tiene prioridad sobre LLM_PROVIDER.
MODO_MOCK = os.environ.get("DEV_MOCK", "false").lower() == "true"

# Modelos frontera: usa solo el que corresponda a tu proveedor

MODELOS = {
    "ollama": "llama3.1:latest",
    "deepseek": "deepseek-flash",
    "openai": "gpt-4o",
    "anthropic": "claude-sonnet-4-5",
}


# ---------------------------------------------------------------- mock ----

_RESPUESTA_MOCK_test= {
    "резюме": "Команда договорилась запустить первую версию в пятницу.",
    "задачи": [
        {
            "описание": "подготовить дизайн",
            "ответственный": "Аня",
            "срок": None,
        },
        {
            "описание": "проверить форму",
            "ответственный": "Борис",
            "срок": None,
        },
    ],
}
_RESPUESTA_MOCK_test2 = {
    "резюме": "Команда договорилась запустить первую версию в пятницу. "
              "Аня представила макет, Борис показал форму обратной связи.",
    "сделано": ["Аня представила макет основного экрана"],
    "задачи": [
        {
            "описание": "подготовить дизайн главной страницы",
            "ответственный": "Аня",
            "срок": None,
            "формат_результата": "ссылка в Figma",
        },
        {
            "описание": "проверить форму обратной связи",
            "ответственный": "Борис",
            "срок": None,
            "формат_результата": None,
        },
    ],
}
_RESPUESTA_MOCK = {
  "резюме": "Обсудили выпуск первой версии проекта — релиз назначен на пятницу, 27 декабря. Задачи распределены: макет (Аня), проверка формы (Борис), анализ продаж (Садиэль), закупка сервера (Михаил). Отмечены риски по форме и серверу.",
  "сделано": [],
  "задачи": [
    {"описание": "подготовить макет основного экрана и страницы с формой", "ответственный": "Аня", "срок": "среда", "формат_результата": "ссылка на Figma"},
    {"описание": "проверить форму: заполнение полей, валидация, сценарии; при отсутствии критических багов подтвердить готовность", "ответственный": "Борис", "срок": "четверг", "формат_результата": "список найденных проблем"},
    {"описание": "проанализировать продажи за предыдущий месяц и подготовить отчёт с 2–3 рекомендациями", "ответственный": "Садиэль", "срок": "четверг", "формат_результата": "документ в общей папке"},
    {"описание": "собрать предложения поставщиков и сравнить по цене, срокам и гарантиям", "ответственный": "Михаил", "срок": "среда", "формат_результата": "сравнительная таблица"}
  ]
}



def _llamar_mock(prompt_text: str, text: str) -> str:
    """Simulación local: devuelve siempre el mismo JSON de ejemplo."""
    return json.dumps(_RESPUESTA_MOCK, ensure_ascii=False)


# -------------------------------------------------------------- ollama ----

def _llamar_ollama(prompt_text: str, text: str) -> str:
    respuesta = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": MODELOS["ollama"],
            "prompt": prompt_text + text,
            "stream": False,
            "options": {"temperature": 0.2},
        },
        timeout=120,
    )
    respuesta.raise_for_status()
    return respuesta.json().get("response", "")


# ------------------------------------------------------------ deepseek ----

def _llamar_deepseek(prompt_text: str, text: str) -> str:
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Отсутствует EEPSEEK_API_KEY. Укажите её в файле .env.."
        )
    respuesta = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": MODELOS["deepseek"],
            "messages": [{"role": "user", "content": prompt_text + text}],
            "max_tokens": 1024,
            "temperature": 0.2,
        },
        timeout=60,
    )
    respuesta.raise_for_status()
    return respuesta.json()["choices"][0]["message"]["content"]


# -------------------------------------------------------------- openai ----

def _llamar_openai(prompt_text: str, text: str) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Отсутствует OPENAI_API_KEY. Укажите её в файле .env."
        )
    respuesta = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": MODELOS["openai"],
            "messages": [{"role": "user", "content": prompt_text + text}],
            "max_tokens": 1024,
            "temperature": 0.2,
        },
        timeout=60,
    )
    respuesta.raise_for_status()
    return respuesta.json()["choices"][0]["message"]["content"]


# ----------------------------------------------------------- anthropic ----

def _llamar_anthropic(prompt_text: str, text: str) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Отсутствует DEEPSEEK_API_KEY. Укажите её в файле .env."
        )
    respuesta = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        json={
            "model": MODELOS["anthropic"],
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt_text + text}],
        },
        timeout=60,
    )
    respuesta.raise_for_status()
    return respuesta.json()["content"][0]["text"]


LLAMADAS = {
    "mock": _llamar_mock,
    "ollama": _llamar_ollama,
    "deepseek": _llamar_deepseek,
    "openai": _llamar_openai,
    "anthropic": _llamar_anthropic,
}


# ------------------------------------------------------------ parsing ----

def _extraer_json(raw: str) -> dict:
    """Limpia la respuesta del modelo y la convierte en dict."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


# ----------------------------------------------------------- principal ----

def agente(prompt_text: str, text: str) -> dict:
    """Consulta al modelo de lenguaje y devuelve el resultado como dict."""
    if MODO_MOCK:
        return _extraer_json(_llamar_mock(prompt_text, text))

    if PROVEEDOR not in LLAMADAS:
        raise RuntimeError(
            f"Proveedor desconocido: {PROVEEDOR}. "
            "Usa mock, ollama, deepseek, openai o anthropic."
        )

    raw = LLAMADAS[PROVEEDOR](prompt_text, text)
    return _extraer_json(raw)




def validate_summary(data: dict, meeting_text: str) -> dict:
    # 1. Имена не должны повторяться в начале описания задачи
    for task in data.get("задачи", []):
        name = task.get("ответственный")
        desc = task.get("описание") or ""
        if name and desc.lower().startswith(name.lower()):
            task["описание"] = desc[len(name):].lstrip(": ").strip()

    # 2. Эвристика против фейкового "сделано": пункт не должен совпадать
    #    с задачей, у которой есть срок в будущем
    done = data.get("сделано", [])
    future_verbs = ("подготов", "сдела", "представ", "показ", "собра",
                    "провер", "созда", "анализ")
    if done:
        tasks_lower = " ".join(t.get("описание", "") for t in data.get("задачи", []))
        clean_done = [
            d for d in done
            if not any(v in d.lower() for v in future_verbs)
        ]
        data["сделано"] = clean_done
    return data
