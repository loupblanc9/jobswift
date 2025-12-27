# JobSwift - Le job fait pour vous 🚀

JobSwift est un SaaS qui permet de déterminer le meilleur profil job d'un utilisateur et d'analyser son CV pour compléter ce profil.

## 🎯 Fonctionnalités

- **Landing Page** : Page d'accueil avec présentation du service
- **Questionnaire Profil Job** : 10 questions pour créer votre profil professionnel
- **Upload CV** : Téléversement et analyse de votre CV (PDF ou TXT)
- **Matching** : Comparaison entre votre Profil Job et votre CV avec score de compatibilité
- **Recommandations** : Conseils personnalisés pour améliorer votre profil

## 🚀 Installation Locale

1. Installez les dépendances :
```bash
pip install -r requirements.txt
```

2. Assurez-vous que votre API FastAPI est démarrée (par défaut sur `http://localhost:8000`)

3. Lancez l'application Streamlit :
```bash
streamlit run streamlit_app.py
```

## 🌐 Déploiement en Ligne (URL Publique 24/7)

Pour déployer l'application sur Streamlit Cloud et avoir une URL publique accessible 24/7, suivez le guide dans **[DEPLOY.md](DEPLOY.md)**.

**Résumé rapide :**
1. Créez un repository GitHub
2. Uploadez votre code
3. Déployez sur [Streamlit Cloud](https://share.streamlit.io) (gratuit)
4. Votre app sera accessible 24/7 à une URL publique !

## 📋 Configuration

L'URL de l'API FastAPI peut être modifiée dans le fichier `streamlit_app.py` :
```python
API_BASE_URL = "http://localhost:8000"  # À adapter selon votre configuration
```

## 🎨 Utilisation

1. **Landing Page** : Cliquez sur "Commencer le questionnaire"
2. **Questionnaire** : Répondez aux 10 questions (navigation avec Précédent/Suivant)
3. **Upload CV** : Téléversez votre CV au format PDF ou TXT
4. **Résultats** : Consultez votre score de compatibilité et les recommandations

## 🔧 Structure

- `streamlit_app.py` : Application principale Streamlit
- `requirements.txt` : Dépendances Python
- `README.md` : Documentation du projet

## 📝 Notes

- L'application utilise `st.session_state` pour conserver les données entre les pages
- En cas d'erreur de connexion à l'API, un mode démonstration est disponible
- Toutes les questions du questionnaire sont obligatoires

## 🛠️ Développement

Pour ajouter de nouvelles questions au questionnaire, modifiez la liste `QUESTIONS` dans `streamlit_app.py`.

