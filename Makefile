.PHONY: help install test lint clean package deploy

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt
	pip install pytest pytest-cov moto boto3

test: ## Run tests
	pytest tests/ -v --cov=app --cov-report=term-missing

lint: ## Run linting (requires ruff or flake8)
	@which ruff > /dev/null && ruff check app/ || echo "Install ruff for linting: pip install ruff"

clean: ## Clean build artifacts
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf dist/
	rm -rf package/
	rm -rf *.zip
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete

package: clean ## Package Lambda function
	mkdir -p package
	pip install -r requirements.txt -t package/
	cp -r app package/
	cp lambda_function.py package/
	cd package && zip -r ../lambda-package.zip . -x "*.pyc" -x "*__pycache__*"
	@echo "Package created: lambda-package.zip"

deploy-sam: ## Deploy using AWS SAM (requires template.yaml)
	sam build
	sam deploy

deploy-zip: package ## Deploy packaged zip to Lambda (set FUNCTION_NAME env var)
	@if [ -z "$(FUNCTION_NAME)" ]; then \
		echo "Error: FUNCTION_NAME not set. Usage: make deploy-zip FUNCTION_NAME=my-function"; \
		exit 1; \
	fi
	aws lambda update-function-code \
		--function-name $(FUNCTION_NAME) \
		--zip-file fileb://lambda-package.zip

dev: ## Run local development (requires docker-compose)
	docker-compose up -d

logs: ## Show Lambda logs (requires FUNCTION_NAME)
	@if [ -z "$(FUNCTION_NAME)" ]; then \
		echo "Error: FUNCTION_NAME not set"; \
		exit 1; \
	fi
	aws logs tail /aws/lambda/$(FUNCTION_NAME) --follow
