FROM public.ecr.aws/lambda/python:3.11

# Déclaration des arguments de build
ARG APP_DIR
ARG DEPLOY_TARGET
ARG INSTALL_TESSERACT="false"

# Transmettre les arguments en tant que variables d'environnement dans le conteneur
ENV APP_DIR=${APP_DIR}
ENV DEPLOY_TARGET=${DEPLOY_TARGET}
ENV INSTALL_TESSERACT=${INSTALL_TESSERACT}

# Exécuter l'installation de Tesseract uniquement si INSTALL_TESSERACT est défini à "true"
RUN echo "INSTALL_TESSERACT is set to: ${INSTALL_TESSERACT}"; \
    if [ "${INSTALL_TESSERACT}" = "true" ]; then \
      echo "Entering the if block to install Tesseract"; \
      yum install -y \
      tesseract \
      tesseract-langpack-fra \
      && yum clean all; \
    else \
      echo "INSTALL_TESSERACT is not set to true. Skipping Tesseract installation."; \
    fi

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY dockers/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

SHELL ["conda", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "/bin/bash", "-c", "echo DEPLOY_TARGET=\"$DEPLOY_TARGET\"; if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then echo \"DEPLOY_TARGET est ECS, lancement de l'application pour ECS.\"; python entrypoint.py; else echo \"DEPLOY_TARGET n'est pas ECS, lancement en mode Lambda.\"; python -m awslambdaric entrypoint.lambda_handler; fi" ]