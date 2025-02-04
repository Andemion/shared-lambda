FROM continuumio/miniconda3

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY dockers/environment.yml /tmp/environment.yml

RUN ls -l /tmp/ && cat /tmp/environment.yml

# Nettoyer les artefacts de conda/mamba avant la mise à jour
RUN conda env update --name base --file /tmp/environment.yml

SHELL ["conda", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "/bin/bash", "-c", "if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then python /app/lambda_invoker.py; else python -m awslambdaric entrypoint.lambda_handler; fi" ]
