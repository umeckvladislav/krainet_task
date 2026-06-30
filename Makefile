.PHONY: up down logs test-user test-events

up:
	docker compose up --build -d

down:
	docker compose down -v

logs:
	docker compose logs -f

test-user:
	docker compose exec user-service pytest users/tests/ -q

test-events:
	docker compose exec events-service pytest events_app/tests/ -q

test: test-user test-events
