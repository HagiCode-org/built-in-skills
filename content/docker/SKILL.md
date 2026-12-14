---
name: docker
description: >
  Write and review Dockerfiles and Docker Compose files: small reproducible images, multi-stage builds,
  layer caching, non-root users, .dockerignore, healthchecks, secrets, Compose networks and volumes,
  and debugging containers. Use when the user asks to containerize an app, shrink an image, fix a build
  that is slow or not reproducible, write a compose file, or why a container exits, cannot reach
  another service, or loses data.
---

# Docker and Docker Compose

## Purpose

Produce container images that build the same way every time, are small, run without root, expose only what they need, and handle secrets without leaking them into layers. Compose describes how several containers run together locally or on one host.

## When to use

- Writing a `Dockerfile` for a service, a worker or a build tool.
- Reducing image size or build time, or fixing cache misses.
- Writing or reviewing a `compose.yaml` with networks, volumes and health-based startup order.
- Debugging a container that exits, is unhealthy, cannot reach a peer, or lost its data.

## Core principles

1. **Pin inputs.** Use a specific base image tag (for example a minor version of a distribution or runtime), never `latest`. Pin digests when reproducibility matters; refresh them on a schedule.
2. **Separate build from runtime.** Build tools, compilers and caches stay in a builder stage. The final stage copies only the artifacts it needs.
3. **Order layers by change frequency.** Copy dependency manifests and install before copying source, so code edits do not invalidate the dependency layer.
4. **Run as a non-root user** with a numeric UID, and make only the required paths writable.
5. **Secrets never enter layers.** Not in `ARG`, `ENV`, `COPY` of a file, or a `RUN` that echoes them. Use BuildKit secret mounts at build time and runtime environment or secret files at run time.
6. **One process per container**, started in exec form so it receives signals.

## Workflow

1. Identify the runtime (language, framework, native libraries) and whether a build step is needed.
2. Write a `.dockerignore` first so the build context excludes `.git`, dependency folders, local env files and build output.
3. Write a multi-stage `Dockerfile`, then build it: `docker build -t app:dev .`
4. Check the result: `docker image ls app`, `docker history app:dev` to find large layers, and `docker run --rm app:dev <cmd>` to confirm the tools present.
5. Add a healthcheck that tests the real service, not just that the process exists.
6. For Compose, validate and render the effective file before running: `docker compose config`.
7. Start with `docker compose up --build`, watch `docker compose logs -f <service>`, then `docker compose down` (add `-v` only when you intend to delete named volumes).

```dockerfile
# syntax=docker/dockerfile:1
FROM node:22-bookworm-slim AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

FROM node:22-bookworm-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN --mount=type=secret,id=npm_token,env=NPM_TOKEN npm run build

FROM node:22-bookworm-slim AS runtime
ENV NODE_ENV=production
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:3000/healthz').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "dist/server.js"]
```

```yaml
# compose.yaml
services:
  api:
    build: .
    ports: ["127.0.0.1:3000:3000"]
    environment:
      DATABASE_URL: postgres://app@db:5432/app
    env_file: .env            # local, git-ignored; never baked into the image
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped
  db:
    image: postgres:16-bookworm
    environment:
      POSTGRES_USER: app
      POSTGRES_DB: app
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    volumes: [dbdata:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d app"]
      interval: 5s
      retries: 10
volumes:
  dbdata:
secrets:
  db_password:
    file: ./secrets/db_password.txt   # git-ignored
```

## Checklists

- [ ] Base image tag is specific; no `latest`.
- [ ] `.dockerignore` excludes `.git`, `.env*`, `node_modules`, build output and key files.
- [ ] Final stage has no compilers, package caches or source that it does not run.
- [ ] `USER` is a non-root numeric or named user; writable paths are explicit.
- [ ] No secret in `ARG`, `ENV`, image history or copied files (`docker history --no-trunc` to check).
- [ ] `CMD` or `ENTRYPOINT` uses exec form (JSON array) so signals reach the process.
- [ ] Ports published on `127.0.0.1` unless the service must be reachable from outside.
- [ ] Named volumes for data; no bind mount of the whole project in production.
- [ ] Healthcheck targets the real endpoint; `depends_on` uses `service_healthy` where startup order matters.

## Debugging

- Exits immediately: `docker logs <ctr>`; then `docker run -it --entrypoint sh app:dev` to inspect the filesystem and environment.
- Unhealthy: `docker inspect --format '{{json .State.Health}}' <ctr>` shows the last healthcheck output.
- Cannot reach another service: use the service name, not `localhost`, from inside the container. Check with `docker compose exec api getent hosts db`.
- Data disappeared: check whether the volume is named, and whether `down -v` ran. `docker volume ls` shows what exists.
- Build is slow or never cached: check the context size in the first build output and the order of `COPY` lines.
- Permission denied on a mounted path: compare the UID inside the container with the owner on the host.

## Common pitfalls

- `COPY . .` before dependency installation, which rebuilds dependencies on every edit.
- Installing recommended packages by default. Use `apt-get install --no-install-recommends` and remove package lists in the same `RUN`.
- Using `ENV` for a password: it is visible in `docker inspect` and image history.
- Treating `depends_on` alone as "the database is ready". It only orders start, not readiness.
- Publishing a database port to all interfaces on a laptop or server.
- Assuming a healthy container is a working one. Test the endpoint that matters.
- Running `docker system prune -a` on a shared host without checking what it deletes.

## Notes

Image-building flags, BuildKit features and Compose keys change between releases. Check the current Docker and Compose Specification documentation before relying on a less common option.
