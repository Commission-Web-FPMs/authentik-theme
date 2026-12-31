#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export TEST_DB="$(openssl rand -hex 24)" TEST_KEY="$(openssl rand -hex 48)"
compose() {
    docker compose -f tests/authentik/compose.yml "$@"
}
case "${1:-}" in
    start)
        make build
        mkdir -p dist/branding
        cp dist/logo-light.svg dist/logo-dark.svg dist/favicon.svg dist/branding/
        chmod 755 dist dist/email dist/branding
        chmod 644 dist/branding/*.svg dist/theme.css dist/email/*.html
        compose up -d --wait --wait-timeout 600
        ;;
    apply)
        # Les blueprints par défaut sont appliqués par le worker au premier démarrage.
        for attempt in $(seq 1 80); do
            if compose exec -T database psql -U authentik -tAc \
                "SELECT 1 FROM authentik_brands_brand b, authentik_flows_flow WHERE b.\"default\" AND slug = 'default-authentication-flow'" | grep -q 1; then
                break
            fi
            if [ "$attempt" -eq 80 ]; then echo "Brand ou flow absent" >&2; exit 1; fi
            sleep 3
        done
        compose exec -T server ak shell <tests/authentik/brand.py | grep 'FPMs OK'
        ;;
    stop) compose down ;;
    *) echo "Usage: $0 start|apply|stop"; exit 1 ;;
esac
