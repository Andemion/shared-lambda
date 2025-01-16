FROM runsascoded/cuda11.6.1-mamba:latest

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY dockers/environment.yml .

# Définir la variable d'environnement pour limiter les threads
ENV CONDA_MAMBA_MULTITHREAD_COMPUTE=2

# Nettoyer les artefacts de conda/mamba avant la mise à jour
RUN mamba clean --all --yes && \
    mamba env update --name base --file /tmp/environment.yml

SHELL ["mamba", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "python", "-m", "awslambdaric" ]
CMD ["entrypoint.lambda_handler"]