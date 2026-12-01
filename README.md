# Seismic Analytics | Eventos sísmicos significativos (1965–2016)

Proyecto de comunicación de resultados del análisis exploratorio de la Tarea 3 del curso Programación para el análisis de datos. El catálogo Significant Earthquakes 1965–2016 (USGS / Kaggle) contiene 23.412 eventos y 21 variables originales.

La interfaz utiliza Streamlit y Plotly, con tarjetas de indicadores, tres pestañas y gráficos interactivos. El dashboard permite explorar registros por tipo, magnitud y año, además de consultar la comparación estadística y los hallazgos de referencia. El catálogo no constituye una estimación directa del riesgo de una población.

## Hallazgos de referencia de la Tarea 3
- 23.232 registros corresponden a terremotos.
- La magnitud media es 5,883 y la profundidad media es 70,768 km.
- La correlación entre conteos de estaciones es 0,8134 sobre 636 pares completos.
- La prueba t de Welch entre terremotos y explosiones nucleares obtuvo p = 0,118677; no se rechaza la igualdad de medias al nivel 0,05.

## Instalación
1. Verificar que `dataset.csv` esté junto a `app.py` (incluido en este proyecto).
2. Ejecutar `python -m pip install -r requirements.txt`.
3. Ejecutar `python -m streamlit run app.py`.

## Publicación
**Dashboard publicado:** [https://seismic-analytics-emerson.streamlit.app/](https://seismic-analytics-emerson.streamlit.app/)

![Dashboard Seismic Analytics funcionando](dashboard.png)

La captura corresponde a la aplicación publicada antes de los ajustes menores de documentación y etiquetas.

**Estudiante:** Emerson Manuel Basilio Navarro — Grupo 08  
**Curso:** Programación para el análisis de datos (203008069)  
**Universidad:** UNAD  
**Fecha:** diciembre de 2026.
