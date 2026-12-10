# Caso de negocio – Flash Telecom S.A.

## 1. Contexto
Flash Telecom S.A. es una empresa ficticia de telecomunicaciones que ofrece planes de telefonía móvil, internet hogar y venta de equipos por su tienda en línea. Atiende a clientes particulares (segmento Hogar), pequeñas empresas (Pyme) y grandes cuentas (Corporativo).

Hace 12 meses la empresa lanzó **"Flashy"**, un asistente virtual que responde consultas de clientes 24/7 por cuatro canales: **web, app móvil, WhatsApp y Microsoft Teams** (este último solo para clientes corporativos).

Flashy funciona con **RAG (Retrieval-Augmented Generation)**:
1. El cliente escribe una pregunta.
2. El sistema **busca** en la base de conocimiento de la empresa (manuales, políticas, tarifas, preguntas frecuentes) los documentos más relacionados.
3. Un **modelo de lenguaje (LLM)** redacta la respuesta usando esos documentos.
4. Si el bot no puede resolver el caso, la conversación se **escala a un agente humano**.

Cada respuesta consume **tokens** (unidades de texto que cobra el proveedor del LLM), por lo que cada consulta tiene un costo.

## 2. Problema
Tras un año en producción, la Dirección de Experiencia al Cliente detecta señales preocupantes:
- **Aumento de quejas** sobre respuestas lentas, incorrectas o que "no entienden la pregunta".
- **Crecimiento del gasto en tokens** sin saber si se traduce en más casos resueltos.
- **Muchas conversaciones escaladas a agentes humanos**, lo que reduce el ahorro esperado del chatbot.
- **Caídas e incidentes del servicio** reportados de forma informal, sin una medición clara de la disponibilidad.
- Sospecha de que la **base de conocimiento está desactualizada** y el bot recupera documentos poco útiles.

Hoy no existe un sistema de indicadores que permita saber **dónde falla el chatbot, cuánto cuesta realmente y qué mejorar primero**.

## 3. Objetivo del análisis
Evaluar el rendimiento, la calidad y el costo del chatbot Flashy durante sus primeros 12 meses, identificando las principales causas de error, insatisfacción y gasto, para entregar a la dirección un **dashboard de monitoreo** y **recomendaciones priorizadas** de mejora.

## 4. Preguntas de análisis

### Fiabilidad
1. ¿Cuál es la tasa de errores del chatbot y cómo ha evolucionado mes a mes?
2. ¿Qué tipos de error son más frecuentes (RAG, LLM, infraestructura, timeout) y cuáles son más graves?
3. ¿Cuál fue la disponibilidad mensual del servicio y cuánto tardamos en recuperarnos de cada incidente?

### Velocidad
4. ¿Cuál es el tiempo de respuesta típico (P50) y el de los peores casos (P95)?
5. ¿Qué parte del tiempo de respuesta corresponde a la búsqueda de documentos y qué parte a la generación del LLM?
6. ¿Empeora la latencia en horas pico o en algún canal específico?

### Calidad del RAG
7. ¿Con qué frecuencia los documentos recuperados son realmente relevantes para la pregunta?
8. ¿Qué temas concentran más consultas sin respuesta o respuestas no fundamentadas (alucinaciones)?
9. ¿Qué documentos de la base de conocimiento nunca se usan o están desactualizados?

### Experiencia del cliente
10. ¿Qué porcentaje de conversaciones se resuelve en el primer contacto, sin escalar a un humano?
11. ¿Cómo varía la satisfacción (CSAT) según canal, segmento de cliente y tema de consulta?
12. ¿Existe relación entre la latencia o los errores y una menor satisfacción?

### Costo
13. ¿Cuánto cuesta en promedio cada consulta y cada conversación resuelta?
14. ¿Qué modelo o versión del LLM ofrece la mejor relación costo/calidad?
15. ¿Qué temas o canales consumen más tokens?

## 5. KPIs

| KPI | Definición | Fórmula | Eje |
|---|---|---|---|
| Tasa de error | % de mensajes que terminaron en error | mensajes con error / total de mensajes | Fiabilidad |
| Errores por tipo | Distribución de errores según su categoría | conteo de errores agrupado por tipo | Fiabilidad |
| Disponibilidad (Uptime) | % del tiempo en que el servicio estuvo operativo | health checks OK / total de health checks | Fiabilidad |
| MTTR | Tiempo medio para recuperarse de un incidente | suma de duración de incidentes / n.º de incidentes | Fiabilidad |
| Latencia P50 | Tiempo de respuesta que no supera el 50 % de los mensajes | percentil 50 de latencia_total_ms | Velocidad |
| Latencia P95 | Tiempo de respuesta de los casos más lentos | percentil 95 de latencia_total_ms | Velocidad |
| % fuera de SLA | % de respuestas que superan el objetivo de 3 segundos | mensajes con latencia > 3.000 ms / total de mensajes | Velocidad |
| Hit Rate@3 | % de consultas donde al menos uno de los 3 primeros documentos es relevante | consultas con ≥1 doc. relevante en top 3 / total de consultas con recuperación | Calidad RAG |
| Precision@3 | Proporción de documentos relevantes entre los 3 primeros recuperados | docs relevantes en top 3 / (consultas × 3) | Calidad RAG |
| Tasa sin respuesta | % de consultas que el bot no supo responder | mensajes "sin respuesta" / total de mensajes | Calidad RAG |
| Tasa de alucinación | % de respuestas no respaldadas por los documentos recuperados | respuestas no fundamentadas / total de respuestas | Calidad RAG |
| FCR (Resolución en primer contacto) | % de conversaciones resueltas sin escalar ni volver a consultar | conversaciones resueltas sin escalar / total de conversaciones | Experiencia |
| Tasa de escalamiento | % de conversaciones derivadas a un agente humano | conversaciones escaladas / total de conversaciones | Experiencia |
| CSAT | Satisfacción promedio del cliente (escala 1–5) | promedio de las valoraciones CSAT | Experiencia |
| % feedback negativo | % de respuestas marcadas con "pulgar abajo" | votos negativos / total de votos | Experiencia |
| Costo por consulta | Costo promedio en USD de cada mensaje respondido | costo total de tokens / total de mensajes | Costo |
| Costo por conversación resuelta | Cuánto cuesta realmente resolver un caso | costo total de tokens / conversaciones resueltas | Costo |
| Tokens promedio por mensaje | Consumo medio de tokens (entrada + salida) | (tokens_entrada + tokens_salida) / total de mensajes | Costo |
| Volumen de conversaciones | Cantidad de conversaciones en el periodo | conteo de conversaciones | Volumen |

## 6. Stakeholders
| Stakeholder | Qué necesita saber | Decisión que tomará |
|---|---|---|
| Dirección de Experiencia al Cliente | Satisfacción, resolución y escalamientos | Dónde invertir para mejorar la atención |
| Equipo de IA / Ingeniería | Errores, latencia, calidad del RAG | Qué componente técnico corregir primero |
| Equipo de Contenidos | Documentos poco útiles o desactualizados | Qué documentos actualizar o crear |
| Finanzas | Costo por consulta y por caso resuelto | Si el chatbot es rentable y qué modelo usar |
| Operaciones / Soporte | Disponibilidad e incidentes | Cómo reducir caídas y tiempos de recuperación |

## 7. Alcance y supuestos
- **Periodo analizado:** 12 meses de operación del chatbot.
- **Datos:** ficticios, generados con Python para simular un entorno realista. Incluyen problemas de calidad intencionados (nulos, duplicados, formatos inconsistentes) para practicar su limpieza.
- **Volumen aproximado:** ~10.000 conversaciones con sus mensajes, documentos recuperados y registros de disponibilidad.
- **Relevancia de documentos y alucinaciones:** se asume que existe una etiqueta de evaluación (por revisión humana o evaluación automática) que indica si un documento fue relevante y si la respuesta estuvo fundamentada.
- **Costos:** calculados según el precio por cada 1.000 tokens de cada modelo LLM.
- **SLA de latencia:** objetivo de respuesta en menos de 3 segundos.
- **Fuera de alcance:** el análisis del contenido textual de las conversaciones (NLP) y la predicción de comportamiento futuro.