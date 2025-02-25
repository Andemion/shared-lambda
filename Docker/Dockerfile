FROM public.ecr.aws/lambda/python:3.11

# Déclaration des arguments de build pour personnalisation
ARG APP_DIR
ARG DEPLOY_TARGET
ARG INSTALL_TESSERACT="false"

# Transmettre les arguments en tant que variables d'environnement
ENV APP_DIR=${APP_DIR}
ENV DEPLOY_TARGET=${DEPLOY_TARGET}
ENV INSTALL_TESSERACT=${INSTALL_TESSERACT}

# Ajouter les chemins standards au PATH
ENV PATH="/usr/local/bin:/usr/bin:${PATH}"

# Installation conditionnelle pour Tesseract
RUN echo "INSTALL_TESSERACT is set to: $INSTALL_TESSERACT"; \
    if [ "$INSTALL_TESSERACT" = "true" ]; then \
        echo "Installing Tesseract..."; \
        # Installer les dépendances nécessaires pour compiler Tesseract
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
            leptonica leptonica-devel \
            autoconf automake \
            zlib zlib-devel \
            libjpeg libjpeg-devel \
            libpng libpng-devel \
            libtiff libtiff-devel \
            libwebp libwebp-devel; \
        \
        # Télécharger et compiler Tesseract
        echo "Downloading and building Tesseract from source..."; \
        cd /usr/local/src && \
        git clone https://github.com/tesseract-ocr/tesseract.git && \
        cd tesseract && \
        git checkout 5.5.0 && \
        ./autogen.sh && \
        ./configure && \
        make -j$(nproc) && \
        make install && \
        ldconfig; \
        \
        # Télécharger les packs de langues Tesseract (incluant le français)
        echo "Downloading Tesseract language packs..."; \
        mkdir -p /usr/local/share/tessdata && \
        wget -qO- https://github.com/tesseract-ocr/tessdata_best/raw/main/fra.traineddata > /usr/local/share/tessdata/fra.traineddata; \
        \
        # Vérifier que Tesseract a bien été installé
        echo "Verifying Tesseract installation..." && \
        tesseract --version && \
        yum clean all; \
    else \
        echo "INSTALL_TESSERACT is not set to true. Skipping Tesseract installation."; \
    fi

# Répertoire de travail
WORKDIR ${APP_DIR}

# Utiliser Bash interactif comme shell
SHELL ["/bin/bash", "--login", "-c"]

# Copier les dépendances Python et les installer
COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copier l'ensemble du projet dans l'image Docker
COPY .. .

# Point d'entrée fondé sur DEPLOY_TARGET
ENTRYPOINT [ "/bin/bash", "-c", "echo DEPLOY_TARGET=\"$DEPLOY_TARGET\"; \
    if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then \
        echo \"DEPLOY_TARGET est ECS, lancement de l'application pour ECS.\"; \
        python entrypoint.py; \
    else \
        echo \"DEPLOY_TARGET n'est pas ECS, lancement en mode Lambda.\"; \
        python -m awslambdaric entrypoint.lambda_handler; \
    fi" ]