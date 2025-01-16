FROM runsascoded/cuda11.6.1-mamba:latest

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY dockers/environment.yml .

# Créer un fichier de swap simulé de 2 Go avant de lancer mamba
RUN dd if=/dev/zero of=/tmp/simulated_swap bs=1M count=2048 && \
    chmod 600 /tmp/simulated_swap && \
    mamba env update --name base --file /tmp/environment.yml && \
    rm /tmp/simulated_swap

## Définir la variable d'environnement pour limiter les threads
#ENV CONDA_MAMBA_MULTITHREAD_COMPUTE=2
#
#RUN mamba env update --name base --file environment.yml

SHELL ["mamba", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "python", "-m", "awslambdaric" ]
CMD ["entrypoint.lambda_handler"]