FROM public.ecr.aws/lambda/python:3.11

# Déclaration des arguments de build
ARG APP_DIR
ARG DEPLOY_TARGET
ARG INSTALL_TESSERACT="false"

# Transmission des arguments en tant que variables d'environnement dans le conteneur
ENV APP_DIR=${APP_DIR}
ENV DEPLOY_TARGET=${DEPLOY_TARGET}
ENV INSTALL_TESSERACT=${INSTALL_TESSERACT}

# Ajouter les chemins standard au PATH (inclut tesseract)
ENV PATH="/usr/local/bin:/usr/bin:${PATH}"

# Installation conditionnelle de Tesseract (si INSTALL_TESSERACT est défini à "true")
RUN echo "INSTALL_TESSERACT is set to: $INSTALL_TESSERACT"; \
    if [ "$INSTALL_TESSERACT" = "true" ]; then \
        echo "Installing Tesseract..."; \
        yum -y update && \
        # Installer Tesseract et ses dépendances
        yum install -y \
            epel-release \
            tesseract \
            tesseract-langpack-fra \
            git \
            libtool \
            clang \
            gcc-c++.x86_64 \
            zlib zlib-devel \
            libjpeg libjpeg-devel \
            libwebp libwebp-devel \
            libtiff libtiff-devel \
            libpng libpng-devel && \
        # Copies des bibliothèques nécessaires (si certaines versions ne sont pas trouvées)
        cp /usr/lib64/libjpeg.so.62 /usr/local/lib/ && \
        cp /usr/lib64/libwebp.so.4 /usr/local/lib/ && \
        cp /usr/lib64/libtiff.so.5 /usr/local/lib/ && \
        cp /usr/lib64/libpng15.so.15 /usr/local/lib/ && \
        # Vérifier que Tesseract est bien installé et dans le PATH
        echo "Verifying Tesseract installation..." && \
        tesseract --version && \
        yum clean all; \
    else \
        echo "INSTALL_TESSERACT is not set to true. Skipping Tesseract installation."; \
    fi

# Définir le répertoire de travail
WORKDIR ${APP_DIR}

# Utiliser Bash interactif comme shell
SHELL ["/bin/bash", "--login", "-c"]

# Copier les dépendances Python et les installer
COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Utilisation de conda (si nécessaire) pour exécuter des commandes Python sous environnement conda
SHELL ["conda", "run", "-n", "base", "/bin/bash", "-c"]

# Copier l'ensemble du projet dans le conteneur
COPY .. .

# Configuration de l'entrypoint conditionné par DEPLOY_TARGET
ENTRYPOINT [ "/bin/bash", "-c", "echo DEPLOY_TARGET=\"$DEPLOY_TARGET\"; \
    if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then \
        echo \"DEPLOY_TARGET est ECS, lancement de l'application pour ECS.\"; \
        python entrypoint.py; \
    else \
        echo \"DEPLOY_TARGET n'est pas ECS, lancement en mode Lambda.\"; \
        python -m awslambdaric entrypoint.lambda_handler; \
    fi" ]