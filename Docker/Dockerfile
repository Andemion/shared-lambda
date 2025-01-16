FROM continuumio/miniconda3

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]
# Installer Python en premier
RUN conda install -n base -c conda-forge python=3.12

# Installer les autres dépendances
RUN conda install -n base -c conda-forge pip
RUN conda install -n base -c conda-forge boto3
RUN conda install -n base -c conda-forge botocore
RUN conda install -n base -c conda-forge pyopenssl
RUN conda install -n base -c conda-forge python-dotenv

COPY dockers/environment.yml /tmp/environment.yml

RUN ls -l /tmp/ && cat /tmp/environment.yml

# Nettoyer les artefacts de conda/mamba avant la mise à jour
RUN conda env update --name base --file /tmp/environment.yml

SHELL ["conda", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "python", "-m", "awslambdaric" ]
CMD ["entrypoint.lambda_handler"]