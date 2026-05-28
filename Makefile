.PHONY: install ddl elt1 elt2 run \
        docker-up docker-down docker-run docker-logs docker-psql

# локальный запуск (нужен .env с PG_DSN)
install:
	pip install -r requirements.txt

ddl:
	python -c "import run; run._apply_ddl()"

elt1:
	python -m etl.elt1_stg

elt2:
	python -m etl.elt2_dds

run:
	python run.py

# docker
docker-up:
	docker compose up -d postgres

docker-down:
	docker compose down

docker-clean:
	docker compose down -v

docker-run:
	docker compose run --rm etl

docker-logs:
	docker compose logs -f

docker-psql:
	docker compose exec postgres psql -U postgres -d dw
