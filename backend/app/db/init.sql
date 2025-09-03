-- backend/db/init.sql
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Création des tables hypertables pour les time-series data
SELECT create_hypertable('matches', 'time', if_not_exists => TRUE);
SELECT create_hypertable('predictions', 'created_at', if_not_exists => TRUE);
SELECT create_hypertable('value_bets', 'detected_at', if_not_exists => TRUE);
SELECT create_hypertable('audit_logs', 'created_at', if_not_exists => TRUE);

INSERT INTO users (email, hashed_password, is_active, is_verified, role) 
VALUES ('admin@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', true, true, 'admin');

-- Index pour améliorer les performances des requêtes
CREATE INDEX IF NOT EXISTS idx_matches_sport ON matches(sport);
CREATE INDEX IF NOT EXISTS idx_matches_league ON matches(league);
CREATE INDEX IF NOT EXISTS idx_matches_status ON matches(status);
CREATE INDEX IF NOT EXISTS idx_matches_detected_at ON matches(detected_at);

CREATE INDEX IF NOT EXISTS idx_predictions_match_id ON predictions(match_id);
CREATE INDEX IF NOT EXISTS idx_predictions_user_id ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_created_at ON predictions(created_at);

CREATE INDEX IF NOT EXISTS idx_value_bets_match_id ON value_bets(match_id);
CREATE INDEX IF NOT EXISTS idx_value_bets_bet_type ON value_bets(bet_type);
CREATE INDEX IF NOT EXISTS idx_value_bets_detected_at ON value_bets(detected_at);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at);

CREATE INDEX IF NOT EXISTS idx_notification_settings_user_id ON notification_settings(user_id);

CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_logs_status ON audit_logs(status);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- Vues utiles pour l'analyse des données
CREATE OR REPLACE VIEW recent_value_bets AS
SELECT 
    m.id as match_id,
    m.sport,
    m.league,
    m.home_team,
    m.away_team,
    m.time,
    m.odds_home_win,
    m.odds_draw,
    m.odds_away_win,
    vb.bet_type,
    vb.value,
    vb.confidence,
    vb.detected_at
FROM matches m
JOIN value_bets vb ON m.id = vb.match_id
WHERE m.time > NOW() - INTERVAL '7 days'
ORDER BY vb.value DESC;

CREATE OR REPLACE VIEW prediction_accuracy AS
SELECT 
    p.model_version,
    COUNT(*) as total_predictions,
    SUM(CASE 
        WHEN (m.home_score > m.away_score AND p.home_win_prob > p.draw_prob AND p.home_win_prob > p.away_win_prob) OR
             (m.home_score = m.away_score AND p.draw_prob > p.home_win_prob AND p.draw_prob > p.away_win_prob) OR
             (m.home_score < m.away_score AND p.away_win_prob > p.home_win_prob AND p.away_win_prob > p.draw_prob)
        THEN 1 ELSE 0 
    END) as correct_predictions,
    ROUND(SUM(CASE 
        WHEN (m.home_score > m.away_score AND p.home_win_prob > p.draw_prob AND p.home_win_prob > p.away_win_prob) OR
             (m.home_score = m.away_score AND p.draw_prob > p.home_win_prob AND p.draw_prob > p.away_win_prob) OR
             (m.home_score < m.away_score AND p.away_win_prob > p.home_win_prob AND p.away_win_prob > p.draw_prob)
        THEN 1 ELSE 0 
    END) * 100.0 / COUNT(*), 2) as accuracy_percentage
FROM predictions p
JOIN matches m ON p.match_id = m.id
WHERE m.status = 'completed' AND m.home_score IS NOT NULL AND m.away_score IS NOT NULL
GROUP BY p.model_version
ORDER BY accuracy_percentage DESC;

-- Fonction pour calculer la valeur d'un pari
CREATE OR REPLACE FUNCTION calculate_bet_value(
    probability FLOAT,
    odds FLOAT
)
RETURNS FLOAT AS $$
BEGIN
    RETURN (probability * odds) - 1;
END;
$$ LANGUAGE plpgsql;

-- Fonction pour détecter les value bets
CREATE OR REPLACE FUNCTION detect_value_bets(
    min_value FLOAT DEFAULT 0.1,
    min_confidence FLOAT DEFAULT 0.6
)
RETURNS TABLE(
    match_id VARCHAR,
    bet_type VARCHAR,
    value FLOAT,
    confidence FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        m.id as match_id,
        CASE 
            WHEN calculate_bet_value(m.predicted_probability, m.odds_home_win) >= min_value AND m.confidence >= min_confidence THEN 'home_win'
            WHEN calculate_bet_value(1 - m.predicted_probability, m.odds_away_win) >= min_value AND m.confidence >= min_confidence THEN 'away_win'
            ELSE NULL
        END as bet_type,
        CASE 
            WHEN calculate_bet_value(m.predicted_probability, m.odds_home_win) >= min_value AND m.confidence >= min_confidence THEN calculate_bet_value(m.predicted_probability, m.odds_home_win)
            WHEN calculate_bet_value(1 - m.predicted_probability, m.odds_away_win) >= min_value AND m.confidence >= min_confidence THEN calculate_bet_value(1 - m.predicted_probability, m.odds_away_win)
            ELSE NULL
        END as value,
        m.confidence
    FROM matches m
    WHERE m.time > NOW()
    AND (
        calculate_bet_value(m.predicted_probability, m.odds_home_win) >= min_value OR
        calculate_bet_value(1 - m.predicted_probability, m.odds_away_win) >= min_value
    )
    AND m.confidence >= min_confidence;
END;
$$ LANGUAGE plpgsql;