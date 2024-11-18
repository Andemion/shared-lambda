FROM runsascoded/cuda11.6.1-mamba:latest

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY shared/Docker/environment.yml .

RUN mamba env update --name base --file environment.yml

# Copy the directory if exist
COPY SpecialDocker /SpecialDocker/

# if directory was copy run the command
RUN if [ -d "/SpecialDocker" ]; then \
        cp /SpecialDocker/environment_spe.yml . && \
        mamba env update --name base --file environment_spe.yml; \
    fi

SHELL ["mamba", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "python", "-m", "awslambdaric" ]
CMD ["entrypoint.lambda_handler"]