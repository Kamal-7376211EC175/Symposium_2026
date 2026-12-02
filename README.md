Enterprise Card Dispute V3 project

## Current transactions and customer email alerts

The dashboard creates a separate `current_transactions` table and seeds 250
demo transactions across LOW, MEDIUM, HIGH, and CRITICAL risk levels. Only
HIGH and CRITICAL transactions offer an email preview and send action. Demo
recipients use reserved `example.com` addresses.

To send email, configure these environment variables before starting the app:

- `SMTP_HOST`
- `SMTP_PORT` (optional; defaults to `587` with STARTTLS; port `465` uses SSL)
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `SMTP_FROM_EMAIL`

Email delivery is disabled with an explicit configuration error until the
required SMTP settings are present.

The dashboard also creates a `dispute_cases` table and seeds 90 demo cases
covering unauthorized and duplicate transactions, amount errors, non-receipt,
defective or misdescribed goods/services, unprocessed refunds, canceled
subscriptions, ATM issues, and recognized purchases disputed by the
cardholder. Each case includes evidence status, chargeback stage, response
deadline, and resolution.