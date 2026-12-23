# `conf/`: Kedro configuration

`base/` holds the shared, committed config (catalog, parameters, globals). `local/` holds per-developer overrides and credentials, and is gitignored.

Keys in `local/` override the same keys in `base/`. Secrets like the Hopsworks API key go in `local/credentials.yml`, never in `base/`. Copy `local/credentials.yml.template` to `local/credentials.yml` and add your own key; the real file is gitignored. The pipeline also runs without it (the feature-store step falls back to the local feature table).
