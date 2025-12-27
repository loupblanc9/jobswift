# 🚀 Guide de Déploiement - JobSwift

Ce guide vous explique comment déployer JobSwift sur Streamlit Cloud pour avoir une URL publique accessible 24/7.

## 📋 Prérequis

1. Un compte **GitHub** (gratuit) : [github.com](https://github.com)
2. Un compte **Streamlit Cloud** (gratuit) : [share.streamlit.io](https://share.streamlit.io)

## 🔧 Étapes de Déploiement

### Étape 1 : Créer un Repository GitHub

1. Allez sur [github.com](https://github.com) et connectez-vous
2. Cliquez sur le bouton **"+"** en haut à droite → **"New repository"**
3. Nommez votre repository (ex: `jobswift`)
4. Cochez **"Public"** (nécessaire pour la version gratuite de Streamlit Cloud)
5. **Ne cochez PAS** "Initialize with README" (vous avez déjà les fichiers)
6. Cliquez sur **"Create repository"**

### Étape 2 : Uploader votre Code sur GitHub

**Option A : Via l'interface GitHub (simple)**

1. Sur la page de votre nouveau repository, cliquez sur **"uploading an existing file"**
2. Glissez-déposez tous les fichiers de votre projet :
   - `streamlit_app.py`
   - `requirements.txt`
   - `README.md`
   - `.streamlit/config.toml` (dossier .streamlit avec config.toml à l'intérieur)
   - `.gitignore`
3. Cliquez sur **"Commit changes"**

**Option B : Via Git en ligne de commande**

```bash
# Initialiser Git (si pas déjà fait)
git init

# Ajouter tous les fichiers
git add .

# Faire un commit
git commit -m "Initial commit - JobSwift V1"

# Ajouter le remote GitHub (remplacez USERNAME et REPO_NAME)
git remote add origin https://github.com/USERNAME/REPO_NAME.git

# Pousser le code
git branch -M main
git push -u origin main
```

### Étape 3 : Déployer sur Streamlit Cloud

1. Allez sur [share.streamlit.io](https://share.streamlit.io)
2. Cliquez sur **"Sign in"** et connectez-vous avec votre compte GitHub
3. Cliquez sur **"New app"**
4. Remplissez le formulaire :
   - **Repository** : Sélectionnez votre repository GitHub (ex: `USERNAME/jobswift`)
   - **Branch** : `main` (ou `master`)
   - **Main file path** : `streamlit_app.py`
5. Cliquez sur **"Deploy!"**

### Étape 4 : Attendre le Déploiement

- Streamlit Cloud va installer les dépendances et lancer l'application
- Cela prend généralement 1-2 minutes
- Vous verrez l'URL de votre application (ex: `https://USERNAME-jobswift.streamlit.app`)

## ✅ Votre Application est en Ligne !

Votre application sera accessible 24/7 à l'adresse :
```
https://USERNAME-jobswift.streamlit.app
```

## 🔄 Mises à Jour

Pour mettre à jour votre application :

1. Modifiez les fichiers localement
2. Committez et poussez sur GitHub :
   ```bash
   git add .
   git commit -m "Description des modifications"
   git push
   ```
3. Streamlit Cloud redéploiera automatiquement l'application

## ⚙️ Configuration de l'API FastAPI

Si vous avez une API FastAPI à connecter :

1. Déployez votre API FastAPI sur un service cloud (Heroku, Railway, Render, etc.)
2. Modifiez `API_BASE_URL` dans `streamlit_app.py` avec l'URL de votre API
3. Committez et poussez les changements

**Alternative :** Vous pouvez utiliser des variables d'environnement dans Streamlit Cloud :
- Allez dans les paramètres de votre app sur Streamlit Cloud
- Ajoutez une variable d'environnement `API_BASE_URL` avec l'URL de votre API
- Modifiez le code pour lire cette variable : `API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")`

## 🆘 Dépannage

**L'application ne démarre pas :**
- Vérifiez que `streamlit_app.py` est bien à la racine du repository
- Vérifiez que `requirements.txt` contient toutes les dépendances
- Consultez les logs dans Streamlit Cloud

**Erreur de connexion à l'API :**
- Vérifiez que l'URL de l'API est correcte
- Vérifiez que l'API est accessible publiquement
- Utilisez le mode démonstration si l'API n'est pas encore déployée

## 📝 Notes Importantes

- **Gratuit** : Streamlit Cloud est gratuit pour les applications publiques
- **Limites** : 1 app par compte gratuit, redémarrage après inactivité
- **Sécurité** : Ne committez jamais de secrets ou clés API dans le code
- **Performance** : L'application peut être un peu lente au premier démarrage

