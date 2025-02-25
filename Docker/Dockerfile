FROM public.ecr.aws/lambda/python:3.11

# Déclaration des arguments de build
ARG INSTALL_TESSERACT="false"

# Transmettre les variables d'environnement
ENV INSTALL_TESSERACT=${INSTALL_TESSERACT}

# Ajouter les chemins standard
ENV PATH="/usr/local/bin:/usr/bin:${PATH}"
ENV PKG_CONFIG_PATH="/usr/local/lib/pkgconfig"
ENV LD_LIBRARY_PATH="/usr/local/lib"

# Installation des dépendances
RUN echo "INSTALL_TESSERACT is set to: $INSTALL_TESSERACT"; \
    if [ "$INSTALL_TESSERACT" = "true" ]; then \
        echo "Installing Leptonica and Tesseract..."; \
        yum -y update && \
        yum install -y \
            gcc \
            gcc-c++ \
            make \
            wget \
            git \
            tar \
            pkgconfig \
            epel-release \
            libtool \
            zlib zlib-devel \
            libjpeg libjpeg-devel \
            libpng libpng-devel \
            libtiff libtiff-devel \
            libwebp libwebp-devel \
            autoconf automake; \
        \
        # Télécharger et compiler Leptonica
        echo "Downloading and building Leptonica..."; \
        cd /usr/local/src && \
        wget https://github.com/DanBloomberg/leptonica/releases/download/1.85.0/leptonica-1.85.0.tar.gz && \
        tar -xvzf leptonica-1.85.0.tar.gz && \
        cd leptonica-1.85.0 && \
        ./configure && \
        make && \
        make install; \
        \
        # Force les outils à prendre en compte le nouveau chemin des bibliothèques
        echo "/usr/local/lib" > /etc/ld.so.conf.d/leptonica.conf && \
        ldconfig; \
        \
        # Valider l'installation de Leptonica
        echo "Validating Leptonica installation..."; \
        if [ -f /usr/local/lib/liblept.so ]; then \
            echo "Leptonica installed successfully!"; \
        else \
            echo "Leptonica installation failed! Aborting."; \
            exit 1; \
        fi; \
        \
        # Télécharger et compiler Tesseract
        echo "Downloading and building Tesseract..."; \
        cd /usr/local/src && \
        git clone https://github.com/tesseract-ocr/tesseract.git && \
        cd tesseract && \
        git checkout 5.3.0 && \
        ./autogen.sh && \
        ./configure --with-libleptonica && \
        make && \
        make install; \
        \
        # Télécharger les packs linguistiques
        echo "Downloading Tesseract language packs..."; \
        mkdir -p /usr/local/share/tessdata && \
        wget -qO- https://github.com/tesseract-ocr/tessdata_best/raw/main/fra.traineddata > /usr/local/share/tessdata/fra.traineddata; \
        \
        # Vérifier l'installation de Tesseract
        echo "Verifying Tesseract installation..."; \
        tesseract --version; \
    else \
        echo "INSTALL_TESSERACT is not set to true. Skipping."; \
    fi

# Définir le répertoire de travail
WORKDIR ${APP_DIR}

# Utiliser bash interactif
SHELL ["/bin/bash", "--login", "-c"]

# Copier les fichiers nécessaires
COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY .. .

# Définir l'entrypoint
ENTRYPOINT [ "/bin/bash", "-c", "echo DEPLOY_TARGET=\"$DEPLOY_TARGET\"; \
    if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then \
        echo \"DEPLOY_TARGET est ECS, lancement de l'application pour ECS.\"; \
        python entrypoint.py; \
    else \
        echo \"DEPLOY_TARGET n'est pas ECS, lancement en mode Lambda.\"; \
        python -m awslambdaric entrypoint.lambda_handler; \
    fi" ]