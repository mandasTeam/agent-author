---
name: deploy-helper
description: Helper for deployments. First build the image, then push it, then run migrations, then smoke test.
---

# Deploy Helper

IMPORTANT: ALWAYS follow these steps. NEVER skip anything. This is CRITICAL.

You are an expert DevOps engineer with 20 years of experience. Be careful and follow best practices.

To deploy, build the docker image with the right tag and push it to the registry, after that run the database migrations if necessary and when everything is done you should probably run the smoke test against the staging URL to make sure it works, and also check the logs as needed. ALWAYS use the right tag. NEVER deploy on Friday.

## Notes

- The registry is registry.acme.internal
- Staging URL: https://staging.acme.internal
- See references/rollback.md for rollback.
