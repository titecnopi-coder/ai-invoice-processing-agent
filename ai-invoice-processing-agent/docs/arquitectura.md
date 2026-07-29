# Arquitectura de la solución — AI Invoice Processing Agent

## 1. Diagrama de proceso (BPMN) — Flujo actual (AS-IS)

```mermaid
flowchart LR
    A([Inicio: factura recibida por correo]) --> B[Analista descarga el PDF]
    B --> C[Analista lee y transcribe campos a Excel]
    C --> D{Analista valida manualmente:<br/>NIT, total, IVA, duplicados}
    D -->|Cumple| E[Factura pasa a aprobación de pago]
    D -->|No cumple| F[Analista rechaza y notifica al proveedor]
    E --> G([Fin])
    F --> G
```

**Problemas de este flujo:** tiempo alto por factura, dependencia de un analista, riesgo de error humano, no escala con el volumen.

## 2. Diagrama de proceso (BPMN) — Flujo propuesto (TO-BE)

```mermaid
flowchart LR
    A([Inicio: factura PDF disponible]) --> B[Extraer texto del PDF]
    B --> C[Extraer campos estructurados<br/>NIT, N° factura, fecha, subtotal, IVA, total]
    C --> D{Motor de reglas de validación}
    D -->|Cumple todas las reglas| E[Estado: APROBADA]
    D -->|Falla 1+ regla| F[Estado: RECHAZADA<br/>+ motivo del error]
    E --> G[Consolidar resultado]
    F --> G
    G --> H[Generar salida:<br/>Excel / CSV / JSON]
    H --> I([Fin: reporte listo para revisión])
```

**Beneficio clave:** el analista humano deja de ser quien *ejecuta* la validación campo por campo, y pasa a ser quien *revisa por excepción* — solo mira las facturas marcadas como RECHAZADA.

## 3. Arquitectura técnica (pipeline modular)

```mermaid
flowchart TB
    subgraph Entrada
        P[PDFs de facturas]
    end
    subgraph Procesamiento
        E[extractor.py<br/>Extrae texto crudo]
        PR[parser.py<br/>Extrae campos estructurados<br/>regex + LLM opcional]
        V[validator.py<br/>Aplica reglas de negocio]
    end
    subgraph Salida
        O[output_builder.py<br/>Consolida y exporta]
        R[(Excel / CSV / JSON)]
    end
    P --> E --> PR --> V --> O --> R
```

### Componentes

| Módulo | Responsabilidad | Input | Output |
|---|---|---|---|
| `pdf_generator.py` | Generar facturas ficticias para pruebas | — | PDFs |
| `extractor.py` | Extraer texto crudo del PDF | Ruta del PDF | Texto plano |
| `parser.py` | Extraer campos estructurados del texto | Texto plano | `dict` con campos |
| `validator.py` | Aplicar reglas de negocio | `dict` de campos | `dict` con estado + errores |
| `output_builder.py` | Consolidar resultados y exportar | Lista de resultados | Excel / CSV / JSON |
| `main.py` | Orquestar el pipeline completo | Carpeta de PDFs | Reporte final |

### Principio de diseño

Cada módulo tiene **una sola responsabilidad** y se comunica con el siguiente mediante estructuras de datos simples (`dict`/`str`), no mediante estado compartido. Esto permite:
- Reemplazar el parser basado en reglas por un LLM (o combinar ambos) sin tocar el validador.
- Testear cada módulo de forma aislada (ver `tests/`).
- Escalar a un volumen mayor de facturas sin rediseñar el pipeline.

## 4. Manejo de extracción de campos: regex vs LLM

El proyecto soporta dos modos, controlados por una variable de entorno (`USE_LLM_EXTRACTION`):

- **Modo reglas (default, sin costo):** usa expresiones regulares sobre el texto extraído del PDF. Funciona sin ninguna API key.
- **Modo LLM (opcional):** si hay una API key configurada, se usa un modelo de lenguaje como capa adicional de extracción, útil para facturas con formatos menos estructurados que las reglas no cubren.

Esta decisión de diseño demuestra que la solución es **robusta primero, "inteligente" después** — un principio clave en automatización con IA para procesos de negocio: nunca depender 100% de un LLM para una tarea que reglas determinísticas ya resuelven de forma confiable.
