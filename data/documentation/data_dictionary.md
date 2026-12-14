# BetWise AI — Data Dictionary (Processed Layer)

## matches.csv

| Column                  | Type     | Description                                      | Source field (football-data) |
|-------------------------|----------|--------------------------------------------------|------------------------------|
| match_id                | string   | Deterministic hash of (div, date, home, away)    | generated                    |
| source                  | string   | Provider name                                    | constant                     |
| source_file             | string   | Relative path of original CSV                    | generated                    |
| competition_code        | string   | Division code (E0, D1, ...)                      | Div                          |
| competition_name        | string   | Human-readable competition                       | mapped                       |
| country                 | string   | Country of competition                           | mapped                       |
| season                  | string   | Year extracted from date (temporary)             | derived                      |
| match_date              | date     | ISO date                                         | Date                         |
| kickoff_time            | string   | Local kickoff time if available                  | Time                         |
| home_team               | string   | Home team name                                   | HomeTeam                     |
| away_team               | string   | Away team name                                   | AwayTeam                     |
| home_score_ft           | int      | Full-time home goals                             | FTHG                         |
| away_score_ft           | int      | Full-time away goals                             | FTAG                         |
| result_ft               | char     | H / D / A                                        | FTR                          |
| home_score_ht           | int      | Half-time home goals                             | HTHG                         |
| away_score_ht           | int      | Half-time away goals                             | HTAG                         |
| result_ht               | char     | Half-time result                                 | HTR                          |
| referee                 | string   | Referee name                                     | Referee                      |
| home_shots              | int      | Home team total shots                            | HS                           |
| away_shots              | int      | Away team total shots                            | AS                           |
| home_shots_on_target    | int      | Home shots on target                             | HST                          |
| away_shots_on_target    | int      | Away shots on target                             | AST                          |
| home_fouls              | int      | Home fouls                                       | HF                           |
| away_fouls              | int      | Away fouls                                       | AF                           |
| home_corners            | int      | Home corners                                     | HC                           |
| away_corners            | int      | Away corners                                     | AC                           |
| home_yellow             | int      | Home yellow cards                                | HY                           |
| away_yellow             | int      | Away yellow cards                                | AY                           |
| home_red                | int      | Home red cards                                   | HR                           |
| away_red                | int      | Away red cards                                   | AR                           |
| odds_b365_home          | float    | Bet365 home odds                                 | B365H                        |
| odds_b365_draw          | float    | Bet365 draw odds                                 | B365D                        |
| odds_b365_away          | float    | Bet365 away odds                                 | B365A                        |
| ingested_at             | datetime | UTC timestamp of ingestion                       | generated                    |

## teams.csv

| Column               | Type   | Description                          |
|----------------------|--------|--------------------------------------|
| team_id              | string | Hash of (country, team_name)         |
| team_name            | string | Official name from source            |
| country              | string | Country                              |
| primary_competition  | string | Most frequent competition observed   |
| source               | string | Provider                             |

## competitions.csv

| Column            | Type   | Description                |
|-------------------|--------|----------------------------|
| competition_id    | string | Hash of (country, code)    |
| competition_code  | string | Source division code       |
| competition_name  | string | Display name               |
| country           | string | Country                    |
| source            | string | Provider                   |
