# SOC Dashboard

`GET /api/v1/dashboard/overview` returns a compact read-only aggregation:

- summary cards
- risk distribution
- threat distribution
- 7-day activity trend
- recent event feed
- high-risk users
- latest risk-signal monitor
- role distribution for Admin

The security feed is an API snapshot with manual refresh. It is not HTTP
polling and not WebSockets. Numbers are derived from persisted tables and are
never hard-coded in the UI.

Live PostgreSQL remains PENDING. Automated tests use SQLite. WebSockets remain
DEFERRED. Premium UI was not used. Agentic AI is not implemented. ML models and
the risk formula are unchanged.
