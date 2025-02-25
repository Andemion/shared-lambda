FROM public.ecr.aws/lambda/python:3.11

# Définir un répertoire de travail
WORKDIR ${APP_DIR}

# Activer le shell bash par défaut
SHELL ["/bin/bash", "--login", "-c"]

# Installer les dépendances système requises pour Tesseract
# Ajouter Tesseract et ses dépendances (activer EPEL via Amazon Extras si nécessaire)
RUN curl -o epel-release.rpm https://archives.fedoraproject.org/pub/archive/epel/7/x86_64/Packages/e/epel-release-7-11.noarch.rpm && \
    rpm -ivh epel-release.rpm && \
    yum install -y tesseract && \
    yum clean all && \
    rm -rf /var/cache/yum

# Créer le répertoire tessdata pour Tesseract
RUN mkdir -p /usr/share/tessdata

# Ajouter le fichier de langue français (fra.traineddata)
RUN curl -o /usr/share/tessdata/fra.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/main/fra.traineddata

# Copier les dépendances Python
COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copier les fichiers de votre application
COPY .. .

# Ajouter un point d'entrée conditionnel pour le déploiement ECS ou Lambda
ENTRYPOINT [ "/bin/bash", "-c", "echo DEPLOY_TARGET=\"$DEPLOY_TARGET\"; if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then echo \"DEPLOY_TARGET est ECS, lancement de l'application pour ECS.\"; python entrypoint.py; else echo \"DEPLOY_TARGET n'est pas ECS, lancement en mode Lambda.\"; python -m awslambdaric entrypoint.lambda_handler; fi" ]