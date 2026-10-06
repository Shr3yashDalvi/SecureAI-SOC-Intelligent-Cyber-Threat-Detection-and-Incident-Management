# Phase 10 Design System

SecureAI SOC uses Material UI themes, not a second CSS framework.

Employee workspace is a light corporate product surface. Analyst, Admin, and
Auditor workspaces share a dark SOC language with different navigation density.

Tokens live in `frontend/src/theme/tokens.ts`. Role switching is automatic from
the authenticated role via `RoleThemeProvider`.

Animations are limited to page layout, loading skeletons, and selected card
elevation. There is no neon, matrix, or fake world-map aesthetic.
