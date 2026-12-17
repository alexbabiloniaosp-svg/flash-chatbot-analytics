"""
Generador de datos ficticios - Flash Telecom S.A. (chatbot "Flashy")

Crea las 11 tablas del diccionario de datos y las guarda como CSV en data/raw/.
Se ejecuta desde la carpeta del proyecto con:  python src/generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

# =====================================================================
# 1. CONFIGURACION: los valores que puedes cambiar
# =====================================================================
SEMILLA = 42  # con la misma semilla salen siempre los mismos datos
N_CLIENTES = 3_000
N_DOCUMENTOS = 150
N_CONVERSACIONES = 10_000
N_INCIDENTES = 40

FECHA_INICIO = pd.Timestamp("2025-12-01")
FECHA_FIN = pd.Timestamp("2026-12-01")  # no se incluye: el ultimo dia es el 30 de noviembre
N_DIAS = (FECHA_FIN - FECHA_INICIO).days

CARPETA_RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

rng = np.random.default_rng(SEMILLA)  # generador de numeros aleatorios
fake = Faker("es_CO")
Faker.seed(SEMILLA)


# =====================================================================
# 2. DIMENSIONES: describen quien, por donde, sobre que...
# =====================================================================
def crear_dim_canal():
    return pd.DataFrame({
        "canal_id": [1, 2, 3, 4],
        "nombre_canal": ["Web", "App", "WhatsApp", "Teams"],
    })


def crear_dim_intencion():
    filas = [
        (1, "Facturación", "Finanzas"),
        (2, "Soporte técnico", "Operaciones"),
        (3, "Planes y tarifas", "Comercial"),
        (4, "Portabilidad", "Comercial"),
        (5, "Envíos y equipos", "Logística"),
        (6, "Cuenta y acceso", "Operaciones"),
        (7, "Reclamos", "Atención al cliente"),
        (8, "Cancelación", "Atención al cliente"),
    ]
    return pd.DataFrame(filas, columns=["intencion_id", "nombre_intencion", "area"])


def crear_dim_modelo_llm():
    filas = [
        (1, "flash-llm-lite", "v1.0", 0.00015, 0.00060, "2025-12-01"),
        (2, "flash-llm-pro", "v1.0", 0.00250, 0.01000, "2026-03-01"),
        (3, "flash-llm-lite", "v2.0", 0.00020, 0.00080, "2026-07-15"),
    ]
    return pd.DataFrame(filas, columns=[
        "modelo_id", "nombre_modelo", "version",
        "precio_1k_tokens_entrada", "precio_1k_tokens_salida", "fecha_despliegue",
    ])


def crear_dim_tipo_error():
    filas = [
        (1, "RAG_NO_DOCS", "RAG", "No se encontraron documentos", "Media"),
        (2, "RAG_INDEX_FAIL", "RAG", "Fallo al consultar el índice de documentos", "Alta"),
        (3, "RAG_EMBED_FAIL", "RAG", "Fallo al convertir la pregunta en vector", "Alta"),
        (4, "LLM_RATE_LIMIT", "LLM", "Límite de peticiones al modelo superado", "Media"),
        (5, "LLM_CONTEXT_LEN", "LLM", "La pregunta y los documentos superan el tamaño máximo", "Baja"),
        (6, "LLM_BAD_OUTPUT", "LLM", "El modelo devolvió una respuesta con formato inválido", "Media"),
        (7, "INF_API_DOWN", "Infraestructura", "La API del chatbot no responde", "Critica"),
        (8, "INF_DB_CONN", "Infraestructura", "Fallo de conexión con la base de datos", "Critica"),
        (9, "INF_AUTH", "Infraestructura", "Fallo de autenticación entre servicios", "Alta"),
        (10, "INF_NETWORK", "Infraestructura", "Error de red", "Media"),
        (11, "TMO_LLM", "Timeout", "El modelo tardó más de 30 segundos", "Alta"),
        (12, "TMO_RETRIEVAL", "Timeout", "La búsqueda de documentos tardó más de 30 segundos", "Alta"),
    ]
    return pd.DataFrame(filas, columns=[
        "tipo_error_id", "codigo_error", "categoria_error", "descripcion", "severidad",
    ])


def crear_dim_cliente():
    segmento = rng.choice(["Hogar", "Pyme", "Corporativo"], size=N_CLIENTES, p=[0.70, 0.22, 0.08])
    planes = {
        "Hogar": ["Móvil 20 GB", "Móvil 50 GB", "Fibra 300 Mb", "Fibra 500 Mb"],
        "Pyme": ["Pyme Fibra 500 Mb", "Pyme Móvil Plus"],
        "Corporativo": ["Enlace Dedicado", "Corporativo Total"],
    }
    ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena", "Bucaramanga"]
    return pd.DataFrame({
        "cliente_id": np.arange(1, N_CLIENTES + 1),
        "segmento": segmento,
        "plan": [rng.choice(planes[s]) for s in segmento],
        "ciudad": rng.choice(ciudades, size=N_CLIENTES, p=[0.35, 0.22, 0.17, 0.12, 0.07, 0.07]),
        "fecha_alta": [
            fake.date_between(start_date=pd.Timestamp("2019-01-01").date(),
                              end_date=pd.Timestamp("2025-11-30").date())
            for _ in range(N_CLIENTES)
        ],
    })


def crear_dim_documento(dim_intencion):
    categoria = rng.choice(dim_intencion["nombre_intencion"], size=N_DOCUMENTOS)
    tipos = ["Manual", "Política", "Guía paso a paso", "Preguntas frecuentes", "Procedimiento"]
    # Portabilidad y Cancelacion tienen mas documentos desactualizados
    prob_obsoleto = np.where(np.isin(categoria, ["Portabilidad", "Cancelación"]), 0.55, 0.15)
    obsoleto = rng.random(N_DOCUMENTOS) < prob_obsoleto
    antiguedad_dias = np.where(obsoleto,
                               rng.integers(500, 1200, N_DOCUMENTOS),
                               rng.integers(5, 400, N_DOCUMENTOS))
    return pd.DataFrame({
        "documento_id": np.arange(1, N_DOCUMENTOS + 1),
        "titulo": [f"{rng.choice(tipos)} - {c} #{i}" for i, c in enumerate(categoria, start=1)],
        "categoria": categoria,
        "fecha_ultima_actualizacion": (FECHA_FIN - pd.to_timedelta(antiguedad_dias, unit="D")).date,
        "estado": np.where(obsoleto, "Obsoleto", "Vigente"),
    })


# =====================================================================
# 3. HECHOS: los eventos que ocurren
# =====================================================================
def crear_fact_incidentes():
    # Cada incidente cae en un dia distinto
    dias = np.sort(rng.choice(N_DIAS - 1, size=N_INCIDENTES, replace=False))
    inicio = (FECHA_INICIO + pd.to_timedelta(dias, unit="D")
              + pd.to_timedelta(rng.integers(0, 1440, N_INCIDENTES), unit="min"))
    duracion_min = np.clip(rng.lognormal(mean=4.2, sigma=0.7, size=N_INCIDENTES), 10, 480).round()
    servicio = rng.choice(["API", "Recuperador", "LLM"], size=N_INCIDENTES, p=[0.25, 0.30, 0.45])
    causas = {
        "API": ["Despliegue fallido", "Servidor saturado", "Certificado vencido"],
        "Recuperador": ["Índice de documentos dañado", "Base de datos vectorial caída"],
        "LLM": ["Saturación del proveedor del LLM", "Cuota de tokens agotada"],
    }
    return pd.DataFrame({
        "incidente_id": np.arange(1, N_INCIDENTES + 1),
        "servicio": servicio,
        "fecha_hora_inicio": inicio,
        "fecha_hora_fin": inicio + pd.to_timedelta(duracion_min, unit="min"),
        "severidad": np.select([duracion_min > 150, duracion_min > 75, duracion_min > 35],
                               ["Critica", "Alta", "Media"], default="Baja"),
        "causa": [rng.choice(causas[s]) for s in servicio],
    })


def esta_en_incidente(fechas, incidentes):
    """Devuelve True para cada fecha que cae dentro de algun incidente."""
    resultado = np.zeros(len(fechas), dtype=bool)
    for inc in incidentes.itertuples():
        resultado |= ((fechas >= inc.fecha_hora_inicio) & (fechas < inc.fecha_hora_fin)).to_numpy()
    return resultado


def crear_fact_disponibilidad(incidentes):
    horas = pd.date_range(FECHA_INICIO, FECHA_FIN, freq="30min", inclusive="left")
    partes = []
    for servicio in ["API", "Recuperador", "LLM"]:
        parte = pd.DataFrame({"fecha_hora": horas, "servicio": servicio})
        caido = esta_en_incidente(parte["fecha_hora"], incidentes[incidentes["servicio"] == servicio])
        parte["estado"] = np.where(caido, "DOWN", "UP")
        ms = pd.Series(rng.lognormal(5.0, 0.3, len(parte)).round()).astype("Int64")
        parte["tiempo_respuesta_ms"] = ms.mask(caido)  # vacio cuando esta caido
        partes.append(parte)
    df = pd.concat(partes).sort_values(["fecha_hora", "servicio"], ignore_index=True)
    df.insert(0, "check_id", np.arange(1, len(df) + 1))
    return df


def crear_conversaciones_base(dim_cliente):
    n = N_CONVERSACIONES
    # El uso crece durante el anio y baja los fines de semana
    dias = pd.date_range(FECHA_INICIO, periods=N_DIAS, freq="D")
    peso_dia = np.linspace(1.0, 1.8, N_DIAS) * np.where(dias.dayofweek >= 5, 0.6, 1.0)
    # Horas pico: de 9 a 12 y de 18 a 20
    peso_hora = np.array([1, 1, 1, 1, 1, 1, 2, 4, 7, 10, 11, 10, 7, 6, 6, 6, 7, 8, 10, 10, 8, 5, 3, 2])
    dia = rng.choice(N_DIAS, size=n, p=peso_dia / peso_dia.sum())
    hora = rng.choice(24, size=n, p=peso_hora / peso_hora.sum())
    inicio = (FECHA_INICIO + pd.to_timedelta(dia, unit="D") + pd.to_timedelta(hora, unit="h")
              + pd.to_timedelta(rng.integers(0, 3600, n), unit="s"))

    cliente_id = rng.integers(1, N_CLIENTES + 1, n)
    segmento = dim_cliente["segmento"].to_numpy()[cliente_id - 1]
    # Teams (4) es solo para clientes corporativos
    canal = np.where(segmento == "Corporativo",
                     rng.choice([1, 2, 3, 4], size=n, p=[0.20, 0.10, 0.15, 0.55]),
                     rng.choice([1, 2, 3], size=n, p=[0.30, 0.25, 0.45]))

    conv = pd.DataFrame({
        "cliente_id": cliente_id,
        "canal_id": canal,
        "intencion_id": rng.choice(np.arange(1, 9), size=n,
                                   p=[0.22, 0.24, 0.16, 0.08, 0.10, 0.10, 0.06, 0.04]),
        "fecha_hora_inicio": inicio,
        "num_mensajes": np.clip(rng.poisson(3.0, n) + 1, 1, 12),
    }).sort_values("fecha_hora_inicio", ignore_index=True)
    conv.insert(0, "conversacion_id", np.arange(1, n + 1))

    # El modelo lite v2.0 reemplaza al v1.0; el pro atiende el 25 % desde marzo
    modelo = np.where(conv["fecha_hora_inicio"] >= "2026-07-15", 3, 1)
    usa_pro = (conv["fecha_hora_inicio"] >= "2026-03-01") & (rng.random(n) < 0.25)
    conv["modelo_id"] = np.where(usa_pro, 2, modelo)  # ayuda temporal: pasa a fact_mensajes
    return conv


def crear_mensajes_base(conv, incidentes):
    # Repite cada conversacion tantas veces como mensajes tiene
    columnas = ["conversacion_id", "modelo_id", "canal_id", "intencion_id",
                "fecha_hora_inicio", "num_mensajes"]
    msj = conv.loc[conv.index.repeat(conv["num_mensajes"]), columnas].reset_index(drop=True)
    n = len(msj)
    msj.insert(0, "mensaje_id", np.arange(1, n + 1))
    msj["num_turno"] = msj.groupby("conversacion_id").cumcount() + 1
    msj["pausa"] = rng.integers(15, 120, n)  # segundos entre un mensaje y el siguiente
    segundos = msj.groupby("conversacion_id")["pausa"].cumsum()
    msj["fecha_hora"] = msj["fecha_hora_inicio"] + pd.to_timedelta(segundos, unit="s")

    # Probabilidad de error: 3 % normal, 12 % tras el despliegue de julio, 60 % en un incidente
    prob_error = np.full(n, 0.03)
    prob_error[msj["fecha_hora"].between("2026-07-15", "2026-07-29").to_numpy()] = 0.12
    prob_error[esta_en_incidente(msj["fecha_hora"], incidentes)] = 0.60
    hay_error = rng.random(n) < prob_error
    tipo = rng.choice(np.arange(1, 13), size=n,
                      p=[0.16, 0.09, 0.05, 0.14, 0.08, 0.06, 0.07, 0.05, 0.03, 0.07, 0.14, 0.06])
    msj["tipo_error_id"] = pd.Series(tipo).astype("Int64").where(hay_error)
    return msj


def crear_fact_recuperaciones(msj, dim_documento, dim_intencion):
    # Los mensajes con error no llegan a recuperar documentos; el resto recupera 3
    validos = msj.loc[msj["tipo_error_id"].isna(), ["mensaje_id", "intencion_id"]]
    rec = validos.loc[validos.index.repeat(3)].reset_index(drop=True)
    n = len(rec)

    # El 80 % de las veces el documento es del mismo tema que la pregunta
    rec["documento_id"] = rng.integers(1, N_DOCUMENTOS + 1, n)
    del_tema = rng.random(n) < 0.80
    for intencion in dim_intencion.itertuples():
        docs = dim_documento.loc[dim_documento["categoria"] == intencion.nombre_intencion, "documento_id"]
        filas = del_tema & (rec["intencion_id"] == intencion.intencion_id).to_numpy()
        rec.loc[filas, "documento_id"] = rng.choice(docs, size=filas.sum())

    # Un documento del tema y vigente suele ser relevante; uno obsoleto, mucho menos
    obsoleto = dim_documento["estado"].to_numpy()[rec["documento_id"] - 1] == "Obsoleto"
    prob_relevante = np.where(del_tema, np.where(obsoleto, 0.25, 0.72), 0.08)
    rec["es_relevante"] = (rng.random(n) < prob_relevante).astype(int)
    score = np.where(rec["es_relevante"] == 1, rng.normal(0.80, 0.07, n), rng.normal(0.64, 0.09, n))
    rec["score_similitud"] = np.clip(score, 0.20, 0.99).round(3)

    # Posicion 1 = el documento con el score mas alto de cada mensaje
    rec = rec.sort_values(["mensaje_id", "score_similitud"], ascending=[True, False], ignore_index=True)
    rec["posicion"] = rec.groupby("mensaje_id").cumcount() + 1
    rec.insert(0, "recuperacion_id", np.arange(1, n + 1))
    return rec[["recuperacion_id", "mensaje_id", "documento_id", "posicion",
                "score_similitud", "es_relevante"]]


def completar_mensajes(msj, rec):
    n = len(msj)
    hay_error = msj["tipo_error_id"].notna().to_numpy()
    modelo = msj["modelo_id"].to_numpy()

    # Si el RAG no encontro nada util, es mas facil que el bot no sepa responder o invente
    con_docs_utiles = rec.loc[rec["es_relevante"] == 1, "mensaje_id"].unique()
    acierto = msj["mensaje_id"].isin(con_docs_utiles).to_numpy()
    sin_respuesta = ~hay_error & (rng.random(n) < np.where(acierto, 0.02, 0.30))
    msj["estado_respuesta"] = np.select([hay_error, sin_respuesta], ["Error", "Sin respuesta"],
                                        default="Respondida")
    respondida = (msj["estado_respuesta"] == "Respondida").to_numpy()
    prob_alucina = np.where(acierto, 0.04, 0.35) * np.where(modelo == 2, 0.5, 1.0)
    fundamentada = rng.random(n) >= prob_alucina
    msj["respuesta_fundamentada"] = pd.Series(fundamentada.astype(int)).astype("Int64").where(respondida)

    # Tokens
    msj["tokens_entrada"] = np.clip(rng.normal(1700, 350, n) + 120 * msj["num_turno"], 300, None).astype(int)
    tokens_salida = np.clip(rng.lognormal(5.3, 0.4, n), 20, 1500).astype(int)
    msj["tokens_salida"] = np.where(hay_error, 0, tokens_salida)

    # Latencia: distribucion lognormal (muchos casos rapidos y unos pocos muy lentos)
    es_whatsapp = (msj["canal_id"] == 3).to_numpy()
    hora_pico = msj["fecha_hora"].dt.hour.isin([9, 10, 11, 18, 19]).to_numpy()
    factor = np.where(es_whatsapp, 1.25, 1.0) * np.where(hora_pico, 1.30, 1.0)
    base_llm = np.select([modelo == 1, modelo == 2], [1300, 2000], default=1000)
    lat_rec = rng.lognormal(np.log(320), 0.40, n) * factor
    lat_llm = base_llm * rng.lognormal(0, 0.40, n) * factor
    error = msj["tipo_error_id"].fillna(0).to_numpy(dtype=int)
    lat_llm = np.where(np.isin(error, [1, 2, 3, 7, 8, 9, 10, 12]), 0, lat_llm)  # no llego al LLM
    lat_llm = np.where(error == 11, 30_000, lat_llm)
    lat_rec = np.where(error == 12, 30_000, lat_rec)
    msj["latencia_recuperacion_ms"] = lat_rec.astype(int)
    msj["latencia_llm_ms"] = lat_llm.astype(int)
    msj["latencia_total_ms"] = msj["latencia_recuperacion_ms"] + msj["latencia_llm_ms"]

    # Solo el 20 % de las respuestas recibe un voto
    buena = respondida & fundamentada
    voto = np.where(rng.random(n) < np.where(buena, 0.88, 0.20), 1, -1)
    msj["feedback"] = pd.Series(voto).astype("Int64").where(rng.random(n) < 0.20)
    msj["mala"] = ~buena
    return msj


def completar_conversaciones(conv, msj):
    n = len(conv)
    resumen = msj.groupby("conversacion_id").agg(
        prop_malas=("mala", "mean"), latencia=("latencia_total_ms", "mean"), ultimo=("fecha_hora", "max"))
    prop_malas = resumen["prop_malas"].to_numpy()

    conv["fecha_hora_fin"] = resumen["ultimo"].to_numpy() + pd.to_timedelta(rng.integers(5, 90, n), unit="s")

    # Cuantas mas respuestas malas, menos probable es que se resuelva
    resuelta = rng.random(n) < np.clip(0.90 - 0.95 * prop_malas, 0.03, 1)
    escalada = ~resuelta & (rng.random(n) < 0.60)
    abandonada = ~resuelta & ~escalada & (rng.random(n) < 0.65)
    conv["resuelta"] = resuelta.astype(int)
    conv["escalada_humano"] = escalada.astype(int)
    conv["abandonada"] = abandonada.astype(int)

    # CSAT: baja si no se resolvio, si hubo malas respuestas o si tardo mucho
    segundos = np.clip(resumen["latencia"].to_numpy() / 1000, 0, 10)
    nota = 4.9 - 1.5 * ~resuelta - 1.0 * prop_malas - 0.20 * segundos + rng.normal(0, 0.7, n)
    csat = pd.Series(np.clip(nota.round(), 1, 5)).astype("Int64")
    conv["csat"] = csat.where(rng.random(n) < 0.35)  # solo responde el 35 %
    return conv


def crear_tablas():
    """Crea las 11 tablas limpias y las devuelve en un diccionario."""
    dim_intencion = crear_dim_intencion()
    dim_cliente = crear_dim_cliente()
    dim_documento = crear_dim_documento(dim_intencion)
    incidentes = crear_fact_incidentes()

    conv = crear_conversaciones_base(dim_cliente)
    msj = crear_mensajes_base(conv, incidentes)
    rec = crear_fact_recuperaciones(msj, dim_documento, dim_intencion)
    msj = completar_mensajes(msj, rec)
    conv = completar_conversaciones(conv, msj)

    return {
        "dim_cliente": dim_cliente,
        "dim_canal": crear_dim_canal(),
        "dim_intencion": dim_intencion,
        "dim_modelo_llm": crear_dim_modelo_llm(),
        "dim_documento": dim_documento,
        "dim_tipo_error": crear_dim_tipo_error(),
        "fact_conversaciones": conv[[
            "conversacion_id", "cliente_id", "canal_id", "intencion_id", "fecha_hora_inicio",
            "fecha_hora_fin", "num_mensajes", "resuelta", "escalada_humano", "abandonada", "csat"]].copy(),
        "fact_mensajes": msj[[
            "mensaje_id", "conversacion_id", "modelo_id", "tipo_error_id", "fecha_hora", "num_turno",
            "estado_respuesta", "tokens_entrada", "tokens_salida", "latencia_recuperacion_ms",
            "latencia_llm_ms", "latencia_total_ms", "respuesta_fundamentada", "feedback"]].copy(),
        "fact_recuperaciones": rec,
        "fact_incidentes": incidentes,
        "fact_disponibilidad": crear_fact_disponibilidad(incidentes),
    }


# =====================================================================
# 4. ENSUCIAR LOS DATOS: aqui escribes tu
# =====================================================================
def elegir_filas(df, porcentaje):
    """Elige filas al azar. Ejemplo: elegir_filas(df, 0.03) elige el 3 %."""
    return rng.choice(df.index, size=int(len(df) * porcentaje), replace=False)


def ensuciar_datos(tablas):
    # --- Problema 1 (EJEMPLO RESUELTO): 1 % de mensajes duplicados ---
    mensajes = tablas["fact_mensajes"]
    filas = elegir_filas(mensajes, 0.01)
    mensajes = pd.concat([mensajes, mensajes.loc[filas]], ignore_index=True)
    tablas["fact_mensajes"] = mensajes

    # --- Problema 2: 3 % de clientes sin ciudad ---
    clientes = tablas["dim_cliente"]
    filas = elegir_filas(clientes, 0.03)
    clientes.loc[filas, "ciudad"] = None
    # --- Problema 3: segmentos mal escritos ---
    filas = elegir_filas(clientes, 0.06)
    clientes.loc[filas, "segmento"] = clientes.loc[filas, "segmento"].str.upper() + " "
    # --- Problema 4: latencias imposibles (negativas) ---
    filas = elegir_filas(mensajes, 0.002)
    mensajes.loc[filas, "latencia_total_ms"] = -1
    # --- Problema 5: fechas en dos formatos distintos ---
    conversaciones = tablas["fact_conversaciones"]
    filas = elegir_filas(conversaciones, 0.05)
    texto = conversaciones["fecha_hora_inicio"].dt.strftime("%Y-%m-%d %H:%M:%S")
    texto.loc[filas] = conversaciones.loc[filas, "fecha_hora_inicio"].dt.strftime("%d/%m/%Y %H:%M")
    conversaciones["fecha_hora_inicio"] = texto
    # --- Problema 6: errores sin codigo ---
    solo_errores = mensajes[mensajes["estado_respuesta"] == "Error"]
    filas = elegir_filas(solo_errores, 0.05)
    mensajes.loc[filas, "tipo_error_id"] = None
    return tablas


# =====================================================================
# 5. GUARDAR Y REVISAR
# =====================================================================
def guardar_csv(tablas):
    CARPETA_RAW.mkdir(parents=True, exist_ok=True)
    print("\nTABLAS GUARDADAS EN data/raw/")
    for nombre, df in tablas.items():
        df.to_csv(CARPETA_RAW / f"{nombre}.csv", index=False, encoding="utf-8")
        print(f"  {nombre:<22}{len(df):>8,} filas")


def revisar_suciedad(tablas):
    """Cuenta las filas afectadas por cada problema para saber cuales ya estan hechos."""
    clientes = tablas["dim_cliente"]
    conv = tablas["fact_conversaciones"]
    msj = tablas["fact_mensajes"]
    conteos = {
        "1. Mensajes duplicados": msj["mensaje_id"].duplicated().sum(),
        "2. Clientes sin ciudad": clientes["ciudad"].isna().sum(),
        "3. Segmentos mal escritos": (~clientes["segmento"].isin(["Hogar", "Pyme", "Corporativo"])).sum(),
        "4. Latencias negativas": (msj["latencia_total_ms"] < 0).sum(),
        "5. Fechas con otro formato": conv["fecha_hora_inicio"].astype(str).str.contains("/").sum(),
        "6. Errores sin codigo": ((msj["estado_respuesta"] == "Error") & msj["tipo_error_id"].isna()).sum(),
    }
    print("\nPROBLEMAS DE CALIDAD")
    for problema, cantidad in conteos.items():
        estado = "HECHO" if cantidad > 0 else "PENDIENTE"
        print(f"  {problema:<30}{cantidad:>6}  {estado}")


if __name__ == "__main__":
    tablas = crear_tablas()
    tablas = ensuciar_datos(tablas)
    guardar_csv(tablas)
    revisar_suciedad(tablas)
