# Optional n8n error workflow

Import `error-workflow.json` into n8n and select it as the error workflow in the settings of each workflow that should use it. Run a failing test execution to verify that the error workflow receives the execution and produces a safe summary.

The summary includes workflow and execution IDs and omits raw errors and input data. Add a notification or monitoring node only after configuring its credentials inside n8n. Review n8n execution retention because the trigger can receive sensitive data before the summary is made.

The workflow does not automatically retry actions. For transient HTTP failures, configure bounded retries on the relevant request node only when the operation is safe to repeat or uses an idempotency key. Review failed writes before retrying them.
