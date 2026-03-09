# We Are Pipol API

FastAPI API with GraphQL and NLP (Text-to-SQL) over product analytics data. OAuth2 client credentials + JWT for auth.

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

1. **Auth** – `POST /auth/token` (form: `grant_type=client_credentials`, `client_id`, `client_secret`) → JWT.
2. **GraphQL** – `POST /data/graphql` with `Authorization: Bearer <token>`.
3. **NLP** – `POST /data/nlp` with `Authorization: Bearer <token>` and body `{"query": "..."}` (natural language → SQL → answer).

Use the token from (1) in the `Authorization` header for (2) and (3).

## Execution flow (curl)

**Step 1. Get a JWT**

```bash
curl -X POST http://localhost:8000/auth/token \
  -d "grant_type=client_credentials" \
  -d "client_id=pipol-client" \
  -d "client_secret=pipol-secret"
```

Copy the `access_token` from the response and set it for the next steps, e.g. `export TOKEN="eyJ..."`.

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
