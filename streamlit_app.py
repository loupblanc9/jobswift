import streamlit as st
import requests
import json
import os
from typing import Dict, List, Any, Tuple
import io

# Configuration de la page
st.set_page_config(
    page_title="JobSwift - Le job fait pour vous",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialisation des variables de session
if 'page' not in st.session_state:
    st.session_state.page = 'landing'
if 'questionnaire_responses' not in st.session_state:
    st.session_state.questionnaire_responses = {}
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'cv_analysis' not in st.session_state:
    st.session_state.cv_analysis = None
if 'uploaded_cv' not in st.session_state:
    st.session_state.uploaded_cv = None

# Configuration de l'API FastAPI
# Utilise la variable d'environnement si disponible, sinon localhost par défaut
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# ============================================
# DÉFINITION DES QUESTIONS DU QUESTIONNAIRE
# ============================================

QUESTIONS = [
    {
        'id': 'domaines_interet',
        'question': 'Quel(s) domaine(s) vous intéressent ?',
        'type': 'checkbox',
        'options': [
            'Technologie / IT',
            'Marketing / Communication',
            'Finance / Comptabilité',
            'Ressources Humaines',
            'Vente / Commerce',
            'Santé / Médical',
            'Éducation / Formation',
            'Ingénierie',
            'Design / Créatif',
            'Juridique',
            'Autre'
        ]
    },
    {
        'id': 'annees_etudes',
        'question': 'Quelles sont vos années d\'études ?',
        'type': 'number',
        'min': 0,
        'max': 20,
        'help': 'Nombre total d\'années d\'études (secondaire + supérieur)'
    },
    {
        'id': 'etudes_superieures',
        'question': 'Avez-vous fait des études supérieures ? Si oui, dans quel domaine ?',
        'type': 'text',
        'placeholder': 'Ex: Master en Informatique, Licence en Marketing, etc. (laissez vide si non applicable)'
    },
    {
        'id': 'domaine_exercice',
        'question': 'Dans quel domaine aimeriez-vous exercer ?',
        'type': 'selectbox',
        'options': [
            'Technologie / IT',
            'Marketing / Communication',
            'Finance / Comptabilité',
            'Ressources Humaines',
            'Vente / Commerce',
            'Santé / Médical',
            'Éducation / Formation',
            'Ingénierie',
            'Design / Créatif',
            'Juridique',
            'Consulting',
            'Autre'
        ]
    },
    {
        'id': 'situation_actuelle',
        'question': 'Quelle est votre situation actuelle ?',
        'type': 'selectbox',
        'options': [
            'Étudiant(e)',
            'En recherche d\'emploi',
            'En poste',
            'En reconversion professionnelle',
            'Freelance / Indépendant(e)',
            'Autre'
        ]
    },
    {
        'id': 'situation_souhaitee',
        'question': 'Quelle situation souhaitez-vous plus tard ?',
        'type': 'selectbox',
        'options': [
            'CDI',
            'CDD',
            'Stage',
            'Alternance',
            'Freelance / Indépendant(e)',
            'Création d\'entreprise',
            'Autre'
        ]
    },
    {
        'id': 'objectifs_salaire',
        'question': 'Quels sont vos objectifs de salaire ?',
        'type': 'selectbox',
        'options': [
            'Moins de 25 000€/an',
            '25 000€ - 35 000€/an',
            '35 000€ - 45 000€/an',
            '45 000€ - 60 000€/an',
            '60 000€ - 80 000€/an',
            'Plus de 80 000€/an',
            'Non spécifié'
        ]
    },
    {
        'id': 'competences_auto_eval',
        'question': 'Auto-évaluation de vos compétences principales',
        'type': 'text',
        'placeholder': 'Ex: Python (avancé), Communication (intermédiaire), Gestion de projet (débutant), etc.',
        'help': 'Listez vos compétences principales avec leur niveau (débutant, intermédiaire, avancé, expert)'
    },
    {
        'id': 'experiences_pro',
        'question': 'Décrivez vos expériences professionnelles',
        'type': 'textarea',
        'placeholder': 'Décrivez vos expériences professionnelles, stages, projets, etc. Soyez aussi détaillé que possible.',
        'help': 'Vous pouvez inclure vos stages, jobs étudiants, projets personnels, etc.'
    },
    {
        'id': 'objectifs_contraintes',
        'question': 'Vos objectifs et contraintes professionnelles',
        'type': 'textarea',
        'placeholder': 'Ex: Recherche d\'un poste en télétravail, souhait de progresser rapidement, contraintes géographiques, etc.',
        'help': 'Décrivez vos objectifs de carrière et vos contraintes (géographiques, horaires, etc.)'
    }
]

# ============================================
# FONCTIONS UTILITAIRES
# ============================================

def validate_questionnaire() -> Tuple[bool, str]:
    """Valide que toutes les questions ont été répondues."""
    for q in QUESTIONS:
        if q['id'] not in st.session_state.questionnaire_responses:
            return False, f"La question '{q['question']}' n'a pas été répondue."
        
        response = st.session_state.questionnaire_responses[q['id']]
        
        # Vérifier que la réponse n'est pas vide
        if isinstance(response, str) and response.strip() == '':
            return False, f"La question '{q['question']}' nécessite une réponse."
        if isinstance(response, list) and len(response) == 0:
            return False, f"La question '{q['question']}' nécessite au moins une réponse."
    
    return True, ""

def extract_competences_from_questionnaire() -> List[str]:
    """Extrait les compétences mentionnées dans le questionnaire."""
    competences = []
    
    # Compétences auto-évaluées
    if 'competences_auto_eval' in st.session_state.questionnaire_responses:
        comp_text = st.session_state.questionnaire_responses['competences_auto_eval']
        # Extraction basique (peut être améliorée)
        competences.append(comp_text)
    
    # Domaines d'intérêt
    if 'domaines_interet' in st.session_state.questionnaire_responses:
        competences.extend(st.session_state.questionnaire_responses['domaines_interet'])
    
    # Expériences professionnelles (peuvent contenir des compétences)
    if 'experiences_pro' in st.session_state.questionnaire_responses:
        competences.append(st.session_state.questionnaire_responses['experiences_pro'])
    
    return competences

def calculate_compatibility_score(cv_competences: List[str], pj_competences: List[str]) -> float:
    """Calcule un score de compatibilité entre le CV et le Profil Job."""
    if not cv_competences or not pj_competences:
        return 0.0
    
    # Normalisation simple : conversion en minuscules pour comparaison
    cv_lower = [c.lower() for c in cv_competences]
    pj_lower = [c.lower() for c in pj_competences]
    
    # Calcul du nombre de compétences communes
    common = set(cv_lower) & set(pj_lower)
    
    # Score basé sur le ratio de compétences communes
    total_unique = len(set(cv_lower + pj_lower))
    if total_unique == 0:
        return 0.0
    
    score = (len(common) / total_unique) * 100
    
    return min(score, 100.0)

# ============================================
# PAGES DE L'APPLICATION
# ============================================

def landing_page():
    """Page d'accueil de JobSwift."""
    st.title("🚀 JobSwift – Le job fait pour vous")
    
    st.markdown("---")
    
    st.markdown("""
    ### Bienvenue sur JobSwift !
    
    Ici, nous vous aidons à trouver le meilleur emploi pour vous, en combinant vos expériences, 
    vos compétences et vos préférences professionnelles.
    
    Répondez à notre questionnaire rapide pour créer votre **Profil Job**, puis téléversez votre CV. 
    JobSwift analysera vos réponses et votre CV pour vous proposer un matching personnalisé, 
    vous montrer vos compétences clés et vous donner des conseils pour progresser.
    
    Le processus est simple, rapide et **100 % en français** : notre objectif est de vous guider 
    vers le job qui vous correspond vraiment.
    """)
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎯 Commencer le questionnaire", type="primary", use_container_width=True):
            st.session_state.page = 'questionnaire'
            st.session_state.current_question = 0
            st.rerun()

def render_question(question: Dict[str, Any]) -> Any:
    """Affiche une question selon son type et retourne la réponse."""
    q_id = question['id']
    q_text = question['question']
    q_type = question['type']
    
    st.subheader(q_text)
    
    if 'help' in question:
        st.caption(question['help'])
    
    response = None
    
    if q_type == 'text':
        placeholder = question.get('placeholder', '')
        default_value = st.session_state.questionnaire_responses.get(q_id, '')
        response = st.text_input(
            "Votre réponse",
            value=default_value,
            placeholder=placeholder,
            key=f"input_{q_id}"
        )
    
    elif q_type == 'textarea':
        placeholder = question.get('placeholder', '')
        default_value = st.session_state.questionnaire_responses.get(q_id, '')
        response = st.text_area(
            "Votre réponse",
            value=default_value,
            placeholder=placeholder,
            height=200,
            key=f"textarea_{q_id}"
        )
    
    elif q_type == 'selectbox':
        default_index = 0
        if q_id in st.session_state.questionnaire_responses:
            try:
                default_index = question['options'].index(st.session_state.questionnaire_responses[q_id])
            except ValueError:
                default_index = 0
        
        response = st.selectbox(
            "Sélectionnez une option",
            question['options'],
            index=default_index,
            key=f"select_{q_id}"
        )
    
    elif q_type == 'checkbox':
        default_values = st.session_state.questionnaire_responses.get(q_id, [])
        response = st.multiselect(
            "Sélectionnez une ou plusieurs options",
            question['options'],
            default=default_values,
            key=f"checkbox_{q_id}"
        )
    
    elif q_type == 'number':
        default_value = st.session_state.questionnaire_responses.get(q_id, question.get('min', 0))
        response = st.number_input(
            "Votre réponse",
            min_value=question.get('min', 0),
            max_value=question.get('max', 100),
            value=int(default_value) if default_value else question.get('min', 0),
            key=f"number_{q_id}"
        )
    
    return response

def questionnaire():
    """Page du questionnaire."""
    st.title("📋 Questionnaire Profil Job")
    
    total_questions = len(QUESTIONS)
    current_q = st.session_state.current_question
    
    # Barre de progression
    progress = (current_q + 1) / total_questions
    st.progress(progress)
    st.caption(f"Question {current_q + 1} / {total_questions}")
    
    st.markdown("---")
    
    # Affichage de la question actuelle
    if current_q < total_questions:
        question = QUESTIONS[current_q]
        response = render_question(question)
        
        # Sauvegarder la réponse
        if response is not None:
            st.session_state.questionnaire_responses[question['id']] = response
    
    st.markdown("---")
    
    # Navigation
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("◀️ Précédent", disabled=(current_q == 0)):
            st.session_state.current_question = max(0, current_q - 1)
            st.rerun()
    
    with col2:
        if st.button("🏠 Accueil"):
            st.session_state.page = 'landing'
            st.rerun()
    
    with col3:
        if current_q < total_questions - 1:
            if st.button("Suivant ▶️", type="primary"):
                # Vérifier que la question actuelle est répondue
                current_question = QUESTIONS[current_q]
                if current_question['id'] in st.session_state.questionnaire_responses:
                    response = st.session_state.questionnaire_responses[current_question['id']]
                    if (isinstance(response, str) and response.strip()) or \
                       (isinstance(response, list) and len(response) > 0) or \
                       (isinstance(response, (int, float))):
                        st.session_state.current_question = current_q + 1
                        st.rerun()
                    else:
                        st.warning("⚠️ Veuillez répondre à cette question avant de continuer.")
                else:
                    st.warning("⚠️ Veuillez répondre à cette question avant de continuer.")
        else:
            if st.button("✅ Terminer le questionnaire", type="primary"):
                # Validation finale
                is_valid, error_msg = validate_questionnaire()
                if is_valid:
                    st.session_state.page = 'upload_cv'
                    st.rerun()
                else:
                    st.error(f"❌ {error_msg}")

def upload_cv():
    """Page d'upload du CV."""
    st.title("📄 Téléverser votre CV")
    
    st.markdown("""
    Téléversez votre CV au format **PDF** ou **TXT** pour que JobSwift puisse l'analyser 
    et le comparer avec votre Profil Job.
    """)
    
    st.markdown("---")
    
    uploaded_file = st.file_uploader(
        "Choisissez un fichier",
        type=['pdf', 'txt'],
        help="Formats acceptés : PDF ou TXT"
    )
    
    if uploaded_file is not None:
        st.success(f"✅ Fichier téléversé : {uploaded_file.name}")
        st.session_state.uploaded_cv = uploaded_file
        
        # Bouton pour analyser le CV
        if st.button("🔍 Analyser le CV", type="primary"):
            with st.spinner("Analyse du CV en cours..."):
                try:
                    # Préparation du fichier pour l'API
                    files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    
                    # Appel à l'API FastAPI
                    response = requests.post(
                        f"{API_BASE_URL}/analyze-cv",
                        files=files,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        st.session_state.cv_analysis = response.json()
                        st.session_state.page = 'matching'
                        st.rerun()
                    else:
                        st.error(f"❌ Erreur lors de l'analyse du CV : {response.status_code}")
                        st.json(response.text)
                
                except requests.exceptions.ConnectionError:
                    st.error("❌ Impossible de se connecter à l'API. Assurez-vous que le serveur FastAPI est démarré.")
                    st.info("💡 Pour tester sans API, vous pouvez utiliser des données de démonstration.")
                    if st.button("🧪 Utiliser des données de démonstration"):
                        # Données de démonstration
                        st.session_state.cv_analysis = {
                            'competences': ['Python', 'JavaScript', 'Gestion de projet', 'Communication'],
                            'experiences': 'Développeur web avec 3 ans d\'expérience',
                            'formation': 'Master en Informatique'
                        }
                        st.session_state.page = 'matching'
                        st.rerun()
                
                except Exception as e:
                    st.error(f"❌ Erreur : {str(e)}")
    
    st.markdown("---")
    
    # Navigation
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("◀️ Retour au questionnaire"):
            st.session_state.page = 'questionnaire'
            st.rerun()
    with col2:
        if st.button("🏠 Accueil"):
            st.session_state.page = 'landing'
            st.rerun()

def matching():
    """Page de matching et résultats."""
    st.title("🎯 Résultats de votre Profil Job")
    
    if st.session_state.cv_analysis is None:
        st.warning("⚠️ Aucune analyse de CV disponible. Veuillez téléverser votre CV.")
        if st.button("📄 Téléverser un CV"):
            st.session_state.page = 'upload_cv'
            st.rerun()
        return
    
    # Extraction des compétences du CV
    cv_competences = st.session_state.cv_analysis.get('competences', [])
    if isinstance(cv_competences, str):
        cv_competences = [cv_competences]
    
    # Extraction des compétences du Profil Job
    pj_competences_raw = extract_competences_from_questionnaire()
    pj_competences = []
    for comp in pj_competences_raw:
        if isinstance(comp, str):
            # Extraction basique des compétences (peut être améliorée)
            pj_competences.append(comp)
        elif isinstance(comp, list):
            pj_competences.extend(comp)
    
    # Calcul du score de compatibilité
    compatibility_score = calculate_compatibility_score(cv_competences, pj_competences)
    
    st.markdown("---")
    
    # Affichage du score
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.metric("Score de compatibilité", f"{compatibility_score:.1f}%")
        
        # Barre de progression visuelle
        if compatibility_score >= 70:
            st.success("✅ Excellent matching !")
        elif compatibility_score >= 50:
            st.warning("⚠️ Matching moyen, des améliorations sont possibles.")
        else:
            st.error("❌ Matching faible, votre CV nécessite des ajustements.")
    
    st.markdown("---")
    
    # Affichage des compétences
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Compétences détectées dans votre CV")
        if cv_competences:
            for comp in cv_competences:
                st.markdown(f"- {comp}")
        else:
            st.info("Aucune compétence détectée dans le CV.")
    
    with col2:
        st.subheader("📋 Compétences de votre Profil Job")
        if pj_competences:
            # Afficher les compétences de manière plus lisible
            for comp in pj_competences[:10]:  # Limiter l'affichage
                if isinstance(comp, str) and len(comp.strip()) > 0:
                    st.markdown(f"- {comp}")
        else:
            st.info("Aucune compétence extraite du questionnaire.")
    
    st.markdown("---")
    
    # Recommandations
    st.subheader("💡 Recommandations et conseils")
    
    if compatibility_score < 50:
        st.warning("""
        **Votre CV semble éloigné de votre Profil Job.**
        
        Nous vous recommandons de :
        - Compléter votre CV avec les compétences mentionnées dans votre questionnaire
        - Mettre en avant vos expériences en lien avec vos objectifs professionnels
        - Retravailler votre CV pour mieux refléter vos aspirations
        """)
    elif compatibility_score < 70:
        st.info("""
        **Votre profil est en bonne voie !**
        
        Pour améliorer votre matching :
        - Renforcez les compétences communes entre votre CV et votre Profil Job
        - Ajoutez des projets ou expériences qui correspondent à vos objectifs
        - Mettez à jour votre CV régulièrement
        """)
    else:
        st.success("""
        **Excellent ! Votre CV correspond bien à votre Profil Job.**
        
        Continuez sur cette voie :
        - Maintenez votre CV à jour
        - Développez les compétences identifiées
        - Ciblez les offres d'emploi qui correspondent à votre profil
        """)
    
    # Suggestions de formations et jobs
    st.markdown("---")
    st.subheader("🚀 Suggestions pour progresser")
    
    # Suggestions basées sur les domaines d'intérêt
    if 'domaines_interet' in st.session_state.questionnaire_responses:
        domaines = st.session_state.questionnaire_responses['domaines_interet']
        if domaines:
            st.markdown("**Formations recommandées :**")
            for domaine in domaines[:3]:  # Limiter à 3 suggestions
                st.markdown(f"- Formation en {domaine}")
    
    # Suggestions de compétences à développer
    if cv_competences and pj_competences:
        cv_set = set([c.lower() for c in cv_competences])
        pj_set = set([c.lower() for c in pj_competences if isinstance(c, str)])
        missing_competences = pj_set - cv_set
        if missing_competences:
            st.markdown("**Compétences à développer :**")
            for comp in list(missing_competences)[:5]:
                st.markdown(f"- {comp}")
    
    st.markdown("---")
    
    # Résumé du Profil Job
    st.subheader("📊 Résumé de votre Profil Job")
    
    with st.expander("Voir les détails de votre profil"):
        for q in QUESTIONS:
            q_id = q['id']
            if q_id in st.session_state.questionnaire_responses:
                st.markdown(f"**{q['question']}**")
                response = st.session_state.questionnaire_responses[q_id]
                if isinstance(response, list):
                    st.markdown(f"- {', '.join(response)}")
                else:
                    st.markdown(f"- {response}")
                st.markdown("")
    
    st.markdown("---")
    
    # Navigation
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("🔄 Recommencer"):
            # Réinitialiser l'état
            st.session_state.page = 'landing'
            st.session_state.questionnaire_responses = {}
            st.session_state.current_question = 0
            st.session_state.cv_analysis = None
            st.session_state.uploaded_cv = None
            st.rerun()
    with col2:
        if st.button("📄 Modifier le CV"):
            st.session_state.page = 'upload_cv'
            st.rerun()
    with col3:
        if st.button("🏠 Accueil"):
            st.session_state.page = 'landing'
            st.rerun()

# ============================================
# ROUTAGE PRINCIPAL
# ============================================

def main():
    """Fonction principale de routage."""
    # Style personnalisé pour améliorer l'apparence
    st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    h1 {
        color: #1f77b4;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Routage selon la page actuelle
    if st.session_state.page == 'landing':
        landing_page()
    elif st.session_state.page == 'questionnaire':
        questionnaire()
    elif st.session_state.page == 'upload_cv':
        upload_cv()
    elif st.session_state.page == 'matching':
        matching()
    else:
        st.session_state.page = 'landing'
        landing_page()

if __name__ == "__main__":
    main()

