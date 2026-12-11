---
name: add-endpoint
description: Add or change an HTTP endpoint under /api/v1 the Pagewise way (controller, use case, rules, repository, tests, OpenAPI). Use whenever a task adds or changes an endpoint.
---

# Add an endpoint

1. **Check the task:** the endpoint is named in the approved milestone task list. If not, stop and ask.
2. **Rules first:** put business rules in the module's `domain/` folder as plain functions, with unit tests written first.
3. **Use case:** one class per action in `application/`. It checks the caller's role and shop scope, opens one transaction, and calls the rules and the repository.
4. **Repository:** queries in `infrastructure/`, always filtered by shop. No SQL built from strings.
5. **Controller:** validates input with a DTO, takes `Idempotency-Key` on every state-changing call, and maps errors to the standard problem response.
6. **OpenAPI:** every field typed, with an example and every error response.
7. **Tests:** unit tests for the rules; a database test for the repository; an API test that includes a cross-shop request that must fail.
