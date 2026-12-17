# Mohamed Abdin Hegazy (23101465) - Docker and deployment

## Contribution log

| Task | Date | Commit / evidence |
|---|---|---|
| Reviewed, practised and can explain the multi-stage Dockerfile (slim base, non-root user, HEALTHCHECK), drafted with AI assistance | 2026-12-14 | Dockerfile; evidence/docker_image_comparison.txt (1630 / 254 / 258 MiB) |
| Reviewed, practised and can explain compose.yaml: app + db services, depends_on service_healthy, restart unless-stopped, database port not published, DB_DATA_PATH switch to the EBS bind mount; drafted with AI assistance | 2026-12-14 | compose.yaml, .env.example, .dockerignore |
| Reviewed, practised and can explain the deployment script aws/05_deploy_app.sh: builds and starts the stack on EC2, creates .env on the server with random secrets; drafted with AI assistance | 2026-12-14 | aws/05_deploy_app.sh |
| Reviewed and rehearsed the persistence and failure test aws/10_persistence_and_failure.sh from the team's evidence (data survives container recreation, 7 items before and after); the cited evidence came from the team's lab runs | 2026-12-14 | evidence/persistence_and_failure.txt |
| Reviewed and rehearsed the crash-restart test aws/11_crash_restart.sh from the team's evidence (kill -9 on the host PID, container returns healthy, RestartCount 0 to 1); the cited evidence came from the team's lab runs | 2026-12-14 | aws/11_crash_restart.sh |

## AI-assistance statement (one sentence)

The Dockerfile, compose.yaml and deployment script were drafted with AI assistance; I reviewed, practised and can explain the Dockerfile, compose.yaml, health checks, restart policy and the EBS bind mount, and I rehearsed the persistence and crash-restart tests from the team's evidence.
