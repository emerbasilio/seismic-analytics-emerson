from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy.stats import ttest_ind

st.set_page_config(page_title='Seismic Analytics | UNAD', page_icon='🌐', layout='wide')
COLORS=['#39dac5','#69a9ff','#f6b96b','#bda6ff']
TYPES={'Earthquake':'Terremoto','Nuclear Explosion':'Explosión nuclear','Explosion':'Explosión','Rock Burst':'Estallido de roca'}
st.markdown('''<style>
.stApp {background:#091323;color:#eaf2ff;}
[data-testid="stSidebar"] {background:#101e33;color:#eaf2ff;}
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] h2 {color:#dbe8fa;}
[data-testid="stHeader"] {background:transparent;}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label {color:#eaf2ff;}
[data-testid="stMetric"] {background:#14233a;border:1px solid #29435e;border-top:3px solid #39dac5;border-radius:14px;padding:15px;}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {color:#eaf2ff;}
[data-testid="stCaptionContainer"] p {color:#a9bed6;}
.block-container {padding-top:2.2rem;max-width:1450px;}
.hero {background:linear-gradient(110deg,#142d49,#10273b 60%,#124340);border:1px solid #31576b;border-radius:20px;padding:27px 32px;margin-bottom:18px;}
.hero .eyebrow {font-size:12px;letter-spacing:3px;color:#6ce6d4;font-weight:700;}
.hero h1 {font-size:clamp(30px,4vw,54px);margin:6px 0;color:#f1f7ff;line-height:1.1;}
.hero .sub {color:#b7ccde;font-size:15px;margin-top:12px;}
.section-note {color:#a9bed6;font-size:13px;}
</style>''',unsafe_allow_html=True)

@st.cache_data
def load():
    d=pd.read_csv(Path(__file__).with_name('dataset.csv'))
    for c in ['Magnitude','Depth','Year','Depth Seismic Stations','Magnitude Seismic Stations']:
        d[c]=pd.to_numeric(d[c],errors='coerce')
    d['Tipo']=d.Type.map(TYPES).fillna(d.Type)
    return d

def fmt(v, decimals=2):
    if pd.isna(v): return '—'
    return f'{v:,.{decimals}f}'.replace(',','_').replace('.',',').replace('_','.')

chart_index=0
def show(fig):
    global chart_index
    chart_index+=1
    fig.update_layout(template='plotly_dark',paper_bgcolor='#14233a',plot_bgcolor='#14233a',font=dict(color='#deebfc',size=13),height=350,margin=dict(l=24,r=24,t=24,b=24),legend=dict(orientation='h',y=-.22))
    fig.update_xaxes(gridcolor='#29405a',zerolinecolor='#29405a')
    fig.update_yaxes(gridcolor='#29405a',zerolinecolor='#29405a')
    st.plotly_chart(fig,use_container_width=True,config={'displaylogo':False},key=f'chart_{chart_index}')

def trend(d):
    return d[d.Type.eq('Earthquake')].groupby('Year').size().rename('Registros').reset_index()

def trend_chart(d):
    t=trend(d)
    if t.empty: st.info('No hay terremotos en esta selección.'); return
    fig=px.area(t,x='Year',y='Registros',labels={'Year':'Año'},color_discrete_sequence=COLORS)
    fig.update_traces(line=dict(width=3),fillcolor='rgba(57,218,197,0.18)')
    show(fig)

def station_chart(d):
    p=d[['Depth Seismic Stations','Magnitude Seismic Stations']].dropna()
    if p.empty: st.info('No hay pares completos de estaciones.'); return
    fig=px.scatter(p,x='Depth Seismic Stations',y='Magnitude Seismic Stations',labels={'Depth Seismic Stations':'Estaciones para profundidad','Magnitude Seismic Stations':'Estaciones para magnitud'},color_discrete_sequence=COLORS,opacity=.65)
    show(fig)
    st.caption(f'Pares completos: {fmt(len(p),0)}.')

try:
    df=load()
except (OSError,ValueError,KeyError) as e:
    st.error(f'No se pudo cargar el catálogo: {e}'); st.stop()
with st.sidebar:
    st.markdown('## SEISMIC / LAB')
    st.caption('Explorador del catálogo mundial')
    st.divider()
    st.header('Filtros')
    opts=sorted(df.Tipo.dropna().unique())
    kinds=st.multiselect('Tipo de evento',opts,default=opts)
    mag=st.slider('Magnitud',float(df.Magnitude.min()),float(df.Magnitude.max()),(float(df.Magnitude.min()),float(df.Magnitude.max())),step=.1)
    years=st.slider('Periodo',int(df.Year.min()),int(df.Year.max()),(int(df.Year.min()),int(df.Year.max())))
    st.caption('Los filtros afectan los indicadores, la tabla y los gráficos exploratorios. Los hallazgos y la prueba estadística mantienen la base completa.')
    st.divider()
    st.caption('Emerson Manuel Basilio Navarro · Grupo 08 · UNAD')
f=df[df.Tipo.isin(kinds)&df.Magnitude.between(*mag)&df.Year.between(*years)].copy()
st.markdown('''<div class="hero"><div class="eyebrow">OBSERVATORIO DE DATOS / 01</div><h1>Seismic Analytics</h1><div class="sub">Eventos sísmicos significativos · Catálogo mundial 1965–2016<br>Emerson Manuel Basilio Navarro · Grupo 08 · UNAD</div></div>''',unsafe_allow_html=True)
st.header('Exploración de datos')
a,b,c,d=st.columns(4)
a.metric('Eventos registrados',fmt(len(f),0)); b.metric('Magnitud media',fmt(f.Magnitude.mean())); c.metric('Desviación de magnitud',fmt(f.Magnitude.std(),3)); d.metric('Profundidad media',fmt(f.Depth.mean())+' km' if not f.empty else '—')
st.caption(f'Selección: {fmt(len(f),0)} de {fmt(len(df),0)} eventos · {years[0]}–{years[1]}')
explore, stats, findings=st.tabs(['01 / Visualizaciones','02 / Validación estadística','03 / Hallazgos'])
with explore:
    st.subheader('Visualizaciones interactivas')
    if f.empty: st.warning('No hay datos para estos filtros. Amplía la selección.')
    else:
        a,b=st.columns(2)
        with a:
            st.markdown('### Terremotos registrados por año'); trend_chart(f)
        with b:
            st.markdown('### Registros por tipo de evento')
            count=f.Tipo.value_counts().rename_axis('Tipo').reset_index(name='Registros')
            show(px.bar(count.sort_values('Registros'),x='Registros',y='Tipo',orientation='h',text='Registros',color_discrete_sequence=COLORS))
        a,b=st.columns(2)
        with a:
            st.markdown('### Distribución de magnitudes')
            show(px.box(f,x='Magnitude',labels={'Magnitude':'Magnitud'},color_discrete_sequence=COLORS))
        with b:
            st.markdown('### Distribución de profundidad')
            fig=px.histogram(f,x='Depth',nbins=40,labels={'Depth':'Profundidad (km)'},color_discrete_sequence=['#69a9ff'])
            fig.update_yaxes(title_text='Registros')
            show(fig)
        st.markdown('### Relación entre conteos de estaciones'); station_chart(f)
    st.subheader('Tabla de registros')
    st.dataframe(f[['ID','Year','Tipo','Magnitude','Depth','Latitude','Longitude']],hide_index=True,use_container_width=True)
    st.download_button('Descargar selección CSV',f.to_csv(index=False).encode('utf-8'),'eventos_filtrados.csv','text/csv')
with stats:
    st.header('Validación estadística')
    st.caption('Prueba de referencia de la Tarea 3 · Catálogo completo')
    x=df.loc[df.Type.eq('Earthquake'),'Magnitude'].dropna(); y=df.loc[df.Type.eq('Nuclear Explosion'),'Magnitude'].dropna()
    r=ttest_ind(x,y,equal_var=False)
    a,b,c=st.columns(3); a.metric('Media terremotos',fmt(x.mean(),4)); b.metric('Media explosiones nucleares',fmt(y.mean(),4)); c.metric('Valor p de Welch',fmt(r.pvalue,6))
    st.write(f'Prueba t de Welch: t = {r.statistic:.4f}; p = {r.pvalue:.6f}; nivel de significancia = 0,05. Terremotos: {len(x):,}; explosiones nucleares: {len(y):,}.')
    st.info('No se encontró evidencia suficiente para afirmar que las magnitudes medias de los dos grupos sean diferentes. Esto no demuestra que sean iguales ni que ambos fenómenos tengan las mismas consecuencias.')
    st.caption('Los grupos tienen tamaños muy diferentes y corresponden a fenómenos distintos.')
    show(px.box(df[df.Type.isin(['Earthquake','Nuclear Explosion'])],x='Tipo',y='Magnitude',color='Tipo',labels={'Magnitude':'Magnitud'},color_discrete_sequence=COLORS))
with findings:
    st.header('Hallazgos del análisis')
    st.caption('Resultados de referencia de la Tarea 3 · Catálogo completo, sin filtros')
    st.markdown('''**¿Qué analicé?** El catálogo de eventos significativos reúne 23.412 registros entre 1965 y 2016, con información sobre el tipo de evento, el momento en que ocurrió, la magnitud y la profundidad. El análisis describe los eventos incluidos en esta fuente, no la totalidad de la actividad sísmica del planeta.

**¿Qué encontré?** La gran mayoría de los registros corresponde a terremotos. La magnitud media es aproximadamente 5,88, mientras que las profundidades varían ampliamente. En los 636 registros que disponen de ambos conteos de estaciones (aproximadamente el 2,7 % del catálogo), los eventos medidos con más estaciones para estimar la profundidad suelen tener más estaciones para estimar la magnitud.

**¿Qué significa?** La relación entre los conteos no prueba que una medición cause la otra. Los cambios en la frecuencia anual pueden reflejar diferencias de cobertura instrumental o criterios de registro. Tampoco es posible deducir el riesgo para una comunidad únicamente con las magnitudes y profundidades de este catálogo.

**¿Qué se recomendaría?** Revisar la información faltante según el año y la fuente, verificar las profundidades negativas con la documentación original y conservar los valores extremos hasta confirmar su validez. Para decisiones de gestión del riesgo conviene complementar este análisis con información sobre exposición y vulnerabilidad de las poblaciones.''')
    a,b=st.columns(2)
    with a:
        st.markdown('### Terremotos registrados por año'); trend_chart(df)
    with b:
        st.markdown('### Estaciones utilizadas en las mediciones'); station_chart(df)
st.divider()
st.caption('Fuente: USGS / Kaggle — Significant Earthquakes 1965–2016 · Programación para el análisis de datos · UNAD')
st.markdown('[Consultar dataset original](https://www.kaggle.com/datasets/usgs/earthquake-database)')
