# --------------------------------------------------------------------
# 1) Partir d’une image Python “officielle” (Ex. python:3.9-slim)
#    ou python:3.9-bullseye, en fonction de tes besoins
# --------------------------------------------------------------------
FROM python:3.9-slim

# --------------------------------------------------------------------
# 2) Définir le répertoire de travail (APP_DIR)
#    Tu peux modifier la valeur selon tes conventions
# --------------------------------------------------------------------
ARG APP_DIR=/usr/src/app
WORKDIR $APP_DIR

# --------------------------------------------------------------------
# 3) Copier ton fichier requirements.txt et installer les dépendances
#    --no-cache-dir pour éviter de stocker le cache pip
# --------------------------------------------------------------------
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# --------------------------------------------------------------------
# 4) Copier le code de ton application dans le conteneur
#    Si ton code se trouve dans le même dossier que le Dockerfile :
#    COPY . . 
#    (à adapter si ton code est ailleurs)
# --------------------------------------------------------------------
COPY . .

# --------------------------------------------------------------------
# 5) Définir l'ENTRYPOINT (lancement différent en fonction de DEPLOY_TARGET)
#    - Si DEPLOY_TARGET="ecs", lance entrypoint.py
#    - Sinon, lance la lambda handler avec awslambdaric
# --------------------------------------------------------------------
ENTRYPOINT ["/bin/bash", "-c", \
    "echo DEPLOY_TARGET=\"$DEPLOY_TARGET\"; \
     if [ \"$DEPLOY_TARGET\" = \"ecs\" ]; then \
       echo \"DEPLOY_TARGET est ECS, lancement de l'application pour ECS.\"; \
       python entrypoint.py; \
     else \
       echo \"DEPLOY_TARGET n'est pas ECS, lancement en mode Lambda.\"; \
       python -m awslambdaric entrypoint.lambda_handler; \
     fi"
]
