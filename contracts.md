# API Contracts — Digital Wedding Invitation (Adam & Sara)

## Currently mocked in frontend (`src/lib/api.js` using localStorage)
- `submitRSVP(payload)` → RSVP create
- `getRSVPs()` → admin list
- `getGuestbook()` / `addGuestbookEntry(payload)`
- `adminLogin(username, password)` → mock token

All of the above will be swapped to real backend calls. Keep function signatures stable.

## Backend endpoints (prefix `/api`)

### RSVP
- `POST /api/rsvp`
  body: `{ full_name, email, attending ("yes"|"no"), guests (str/int), meal, notes }`
  → returns created RSVP `{ id, ...fields, created_at }`
- `GET /api/rsvp` (Bearer token required) → list of all RSVPs (newest first)

### Guestbook
- `POST /api/guestbook` body: `{ name, message }` → created entry
- `GET /api/guestbook` → public list (newest first)

### Admin auth (JWT)
- `POST /api/admin/login` body: `{ username, password }` → `{ token }`
  - credentials from backend `.env` (ADMIN_USERNAME / ADMIN_PASSWORD); default admin/lovewins
- Token = JWT signed with JWT_SECRET, 12h expiry. Sent as `Authorization: Bearer <token>`.

## Mongo collections
- `rsvps`: id (uuid), full_name, email, attending, guests, meal, notes, created_at
- `guestbook`: id (uuid), name, message, created_at

## Frontend integration
- Replace `src/lib/api.js` internals with axios calls to `${REACT_APP_BACKEND_URL}/api/...`.
- Store admin JWT in localStorage `admin_token`; send as Bearer on `GET /api/rsvp`.
- No other component changes needed (signatures preserved).
