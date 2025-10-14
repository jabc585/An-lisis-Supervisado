import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from modules.data_loader import load_model_results, get_plot_path

class ModelManager:
    """Gestor centralizado de modelos con caching inteligente"""
    
    def __init__(self):
        self.model_explanations = {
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
        
        self.model_files = {
            "Logistic Regression": "logistic_regression",
            "K-Nearest Neighbors": "knn", 
            "Decision Tree": "decision_tree",
            "Random Forest": "random_forest",
            "Gradient Boosting": "gradient_boosting",
            "XGBoost": "xgboost",
            "Naive Bayes": "naive_bayes"
        }

    def show_models(self):
        """Módulo principal de modelos optimizado"""
        st.title("🤖 Modelos Base de Clasificación")
        
        # Layout en pestañas para mejor organización
        tab1, tab2, tab3 = st.tabs(["📊 Comparación", "🧠 Explicaciones", "📈 Visualizaciones"])
        
        with tab1:
            self.show_model_comparison()
        
        with tab2:
            self.show_model_explanations()
        
        with tab3:
            self.show_model_visualizations()

    @st.cache_data(show_spinner="Cargando resultados...", ttl=300)
    def _load_model_results(_self) -> pd.DataFrame:
        """Carga resultados con caching"""
        return load_model_results()

    def show_model_comparison(self):
        """Comparación de modelos optimizada con métricas avanzadas"""
        st.subheader("📊 Comparación de Modelos Base")
        
        model_results = self._load_model_results()
        
        if model_results is not None and not model_results.empty:
            # KPIs principales en columnas
            cols = st.columns(4)
            metrics_config = [
                ('Accuracy', '🎯', 'Precisión general del modelo'),
                ('AUC', '📈', 'Área bajo la curva ROC'),
                ('F1-Score', '⚖️', 'Balance entre precisión y recall'),
                ('Precision', '🎯', 'Exactitud en predicciones positivas')
            ]
            
            for (metric, icon, tooltip), col in zip(metrics_config, cols):
                with col:
                    if metric in model_results.columns:
                        best_model = model_results.loc[model_results[metric].idxmax()]
                        st.metric(
                            f"{icon} Mejor {metric}", 
                            f"{best_model[metric]:.3f}",
                            best_model['Model'],
                            help=tooltip
                        )
            
            # Tabla interactiva con sorting
            st.subheader("📋 Tabla Comparativa Detallada")
            
            # Selección de métricas a mostrar
            available_metrics = [col for col in model_results.columns if col != 'Model']
            selected_metrics = st.multiselect(
                "Seleccionar métricas para mostrar:",
                available_metrics,
                default=available_metrics[:4] if len(available_metrics) >= 4 else available_metrics
            )
            
            display_columns = ['Model'] + selected_metrics
            display_df = model_results[display_columns].copy()
            
            # Formatear números para mejor visualización
            for col in selected_metrics:
                if pd.api.types.is_numeric_dtype(display_df[col]):
                    display_df[col] = display_df[col].map(lambda x: f"{x:.3f}")
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )
            
            # Análisis rápido
            with st.expander("💡 Análisis Rápido"):
                total_models = len(model_results)
                best_overall = model_results.loc[
                    (model_results['Accuracy'] + model_results['AUC']).idxmax()
                ]
                st.write(f"**Total de modelos evaluados:** {total_models}")
                st.write(f"**Modelo más balanceado:** {best_overall['Model']}")
                st.write(f"**Accuracy del mejor modelo:** {best_overall['Accuracy']:.3f}")
                st.write(f"**AUC del mejor modelo:** {best_overall['AUC']:.3f}")
                
        else:
            st.info("📝 Los resultados de los modelos no están disponibles aún")
            st.button("🔄 Reintentar Carga", help="Recargar datos de modelos")

    def show_model_explanations(self):
        """Explicaciones interactivas de modelos"""
        st.subheader("🧠 Explicación de Modelos")
        
        # Selector de modelo con búsqueda
        selected_model = st.selectbox(
            "Selecciona un modelo para ver su explicación:",
            list(self.model_explanations.keys()),
            key="model_selector"
        )
        
        if selected_model:
            exp = self.model_explanations[selected_model]
            
            # Layout en columnas para mejor presentación
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"### {selected_model}")
                st.markdown(f"**📖 Cómo funciona:** {exp['función']}")
                
                st.markdown("**✅ Ventajas:**")
                st.info(exp['ventajas'])
                
                st.markdown("**⚠️ Desventajas:**")
                st.warning(exp['desventajas'])
            
            with col2:
                # Información adicional contextual
                st.markdown("#### 🎯 Casos de Uso")
                use_cases = {
                    "Regresión Logística": "Problemas lineales, interpretabilidad",
                    "K-Vecinos más Cercanos (KNN)": "Datos pequeños, relaciones complejas",
                    "Árbol de Decisión": "Interpretabilidad, relaciones no lineales",
                    "Random Forest": "Precisión, robustez",
                    "Gradient Boosting": "Alta precisión, competencias",
                    "XGBoost": "Rendimiento óptimo, grandes datasets",
                    "Naive Bayes": "Textos, datos categóricos"
                }
                
                if selected_model in use_cases:
                    st.success(use_cases[selected_model])
                
                # Complexity indicator
                complexity = {
                    "Regresión Logística": "Baja",
                    "K-Vecinos más Cercanos (KNN)": "Media", 
                    "Árbol de Decisión": "Baja",
                    "Random Forest": "Media",
                    "Gradient Boosting": "Alta",
                    "XGBoost": "Alta",
                    "Naive Bayes": "Muy Baja"
                }
                
                st.metric("🎚️ Complejidad", complexity.get(selected_model, "N/A"))

    def show_model_visualizations(self):
        """Visualizaciones optimizadas con Plotly"""
        st.subheader("📈 Métricas de Evaluación")
        
        # Navegación por pestañas para diferentes visualizaciones
        viz_tab1, viz_tab2, viz_tab3 = st.tabs(["📊 Curvas ROC", "🎯 Matrices Confusión", "📈 Comparación General"])
        
        with viz_tab1:
            self._show_roc_curves()
        
        with viz_tab2:
            self._show_confusion_matrices()
        
        with viz_tab3:
            self._show_general_comparison()

    def _show_roc_curves(self):
        """Curvas ROC optimizadas"""
        st.markdown("### 📊 Curvas ROC - Comparación de Modelos")
        
        # Comparación general
        try:
            roc_comparison_path = get_plot_path("model_comparison_auc.png")
            if roc_comparison_path:
                st.image(str(roc_comparison_path), caption="Comparación de Curvas ROC entre Modelos")
                
                with st.expander("💡 ¿Qué es la curva ROC?"):
                    st.markdown("""
                    **Curva ROC (Receiver Operating Characteristic):**
                    - **Eje X**: Tasa de Falsos Positivos (1 - Especificidad)
                    - **Eje Y**: Tasa de Verdaderos Positivos (Sensibilidad)
                    - **AUC (Área bajo la curva)**: 
                      - 0.9-1.0: Excelente
                      - 0.8-0.9: Muy bueno  
                      - 0.7-0.8: Bueno
                      - 0.6-0.7: Regular
                      - 0.5-0.6: Pobre
                    """)
            else:
                st.info("🖼️ Gráfica de comparación de ROC no disponible")
        except Exception as e:
            st.error(f"❌ Error cargando gráfica: {str(e)}")
        
        # Selector individual con búsqueda
        st.markdown("---")
        st.subheader("🔍 Curvas ROC Individuales")
        
        selected_roc_model = st.selectbox(
            "Selecciona modelo para ver curva ROC individual:", 
            list(self.model_files.keys()),
            key="roc_individual_selector"
        )
        
        if selected_roc_model:
            try:
                roc_filename = f"roc_{self.model_files[selected_roc_model]}_base.png"
                roc_path = get_plot_path(roc_filename)
                if roc_path:
                    st.image(str(roc_path), caption=f"Curva ROC - {selected_roc_model}")
                    
                    # Métricas adicionales si están disponibles
                    model_results = self._load_model_results()
                    if model_results is not None and selected_roc_model in model_results['Model'].values:
                        model_data = model_results[model_results['Model'] == selected_roc_model].iloc[0]
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("AUC", f"{model_data.get('AUC', 0):.3f}")
                        with col2:
                            st.metric("Accuracy", f"{model_data.get('Accuracy', 0):.3f}")
                        with col3:
                            st.metric("F1-Score", f"{model_data.get('F1-Score', 0):.3f}")
                else:
                    st.info(f"🖼️ Curva ROC para {selected_roc_model} no disponible")
            except Exception as e:
                st.error(f"❌ Error cargando curva ROC: {str(e)}")

    def _show_confusion_matrices(self):
        """Matrices de confusión optimizadas"""
        st.markdown("### 🎯 Matrices de Confusión")
        
        selected_cm_model = st.selectbox(
            "Selecciona modelo para ver matriz de confusión:", 
            list(self.model_files.keys()),
            key="cm_selector"
        )
        
        if selected_cm_model:
            try:
                cm_filename = f"cm_{self.model_files[selected_cm_model]}_base.png"
                cm_path = get_plot_path(cm_filename)
                if cm_path:
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.image(str(cm_path), caption=f"Matriz de Confusión - {selected_cm_model}")
                    
                    with col2:
                        st.markdown("#### 📖 Interpretación")
                        st.markdown("""
                        **Verdaderos Positivos (TP)**: ✅ Correctamente predichos como satisfechos  
                        **Verdaderos Negativos (TN)**: ✅ Correctamente predichos como insatisfechos  
                        **Falsos Positivos (FP)**: ❌ Insatisfechos predichos como satisfechos  
                        **Falsos Negativos (FN)**: ❌ Satisfechos predichos como insatisfechos
                        """)
                        
                        # Métricas derivadas si están disponibles
                        model_results = self._load_model_results()
                        if model_results is not None and selected_cm_model in model_results['Model'].values:
                            model_data = model_results[model_results['Model'] == selected_cm_model].iloc[0]
                            st.metric("Precisión", f"{model_data.get('Precision', 0):.3f}")
                            st.metric("Recall", f"{model_data.get('Recall', 0):.3f}")
                            
                else:
                    st.info(f"🖼️ Matriz de confusión para {selected_cm_model} no disponible")
            except Exception as e:
                st.error(f"❌ Error cargando matriz: {str(e)}")

    def _show_general_comparison(self):
        """Comparación general optimizada"""
        st.markdown("### 📈 Análisis Comparativo General")
        
        # Importancia de características
        try:
            feature_importance_path = get_plot_path("feature_importances_base.png")
            if feature_importance_path:
                st.image(str(feature_importance_path), 
                        caption="Importancia de Características - Modelos Base")
                
                with st.expander("📊 Interpretación de Importancia"):
                    st.markdown("""
                    **¿Qué nos dice este gráfico?**
                    - Características con mayor importancia influyen más en las predicciones
                    - Ayuda a identificar factores críticos para la satisfacción
                    - Permite priorizar mejoras en servicios específicos
                    
                    **Aplicación práctica:**
                    - Enfocar recursos en áreas de alto impacto
                    - Optimizar características más relevantes
                    - Reducir complejidad eliminando features poco importantes
                    """)
            else:
                st.info("🖼️ Gráfica de importancia no disponible")
        except Exception as e:
            st.error(f"❌ Error cargando gráfica: {str(e)}")
        
        # Resumen ejecutivo
        st.markdown("---")
        st.subheader("🎯 Conclusión y Recomendaciones")
        
        model_results = self._load_model_results()
        if model_results is not None and not model_results.empty:
            best_overall = model_results.loc[
                (model_results['Accuracy'] * 0.3 + 
                 model_results['AUC'] * 0.4 + 
                 model_results['F1-Score'] * 0.3).idxmax()
            ]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.success("**🏆 Modelo Recomendado**")
                st.markdown(f"**{best_overall['Model']}**")
                st.write(f"• Accuracy: {best_overall['Accuracy']:.3f}")
                st.write(f"• AUC: {best_overall['AUC']:.3f}")
                st.write(f"• F1-Score: {best_overall['F1-Score']:.3f}")
            
            with col2:
                st.info("**📋 Criterios de Selección**")
                st.write("• Balance entre métricas clave")
                st.write("• Robustez y generalización")
                st.write("• Interpretabilidad vs precisión")
        
        st.markdown("""
        ### 💡 Recomendaciones Estratégicas
        
        1. **Para interpretabilidad**: Regresión Logística o Árbol de Decisión
        2. **Para máxima precisión**: XGBoost o Gradient Boosting  
        3. **Para velocidad**: Naive Bayes o Regresión Logística
        4. **Para equilibrio**: Random Forest
        
        **Siguientes pasos**: Considerar ensemble methods o fine-tuning de hiperparámetros.
        """)

# Instancia global para reutilización
model_manager = ModelManager()

# Función de interfaz compatible
def show_models():
    """Función principal para mostrar modelos"""
    model_manager.show_models()