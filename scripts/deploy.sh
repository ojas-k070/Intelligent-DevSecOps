#!/usr/bin/env bash
set -Eeuo pipefail

revision=${1:?Pass the Git commit SHA to deploy}
if [[ ! "$revision" =~ ^[0-9a-f]{40}$ ]]; then
    echo "Expected a full Git commit SHA." >&2
    exit 2
fi

name=${DEPLOY_CONTAINER:-intelligent-devsecops}
port=${DEPLOY_PORT:-8080}
env_file=${DEPLOY_ENV_FILE:-/etc/intelligent-devsecops/app.env}
image="intelligent-devsecops:$revision"
candidate="$name-candidate"
docker image inspect "$image" > /dev/null
test -r "$env_file"

lock_dir="${TMPDIR:-/tmp}/$name-$port.deploy.lock"
if ! mkdir "$lock_dir"; then
    echo "A deployment lock exists at $lock_dir." >&2
    exit 1
fi
trap 'rmdir "$lock_dir"' EXIT

wait_healthy() {
    local container=$1 state
    for ((attempt=0; attempt<65; attempt++)); do
        state=$(docker inspect --format '{{.State.Status}} {{.State.Health.Status}}' "$container") || return 1
        case "$state" in
            'running healthy')
                if curl --fail --silent --max-time 2 "http://127.0.0.1:$port/health" > /dev/null; then
                    return 0
                fi
                ;;
            exited*|dead*|'running unhealthy') return 1 ;;
        esac
        sleep 1
    done
    return 1
}

previous=
if docker container inspect "$name" > /dev/null 2>&1; then
    previous=$(docker inspect --format '{{.Id}}' "$name")
fi

rollback() {
    local status=$?
    trap - EXIT
    if ((status == 0)); then
        return
    fi
    echo "Release $revision failed its deployment checks." >&2
    if docker container inspect "$candidate" > /dev/null 2>&1; then
        docker logs --tail 40 "$candidate" >&2 || true
        docker rm -f "$candidate" > /dev/null || true
    fi
    if [[ -n "$previous" ]]; then
        if [[ "$(docker inspect --format '{{.Name}}' "$previous")" != "/$name" ]]; then
            docker rename "$previous" "$name" || true
        fi
        if docker start "$previous" > /dev/null && wait_healthy "$previous"; then
            echo "Rollback restored the previous healthy release." >&2
        else
            echo "Rollback failed. Inspect container $previous." >&2
        fi
    fi
    rmdir "$lock_dir"
    exit "$status"
}

if docker container inspect "$candidate" > /dev/null 2>&1; then
    echo "An earlier candidate exists. Inspect it before retrying." >&2
    exit 1
fi

trap rollback EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
if [[ -n "$previous" ]]; then
    docker stop "$previous" > /dev/null
fi

docker run -d --name "$candidate" --restart unless-stopped \
    --env-file "$env_file" \
    -e PORT=5000 \
    -e CYBER_VULN_REQUIRE_SECURE_CONFIG=1 \
    -e CYBER_VULN_DB_PATH=/app/data/cyber_vuln.db \
    -p "127.0.0.1:$port:5000" \
    -v "$name-data:/app/data" \
    -v "$name-reports:/app/reports" \
    "$image" > /dev/null

wait_healthy "$candidate"
if [[ -n "$previous" ]]; then
    docker rename "$previous" "$name-previous-${previous:0:12}"
fi
docker rename "$candidate" "$name"
trap 'rmdir "$lock_dir"' EXIT
trap - INT TERM
if [[ -n "$previous" ]]; then
    docker rm "$previous" > /dev/null || echo "Could not remove stopped container $previous." >&2
fi
echo "Release $revision is healthy."
