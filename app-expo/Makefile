.PHONY: install start ios android web generate-api typecheck test

install:
	npm ci

start:
	npm start

ios:
	npm run ios

android:
	npm run android

web:
	npm run web

# Export the backend schema, then regenerate the TypeScript types from it.
generate-api:
	$(MAKE) -C ../be-fastapi openapi
	npm run generate:api

typecheck:
	npm run typecheck

test:
	npm test
