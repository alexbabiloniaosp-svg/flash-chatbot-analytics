# Diccionario de datos – Flash Telecom S.A.

Base de datos: `flash_chatbot` (Azure SQL Database). Modelo: esquema estrella.
Periodo: 12 meses de operación del chatbot "Flashy". Datos ficticios.

## Dimensiones

### dim_cliente – Clientes de Flash Telecom
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| cliente_id (PK) | int | Identificador único del cliente | 1025 |
| segmento | varchar(20) | Tipo de cliente: Hogar, Pyme, Corporativo | Pyme |
| plan | varchar(30) | Plan contratado | Fibra 500 Mb |
| ciudad | varchar(50) | Ciudad de residencia | Medellín |
| fecha_alta | date | Fecha en que se hizo cliente | 2023-05-14 |

### dim_canal – Canales de atención
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| canal_id (PK) | int | Identificador del canal | 3 |
| nombre_canal | varchar(20) | Web, App, WhatsApp, Teams | WhatsApp |

### dim_intencion – Temas de consulta
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| intencion_id (PK) | int | Identificador de la intención | 2 |
| nombre_intencion | varchar(50) | Tema principal de la consulta | Facturación |
| area | varchar(30) | Área de la empresa responsable | Finanzas |

### dim_modelo_llm – Modelos de IA utilizados
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| modelo_id (PK) | int | Identificador del modelo | 1 |
| nombre_modelo | varchar(30) | Nombre del modelo | flash-llm-lite |
| version | varchar(10) | Versión desplegada | v1.2 |
| precio_1k_tokens_entrada | decimal(8,5) | Costo en USD por cada 1.000 tokens de entrada | 0.00015 |
| precio_1k_tokens_salida | decimal(8,5) | Costo en USD por cada 1.000 tokens de salida | 0.00060 |
| fecha_despliegue | date | Fecha en que el modelo entró en producción | 2026-01-10 |

### dim_documento – Base de conocimiento del RAG
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| documento_id (PK) | int | Identificador del documento | 87 |
| titulo | varchar(150) | Título del documento | Tarifas planes móviles 2026 |
| categoria | varchar(30) | Tema del documento | Planes y tarifas |
| fecha_ultima_actualizacion | date | Última vez que se actualizó | 2025-11-02 |
| estado | varchar(15) | Vigente u Obsoleto | Obsoleto |

### dim_tipo_error – Catálogo de errores
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| tipo_error_id (PK) | int | Identificador del tipo de error | 4 |
| codigo_error | varchar(20) | Código técnico | RAG_NO_DOCS |
| categoria_error | varchar(20) | RAG, LLM, Infraestructura, Timeout | RAG |
| descripcion | varchar(150) | Explicación del error | No se encontraron documentos relevantes |
| severidad | varchar(10) | Baja, Media, Alta, Critica | Alta |

## Hechos

### fact_conversaciones – Una fila por conversación
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| conversacion_id (PK) | int | Identificador de la conversación | 50231 |
| cliente_id (FK) | int | Cliente que inició la conversación | 1025 |
| canal_id (FK) | int | Canal utilizado | 3 |
| intencion_id (FK) | int | Tema principal de la conversación | 2 |
| fecha_hora_inicio | datetime | Inicio de la conversación | 2026-03-15 14:32:10 |
| fecha_hora_fin | datetime | Fin de la conversación | 2026-03-15 14:36:45 |
| num_mensajes | int | Cantidad de respuestas del bot | 4 |
| resuelta | bit | 1 si el problema se resolvió | 1 |
| escalada_humano | bit | 1 si se derivó a un agente humano | 0 |
| abandonada | bit | 1 si el cliente se fue sin terminar | 0 |
| csat | tinyint | Satisfacción de 1 a 5 (nulo si no respondió la encuesta) | 4 |

### fact_mensajes – Una fila por cada respuesta del bot
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| mensaje_id (PK) | int | Identificador del mensaje | 200417 |
| conversacion_id (FK) | int | Conversación a la que pertenece | 50231 |
| modelo_id (FK) | int | Modelo de IA que generó la respuesta | 1 |
| tipo_error_id (FK) | int | Tipo de error (nulo si no hubo error) | 4 |
| fecha_hora | datetime | Momento de la respuesta | 2026-03-15 14:33:02 |
| num_turno | int | Orden del mensaje dentro de la conversación | 2 |
| estado_respuesta | varchar(15) | Respondida, Sin respuesta, Error | Respondida |
| tokens_entrada | int | Tokens enviados al modelo (pregunta + documentos) | 1850 |
| tokens_salida | int | Tokens generados en la respuesta | 220 |
| latencia_recuperacion_ms | int | Milisegundos que tardó la búsqueda de documentos | 340 |
| latencia_llm_ms | int | Milisegundos que tardó el modelo en responder | 1620 |
| latencia_total_ms | int | Tiempo total de respuesta | 1960 |
| respuesta_fundamentada | bit | 1 si la respuesta se basa en los documentos; 0 = alucinación | 1 |
| feedback | smallint | 1 = pulgar arriba, -1 = pulgar abajo, nulo = sin voto | -1 |

### fact_recuperaciones – Una fila por documento recuperado
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| recuperacion_id (PK) | int | Identificador de la recuperación | 610552 |
| mensaje_id (FK) | int | Mensaje para el que se buscó | 200417 |
| documento_id (FK) | int | Documento recuperado | 87 |
| posicion | tinyint | Lugar en el ranking (1 = más parecido) | 1 |
| score_similitud | decimal(4,3) | Parecido entre pregunta y documento (0 a 1) | 0.812 |
| es_relevante | bit | 1 si el documento era útil para responder | 1 |

### fact_incidentes – Caídas o fallos del servicio
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| incidente_id (PK) | int | Identificador del incidente | 12 |
| servicio | varchar(20) | Componente afectado: API, Recuperador, LLM | LLM |
| fecha_hora_inicio | datetime | Inicio del incidente | 2026-06-02 09:10:00 |
| fecha_hora_fin | datetime | Fin del incidente | 2026-06-02 10:25:00 |
| severidad | varchar(10) | Baja, Media, Alta, Critica | Alta |
| causa | varchar(100) | Causa identificada | Saturación del proveedor del LLM |

### fact_disponibilidad – Revisión automática cada 30 minutos
| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| check_id (PK) | int | Identificador de la revisión | 30551 |
| fecha_hora | datetime | Momento de la revisión | 2026-06-02 09:30:00 |
| servicio | varchar(20) | API, Recuperador, LLM | LLM |
| estado | varchar(5) | UP (funciona) o DOWN (caído) | DOWN |
| tiempo_respuesta_ms | int | Tiempo de respuesta del servicio (nulo si DOWN) | 180 |

## Columnas calculadas (se crearán en la limpieza, Día 4)
| Columna | Tabla | Cálculo |
|---|---|---|
| costo_usd | fact_mensajes | (tokens_entrada / 1000 × precio_entrada) + (tokens_salida / 1000 × precio_salida) |
| duracion_seg | fact_conversaciones | fecha_hora_fin − fecha_hora_inicio, en segundos |


## Trazabilidad: KPI → columnas
| KPI | Tabla(s) | Columna(s) necesarias | ¿Cómo se calcula con ellas? |
|---|---|---|---|
| Tasa de escalamiento | fact_conversaciones | escalada_humano, conversacion_id | suma de escalada_humano / conteo de conversacion_id |
| Tasa de error | fact_mensajes | estado_respuesta, mensaje_id | conteo de mensaje_id donde estado_respuesta = "Error" / conteo de mensaje_id |
| Disponibilidad (Uptime) | fact_disponibilidad | estado, check_id | conteo de check_id donde estado = "UP" / conteo de check_id |
| MTTR | fact_incidentes | incidente_id, fecha_hora_inicio, fecha_hora_fin | suma de (fecha_hora_fin − fecha_hora_inicio) / conteo de incidente_id |
| Latencia P95 | fact_mensajes | latencia_total_ms | percentil 95 de latencia_total_ms |
| Hit Rate@3 | fact_recuperaciones | mensaje_id, posicion, es_relevante | conteo de mensaje_id distintos con algún es_relevante = 1 y posicion ≤ 3 / conteo de mensaje_id distintos |
| Tasa de alucinación | fact_mensajes | respuesta_fundamentada, mensaje_id | conteo de mensaje_id donde respuesta_fundamentada = 0 / conteo de mensaje_id donde respuesta_fundamentada no es nula |
| CSAT por canal | fact_conversaciones + dim_canal | csat, canal_id, nombre_canal | unir por canal_id, agrupar por nombre_canal y calcular el promedio de csat (sin contar nulos) |
| Costo por conversación resuelta | fact_mensajes + fact_conversaciones | costo_usd, resuelta | suma de costo_usd / suma de resuelta |