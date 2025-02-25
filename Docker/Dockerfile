FROM public.ecr.aws/lambda/python:3.11

# Définir un répertoire de travail
WORKDIR ${APP_DIR}

# Activer le shell bash par défaut
SHELL ["/bin/bash", "--login", "-c"]

# Installer les dépendances système requises pour Tesseract
# Ajouter Tesseract et ses dépendances (activer EPEL via Amazon Extras si nécessaire)
RUN echo "Installing latest version of Tesseract from source..."; \
    yum -y update && \
    yum install -y \
        gcc \
        gcc-c++ \
        make \
        wget \
        git \
        tar \
        autoconf \
        automake \
        libtool \
        pkgconfig \
        epel-release \
        zlib zlib-devel \
        libjpeg libjpeg-devel \
        libpng libpng-devel \
        libtiff libtiff-devel \
        libwebp libwebp-devel; \
    \
    # Télécharger et compiler la bibliothèque Leptonica (nécessaire pour Tesseract)
    echo "Downloading and building Leptonica..."; \
    cd /usr/local/src && \
    wget https://github.com/DanBloomberg/leptonica/releases/download/1.83.1/leptonica-1.83.1.tar.gz && \
    tar -xvzf leptonica-1.83.1.tar.gz && \
    cd leptonica-1.83.1 && \
    ./configure && \
    make && \
    make install; \
    \
    # Télécharger et compiler la dernière version de Tesseract
    echo "Downloading and building Tesseract..."; \
    cd /usr/local/src && \
    git clone https://github.com/tesseract-ocr/tesseract.git && \
    cd tesseract && \
    git checkout 5.3.0 && \  # Remplacez par la version souhaitée
    ./autogen.sh && \
    ./configure && \
    make && \
    make install && \
    ldconfig; \
    \
    # Télécharger les packs de données pour Tesseract
    echo "Downloading language data for Tesseract..."; \
    mkdir -p /usr/local/share/tessdata && \
    wget -O /usr/local/share/tessdata/eng.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/main/eng.traineddata && \
    wget -O /usr/local/share/tessdata/fra.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/main/fra.traineddata; \
    \
    echo "Tesseract installation complete."; \
    tesseract --version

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