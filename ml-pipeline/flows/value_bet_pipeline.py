# ml-pipeline/flows/value_bet_pipeline.py
from prefect import flow, task
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
import mlflow
import mlflow.xgboost
from evidently.report import Report
from evidently.metrics import DataDriftTable
import requests
import json


@task(retries=3, retry_delay_seconds=10)
def extract_data(sport: str = "football", days: int = 7):
    """Simule l'extraction de données depuis une API de paris sportifs"""
    # En production, remplacer par un appel API réel
    print(f"Extracting data for {sport} from last {days} days")

    # Données simulées pour le développement
    np.random.seed(42)
    n_matches = 100

    data = {
        "match_id": [f"match_{i}" for i in range(n_matches)],
        "sport": [sport] * n_matches,
        "league": np.random.choice(
            ["Premier League", "La Liga", "Bundesliga", "Serie A"], n_matches
        ),
        "home_team": [f"Home_{i}" for i in range(n_matches)],
        "away_team": [f"Away_{i}" for i in range(n_matches)],
        "time": [
            datetime.now() - timedelta(days=np.random.randint(0, days))
            for _ in range(n_matches)
        ],
        "home_goals": np.random.randint(0, 5, n_matches),
        "away_goals": np.random.randint(0, 5, n_matches),
        "home_possession": np.random.uniform(40, 70, n_matches),
        "away_possession": np.random.uniform(30, 60, n_matches),
        "home_shots": np.random.randint(5, 20, n_matches),
        "away_shots": np.random.randint(5, 20, n_matches),
        "odds_home_win": np.random.uniform(1.5, 5.0, n_matches),
        "odds_draw": np.random.uniform(3.0, 4.5, n_matches),
        "odds_away_win": np.random.uniform(1.5, 5.0, n_matches),
    }

    df = pd.DataFrame(data)
    df["result"] = np.where(
        df["home_goals"] > df["away_goals"],
        "home_win",
        np.where(df["home_goals"] < df["away_goals"], "away_win", "draw"),
    )

    return df


@task
def clean_data(raw_data: pd.DataFrame):
    """Nettoie et prépare les données"""
    print("Cleaning data")

    # Supprimer les doublons
    df = raw_data.drop_duplicates(subset=["match_id"])

    # Gérer les valeurs manquantes
    df = df.fillna(
        {
            "home_possession": 50,
            "away_possession": 50,
            "home_shots": 10,
            "away_shots": 10,
        }
    )

    return df


@task
def feature_engineering(cleaned_data: pd.DataFrame):
    """Crée des features pour le modèle"""
    print("Engineering features")

    df = cleaned_data.copy()

    # Différence de buts
    df["goal_difference"] = df["home_goals"] - df["away_goals"]

    # Différence de tirs
    df["shot_difference"] = df["home_shots"] - df["away_shots"]

    # Ratio de possession
    df["possession_ratio"] = df["home_possession"] / (
        df["home_possession"] + df["away_possession"]
    )

    # Variables cibles
    df["target"] = (df["home_goals"] > df["away_goals"]).astype(int)

    return df


@task
def train_model(features: pd.DataFrame, target: pd.Series):
    """Entraîne un modèle XGBoost"""
    print("Training model")

    # Diviser les données
    X_train, X_test, y_train, y_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )

    # Configurer MLflow
    mlflow.set_tracking_uri("http://mlflow:5000")
    mlflow.set_experiment("value_bet_detection")

    with mlflow.start_run():
        # Entraîner le modèle
        model = XGBClassifier(
            n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42
        )

        model.fit(X_train, y_train)

        # Évaluer le modèle
        train_score = model.score(X_train, y_train)
        test_score = model.score(X_test, y_test)

        # Logger les métriques
        mlflow.log_metric("train_accuracy", train_score)
        mlflow.log_metric("test_accuracy", test_score)

        # Logger le modèle
        mlflow.xgboost.log_model(model, "model")

        # Logger les paramètres
        mlflow.log_params(model.get_params())

    return model, test_score


@task
def detect_value_bets(model, features: pd.DataFrame, odds_data: pd.DataFrame):
    """Détecte les value bets"""
    print("Detecting value bets")

    # Faire des prédictions
    predictions = model.predict_proba(features)

    # Calculer la valeur des paris
    value_bets = []
    feature_columns = ["possession_ratio", "shot_difference", "goal_difference"]

    for i, (index, row) in enumerate(odds_data.iterrows()):
        probability = predictions[i][1]  # Probabilité de victoire à domicile
        value = (probability * row["odds_home_win"]) - 1

        if value > 0.1:  # Seuil pour value bet
            value_bet = {
                "match_id": row["match_id"],
                "sport": row["sport"],
                "league": row["league"],
                "home_team": row["home_team"],
                "away_team": row["away_team"],
                "time": row["time"],
                "odds": row["odds_home_win"],
                "predicted_probability": probability,
                "value": value,
                "confidence": min(
                    probability * 1.5, 1.0
                ),  # Confiance basée sur la probabilité
                "detected_at": datetime.now(),
            }
            value_bets.append(value_bet)

    return value_bets


@task
def save_value_bets(value_bets: list):
    """Sauvegarde les value bets dans la base de données"""
    print(f"Saving {len(value_bets)} value bets to database")

    # En production, utiliser une connexion à la base de données
    # Pour le développement, on simule l'envoi à l'API
    if value_bets:
        try:
            # Simuler l'envoi à l'API
            print("Simulating API call to save value bets")
            for bet in value_bets[
                :3
            ]:  # Afficher seulement les 3 premiers pour éviter le spam
                print(
                    f"Value bet: {bet['home_team']} vs {bet['away_team']}, Value: {bet['value']:.2f}"
                )
        except Exception as e:
            print(f"Error saving value bets: {e}")

    return len(value_bets)


@flow(name="Value Bet Detection Pipeline")
def value_bet_pipeline(sport: str = "football", days: int = 7):
    """Pipeline complet de détection de value bets"""
    print("Starting Value Bet Detection Pipeline")

    # Étape 1: Extraction des données
    raw_data = extract_data(sport, days)

    # Étape 2: Nettoyage des données
    cleaned_data = clean_data(raw_data)

    # Étape 3: Feature engineering
    features = feature_engineering(cleaned_data)

    # Étape 4: Entraînement du modèle
    feature_columns = ["possession_ratio", "shot_difference", "goal_difference"]
    target_column = "target"

    model, accuracy = train_model(features[feature_columns], features[target_column])

    print(f"Model trained with accuracy: {accuracy:.2f}")

    # Étape 5: Détection des value bets
    value_bets = detect_value_bets(model, features[feature_columns], cleaned_data)

    # Étape 6: Sauvegarde des résultats
    saved_count = save_value_bets(value_bets)

    print(f"Pipeline completed. Found {saved_count} value bets.")

    return saved_count


if __name__ == "__main__":
    # Exécuter le pipeline
    value_bet_pipeline()
