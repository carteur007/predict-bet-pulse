#!/bin/bash
# start-dev.sh

echo "Starting Predict Bet Pulse development environment..."
sleep 1
# Vérifier que Docker et Docker Compose sont installés
if ! command -v docker &> /dev/null; then
    echo "Docker n'est pas installé. Veuillez installer Docker avant de continuer."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose n'est pas installé. Veuillez installer Docker Compose avant de continuer."
    exit 1
fi

# Demande à l'utilisateur s'il faut exécuter la première commande
read -p "Doit-on Reconstruire l'application?' ? (O/N) " choice
# Convertit la réponse en majuscules
choice=${choice^^}

if [ "$choice" = "O" ]; then
    echo "Reconstruire de l'application avec cache..."
    docker-compose build --no-cache backend
elif [ "$choice" = "N" ]; then
    echo "Reconstruction sans cache..."
    docker-compose build backend
else
    echo "Réponse non valide. Skip de l'étape de build."
fi

# Démarrer les services
echo "Démarrage des services Docker..."
docker-compose up -d

# Attendre que les services soient prêts
#echo "Attente du démarrage des services..."
sleep 10

# Vérifier l'état des services
echo "Vérification de l'état des services..."
docker-compose ps


#echo "Environment started successfully!"
#echo "Access the services at:"
#echo "  - Backend API: http://localhost:8000"
#echo "  - Prefect UI: http://localhost:4200"
#echo "  - MLflow UI: http://localhost:5000"
#echo "  - Grafana: http://localhost:3000 (admin/admin)"
#echo "  - Prometheus: http://localhost:9090"