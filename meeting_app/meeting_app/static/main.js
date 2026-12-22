const texto = document.getElementById("texto");
const btn = document.getElementById("btn-procesar");
const cargando = document.getElementById("cargando");
const error = document.getElementById("error");
const resultado = document.getElementById("resultado");
const resumen = document.getElementById("resumen");
const sinTareas = document.getElementById("sin-tareas");
const lista = document.getElementById("lista-tareas");
const listaSdelano = document.getElementById("lista-sdelano");
const sinSdelano = document.getElementById("sin-sdelano");


const btnDescargar = document.getElementById("btn-descargar");
let ultimoResultado = null;

btn.addEventListener("click", async () => {
    error.classList.add("oculto");
    resultado.classList.add("oculto");

    // Валидация на клиенте: запрос не отправляется на сервер
    if (!texto.value.trim()) {
        error.textContent =
            "Введите текст встречи, чтобы обработать его.";
        error.classList.remove("oculto");
        return;
    }

    cargando.classList.remove("oculto");
    btn.disabled = true;

    try {
        const respuesta = await fetch("/procesar", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ texto: texto.value }),
        });

        const data = await respuesta.json();

        if (!respuesta.ok) {
            throw new Error(data.error || "Не удалось обработать запрос.");
        }

        resumen.textContent = data["резюме"];

        lista.innerHTML = "";
        listaSdelano.innerHTML = "";


        const sdelano = data["сделано"] || [];
        if (sdelano.length > 0) {
            sinSdelano.classList.add("oculto");
            for (const item of sdelano) {
                const li = document.createElement("li");
                li.textContent = item;
                listaSdelano.appendChild(li);
            }
        } else {
            sinSdelano.classList.remove("oculto");
        }



        const tareas = data["задачи"] || [];
        lista.innerHTML = "";

        if (tareas.length > 0) {
            sinTareas.classList.add("oculto");
            for (const t of tareas) {
                const li = document.createElement("li");
                let linea = t["описание"];
                if (t["ответственный"]) linea = `${t["ответственный"]} — ${linea}`;
                if (t["срок"]) linea += ` (срок: ${t["срок"]})`;
                li.textContent = linea + ".";
                lista.appendChild(li);
            }
        } else {
            sinTareas.classList.remove("oculto");

        }

        resultado.classList.remove("oculto");
        ultimoResultado = data;
        btnDescargar.classList.remove("oculto");

    } catch (e) {
        // Текст сохраняется в поле: пользователь может повторить запрос
        error.textContent = e.message;
        error.classList.remove("oculto");
        btnDescargar.classList.add("oculto");

    } finally {
        cargando.classList.add("oculto");
        btn.disabled = false;
        

    }
});

btnDescargar.addEventListener("click", async () => {
    if (!ultimoResultado) return;

    btnDescargar.disabled = true;
    try {
        const respuesta = await fetch("/descargar", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ resultado: ultimoResultado }),
        });

        if (!respuesta.ok) {
            throw new Error("Не удалось сформировать отчёт.");
        }

        const blob = await respuesta.blob();
        const url = URL.createObjectURL(blob);
        const enlace = document.createElement("a");
        enlace.href = url;
        enlace.download = "Резюме встречи.pdf";
        enlace.click();
        URL.revokeObjectURL(url);
    } catch (e) {
        error.textContent = e.message;
        error.classList.remove("oculto");
    } finally {
        btnDescargar.disabled = false;
    }
});
