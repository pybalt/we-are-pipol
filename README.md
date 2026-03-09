# We Are Pipol API

FastAPI API with GraphQL and NLP (Text-to-SQL) over product analytics data. OAuth 2.0 (client_credentials, refresh_token, scopes, revoke) + JWT.

## Run

```bash
cp .env.example .env
docker-compose up --build
```

- API: http://localhost:8000  
- Docs: http://localhost:8000/docs  

## Env

Edit `.env`: set `JWT_SECRET`, `OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET`, and `GEMINI_API_KEY` (required for the NLP endpoint).

## API

1. **OAuth 2.0 token** – `POST /oauth/token` with `grant_type=client_credentials` (or `refresh_token`), `client_id`, `client_secret`, optional `scope` (e.g. `data:read data:write`). Returns `access_token`, `refresh_token`, `scope`, `expires_in`.
2. **Revoke** – `POST /oauth/revoke` with `token` and optional `token_type_hint` (access_token | refresh_token).
3. **GraphQL** – `POST /data/graphql` with `Authorization: Bearer <access_token>` (scope `data:read` required).
4. **NLP** – `POST /data/nlp` with `Authorization: Bearer <access_token>` and body `{"query": "..."}` (scope `data:read` required).

## Execution flow (curl)

**Step 1. Get access and refresh tokens**

```bash
curl -X POST http://localhost:8000/oauth/token \
  -d "grant_type=client_credentials" \
  -d "client_id=pipol-client" \
  -d "client_secret=pipol-secret" \
  -d "scope=data:read"
```

Copy `access_token` (and optionally `refresh_token`) and set e.g. `export TOKEN="eyJ..."`.

**Step 2. Query data via GraphQL**

```bash
curl -X POST http://localhost:8000/data/graphql \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "{ productEvents(limit: 3) { id productName brand } brands }"}'
```

**Step 3. Query data via natural language (NLP)**

```bash
curl -X POST http://localhost:8000/data/nlp \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the top 5 brands by revenue?"}'
```

**Optional: Revoke a token**

```bash
curl -X POST http://localhost:8000/oauth/revoke \
  -d "token=$TOKEN" \
  -d "token_type_hint=access_token"
```

**Optional: Refresh access using refresh_token**

```bash
curl -X POST http://localhost:8000/oauth/token \
  -d "grant_type=refresh_token" \
  -d "refresh_token=<your_refresh_token>"
```
