GO TRANSCRIPT – AUDIO HELPER (VERSION CORRIGÉE)
=================================================

CE QUE FAIT CETTE VERSION
1. Tu importes le fichier audio complet.
2. Tu choisis un passage à l'aide du temps de début et de fin.
3. Boutons rapides : 10, 15, 20 ou 30 secondes.
4. Le serveur découpe réellement le passage avec FFmpeg.
5. Le modèle de reconnaissance produit le texte original (anglais si le passage est anglais).
6. Un second modèle traduit ce texte en français pour t'aider à comprendre.
7. Tu peux copier chaque résultat ou télécharger les deux textes.

IMPORTANT POUR TON TEST
- Le texte anglais est la transcription à vérifier.
- Le texte français est une traduction de compréhension, PAS la transcription GoTranscript.
- L'outil demande au modèle de ne pas inventer, mais aucune IA ne garantit zéro erreur.
- Si un mot est incertain, réécoute le passage et ne devine pas.

DÉPLOIEMENT SUR RENDER
1. Décompresse ce ZIP.
2. Mets les fichiers dans un dépôt GitHub (de préférence privé).
3. Sur Render, crée un Web Service depuis ce dépôt.
4. Build command : bash build.sh
5. Start command : gunicorn app:app
6. Ajoute la variable secrète OPENAI_API_KEY dans Render > Environment.
7. Déploie et ouvre l'URL Render sur ton Android.

CLÉ ET COÛTS
- Il faut une clé API OpenAI et un moyen de paiement/crédit API activé.
- L'abonnement ChatGPT et la facturation API sont séparés.
- Deux appels sont effectués par extrait : transcription audio + traduction texte.
- Le coût dépend du modèle et de la durée; vérifie les tarifs actuels sur platform.openai.com.
- Ne mets jamais ta clé API dans le code, dans le navigateur ou dans GitHub.

LIMITES
- Fichier original : maximum 100 Mo.
- Un extrait par demande : maximum 180 secondes.
- Internet requis.
- FFmpeg est installé lors du déploiement Render via build.sh.
