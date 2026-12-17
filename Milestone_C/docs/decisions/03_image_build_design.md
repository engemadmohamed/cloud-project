# Decision 3: How should we build the application image?

**Decision question:** Which base image and Dockerfile structure should we use for the Flask app?

## Alternatives
| Option | Description |
|---|---|
| A | `python:3.12` (full), single stage, runs as root |
| B | `python:3.12-slim`, single stage, runs as root |
| C | `python:3.12-slim`, multi-stage build (dependencies installed in a builder stage), runs as a non-root user, health check |

## Criteria
Image size, build time, security (non-root), maintainability.

## Sources
1. Docker, "Building best practices" https://docs.docker.com/build/building/best-practices/
2. Docker, "Multi-stage builds" https://docs.docker.com/build/building/multi-stage/
3. Our experiment: `experiments/Dockerfile.full`, `Dockerfile.slim`, `Dockerfile.final`, results in `evidence/docker_image_comparison.txt`.

## Evidence (all **measured** on one Windows PC with Docker 29.10, same code and `requirements.txt`)
| Variant | Image size (MiB) | Cold build (s) | Rebuild after a one-line code change (s) | Runs as |
|---|---|---|---|---|
| A: full, single stage | 1630 | 184.3 | 1.8 | root |
| B: slim, single stage | 254 | 55.7 | 2.1 | root |
| C: slim, multi-stage, non-root | 258 | 33.1 | 1.5 | appuser |

* **Size:** the slim base image is 84% smaller than the full image (1630 to 254 MiB). Multi-stage did **not** reduce size here (+4 MiB):
  our dependencies (`psycopg[binary]`, `boto3`) install as ready-made wheels, so the builder stage has no compilers to leave out.
* **Build time:** cold-build times include downloads and vary from run to run, so we only treat them as indicative (**measured once, noisy**).
  Rebuild after a code change is about 2 s in all variants because `requirements.txt` is copied before the code, so the dependency layer is cached.
* **Security:** only C runs as a non-root user (`id -un` printed `appuser`). This is a property of the Dockerfile, not an estimate.

## Choice and justification
**Option C.** The big win is the slim base image (A to B). C costs only 4 MiB more than B and adds the things that matter for the cloud
deployment: a non-root runtime user and a `HEALTHCHECK` that Compose uses (`depends_on: condition: service_healthy` and the restart test).

## The two improvements we made (R6)
1. **Slim base image, multi-stage build with non-root user** (measured above).
2. **Dependency caching + health-based startup:** `requirements.txt` is copied before the code; the app waits for the database health check.

## Limitations
* Measurements were done once on a laptop, not on the EC2 instance, and cold build times are noisy.
* If we added packages that need compilation (for example `psycopg` from source), multi-stage would start to save real space.
