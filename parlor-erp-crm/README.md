# GlowDesk — Parlor ERP & CRM

A self-contained browser application built with vanilla HTML, CSS and JavaScript.

## Run it
Open `index.html` in a modern browser. No build step, server, account or internet connection is required. The app stores its working records in this browser's `localStorage`; clearing browser data removes those records.

## Included
- Overview dashboard with rolling sales chart and operational indicators
- Sales receipts, customer attribution, stock decrement for tracked fuel/retail products, CSV export
- Customer profiles with visit and spend tracking
- Inventory quantities, cost, reorder threshold, editing and low-stock flags
- Appointment bookings, service completion, team directory and service menu
- Responsive layout for desktop and mobile

## Important scope note
This is a functional single-user, single-browser prototype. It is not a production multi-user ERP: it has no server/database sync, authentication, role permissions, payment processing, tax/accounting integrations, audit logs, backup service or regulated fuel-meter integration. Currency is configured as USD in the demo; set pricing, units, taxes and local compliance rules before operational use.
