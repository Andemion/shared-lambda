FROM public.ecr.aws/lambda/python:3.11

# Déclaration des arguments de build
ARG APP_DIR
ARG DEPLOY_TARGET
ARG INSTALL_TESSERACT="false"

# Transmettre les variables d'environnement
ENV APP_DIR=${APP_DIR}
ENV DEPLOY_TARGET=${DEPLOY_TARGET}
ENV INSTALL_TESSERACT=${INSTALL_TESSERACT}

# Ajouter les chemins standards
ENV PATH="/usr/local/bin:/usr/bin:${PATH}"
ENV PKG_CONFIG_PATH="/usr/local/lib/pkgconfig:${PKG_CONFIG_PATH}"
ENV LD_LIBRARY_PATH="/usr/local/lib:${LD_LIBRARY_PATH}"

# Installation de Tesseract et Leptonica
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
            clang \
            zlib zlib-devel \
            libjpeg libjpeg-devel \
            libpng libpng-devel \
            libtiff libtiff-devel \
            libwebp libwebp-devel \
            autoconf automake; \
        \
        # Télécharger et installer Leptonica 1.85.0
        echo "Downloading and building Leptonica..."; \
        cd /usr/local/src && \
        wget https://github.com/DanBloomberg/leptonica/releases/download/1.85.0/leptonica-1.85.0.tar.gz && \
        tar -xvzf leptonica-1.85.0.tar.gz && \
        cd leptonica-1.85.0 && \
        ./configure && \
        make -j$(nproc) && \
        make install; \
        \
        # Vérifier que Leptonica est correctement installée
        echo "Validating Leptonica installation..."; \
        if [ -f /usr/local/lib/liblept.so ]; then \
            echo "Leptonica installed successfully!"; \
        else \
            echo "Leptonica installation failed! Aborting."; \
            exit 1; \
        fi; \
        \
        # Télécharger et installer Tesseract 5.3.0
        echo "Downloading and building Tesseract..."; \
        cd /usr/local/src && \
        git clone https://github.com/tesseract-ocr/tesseract.git && \
        cd tesseract && \
        git checkout 5.5.0 && \
        ./autogen.sh && \
        ./configure --with-libleptonica && \
        make -j$(nproc) && \
        make install; \
        \
        # Télécharger les packs de langues Tesseract
        echo "Downloading French language pack..."; \
        mkdir -p /usr/local/share/tessdata && \
        wget -qO- https://github.com/tesseract-ocr/tessdata_best/raw/main/fra.traineddata > /usr/local/share/tessdata/fra.traineddata; \
        \
        # Vérifier que Tesseract est installé correctement
        echo "Verifying Tesseract installation..."; \
        tesseract --version; \
    else \
        echo "INSTALL_TESSERACT is not set to true. Skipping."; \
    fi

# Définir le répertoire de travail
WORKDIR ${APP_DIR}

# Utiliser bash interactif
SHELL ["/bin/bash", "--login", "-c"]

# Copier les dépendances Python
COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copier le projet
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