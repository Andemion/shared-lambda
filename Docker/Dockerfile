FROM runsascoded/cuda11.6.1-mamba:latest

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY dockers/environment.yml .

# Créer un fichier de swap de 2 Go avant de lancer mamba
RUN fallocate -l 2G /swapfile && \
    chmod 600 /swapfile && \
    mkswap /swapfile && \
    swapon /swapfile && \
    mamba env update --name base --file environment.yml && \
    swapoff /swapfile && \
    rm /swapfile

# Définir la variable d'environnement pour limiter les threads
ENV CONDA_MAMBA_MULTITHREAD_COMPUTE=2

RUN mamba env update --name base --file environment.yml

SHELL ["mamba", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "python", "-m", "awslambdaric" ]
CMD ["entrypoint.lambda_handler"]