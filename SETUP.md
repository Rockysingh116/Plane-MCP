# Setup — getting your Plane API key & configuring the server

## 1. Generate a Personal Access Token (API key)

1. Log in to your Plane instance — for self-hosted that's your domain, e.g. **https://plane.nzminds.com**.
2. Click your avatar (top-right) → **Settings**, or go straight to **Profile Settings**.
3. In the left tabs, open **Personal Access Tokens**.
4. Click **Add personal access token**.
5. Fill in:
   - **Title** — e.g. `plane-mcp`
   - **Description** — e.g. "MCP server for AI automation"
   - **Expiry** — optional; pick a date if you want it to auto-expire (recommended for a first test, then rotate).
6. Click **Create**. **Copy the token immediately** — it's shown only once. It looks like:
   ```
   plane_api_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

> Treat this token like a password. Anyone with it can act as you in the workspace. If it leaks, delete it on that same page and create a new one.

## 2. Find your workspace slug

It's the path segment right after your domain in the browser URL:

```
https://plane.nzminds.com/nzmt/projects/...
                          ^^^^
                          this is the slug
```

So here the slug is **`nzmt`**.

## 3. (Optional) Find a default project ID

Open any project's work items. The UUID after `/projects/` is the project id:

```
https://plane.nzminds.com/nzmt/projects/28a6d882-b70d-4e71-b587-cbd0812c42ae/issues/
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
```

Set this as `PLANE_DEFAULT_PROJECT_ID` so you can call tools without passing `project_id` every time. (Or just use the `list_projects` / `find_project` tools to discover it at runtime.)

## 4. Fill in `.env`

```bash
cp .env.example .env
```

Then edit `.env`:

```ini
PLANE_BASE_URL=https://plane.nzminds.com
PLANE_API_KEY=plane_api_xxxxxxxxxxxxxxxxxxxxxxxx
PLANE_WORKSPACE_SLUG=nzmt
# PLANE_DEFAULT_PROJECT_ID=28a6d882-b70d-4e71-b587-cbd0812c42ae
```

- `PLANE_BASE_URL` — **no** trailing `/api`, no trailing slash. Just the origin.
  - Self-hosted: your domain (`https://plane.nzminds.com`).
  - Plane Cloud: `https://api.plane.so`.
- The server automatically appends `/api/v1`.

## 5. Verify it works

```bash
python -m pip install -e .
python -m plane_mcp        # should start and wait silently on stdio
```

If config is missing it prints a clear error telling you which variable is unset.

To test against the live API quickly without an MCP client, you can run the bundled smoke test:

```bash
python -m plane_mcp.selftest
```

(see `selftest.py` — it lists projects and states to confirm auth + connectivity.)

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `401 Unauthorized` | Bad/expired API key, or wrong `X-API-Key`. Regenerate the token. |
| `404` on a known path | Wrong `PLANE_WORKSPACE_SLUG`, or `PLANE_BASE_URL` includes `/api` (it shouldn't). |
| `429` errors | You hit 60 req/min. The client backs off automatically; reduce request volume. |
| "No project_id given…" | Pass `project_id` to the tool, or set `PLANE_DEFAULT_PROJECT_ID` in `.env`. |
