import streamlit as st
import pandas as pd
from pathlib import Path
from modules.data_loader import load_model_results, get_plot_path

def show_models():
    """
    Módulo de modelos de machine learning
    """
    st.title("🤖 Modelos Base de Clasificación")
    
    # Descripción general
    show_model_description()
    
    # Cargar y mostrar resultados
    model_results = load_model_results()
    show_model_comparison(model_results)
    
    # Explicaciones y visualizaciones
    show_model_explanations()
    show_model_visualizations()

def show_model_description():
    """Descripción de los modelos"""
    st.markdown("""
    ### 🎯 ¿Cómo funcionan los modelos base?
    
    Los modelos base son algoritmos fundamentales de machine learning que nos permiten predecir 
    la satisfacción de los pasajeros basándose en sus características y experiencias de vuelo.
    
    **Objetivo**: Predecir si un pasajero estará **satisfecho** o **insatisfecho** con el servicio.
    """)

def show_model_comparison(model_results: pd.DataFrame):
    """Comparación de modelos"""
    st.subheader("📊 Comparación de Modelos Base")
    
    if model_results is not None and not model_results.empty:
        # Métricas principales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            best_acc = model_results.loc[model_results['Accuracy'].idxmax()]
            st.metric("Mejor Accuracy", f"{best_acc['Accuracy']:.3f}", best_acc['Model'])
        
        with col2:
            best_auc = model_results.loc[model_results['AUC'].idxmax()]
            st.metric("Mejor AUC", f"{best_auc['AUC']:.3f}", best_auc['Model'])
        
        with col3:
            best_f1 = model_results.loc[model_results['F1-Score'].idxmax()]
            st.metric("Mejor F1-Score", f"{best_f1['F1-Score']:.3f}", best_f1['Model'])
        
        # Tabla de resultados
        st.dataframe(
            model_results.style.highlight_max(axis=0, color='#90EE90'),
            use_container_width=True
        )
    else:
        st.info("📝 Los resultados de los modelos no están disponibles aún")

def show_model_explanations():
    """Explicaciones de modelos individuales"""
    st.subheader("🧠 Explicación de los Modelos")
    
    model_explanations = {
        "Regresión Logística": {
            "función": "Modelo lineal que estima probabilidades usando una función sigmoide",
            "ventajas": "Rápido, interpretable, buen baseline",
            "desventajas": "Asume relación lineal entre características"
        },
        "K-Vecinos más Cercanos (KNN)": {
            "función": "Clasifica basándose en los k ejemplos más similares del entrenamiento",
            "ventajas": "Simple, no paramétrico, fácil de entender",
            "desventajas": "Computacionalmente costoso en inference"
        },
        "Árbol de Decisión": {
            "función": "Divide los datos mediante reglas if-else anidadas",
            "ventajas": "Muy interpretable, maneja relaciones no lineales",
            "desventajas": "Propenso a overfitting"
        },
        "Random Forest": {
            "función": "Conjunto de múltiples árboles de decisión (promedio)",
            "ventajas": "Reduce overfitting, robusto, buena precisión",
            "desventajas": "Menos interpretable que un solo árbol"
        },
        "Gradient Boosting": {
            "función": "Entrena árboles secuencialmente, cada uno corrige errores del anterior",
            "ventajas": "Alta precisión, maneja bien relaciones complejas",
            "desventajas": "Más propenso a overfitting, requiere tuning"
        },
        "XGBoost": {
            "función": "Implementación optimizada de gradient boosting",
            "ventajas": "Muy rápido y preciso, regularización incorporada",
            "desventajas": "Complejo de tuning, más parámetros"
        },
        "Naive Bayes": {
            "función": "Basado en el teorema de Bayes, asume independencia entre features",
            "ventajas": "Muy rápido, funciona bien con poco data",
            "desventajas": "Supuesto de independencia poco realista"
        }
    }
    
    selected_model = st.selectbox(
        "Selecciona un modelo para ver su explicación:",
        list(model_explanations.keys())
    )
    
    if selected_model:
        exp = model_explanations[selected_model]
        st.markdown(f"### {selected_model}")
        st.markdown(f"**Cómo funciona**: {exp['función']}")
        st.markdown(f"**✅ Ventajas**: {exp['ventajas']}")
        st.markdown(f"**⚠️ Desventajas**: {exp['desventajas']}")

def show_model_visualizations():
    """Visualizaciones de modelos"""
    st.subheader("📈 Métricas de Evaluación")
    
    plot_type = st.radio(
    "Selecciona el tipo de gráfica:",
    ["Curvas ROC", "Matrices de Confusión", "Comparación General", "Radar y Violín"],
    horizontal=True)
    
    model_files = {
        "Logistic Regression": "logistic_regression",
        "K-Nearest Neighbors": "knn", 
        "Decision Tree": "decision_tree",
        "Random Forest": "random_forest",
        "Gradient Boosting": "gradient_boosting",
        "XGBoost": "xgboost",
        "Naive Bayes": "naive_bayes"
    }
    
    if plot_type == "Curvas ROC":
        show_roc_curves(model_files)
    elif plot_type == "Matrices de Confusión":
        show_confusion_matrices(model_files)
    elif plot_type == "Radar y Violín":
        show_radar_and_violin_charts()    
    else:
        show_general_comparison()

def show_roc_curves(model_files: dict):
    """Muestra curvas ROC"""
    st.markdown("### 📊 Curvas ROC - Comparación de Modelos")
    
    # Curva de comparación general
    try:
        roc_comparison_path = get_plot_path("model_comparison_auc.png")
        if roc_comparison_path:
            st.image(str(roc_comparison_path), caption="Comparación de Curvas ROC entre Modelos")
            with st.expander("💡 ¿Qué es la curva ROC?"):
                st.markdown("""
                La **Curva ROC** (Receiver Operating Characteristic) muestra el rendimiento 
                del modelo en todos los umbrales de clasificación:
                - **Eje X**: Tasa de Falsos Positivos
                - **Eje Y**: Tasa de Verdaderos Positivos
                - **Área bajo la curva (AUC)**: Cuanto más cerca de 1, mejor el modelo
                """)
        else:
            st.info("🖼️ Gráfica de comparación de ROC no disponible")
    except Exception as e:
        st.error(f"❌ Error cargando gráfica de comparación: {str(e)}")
    
    # Selector para curvas ROC individuales
    selected_roc_model = st.selectbox(
        "Ver curva ROC individual:", 
        list(model_files.keys()),
        key="roc_selector"
    )
    
    if selected_roc_model:
        try:
            roc_filename = f"roc_{model_files[selected_roc_model]}_base.png"
            roc_path = get_plot_path(roc_filename)
            if roc_path:
                st.image(str(roc_path), caption=f"Curva ROC - {selected_roc_model}")
            else:
                st.info(f"🖼️ Curva ROC para {selected_roc_model} no disponible")
        except Exception as e:
            st.error(f"❌ Error cargando curva ROC: {str(e)}")

def show_confusion_matrices(model_files: dict):
    """Muestra matrices de confusión"""
    st.markdown("### 🎯 Matrices de Confusión")
    
    selected_cm_model = st.selectbox(
        "Selecciona modelo para ver matriz de confusión:", 
        list(model_files.keys()),
        key="cm_selector"
    )
    
    if selected_cm_model:
        try:
            cm_filename = f"cm_{model_files[selected_cm_model]}_base.png"
            cm_path = get_plot_path(cm_filename)
            if cm_path:
                st.image(str(cm_path), caption=f"Matriz de Confusión - {selected_cm_model}")
                
                with st.expander("🔍 ¿Cómo interpretar esta matriz?"):
                    st.markdown("""
                    **Matriz de Confusión**:
                    - **Verdaderos Positivos (TP)**: Pasajeros satisfechos correctamente predichos
                    - **Verdaderos Negativos (TN)**: Pasajeros insatisfechos correctamente predichos  
                    - **Falsos Positivos (FP)**: Insatisfechos predichos como satisfechos (Error Tipo I)
                    - **Falsos Negativos (FN)**: Satisfechos predichos como insatisfechos (Error Tipo II)
                    
                    **Objetivo**: Maximizar TP y TN, minimizar FP y FN
                    """)
            else:
                st.info(f"🖼️ Matriz de confusión para {selected_cm_model} no disponible")
        except Exception as e:
            st.error(f"❌ Error cargando matriz de confusión: {str(e)}")

def show_general_comparison():
    """Muestra comparación general"""
    st.markdown("### 📈 Métricas de Comparación General")
    
    try:
        feature_importance_path = get_plot_path("feature_importances_base.png")
        if feature_importance_path:
            st.image(str(feature_importance_path), caption="Importancia de Características - Modelos Base")
            
            with st.expander("📊 ¿Qué significa la importancia de características?"):
                st.markdown("""
                Muestra qué variables tienen más influencia en las predicciones del modelo.
                
                **Interpretación**:
                - Características con mayor importancia afectan más la satisfacción
                - Ayuda a entender qué factores son más relevantes para los pasajeros
                - Permite enfocar mejoras en áreas críticas
                """)
        else:
            st.info("🖼️ Gráfica de importancia de características no disponible")
    except Exception as e:
        st.error(f"❌ Error cargando gráfica de importancia: {str(e)}")
    
    # Conclusión final
    st.markdown("---")
    st.markdown("""
    ### 🎯 Conclusión
    
    Los modelos base nos proporcionan una **línea base de performance** para comparar con modelos más avanzados.
    Cada algoritmo tiene sus fortalezas y debilidades, y la elección del mejor modelo depende del contexto 
    específico y las métricas que más nos importen.
    
    **Recomendación**: Empezar con modelos simples e ir incrementando complejidad según necesidad.
    """)

def show_radar_and_violin_charts():
    """Muestra gráficos de radar y violín comparando modelos base."""
    st.markdown("### 🕸️ Radar y 🎻 Violín - Comparación de Modelos")

    # Import required libraries
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np

    try:
        # Cargar métricas desde el mismo origen que load_model_results()
        from modules.data_loader import load_model_results
        df = load_model_results()

        if df is None or df.empty:
            st.warning("⚠️ No se encontraron resultados de modelos.")
            return

        # Validar columnas esperadas
        expected_cols = {'Model', 'Accuracy', 'Precision', 'Recall', 'F1-Score'}
        if not expected_cols.issubset(df.columns):
            st.error(f"❌ El DataFrame no tiene las columnas esperadas: {expected_cols}")
            return

        # Normalizar métricas (por si vienen como enteros)
        metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
        df[metrics] = df[metrics].astype(float)

        # ---- GRÁFICO DE VIOLÍN ----
        st.subheader("🎻 Distribución de Métricas (Gráfico de Violín)")
        df_melted = df.melt(id_vars='Model', var_name='Metric', value_name='Value')

        fig, ax = plt.subplots(figsize=(8, 4))
        sns.violinplot(
            data=df_melted, x='Metric', y='Value', hue='Model',
            split=True, inner='quartile', ax=ax
        )
        ax.set_title('Comparación de Métricas entre Modelos')
        ax.set_ylim(0, 1)
        st.pyplot(fig)

        # ---- GRÁFICOS DE RADAR ----
        st.subheader("🕸️ Gráficos de Radar por Modelo")

        for model_name in df['Model']:
            model_data = df.loc[df['Model'] == model_name, metrics].values.flatten().tolist()
            values = model_data + model_data[:1]
            angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
            angles += angles[:1]

            fig, ax = plt.subplots(figsize=(5, 5), subplot_kw=dict(polar=True))
            ax.plot(angles, values, linewidth=2, linestyle='solid', label=model_name)
            ax.fill(angles, values, alpha=0.25)
            ax.set_thetagrids(np.degrees(angles[:-1]), metrics)
            ax.set_ylim(0, 1)
            ax.set_title(model_name, y=1.1)
            ax.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1))
            st.pyplot(fig)

    except Exception as e:
        st.error(f"❌ Error generando gráficos: {str(e)}")