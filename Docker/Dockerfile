FROM public.ecr.aws/lambda/python:3.11

# Déclaration des arguments de build pour personnalisation
ARG APP_DIR
ARG DEPLOY_TARGET
ARG INSTALL_TESSERACT="false"

# Transmettre les variables d'environnement au conteneur
ENV APP_DIR=${APP_DIR}
ENV DEPLOY_TARGET=${DEPLOY_TARGET}
ENV INSTALL_TESSERACT=${INSTALL_TESSERACT}

# Ajouter les chemins standards au PATH
ENV PATH="/usr/local/bin:/usr/bin:${PATH}"

# Ajouter les chemins pour pkg-config et linker dynamique
ENV PKG_CONFIG_PATH="/usr/local/lib/pkgconfig:${PKG_CONFIG_PATH}"
ENV LD_LIBRARY_PATH="/usr/local/lib:${LD_LIBRARY_PATH}"

# Installation conditionnelle de Tesseract et Leptonica
RUN echo "INSTALL_TESSERACT is set to: $INSTALL_TESSERACT"; \
    if [ "$INSTALL_TESSERACT" = "true" ]; then \
        echo "Installing Leptonica and Tesseract..."; \
        # Installer les dépendances nécessaires pour Leptonica et Tesseract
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
        # Installer Leptonica (version 1.83.1)
        echo "Downloading and building Leptonica..."; \
        cd /usr/local/src && \
        wget https://github.com/DanBloomberg/leptonica/releases/download/1.85.0/leptonica-1.85.0.tar.gz && \
        tar -xvzf leptonica-1.83.1.tar.gz && \
        cd leptonica-1.83.1 && \
        ./configure && \
        make -j$(nproc) && \
        make install && \
        ldconfig; \
        \
        # Valider que Leptonica est correctement installée
        echo "Validating Leptonica installation..."; \
        if [ -f /usr/local/lib/liblept.so ]; then \
            echo "Leptonica installed successfully!"; \
        else \
            echo "Leptonica installation failed, aborting."; \
            exit 1; \
        fi; \
        \
        # Télécharger et compiler Tesseract (version 5.3.0)
        echo "Downloading and building Tesseract..."; \
        cd /usr/local/src && \
        git clone https://github.com/tesseract-ocr/tesseract.git && \
        cd tesseract && \
        git checkout 5.5.0 && \
        ./autogen.sh && \
        ./configure --with-libleptonica && \
        make -j$(nproc) && \
        make install && \
        ldconfig; \
        \
        # Télécharger les packs de langues pour Tesseract
        echo "Downloading Tesseract language packs..."; \
        mkdir -p /usr/local/share/tessdata && \
        wget -qO- https://github.com/tesseract-ocr/tessdata_best/raw/main/fra.traineddata > /usr/local/share/tessdata/fra.traineddata; \
        \
        # Valider les installations
        echo "Verifying installations..."; \
        tesseract --version && \
        yum clean all; \
    else \
        echo "INSTALL_TESSERACT is not set to true. Skipping installation of Tesseract."; \
    fi

# Définir le répertoire de travail
WORKDIR ${APP_DIR}

# Utiliser bash interactif comme shell
SHELL ["/bin/bash", "--login", "-c"]

# Copier les dépendances Python
COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copier l'ensemble du projet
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