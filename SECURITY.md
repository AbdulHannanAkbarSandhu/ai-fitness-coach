# Security policy

Do not commit API keys, JWT secrets, user data, model credentials, or production
logs. Report a suspected vulnerability privately to the repository owner rather
than opening a public issue with exploit details.

The service requires `JWT_SECRET_KEY` at startup, uses an explicit CORS allowlist,
and does not provide a production token-minting endpoint. Deployment must set
secrets through the hosting provider and must not rely on `.env` files.
