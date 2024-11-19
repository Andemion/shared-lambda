FROM runsascoded/cuda11.6.1-mamba:latest

WORKDIR ${APP_DIR}

SHELL ["/bin/bash", "--login", "-c"]

COPY shared/Docker/environment.yml .

RUN mamba env update --name base --file environment.yml

# if directory run the command
RUN if [ -d "/Docker" ]; then \
        cp /Docker/environment.yml . && \
        mamba env update --name base --file environment.yml; \
    fi

SHELL ["mamba", "run", "-n", "base", "/bin/bash", "-c"]
COPY .. .

ENTRYPOINT [ "python", "-m", "awslambdaric" ]
CMD ["entrypoint.lambda_handler"]