# Optional n8n error workflow

Import `error-workflow.json` into n8n and select it as the error workflow in the settings of each workflow that should use it. Run a failing test execution to verify that the error workflow receives the execution and produces a safe summary.

The summary includes workflow and execution IDs and omits raw errors and input data. Add a notification or monitoring node only after configuring its credentials inside n8n. Review n8n execution retention because the trigger can receive sensitive data before the summary is made.

## Reviewed email sending

Import `send-email-workflow.json` into n8n. Configure the Webhook node with a Header Auth credential whose header is `x-outreach-secret` and whose value matches `N8N_EMAIL_WEBHOOK_SECRET` in `frontend/.env.local`. Configure the Send Email node with an SMTP credential and replace `YOUR_VERIFIED_SENDER@example.com` with the sender address allowed by that provider. Set this workflow's error workflow to the safe summary above, test it, and activate it.

Set `N8N_EMAIL_WEBHOOK_URL` to the active production webhook URL in `frontend/.env.local`. Keep the webhook URL and secret server-side; do not add either to a `NEXT_PUBLIC_` variable. The app sends only after a user enters a recipient and clicks **Send email**. n8n receives the reviewed subject and body as plain text. The frontend does not retry sends. If it cannot confirm a result, inspect the n8n execution before trying again because SMTP delivery can succeed even when a response is lost.

n8n needs one-time setup and an SMTP credential; the app cannot send email without those. The n8n Send Email node uses the configured SMTP account for delivery. See [n8n Send Email](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.sendemail/) and [SMTP credentials](https://docs.n8n.io/integrations/builtin/credentials/sendemail/).

The workflow does not automatically retry actions. For transient HTTP failures, configure bounded retries on the relevant request node only when the operation is safe to repeat or uses an idempotency key. Review failed writes before retrying them.
